"""How the fast-track machine is fixed to its bench and the room (#409): the bench, the gantry's foot plates and the
base frame's hold-down bolts, the laser's chocks, the fiber mast's base plate, the cylinder stand's floor anchors and
second restraint, and the bench's floor anchors and wall ties.

The numbers here are shared by the CAD (ft_model.build adds these parts) and the structural model
(analysis/fea/ft_fixture.py), so both use the same plates, bolts and bench. Each function returns a list of
(name, shape, color key, part id, group) for ft_model's add(); world mm, the bench top at z = zb.

Part ids (parts.csv): B1 the bench, B2 the front-post foot plates and their bolts, B3 the base frame's hold-down
bolts, B4 the laser's chocks, B5 the fiber mast's base plate, brackets and the boom's wall tie, B6 the cylinder
stand's anchors and second restraint, B7 the bench's floor clips and anchors, B8 the threaded inserts in the top for
the chocks, B9 the cabinet stand's base plates (drawn in ft_electrical.stand), B10 the base frame's knee braces. The
bench's model and every bought part's source are in parts.csv and analysis/out/fea/fixturing.md.
"""
from __future__ import annotations

import math

import cadquery as cq

V = cq.Vector
IN = 25.4

# --------------------------------------------------------------------------------------------------------------------
# The bench (B1). A steel-frame workbench with a 1-3/4 in. maple butcher-block top, 72 x 36 in., on leveling feet;
# parts.csv B1 has the model chosen (Global Industrial 606987BL), its page and the alternatives. The front edge stays where the drawn bench's was
# (y -360) and the left end too (x -866, 6 mm further out than before, 11 mm clear of the laser's left side), so
# the bench grows 124 mm to the back (the laser's rear block and plugs come onto it) and 323 mm to the right.
# --------------------------------------------------------------------------------------------------------------------
BENCH = dict(
    L=72.0 * IN, D=36.0 * IN, top_t=1.75 * IN,        # 1828.8 x 914.4 x 44.45
    x0=-866.0, y0=-360.0,                               # the top's left and front edges (world)
    height=36.0 * IN,                                   # floor to the top's surface, leveled: 36 in., the floor the gas
                                                        # subsystem draws (gv_model.FLOOR_DROP 914.4); keep them equal
    leg=(2.0 * IN, 0.075 * IN),                         # square tube legs: side, wall (Global: 2 in. square, 14 ga)
    leg_in=(38.0, 38.0),                                # the legs' outer faces in from the top's ends and edges
    rail=(2.0 * IN, 1.0 * IN, 0.075 * IN),              # top rails (aprons) under the top: height, width, wall (14 ga)
    low_z=6.0 * IN,                                     # the lower rails' (shelf frame's) center above the floor
    low=(1.5 * IN, 1.0 * IN, 0.075 * IN),               # lower rails: height, width, wall
    foot=(2.5 * IN, 0.25 * IN),                         # the legs' foot plates: square, thick (anchor holes)
    leveler=(0.5 * IN, 2.0 * IN, 1.0 * IN),             # leveling foot: thread, pad diameter, thread showing
    wood=dict(E_L=12.6e3, E_R=1.65e3, E_T=0.82e3, G_LR=1.40e3, G_LT=0.80e3, G_RT=0.27e3,
              nu_LR=0.42, nu_LT=0.47, nu_RT=0.71, rho=705.0, src="USDA FPL Wood Handbook (FPL-GTR-282, 2021), "
              "Tables 5-1 and 5-3a: sugar maple at 12 % MC, E 12.6 GPa, ratios E_R/E_L 0.132, E_T/E_L 0.065, "
              "G_LR/E_L 0.111, G_LT/E_L 0.063, G_RT/E_L 0.021; specific gravity 0.63 (705 kg/m3)"),
    steel=dict(E=200e3, nu=0.29, rho=7850.0),
)
BENCH["z_floor"] = None                                 # set from zb: zb - height


def bench_box(zb):
    """(x0, x1, y0, y1, z0, z1) of the top."""
    b = BENCH
    return (b["x0"], b["x0"] + b["L"], b["y0"], b["y0"] + b["D"], zb - b["top_t"], zb)


def bench_legs_xy():
    """The four legs' centers (x, y)."""
    b = BENCH
    x0, x1, y0, y1 = b["x0"], b["x0"] + b["L"], b["y0"], b["y0"] + b["D"]
    s = b["leg"][0]
    ix, iy = b["leg_in"]
    return [(x0 + ix + s / 2, y0 + iy + s / 2), (x1 - ix - s / 2, y0 + iy + s / 2),
            (x0 + ix + s / 2, y1 - iy - s / 2), (x1 - ix - s / 2, y1 - iy - s / 2)]


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def _tube(x0, x1, y0, y1, z0, z1, t, axis):
    """Rectangular tube between the corners, wall t, open along axis."""
    b = _box(x0, x1, y0, y1, z0, z1)
    if axis == "x":
        return b.cut(_box(x0 - 1, x1 + 1, y0 + t, y1 - t, z0 + t, z1 - t))
    if axis == "y":
        return b.cut(_box(x0 + t, x1 - t, y0 - 1, y1 + 1, z0 + t, z1 - t))
    return b.cut(_box(x0 + t, x1 - t, y0 + t, y1 - t, z0 - 1, z1 + 1))


