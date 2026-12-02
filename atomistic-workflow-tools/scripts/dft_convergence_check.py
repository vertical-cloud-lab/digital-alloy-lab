"""Does the DFT gap between L1_2 and D0_23 Al3Zr depend on the plane-wave cutoff or the smearing width?

Repeats the two GPAW static calculations of dft_al3zr_gap.py with one setting
changed at a time (same Materials Project geometries, same k-point density) and
reports how far the gap moves. The summary file is rewritten after every
setting, so a run that is stopped early keeps what finished.

Usage: python dft_convergence_check.py --ref mp_reference.json --gpaw-env ENV --workdir DIR
           --kdens 6 --test-ecut 600 --test-width 0.05 -o results/dft_gpaw_convergence_check.json
"""
import argparse
import json
import warnings

warnings.filterwarnings("ignore")

from jobflow import Flow, run_locally  # noqa: E402
from pymatgen.core import Lattice, Structure  # noqa: E402
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer  # noqa: E402

from dft_al3zr_gap import gpaw_static  # noqa: E402

PHASES = {"Al3Zr_L12": "mp-569775", "Al3Zr_D023": "mp-395"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ref", required=True)
    p.add_argument("--gpaw-env", required=True)
    p.add_argument("--workdir", required=True)
    p.add_argument("--ecut", type=float, default=500.0, help="reference cutoff, eV")
    p.add_argument("--width", type=float, default=0.1, help="reference smearing width, eV")
    p.add_argument("--kdens", type=float, default=6.0)
    p.add_argument("--test-ecut", type=float, nargs="*", default=[600.0])
    p.add_argument("--test-width", type=float, nargs="*", default=[0.05])
    p.add_argument("--nproc", type=int, default=2)
    p.add_argument("-o", "--output", required=True)
    args = p.parse_args()

    ref = {e["mp_id"]: e for e in json.load(open(args.ref))}
    structures = {}
    for label, mp_id in PHASES.items():
        e = ref[mp_id]
        s = Structure(Lattice(e["lattice"]), e["species"], e["cart_coords"], coords_are_cartesian=True)
        structures[label] = SpacegroupAnalyzer(s, symprec=0.01).get_primitive_standard_structure().as_dict()

    settings = [("reference", args.ecut, args.width)]
    settings += [(f"cutoff {e:.0f} eV", e, args.width) for e in args.test_ecut]
    settings += [(f"smearing width {w:g} eV", args.ecut, w) for w in args.test_width]
    out = {"kpt_density": args.kdens, "smearing": "Marzari-Vanderbilt", "geometries": "Materials Project", "settings": {}}
    for name, ecut, width in settings:
        jobs = [gpaw_static(label, s, ecut, args.kdens, args.gpaw_env, args.workdir, args.nproc, width) for label, s in structures.items()]
        responses = run_locally(Flow(jobs), create_folders=False, ensure_success=True, log=False)
        res = {r["label"]: r for r in (responses[j.uuid][1].output for j in jobs)}
        gap = 1000 * (res["Al3Zr_L12"]["energy_per_atom_eV"] - res["Al3Zr_D023"]["energy_per_atom_eV"])
        out["settings"][name] = {
            "ecut_eV": ecut,
            "smearing_width_eV": width,
            "energy_per_atom_eV": {k: v["energy_per_atom_eV"] for k, v in res.items()},
            "L1_2_minus_D0_23_meV_per_atom": round(gap, 2),
            "irreducible_kpts": {k: v["n_irreducible_kpts"] for k, v in res.items()},
            "seconds": {k: v["seconds"] for k, v in res.items()},
        }
        base = out["settings"]["reference"]["L1_2_minus_D0_23_meV_per_atom"]
        out["settings"][name]["change_from_reference_meV_per_atom"] = round(gap - base, 2)
        json.dump(out, open(args.output, "w"), indent=1)
        print(f"{name}: L1_2 - D0_23 = {gap:+.2f} meV/atom (change {gap - base:+.2f})", flush=True)


if __name__ == "__main__":
    main()
