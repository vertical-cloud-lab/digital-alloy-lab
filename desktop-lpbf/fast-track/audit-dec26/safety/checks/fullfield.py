"""Full-field check: where can the beam land if the scan head points anywhere it can, and where does its first
reflection off the aluminum deck go?

Own check for the FT-1 safety audit of Dec 26 (issue 664). The safety gate (pareto/safety/README.md, LAS-13) asked
for this check and made its beam-catch strip depend on it; no script in the repo does it (cad/ft_checks.py tests the
working beam only).

Geometry, all from the design at 499a3a4 (bed coordinates, mm; z = 0 is the powder plane, up is +z):
  - openings of the window stack: process/out/ft1t3-optics.json, "apertures" (the same list for the T3 and the Ø40 bed)
  - lens axis (0, -30), F = 254.4, telecentricity k 0.58 to 0.86, chief ray through field point p at height h:
        axis + (p - axis) * (1 - k h / F)                        (process/out/ft1t3-optics.md)
  - head limits: see the note at the end; LINOS flat field +-78.5 mm an axis (same note)
  - deck: 10 mm 6061, x -181..125, y -77.5..167.5, top 52.7 mm below the powder plane; floor 62.7 mm below
    (cad/ft_model.py: deck_box, deck, deck_c, deck_t, bed_floor)
  - box inside: 16 x 12 in. less two walls, centered on the deck's center (-28, 45); lid underside at z 163.82 (the CAD)
  - bed hardware standing on the deck with its top at the powder plane (cad/ft_model.py): the T3 well block 136 x 91
    about (0, 8.5) with the nozzle body in front of it to y -52; the Ø40 well block 80 x 80 about the origin
What it leaves out: the hopper, the collector, the cups and the deck's cut-outs. They are thick aluminum parts or
openings onto more aluminum, and they only shadow the deck, so leaving them out overstates what reaches the deck.
(Not all of them are aluminum: an independent recalculation, ../reach-check.md, found a 0.79 mm stainless hopper, a
0.91 mm stainless stage shield and a stainless pin in reach. They are inside the box, so they change what is
damaged, not whether light gets out.)

Heights (corrected Dec 29). The first version of this check took the stack's heights from the optics study's list
(process/out/ft1t3-optics.json), which puts the lid's underside at z 148.12. That list is stale: the CAD model has
the lid's underside at z 163.82 (cad/ft_model.py line 555: floor + the Saginaw STEP's LID_IN, since #350; the CAD's
README says "163.8 / 165.7 ... 148.1 / 150.0 before"), with the clamp ring, door, window and flange 15.7 mm higher
to match. The holder's lower lip (z 125.5) and the lens collar are the same in both. An independent recalculation
(../reach-check.md) found the difference. The default run now uses the CAD's heights (out/fullfield.md);
`--study-heights` reruns the old list for the record (out/fullfield-study-heights.md).

Head limits (widened Dec 29): +-0.40 rad on both axes, the largest figure in the repo (process/optics.py has
+-0.26 rad on x and +-0.40 on y; control/ftctl/config.py has +-0.35). The first version capped x at +-0.26.
"""
import sys
import json
import math
import os

import numpy as np