def _cyl(r, p, d, L):
    return cq.Solid.makeCylinder(r, L, V(*p), V(*d))


def _comp(shapes):
    return cq.Compound.makeCompound(list(shapes))


def bench_frame_members(zb):
    """The frame as boxes for the FE and the CAD: legs (z), top rails (x, y), lower rails (x, y), foot plates.
    Returns dict(kind -> [(x0, x1, y0, y1, z0, z1, wall, axis)])."""
    b = BENCH
    zf = zb - b["height"]
    zt = zb - b["top_t"]                                # the top's underside
    s, tw = b["leg"]
    rh, rw, rt = b["rail"]
    lh, lw, lt = b["low"]
    fs, ft = b["foot"]
    lev = b["leveler"][2]
    legs = bench_legs_xy()
    xs = sorted({round(p[0], 3) for p in legs})
    ys = sorted({round(p[1], 3) for p in legs})
    out = dict(legs=[], rails=[], low=[], feet=[])
    zl0 = zf + lev + ft                                 # the legs stand on their foot plates over the levelers
    for (x, y) in legs:
        out["legs"].append((x - s / 2, x + s / 2, y - s / 2, y + s / 2, zl0, zt, tw, "z"))
        out["feet"].append((x - fs / 2, x + fs / 2, y - fs / 2, y + fs / 2, zl0 - ft, zl0, 0.0, "z"))
    for y in ys:                                        # top rails along x, flush with the legs' outer faces
        yo = y - s / 2 if y == ys[0] else y + s / 2 - rw
        out["rails"].append((xs[0] + s / 2, xs[1] - s / 2, yo, yo + rw, zt - rh, zt, rt, "x"))
        out["low"].append((xs[0] + s / 2, xs[1] - s / 2, yo, yo + lw, b["low_z"] + zf - lh / 2, b["low_z"] + zf + lh / 2,
                           lt, "x"))
    for x in xs:                                        # top rails along y (the ends)
        xo = x - s / 2 if x == xs[0] else x + s / 2 - rw
        out["rails"].append((xo, xo + rw, ys[0] + s / 2, ys[1] - s / 2, zt - rh, zt, rt, "y"))
        out["low"].append((xo, xo + lw, ys[0] + s / 2, ys[1] - s / 2, b["low_z"] + zf - lh / 2, b["low_z"] + zf + lh / 2,
                           lt, "y"))
    return out


def bench(zb):
    """The bench: top, legs, top and lower rails, foot plates and leveling feet (B1)."""
    b = BENCH
    x0, x1, y0, y1, z0, z1 = bench_box(zb)
    top = _box(x0, x1, y0, y1, z0, z1)
    fm = bench_frame_members(zb)
    frame = [_tube(*m[:6], m[6], m[7]) for k in ("legs", "rails", "low") for m in fm[k]]
    feet = [_box(*m[:6]) for m in fm["feet"]]
    zf = zb - b["height"]
    th, pad, lev = b["leveler"]
    levs = []
    for (x, y) in bench_legs_xy():
        levs.append(_cyl(pad / 2, (x, y, zf), (0, 0, 1), 8.0).fuse(_cyl(th / 2, (x, y, zf + 8.0), (0, 0, 1), lev - 8.0 + 12.0)))
    return [("Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1)", top, "wood", "B1", "bench"),
            ("Bench frame: 2 in. square 14 ga legs, top and lower rails, bolted (B1)", _comp(frame), "steel_gray", "B1", "bench"),
            ("Bench foot plates, 2-1/2 in. square, with anchor holes (B1)", _comp(feet), "steel_gray", "B1", "bench"),
            ("Bench leveling feet, 1/2-13 (B1)", _comp(levs), "black", "B1", "bench")]


# --------------------------------------------------------------------------------------------------------------------
# The front posts' foot plates (B2): 5/8 in. 6061-T651, 150 x 130, under each 45 mm front post, in place of round 3's
# 3/8 in. L feet. Four M8 through-bolts into the bench top (heads on the plate, fender washers and nylon-insert nuts
# under the top), the post's M12 end tap pulled down by a flat head from below, and two 30-4302 brackets, one on each
# side face of the post, screwed into M6 taps in the plate. The plate's back edge stops 2.5 mm short of the front base
# rail.
# --------------------------------------------------------------------------------------------------------------------
FOOT = dict(t=5.0 / 8.0 * IN, w=150.0, front=85.0, back=45.0, bolt_dx=57.0, bolt_y=(-67.0, 27.0), bolt_d=8.0,
            bolt_hole=9.0, washer=(8.4, 32.0, 2.0))     # w: along x; front/back: from the post's axis along y


