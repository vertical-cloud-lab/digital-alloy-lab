"""PR 506's beam-tube switch bracket (2837a3a, wiring/make_drawings.py beam_tube_switch()) against the lens collar
and the Wiegmann lid's swing. The lead run's own check, written after the helper's sweep flagged it; it uses exact
segment-in-rectangle tests in slices of constant x (a rotation about the hinge keeps x), not point sampling.

Inputs, all from 499a3a4 unless named:
- lens axis (0, -30) (cad/ft_model.py P["axis_off"]); beam tube center (0, -10) (P["win_t3"]["tube_c"]); collar outer
  radius 68 about the lens axis, its floor ring bored Ø80 about the tube's center (P["win_t3"]["collar_ir"]); tube
  outside radius 47.625 (the bought 4 in. tube turned to 95.25, PR 517 4395741);
- PR 506's bracket: plate x +-70, z 200 to 285 (hung from the collar's underside, z 285), 3 mm thick; foot 36 long
  toward the tube with holes C1, C2 at x +-15, 26 from the bend, "M4 into a new M4 tap in the lens collar's underside
  at r 58"; switch 1 body z 246.5 to 277.5, x -66 to 30; switch 2 body z 206.5 to 237.5, x -30 to 66; bodies 30 deep
  (Omron D4NS: 31 x 30 x 55 plus the head);
- the Wiegmann's hinge pin at world (y, z) = (190.55, 143.70) (`stacks/stacks.py`: 6.85 mm inside the back wall's
  outside, 208.28 above the floor's outside, maker's STEP), the lid's top at z 164.87 over x -207.55 to 151.55 and
  y -84.51 to 177.77 (the maker's STEP sectioned 1 mm under the top, in the model's frame; the skirt's straight
  faces are at y -85.13 and x -208.18, and a flare at its bottom edge reaches y -90.18 and x -213.23), the window ring and flange Ø120 about (0, -6.5) with
  their top at z 178.37, the flange's spigot Ø91 about (0, -10) with its top at z 181.37 (the half-shells are off
  before the lid opens, so the spigot is bare).
Run: python tube_switch_swing.py  (no inputs; writes tube_switch_swing.json beside itself)
"""
import json
import math
import os

LENS, TUBE = (0.0, -30.0), (0.0, -10.0)
R_COL, R_BORE, R_TUBE = 68.0, 40.0, 47.625
HY, HZ = 190.55, 143.70
out = {}

# 1. the two taps "at r 58", x = +-15, read from either axis
taps = {}
for name, c in (("from the lens axis", LENS), ("from the tube axis", TUBE)):
    y = c[1] + math.sqrt(58.0 ** 2 - 15.0 ** 2)
    taps[name] = {"tap_y": round(y, 2),
                  "r_from_lens_axis": round(math.hypot(15.0, y - LENS[1]), 2),
                  "r_from_tube_axis": round(math.hypot(15.0, y - TUBE[1]), 2),
                  "in_collar_material": bool(math.hypot(15.0, y - LENS[1]) < R_COL - 2.0
                                             and math.hypot(15.0, y - TUBE[1]) > R_BORE + 2.0),
                  "plate_tube_side_face_y": round(y + 26.0, 2)}
out["taps"] = taps
# how far the collar reaches past the tube's outside on the +y side
out["collar_past_tube_plus_y"] = {str(x): round((LENS[1] + math.sqrt(R_COL ** 2 - x ** 2))
                                                - (TUBE[1] + math.sqrt(R_TUBE ** 2 - x ** 2)), 2) for x in (0, 15)}

# 2. the lid's swing. Lid surfaces as horizontal faces: (name, z, x-dependent y-range)
def ring_range(x, cx, cy, r):
    if abs(x - cx) >= r:
        return None
    w = math.sqrt(r * r - (x - cx) ** 2)
    return (cy - w, cy + w)


FACES = [("window ring and flange top, Ø120", 178.37, lambda x: ring_range(x, 0.0, -6.5, 60.0)),
         ("flange spigot top, Ø91", 181.37, lambda x: ring_range(x, 0.0, -10.0, 45.5)),
         ("lid top", 164.87, lambda x: (-84.51, 177.77) if -207.55 <= x <= 151.55 else None)]


def rot(y, z, a):
    c, s = math.cos(a), math.sin(a)
    dy, dz = y - HY, z - HZ
    return HY + dy * c + dz * s, HZ + dz * c - dy * s


def seg_hits_rect(p, q, r):
    """does the segment p-q (2D) meet the closed rectangle r = (y0, y1, z0, z1)? Liang-Barsky clip."""
    (y0, z0), (y1, z1) = p, q
    dy, dz = y1 - y0, z1 - z0
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dy, y0 - r[0]), (dy, r[1] - y0), (-dz, z0 - r[2]), (dz, r[3] - z0)):
        if abs(pp) < 1e-12:
            if qq < 0:
                return False
        else:
            t = qq / pp
            if pp < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return False
    return True


def first_contact(obstacles, tol=0.0, amax=30.0, step=0.05):
    xs = [i * 0.5 for i in range(-160, 161)]
    a = 0.0
    while a <= amax + 1e-9:
        ar = math.radians(a)
        for oname, (ox0, ox1, oy0, oy1, oz0, oz1) in obstacles.items():
            rect = (oy0 - tol, oy1 + tol, oz0 - tol, oz1 + tol)
            for x in xs:
                if not (ox0 - tol <= x <= ox1 + tol):
                    continue
                for fname, z, yr in FACES:
                    rng = yr(x)
                    if rng is None:
                        continue
                    p, q = rot(rng[0], z, ar), rot(rng[1], z, ar)
                    if seg_hits_rect(p, q, rect):
                        return {"deg": round(a, 2), "lid_part": fname, "meets": oname, "x": x}
        a += step
    return None


cases = {}
for yp in (52.0, 62.0, 72.0):
    for side in ("switches on the tube side", "switches outboard"):
        ys = (yp - 30.0, yp) if side == "switches on the tube side" else (yp + 3.0, yp + 33.0)
        obs = {"plate": (-70.0, 70.0, yp, yp + 3.0, 200.0, 285.0),
               "switch 1 body": (-66.0, 30.0, ys[0], ys[1], 246.5, 277.5),
               "switch 2 body": (-30.0, 66.0, ys[0], ys[1], 206.5, 237.5)}
        clash_tube = side == "switches on the tube side" and ys[0] < R_TUBE + TUBE[1]
        cases[f"plate face y {yp:.0f}, {side}"] = {"contact": first_contact(obs),
                                                   "switch bodies cross the tube (y < 37.6)": clash_tube}
out["first_contact"] = cases
out["without_bracket_first_contact_deg"] = "23.5 (the camera on the lid against the head's input mirror block; " \
                                           "24.7 to 25.3 without the camera), M-13"


def front_rise(a_deg):
    """height the lid's top front edge rises at a_deg"""
    y, z = rot(-84.51, 164.87, math.radians(a_deg))
    return round(z - 164.87, 1)


out["lid_front_edge_rise_mm"] = {str(a): front_rise(a) for a in (8.7, 10.5, 12.0, 19.0, 23.5)}
print(json.dumps(out, indent=1))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tube_switch_swing.json"), "w") as f:
    json.dump(out, f, indent=1)
