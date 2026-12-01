"""Deck keys for the corrosion setup's printed deck parts, and the pockets they press into. CadQuery 2.8.

Ben asked on #180 (2026-11-09) for key slots under every printed part that goes on the CubXL deck,
with matching deck keys, using the stir modules' press fit. Every deck part has had the pockets since
then: Cubware's 2.1 mm deep rounded triangle (a sharp equilateral triangle of 3.1 mm circumradius
grown by R1.1, A 6.85 / B 7.57 mm), one corner toward -Y.

The keys (2026-11-30, Ben on #264) are byu-vcl's clip-in key from vertical-cloud-lab/byu-vcl#354
(modules/electromagnetic-capper/v2/cad/build.py at 00b9825, build_key(top="tri")), ported here:

- a rigid locating pill, 10.4 x 24.8 mm with round ends, from the deck top down 6 mm, long axis along
  deck Y. 10.4 mm is the "3-dot" width from Ben's width sweep (#354, 2026-11-20): the best fit in the
  deck's slots, which he measured at about 10.5 mm wide (0.1 mm of clearance in all);
- below it a spine and two latch arms, 1.3 mm thick, with 30 degree barbs that clip under the deck for
  any plate from 9.0 to 10.45 mm thick (the PandaDeck STEP says 10). Push up on the key's bottom to
  unclip it;
- on top, a 2.0 mm rounded-triangle nub with a 0.3 mm lead-in, KEY_PRESS bigger all round than the
  pocket: R1.15, A 6.95 / B 7.67 mm, a 0.05 mm press a side, as on the stir modules;
- dimples in the pill's top: three at the arm-root end for the 10.4 mm width (as on Ben's sweep
  keys), and one per 0.05 mm of press at the other end.

With KEY_PRESS = 0.05 this is byu-vcl's deck_clip_key_v2_1_tri_w10.4_c0.1, the key Ben found fitted
the deck best; --byu-vcl-step compares the two. FIT_TEST adds a line-to-line key (0.00 mm, no press
dimple) in case a pocket prints tight: on 2026-11-23 the 0.05 mm nub didn't go into the lab's original
9-vial holder, whose pockets are drawn the same as these.

The PandaDeck (Cubware PandaDeck.step at 352aa95) has its slots on a 25 mm (X) x 45 mm (Y) grid.
Where that grid sits in the CubOS frame of Ben's 2026-10-02 calibration is inferred from three
keyed things he taught (GRID_EVIDENCE); they agree to about 1 mm in X and 2 mm in Y. GRID_X0 and
GRID_Y0 are a best estimate, not a measurement: every part lands within about 2 mm of its planned
position, and each position is taught on the deck once the parts are in, like any new labware.

Each part's pockets sit at slot centres under the part, in the deck (D) frame the part is drawn
in, so a keyed part lands where the deck plan puts it. POCKETS lists them; the CAD scripts
(../../copper/cad/cad_cu_cell.py for the tray, cad_build_parts.py for the rest) cut them. This
script checks each pocket, measures it from the exported mesh, and puts a key into it in the model.

    python deck_keys.py      # writes deck_clip_key*.step/.stl and checks every part's pockets
                             # (run cad_build_parts.py and ../../copper/cad/cad_cu_cell.py first)
    python deck_keys.py --byu-vcl-step deck_clip_key_v2_1_tri_w10.4_c0.1.step   # and compare the key
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent

# ------------------------------------------------------------------ the deck
PITCH_X, PITCH_Y = 25.0, 45.0      # PandaDeck slot grid
SLOT_W, SLOT_L = 10.0, 25.0        # pill slots, R5 ends, long axis along Y
DECK_T = 10.0                      # plate thickness in the STEP (not measured on the CubXL)
GRID_X0, GRID_Y0 = 12.5, 0.0       # slot centres at X = 12.5 + 25 n, Y = 45 m (CubOS frame, best estimate)
GRID_EVIDENCE = [
    {"what": "Ben's 2026-10-02 deck: vial_1 of the Cubware 9-vial holder at (136.668, 45)",
     "why": "Cubware's 9VialHolder.step has a key pocket directly under its first vial (and one 225 mm along)",
     "slot_x_mod_25": 11.67, "slot_y_mod_45": 0.0},
    {"what": "Ben's tip rack 1 (panda_2x15_tip_rack, Cubware TipRack.stl): A1 (291.332, 89), A2 (282.832, 89)",
     "why": "TipRack.stl has two pockets 90 mm apart, 3.86 mm from the A1 column toward A2 and 0.86 mm "
            "past the A1 row; tip pick-up needs about 1 mm, so this is the most precisely taught of the three",
     "slot_x_mod_25": 12.45, "slot_y_mod_45": 43.14},
    {"what": "Ben's 2026-11-05 stir-module trial: the stirred vial at (126, 45)",
     "why": "the compact stirrer's two keys are 12.5 mm either side of its vial, on the vial's row",
     "slot_x_mod_25": 13.5, "slot_y_mod_45": 0.0},
]

# ------------------------------------------------------------------ the pocket (Cubware's), and the nub
TRI_R = 3.1                        # sharp triangle's circumradius
POCKET_R = 1.1                     # pocket corner radius (Cubware's)
POCKET_DEPTH = 2.1
NUB_H, NUB_LEAD = 2.0, 0.3         # nub height; 45 degree lead-in round its top
KEY_PRESS = 0.05                   # nub = pocket grown this much all round (Ben's pick, 2026-10-22; #264, 2026-11-30)
FIT_TEST = (0.0,)                  # line to line, in case a pocket prints tight
CORNER_DEG = -90.0                 # the triangle's reference corner points toward -Y

# ------------------------------------------------------------------ the clip-in key (byu-vcl #354, build.py at 00b9825)
# Key frame: z = 0 is the deck top (the nub above it, the pill and latch below), the nub's corner toward -Y.
SLOT_W_MEAS = 10.5                 # the deck's slots as Ben measured them (#354, 2026-11-20); the STEP says 10
PILL_W, PILL_L = 10.4, 24.8        # the 3-dot key: 0.1 mm of clearance in all in a 10.5 mm slot
CLIP = dict(
    pill_w=9.8,                    # v2_1's pill, the outline the latch is drawn from; PILL_W widens the top 6 mm
    rigid_bottom=-6.0,             # rigid locating pill from z = 0 down to here
    spine_half=1.3, arm_t=1.3, arm_top=-8.9, arm_travel=1.2, arm_y=(-7.5, 6.8), arm_root_fillet=1.0,
    key_bottom=-15.0,
    barb_u=0.85, barb_y=(3.0, 6.8), barb_top=-8.85, ramp_deg=30.0,
    deck_min=9.0, deck_max=10.45,  # plate thicknesses the barbs hold with no vertical play
    width_marks=3, width_mark_y=-8.8,   # the sweep's dimples: 3 for the 10.4 mm pill
    press_mark_y=8.5, mark_step=0.05,   # one dimple per 0.05 mm of press, at the barb end
)
KEY_H = NUB_H - CLIP["key_bottom"]  # 17 mm, printed latch end down, nub up
DIMPLE_D, DIMPLE_DEPTH = 1.2, 0.4

# Walls the checks ask for round each pocket: in the part's plane, and above the pocket's ceiling.
MIN_WALL, MIN_CEILING = 1.5, 0.8

# ------------------------------------------------------------------ the pockets, deck (D) frame
# name: (x, y, corner direction in degrees, z of the part's underside). corner -90: a corner toward -Y,
# as the stir module's; +90: turned round, with a flat toward -Y where a part's front edge is close.
# 2026-12-01 (Ben on #264): the tray and the cup block are deeper in y, to y 275, so each has a second pair of
# keys on the y 270 row, turned with a flat toward the new back edge; and the tip waste cup is centred on its key.
POCKETS = {
    "coupon_tray": [(187.5, 225.0, 90.0, 0.0), (262.5, 225.0, 90.0, 0.0),
                    (187.5, 270.0, -90.0, 0.0), (262.5, 270.0, -90.0, 0.0)],
    "cup_block_3": [(37.5, 225.0, -90.0, 0.0), (87.5, 225.0, -90.0, 0.0),
                    (37.5, 270.0, -90.0, 0.0), (87.5, 270.0, -90.0, 0.0)],
    "tube_rack_2x8": [(187.5, 45.0, -90.0, 0.0), (237.5, 45.0, -90.0, 0.0)],
    "tip_waste_cup": [(387.5, 135.0, 90.0, 0.0)],   # under the cup's centre since 2026-12-01 (was 15.2 mm off it)
    "tip_rack_2x15": [(262.5, 90.0, -90.0, 0.0), (262.5, 180.0, -90.0, 0.0)],
}


def on_grid(x, y, tol=1e-6):
    nx, ny = (x - GRID_X0) / PITCH_X, (y - GRID_Y0) / PITCH_Y
    return abs(nx - round(nx)) < tol and abs(ny - round(ny)) < tol


def tri_points(corner_deg=CORNER_DEG, r=TRI_R):
    return [(r * math.cos(math.radians(corner_deg + 120 * k)), r * math.sin(math.radians(corner_deg + 120 * k)))
            for k in range(3)]


def rounded_triangle(radius, z0, h, x=0.0, y=0.0, corner_deg=CORNER_DEG):
    """The sharp triangle grown by `radius` (round corners, straight flats), from z0 up h, centred on (x, y)."""
    wp = cq.Workplane("XY").workplane(offset=z0).center(x, y)
    return wp.polyline(tri_points(corner_deg)).close().offset2D(radius, "arc").extrude(h).val()


def pocket_cutter(x, y, corner_deg=CORNER_DEG, z0=0.0):
    """The solid to cut from a part whose underside is at z0: the pocket, plus 1 mm below so the cut is clean."""
    return rounded_triangle(POCKET_R, z0 - 1.0, POCKET_DEPTH + 1.0, x, y, corner_deg)


def cut_pockets(shape, name):
    for x, y, corner, z0 in POCKETS[name]:
        shape = shape.cut(pocket_cutter(x, y, corner, z0))
    return shape.clean()


def clip_key(press=KEY_PRESS):
    """The clip-in key in its key frame (z = 0 the deck top), ported from byu-vcl's build_key(top="tri",
    pill_w=10.4, marks=3) at 00b9825 with the nub grown by `press` over the pocket."""
    c = CLIP
    w, l = c["pill_w"], PILL_L
    hx = w / 2
    zt, zb = c["rigid_bottom"], c["key_bottom"]
    W = cq.Workplane
    rigid = W("XY").slot2D(l, w, angle=90).extrude(-zt).translate((0, 0, zt))
    drop = hx - c["spine_half"]   # 45 degree step from the pill's flats in to the spine: no overhang
    trans = (W("XY").workplane(offset=zt - drop).rect(2 * c["spine_half"], l - w)
             .workplane(offset=drop).rect(w, l - w).loft())
    lower_top = zt - drop
    ends = W("XY").slot2D(l, w, angle=90).extrude(zt - zb).translate((0, 0, zb))   # round ends, full depth
    ends = ends.cut(W("XY").rect(w + 1, l - w).extrude(zt - zb + 1).translate((0, 0, zb - 0.5)))
    spine = W("XY").rect(2 * c["spine_half"], l - w).extrude(lower_top - zb).translate((0, 0, zb))
    root = (W("XY").slot2D(l, w, angle=90).extrude(lower_top - zb).translate((0, 0, zb))
            .intersect(W("XY").center(0, -l / 2 - 5).rect(w + 2, 2 * (l / 2 + 5 + c["arm_y"][0])).extrude(50)
                       .translate((0, 0, -40))))
    # latch arms, clear of the 45 degree step above them at full travel (byu-vcl's v2_1 fix)
    x_in = hx - c["arm_t"] - c["arm_travel"]
    assert c["arm_top"] <= zt - (hx - x_in) - 0.3
    y0, y1 = c["arm_y"]
    arms = None
    for s_ in (1, -1):
        a = (W("XY").center(s_ * (hx - c["arm_t"] / 2), (y0 + y1) / 2).rect(c["arm_t"], y1 - y0)
             .extrude(c["arm_top"] - zb).translate((0, 0, zb)))
        arms = a if arms is None else arms.union(a)
    key = rigid.union(trans).union(ends).union(spine).union(root).union(arms)
    rf = c["arm_root_fillet"]
    for s_ in (1, -1):
        xi = s_ * (hx - c["arm_t"])
        blk = W("XY").center(xi - s_ * rf / 2, y0 + rf / 2).rect(rf, rf).extrude(c["arm_top"] - zb).translate((0, 0, zb))
        cyl = W("XY").center(xi - s_ * rf, y0 + rf).circle(rf).extrude(c["arm_top"] - zb + 2).translate((0, 0, zb - 1))
        key = key.union(blk.cut(cyl))
    # barbs: retention ramp from barb_top down, lead-in ramp below, both 30 degrees from vertical
    u, tn = c["barb_u"], math.tan(math.radians(c["ramp_deg"]))
    z_tip = c["barb_top"] - u / tn
    z_bot = z_tip - u / tn
    by0, by1 = c["barb_y"]
    for s_ in (1, -1):
        prof = [(s_ * (hx - 0.3), min(c["barb_top"] + 0.3, c["arm_top"])), (s_ * hx, min(c["barb_top"], c["arm_top"])),
                (s_ * (hx + u), z_tip), (s_ * (hx + u), z_tip - 0.25), (s_ * hx, z_bot - 0.25), (s_ * (hx - 0.3), z_bot - 0.25)]
        key = key.union(W("XZ").polyline(prof).close().extrude(-(by1 - by0)).translate((0, by0, 0)))
    # the wider locating pill: only the top 6 mm grows, with a 45 degree flare back to v2_1's outline
    d = (PILL_W - w) / 2
    zf = zt + d
    flare = (W("XY").workplane(offset=zt).slot2D(l, w, angle=90)
             .workplane(offset=d).slot2D(l, PILL_W, angle=90).loft(ruled=True))
    key = key.union(flare).union(W("XY").slot2D(l, PILL_W, angle=90).extrude(-zf).translate((0, 0, zf)))
    for k in range(c["width_marks"]):
        key = key.cut(W("XY").center((k - (c["width_marks"] - 1) / 2) * 2.2, c["width_mark_y"])
                      .circle(DIMPLE_D / 2).extrude(0.9).translate((0, 0, -DIMPLE_DEPTH)))
    nub = (rounded_triangle(POCKET_R + press, -0.01, NUB_H + 0.01))
    nub = cq.Workplane().add(nub).faces(">Z").edges().chamfer(NUB_LEAD)
    key = key.union(nub)
    n = int(round(press / c["mark_step"]))
    for k in range(n):
        key = key.cut(W("XY").center((k - (n - 1) / 2) * 2.2, c["press_mark_y"]).circle(DIMPLE_D / 2).extrude(0.9)
                      .translate((0, 0, -DIMPLE_DEPTH)))
    return key.val().clean()


def key(press=KEY_PRESS):
    """Print orientation: latch end on the bed (z 0), nub up (z 15-17), nub's corner toward -Y."""
    return clip_key(press).moved(cq.Location(cq.Vector(0, 0, -CLIP["key_bottom"])))


