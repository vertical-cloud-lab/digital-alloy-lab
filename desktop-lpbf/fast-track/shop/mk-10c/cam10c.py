"""MK-10c's three setups as Haas programs, their fixtures and tools, and a job for ../sim/gsim.py (Dec 31).

    /tmp/venv/bin/python cam10c.py            -> programs/A.nc, B.nc, C.nc, sim/job.json (+ STLs), setup-sheets.md
    xvfb-run -a /tmp/venv/bin/python ../sim/gsim.py sim/job.json --video

A and B run on the DM-1 with its standing tools (T15, T6, T13; T19 probes the zeros). C runs on the VF-4 with its
rotary. Every toolpath is the tool's center (no cutter compensation), from mk10c.py's numbers, so a change there
comes through here. While BLANK_A (mk10c.py) is open, A.nc roughs the lens bore to Ø120.0 and stops: the finish
bore and its chamfer are written into A.nc only once the ring is measured (row F1). Measure F1 before setup A.

Part frame (mk10c.py): z 0 = datum A (the floor's underside), the open end up, x and y from the lens bore's axis (B),
the spigot at +y. The blank (L034, 1-3/4 x 5-1/2 in. bar sawn 6.0 in.) spans x +-69.85, y +-76.2, z -3.7 to 40.75.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mk10c as C  # noqa: E402

V = cq.Vector
PROG, SIM = HERE / "programs", HERE / "sim"
IN = 25.4

# ---- the blank and the setups' heights (part frame) ----
BX, BY, BZ0, BZ1 = C.BLANK["x"] / 2, C.BLANK["y"] / 2, C.BLANK["z0"], C.BLANK["z0"] + C.BLANK["t"]   # 69.85 76.2
PAR_H = 1.375 * IN                 # setup A: 1-3/8 in. parallels, so 9.5 mm of the bar is in the jaws
JAW_H = 1.75 * IN                  # the DM-1 vise's jaws, 6 x 1-3/4 in.
JAW_TOP_A = BZ0 + JAW_H - PAR_H    # part z of the jaw tops in setup A: 5.82
OD_FLOOR_A = 9.0                   # setup A cuts the OD down to here: 3.2 above the jaw tops
OD_TOP_B = 10.0                    # setup B cuts the OD up to here (part z): 1.0 of overlap, so no band is left uncut
GRIP_B = 15.0                      # setup B: the soft jaws' pocket, Ø136 x 15 deep; the top face sits on its ledge
SJ_FACE_B = 60.0                   # setup B: the soft jaws' faces at y +-60 (the vise open 120): two 56 deg arcs
GRIP_C, STEP_C = 14.0, 3.0         # setup C: the chuck's soft jaws grip z 0 to 14; a 3 mm step under datum A
JAW_ANG_C = (90.0, 210.0, 330.0)   # setup C: the jaws between the set screws (30, 150, 270)

OD_R = C.mid(2 * C.RO, C.OD_TOL) / 2                       # 68.0
SP_R = C.mid(C.SP_D, C.SP_TOL) / 2                         # 43.475
BR_R = C.mid(C.BR_D, C.BR_TOL) / 2                         # 38.0
ROUGH_R = C.ROUGH_BORE / 2                                 # 60.0
FINISH_BORE = None if C.BLANK_A is None else C.BLANK_A + C.BORE_OVER + C.BORE_TOL[0] / 2

# ---- tools: the DM-1's standing ones (shop/mk-22b/README.md, Tools on the DM-1) and three for C on the VF-4 ----
TOOLS = {
    "15": dict(name="T15 2 in. face mill", type="face", d=50.8, flute_len=6.0, shank_d=44.0, gauge_len=90.0,
               holder=[[6.0, 40.0, 25.4], [40.0, 74.0, 22.0], [74.0, 90.0, 31.75]], S=3000, F=1200),
    "6": dict(name="T6 1/2 in. bull nose, R1.52, 3 flutes, 31.8 flutes, 38.1 reach", type="bull", d=12.7, rc=1.52,
              flute_len=31.8, neck=dict(to_z=38.1, d=12.0), shank_d=12.7, gauge_len=101.6,
              holder=[[43.1, 86.0, 22.2], [86.0, 101.6, 31.75]], S=7600, F=1500),
    "13": dict(name="T13 1/4 in. 90 deg chamfer mill", type="chamfer", d=6.35, point_angle=90, flute_len=4.0,
               shank_d=6.35, gauge_len=90.0, holder=[[25.0, 70.0, 14.0], [70.0, 90.0, 31.75]], S=8000, F=800),
}
TOOLS_C = {
    "5": dict(name="T5 1/4 in. 90 deg spot drill", type="spot", d=6.35, point_angle=90, flute_len=10.0, shank_d=6.35,
              gauge_len=85.0, holder=[[30.0, 70.0, 14.0], [70.0, 85.0, 31.75]], S=3000, F=300),
    "16": dict(name="T16 3.3 mm jobber drill (M4 tap drill), 36 flutes", type="drill", d=3.3, point_angle=118,
               flute_len=36.0, shank_d=3.3, gauge_len=95.0, holder=[[42.0, 80.0, 14.0], [80.0, 95.0, 31.75]],
               S=4000, F=400),
    "17": dict(name="T17 M4 x 0.7 spiral point tap, in a tapping collet", type="tap", d=4.0, flute_len=13.0,
               shank_d=4.0, gauge_len=100.0, holder=[[45.0, 85.0, 16.0], [85.0, 100.0, 31.75]], S=600, F=420),
}

# ---- the machines (for the sim; table heights from Haas's spindle-nose-to-table figures, not measured) ----
NOSE = [[0, 60, 70], [60, 400, 110]]
DM1 = {"name": "Haas DM-1", "travel": {"X": [-508, 0], "Y": [-406, 0], "Z": [-394, 0]},
       "table": {"size": [660, 381], "top_z_machine": -496.0, "center_xy_machine": [-254, -203]},
       "spindle_nose": NOSE, "rapid_mm_min": 25400}
VF4 = {"name": "Haas VF-4 with an HRT210 rotary", "travel": {"X": [-1270, 0], "Y": [-508, 0], "Z": [-635, 0]},
       "table": {"size": [1321, 457], "top_z_machine": -737.0, "center_xy_machine": [-635, -254]},
       "spindle_nose": NOSE, "rapid_mm_min": 25400, "rapid_a_deg_s": 90.0}
VISE_JAW_TOP_ABOVE_TABLE = 5.5 * IN       # a Kurt-style 6 in. vise, as drawn; measure it
HRT_CENTER = 152.4                         # HRT210 center height (Haas's 2016 drawing; P-16: measure it)

ZA = BZ1                                   # setup A: Z0 on the raw top (probed), so WCS z = part z - 40.75
ZB = C.H                                   # setup B: Z0 on the soft jaws' ledge, where the top face sits


def f(v):
    s = "%.3f" % v
    s = s.rstrip("0")
    return s if not s.endswith(".") else s + ""


def xy(x, y):
    return "X%s Y%s" % (f(x), f(y))


class Prog:
    def __init__(self, number, title):
        self.lines = ["%", "O%05d (%s)" % (number, title)]

    def c(self, txt):
        t = txt.replace("Ø", "DIA ").replace("±", "+-").replace("°", " DEG")         # the control takes ASCII only
        t = t.replace(";", ",")                            # some readers end a comment at a semicolon
        self.lines.append("(%s)" % t.upper().replace("(", "[").replace(")", "]"))

    def __call__(self, txt):
        self.lines.append(txt)

    def tool(self, t, tools, note):
        T = tools[str(t)]
        self.c("T%s: %s" % (t, note))
        self("T%s M06" % t)
        self("G00 G90 G17 G21 G54 S%d M03" % T["S"])
        return T

    def start(self, t, x, y, z_clear):
        self("%s" % xy(x, y))
        self("G43 H%02d Z%s M08" % (t, f(z_clear)))

    def end_tool(self, z_clear):
        self("G00 Z%s M09" % f(z_clear))
        self("M05")
        self("G28 G91 Z0.")
        self("G90")

    def text(self):
        return "\n".join(self.lines + ["M30", "%"]) + "\n"


def ring(p, cx, cy, r, z, feed, cw, first=False):
    """a full circle about (cx, cy) of radius r at depth z, starting and ending at angle 0"""
    p("G01 %s F%s" % (xy(cx + r, cy), f(feed)))
    p("%s %s I%s J0." % ("G02" if cw else "G03", xy(cx + r, cy), f(-r)))


def levels(z_top, z_bot, step):
    out, z = [], z_top
    while z - step > z_bot + 1e-6:
        z -= step
        out.append(round(z, 3))
    out.append(round(z_bot, 3))
    return out


def outside_rings(p, cx, cy, r_fin, r_out, stock, step, z_levels, feed, x_in):
    """clear outside a circle (climb, G02) from r_out in to r_fin + stock, at each level; enter from x_in (in air)"""
    radii, r = [], r_fin + stock
    while r < r_out:
        radii.append(round(r, 3))
        r += step
    radii = sorted(radii, reverse=True)
    for z in z_levels:
        p("G00 %s" % xy(cx + x_in, cy))
        p("G01 Z%s F%s" % (f(z), f(feed / 2)))
        for r in radii:
            ring(p, cx, cy, r, z, feed, cw=True)
        p("G01 %s F%s" % (xy(cx + x_in, cy), f(feed)))
        p("G00 Z%s" % f(z + 2.0))


def finish_outside(p, cx, cy, r, z, feed, lead=5.0, z_clear=5.0):
    """one climb (G02) pass round a boss at depth z, with arc lead-in and lead-out (tool center at radius r)"""
    p("G00 Z%s" % f(z_clear))
    p("G00 %s" % xy(cx + r + lead, cy + lead))
    p("G01 Z%s F%s" % (f(z), f(feed / 2)))
    p("G03 %s I0. J%s F%s" % (xy(cx + r, cy), f(-lead), f(feed)))
    p("G02 %s I%s J0." % (xy(cx + r, cy), f(-r)))
    p("G03 %s I%s J0." % (xy(cx + r + lead, cy - lead), f(lead)))


def pocket(p, cx, cy, r_fin, stock, step, z_top, z_levels, feed, z_safe, helix_r=3.0):
    """a round pocket from the middle out (climb, G03): a helix down at each level, then rings out to r_fin - stock"""
    radii, r = [], helix_r + step
    while r < r_fin - stock - 1e-6:
        radii.append(round(r, 3))
        r += step
    radii.append(round(r_fin - stock, 3))
    zc = z_top + 1.0
    p("G00 Z%s" % f(z_safe))                           # up before moving across
    p("G00 %s" % xy(cx + helix_r, cy))
    p("G00 Z%s" % f(zc))
    zh = zc
    for z in z_levels:
        while zh - 1.0 > z + 1e-6:                     # helix at most 1.0 a turn
            zh -= 1.0
            p("G03 %s I%s J0. Z%s F%s" % (xy(cx + helix_r, cy), f(-helix_r), f(zh), f(feed * 0.4)))
        p("G03 %s I%s J0. Z%s F%s" % (xy(cx + helix_r, cy), f(-helix_r), f(z), f(feed * 0.4)))
        p("G03 %s I%s J0." % (xy(cx + helix_r, cy), f(-helix_r)))
        zh = z
        for r in radii:
            ring(p, cx, cy, r, z, feed, cw=False)
        p("G01 %s F%s" % (xy(cx + helix_r, cy), f(feed)))
    p("G00 Z%s" % f(z_safe))


def finish_bore(p, cx, cy, r, z, feed, lead=4.0, z_clear=5.0):
    """one climb (G03) pass round a bore at depth z, with arc lead-in and lead-out"""
    p("G00 Z%s" % f(z_clear))
    p("G00 %s" % xy(cx + r - lead, cy - lead))
    p("G01 Z%s F%s" % (f(z), f(feed / 2)))
    p("G03 %s I0. J%s F%s" % (xy(cx + r, cy), f(lead), f(feed)))
    p("G03 %s I%s J0." % (xy(cx + r, cy), f(-r)))
    p("G03 %s I%s J0." % (xy(cx + r - lead, cy + lead), f(-lead)))


def chamfer_outside(p, cx, cy, r_edge, z_edge, size, feed, z_clear):
    """T13 (90 deg, pointed) round the outside of an edge: tip 1.0 below the edge, so it cuts `size` x 45"""
    finish_outside(p, cx, cy, r_edge + 1.0 - size, z_edge - 1.0, feed, lead=4.0, z_clear=z_clear)


def chamfer_inside(p, cx, cy, r_edge, z_edge, size, feed, z_clear):
    finish_bore(p, cx, cy, r_edge - 1.0 + size, z_edge - 1.0, feed, lead=3.0, z_clear=z_clear)


# ------------------------------------------------------------------------------------------------ the programs
def prog_a():
    p = Prog(11041, "MK-10C SETUP A OPEN END UP DM-1 VISE")
    p.c("Redraw of Dec 31 (PR 680). Replaces PR 504's O11031: do not run that one")
    p.c("Hold: 6 in. vise, 1-3/8 in. parallels, jaws on the bar's two 1-3/4 in. mill edges, 9.5 mm of bar in the jaws")
    p.c("The sawn ends lie along the jaws. Tighten well: light radial cuts, the bar stands 35 mm out of the jaws")
    p.c("Zero: X0 Y0 the bar's center (probe its four sides above the jaws). Z0 the raw top, lowest of 5 probes")
    p.c("Top face = Z-0.75. Lens bore floor = Z-34.75. OD cut down to Z%s (part z %.1f): jaw tops at Z%s"
        % (f(OD_FLOOR_A - ZA), OD_FLOOR_A, f(JAW_TOP_A - ZA)))
    zt = 40.0 - ZA                                            # -0.75
    z_clear = 5.0
    T = p.tool(15, TOOLS, "face the top 0.75 in two passes")
    p.start(15, -110.0, -60.0, 25.0)
    p("G00 Z%s" % f(z_clear))
    for zf in (-0.40, zt):
        p("G01 Z%s F600." % f(zf))
        for i, yy in enumerate((-60.0, -20.0, 20.0, 60.0)):
            x0, x1 = (-110.0, 110.0) if i % 2 == 0 else (110.0, -110.0)
            if i:
                p("G01 Y%s F%d" % (f(yy), T["F"]))
            p("G01 X%s F%d" % (f(x1), T["F"]))
        p("G00 Z%s" % f(z_clear))
        p("G00 X-110. Y-60.")
    p.end_tool(z_clear)

    T = p.tool(6, TOOLS, "rough round the OD and the bar's corners, 3 mm levels, 0.3 left")
    p.start(6, 110.0, 0.0, 25.0)
    p("G00 Z%s" % f(z_clear))
    outside_rings(p, 0, 0, OD_R + 6.35, math.hypot(BX, BY) + 6.35 - 3.0, 0.3, 9.0,
                  levels(zt, OD_FLOOR_A - ZA, 3.0), T["F"], 110.0)
    p.c("rough the lens bore to Ø%.1f: helix in the middle, rings out; floor Z%s" % (C.ROUGH_BORE, f(C.FLOOR - ZA)))
    pocket(p, 0, 0, ROUGH_R - 6.35, 0.0, 9.0, zt, levels(zt, C.FLOOR - ZA, 3.0), T["F"], z_clear)
    p.c("finish the OD, Ø%.2f, in one pass to Z%s" % (2 * OD_R, f(OD_FLOOR_A - ZA)))
    finish_outside(p, 0, 0, OD_R + 6.35, OD_FLOOR_A - ZA, 1200.0)
    p("G00 Z%s" % f(z_clear))
    if FINISH_BORE is not None:
        p.c("finish the lens bore, Ø%.3f [BLANK A %.3f + %.2f, mid-band], top half then full depth"
            % (FINISH_BORE, C.BLANK_A, C.BORE_OVER))
        for zz in (zt - 16.0, C.FLOOR - ZA):
            finish_bore(p, 0, 0, FINISH_BORE / 2 - 6.35, zz, 1200.0)
            p("G00 Z%s" % f(z_clear))
    p.end_tool(z_clear)

    T = p.tool(13, TOOLS, "break the top edges 0.35 x 45")
    p.start(13, OD_R + 10, 0.0, 25.0)
    chamfer_outside(p, 0, 0, OD_R, zt, 0.35, T["F"], z_clear)
    p("G00 Z%s" % f(z_clear))
    if FINISH_BORE is not None:
        chamfer_inside(p, 0, 0, FINISH_BORE / 2, zt, 0.35, T["F"], z_clear)
        p("G00 Z%s" % f(z_clear))
    p.end_tool(z_clear)
    if FINISH_BORE is None:
        p.c("BLANK A IS OPEN: the finish bore and its chamfer are not in this program")
        p.c("Before unclamping: measure the OD (136.0 +-0.2) and the bore's roughed Ø%.1f and depth" % C.ROUGH_BORE)
        p("M00")
    else:
        p.c("Before unclamping: the bore at its top, middle and floor; the OD; the depth 34.0 from the top")
        p("M00")
    return p.text()


def prog_b():
    p = Prog(11042, "MK-10C SETUP B FLOOR UP DM-1 SOFT JAWS")
    p.c("Redraw of Dec 31 (PR 680). Replaces PR 504's O11032: do not run that one")
    p.c("Hold: soft jaws bored Ø136.0 x 15.0 deep, faces at y +-60; the top face down on the pocket's ledge")
    p.c("Zero: X0 Y0 the soft jaws' bore [or the part's OD above the jaws]. Z0 the pocket's ledge, probed empty")
    p.c("Spigot face = Z43.0. Datum A = Z40.0. The spigot and the Ø76 bore are at Y+20 [the flip is about Y]")
    z_clear = 50.0
    zs, za = ZB - (-C.SP_H), ZB - 0.0                           # 43.0, 40.0
    T = p.tool(15, TOOLS, "face the raw bottom to the spigot's face, Z43.0")
    p.start(15, -110.0, -60.0, 70.0)
    p("G00 Z%s" % f(z_clear))
    for zf in (43.35, zs):
        p("G01 Z%s F600." % f(zf))
        for i, yy in enumerate((-60.0, -20.0, 20.0, 60.0)):
            x1 = 110.0 if i % 2 == 0 else -110.0
            if i:
                p("G01 Y%s F%d" % (f(yy), T["F"]))
            p("G01 X%s F%d" % (f(x1), T["F"]))
        p("G00 Z%s" % f(z_clear))
        p("G00 X-110. Y-60.")
    p.end_tool(z_clear)

    T = p.tool(6, TOOLS, "rough round the OD and the corners down to Z%s [part z %.1f], 0.3 left" % (f(ZB - OD_TOP_B), OD_TOP_B))
    p.start(6, 110.0, 0.0, 70.0)
    p("G00 Z%s" % f(z_clear))
    outside_rings(p, 0, 0, OD_R + 6.35, math.hypot(BX, BY) + 6.35 - 3.0, 0.3, 9.0,
                  levels(zs, ZB - OD_TOP_B, 3.0), T["F"], 110.0)
    p.c("rough round the spigot down to datum A, Z40.0, 0.3 left")
    p("G00 Z%s" % f(z_clear))
    p("G00 %s" % xy(110.0, C.SP_Y))
    outside_rings(p, 0, C.SP_Y, SP_R + 6.35, 88.0 + 6.35 - 6.35, 0.3, 9.0, levels(zs, za, 1.5), T["F"], 110.0)
    p.c("the Ø%.1f bore through the spigot and the floor, from the middle out, to Z32.0 [2 past the floor]" % C.BR_D)
    zb = ZB - (C.FLOOR + 2.0)                                    # 32.0: the corner radius ends in the lens bore
    pocket(p, 0, C.SP_Y, BR_R - 6.35, 0.3, 9.0, zs, levels(zs, zb, 2.5), T["F"], z_clear)
    p.c("finish: the OD to Z%s, the spigot, the Ø%.1f bore" % (f(ZB - OD_TOP_B), C.BR_D))
    finish_outside(p, 0, 0, OD_R + 6.35, ZB - OD_TOP_B, 1200.0, z_clear=z_clear)
    p("G00 Z%s" % f(z_clear))
    finish_outside(p, 0, C.SP_Y, SP_R + 6.35, za, 1200.0, z_clear=z_clear)
    p("G00 Z%s" % f(z_clear))
    finish_bore(p, 0, C.SP_Y, BR_R - 6.35, zb, 1200.0, z_clear=z_clear)
    p("G00 Z%s" % f(z_clear))
    p.end_tool(z_clear)

    T = p.tool(13, TOOLS, "break the edges 0.35 x 45: the spigot, the Ø76 bore's mouth, the OD at datum A")
    p.start(13, 110.0, 0.0, 70.0)
    chamfer_outside(p, 0, C.SP_Y, SP_R, zs, 0.35, T["F"], z_clear)
    p("G00 Z%s" % f(z_clear))
    chamfer_inside(p, 0, C.SP_Y, BR_R, zs, 0.35, T["F"], z_clear)
    p("G00 Z%s" % f(z_clear))
    chamfer_outside(p, 0, 0, OD_R, za, 0.35, T["F"], z_clear)
    p("G00 Z%s" % f(z_clear))
    p.end_tool(z_clear)
    p.c("Before unclamping: 40.0 +-0.1 [A to the top face], 6.0 +-0.1 [the floor], the spigot Ø87 -0.10/0 and 3.0")
    p("M00")
    return p.text()


def prog_c():
    p = Prog(31041, "MK-10C SETUP C SET SCREWS VF-4 ROTARY")
    p.c("Redraw of Dec 31 (PR 680). Replaces PR 504's O31031 and O11033: do not run those")
    p.c("Hold: 3-jaw chuck on the rotary, soft jaws bored Ø136 x 14 with a 3 mm step; datum A on the step")
    p.c("Jaws at 90, 210, 330 deg of the part [between the holes]. The spigot faces the chuck")
    p.c("Zero: X0 on the jaws' step [datum A], probed empty. Y0 Z0 on the A axis. Holes at X32.0")
    p.c("A60 = hole C1 [30 deg], A180 = C3 [270 deg], A300 = C2 [150 deg]: each comes to the top")
    idx = [(60.0, "C1 AT 30 DEG"), (180.0, "C3 AT 270 DEG"), (300.0, "C2 AT 150 DEG")]
    xh = C.SS_Z
    r_od = OD_R
    z_clear = r_od + 12.0
    bore_r = (FINISH_BORE or C.mid(C.PLACEHOLDER_A + C.BORE_OVER, C.BORE_TOL)) / 2
    for t, note, cyc in (
            (5, "spot each hole, 90 deg, to Ø4.4 on the OD", "G81 Z%s R%s F%s" % (f(r_od - 2.2), f(r_od + 3.0), "300.")),
            (16, "drill Ø3.3 through the wall, peck 2.0", "G83 Z%s R%s Q2. F%s" % (f(min(ROUGH_R, bore_r) - 2.5),
                                                                                  f(r_od + 3.0), "400.")),
            (17, "tap M4 x 0.7 through the wall [rigid: F = S x 0.7]",
             "G84 Z%s R%s F%s" % (f(min(ROUGH_R, bore_r) - 2.0), f(r_od + 5.0), "420."))):
        T = p.tool(t, TOOLS_C, note)
        p("G00 G90 A%s" % f(idx[0][0]))
        p.start(t, xh, 0.0, z_clear + 20.0)
        p("G00 Z%s" % f(z_clear))
        for k, (a, lab) in enumerate(idx):
            if k:
                p("G80")
                p("G00 Z%s" % f(z_clear))
                p("G00 A%s" % f(a))
            p.c(lab)
            p("G98 %s X%s Y0. %s" % (cyc.split()[0], f(xh), " ".join(cyc.split()[1:])))
        p("G80")
        p.end_tool(z_clear)
    p("G00 A0.")
    p.c("Before unclamping: an M4 plug gauge or a screw in each hole; deburr inside the bore by hand")
    p("M00")
    return p.text()


# ------------------------------------------------------------------------------------------------ fixtures and STLs
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, h, base, d=(0, 0, 1)):
    return cq.Solid.makeCylinder(r, h, V(*base), V(*d))


def export(shape, path, mat=None):
    s = shape
    if mat is not None:
        s = shape.transformGeometry(cq.Matrix(mat))
    cq.exporters.export(cq.Workplane().add(s), str(path), tolerance=0.05, angularTolerance=0.15)


M_A = [[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 1, -ZA], [0, 0, 0, 1]]   # turned 90 deg: the bar's edges (part x) in the jaws
M_B = [[-1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, ZB], [0, 0, 0, 1]]
M_C = [[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]


def fixtures():
    """-> {setup: [(name, shape in WCS, frame, color)]}"""
    out = {}
    # A: the vise. Jaws 6 x 1-3/4 in. on the bar's mill-finished edges (part x = +-69.85, WCS y), parallels under
    # them; the sawn ends (part y) lie along the jaws (WCS x)
    ja = JAW_TOP_A - ZA                                   # jaw tops, WCS
    pb = BZ0 - PAR_H - ZA                                 # the vise bed (the parallels' feet), WCS
    out["A"] = [
        ("vise fixed jaw", box(-82.5, 82.5, BX, BX + 60.0, ja - 100.0, ja), "wcs", "#5a6b7a"),
        ("vise moving jaw", box(-82.5, 82.5, -BX - 60.0, -BX, ja - 100.0, ja), "wcs", "#6d7f8f"),
        ("vise bed", box(-82.5, 82.5, -BX, BX, pb - 60.0, pb), "wcs", "#4b5866"),
        ("parallels 1-3/8 in.", box(-76.2, 76.2, -BX, -BX + 3.175, pb, BZ0 - ZA).fuse(
            box(-76.2, 76.2, BX - 3.175, BX, pb, BZ0 - ZA)), "wcs", "#b0b8c0"),
    ]
    # B: soft jaws, faces at y +-60, a Ø136 x 15 pocket on their parting line, the ledge at Z0
    top = GRIP_B
    sj = box(-76.2, 76.2, SJ_FACE_B, SJ_FACE_B + 38.1, top - JAW_H, top).fuse(
        box(-76.2, 76.2, -SJ_FACE_B - 38.1, -SJ_FACE_B, top - JAW_H, top))
    sj = sj.cut(cyl(OD_R + 0.02, GRIP_B + 1.0, (0, 0, 0.0)))
    out["B"] = [
        ("soft jaws, bored Ø136 x 15", sj, "wcs", "#8a7f6a"),
        ("vise bed", box(-82.5, 82.5, -SJ_FACE_B - 38.1, SJ_FACE_B + 38.1, top - JAW_H - 60.0, top - JAW_H),
         "wcs", "#4b5866"),
    ]
    # C: a 6 in. 3-jaw chuck on the rotary; soft jaws grip z 0 to 14 with a 3 mm step under datum A (part frame
    # here, moved to WCS below)
    jaws = None
    for a in JAW_ANG_C:
        j = box(OD_R - STEP_C, OD_R + 22.0, -12.5, 12.5, -8.0, GRIP_C)
        j = j.cut(cyl(OD_R + 0.02, GRIP_C + 1.0, (0, 0, 0.0)))
        j = j.rotate(V(0, 0, 0), V(0, 0, 1), a)
        jaws = j if jaws is None else jaws.fuse(j)
    chuck = cyl(82.5, 75.0, (0, 0, -8.0 - 75.0))
    out["C"] = [
        ("chuck soft jaws, bored Ø136 x 14, 3 mm step", jaws.transformGeometry(cq.Matrix(M_C)), "rotary", "#8a7f6a"),
        ("6 in. 3-jaw chuck", chuck.transformGeometry(cq.Matrix(M_C)), "rotary", "#4f5d6b"),
        ("HRT210 rotary body", box(-83.0 - 8.0 - 130.0, -83.0 - 8.0, -105.0, 105.0, -HRT_CENTER, 120.0),
         "wcs", "#3d4954"),
    ]
    return out


def write_all():
    PROG.mkdir(exist_ok=True)
    SIM.mkdir(exist_ok=True)
    progs = {"A": prog_a(), "B": prog_b(), "C": prog_c()}
    for k, txt in progs.items():
        (PROG / ("%s.nc" % k)).write_text(txt)
    # the blank and the target (the finished piece as mk10c.py draws it: bore at mid-band of the placeholder)
    blank = box(-BX, BX, -BY, BY, BZ0, BZ1)
    export(blank, SIM / "blank.stl")
    target = C.build(C.resolve(C.BLANK_A))
    export(target, SIM / "target.stl")
    fx = fixtures()
    setups = []
    titles = {"A": "Setup A: open end up in the vise (DM-1): face, OD, lens bore",
              "B": "Setup B: floor up in bored soft jaws (DM-1): face, OD, spigot, Ø76 bore",
              "C": "Setup C: three M4 set screws on the rotary (VF-4)"}
    mats = {"A": M_A, "B": M_B, "C": M_C}
    for k in ("A", "B", "C"):
        fl = []
        for i, (name, shape, frame, color) in enumerate(fx[k]):
            fn = "fix_%s_%d.stl" % (k, i)
            export(shape, SIM / fn)
            fl.append(dict(name=name, stl=fn, frame=frame, color=color))
        if k == "C":
            wim = [-950.0, -254.0, VF4["table"]["top_z_machine"] + HRT_CENTER]
            tools = {t: {kk: vv for kk, vv in v.items() if kk not in ("S", "F")} for t, v in TOOLS_C.items()}
        else:
            jaw_top_m = DM1["table"]["top_z_machine"] + VISE_JAW_TOP_ABOVE_TABLE
            wim = [-254.0, -203.0, jaw_top_m - ((JAW_TOP_A - ZA) if k == "A" else GRIP_B)]
            tools = {t: {kk: vv for kk, vv in v.items() if kk not in ("S", "F")} for t, v in TOOLS.items()}
        setups.append(dict(name=k, title=titles[k], gcode="../programs/%s.nc" % k, part_to_wcs=mats[k],
                           wcs_in_machine=[round(v, 3) for v in wim], rotary={"axis": "X"} if k == "C" else None,
                           fixtures=fl, tools=tools, **({"machine": VF4} if k == "C" else {})))
    job = dict(piece="MK-10c lens collar (redraw, Dec 31)", out="out", units="mm", blank_stl="blank.stl",
               target_stl="target.stl", voxel_mm=0.5, machine=DM1, setups=setups)
    (SIM / "job.json").write_text(json.dumps(job, indent=1) + "\n")
    return progs


if __name__ == "__main__":
    progs = write_all()
    for k, t in progs.items():
        print("%s.nc: %d lines" % (k, t.count("\n")))
