#!/usr/bin/env python3
"""The knob set's made parts on the mill (Jan 1): programs, fixtures and tools, and a job for ../sim/gsim.py per part.

    /tmp/venv/bin/python -P cam.py          -> programs/*.nc; sim/<part>/job.json (+ STLs)
    for p in MK-10e MK-10h MK-10g MK-10f; do xvfb-run -a /tmp/venv/bin/python -P ../sim/gsim.py sim/$p/job.json; done

All on the DM-1 with its 6 in. vise, in the part frames of knob.py (the STEPs in step/). Every toolpath is the tool's
center (no cutter compensation). MK-10e is simulated for the +x bracket; the -x bracket's programs are the same
code with x mirrored (X words negated, arcs' sense swapped), written beside them. MK-10k (the knob) is a lathe job:
programs/MK-10k.nc, not simulated (README).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import knob as K  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon, box as sbox  # noqa: E402
from shapely.geometry.polygon import orient  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

cq, V = K.cq, K.V
PROG, SIM = HERE / "programs", HERE / "sim"
IN = 25.4

DM1 = {"name": "Haas DM-1", "travel": {"X": [-508, 0], "Y": [-406, 0], "Z": [-394, 0]},
       "table": {"size": [660, 381], "top_z_machine": -496.0, "center_xy_machine": [-254, -203]},
       "spindle_nose": [[0, 60, 70], [60, 400, 110]], "rapid_mm_min": 25400}
VISE_TOP = 5.5 * IN                             # the vise's jaw tops above the table (as MK-10c; measure it)
JAW_W, JAW_T = 152.4, 38.1                      # 6 in. jaws, 1-1/2 in. thick

TOOLS = {
    "15": dict(name="T15 2 in. face mill", type="face", d=50.8, flute_len=6.0, shank_d=44.0, gauge_len=90.0,
               holder=[[6.0, 40.0, 25.4], [40.0, 74.0, 22.0], [74.0, 90.0, 31.75]], S=3000, F=1200),
    "21": dict(name="T21 1/2 in. 3-flute end mill, 2 in. flutes (long)", type="flat", d=12.7, flute_len=50.8,
               shank_d=12.7, gauge_len=125.0, holder=[[63.0, 110.0, 20.0], [110.0, 125.0, 31.75]], S=7000, F=1400),
    "22": dict(name="T22 1/4 in. 3-flute end mill, 1 in. flutes (long)", type="flat", d=6.35, flute_len=25.4,
               shank_d=6.35, gauge_len=95.0, holder=[[32.0, 80.0, 14.0], [80.0, 95.0, 31.75]], S=9000, F=600),
    "23": dict(name="T23 3/16 in. 2-flute end mill", type="flat", d=4.7625, flute_len=12.7, shank_d=4.7625,
               gauge_len=85.0, holder=[[22.0, 70.0, 12.0], [70.0, 85.0, 31.75]], S=10000, F=500),
    "5": dict(name="T5 1/4 in. 90 deg spot drill", type="spot", d=6.35, point_angle=90, flute_len=10.0, shank_d=6.35,
              gauge_len=85.0, holder=[[30.0, 70.0, 14.0], [70.0, 85.0, 31.75]], S=3000, F=300),
    "16": dict(name="T16 3.3 mm jobber drill (M4 tap drill)", type="drill", d=3.3, point_angle=118, flute_len=36.0,
               shank_d=3.3, gauge_len=95.0, holder=[[42.0, 80.0, 14.0], [80.0, 95.0, 31.75]], S=4000, F=400),
    "17": dict(name="T17 M4 x 0.7 spiral point tap (through holes), tapping collet", type="tap", d=4.0,
               flute_len=13.0, shank_d=4.0, gauge_len=100.0, holder=[[45.0, 85.0, 16.0], [85.0, 100.0, 31.75]],
               S=600, F=420),
    "18": dict(name="T18 M4 x 0.7 spiral flute bottoming tap (blind holes), tapping collet", type="tap", d=4.0,
               flute_len=13.0, shank_d=4.0, gauge_len=100.0, holder=[[45.0, 85.0, 16.0], [85.0, 100.0, 31.75]],
               S=600, F=420),
    "24": dict(name="T24 5.0 mm jobber drill", type="drill", d=5.0, point_angle=118, flute_len=52.0, shank_d=5.0,
               gauge_len=110.0, holder=[[60.0, 95.0, 14.0], [95.0, 110.0, 31.75]], S=3500, F=400),
    "25": dict(name="T25 2.5 mm jobber drill", type="drill", d=2.5, point_angle=118, flute_len=30.0, shank_d=2.5,
               gauge_len=90.0, holder=[[36.0, 75.0, 14.0], [75.0, 90.0, 31.75]], S=5000, F=250),
    "26": dict(name="T26 4.2 mm jobber drill", type="drill", d=4.2, point_angle=118, flute_len=43.0, shank_d=4.2,
               gauge_len=100.0, holder=[[50.0, 85.0, 14.0], [85.0, 100.0, 31.75]], S=4000, F=400),
}
PT = {t: (TOOLS[t]["d"] / 2) / math.tan(math.radians(59.0)) for t in ("16", "24", "25", "26")}   # drill points


def f(v):
    s = ("%.3f" % v).rstrip("0")
    return "0." if s in ("-0.", "0.") else s


class Prog:
    def __init__(self, number, title, mirror=False):
        self.lines = ["%", "O%05d (%s)" % (number, title.upper())]
        self.m = -1.0 if mirror else 1.0

    def c(self, txt):
        t = txt.replace("Ø", "DIA ").replace("±", "+-").replace("°", " DEG").replace(";", ",")
        self.lines.append("(%s)" % t.upper().replace("(", "[").replace(")", "]"))

    def __call__(self, txt):
        self.lines.append(txt)

    def xy(self, x, y):
        return "X%s Y%s" % (f(self.m * x), f(y))

    def tool(self, t, note):
        T = TOOLS[str(t)]
        self.c("T%s %s: %s" % (t, T["name"], note))
        self("T%s M06" % t)
        self("G00 G90 G17 G21 G54 S%d M03" % T["S"])
        return T

    def start(self, t, x, y, z_clear):
        self("G00 %s" % self.xy(x, y))
        self("G43 H%02d Z%s M08" % (int(t), f(z_clear)))

    def end_tool(self, z_clear):
        self("G00 Z%s M09" % f(z_clear))
        self("M05")
        self("G28 G91 Z0.")
        self("G90")

    def holes(self, t, note, pts, cyc, z_clear):
        """a canned cycle (G81/G83/G84 text without X Y) at each (x, y); G98: back to z_clear between holes"""
        self.tool(t, note)
        self.start(t, pts[0][0], pts[0][1], z_clear)
        self("G98 %s %s" % (cyc.split()[0], self.xy(*pts[0])) + " " + " ".join(cyc.split()[1:]))
        for p in pts[1:]:
            self(self.xy(*p))
        self("G80")
        self.end_tool(z_clear)

    def loop(self, pts, z, z_from, feed, ramp=30.0):
        """a closed loop of (x, y) points at depth z, ramped down from z_from along its first `ramp` mm of path,
        then once round at z and the ramp's stretch again; the tool ends over the first point at z"""
        pts = list(pts)
        if pts[0] != pts[-1]:
            pts.append(pts[0])
        seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
        L = sum(seg)
        rl = min(ramp, 0.9 * L)
        self("G01 Z%s F%s" % (f(z_from), f(feed)))
        s = 0.0
        for (a, b), d in zip(zip(pts, pts[1:]), seg):
            s += d
            zz = z if s >= rl else z_from + (z - z_from) * s / rl
            self("G01 %s Z%s F%s" % (self.xy(*b), f(zz), f(feed)))
        s = 0.0
        for (a, b), d in zip(zip(pts, pts[1:]), seg):
            if s >= rl:
                break
            s += d
            self("G01 %s" % self.xy(*b))

    def text(self):
        return "\n".join(self.lines + ["M30", "%"]) + "\n"