# ------------------------------------------------------------------ checks
def check_part(name, shape):
    """Each pocket: on the grid, the right depth, walled all round by at least MIN_WALL, roofed by at least
    MIN_CEILING, and nothing else of the part's own cuts inside that wall. Pairs: whole slot pitches apart."""
    out = []
    pts = POCKETS[name]
    for x, y, corner, z0 in pts:
        assert on_grid(x, y), f"{name}: pocket at ({x}, {y}) is not on a slot centre"
        pocket = rounded_triangle(POCKET_R, z0, POCKET_DEPTH, x, y, corner)
        hollow = shape.intersect(pocket).Volume()
        guard = rounded_triangle(POCKET_R + MIN_WALL, z0, POCKET_DEPTH + MIN_CEILING, x, y, corner)
        solid_guard = guard.cut(pocket)
        filled = shape.intersect(solid_guard).Volume()
        rec = {"x": x, "y": y, "corner_deg": corner, "underside_z": z0,
               "pocket_volume_mm3": round(pocket.Volume(), 2), "part_inside_pocket_mm3": round(hollow, 3),
               "wall_and_ceiling_solid_pct": round(100 * filled / solid_guard.Volume(), 2)}
        assert hollow < 1e-3, f"{name}: the pocket at ({x}, {y}) is not empty"
        assert rec["wall_and_ceiling_solid_pct"] > 99.9, f"{name}: thin wall or ceiling round the pocket at ({x}, {y}): {rec}"
        # the part's underside reaches the deck round the pocket: the nub's base ring is fully covered
        ring = rounded_triangle(POCKET_R + MIN_WALL, z0, 0.2, x, y, corner).cut(rounded_triangle(POCKET_R, z0 - 1, 2, x, y, corner))
        rec["underside_on_deck_pct"] = round(100 * shape.intersect(ring).Volume() / ring.Volume(), 2)
        assert rec["underside_on_deck_pct"] > 99.9, f"{name}: the part doesn't sit on the deck round ({x}, {y})"
        out.append(rec)
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            dx, dy = abs(pts[i][0] - pts[j][0]), abs(pts[i][1] - pts[j][1])
            assert abs(dx / PITCH_X - round(dx / PITCH_X)) < 1e-9 and abs(dy / PITCH_Y - round(dy / PITCH_Y)) < 1e-9
    return out


