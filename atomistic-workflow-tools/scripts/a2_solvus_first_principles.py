"""Solvus of a solute in fcc Al from energies and harmonic phonons, through atomate2.

For solute X with precipitate Al3X the dissolution reaction per solute atom is

    Al3X (compound) + (N - 4) Al  ->  Al(N-1)X (one solute in an N-atom fcc cell)

Each of the three phases is run through atomate2's `PhononMaker` (relax, static
energy, finite-displacement phonons, harmonic free energy). Then

    dE          = E[Al(N-1)X] - (N - 4) e[Al] - E[Al3X]
    dF_vib(T)   = F[Al(N-1)X] - (N - 4) f[Al] - F[Al3X]
    x_solvus(T) = exp(-(dE + dF_vib(T)) / kT)          (dilute, stoichiometric compound)

Usage:
  python a2_solvus_first_principles.py MODEL --ref mp_reference.json
         --cases Zr:Al3Zr_D023:mp-395 Zr:Al3Zr_L12:mp-569775 Sc:Al3Sc_L12:mp-2121
         --out results/solvus_MODEL.json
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

import numpy as np  # noqa: E402
from jobflow import run_locally  # noqa: E402
from pymatgen.core import Lattice, Structure  # noqa: E402
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer  # noqa: E402

from atomate2.forcefields.flows.phonons import PhononMaker  # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mlip_calculators import atomate2_spec, cache_atomate2_calculators  # noqa: E402

KB = 8.617333e-5
J_PER_EV = 96485.332


def phonon_run(structure, ff_name, calc_kwargs, workdir, min_length, tol_imag):
    maker = PhononMaker.from_force_field_name(
        ff_name,
        calculator_kwargs=calc_kwargs,
        relax_initial_structure=True,
        min_length=min_length,
        store_force_constants=False,
        generate_frequencies_eigenvectors_kwargs={"tol_imaginary_modes": tol_imag, "tstep": 50},
    )
    flow = maker.make(structure)
    workdir.mkdir(parents=True, exist_ok=True)
    responses = run_locally(flow, create_folders=True, root_dir=str(workdir), ensure_success=True, log=False)
    doc = None
    for uuid in responses:
        for _i, resp in responses[uuid].items():
            if type(resp.output).__name__ == "PhononBSDOSDoc":
                doc = resp.output
    fu = doc.formula_units
    return {
        "formula_units_in_cell": fu,
        "atoms_per_formula_unit": doc.nsites // fu if fu else None,
        "energy_eV_per_fu": float(doc.total_dft_energy),
        "T_K": [float(t) for t in doc.temperatures],
        "F_vib_eV_per_fu": [float(f) / J_PER_EV for f in doc.free_energies],
        "S_vib_J_per_mol_fu_K": [float(s) for s in doc.entropies],
        "has_imaginary_modes": bool(doc.has_imaginary_modes),
        "supercell_matrix": np.array(doc.supercell_matrix).tolist(),
        "nsites_primitive": doc.nsites,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model")
    p.add_argument("--ref", required=True)
    p.add_argument("--cases", nargs="+", required=True, help="solute:label:mp-id of the Al3X compound")
    p.add_argument("--out", required=True)
    p.add_argument("--size", type=int, default=3)
    p.add_argument("--tol-imag", type=float, default=0.05)
    args = p.parse_args()

    ref = {e["mp_id"]: e for e in json.load(open(args.ref))}
    out = pathlib.Path(args.out)
    result = json.loads(out.read_text()) if out.exists() else {"model": args.model, "phases": {}, "solvus": {}}
    scratch = pathlib.Path(os.environ.get("A2_SCRATCH", "/tmp/explore/work/a2_scratch")) / "solvus" / args.model
    cache_atomate2_calculators()
    ff_name, calc_kwargs = atomate2_spec(args.model)

    def run(label, structure, min_length):
        if label in result["phases"] and "error" not in result["phases"][label]:
            return result["phases"][label]
        t0 = time.time()
        try:
            r = phonon_run(structure, ff_name, calc_kwargs, scratch / label, min_length, args.tol_imag)
        except Exception as exc:
            r = {"error": f"{type(exc).__name__}: {exc}"[:400]}
        r["seconds"] = round(time.time() - t0, 1)
        result["phases"][label] = r
        out.write_text(json.dumps(result))
        print(f"{args.model:13s} {label:16s} {r['seconds']:7.1f}s {'ERROR ' + r['error'][:120] if 'error' in r else 'ok, imaginary=' + str(r['has_imaginary_modes'])}", flush=True)
        return r

    def from_mp(mp_id):
        e = ref[mp_id]
        s = Structure(Lattice(e["lattice"]), e["species"], e["cart_coords"], coords_are_cartesian=True)
        return SpacegroupAnalyzer(s, symprec=0.01).get_primitive_standard_structure()

    n = 4 * args.size**3
    al = run("Al", from_mp("mp-134"), 12.0)  # 108-atom supercell, the size of the impurity cell
    a = 4.04
    for case in args.cases:
        solute, label, mp_id = case.split(":")
        host = Structure(Lattice.cubic(a), ["Al"] * 4, [[0, 0, 0], [0, 0.5, 0.5], [0.5, 0, 0.5], [0.5, 0.5, 0]])
        host.make_supercell([args.size] * 3)
        host.replace(0, solute)
        imp = run(f"Al{n - 1}{solute}", host, 11.0)       # the 108-atom cell is its own phonon supercell
        cmpd = run(label, from_mp(mp_id), 16.0)
        if any("error" in r for r in (al, imp, cmpd)):
            continue
        apf = cmpd["atoms_per_formula_unit"]              # 4 for Al3X
        d_e = imp["energy_eV_per_fu"] - (n - apf) * al["energy_eV_per_fu"] - cmpd["energy_eV_per_fu"]
        t = np.array(al["T_K"])
        d_f = np.array(imp["F_vib_eV_per_fu"]) - (n - apf) * np.array(al["F_vib_eV_per_fu"]) - np.array(cmpd["F_vib_eV_per_fu"])
        d_s = (np.array(imp["S_vib_J_per_mol_fu_K"]) - (n - apf) * np.array(al["S_vib_J_per_mol_fu_K"]) - np.array(cmpd["S_vib_J_per_mol_fu_K"])) / J_PER_EV / KB
        with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
            x_static = np.where(t > 0, np.exp(-d_e / (KB * np.maximum(t, 1e-9))), 0.0)
            x_vib = np.where(t > 0, np.exp(-(d_e + d_f) / (KB * np.maximum(t, 1e-9))), 0.0)
        result["solvus"][f"{solute}|{label}"] = {
            "dE_eV_per_solute": float(d_e),
            "T_K": t.tolist(),
            "dF_vib_eV_per_solute": d_f.tolist(),
            "dS_vib_kB_per_solute": d_s.tolist(),
            "x_static": x_static.tolist(),
            "x_with_vibrations": x_vib.tolist(),
        }
        out.write_text(json.dumps(result))
        i = int(np.argmin(abs(t - 900)))
        print(f"   {solute} vs {label}: dE={d_e:+.3f} eV  dS_vib(900K)={d_s[i]:+.2f} kB  x(900K): static {x_static[i]:.2e}, with vibrations {x_vib[i]:.2e}", flush=True)


if __name__ == "__main__":
    main()
