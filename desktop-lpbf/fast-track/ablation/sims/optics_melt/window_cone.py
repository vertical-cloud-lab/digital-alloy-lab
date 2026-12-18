#!/usr/bin/env python3
"""O3 geometry (issue 558): does the scan cone pass a O50.8 mm clear aperture at the window's height?

For bed points over the T3 plate (112 x 51 at (0, 8.5)) and the O40 bed (centered (0, 0)), with the lens axis at
(0, -30) as in the issue 451 tracer, the chief ray is traced from the bed (beamline.chief_angles, k 0.58 / 0.72 / 0.86)
and straight up to height z (air; the glass's lateral shift, 0.3-0.5 mm at the window, is added at the window).
The aperture needed at z is the smallest circle (center free) that holds every chief ray's crossing plus the beam's own
radius, 2 w(z) (the repo's clip rule, P['beam_clip_w']), w(z) = TH0 * z (far-field half-angle 9.83 mrad). Reported
for the real window's lower face (z 152.0), and at lower heights, where the cone is narrower. Fluence on the window:
the static peak irradiance 2P/(pi w^2) and the dwell fluence of one pass, sqrt(2/pi) P / (w u), with u the footprint's
speed on the window (the scan speed times the footprint's travel per mm of bed travel, measured here).
-> window_cone.json.   python window_cone.py [--out window_cone.json]
"""
import argparse
import json
import math
import os
import pathlib
import sys

import numpy as np
from scipy.optimize import minimize

SIM = os.environ.get("BR_SIM") or str(pathlib.Path(__file__).resolve().parents[4] /
                                      "analysis/optics/back-reflection/sim")
sys.path.insert(0, SIM)
import beamline as B  # noqa: E402

AP = 50.8


def enclosing(q):
    """Smallest enclosing circle of points q (n, 2): center and radius (Nelder-Mead on the max distance)."""
    c0 = (q.min(0) + q.max(0)) / 2
    f = lambda c: np.hypot(*(q - c).T).max()
    r = minimize(f, c0, method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-4))
    return r.x, float(r.fun)


def sets():
    xs = np.linspace(-56, 56, 29)
    ys = np.linspace(-17, 34, 14)
    X, Y = np.meshgrid(xs, ys)
    t3 = np.c_[X.ravel(), Y.ravel()]
    # the plate's perimeter and grid (the extremes decide); the bed: a disc of radius 20 about (0, 0)
    ang = np.linspace(0, 2 * math.pi, 73)[:-1]
    bed = [(r * math.cos(a), r * math.sin(a)) for r in (20.0, 10.0, 0.0) for a in ang]
    return {"T3 plate 112 x 51": t3, "O40 bed": np.array(bed)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="window_cone.json")
    a = ap.parse_args()
    res = {}
    for name, xy in sets().items():
        for k in (0.58, 0.72, 0.86):
            cfg = B.Config(k2=k)
            ca = B.chief_angles(cfg, xy)
            p, d = ca["p"], ca["d"]
            rows = []
            for z in (20.0, 50.0, 100.0, 152.025, 157.025):
                # the ray from the plate up to z: d points down toward the plate (d_z < 0), so go back along it
                t = (z - p[:, 2]) / d[:, 2]
                q = p[:, :2] + t[:, None] * d[:, :2]
                c, r = enclosing(q)
                w = B.TH0 * z
                rows.append(dict(z_mm=z, center=c.tolist(), chief_ray_radius_mm=r, beam_w_mm=w,
                                 needed_diameter_mm=2 * (r + 2 * w), diameter_chief_only_mm=2 * r,
                                 passes_O50_8=bool(2 * (r + 2 * w) <= AP), passes_chief_only=bool(2 * r <= AP)))
            # footprint speed on the window's lower face per unit bed travel: central differences along x and y
            z = 152.025
            fp = {}
            for lab, dxy in (("x", (0.5, 0.0)), ("y", (0.0, 0.5))):
                pts = np.array([[0.0, 8.5], [30.0, 8.5], [-30.0, 8.5], [0.0, 30.0], [0.0, -14.0]]) if name.startswith("T3") \
                    else np.array([[0.0, 0.0], [15.0, 0.0], [0.0, 15.0], [0.0, -15.0]])
                q = []
                for s in (+1, -1):
                    c2 = B.chief_angles(cfg, pts + s * np.array(dxy))
                    t = (z - c2["p"][:, 2]) / c2["d"][:, 2]
                    q.append(c2["p"][:, :2] + t[:, None] * c2["d"][:, :2])
                fp[lab] = (np.hypot(*((q[0] - q[1]) / 1.0).T) / 1.0).tolist()   # mm of footprint per 1 mm of bed (2 x 0.5)
            res[f"{name}, k {k}"] = dict(rows=rows, footprint_mm_per_mm=fp)
            r152 = rows[3]
            print(f"{name} k {k}: chief rays fill O{2 * r152['chief_ray_radius_mm']:.1f} at z 152, needs "
                  f"O{r152['needed_diameter_mm']:.1f} with the beam; footprint ratio x {np.round(fp['x'], 3)} "
                  f"y {np.round(fp['y'], 3)}", flush=True)
    # fluence on the window (255 W at the bed -> ~ 255/0.98 incident on the window's upper face; use 255 W and 400 W)
    flu = {}
    z = 152.025
    w = B.TH0 * z                                     # mm
    for P in (255.0, 400.0):
        peak = 2 * P / (math.pi * (w * 0.1) ** 2)    # W/cm2
        for u_ratio in (0.49, 0.6, 0.73):
            u = 1250.0 * u_ratio                      # mm/s footprint speed
            F = math.sqrt(2 / math.pi) * P / ((w * 0.1) * (u * 0.1))    # J/cm2 per pass
            flu[f"P {P:g} W, footprint speed {u:.0f} mm/s"] = dict(peak_W_cm2=peak, pass_fluence_J_cm2=F, w_mm=w)
    res["window_fluence"] = flu
    res["O50.8_aperture_mm"] = AP
    pathlib.Path(a.out).write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