def hold_down():
    """Whether a part's weight alone holds it down (it did with the first, gravity-held keys; the clip-in keys
    also hook under the deck, as long as each nub stays in its pocket). When the capper lifts the electrode
    cap off a lid or a cup, the two hold-down magnets pull up on that part and the cap's two spring pins push down on it
    (../../copper/cad/cad_check.json). Estimate whether the tray or the cup block tips up at the station the
    cap leaves, about the far edge of its footprint. Printed masses: PETG 1.27 g/cm3 (PLA, 1.24, until 2026-12-01); 100 % parts solid, the
    rest a 0.8 mm shell plus 15 % infill. Loads: estimates from the BOM, listed below."""
    import trimesh
    chk = json.loads((HERE.parents[1] / "copper" / "cad" / "cad_check.json").read_text())["recommended_clearance_cap"]["hold_down"]
    mag_lo, mag_hi = chk["two_magnets_N"]
    pins = 0.59                                    # 2 x CPG-37 at 30 gf (B06), mid-stroke
    up = (round(mag_lo - pins, 2), round(mag_hi - pins, 2))
    rho, shell, g = 1.27, 0.08, 9.81e-3            # PETG g/cm3, cm, N per g

    def printed(stl, solid):
        m = trimesh.load(HERE.parents[1] / stl, force="mesh")
        v, a = m.volume / 1000, m.area / 100
        return rho * (v if solid else a * shell + 0.15 * (v - a * shell)), m.bounds
    tray_g, tb = printed("copper/cad/coupon_tray.stl", False)
    lid_g, _ = printed("bom/cad/well_lid_v2_006.stl", True)
    cup_g, cb = printed("bom/cad/cup_block_3.stl", True)
    coupon_g = 3.91 * 0.6 * 8.94                   # 1 in bar slice with 20 mm flats (391 mm2) x 6 mm, Cu-Ni
    tray_load = {"tray (15 % infill)": tray_g, "4 lids, 100 %, with magnets and pins": 4 * (lid_g + 0.5),
                 "3 Cu-Ni coupons, 6 mm": 3 * coupon_g, "PTFE blank": 3.8, "8 M3 x 8 screws and 8 inserts": 9.6,
                 "12 P75 pins and the wires": 3.2}
    cup_load = {"cup block (100 %)": cup_g, "six magnets": 1.1, "two rinse cups filled": 3.9}
    out = {"cap_pull_up_N": up, "assumptions": {"pins_push_down_N": pins, "petg_g_cm3": rho, "shell_mm": 10 * shell}}
    for name, load, bounds, xs in (("coupon_tray", tray_load, tb, (185.0, 210.0)), ("cup_block_3", cup_load, cb, (90.0, 60.0))):
        w = sum(load.values()) * g
        x0, x1 = bounds[0][0], bounds[1][0]
        xc = (x0 + x1) / 2
        rec = {"loads_g": {k: round(v, 1) for k, v in load.items()}, "weight_N": round(w, 2)}
        for x in xs:  # pulled at x, tipping about the far edge
            far = x1 if x < xc else x0
            rec[f"tips_at_x_{x:g}_above_N"] = round(w * abs(far - xc) / abs(far - x), 2)
        rec["holds_without_help"] = all(v > up[1] for k, v in rec.items() if k.startswith("tips_"))
        out[name] = rec
    return out


