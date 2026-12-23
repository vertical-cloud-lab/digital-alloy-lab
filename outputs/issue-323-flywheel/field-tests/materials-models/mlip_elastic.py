#!/usr/bin/env python
"""Issue #323, task 1: single-crystal elastic constants from universal ML interatomic potentials.

Models: MACE-MP-0 "medium" (2023-12-03-mace-128-L1_epoch-199.model), MACE-MPA-0 "medium-mpa-0",
and CHGNet 0.3.0 (default weights shipped with chgnet 0.4.2).

Method: relax the cell (FixSymmetry + FrechetCellFilter), then apply the six Voigt strains at
-0.5, -0.25, +0.25, +0.5 % (engineering shear), relax ions at fixed cell where the cell has internal
degrees of freedom, and take C_ij = d sigma_i / d e_j from a linear fit of the stress.
Polycrystal Voigt-Reuss-Hill moduli come from pymatgen's ElasticTensor.

Usage:  OMP_NUM_THREADS=2 python mlip_elastic.py [--models mace-medium,mace-mpa,chgnet] [--alloys]
Writes mlip_elastic_results.json next to this script.
"""
import argparse
import json
import os
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np  # noqa: E402
import torch  # noqa: E402

torch.set_num_threads(int(os.environ["OMP_NUM_THREADS"]))

from ase import Atoms  # noqa: E402
from ase.build import bulk  # noqa: E402
from ase.constraints import FixSymmetry  # noqa: E402
from ase.filters import FrechetCellFilter  # noqa: E402
from ase.optimize import BFGS  # noqa: E402
from ase.units import GPa  # noqa: E402
from pymatgen.analysis.elasticity import ElasticTensor  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "mlip_elastic_results.json"
STRAINS = [-0.005, -0.0025, 0.0025, 0.005]

# Experimental room-temperature single-crystal constants (GPa) and densities (g/cm3).
EXP = {
    "Fe": {"C11": 231.4, "C12": 134.7, "C44": 116.4, "rho": 7.874, "sym": "cubic",
           "ref": "Rayne & Chandrasekhar, Phys. Rev. 122, 1714 (1961)"},
    "Ni": {"C11": 246.5, "C12": 147.3, "C44": 124.7, "rho": 8.908, "sym": "cubic",
           "ref": "Alers, Neighbours & Sato, J. Phys. Chem. Solids 13, 40 (1960)"},
    "Al": {"C11": 108.2, "C12": 61.3, "C44": 28.5, "rho": 2.699, "sym": "cubic",
           "ref": "RT values as tabulated by Kittel / Simmons & Wang (1971)"},
    "Ti": {"C11": 162.4, "C12": 92.0, "C13": 69.0, "C33": 180.7, "C44": 46.7, "rho": 4.506,
           "sym": "hex", "ref": "Fisher & Renken, Phys. Rev. 135, A482 (1964)"},
    "TiB2": {"C11": 660.0, "C12": 48.0, "C13": 93.0, "C33": 432.0, "C44": 260.0, "rho": 4.52,
             "sym": "hex", "ref": "Spoor et al., Appl. Phys. Lett. 70, 1959 (1997)"},
}
EXP_LATT = {"Fe": (2.8665, None), "Ni": (3.524, None), "Al": (4.0495, None),
            "Ti": (2.9508, 4.6855), "TiB2": (3.029, 3.229)}  # approx. RT handbook values, Angstrom


def voigt_full(d):
    """6x6 Voigt matrix from a dict of independent constants."""
    C = np.zeros((6, 6))
    if d["sym"] == "cubic":
        C[0, 0] = C[1, 1] = C[2, 2] = d["C11"]
        C[0, 1] = C[0, 2] = C[1, 2] = d["C12"]
        C[3, 3] = C[4, 4] = C[5, 5] = d["C44"]
    else:
        C[0, 0] = C[1, 1] = d["C11"]
        C[2, 2] = d["C33"]
        C[0, 1] = d["C12"]
        C[0, 2] = C[1, 2] = d["C13"]
        C[3, 3] = C[4, 4] = d["C44"]
        C[5, 5] = 0.5 * (d["C11"] - d["C12"])
    return C + np.triu(C, 1).T


