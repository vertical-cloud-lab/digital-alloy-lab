"""A third, analytic look at the parked beam on thin stainless: the steady state of a thin plate.

For the FT-1 safety audit of Dec 26 (issue 664). Independent of burnthrough.py: no time stepping, no grid.

A thin plate heated at a point and cooled from both faces settles to
    T(r) - T_room = Q / (2 pi k t) * K0(r / L),   L = sqrt(k t / (2 h))
(K0 is the modified Bessel function; h lumps radiation and convection from each face). The plate is melted through
out to the radius where that equals the solidus. If that radius is well under the beam's own radius the plate holds
in the long run (as long as the melt stays put); if it is larger, the plate ends with a hole. The formula is only
fair where r is not much smaller than the thickness, so read it as a threshold, not a time.
"""
import json
import math
import os

from scipy.optimize import brentq
from scipy.special import k0

T_ROOM, T_SOL = 293.0, 1673.0
K_HOT = 25.0          # W/mK, 304 averaged between room temperature and the solidus (15 to 33)
H_FACE = 60.0         # W/m2K per face over the hot zone: 10 convection + radiation at about 900-1000 K, emissivity 0.5
W_BEAM = 0.52e-3      # m, 1/e2 radius on the box floor
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def melt_radius(q_abs, t_m, k=K_HOT, h=H_FACE):
    lam = math.sqrt(k * t_m / (2 * h))
    amp = q_abs / (2 * math.pi * k * t_m)
    target = (T_SOL - T_ROOM) / amp
    if k0(1e-9) < target:
        return 0.0
    return lam * brentq(lambda x: k0(x) - target, 1e-9, 50.0)


def threshold_power(t_m, r_crit=W_BEAM, **kw):
    return brentq(lambda q: melt_radius(q, t_m, **kw) - r_crit, 1.0, 5000.0)


res = []
for t_mm, name in ((1.21, "18 ga"), (1.52, "16 ga"), (1.90, "14 ga"), (3.0, "3 mm")):
    row = {"sheet": name, "t_mm": t_mm}
    for a in (0.35, 0.60):
        row[f"melt_radius_mm_A{a}"] = 1e3 * melt_radius(a * 400.0, t_mm * 1e-3)
    q = threshold_power(t_mm * 1e-3)
    row["absorbed_W_for_hole_of_beam_radius"] = q
    row["absorptance_needed_at_400W"] = q / 400.0
    # how much the answer moves with the two guessed inputs
    row["absorptance_needed_range"] = [threshold_power(t_mm * 1e-3, k=kk, h=hh) / 400.0 for kk, hh in ((20.0, 40.0), (30.0, 90.0))]
    res.append(row)
os.makedirs(OUT, exist_ok=True)
json.dump(res, open(os.path.join(OUT, "plate_steady.json"), "w"), indent=1)
md = ["| Sheet | Melted-through radius in the steady state at 400 W, absorptance 0.35 | Same, 0.60 | Absorptance at which the hole reaches the beam's radius (0.52 mm) | Range for k 20-30 W/mK and h 40-90 W/m²K |",
      "|---|---:|---:|---:|---:|"]
for r in res:
    lo, hi = sorted(r["absorptance_needed_range"])
    md.append(f"| {r['t_mm']} mm ({r['sheet']}) | {r['melt_radius_mm_A0.35']:.2f} mm | {r['melt_radius_mm_A0.6']:.2f} mm | "
              f"{r['absorptance_needed_at_400W']:.2f} | {lo:.2f}-{hi:.2f} |")
open(os.path.join(OUT, "plate_steady.md"), "w").write("\n".join(md) + "\n")
print("\n".join(md))
