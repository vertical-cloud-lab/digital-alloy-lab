#!/usr/bin/env python3
"""MK-10a, the beam tube's center section: its STEP, its drawing and its checks, from one set of numbers.

    /tmp/venv/bin/python mk10a.py     # writes MK-10a.step, MK-10a.pdf, MK-10a.png and checks.json beside this file

Redrawn Dec 31 (Sterling, PR 294; cut-order row 4, open-items item 3, audit 2 P-02, P-03, P-19, O-9):
- drawn for the tube the Jan 4 list buys, L043: 6061 round tube 4 x 0.250 in. (OD 101.6, ID 88.9), used as bought.
  The Dec 9 drawing was for 3-3/4 x 0.125 in. (OD 95.25, ID 88.9). The bore is the same, so MK-10c's spigot fits
  either, and turning the outside down to 95.25 would only save about 280 g (550 g to 270 g). It would cost a
  thin-wall turning job (P-02), holes through a 3.2 mm wall (a light leak), and halves that flex when slit. So the
  outside is left as bought;
- the length is a blank (row B4, the lid's height): the top end's last facing cut waits for B4 and a focus test (O-9);
- the seams are cut with tabs at both ends, so the tube stays one piece through the second seam and the last facing
  cut; the four tabs are sawn through by hand afterwards (P-03);
- decision 4 (Dec 31: option 2, the slow-release knob, shop/mk-10e): two blind M4 holes in each half's outside
  carry its knob's bracket (MK-10e), which carries the knob and the key slide. 20 apart on the +x half, 16 on
  the -x half, so a bracket fits only its own half. Blind, so no light gets out through them;
- a 0.5 mm strip over each seam, outside, bonded to the +x half: asm_check.py (MK-10c) found that with it no straight
  line of light gets out, and that the +y one must stand 3 mm past the top end. The strips are FLAT, not formed to the
  tube: one formed to R51 would ride over the -x half's crown (0.36 mm) and lock the halves together (slide check).
Frames: part z 0 = the foot (on the window flange's face), the axis on z; x and y as the machine's (y to the back).
The seams lie in the plane x = 0, at +y and -y; the halves are +x and -x and slide off along x.
"""
# ---------------------------------------------------------------------------------------------------------------
# THE BLANK. Edit this line only, then run:  python3 mk10a.py
BLANK_B4 = None  # row B4: the lid's inner face above the box floor, all four clamps tight, mm. e.g. 225.9
# ---------------------------------------------------------------------------------------------------------------
import datetime
import json
import math
import pathlib
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mk-10c"))

import cadquery as cq  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import PathPatch, Rectangle  # noqa: E402

import mk10c as C10  # noqa: E402  (the drawing helpers: Sheet, project, cut_faces, write_step)

V = cq.Vector
IN = 25.4
OD, ID = 4.0 * IN, 3.5 * IN                    # L043 as bought: 101.6 x 88.9 (wall 6.35)
B4_EXP, L0 = 225.7, 108.7                      # the length at the expected lid height (asm_check.py: 108.72, with a
#                                                1.0 mm gap under MK-10c's floor; the Wiegmann's lid as drawn)
L_TOL = 0.2
FACE_LAST = 2.0                                # the top end is left this long until row B4
CB_D, CB_TOL, CB_H, CB_HTOL = 92.0, (0.1, 0.0), 3.5, (0.2, 0.0)   # over the window flange's Ø91 x 3 spigot
KERF = 0.8                                     # a 2-1/2 in. x 1/32 in. (0.79) slitting saw
SAW_D, SAW_PAST = 63.5, 0.85                  # the saw; its rim this far past an 88.9 bore: through any bore up to 90.2
TAB_FOOT, TAB_TOP = 4.0, 6.0                   # the seams' tabs, outside, at the length as slit (the top one is 4.0
#                                                after the last facing cut takes FACE_LAST)
STRIP_T, STRIP_W, STRIP_UP = 0.5, 12.0, 3.0    # the baffle strips (asm_check.py STRIP, STRIP_UP)
STRIP_GAP, STRIP_Z0 = 0.1, 0.2                # flat: its underside on a sheet of paper over the crown; its foot above the tube's
BLANK_L = 112.9                                # L043 sawn: two of these from its 10 in. (the second proves the slitting)
DENSITY = 2.70e-3
# decision 4 (Dec 31, shop/mk-10e): each half's two M4 holes for its knob bracket, radial, in the outside:
# (angle from +x toward +y, (z from the foot, ...)); 20 apart on +x, 16 on -x (a bracket fits only its own half;
# both brackets then come out of 2 in. stock, 43 and 39 tall)
HOLES = {"+x": (60.0, (35.0, 55.0)), "-x": (120.0, (35.0, 51.0))}
HOLE_DRILL, HOLE_DEPTH, HOLE_TAP, HOLE_POS = 3.3, 4.0, 2.5, 0.1   # M4 x 0.7: Ø3.3 x 4.0 (full Ø), 2.5 of full
#   thread (a bottoming tap to 3.9), position ±0.1. The drill's 118 deg point goes 0.99 deeper, to R45.81 (depths
#   are from the A axis, so the OD doesn't move them): 1.36 of wall left under it at an 88.9 bore, 0.71 at 90.2,
#   the largest bore note 1 accepts. MK-10e's M4 x 16 reaches 2.3 in (its pad is 13.7 thick): short of the last
#   full thread
HOLE_SPOT = 4.2                                # spotted 90 deg to Ø4.2: a 0.45 x 45 deg edge break (note 6)
SC = 0.5                                       # 1:2
PAGE = C10.PAGE
RED, YEL = C10.RED, C10.YEL