def independent(C, sym):
    """Symmetry-averaged independent constants from a full 6x6 matrix."""
    if sym == "cubic":
        return {"C11": float(np.mean([C[0, 0], C[1, 1], C[2, 2]])),
                "C12": float(np.mean([C[0, 1], C[0, 2], C[1, 2]])),
                "C44": float(np.mean([C[3, 3], C[4, 4], C[5, 5]]))}
    return {"C11": float(np.mean([C[0, 0], C[1, 1]])), "C12": float(C[0, 1]),
            "C13": float(np.mean([C[0, 2], C[1, 2]])), "C33": float(C[2, 2]),
            "C44": float(np.mean([C[3, 3], C[4, 4]])), "C66": float(C[5, 5])}


def vrh(C, rho):
    et = ElasticTensor.from_voigt(C)
    k, g = float(et.k_vrh), float(et.g_vrh)
    E = 9 * k * g / (3 * k + g)
    return {"K_VRH": k, "G_VRH": g, "E_VRH": E, "nu_VRH": (3 * k - 2 * g) / (2 * (3 * k + g)),
            "K_V": float(et.k_voigt), "K_R": float(et.k_reuss), "G_V": float(et.g_voigt),
            "G_R": float(et.g_reuss), "rho": rho, "E_over_rho_MJ_per_kg": E / rho}


def structures():
    s = {"Fe": bulk("Fe", "bcc", a=2.85), "Ni": bulk("Ni", "fcc", a=3.52),
         "Al": bulk("Al", "fcc", a=4.04), "Ti": bulk("Ti", "hcp", a=2.94, c=4.65)}
    a, c = 3.03, 3.23
    cell = [[a, 0, 0], [-a / 2, a * np.sqrt(3) / 2, 0], [0, 0, c]]
    s["TiB2"] = Atoms("TiB2", scaled_positions=[[0, 0, 0], [1 / 3, 2 / 3, 0.5], [2 / 3, 1 / 3, 0.5]],
                      cell=cell, pbc=True)
    return s


def get_calc(name):
    if name.startswith("mace"):
        from mace.calculators import mace_mp
        model = {"mace-medium": "medium", "mace-mpa": "medium-mpa-0", "mace-omat": "medium-omat-0"}[name]
        return mace_mp(model=model, default_dtype="float64", device="cpu")
    from chgnet.model import CHGNet
    from chgnet.model.dynamics import CHGNetCalculator
    return CHGNetCalculator(model=CHGNet.load(), use_device="cpu")


def relax_cell(atoms, calc, fmax=1e-4, steps=400, symmetry=True):
    atoms.calc = calc
    if symmetry:
        atoms.set_constraint(FixSymmetry(atoms))
    opt = BFGS(FrechetCellFilter(atoms), logfile=None)
    opt.run(fmax=fmax, steps=steps)
    atoms.set_constraint()
    return atoms, opt.nsteps


def strain_matrix(j, d):
    e = np.zeros(6)
    e[j] = d
    return np.array([[e[0], e[5] / 2, e[4] / 2], [e[5] / 2, e[1], e[3] / 2], [e[4] / 2, e[3] / 2, e[2]]])


def elastic_tensor(atoms0, calc, strains=STRAINS, relax_ions=False, fmax=1e-3, steps=200):
    cell0 = atoms0.get_cell().array
    C = np.zeros((6, 6))
    for j in range(6):
        sig = []
        for d in strains:
            a = atoms0.copy()
            a.calc = calc
            F = np.eye(3) + strain_matrix(j, d)
            a.set_cell(cell0 @ F.T, scale_atoms=True)
            if relax_ions:
                BFGS(a, logfile=None).run(fmax=fmax, steps=steps)
            sig.append(a.get_stress(voigt=True) / GPa)
        C[:, j] = np.polyfit(np.array(strains), np.array(sig), 1)[0]
    return 0.5 * (C + C.T)


