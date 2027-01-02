#!/usr/bin/env python3
"""Heap-scale check (issue 501): does the column-collapse angle depend on the column's size?

The calibration's heap is a column 32 D50 tall (1.3 mm for AlSi10Mg); literature angles of repose come from heaps
tens of mm tall, where gravity outweighs cohesion more. Four fixed sets (posterior median, low and high friction at
the same w, and the median's friction without cohesion) run at 1x (one run, K = 4) and at 2x the column size
(one set per run). The cohesive steepening is angle(set) - angle(cohesionless set) at each scale.
Usage (from the work folder): python code/heapscale.py --powder alsi10mg_ref --E 1e6 --tasks tasks.txt
"""
import argparse, json, os

ap = argparse.ArgumentParser()
ap.add_argument("--powder", default="alsi10mg_ref")
ap.add_argument("--E", type=float, default=1e6)
ap.add_argument("--w", type=float, default=5.7e-4)
ap.add_argument("--tasks", default="tasks.txt")
ap.add_argument("--root", default="sims/cal")
a = ap.parse_args()
SETS = [("median", a.w, 0.38, 0.39, 0.085, 0.47), ("low_friction", a.w, 0.25, 0.25, 0.02, 0.47),
        ("high_friction", a.w, 0.55, 0.55, 0.19, 0.47), ("median_cohesionless", 1e-5, 0.38, 0.39, 0.085, 0.47)]


def to_set(w, mpp, mpw, mur, e):
    return {"w_pp": w, "w_pw": w, "mu_pp": mpp, "mu_pw": mpw, "mur_pp": mur, "mur_pw": mur, "e_pp": e, "e_pw": e}


tag = f"{a.E / 1e6:g}M" if a.E < 1e9 else f"{a.E / 1e9:g}G"
d = os.path.join(a.root, a.powder, f"heap_E{tag}_scale")
os.makedirs(d, exist_ok=True)
base = {"mode": "bulk", "test": "heap", "psd": f"psd/{a.powder}.json", "E": a.E, "nu": 0.33, "rho": 2670.0, "seed": 1,
        "verbosity": "WARNING", "campaign": "heapscale", "powder": a.powder, "test_name": "heap",
        "set_labels": [s[0] for s in SETS]}
lines = []
c = dict(base, geom={"R_d50": 16, "H_d50": 32}, t_scale=1.0, sets=[to_set(*s[1:]) for s in SETS], scale=1)
fn = os.path.join(d, "x1.json"); json.dump(c, open(fn, "w"), indent=1); lines.append(f"{fn} {fn[:-5]}")
for i, s in enumerate(SETS):
    c = dict(base, geom={"R_d50": 32, "H_d50": 64}, t_scale=1.5, sets=[to_set(*s[1:])], scale=2, set_labels=[s[0]])
    fn = os.path.join(d, f"x2_{s[0]}.json"); json.dump(c, open(fn, "w"), indent=1); lines.append(f"{fn} {fn[:-5]}")
with open(a.tasks, "a") as f:
    for l in lines:
        f.write(l + "\n")
print("appended", [l.split()[1] for l in lines])