def ring_pts(ring, tol=0.01):
    """a shapely ring as a list of (x, y): arcs as chords within tol of the arc (shapely splits them), lines whole"""
    return [(round(x, 4), round(y, 4)) for x, y in ring.simplify(tol).coords]


def rough_levels(tops, z_bot, step):
    """levels from the highest top down to z_bot, at most `step` apart, landing exactly on every top"""
    tops = sorted(set([t for t in tops if t > z_bot] + [z_bot]), reverse=True)
    out = []
    for a, b in zip(tops, tops[1:]):
        n = max(1, math.ceil((a - b) / step - 1e-9))
        out += [a - (a - b) * (k + 1) / n for k in range(n)]
    return out


def clear_level(p, region, z, z_prev, so, feed, z_clear, order_key=None):
    """contour-parallel clearing of `region` (where the tool's center may go) at depth z: rings of region shrunk by
    k x so, each ramped in from z_prev; a retract to z_clear between rings"""
    k, rings = 0, []
    while True:
        r = region.buffer(-k * so, 64)
        if r.is_empty:
            break
        for poly in getattr(r, "geoms", [r]):
            poly = orient(poly, -1.0)                    # climb milling round an outside: clockwise
            rings.append(poly.exterior)
            rings += list(poly.interiors)
        k += 1
    for rg in rings:
        pts = ring_pts(rg)
        p("G00 %s" % p.xy(*pts[0]))
        p("G00 Z%s" % f(z_prev + 1.0))
        p.loop(pts, z, z_prev + 0.0, feed)
        p("G00 Z%s" % f(z_clear))
    return len(rings)


def export(shape, path):
    cq.exporters.export(cq.Workplane().add(shape), str(path), tolerance=0.03, angularTolerance=0.1)


def box(x0, x1, y0, y1, z0, z1):
    return K.box(x0, x1, y0, y1, z0, z1)


def vise(jaw_axis, faces, z_top, z_bed, along=(-JAW_W / 2, JAW_W / 2), center=0.0):
    """two vise jaws (WCS) clamping across jaw_axis ('X' or 'Y') at the two face coordinates, their tops at z_top"""
    lo, hi = faces
    a0, a1 = along[0] + center, along[1] + center
    if jaw_axis == "Y":
        return [("vise fixed jaw", box(a0, a1, hi, hi + JAW_T, z_bed, z_top), "wcs", "#5a6b7a"),
                ("vise moving jaw", box(a0, a1, lo - JAW_T, lo, z_bed, z_top), "wcs", "#6d7f8f")]
    return [("vise fixed jaw", box(hi, hi + JAW_T, a0, a1, z_bed, z_top), "wcs", "#5a6b7a"),
            ("vise moving jaw", box(lo - JAW_T, lo, a0, a1, z_bed, z_top), "wcs", "#6d7f8f")]


def mat(rows, t):
    """a 4x4 part -> WCS matrix from 3 rows (WCS X, Y, Z as part-frame vectors) and the WCS position of the part's
    origin"""
    return [list(rows[0]) + [t[0]], list(rows[1]) + [t[1]], list(rows[2]) + [t[2]], [0, 0, 0, 1]]


def write_job(part, piece, blank, target, setups):
    d = SIM / part
    d.mkdir(parents=True, exist_ok=True)
    export(blank, d / "blank.stl")
    export(target, d / "target.stl")
    out = []
    for s in setups:
        fl = []
        for i, (name, shape, frame, color) in enumerate(s["fixtures"]):
            fn = "fix_%s_%d.stl" % (s["name"], i)
            export(shape, d / fn)
            fl.append(dict(name=name, stl=fn, frame=frame, color=color))
        tools = {t: {kk: vv for kk, vv in TOOLS[t].items() if kk not in ("S", "F")} for t in s["tools"]}
        jaw_top_m = DM1["table"]["top_z_machine"] + VISE_TOP
        out.append(dict(name=s["name"], title=s["title"], gcode="../../programs/%s" % s["gcode"],
                        part_to_wcs=s["m"], wcs_in_machine=[-254.0, -203.0, round(jaw_top_m - s["jaw_top"], 3)],
                        rotary=None, fixtures=fl, tools=tools))
    job = dict(piece=piece, out="out", units="mm", blank_stl="blank.stl", target_stl="target.stl", voxel_mm=0.4,
               machine=DM1, setups=out)
    (d / "job.json").write_text(json.dumps(job, indent=1) + "\n")


