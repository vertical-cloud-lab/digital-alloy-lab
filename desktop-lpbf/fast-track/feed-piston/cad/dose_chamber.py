#!/usr/bin/env python
"""Dose chamber ("feed piston") concept for FT-1, issue 422: a rising pocket beside the bed that doses each layer,
swept over the plate by the recoater's 3 mm silicone cord, in place of today's vibrated hopper.

Two beds, one parametric model (CFG below):

  d40  (primary)    the Ø40 bed: a replacement for the Ø40 well block (MK-03) grown 17 mm to -x, with a 30 x 42 R2
                    pocket 36 deep (a 4 mm floor) at x -54..-24; a 9 mm 6061 piston head with a 3 mm fiberglass rope
                    in a 3 x 3 groove; a 3/8 in. thin-wall 304 rod through its own two-O-ring gland in the box floor;
                    a second Zaber X-VSR20A-E01 under the box, 45 mm out to -x of the rod, with an arm to the rod
                    (the bed's X-VSR20A body and rod-end block take the space under the pocket); argon bled up the
                    hollow rod into the plenum under the head, so leakage past the seal goes up, not down.
  t3   (secondary)  the T3 bed, coarser: the T3 block (MK-24) grown 25 mm to -x with a 30 x 52 pocket at x -90..-60;
                    80 mm of piston travel need a 304 sleeve that hangs from the block through the deck plate and
                    the box floor (a floor flange with a silicone boot), and a vertical stage with >= 90 mm of travel
                    (drawn as an envelope).

Frame and numbers as cad/ft_model.py (mm; x along the recoat stroke, powder plane z = 0, FT-1 in its box). The
chamber positions, depths and steps are layout_time.py's (out/layout.md).

    OMP_NUM_THREADS=1 python dose_chamber.py parts       # out/cad/dose_chamber_<bed>.step, .stl, dims_<bed>.json
    OMP_NUM_THREADS=1 python dose_chamber.py fit d40 t3  # interference with ft_model.build("FT-1", bed=...), and the
                                                         # recoater's travel: out/cad/fit_<bed>.json, fit.md
    OMP_NUM_THREADS=1 xvfb-run -a python dose_chamber.py render   # out/cad/*.png (section and overview)
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
FP = HERE.parent                                   # feed-piston/
FT = FP.parent                                     # fast-track/
OUT = FP / "out" / "cad"
sys.path.insert(0, str(FT / "cad"))
import ft_model as M  # noqa: E402
import ft_vendor as VEN  # noqa: E402

box, cyl, rbox, tube, comp, polyline_pipe = M.box, M.cyl, M.rbox, M.tube, M.comp, M.polyline_pipe
P, T3, C, V = M.P, M.T3, M.C, M.V
L = M.levels("FT-1")
Z_DECK = L["deck_top"]                             # -52.7: deck top
Z_FLOOR = L["floor_top"]                           # -62.7: box floor's top face = deck underside
Z_UNDER = L["under"]                               # -64.6: box floor's underside
Z_GLAND = L["gland_bot"]                           # -76.6: underside of a 12 mm gland on the box floor
ZB0 = Z_DECK + P["so_l"]                           # -40.0: well block's underside
IN = 25.4
ROD_OD, ROD_WALL = 3 / 8 * IN, 0.035 * IN          # 3/8 in. x 0.035 in. 304 tube (BOM FPV-08)
ROPE = P["rope"]                                   # 3 mm fiberglass rope in a 3 x 3 groove, as the plates' (H4)
CLR = 0.15                                         # head to pocket wall, a side (estimate: the plates have 0.1)
GREEN = "#2bb24c"                                  # renders: new parts

# ftctl's recoat stage (cad/ft_model.py RC150): carriage x = x0 +- travel/2
RC = M.rc_of("FT-1")
HX_MIN, HX_MAX = RC["x0"] - RC["travel"] / 2, RC["x0"] + RC["travel"] / 2

CFG = {
    "d40": dict(
        label="Ø40 bed (primary)",
        block=(-57.0, 40.0, -40.0, 40.0),          # MK-03 is x -40..40: grown 17 mm to -x (pocket + 3 mm back wall)
        bore_c=(0.0, 0.0),
        pocket=(-54.0, -24.0, -21.0, 21.0),        # layout.md: 30 (x) x 42 (y), 4 mm land to the Ø40.00 bore
        pocket_r=2.0,
        floor_t=4.0,                               # blind pocket, 36 deep; the floor carries the rod's PTFE bushing
        head_t=9.0,
        stroke=20.0,                               # the X-VSR20A's travel
        head_top0=-25.0,                           # head top at the start of a build: 19.6 mm (10 mm coupons, DF 2)
                                                   # + 5 mm for the first fill's leveling (layout.md); -5.0 at the end
        rod=(-45.0, 0.0),                          # 6 mm -x of the pocket's center: 45 mm from the bed's rod, so its
                                                   # gland (x -57..-33) clears MK-07 (x -30..30) by 3 mm
        stage=(-90.0, 0.0),                        # the dose X-VSR20A's platform center: its base clears the bed
                                                   # stage's base (x -32) by 26 mm, its body by 17 mm (x -58 / -41)
        arm_h=25.0,
        cord_off=-12.0, cord_y=(-23.0, 23.0), x_end=23.5, arm_z0=27.0,   # cord: as the Ø40's today (MK-08)
        block_heaters=(("-x", 30.0, 38.0), ("-x", -30.0, 38.0), ("+x", 30.0, 21.0), ("+x", -30.0, 21.0)),
        tc=("front", 0.0, 15.0),                   # the TC moves from the -x face (the pocket is there) to the front
        standoffs_new=((-48.0, 33.0), (-48.0, -33.0)),
    ),
    "t3": dict(
        label="T3 bed (secondary, coarse)",
        block=(-93.0, 68.0, -37.0, 54.0),          # MK-24 is x -68..68: grown 25 mm to -x
        bore_c=T3["c"],
        pocket=(-90.0, -60.0, -17.5, 34.5),        # layout.md: 30 x 52, the X-LSM150B's travel caps it at 31.4 along x
        pocket_r=2.0,
        floor_t=None,                              # through: the chamber continues in a sleeve below the block
        head_t=12.0,
        stroke=80.0,                               # 366 layers x 0.219 mm (three bars, DF 2, layout.md)
        head_top0=-85.0,                           # 80 + 5 mm leveling: -5 at the end
        rod=(-75.0, 8.5),
        sleeve_wall=1.5, sleeve_bot=-100.0,        # 304, 30 x 52 inside; its bottom plate z -106..-100
        cord_off=-22.0, cord_y=(-20.0, 37.0), x_end=59.5, arm_z0=87.0,   # cord: 5 mm further -x than today (-17)
        block_heaters=(("-x", T3["c"][1] - 35.55, 46.0), ("-x", T3["c"][1] + 35.55, 46.0),
                       ("+x", T3["c"][1] - 35.55, 21.0), ("+x", T3["c"][1] + 35.55, 21.0)),
        tc=("front", -30.0, 15.0),
        standoffs_new=((-85.0, T3["c"][1] - 40.0), (-85.0, T3["c"][1] + 40.0)),
        lead_x=-103.0,                             # the block's leads move out from x -95 (the block's end is at -93)
    ),
}


def derived(bed):
    """Numbers that follow from CFG: pocket area, step a layer, plenum growth, rod length, cord travel."""
    c = CFG[bed]
    x0, x1, y0, y1 = c["pocket"]
    a_ch = (x1 - x0) * (y1 - y0) - 4 * (1 - math.pi / 4) * c["pocket_r"] ** 2
    lay = json.loads((FP / "out" / "layout.json").read_text()) if (FP / "out" / "layout.json").exists() else None
    d = dict(pocket_area_mm2=round(a_ch, 1), head_top=(c["head_top0"], c["head_top0"] + c["stroke"]))
    d["cord_x"] = (x0 - 1.5, c["x_end"])           # 1.5 behind the back lip (S_BACK) to 1.5 into the overflow slot
    d["hx"] = (d["cord_x"][0] - c["cord_off"], d["cord_x"][1] - c["cord_off"])
    d["hx_margin"] = (round(d["hx"][0] - HX_MIN, 2), round(HX_MAX - d["hx"][1], 2))
    d["stroke_cord"] = d["cord_x"][1] - d["cord_x"][0]
    d["layout_json"] = bool(lay)
    return d


# --------------------------------------------------------------------------------------------------
# Geometry
# --------------------------------------------------------------------------------------------------
def _pt(name, shape, color, pid, grp="static", note=""):
    return dict(name=name, shape=shape, color=color, pid=pid, grp=grp, note=note)


def head_z(bed, s):
    """Head top and bottom at dose-stage stroke s (0 = the start of a build, chamber full)."""
    c = CFG[bed]
    top = c["head_top0"] + s
    return top, top - c["head_t"]


def block(bed):
    """The replacement well block: the bed's block grown to -x, with the plate bore, the overflow slot, the chamber
    pocket, heater and TC holes moved off the pocket, and (d40) the floor's rod hole."""
    c = CFG[bed]
    bx0, bx1, by0, by1 = c["block"]
    blk = box(bx0, bx1, by0, by1, ZB0, 0.0)
    if bed == "d40":
        blk = blk.cut(cyl(P["bore"] / 2, (0, 0, ZB0 - 1), "z", 42))
        blk = blk.cut(box(P["ovf_x"][0], P["ovf_x"][1], -P["ovf_y"], P["ovf_y"], ZB0 - 1, 1))
    else:
        cx, cy = T3["c"]
        bx_, by_ = T3["bore"]
        blk = blk.cut(rbox(cx - bx_ / 2, cx + bx_ / 2, cy - by_ / 2, cy + by_ / 2, ZB0 - 1, 1, r=T3["bore_r"]))
        blk = blk.cut(box(T3["ovf_x"][0], T3["ovf_x"][1], cy - T3["ovf_y"], cy + T3["ovf_y"], ZB0 - 1, 1))
    x0, x1, y0, y1 = c["pocket"]
    zp = ZB0 + c["floor_t"] if c["floor_t"] else ZB0 - 1
    blk = blk.cut(rbox(x0, x1, y0, y1, zp, 1.0, r=c["pocket_r"]))
    hd, _ = P["heater_hole"]
    zh = ZB0 + 20.0
    for side, y_, dep in c["block_heaters"]:
        if side == "-x":
            blk = blk.cut(cyl(hd / 2, (bx0 - 1, y_, zh), "x", dep + 1))
        else:
            blk = blk.cut(cyl(hd / 2, (bx1 + 1, y_, zh), "-x", dep + 1))
    _, tx, tdep = c["tc"]
    blk = blk.cut(cyl(0.8, (tx, by0 - 1, -8.0), "y", tdep + 1))           # TC Ø1.6 from the front face, z -8
    if bed == "d40":
        rx, ry = c["rod"]
        blk = blk.cut(cyl(6.35 + 0.02, (rx, ry, ZB0 - 1), "z", c["floor_t"] + 2))   # the PTFE bushing's bore
    else:
        for sx in (-85.0, -66.0):                                              # sleeve flange: 4 x M3 taps
            for sy in (-22.0, 39.0):
                blk = blk.cut(cyl(1.25, (sx, sy, ZB0 - 1), "z", 7.0))
        blk = blk.cut(box(bx0 - 1, -73.5, 42.0, by1 + 1, -4.7, 1.0))           # notch under the left exhaust union
                                                                               # (x -123..-74.5, y 43..65, z -3.7 up):
                                                                               # behind the cord's path (y <= 37)
    return blk