def key_sizes(press):
    s = math.sqrt(3) * TRI_R
    r = POCKET_R + press
    return {"press_each_side_mm": press, "corner_radius_mm": round(r, 3),
            "A_corner_to_flat_mm": round(1.5 * TRI_R + 2 * r, 3), "B_across_corners_mm": round(s + 2 * r, 3),
            "press_dimples": int(round(press / CLIP["mark_step"]))}


def placed_key(press, x, y, corner_deg, z0):
    """The key in a part's deck frame: nub centred in the pocket at (x, y), turned with the pocket, deck top at z0."""
    k = clip_key(press)
    turn = corner_deg - CORNER_DEG
    if turn:
        k = k.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), turn)
    return k.moved(cq.Location(cq.Vector(x, y, z0)))


def measure_pocket(mesh, x, y, z0, corner_deg):
    """The pocket as exported: its outline at mid-depth from the part's STL (A along the corner's axis, B across
    it) and its depth (a ray up from below the deck to the pocket's ceiling)."""
    import numpy as np
    from shapely.geometry import Point
    sec = mesh.section(plane_origin=[0, 0, z0 + POCKET_DEPTH / 2], plane_normal=[0, 0, 1])
    t = np.eye(4)
    t[2, 3] = -(z0 + POCKET_DEPTH / 2)
    polys, _ = sec.to_2D(to_2D=t)
    hole = None
    for pg in polys.polygons_full:
        for ring in pg.interiors:
            from shapely.geometry import Polygon
            h = Polygon(ring)
            if h.contains(Point(x, y)):
                hole = h
    assert hole is not None, f"no pocket at ({x}, {y})"
    bx0, by0, bx1, by1 = hole.bounds
    a, b = (by1 - by0, bx1 - bx0) if abs(math.sin(math.radians(corner_deg))) > 0.5 else (bx1 - bx0, by1 - by0)
    hits, _, _ = mesh.ray.intersects_location([[x, y, z0 - 5.0]], [[0, 0, 1]])
    ceiling = min(h[2] for h in hits if h[2] > z0 + 0.01)
    return {"A_corner_to_flat_mm": round(float(a), 3), "B_across_corners_mm": round(float(b), 3),
            "depth_mm": round(float(ceiling - z0), 3)}


