"""Full-field (spectral/FFT) elastic homogenization of textured bcc-Fe polycrystals with DAMASK 3.1.

Checks the texture -> Young's modulus numbers from ../materials-models/ (Voigt/Reuss/Hill averages)
with a crystal-mechanics solver that resolves grain-to-grain stress redistribution.
Polycrystal: 100 Voronoi grains on a 32^3 periodic grid. Elastic only (Hooke, Rayne & Chandrasekhar
single-crystal constants). Load: uniaxial tension (lateral tractions zero) to 0.1 % strain along z
(axial = disk normal ND) or x (in-plane), one increment.
Run with the conda env that has DAMASK:  /tmp/damask-env/bin/python damask_texture_modulus.py
"""
import json
import os
import pathlib
import subprocess
import time

import numpy as np
import damask

HERE = pathlib.Path(__file__).resolve().parent
WORK = pathlib.Path("/tmp/damask-runs")
C11, C12, C44 = 231.4e9, 134.7e9, 116.4e9
N_GRAINS, CELLS = 100, [32, 32, 32]
SIGMA = 10.0  # degrees of Gaussian spread about the fibre

TEXTURES = {
    "random": lambda n, rng: damask.Rotation.from_random(shape=n, rng_seed=rng),
    "<111>||ND fibre (10 deg)": lambda n, rng: damask.Rotation.from_fiber_component(
        crystal=[np.degrees(np.arccos(1 / np.sqrt(3))), 45.0], sample=[0.0, 0.0], sigma=SIGMA, shape=n, degrees=True, rng_seed=rng),
    "<100>||ND fibre (10 deg)": lambda n, rng: damask.Rotation.from_fiber_component(
        crystal=[0.0, 0.0], sample=[0.0, 0.0], sigma=SIGMA, shape=n, degrees=True, rng_seed=rng),
}

LOADS = {
    "z": {"dot_F": [[0, 0, 0], [0, "x", 0], [0, 0, 1.0e-3]], "P": [["x", "x", "x"], ["x", 0, "x"], ["x", "x", "x"]], "i": 2},
    "x": {"dot_F": [[1.0e-3, 0, 0], [0, "x", 0], [0, 0, "x"]], "P": [["x", "x", "x"], ["x", 0, "x"], ["x", "x", 0]], "i": 0},
}
# the z-load leaves the xx component free with zero traction as well
LOADS["z"]["dot_F"][0][0] = "x"
LOADS["z"]["P"][0][0] = 0


def material(O):
    cfg = damask.ConfigMaterial()
    cfg["homogenization"]["SX"] = {"N_constituents": 1, "mechanical": {"type": "pass"}}
    cfg["phase"]["Fe"] = {"lattice": "cI",
                          "mechanical": {"output": ["F", "P"],
                                         "elastic": {"type": "Hooke", "C_11": C11, "C_12": C12, "C_44": C44}}}
    return cfg.material_add(O=O, phase="Fe", homogenization="SX")


def run_case(tex, load, seed=0):
    d = WORK / f"{tex.split()[0].replace('<','').replace('>','').replace('|','')}_{load}_s{seed}"
    d.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    seeds = damask.seeds.from_random(np.ones(3), N_GRAINS, CELLS, rng_seed=seed)
    grid = damask.GeomGrid.from_Voronoi_tessellation(CELLS, np.ones(3), seeds)
    O = TEXTURES[tex](N_GRAINS, seed + 1).as_quaternion()
    grid.save(d / "grid.vti")
    material(O).save(d / "material.yaml")
    L = LOADS[load]
    ld = damask.YAML(solver={"mechanical": "spectral_basic"},
                     loadstep=[{"boundary_conditions": {"mechanical": {"dot_F": L["dot_F"], "P": L["P"]}},
                                "discretization": {"t": 1.0, "N": 1}, "f_out": 1}])
    ld.save(d / "load.yaml")
    env = dict(os.environ, OMP_NUM_THREADS="2")
    t0 = time.time()
    p = subprocess.run(["/tmp/damask-env/bin/DAMASK_grid", "-g", "grid.vti", "-l", "load.yaml", "-m", "material.yaml"],
                       cwd=d, env=env, capture_output=True, text=True)
    dt = time.time() - t0
    if p.returncode != 0:
        raise RuntimeError(p.stdout[-3000:] + p.stderr[-2000:])
    r = damask.Result(str(d / "grid_load_material.hdf5")).view(increments=-1)
    F = r.get("F")
    P = r.get("P")
    i = L["i"]
    Fm, Pm = F.reshape(-1, 3, 3).mean(0), P.reshape(-1, 3, 3).mean(0)
    eps = Fm[i, i] - 1.0
    E = Pm[i, i] / eps / 1e9
    return {"texture": tex, "load_axis": load, "seed": seed, "E_GPa": float(E), "strain": float(eps),
            "mean_P_lateral_MPa": [float(Pm[j, j] / 1e6) for j in range(3) if j != i], "runtime_s": dt}


def main():
    out = []
    for tex in TEXTURES:
        for load in ["z", "x"]:
            for seed in [0, 1]:
                rec = run_case(tex, load, seed)
                print(json.dumps(rec), flush=True)
                out.append(rec)
    # compare with the Voigt/Reuss/Hill numbers from ../materials-models/
    ref = {}
    tf = HERE.parent / "materials-models" / "texture_modulus_results.json"
    if tf.exists():
        T = json.loads(tf.read_text())["Fe"]["textures"]
        key = {"random": "random", "<111>||ND fibre (10 deg)": "<111>||ND fibre (gamma), 10 deg spread",
               "<100>||ND fibre (10 deg)": "<100>||ND fibre (AM build dir.), 10 deg spread"}
        for tex, k in key.items():
            if k in T:
                ref[tex] = {ax: {b: T[k][b]["E_ND_axial" if ax == "z" else "E_RD"] for b in ("V", "R", "H")} for ax in ("z", "x")}
    summary = []
    for tex in TEXTURES:
        for ax in ["z", "x"]:
            Es = [o["E_GPa"] for o in out if o["texture"] == tex and o["load_axis"] == ax]
            row = {"texture": tex, "axis": "axial (ND)" if ax == "z" else "in-plane (RD)", "E_damask_mean": float(np.mean(Es)),
                   "E_damask_seeds": Es}
            if tex in ref:
                row.update({f"E_{b}": ref[tex][ax][b] for b in ("V", "R", "H")})
                row["damask_minus_hill_pct"] = 100 * (row["E_damask_mean"] / ref[tex][ax]["H"] - 1)
            summary.append(row)
    (HERE / "damask_results.json").write_text(json.dumps({"runs": out, "summary": summary,
                                                          "setup": {"grains": N_GRAINS, "cells": CELLS, "sigma_deg": SIGMA,
                                                                    "C_GPa": [C11 / 1e9, C12 / 1e9, C44 / 1e9],
                                                                    "damask_version": damask.__version__}}, indent=2) + "\n")
    for s in summary:
        print(s)


if __name__ == "__main__":
    main()
