"""The S2 power check against the dump that was bought (F5 of the Dec 26 audit, optics-melt).

The dump is Kentek's TRAP-IT ABD-2CNP (2 in. target, 150 W/cm2) behind Edmund's #21-027 lens (diameter 6 mm, clear
aperture 5.4 mm, f = -12 mm; -12.24 mm at 1,070 nm), the lens h = 120 mm above the powder plane (the design's
README, section 3.2). Three ways of running it are in the repo: PR 508's 10 mm circle at 1000 mm/s, the README's
parked beam, and (this audit's proposal) a 0.5 mm circle. This script works out what each puts where.

Gaussian beam, thin lenses. A circle commanded at the powder plane is smaller at height z above it, because the
scanned beam pivots about a point F/k above the bed: diameter(z) = D * (1 - z*k/F), with k 0.457 to 0.60 over the two
galvos (field_ghosts.py). Power through an off-center round aperture is the offset-Gaussian integral (a non-central
chi-square distribution), checked against its closed form for a centered beam.

Run:  python dump_circle.py
"""
from __future__ import annotations

import json
import math
import pathlib

from scipy.stats import ncx2

import red_scale                 # for the glasses' published index formulas

OUT = pathlib.Path(__file__).resolve().parent / "out"
F = 254.4                      # f-theta focal length, mm
LAM = 1.07e-3                  # mm
M2 = 1.1
D_IN = 5.0                     # collimated beam diameter (1/e2), mm
P = 400.0                      # W
H_LENS = 120.0                 # dump lens above the powder plane, mm
F_LENS = -12.24                # #21-027 at 1,070 nm, mm
CA_R = 2.7                     # clear-aperture radius of the lens, mm
TARGET_R = 25.4                # Kentek's 2 in. target, radius, mm
K_RANGE = (0.457, 0.48, 0.575, 0.60)       # X mirror low, high; Y mirror low, high (field_ghosts.py)
LIMIT = 150.0                  # W/cm2, Kentek
PARK_R = 30.0                  # the park point (0, 0) is 30 mm from the lens axis (0, -30), mm
# the box at S2 (cad/ft_model.py levels(), 499a3a4) and the dump's body (Laser Components' drawing of Kentek's ABD-2C;
# the -2CNP is the same head without its post). Depths inside the mouth are scaled from that drawing's hidden lines.
DECK_TOP = -52.7               # deck top, mm above the powder plane (floor -62.7, 10 mm deck)
HOLDER_LIP = 125.5             # cover-slide holder's lower lip
WINDOW_SEAT = 167.7            # the window ring's ledge in the CAD (cad/out/checks.md, 499a3a4); the design's optics
#                                note and the Dec 18 review still have the window at 152.0, the height before Dec 10
BODY_LEN = 114.3               # 4.50 in.
BODY_WITH_FITTINGS = 137.9     # 5.43 in.
TIP_DEPTH = 16.4               # tip of the inner cone below the mouth (scaled, about)
GROOVE_DEPTH = 83.0            # deepest point of the absorber below the mouth (scaled, about)


def w0_zr():
    w0 = M2 * LAM * F / (math.pi * D_IN / 2)
    return w0, math.pi * w0 * w0 / (M2 * LAM)


def w_at(z):
    """1/e2 beam radius z mm above the focus."""
    w0, zr = w0_zr()
    return w0 * math.sqrt(1 + (z / zr) ** 2)


def through(offset, a, w):
    """Share of a Gaussian beam (1/e2 radius w) that passes a round aperture of radius a, beam center `offset` off."""
    return float(ncx2.cdf((2 * a / w) ** 2, 2, (2 * offset / w) ** 2))


def peak(power, w_mm):
    """Peak irradiance of a Gaussian beam, W/cm2."""
    return 2 * power / (math.pi * (w_mm / 10) ** 2)


def after_lens(h_focus, L):
    """Beam radius on a target L mm below the dump lens, when the focus would lie h_focus mm below the lens."""
    w_lens = w_at(h_focus)
    s_img = 1 / (1 / F_LENS + 1 / h_focus)             # negative: a virtual source above the lens
    return w_lens * (L - s_img) / (-s_img), -s_img


