"""How much shorter is a 1,064 nm f-theta lens in the red of the guide laser? (F12 of the Dec 26 audit, optics-melt.)

A lens that is not color-corrected has a focal length proportional to 1/(n - 1) of its glass, so in red light it is
shorter by the ratio (n_IR - 1)/(n_red - 1). The glass of the LINOS 4401-288-000-20 is not published, so the answer
is a range over glass families: a crown (N-BK7), fused silica, lanthanum crowns (N-LAK22, N-LAK8) and dense flints
(N-SF6, N-SF11). Indices come from the makers' published dispersion (Sellmeier) formulas: SCHOTT's for its glasses,
Malitson's for fused silica.

Self-check: each formula returns the catalog index n_d at 587.56 nm to 1e-5.

Run:  python red_scale.py
"""
from __future__ import annotations

import json
import math
import pathlib

OUT = pathlib.Path(__file__).resolve().parent / "out"
EFL_MM = 254.4                      # the lens's focal length at 1,064 nm (LINOS data sheet)
IR_UM = 1.070                       # the laser's wavelength
RED_UM = (0.635, 0.650, 0.660)      # usual guide-laser wavelengths; the YLR's own is not read off the unit yet
FIELD_MM = {"S1's square, half side": 20.0, "T3 bar 3's far corner, from the lens axis": math.hypot(52.0, 61.0)}

# glass: (B1, B2, B3), (C1, C2, C3) in um^2, catalog n_d
GLASS = {
    "N-BK7 (crown)": ((1.03961212, 0.231792344, 1.01046945), (0.00600069867, 0.0200179144, 103.560653), 1.51680),
    "fused silica": ((0.6961663, 0.4079426, 0.8974794), (0.0684043 ** 2, 0.1162414 ** 2, 9.896161 ** 2), 1.45846),
    "N-LAK22 (lanthanum crown)": ((1.14229781, 0.535138441, 1.04088385), (0.00585778594, 0.0198546147, 100.834017), 1.65113),
    "N-LAK8 (lanthanum crown)": ((1.33183167, 0.546623206, 1.19084015), (0.00620023871, 0.0216465439, 82.5827736), 1.71300),
    "N-SF6 (dense flint)": ((1.77931763, 0.338149866, 2.08734474), (0.0133714182, 0.0617533621, 174.01759), 1.80518),
    "N-SF11 (dense flint)": ((1.73759695, 0.313747346, 1.89878101), (0.013188707, 0.0623068142, 155.23629), 1.78472),
}


def index(glass, lam_um):
    b, c, _ = GLASS[glass]
    l2 = lam_um * lam_um
    return math.sqrt(1.0 + sum(bi * l2 / (l2 - ci) for bi, ci in zip(b, c)))


def main():
    res = {"efl_mm": EFL_MM, "ir_um": IR_UM, "glasses": {}}
    for g, (_, _, nd) in GLASS.items():
        assert abs(index(g, 0.5875618) - nd) < 1e-5, (g, index(g, 0.5875618), nd)      # the self-check
        rows = {}
        for red in RED_UM:
            ratio = (index(g, IR_UM) - 1.0) / (index(g, red) - 1.0)                    # f_red / f_IR
            short = 1.0 - ratio
            rows[f"{int(round(red * 1000))} nm"] = {
                "f_red_over_f_ir": round(ratio, 4),
                "shorter_pct": round(100.0 * short, 2),
                "red_focus_above_bed_mm": round(EFL_MM * short, 1),
                "field_error_mm": {k: round(v * short, 2) for k, v in FIELD_MM.items()},
            }
        res["glasses"][g] = {"n_ir": round(index(g, IR_UM), 5), "red": rows}
    OUT.mkdir(exist_ok=True)
    (OUT / "red_scale.json").write_text(json.dumps(res, indent=1) + "\n")

    print(f"focal length in red against {IR_UM * 1000:.0f} nm, lens of EFL {EFL_MM} mm")
    for g, r in res["glasses"].items():
        cells = ", ".join(f"{k}: {v['shorter_pct']} % shorter, red focus {v['red_focus_above_bed_mm']} mm up" for k, v in r["red"].items())
        print(f"  {g:26s} {cells}")
    lo = min(v["shorter_pct"] for r in res["glasses"].values() for v in r["red"].values())
    hi = max(v["shorter_pct"] for r in res["glasses"].values() for v in r["red"].values())
    print(f"range over glasses and guide wavelengths: {lo} to {hi} % shorter in red")
    far = FIELD_MM["T3 bar 3's far corner, from the lens axis"]
    print(f"a gain trimmed in red is too big in the infrared by that share: {far * lo / 100:.1f} to {far * hi / 100:.1f} mm "
          f"at bar 3's far corners ({far:.1f} mm from the lens axis)")


if __name__ == "__main__":
    main()