def head(bed, s):
    """The piston head: the pocket less CLR a side, a 3 x 3 rope groove at mid height, a socket for the rod from
    below (the rod's top plug carries an M5 stud into a blind tap: no hole through the top face)."""
    c = CFG[bed]
    x0, x1, y0, y1 = c["pocket"]
    r = c["pocket_r"] - CLR
    top, bot = head_z(bed, s)
    h = rbox(x0 + CLR, x1 - CLR, y0 + CLR, y1 - CLR, bot, top, r=r)
    zg = bot + (c["head_t"] - ROPE) / 2
    h = h.cut(M._rrect_ring(x0 + CLR - 1, x1 - CLR + 1, y0 + CLR - 1, y1 - CLR + 1, zg, ROPE, r + 1, ROPE + 1 + CLR))
    rx, ry = c["rod"]
    h = h.cut(cyl(ROD_OD / 2 + 0.05, (rx, ry, bot - 1), "z", 5.0))          # socket, 4 deep
    h = h.cut(cyl(2.1, (rx, ry, bot + 3.9), "z", 4.0))                       # M5 tap for the plug's stud
    rope = M._rrect_ring(x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, zg, ROPE, c["pocket_r"] - 0.02, ROPE + 0.02 + CLR)
    return h, rope, zg


def sleeve_t3():
    """T3 only: the 304 sleeve (30 x 52 inside, 1.5 wall) on a 3-sided top flange under the block (4 x M3, graphite
    gasket), down through cut-outs in the deck and the box floor to its bottom plate with the rod's gland; the floor
    flange on the box's underside and the silicone boot between it and the sleeve (the block's growth moves the
    sleeve, so the floor seal is flexible)."""
    c = CFG["t3"]
    x0, x1, y0, y1 = c["pocket"]
    w = c["sleeve_wall"]
    zb = c["sleeve_bot"]
    out = rbox(x0 - w, x1 + w, y0 - w, y1 + w, zb, ZB0, r=c["pocket_r"] + w)
    sl = out.cut(rbox(x0, x1, y0, y1, zb - 1, ZB0 + 1, r=c["pocket_r"]))
    fl = box(-93.0, x1 + w, -26.0, 43.0, ZB0 - 3.0, ZB0).cut(rbox(x0, x1, y0, y1, ZB0 - 4, ZB0 + 1, r=c["pocket_r"]))
    for sx in (-85.0, -66.0):
        for sy in (-22.0, 39.0):
            fl = fl.cut(cyl(1.7, (sx, sy, ZB0 - 4), "z", 5))
    sl = sl.fuse(fl)
    bp = rbox(x0 - w, x1 + w, y0 - w, y1 + w, zb - 6.0, zb, r=c["pocket_r"] + w)
    rx, ry = c["rod"]
    bp = bp.fuse(cyl(11.0, (rx, ry, zb - 14.0), "z", 8.0))                    # the rod gland's boss, 2 O-rings
    bp = bp.cut(cyl(ROD_OD / 2 + 0.1, (rx, ry, zb - 15.0), "z", 20.0))
    for zz in (zb - 11.0, zb - 5.0):
        bp = bp.cut(tube(ROD_OD / 2 + 1.35, ROD_OD / 2 + 0.05, (rx, ry, zz), "z", 1.6))
    # cut-outs (3 mm round the sleeve) in the deck and the box floor; the floor flange and boot
    cut = rbox(x0 - w - 3, x1 + w + 3, y0 - w - 3, y1 + w + 3, Z_UNDER - 1, Z_DECK + 1, r=5.0)
    ffl = rbox(x0 - w - 13, x1 + w + 13, y0 - w - 13, y1 + w + 13, Z_UNDER - 3.0, Z_UNDER, r=8.0).cut(
        rbox(x0 - w - 3, x1 + w + 3, y0 - w - 3, y1 + w + 3, Z_UNDER - 4, Z_UNDER + 1, r=5.0))
    boot = rbox(x0 - w - 6, x1 + w + 6, y0 - w - 6, y1 + w + 6, -92.0, Z_UNDER - 3.0, r=6.0).cut(
        rbox(x0 - w - 0.01, x1 + w + 0.01, y0 - w - 0.01, y1 + w + 0.01, -93.0, Z_UNDER, r=c["pocket_r"] + w))
    boot = boot.cut(rbox(x0 - w - 4, x1 + w + 4, y0 - w - 4, y1 + w + 4, -88.0, Z_UNDER - 2.0, r=5.0))
    return sl, bp, cut, ffl, boot