def main():
    res = {}
    w_l = w_at(H_LENS)
    assert abs(through(0.0, CA_R, w_l) - (1 - math.exp(-2 * CA_R**2 / w_l**2))) < 1e-9        # closed form, centered

    # 1. PR 508's 10 mm circle with the lens in place
    rows = []
    for k in K_RANGE:
        d = 10.0 * (1 - H_LENS * k / F)
        t = through(d / 2, CA_R, w_l)
        rows.append({"k": k, "circle_diameter_at_lens_mm": round(d, 2), "share_through_lens_pct": round(100 * t, 1),
                     "share_on_rim_and_holder_pct": round(100 * (1 - t), 1)})
    res["circle_10mm_lens_in"] = {"beam_diameter_at_lens_mm": round(2 * w_l, 2), "peak_on_rim_kW_cm2": round(peak(P, w_l) / 1e3, 1), "by_k": rows}

    # 2. the same circle with the lens out, target 100 to 125 mm above the focus
    rows = []
    for z in (100.0, 125.0):
        w = w_at(z)
        for k in (K_RANGE[0], K_RANGE[-1]):
            d = 10.0 * (1 - z * k / F)
            track_cm2 = math.pi * d * 2 * w / 100.0
            rows.append({"target_above_focus_mm": z, "k": k, "beam_diameter_mm": round(2 * w, 2), "circle_diameter_mm": round(d, 2),
                         "track_area_cm2": round(track_cm2, 2), "mean_over_track_W_cm2": round(P / track_cm2),
                         # on the track's center line the time average is P sqrt(2/pi) / (w x circumference)
                         "center_line_time_average_W_cm2": round(P * math.sqrt(2 / math.pi) / ((w / 10) * (math.pi * d / 10))),
                         "peak_as_beam_passes_kW_cm2": round(peak(P, w) / 1e3, 1)})
    res["circle_10mm_lens_out"] = rows

    # 3. parked through the lens: spot and peak on the target, and with the focus high
    rows = []
    for label, h, L in (("as drawn, target 140 below", H_LENS, 140.0), ("target 137 below", H_LENS, 137.0), ("focus 10 mm high", H_LENS - 10, 140.0),
                        ("focus 20 mm high", H_LENS - 20, 140.0), ("target 155 below", H_LENS, 155.0)):
        w_t, src = after_lens(h, L)
        rows.append({"case": label, "virtual_source_above_lens_mm": round(src, 1), "spot_diameter_mm": round(2 * w_t, 1),
                     "peak_W_cm2": round(peak(P, w_t), 1), "outside_target_W": round(P * math.exp(-2 * TARGET_R**2 / w_t**2), 2)})
    res["parked_through_lens"] = rows

    # 4. what the lens's edge takes: parked beam off center, and a 0.5 mm circle (lens centered, and 0.5 mm off)
    res["outside_clear_aperture_W"] = {f"parked, {o} mm off center": round(P * (1 - through(o, CA_R, w_l)), 3) for o in (0.0, 0.5, 1.0)}
    small = {}
    for k in (K_RANGE[0], K_RANGE[-1]):
        r = 0.25 * (1 - H_LENS * k / F)
        small[f"k {k}"] = {"circle_radius_at_lens_mm": round(r, 3), "lens_centered_W": round(P * (1 - through(r, CA_R, w_l)), 3),
                           "lens_0.5mm_off_W": round(P * (1 - through(r + 0.5, CA_R, w_l)), 3)}
    res["circle_0p5mm"] = small

    # 5. the stand: the parked beam is 30 mm off the lens axis, so it leans; and a lens off center steers the spot
    stand = {"park_point_from_lens_axis_mm": PARK_R}
    for L in (140.0, 155.0):
        w_t, src = after_lens(H_LENS, L)

        def outside(off):
            return P * (1 - through(off, TARGET_R, w_t))

        assert abs(outside(0.0) - P * math.exp(-2 * TARGET_R**2 / w_t**2)) < 1e-9             # closed form, centered
        steer = L / abs(F_LENS)                        # mm on the target per mm of lens decenter (central ray turns by d/|f|)
        # the same factor another way: the virtual source is the image of the focus through the off-center lens, and
        # the beam's central ray runs from it through the point where the beam meets the lens
        d = 1.0                                        # lens center d mm off the beam
        m = src / H_LENS                               # size of the image of the focus (upright, virtual)
        x_src = d + m * d                              # the image lies beyond the lens's center, seen from the focus
        x_target = x_src + (0.0 - x_src) / src * (src + L)
        assert abs(-x_target - steer * d) < 1e-9
        rows = []
        for k in (K_RANGE[2], K_RANGE[3], 0.80):       # the Y mirror's k from the data sheet, and the Dec 18 review's upper value
            tan = PARK_R * k / F
            lean = L * tan
            rows.append({"k": k, "lean_deg": round(math.degrees(math.atan(tan)), 2), "lens_center_y_mm": round(-PARK_R * H_LENS * k / F, 2),
                         "spot_center_y_at_target_mm": round(PARK_R * (L - H_LENS) * k / F, 2),
                         "spot_center_from_point_under_lens_mm": round(lean, 2),
                         "outside_target_if_coaxial_W": round(outside(lean), 1),
                         # the target sits under the lens, so it is 0.5 mm off the beam too
                         "outside_if_coaxial_and_lens_0p5_off_W": round(outside(lean + 0.5 * steer + 0.5), 1)})
        stand[f"target {L:.0f} mm below the lens"] = {
            "spot_shift_on_target_per_mm_of_lens_decenter": round(steer, 2),
            "outside_target_W": {"centered": round(outside(0.0), 2), "lens 0.5 mm off": round(outside(0.5 * steer), 2),
                                 "lens 1.0 mm off": round(outside(1.0 * steer), 2)},
            "target_on_the_beam_within_mm_for_under_2W_outside": round(next(o / 10 for o in range(0, 300) if outside((o + 1) / 10) > 2.0), 1),
            "by_k": rows}
    res["stand_and_slant"] = stand

    # 6. does the README's layout fit the box? The dump stands mouth up on the deck, with room under it for its fittings
    def beam_d(h_lens, f_lens, L):
        """1/e2 beam diameter L mm below a diverging lens h_lens above the focus."""
        s_img = 1 / (1 / f_lens + 1 / h_lens)
        return 2 * w_at(h_lens) * (L - s_img) / (-s_img)

    def f_for(h_lens, L, d_target):
        """Focal length that makes the beam d_target across L below the lens."""
        src = L / (d_target / (2 * w_at(h_lens)) - 1.0)          # virtual source above the lens
        return -src * h_lens / (h_lens + src)

    d_limit = 2 * math.sqrt(2 * P / (math.pi * LIMIT)) * 10       # beam diameter whose peak is the limit, mm
    assert abs(peak(P, d_limit / 2) - LIMIT) < 1e-9
    assert abs(f_for(H_LENS, 137.0, beam_d(H_LENS, F_LENS, 137.0)) - F_LENS) < 1e-9          # f_for inverts beam_d
    fit = {"lens_to_deck_mm": {"lens at h 120": H_LENS - DECK_TOP, "lens at h 140": 140.0 - DECK_TOP,
                               "lens in the window's seat": round(WINDOW_SEAT - DECK_TOP, 1)},
           "readme_needs_below_lens_mm": {"lens at h 120": 137.0, "lens at h 140": 114.0},
           "dump_body_mm": BODY_LEN, "dump_with_fittings_mm": BODY_WITH_FITTINGS,
           "beam_diameter_for_the_limit_mm": round(d_limit, 1), "cases": []}
    for h_lens, holder in ((H_LENS, "holder in"), (140.0, "holder out"), (WINDOW_SEAT, "holder and window out, lens in the window's seat")):
        for under, how in ((28.0, "elbows, 28 mm under the dump (the EKSMA stand's height)"),
                           (BODY_WITH_FITTINGS - BODY_LEN + 25.0, "the supplied straight fittings and a 25 mm tube bend")):
            mouth = DECK_TOP + under + BODY_LEN
            to_tip, to_groove = h_lens - mouth + TIP_DEPTH, h_lens - mouth + GROOVE_DEPTH
            row = {"lens_h_mm": h_lens, "slide_holder": holder, "under_the_dump": how, "mouth_z_mm": round(mouth, 1),
                   "lens_to_mouth_mm": round(h_lens - mouth, 1), "lens_to_cone_tip_mm": round(to_tip, 1),
                   "lens_to_groove_mm": round(to_groove, 1)}
            if h_lens - mouth > 5.0:
                d = beam_d(h_lens, F_LENS, to_tip)
                row.update({"beam_at_tip_mm": round(d, 1), "peak_at_tip_W_cm2": round(peak(P, d / 2)),
                            "times_the_limit": round(peak(P, d / 2) / LIMIT, 1),
                            # the other reading of a maker's limit: power over the 1/e2 circle, half a Gaussian's peak
                            "power_over_1e2_circle_W_cm2": round(peak(P, d / 2) / 2),
                            "times_the_limit_by_that_reading": round(peak(P, d / 2) / 2 / LIMIT, 2),
                            "power_at_the_limit_W": round(P * LIMIT / peak(P, d / 2)),
                            "focal_length_for_the_limit_mm": round(f_for(h_lens, to_tip, d_limit), 1),
                            "beam_on_lens_mm": round(2 * w_at(h_lens), 2),
                            "on_the_6mm_lens_rim_W": {"centered": round(P * (1 - through(0.0, CA_R, w_at(h_lens))), 2),
                                                      "0.5 mm off": round(P * (1 - through(0.5, CA_R, w_at(h_lens))), 2)},
                            "beam_at_tip_with_f_minus_6_mm": round(beam_d(h_lens, -6.0, to_tip), 1),
                            "peak_with_f_minus_6_W_cm2": round(peak(P, beam_d(h_lens, -6.0, to_tip) / 2))})
            fit["cases"].append(row)
    # stock lenses from Edmund's two family lists (focal length as listed, at 587.6 nm), carried to 1,070 nm with the
    # glass's index; clear aperture 90 % of the diameter, as listed for #21-027 (5.4 mm) and #21-029 (8.1 mm)
    stock = (("#21-027 (A35, on the Jan 4 list)", 6.0, -12.0, "fused silica", "1064 nm V-coat"),
             ("#21-026", 6.0, -9.0, "fused silica", "1064 nm V-coat"),
             ("#21-029 (the list's alternate)", 9.0, -13.5, "fused silica", "1064 nm V-coat"),
             ("#21-301", 6.0, -6.0, "N-SF11 (dense flint)", "YAG-BBAR"),
             ("#21-302", 6.0, -9.0, "N-SF11 (dense flint)", "YAG-BBAR"),
             ("#21-306", 9.0, -9.0, "N-SF11 (dense flint)", "YAG-BBAR"),
             ("#21-307", 9.0, -12.0, "N-SF11 (dense flint)", "YAG-BBAR"),
             ("Thorlabs LC4291-1064, as the order list's row gives it (not read)", 8.0, -12.0, "fused silica", "1064 nm V-coat"))
    mouth = DECK_TOP + 28.0 + BODY_LEN
    fit["stock_lenses_elbows_under_the_dump"] = []
    for name, dia, f_d, glass, coating in stock:
        f_ir = f_d * (red_scale.index(glass, 0.5876) - 1.0) / (red_scale.index(glass, red_scale.IR_UM) - 1.0)
        if name.startswith("#21-027"):
            assert abs(f_ir - F_LENS) < 0.01, f_ir
        row = {"lens": name, "diameter_mm": dia, "listed_focal_length_mm": f_d, "glass": glass, "coating": coating,
               "focal_length_at_1070nm_mm": round(f_ir, 2), "by_lens_height": {}}
        for h_lens in (H_LENS, 140.0, WINDOW_SEAT):
            d = beam_d(h_lens, f_ir, h_lens - mouth + TIP_DEPTH)
            w_l = w_at(h_lens)
            row["by_lens_height"][f"h {h_lens:g}"] = {
                "beam_at_tip_mm": round(d, 1), "peak_at_tip_W_cm2": round(peak(P, d / 2)),
                "times_the_limit": round(peak(P, d / 2) / LIMIT, 2),
                "power_at_the_limit_W": min(round(P * LIMIT / peak(P, d / 2)), 1000),
                "beam_at_mouth_mm": round(beam_d(h_lens, f_ir, h_lens - mouth), 1),
                "on_the_lens_rim_W": {"centered": round(P * (1 - through(0.0, 0.45 * dia, w_l)), 2),
                                      "0.5 mm off": round(P * (1 - through(0.5, 0.45 * dia, w_l)), 2)}}
        fit["stock_lenses_elbows_under_the_dump"].append(row)
    # how much the seat's height matters: the lens on the list, elbows under the dump, the seat at the optics note's
    # window height (152.0), in between, and at the CAD's
    fit["a35_by_seat_height"] = {f"{h_seat:g}": round(peak(P, beam_d(h_seat, F_LENS, h_seat - mouth + TIP_DEPTH) / 2) / LIMIT, 2)
                                 for h_seat in (152.0, 155.0, 160.0, 165.0, WINDOW_SEAT)}
    # the same for a lid lower than the optics note's, and for the shorter stock lenses (focal lengths at 1,070 nm)
    fit["by_seat_height"] = {}
    for h_seat in (142.0, 147.0, 152.0, 160.0, WINDOW_SEAT):
        w_l = w_at(h_seat)
        fit["by_seat_height"][f"{h_seat:g}"] = {
            "times_the_limit": {name: round(peak(P, beam_d(h_seat, f_l, h_seat - mouth + TIP_DEPTH) / 2) / LIMIT, 2)
                                for name, f_l in (("-12 mm fused silica (#21-027)", F_LENS), ("-9 mm fused silica (#21-026)", -9.18),
                                                  ("-9 mm N-SF11 (#21-302, #21-306)", -9.37), ("-6 mm N-SF11 (#21-301)", -6.25))},
            "on_a_6mm_lens_rim_W": [round(P * (1 - through(o, CA_R, w_l)), 2) for o in (0.0, 0.5)]}
    res["fit_in_the_box"] = fit

    # 7. what the dump's calorimeter resolves (F6): the water's rise, and the error of a ratio of two readings when
    # the probes' difference is good to 0.03 K (PR 508's model) or 0.05 K (the design README)
    cal = []
    # the last four rows: the tap-water line the Jan 4 list gives the dump (2.84 L/min) and its flow switch's set
    # point (about 3 L/min, shop/out/jan4.csv row L11)
    for power, flow in ((400.0, 4.5), (300.0, 4.5), (400.0, 2.0), (300.0, 2.0), (200.0, 0.94), (100.0, 0.94), (100.0, 4.5),
                        (400.0, 2.84), (400.0, 3.0), (100.0, 3.0), (64.0, 3.0)):
        rise = power / (flow / 60.0 * 4186.0)                    # K, water
        cal.append({"power_W": power, "flow_L_min": flow, "rise_K": round(rise, 2),
                    "ratio_error_pct_at_0p03K": round(100 * math.sqrt(2) * 0.03 / rise, 1),
                    "ratio_error_pct_at_0p05K": round(100 * math.sqrt(2) * 0.05 / rise, 1)})
    res["calorimeter"] = cal

    OUT.mkdir(exist_ok=True)
    (OUT / "dump_circle.json").write_text(json.dumps(res, indent=1) + "\n")

    c = res["circle_10mm_lens_in"]
    print(f"beam at the dump lens: {c['beam_diameter_at_lens_mm']} mm across, {c['peak_on_rim_kW_cm2']} kW/cm2 at its center at {P:.0f} W")
    print("1. PR 508's 10 mm circle, lens in:")
    for r in c["by_k"]:
        print(f"   k {r['k']}: {r['circle_diameter_at_lens_mm']} mm across at the lens; {r['share_through_lens_pct']} % through, {r['share_on_rim_and_holder_pct']} % on the rim and holder")
    print("2. the same circle, lens out:")
    for r in res["circle_10mm_lens_out"]:
        print(f"   target {r['target_above_focus_mm']:.0f} mm above the focus, k {r['k']}: beam {r['beam_diameter_mm']} mm, circle {r['circle_diameter_mm']} mm, "
              f"{r['mean_over_track_W_cm2']} W/cm2 over the track ({r['center_line_time_average_W_cm2']} on its center line), "
              f"{r['peak_as_beam_passes_kW_cm2']} kW/cm2 as the beam passes (limit {LIMIT:.0f})")
    print("3. parked through the lens:")
    for r in res["parked_through_lens"]:
        print(f"   {r['case']}: spot {r['spot_diameter_mm']} mm, peak {r['peak_W_cm2']} W/cm2, {r['outside_target_W']} W outside the 2 in. target")
    print("4. outside the lens's clear aperture:", res["outside_clear_aperture_W"])
    for k, v in res["circle_0p5mm"].items():
        print(f"   0.5 mm circle, {k}: {v['lens_centered_W']} W with the lens centered, {v['lens_0.5mm_off_W']} W with it 0.5 mm off")
    print(f"5. the stand (park point {PARK_R:.0f} mm from the lens axis):")
    for name, st in res["stand_and_slant"].items():
        if not isinstance(st, dict):
            continue
        print(f"   {name}: the spot moves {st['spot_shift_on_target_per_mm_of_lens_decenter']} mm per mm of lens decenter; outside the target: "
              f"{st['outside_target_W']}; under 2 W outside while the target is within {st['target_on_the_beam_within_mm_for_under_2W_outside']} mm of the beam")
        for r in st["by_k"]:
            print(f"     k {r['k']}: beam leans {r['lean_deg']} deg; lens at y {r['lens_center_y_mm']}, spot center at y {r['spot_center_y_at_target_mm']}, "
                  f"{r['spot_center_from_point_under_lens_mm']} mm from the point under the lens; target straight under the lens: "
                  f"{r['outside_target_if_coaxial_W']} W outside, {r['outside_if_coaxial_and_lens_0p5_off_W']} W with the lens also 0.5 mm off")

    ft = res["fit_in_the_box"]
    print(f"6. fit in the box: lens to deck {ft['lens_to_deck_mm']}; the README needs {ft['readme_needs_below_lens_mm']} below the lens; "
          f"the dump is {ft['dump_body_mm']} mm long, {ft['dump_with_fittings_mm']} with fittings; {ft['beam_diameter_for_the_limit_mm']} mm beam for {LIMIT:.0f} W/cm2")
    for r in ft["cases"]:
        line = (f"   lens at h {r['lens_h_mm']:g} ({r['slide_holder']}), {r['under_the_dump']}: mouth at z {r['mouth_z_mm']}, "
                f"{r['lens_to_mouth_mm']} mm under the lens")
        if "beam_at_tip_mm" in r:
            line += (f"; cone tip {r['lens_to_cone_tip_mm']} mm under the lens: beam {r['beam_at_tip_mm']} mm, {r['peak_at_tip_W_cm2']} W/cm2 "
                     f"({r['times_the_limit']} x the limit; the limit is reached at {r['power_at_the_limit_W']} W; as power over the "
                     f"1/e2 circle {r['power_over_1e2_circle_W_cm2']} W/cm2, {r['times_the_limit_by_that_reading']} x); a lens of "
                     f"{r['focal_length_for_the_limit_mm']} mm would meet it; f -6 mm gives {r['beam_at_tip_with_f_minus_6_mm']} mm, "
                     f"{r['peak_with_f_minus_6_W_cm2']} W/cm2; the beam on the lens is {r['beam_on_lens_mm']} mm, "
                     f"{r['on_the_6mm_lens_rim_W']} W on the Ø6 lens's rim")
        else:
            line += ": no room for the lens above the mouth"
        print(line)
    print(f"   #21-027 in the window's seat, times the limit by the seat's height: {ft['a35_by_seat_height']}")
    print("   by the seat's height, times the limit and W on an Ø6 lens's rim (centered, 0.5 mm off): " + "; ".join(
        f"{h}: {list(v['times_the_limit'].values())}, {v['on_a_6mm_lens_rim_W']}" for h, v in ft["by_seat_height"].items()))
    print("   stock lenses, elbows under the dump (beam at the cone's tip, peak, times the limit; W on the lens's rim centered and 0.5 mm off):")
    for r in ft["stock_lenses_elbows_under_the_dump"]:
        cells = "; ".join(f"{h}: {v['beam_at_tip_mm']} mm, {v['peak_at_tip_W_cm2']} W/cm2, {v['times_the_limit']} x, rim "
                          f"{v['on_the_lens_rim_W']['centered']}/{v['on_the_lens_rim_W']['0.5 mm off']} W" for h, v in r["by_lens_height"].items())
        print(f"     {r['lens']}, Ø{r['diameter_mm']:.0f}, {r['glass']}, {r['coating']}, f {r['focal_length_at_1070nm_mm']} mm at 1,070 nm: {cells}")

    print("7. the calorimeter: rise, and the error of a ratio of two readings (probes good to 0.03 K / 0.05 K)")
    for r in res["calorimeter"]:
        print(f"   {r['power_W']:.0f} W at {r['flow_L_min']} L/min: {r['rise_K']} K; ratio to {r['ratio_error_pct_at_0p03K']} % / {r['ratio_error_pct_at_0p05K']} %")


if __name__ == "__main__":
    main()