# ---------------------------------------------------------------------------------------------------------------
# MK-10e, the bracket (+x; the -x programs mirror X)
# ---------------------------------------------------------------------------------------------------------------
B_BLK = (101.6, 101.6, 50.8)                    # 2 x 4 in. bar, a 4.0 in. length, on edge: x by y by z
B_SKIN = 7.5                                    # the bar's bottom 7.5 under the part (its bottom 5 in the jaws)
B_GRIP = 5.0
B_ALLOW = 0.3


def b_frame():
    bb = K.bracket(1).translate(V(-K.TX, -K.TY, -K.Z_PB)).BoundingBox()
    cx, cy = 0.5 * (bb.xmin + bb.xmax), 0.5 * (bb.ymin + bb.ymax)
    return cx, cy


def b_polys(lab="+x"):
    """the bracket's 2.5D outlines in its part frame (knob.py's numbers), +x"""
    ty = -K.TY
    c, s = math.cos(math.radians(K.TH_C)), math.sin(math.radians(K.TH_C))
    pad = affinity.translate(affinity.rotate(sbox(40.0, -K.PAD_V, K.PAD_U, K.PAD_V), K.TH_C, origin=(0, 0)), 0, 0)
    seat = Point(0, 0).buffer(K.PAD_R, 256)
    neck = sbox(14.0, 35.0 + ty, 38.5, 75.0 + ty)
    plate = sbox(14.0, 74.0 + ty, K.RAIL["x1"], 90.0 + ty).union(sbox(K.RAIL["x0"], 89.0 + ty, K.RAIL["x1"],
                                                                     K.RAIL["y1"] + ty))
    slab = pad.union(neck).union(plate).difference(seat)
    slab = slab.buffer(K.CORNER_R, 64).buffer(-K.CORNER_R, 64)          # the R6.5 inside corners (knob.py's fillets)
    padp = pad.difference(seat)
    collar = Point(K.NB["x"], K.NB["y"] + ty).buffer(K.COLLAR_D / 2, 128)
    rail = sbox(K.RAIL["x0"], K.RAIL["y0"] + ty, K.RAIL["x1"], K.RAIL["y1"] + ty)
    z = dict(slab=K.Z_PT - K.Z_PB, pad=K.PAD_TOP[lab] - K.Z_PB, collar=K.Z_CT - K.Z_PB,
             rail=K.Z_ST - K.ANG_T - K.Z_PB)
    return dict(slab=slab, pad=padp, collar=collar, rail=rail), z, (c, s)


def b_section(P, Z, z):
    parts = [P[k] for k in ("slab", "pad", "collar", "rail") if z < Z[k] - 1e-6]
    return unary_union(parts) if parts else Polygon()


def prog_b_a(lab, mirror=False):
    P, Z, _ = b_polys(lab)
    cx, cy = b_frame()
    top = Z["pad"]
    blk_top = B_BLK[2] - B_SKIN                  # the raw top, part z (43.3)
    zw = lambda z: z - blk_top                   # noqa: E731  WCS Z0 on the raw top
    p = Prog(41050 + (1 if lab == "-x" else 0), "MK-10E %s BRACKET SETUP A TOP SIDE DM-1 VISE" % lab.upper(), mirror)
    p.c("Decision 4 [Jan 1, PR 294]. Stock: 6061-T6511 bar 2 x 4 in., 101.6 long, on its 4 in. face")
    p.c("Hold: the vise, the bar's bottom %.1f in the jaws, on parallels" % B_GRIP)
    p.c("Zero: X0 Y0 the bar's center [probe]; Z0 its raw top. The part's bottom is %.1f over the bar's bottom" % B_SKIN)
    p.c("Then: face, rough to %.1f of the walls, finish the walls, drill the bore and the rail's 2 x M4" % B_ALLOW)
    z_clear = 5.0
    # face the top to the pad's top
    p.tool(15, "face the top to Z%s" % f(zw(top)))
    p.start(15, -90.0, -30.0, z_clear)
    p("G00 Z%s" % f(zw(top)))
    for y in (-30.0, 0.0, 30.0):
        p("G01 %s F1200." % p.xy(-90.0 if y != 0.0 else 90.0, y))
        p("G01 %s" % p.xy(90.0 if y != 0.0 else -90.0, y))
        if y != 30.0:
            p("G00 Z%s" % f(z_clear))
            p("G00 %s" % p.xy(-90.0 if y != -30.0 else 90.0, y + 30.0))
            p("G00 Z%s" % f(zw(top)))
    p.end_tool(z_clear)
    # rough
    T = p.tool(21, "rough: levels 4 apart, %.1f left on the walls, the floors to size" % B_ALLOW)
    R = T["d"] / 2
    blk = sbox(-B_BLK[0] / 2, -B_BLK[1] / 2, B_BLK[0] / 2, B_BLK[1] / 2)
    outer = blk.buffer(R - 1.0, join_style=2)
    lv = rough_levels([Z["rail"], Z["collar"], Z["slab"], top], -1.0, 4.0)
    p.start(21, -70.0, -70.0, z_clear)
    prev = zw(top)
    n_r = 0
    for z in lv:
        sec = b_section(P, Z, z)
        sec = affinity.translate(sec, -cx, -cy)
        region = outer.difference(sec.buffer(R + B_ALLOW, 64))
        n_r += clear_level(p, region, zw(z), prev, 0.55 * T["d"], T["F"], z_clear)
        prev = zw(z)
    p.end_tool(z_clear)
    # finish the walls: each island's outline at the tool's radius, from its top down to its floor
    p.tool(21, "finish the walls, climb, in 2 steps where taller than 20")
    walls = [("slab", Z["slab"], -1.0), ("pad", top, Z["slab"]), ("collar", Z["collar"], Z["slab"]),
             ("rail", Z["rail"], Z["slab"])]
    p.start(21, -70.0, -70.0, z_clear)
    for k, z0, z1 in walls:
        poly = affinity.translate(P[k] if k != "slab" else P["slab"].union(P["pad"]), -cx, -cy)
        path = orient(poly.buffer(R, 64), -1.0).exterior
        pts = ring_pts(path)
        n = max(1, math.ceil((z0 - z1) / 20.0))
        for j in range(n):
            zz = z0 - (z0 - z1) * (j + 1) / n
            p("G00 %s" % p.xy(*pts[0]))
            p("G00 Z%s" % f(zw(z0) + 1.0))
            p.loop(pts, zw(zz), zw(z0), T["F"] * 0.7, ramp=40.0)
            p("G00 Z%s" % f(z_clear))
    p.end_tool(z_clear)
    # holes from the top: the bore through the collar (into the bar's skin), the rail's 2 x M4 x 12
    bx, by = K.NB["x"] - cx, K.NB["y"] - K.TY - cy
    rail_pts = [(x - cx, K.SLOT_Y - K.TY - cy) for x in K.SCREWS_X]
    p.holes(5, "spot the bore on the collar's top", [(bx, by)],
            "G81 Z%s R%s F300." % (f(zw(Z["collar"]) - 1.2), f(zw(Z["collar"]) + 3.0)), z_clear)
    p.holes(5, "spot the rail's 2 holes", rail_pts,
            "G81 Z%s R%s F300." % (f(zw(Z["rail"]) - 1.2), f(zw(Z["rail"]) + 3.0)), z_clear)
    p.holes(24, "drill the bore DIA 5.0 through, into the skin", [(bx, by)],
            "G83 Z%s R%s Q2.5 F400." % (f(zw(-1.5) - PT["24"]), f(zw(Z["collar"]) + 2.0)), z_clear)
    p.holes(16, "drill the rail's 2 x DIA 3.3 x 14", rail_pts,
            "G83 Z%s R%s Q2. F400." % (f(zw(Z["rail"] - 14.0) - PT["16"]), f(zw(Z["rail"]) + 2.0)), z_clear)
    p.holes(18, "tap the rail's 2 x M4 x 0.7, 12 of full thread", rail_pts,
            "G84 Z%s R%s F420." % (f(zw(Z["rail"] - 13.3)), f(zw(Z["rail"]) + 4.0)), z_clear)
    p.c("Before unclamping: the collar's top %.2f and the rail's top %.2f over the plate's top [%.2f, %.2f]" % (
        Z["collar"] - Z["slab"], Z["rail"] - Z["slab"], Z["collar"], Z["rail"]))
    p("M00")
    return p.text(), n_r


