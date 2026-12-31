#!/usr/bin/env python3
"""MK-10c, the lens collar: its STEP, its drawing and its checks, from one set of numbers.

    python3 mk10c.py        # writes MK-10c.step, MK-10c.pdf and checks.json beside this file

Needs CadQuery and matplotlib:  python3 -m pip install cadquery matplotlib
The assembly numbers (lid swing, access, light path, the switch's place) come from asm.json, which asm_check.py
writes, and the machining numbers from cam/out/sim.json (cam10c.py writes the programs; ../sim/gsim.py cuts them).

Redrawn Dec 31 (Sterling, PR 294; cut-order row 3, open-items item 3, audit 2 F-05, M-23, O-10, P-15, P-20 to P-22):
- three nylon-tip M4 set screws at 120 deg, in place of two on one side (O-10);
- no holes for the beam tube's interlock switch: the D4NS (31 x 30 x 96) doesn't fit on this collar with its key
  where the half-shells can reach it, and where it goes waits on decision 4 (README, "The switch");
- the lens bore is a blank until the lens's knurled ring is measured (measuring sheet row F1);
- setups redrawn for the bar on the Jan 4 list (L034, 139.7 x 152.4 sawn), with the soft jaws drawn and the two
  setups' outline cuts overlapping by 1 mm (P-15, P-20, P-21, P-22).

The head is level (decision 2, Sterling Dec 30), so the collar is cut square: the spigot 20 mm off the lens axis, as
the assembly model draws it.
"""
# ---------------------------------------------------------------------------------------------------------------
# THE BLANK. Edit this line only, then run:  python3 mk10c.py
BLANK_A = None  # row F1: the LINOS lens's knurled ring, OD over the knurl, mm, the LARGEST of three readings. e.g. 119.84
# ---------------------------------------------------------------------------------------------------------------
# Until it is filled: the bore is modeled for the datasheet's 119.8 ring. Rough the bore no larger than ROUGH_BORE
# below; finish it only once the ring is measured.

import argparse
import datetime
import json
import math
import pathlib
import sys

sys.dont_write_bytecode = True

import cadquery as cq  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, PathPatch, Rectangle  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface  # noqa: E402
from OCP.BRepTools import BRepTools_WireExplorer  # noqa: E402
from OCP.GCPnts import GCPnts_QuasiUniformDeflection  # noqa: E402
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane  # noqa: E402
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt  # noqa: E402
from OCP.HLRAlgo import HLRAlgo_Projector  # noqa: E402
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape  # noqa: E402
from OCP.IFSelect import IFSelect_RetDone  # noqa: E402
from OCP.Interface import Interface_Static  # noqa: E402
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer  # noqa: E402
from OCP.TopAbs import TopAbs_EDGE, TopAbs_REVERSED  # noqa: E402
from OCP.TopExp import TopExp_Explorer  # noqa: E402
from OCP.TopoDS import TopoDS  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
V = cq.Vector

# Part frame (as fab/parts.py's MK-10c): x, y from the lens axis, x and y the machine's (y to the back); z 0 = the
# floor's underside (datum A, world z 288.09 as modeled), the open end up (+z). Datum B = the lens bore's axis (z axis).
# The beam tube's center section stands under the floor; its top end goes round the spigot, 20 mm off the lens axis.
RO = 68.0                                  # OD 136, as ft_model and round 3
OD_TOL = (0.2, -0.2)
H, FLOOR = 40.0, 6.0                       # top face z 40; the floor 6 thick under the lens bore
SP_Y = 20.0                                # the spigot's center from the lens axis, along +y (ft_model: tube (0, -10),
#                                            lens (0, -30)); position tolerance 0.10 dia. to A and B
SP_D, SP_TOL, SP_H = 87.0, (-0.10, 0.0), 3.0   # in the tube's 88.9 bore (L043, 3.500 in.): 0.95 a side
BR_D, BR_TOL = 76.0, (0.2, -0.2)           # the tube's bore through the floor and the spigot; the beam needs r 26.9.
#   76, not 80 (Dec 31): with 80 its +y edge reaches r 60.0 from B, past the lens ring's 59.9, and a near-vertical
#   line goes up the gap between ring and bore and out past the head's +y face (asm_check.py, light)
SS_Z, SS_ANG = 32.0, (30.0, 150.0, 270.0)  # three M4 set screws: height, angles from +x toward +y; 32 as drawn since
#   round 3 (6 under the top face). One faces the front (270), two the back corners (30, 150), mirror images about
#   the spigot's axis. asm_check.py: a straight 2 mm key reaches all three, 19 to 26 mm clear of the head, the gantry
#   and the turret; (90, 210, 330) left C3 behind the front knee brace (Dec 31)
SS_DRILL = 3.3                             # M4 x 0.7 tap drill; modeled at the drill size, threads not modeled
EDGE = (0.2, 0.5)                          # break every edge 0.2 to 0.5