def run_elements(model):
    calc = get_calc(model)
    res = {}
    for name, at in structures().items():
        t0 = time.time()
        at, nsteps = relax_cell(at, calc)
        stress0 = (at.get_stress(voigt=True) / GPa).tolist()
        mag = None
        if "magmoms" in calc.results:
            mag = [round(float(x), 3) for x in np.ravel(calc.results["magmoms"])]
        relax_ions = len(at) > 1
        C = elastic_tensor(at, calc, relax_ions=relax_ions)
        sym = EXP[name]["sym"]
        rho = float(at.get_masses().sum() * 1.66053906660 / at.get_volume())  # g/cm3
        cellpar = at.cell.cellpar()
        out = {"C_voigt": C.round(2).tolist(), "independent": independent(C, sym), "vrh": vrh(C, rho),
               "a": float(cellpar[0]), "c": float(cellpar[2]) if sym == "hex" else None,
               "residual_stress_GPa": stress0, "relax_steps": nsteps, "magmoms": mag,
               "seconds": round(time.time() - t0, 1)}
        res[name] = out
        print(model, name, {k: round(v, 1) for k, v in out["independent"].items()},
              "E_VRH=%.1f" % out["vrh"]["E_VRH"], "a=%.4f" % out["a"], "mag", mag,
              "t=%.0fs" % out["seconds"], flush=True)
    return res, calc


def random_bcc_alloy(solute, n_solute, seed, reps=3, a=2.84):
    at = bulk("Fe", "bcc", a=a, cubic=True).repeat((reps, reps, reps))
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(at), n_solute, replace=False)
    sym = at.get_chemical_symbols()
    for i in idx:
        sym[i] = solute
    at.set_chemical_symbols(sym)
    return at


def run_alloys(model, calc):
    """Cubic-averaged constants of random bcc Fe-X supercells (54 atoms), +-0.5 % strains only."""
    cases = [("Fe", "Fe", 0, 0), ("Fe-9.3Ni (seed 1)", "Ni", 5, 1), ("Fe-9.3Ni (seed 2)", "Ni", 5, 2),
             ("Fe-9.3Co (seed 1)", "Co", 5, 1)]
    res = {}
    for label, sol, n, seed in cases:
        t0 = time.time()
        at = random_bcc_alloy(sol, n, seed)
        at, nsteps = relax_cell(at, calc, fmax=2e-3, steps=300, symmetry=False)
        C = elastic_tensor(at, calc, strains=[-0.005, 0.005], relax_ions=n > 0, fmax=3e-3, steps=150)
        rho = float(at.get_masses().sum() * 1.66053906660 / at.get_volume())
        out = {"x_at": n / len(at), "independent": independent(C, "cubic"), "vrh": vrh(C, rho),
               "a_eff": float((at.get_volume() / (len(at) / 2)) ** (1 / 3)),
               "C_voigt": C.round(2).tolist(), "seconds": round(time.time() - t0, 1)}
        if "magmoms" in calc.results:
            out["mean_magmom"] = float(np.mean(np.abs(calc.results["magmoms"])))
        res[label] = out
        print(model, label, {k: round(v, 1) for k, v in out["independent"].items()},
              "E_VRH=%.1f" % out["vrh"]["E_VRH"], "t=%.0fs" % out["seconds"], flush=True)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="mace-medium,chgnet,mace-mpa")
    ap.add_argument("--alloys", action="store_true")
    args = ap.parse_args()
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    data["experiment"] = {k: {**v, "vrh": vrh(voigt_full(v), v["rho"])} for k, v in EXP.items()}
    data["experiment_lattice_A"] = EXP_LATT
    for m in args.models.split(","):
        t0 = time.time()
        el, calc = run_elements(m)
        data.setdefault(m, {})["elements"] = el
        OUT.write_text(json.dumps(data, indent=1))
        if args.alloys:
            data[m]["alloys"] = run_alloys(m, calc)
            OUT.write_text(json.dumps(data, indent=1))
        print("== %s done in %.0f s" % (m, time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