B4_RANGE = (B4_EXP - FACE_LAST, B4_EXP + TAB_TOP - FACE_LAST)   # 223.7 to 229.7: the top end left FACE_LAST long
#   can't grow; and the last facing cut takes FACE_LAST + (B4 - B4_EXP) off the top end, so past TAB_TOP - FACE_LAST
#   over B4_EXP it would take the top tabs' outside part (TAB_TOP as slit)


def length(b4):
    if b4 is not None and not B4_RANGE[0] <= b4 <= B4_RANGE[1]:
        sys.exit("BLANK_B4 = %s is outside %.1f to %.1f mm. Check the reading (row B4: the lid's inner face above the "
                 "floor, all four clamps tight). Under %.1f the tube, left %.1f long after L1B, is already too short; over "
                 "%.1f the last facing cut would take the top tabs' outside part: stop and ask." % (
                     (b4,) + B4_RANGE + (B4_RANGE[0], L0 + FACE_LAST, B4_RANGE[1])))
    return L0 - ((b4 if b4 is not None else B4_EXP) - B4_EXP)


def tube(L):
    t = cq.Solid.makeCylinder(OD / 2, L, V(0, 0, 0)).cut(cq.Solid.makeCylinder(ID / 2, L + 2, V(0, 0, -1)))
    cb = C10.mid(CB_D, CB_TOL) / 2
    return t.cut(cq.Solid.makeCylinder(cb, C10.mid(CB_H, CB_HTOL) + 1.0, V(0, 0, -1.0)))


def saw_centers(L_slit):
    """the saw's center along z (as slit) so the kerf stops TAB_FOOT and TAB_TOP short of the ends, outside"""
    R = SAW_D / 2
    yc = ID / 2 - SAW_PAST + R                                  # the saw's center, radially (75.9)
    h_out = math.sqrt(R ** 2 - (yc - OD / 2) ** 2)              # the kerf's reach past the center, outside
    h_in = math.sqrt(R ** 2 - (yc - ID / 2) ** 2)               # and at the bore
    return yc, TAB_FOOT + h_out, L_slit - TAB_TOP - h_out, h_out, h_in


def kerf_solid(side, z0, z1, full=False, L=None):
    """the slot one seam's saw leaves (side +1: +y): the saw's disc swept from z0 to z1, KERF wide about x = 0.
    full=True: the kerf through the whole length (the finished halves, tabs sawn through)"""
    if full:
        return cq.Solid.makeBox(KERF, OD, L + 2, V(-KERF / 2, 0 if side > 0 else -OD, -1))
    R = SAW_D / 2
    yc = ID / 2 - SAW_PAST + R
    s = cq.Solid.makeBox(KERF, 2 * R, z1 - z0, V(-KERF / 2, yc - R, z0))
    for z in (z0, z1):
        s = s.fuse(cq.Solid.makeCylinder(R, KERF, V(-KERF / 2, yc, z), V(1, 0, 0)))
    if side < 0:
        s = s.mirror("XZ")
    return s


def halves(L):
    """the two finished half-shells (the tabs sawn through), +x and -x"""
    t = tube(L)
    for sd in (1, -1):
        t = t.cut(kerf_solid(sd, 0, 0, full=True, L=L))
    plus = t.intersect(cq.Solid.makeBox(OD, OD + 2, L + 4, V(0, -OD / 2 - 1, -2)))
    minus = t.intersect(cq.Solid.makeBox(OD, OD + 2, L + 4, V(-OD, -OD / 2 - 1, -2)))
    return plus.cut(hole_cuts("+x")), minus.cut(hole_cuts("-x"))


def hole_cuts(lab):
    """decision 4's two blind M4 holes in one half (the spot's 90 deg edge break, the tap drill and its 118 deg
    point; threads not modeled)"""
    ang, zs = HOLES[lab]
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pt = (HOLE_DRILL / 2) / math.tan(math.radians(59.0))
    out = None
    for z in zs:
        r0 = OD / 2 - HOLE_DEPTH
        d = cq.Solid.makeCylinder(HOLE_DRILL / 2, HOLE_DEPTH + 2.0, V(r0 * c, r0 * s, z), V(c, s, 0)).fuse(
            cq.Solid.makeCone(0.0, HOLE_DRILL / 2, pt, V((r0 - pt) * c, (r0 - pt) * s, z), V(c, s, 0)))
        rs = OD / 2 - HOLE_SPOT / 2                  # the spot's cone: its apex HOLE_SPOT / 2 under the crown
        d = d.fuse(cq.Solid.makeCone(0.0, HOLE_SPOT / 2 + 1.0, HOLE_SPOT / 2 + 1.0, V(rs * c, rs * s, z), V(c, s, 0)))
        out = d if out is None else out.fuse(d)
    return out