def prog_b_b(lab, mirror=False):
    P, Z, _ = b_polys(lab)
    cx, cy = b_frame()
    p = Prog(41052 + (1 if lab == "-x" else 0), "MK-10E %s BRACKET SETUP B BOTTOM DM-1 SOFT JAWS" % lab.upper(), mirror)
    p.c("Flip. Soft jaws on the plate's x faces [x 14 and 104 of the part], their tops 0.5 under the part's bottom")
    p.c("Zero: X0 Y0 as setup A [the bar's center], Z0 the part's finished bottom face: the skin stands 7.5 over it")
    z_clear = B_SKIN + 5.0
    p.tool(15, "face the skin off, 3 passes down to Z0")
    p.start(15, -90.0, -30.0, z_clear)
    for zz in (4.5, 1.5, 0.0):
        for y in (-34.0, 0.0, 34.0):
            p("G00 %s" % p.xy(-90.0, y))
            p("G00 Z%s" % f(zz + 1.0 if zz < 4.5 else zz + 4.0))
            p("G01 Z%s F600." % f(zz))
            p("G01 %s F1200." % p.xy(90.0, y))
            p("G00 Z%s" % f(z_clear))
    p.end_tool(z_clear)
    # the pin hole: the part is turned over about X, so part y -> -Y; part x -> X
    pin = (K.NB["x"] + K.PIN_OFF - cx, -(K.NB["y"] - K.TY - cy))
    p.holes(5, "spot the pin hole", [pin], "G81 Z-0.8 R3. F300.", z_clear)
    p.holes(25, "drill the pin hole DIA 2.5 x %.2f, peck 1" % (K.PIN_TOP - K.Z_PB), [pin],
            "G83 Z%s R2. Q1. F250." % f(-(K.PIN_TOP - K.Z_PB)), z_clear)
    p.c("Before unclamping: break the bottom edges; the pin hole %.2f deep [a 2.5 gauge pin]" % (K.PIN_TOP - K.Z_PB))
    p("M00")
    return p.text()


def prog_b_c(lab, mirror=False):
    p = Prog(41054 + (1 if lab == "-x" else 0), "MK-10E %s BRACKET SETUP C PAD HOLES DM-1 VISE" % lab.upper(), mirror)
    p.c("The bottom face against an angle plate [WCS X0], the pad's seat up, its axis vertical: two strap clamps")
    p.c("on the plate's top. Zero: X0 the bottom face, Y0 the pad's middle, Z0 the seat's bottom line [R50.9]")
    p.c("The holes are drilled from the seat side: from the back face the collar is in the way")
    hz = [K.T0 + z - K.Z_PB for z in K.HOLE_Z[lab]]
    z_clear = 10.0
    pts = [(z, 0.0) for z in hz]
    p.holes(5, "spot the 2 holes in the seat", pts, "G81 Z-1.2 R3. F300.", z_clear)
    thick = K.PAD_U - K.PAD_R
    p.holes(26, "drill 2 x DIA 4.2 through the pad [%.1f on its axis] out of the back face" % thick, pts,
            "G83 Z%s R3. Q2. F400." % f(-thick - PT["26"] - 1.0), z_clear)
    p.c("Check: an M4 x 16 button head passes both holes; deburr both ends by hand")
    p("M00")
    return p.text()