def dose_drive_d40(s):
    """d40: the dose rod, the union and PFA line, the gland, the arm on the second X-VSR20A, its riser."""
    c = CFG["d40"]
    rx, ry = c["rod"]
    xd, yd = c["stage"]
    top, bot = head_z("d40", s)
    pt_top = Z_GLAND - 3.0 - c["arm_h"]                  # the dose platform's top at the top of its stroke
    base = pt_top - P["vs_h"] - c["stroke"]               # -197.6: fixed
    pt = base + P["vs_h"] + s
    rod_top = bot + 4.0
    rod_bot = pt - 15.0                                  # into the 3/8 in. side of the reducing union
    rod = tube(ROD_OD / 2, ROD_OD / 2 - ROD_WALL, (rx, ry, rod_bot), "z", rod_top - rod_bot)
    rod = rod.cut(cyl(0.75, (rx, ry - 6, bot - 1.5), "y", 12))              # 2 x Ø1.5 cross holes into the plenum
    plug = cyl(ROD_OD / 2 - ROD_WALL, (rx, ry, rod_top - 6.0), "z", 6.0).fuse(cyl(2.5, (rx, ry, rod_top), "z", 3.9))
    arm = box(xd - 28.0, rx + 10.0, yd - 16.0, yd + 16.0, pt, pt + c["arm_h"])
    arm = arm.cut(cyl(ROD_OD / 2 + 0.05, (rx, ry, pt - 1), "z", c["arm_h"] + 2))
    arm = arm.cut(box(rx, rx + 11.0, ry - 0.75, ry + 0.75, pt + 5.0, pt + c["arm_h"] + 1))   # clamp slit, +x
    for dx in (-25.0, 25.0):
        for dy in (-12.5, 12.5):
            arm = arm.cut(cyl(3.3, (xd + dx, yd + dy, pt - 1), "z", c["arm_h"] + 2))
    cscr = cyl(3.5, (rx + 6.0, ry - 16.0, pt + 15.0), "-y", 4.0)              # M4 clamp screw's head (-y face)
    un = [cyl(8.7, (rx, ry, pt - 16.0), "z", 16.0), cyl(7.9, (rx, ry, pt - 28.0), "z", 12.0),
          cyl(5.6, (rx, ry, pt - 38.0), "z", 10.0)]
    pfa = polyline_pipe([(rx, ry, pt - 38.0), (rx, ry, pt - 48.0), (rx - 10.0, ry - 40.0, pt - 60.0),
                         (-120.0, -72.0, pt - 60.0), (-170.0, -72.0, pt - 40.0)], 1.6)
    gl = box(rx - 12.0, rx + 12.0, ry - 22.0, ry + 22.0, Z_GLAND, Z_UNDER).cut(
        cyl(ROD_OD / 2 + 0.1, (rx, ry, Z_GLAND - 1), "z", 14))
    for zz in (Z_GLAND + 2.5, Z_GLAND + 7.5):
        gl = gl.cut(tube(ROD_OD / 2 + 1.35, ROD_OD / 2 + 0.05, (rx, ry, zz), "z", 1.6))
    gsc = comp([cyl(3.5, (rx, ry + sy, Z_GLAND - 4.0), "z", 4.0) for sy in (-16.0, 16.0)])
    bush = tube(6.35, ROD_OD / 2 + 0.05, (rx, ry, ZB0), "z", c["floor_t"]).fuse(
        tube(9.0, ROD_OD / 2 + 0.05, (rx, ry, ZB0 - 1.5), "z", 1.5))
    fixed, moving = VEN.zaber_x_vsr20a(s, parts=True)
    rot = lambda sh: sh.rotate(V(0, 0, 0), V(0, 0, 1), -90).translate(V(xd, yd, base))  # noqa: E731 housing to -x
    zb_ = P["bench_z"] + 2 * 15.0
    riser = box(xd - 32.0, xd + 32.0, yd - 32.0, yd + 32.0, zb_ + 10.0, base)
    ry0, ry1 = P["deck_c"][1] - P["rail_dy"], P["deck_c"][1] + P["rail_dy"]
    ext = box(-170.0, -90.5, ry0 - 15.0, ry1 + 15.0, zb_, zb_ + 10.0)
    cuts = [cyl(7.0, (rx, ry, Z_UNDER - 1), "z", Z_DECK - Z_UNDER + 2)]      # Ø14 through the box floor and deck
    cuts += [cyl(2.25, (rx, ry + sy, Z_UNDER - 1), "z", 2.0 + 8.0) for sy in (-16.0, 16.0)]   # M4: floor, deck taps
    parts = [
        _pt("Dose rod, 3/8 x 0.035 in. 304 tube, 2 x Ø1.5 cross holes under the head (FPV-08)", rod, C["ss"], "FPV-08",
            "dose"),
        _pt("Dose rod top plug with M5 stud, 304, welded (FPV-08b)", plug, C["ss_dark"], "FPV-08b", "dose"),
        _pt("Dose arm and rod clamp, 6061, on the dose X-VSR20A's platform, 4 x M6 (FPV-11)", arm, C["alu_dark"],
            "FPV-11", "dose"),
        _pt("Dose arm clamp screw, M4", cscr, C["ss_dark"], "FPV-11", "dose"),
        _pt("Reducing union 3/8 to 1/8 in. on the rod's end: argon into the rod (FPV-20)", comp(un), C["ss"], "FPV-20",
            "dose"),
        _pt("Argon bleed line, 1/8 in. PFA, a service loop to the gas panel's needle valve (FPV-20)", pfa, C["gas"],
            "FPV-20", "dose"),
        _pt("Dose rod gland, 304, two FKM O-rings, 2 x M4 into deck taps (FPV-10)", gl, C["ss_dark"], "FPV-10"),
        _pt("Dose gland screws, M4 x 20 with bonded seals (2)", gsc, C["ss_dark"], "FPV-10"),
        _pt("Rod bushing in the pocket's floor, flanged PTFE, 3/8 in. bore (FPV-09)", bush, C["white"], "FPV-09"),
        _pt("Zaber X-VSR20A-E01 dose stage (second; FPV-01)", rot(fixed), C["zaber"], "FPV-01"),
        _pt("Dose X-VSR20A platform", rot(moving), C["zaber_top"], "FPV-01", "dose"),
        _pt("Dose stage riser, 6061, 64 x 64 x 35 (FPV-12)", riser, C["alu"], "FPV-12"),
        _pt("Bracket plate extension, 6061 10 mm, bolted to MK-15's -x edge, on both base rails (FPV-12)", ext, C["alu"],
            "FPV-12"),
    ]
    info = dict(stage_base=round(base, 2), platform_top=(round(base + P["vs_h"], 2), round(pt_top, 2)),
                rod_length=round(rod_top - rod_bot, 1), rod_xy=(rx, ry), stage_xy=(xd, yd),
                arm_reach=round(abs(xd - rx), 1))
    return parts, cuts, info