def as_slit(L_slit):
    yc, z0, z1, _, _ = saw_centers(L_slit)
    t = tube(L_slit)
    for sd in (1, -1):
        t = t.cut(kerf_solid(sd, z0, z1))
    return t


def strips(L, formed=False):
    """the two baffle strips on the +x half's outside, one over each seam; the +y one stands STRIP_UP past the top.
    Flat bars (formed=False, as drawn); formed=True: bent to the tube's R50.8, for the slide check's comparison"""
    out = []
    for sd in (1, -1):
        h = L + (STRIP_UP if sd > 0 else 0.0) - STRIP_Z0
        if formed:
            ring = cq.Solid.makeCylinder(OD / 2 + STRIP_T, h, V(0, 0, STRIP_Z0)).cut(
                cq.Solid.makeCylinder(OD / 2, h + 2, V(0, 0, STRIP_Z0 - 1)))
            w = cq.Solid.makeBox(STRIP_W, 30.0, h + 2, V(-STRIP_W / 2, (OD / 2 - 15.0) if sd > 0 else (-OD / 2 - 15.0),
                                                       STRIP_Z0 - 1))
            out.append(ring.intersect(w))
        else:
            y0 = sd * (OD / 2 + STRIP_GAP) - (STRIP_T if sd < 0 else 0.0)
            out.append(cq.Solid.makeBox(STRIP_W, STRIP_T, h, V(-STRIP_W / 2, y0, STRIP_Z0)))
    return out


def slide_apart(L, formed, travel=55.0, step=0.5):
    """the +x half with its strips slid straight off along +x, the -x half still in place (or the other way round:
    the same relative motion): the first contact, and the least clearance before it"""
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    plus, minus = halves(L)
    mv = cq.Compound.makeCompound([plus] + strips(L, formed))
    least, first = None, None
    for d in np.arange(0.0, travel + 1e-9, step):
        m = mv.translate(V(float(d), 0, 0))
        if m.intersect(minus).Volume() > 1e-4:
            first = dict(at_mm=round(float(d), 2), overlap_mm3=round(m.intersect(minus).Volume(), 3))
            break
        dist = BRepExtrema_DistShapeShape(m.wrapped, minus.wrapped)
        g = dist.Value() if dist.IsDone() else None
        if d > 0 and g is not None and (least is None or g < least["mm"]):
            least = dict(mm=round(g, 3), at_mm=round(float(d), 2))
    return dict(strips="formed to R%.1f" % (OD / 2) if formed else "flat, %.2f above the crown" % STRIP_GAP,
                first_contact=first, least_clearance=least, travel_mm=travel)


