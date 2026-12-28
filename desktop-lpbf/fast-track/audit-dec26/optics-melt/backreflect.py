"""Order-of-magnitude check of the light returned into the fiber's core and of where a mirror-like return lands.

Own check for the Dec 26 audit (optics-melt). It does not repeat the design's ray study
(analysis/optics/back-reflection/, issue 451); it asks two questions that study's numbers must be consistent with.

1. A flat, mirror-like surface at the focus, r from the lens axis. The chief ray meets it at theta = k r / F from
   the normal (k from field_ghosts.py), so the return leaves at 2 theta from the way it came. Back through the lens
   it is a collimated beam displaced 2 k r from the outgoing one. How much of it couples into the fiber's mode, and
   at what r does it miss a 25 mm mirror and land inside the head?
2. A smooth curved pool surface (a shallow dish of radius of curvature Rc centered under the beam). The return's
   overlap with the mode is computed numerically on a grid and compared with the closed form for a curved mirror at
   a waist, 1 / (1 + (zR / Rc)^2), times the offset term. What is the largest share over all Rc at each r?

The mode is taken as the embedded Gaussian of the M2 = 1.1 beam (waist 38.1 um, Rayleigh range 3.88 mm).

Run:  python backreflect.py
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent

F = 254.4            # mm
LAM = 1.07e-3        # mm
M2 = 1.1
W_IN = 2.5           # mm, 1/e2 radius of the collimated beam
W0 = M2 * LAM * F / (math.pi * W_IN)          # 0.0381 mm
ZR = math.pi * W0**2 / (M2 * LAM)             # 3.88 mm
K_WAVE = 2 * math.pi / (M2 * LAM)             # embedded Gaussian: wavelength scaled by M2
KY, KX = 0.58, 0.463                          # chief-ray slope after the lens per unit field angle (field_ghosts.py)
MIRROR_HALF = 12.5                            # hurrySCAN 25: 25 mm aperture
R_LIQUID = 0.85                               # share of the light a smooth aluminum pool reflects (0.8 to 0.9)


def overlap(theta, Rc, dx=0.0, n=301, span=3.5):
    """Power coupling of the return into the mode. theta: chief ray's angle to the surface normal (rad, in x).
    Rc: the surface's radius of curvature (mm; inf for flat). dx: the dish's center relative to the beam's (mm)."""
    x = np.linspace(-span * W0, span * W0, n)
    X, Y = np.meshgrid(x, x)
    amp2 = np.exp(-2 * (X**2 + Y**2) / W0**2)
    h = theta * X
    if math.isfinite(Rc):
        h = h + ((X - dx) ** 2 + Y**2) / (2 * Rc)
    return float(abs((amp2 * np.exp(2j * K_WAVE * h)).sum()) ** 2 / amp2.sum() ** 2)


def closed_form(theta, Rc):
    """Curved mirror at a waist, specular point Rc*theta from the beam's center (dish centered under the beam)."""
    q = (ZR / Rc) ** 2
    return 1 / (1 + q) * math.exp(-4 * (Rc * theta) ** 2 / W0**2 * q / (1 + q))


def main():
    out = {"w0_um": W0 * 1e3, "zR_mm": ZR}
    theta0 = W0 / ZR                              # far-field half-angle of the mode, rad

    # 1. flat mirror-like surface
    flat = []
    for r in (0, 1, 2, 3, 5, 8, 11, 15, 30, 60):
        row = {"r_mm": r}
        for name, k in (("y", KY), ("x", KX)):
            th = k * r / F
            row[f"core_share_{name}"] = math.exp(-((2 * th / theta0) ** 2))
            row[f"numeric_{name}"] = overlap(th, math.inf) if r <= 5 else None
            row[f"return_displaced_mm_{name}"] = 2 * k * r
        flat.append(row)
    out["flat"] = flat
    out["flat_core_share_falls_to_1_over_e_at_mm"] = {n: theta0 * F / (2 * k) for n, k in (("y", KY), ("x", KX))}
    out["flat_return_misses_25mm_mirror_beyond_mm"] = {n: (MIRROR_HALF + 0.0) / (2 * k) for n, k in (("y", KY), ("x", KX))}
    out["flat_return_fully_off_mirror_beyond_mm"] = {n: (MIRROR_HALF + 2 * W_IN) / (2 * k) for n, k in (("y", KY), ("x", KX))}

    # 2. curved pool
    check = {"numeric": overlap(0.02, 0.5), "closed_form": closed_form(0.02, 0.5)}
    out["self_check_Rc0.5mm_theta0.02"] = check
    Rcs = np.geomspace(0.03, 30, 400)
    curved = []
    for r in (15, 20, 30, 45, 60):
        th = KY * r / F
        eta = np.array([closed_form(th, Rc) for Rc in Rcs])
        i = int(eta.argmax())
        Rc = float(Rcs[i])
        sag_um = W0**2 / (2 * Rc) * 1e3       # depth of the dish across the beam's 1/e2 radius
        curved.append({
            "r_mm": r, "worst_Rc_mm": Rc, "sag_across_beam_um": sag_um, "worst_core_share": float(eta[i]),
            "core_W_at_255": float(eta[i] * R_LIQUID * 255), "core_W_at_400": float(eta[i] * R_LIQUID * 400),
            "share_for_5um_sag": closed_form(th, W0**2 / (2 * 5e-3)),
            "share_for_20um_sag": closed_form(th, W0**2 / (2 * 20e-3)),
        })
    out["curved_pool"] = curved

    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "backreflect.json").write_text(json.dumps(out, indent=1))
    print(f"mode: waist {W0*1e3:.1f} um, Rayleigh range {ZR:.2f} mm, far-field half-angle {theta0*1e3:.2f} mrad")
    print("flat mirror-like surface:")
    for row in flat:
        num = "" if row["numeric_y"] is None else f" (numeric {row['numeric_y']:.3g})"
        print(f"  r {row['r_mm']:>2} mm: core share {row['core_share_y']:.3g}{num} along y, {row['core_share_x']:.3g} along x; "
              f"return displaced {row['return_displaced_mm_y']:.1f} / {row['return_displaced_mm_x']:.1f} mm")
    print("  core share falls to 1/e at", {k: round(v, 2) for k, v in out["flat_core_share_falls_to_1_over_e_at_mm"].items()}, "mm")
    print("  return's center leaves a 25 mm mirror beyond", {k: round(v, 1) for k, v in out["flat_return_misses_25mm_mirror_beyond_mm"].items()}, "mm")
    print(f"self-check, curved mirror: numeric {check['numeric']:.5f}, closed form {check['closed_form']:.5f}")
    print("smooth curved pool, worst radius of curvature at each r (along y):")
    for c in curved:
        print(f"  r {c['r_mm']:>2} mm: Rc {c['worst_Rc_mm']:.2f} mm (sag {c['sag_across_beam_um']:.2f} um across the beam): "
              f"{c['worst_core_share']*100:.2f} % -> {c['core_W_at_255']:.1f} W at 255 W, {c['core_W_at_400']:.1f} W at 400 W; "
              f"5 um sag {c['share_for_5um_sag']*100:.3f} %, 20 um sag {c['share_for_20um_sag']*100:.4f} %")


if __name__ == "__main__":
    main()
