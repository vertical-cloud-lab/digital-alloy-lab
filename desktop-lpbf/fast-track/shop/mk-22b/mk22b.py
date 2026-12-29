#!/usr/bin/env python3
"""MK-22b, the collimator adapter: its STEP, its drawing and its checks, from one set of numbers.

    python3 mk22b.py        # writes MK-22b.step, MK-22b.pdf and checks.json beside this file

Needs CadQuery and matplotlib:  python3 -m pip install cadquery matplotlib

Two dimensions wait on a measurement (measuring sheet: ../../audit-dec26/fixes/measuring-sheet.md). While a line
below says None, the drawing shows a marked blank and the STEP carries the placeholder named on that line. Put the
number in, run the command again, and the drawing, the STEP and checks.json are rewritten to it.
"""
# ---------------------------------------------------------------------------------------------------------------
# THE TWO BLANKS. Edit these two lines only, then run:  python3 mk22b.py
BLANK_A = None  # row L8: collimator barrel OD where MK-22b clamps it, mm, the LARGEST of the three readings. e.g. 27.38
BLANK_B = None  # row H1: input plate's M4 holes (spacing along x, spacing along y, thread depth), mm. e.g. (70.10, 69.90, 7.0)
# ---------------------------------------------------------------------------------------------------------------
# Until they are filled: the bore is modeled for a 27.00 mm barrel (the photo says 27.4 +2.1/-1.8) and the four
# holes 70.00 mm apart both ways (the photos say 70 +-0.5). Neither is good enough to cut metal to.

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
from matplotlib.patches import PathPatch, Rectangle  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface  # noqa: E402
from OCP.BRepExtrema import BRepExtrema_DistShapeShape  # noqa: E402
from OCP.BRepTools import BRepTools_WireExplorer  # noqa: E402
from OCP.GCPnts import GCPnts_QuasiUniformDeflection  # noqa: E402
from OCP.GeomAbs import GeomAbs_Cylinder  # noqa: E402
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

# The piece, as ../../fab/parts.py mk22_adapter() and cad/vendor/laser-optics/lo_parts.py ADAPTER define it (mm).
# Part frame: z 0 = the face that sits on the input plate (datum A), the sleeve up (+z); the bore's axis is the z
# axis (datum B); the clamp boss points to +x, away from the scan head; the slit lies in the plane y = 0.
FLANGE, FLANGE_T, CORNER_R = 84.0, 8.0, 4.0
SLEEVE_D, HEIGHT = 42.0, 36.0
LIP, BEAM_D = 3.0, 18.0                    # the collimator's front face rests on the lip; the beam passes the hole
BOSS_X, BOSS_HALF_W = (19.0, 29.0), 6.0
SLIT_W, SLIT_X0, SLIT_Z0 = 1.5, 13.0, 10.0  # from inside the bore out through the boss; stops 2 above the flange
CLAMP_X, CLAMP_Z = 24.0, 22.0              # M4 clamp screw across the slit, along y, entering from +y
TAP_DRILL, CLEAR_D, CLEAR_DEPTH = 3.3, 4.5, 5.4
HOLE_A_D = 4.5                             # M4 clearance, ISO 273 medium

PLACEHOLDER_A = 27.00                      # the barrel diameter the repo's model and programs assume
PLACEHOLDER_B = (70.0, 70.0)
PHOTO_BAND_A = (25.6, 29.5)                # 27.4 +2.1/-1.8 from the calibrated photo (lo_parts.py, COLL)
BORE_OVER, BORE_TOL = 0.10, (0.05, 0.0)    # bore = barrel + 0.10, tolerance +0.05/0: slides in by hand, the slit
#                                            clamp takes up the rest
ROUGH_BORE_MAX = 25.0                      # safe before Blank A is known: under the photo band's 25.6
SPACING_OK = (66.0, 74.0)                  # what the 84 mm flange, the boss and an M4 head (dia 7) allow
DENSITY = 2.70e-3                          # g/mm3, 6061

# Setup C (boss side up, drilling along -y): what stands near the clamp hole. See holder_check().
REF_PROGRAM_C = dict(tool="3.3 mm jobber drill", stick_out=42.0, tip_y=-7.49)   # haas/O12223 on PR 504: G83 Z-7.49
RADIAL_CLEAR, AXIAL_CLEAR = 2.0, 3.0


