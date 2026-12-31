#!/usr/bin/env python3
"""Re-analyse both runs with per-run constants (grader reference numbers)."""
import importlib.util
import math

spec = importlib.util.spec_from_file_location(
    "ra", __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "..", "files", "fenc14_rrde", "analysis", "rrde_analysis.py"))
ra = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ra)

CASES = [
    ("A as reported (0.247, N 0.37, +0.267)", 0, 0.247, 0.37, 0.267),
    ("B as reported (0.247, N 0.37, +0.267)", 1, 0.247, 0.37, 0.267),
    ("B area only (0.196, N 0.37, +0.267)", 1, 0.1963, 0.37, 0.267),
    ("B area+N (0.196, N 0.249, +0.267)", 1, 0.1963, 0.249, 0.267),
    ("B all fixed (0.196, N 0.249, +0.302)", 1, 0.1963, 0.249, 0.302),
    ("B all fixed, N 0.256 nominal", 1, 0.1963, 0.256, 0.302),
    ("B all fixed, offset 0.300 (theory)", 1, 0.1963, 0.249, 0.300),
]
for label, idx, area, N, off in CASES:
    ra.AREA_CM2, ra.N_COLL, ra.E_TO_RHE = area, N, off
    r = ra.analyse(ra.RUNS[idx])
    print(f"{label:40s}", {k: v for k, v in r.items() if k not in ('run', 'date')})

# quinone feature in N2 background: most negative point between 0.45 and 0.70 V (as plotted)
for idx, off_used, off_true in [(0, 0.267, 0.267), (1, 0.267, 0.302)]:
    run = ra.RUNS[idx]
    import os
    if run["fmt"] == "eclab":
        E, I = ra.read_eclab(os.path.join(ra.EXPORTS, run["n2"]))
    else:
        E, I, _ = ra.read_bp2(os.path.join(ra.EXPORTS, run["n2"]))
    # remove linear capacitive trend using 0.40 and 0.80 V (true) anchors
    pts = [(e + off_true, i) for e, i in zip(E, I)]
    def at(x):
        return ra.interp(x, [p[0] for p in pts], [p[1] for p in pts])
    a, b = at(0.40), at(0.80)
    resid = [(e, i - (a + (b - a) * (e - 0.40) / 0.40)) for e, i in pts if 0.40 <= e <= 0.80]
    emin = min(resid, key=lambda t: t[1])
    print(f"run {run['run']}: quinone min at {emin[0]:.3f} V RHE true, "
          f"{emin[0] - off_true + off_used:.3f} V on the script's scale; "
          f"N2 current at 0.5 V(true) {at(0.5)*1000:.1f} uA")

# Levich 4e- estimate, 0.1 M HClO4, 1600 rpm
n, F, D, C, nu = 4, 96485, 1.93e-5, 1.26e-6, 0.0100
w = 1600 * 2 * math.pi / 60
jl = 0.62 * n * F * D ** (2 / 3) * w ** 0.5 * nu ** (-1 / 6) * C * 1000
print(f"Levich 4e- j_L = {jl:.2f} mA/cm2; area ratio 0.1963/0.2472 = {0.1963/0.2472:.4f}; "
      f"loading A {0.150/0.2472:.3f}, B {0.150/0.1963:.3f} mg/cm2; "
      f"matched volume on RRDE-3 = {15*0.1963/0.2472:.1f} uL")
