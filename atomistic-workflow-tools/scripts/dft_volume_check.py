"""Does relaxing the volume change the DFT gap between L1_2 and D0_23 Al3Zr?

Repeats the GPAW static calculations of dft_al3zr_gap.py at lattices scaled by
a few per cent (same shape and internal coordinates), fits a parabola to each
structure's energy against volume, and compares the gap at the two minima with
the gap at the Materials Project geometries.

Usage: python dft_volume_check.py --ref mp_reference.json --gpaw-env ENV --workdir DIR
           --kdens 6 --scales 0.99 1.0 1.01 -o results/dft_gpaw_volume_check.json
"""
import argparse
import json
import warnings

warnings.filterwarnings("ignore")

import numpy as np  # noqa: E402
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
    p.add_argument("--ecut", type=float, default=500.0)
    p.add_argument("--kdens", type=float, default=6.0)
    p.add_argument("--scales", type=float, nargs="+", default=[0.99, 1.0, 1.01])
    p.add_argument("--nproc", type=int, default=2)
    p.add_argument("-o", "--output", required=True)
    args = p.parse_args()

    ref = {e["mp_id"]: e for e in json.load(open(args.ref))}
    jobs, meta = [], []
    for label, mp_id in PHASES.items():
        e = ref[mp_id]
        s0 = Structure(Lattice(e["lattice"]), e["species"], e["cart_coords"], coords_are_cartesian=True)
        s0 = SpacegroupAnalyzer(s0, symprec=0.01).get_primitive_standard_structure()
        for scale in args.scales:
            s = s0.copy()
            s.scale_lattice(s0.volume * scale**3)
            # the unscaled case reuses the file written by dft_al3zr_gap.py
            tag = label if abs(scale - 1) < 1e-9 else f"{label}_scale{scale:.3f}"
            jobs.append(gpaw_static(tag, s.as_dict(), args.ecut, args.kdens, args.gpaw_env, args.workdir, args.nproc))
            meta.append((label, scale, s.volume / len(s)))
    responses = run_locally(Flow(jobs), create_folders=False, ensure_success=True, log=False)
    out = {"ecut_eV": args.ecut, "kpt_density": args.kdens, "phases": {}}
    for label in PHASES:
        pts = [(v, responses[j.uuid][1].output["energy_per_atom_eV"], sc) for j, (lab, sc, v) in zip(jobs, meta) if lab == label]
        vol = np.array([x[0] for x in pts]); en = np.array([x[1] for x in pts])
        a, b, c = np.polyfit(vol, en, 2)
        v_min = -b / (2 * a)
        e_min = c - b * b / (4 * a)
        e_mp = next(x[1] for x in pts if abs(x[2] - 1) < 1e-9)
        out["phases"][label] = {
            "points": [{"scale": sc, "volume_A3_per_atom": v, "energy_per_atom_eV": e} for v, e, sc in pts],
            "energy_at_mp_geometry_eV": e_mp,
            "energy_at_fitted_minimum_eV": float(e_min),
            "fitted_volume_A3_per_atom": float(v_min),
            "mp_volume_A3_per_atom": next(x[0] for x in pts if abs(x[2] - 1) < 1e-9),
            "lowering_meV_per_atom": round(1000 * (e_mp - float(e_min)), 2),
        }
    ph = out["phases"]
    out["gap_at_mp_geometries_meV_per_atom"] = round(1000 * (ph["Al3Zr_L12"]["energy_at_mp_geometry_eV"] - ph["Al3Zr_D023"]["energy_at_mp_geometry_eV"]), 2)
    out["gap_at_fitted_volumes_meV_per_atom"] = round(1000 * (ph["Al3Zr_L12"]["energy_at_fitted_minimum_eV"] - ph["Al3Zr_D023"]["energy_at_fitted_minimum_eV"]), 2)
    json.dump(out, open(args.output, "w"), indent=1)
    for label, d in ph.items():
        print(f"{label}: volume {d['mp_volume_A3_per_atom']:.3f} -> {d['fitted_volume_A3_per_atom']:.3f} A3/atom, energy lowered by {d['lowering_meV_per_atom']} meV/atom")
    print("gap at MP geometries:", out["gap_at_mp_geometries_meV_per_atom"], "| at fitted volumes:", out["gap_at_fitted_volumes_meV_per_atom"], "meV/atom")


if __name__ == "__main__":
    main()