F = 254.4
AXIS = np.array([0.0, -30.0])
W0, ZR = 0.0381, 3.88                 # mm
N_FS = 1.4496
OPENINGS = [  # the optics study's list (stale heights); name, z_lo, z_hi, center y, diameter, group
    ("cover-slide holder, under the slide", 125.5, 130.0, -3.0, 92.0, "holder"),
    ("cover-slide holder, over the slide", 131.0, 142.12, -3.0, 92.0, "holder"),
    ("inner clamp ring", 142.12, 148.12, -6.5, 90.0, "ring"),
    ("door bore", 148.12, 150.03, -6.5, 94.0, "door"),
    ("window ring ledge", 150.03, 152.03, -6.5, 90.0, "door"),
    ("window clear aperture", 152.03, 157.03, -6.5, 90.0, "door"),
    ("window flange", 157.53, 163.53, -10.0, 88.0, "tube"),
    ("flange spigot", 163.53, 166.53, -10.0, 88.0, "tube"),
    ("beam tube", 166.53, 285.06, -10.0, 88.0, "tube"),
    ("lens collar spigot", 285.06, 288.06, -10.0, 80.0, "tube"),
    ("lens collar floor ring", 288.06, 294.06, -10.0, 80.0, "tube"),
]
OPENINGS_CAD = [  # the same stack at the CAD model's heights (cad/ft_model.py lines 281-300, 555-556, 1420-1566)
    ("cover-slide holder, under the slide", 125.5, 130.0, -3.0, 92.0, "holder"),
    ("cover-slide holder, over the slide", 131.0, 157.82, -3.0, 92.0, "holder"),
    ("inner clamp ring", 157.82, 163.82, -6.5, 90.0, "ring"),
    ("door bore", 163.82, 165.725, -6.5, 94.0, "door"),
    ("window ring ledge", 165.725, 167.725, -6.5, 90.0, "door"),
    ("window clear aperture", 167.725, 172.725, -6.5, 90.0, "door"),
    ("window flange", 173.225, 179.225, -10.0, 88.0, "tube"),
    ("flange spigot", 179.225, 182.225, -10.0, 88.0, "tube"),
    ("beam tube", 182.225, 285.09, -10.0, 88.0, "tube"),
    ("lens collar spigot", 285.09, 288.09, -10.0, 80.0, "tube"),
    ("lens collar floor ring", 288.09, 294.09, -10.0, 80.0, "tube"),
]
Z_DECK, Z_FLOOR, Z_LID = -52.7, -62.7, 148.12
Z_WINDOW_TOP = 157.03
OPENINGS_STUDY = OPENINGS
CAD_HEIGHTS = "--study-heights" not in sys.argv
if CAD_HEIGHTS:
    OPENINGS, Z_LID, Z_WINDOW_TOP = OPENINGS_CAD, 163.82, 172.725
DECK = (-181.0, 125.0, -77.5, 167.5)
T_WALL = 0.075 * 25.4
BOX = (-28.0 - (16 * 25.4 - 2 * T_WALL) / 2, -28.0 + (16 * 25.4 - 2 * T_WALL) / 2,
       45.0 - (12 * 25.4 - 2 * T_WALL) / 2, 45.0 + (12 * 25.4 - 2 * T_WALL) / 2)
HEAD = (F * 0.40, F * 0.40)           # mm at the powder plane, about the lens axis (see the docstring)
LINOS = 78.5
BEDS = {"T3 bed": (-68.0, 68.0, -52.0, 54.0), "Ø40 bed": (-40.0, 40.0, -40.0, 40.0)}   # footprint of block (+ T3 nozzle), top at z 0
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def w(h):                             # 1/e2 radius at height h
    return W0 * math.sqrt(1 + (h / ZR) ** 2)


def at(p, h, k):
    return AXIS + (p - AXIS) * (1 - k * h / F)


def glass_above(z, glass):
    """Air-equivalent height: the 1 mm slide (z 130-131) and 5 mm window (z 152-157) each shorten the path by t(1 - 1/n)."""
    if not glass:
        return z
    return z - (1.0 * (1 - 1 / N_FS) if z >= 131.0 else 0.0) - (5.0 * (1 - 1 / N_FS) if z >= Z_WINDOW_TOP else 0.0)


def passes(p, k, groups, glass, margin=0.0):
    """True if the chief ray clears every fitted opening by `margin` (0 = the chief ray itself; -w = any light at all)."""
    for name, z0, z1, cy, d, g in OPENINGS:
        if g not in groups:
            continue
        for z in (z0, z1):
            h = glass_above(z, glass)
            c = at(p, h, k)
            if math.hypot(c[0], c[1] - cy) > d / 2 - margin:
                return False
    return True


def inside(q, rect):
    return rect[0] <= q[0] <= rect[1] and rect[2] <= q[1] <= rect[3]