def dose_drive_t3(s):
    """t3 (coarse): rod, clamp block with the argon port, arm, a vertical stage envelope (>= 90 mm), riser plate."""
    c = CFG["t3"]
    rx, ry = c["rod"]
    top, bot = head_z("t3", s)
    zg_bot = c["sleeve_bot"] - 14.0                       # the bottom plate's gland boss underside: -114
    cb_top = zg_bot - 3.0 - (c["stroke"] - s)             # clamp block top: 3 under the gland at the top of the stroke
    cb = cb_top - 20.0
    rod_top = bot + 4.0
    rod_bot = cb + 2.0
    rod = tube(ROD_OD / 2, ROD_OD / 2 - ROD_WALL, (rx, ry, rod_bot), "z", rod_top - rod_bot)
    rod = rod.cut(cyl(0.75, (rx, ry - 6, bot - 1.5), "y", 12))
    clamp = box(rx - 15.0, rx + 15.0, ry - 12.0, ry + 12.0, cb, cb_top).cut(cyl(ROD_OD / 2 + 0.05, (rx, ry, cb + 2.0),
                                                                                   "z", 20))
    port = cyl(5.6, (rx - 15.0, ry, cb + 6.0), "-x", 12.0)                    # 1/8 in. push-in on the -x face
    arm = box(-100.0, rx - 15.0, ry - 12.0, ry + 12.0, cb, cb + 12.0)
    body = box(-160.0, -112.0, ry - 25.0, ry + 25.0, P["bench_z"] + 40.0, -70.0)
    car = box(-112.0, -100.0, ry - 25.0, ry + 25.0, cb - 8.0, cb + 30.0)
    zb_ = P["bench_z"] + 2 * 15.0
    ry0, ry1 = P["deck_c"][1] - P["rail_dy"], P["deck_c"][1] + P["rail_dy"]
    ext = box(-170.0, -90.5, ry0 - 15.0, ry1 + 15.0, zb_, zb_ + 10.0)
    parts = [
        _pt("Dose rod, 3/8 x 0.035 in. 304 tube, 2 x Ø1.5 cross holes (FPV-08)", rod, C["ss"], "FPV-08", "dose"),
        _pt("Rod clamp block with the argon port, 6061 (FPV-11)", clamp, C["alu_dark"], "FPV-11", "dose"),
        _pt("Argon push-in fitting 1/8 in. on the clamp (FPV-20)", port, C["ss"], "FPV-20", "dose"),
        _pt("Arm, stage carriage to the clamp (FPV-11)", arm, C["alu_dark"], "FPV-11", "dose"),
        _pt("Vertical stage, >= 90 mm travel, envelope est. (FPV-02)", body, C["zaber"], "FPV-02"),
        _pt("Vertical stage carriage, envelope est. (FPV-02)", car, C["zaber_top"], "FPV-02", "dose"),
        _pt("Bracket plate extension, 6061 10 mm (FPV-12)", ext, C["alu"], "FPV-12"),
    ]
    info = dict(clamp_z_at_s=(round(cb, 2), round(cb_top, 2)), clamp_top_range=(round(zg_bot - 3.0 - c["stroke"], 2),
                round(zg_bot - 3.0, 2)), rod_length=round(rod_top - rod_bot, 1), rod_xy=(rx, ry),
                drive_travel=c["stroke"], under_box_mm=round(Z_UNDER - (P["bench_z"] + 40.0), 1))
    return parts, [], info


def cord_parts(bed, hx):
    """The recoater with the hopper gone: the carriage bracket and arm as MK-28/MK-08's, the cord re-clamped at
    cord_off from the carriage's center on a 4 mm 304 clamp bar hung from the arm."""
    c = CFG[bed]
    yr = RC["y"]
    car_top = Z_DECK + P["rc_h"]
    cy0, cy1 = c["cord_y"]
    az = c["arm_z0"]
    cx = hx + c["cord_off"]
    foot = box(hx - 20, hx + 20, yr - 22, yr + 18, car_top, car_top + 6)
    upr = box(hx - 20, hx + 20, yr - 22, yr - 14, car_top + 6, az + 8)
    arm = box(min(hx - 8, cx - 2), hx + 8, cy0, yr - 14, az, az + 8)
    clamp = box(cx - 2.0, cx + 2.0, cy0, cy1, P["cord_d"], az)
    cord = cyl(P["cord_d"] / 2, (cx, cy0, P["cord_d"] / 2), "y", cy1 - cy0)
    return [_pt("Carriage bracket and arm, no hopper (MK-28/MK-08 reused, arm re-cut)", comp([foot, upr, arm]),
                C["alu"], "FPV-13", "cord"),
            _pt("Cord clamp bar, 304, 4 mm (FPV-13)", clamp, C["ss_dark"], "FPV-13", "cord"),
            _pt(f"Silicone-cord blade, 3 mm, {cy1 - cy0:g} long", cord, C["silicone"], "M3", "cord")]