def fit_in_part(name, shape, mesh, presses):
    """Measure each pocket, then put a key into it in the model. Each key may overlap the part only by the
    press band round its nub (the nub less the pocket), and only between the deck top and the nub's top."""
    out = []
    for x, y, corner, z0 in POCKETS[name]:
        rec = {"x": x, "y": y, "measured": measure_pocket(mesh, x, y, z0, corner)}
        pocket = rounded_triangle(POCKET_R, z0, POCKET_DEPTH, x, y, corner)
        for press in presses:
            k = placed_key(press, x, y, corner, z0)
            overlap = shape.intersect(k)
            band = rounded_triangle(POCKET_R + press, z0, NUB_H, x, y, corner).cut(pocket) if press > 0 else None
            v = overlap.Volume() if overlap.Solids() else 0.0
            r = {"overlap_mm3": round(v, 3)}
            if v > 1e-4:
                bb = overlap.BoundingBox()
                r["overlap_z_above_deck_mm"] = [round(bb.zmin - z0, 3), round(bb.zmax - z0, 3)]
            if band is not None:
                r["press_band_mm3"] = round(band.Volume(), 3)
                # the band less its 0.3 mm lead-in: the overlap is a little smaller than the full band
                assert v <= band.Volume() + 1e-3 and v > 0.8 * band.Volume(), (name, x, y, press, v, band.Volume())
                assert r["overlap_z_above_deck_mm"][0] > -1e-3 and r["overlap_z_above_deck_mm"][1] < NUB_H + 1e-3, r
            else:
                assert v < 1e-3, (name, x, y, press, v)
            gap = POCKET_DEPTH - NUB_H
            r["room_over_nub_mm"] = round(rec["measured"]["depth_mm"] - NUB_H, 3)
            assert r["room_over_nub_mm"] > gap - 0.02, r
            rec[f"key_{press:.2f}"] = r
        rec["press_each_side_mm"] = {f"{press:.2f}": {
            "A": round((key_sizes(press)["A_corner_to_flat_mm"] - rec["measured"]["A_corner_to_flat_mm"]) / 2, 3),
            "B": round((key_sizes(press)["B_across_corners_mm"] - rec["measured"]["B_across_corners_mm"]) / 2, 3)}
            for press in presses}
        out.append(rec)
    return out