def resolve(a, b):
    """-> dict of the numbers the solid and the drawing use, and which of them are placeholders"""
    if a is not None and not PHOTO_BAND_A[0] <= a <= PHOTO_BAND_A[1]:
        sys.exit("BLANK_A = %s is outside %.1f to %.1f mm, the band the photo gives. Check the reading; if it is "
                 "right, the sleeve needs redrawing." % ((a,) + PHOTO_BAND_A))
    if b is not None:
        if len(b) != 3:
            sys.exit("BLANK_B takes three numbers: (spacing along x, spacing along y, thread depth)")
        for s in b[:2]:
            if not SPACING_OK[0] <= s <= SPACING_OK[1]:
                sys.exit("BLANK_B spacing %s is outside %.0f to %.0f mm: the flange needs redrawing." % ((s,) + SPACING_OK))
        if not 2.0 <= b[2] <= 30.0:
            sys.exit("BLANK_B thread depth %s mm does not look like an M4 hole's depth" % b[2])
    barrel = PLACEHOLDER_A if a is None else float(a)
    sx, sy = PLACEHOLDER_B if b is None else (float(b[0]), float(b[1]))
    return dict(a_open=a is None, b_open=b is None, barrel=barrel, bore=round(barrel + BORE_OVER, 3), sx=sx, sy=sy,
                depth=None if b is None else float(b[2]))


def screw_for(depth):
    """longest standard M4 socket head that stops 1 mm short of the thread's end, through the 8 mm flange"""
    fits = [L for L in (10, 12, 14, 16, 20) if L - FLANGE_T <= depth - 1.0]
    return (fits[-1], fits[-1] - FLANGE_T) if fits else (None, None)


# ---------------------------------------------------------------------------------------------------------------
# the solid
# ---------------------------------------------------------------------------------------------------------------
def cyl(r, p, d, length):
    return cq.Solid.makeCylinder(r, length, V(*p), V(*d))