def front_foot_plates(ux, hp, y_f, ry0, h, zb):
    """The plates, bolts and brackets under the front posts (world)."""
    import ef_tslot as T
    f = FOOT
    t = f["t"]
    zt_bot = zb - BENCH["top_t"]
    plates, bolts, under, brk, scr, nut = [], [], [], [], [], []
    for x in ux:
        p = _box(x - f["w"] / 2, x + f["w"] / 2, y_f - f["front"], y_f + f["back"], zb, zb + t)
        p = p.cut(_cyl(6.6, (x, y_f, zb - 1), (0, 0, 1), t + 2))                          # M12 clearance
        p = p.cut(cq.Solid.makeCone(12.5, 6.5, 6.0, V(x, y_f, zb - 0.01), V(0, 0, 1)))    # countersink (ISO 10642)
        for dx in (-f["bolt_dx"], f["bolt_dx"]):
            for dy in f["bolt_y"]:
                p = p.cut(_cyl(f["bolt_hole"] / 2, (x + dx, y_f + dy, zb - 1), (0, 0, 1), t + 2))
                bolts.append(_cyl(6.5, (x + dx, y_f + dy, zb + t), (0, 0, 1), 5.3)              # M8 hex head (est.)
                             .fuse(_cyl(4.0, (x + dx, y_f + dy, zt_bot - 14.0), (0, 0, 1), t + BENCH["top_t"] + 14.0)))
                wi, wo, wt = f["washer"]
                under.append(_cyl(wo / 2, (x + dx, y_f + dy, zt_bot - wt), (0, 0, 1), wt)
                             .fuse(_cyl(6.5, (x + dx, y_f + dy, zt_bot - wt - 8.0), (0, 0, 1), 8.0)))   # washer + nut
        for sx in (-1, 1):
            p = p.cut(_cyl(2.5, (x + sx * (hp + 15.0), y_f, zb + t - 12.0), (0, 0, 1), 13.0))   # M6 tap
            b_, s_, n_ = T.bracket((x + sx * hp, y_f, zb + t), (0, 0, 1), (sx, 0, 0), "30-4302", (45, 30))
            brk.append(b_)
            scr += s_
            nut.append(n_[0])                                                                 # the post's 13129
        plates.append(p)
        scr.append(cq.Solid.makeCone(12.0, 6.0, 6.0, V(x, y_f, zb + 0.2), V(0, 0, 1)).fuse(
            cq.Solid.makeCylinder(6.0, 35.0, V(x, y_f, zb + 0.2))))                            # M12 x 35 flat head
    return [("Front-post foot plates: 5/8 in. 6061-T651, 150 x 130 (2) (B2)", _comp(plates), "alu_dark", "B2", "frame"),
            ("Foot-plate through-bolts: 8 x M8 x 80 hex, class 8.8 (B2)", _comp(bolts), "ss_dark", "B2", "frame"),
            ("Foot-plate bolts under the bench top: fender washers and nylon-insert nuts (B2)", _comp(under), "ss_dark",
             "B2", "frame"),
            ("Front-post brackets on the foot plates: 80/20 30-4302 (4) (B2)", _comp(brk), "alu", "B2", "frame"),
            ("Front-post foot screws: M12 x 35 flat heads (2), bracket M6 button heads (8) (B2)", _comp(scr),
             "ss_dark", "B2", "frame"),
            ("Front-post bracket T-nuts: 80/20 13129 (4) (B2)", _comp(nut), "ss_dark", "B2", "frame")]


# --------------------------------------------------------------------------------------------------------------------
# The base frame's hold-down bolts (B3): three M6 socket heads a base rail, up through the bench top from under it
# (fender washers) into 13117 T-nuts in the rail's bottom slot.
# --------------------------------------------------------------------------------------------------------------------
BASE_BOLTS_DX = (-250.0, 0.0, 250.0)                    # along each base rail from the frame's center x


def base_rail_bolts(xc, ry, h, zb):
    import ef_tslot as T
    zt_bot = zb - BENCH["top_t"]
    out, nuts = [], []
    for y in ry:
        for dx in BASE_BOLTS_DX:
            x = xc + dx
            out.append(_cyl(5.0, (x, y, zt_bot - 6.0), (0, 0, 1), 6.0)
                       .fuse(_cyl(3.0, (x, y, zt_bot), (0, 0, 1), BENCH["top_t"] + 12.0))
                       .fuse(_cyl(9.0, (x, y, zt_bot - 7.6), (0, 0, 1), 1.6)))
            nuts.append(T._onto(T.tnut_13117(), (x, y, zb + 2.38), (0, 0, -1), (1, 0, 0)))
    return [("Base-frame hold-down: 6 x M6 x 60 SHCS up through the bench top, fender washers (B3)", _comp(out),
             "ss_dark", "B3", "frame"),
            ("Base-frame hold-down T-nuts: 80/20 13117 in the base rails' bottom slots (6) (B3)", _comp(nuts), "ss_dark",
             "B3", "frame")]


