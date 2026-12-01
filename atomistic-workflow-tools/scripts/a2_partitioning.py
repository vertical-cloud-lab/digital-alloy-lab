"""Do Mn, Cr (and Sc, Ti as controls) partition from the Al matrix into L1_2 Al3Zr?

One solute atom is placed on a Zr site or an Al site of a 3x3x3 L1_2 Al3Zr cell
(108 atoms) and relaxed with atomate2's `ForceFieldRelaxMaker`. Combined with
the dilute-solute energies from a2_dilute_solutes.py:

  X(Al matrix) + Zr(precipitate) -> X(on Zr site) + Zr(Al matrix)
      dE = [E(L12:X_Zr) - E(L12)] - eps_X + eps_Zr
  X(Al matrix) + Al(precipitate) -> X(on Al site) + Al(Al matrix)
      dE = [E(L12:X_Al) - E(L12)] - eps_X
  with eps_X = E(Al107 X) - E(Al108).

A positive dE means the solute stays in the matrix. The open CALPHAD database
allows no Mn or Cr in Al3Zr; this is a first check of that assumption.

Usage: python a2_partitioning.py MODEL --ref mp_reference.json --solutes-json solutes_MODEL.json
              --solutes Mn Cr Sc Ti --out results/partitioning_MODEL.json
"""
import argparse
import json
import logging
import os
import pathlib
import sys
import time
import warnings

warnings.filterwarnings("ignore")
logging.disable(logging.INFO)

from jobflow import run_locally  # noqa: E402
from pymatgen.core import Lattice, Structure  # noqa: E402

from atomate2.forcefields.jobs import ForceFieldRelaxMaker  # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mlip_calculators import atomate2_spec, cache_atomate2_calculators  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model")
    p.add_argument("--ref", required=True)
    p.add_argument("--solutes-json", required=True)
    p.add_argument("--solutes", nargs="+", required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args()

    ref = {e["mp_id"]: e for e in json.load(open(args.ref))}
    dil = json.load(open(args.solutes_json))
    eps = {el: d["supercell_energy"] - dil["Al"]["host_energy"] for el, d in dil["solutes"].items() if "supercell_energy" in d}

    out = pathlib.Path(args.out)
    result = json.loads(out.read_text()) if out.exists() else {"model": args.model, "sites": {}}
    scratch = pathlib.Path(os.environ.get("A2_SCRATCH", "/tmp/explore/work/a2_scratch")) / "partitioning" / args.model
    scratch.mkdir(parents=True, exist_ok=True)
    os.chdir(scratch)
    cache_atomate2_calculators()
    ff_name, calc_kwargs = atomate2_spec(args.model)
    maker = ForceFieldRelaxMaker(force_field_name=ff_name, calculator_kwargs=calc_kwargs, relax_cell=True,
                                 steps=500, relax_kwargs={"fmax": 0.01})

    def relax(structure):
        job = maker.make(structure)
        responses = run_locally(job, create_folders=False, ensure_success=True, log=False)
        doc = responses[job.uuid][1].output
        return float(doc.output.energy), doc.output.structure

    e = ref["mp-569775"]  # L1_2 Al3Zr
    cell = Structure(Lattice(e["lattice"]), e["species"], e["cart_coords"], coords_are_cartesian=True)
    cell.make_supercell([3, 3, 3])
    if "host_energy" not in result:
        e0, relaxed = relax(cell)
        result["host_energy"] = e0
        result["host_structure"] = relaxed.as_dict()
        out.write_text(json.dumps(result, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    host = Structure.from_dict(result["host_structure"])
    e0 = result["host_energy"]
    i_zr = next(i for i, s in enumerate(host) if s.specie.symbol == "Zr")
    i_al = next(i for i, s in enumerate(host) if s.specie.symbol == "Al")

    for el in args.solutes:
        for site, idx in (("Zr", i_zr), ("Al", i_al)):
            key = f"{el}_on_{site}"
            if key in result["sites"] or el not in eps:
                continue
            t0 = time.time()
            s = host.copy()
            s.replace(idx, el)
            energy, _ = relax(s)
            d = (energy - e0) - eps[el] + (eps["Zr"] if site == "Zr" else 0.0)
            result["sites"][key] = {"supercell_energy": energy, "dE_partition_eV": d, "seconds": round(time.time() - t0, 1)}
            out.write_text(json.dumps(result, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
            print(f"{args.model:13s} {el} on {site} site of L1_2 Al3Zr: dE = {d:+.3f} eV  ({result['sites'][key]['seconds']} s)", flush=True)


if __name__ == "__main__":
    main()
