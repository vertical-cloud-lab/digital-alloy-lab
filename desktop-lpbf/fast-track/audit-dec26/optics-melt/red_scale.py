"""How far off is the guide laser's red field through a 1,064 nm f-theta lens? (F12 of the Dec 26 audit, optics-melt.)

A lens that is not color-corrected has a focal length proportional to 1/(n - 1) of its glass, so in red light it is
shorter by the ratio (n_IR - 1)/(n_red - 1). The glass of the LINOS 4401-288-000-20 is not published, so the answer
is a range over glass families: a crown (N-BK7), fused silica, lanthanum crowns (N-LAK22, N-LAK8) and dense flints
(N-SF6, N-SF11). Indices come from the makers' published dispersion (Sellmeier) formulas: SCHOTT's for its glasses,
Malitson's for fused silica.

Two results:

1. the lens's own shortening in red (what a telecentric lens would show as a smaller field);
2. where the red beam lands on the bed, which is what S1's square reads. The bed sits at the infrared focus, and the
   beam pivots at a mirror well inside the lens's front focus, so the red spot is off by less than the shortening:
   for one thin lens by shortening x (1 - k). Traced here through the two-group model of `field_ghosts.py` (pinned
   to the data sheet's focal and back focal lengths), for each mirror and each of that script's six layouts.

Self-checks: each formula returns the catalog index n_d at 587.56 nm to 1e-5; the traced infrared ray lands at
EFL x angle in every layout; the trace through one thin lens equals the closed form.

Run:  python red_scale.py
"""
from __future__ import annotations

import itertools
import json
import math
import pathlib

import field_ghosts as fg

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


LAYOUTS = ((2, 4), (4, 10), (6, 20), (3, 15), (8, 12), (5, 28))       # field_ghosts.py's six (d1, d2)
CORNER_XY = (52.0, 61.0)            # T3 bar 3's far corner from the lens axis, along x and y, mm
DUMP_LENS_H = 120.0                 # the dump lens above the bed, mm
PARK_MM = 30.0                      # the dump's park point from the lens axis, along y, mm
CROWNS = ("N-BK7 (crown)", "fused silica", "N-LAK22 (lanthanum crown)", "N-LAK8 (lanthanum crown)")
FLINTS = ("N-SF6 (dense flint)", "N-SF11 (dense flint)")


def power_ratio(glass, red):
    """Power of a thin lens of this glass in red over its power at the laser's wavelength."""
    return (index(glass, red) - 1.0) / (index(glass, IR_UM) - 1.0)


def bed_height(pivot_to_group1, f1, f2, sep, group2_to_bed):
    """Height on the bed of a chief ray that leaves the mirror at 1 rad (paraxial), through two thin groups."""
    h1 = pivot_to_group1
    u1 = 1.0 - h1 / f1
    h2 = h1 + sep * u1
    u2 = u1 - h2 / f2
    return h2 + group2_to_bed * u2


def focus_below_group2(f1, f2, sep):
    """Where a collimated beam comes to a focus below the second group."""
    u1 = -1.0 / f1
    h2 = 1.0 + sep * u1
    return -h2 / (u1 - h2 / f2)