PLACEHOLDER_A = 119.8                      # the LINOS datasheet's ring (4401-288-000-20)
BAND_A = (119.3, 120.3)                    # a reading outside this is a mistake or a different lens: stop
BORE_OVER, BORE_TOL = 1.40, (0.30, 0.0)    # the bore = ring + 1.40, +0.30/0 (0.70 a side, as drawn since round 3);
#                                            the three set screws center the collar, the bore only clears the ring
ROUGH_BORE = 120.0                         # rough the bore no larger than this until Blank A is in: a ring at the
#                                            band's low end (119.3) still leaves 0.35 a side to finish
DENSITY = 2.70e-3                          # g/mm3, 6061
LENS_BODY_D = 118.0                        # the LINOS body above the ring (datasheet): the set screws bear on it
RING_L, LENS_UP = 14.0, 10.0               # the ring is 14 long; the lens's bottom face sits 10 above A as modeled
#                                            (4 above the floor's top: the head's downward focus travel, O-9)

# the bar on the Jan 4 list (L034: 1-3/4 x 5-1/2 in. 6061-T6511, sawn 6.0 in.): x across the 5-1/2, y along the cut
BLANK = dict(x=139.7, y=152.4, t=44.45, z0=-3.7)   # z from -3.7 to 40.75: 0.70 off the bottom, 0.75 off the top


def mid(nom, tol):
    """the middle of a toleranced size: the STEP is drawn there, so a program cut to the model lands in the band"""
    return round(nom + (tol[0] + tol[1]) / 2.0, 3)


def resolve(a):
    """-> dict of the numbers the solid and the drawing use, and whether the bore is a placeholder"""
    if a is not None and not BAND_A[0] <= a <= BAND_A[1]:
        sys.exit("BLANK_A = %s is outside %.1f to %.1f mm. Check the reading (over the knurl's tops, three places); "
                 "if it is right, the collar needs redrawing." % ((a,) + BAND_A))
    ring = PLACEHOLDER_A if a is None else float(a)
    bore = round(ring + BORE_OVER, 3)
    return dict(a_open=a is None, ring=ring, bore=bore, bore_model=mid(bore, BORE_TOL))


# ---------------------------------------------------------------------------------------------------------------
# the solid
# ---------------------------------------------------------------------------------------------------------------
def cyl(r, p, d, length):
    return cq.Solid.makeCylinder(r, length, V(*p), V(*d))


def ss_points():
    """the set screws' axes: (outer point on the OD, inward unit vector) for each"""
    out = []
    for a in SS_ANG:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(((RO * c, RO * s, SS_Z), (-c, -s, 0.0)))
    return out


def build(n):
    """the machined piece; every toleranced size at the middle of its band"""
    ri = n["bore_model"] / 2
    s = cyl(mid(2 * RO, OD_TOL) / 2, (0, 0, 0), (0, 0, 1), H)
    s = s.cut(cyl(ri, (0, 0, FLOOR), (0, 0, 1), H))                                       # the lens bore
    sp = cyl(mid(SP_D, SP_TOL) / 2, (0, SP_Y, -SP_H), (0, 0, 1), SP_H + 0.01)               # the spigot
    s = s.fuse(sp).clean()
    s = s.cut(cyl(BR_D / 2, (0, SP_Y, -SP_H - 1.0), (0, 0, 1), SP_H + FLOOR + 2.0))       # the tube's bore
    for (x, y, z), (ux, uy, _) in ss_points():                                            # three M4 set screws
        s = s.cut(cyl(SS_DRILL / 2, (x - 2.0 * ux, y - 2.0 * uy, z), (ux, uy, 0.0), RO - ri + 4.0))
    return s.clean()