# --------------------------------------------------------------------------------------------------------------------
# The laser's chocks (B4): six 6061 angles, 80 long, round the IPG chassis at 1 mm, each held by two button heads in
# E-Z Lok threaded inserts for hardwood (B8). The chassis lifts straight out; nothing is screwed to it. Two stops on
# each side of the body, one on the front panel's face (mid-width, between the gas panel's feet and the handles) and
# one behind the rear block. The bench's left end is 28 mm from the chassis, so the two left stops are 1 x 1 x 1/8 in.
# with #10 screws; the rest 2 x 2 x 1/4 in. with 1/4-20 screws.
# --------------------------------------------------------------------------------------------------------------------
CHOCK = dict(a=2.0 * IN, t=0.25 * IN, L=80.0, gap=2.0, small=(1.0 * IN, 0.125 * IN))   # 2 mm: a front-panel screw
#                                                                         head stands 1.5 mm proud (IPG chassis model)


def _angle_chock(face, sg, c, axis, zb, small=False):
    """An angle chock beside a chassis face (world). face: the face's coordinate along axis ('x' or 'y'); sg: +1 or -1,
    the way out of the chassis along axis; c: the chock's center along the other axis. Returns (angle, screws)."""
    a, t = CHOCK["small"] if small else (CHOCK["a"], CHOCK["t"])
    L, g = CHOCK["L"], CHOCK["gap"]
    rs, rh = (2.4, 4.5) if small else (3.2, 5.5)       # #10 or 1/4-20: shank and head radius
    n0, n1, n2 = face + sg * g, face + sg * (g + t), face + sg * (g + a)
    ns = sorted((n0, n1)), sorted((n0, n2))
    ns_mid = face + sg * (g + t + (a - t) / 2)
    def bx(nr, cr, zr):
        if axis == "x":
            return _box(nr[0], nr[1], cr[0], cr[1], zr[0], zr[1])
        return _box(cr[0], cr[1], nr[0], nr[1], zr[0], zr[1])
    ang = bx(ns[0], (c - L / 2, c + L / 2), (zb, zb + a)).fuse(bx(ns[1], (c - L / 2, c + L / 2), (zb, zb + t)))
    sc = []
    for dc in (-L / 4, L / 4):
        xy = (ns_mid, c + dc) if axis == "x" else (c + dc, ns_mid)
        ang = ang.cut(_cyl(rs + 0.2, (xy[0], xy[1], zb - 1.0), (0, 0, 1), t + 2.0))
        sc.append(_cyl(rh, (xy[0], xy[1], zb + t), (0, 0, 1), 3.0).fuse(_cyl(rs, (xy[0], xy[1], zb + t - 19.0),
                                                                             (0, 0, 1), 19.0)))
    return ang, sc


def laser_chocks(lx, ly, zb, body_w=448.0, depth=497.0, block=(110.0, 358.0), panel_t=3.0):
    """lx, ly: the chassis' center x and its front panel's face y (it faces -y); the body runs back +y, the rear block
    flush with the chassis' -x side (world), as lo_parts.ylr_sm_6u places it."""
    xl, xr = lx - body_w / 2, lx + body_w / 2
    yb = ly + panel_t
    yr = ly + depth                                    # the body's back face; the block runs on to yr + block[0]
    chocks, screws = [], []
    for face, sg, c, axis, sm in ((xl, -1, yb + 90.0, "x", True),         # left side, near the front
                                  (xr, 1, yb + 90.0, "x", False),         # right side, near the front
                                  (xl, -1, yr + block[0] - 60.0, "x", True),   # left side, along the rear block
                                  (xr, 1, yr - 70.0, "x", False),         # right side, near the back
                                  (ly, -1, lx - 60.0, "y", False),        # front, on the panel's face (mid-width)
                                  (yr + block[0], 1, xl + 45.0, "y", False)):  # back, behind the block's left end
        ch, s_ = _angle_chock(face, sg, c, axis, zb, sm)
        chocks.append(ch)
        screws += s_
    return [("Laser chocks: 6061 angle, 80 long, 2 mm off the chassis: 4 x 2 x 2 x 1/4 in., 2 x 1 x 1 x 1/8 in. (B4)",
             _comp(chocks), "alu_dark", "B4", "bench"),
            ("Laser chock screws: 8 x 1/4-20 x 3/4 and 4 x #10-24 x 5/8 button heads into E-Z Lok inserts (B4, B8)",
             _comp(screws), "ss_dark", "B4", "bench")]


