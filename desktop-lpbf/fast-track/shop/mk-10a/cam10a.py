#!/usr/bin/env python3
"""MK-10a's machine setups (Dec 31): the lathe programs, the slitting program, their fixtures and tools, a job for
../sim/gsim.py (the mill) and a 2D check of the lathe passes (lathe_check.py).

    /tmp/venv/bin/python cam10a.py        -> programs/L1A.nc, L1B.nc, L2.nc, R.nc; sim/job.json (+ STLs)
    xvfb-run -a /tmp/venv/bin/python ../sim/gsim.py sim/job.json --video
    /tmp/venv/bin/python lathe_check.py   -> sim/out/lathe.json, lathe.md, stills

The order of work (mk10a.py's drawing, the README's setup sheets):
  S0   saw L043 into two 112.9 mm blanks; the second is the proof piece (P-19): it goes through L1 and R first.
  L1A  ST-25Y, soft jaws on the OD: face the foot, bore the counterbore, chamfer.
  L1B  ST-25Y, flipped, the foot on the jaws' step: face the top end to 110.7 (FACE_LAST long), chamfer.
  R    VF-4, the rotary as a horizontal chuck; soft jaws on the foot end, a jaw straight up at A0. First decision
       4's four blind M4 holes (spot, drill, tap) at A-60 (the +x half's, at 60 deg) and A-120 (the -x half's), the
       brake on for each; then at A0, brake on, the slitting saw cuts the +y seam from WCS -Y, then the -y seam from
       WCS +Y: no index between them, so a Z0 error moves both seams the same way and they stay in one plane. Each
       seam stops short of both ends: the tabs hold the halves.
  ---  row B4 and a focus test (cut-order row 4)
  L2   ST-25Y, the L1B jaws: face the top end to BLANK B (mk10a.py), the tabs still holding.
  H    bench: saw the four tabs through, file, deburr, scribe +x/-x; epoxy the strips (drawing note 5).

Every toolpath is the tool's center or nose point (no cutter or nose compensation), from mk10a.py's numbers.
Part frame (mk10a.py): z 0 the foot, the axis on z, the seams in the plane x = 0 at +-y.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "mk-10c"))

import cadquery as cq  # noqa: E402

import mk10a as A  # noqa: E402

V = cq.Vector
PROG, SIM = HERE / "programs", HERE / "sim"
IN = 25.4
RO, RI = A.OD / 2, A.ID / 2
LS = A.L0 + A.FACE_LAST                      # the length as slit (110.7 at the expected B4)
L_FIN = A.length(A.BLANK_B4)

# ---- setup R: the saw and the jaws ----
YC, Z0C, Z1C, H_OUT, H_IN = A.saw_centers(LS)   # saw center's radial offset; its X from Z0C to Z1C
SAW_T = 0.79                                  # 1/32 in.
Y_CLEAR = RO + A.SAW_D / 2 + 5.0              # saw center where its rim is 5 mm off the OD
Y_AWAY = 140.0
Z_UP = 150.0                                  # crossing over the top: the saw's bottom above the top jaw (r 80)
S_SAW, F_PLUNGE, F_SLIT = 500, 40.0, 150.0
JAW_ANG_R = (90.0, 210.0, 330.0)              # WCS angle from +Y toward +Z at A0: a jaw straight up
JAW_GRIP, JAW_STEP, JAW_R_OUT, JAW_W = 15.0, 23.0, 80.0, 25.0   # grip 15 deep, the step 23 tall under the foot
CHUCK_R, CHUCK_L = 82.5, 75.0                 # 6 in. 3-jaw chuck on the HRT210
HRT_CENTER = 152.4                            # the HRT210's center height (Haas drawing, 2016; not measured, P-16)
NUT = dict(r=16.0, h=8.0)                     # the saw arbor's nut under the saw: not in gsim (tools exist above
#                                               their tip only); its clearances are computed here
M_R = [[0, 0, 1, 0], [0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]]   # part -> WCS at A0: z->X, y->-Y, x->Z

DM_VF4 = {"name": "Haas VF-4 with an HRT210 rotary", "travel": {"X": [-1270, 0], "Y": [-508, 0], "Z": [-635, 0]},
          "table": {"size": [1321, 457], "top_z_machine": -737.0, "center_xy_machine": [-635, -254]},
          "spindle_nose": [[0, 60, 70], [60, 400, 110]], "rapid_mm_min": 25400, "rapid_a_deg_s": 90.0}
# decision 4's holes (mk10a.py HOLES): the same tools as MK-10c's setup C, but a bottoming tap (the holes are blind)
HOLE_IDX = ((-60.0, "+x"), (-120.0, "-x"))    # A brings the half's holes (part angle 60 / 120 deg) to the top
HOLE_R_PLANE = RO + 3.0                       # 53.8: the cycles' R plane, 3 over the crown
HOLE_Z_SPOT = RO - A.HOLE_SPOT / 2            # 48.7: 90 deg spot to Ø4.2
HOLE_Z_DRILL = RO - A.HOLE_DEPTH - (A.HOLE_DRILL / 2) / math.tan(math.radians(59.0))   # 45.809: the point's tip
HOLE_Z_TAP = RO - A.HOLE_DEPTH + 0.1          # 46.9: the bottoming tap's tip, 0.1 over the full-Ø depth
HOLE_Z_CLEAR = 80.0                           # the initial plane (G98): indexing happens up here
TOOLS_R = {
    "5": dict(name="T5 1/4 in. 90 deg spot drill", type="spot", d=6.35, point_angle=90, flute_len=10.0, shank_d=6.35,
              gauge_len=85.0, holder=[[30.0, 70.0, 14.0], [70.0, 85.0, 31.75]], S=3000, F=300),
    "16": dict(name="T16 3.3 mm jobber drill (M4 tap drill), 36 flutes", type="drill", d=3.3, point_angle=118,
               flute_len=36.0, shank_d=3.3, gauge_len=95.0, holder=[[42.0, 80.0, 14.0], [80.0, 95.0, 31.75]],
               S=4000, F=400),
    "18": dict(name="T18 M4 x 0.7 spiral flute bottoming tap (1.5 to 2 thread chamfer), in a tapping collet",
               type="tap", d=4.0, flute_len=13.0, shank_d=4.0, gauge_len=100.0,
               holder=[[45.0, 85.0, 16.0], [85.0, 100.0, 31.75]], S=600, F=420),
    "20": {"name": "T20 slitting saw 2-1/2 x 1/32 in. HSS, 7/8 in. arbor hole, on a 1 in. arbor",
           "type": "face", "d": A.SAW_D, "flute_len": SAW_T, "shank_d": 38.1, "gauge_len": 110.0,
           "holder": [[10.0, 60.0, 15.9], [60.0, 110.0, 31.75]], "S": S_SAW},
}

# ---- the lathe (ST-25Y): Haas lathe code, X on diameter ----
LATHE_TOOLS = {
    "T0101": dict(name="T0101 OD turn/face, CNMG 432 (R0.8), 80 deg, left hand holder 1 in. square",
                  nose_r=0.8, kind="od"),
    "T0303": dict(name="T0303 boring bar Ø20 (Ø25 min bore), CCMT 21.51 (R0.4), 95 deg, 90 mm out of the holder",
                  nose_r=0.4, kind="bore", bar_d=20.0, bar_out=90.0),
    "T0505": dict(name="T0505 OD chamfer: the T0101 holder's 45 deg path (the same insert)", nose_r=0.8, kind="od"),
}
LATHE_S, LATHE_SMAX, LATHE_F_ROUGH, LATHE_F_FIN = 180, 1500, 0.15, 0.08   # G96 m/min, G50 cap, mm/rev
SJ_L = dict(bore_d=A.OD, grip=20.0, step_r=47.0, step_h=10.0, jaw_r_out=110.0, chuck_r=127.0,  # ST-25Y 10 in.
            jaw_len=50.0)


def f(v, nd=3):
    """a number for Haas code: always with a decimal point (X150. not X150), trailing zeros dropped"""
    s = "%.*f" % (max(nd, 1), v)
    s = s.rstrip("0")
    return "0." if s in ("-0.", "0.", "") else s


def g(v, nd=2):
    """a number for a comment: 15, 4, 101.6 (no trailing point)"""
    s = ("%.*f" % (nd, v)).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def cmt(s):
    """a Haas comment: upper case, ASCII, no parentheses inside (the first ')' ends a comment)"""
    s = s.upper().replace("Ø", "DIA ").replace("±", "+-").replace("°", " DEG").replace(";", ",")
    return "(%s)" % s.replace("(", "[").replace(")", "]")


def head(o, title, lines):
    return ["%", "O%05d %s" % (o, cmt(title))] + [cmt(s) for s in lines]


def prog_holes():
    """decision 4's four blind M4 holes: spot, drill, tap; A-60 for the +x half's pair, A-120 for the -x half's"""
    gl = []
    for t, note, cyc in (
            (5, "spot each hole 90 deg to DIA %s" % g(A.HOLE_SPOT, 1),
             "G81 Z%s R%s F%s" % (f(HOLE_Z_SPOT), f(HOLE_R_PLANE), f(TOOLS_R["5"]["F"], 0))),
            (16, "drill DIA 3.3 x %s full DIA, the point to Z%s, peck 1.5" % (g(A.HOLE_DEPTH, 1), g(HOLE_Z_DRILL, 2)),
             "G83 Z%s R%s Q1.5 F%s" % (f(HOLE_Z_DRILL), f(HOLE_R_PLANE), f(TOOLS_R["16"]["F"], 0))),
            (18, "tap M4 x 0.7 blind, rigid: F = S x 0.7, %s of full thread" % g(A.HOLE_TAP, 1),
             "G84 Z%s R%s F%s" % (f(HOLE_Z_TAP), f(HOLE_R_PLANE + 2.0), f(TOOLS_R["18"]["F"], 0)))):
        T = TOOLS_R[str(t)]
        gl += ["(%s)" % cmt(note)[1:-1], "T%d M06 %s" % (t, cmt(T["name"])),
               "G00 G90 G17 G21 G54 S%d M03" % T["S"]]
        for k, (a, lab) in enumerate(HOLE_IDX):
            xs = A.HOLES[lab][1]
            gl += ["M11", "G00 A%s" % f(a), "M10", "(%s HALF: PART %d DEG AT THE TOP)" % (lab.upper(), round(-a))]
            if k == 0:
                gl += ["G00 X%s Y0." % f(xs[0]), "G43 H%02d Z%s M08" % (t, f(HOLE_Z_CLEAR))]
            gl += ["G98 %s X%s Y0. %s" % (cyc.split()[0], f(xs[0]), " ".join(cyc.split()[1:])),
                   "X%s" % f(xs[1]), "G80"]
        gl += ["M09", "M05", "G28 G91 Z0.", "G90"]
    gl += ["M11", "G00 A0.", "M10"]
    return gl


