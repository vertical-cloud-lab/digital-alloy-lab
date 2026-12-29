"""Finding F3, a second way: how well does a focus ladder locate the focus?

Own check for the Dec 26 audit (optics-melt). Each rung is a line whose width follows the beam's size at that height,
w(z) = w0 * sqrt(1 + ((z - z0) / zR)^2), read under a microscope with a random error. The focus z0 is found by least
squares over the rungs (w0 and z0 free, zR fixed by the optics). Monte Carlo over the reading error gives the spread of
the z0 that comes out. Two ladders: the committed one (-1 to +1 mm in 0.5 mm steps, PR 508's focus_ladder and PR 505's
task A9) and the one this audit proposes (-8 to +8 mm in 1 mm steps).

The mark on anodized aluminum is not the beam's 1/e2 width, so the model is also run with a threshold mark: a line is
as wide as the part of the Gaussian whose peak-normalized fluence exceeds a threshold, which first widens and then
vanishes with defocus. The conclusion does not depend on which model is used.

Run:  python ladder_resolution.py
"""
import json
import math
import pathlib

import numpy as np

LAM, M2, F, D = 1.07e-3, 1.1, 254.4, 5.0                 # mm
W0 = 2 * M2 * LAM * F / (math.pi * D) * 1e3              # 1/e2 radius at focus, um  (38.1)
ZR = math.pi * (W0 * 1e-3) ** 2 / (M2 * LAM)             # Rayleigh range, mm        (3.88)
RNG = np.random.default_rng(20261229)


def width_beam(z, z0, scale=1.0):
    """Line width that scales with the beam's diameter (um)."""
    return scale * 2 * W0 * np.sqrt(1 + ((z - z0) / ZR) ** 2)


def width_threshold(z, z0, ratio=4.0):
    """Width of the part of a Gaussian line above a fluence threshold (um). ratio = peak line fluence at focus over the
    threshold. Line fluence at the center scales as 1/w, so off focus the ratio falls as w0/w and the mark vanishes
    when it reaches 1."""
    w = W0 * np.sqrt(1 + ((z - z0) / ZR) ** 2)
    r = ratio * W0 / w
    return np.where(r > 1, 2 * w * np.sqrt(np.maximum(np.log(np.maximum(r, 1.0)), 0) / 2), 0.0)


def fit_z0(z, y, model):
    """Brute-force least squares for z0 on a fine grid, with the model's free scale fitted in closed form."""
    best, zbest = None, None
    for z0 in np.arange(-12.0, 12.0001, 0.05):
        m = model(z, z0)
        if not np.any(m > 0):
            continue
        a = float(m @ y) / float(m @ m)                   # best scale
        r = float(((y - a * m) ** 2).sum())
        if best is None or r < best:
            best, zbest = r, z0
    return zbest


def spread(z, model, sigma_um, z0_true=0.0, n=400):
    out = []
    truth = model(z, z0_true)
    for _ in range(n):
        y = truth + RNG.normal(0.0, sigma_um, len(z))
        out.append(fit_z0(z, y, model))
    out = np.array(out)
    return float(out.std()), float(np.percentile(np.abs(out - z0_true), 95))


ladders = {"committed: -1 to +1 mm in 0.5 mm steps (5 lines)": np.arange(-1.0, 1.001, 0.5),
           "proposed: -8 to +8 mm in 1 mm steps (17 lines)": np.arange(-8.0, 8.001, 1.0),
           "shorter: -6 to +6 mm in 2 mm steps (7 lines)": np.arange(-6.0, 6.001, 2.0)}
res = dict(w0_um=W0, zR_mm=ZR, cases={})
print(f"spot radius {W0:.1f} um, Rayleigh range {ZR:.2f} mm")
print(f"width change over the committed ladder: {100 * (math.sqrt(1 + (1 / ZR) ** 2) - 1):.1f} % ({2 * W0 * (math.sqrt(1 + (1 / ZR) ** 2) - 1):.1f} um)")
for name, z in ladders.items():
    for mname, model in (("beam-width mark", width_beam), ("threshold mark, peak 4x threshold", width_threshold)):
        for sig in (3.0, 5.0, 10.0):
            for z0t in (0.0, 3.0):
                s, p95 = spread(z, model, sig, z0t)
                res["cases"][f"{name} | {mname} | reading error {sig:g} um | true focus {z0t:g} mm"] = dict(
                    std_mm=round(s, 2), p95_mm=round(p95, 2))
                print(f"{name:52s} {mname:34s} +-{sig:4.1f} um, focus at {z0t:3.1f} mm: found to +-{s:5.2f} mm (1 sigma), "
                      f"95 % within {p95:5.2f} mm")
pathlib.Path(__file__).with_name("out").mkdir(exist_ok=True)
pathlib.Path(__file__).with_name("out").joinpath("ladder_resolution.json").write_text(json.dumps(res, indent=1))