# --------------------------------------------------------------------------------------------------------------------
# The base frame's knee braces (B10, #409 FEA): the back posts stand on the support rail, which stands on four 148 mm
# 30-3030 support posts with one bracket a joint, and the gantry's first modes ride on those posts' bending (18 and
# 32 Hz on a rigid bench). One 80/20 30-2565 45 degree support at each support post in its front or back plane (down
# to the base rail) and one in its side plane (down to the cross member): eight, each screwed square into both
# members' slots (one M8 x 16 and a 13025 T-nut an end). They clear the piston stage's bracket plate (x -90..90) and its
# cables, the posts' 30-4302 brackets (5 mm under the support rail's) and the hold-down T-nuts (bottom slots).
# --------------------------------------------------------------------------------------------------------------------
BASE_POST_DX = 275.0                                    # the support posts' centers from the frame's center x


def base_knee_supports(xc, ry, h, zb):
    """h is ft_model's half profile (15). Returns the parts and, for the FE, the eight centerlines [(p0, p1)]."""
    import ef_tslot as T
    kf = T.SUP45["kf"]
    z0 = zb + 2 * h                                     # the base rails' and cross members' top face
    sup, scr, nut, lines = [], [], [], []
    for cx, sx in ((xc - BASE_POST_DX, 1), (xc + BASE_POST_DX, -1)):
        for cy, sy in ((ry[0], 1), (ry[1], -1)):
            fx, fy = cx + sx * h, cy + sy * h            # the post's inner faces
            for pa, na, pb, sb, up in (((fx, cy, z0 + kf), (sx, 0, 0), (fx + sx * kf, cy, z0), (1, 0, 0), (0, 1, 0)),
                                       ((cx, fy, z0 + kf), (0, sy, 0), (cx, fy + sy * kf, z0), (0, 1, 0), (1, 0, 0))):
                s_, sc_, w_, n_ = T.support_45(pa, na, (0, 0, 1), pb, (0, 0, 1), sb, up, series=(30, 30))
                sup.append(s_)
                scr += sc_ + w_
                nut += n_
                lines.append((pa, pb))
    return ([("Base-frame knee braces: 80/20 30-2565 45 degree supports (8), two at each support post (B10)",
              _comp(sup), "tslot", "B10", "frame"),
             ("Base-frame knee brace screws: M8 x 16 SHCS and 8.51 mm washers (16) (B10)", _comp(scr), "ss_dark", "B10",
              "frame"),
             ("Base-frame knee brace T-nuts: 80/20 13025 (16) (B10)", _comp(nut), "ss_dark", "B10", "frame")], lines)


# --------------------------------------------------------------------------------------------------------------------
# The fiber mast's base plate (B5): 1/2 in. 6061-T651, 152 x 145, under the 30-3030 mast, cut and tapped by OSH Cut.
# The mast stands on it on an M8 flat head from below into its end bore, with a 30-4302 bracket on each face (the two
# lo_parts draws, now on the plate, and two more); the plate is through-bolted to the bench top with four M8 (fender
# washers and nylon-insert nuts under the top). It stops 4.7 mm right of the laser's right side, behind the laser's
# right-back chock.
# --------------------------------------------------------------------------------------------------------------------
MAST_PLATE = dict(t=0.5 * IN, dx=(-42.0, 110.0), dy=(-49.0, 96.0), inset=15.0, back=20.0)
# (the plate stops 7 mm short of the trace-cell valve stand, x -225.6; its back bolts' washers under the top stop 4.8 mm
# in front of the bench's back apron, y 491.0)


def mast_base(mx, my, zb, u=(0.0, -1.0)):
    """(mx, my): the mast's axis; u: the run's direction (lo_parts' s axis). Returns the parts."""
    import ef_tslot as T
    f = MAST_PLATE
    t = f["t"]
    x0, x1 = mx + f["dx"][0], mx + f["dx"][1]
    y0, y1 = my + f["dy"][0], my + f["dy"][1]
    zt_bot = zb - BENCH["top_t"]
    p = _box(x0, x1, y0, y1, zb, zb + t)
    p = p.cut(_cyl(4.5, (mx, my, zb - 1), (0, 0, 1), t + 2)).cut(
        cq.Solid.makeCone(8.5, 4.5, 4.0, V(mx, my, zb - 0.01), V(0, 0, 1)))               # M8 flat head, countersunk
    bolts, under = [], []
    i = f["inset"]
    for x in (x0 + i, x1 - i):
        for y in (y0 + i, y1 - f["back"]):
            p = p.cut(_cyl(4.5, (x, y, zb - 1), (0, 0, 1), t + 2))
            bolts.append(_cyl(6.5, (x, y, zb + t), (0, 0, 1), 5.3)
                         .fuse(_cyl(4.0, (x, y, zt_bot - 14.0), (0, 0, 1), t + BENCH["top_t"] + 14.0)))
            under.append(_cyl(16.0, (x, y, zt_bot - 2.0), (0, 0, 1), 2.0)
                         .fuse(_cyl(6.5, (x, y, zt_bot - 10.0), (0, 0, 1), 8.0)))
    brk, scr, nut = [], [], []
    ux, uy = u
    for d in ((-ux, -uy), (uy, -ux)):                  # the -s and -n faces (lo_parts brackets the +s and +n faces)
        b_, s_, n_ = T.bracket((mx + 15.0 * d[0], my + 15.0 * d[1], zb + t), (0, 0, 1), (d[0], d[1], 0), "30-4302")
        brk.append(b_)
        scr += s_
        nut.append(n_[0])
    scr.append(cq.Solid.makeCone(8.0, 4.0, 4.0, V(mx, my, zb + 0.2), V(0, 0, 1)).fuse(
        cq.Solid.makeCylinder(4.0, 25.0, V(mx, my, zb + 0.2))))
    return [("Fiber mast base plate: 1/2 in. 6061-T651, 152 x 145 (B5)", p, "alu_dark", "B5", "optics"),
            ("Mast base plate through-bolts: 4 x M8 x 80 hex, class 8.8 (B5)", _comp(bolts), "ss_dark", "B5", "optics"),
            ("Mast base plate bolts under the bench top: fender washers and nylon-insert nuts (B5)", _comp(under),
             "ss_dark", "B5", "optics"),
            ("Fiber mast: two more 80/20 30-4302 brackets on the plate, its M8 x 25 flat head (B5)", _comp(brk + scr),
             "alu", "B5", "optics"),
            ("Fiber mast bracket T-nuts: 80/20 13117 (2) (B5)", _comp(nut), "ss_dark", "B5", "optics")]