def classify(p, k, holder_fitted):
    """Where the direct beam lands, and where its mirror reflection off the deck goes."""
    q = at(p, Z_DECK, k)
    if not inside(q, DECK):
        qf = at(p, Z_FLOOR, k)
        return ("bare floor" if inside(qf, BOX) else "wall", q, None, None)
    # mirror at the deck's top: at height z the reflected ray is where the direct ray would be at 2 Z_DECK - z
    lip = at(p, 2 * Z_DECK - 125.5, k)
    lid = at(p, 2 * Z_DECK - Z_LID, k)
    if holder_fitted and math.hypot(lip[0], lip[1] + 3.0) <= 46.0:
        refl = "back up into the window stack"
    elif holder_fitted and math.hypot(lip[0], lip[1] + 3.0) <= 60.0:
        refl = "holder underside (aluminum)"
    elif not holder_fitted and math.hypot(lid[0], lid[1] + 6.5) <= 45.0:
        refl = "back up into the window stack"
    elif inside(lid, BOX):
        refl = "lid underside (stainless)"
    else:
        refl = "wall (stainless)"
    return ("deck", q, refl, lid)


CASES = {
    "A: holder and window fitted (every build)": (("holder", "ring", "door", "tube"), True, True),
    "B: cover-slide holder off, window in": (("ring", "door", "tube"), True, False),
    "C: holder, clamp ring, slide and window out (nothing left in the stack; the README's own S2 layout keeps the holder in)": (("door", "tube"), False, False),
}
res = {"box_inner": BOX, "deck": DECK, "beds": BEDS, "cases": {}}
xs = np.arange(-HEAD[0], HEAD[0] + 0.01, 1.0)
ys = np.arange(-30 - HEAD[1], -30 + HEAD[1] + 0.01, 1.0)
md = ["| Case | Bed | k | Passes the stack, mm² of field | Farthest toward the front (-y) at the powder plane | Lands on the bed block or nozzle | Lands on the bare deck | Lands on bare floor | Beam center against the deck's front edge | Mirror reflection off the deck goes to: window stack / holder underside / **stainless lid** / **stainless wall** (mm² of field) | Farthest lid hit from the window's center |",
      "|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|"]
for cname, (groups, glass, holder_fitted) in CASES.items():
    for bed, rect in BEDS.items():
        for k in (0.58, 0.86):
            n = dict(total=0, on_bed=0, deck=0, floor=0, wall=0)
            refl = {"back up into the window stack": 0, "holder underside (aluminum)": 0, "lid underside (stainless)": 0, "wall (stainless)": 0}
            ymin_plane, edge_margin = 1e9, 1e9
            lid_far = 0.0
            lid_pts, floor_pts = [], []
            for x in xs:
                for y in ys:
                    p = np.array([x, y])
                    if not passes(p, k, groups, glass):
                        continue
                    n["total"] += 1
                    ymin_plane = min(ymin_plane, y)
                    if inside(p, rect):
                        n["on_bed"] += 1
                        continue
                    where, q, r, lid = classify(p, k, holder_fitted)
                    if where == "deck":
                        n["deck"] += 1
                        refl[r] += 1
                        edge_margin = min(edge_margin, q[1] - DECK[2])
                        if r.startswith("lid"):
                            lid_far = max(lid_far, math.hypot(lid[0], lid[1] + 6.5))
                            lid_pts.append(lid.tolist())
                    elif where == "bare floor":
                        n["floor"] += 1
                        floor_pts.append(at(p, Z_FLOOR, k).tolist())
                    else:
                        n["wall"] += 1
            fp = np.array(floor_pts) if floor_pts else None
            lp = np.array(lid_pts) if lid_pts else None
            row = dict(bed=bed, k=k, **n, reflection=refl, farthest_front_y_at_powder_plane=ymin_plane,
                       margin_to_deck_front_edge_mm=None if n["deck"] == 0 else edge_margin,
                       floor_landing_y_range=None if fp is None else [float(fp[:, 1].min()), float(fp[:, 1].max())],
                       floor_landing_x_range=None if fp is None else [float(fp[:, 0].min()), float(fp[:, 0].max())],
                       lid_hit_x_range=None if lp is None else [float(lp[:, 0].min()), float(lp[:, 0].max())],
                       lid_hit_y_range=None if lp is None else [float(lp[:, 1].min()), float(lp[:, 1].max())],
                       lid_hit_farthest_from_window_center_mm=lid_far)
            res["cases"].setdefault(cname, []).append(row)
            if fp is not None:
                margin_txt = f"past the edge by up to {DECK[2] - float(fp[:, 1].min()):.1f} mm (at the floor)"
            else:
                margin_txt = f"{edge_margin:.1f} mm inside"
            row["past_deck_front_edge_mm"] = None if fp is None else DECK[2] - float(fp[:, 1].min())
            md.append(f"| {cname} | {bed} | {k} | {n['total']} | y = {ymin_plane:.0f} | {n["on_bed"]} | {n["deck"]} | {n['floor']} | "
                      f"{margin_txt} | {refl['back up into the window stack']} / {refl['holder underside (aluminum)']} / "
                      f"**{refl['lid underside (stainless)']}** / **{refl['wall (stainless)']}** | {lid_far:.0f} mm |")
