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
                         "outside_if_coaxial_and_lens_0p5_off_W": round(outside(lean + 0.5 * steer), 1)})
        stand[f"target {L:.0f} mm below the lens"] = {
            "spot_shift_on_target_per_mm_of_lens_decenter": round(steer, 2),
            "outside_target_W": {"centered": round(outside(0.0), 2), "lens 0.5 mm off": round(outside(0.5 * steer), 2),
                                 "lens 1.0 mm off": round(outside(1.0 * steer), 2)},
            "target_on_the_beam_within_mm_for_under_2W_outside": round(next(o / 10 for o in range(0, 300) if outside((o + 1) / 10) > 2.0), 1),
            "by_k": rows}
    res["stand_and_slant"] = stand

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


if __name__ == "__main__":
    main()