def job_b(lab="+x"):
    cx, cy = b_frame()
    P, Z, (c, s) = b_polys(lab)
    tgt = K.bracket(1).translate(V(-K.TX, -K.TY, -K.Z_PB))
    blank = box(cx - B_BLK[0] / 2, cx + B_BLK[0] / 2, cy - B_BLK[1] / 2, cy + B_BLK[1] / 2, -B_SKIN,
                B_BLK[2] - B_SKIN)
    blk_top = B_BLK[2] - B_SKIN
    # A: part -> WCS: translate only
    mA = mat(((1, 0, 0), (0, 1, 0), (0, 0, 1)), (-cx, -cy, -blk_top))
    jawA = -B_SKIN + B_GRIP - blk_top
    fa = vise("X", (-B_BLK[0] / 2, B_BLK[0] / 2), jawA, jawA - 60.0)
    fa.append(("parallels", box(-B_BLK[0] / 2, -B_BLK[0] / 2 + 6.35, -70, 70, jawA - 60.0, -B_SKIN - blk_top).fuse(
        box(B_BLK[0] / 2 - 6.35, B_BLK[0] / 2, -70, 70, jawA - 60.0, -B_SKIN - blk_top)), "wcs", "#b0b8c0"))
    # B: turned over about X: x -> X, y -> -Y, z -> -Z; Z0 the part's bottom
    mB = mat(((1, 0, 0), (0, -1, 0), (0, 0, -1)), (-cx, cy, 0.0))
    xl, xr = 14.0 - cx, K.RAIL["x1"] - cx
    yb0, yb1 = -(K.RAIL["y1"] - K.TY - cy) - 2.0, -(74.0 - K.TY - cy) + 2.0
    sj = box(xl - JAW_T, xl, yb0, yb1 + 30.0, -40.0, -0.5).fuse(box(xr, xr + JAW_T, yb0, yb1 + 30.0, -40.0, -0.5))
    fb = [("soft jaws on the plate's x faces", sj, "wcs", "#8a7f6a")]
    # C: the part's z -> X (the bottom face on an angle plate at X0), the pad's width t -> Y, the pad's axis
    # pointing down: Z = R50.9 - (p . a), so Z0 is the seat's bottom line and the rest of the bracket hangs below
    mC = mat(((0, 0, 1), (-s, c, 0), (-c, -s, 0)), (0.0, 0.0, K.PAD_R))

    def wc(x, y):                                          # a part point (x, y) -> WCS (Y, Z)
        return -s * x + c * y, K.PAD_R - (c * x + s * y)
    fc = [("angle plate (the bottom face on it)", box(-60.0, 0.0, -120.0, 120.0, -150.0, 0.0), "wcs", "#59656f"),
          ("table", box(-100.0, 100.0, -150.0, 150.0, -160.0, -150.0), "wcs", "#4b5866")]
    for i, (px, py) in enumerate(((30.0, 92.0), (88.0, 92.0))):
        yy, zz = wc(px, py)
        fc.append(("strap clamp %d on the plate's top" % (i + 1), box(Z["slab"], Z["slab"] + 14.0, yy - 10.0, yy + 10.0,
                                                                     zz - 10.0, zz + 10.0), "wcs", "#8a7f6a"))
    setups = [
        dict(name="A", title="Setup A: the top side in the vise (DM-1): face, rough, finish, the bore, the rail's holes",
             gcode="MK-10e_A.nc", m=mA, jaw_top=jawA, fixtures=fa, tools=["15", "21", "5", "24", "16", "18"]),
        dict(name="B", title="Setup B: turned over in soft jaws on the plate's x faces: face the skin off, the pin hole",
             gcode="MK-10e_B.nc", m=mB, jaw_top=-0.5, fixtures=fb, tools=["15", "5", "25"]),
        dict(name="C", title="Setup C: the bottom face on an angle plate, the seat up: the 2 pad holes",
             gcode="MK-10e_C.nc", m=mC, jaw_top=0.0, fixtures=fc, tools=["5", "26"]),
    ]
    write_job("MK-10e", "MK-10e knob bracket, +x (decision 4, Jan 1)", blank, tgt, setups)


# ---------------------------------------------------------------------------------------------------------------
# MK-10h, the nut block
# ---------------------------------------------------------------------------------------------------------------
H_L = 24.0
H_EX = (H_L - K.NB_H) / 2


def prog_h_a():
    p = Prog(41060, "MK-10H NUT BLOCK SETUP A BOTTOM UP DM-1 VISE")
    p.c("Stock: 6061-T6511 bar 1 in. square, sawn 24. Hold: the vise on two faces, the bottom up, 12 in the jaws")
    p.c("Zero: X0 Y0 the bar's center, Z0 the finished bottom face [%.3f under the sawn end]" % H_EX)
    z_clear = 5.0
    p.tool(15, "face the bottom to Z0")
    p.start(15, -45.0, 0.0, z_clear)
    p("G00 Z0.")
    p("G01 X45. F1200.")
    p.end_tool(z_clear)
    holes = [(8.5, -8.5), (-8.5, 8.5)]                       # part (8.5, 8.5), (-8.5, -8.5) turned over about X
    p.holes(5, "spot the 2 holes and the bore", holes + [(0.0, 0.0)], "G81 Z-1.2 R3. F300.", z_clear)
    p.holes(16, "drill 2 x DIA 3.3 x 12", holes, "G83 Z%s R2. Q2. F400." % f(-12.0 - PT["16"]), z_clear)
    p.holes(18, "tap 2 x M4 x 0.7, 10 of full thread", holes, "G84 Z-11.4 R4. F420.", z_clear)
    p.holes(24, "drill the bore DIA 5.0 through, between the parallels", [(0.0, 0.0)],
            "G83 Z%s R2. Q2.5 F400." % f(-(K.NB_H + H_EX) - PT["24"] - 0.5), z_clear)
    T = p.tool(22, "the pocket, 1.0 a level from the bore, then a finishing pass")
    sw, sl, r = K.NB_SLOT
    hx, hy = sw / 2 - T["d"] / 2, sl / 2 - T["d"] / 2
    depth = K.NUT_L + K.NB["float"]
    pts = [(hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)]
    p.start(22, 0.0, 0.0, z_clear)
    p("G00 Z1.")
    n = math.ceil(depth / 1.0)
    for k in range(n):
        z = -depth * (k + 1) / n
        p("G01 X0. Y0. Z%s F150." % f(z))
        p("G01 %s F%s" % (p.xy(*pts[0]), f(T["F"])))
        for q in pts[1:] + pts[:1]:
            p("G01 %s" % p.xy(*q))
        p("G01 X0. Y0.")
    p.end_tool(z_clear)
    p.c("Before unclamping: the nut drops in and can't turn; the pocket %.2f deep" % depth)
    p("M00")
    return p.text()