os.makedirs(OUT, exist_ok=True)
# beam size where it lands
res["beam"] = {"on_deck_d_mm": 2 * w(Z_DECK), "on_floor_d_mm": 2 * w(Z_FLOOR), "on_lid_via_deck_d_mm": 2 * w(2 * Z_DECK - Z_LID),
               "on_holder_lip_d_mm": 2 * w(125.5)}
TAG = "fullfield" if CAD_HEIGHTS else "fullfield-study-heights"
json.dump(res, open(os.path.join(OUT, TAG + ".json"), "w"), indent=1)
md.append("")
md.append(f"Box inside: x {BOX[0]:.1f} to {BOX[1]:.1f}, y {BOX[2]:.1f} to {BOX[3]:.1f}. Deck: x {DECK[0]:g} to {DECK[1]:g}, y {DECK[2]:g} to {DECK[3]:g}. "
          f"Beam (1/e²) Ø{2 * w(Z_DECK):.2f} mm on the deck, Ø{2 * w(Z_FLOOR):.2f} mm on the floor, Ø{2 * w(2 * Z_DECK - Z_LID):.2f} mm on the lid after the deck, "
          f"Ø{2 * w(125.5):.2f} mm at the holder's lip.")
md.append(f"Heights: {'the CAD model (lid underside z 163.82)' if CAD_HEIGHTS else 'the optics study, stale (lid underside z 148.12)'}. "
          f"Head limits +-0.40 rad on both axes. The bare-deck areas are an upper bound: the hopper, collector, shield and cups are left out.")
open(os.path.join(OUT, TAG + ".md"), "w").write("\n".join(md) + "\n")
print("\n".join(md))
for cname, rows in res["cases"].items():
    for r in rows:
        print(cname[:2], r["bed"], r["k"], "lid hits x", r["lid_hit_x_range"], "y", r["lid_hit_y_range"], "| floor y", r["floor_landing_y_range"])

# Second check on the geometry: the design's README says the cover-slide holder limits the Ø40 bed to "a round field
# up to Ø106". The same number from this script's own ray: largest circle about the bed's center (the origin) whose
# rays clear the holder's lower lip by twice the beam radius, at k 0.58 (the worse end for clipping).
k_ = 0.58
fac = 1 - k_ * 125.5 / F
r_field = (46.0 - 2 * w(125.5)) / fac                       # radius of the passable circle at the powder plane
c_field = AXIS[1] + (-3.0 - AXIS[1]) / fac                  # its center (y)
print(f"round field about the origin through the holder, beam to 2w, k 0.58: Ø{2 * (r_field - abs(c_field)):.1f} mm (the design's README: Ø106)")