# --------------------------------------------------------------------------------------------------------------------
# The boom's tie to the wall (B5): the mast alone sways at 5.9 Hz on its plate (ft_mast), so the boom's back end, over
# the riser, is held to the room's wall: a Unistrut P1000 channel on two 3/8 in. anchors, and a 2 x 2 x 1/4 in. steel
# angle from the channel onto the boom's top, over its last 60 mm, with two M6 into T-nuts in its slot 36 mm apart (they
# hold the boom's yaw: ft_mast's boom_end tie), and two 1/2-13 bolts into P1010 spring nuts. WALL_Y is an assumption: the bench's back edge 146 mm off the wall, room for the riser (y 607-622) and its
# clamps; measure on site, and with no wall there, a floor-anchored post takes the channel instead.
# --------------------------------------------------------------------------------------------------------------------
WALL_Y = 700.0
UNISTRUT = dict(w=41.3, t=2.66, L=300.0)


def boom_wall_tie(bx, by_end, zb_top, zb):
    """bx: the boom's axis x; by_end: its back end's face (y); zb_top: its top face (z)."""
    c = UNISTRUT
    w, t = c["w"], c["t"]
    y_face = WALL_Y - w
    ch = _box(bx - c["L"] / 2, bx + c["L"] / 2, y_face, WALL_Y, zb_top - w, zb_top)
    ch = ch.cut(_box(bx - c["L"] / 2 - 1, bx + c["L"] / 2 + 1, y_face - 1, WALL_Y - t, zb_top - w + t, zb_top - t))
    ch = ch.cut(_box(bx - c["L"] / 2 - 1, bx + c["L"] / 2 + 1, y_face - 1, y_face + 5, zb_top - w + 11.0, zb_top - 11.0))
    a, ta = 2.0 * IN, 0.25 * IN
    yb = by_end - 60.0                                    # the angle over the boom's last 60 mm
    ang = _box(bx - 30.0, bx + 30.0, y_face - ta, y_face, zb_top - a + ta, zb_top + ta).fuse(
        _box(bx - 30.0, bx + 30.0, yb, y_face, zb_top, zb_top + ta))
    hw = []
    for dx in (-18.0, 18.0):
        hw.append(_cyl(9.5, (bx + dx, y_face - ta - 8.0, zb_top - 20.0), (0, 1, 0), 8.0)
                  .fuse(_cyl(6.35, (bx + dx, y_face - ta, zb_top - 20.0), (0, 1, 0), 30.0)))
    for dy in (12.0, 48.0):                               # the two M6 button heads, 36 mm apart along the boom
        hw.append(_cyl(5.0, (bx, yb + dy, zb_top + ta), (0, 0, 1), 3.3))
    anc = [_cyl(9.5, (x, WALL_Y - t - 7.0, zb_top - w / 2), (0, 1, 0), 7.0).fuse(
        _cyl(4.76, (x, WALL_Y - t, zb_top - w / 2), (0, 1, 0), 70.0)) for x in (bx - 110.0, bx + 110.0)]
    return [("Boom wall tie: Unistrut P1000 channel, 300 long, on the wall (B5; the wall assumed at y 700)", ch, "steel_gray",
             "B5", "optics"),
            ("Boom wall tie: 2 x 2 x 1/4 in. steel angle, 60 wide, onto the boom's top (B5)", ang, "steel_gray", "B5",
             "optics"),
            ("Boom wall tie: 1/2-13 bolts into P1010 spring nuts (2), M6 into the boom's slot (2) (B5)", _comp(hw),
             "ss_dark", "B5", "optics"),
            ("Boom wall tie: channel to the wall, 3/8 in. anchors (2) (B5)", _comp(anc), "ss_dark", "B5", "optics")]


