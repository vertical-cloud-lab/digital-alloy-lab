"""Which hatch angles keep the inward rule's seam out of the tensile bars' gauge sections?

Own check for the Dec 26 audit (optics-melt), a follow-up to inward_seam.py. The seam of a layer is the straight
line through the lens axis at right angles to that layer's hatch: every hatch line the supervisor cuts is cut where
it meets that line. So the hatch angle alone decides where the seam crosses a part.

1. Flat bars (T3: 104 x 13 mm blanks at y = -7.5, 8.5, 24.5; the machined E8 sub-size bar has a 32 x 6 mm reduced
   section, 6 mm fillets out to about x = +-20.5 mm, then 10 mm wide grips). For each hatch angle from the bar's
   axis: the length of seam inside the reduced section, and inside the reduced section plus fillets.
2. The same for three upright 8 x 13 mm blanks on the Ø40 plate (PR 562), where what matters is the 6 x 6 mm gauge
   cross-section.
3. A cross-check with inward_seam.turn() on generated hatches at a safe and an unsafe angle.

The recipe already keeps hatches within 60 degrees of the x axis (its 67 degree rotation with a +-30 degree
exclusion about the gas flow, measured on the committed T3 file), so the useful answer is the overlap of the two
windows.

Run:  python seam_angles.py
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np

import inward_seam as S

HERE = pathlib.Path(__file__).resolve().parent
AXIS = S.AXIS
FLAT = [("bar 1", -7.5), ("bar 2", 8.5), ("bar 3", 24.5)]
UPRIGHT = [("left", -11.0), ("middle", 0.0), ("right", 11.0)]
RED_HALF, FILLET_HALF, W_HALF, GRIP_HALF = 16.0, 20.5, 3.0, 5.0
RECIPE_MAX_FROM_X = 60.0


def chord_in_rect(phi_deg, x0, x1, y0, y1):
    """Length of the seam line (through AXIS, at right angles to a hatch at phi from +x) inside a rectangle."""
    phi = math.radians(phi_deg)
    d = np.array([-math.sin(phi), math.cos(phi)])
    lo, hi = -1e9, 1e9
    for a, b, c in ((d[0], x0 - AXIS[0], x1 - AXIS[0]), (d[1], y0 - AXIS[1], y1 - AXIS[1])):
        if abs(a) < 1e-12:
            if not (b <= 0 <= c):
                return 0.0
            continue
        t0, t1 = sorted((b / a, c / a))
        lo, hi = max(lo, t0), min(hi, t1)
    return max(0.0, hi - lo)


def windows(ok):
    """Contiguous runs of True over integer degrees 0..179, as [start, end] pairs."""
    runs, start = [], None
    for a in range(180):
        if ok[a] and start is None:
            start = a
        if not ok[a] and start is not None:
            runs.append([start, a - 1]); start = None
    if start is not None:
        runs.append([start, 179])
    return runs


def hatch_rect(phi_deg, x0, x1, y0, y1, pitch=0.1):
    """Parallel hatch lines at phi from +x, clipped to a rectangle. Returns [n, 4] segments."""
    phi = math.radians(phi_deg)
    d = np.array([math.cos(phi), math.sin(phi)])
    n = np.array([-math.sin(phi), math.cos(phi)])
    corners = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    s = corners @ n
    segs = []
    for off in np.arange(s.min() + pitch / 2, s.max(), pitch):
        p = off * n
        lo, hi = -1e9, 1e9
        ok = True
        for a, b, c in ((d[0], x0 - p[0], x1 - p[0]), (d[1], y0 - p[1], y1 - p[1])):
            if abs(a) < 1e-12:
                if not (b <= 0 <= c):
                    ok = False
                continue
            t0, t1 = sorted((b / a, c / a))
            lo, hi = max(lo, t0), min(hi, t1)
        if ok and hi > lo:
            segs.append(np.r_[p + lo * d, p + hi * d])
    return np.array(segs).reshape(-1, 4)


def main():
    out = {}
    # 1. flat bars
    flat = {}
    safe_all_red = np.ones(180, bool)
    safe_all_fil = np.ones(180, bool)
    for name, cy in FLAT:
        red = np.array([chord_in_rect(a, -RED_HALF, RED_HALF, cy - W_HALF, cy + W_HALF) for a in range(180)])
        fil = np.array([chord_in_rect(a, -FILLET_HALF, FILLET_HALF, cy - GRIP_HALF, cy + GRIP_HALF) for a in range(180)])
        safe_all_red &= red == 0
        safe_all_fil &= fil == 0
        flat[name] = dict(seam_free_of_reduced_section_deg=windows(red == 0),
                          seam_free_of_reduced_section_and_fillets_deg=windows(fil == 0),
                          end_pairs_per_layer_at_0deg=float(red[0] / 0.1))
    in_recipe = np.array([min(a, 180 - a) <= RECIPE_MAX_FROM_X for a in range(180)])
    out["flat"] = dict(per_bar=flat,
                       all_bars_seam_free_of_reduced_sections_deg=windows(safe_all_red),
                       all_bars_seam_free_of_reduced_sections_and_fillets_deg=windows(safe_all_fil),
                       and_inside_the_recipes_60deg_window_deg=windows(safe_all_fil & in_recipe))

    # 2. upright bars: the 6 x 6 mm gauge cross-section of each, with 1 mm of margin
    up_ok = np.ones(180, bool)
    for name, cx in UPRIGHT:
        g = np.array([chord_in_rect(a, cx - 4.0, cx + 4.0, -4.0, 4.0) for a in range(180)])
        up_ok &= g == 0
    out["upright"] = dict(all_bars_seam_free_of_gauge_sections_deg=windows(up_ok),
                          and_inside_the_recipes_60deg_window_deg=windows(up_ok & in_recipe))

    # 3. cross-check with the rule itself on generated hatches
    check = {}
    for ang in (0.0, 30.0, 53.0, 127.0):
        n_in = 0
        for name, cy in FLAT:
            segs = hatch_rect(ang, -52.0, 52.0, cy - 6.5, cy + 6.5)
            kind = np.zeros(len(segs), np.uint8)
            _, _, _, feet, _ = S.turn(segs, kind)
            if len(feet):
                n_in += int(((np.abs(feet[:, 0]) <= RED_HALF) & (np.abs(feet[:, 1] - cy) <= W_HALF)).sum())
        check[f"{ang:g} deg"] = n_in
    out["cross_check_end_pairs_in_reduced_sections_per_layer"] = check

    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "seam_angles.json").write_text(json.dumps(out, indent=1))
    print("flat bars, hatch angle from the bar's axis (degrees) with no seam in:")
    for name, v in flat.items():
        print(f"  {name}: reduced section {v['seam_free_of_reduced_section_deg']}, with fillets "
              f"{v['seam_free_of_reduced_section_and_fillets_deg']}; at 0 deg {v['end_pairs_per_layer_at_0deg']:.0f} end pairs a layer")
    print("  all three, reduced sections:", out["flat"]["all_bars_seam_free_of_reduced_sections_deg"])
    print("  all three, with fillets:", out["flat"]["all_bars_seam_free_of_reduced_sections_and_fillets_deg"])
    print("  and within the recipe's +-60 deg of x:", out["flat"]["and_inside_the_recipes_60deg_window_deg"])
    print("upright bars, no seam in any 6 x 6 gauge section (+1 mm):", out["upright"]["all_bars_seam_free_of_gauge_sections_deg"])
    print("  and within the recipe's +-60 deg of x:", out["upright"]["and_inside_the_recipes_60deg_window_deg"])
    print("cross-check with the rule on generated hatches, end pairs in the reduced sections per layer:", check)


if __name__ == "__main__":
    main()
