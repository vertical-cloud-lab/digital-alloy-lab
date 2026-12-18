#!/usr/bin/env python3
"""Calibration campaign (issue 501): one config per GPU simulation (K parameter sets each), appended to tasks.txt.

Space-filling design: scrambled Sobol, 2^m points in 5 dimensions (seed 501), shared by every powder, test and
stiffness, so that the responses of different powders are compared at the same parameter points:
  w   = w_pp = w_pw          log-uniform 1e-5 .. 5e-3 J/m^2   (JKR work of adhesion, w = 2*gamma)
  mu_pp                      uniform     0.1 .. 0.8           (particle-particle sliding friction)
  mu_pw                      uniform     0.1 .. 0.8           (particle-wall sliding friction)
  mur = mur_pp = mur_pw      log-uniform 0.005 .. 0.32        (rolling resistance, type A)
  e   = e_pp = e_pw          uniform     0.2 .. 0.8           (restitution)
Tests (real particle size, every particle at its own diameter from psd/<powder>.json):
  pack  cup R 12 d50, fill 20 d50: poured packing, then 20 taps (100 Hz, Gamma 3) in chunks of 5 -> tapped packing
  heap  column R 16 d50, H 32 d50: poured packing, then the wall is removed (column collapse) -> flank angle
Ladder (--ladder): four fixed parameter sets at several stiffnesses (the stiffness and time-step study).
Usage: python campaign_cal.py --powders alsi10mg_ref --tests pack heap --E 50e6 1e6 [--noise-seeds 2 3] [--ladder]
Writes sims/cal/<powder>/<test>_E<tag>/s<NN>.json and appends "<cfg> <outdir>" lines to tasks.txt.
"""
import argparse, json, math, os
import numpy as np
from scipy.stats import qmc

BOUNDS = {"w": (1e-5, 5e-3, "log"), "mu_pp": (0.1, 0.8, "lin"), "mu_pw": (0.1, 0.8, "lin"),
          "mur": (0.005, 0.32, "log"), "e": (0.2, 0.8, "lin")}
NAMES = list(BOUNDS)
LADDER = [  # (label, w, mu_pp, mu_pw, mur, e)
    ("v0_alsi10mg_point", 2e-4, 0.4, 0.4, 0.05, 0.5),
    ("v0_lab_lot_point", 1e-3, 0.5, 0.5, 0.2, 0.5),
    ("near_cohesionless", 1e-5, 0.3, 0.3, 0.02, 0.5),
    ("high_cohesion", 3e-3, 0.4, 0.4, 0.05, 0.5),
]
TESTS = {
    "pack": {"mode": "bulk", "test": "tap", "geom": {"R_d50": 12, "H_d50": 20}, "taps": 20, "tap_chunk": 5,
             "tap_freq": 100.0, "tap_gamma": 3.0, "t_scale": 1.0},
    "heap": {"mode": "bulk", "test": "heap", "geom": {"R_d50": 16, "H_d50": 32}, "t_scale": 1.0},
}


def etag(E):
    for v, t in ((1e9, "G"), (1e6, "M")):
        if E >= v:
            x = E / v
            return f"{x:g}{t}"
    return f"{E:g}"


def design(m=6, seed=501):
    u = qmc.Sobol(d=len(NAMES), scramble=True, seed=seed).random_base2(m=m)
    pts = []
    for row in u:
        p = {}
        for x, k in zip(row, NAMES):
            lo, hi, kind = BOUNDS[k]
            p[k] = float(lo * (hi / lo) ** x) if kind == "log" else float(lo + (hi - lo) * x)
        pts.append(p)
    return u, pts


def to_set(p):
    return {"w_pp": p["w"], "w_pw": p["w"], "mu_pp": p["mu_pp"], "mu_pw": p["mu_pw"], "mur_pp": p["mur"],
            "mur_pw": p["mur"], "e_pp": p["e"], "e_pw": p["e"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--powders", nargs="+", required=True)
    ap.add_argument("--tests", nargs="+", default=["pack", "heap"])
    ap.add_argument("--E", nargs="+", type=float, default=[50e6])
    ap.add_argument("--K", type=int, default=4)
    ap.add_argument("--m", type=int, default=6)
    ap.add_argument("--noise-seeds", nargs="*", type=int, default=[])
    ap.add_argument("--ladder", action="store_true", help="the four ladder sets instead of the design")
    ap.add_argument("--only-noise", action="store_true", help="append only the repeat-seed simulations")
    ap.add_argument("--tasks", default="tasks.txt")
    ap.add_argument("--root", default="sims/cal")
    a = ap.parse_args()
    u, pts = design(a.m)
    os.makedirs(a.root, exist_ok=True)
    json.dump({"names": NAMES, "bounds": BOUNDS, "unit": u.tolist(), "points": pts, "seed": 501,
               "ladder": LADDER}, open(os.path.join(a.root, "design.json"), "w"), indent=1)
    lines = []
    for pw in a.powders:
        for t in a.tests:
            for E in a.E:
                d = os.path.join(a.root, pw, f"{t}_E{etag(E)}" + ("_ladder" if a.ladder else ""))
                os.makedirs(d, exist_ok=True)
                if a.ladder:
                    groups = [(0, 1, [dict(zip(["w", "mu_pp", "mu_pw", "mur", "e"], L[1:])) for L in LADDER],
                               [L[0] for L in LADDER])]
                else:
                    groups = [] if a.only_noise else [(i, 1, pts[i * a.K:(i + 1) * a.K], list(range(i * a.K, (i + 1) * a.K)))
                                                      for i in range(len(pts) // a.K)]
                    for j, sd in enumerate(a.noise_seeds):
                        groups.append((len(pts) // a.K + j, sd, pts[:a.K], list(range(a.K))))
                for gi, seed, pset, ids in groups:
                    cfg = dict(TESTS[t])
                    cfg.update({"psd": f"psd/{pw}.json", "E": E, "nu": 0.33, "rho": 2670.0, "seed": seed,
                                "verbosity": "WARNING", "sets": [to_set(p) for p in pset], "design_ids": ids,
                                "campaign": "cal", "powder": pw, "test_name": t})
                    fn = os.path.join(d, f"s{gi:02d}.json")
                    json.dump(cfg, open(fn, "w"), indent=1)
                    lines.append(f"{fn} {fn[:-5]}")
    with open(a.tasks, "a") as f:
        for l in lines:
            f.write(l + "\n")
    print(f"appended {len(lines)} tasks to {a.tasks}")


if __name__ == "__main__":
    main()