# --------------------------------------------------------------------------------------------------------------------
# The bench's floor anchors (B7): ASCE 7-22 ch. 13 needs them, since the loaded bench is 614 lb, over the 400 lb
# exemption (ft_stability.py). The legs' 2-1/2 in. foot plates stand only 6 mm proud of the 2 in. legs, too little
# for an anchor, so each leg gets a clip under the bench on its inner face (the front legs' back faces, the back legs'
# front faces): 3 x 3 x 3/8 in. A36 angle, 2-1/2 in. wide, standing on the floor just clear of the foot plate and 20
# mm inboard of the leg's center, so the anchor is clear of the end's lower rail for the drill. A 3/8-16 x 4 in. bolt
# goes through the clip, a 5/16 in. spacer (washers) and both walls of the leg (two 13/32 in. holes, drilled on site
# after leveling; the clip's hole is slotted 1 in. tall for the glide's travel), with a nylon-insert nut. One 3/8 x 3
# in. Simpson Titen HD (THD37300H, 2-1/2 in. embedment) goes through the clip's floor leg (1/2 in. hole) into the
# slab. The glides still level the bench, and nothing stands out past the top's edges (at the left end the argon hose
# and cylinders are on the floor).
# --------------------------------------------------------------------------------------------------------------------
CLIP = dict(a=3.0 * IN, t=0.375 * IN, w=2.5 * IN, gap=7.35, bolt_z=55.0, anchor=47.5, inboard=20.0)


def bench_floor_anchors(zb):
    b = BENCH
    zf = zb - b["height"]
    s = b["leg"][0]
    c = CLIP
    a, t, w = c["a"], c["t"], c["w"]
    xmid, ymid = b["x0"] + b["L"] / 2, b["y0"] + b["D"] / 2
    clips, bolts, anc = [], [], []
    for (x, y) in bench_legs_xy():
        sy = 1.0 if y < ymid else -1.0                     # toward the bench's middle in y: the clip's side
        xcl = x + (c["inboard"] if x < xmid else -c["inboard"])
        f = y + sy * (s / 2 + c["gap"])                    # the clip's face on the leg's side, clear of the foot plate
        def yr(d0, d1):
            return tuple(sorted((f + sy * d0, f + sy * d1)))
        cl = _box(xcl - w / 2, xcl + w / 2, *yr(0.0, t), zf, zf + a).fuse(
            _box(xcl - w / 2, xcl + w / 2, *yr(0.0, a), zf, zf + t))
        ay = f + sy * c["anchor"]
        cl = cl.cut(_cyl(6.35, (xcl, ay, zf - 1.0), (0, 0, 1), t + 2.0))
        zb_ = zf + c["bolt_z"]
        cl = cl.cut(_box(x - 5.2, x + 5.2, *yr(-1.0, t + 1.0), zb_ - 12.7, zb_ + 12.7))   # the slot, 13/32 in. wide
        clips.append(cl)
        yh = f + sy * (t + 5.95)                           # the head, outside the clip
        yi = y - sy * s / 2                                # the leg's far wall
        bolts.append(_cyl(9.5, (x, yh, zb_), (0, -sy, 0), 5.95).fuse(
            _cyl(4.76, (x, f + sy * t, zb_), (0, -sy, 0), abs((f + sy * t) - yi) + 10.0)).fuse(
            _cyl(8.0, (x, f, zb_), (0, -sy, 0), c["gap"] - 0.2)).fuse(               # the spacer, washers
            _cyl(8.0, (x, yi, zb_), (0, -sy, 0), 9.5)))                              # the nut
        anc.append(_cyl(9.5, (xcl, ay, zf + t), (0, 0, 1), 7.0).fuse(_cyl(4.76, (xcl, ay, zf - 69.85), (0, 0, 1),
                                                                            69.85 + t)))
    return [("Bench anchor clips: 3 x 3 x 3/8 in. steel angle, 2-1/2 in. wide (4) (B7)", _comp(clips), "steel_gray",
             "B7", "bench"),
            ("Bench anchor clip bolts: 3/8-16 x 4 in. through the legs, spacers, nylon-insert nuts (4) (B7)",
             _comp(bolts), "ss_dark", "B7", "bench"),
            ("Bench floor anchors: 3/8 in. Simpson Titen HD THD37300H through the clips (4) (B7)", _comp(anc),
             "ss_dark", "B7", "bench")]