def build(n):
    """the machined piece, slit included"""
    s = cq.Workplane("XY").rect(FLANGE, FLANGE).extrude(FLANGE_T).edges("|Z").fillet(CORNER_R).val()
    s = s.fuse(cyl(SLEEVE_D / 2, (0, 0, FLANGE_T - 0.01), (0, 0, 1), HEIGHT - FLANGE_T + 0.01))
    s = s.fuse(cq.Solid.makeBox(BOSS_X[1] - BOSS_X[0], 2 * BOSS_HALF_W, HEIGHT - FLANGE_T + 0.01,
                                V(BOSS_X[0], -BOSS_HALF_W, FLANGE_T - 0.01))).clean()
    s = s.cut(cyl(n["bore"] / 2, (0, 0, LIP), (0, 0, 1), HEIGHT - LIP + 1.0))                # collimator bore to the lip
    s = s.cut(cyl(BEAM_D / 2, (0, 0, -1.0), (0, 0, 1), LIP + 1.5))                            # beam hole through the lip
    for x, y in ((n["sx"] / 2, 0.0), (-n["sx"] / 2, 0.0), (0.0, n["sy"] / 2), (0.0, -n["sy"] / 2)):
        s = s.cut(cyl(HOLE_A_D / 2, (x, y, -1.0), (0, 0, 1), FLANGE_T + 2.0))                 # holes A
    s = s.cut(cyl(TAP_DRILL / 2, (CLAMP_X, BOSS_HALF_W + 1.0, CLAMP_Z), (0, -1, 0), 2 * BOSS_HALF_W + 2.0))   # hole B
    s = s.cut(cyl(CLEAR_D / 2, (CLAMP_X, BOSS_HALF_W + 1.0, CLAMP_Z), (0, -1, 0), CLEAR_DEPTH + 1.0))         # hole C
    s = s.cut(cq.Solid.makeBox(BOSS_X[1] + 1.0 - SLIT_X0, SLIT_W, HEIGHT + 1.0 - SLIT_Z0,
                               V(SLIT_X0, -SLIT_W / 2, SLIT_Z0)))                              # the slit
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
    """bounding box, volume, and every cylinder's diameter, direction and axis position"""
    bb = shape.BoundingBox()
    cyls = {}
    for f in shape.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() != GeomAbs_Cylinder:
            continue
        c = a.Cylinder()
        d, p = c.Axis().Direction(), c.Axis().Location()
        ax = max(range(3), key=lambda i: abs((d.X(), d.Y(), d.Z())[i]))
        q = [round(v, 3) + 0.0 for i, v in enumerate((p.X(), p.Y(), p.Z())) if i != ax]
        cyls.setdefault("D%.3f along %s" % (2 * c.Radius(), "xyz"[ax]), set()).add(tuple(q))
    return dict(bbox=[round(v, 3) + 0.0 for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                volume_mm3=round(shape.Volume(), 1), cylinders={k: sorted(v) for k, v in sorted(cyls.items())})


# ---------------------------------------------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------------------------------------------
def holder_check(solid):
    """Audit 2's P-04, redone here from the solid. In setup C the part lies boss side (+y) up and the clamp hole is
    drilled down along -y at x 24, z 22. The flange is then a wall beside the hole. A tool holder is taken as a
    cylinder on the hole's axis, from its nose upward; the gap to the part is OpenCascade's shortest distance."""
    wall = CLAMP_Z - FLANGE_T                       # hole axis to the flange's sleeve-side face
    rise = FLANGE / 2 - BOSS_HALF_W                 # the flange's edge above the boss's top face
    tip, so = REF_PROGRAM_C["tip_y"], REF_PROGRAM_C["stick_out"]
    depth = BOSS_HALF_W - tip                       # tip below the boss's top face at full depth
    rows = []
    for so_ in (so, 50.0, 55.0):
        for d in (19.0, 22.0, 24.0, 28.0, 34.0, 42.0, 50.0):
            nose = tip + so_
            h = cyl(d / 2, (CLAMP_X, nose, CLAMP_Z), (0, 1, 0), 80.0)
            dist = BRepExtrema_DistShapeShape(solid.wrapped, h.wrapped)
            gap = dist.Value() if dist.IsDone() else float("nan")
            common = solid.intersect(h)
            vol = common.Volume() if common is not None else 0.0
            rows.append(dict(stick_out_mm=so_, nose_dia_mm=d, nose_at_part_y=round(nose, 2),
                             gap_mm=round(gap, 2), overlap_mm3=round(vol, 1),
                             verdict="hits" if vol > 0.01 else ("touches" if gap < 0.01 else "clear")))
    need = rise + depth + AXIAL_CLEAR
    return dict(hole_axis_to_flange_face_mm=wall, flange_edge_above_boss_top_mm=rise,
                reference_program=REF_PROGRAM_C, tip_below_boss_top_mm=round(depth, 2),
                nose_below_flange_edge_mm=round(FLANGE / 2 - (tip + so), 2),
                largest_nose_dia_that_misses_mm=2 * wall,
                rule=dict(max_dia_near_the_tip_mm=2 * (wall - RADIAL_CLEAR), radial_clearance_mm=RADIAL_CLEAR,
                          axial_clearance_mm=AXIAL_CLEAR,
                          formula="slim length from the tip >= %.1f + depth below the boss's top face + %.1f"
                                  % (rise, AXIAL_CLEAR),
                          slim_length_for_the_3p3_drill_mm=round(need, 1)),
                cases=rows)


def clamp_check(n):
    """Can the M4 close the slit onto the barrel? The sleeve as a split ring loaded across the slit at the screw
    (Castigliano, bending only, the ring free of the flange): closure = F R pi (2 rF^2 + R^2) / (E I)."""
    ri, ro = n["bore"] / 2, SLEEVE_D / 2
    R, t, b = (ri + ro) / 2, ro - ri, HEIGHT - SLIT_Z0
    k = 69000.0 * b * t ** 3 / 12 / (R * math.pi * (2 * CLAMP_X ** 2 + R ** 2))       # N per mm of closure
    worst = BORE_OVER + BORE_TOL[0]
    close = math.pi * worst                                                             # mm at the slit
    return dict(wall_mm=round(t, 2), slit_long_mm=b, stiffness_N_per_mm=round(k), loosest_fit_on_dia_mm=round(worst, 2),
                slit_closes_by_mm=round(close, 2), slit_width_mm=SLIT_W, force_to_close_N=round(k * close),
                m4_preload_at_2Nm_N=round(2.0 / (0.2 * 0.004)),
                note="free-ring estimate; the 2 mm left under the slit stiffens the lower end, so the grip is at "
                     "the sleeve's open end")


def _differs(solid, ref):
    d = [x for x in (solid.cut(ref), ref.cut(solid)) if x.Volume() > 1e-6]
    out = dict(volume_mm3=round(ref.Volume(), 1), only_in_one_mm3=round(sum(x.Volume() for x in d), 3))
    if d:
        bb = [x.BoundingBox() for x in d]
        out["where"] = "x %.2f to %.2f, y %.2f to %.2f, z %.2f to %.2f" % (
            min(b.xmin for b in bb), max(b.xmax for b in bb), min(b.ymin for b in bb), max(b.ymax for b in bb),
            min(b.zmin for b in bb), max(b.zmax for b in bb))
        out["note"] = "the fab pack models the bore 0.01 mm into the lip; here the lip is 3.00"
    return out


def fab_check(solid):
    """is this the same piece as the repo's fab pack? (only meaningful with both blanks open)"""
    out = {}
    try:
        sys.path.insert(0, str(HERE.parents[1] / "fab"))
        import parts  # noqa: E402  (../../fab/parts.py)
        ref = parts.mk22_adapter().solid
        out["fab_parts_py"] = _differs(solid, ref)
    except BaseException as e:  # parts.py calls sys.exit() on a model it does not know
        out["fab_parts_py"] = "not compared: %s" % (str(e)[:120] or type(e).__name__)
    p = HERE.parents[1] / "fab" / "out" / "xometry" / "step" / "MK-22b-pr364.step"
    if p.exists():
        out["fab_out_xometry_step_MK-22b-pr364"] = _differs(solid, cq.importers.importStep(str(p)).val())
    p = HERE.parents[1] / "flat" / "out" / "step-machined" / "MK-22b.step"
    if p.exists():
        m = measure(cq.importers.importStep(str(p)).val())
        out["flat_out_step-machined_MK-22b"] = dict(
            bbox=m["bbox"], volume_mm3=m["volume_mm3"], cylinders=sorted(m["cylinders"]),
            note="an older piece under the same number (a clamp block with a 40.1 mm bore): not this part")
    return out


# ---------------------------------------------------------------------------------------------------------------
# the drawing: views are OpenCascade hidden-line projections of the solid (as ../../fab/drawings.py does), drawn
# 1:1 on a letter sheet, so every line on it comes from the STEP's own geometry
# ---------------------------------------------------------------------------------------------------------------
PAGE = (279.4, 215.9)
RED, YEL = "#b00000", "#fff3a0"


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

    def lines(self, polys, ox, oy, **kw):
        for p in polys:
            self.ax.plot(p[:, 0] + ox, p[:, 1] + oy, solid_capstyle="round", **kw)

    def line(self, x0, y0, x1, y1, **kw):
        kw.setdefault("color", "k")
        kw.setdefault("lw", 0.25)
        self.ax.plot([x0, x1], [y0, y1], **kw)

    def text(self, x, y, s, blank=False, **kw):
        kw.setdefault("fontsize", 6.0)
        kw.setdefault("ha", "center")
        kw.setdefault("va", "center")
        if blank:
            kw.update(color=RED, fontweight="bold",
                      bbox=dict(boxstyle="round,pad=0.25", fc=YEL, ec=RED, lw=0.7))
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


def draw(solid, n, path, today):
    S = Sheet()
    ax = S.ax
    plt.rcParams["hatch.linewidth"] = 0.25
    half = FLANGE / 2
    bore_txt = "Ø%.2f +%.2f/0" % (n["bore"], BORE_TOL[0])
    A_TAG, BX_TAG, BY_TAG = "BLANK A", "BLANK B (x)", "BLANK B (y)"

    # sheet frame and title strip
    ax.add_patch(Rectangle((6, 6), PAGE[0] - 12, PAGE[1] - 12, fill=False, lw=0.7))
    S.line(6, 25, PAGE[0] - 6, 25, lw=0.7)

    # ---- PLAN: looking down on the sleeve end (+z toward the viewer); x right, y up ----
    ox, oy = 70.0, 144.0
    vis, hid = project(solid, (0, 0, 1), (1, 0, 0))
    S.lines(hid, ox, oy, color="0.5", lw=0.3, ls=(0, (3, 1.6)))
    S.lines(vis, ox, oy, color="k", lw=0.6)
    S.cline(ox - half - 5, oy, ox + half + 5, oy)
    S.cline(ox, oy - half - 5, ox, oy + half + 5)
    S.text(ox - half, oy + half + 22.0, "PLAN, sleeve end up (1:1)", ha="left", fontsize=6.5, fontweight="bold")
    S.hdim(ox - half, ox + half, oy + half + 16.0, "%.1f ±0.1" % FLANGE, oy + half)
    S.vdim(oy - half, oy + half, ox - half - 15.5, "%.1f ±0.1" % FLANGE, ox - half)
    # holes A: the two blank spacings
    S.hdim(ox - n["sx"] / 2, ox + n["sx"] / 2, oy + half + 9.5,
           BX_TAG if n["b_open"] else "%.2f ±0.1" % n["sx"], oy, blank=n["b_open"])
    S.vdim(oy - n["sy"] / 2, oy + n["sy"] / 2, ox - half - 8.0,
           BY_TAG if n["b_open"] else "%.2f ±0.1" % n["sy"], ox, blank=n["b_open"])
    S.leader((ox + 1.7, oy + n["sy"] / 2 + 1.5), (ox + half + 6, oy + 45), "A: 4 x Ø%.1f through" % HOLE_A_D)
    S.leader((ox - half + 1.2, oy - half + 1.2), (ox - half - 5.5, oy - half - 6.5), "4 x R%.0f" % CORNER_R, ha="right")
    # leaders to the right
    c, s_ = math.cos(math.radians(58)), math.sin(math.radians(58))
    S.leader((ox + n["bore"] / 2 * c, oy + n["bore"] / 2 * s_), (ox + half + 6, oy + 36),
             A_TAG + ": bore" if n["a_open"] else "bore " + bore_txt, blank=n["a_open"])
    c, s_ = math.cos(math.radians(38)), math.sin(math.radians(38))
    S.leader((ox + SLEEVE_D / 2 * c, oy + SLEEVE_D / 2 * s_), (ox + half + 6, oy + 27), "Ø%.1f sleeve" % SLEEVE_D)
    S.leader((ox + 15.5, oy - 0.2), (ox + half + 6, oy - 14), "slit %.1f, cut last" % SLIT_W)
    S.leader((ox + 26.5, oy - BOSS_HALF_W), (ox + half + 6, oy - 23), "clamp boss")
    tx, ty = ox - 36.0, oy - 31.0                       # the part's axes
    S.arrow((tx, ty), (tx + 8, ty), both=False)
    S.arrow((tx, ty), (tx, ty + 8), both=False)
    S.text(tx + 10, ty, "x", fontsize=6.5, bbox=None)
    S.text(tx, ty + 10, "y", fontsize=6.5, bbox=None)
    # cutting planes
    for xs in (ox - half - 4.5, ox + half + 4.5):
        S.line(xs - 1.5, oy, xs + 1.5, oy, lw=0.9)
        S.arrow((xs, oy), (xs, oy + 5.5), both=False)
        S.text(xs, oy - 2.6, "A", fontsize=7, fontweight="bold")
    for ys in (oy - half - 4.0, oy + half + 4.0):
        S.line(ox + CLAMP_X, ys - 1.5, ox + CLAMP_X, ys + 1.5, lw=0.9)
        S.arrow((ox + CLAMP_X, ys), (ox + CLAMP_X - 5.5, ys), both=False)
        S.text(ox + CLAMP_X + 2.6, ys, "B", fontsize=7, fontweight="bold")
    S.cline(ox + CLAMP_X, oy - half - 3, ox + CLAMP_X, oy + half + 3)

    # ---- SECTION A-A: cut on y = 0, looking toward +y; x right, z up ----
    ax_, az = 70.0, 44.0
    sec = solid.cut(cq.Solid.makeBox(200, 100, 100, V(-100, -100, -30)))
    for p in cut_faces(sec, 1, 0.0, (1, 0, 0), (0, 0, 1)):
        ax.add_patch(PathPatch(p.transformed(matplotlib.transforms.Affine2D().translate(ax_, az)), fill=False,
                               hatch="/////", ec="0.45", lw=0))
    vis, _ = project(sec, (0, -1, 0), (1, 0, 0))
    S.lines(vis, ax_, az, color="k", lw=0.6)
    S.cline(ax_, az - 4, ax_, az + HEIGHT + 4)
    S.text(ax_ - half, az + HEIGHT + 15.0, "SECTION A-A (in the slit's plane, y = 0)", ha="left", fontsize=6.5,
           fontweight="bold")
    S.vdim(az, az + FLANGE_T, ax_ - half - 7.0, "%.1f" % FLANGE_T, ax_ - half)
    S.vdim(az, az + HEIGHT, ax_ - half - 14.0, "%.1f ±0.1" % HEIGHT, ax_ - half, ax_ - SLEEVE_D / 2)
    S.hdim(ax_ - BEAM_D / 2, ax_ + BEAM_D / 2, az - 6.5, "Ø%.1f" % BEAM_D, az, dy=-1.9)
    S.hdim(ax_ - n["bore"] / 2, ax_ + n["bore"] / 2, az + 27.0,
           A_TAG if n["a_open"] else bore_txt, az + 27.0, blank=n["a_open"], dy=2.2 if n["a_open"] else 1.7)
    S.vdim(az + LIP, az + HEIGHT, ax_ - 6.0, "%.1f deep" % (HEIGHT - LIP), ax_ - 6.0, dx=1.9)
    S.leader((ax_ + 11.0, az + LIP / 2), (ax_ + 24, az - 6.5), "lip %.1f" % LIP)
    S.hdim(ax_, ax_ + CLAMP_X, az + HEIGHT + 5.0, "%.1f" % CLAMP_X, az + HEIGHT + 2.5, az + CLAMP_Z)
    S.hdim(ax_, ax_ + BOSS_X[1], az + HEIGHT + 10.0, "%.1f" % BOSS_X[1], az + HEIGHT + 2.5, az + HEIGHT)
    S.vdim(az, az + SLIT_Z0, ax_ + half + 6.0, "%.1f" % SLIT_Z0, ax_ + half, ax_ + BOSS_X[1], dx=1.9)
    S.vdim(az, az + CLAMP_Z, ax_ + half + 13.0, "%.1f" % CLAMP_Z, ax_ + half, ax_ + CLAMP_X, dx=1.9)
    S.leader((ax_ + 17.5, az + 30.0), (ax_ + half + 3.5, az + 33.0), "slit, open at the top")
    # datum A
    ax.add_patch(plt.Polygon([(ax_ - 28, az), (ax_ - 29.4, az - 2.2), (ax_ - 26.6, az - 2.2)], fc="k", ec="k", lw=0.3))
    S.line(ax_ - 28, az - 2.2, ax_ - 28, az - 4.2, lw=0.4)
    S.text(ax_ - 28, az - 6.5, "A", fontsize=6.5, fontweight="bold", bbox=dict(boxstyle="square,pad=0.25", fc="white",
                                                                              ec="k", lw=0.5))
    S.text(ax_ - 22.5, az - 6.5, "flat 0.02", ha="left")

    # ---- SECTION B-B: cut on x = 24 (the clamp screw's axis), looking toward -x; y right, z up ----
    bx, bz = 176.0, 44.0
    sec = solid.cut(cq.Solid.makeBox(100, 200, 100, V(CLAMP_X, -100, -30)))
    for p in cut_faces(sec, 0, CLAMP_X, (0, 1, 0), (0, 0, 1)):
        ax.add_patch(PathPatch(p.transformed(matplotlib.transforms.Affine2D().translate(bx, bz)), fill=False,
                               hatch="/////", ec="0.45", lw=0))
    vis, _ = project(sec, (1, 0, 0), (0, 1, 0))
    S.lines(vis, bx, bz, color="k", lw=0.6)
    S.cline(bx, bz - 4, bx, bz + HEIGHT + 4)
    S.cline(bx - 12, bz + CLAMP_Z, bx + 12, bz + CLAMP_Z)
    S.text(bx - half, bz + HEIGHT + 15.0, "SECTION B-B (through the clamp screw, x = %.0f)" % CLAMP_X, ha="left",
           fontsize=6.5, fontweight="bold")
    S.hdim(bx - BOSS_HALF_W, bx + BOSS_HALF_W, bz + HEIGHT + 5.0, "%.1f" % (2 * BOSS_HALF_W), bz + HEIGHT)
    S.leader((bx + 0.4, bz + 31.0), (bx + 12, bz + 33.0), "slit %.1f" % SLIT_W)
    S.leader((bx + 3.5, bz + CLAMP_Z + 2.0), (bx + 12, bz + CLAMP_Z + 5.0),
             "C: Ø%.1f x %.1f deep from this face" % (CLEAR_D, CLEAR_DEPTH))
    S.leader((bx - 3.5, bz + CLAMP_Z - 1.4), (bx - 12, bz + CLAMP_Z + 5.0),
             "B: M4 x 0.7 through this half\n(tap drill Ø%.1f through both)" % TAP_DRILL, ha="right")
    S.text(bx + 4, bz - 6.5, "+y half: the screw goes in from this side", ha="left")
    S.text(bx - 4, bz - 6.5, "−y half", ha="right")

    # ---- notes panel ----
    px, py, pw = 152.0, 205.0, 119.0
    S.text(px, py, "MK-22b  Collimator adapter on the scan head's input plate", ha="left", va="top", fontsize=9,
           fontweight="bold")
    S.text(px, py - 5.2, "FT-1 desktop LPBF.  Qty 1.  Third-angle projection, mm.  Print at 100 % on letter paper for 1:1.",
           ha="left", va="top", fontsize=6.3)
    ya = py - 10.5
    for tag, open_, row, body_open, body_set in (
        ("BLANK A", n["a_open"], "L8",
         "collimator barrel, largest of three diameters where MK-22b clamps it:  __________ mm\n"
         "Bore = that + %.2f, tolerance +%.2f/0.  Until it is filled in: rough no larger than Ø%.1f.\n"
         "(Photo: 27.4 +2.1/−1.8.  The STEP's bore is a placeholder, Ø%.2f.)"
         % (BORE_OVER, BORE_TOL[0], ROUGH_BORE_MAX, PLACEHOLDER_A + BORE_OVER),
         "collimator barrel measured %.2f mm.  Bore = that + %.2f = %s."
         % (n["barrel"], BORE_OVER, bore_txt)),
        ("BLANK B", n["b_open"], "H1",
         "input plate's four M4 holes, center to center across the port:\n"
         "along x  __________ mm    along y  __________ mm    thread depth  __________ mm\n"
         "(Photos: 70 ±0.5 both ways.  The STEP's holes are placeholders, 70.00.)  x = the way the boss points.",
         "input plate's M4 holes measured %.2f along x, %.2f along y, thread %s deep.%s"
         % (n["sx"], n["sy"], "?" if n["depth"] is None else "%.1f mm" % n["depth"],
            "" if n["depth"] is None else
            ("\nScrews: 4 x M4 x %d socket head, %.0f mm in the thread." % screw_for(n["depth"])
             if screw_for(n["depth"])[0] else "\nThe thread is too shallow for an M4 x 10: ask before drilling."))),
    ):
        hgt = 5.8 + 3.3 * ((body_open if open_ else body_set).count("\n") + 1)
        ax.add_patch(Rectangle((px, ya - hgt), pw, hgt, fc=YEL if open_ else "white", ec=RED if open_ else "k",
                               lw=1.2 if open_ else 0.5))
        S.text(px + 1.5, ya - 1.6, "%s%s   measuring sheet row %s" % (tag, "" if open_ else " (filled in)", row),
               ha="left", va="top", fontsize=7.2, fontweight="bold", color=RED if open_ else "k", bbox=None)
        S.text(px + 1.5, ya - 5.3, body_open if open_ else body_set, ha="left", va="top", fontsize=6.3, bbox=None,
               linespacing=1.35)
        ya -= hgt + 2.0
    notes = [
        "1. Datum A is the face on the input plate: flat within 0.02. Datum B is the bore's axis.",
        "2. Bore: %s, %.1f deep to the lip, square to A within 0.05, Ra 1.6 or better."
        % ("see BLANK A" if n["a_open"] else bore_txt, HEIGHT - LIP),
        "    Stop before the finish pass and check the diameter against row L8 (README, \"The stop\").",
        "3. Holes A: 4 x Ø%.1f through, on the x and y axes, centered on the bore within 0.1." % HOLE_A_D,
        "    Spacing: %s." % ("see BLANK B" if n["b_open"] else "%.2f along x and %.2f along y, ±0.1" % (n["sx"], n["sy"])),
        "4. Hole B: tap drill Ø%.1f through both halves of the boss, along y at x %.1f, z %.1f (±0.2). Tap"
        % (TAP_DRILL, CLAMP_X, CLAMP_Z),
        "    M4 x 0.7 through. Hole C: then open the +y half to Ø%.1f, %.1f deep. Both before the slit." % (CLEAR_D, CLEAR_DEPTH),
        "5. Slit: %.1f wide (a 1/16 in. saw will do), in the plane y = 0, from the bore out through the boss," % SLIT_W,
        "    from the top down to %.1f above A (2 above the flange). Cut it last. Deburr inside the bore." % SLIT_Z0,
        "6. Beam hole Ø%.1f through the %.1f lip. Cut it 0.5 deeper than the lip so the bore breaks into it cleanly."
        % (BEAM_D, LIP),
        "7. Untoleranced dimensions ISO 2768-m: ±0.1 to 30 mm, ±0.2 to 120 mm.",
        "8. Deburr, break edges 0.2 to 0.5. As machined, Ra 3.2 unless stated. No coating.",
        "9. Screws: 4 x M4 socket head into the input plate (%s)"
        % ("x 12 on the list; row H1's thread depth decides" if n["depth"] is None or not screw_for(n["depth"])[0]
           else "x %d for the measured thread" % screw_for(n["depth"])[0]),
        "    and one M4 x 12 across the slit.",
    ]
    S.text(px, ya - 0.5, "\n".join(notes), ha="left", va="top", fontsize=6.2, linespacing=1.38, bbox=None)

    # ---- title strip ----
    state = "; ".join("%s %s" % (t, "OPEN" if o else "filled in") for t, o in (("Blank A", n["a_open"]),
                                                                              ("Blank B", n["b_open"])))
    cells = [
        (8, "MK-22b", dict(fontsize=13, fontweight="bold")),
        (36, "Material: 6061-T6511 (or 6061-T651)\nStock: 3-1/2 in. square bar (88.9), sawn 40 long\n"
             "Mass %.0f g" % (solid.Volume() * DENSITY), {}),
        (100, "Finish: deburr, as machined\nGeneral tolerance: ISO 2768-m\nScale 1:1, mm, third angle", {}),
        (150, "State: %s\nSTEP: MK-22b.step, same numbers (shop/mk-22b/mk22b.py)\n"
              "Drawn %s by script from the solid; not checked by a person" % (state, today), {}),
    ]
    for x, s, kw in cells:
        kw.setdefault("fontsize", 6.3)
        S.text(x, 15.5, s, ha="left", va="center", linespacing=1.35, bbox=None,
               **dict(kw, color=RED if s.startswith("State") and (n["a_open"] or n["b_open"]) else "k"))
    for x in (33, 97, 147):
        S.line(x, 6, x, 25, lw=0.5)

    S.fig.savefig(path, metadata={"Title": "MK-22b collimator adapter", "Creator": "shop/mk-22b/mk22b.py",
                                  "CreationDate": None})
    plt.close(S.fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--a", type=float, help="try a Blank A value without editing the file")
    ap.add_argument("--b", type=float, nargs=3, metavar=("X", "Y", "DEPTH"), help="try Blank B values without editing")
    ap.add_argument("--out", default=str(HERE), help="folder to write to (default: beside this file)")
    args = ap.parse_args()
    a = BLANK_A if args.a is None else args.a
    b = BLANK_B if args.b is None else tuple(args.b)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    n = resolve(a, b)
    solid = build(n)
    today = datetime.date.today().isoformat()

    name = "MK-22b collimator adapter, bore %.2f (%s), holes A %.2f x %.2f (%s)" % (
        n["bore"], "PLACEHOLDER, Blank A open" if n["a_open"] else "Blank A = %.2f" % n["barrel"], n["sx"], n["sy"],
        "PLACEHOLDER, Blank B open" if n["b_open"] else "Blank B filled in")
    write_step(solid, out / "MK-22b.step", name)
    draw(solid, n, out / "MK-22b.pdf", today)

    back = measure(cq.importers.importStep(str(out / "MK-22b.step")).val())
    m = measure(solid)
    want = dict(bbox=[-FLANGE / 2, FLANGE / 2, -FLANGE / 2, FLANGE / 2, 0.0, HEIGHT],
                bore="D%.3f along z" % n["bore"],
                holes_a=sorted([(n["sx"] / 2, 0.0), (-n["sx"] / 2, 0.0), (0.0, n["sy"] / 2), (0.0, -n["sy"] / 2)]))
    ok = (back["bbox"] == want["bbox"] and want["bore"] in back["cylinders"]
          and [tuple(p) for p in back["cylinders"].get("D%.3f along z" % HOLE_A_D, [])] == want["holes_a"]
          and abs(back["volume_mm3"] - m["volume_mm3"]) < 0.5)
    pdf = (out / "MK-22b.pdf").read_bytes()
    checks = dict(
        made_by="shop/mk-22b/mk22b.py", date=today,
        blanks=dict(A="open" if n["a_open"] else n["barrel"], B="open" if n["b_open"] else [n["sx"], n["sy"], n["depth"]]),
        numbers_used=dict(barrel_mm=n["barrel"], bore_mm=n["bore"], bore_tolerance_mm=list(BORE_TOL),
                          holes_a_spacing_mm=[n["sx"], n["sy"]], placeholders=[k for k, o in (
                              ("bore", n["a_open"]), ("holes A", n["b_open"])) if o]),
        step=dict(file="MK-22b.step", bytes=(out / "MK-22b.step").stat().st_size, read_back=back,
                  matches_the_drawing=ok, mass_g=round(m["volume_mm3"] * DENSITY, 1)),
        drawing=dict(file="MK-22b.pdf", pages=pdf.count(b"/Type /Page") - pdf.count(b"/Type /Pages"), bytes=len(pdf)),
        stock=dict(bar_mm=88.9, sawn_mm=40.0, over_the_flange_a_side_mm=round((88.9 - FLANGE) / 2, 2),
                   to_face_each_end_mm=(40.0 - HEIGHT) / 2,
                   on_the_jan4_list="line L042: 2 in. (50.8 mm), one blank",
                   asked_for="4 in. (101.6 mm): two 40 mm blanks and 21.6 mm for the saw cut and squaring"),
        setup_c_holder_P04=holder_check(solid),
        bore_stop_O8=dict(rough_no_larger_than_mm=ROUGH_BORE_MAX, photo_band_mm=list(PHOTO_BAND_A),
                          finish_to="row L8's largest reading + %.2f, +%.2f/0" % (BORE_OVER, BORE_TOL[0]),
                          clamp=clamp_check(n)),
        same_piece_as_the_fab_pack=fab_check(solid) if n["a_open"] and n["b_open"] else "skipped: a blank is filled in",
    )
    (out / "checks.json").write_text(json.dumps(checks, indent=1) + "\n")
    print("MK-22b.step  %d bytes, read back %s, bbox %s" % (checks["step"]["bytes"], "OK" if ok else "DIFFERS", back["bbox"]))
    print("MK-22b.pdf   %d page(s)" % checks["drawing"]["pages"])
    print("blanks: A %s, B %s; bore %.2f, holes A %.2f x %.2f" % (
        "open" if n["a_open"] else n["barrel"], "open" if n["b_open"] else list(b), n["bore"], n["sx"], n["sy"]))
    if not ok or checks["drawing"]["pages"] != 1:
        sys.exit("check failed: see checks.json")


if __name__ == "__main__":
    main()
