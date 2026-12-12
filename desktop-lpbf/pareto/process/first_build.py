"""A first-build ladder for the 300 W laser (issue 390): five density cubes on the Ø40 plate (the repo's first build:
three 10 mm and two 5 mm cubes) that bracket the model's in-focus set and the defocused spot Edison's review
recommends (100-120 um), so the first coupons answer the open question (keyhole margin at 76 um) directly.

Each cube's set is the model's fastest point with margins (process_pareto.case: King <= 22.5, Tang <= 0.45, hatch
>= 50 um) at the spot and power cap given, optics as drawn (0.87). Writes out/first_build.md and .json.

    python3 desktop-lpbf/pareto/process/first_build.py
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import process_pareto as PP  # noqa: E402

M = PP.M
LADDER = [   # (cube, spot um or None = focus, power cap at the powder W or None = the laser x optics, why)
    ("A (10 mm)", None, None, "the model's in-focus set: the baseline the keyhole question is about"),
    ("B (10 mm)", 110.0, None, "Edison's single change: defocus to about 110 um, full power"),
    ("C (10 mm)", 110.0, 235.0, "the same spot 10 % lower in power: the window's middle, not its top"),
    ("D (5 mm)", 150.0, None, "IPG's 2.5 mm collimator spot (152 um) made by defocus: the largest useful spot"),
    ("E (5 mm)", None, 215.0, "in focus at King ~19: further from keyhole, slower, a density reference"),
]


def main():
    rows = []
    for cube, spot, cap, why in LADDER:
        c = PP.case("AlSi10Mg", "YLR-300-AC", "f254", 30.0, spot_override_um=spot, P_cap=cap)
        b = c["best"]
        rows.append(dict(cube=cube, spot_um=round(c["spot_um"], 1), defocus_mm=round(c["defocus_mm"], 2),
                         P_powder_W=round(b["P_W"], 1), P_laser_W=round(b["P_W"] / c["optics_T"], 1),
                         v_m_s=b["v_m_s"], hatch_um=round(b["hatch_um"]), pool_W_um=round(b["W_um"]),
                         pool_D_um=round(b["D_um"]), D_over_W=round(b["D_um"] / b["W_um"], 2), king=round(b["king"], 1),
                         Ev_J_mm3=round(b["Ev_J_mm3"], 1), rate_cm3_h=round(b["build_rate_cm3_h"], 2),
                         window_W=round(c["density_window"]["width_W"]), why=why))
    L = ["# First-build ladder at 300 W: five AlSi10Mg density cubes on the Ø40 plate",
         "",
         "Made by [`first_build.py`](../first_build.py) with the process model as in [`process_pareto.py`](../process_pareto.py)"
         " (calibrated Eagar-Tsai, King <= 22.5, Tang <= 0.45, hatch >= 50 um, 30 um layers, plate 200 C, optics as drawn "
         "0.87). Defocus is from the f = 254.4 focus (Rayleigh range 3.9 mm); either side of focus gives the same spot. "
         "Put the focus above the powder (the plate farther from the lens): a stalled beam then reaches the deck and "
         "floor 52.7 mm down wider, at 0.86 times the irradiance the safety run screened (focus on the powder); with the "
         "focus 4 mm below the powder it would be 1.17 times.",
         "",
         "| Cube | Spot (um) | Defocus (mm) | Power at the powder / at the laser (W) | Speed (m/s) | Hatch (um) | "
         "Pool W x D (um), D/W | King | E_v (J/mm3) | Rate (cm3/h) | Why |",
         "|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---|"]
    for r in rows:
        L.append(f"| {r['cube']} | {r['spot_um']} | {r['defocus_mm']} | {r['P_powder_W']} / {r['P_laser_W']} | "
                 f"{r['v_m_s']} | {r['hatch_um']} | {r['pool_W_um']} x {r['pool_D_um']}, {r['D_over_W']} | {r['king']} | "
                 f"{r['Ev_J_mm3']} | {r['rate_cm3_h']} | {r['why']} |")
    L += ["", "Read the cubes' density (Archimedes, then one section each) before the bars: if B and D are as dense as A "
              "or denser, run the bars defocused.", ""]
    # Model check: where published dense AlSi10Mg sets sit on the same scales (Edison's review, edison/answer.md table 1:
    # Zavala-Arredondo et al. 2019's compilation, doi 10.1016/j.matdes.2019.108018; speeds and hatches there are
    # Edison's values derived from the reported energy densities, so approximate). Plate temperature not reported:
    # both 35 C and 200 C are shown.
    pub = [("Zavala-Arredondo 2019 (compiled), near-full density", 195.0, 100.0, 0.696, 175.0, 30.0),
           ("Zavala-Arredondo 2019 (compiled), near-full density", 175.0, 150.0, 1.029, 94.0, 31.0),
           ("Zavala-Arredondo 2019 (compiled), defect-free", 250.0, 200.0, 0.500, 152.0, 50.0),
           ("this run: cube A, in focus", rows[0]["P_powder_W"], 76.2, rows[0]["v_m_s"], rows[0]["hatch_um"], 30.0),
           ("this run: cube B, 110 um", rows[1]["P_powder_W"], 110.0, rows[1]["v_m_s"], rows[1]["hatch_um"], 30.0)]
    mat, A = M.MATS["AlSi10Mg"], PP.A0["AlSi10Mg"]
    L += ["## Model check: published dense AlSi10Mg sets on the same scales", "",
          "Speeds and hatches of the published rows are Edison's values derived from the reported energy densities "
          "([`edison/answer.md`](../edison/answer.md), table 1), so approximate; the plate temperature was not reported.",
          "", "| Set | P (W) | Spot (um) | v (m/s) | Hatch (um) | Layer (um) | E_v (J/mm3) | King | Tang at 35 C / 200 C |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    check = []
    for name, P, d, v, h, t in pub:
        w0 = d * 1e-6 / 2
        k = M.king(mat, P, v, A, w0)
        tg = []
        for T0 in (35.0, 200.0):
            W, Dd, _ = M.dims(mat, w0, v, P, A, T0)
            tg.append(M.tang(W, Dd, h, t))
        ev = P / (v * 1e3 * h * 1e-3 * t * 1e-3)
        check.append(dict(set=name, P_W=P, spot_um=d, v_m_s=v, hatch_um=h, layer_um=t, Ev=round(ev, 1), king=round(k, 1),
                          tang_35C=round(tg[0], 2), tang_200C=round(tg[1], 2)))
        L.append(f"| {name} | {P:.0f} | {d:.0f} | {v} | {h:.0f} | {t:.0f} | {ev:.1f} | {k:.1f} | {tg[0]:.2f} / {tg[1]:.2f} |")
    L += ["", "The published dense sets sit at King 6-15. The in-focus set's 22.5 is above them; the 110 um set's 13.1 "
              "is inside them. Their Tang sums on a cold plate (1.1-1.7) say this model's lack-of-fusion rule is "
              "conservative, or that the derived hatches are wide.", ""]
    M.flush()
    (HERE / "out" / "first_build.json").write_text(json.dumps(dict(ladder=rows, published_check=check), indent=1))
    (HERE / "out" / "first_build.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