def prog_r():
    """decision 4's holes, then the two seams on the VF-4: the +y seam (part) from WCS -Y, the -y seam from WCS +Y,
    at A0 with the brake on"""
    gl = head(31042, "MK-10A SETUP R HOLES AND SEAMS VF-4 ROTARY", [
        "Redraw of Dec 31 [PR 680], decision 4's holes added Jan 1. Replaces PR 504's O31011: do not run that",
        "Hold: the rotary's 3-jaw chuck, soft jaws bored DIA %s x %s deep, the foot on their step" % (
            g(A.OD, 1), g(JAW_GRIP, 0)),
        "A jaw straight up at A0 (jaws at 90, 210, 330 deg). A indexes only for the holes: M11, move, M10",
        "Zero: X0 on the foot face (the jaws' step), Y0 Z0 on the A axis",
        "Holes: 2 x M4 blind per half, +x half at A-60, X%s and X%s; -x half at A-120, X%s and X%s" % (
            g(A.HOLES["+x"][1][0], 1), g(A.HOLES["+x"][1][1], 1), g(A.HOLES["-x"][1][0], 1),
            g(A.HOLES["-x"][1][1], 1)),
        "T5 spot, T16 DIA 3.3 drill, T18 M4 bottoming tap; their Z on the tool tip",
        "T20 slitting saw DIA %s x 0.79, its Z on the saw's bottom face" % g(A.SAW_D, 1),
        "Each seam: saw center X%s to X%s, the rim %s past an 88.9 bore" % (g(Z0C, 2), g(Z1C, 2), g(A.SAW_PAST, 2)),
        "Tabs left: %s at the foot, %s at the top end, outside" % (g(A.TAB_FOOT, 0), g(A.TAB_TOP, 0)),
        "Prove it on the second length of L043 first (P-19)",
    ])
    gl += prog_holes()
    zc = -SAW_T / 2
    gl += ["(THE SEAMS, AT A0, BRAKE ON)", "T20 M06", "G00 G90 G17 G21 G54 S%d M03" % S_SAW,
           "G00 X%s Y%s" % (f(Z0C, 3), f(-Y_AWAY)),
          "G43 H20 Z%s M08" % f(Z_UP), "G00 Z%s" % f(zc, 3)]
    for k, sg in enumerate((-1, 1)):
        gl += ["(SEAM %d: PART %sY, FROM WCS %sY)" % (k + 1, "+" if sg < 0 else "-", "-" if sg < 0 else "+")]
        if k == 1:
            gl += ["G00 X%s Y%s" % (f(Z0C, 3), f(sg * Y_AWAY)), "G00 Z%s" % f(zc, 3)]
        gl += ["G00 Y%s" % f(sg * Y_CLEAR, 3),
              "G01 Y%s F%s" % (f(sg * YC, 3), f(F_PLUNGE, 0)),
              "G01 X%s F%s" % (f(Z1C, 3), f(F_SLIT, 0)),
              "G01 Y%s F%s" % (f(sg * Y_CLEAR, 3), f(4 * F_SLIT, 0)),
              "G00 Y%s" % f(sg * Y_AWAY),
              "G00 Z%s" % f(Z_UP)]
    gl += ["M09", "M05", "G28 G91 Z0.", "G90", "G00 Y0.", "M30", "%"]
    return "\n".join(gl) + "\n"