def write_step(solid, path, name):
    w = STEPControl_Writer()
    Interface_Static.SetCVal_s("write.step.schema", "AP214IS")
    Interface_Static.SetCVal_s("write.step.product.name", name)
    Interface_Static.SetIVal_s("write.surfacecurve.mode", 0)
    w.Transfer(solid.wrapped, STEPControl_AsIs)
    if w.Write(str(path)) != IFSelect_RetDone:
        sys.exit("could not write " + str(path))


def measure(shape):
    """bounding box, volume, every cylinder's diameter and axis, and the flat faces' levels along each axis"""
    bb = shape.BoundingBox()
    cyls = {}
    for f in shape.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() != GeomAbs_Cylinder:
            continue
        c = a.Cylinder()
        d, p = c.Axis().Direction(), c.Axis().Location()
        dv = (d.X(), d.Y(), d.Z())
        if abs(dv[2]) > 0.99:
            key = "D%.3f along z" % (2 * c.Radius())
            q = (round(p.X(), 3) + 0.0, round(p.Y(), 3) + 0.0)
        else:                                       # radial: the set screws, by their angle
            ang = math.degrees(math.atan2(-dv[1], -dv[0])) % 360.0
            ang = round(ang, 1) % 180.0
            key = "D%.3f radial" % (2 * c.Radius())
            q = (round(p.Z(), 3) + 0.0,)
        cyls.setdefault(key, set()).add(q)
    planes = set()
    for f in shape.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() == GeomAbs_Plane and abs(a.Plane().Axis().Direction().Z()) > 0.99:
            planes.add(round(a.Plane().Axis().Location().Z(), 3) + 0.0)
    return dict(bbox=[round(v, 3) + 0.0 for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                volume_mm3=round(shape.Volume(), 1), cylinders={k: sorted(v) for k, v in sorted(cyls.items())},
                z_planes=sorted(planes))


# ---------------------------------------------------------------------------------------------------------------
# drawing helpers (as MK-22b's)
# ---------------------------------------------------------------------------------------------------------------
PAGE = (279.4, 215.9)
RED, YEL = "#b00000", "#fff3a0"
SC = 0.8                                   # drawing scale 4:5


def _edges(comp, defl=0.02):
    out = []
    if comp is None or comp.IsNull():
        return out
    ex = TopExp_Explorer(comp, TopAbs_EDGE)
    while ex.More():
        c = BRepAdaptor_Curve(TopoDS.Edge_s(ex.Current()))
        d = GCPnts_QuasiUniformDeflection(c, defl)
        if d.IsDone() and d.NbPoints() >= 2:
            out.append(np.array([(d.Value(i).X(), d.Value(i).Y()) for i in range(1, d.NbPoints() + 1)]))
        ex.Next()
    return out


def project(shape, normal, xdir):
    """-> (visible, hidden) polylines in the view's own 2D frame: x along xdir, y along normal x xdir"""
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*normal), gp_Dir(*xdir))))
    algo.Update()
    algo.Hide()
    h = HLRBRep_HLRToShape(algo)
    return (_edges(h.VCompound()) + _edges(h.OutLineVCompound()), _edges(h.HCompound()) + _edges(h.OutLineHCompound()))


def cut_faces(shape, axis, at, xdir, ydir):
    """the planar faces of a sectioned solid that lie on the cutting plane, as matplotlib paths"""
    paths = []
    for f in shape.Faces():
        if f.geomType() != "PLANE" or any(abs(v.toTuple()[axis] - at) > 1e-6 for v in f.Vertices()):
            continue
        verts, codes = [], []
        for w in [f.outerWire()] + list(f.innerWires()):
            pts = []
            ex = BRepTools_WireExplorer(w.wrapped)
            while ex.More():
                e = ex.Current()
                d = GCPnts_QuasiUniformDeflection(BRepAdaptor_Curve(e), 0.02)
                p = [(d.Value(i).X(), d.Value(i).Y(), d.Value(i).Z()) for i in range(1, d.NbPoints() + 1)]
                pts += p[::-1] if e.Orientation() == TopAbs_REVERSED else p
                ex.Next()
            q = [(sum(a * b for a, b in zip(p, xdir)), sum(a * b for a, b in zip(p, ydir))) for p in pts]
            verts += q + [q[0]]
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(q) - 1) + [MPath.CLOSEPOLY]
        paths.append(MPath(verts, codes))
    return paths