def compare_byu_vcl(path):
    """The 0.05 mm key against byu-vcl's deck_clip_key_v2_1_tri_w10.4_c0.1.step (key frame, as drawn there)."""
    theirs = cq.importers.importStep(str(path)).val()
    ours = clip_key(KEY_PRESS)
    return {"file": Path(path).name, "ours_mm3": round(ours.Volume(), 2), "theirs_mm3": round(theirs.Volume(), 2),
            "ours_not_theirs_mm3": round(ours.cut(theirs).Volume(), 4), "theirs_not_ours_mm3": round(theirs.cut(ours).Volume(), 4)}


def export(name, shape, tol=0.01):
    cq.exporters.export(cq.Workplane().add(shape), str(HERE / f"{name}.step"))
    cq.exporters.export(cq.Workplane().add(shape), str(HERE / f"{name}.stl"), tolerance=tol, angularTolerance=0.1)


def main():
    import argparse
    import trimesh
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--byu-vcl-step", type=Path, help="byu-vcl's deck_clip_key_v2_1_tri_w10.4_c0.1.step, to compare")
    args = ap.parse_args()

    presses = (KEY_PRESS,) + tuple(FIT_TEST)
    keys = {}
    for press in presses:
        name = "deck_clip_key" if press == KEY_PRESS else f"deck_clip_key_{press:.2f}"
        k = key(press)
        export(name, k)
        bb = k.BoundingBox()
        keys[name] = {"step": f"{name}.step", "stl": f"{name}.stl", **key_sizes(press),
                      "bbox_mm": [round(v, 2) for v in (bb.xlen, bb.ylen, bb.zlen)], "volume_mm3": round(k.Volume(), 1)}
    pocket = {"corner_radius_mm": POCKET_R, "depth_mm": POCKET_DEPTH, **{k: v for k, v in key_sizes(0.0).items()
                                                                        if k.startswith(("A_", "B_"))}}
    parts = {}
    sources = {"coupon_tray": HERE.parents[1] / "copper" / "cad" / "coupon_tray.step"}
    for name in POCKETS:
        src = sources.get(name, HERE / f"{name}.step")
        shape = cq.importers.importStep(str(src)).val()
        mesh = trimesh.load(src.with_suffix(".stl"), force="mesh")
        parts[name] = {"file": str(src.relative_to(HERE.parents[1])), "pockets": check_part(name, shape),
                       "keys_in_the_model": fit_in_part(name, shape, mesh, presses)}
    c = CLIP
    barb_x = c["pill_w"] / 2 + c["barb_u"]
    out = {
        "made_by": "deck_keys.py (CadQuery " + cq.__version__ + ")", "units": "mm",
        "deck": {"slot_pitch_x": PITCH_X, "slot_pitch_y": PITCH_Y, "slot_w": SLOT_W, "slot_l": SLOT_L,
                 "slot_w_measured": SLOT_W_MEAS,
                 "plate_t_in_step": DECK_T, "slot_centres": f"X = {GRID_X0} + {PITCH_X} n, Y = {GRID_Y0} + {PITCH_Y} m "
                 "(CubOS frame of Ben's 2026-10-02 calibration; best estimate, about +/-1 mm in X and +/-2 mm in Y)",
                 "evidence": GRID_EVIDENCE},
        "key": {"source": "byu-vcl modules/electromagnetic-capper/v2/cad/build.py at 00b9825, build_key(top='tri', "
                          "pill_w=10.4, marks=3): the clip-in key of vertical-cloud-lab/byu-vcl#354",
                "pill_mm": [PILL_W, PILL_L], "pill_depth_below_deck_top_mm": -c["rigid_bottom"],
                "pill_clearance_in_measured_slot_mm": round(SLOT_W_MEAS - PILL_W, 3),
                "latch": {"arm_t_mm": c["arm_t"], "barb_ramps_deg_from_vertical": c["ramp_deg"],
                          "barbs_across_mm": round(2 * barb_x, 2),
                          "barb_reach_past_measured_slot_edge_mm": round(barb_x - SLOT_W_MEAS / 2, 3),
                          "deck_thickness_held_mm": [c["deck_min"], c["deck_max"]],
                          "reaches_below_deck_top_mm": -c["key_bottom"]},
                "nub_h_mm": NUB_H, "nub_lead_in_mm": NUB_LEAD, "triangle_circumradius_mm": TRI_R,
                "key_height_mm": KEY_H,
                "dimples": "3 at the arm-root end (the 10.4 mm width) and one per 0.05 mm of press at the barb end",
                "print": "latch end on the bed, nub up, as the STLs are", "files": keys},
        "pocket": pocket, "checks": {"min_wall_mm": MIN_WALL, "min_ceiling_mm": MIN_CEILING}, "parts": parts,
        "keys_needed": {n: len(v) for n, v in POCKETS.items()},
        "hold_down": hold_down(),
    }
    if args.byu_vcl_step:
        out["key"]["vs_byu_vcl"] = compare_byu_vcl(args.byu_vcl_step)
    (HERE / "deck_keys.json").write_text(json.dumps(out, indent=1) + "\n")
    for n, v in parts.items():
        for pk, fit in zip(v["pockets"], v["keys_in_the_model"]):
            print(n, (pk["x"], pk["y"]), pk["wall_and_ceiling_solid_pct"], pk["underside_on_deck_pct"], fit["measured"],
                  fit["press_each_side_mm"], {k: fit[k] for k in fit if k.startswith("key_")})
    print(json.dumps(keys, indent=1))
    if args.byu_vcl_step:
        print(out["key"]["vs_byu_vcl"])


if __name__ == "__main__":
    main()