# ---- the lathe programs: (op, list of (code, X diameter, Z)) for the 2D check, and the text ----
CH = 0.5                                     # every edge: 0.5 x 45 deg (drawing note 6: break edges 0.2 to 0.5)


def chamfer_od(r_edge, z_face, rn, c=CH):
    """an OD corner (material at r <= r_edge, z <= z_face): the imaginary tip's 45 deg path that puts the nose
    (radius rn, its center at the tip + (rn, rn)) on the chamfer line; without this an R0.8 nose leaves almost none"""
    k = r_edge - c + z_face - rn * (2.0 - math.sqrt(2.0))
    zs, ze = z_face + 0.5, z_face - c - 1.0
    return [("G00", 2 * (k - zs), zs + 2.0), ("G00", 2 * (k - zs), zs), ("G01", 2 * (k - ze), ze, LATHE_F_FIN)]


def chamfer_bore(r_edge, z_face, rn, c=CH):
    """a bore corner (material at r >= r_edge, z <= z_face), for the boring bar (nose center at the tip + (-rn, rn))"""
    k = r_edge + c - z_face + rn * (2.0 - math.sqrt(2.0))
    zs, ze = z_face + 0.5, z_face - c - 1.0
    return [("G00", 2 * (k + zs), zs + 2.0), ("G00", 2 * (k + zs), zs), ("G01", 2 * (k + ze), ze, LATHE_F_FIN)]