class Sheet:
    def __init__(self):
        self.fig = plt.figure(figsize=(PAGE[0] / 25.4, PAGE[1] / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, PAGE[0])
        self.ax.set_ylim(0, PAGE[1])
        self.ax.set_aspect("equal")
        self.ax.axis("off")

    def lines(self, polys, ox, oy, sc=SC, **kw):
        for p in polys:
            self.ax.plot(p[:, 0] * sc + ox, p[:, 1] * sc + oy, solid_capstyle="round", **kw)

    def line(self, x0, y0, x1, y1, **kw):
        kw.setdefault("color", "k")
        kw.setdefault("lw", 0.25)
        self.ax.plot([x0, x1], [y0, y1], **kw)

    def text(self, x, y, s, blank=False, **kw):
        kw.setdefault("fontsize", 6.0)
        kw.setdefault("ha", "center")
        kw.setdefault("va", "center")
        if blank:
            kw.update(color=RED, fontweight="bold", bbox=dict(boxstyle="round,pad=0.25", fc=YEL, ec=RED, lw=0.7))
        else:
            kw.setdefault("bbox", dict(boxstyle="square,pad=0.08", fc="white", ec="none"))
        return self.ax.text(x, y, s, **kw)

    def arrow(self, p0, p1, both=True):
        self.ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(
            arrowstyle="<|-|>" if both else "-|>", mutation_scale=4.5, lw=0.3, color="k", shrinkA=0, shrinkB=0))

    def hdim(self, x0, x1, y, s, from0, from1=None, blank=False, dy=1.7):
        from1 = from0 if from1 is None else from1
        for x, f in ((x0, from0), (x1, from1)):
            sg = 1 if y > f else -1
            self.line(x, f + sg * 0.8, x, y + sg * 1.3)
        self.arrow((x0, y), (x1, y))
        self.text((x0 + x1) / 2, y + dy, s, blank=blank)

    def vdim(self, y0, y1, x, s, from0, from1=None, blank=False, dx=-1.7):
        from1 = from0 if from1 is None else from1
        for y, f in ((y0, from0), (y1, from1)):
            sg = 1 if x > f else -1
            self.line(f + sg * 0.8, y, x + sg * 1.3, y)
        self.arrow((x, y0), (x, y1))
        self.text(x + dx, (y0 + y1) / 2, s, blank=blank, rotation=90)

    def leader(self, tip, at, s, blank=False, ha="left"):
        self.ax.annotate("", xy=tip, xytext=at, arrowprops=dict(arrowstyle="-|>", mutation_scale=4.5, lw=0.3,
                                                                color="k", shrinkA=0, shrinkB=0))
        self.text(at[0] + (0.8 if ha == "left" else -0.8), at[1], s, blank=blank, ha=ha)

    def cline(self, x0, y0, x1, y1):
        self.line(x0, y0, x1, y1, color="0.35", lw=0.22, ls=(0, (9, 2.5, 1.5, 2.5)))


