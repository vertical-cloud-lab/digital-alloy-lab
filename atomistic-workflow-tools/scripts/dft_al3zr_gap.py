"""DFT (PBE) check of the Al3Zr polymorph energies with the open-source code GPAW.

Static calculations at the Materials Project (PBE-relaxed) geometries of D0_23,
L1_2 and D0_22 Al3Zr, fcc Al and hcp Zr. Each calculation is a jobflow job that
launches GPAW under mpiexec, the way a workflow engine calls any DFT code;
jobflow is the engine atomate2 is built on. atomate2 itself ships no GPAW
workflow.

Usage (in an environment with jobflow and pymatgen):
  python dft_al3zr_gap.py --ref mp_reference.json --gpaw-env /path/to/gpaw/env
         --ecut 500 --kdens 8 --workdir DIR -o results/dft_gpaw_al3zr.json
"""
import argparse
import json
import os
import pathlib
import subprocess
import warnings

warnings.filterwarnings("ignore")

from jobflow import Flow, job, run_locally  # noqa: E402
from pymatgen.core import Lattice, Structure  # noqa: E402
from pymatgen.io.ase import AseAtomsAdaptor  # noqa: E402
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer  # noqa: E402

PHASES = {
    "Al3Zr_D023": "mp-395",
    "Al3Zr_L12": "mp-569775",
    "Al3Zr_D022": "mp-1065309",
    "Al_fcc": "mp-134",
    "Zr_hcp": "mp-131",
}
HERE = pathlib.Path(__file__).resolve().parent


@job
def gpaw_static(label: str, structure: dict, ecut: float, kdens: float, gpaw_env: str, workdir: str, nproc: int,
                width: float = 0.1) -> dict:
    """Run one GPAW static calculation as an external program and return its result."""
    from ase.io import write

    wd = pathlib.Path(workdir).resolve()  # GPAW runs with cwd=wd, so every path must be absolute
    wd.mkdir(parents=True, exist_ok=True)
    tag = f"{label}_ecut{ecut:.0f}_k{kdens:g}" + ("" if abs(width - 0.1) < 1e-9 else f"_w{width:g}")
    atoms = AseAtomsAdaptor.get_atoms(Structure.from_dict(structure))
    write(wd / f"{tag}.traj", atoms)
    out = wd / f"{tag}.json"
    if not out.exists():
        subprocess.run(
            # GPAW 26 only enables MPI when started as `gpaw python`
            [f"{gpaw_env}/bin/mpiexec", "-n", str(nproc), f"{gpaw_env}/bin/gpaw", "python", str(HERE / "gpaw_static.py"),
             str(wd / f"{tag}.traj"), str(ecut), str(kdens), str(out), str(width)],
            check=True, capture_output=True, cwd=wd, timeout=1500,
            env={**os.environ, "PATH": f"{gpaw_env}/bin:" + os.environ["PATH"], "OMP_NUM_THREADS": "1"},
        )
    result = json.loads(out.read_text())
    result["label"] = label
    result.setdefault("smearing_width_eV", 0.1)  # files written before the width became an argument
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ref", required=True)
    p.add_argument("--gpaw-env", required=True)
    p.add_argument("--ecut", type=float, nargs="+", default=[500.0])
    p.add_argument("--kdens", type=float, nargs="+", default=[8.0])
    p.add_argument("--workdir", required=True)
    p.add_argument("--nproc", type=int, default=2)
    p.add_argument("--extra", nargs="*", default=[], help="more label:mp-id structures; energies per atom are stored under 'extra'")
    p.add_argument("-o", "--output", required=True)
    args = p.parse_args()

    ref = {e["mp_id"]: e for e in json.load(open(args.ref))}
    jobs = []
    for ecut, kdens in zip(args.ecut, args.kdens):
        for label, mp_id in PHASES.items():
            e = ref[mp_id]
            s = Structure(Lattice(e["lattice"]), e["species"], e["cart_coords"], coords_are_cartesian=True)
            s = SpacegroupAnalyzer(s, symprec=0.01).get_primitive_standard_structure()
            jobs.append(gpaw_static(label, s.as_dict(), ecut, kdens, args.gpaw_env, args.workdir, args.nproc))
    extra = dict(item.split(":") for item in args.extra)
    for ecut, kdens in zip(args.ecut, args.kdens):
        for label, mp_id in extra.items():
            e = ref[mp_id]
            s = Structure(Lattice(e["lattice"]), e["species"], e["cart_coords"], coords_are_cartesian=True)
            s = SpacegroupAnalyzer(s, symprec=0.01).get_primitive_standard_structure()
            jobs.append(gpaw_static(label, s.as_dict(), ecut, kdens, args.gpaw_env, args.workdir, args.nproc))
    responses = run_locally(Flow(jobs), create_folders=False, ensure_success=True, log=False)
    results = [responses[j.uuid][1].output for j in jobs]

    summary = {"settings": "GPAW, plane waves, PBE, Marzari-Vanderbilt smearing 0.1 eV, Materials Project geometries", "runs": {}}
    for ecut, kdens in zip(args.ecut, args.kdens):
        e = {r["label"]: r for r in results if r["ecut_eV"] == ecut and r["kpt_density"] == kdens}
        ea = {k: v["energy_per_atom_eV"] for k, v in e.items()}
        ef = lambda k: ea[k] - 0.75 * ea["Al_fcc"] - 0.25 * ea["Zr_hcp"]
        key = f"ecut {ecut:.0f} eV, k-point density {kdens:g} per inverse Angstrom"
        summary["runs"][key] = {
            "L1_2_minus_D0_23_meV_per_atom": round(1000 * (ea["Al3Zr_L12"] - ea["Al3Zr_D023"]), 2),
            "D0_22_minus_D0_23_meV_per_atom": round(1000 * (ea["Al3Zr_D022"] - ea["Al3Zr_D023"]), 2),
            "formation_energy_D0_23_meV_per_atom": round(1000 * ef("Al3Zr_D023"), 1),
            "formation_energy_L1_2_meV_per_atom": round(1000 * ef("Al3Zr_L12"), 1),
            "bz_kpts": {k: v["n_bz_kpts"] for k, v in e.items()},
            "irreducible_kpts": {k: v["n_irreducible_kpts"] for k, v in e.items()},
            "seconds": {k: v["seconds"] for k, v in e.items()},
        }
        if extra:
            summary["runs"][key]["energy_per_atom_eV"] = {k: round(v, 5) for k, v in ea.items()}
            summary["runs"][key]["seconds"] = {k: v["seconds"] for k, v in e.items()}
        r = summary["runs"][key]
        print(f"{key}: L1_2 - D0_23 = {r['L1_2_minus_D0_23_meV_per_atom']:+.1f}, D0_22 - D0_23 = {r['D0_22_minus_D0_23_meV_per_atom']:+.1f} meV/atom; "
              f"formation energy of D0_23 = {r['formation_energy_D0_23_meV_per_atom']:.0f} meV/atom; seconds {r['seconds']}")
    json.dump(summary, open(args.output, "w"), indent=1)


if __name__ == "__main__":
    main()