def lathe_moves_l1a():
    """the foot: face 1.1 (the blank's sawn end), the counterbore, chamfers. Z0 the finished foot face"""
    cb_d, cb_h = A.C10.mid(A.CB_D, A.CB_TOL), A.C10.mid(A.CB_H, A.CB_HTOL)
    stock_face = (A.BLANK_L - LS) / 2                  # 1.1 off each end of the sawn blank
    rn1, rn3 = LATHE_TOOLS["T0101"]["nose_r"], LATHE_TOOLS["T0303"]["nose_r"]
    mv = [("T0101", None, None)]
    for zf in (round(stock_face - 0.6, 3), 0.0):       # rough then finish face
        mv += [("G00", A.OD + 4.0, zf + 2.0), ("G00", A.OD + 4.0, zf),
               ("G01", A.ID - 4.0, zf, LATHE_F_ROUGH if zf > 0 else LATHE_F_FIN), ("G00", A.ID - 4.0, zf + 2.0)]
    mv += chamfer_od(RO, 0.0, rn1) + [("G00", A.OD + 6.0, 2.5)]
    mv += [("T0303", None, None)]
    for d in (A.ID + 1.0, A.ID + 2.0, cb_d - 0.4, cb_d):
        fin = d == cb_d
        mv += [("G00", d, 2.0), ("G01", d, -cb_h, LATHE_F_FIN if fin else LATHE_F_ROUGH),
               ("G01", A.ID - 1.0, -cb_h, LATHE_F_FIN), ("G00", A.ID - 1.0, 2.0)]
    mv += chamfer_bore(cb_d / 2, 0.0, rn3) + [("G00", A.ID - 1.0, -2.0), ("G00", A.ID - 1.0, 2.5)]
    return mv