def new_parts(bed, s=0.0, hx=None):
    """Every new or changed part for a bed at dose stroke s and carriage hx (None: the cord's start position)."""
    c = CFG[bed]
    d = derived(bed)
    if hx is None:
        hx = d["hx"][0]
    nm = {"d40": "Ø40 well block with the dose pocket, 97 x 80 x 40, 6061 (FPV-04, replaces MK-03)",
          "t3": "T3 well block with the dose pocket, 161 x 91 x 40, 6061 (FPV-05, replaces MK-24)"}[bed]
    parts = [_pt(nm, block(bed), C["hot"], "FPV-04" if bed == "d40" else "FPV-05")]
    hd, rope, zg = head(bed, s)
    parts += [_pt("Dose piston head, 6061, 3 x 3 rope groove (FPV-07)", hd, C["alu"], "FPV-07", "dose"),
              _pt("Fiberglass rope wiper round the head, 3 mm (FPV-18; PTFE braid the alternative)", rope, C["white"], "FPV-18",
                  "dose")]
    hs = []
    zh = ZB0 + 20.0
    bx0, bx1 = c["block"][:2]
    for side, y_, dep in c["block_heaters"]:
        if side == "-x":
            hs.append(cyl(P["heater_d"] / 2, (bx0 + dep - P["heater_l"] - 0.5, y_, zh), "x", P["heater_l"]))
        else:
            hs.append(cyl(P["heater_d"] / 2, (bx1 - dep + 0.5, y_, zh), "x", P["heater_l"]))
    parts.append(_pt("Well-block heaters, 4 x Ø6 x 20, 50 W, moved off the pocket (FPV-21)", comp(hs), C["copper"], "FPV-21"))
    sos = [cyl(P["so_d"] / 2, (x_, y_, Z_DECK), "z", P["so_l"]) for x_, y_ in c["standoffs_new"]]
    parts.append(_pt("Macor standoffs under the block's new end (2, FPV-23)", comp(sos), C["macor"], "FPV-23"))
    parts += _leads(bed)
    if bed == "d40":
        dr, cuts, info = dose_drive_d40(s)
    else:
        sl, bp, cut, ffl, boot = sleeve_t3()
        parts += [_pt("Chamber sleeve, 304, 30 x 52 inside, 1.5 wall, 3-sided top flange, 4 x M3 (FPV-14)", sl,
                      C["ss"], "FPV-14"),
                  _pt("Sleeve bottom plate with the rod gland, 2 FKM O-rings (FPV-14)", bp, C["ss_dark"], "FPV-14"),
                  _pt("Floor flange, 304 3 mm, O-ring face seal, 8 x M5 into deck taps (FPV-15)", ffl, C["ss_dark"],
                      "FPV-15"),
                  _pt("Silicone boot, floor flange to sleeve, band-clamped (FPV-16)", boot, C["rubber"], "FPV-16")]
        dr, cuts, info = dose_drive_t3(s)
        cuts = [cut]
    parts += dr
    parts += cord_parts(bed, hx)
    return parts, cuts, info


def _leads(bed):
    """The block's heater and TC leads, re-routed off the pocket (pipes, as ft_model draws them)."""
    c = CFG[bed]
    bx0, bx1, by0, by1 = c["block"]
    zh = ZB0 + 20.0
    yb = 150.0
    if bed == "d40":
        xl = P["lead_x"]                                                  # stays at x -95: outside the block (-57)
        ys = sorted({y_ for _, y_, _ in c["block_heaters"]})
        w = [polyline_pipe([(bx0 - 2, y_, zh), (xl, y_, zh)], 2.0, smooth=False) for y_ in ys]
        w.append(polyline_pipe([(bx1 + 2, ys[0], zh), (bx1 + 6, ys[0], zh), (bx1 + 6, by1 + 6, zh),
                                (xl, by1 + 6, zh), (xl, yb, -10.0)], 3.0, smooth=False))
        w.append(polyline_pipe([(bx1 + 2, ys[1], zh), (bx1 + 6, ys[1], zh)], 2.0, smooth=False))
        w.append(polyline_pipe([(c["tc"][1], by0 - 2, -8.0), (c["tc"][1], by0 - 4, -8.0), (-30.0, by0 - 4, -8.0),
                                (xl, by0 - 4, -15.0), (xl, ys[0], zh)], 1.2, smooth=False))
    else:
        xl = c["lead_x"]                                                  # out from -95: the block ends at -93
        cy = T3["c"][1]
        yF, yB = cy - 35.55, cy + 35.55
        yfr = by0 - 6.0
        w = [polyline_pipe([(bx1 + 2, yB, zh), (bx1 + 6, yB, zh), (bx1 + 6, yfr, zh), (xl, yfr, zh), (xl, yb, -10.0)],
                           3.0, smooth=False),
             polyline_pipe([(bx1 + 2, yF, zh), (bx1 + 6, yF, zh)], 2.0, smooth=False),
             polyline_pipe([(bx0 - 2, yF, zh), (xl, yF, zh)], 2.0, smooth=False),
             polyline_pipe([(bx0 - 2, yB, zh), (xl, yB, zh)], 2.0, smooth=False),
             polyline_pipe([(c["tc"][1], by0 - 2, -8.0), (c["tc"][1], yfr, -8.0), (xl, yfr, -8.0)], 1.2, smooth=False)]
    return [_pt(f"Well-block heater and TC leads, re-routed (x {xl:g}) (H3)", comp(w), C["cable"], "H3")]


# --------------------------------------------------------------------------------------------------
# The purge: the plenum under the head grows by a dose's volume every layer. Sealed, that step is a pressure dip
# that draws gas, and powder with it, down through the rope; the argon bleed up the rod has to supply it
# --------------------------------------------------------------------------------------------------
P_BOX = 860e2 + 15e2      # Pa: Provo's ~860 mbar ambient (estimate, 1,400 m) + the box's +15 mbar lasing (T3 docstring)
MU_AR, R_AR = 2.27e-5, 208.1   # argon at 300 K: viscosity Pa s (handbook value) and gas constant J/(kg K)
RHO_P = 2680.0                 # AlSi10Mg, kg/m3 (layout_time.py RHO)


def u_mf(d):
    """Minimum fluidization velocity (m/s) by Wen and Yu (1966) for particle size d (m) in argon at P_BOX, 300 K."""
    rho = P_BOX / (R_AR * 300.0)
    ar = d ** 3 * rho * (RHO_P - rho) * 9.81 / MU_AR ** 2
    re = math.sqrt(33.7 ** 2 + 0.0408 * ar) - 33.7
    return re * MU_AR / (rho * d)