def prog_h_b():
    p = Prog(41061, "MK-10H NUT BLOCK SETUP B TOP UP DM-1 VISE")
    p.c("Turn it over, the top up, 12 in the jaws. Zero: X0 Y0 the bore [probe], Z0 the finished top face")
    z_clear = 5.0
    p.tool(15, "face the top to Z0: %.2f long" % K.NB_H)
    p.start(15, -45.0, 0.0, z_clear)
    p("G00 Z0.")
    p("G01 X45. F1200.")
    p.end_tool(z_clear)
    p.holes(5, "chamfer the bore 0.5 x 45 deg: spot to DIA 6.0", [(0.0, 0.0)], "G81 Z-3. R3. F300.", z_clear)
    p("M00")
    return p.text()


def job_h():
    tgt = K.nut_block(1).translate(V(-K.NB["x"], -K.NB["y"], -K.LID_TOP))
    w = K.NB["w"] / 2
    blank = box(-w, w, -w, w, -H_EX, K.NB_H + H_EX)
    mA = mat(((1, 0, 0), (0, -1, 0), (0, 0, -1)), (0.0, 0.0, 0.0))
    jawA = -(K.NB_H + H_EX) + 12.0
    fa = vise("X", (-w, w), jawA, jawA - 50.0)
    bed = -(K.NB_H + H_EX)
    fa.append(("parallels 1/8 in.", box(-w, -w + 3.175, -40, 40, bed - 40.0, bed).fuse(
        box(w - 3.175, w, -40, 40, bed - 40.0, bed)), "wcs", "#b0b8c0"))
    mB = mat(((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, -K.NB_H))
    jawB = -K.NB_H + 12.0
    fb = vise("X", (-w, w), jawB, jawB - 50.0)
    setups = [dict(name="A", title="Setup A: the bottom up (DM-1 vise): face, 2 x M4, the bore, the nut pocket",
                   gcode="MK-10h_A.nc", m=mA, jaw_top=jawA, fixtures=fa, tools=["15", "5", "16", "18", "24", "22"]),
              dict(name="B", title="Setup B: the top up: face to length, the bore's chamfer",
                   gcode="MK-10h_B.nc", m=mB, jaw_top=jawB, fixtures=fb, tools=["15", "5"])]
    write_job("MK-10h", "MK-10h nut block (decision 4, Jan 1)", blank, tgt, setups)


# ---------------------------------------------------------------------------------------------------------------
# MK-10g, the switch fin (96 long as sawn and filed: its ends aren't milled)
# ---------------------------------------------------------------------------------------------------------------
def g_holes_side():
    zk = K.ZK - K.LID_TOP
    return [(41.0, zk - 10.5), (41.0, zk + 10.5), (88.0, zk + 11.0), (88.0, zk - 11.0)]


def prog_g_a():
    p = Prog(41070, "MK-10G SWITCH FIN SETUP A ON ITS SIDE DM-1 VISE")
    p.c("Stock: 6061-T6511 bar 1/2 x 1-1/4 in., sawn and filed to 96.0 +-0.3. On its side, +x face up,")
    p.c("the 1-1/4 in. faces in the jaws, on two 1/2 in. square bars across the bed at X-27.5 and X17.5 [clear of holes]")
    p.c("Zero: X0 the bar's middle [48 from the head end, at -X], Y0 its middle, Z0 the top face")
    z_clear = 5.0
    pts = [(y - 48.0, z - K.FIN_H / 2) for y, z in g_holes_side()]
    p.holes(5, "spot the 4 holes", pts, "G81 Z-1.2 R3. F300.", z_clear)
    p.holes(16, "drill 4 x DIA 3.3 through", pts, "G83 Z%s R2. Q2. F400." % f(-K.FIN_T - PT["16"] - 0.4), z_clear)
    p.holes(17, "tap 4 x M4 x 0.7 through", pts, "G84 Z%s R4. F420." % f(-K.FIN_T - 2.5), z_clear)
    p("M00")
    return p.text()


def prog_g_b():
    p = Prog(41071, "MK-10G SWITCH FIN SETUP B BOTTOM UP DM-1 VISE")
    p.c("Bottom up [the lid's face], the 1/2 in. faces in the jaws, the top on parallels")
    p.c("Zero: X0 the bar's middle [the head end at -X], Y0 its middle, Z0 the bottom face")
    z_clear = 5.0
    pts = [(14.0 - 48.0, 0.0), (66.0 - 48.0, 0.0)]
    p.holes(5, "spot the 2 holes", pts, "G81 Z-1.2 R3. F300.", z_clear)
    p.holes(16, "drill 2 x DIA 3.3 x 12", pts, "G83 Z%s R2. Q2. F400." % f(-12.0 - PT["16"]), z_clear)
    p.holes(18, "tap 2 x M4 x 0.7, 10 of full thread", pts, "G84 Z-11.4 R4. F420.", z_clear)
    p("M00")
    return p.text()


def job_g():
    tgt = K.fin().translate(V(0, -K.Y_HEAD, -K.LID_TOP))
    t = K.FIN_T / 2
    blank = box(-t, t, 0.0, 96.0, 0.0, K.FIN_H)
    # A: part y -> X, z -> Y, x -> Z (right-handed); Z0 the +x face
    mA = mat(((0, 1, 0), (0, 0, 1), (1, 0, 0)), (-48.0, -K.FIN_H / 2, -t))
    jawA = -K.FIN_T + 9.0
    fa = vise("Y", (-K.FIN_H / 2, K.FIN_H / 2), jawA, jawA - 50.0)
    fa.append(("two 1/2 in. bars across the bed", box(-30.675, -24.325, -60, 60, -K.FIN_T - 40.0, -K.FIN_T).fuse(
        box(14.325, 20.675, -60, 60, -K.FIN_T - 40.0, -K.FIN_T)), "wcs", "#b0b8c0"))
    # B: part y -> X, x -> Y, z -> -Z (right-handed); Z0 the bottom face
    mB = mat(((0, 1, 0), (1, 0, 0), (0, 0, -1)), (-48.0, 0.0, 0.0))
    jawB = -K.FIN_H + 20.0
    fb = vise("Y", (-t, t), jawB, jawB - 50.0)
    fb.append(("parallels", box(-60, 60, -t, -t + 3.175, -K.FIN_H - 30.0, -K.FIN_H).fuse(
        box(-60, 60, t - 3.175, t, -K.FIN_H - 30.0, -K.FIN_H)), "wcs", "#b0b8c0"))
    setups = [dict(name="A", title="Setup A: on its side (DM-1 vise): the switches' 4 x M4 through",
                   gcode="MK-10g_A.nc", m=mA, jaw_top=jawA, fixtures=fa, tools=["5", "16", "17"]),
              dict(name="B", title="Setup B: the bottom up: the lid's 2 x M4 x 10",
                   gcode="MK-10g_B.nc", m=mB, jaw_top=jawB, fixtures=fb, tools=["5", "16", "18"])]
    write_job("MK-10g", "MK-10g switch fin (decision 4, Jan 1)", blank, tgt, setups)


# ---------------------------------------------------------------------------------------------------------------
# MK-10f, the key slide (67 long as sawn and filed)
# ---------------------------------------------------------------------------------------------------------------
def f_slot():
    ys = K.SLOT_Y - (K.KY + K.K_T / 2)
    xa = K.SCREWS_X[0] - K.SLOT_W / 2 - K.TRAVEL - K.SL_X0
    xb = K.SCREWS_X[1] + K.SLOT_W / 2 - K.SL_X0
    return xa, xb, ys


def prog_f_a():
    p = Prog(41080, "MK-10F KEY SLIDE SETUP A TOP LEG UP DM-1 VISE")
    p.c("Stock: 6061-T6 angle 2-1/2 x 2-1/2 x 1/4 in., sawn and filed to 67.0 +-0.3. The top leg up: the fixed")
    p.c("jaw on the upright's outer face, the moving jaw on the top leg's far edge, the upright's foot on a parallel")
    p.c("Zero: X0 the middle of the length, Y0 the middle of the top leg's width [31.75 from each face], Z0 its top")
    xa, xb, ys = f_slot()
    T = p.tool(23, "the slot %.1f wide, 0.8 a level, through" % K.SLOT_W)
    yc = ys - 31.75
    hw = K.SLOT_W / 2 - T["d"] / 2
    x0, x1 = xa + K.SLOT_W / 2 - 33.5, xb - K.SLOT_W / 2 - 33.5
    loop = [(x0, yc - hw), (x1, yc - hw)]
    loop += [(x1 + hw * math.sin(math.radians(a)), yc - hw * math.cos(math.radians(a))) for a in range(15, 180, 15)]
    loop += [(x1, yc + hw), (x0, yc + hw)]
    loop += [(x0 - hw * math.sin(math.radians(a)), yc + hw * math.cos(math.radians(a))) for a in range(15, 180, 15)]
    z_clear = 5.0
    p.start(23, x0, yc - hw, z_clear)
    p("G00 Z1.")
    depth = K.ANG_T + 0.3
    n = math.ceil(depth / 0.8)
    prev = 0.0
    for k in range(n):
        z = -depth * (k + 1) / n
        p.loop(loop, z, prev, T["F"], ramp=20.0)
        prev = z
    p.end_tool(z_clear)
    p.c("Deburr the slot by hand")
    p("M00")
    return p.text()


def prog_f_b():
    p = Prog(41081, "MK-10F KEY SLIDE SETUP B THE UPRIGHT DM-1 VISE")
    p.c("The upright flat on parallels, its outer face down, the top leg standing up; the jaws on the two ends")
    p.c("Zero: X0 the middle of the length, Y0 31.75 from the upright's foot, Z0 the upright's inner face")
    zk = K.ZK - K.Z_ST
    pts = []
    for x in K.K_HOLES_X:
        for dz in (-K.K_HOLE_PITCH / 2, K.K_HOLE_PITCH / 2):
            pts.append((33.5 - x, zk + dz + 31.75))
    z_clear = 5.0
    p.holes(5, "spot the 4 holes", pts, "G81 Z-1.2 R3. F300.", z_clear)
    p.holes(16, "drill 4 x DIA 3.3 through", pts, "G83 Z%s R2. Q2. F400." % f(-K.ANG_T - PT["16"] - 0.4), z_clear)
    p.holes(17, "tap 4 x M4 x 0.7 through", pts, "G84 Z%s R4. F420." % f(-K.ANG_T - 2.5), z_clear)
    p("M00")
    return p.text()


def job_f():
    tgt = K.slide_local()
    blank = K.slide_local_blank() if hasattr(K, "slide_local_blank") else None
    if blank is None:
        s = box(0, K.SL_L, 0, K.ANG_T, -K.ANG, 0).fuse(box(0, K.SL_L, 0, K.ANG, -K.ANG_T, 0))
        fil = box(0, K.SL_L, K.ANG_T, K.ANG_T + K.ANG_R, -K.ANG_T - K.ANG_R, -K.ANG_T).cut(
            K.cyl(K.ANG_R, (0, K.ANG_T + K.ANG_R, -K.ANG_T - K.ANG_R), (1, 0, 0), K.SL_L))
        blank = s.fuse(fil)
    # A: translate; Z0 the top leg's top
    mA = mat(((1, 0, 0), (0, 1, 0), (0, 0, 1)), (-33.5, -31.75, 0.0))
    fa = [("vise fixed jaw (on the upright's outer face)", box(-76.2, 76.2, -31.75 - JAW_T, -31.75, -100.0, -0.5),
           "wcs", "#5a6b7a"),
          ("vise moving jaw (on the top leg's edge)", box(-76.2, 76.2, 31.75, 31.75 + JAW_T, -100.0, -0.5),
           "wcs", "#6d7f8f"),
          ("parallel under the upright's foot", box(-76.2, 76.2, -31.75, -31.75 + 6.35, -100.0, -K.ANG),
           "wcs", "#b0b8c0")]
    # B: X = 33.5 - x, Y = z + 31.75, Z = y - 6.35 (right-handed)
    mB = mat(((-1, 0, 0), (0, 0, 1), (0, 1, 0)), (33.5, 31.75, -K.ANG_T))
    fb = [("vise fixed jaw (an end)", box(33.5, 33.5 + JAW_T, -76.2, 76.2, -60.0, 20.0), "wcs", "#5a6b7a"),
          ("vise moving jaw (the other end)", box(-33.5 - JAW_T, -33.5, -76.2, 76.2, -60.0, 20.0), "wcs", "#6d7f8f"),
          ("parallels", box(-33.5, -30.325, -40, 40, -60.0, -K.ANG_T).fuse(box(30.325, 33.5, -40, 40, -60.0,
                                                                                 -K.ANG_T)), "wcs", "#b0b8c0")]
    setups = [dict(name="A", title="Setup A: the top leg up (DM-1 vise): the slot", gcode="MK-10f_A.nc", m=mA,
                   jaw_top=-0.5, fixtures=fa, tools=["23"]),
              dict(name="B", title="Setup B: the upright flat: the key's 4 x M4 through", gcode="MK-10f_B.nc", m=mB,
                   jaw_top=20.0, fixtures=fb, tools=["5", "16", "17"])]
    write_job("MK-10f", "MK-10f key slide (decision 4, Jan 1)", blank, tgt, setups)


# ---------------------------------------------------------------------------------------------------------------
# MK-10k, the knob's undercut (lathe; not simulated)
# ---------------------------------------------------------------------------------------------------------------
def prog_k():
    d_t, d_u = K.KNOB_D, K.UNDERCUT_D
    z_tip = 0.0
    lines = ["%", "O21060 (MK-10K KNOB UNDERCUT LATHE)",
             "(MCMASTER 91746A380 10-32 X 2 IN. THUMB SCREW. HOLD: THE HEAD IN A 5/8 IN. COLLET, THE TIP ON A LIVE CENTER)",
             "(ZERO: Z0 AT THE TIP, X ON DIAMETER. THE HEAD IS AT Z-55.6: THE UNDERCUT RUNS Z-%s TO Z-%s)" % (
                 f(K.UC[0]), f(K.UC[1])),
             "(T0202 0.5 MM NOSE GROOVE/TURN INSERT, 2.0 WIDE, ITS LEFT CORNER TOUCHED OFF)",
             "G21 G18 G40 G99", "T0202", "G97 S1800 M03", "G00 X%s Z-%s M08" % (f(d_t + 2.0), f(K.UC[0] + 2.0 + 0.6))]
    # plunge grooves 1.8 apart from the tip end of the undercut to the head end, then a finishing pass along it
    z = K.UC[0] + 0.6 + 2.0
    while z <= K.UC[1] - 0.6 + 1e-6:
        lines += ["G00 Z-%s" % f(z), "G01 X%s F0.02" % f(d_u + 0.1), "G00 X%s" % f(d_t + 1.0)]
        z += 1.8
    lines += ["G00 Z-%s" % f(K.UC[1] - 0.6), "G01 X%s F0.02" % f(d_u + 0.1),
              "G01 X%s Z-%s F0.03 (THE HEAD-END 30 DEG CHAMFER)" % (f(d_t), f(K.UC[1])),
              "G00 X%s" % f(d_t + 1.0), "G00 Z-%s" % f(K.UC[0] + 2.0),
              "G01 X%s Z-%s F0.03 (THE TIP-END 30 DEG CHAMFER)" % (f(d_t), f(K.UC[0])),
              "G01 X%s Z-%s" % (f(d_u), f(K.UC[0] + 0.6)),
              "G01 Z-%s F0.03 (FINISH THE UNDERCUT)" % f(K.UC[1] - 0.6 - 2.0),
              "G00 X%s M09" % f(d_t + 2.0), "G28 U0. W0.", "M05", "M30", "%"]
    return "\n".join(lines) + "\n"


def write_all():
    PROG.mkdir(exist_ok=True)
    out = {}
    for lab, mir in (("+x", False), ("-x", True)):
        suf = "" if lab == "+x" else "_minus_x"
        a, n_r = prog_b_a(lab, mir)
        out["MK-10e_A%s.nc" % suf] = a
        out["MK-10e_B%s.nc" % suf] = prog_b_b(lab, mir)
        out["MK-10e_C%s.nc" % suf] = prog_b_c(lab, False)
    out.update({"MK-10h_A.nc": prog_h_a(), "MK-10h_B.nc": prog_h_b(), "MK-10g_A.nc": prog_g_a(),
                "MK-10g_B.nc": prog_g_b(), "MK-10f_A.nc": prog_f_a(), "MK-10f_B.nc": prog_f_b(),
                "MK-10k.nc": prog_k()})
    for k, t in out.items():
        (PROG / k).write_text(t)
    job_b("+x")
    job_h()
    job_g()
    job_f()
    return out


if __name__ == "__main__":
    for k, t in write_all().items():
        print("%s: %d lines" % (k, t.count("\n")))