def lathe_moves_face_top(z_finish, z_stock):
    """face the top end from z_stock down to z_finish (Z0 = the finished face), chamfer the OD and the bore edges"""
    rn1, rn3 = LATHE_TOOLS["T0101"]["nose_r"], LATHE_TOOLS["T0303"]["nose_r"]
    mv = [("T0101", None, None)]
    steps = []
    z = z_stock
    while z - 1.0 > z_finish + 0.25:
        z -= 1.0
        steps.append(round(z, 3))
    steps += [round(z_finish + 0.25, 3), z_finish]
    for zf in steps:
        fin = zf == z_finish
        mv += [("G00", A.OD + 4.0, zf + 2.0), ("G00", A.OD + 4.0, zf),
               ("G01", A.ID - 4.0, zf, LATHE_F_FIN if fin else LATHE_F_ROUGH), ("G00", A.ID - 4.0, zf + 2.0)]
    mv += chamfer_od(RO, z_finish, rn1) + [("G00", A.OD + 6.0, z_finish + 2.5)]
    mv += [("T0303", None, None)] + chamfer_bore(RI, z_finish, rn3) + [
        ("G00", A.ID - 3.0, z_finish - 2.0), ("G00", A.ID - 3.0, z_finish + 2.5)]
    return mv


def lathe_text(o, title, notes, mv):
    gl = head(o, title, notes)
    gl += ["G28 U0. W0.", "G18 G21 G40 G99"]
    cur = None
    for m in mv:
        if m[1] is None:
            if cur:
                gl += ["G00 X%s Z%s M09" % (f(A.OD + 30.0, 1), f(30.0, 1)), "G28 U0. W0.", "M01"]
            t = LATHE_TOOLS[m[0]]
            gl += [cmt(t["name"]), "%s" % m[0],
                  "G50 S%d" % LATHE_SMAX, "G96 S%d M03" % LATHE_S, "G00 X%s Z%s M08" % (f(A.OD + 30.0, 1), f(30.0, 1))]
            cur = m[0]
            continue
        line = "%s X%s Z%s" % (m[0], f(m[1], 3), f(m[2], 3))
        if m[0] == "G01":
            line += " F%s" % f(m[3], 3)
        gl.append(line)
    gl += ["G00 X%s Z%s M09" % (f(A.OD + 30.0, 1), f(30.0, 1)), "G28 U0. W0.", "M05", "M30", "%"]
    return "\n".join(gl) + "\n"