# --------------------------------------------------------------------------------------------------------------------
# The fixturing's designed contacts, for ft_checks' interference table (substrings of the part names, as JOINTS).
# --------------------------------------------------------------------------------------------------------------------
JOINTS = [
    ("Bench leveling feet", "Bench foot plates", "each glide's 1/2-13 stud in its foot plate's nut"),
    ("Bench leveling feet", "Bench frame", "the glide's stud up into the leg"),
    ("Bench anchor clip bolts", "Bench frame", "3/8-16 through both walls of each leg"),
    ("Bench anchor clip bolts", "Bench anchor clips", "the bolt in the clip's slot"),
    ("Bench floor anchors", "Bench anchor clips", "an anchor through each clip's floor leg"),
    ("Front-post foot plates", "Front-post foot screws", "flat heads countersunk in the plate; bracket screws in its "
     "M6 taps"),
    ("Foot-plate through-bolts", "Bench top", "M8 through the bench top"),
    ("Foot-plate bolts under the bench top", "Foot-plate through-bolts", "washers and nuts on the bolts"),
    ("Front-post bracket T-nuts", "Front-post foot screws", "bracket screws into the T-nuts"),
    ("Base-frame hold-down: 6 x M6", "Bench top", "M6 up through the bench top"),
    ("Base-frame hold-down: 6 x M6", "T-slot base", "M6 into the base rail's bottom slot"),
    ("Base-frame hold-down: 6 x M6", "Base-frame hold-down T-nuts", "M6 into the T-nuts"),
    ("Base-frame knee brace screws", "Base-frame knee brace T-nuts", "M8 into the T-nuts"),
    ("Base-frame knee brace screws", "T-slot base", "M8 into the rails' and posts' slots"),
    ("Base-frame knee brace T-nuts", "T-slot base", "T-nuts in the rails' and posts' slots"),
    ("Laser chock screws", "Bench top", "into E-Z Lok inserts in the top"),
    ("Fiber supports: M6 button heads", "Fiber supports: the spare's reel", "the disc's screws through it"),
    ("Fiber mast base plate", "Fiber mast: two more", "its flat head countersunk; bracket screws in its M6 taps"),
    ("Mast base plate through-bolts", "Bench top", "M8 through the bench top"),
    ("Mast base plate bolts under the bench top", "Mast base plate through-bolts", "washers and nuts on the bolts"),
    ("Fiber mast: two more", "Fiber supports: 80/20 30-3030", "flat head in the mast's end bore; bracket screws in its "
     "slots"),
    ("Fiber mast bracket T-nuts", "Fiber mast: two more", "bracket screws into the T-nuts"),
    ("Fiber mast bracket T-nuts", "Fiber supports: 80/20 30-3030", "T-nuts in the mast's slots"),
    ("Boom wall tie: Unistrut", "Boom wall tie: channel to the wall", "anchors through the channel"),
    ("Boom wall tie: 2 x 2", "Boom wall tie: 1/2-13", "bolts through the angle"),
    ("Boom wall tie: 1/2-13", "Boom wall tie: Unistrut", "bolts into the spring nuts in the channel"),
    ("Boom wall tie: 1/2-13", "Fiber supports: 80/20 30-3030", "M6 into the boom's slot"),
    ("Boom wall tie: 2 x 2", "Fiber supports: 80/20 30-3030", "the angle on the boom's top"),
    ("Cabinet stand screws", "Cabinet stand: two 30 mm", "M8 flat heads in the uprights' end bores; bracket screws in "
     "their slots"),
    ("Cabinet stand base plates", "Cabinet stand screws", "flat heads countersunk; bracket screws in its M6 taps"),
    ("Cabinet stand base plate through-bolts", "Bench top", "M8 through the bench top"),
    ("Cabinet stand bolts under the bench top", "Cabinet stand base plate through-bolts", "washers and nuts on the "
     "bolts"),
    ("Cabinet stand bracket T-nuts", "Cabinet stand screws", "bracket screws into the T-nuts"),
    ("Cabinet stand bracket T-nuts", "Cabinet stand: two 30 mm", "T-nuts in the uprights' slots"),
    # #408 x #409: the table's two legs stand on B9 feet too
    ("Cabinet stand screws", "Cabinet table (#408): two 30 mm", "M8 flat heads in the legs' end bores; bracket screws "
     "in their slots"),
    ("Cabinet stand bracket T-nuts", "Cabinet table (#408): two 30 mm", "T-nuts in the legs' slots"),
    # the supplied 1.8 m cord is drawn flat on the bench (ft_electrical.zaber_cords); on site it is laid over the
    # chock's 1/4 in. leg and the 5/8 in. foot plate it crosses (redrawing its route over them: not done, #409)
    ("Zaber 48 V cord", "Laser chocks", "the cord laid over the chock's 1/4 in. leg (drawn flat)"),
    ("Zaber 48 V cord", "Front-post foot plates", "the cord laid over the foot plate (drawn flat)"),
    ("Zaber 48 V cord", "Foot-plate through-bolts", "the cord laid over the plate's bolt heads (drawn flat)"),
]
