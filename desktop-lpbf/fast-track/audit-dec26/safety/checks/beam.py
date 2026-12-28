"""FT-1 safety audit (Dec 26), check 1: the beam's size and irradiance along its path.

Written from the optics inputs only (400 W, 1070 nm, M2 1.1, 5 mm collimated beam at 1/e2, f = 254.4 mm), not from the
repo's scripts. Everything is a calculation; nothing here was measured.

    python beam.py        # prints the table and writes out/beam.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

LAM = 1070e-9      # m
P = 400.0          # W, YLR-400-SM-EOS nominal
M2 = 1.1
D_IN = 5e-3        # m, 1/e2 diameter of the collimated beam
F = 0.2544         # m, LINOS F-Theta-Ronar f = 254 mm (the repo's process note uses 254.4)

W_IN = D_IN / 2
W0 = M2 * LAM * F / (math.pi * W_IN)            # focused 1/e2 radius
ZR = math.pi * W0 ** 2 / (M2 * LAM)             # Rayleigh range
HALF = W_IN / F                                 # far-field half angle, rad


def w(z_m: float) -> float:
    """1/e2 radius at distance z from the focus (either side)."""
    return W0 * math.sqrt(1.0 + (z_m / ZR) ** 2)


def peak(power_w: float, w_m: float) -> float:
    """Peak irradiance of a Gaussian beam, W/m2."""
    return 2.0 * power_w / (math.pi * w_m ** 2)


def main() -> None:
    rows = []
    for label, z_mm, pw in (
        ("focus (powder plane)", 0.0, P),
        ("deck or floor, 52.7 mm past the focus", 52.7, P),
        ("window, 152 mm before the focus", 152.0, P),
        ("lid underside via a flat reflector at the powder plane (0.9 x 400 W), 150 mm up", 150.0, 0.9 * P),
        ("lid underside via the deck (52.7 + 200 mm of path), 0.9 x 400 W", 252.7, 0.9 * P),
        ("front wall via a catch strip (46 + 60 mm of path), 0.9 x 400 W", 106.0, 0.9 * P),
        ("0.3 m past the focus", 300.0, P),
        ("0.6 m past the focus", 600.0, P),
        ("1.0 m past the focus", 1000.0, P),
    ):
        wz = w(z_mm / 1e3)
        rows.append(dict(where=label, z_mm=z_mm, power_w=pw, d_1e2_mm=round(2 * wz * 1e3, 3),
                         peak_kw_cm2=round(peak(pw, wz) / 1e7, 2),
                         mean_over_1e2_kw_cm2=round(pw / (math.pi * wz ** 2) / 1e7, 2)))
    out = dict(inputs=dict(lam_nm=LAM * 1e9, power_w=P, m2=M2, d_in_mm=D_IN * 1e3, f_mm=F * 1e3),
               w0_um=round(W0 * 1e6, 2), rayleigh_mm=round(ZR * 1e3, 3), half_angle_mrad=round(HALF * 1e3, 3),
               peak_at_focus_w_cm2=float(f"{peak(P, W0) / 1e4:.3g}"), rows=rows)
    Path(__file__).with_name("out").mkdir(exist_ok=True)
    Path(__file__).with_name("out").joinpath("beam.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"w0 {W0 * 1e6:.1f} um (spot {2 * W0 * 1e6:.0f} um), Rayleigh {ZR * 1e3:.2f} mm, full angle {2 * HALF * 1e3:.1f} mrad, "
          f"peak at focus {peak(P, W0) / 1e4:.2e} W/cm2")
    for r in rows:
        print(f"  {r['where']:<82s} d {r['d_1e2_mm']:6.2f} mm  {r['power_w']:5.0f} W  peak {r['peak_kw_cm2']:8.2f} kW/cm2")


if __name__ == "__main__":
    main()