def lathe_jobs():
    stock_face = (A.BLANK_L - LS) / 2
    l1a = lathe_moves_l1a()
    # L1B: the piece flipped, the foot on the jaws' step; Z0 at the finished top face (110.7 from the foot), the
    # stock 1.1 above it; L2: Z0 at the final top face (BLANK B), the stock FACE_LAST (or B4's change) above it
    l1b = lathe_moves_face_top(0.0, stock_face)
    l2 = lathe_moves_face_top(0.0, LS - L_FIN)
    jobs = dict(
        L1A=dict(o=21043, title="MK-10A SETUP L1A THE FOOT ST-25Y", moves=l1a, length_before=A.BLANK_L - stock_face,
                 notes=["Redraw of Dec 31 [PR 680]. Replaces PR 504's O21011: do not run that",
                        "Hold: soft jaws bored DIA 101.6 x 20, the sawn blank %s long, its back end on their step"
                        % g(A.BLANK_L, 1),
                        "Zero: Z0 on the finished foot face, %s in from the sawn end" % g(stock_face, 2),
                        "Face, then the counterbore DIA %s +0.1/0 x %s +0.2/0, then chamfers" % (
                            g(A.CB_D, 1), g(A.CB_H, 1)),
                        "Measure the bore at both ends first: 88.9 expected"]),
        L1B=dict(o=21044, title="MK-10A SETUP L1B THE TOP END TO %s ST-25Y" % g(LS, 1), moves=l1b,
                 length_before=A.BLANK_L - stock_face,
                 notes=["Redraw of Dec 31 [PR 680]. Replaces PR 504's O21012: do not run that",
                        "Hold: the same soft jaws, the foot face on their step, the counterbore toward the chuck",
                        "Zero: Z0 = %s from the step [the foot]: face to there, %s long until row B4" % (
                            g(LS, 2), g(A.FACE_LAST, 1))]),
        L2=dict(o=21045, title="MK-10A SETUP L2 LAST FACE TO BLANK B ST-25Y", moves=l2, length_before=LS,
                notes=["Redraw of Dec 31 [PR 680]. Run only after row B4 and the focus test",
                       "The tube is slit: the tabs hold the halves. Jaws between the seams, a light grip",
                       "Zero: Z0 = BLANK B = %s - (B4 - %s) from the step. Now %s [B4 %s]" % (
                           g(A.L0, 1), g(A.B4_EXP, 1), g(L_FIN, 2),
                           "not measured" if A.BLANK_B4 is None else g(A.BLANK_B4, 2))]),
    )
    return jobs


# ---- solids for the sim (part frame) ----
def cyl(r, h, base, d=(0, 0, 1)):
    return cq.Solid.makeCylinder(r, h, V(*base), V(*d))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def export(shape, path):
    cq.exporters.export(cq.Workplane().add(shape), str(path), tolerance=0.05, angularTolerance=0.15)


def fixtures_r():
    """WCS at A0: X along the axis (X0 the foot face), the jaws at JAW_ANG_R from +Y toward +Z"""
    jaws = None
    for a in JAW_ANG_R:
        j = box(-JAW_STEP, JAW_GRIP, 47.0, JAW_R_OUT, -JAW_W / 2, JAW_W / 2)       # along +Y, then turned about X
        j = j.cut(cyl(RO + 0.02, JAW_GRIP + 1.0, (0, 0, 0), (1, 0, 0)))
        j = j.rotate(V(0, 0, 0), V(1, 0, 0), a)
        jaws = j if jaws is None else jaws.fuse(j)
    chuck = cyl(CHUCK_R, CHUCK_L, (-JAW_STEP - CHUCK_L, 0, 0), (1, 0, 0))
    plate = cyl(105.0, 8.0, (-JAW_STEP - CHUCK_L - 8.0, 0, 0), (1, 0, 0))
    body = box(-JAW_STEP - CHUCK_L - 8.0 - 130.0, -JAW_STEP - CHUCK_L - 8.0, -105.0, 105.0, -HRT_CENTER, 120.0)
    return [("soft jaws, bored Ø101.6 x 15, the foot on a step; a jaw straight up", jaws, "rotary", "#8a7f6a"),
            ("6 in. 3-jaw chuck", chuck, "rotary", "#4f5d6b"),
            ("HRT210 faceplate", plate, "rotary", "#59656f"),
            ("HRT210 rotary body", body, "wcs", "#3d4954")]


def blank_r():
    """the tube as it comes off L1: LS long, the counterbore at the foot"""
    return A.tube(LS)


