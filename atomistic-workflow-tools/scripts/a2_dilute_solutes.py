"""Dilute solution energies of substitutional solutes in fcc Al, through atomate2.

For each solute X: a 3x3x3 conventional fcc Al cell (108 atoms) with one Al
replaced by X is relaxed (cell and positions) with atomate2's
`ForceFieldRelaxMaker`. The impurity (solution) enthalpy relative to the pure
elements is

    dH_imp(X) = E(Al107 X) - 107 * E(Al, per atom) - E(X, per atom in its ground state)

Elemental ground states are the structures Materials Project has on its PBE hull.

Usage: python a2_dilute_solutes.py MODEL --ref mp_reference.json mp_elements_extra.json
              --solutes Zr Sc Mn Cr ... --out results/solutes_MODEL.json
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


def relax(maker, structure):
    job = maker.make(structure)
    responses = run_locally(job, create_folders=False, ensure_success=True, log=False)
    doc = responses[job.uuid][1].output
    return float(doc.output.energy), doc.output.structure, int(doc.output.n_steps)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model")
    p.add_argument("--ref", nargs="+", required=True)
    p.add_argument("--solutes", nargs="+", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--size", type=int, default=3)
    args = p.parse_args()

    entries = []
    for path in args.ref:
        entries.extend(json.load(open(path)))
    ground = {}
    for e in entries:
        if "-" in e["system"]:
            continue
        gga = e["stability"].get("gga_gga+u", {})
        if (gga.get("energy_above_hull") or 0) < 1e-3:
            ground[e["system"]] = e

    out = pathlib.Path(args.out)
    result = json.loads(out.read_text()) if out.exists() else {"model": args.model, "supercell_atoms": 4 * args.size**3, "solutes": {}}
    scratch = pathlib.Path(os.environ.get("A2_SCRATCH", "/tmp/explore/work/a2_scratch")) / "solutes" / args.model
    scratch.mkdir(parents=True, exist_ok=True)
    os.chdir(scratch)
    cache_atomate2_calculators()
    ff_name, calc_kwargs = atomate2_spec(args.model)
    maker = ForceFieldRelaxMaker(force_field_name=ff_name, calculator_kwargs=calc_kwargs, relax_cell=True,
                                 steps=500, relax_kwargs={"fmax": 0.01})

    def element_energy(el):
        e = ground[el]
        s = Structure(Lattice(e["lattice"]), e["species"], e["cart_coords"], coords_are_cartesian=True)
        energy, final, _ = relax(maker, s)
        return energy / len(s), e["mp_id"], final

    if "Al" not in result:
        e_al, mp_id, al_relaxed = element_energy("Al")
        a = (4 * al_relaxed.volume / len(al_relaxed)) ** (1 / 3)
        host = Structure(Lattice.cubic(a), ["Al"] * 4, [[0, 0, 0], [0, 0.5, 0.5], [0.5, 0, 0.5], [0.5, 0.5, 0]])
        host.make_supercell([args.size] * 3)
        e_host, host_relaxed, _ = relax(maker, host)
        result["Al"] = {"energy_per_atom": e_al, "a_fcc": a, "host_energy": e_host, "mp_id": mp_id,
                        "host_structure": host_relaxed.as_dict()}
        out.write_text(json.dumps(result, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    host = Structure.from_dict(result["Al"]["host_structure"])
    n = len(host)
    e_al = result["Al"]["host_energy"] / n  # same cell as the impurity calculation

    for el in args.solutes:
        if el in result["solutes"] and "error" not in result["solutes"][el]:
            continue
        t0 = time.time()
        try:
            mu, mp_id, _ = element_energy(el)
            s = host.copy()
            s.replace(0, el)
            energy, final, steps = relax(maker, s)
            d_imp = energy - (n - 1) * e_al - mu
            # nearest-neighbour relaxation around the solute, and the size misfit
            nn = sorted(final.get_distance(0, j) for j in range(1, n))[:12]
            result["solutes"][el] = {
                "element_reference_mp_id": mp_id,
                "element_energy_per_atom": mu,
                "supercell_energy": energy,
                "dH_imp_eV": d_imp,
                "n_steps": steps,
                "nn_distance_A": sum(nn) / 12,
                "host_nn_distance_A": result["Al"]["a_fcc"] / 2**0.5,
                "volume_change_per_solute_A3": final.volume - host.volume,
                "seconds": round(time.time() - t0, 1),
            }
        except Exception as exc:
            result["solutes"][el] = {"error": f"{type(exc).__name__}: {exc}"[:300]}
        out.write_text(json.dumps(result, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
        r = result["solutes"][el]
        print(f"{args.model:14s} {el:3s} dH_imp={r.get('dH_imp_eV', float('nan')):+.3f} eV  "
              f"dV={r.get('volume_change_per_solute_A3', float('nan')):+.2f} A3  {r.get('seconds', 0)}s {r.get('error', '')}", flush=True)


if __name__ == "__main__":
    main()
