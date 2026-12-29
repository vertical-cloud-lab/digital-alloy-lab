"""How far can the lens axis sit from its drawn place before the T3 blanks' far corners leave the head's typical field?
Field: an ellipse with half-axes f * (scan angle), from SCANLAB's typical scan angles for the hurrySCAN 25 (+-0.26 rad on
one axis, +-0.40 rad on the other, optical) and f = 254.4 mm; the long axis lies along the machine's y (helper's check,
optics-fit/head_checks.py). Blanks: cad/ft_model.py T3["blanks"], plate center (0, 8.5), lens axis (0, -30).
Writes field_margin.json."""
import json, math, pathlib
f = 254.4
ax, ay = f * 0.26, f * 0.40                      # 66.1 along x, 101.8 along y
lens = (0.0, -30.0); c = (0.0, 8.5)
blanks = ((-52.0, 52.0, -22.5, -9.5), (-52.0, 52.0, -6.5, 6.5), (-52.0, 52.0, 9.5, 22.5))
corners = [(c[0] + x, c[1] + y) for b in blanks for x in b[:2] for y in b[2:]]
def worst(dx, dy):                               # lens axis moved by (dx, dy): largest ellipse sum over the corners
    return max(((x - lens[0] - dx) / ax) ** 2 + ((y - lens[1] - dy) / ay) ** 2 for x, y in corners)
def limit(ux, uy):                               # how far along (ux, uy) until a corner reaches the edge
    lo, hi = 0.0, 30.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if worst(ux * mid, uy * mid) < 1.0 else (lo, mid)
    return round(lo, 2)
out = dict(half_axes_mm=[round(ax, 1), round(ay, 1)], far_corner_from_lens_axis=[52.0, 61.0], sum_as_drawn=round(worst(0, 0), 3),
           allowed_shift_mm={"+x or -x": limit(1, 0), "-y (lens away from the blanks)": limit(0, -1), "+y (lens toward the blanks)": limit(0, 1)},
           commissioning_pass_mark_mm=2.0,
           sum_at_pass_mark={"x off by 2": round(worst(2, 0), 3), "y off by -2": round(worst(0, -2), 3), "both": round(worst(2, -2), 3)},
           corner_outside_by_mm_at_x_2=round(52.0 + 2.0 - ax * math.sqrt(1 - (61.0 / ay) ** 2), 2))
json.dump(out, open(pathlib.Path(__file__).with_suffix(".json"), "w"), indent=1)
print(json.dumps(out, indent=1))