def nut_clearance():
    """the arbor's nut under the saw (Ø32 x 8), not in gsim: its least clearance to the tube, the jaws and the
    chuck over both seams' paths (each a straight run at Z under the saw)"""
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    tube_w = A.as_slit(LS).transformGeometry(cq.Matrix(M_R))
    fx = {n: s for n, s, _, _ in fixtures_r()}
    out = {}
    zt = -SAW_T / 2
    for sg, lab in ((-1, "seam 1 (from -Y)"), (1, "seam 2 (from +Y)")):
        # the swept nut along X at the cutting depth, and the plunge along Y at each end
        run = cyl(NUT["r"], NUT["h"], (Z0C, sg * YC, zt - NUT["h"])).fuse(
            cyl(NUT["r"], NUT["h"], (Z1C, sg * YC, zt - NUT["h"]))).fuse(
            box(Z0C, Z1C, sg * YC - NUT["r"], sg * YC + NUT["r"], zt - NUT["h"], zt))
        plunge = box(Z0C - NUT["r"], Z0C + NUT["r"], min(sg * YC, sg * Y_CLEAR), max(sg * YC, sg * Y_CLEAR),
                     zt - NUT["h"], zt)
        sw = run.fuse(plunge)
        row = {}
        for name, s in [("the tube", tube_w)] + list(fx.items()):
            d = BRepExtrema_DistShapeShape(sw.wrapped, s.wrapped)
            row[name] = round(d.Value(), 2) if d.IsDone() else None
        out[lab] = row
    return out


def write_all():
    PROG.mkdir(exist_ok=True)
    SIM.mkdir(exist_ok=True)
    (PROG / "R.nc").write_text(prog_r())
    lj = lathe_jobs()
    for k, j in lj.items():
        (PROG / ("%s.nc" % k)).write_text(lathe_text(j["o"], j["title"], j["notes"], j["moves"]))
    export(blank_r(), SIM / "blank.stl")
    export(A.as_slit(LS).cut(A.hole_cuts("+x")).cut(A.hole_cuts("-x")), SIM / "target.stl")
    fl = []
    for i, (name, shape, frame, color) in enumerate(fixtures_r()):
        fn = "fix_R_%d.stl" % i
        export(shape, SIM / fn)
        fl.append(dict(name=name, stl=fn, frame=frame, color=color))
    wim = [-950.0, -254.0, DM_VF4["table"]["top_z_machine"] + HRT_CENTER]
    tools = {t: {kk: vv for kk, vv in v.items() if kk not in ("S", "F")} for t, v in TOOLS_R.items()}
    setup = dict(name="R", title="Setup R: decision 4's four holes, then the two seams, on the VF-4's rotary",
                 gcode="../programs/R.nc", part_to_wcs=M_R, wcs_in_machine=[round(v, 3) for v in wim],
                 rotary={"axis": "X"}, fixtures=fl, tools=tools, machine=DM_VF4)
    job = dict(piece="MK-10a beam tube: the knob holes and the seams (Jan 1)", out="out", units="mm", blank_stl="blank.stl",
               target_stl="target.stl", voxel_mm=0.5, machine=DM_VF4, setups=[setup])
    (SIM / "job.json").write_text(json.dumps(job, indent=1) + "\n")
    lathe = {k: dict(o=j["o"], title=j["title"], moves=[list(m) for m in j["moves"]], length_before=j["length_before"])
             for k, j in lj.items()}
    (SIM / "lathe_job.json").write_text(json.dumps(dict(
        tools=LATHE_TOOLS, soft_jaws=SJ_L, od=A.OD, id=A.ID, blank_l=A.BLANK_L, ls=LS, l_fin=L_FIN,
        cb=[A.C10.mid(A.CB_D, A.CB_TOL), A.C10.mid(A.CB_H, A.CB_HTOL)], ops=lathe), indent=1) + "\n")
    nc = nut_clearance()
    (SIM / "nut_clearance.json").write_text(json.dumps(nc, indent=1) + "\n")
    return nc


if __name__ == "__main__":
    nc = write_all()
    for p in sorted(PROG.glob("*.nc")):
        print("%s: %d lines" % (p.name, p.read_text().count("\n")))
    print("saw center X %.2f to %.2f, Y +-%.2f; nut clearances %s" % (Z0C, Z1C, YC, json.dumps(nc)))