def draw(L, path, today, asm, slide):
    S = C10.Sheet()
    ax = S.ax
    plt.rcParams["hatch.linewidth"] = 0.25
    ax.add_patch(Rectangle((6, 6), PAGE[0] - 12, PAGE[1] - 12, fill=False, lw=0.7))
    S.line(6, 25, PAGE[0] - 6, 25, lw=0.7)
    open_b = BLANK_B4 is None
    plus, minus = halves(L)
    st = strips(L)
    r = OD / 2 * SC
    ph = dict(color="0.45", lw=0.35, ls=(0, (5, 1.5, 1, 1.5, 1, 1.5)))

    # ---- PLAN: looking down on the top end; x right, y up ----
    ox, oy = 50.0, 160.0
    vis, hid = C10.project(cq.Compound.makeCompound([plus, minus] + st), (0, 0, 1), (1, 0, 0))
    S.lines(vis, ox, oy, sc=SC, color="k", lw=0.55)
    S.cline(ox - r - 6, oy, ox + r + 6, oy)
    S.cline(ox, oy - r - 7, ox, oy + r + 7)
    S.text(12, oy + r + 16.0, "PLAN, looking down on the top end (1:2)", ha="left", fontsize=6.5, fontweight="bold")
    S.hdim(ox - r, ox + r, oy + r + 9.0, "Ø%.1f as bought" % OD, oy)
    a = math.radians(300)
    S.leader((ox + ID / 2 * SC * math.cos(a), oy + ID / 2 * SC * math.sin(a)), (ox - 9.0, oy - 10.0),
             "Ø%.1f as bought" % ID, ha="left")
    S.text(ox + r * 0.5, oy + 3, "+x half", fontsize=5.6)
    S.text(ox - r * 0.5, oy + 3, "-x half", fontsize=5.6)
    for sg in (1, -1):
        S.arrow((ox + sg * (r + 2), oy - 6), (ox + sg * (r + 10), oy - 6), both=False)
        S.text(ox + sg * (r + 6), oy - 9.0, "slides off", fontsize=5.0, bbox=None)
    S.leader((ox + 0.2, oy + r + 0.5), (ox + 9, oy + r + 4.0), "seam and strip: detail E")
    for lab, (ang, zs) in HOLES.items():                                 # decision 4's holes (note 7)
        c_, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        ri_, ro_ = (OD / 2 - HOLE_DEPTH) * SC, OD / 2 * SC
        S.line(ox + ri_ * c_, oy + ri_ * s_, ox + ro_ * c_, oy + ro_ * s_, lw=1.6, color=RED)
        S.cline(ox + (ro_ - 14) * c_, oy + (ro_ - 14) * s_, ox + (ro_ + 3) * c_, oy + (ro_ + 3) * s_)
        sg_ = 1 if lab == "+x" else -1
        S.leader((ox + ro_ * c_, oy + ro_ * s_), (ox + sg_ * (r + 4.0), oy + r - 1.0),
                 "2 x M4\nnote 7", ha="left" if sg_ > 0 else "right")
    S.text(ox, oy - r - 4.0, "seam and strip (-y)", fontsize=5.0, bbox=None)
    for xs in (ox - r - 4.0, ox + r + 4.0):                              # cutting plane B-B on y = 0
        S.line(xs - 1.5, oy, xs + 1.5, oy, lw=0.9)
        S.arrow((xs, oy), (xs, oy + 4.5), both=False)
        S.text(xs, oy - 2.6, "B", fontsize=6.5, fontweight="bold")
    tx, ty = 16.0, 126.0
    S.arrow((tx, ty), (tx + 6, ty), both=False)
    S.arrow((tx, ty), (tx, ty + 6), both=False)
    S.text(tx + 8, ty, "x", fontsize=6.0, bbox=None)
    S.text(tx, ty + 8, "y", fontsize=6.0, bbox=None)

    # ---- SECTION B-B: the plane y = 0, looking along +y; x right, z up ----
    sx0, sz0 = 50.0, 36.0
    sec = cq.Compound.makeCompound([h.cut(cq.Solid.makeBox(400, 200, 400, V(-200, -200, -100))) for h in (plus, minus)])
    for pth in C10.cut_faces(sec, 1, 0.0, (1, 0, 0), (0, 0, 1)):
        pth = pth.transformed(matplotlib.transforms.Affine2D().scale(SC).translate(sx0, sz0))
        ax.add_patch(PathPatch(pth, fill=False, hatch="//////", ec="0.45", lw=0))
    vis, _ = C10.project(sec, (0, -1, 0), (1, 0, 0))
    S.lines(vis, sx0, sz0, sc=SC, color="k", lw=0.55)
    S.cline(sx0, sz0 - 4, sx0, sz0 + L * SC + 4)
    S.text(12, sz0 + L * SC + 9.0, "SECTION B-B (y = 0, looking along +y)", ha="left", fontsize=6.5, fontweight="bold")
    S.vdim(sz0, sz0 + L * SC, sx0 + r + 5.0, "BLANK B: length" if open_b else "%.1f ±%.1f" % (L, L_TOL), sx0 + r,
           blank=open_b, dx=2.3)
    S.hdim(sx0 - r, sx0 + r, sz0 - 7.0, "Ø%.1f" % OD, sz0)
    S.leader((sx0 + r - 2.2, sz0 + 0.9), (sx0 + 8.0, sz0 + 12.0), "counterbore: detail F", ha="left")
    S.leader((sx0 - r + 1.5, sz0 + L * SC), (sx0 - r - 2.0, sz0 + L * SC + 4.5), "top end", ha="right")
    S.text(sx0 - r - 2.0, sz0 + L * SC + 1.5, "(faced last)", fontsize=5.0, ha="right", bbox=None)
    S.text(sx0 - r - 2.0, sz0, "foot", fontsize=5.2, ha="right", bbox=None)

    # ---- DETAIL E (3:1): the +y seam and its strip, from the top end ----
    E = 3.0
    ex0, ey0, yb = 124.0, 158.0, 47.0          # paper point for (x 0, y yb)
    def P(x, y):
        return ex0 + E * x, ey0 + E * (y - yb)
    t = np.linspace(0, 1, 60)
    for sg in (1, -1):                          # the wall near the seam, each half: r 44.45 to 50.8, |x| 0.4 to 8
        xo = sg * (KERF / 2 + (8.0 - KERF / 2) * t)
        yo = np.sqrt((OD / 2) ** 2 - xo ** 2)
        xi = sg * (KERF / 2 + (7.0 - KERF / 2) * t)
        yi = np.sqrt((ID / 2) ** 2 - xi ** 2)
        clip = (yi >= yb) & (yo >= yb)
        pts = [P(x, y) for x, y in zip(xo, yo)] + [P(x, y) for x, y in zip(xi[::-1], yi[::-1]) if y >= yb]
        pts = [q for q in pts if q[1] >= ey0 - 0.01]
        xs, ys = zip(*pts)
        ax.plot([P(x, y)[0] for x, y in zip(xo, yo)], [P(x, y)[1] for x, y in zip(xo, yo)], color="k", lw=0.55)
        ax.plot([P(x, y)[0] for x, y in zip(xi, yi)], [P(x, y)[1] for x, y in zip(xi, yi)], color="k", lw=0.55)
        x_e = sg * KERF / 2
        ax.plot([P(x_e, math.sqrt((ID / 2) ** 2 - x_e ** 2))[0]] * 2,
                [P(x_e, math.sqrt((ID / 2) ** 2 - x_e ** 2))[1], P(x_e, math.sqrt((OD / 2) ** 2 - x_e ** 2))[1]],
                color="k", lw=0.55)
    y_s = OD / 2 + STRIP_GAP
    (a0, b0), (a1, b1) = P(-STRIP_W / 2, y_s), P(STRIP_W / 2, y_s + STRIP_T)
    ax.add_patch(Rectangle((a0, b0), a1 - a0, b1 - b0, fc="0.82", ec="k", lw=0.55))
    xe = np.linspace(1.2, 5.6, 30)                                    # the epoxy bead, +x side only
    ye = np.sqrt((OD / 2) ** 2 - xe ** 2)
    ax.fill([P(x, y)[0] for x, y in zip(xe, ye)] + [P(5.6, y_s)[0], P(1.2, y_s)[0]],
            [P(x, y)[1] for x, y in zip(xe, ye)] + [P(5.6, y_s)[1], P(1.2, y_s)[1]], fc="#d9c27a", ec="none")
    S.text(93.0, 181.0, "DETAIL E (3:1): the +y seam, from the top end", ha="left", fontsize=6.5, fontweight="bold")
    S.text(93.0, 177.0, "(-y the same; the strip sits on paper over the -x half)", ha="left", fontsize=5.2, bbox=None)
    S.leader(P(-4.5, y_s + STRIP_T), (P(-4.5, 0)[0] - 4.0, ey0 + 15.0),
             "flat strip %.1f x %.0f, not formed" % (STRIP_T, STRIP_W), ha="right")
    S.leader(P(3.5, OD / 2 - 0.05), (P(6.5, 0)[0] + 1.0, ey0 + 12.5), "epoxy,\n+x side only", ha="left")
    S.leader(P(-3.0, OD / 2 - 0.05), (P(-3.0, 0)[0] - 2.0, ey0 + 7.5),
             "-x side: paper under it\nwhile the epoxy cures", ha="right")
    S.leader(P(0.0, (ID + OD) / 4), (P(4.0, 0)[0] + 9.0, ey0 + 3.0), "kerf %.1f" % KERF, ha="left")
    S.text(P(-6.5, 0)[0], ey0 - 3.0, "-x half", fontsize=5.4, bbox=None)
    S.text(P(6.5, 0)[0], ey0 - 3.0, "+x half", fontsize=5.4, bbox=None)

    # ---- DETAIL F (3:1): the foot's counterbore, on section B-B at +x ----
    fx0, fz0, F = 106.0, 110.0, 3.0
    def Q(rr, z):
        return fx0 + F * (rr - 43.0), fz0 + F * z
    cbr, cbh = C10.mid(CB_D, CB_TOL) / 2, C10.mid(CB_H, CB_HTOL)
    prof = [(ID / 2, 8.0), (ID / 2, cbh), (cbr, cbh), (cbr, 0.0), (OD / 2, 0.0), (OD / 2, 8.0)]
    xs, ys = zip(*[Q(*p) for p in prof])
    ax.plot(xs, ys, color="k", lw=0.6)
    ax.fill(list(xs), list(ys), fill=False, hatch="//////", ec="0.45", lw=0)
    for rr in (ID / 2, OD / 2):
        ax.plot([Q(rr, 8.0)[0]], [Q(rr, 8.0)[1]], color="k")
    fl = [(43.0, -0.02), (45.5, -0.02), (45.5, 3.0), (43.0, 3.0)]           # the window flange's spigot, phantom
    ax.plot(*zip(*[Q(*p) for p in fl]), **ph)
    S.text(93.0, fz0 + 33.0, "DETAIL F (3:1): the foot, section B-B at +x", ha="left", fontsize=6.5,
           fontweight="bold")
    S.leader(Q(cbr, cbh * 0.5), (Q(OD / 2, 0)[0] + 4.0, fz0 + 6.0),
             "counterbore\nØ%.1f +%.1f/0 on the\nbore within 0.1" % (CB_D, CB_TOL[0]), ha="left")
    S.vdim(fz0, fz0 + cbh * F, Q(ID / 2, 0)[0] - 2.5, "%.1f +%.1f/0" % (CB_H, CB_HTOL[0]), Q(ID / 2, 0)[0], dx=-2.2)
    S.leader(Q(44.0, 1.5), (Q(43.0, 0)[0] - 7.0, fz0 + 14.0), "window flange's\nØ91 x 3 spigot\n(phantom)", ha="right")
    S.text(Q(OD / 2, 0)[0] + 2.0, fz0 + 24.0, "bore and OD as bought", fontsize=5.2, ha="left", bbox=None)

    # ---- VIEW C: the +y seam as slit, from +y; the tabs hold the halves until the last cut ----
    Ls = L + FACE_LAST
    yc, z0, z1, h_out, h_in = saw_centers(Ls)
    vx0, vz0 = 124.0, 34.0
    vis, hid = C10.project(as_slit(Ls), (0, 1, 0), (-1, 0, 0))
    S.lines(hid, vx0, vz0, sc=SC, color="0.55", lw=0.3, ls=(0, (3, 1.6)))
    S.lines(vis, vx0, vz0, sc=SC, color="k", lw=0.55)
    S.text(93.0, vz0 + Ls * SC + 8.0, "VIEW C: the +y seam as slit, from +y (-y the same)", ha="left",
           fontsize=6.5, fontweight="bold")
    S.vdim(vz0, vz0 + TAB_FOOT * SC, vx0 - 6.0, "%.0f" % TAB_FOOT, vx0, dx=-2.0)
    S.vdim(vz0 + (Ls - TAB_TOP) * SC, vz0 + Ls * SC, vx0 - 6.0, "%.0f" % TAB_TOP, vx0, dx=-2.0)
    S.vdim(vz0, vz0 + Ls * SC, vx0 + r + 4.5, "%.1f as slit" % Ls, vx0 + r, dx=2.2)
    S.leader((vx0 + 0.6, vz0 + 0.5 * Ls * SC), (vx0 + 6.0, vz0 + 0.5 * Ls * SC + 6.0), "kerf %.1f" % KERF)
    S.text(vx0 + 3.0, vz0 + 0.5 * Ls * SC - 4.0, "at the bore the tabs\nare %.1f and %.1f long\n(the saw's arc)" % (
        z0 - h_in, Ls - z1 - h_in), fontsize=5.0, ha="left", bbox=None, linespacing=1.3)
    S.leader((vx0 + 0.4, vz0 + Ls * SC - 1.6), (vx0 + 6.0, vz0 + Ls * SC - 5.0), "tab", ha="left")
    S.leader((vx0 + 0.4, vz0 + 1.6), (vx0 + 6.0, vz0 + 6.0), "tab", ha="left")
    S.text(vx0, vz0 - 4.0, "foot", fontsize=5.2, bbox=None)

    # ---- notes ----
    b4_txt = ("BLANK B = %.1f - (B4 - %.1f) = %.1f" % (L0, B4_EXP, L)) if not open_b else \
        "BLANK B = %.1f - (B4 - %.1f)" % (L0, B4_EXP)
    notes = [
        "1. Stock L043: 6061-T6 round tube 4.000 OD x 0.250 in. wall, used as bought: the OD and the bore",
        "    are not machined. Measure the bore at both ends on arrival: 88.9 expected. 87.8 to 90.2 works",
        "    (the saw goes through, the collar's Ø87.0 spigot goes in); outside that, stop and ask.",
        "2. Length %s, ±%.1f, B4 from row B4. Both ends square" % (b4_txt, L_TOL),
        "    to the bore within 0.1. Leave the top end %.1f long (%.1f) until row B4 and a focus test;" % (
            FACE_LAST, L0 + FACE_LAST),
        "    then face it on the lathe with the tabs still holding (setup L2).",
        "3. Foot: counterbore Ø%.1f +%.1f/0 x %.1f +%.1f/0 on the bore within 0.1 (detail F), turned" % (
            CB_D, CB_TOL[0], CB_H, CB_HTOL[0]),
        "    before the tube is slit (setup L1).",
        "4. Seams: two, in the plane x = 0 at +y and -y, %.1f wide through the wall: a Ø%.1f x 0.79" % (KERF, SAW_D),
        "    slitting saw, its rim %.2f past an 88.9 bore (setup R). Each stops %.0f short of the foot and" % (
            SAW_PAST, TAB_FOOT),
        "    %.0f short of the top end outside (view C), so the tube stays one piece for the second seam" % TAB_TOP,
        "    and the last facing cut. Then saw the 4 tabs through by hand down the kerf, file the seam",
        "    faces flat, deburr. Scribe +x and -x on each half's foot. The halves slide apart along x.",
        "5. Strips (detail E): 2 x flat bare aluminum %.1f x %.0f, NOT formed to the tube, epoxied to the" % (
            STRIP_T, STRIP_W),
        "    +x half only, one centered on each seam, from %.1f above the foot to the top end; the +y one" % STRIP_Z0,
        "    stands %.1f past the top end. Formed to R51, a strip rides %.2f over the -x half's crown" % (
            STRIP_UP, slide["formed"]["first_contact_overlap_depth_mm"]),
        "    and locks the halves together. No tape or foam (issue 451).",
        "6. ISO 2768-m. Break edges 0.2 to 0.5. Bare 6061 inside and out (issue 451).",
        "7. Decision 4 (Dec 31): 2 x M4 x 0.7 per half, radial, BLIND: spot 90 deg to Ø%.1f, Ø%.1f x %.1f deep" % (
            HOLE_SPOT, HOLE_DRILL, HOLE_DEPTH),
        "    (full Ø), %.1f of full thread, ±%.1f; never through (light): the point 1.36 off the bore, 0.71 at Ø90.2." % (
            HOLE_TAP, HOLE_POS),
        "    +x half at %.0f deg from +x toward +y, %.0f and %.0f from the foot; -x half at %.0f deg, %.0f and %.0f" % (
            HOLES["+x"][0], HOLES["+x"][1][0], HOLES["+x"][1][1], HOLES["-x"][0], HOLES["-x"][1][0], HOLES["-x"][1][1]),
        "    (20 vs 16 apart: a bracket fits only its half). Setup R, before the seams. For MK-10e's bracket.",
    ]
    if asm:
        f, li = asm["fits"], asm["light"]
        nl = sum(v["lines"] for v in li.values() if isinstance(v, dict) and "lines" in v)
        nu = sum(v["unblocked"] for v in li.values() if isinstance(v, dict) and "unblocked" in v)
        notes += [
            "8. Checked in the machine's model (MK-10c's asm_check.py, with these strips): the collar's",
            "    spigot %.2f a side in the bore; each half slides off (+x %.0f free, -x %.0f, %.1f needed)," % (
                f["tube"]["spigot_radial_gap_mm"], asm["slide_off"]["+x"]["free_mm"],
                asm["slide_off"]["-x"]["free_mm"], asm["slide_off"]["+x"]["needed_to_clear_spigots_mm"]),
            "    then tips out; the halves pass each other with %.2f to spare; the lid swings to %.1f deg;" % (
                slide["flat"]["least_clearance"]["mm"], asm["lid"]["with_the_lens_lowered"]["last_free_deg"]),
            "    %s of %.2f M straight lines of light get out." % ("none" if nu == 0 else str(nu), nl / 1e6)]
    S.text(160.0, 203.0, "\n".join(notes), ha="left", va="top", fontsize=5.15, linespacing=1.34, bbox=None)
    S.text(160.0, 135.0, "ORDER OF WORK (setup sheets: README; programs: programs/)", ha="left", fontsize=6.0,
           fontweight="bold", bbox=None)
    S.text(160.0, 131.5, "\n".join([
        "S0   Saw L043 into two %.1f blanks. The second is the proof piece (P-19): L1 and R first." % BLANK_L,
        "L1A ST-25Y, soft jaws on the OD: face the foot, the counterbore, chamfers (O21043).",
        "L1B Flip, the foot on the jaws' step: face the top end to %.1f, chamfers (O21044)." % (L0 + FACE_LAST),
        "R    VF-4, the rotary, soft jaws on the foot end, a jaw up at A0: the 4 knob holes at A-60 and",
        "      A-120 (note 7), then at A0, brake on, the +y seam from one side, the -y seam from the",
        "      other (O31042). The tabs hold the halves.",
        "B4  Row B4 and a focus test; BLANK B into mk10a.py, run it, and cam10a.py.",
        "L2  ST-25Y, the L1B jaws, jaws between the seams, light grip: face to BLANK B (O21045).",
        "H    Bench: saw the 4 tabs through, file, deburr, scribe +x/-x; the strips (note 5)."]),
           ha="left", va="top", fontsize=5.15, linespacing=1.36, bbox=None)
    if open_b:
        S.text(160.0, 55.0, "BLANK B open: the length waits for row B4 (the lid's inner face\n"
                            "above the box floor, clamps tight; %.1f expected) and a focus test.\n"
                            "Put B4 in mk10a.py (BLANK_B4) and run it. Until then the STEP and\n"
                            "this drawing show %.1f, and the top end is left %.1f long." % (B4_EXP, L0, L0 + FACE_LAST),
               ha="left", va="center", blank=True, fontsize=5.4, linespacing=1.35)
    S.text(160.0, 35.5, "DECISION 4 (Sterling, Dec 31): option 2, the slow-release knob.\n"
                        "Each half carries a bracket (MK-10e) on the 2 holes of note 7; its knob\n"
                        "screws 16 mm (20 turns) into a nut on the lid and its slide holds the\n"
                        "half's D4DS-K1 key. No toggle-clamp holes (L105 dropped). shop/mk-10e.",
           ha="left", va="center", fontsize=5.4, linespacing=1.35,
           bbox=dict(boxstyle="square,pad=0.4", fc="white", ec="k", lw=0.5))

    # ---- title strip ----
    mass = sum(h.Volume() for h in (plus, minus)) * DENSITY
    cells = [
        (8, "MK-10a", dict(fontsize=13, fontweight="bold")),
        (36, "Material: 6061-T6 round tube 4 x 0.250 in. (L043)\nStock: sawn %.1f (two from the 10 in.)\n"
             "Mass %.0f g (both halves). Beam tube, center section" % (BLANK_L, mass), {}),
        (103, "Saw; lathe L1A, L1B (faces, counterbore);\nVF-4 R (knob holes, seams); lathe L2 (last face);\n"
              "by hand (tabs, strips)\nScale 1:2, mm, third angle. ISO 2768-m", dict(fontsize=5.6)),
        (160, "State: Blank B %s; decision 4 holes drawn\nSTEP: MK-10a.step, the halves at %.1f; this drawing governs\n"
              "Drawn %s by script; Michael Keyes (117 EB) looks it over before cutting"
              % ("OPEN" if open_b else "filled in", L, today), {}),
    ]
    for x, s_, kw in cells:
        kw.setdefault("fontsize", 6.2)
        S.text(x, 15.5, s_, ha="left", va="center", linespacing=1.35, bbox=None,
               **dict(kw, color=RED if s_.startswith("State") else "k"))
    for x in (33, 100, 157):
        S.line(x, 6, x, 25, lw=0.5)
    S.fig.savefig(path, metadata={"Title": "MK-10a beam tube center section", "Creator": "shop/mk-10a/mk10a.py",
                                  "CreationDate": None})
    S.fig.savefig(str(path).replace(".pdf", ".png"), dpi=110)
    plt.close(S.fig)


