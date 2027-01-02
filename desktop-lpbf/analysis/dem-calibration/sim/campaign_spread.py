#!/usr/bin/env python3
"""Spreading sensitivity campaign (issue 501): real-size 3D single-pass spreading with FT-1's cord, over an 8-parameter
space-filling design, for global sensitivity analysis (Sobol indices from Gaussian-process emulators).

Design: scrambled Sobol, 2^m points in 8 dimensions (seed 502), particle-particle and particle-wall parameters apart:
  w_pp, w_pw     log-uniform 1e-5 .. 5e-3 J/m^2   (JKR work of adhesion; w_pw also sets the powder-cord adhesion)
  mu_pp, mu_pw   uniform     0.1 .. 0.8
  mur_pp, mur_pw log-uniform 0.005 .. 0.32
  e_pp, e_pw     uniform     0.2 .. 0.8
Geometry (FT-1, defaults): a Ø3 mm silicone cord (E 3 MPa, nu 0.45, mu 0.8, e 0.3; real silicone, not softened)
sweeps a 5 mm x 1 mm lane at an 80 um gap at 40 mm/s, from a pile holding 2.5x the layer's volume at packing 0.5.
Side walls are frictionless. Outputs per set: layer packing, coverage, roughness, voids, size segregation, agglomerates.
Usage: python campaign_spread.py --powders alsi10mg_ref lo7ty1_m63 abc57t_m63 --E 50e6 [--m 7] [--noise-seeds 2]
"""
import argparse, json, os
from scipy.stats import qmc

BOUNDS = {"w_pp": (1e-5, 5e-3, "log"), "w_pw": (1e-5, 5e-3, "log"), "mu_pp": (0.1, 0.8, "lin"),
          "mu_pw": (0.1, 0.8, "lin"), "mur_pp": (0.005, 0.32, "log"), "mur_pw": (0.005, 0.32, "log"),
          "e_pp": (0.2, 0.8, "lin"), "e_pw": (0.2, 0.8, "lin")}
NAMES = list(BOUNDS)
GEOM = {"gap": 80e-6, "lane_W": 1.0e-3, "plate_L": 5.0e-3, "speed": 0.04, "tool_R": 1.5e-3, "dose_factor": 2.5,
        "pile_L": 0.8e-3, "overrun": 1.0e-3}
TOOL = {"E": 3e6, "nu": 0.45, "e": 0.3, "mu": 0.8, "w_factor": 1.0}


def etag(E):
    for v, t in ((1e9, "G"), (1e6, "M")):
        if E >= v:
            return f"{E / v:g}{t}"
    return f"{E:g}"


def design(m=7, seed=502):
    u = qmc.Sobol(d=len(NAMES), scramble=True, seed=seed).random_base2(m=m)
    pts = []
    for row in u:
        p = {}
        for x, k in zip(row, NAMES):
            lo, hi, kind = BOUNDS[k]
            p[k] = float(lo * (hi / lo) ** x) if kind == "log" else float(lo + (hi - lo) * x)
        pts.append(p)
    return u, pts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--powders", nargs="+", required=True)
    ap.add_argument("--E", nargs="+", type=float, default=[50e6])
    ap.add_argument("--K", type=int, default=4)
    ap.add_argument("--m", type=int, default=7)
    ap.add_argument("--noise-seeds", nargs="*", type=int, default=[2])
    ap.add_argument("--tasks", default="tasks.txt")
    ap.add_argument("--root", default="sims/spread")
    a = ap.parse_args()
    u, pts = design(a.m)
    os.makedirs(a.root, exist_ok=True)
    json.dump({"names": NAMES, "bounds": BOUNDS, "unit": u.tolist(), "points": pts, "seed": 502, "geom": GEOM,
               "tool": TOOL}, open(os.path.join(a.root, "design.json"), "w"), indent=1)
    lines = []
    for pw in a.powders:
        for E in a.E:
            d = os.path.join(a.root, pw, f"spread_E{etag(E)}")
            os.makedirs(d, exist_ok=True)
            groups = [(i, 1, list(range(i * a.K, (i + 1) * a.K))) for i in range(len(pts) // a.K)]
            for j, sd in enumerate(a.noise_seeds):
                groups.append((len(pts) // a.K + j, sd, list(range(a.K))))
            for gi, seed, ids in groups:
                cfg = {"mode": "spread", "geom": dict(GEOM), "tool": dict(TOOL), "t_scale": 1.0, "t_pile_max": 0.05,
                       "psd": f"psd/{pw}.json", "E": E, "nu": 0.33, "rho": 2670.0, "seed": seed, "verbosity": "WARNING",
                       "sets": [pts[i] for i in ids], "design_ids": ids, "campaign": "spread", "powder": pw,
                       "test_name": "spread"}
                fn = os.path.join(d, f"s{gi:02d}.json")
                json.dump(cfg, open(fn, "w"), indent=1)
                lines.append(f"{fn} {fn[:-5]}")
    with open(a.tasks, "a") as f:
        for l in lines:
            f.write(l + "\n")
    print(f"appended {len(lines)} tasks to {a.tasks}")


if __name__ == "__main__":
    main()
