"""Decision 18: the portal braces in audit 2's beam model (M-14), with the joints 80/20 actually sells, on a rigid top
and on the bench. Usage: python braces_model.py  ->  out/braces_model.json and out/braces_model.md

Layouts (z on the posts' axes, world mm; the portals are the front one at y -150.85 and the back one at y 178.35):
  g3             as drawn: no portal braces (the back knees 120 mm on 14014 pivots, the front ones 30-2565)
  g4b, br2       audit 2's M-14 case: the g4b diagonals with two brackets' stiffness at the posts' faces (no real
                 80/20 part makes that joint at an angle)
  g4b, pivots    the same diagonals on 80/20 14014 pivot joints, ends cut square and tapped M8 in 117 EB
  front only / back only, on pivots
  back knees 320 80/20 30-2570 (320 mm 45 degree supports) in place of the 120 mm pivoted back knees, +- the front
                 diagonal; front knees 320 the same at the front
Each layout is run with three joint sets (audit 2's sweep ends): soft (brackets and 45 degree supports 10 kN/mm,
supports 2 kN m/rad, pivots 5 kN/mm), middle (audit 2's values: 20 kN/mm, 5 kN m/rad, 15 kN/mm) and stiff (50 kN/mm,
10 kN m/rad, 40 kN/mm); the brackets' rotational stiffness stays at audit 2's 3 kN m/rad.
"""
import json
import pathlib

import numpy as np

import bench_coupled as B
import frame_beam_model as F

OUT = pathlib.Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)
FRONT = ("front", -240.0, 140.0)
BACK = ("back", 185.0, 255.0)
MIRROR = ("front", 140.0, -240.0)         # the front diagonal mirrored: high on the left post, low on the right
LAYOUTS = {
    "g3 (as drawn)": dict(),
    "g4b diagonals, br2 stand-in (audit 2 M-14)": dict(braces=[FRONT + ("br2",), BACK + ("br2",)]),
    "g4b diagonals on 14014 pivots (decision 18)": dict(braces=[FRONT + ("pivot",), BACK + ("pivot",)]),
    "front diagonal only, pivots": dict(braces=[FRONT + ("pivot",)]),
    "back diagonal only, pivots": dict(braces=[BACK + ("pivot",)]),
    "back knees 30-2570 (320), no diagonals": dict(back_knee="sup320"),
    "front diagonal (pivots) + back knees 30-2570": dict(braces=[FRONT + ("pivot",)], back_knee="sup320"),
    "g4b on pivots + back knees 30-2570": dict(braces=[FRONT + ("pivot",), BACK + ("pivot",)], back_knee="sup320"),
    "front and back knees 30-2570, no diagonals": dict(back_knee="sup320", front_knee="sup320"),
    # after braces_cad.py: the front diagonal as drawn meets the lid switch on the box's front wall (x 116 to 148, z 39 to
    # 144), and the back one stops the Wiegmann lid at 22 degrees
    "front diagonal mirrored (140 -> -240), pivots": dict(braces=[MIRROR + ("pivot",)]),
    "front diagonal -240 -> 40, pivots": dict(braces=[("front", -240.0, 40.0, "pivot")]),
    "back knees 30-2565 (160), no diagonals": dict(back_knee="sup160"),
    "front diagonal mirrored (pivots) + back knees 30-2565": dict(braces=[MIRROR + ("pivot",)], back_knee="sup160"),
    "front diagonal mirrored (pivots) + back knees 30-2570": dict(braces=[MIRROR + ("pivot",)], back_knee="sup320"),
    # the left 30-2570's top end touches MK-09's flange plate, so only the right one (the left stays the 120 mm pivot knee)
    "front diagonal (pivots) + back right knee 30-2570": dict(braces=[("front", -240.0, 140.0, "pivot")],
                                                              back_knee=("pivot120", "sup320")),
    "g5c: front diagonal mirrored (pivots) + back right knee 30-2570": dict(braces=[MIRROR + ("pivot",)],
                                                                            back_knee=("pivot120", "sup320")),
    "g5 with the front diagonal mirrored (pivots)": dict(braces=[MIRROR + ("pivot",), BACK + ("pivot",)]),
}


def modes(m, N, f, U, lo=12.0, hi=80.0):
    """Each mode in [lo, hi] Hz: the head's main direction of travel and the spot-against-bed share."""
    rows = []
    for r in F.describe(m, N, f, U):
        if not lo <= r["f"] <= hi:
            continue
        hu = np.array(r["head_u"])
        d = "xyz"[int(np.argmax(np.abs(hu)))]
        rows.append(dict(f=round(r["f"], 1), dir=d, share=round(r["share"], 2)))
    return rows


def pick(rows, d, smin=0.5):
    """The frame's own mode along d: the lowest mode in which the head moves mainly along d and the spot moves against
    the bed by at least half the larger of their motions (share >= 0.5). On the bench this skips the bench's own rocking
    modes (16.7 Hz in x, 18.5 in y, shares under 0.4), which carry the whole machine."""
    c = [r for r in rows if r["dir"] == d and r["share"] >= smin]
    return c[0]["f"] if c else None


def static_x(m, N, st):
    u = F.static(m, N, st, ("F", N["head"], (50.0, 0, 0)))
    rel = F.body_at(u, m, N["head"], F.FOCUS) - F.body_at(u, m, N["box"], F.FOCUS)
    return round(float(rel[0] * 1e3), 1)


JOINTS = {"soft": dict(kt_b=1.0e4, k_sup=2.0e6, kt_piv=5.0e3), "middle": dict(),
          "stiff": dict(kt_b=5.0e4, k_sup=1.0e7, kt_piv=4.0e4)}
res = {}
for name, kw in LAYOUTS.items():
    row = {}
    for tag, jk in JOINTS.items():
        SEC = F.sections()
        m, N = F.build("spring", **jk, **kw)
        f, U, st = F.solve(m, N, SEC, 8)
        r_top = modes(m, N, f, U)
        mb, Nb, SECb, g = B.build_on_bench(case="spring", **jk, **kw)
        fb, Ub, stb = F.solve(mb, Nb, SECb, 14)
        r_b = modes(mb, Nb, fb, Ub)
        row[tag] = dict(rigid_top=dict(x=pick(r_top, "x"), y=pick(r_top, "y", 0.4), spot_um_at_50N_x=static_x(m, N, st),
                                       modes=r_top),
                        bench=dict(x=pick(r_b, "x"), y=pick(r_b, "y", 0.4), modes=r_b))
    res[name] = row
    print(name, {k: (v["rigid_top"]["x"], v["bench"]["x"], v["rigid_top"]["spot_um_at_50N_x"]) for k, v in row.items()},
          flush=True)
json.dump(res, open(OUT / "braces_model.json", "w"), indent=1)
