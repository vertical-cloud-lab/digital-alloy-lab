"""The starting set against published AlSi10Mg sets and limits: a second check that does not use a melt-pool model.

Own check for the Dec 26 audit (optics-melt). Three yardsticks, all read from the papers named:
  - line energy P/v (J/m) against measured densities at 70-75 um spots;
  - Leis et al. 2021 (doi:10.3390/ma14185255): AlSi10Mg single beads with 35-200 um beams are low in pores for a power
    over beam diameter of 2,000-5,200 W/mm; below 2,000 balling and lack of fusion;
  - Tang's sum with a measured pool (Patel et al., arXiv:2105.07920: 227 W, 1.25 m/s, 70 um spot, 35 um layer,
    83 +/- 10 um deep and 158 +/- 12 um wide).
It then moves the plan by the two effects found in this audit: the window stack's loss (F6) and a focus that is off
(F4), where the spot grows as sqrt(1 + (dz/z_R)^2).

Run:  python published_sets.py
"""
from __future__ import annotations

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SPOT_UM, LEIS_LOW, LEIS_HIGH = 76.2, 2000.0, 5200.0

# (source, power W, speed mm/s, hatch um, layer um, spot um, result as the paper gives it)
PUBLISHED = [
    ("Van der Rest 2025, doi:10.1016/j.msea.2025.148885 (ProX 200)", 232.5, 1200, 100, 30, 75, "CT porosity 0.002-0.035 %"),
    ("Patel, arXiv:2105.07920 (AM 400, time-averaged power)", 129, 786, 100, 30, 70, "99.54 %"),
    ("same", 158, 688, 100, 30, 70, "99.98 %"),
    ("same", 180, 550, 100, 30, 70, "99.86 %"),
    ("same", 218, 500, 100, 30, 70, "97.51 % (keyhole)"),
    ("Englert 2022, doi:10.1016/j.jmatprotec.2021.117331 (no sky writing)", 225, 1000, 130, 30, 40, "0.08 % (CT)"),
    ("Kempen 2011 (Concept M1)", 200, 1400, 105, 30, 150, "99.4 %"),
    ("EOS M280 standard, from Tang's thesis", 370, 1300, 190, 30, 100, "the maker's set"),
]


def row(P, v_mm_s, hatch_um, layer_um, spot_um):
    return dict(line_J_m=P / (v_mm_s / 1000), per_dia_W_mm=P / (spot_um / 1000),
                ved_J_mm3=P / (v_mm_s * hatch_um / 1000 * layer_um / 1000))


def main():
    out = dict(published=[], plan=[])
    print(f"{'published set':66s} {'W':>6s} {'mm/s':>5s} {'J/m':>5s} {'W/mm':>6s} {'J/mm3':>6s}  result")
    for src, P, v, h, t, d, res in PUBLISHED:
        r = row(P, v, h, t, d)
        out["published"].append(dict(source=src, P_W=P, v_mm_s=v, hatch_um=h, layer_um=t, spot_um=d, result=res, **r))
        print(f"{src[:66]:66s} {P:6.1f} {v:5d} {r['line_J_m']:5.0f} {r['per_dia_W_mm']:6.0f} {r['ved_J_mm3']:6.1f}  {res}")
    print(f"\nthe plan (hatch 100 um, layer 30 um, spot {SPOT_UM} um in focus); Leis's window is {LEIS_LOW:.0f}-{LEIS_HIGH:.0f} W/mm")
    cases = [("hatch, 255 W on the powder (as the model assumes)", 255.0, 1250),
             ("hatch, 229 W (255 W commanded, best uncoated stack)", 229.0, 1250),
             ("hatch, 221 W (255 W commanded, worst uncoated stack)", 221.0, 1250),
             ("contour, 150 W on the powder", 150.0, 800),
             ("contour, 130 W (150 W commanded)", 130.0, 800),
             ("contour, 200 W on the powder (suggested coupon)", 200.0, 800)]
    for name, P, v in cases:
        line = []
        for dz in (0.0, 0.5, 1.0, 1.5, 2.0):
            d = SPOT_UM * math.hypot(1, dz)
            r = row(P, v, 100, 30, d)
            line.append((dz, d, r["per_dia_W_mm"]))
        # defocus at which the set falls to Leis's floor
        ratio = P / (SPOT_UM / 1000) / LEIS_LOW
        dz_floor = math.sqrt(ratio ** 2 - 1) if ratio > 1 else 0.0
        out["plan"].append(dict(case=name, P_W=P, v_mm_s=v, line_J_m=P / (v / 1000),
                                per_dia_W_mm_by_defocus_zR={str(a): c for a, _, c in line},
                                defocus_zR_at_leis_floor=dz_floor))
        print(f"  {name:52s} {P / (v / 1000):4.0f} J/m | W/mm at 0, 0.5, 1, 1.5, 2 z_R: "
              + ", ".join(f"{c:5.0f}" for _, _, c in line) + f" | reaches {LEIS_LOW:.0f} at {dz_floor:.2f} z_R")
    W, D = 158.0, 83.0
    tang = (100 / W) ** 2 + (30 / D) ** 2
    out["tang_with_measured_pool"] = dict(width_um=W, depth_um=D, tang_sum=tang,
                                          worst_within_scatter=(100 / (W - 12)) ** 2 + (30 / (D - 10)) ** 2)
    print(f"\nTang's sum with Patel's measured pool at 227 W, 1.25 m/s ({W:.0f} x {D:.0f} um): {tang:.2f}; with the pool at the "
          f"low end of its scatter: {out['tang_with_measured_pool']['worst_within_scatter']:.2f}")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "published_sets.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