def purge(bed):
    c = CFG[bed]
    d = derived(bed)
    lay = json.loads((FP / "out" / "layout.json").read_text())
    rc = [r for r in lay["recoat"] if r["bed"] == bed and abs(r["L_c"] - (c["pocket"][1] - c["pocket"][0])) < 0.5][0]
    delta = rc["delta_mm"]
    t_step = rc["piston"]["dose"]
    a = d["pocket_area_mm2"]
    floor_top = (ZB0 + c["floor_t"]) if c["floor_t"] else c["sleeve_bot"]
    gap0 = head_z(bed, 0.0)[1] - floor_top
    v0 = a * gap0                                                   # mm3: plenum at the start of a build
    dv = a * delta                                                  # mm3 a layer
    out = dict(step_mm=round(delta, 4), step_s=round(t_step, 3), plenum_gap_start_mm=round(gap0, 1),
               plenum_start_cm3=round(v0 / 1e3, 2), plenum_end_cm3=round((v0 + a * c["stroke"]) / 1e3, 1),
               growth_per_layer_mm3=round(dv, 1),
               dip_sealed_start_mbar=round(dv / v0 * P_BOX / 100, 1),   # isothermal, no bleed, no leak
               bleed_to_match_step_mL_min=round(dv / t_step * 60 / 1e3, 1),
               bleed_to_match_0p5s_step_mL_min=round(dv / 0.5 * 60 / 1e3, 1),
               u_mf_mm_s={f"{k} um": round(u_mf(k * 1e-6) * 1e3, 2) for k in (20, 40)})
    q = dv / t_step                                                  # mm3/s
    out["u_superficial_at_match_mm_s"] = round(q / a, 2)
    return out