def draw(solid, n, asm, path, today):
    S = Sheet()
    ax = S.ax
    plt.rcParams["hatch.linewidth"] = 0.25
    bore_txt = "Ø%.2f +%.2f/0" % (n["bore"], BORE_TOL[0])
    ph = dict(color="0.45", lw=0.35, ls=(0, (5, 1.5, 1, 1.5, 1, 1.5)))          # phantom: the lens, the tube
    ax.add_patch(Rectangle((6, 6), PAGE[0] - 12, PAGE[1] - 12, fill=False, lw=0.7))
    S.line(6, 25, PAGE[0] - 6, 25, lw=0.7)
    r = RO * SC

    # ---- PLAN: open end up, looking down (+z toward the viewer); x right, y (the spigot's side) up ----
    ox, oy = 82.0, 116.0
    vis, hid = project(solid, (0, 0, 1), (1, 0, 0))
    S.lines(hid, ox, oy, color="0.5", lw=0.3, ls=(0, (3, 1.6)))
    S.lines(vis, ox, oy, color="k", lw=0.6)
    t = np.linspace(0, 2 * np.pi, 240)
    rr = n["ring"] / 2 * SC                                              # the lens's ring, phantom
    ax.plot(ox + rr * np.cos(t), oy + rr * np.sin(t), **ph)
    S.cline(ox - r - 6, oy, ox + r + 6, oy)
    S.cline(ox, oy - r - 6, ox, oy + r + 6)
    S.cline(ox - 6, oy + SP_Y * SC, ox + 6, oy + SP_Y * SC)
    S.text(12, oy + r + 22.0, "PLAN, open end up (4:5)", ha="left", fontsize=6.5, fontweight="bold")
    S.hdim(ox - r, ox + r, oy + r + 14.0, "Ø%.1f ±%.1f" % (2 * RO, OD_TOL[0]), oy)
    c, s_ = math.cos(math.radians(140)), math.sin(math.radians(140))
    S.leader((ox + n["bore_model"] / 2 * SC * c, oy + n["bore_model"] / 2 * SC * s_), (12, oy + r + 3),
             "BLANK A: lens bore" if n["a_open"] else "lens bore " + bore_txt, blank=n["a_open"], ha="left")
    c, s_ = math.cos(math.radians(-60)), math.sin(math.radians(-60))
    S.leader((ox + BR_D / 2 * SC * c, oy + (SP_Y + BR_D / 2 * s_) * SC), (ox + r + 4, oy - r + 4),
             "Ø%.1f ±%.1f through floor\nand spigot, on the spigot's axis" % (BR_D, BR_TOL[0]))
    S.vdim(oy, oy + SP_Y * SC, ox + r + 2.0, "%.2f" % SP_Y, ox, ox + 6, dx=1.9)
    for k, ((x, y, _), _) in enumerate(ss_points()):                    # set screw centerlines and labels
        u = (x / RO, y / RO)
        S.cline(ox + (RO - 9) * u[0] * SC, oy + (RO - 9) * u[1] * SC, ox + (RO + 7) * u[0] * SC,
                oy + (RO + 7) * u[1] * SC)
        al = math.radians(SS_ANG[k] + 8.0)                                # the label a little off the axis
        S.text(ox + (RO + 10.5) * math.cos(al) * SC, oy + (RO + 10.5) * math.sin(al) * SC, "C%d" % (k + 1),
               fontsize=6.0, fontweight="bold")
    a3 = math.radians(SS_ANG[2])
    S.leader((ox + RO * SC * math.cos(a3), oy + RO * SC * math.sin(a3)),
             (12, oy - r + 4), "C: 3 x M4 x 0.7 through the wall,\nradial, %.0f above A, at %s deg"
             % (SS_Z, ", ".join("%.0f" % a for a in SS_ANG)), ha="left")
    S.text(ox + 8, oy - r - 14.0, "angles from +x toward +y; +y is the spigot's side", fontsize=5.2, bbox=None)
    tx, ty = 16.0, 34.0
    S.arrow((tx, ty), (tx + 7, ty), both=False)
    S.arrow((tx, ty), (tx, ty + 7), both=False)
    S.text(tx + 9, ty, "x", fontsize=6.5, bbox=None)
    S.text(tx, ty + 9, "y", fontsize=6.5, bbox=None)
    for ys in (oy - r - 4.0, oy + r + 4.0):                              # cutting plane A-A on x = 0
        S.line(ox, ys - 1.5, ox, ys + 1.5, lw=0.9)
        S.arrow((ox, ys), (ox + 5.5, ys), both=False)
        S.text(ox - 2.6, ys, "A", fontsize=7, fontweight="bold")

    # ---- SECTION A-A: on x = 0, through B and the spigot's axis, looking toward +x; y right, z up ----
    sx0, sz0 = 202.0, 152.0
    sec = solid.cut(cq.Solid.makeBox(200, 400, 200, V(-200, -200, -100)))           # keep x >= 0
    for p in cut_faces(sec, 0, 0.0, (0, -1, 0), (0, 0, 1)):
        p = p.transformed(matplotlib.transforms.Affine2D().scale(SC).translate(sx0, sz0))
        ax.add_patch(PathPatch(p, fill=False, hatch="/////", ec="0.45", lw=0))
    vis, _ = project(sec, (-1, 0, 0), (0, -1, 0))
    S.lines(vis, sx0, sz0, color="k", lw=0.6)
    # the lens (phantom): the ring 14 long from 10 above A, then the Ø118 body
    for sg in (-1, 1):
        S.line(sx0 + sg * n["ring"] / 2 * SC, sz0 + LENS_UP * SC, sx0 + sg * n["ring"] / 2 * SC,
               sz0 + (LENS_UP + RING_L) * SC, **ph)
        S.line(sx0 + sg * LENS_BODY_D / 2 * SC, sz0 + (LENS_UP + RING_L) * SC, sx0 + sg * LENS_BODY_D / 2 * SC,
               sz0 + (H + 6) * SC, **ph)
    S.line(sx0 - n["ring"] / 2 * SC, sz0 + LENS_UP * SC, sx0 + n["ring"] / 2 * SC, sz0 + LENS_UP * SC, **ph)
    # the tube's top end (phantom), round the spigot, 1.0 below A
    for sg in (-1, 1):
        yy = -SP_Y + sg * 44.45                                         # view x = -y
        S.line(sx0 + yy * SC, sz0 - 1.0 * SC, sx0 + yy * SC, sz0 - 9 * SC, **ph)
        yo = -SP_Y + sg * 50.8
        S.line(sx0 + yo * SC, sz0 - 1.0 * SC, sx0 + yo * SC, sz0 - 9 * SC, **ph)
        S.line(sx0 + yy * SC, sz0 - 1.0 * SC, sx0 + yo * SC, sz0 - 1.0 * SC, **ph)
    S.cline(sx0, sz0 - 7, sx0, sz0 + H * SC + 7)
    S.cline(sx0 - SP_Y * SC, sz0 - SP_H * SC - 4, sx0 - SP_Y * SC, sz0 + FLOOR * SC + 3)
    S.text(sx0 - r - 2, sz0 + H * SC + 13.0, "SECTION A-A (x = 0, looking along +x; the lens and the tube's end"
           " in phantom)",
           ha="left", fontsize=6.5, fontweight="bold")
    S.vdim(sz0, sz0 + H * SC, sx0 - r - 5.5, "%.1f ±0.1" % H, sx0 - r)
    S.vdim(sz0, sz0 + FLOOR * SC, sx0 + r + 12.0, "%.1f ±0.1" % FLOOR, sx0 + n["bore_model"] / 2 * SC, dx=1.9)
    S.vdim(sz0 - SP_H * SC, sz0, sx0 - SP_Y * SC - mid(SP_D, SP_TOL) / 2 * SC - 6.0, "%.1f ±0.1" % SP_H,
           sx0 - SP_Y * SC - mid(SP_D, SP_TOL) / 2 * SC)
    S.vdim(sz0, sz0 + SS_Z * SC, sx0 + r + 5.5, "%.1f ±0.2 (C3)" % SS_Z, sx0 + r, dx=1.9)
    S.hdim(sx0 - SP_Y * SC - SP_D / 2 * SC, sx0 - SP_Y * SC + SP_D / 2 * SC, sz0 - SP_H * SC - 7.0,
           "spigot Ø%.2f %+.2f/%+.2f" % (SP_D, SP_TOL[0], SP_TOL[1]), sz0 - SP_H * SC)
    S.hdim(sx0 - n["bore"] / 2 * SC, sx0 + n["bore"] / 2 * SC, sz0 + H * SC + 6.5,
           "BLANK A: bore" if n["a_open"] else bore_txt, sz0 + H * SC, blank=n["a_open"])
    S.text(sx0 + 2.5, sz0 - 4.0, "B", fontsize=6.5, fontweight="bold")
    S.leader((sx0 + r - 8, sz0 + 0.2), (sx0 + 24.0, sz0 - 13.5), "A (the floor's underside)", ha="left")

    # ---- notes ----
    px, ya = 145.0, 131.0
    asm_txt = asm.get("drawing_lines", []) if asm else []
    notes = [
        "1. Datum A: the floor's underside, flat within 0.05. Datum B: the lens bore's axis.",
        "2. Lens bore: %s, %.1f deep from the top to the floor (z %.1f), square to A within 0.1."
        % ("BLANK A + %.2f, +%.2f/0" % (BORE_OVER, BORE_TOL[0]) if n["a_open"] else bore_txt, H - FLOOR, FLOOR),
        "    Rough it no larger than Ø%.1f until BLANK A is filled in (row F1, the ring's largest reading)." % ROUGH_BORE,
        "    Floor corner R1.6 max (a 1/2 in. bull nose's R1.52 is fine: the lens stops 4 above the floor).",
        "3. Spigot Ø%.2f %+.2f/%+.2f x %.1f, on its axis %.2f from B along +y: position Ø0.10 to A and B."
        % (SP_D, SP_TOL[0], SP_TOL[1], SP_H, SP_Y),
        "    It goes inside the beam tube's top end (bore 88.9): no chamfer needed, edges broken only.",
        "4. Bore Ø%.1f ±%.1f through the spigot and the floor, on the spigot's axis (the beam needs r 26.9;" % (BR_D, BR_TOL[0]),
        "    not larger: at Ø80 a straight line of laser light leaves past the lens ring at +y, asm_check.py).",
        "5. C: 3 x M4 x 0.7 tapped through the wall, radial (on B), %.1f ±0.2 above A, at %s deg ±1"
        % (SS_Z, ", ".join("%.0f" % a for a in SS_ANG)),
        "    from +x toward +y (one at the front, two at the back corners: a straight key reaches each).",
        "    Nylon-tip set screws M4 x 10 (McMaster 93285A216, list L106) bear on the lens's Ø118",
        "    body; snug with a 2 mm key, about 0.3 N m: the tips must not be crushed. Deburr inside the bore.",
        "6. No other holes. The beam tube's two interlock switches (D4NS-2CF) lie on the lid behind the tube,",
        "    not on this collar (README, \"The switches\"). The old drawing's 2 x M3 holes A are gone.",
        "7. ISO 2768-m. Break edges %.1f to %.1f. Ra 3.2. Bare 6061: no anodize (issue 451)." % EDGE,
    ] + asm_txt
    S.text(px, ya, "\n".join(notes), ha="left", va="top", fontsize=5.45, linespacing=1.38, bbox=None)

    # ---- the blank box ----
    if n["a_open"]:
        S.text(px + 2, 37.5, "BLANK A open: measure the lens's knurled ring over the knurl's tops, three places\n"
                             "(row F1); take the largest. Put it in mk10c.py (BLANK_A) and run it: this drawing,\n"
                             "the STEP and the programs' finish bore are rewritten. Until then the STEP is drawn for\n"
                             "the datasheet's Ø%.1f ring, and nothing may cut the bore past Ø%.1f." % (PLACEHOLDER_A, ROUGH_BORE),
               ha="left", va="center", blank=True, fontsize=5.6, linespacing=1.35)
    else:
        S.text(px + 2, 37.5, "BLANK A = %.2f (row F1): lens bore %s" % (n["ring"], bore_txt), ha="left", fontsize=6.0)

    # ---- title strip ----
    cells = [
        (8, "MK-10c", dict(fontsize=13, fontweight="bold")),
        (36, "Material: 6061-T6511 bar (L034)\nStock: 1-3/4 x 5-1/2 in., sawn 6.0 in. (152.4)\n"
             "Mass %.0f g. Lens collar with the tube's spigot" % (solid.Volume() * DENSITY), {}),
        (103, "Three setups: A open end up (vise), B floor up\n(soft jaws on the OD), C the set screws (rotary)\n"
              "Scale 4:5, mm, third angle. ISO 2768-m", {}),
        (160, "State: Blank A %s\nSTEP: MK-10c.step, each toleranced size at mid-band; this drawing governs\n"
              "Drawn %s by script from the solid; Michael Keyes (117 EB) looks it over before cutting"
              % ("OPEN" if n["a_open"] else "filled in", today), {}),
    ]
    for x, s, kw in cells:
        kw.setdefault("fontsize", 6.2)
        S.text(x, 15.5, s, ha="left", va="center", linespacing=1.35, bbox=None,
               **dict(kw, color=RED if s.startswith("State") and n["a_open"] else "k"))
    for x in (33, 100, 157):
        S.line(x, 6, x, 25, lw=0.5)
    S.fig.savefig(path, metadata={"Title": "MK-10c lens collar", "Creator": "shop/mk-10c/mk10c.py",
                                  "CreationDate": None})
    plt.close(S.fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--a", type=float, help="try a Blank A value without editing the file")
    ap.add_argument("--out", default=str(HERE), help="folder to write to (default: beside this file)")
    args = ap.parse_args()
    a = BLANK_A if args.a is None else args.a
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    n = resolve(a)
    solid = build(n)
    today = datetime.date.today().isoformat()
    asm_p = HERE / "asm.json"
    asm = json.loads(asm_p.read_text()) if asm_p.exists() else None
    name = "MK-10c lens collar, bore %.2f (%s), spigot %.2f at (0, %.0f), 3 x M4 at %s deg" % (
        n["bore"], "PLACEHOLDER, Blank A open" if n["a_open"] else "Blank A = %.2f" % n["ring"], mid(SP_D, SP_TOL), SP_Y,
        "/".join("%.0f" % v for v in SS_ANG))
    write_step(solid, out / "MK-10c.step", name)
    draw(solid, n, asm, out / "MK-10c.pdf", today)

    back = measure(cq.importers.importStep(str(out / "MK-10c.step")).val())
    m = measure(solid)
    want_cyl = {"D%.3f along z" % mid(2 * RO, OD_TOL): [(0.0, 0.0)],
                "D%.3f along z" % n["bore_model"]: [(0.0, 0.0)],
                "D%.3f along z" % mid(SP_D, SP_TOL): [(0.0, SP_Y)],
                "D%.3f along z" % BR_D: [(0.0, SP_Y)],
                "D%.3f radial" % SS_DRILL: [(SS_Z,)]}
    ok = (back["bbox"][4:] == [-SP_H, H] and all(back["cylinders"].get(k) == v for k, v in want_cyl.items())
          and back["z_planes"] == [-SP_H, 0.0, FLOOR, H] and abs(back["volume_mm3"] - m["volume_mm3"]) < 0.5)
    pdf = (out / "MK-10c.pdf").read_bytes()
    checks = dict(
        made_by="shop/mk-10c/mk10c.py", date=today,
        redraw="Dec 31 (Sterling, PR 294): three set screws at 120 deg (O-10); no switch holes (F-05, M-23); the "
               "bore a blank (row F1); setups for L034's bar with drawn soft jaws (P-15, P-20 to P-22)",
        blank_a="open" if n["a_open"] else n["ring"],
        numbers_used=dict(ring_mm=n["ring"], bore_mm=n["bore"], bore_tolerance_mm=list(BORE_TOL),
                          bore_model_mm=n["bore_model"], rough_bore_max_mm=ROUGH_BORE, od_mm=2 * RO,
                          spigot=dict(d=SP_D, tol=list(SP_TOL), h=SP_H, at=[0.0, SP_Y]), tube_bore_mm=BR_D,
                          set_screws=dict(thread="M4 x 0.7", z=SS_Z, angles_deg=list(SS_ANG), drill=SS_DRILL),
                          height_mm=H, floor_mm=FLOOR, placeholders=["bore"] if n["a_open"] else []),
        step=dict(file="MK-10c.step", bytes=(out / "MK-10c.step").stat().st_size, read_back=back,
                  matches_the_drawing=ok, mass_g=round(m["volume_mm3"] * DENSITY, 1)),
        drawing=dict(file="MK-10c.pdf", pages=pdf.count(b"/Type /Page") - pdf.count(b"/Type /Pages"), bytes=len(pdf)),
        stock=dict(line="L034", bar_in=[1.75, 5.5], sawn_in=6.0, blank_mm=[BLANK["x"], BLANK["y"], BLANK["t"]],
                   over_the_od_a_side_mm=dict(across=round((BLANK["x"] - 2 * RO) / 2, 2),
                                              along=round((BLANK["y"] - 2 * RO) / 2, 2)),
                   faced_mm=dict(top=round(BLANK["t"] + BLANK["z0"] - H, 2), bottom=round(-SP_H - BLANK["z0"], 2)),
                   one_blank_per_6_in=True),
        assembly=asm,
    )
    (out / "checks.json").write_text(json.dumps(checks, indent=1) + "\n")
    print("MK-10c.step  %d bytes, read back %s, bbox %s, %.0f g" % (checks["step"]["bytes"], "OK" if ok else "DIFFERS",
                                                                  back["bbox"], checks["step"]["mass_g"]))
    print("MK-10c.pdf   %d page(s)" % checks["drawing"]["pages"])
    if not ok or checks["drawing"]["pages"] != 1:
        print(json.dumps(back, indent=1))
        sys.exit("check failed: see checks.json")


if __name__ == "__main__":
    main()