def main():
    today = datetime.date.today().isoformat()
    L = length(BLANK_B4)
    plus, minus = halves(L)
    st = strips(L)
    asm_p = HERE.parent / "mk-10c" / "asm.json"
    asm = json.loads(asm_p.read_text()) if asm_p.exists() else None
    comp = cq.Compound.makeCompound([plus, minus] + st)
    C10.write_step(comp, HERE / "MK-10a.step", "MK-10a beam tube center section, 4 x 0.250 in., %.1f long (%s), two "
                   "half-shells with decision 4's holes, and two baffle strips" % (L, "Blank B OPEN" if BLANK_B4 is None else "B4 %.1f" % BLANK_B4))
    slide = dict(flat=slide_apart(L, False), formed=slide_apart(L, True, travel=10.0, step=0.25))
    fc = slide["formed"]["first_contact"]
    if fc:                                     # how far a formed strip stands into the -x half at full overlap
        slide["formed"]["first_contact_overlap_depth_mm"] = round(
            OD / 2 - math.sqrt((OD / 2) ** 2 - (STRIP_W / 2 - KERF / 2) ** 2), 2)
    draw(L, HERE / "MK-10a.pdf", today, asm, slide)
    back = cq.importers.importStep(str(HERE / "MK-10a.step")).val()
    bb = back.BoundingBox()
    yc, z0, z1, h_out, h_in = saw_centers(L + FACE_LAST)
    pdf = (HERE / "MK-10a.pdf").read_bytes()
    checks = dict(
        made_by="shop/mk-10a/mk10a.py", date=today,
        redraw="Dec 31 (Sterling, PR 294): drawn for L043 as bought (P-02); the seams tabbed so the halves are held "
               "through the second seam (P-03); the length a blank for row B4 (O-9); decision 4's holes drawn (Dec 31, "
               "option 2: two blind M4 per half for the knob's bracket, shop/mk-10e)",
        decision4_holes=dict(holes=HOLES, angle="from +x toward +y", z="from the foot", thread="M4 x 0.7",
                             spot_90_deg_to=HOLE_SPOT, drill=HOLE_DRILL, drill_depth_full_dia=HOLE_DEPTH,
                             full_thread=HOLE_TAP,
                             wall_left_under_the_point=round((OD - ID) / 2 - HOLE_DEPTH -
                                                             (HOLE_DRILL / 2) / math.tan(math.radians(59.0)), 2),
                             wall_left_at_a_90_2_bore=round(OD / 2 - HOLE_DEPTH - (HOLE_DRILL / 2) /
                                                            math.tan(math.radians(59.0)) - 90.2 / 2, 2),
                             spacing={k: v[1][1] - v[1][0] for k, v in HOLES.items()}),
        blank_b4="open" if BLANK_B4 is None else BLANK_B4,
        numbers_used=dict(od=OD, id=ID, wall=(OD - ID) / 2, length=L, length_formula="%.1f - (B4 - %.1f)" % (L0, B4_EXP),
                          left_long_until_b4=FACE_LAST, counterbore=dict(d=CB_D, tol=list(CB_TOL), h=CB_H,
                                                                          htol=list(CB_HTOL)),
                          kerf=KERF, saw=dict(d=SAW_D, past_bore=SAW_PAST, center_r=round(yc, 3),
                                              z_center_from=round(z0, 2), z_center_to=round(z1, 2),
                                              kerf_reach_outside=round(h_out, 2), kerf_reach_bore=round(h_in, 2)),
                          tabs_outside=dict(foot=TAB_FOOT, top_as_slit=TAB_TOP, top_after_last_cut=TAB_TOP - FACE_LAST),
                          tabs_at_the_bore=dict(foot=round(z0 - h_in, 1), top_as_slit=round(L + FACE_LAST - z1 - h_in, 1)),
                          strips=dict(t=STRIP_T, w=STRIP_W, up_at_plus_y=STRIP_UP)),
        step=dict(file="MK-10a.step", bytes=(HERE / "MK-10a.step").stat().st_size, solids=len(back.Solids()),
                  bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                  mass_g_halves=round((plus.Volume() + minus.Volume()) * DENSITY, 1),
                  mass_g_if_turned_to_95_25=round((math.pi / 4 * (95.25 ** 2 - ID ** 2) * L) * DENSITY, 1)),
        halves_slide_apart=slide,
        drawing=dict(file="MK-10a.pdf", pages=pdf.count(b"/Type /Page") - pdf.count(b"/Type /Pages"), bytes=len(pdf)),
        stock=dict(line="L043", tube_in=[4.0, 0.25], bought_in=10.0, blank_mm=BLANK_L,
                   blanks_from_10_in=int((10 * IN) // (BLANK_L + 3.0)),
                   facing_mm=dict(foot=round((BLANK_L - (L0 + FACE_LAST)) / 2, 2),
                                  top_first=round((BLANK_L - (L0 + FACE_LAST)) / 2, 2), top_last=FACE_LAST)),
    )
    (HERE / "checks.json").write_text(json.dumps(checks, indent=1) + "\n")
    print("MK-10a.step %d bytes, %d solids, bbox %s; halves %.0f g (turned to 95.25 they'd be %.0f g)" % (
        checks["step"]["bytes"], checks["step"]["solids"], checks["step"]["bbox"], checks["step"]["mass_g_halves"],
        checks["step"]["mass_g_if_turned_to_95_25"]))
    print("MK-10a.pdf %d page(s); saw centers z %.2f to %.2f; tabs at the bore %.1f / %.1f" % (
        checks["drawing"]["pages"], z0, z1, checks["numbers_used"]["tabs_at_the_bore"]["foot"],
        checks["numbers_used"]["tabs_at_the_bore"]["top_as_slit"]))


if __name__ == "__main__":
    main()