# --------------------------------------------------------------------------------------------------
# Export
# --------------------------------------------------------------------------------------------------
def export(bed):
    parts, _, info = new_parts(bed, s=0.0)
    asm = cq.Assembly(name=f"dose_chamber_{bed}")
    for k, p in enumerate(parts):
        asm.add(p["shape"], name=f"{k:02d}_{p['pid']}", color=cq.Color(*[int(p["color"][i:i + 2], 16) / 255
                                                                         for i in (1, 3, 5)]))
    step = OUT / f"dose_chamber_{bed}.step"
    asm.save(str(step))
    import trimesh
    meshes = []
    for p in parts:
        vs, ts = p["shape"].tessellate(0.2, 0.4)
        if ts:
            meshes.append(trimesh.Trimesh([(v.x, v.y, v.z) for v in vs], ts, process=False))
    stl = OUT / f"dose_chamber_{bed}.stl"
    trimesh.util.concatenate(meshes).export(stl)
    d = derived(bed)
    d.update(info)
    d["purge"] = purge(bed)
    d["parts"] = [dict(name=p["name"], pid=p["pid"], volume_mm3=round(p["shape"].Volume(), 1),
                       bbox=[round(v, 1) for v in _bb(p["shape"])]) for p in parts]
    (OUT / f"dims_{bed}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False))
    print(f"{bed}: {step.name} {step.stat().st_size / 1e6:.2f} MB, {stl.name} {stl.stat().st_size / 1e6:.2f} MB")


def _bb(s):
    b = s.BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


# --------------------------------------------------------------------------------------------------
# Fit checks
# --------------------------------------------------------------------------------------------------
REPLACED = {   # FT-1's parts the variant takes out (name prefixes)
    "d40": ("Well block, Ø40.00 bore (MK-03)", "Well-block heaters", "Well-block thermocouple",
            "Well-block heater and TC leads", "Hopper, ", "Vibration motor", "Cord clamp", "Silicone-cord blade",
            "Carriage bracket and arm"),
    "t3": ("Well block 136 x 91", "Well-block heaters", "Well-block thermocouple", "Well-block heater and TC leads",
           "Hopper, ", "Vibration motor", "Cord clamp", "Silicone-cord blade", "Carriage bracket and arm"),
}
MODIFIED = ("Deck plate", "Saginaw SCE-16EL1208SSLP 304 box")   # get the variant's holes and cut-outs


def _bb_gap(a, b):
    return max(a[0] - b[1], b[0] - a[1], a[2] - b[3], b[2] - a[3], a[4] - b[5], b[4] - a[5])


def _inter(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:                                   # noqa: BLE001
        return float("nan")


def fit(bed):
    """Every new part against every FT-1 part it could touch: the dose stroke's ends against the bed piston's ends
    (pz +5 and -15), the cord's sweep against the box's insides."""
    t0 = time.time()
    c = CFG[bed]
    d = derived(bed)
    ft = M.build("FT-1", bed=bed, monitoring=True)
    print(f"{bed}: FT-1 built, {len(ft)} parts, {time.time() - t0:.0f} s", flush=True)
    keep = [p for p in ft if not p.name.startswith(REPLACED[bed]) and p.sub != "keepout"]
    dropped = sorted({p.name for p in ft if p.name.startswith(REPLACED[bed])})
    _, cuts, _ = new_parts(bed, 0.0)
    for p in keep:                                      # the variant's holes in the deck and the box floor
        if p.name.startswith(MODIFIED) and cuts:
            bbp = _bb(p.shape)
            for cu in cuts:
                if _bb_gap(bbp, _bb(cu)) < 0:
                    p.shape = p.shape.cut(cu)
    res = dict(bed=bed, dropped=dropped, hits=[], near=[], cord=dict(), positions=[])
    seen = {}
    for s in (0.0, c["stroke"]):
        new, _, _ = new_parts(bed, s)
        for pz in (P["pz_top"], P["pz_bot"]):
            res["positions"].append(dict(dose_stroke=s, bed_pz=pz))
            for p in keep:
                sh = p.shape.translate(V(0, 0, pz)) if p.group == "piston" else p.shape
                bbp = _bb(sh)
                for q in new:
                    if q["grp"] == "cord":
                        continue
                    if q["grp"] != "dose" and p.group != "piston" and (s, pz) != (0.0, P["pz_top"]):
                        continue                         # static against static: once
                    bbq = _bb(q["shape"])
                    g = _bb_gap(bbp, bbq)
                    if g > 6.0:
                        continue
                    key = (q["name"], p.name)
                    if g < 0:
                        v = _inter(q["shape"], sh)
                        if v > 1e-3:
                            r = seen.get(key)
                            if r is None or v > r["volume_mm3"]:
                                seen[key] = dict(new=q["name"], ft1=p.name, volume_mm3=round(v, 3), dose_stroke=s,
                                                 bed_pz=pz)
                            continue
                    if q["grp"] == "dose" or p.group == "piston":
                        try:
                            dist = q["shape"].distance(sh)
                        except Exception:       # noqa: BLE001
                            dist = float("nan")
                        if dist < 5.0:
                            k2 = ("near",) + key
                            r = seen.get(k2)
                            if r is None or dist < r["gap_mm"]:
                                seen[k2] = dict(new=q["name"], ft1=p.name, gap_mm=round(dist, 2), dose_stroke=s,
                                                bed_pz=pz)
        print(f"{bed}: s={s:g} done, {time.time() - t0:.0f} s", flush=True)
    res["hits"] = sorted([v for k, v in seen.items() if k[0] != "near"], key=lambda r: -r["volume_mm3"])
    res["near"] = sorted([v for k, v in seen.items() if k[0] == "near"], key=lambda r: r["gap_mm"])
    # the recoater: travel, and the cord's sweep (bracket, arm, clamp, cord over the whole stroke) against the box
    hx0, hx1 = d["hx"]
    sweep = []
    for q0, q1 in zip(cord_parts(bed, hx0), cord_parts(bed, hx1)):
        for k, (s0, s1) in enumerate(zip(q0["shape"].Solids(), q1["shape"].Solids())):   # each solid's own sweep
            b0, b1 = _bb(s0), _bb(s1)
            sweep.append((q0["name"] + (f" [{k}]" if len(q0["shape"].Solids()) > 1 else ""),
                          box(min(b0[0], b1[0]), max(b0[1], b1[1]), b0[2], b0[3], b0[4], b0[5])))
    chits = []
    for p in keep:
        if p.sub in ("recoater",) or p.group == "recoater":
            continue
        bbp = _bb(p.shape)
        for nm, sw in sweep:
            if _bb_gap(bbp, _bb(sw)) < 0:
                v = _inter(sw, p.shape)
                if v > 1e-3:
                    chits.append(dict(sweep=nm, ft1=p.name, volume_mm3=round(v, 2)))
    res["cord"] = dict(cord_x=d["cord_x"], hx=d["hx"], stage_hx=(round(HX_MIN, 2), round(HX_MAX, 2)),
                       margin_mm=d["hx_margin"], stroke=d["stroke_cord"], sweep_hits=chits,
                       back_lip=c["pocket"][0], note="cord's lowest point 1.5 mm behind the back lip at the start, "
                       "1.5 mm into the overflow slot at the end (layout_time.py S_BACK)")
    res["seconds"] = round(time.time() - t0, 1)
    (OUT / f"fit_{bed}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(f"{bed}: {len(res['hits'])} interferences, {len(res['near'])} near misses (< 5 mm), "
          f"{len(chits)} cord-sweep hits, {res['seconds']} s")
    return res


def fit_md():
    rows = ["# Fit checks: the dose chamber's new parts against FT-1's (dose_chamber.py fit)", ""]
    for bed in ("d40", "t3"):
        f = OUT / f"fit_{bed}.json"
        if not f.exists():
            continue
        r = json.loads(f.read_text())
        rows += [f"## {CFG[bed]['label']}", "",
                 f"Checked at the dose stroke's two ends against the bed piston's two ends (pz +5 and -15); FT-1's "
                 f"parts taken out: {', '.join(r['dropped'])}. The variant's holes and cut-outs are cut from the deck "
                 f"plate and the box first.", "", "Interferences (volume, mm³):", ""]
        if r["hits"]:
            rows += ["| New part | FT-1 part | mm³ | dose stroke | bed pz |", "|---|---|---:|---:|---:|"]
            rows += [f"| {h['new']} | {h['ft1']} | {h['volume_mm3']:g} | {h['dose_stroke']:g} | {h['bed_pz']:g} |"
                     for h in r["hits"]]
        else:
            rows.append("none")
        rows += ["", "Near misses (< 5 mm, moving parts):", ""]
        if r["near"]:
            rows += ["| New part | FT-1 part | gap (mm) | dose stroke | bed pz |", "|---|---|---:|---:|---:|"]
            rows += [f"| {h['new']} | {h['ft1']} | {h['gap_mm']:g} | {h['dose_stroke']:g} | {h['bed_pz']:g} |"
                     for h in r["near"]]
        else:
            rows.append("none")
        cd = r["cord"]
        rows += ["", f"Recoater: the cord runs x {cd['cord_x'][0]:g} to {cd['cord_x'][1]:g} ({cd['stroke']:g} mm), "
                     f"the carriage hx {cd['hx'][0]:g} to {cd['hx'][1]:g} of the X-LSM150B's {cd['stage_hx'][0]:g} to "
                     f"{cd['stage_hx'][1]:g}: {cd['margin_mm'][0]:g} mm spare at the -x end, {cd['margin_mm'][1]:g} at "
                     f"the +x end. Sweep (bracket, arm, clamp and cord over the stroke) against the box's insides: "
                     + ("clear." if not cd["sweep_hits"] else
                        "; ".join(f"{h['sweep']} x {h['ft1']} {h['volume_mm3']:g} mm³" for h in cd["sweep_hits"])), ""]
    (OUT / "fit.md").write_text("\n".join(rows) + "\n")
    print("wrote fit.md")


# --------------------------------------------------------------------------------------------------
# Renders
# --------------------------------------------------------------------------------------------------
SEC_KEEP = ("Deck plate", "Saginaw SCE-16EL1208SSLP 304 box", "Rod gland plate", "Piston rod", "Rod-end block",
            "Zaber X-VSR20A-E01 piston stage", "X-VSR20A platform", "Substrate", "Heater plate", "Macor",
            "Overflow cup", "Slot nozzle", "Exhaust collector", "Piston-stage bracket", "Fiberglass rope wiper",
            "Fibreglass rope wiper", "T-slot base and support rails", "Lead terminal block")


def _section_xz(shape, y):
    import numpy as np
    try:
        sec = cq.Workplane("XZ", origin=(0, y, 0)).add(shape).section()
    except Exception:                                   # noqa: BLE001
        return []
    out = []
    for f in sec.faces().vals():
        polys = []
        for wire in [f.outerWire()] + list(f.innerWires()):
            pts = []
            for e in wire.Edges():
                n = 2 if e.geomType() == "LINE" else 16
                q = [(p.x, p.z) for p in (e.positionAt(t) for t in np.linspace(0, 1, n))]
                if pts and (q[-1][0] - pts[-1][0]) ** 2 + (q[-1][1] - pts[-1][1]) ** 2 < \
                        (q[0][0] - pts[-1][0]) ** 2 + (q[0][1] - pts[-1][1]) ** 2:
                    q = q[::-1]
                pts += q
            polys.append(pts)
        out.append(polys)
    return out


def render_section(bed, ft=None):
    """Section at the dose rod's y through the block, chamber, head, rod, gland, arm and both stages."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path
    c = CFG[bed]
    ys = c["rod"][1]
    ft = ft if ft is not None else M.build("FT-1", bed=bed, monitoring=False)
    _, cuts, _ = new_parts(bed, 0.0)
    fig, axs = plt.subplots(1, 2, figsize=(15, 8.6), sharey=True)
    for ax, s, ttl in ((axs[0], 0.0, "start of a build: chamber full"), (axs[1], c["stroke"], "end of a build")):
        new, _, _ = new_parts(bed, s)
        pz = 0.0 if s == 0 else (-10.0 if bed == "d40" else -11.0)
        items = []
        for p in ft:
            if p.name.startswith(REPLACED[bed]) or not p.name.startswith(SEC_KEEP):
                continue
            sh = p.shape
            if p.name.startswith(MODIFIED):
                for cu in cuts:
                    sh = sh.cut(cu)
            if p.group == "piston":
                sh = sh.translate(V(0, 0, pz))
            items.append((sh, p.color, "#9aa3ab", 0.55))
        for q in new:
            if q["grp"] == "cord":
                continue
            items.append((q["shape"], q["color"], "#1b5e20", 1.0))
        for sh, col, ec, a in items:
            for polys in _section_xz(sh, ys):
                verts, codes = [], []
                for pts in polys:
                    if len(pts) < 3:
                        continue
                    verts += pts + [pts[0]]
                    codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1) + [Path.CLOSEPOLY]
                if verts:
                    ax.add_patch(PathPatch(Path(verts, codes), facecolor=col, edgecolor=ec, lw=0.7, alpha=a))
        x0, x1 = c["pocket"][:2]
        top, bot = head_z(bed, s)
        ax.annotate(f"head top z {top:g}", xy=(x0 + 2, top), xytext=(x0 - 95, top + 25), fontsize=8,
                    arrowprops=dict(arrowstyle="-", lw=0.6))
        ax.axhline(0, color="#d22b2b", lw=0.6, ls=":")
        ax.set_title(f"{CFG[bed]['label']}: {ttl} (dose stroke {s:g} mm, bed pz {pz:g})", fontsize=10)
        ax.set_xlim(-185, 75)
        ax.set_ylim(-250 if bed == "d40" else -255, 35)
        ax.set_aspect("equal")
        ax.set_xlabel("x (mm), the recoat stroke runs to +x")
        ax.grid(True, lw=0.3, alpha=0.4)
    axs[0].set_ylabel("z (mm), powder plane at 0")
    fig.suptitle(f"Dose chamber concept, section at y = {ys:g}: green outline = new or changed parts; gray outline = "
                 "FT-1 as drawn (deck and box floor with the variant's holes)", fontsize=10)
    fig.tight_layout()
    fn = OUT / f"section_{bed}.png"
    fig.savefig(fn, dpi=110, bbox_inches="tight")
    plt.close(fig)
    print("wrote", fn.name)
    return ft


def render_overview(bed, ft=None):
    """3D view from below-front-left: the box translucent, the cassette, both stages, the new parts in color."""
    sys.path.insert(0, str(FT / "cad"))
    import numpy as np
    import pyvista as pv
    import ft_render as R
    from PIL import Image
    ft = ft if ft is not None else M.build("FT-1", bed=bed, monitoring=False)
    new, cuts, _ = new_parts(bed, 0.0)
    pl = R.plotter((1400, 950))
    keep_sub = ("cassette", "gas", "recoater", "drive", "enclosure", "frame")
    for p in ft:
        if p.name.startswith(REPLACED[bed]) or p.sub not in keep_sub:
            continue
        if p.sub == "enclosure" and not p.name.startswith(("Saginaw SCE-16EL1208SSLP 304 box",)):
            continue
        if p.sub == "frame" and not p.name.startswith("T-slot base"):
            continue
        sh = p.shape
        if p.name.startswith(MODIFIED):
            for cu in cuts:
                sh = sh.cut(cu)
        m = R.tess(sh, 0.5)
        if m is None:
            continue
        op = 0.18 if p.sub == "enclosure" else (0.45 if p.sub in ("frame",) else 0.9)
        pl.add_mesh(m, color=R.hex2rgb("#c9ced4"), opacity=op, **R.MAT)
    for q in new:
        m = R.tess(q["shape"], 0.3)
        if m is None:
            continue
        pl.add_mesh(m, color=R.hex2rgb(q["color"]), opacity=1.0, **R.MAT)
        fe = m.extract_feature_edges(feature_angle=40, boundary_edges=False, non_manifold_edges=False,
                                     manifold_edges=False)
        if fe.n_points:
            pl.add_mesh(fe, color=R.hex2rgb(GREEN), line_width=1.6)
    R.cam(pl, dict(pos=(-560, -640, -300), focal=(-60, 15, -105), view_angle=30))
    img = pl.screenshot(return_img=True)
    pl.close()
    sub = {"d40": "Ø40 block grown to -x with a 30 x 42 pocket; head, rope and hollow rod; own gland in the box floor; "
                  "second X-VSR20A 45 mm out to -x with an arm to the rod; argon up the rod (blue); cord re-clamped",
           "t3": "T3 block grown 25 mm to -x with a 30 x 52 pocket; 304 sleeve through the deck and the box floor "
                 "(flange and boot); a >= 90 mm vertical stage (envelope); leads moved to x -103"}[bed]
    img = R.caption(img, f"Dose chamber on FT-1, {CFG[bed]['label']}: colored = new or changed, gray = FT-1 as drawn",
                    sub)
    fn = OUT / f"overview_{bed}.png"
    Image.fromarray(np.asarray(img)).save(fn)
    print("wrote", fn.name)


CLEAR_FT1 = ("Zaber X-VSR20A", "X-VSR20A", "Piston-stage bracket plate", "Rod-end block", "Rod gland plate", "Lead terminal",
             "Lead pigtail", "Heater and TC cable", "T-slot base and support rails")


def clearances(bed, ft):
    """Static gaps (mm) between the dose drive's parts and the bed piston's drive under the box, chamber full and the
    bed piston at both ends: the fit check reports touching pairs and moving near misses; this adds the static ones."""
    new, _, _ = new_parts(bed, 0.0)
    out = []
    for q in new:
        if q["grp"] == "cord" or _bb(q["shape"])[5] > -60.0:
            continue
        bq = _bb(q["shape"])
        for p in ft:
            if not p.name.startswith(CLEAR_FT1):
                continue
            for pz in ((P["pz_top"], P["pz_bot"]) if p.group == "piston" else (0.0,)):
                sh = p.shape.translate(V(0, 0, pz)) if pz else p.shape
                if _bb_gap(bq, _bb(sh)) > 30.0:
                    continue
                try:
                    d_ = q["shape"].distance(sh)
                except Exception:                       # noqa: BLE001
                    continue
                out.append(dict(new=q["name"], ft1=p.name, gap_mm=round(d_, 2), bed_pz=pz))
    best = {}
    for r in out:
        k = (r["new"], r["ft1"])
        if k not in best or r["gap_mm"] < best[k]["gap_mm"]:
            best[k] = r
    res = sorted(best.values(), key=lambda r: r["gap_mm"])
    (OUT / f"clear_{bed}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(f"{bed}: static clearances under the box:", [(r["new"][:30], r["ft1"][:30], r["gap_mm"]) for r in res[:6]])
    return res


def render():
    sys.path.insert(0, str(FT / "cad"))
    import ft_render as R
    R._warm_up()
    for bed in ("d40", "t3"):
        ft = M.build("FT-1", bed=bed, monitoring=False)
        clearances(bed, ft)
        render_section(bed, ft)
        render_overview(bed, ft)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "parts"
    beds = sys.argv[2:] or ["d40", "t3"]
    if what == "parts":
        for b in beds:
            export(b)
    elif what == "fit":
        for b in beds:
            fit(b)
        fit_md()
    elif what == "fitmd":
        fit_md()
    elif what == "render":
        render()
    elif what == "section":
        for b in beds:
            render_section(b)
    elif what == "overview":
        sys.path.insert(0, str(FT / "cad"))
        import ft_render as R
        R._warm_up()
        for b in beds:
            render_overview(b)
    else:
        raise SystemExit(__doc__)
