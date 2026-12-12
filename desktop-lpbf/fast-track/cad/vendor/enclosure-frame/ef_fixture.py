"""How the fast-track machine is fixed to its bench and the room (#409): the bench, the gantry's foot plates and the
base frame's hold-down bolts, the laser's chocks, the fiber mast's base plate, the cylinder stand's floor anchors and
second restraint, and the bench's floor anchors and wall ties.

The numbers here are shared by the CAD (ft_model.build adds these parts) and the structural model
(analysis/fea/ft_fixture.py), so both use the same plates, bolts and bench. Each function returns a list of
(name, shape, colour key, part id, group) for ft_model's add(); world mm, the bench top at z = zb.

Part ids (parts.csv): B1 the bench, B2 the front-post foot plates and their bolts, B3 the base frame's hold-down
bolts, B4 the laser's chocks, B5 the fiber mast's base plate, B6 the cylinder stand's anchors and second restraint,
B7 the bench's floor anchors and wall ties, B8 threaded inserts. The bench's model and every bought part's source are
in parts.csv and analysis/out/fea/fixturing.md.
"""
from __future__ import annotations

import math

import cadquery as cq

V = cq.Vector
IN = 25.4

# --------------------------------------------------------------------------------------------------------------------
# The bench (B1). A steel-frame workbench with a 1-3/4 in. maple butcher-block top, 72 x 36 in., on leveling feet;
# see BENCH_SRC for the model chosen and where each number was read. The front edge stays where the drawn bench's was
# (y -360) and the left end too (x -866, 6 mm further out than before, 11 mm clear of the laser's left side), so
# the bench grows 124 mm to the back (the laser's rear block and plugs come onto it) and 323 mm to the right.
# --------------------------------------------------------------------------------------------------------------------
BENCH = dict(
    L=72.0 * IN, D=36.0 * IN, top_t=1.75 * IN,        # 1828.8 x 914.4 x 44.45
    x0=-866.0, y0=-360.0,                               # the top's left and front edges (world)
    height=36.0 * IN,                                   # floor to the top's surface, leveled: 36 in., the floor the gas
                                                        # subsystem draws (gv_model.FLOOR_DROP 914.4); keep them equal
    leg=(1.75 * IN, 0.120 * IN),                        # square tube legs: side, wall (11 ga)
    leg_in=(38.0, 38.0),                                # the legs' outer faces in from the top's ends and edges
    rail=(2.0 * IN, 1.0 * IN, 0.075 * IN),              # top rails (aprons) under the top: height, width, wall (14 ga)
    low_z=6.0 * IN,                                     # the lower rails' (shelf frame's) centre above the floor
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
    """The four legs' centres (x, y)."""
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
            ("Bench frame: 11 ga legs, 14 ga top and lower rails, welded (B1)", _comp(frame), "steel_gray", "B1", "bench"),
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
BASE_BOLTS_DX = (-250.0, 0.0, 250.0)                    # along each base rail from the frame's centre x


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
CHOCK = dict(a=2.0 * IN, t=0.25 * IN, L=80.0, gap=1.0, small=(1.0 * IN, 0.125 * IN))


def _angle_chock(face, sg, c, axis, zb, small=False):
    """An angle chock beside a chassis face (world). face: the face's coordinate along axis ('x' or 'y'); sg: +1 or -1,
    the way out of the chassis along axis; c: the chock's centre along the other axis. Returns (angle, screws)."""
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
    """lx, ly: the chassis' centre x and its front panel's face y (it faces -y); the body runs back +y, the rear block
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
    return [("Laser chocks: 6061 angle, 80 long, 1 mm off the chassis: 4 x 2 x 2 x 1/4 in., 2 x 1 x 1 x 1/8 in. (B4)",
             _comp(chocks), "alu_dark", "B4", "bench"),
            ("Laser chock screws: 8 x 1/4-20 x 3/4 and 4 x #10-24 x 5/8 button heads into E-Z Lok inserts (B4, B8)",
             _comp(screws), "ss_dark", "B4", "bench")]