def at_the_bed():
    """Red spot's distance from the lens axis against the infrared spot's, in percent (negative: nearer the axis)."""
    # closed form for one thin lens: -(D / f) s / (1 - s), with s the shortening
    for g, red, dist in (("N-BK7 (crown)", 0.650, 100.0), ("N-SF11 (dense flint)", 0.635, 140.0)):
        pr = power_ratio(g, red)
        short = 1.0 - 1.0 / pr
        traced = bed_height(dist, math.inf, EFL_MM / pr, 0.0, EFL_MM) / EFL_MM - 1.0
        assert abs(traced + dist / EFL_MM * short / (1.0 - short)) < 1e-12
    rows = {}
    for g1, g2, red, (d1, d2) in itertools.product(GLASS, GLASS, RED_UM, LAYOUTS):
        f1, f2, sep, _, k_y, k_x = fg.two_group(d1, d2)
        to_bed = fg.BFL + d2
        d_y = (fg.Y_MIRROR_ABOVE_FLANGE - fg.FIRST_SURFACE_ABOVE_FLANGE) + d1
        p1, p2 = power_ratio(g1, red), power_ratio(g2, red)
        for axis, dist in (("y", d_y), ("x", d_y + fg.MIRROR_GAP)):
            assert abs(bed_height(dist, f1, f2, sep, to_bed) - fg.F) < 1e-6          # the infrared ray lands at EFL x angle
            rows[(g1, g2, red, d1, d2, axis)] = 100.0 * (bed_height(dist, f1 / p1, f2 / p2, sep, to_bed) / fg.F - 1.0)
        if g1 == g2:
            rows[(g1, g2, red, d1, d2, "focus")] = focus_below_group2(f1, f2, sep) - focus_below_group2(f1 / p1, f2 / p2, sep)
            ex, ey = rows[(g1, g2, red, d1, d2, "x")], rows[(g1, g2, red, d1, d2, "y")]
            rows[(g1, g2, red, d1, d2, "corner")] = math.hypot(CORNER_XY[0] * ex, CORNER_XY[1] * ey) / 100.0
            # the red beam against the infrared one at the dump lens, 120 mm above the bed, aimed at the park point
            # 30 mm along y from the lens axis: height there = height on the bed - 120 x slope
            def at_height(q1, q2, h=DUMP_LENS_H):
                h1 = d_y
                u1 = 1.0 - h1 / (f1 / q1)
                h2 = h1 + sep * u1
                u2 = u1 - h2 / (f2 / q2)
                return h2 + (to_bed - h) * u2
            rows[(g1, g2, red, d1, d2, "dump lens")] = PARK_MM / fg.F * (at_height(1.0, 1.0) - at_height(p1, p2))

    def span(sel):
        v = [x for key, x in rows.items() if sel(key)]
        return [round(min(v), 2), round(max(v), 2)]

    one = {g: {"along_y_pct": span(lambda q, g=g: q[0] == g and q[1] == g and q[5] == "y"),
               "along_x_pct": span(lambda q, g=g: q[0] == g and q[1] == g and q[5] == "x"),
               "red_focus_above_bed_mm": span(lambda q, g=g: q[0] == g and q[1] == g and q[5] == "focus")} for g in GLASS}
    xy = lambda q: q[5] in "xy"
    return {
        "one_glass_in_both_groups": one,
        "crowns_and_silica_pct": span(lambda q: xy(q) and q[0] == q[1] and q[0] in CROWNS),
        "dense_flints_pct": span(lambda q: xy(q) and q[0] == q[1] and q[0] in FLINTS),
        "one_glass_all_pct": span(lambda q: xy(q) and q[0] == q[1]),
        "two_different_glasses_pct": span(lambda q: xy(q) and q[0] != q[1]),
        "red_focus_above_bed_mm": span(lambda q: q[5] == "focus"),
        "gain_trimmed_in_red_error_at_bar3_far_corner_mm": span(lambda q: q[5] == "corner"),
        "red_beam_nearer_the_lens_axis_at_the_dump_lens_mm": span(lambda q: q[5] == "dump lens"),
    }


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
                "field_error_if_telecentric_mm": {k: round(v * short, 2) for k, v in FIELD_MM.items()},
            }
        res["glasses"][g] = {"n_ir": round(index(g, IR_UM), 5), "red": rows}
    res["at_the_bed"] = at_the_bed()
    OUT.mkdir(exist_ok=True)
    (OUT / "red_scale.json").write_text(json.dumps(res, indent=1) + "\n")

    print(f"focal length in red against {IR_UM * 1000:.0f} nm, lens of EFL {EFL_MM} mm")
    for g, r in res["glasses"].items():
        cells = ", ".join(f"{k}: {v['shorter_pct']} % shorter, red focus {v['red_focus_above_bed_mm']} mm up" for k, v in r["red"].items())
        print(f"  {g:26s} {cells}")
    lo = min(v["shorter_pct"] for r in res["glasses"].values() for v in r["red"].values())
    hi = max(v["shorter_pct"] for r in res["glasses"].values() for v in r["red"].values())
    print(f"range over glasses and guide wavelengths: {lo} to {hi} % shorter in red")

    bed = res["at_the_bed"]
    far = FIELD_MM["T3 bar 3's far corner, from the lens axis"]
    print("the red spot on the bed against the infrared spot (two-group model, six layouts, three guide wavelengths):")
    for g, r in bed["one_glass_in_both_groups"].items():
        print(f"  {g:26s} along y {r['along_y_pct']} %, along x {r['along_x_pct']} %, red focus {r['red_focus_above_bed_mm']} mm above the bed")
    print(f"  crowns and silica {bed['crowns_and_silica_pct']} %, dense flints {bed['dense_flints_pct']} %, "
          f"two different glasses {bed['two_different_glasses_pct']} %")
    a, b = bed["one_glass_all_pct"]
    c0, c1 = bed["gain_trimmed_in_red_error_at_bar3_far_corner_mm"]
    print(f"a gain trimmed until the red square is right is too big in the infrared by {-b} to {-a} %: "
          f"{c0} to {c1} mm at bar 3's far corner ({CORNER_XY[0]:.0f} mm along x and {CORNER_XY[1]:.0f} mm along y from the lens axis)")
    d0, d1 = bed["red_beam_nearer_the_lens_axis_at_the_dump_lens_mm"]
    print(f"at the dump lens ({DUMP_LENS_H:.0f} mm above the bed, park point {PARK_MM:.0f} mm from the lens axis) the red beam is "
          f"{d0} to {d1} mm nearer the lens axis than the infrared beam")

if __name__ == "__main__":
    main()
