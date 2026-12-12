"""Flat (laser-cut, bent, stacked) versions of 26 of FT-1's made pieces, worker A (#294, 2026-12-11).

Every machined piece in fab/parts.py is rebuilt here, where it can be, as sheet or plate that OSH Cut (first choice) or
SendCutSend cuts, taps, countersinks and bends in days: counterbores become countersinks for ISO 10642 flat heads, edge
taps become T-nut slots (a slot from the edge and a window for a DIN 557 square nut), pockets become a through-cut in a
thin plate of a stack. Pieces that keep a sealing face, a window or lens seat, a C-mount thread or a clamp bore stay
machined, in their simplest version. Each flat layer is built in the machined piece's part frame, so the fit check is a
boolean against parts.py's solid.

    /tmp/venv/bin/python desktop-lpbf/fast-track/flat/flat_a.py      # builds, checks containment, writes flat/out/

Outputs: out/dxf/<pid>.dxf (flat pattern, 1:1 mm; cut geometry on layer 0, bend lines on BEND), out/step/<pid>.step (as
made, part frame), out/step-machined/<pid>.step (pieces that stay machined), out/flat_a.json, out/flat_a.md (written by
hand from the json). world_parts(state, bed) places the flat parts that are not contained in their machined piece in
ft_model's world frame, keyed by the ft_model Part's *name* (ft_model's pids are "MK-09" for six parts), so the lead can
swap them into M.build() and re-run ft_checks. Importing this module builds nothing and writes nothing.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(FT / "fab"))

import cadquery as cq  # noqa: E402
import numpy as np  # noqa: E402

import ft_model as M  # noqa: E402
import parts as PT  # noqa: E402

IN = 25.4
P = PT.P
FR = PT.FR
V = cq.Vector
box, cyl, rbox, ring = PT.box, PT.cyl, PT.rbox, PT.ring

# --------------------------------------------------------------------------------------------------------------------
# vendor tables (read 2026-12-11; OSH Cut's catalog from its public API, /tmp/osh-api/materials.json)
# --------------------------------------------------------------------------------------------------------------------
OSH_TAP = {"M3": 2.5, "M4": 3.3, "M5": 4.2, "M6": 5.0}             # ISO tap drills (OSH Cut: check its taps list)
SCS_TAP = {"M3": 2.60, "M4": 3.41, "M5": 4.32, "M6": 5.16}         # SendCutSend's tap-drill sizes to draw
SCS_CSK = {"M3": 3.18, "M4": 4.04, "M5": 5.00, "M6": 6.35}         # SendCutSend's countersink minor holes
CLEAR = dict(PT.T.CLEAR)                                           # ISO 273 medium: M3 3.4, M4 4.5, M5 5.5, M6 6.6
CSK_D = {"M3": 6.9, "M4": 9.2, "M5": 11.4, "M6": 13.4, "4-40": 5.8}  # countersink diameter at the face
CSK_ANG = {"4-40": 82.0}                                           # inch screws 82 deg, metric 90 deg
NUT = {"M5": (8.0, 4.0), "M4": (7.0, 3.2)}                         # DIN 557 square nut: width s, height m
OSH_K = {"5052": 0.40, "304": 0.45}                                # OSH Cut catalog k-factors

MAT = {"6061": "Aluminum 6061 T6", "5052": "Aluminum 5052 H32", "304": "Stainless Steel 304, #2B finish",
       "304-1": "Stainless Steel 304, #1 finish", "MIC6": "Aluminum MIC-6 cast plate (SendCutSend)"}
# OSH Cut's per-sheet rules (catalog, read 2026-12-11), in.: min hole, recommended min hole, recommended min wall, tapping,
# countersinking, bending allowed, max part x, y
OSH_RULES = {
    ('304', 0.036): (0.01, 0.02, 0.02, 0, 0, 1, 119, 47),
    ('5052', 0.032): (0.01, 0.02, 0.02, 1, 0, 1, 119, 47),
    ('5052', 0.08): (0.02, 0.04, 0.0267, 1, 1, 1, 119, 59),
    ('5052', 0.125): (0.03125, 0.0625, 0.0417, 1, 1, 1, 119, 59),
    ('5052', 0.188): (0.047, 0.094, 0.0627, 1, 1, 1, 119, 59),
    ('6061', 0.032): (0.01575, 0.0315, 0.021, 0, 0, 0, 119, 47),
    ('6061', 0.05): (0.01575, 0.0315, 0.021, 1, 0, 0, 119, 47),
    ('6061', 0.063): (0.01575, 0.0315, 0.021, 1, 1, 0, 119, 47),
    ('6061', 0.125): (0.03125, 0.0625, 0.0417, 1, 1, 0, 119, 47),
    ('6061', 0.188): (0.047, 0.094, 0.0627, 1, 1, 0, 119, 47),
    ('6061', 0.25): (0.0625, 0.125, 0.0833, 1, 1, 0, 119, 47),
    ('6061', 0.375): (0.09375, 0.1875, 0.125, 1, 1, 0, 119, 47),
    ('6061', 0.5): (0.125, 0.25, 0.1667, 1, 1, 0, 119, 47),
    ('6061', 0.75): (0.1875, 0.375, 0.25, 1, 1, 0, 119, 47),
}
# thickness tolerances (in.) from OSH Cut's catalog; MIC-6 from SendCutSend (+-0.005)
TOL_IN = {("6061", 0.032): "+-0.005", ("5052", 0.032): "+-0.003", ("6061", 0.05): "+-0.007",
          ("6061", 0.063): "+-0.007", ("5052", 0.08): "+-0.007", ("304", 0.036): "+-0.003",
          ("6061", 0.125): "+0.008/-0.005", ("5052", 0.125): "+-0.007", ("6061", 0.188): "+-0.01",
          ("5052", 0.188): "+-0.01", ("6061", 0.25): "+-0.01", ("6061", 0.375): "+-0.017",
          ("6061", 0.5): "+-0.02", ("6061", 0.75): "+0.045/-0.02", ("MIC6", 0.375): "+-0.005"}


# --------------------------------------------------------------------------------------------------------------------
# geometry helpers
# --------------------------------------------------------------------------------------------------------------------
def xform(shape, R, t):
    """shape in a frame whose axes are R's columns, origin t (rows of R: target x, y, z in source coordinates);
    handles a mirrored frame (det -1) by mirroring about z = 0 first"""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.gp import gp_Trsf
    R = np.array(R, float)
    if np.linalg.det(R) < 0:
        shape = shape.mirror("XY")
        R = R @ np.diag([1.0, 1.0, -1.0])
    tr = gp_Trsf()
    tr.SetValues(*R[0], float(t[0]), *R[1], float(t[1]), *R[2], float(t[2]))
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())


ID3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def fuse(shapes):
    shapes = [s for s in shapes if s is not None]
    if not shapes:
        return None
    out = shapes[0]
    for s in shapes[1:]:
        out = out.fuse(s)
    return out.clean()


def vol(s):
    return 0.0 if s is None else s.Volume()


# --------------------------------------------------------------------------------------------------------------------
# a flat layer: one laser-cut (and maybe bent) part
# --------------------------------------------------------------------------------------------------------------------
class Layer:
    def __init__(self, pid, parent, name, *, mat, t_in, qty=1, vendor="OSH Cut", spare=False, process="laser cut"):
        self.pid, self.parent, self.name = pid, parent, name
        self.mat, self.t_in, self.t = mat, t_in, t_in * IN
        self.qty, self.vendor, self.spare, self.process = qty, vendor, spare, process
        self.base = None          # sheet frame: outline and non-round cut-outs, z 0..t
        self.holes = []           # round holes in the sheet frame
        self.R, self.o = ID3, (0.0, 0.0, 0.0)     # sheet frame -> part frame
        self.bent = None          # bent parts: the 3D part as made, part frame (holes cut)
        self.bend_lines = []      # sheet frame: ((u0, v0), (u1, v1))
        self.bends = []           # records
        self.hardware = {}
        self.dfm = []
        self.sheet_step = False   # True: write the STEP in the sheet frame (blanks), not the part frame
        self.extra = []           # bought parts that go with it (part frame): containment and world only, not exported

    # holes: kind tap | clear | csk | plain; face top | bot (sheet frame +z / -z) for the countersink
    def hole(self, x, y, kind, size, face="top", d=None):
        self.holes.append(dict(x=float(x), y=float(y), kind=kind, size=size, face=face, d=d))

    def cut_d(self, h):
        k, s = h["kind"], h["size"]
        scs = self.vendor == "SendCutSend"
        if k == "tap":
            return (SCS_TAP if scs else OSH_TAP)[s]
        if k == "clear":
            return CLEAR[s]
        if k == "csk":
            return 2.95 if s == "4-40" else (SCS_CSK[s] if scs else CLEAR[s])
        return float(h["d"])

    def cut_solid(self):
        """what the laser cuts: outline, cut-outs, every hole at its cut size (no countersinks)"""
        s = self.base
        for h in self.holes:
            s = s.cut(cyl(self.cut_d(h) / 2, -1.0, self.t + 1.0, h["x"], h["y"]))
        return s

    def made_solid(self):
        """sheet frame, as delivered: the cut part plus the countersinks"""
        s = self.cut_solid()
        for h in self.holes:
            if h["kind"] != "csk":
                continue
            D = CSK_D[h["size"]]
            a = math.radians(CSK_ANG.get(h["size"], 90.0) / 2)
            hgt = D / 2 / math.tan(a) + 1.0
            r0 = D / 2 + math.tan(a) * 1.0
            if h["face"] == "top":
                c = cq.Solid.makeCone(r0, 0.0, hgt, V(h["x"], h["y"], self.t + 1.0), V(0, 0, -1))
            else:
                c = cq.Solid.makeCone(r0, 0.0, hgt, V(h["x"], h["y"], -1.0), V(0, 0, 1))
            s = s.cut(c)
        return s

    def part_solid(self):
        return self.bent if self.bent is not None else xform(self.made_solid(), self.R, self.o)

    def counts(self):
        taps, csk = {}, {}
        for h in self.holes:
            if h["kind"] == "tap":
                taps[h["size"]] = taps.get(h["size"], 0) + 1
            if h["kind"] == "csk":
                k = "%s (%s)" % (h["size"], h["face"])
                csk[k] = csk.get(k, 0) + 1
        return taps, csk

    def record(self):
        cs = self.cut_solid()
        bb = cs.BoundingBox()
        taps, csk = self.counts()
        mat = MAT["MIC6"] if self.mat == "MIC6" else MAT[self.mat]
        errs, notes = dfm_check(self)
        return dict(pid=self.pid, name=self.name, process=self.process, vendor_first=self.vendor, material=mat,
                    thickness_in=self.t_in, thickness_mm=round(self.t, 3),
                    thickness_tol_in=TOL_IN.get((self.mat, self.t_in), "see catalog"), qty=self.qty,
                    spare=self.spare, bends=self.bends, taps=taps, csk=csk, hardware=self.hardware,
                    flat_size_mm=[round(bb.xmax - bb.xmin, 1), round(bb.ymax - bb.ymin, 1)],
                    dxf="out/dxf/%s.dxf" % self.pid, step="out/step/%s.step" % self.pid, dfm_notes=self.dfm,
                    osh_check=dict(errors=errs, notes=notes))


def dfm_check(L):
    """the layer against OSH Cut's catalog rules: hole sizes, walls (hole to edge, hole to hole), taps, countersinks,
    bends, size. Returns (errors, notes)"""
    from shapely.geometry import Point, Polygon
    errs, notes = [], []
    r = OSH_RULES.get((L.mat, L.t_in))
    if r is None:
        return ["no OSH Cut rule row for %s %.3f in." % (L.mat, L.t_in)], notes
    mh, rh, rw, tap, csk, bend, mx, my = r
    mh, rh, rw = mh * IN, rh * IN, rw * IN
    if L.bends and not bend:
        errs.append("bending not allowed on this sheet")
    small = []
    for h in L.holes:
        d = L.cut_d(h)
        if d < mh - 1e-6:
            errs.append("hole %.2f under the %.2f minimum" % (d, mh))
        elif d < rh - 1e-6:
            small.append(d)
        if h["kind"] == "tap" and not tap:
            errs.append("tapping not allowed")
        if h["kind"] == "csk" and not csk:
            errs.append("countersinking not allowed")
    if small:
        notes.append("%d holes (%s mm) under OSH Cut's recommended %.2f but over its %.2f minimum"
                     % (len(small), "/".join(sorted({"%.1f" % d for d in small})), rh, mh))
    # one part per file: one solid, one outer contour (OSH Cut reads extra contours as extra parts)
    n_sol = len(cq.Workplane("XY").add(L.cut_solid()).solids().vals())
    n_fc = len(cq.Workplane("XY").add(L.base).faces("<Z").vals())
    if n_sol != 1 or n_fc != 1:
        errs.append("%d separate pieces (%d outer contours) in one file" % (n_sol, n_fc))
    if L.bent is not None and len(cq.Workplane("XY").add(L.bent).solids().vals()) != 1:
        errs.append("the bent STEP is not one solid")
    # walls, from the cut outline (bottom face of the base) and the round holes
    fc = cq.Workplane("XY").add(L.base).faces("<Z").vals()[0]
    ws = [fc.outerWire()] + list(fc.innerWires())
    rings = [[(p.x, p.y) for p in w.positions(list(np.linspace(0, 1, 721)))] for w in ws]
    outer = Polygon(rings[0])
    inner = [Polygon(q) for q in rings[1:]]
    gaps = []
    for i, h in enumerate(L.holes):
        c, rr = Point(h["x"], h["y"]), L.cut_d(h) / 2
        if h["kind"] == "csk":
            rr = CSK_D[h["size"]] / 2 if (h["face"] in ("top", "bot")) else rr
        gaps.append(outer.exterior.distance(c) - rr)
        gaps += [q.exterior.distance(c) - rr for q in inner]
        for h2 in L.holes[i + 1:]:
            gaps.append(c.distance(Point(h2["x"], h2["y"])) - rr - L.cut_d(h2) / 2)
    if gaps:
        g = min(gaps)
        (errs if g < 0 else notes).append("least wall at a hole %.2f mm (OSH Cut recommends >= %.2f; countersinks "
                                          "counted at their face diameter)" % (g, rw))
    bb = L.cut_solid().BoundingBox()
    if max(bb.xlen, bb.ylen) > mx * IN or min(bb.xlen, bb.ylen) > my * IN:
        errs.append("larger than OSH Cut's %g x %g in. sheet" % (mx, my))
    return errs, notes


def plate_layer(pid, parent, name, outline, *, mat, t_in, z0=0.0, **kw):
    """a plate whose sheet frame is the part frame shifted to z0 (its underside)"""
    L = Layer(pid, parent, name, mat=mat, t_in=t_in, **kw)
    L.base = outline(L.t)
    L.o = (0.0, 0.0, z0)
    return L


def holes_from(L, pc, ids, kind_map=None, shift=(0.0, 0.0)):
    """copy rows of a machined piece's hole table (axis +-z) to a layer: cbore -> csk on the same face"""
    km = {"tap": "tap", "clear": "clear", "cbore": "csk", "csk": "csk", "plain": "plain"}
    km.update(kind_map or {})
    for r in pc.holes:
        if r["id"] not in ids:
            continue
        k = km[r["kind"]]
        face = "top" if r["axis"] == "-z" else "bot"
        for p in r["pts"]:
            try:
                dd = float(r["size"]) if k == "plain" else None
            except ValueError:
                dd = None
            L.hole(p[0] + shift[0], p[1] + shift[1], k, r["size"], face=face, d=dd)


def tnut_slot(x, y_edge, direction, *, size="M5", depth=16.0, nut_at=9.0):
    """2D cut-out (an extruded solid, z -1..60) for a T-nut joint in a plate's edge: a clearance slot from the edge
    (y_edge, running in 'direction' = -1 or +1 along y) and a window for a DIN 557 square nut centered nut_at from the
    edge. x across the slot."""
    w = CLEAR[size]
    s, m = NUT[size]
    y1 = y_edge + direction * depth
    slot = box(x - w / 2, x + w / 2, min(y_edge, y1) - (1.0 if direction > 0 else 0.0),
               max(y_edge, y1) + (1.0 if direction < 0 else 0.0), -1.0, 60.0)
    yc = y_edge + direction * nut_at
    win = box(x - (s + 0.4) / 2, x + (s + 0.4) / 2, yc - (m + 0.4) / 2, yc + (m + 0.4) / 2, -1.0, 60.0)
    return slot.fuse(win)


# --------------------------------------------------------------------------------------------------------------------
# bent parts
# --------------------------------------------------------------------------------------------------------------------
def bend_allow(t, r, k, deg=90.0):
    return math.radians(deg) * (r + k * t)


# --------------------------------------------------------------------------------------------------------------------
# the machined pieces (parts.py), built once
# --------------------------------------------------------------------------------------------------------------------
_PCS = {}


def machined():
    if not _PCS:
        pcs = [PT.mk01(), PT.mk09_plate(), PT.mk09_angles(), PT.mk09_topflange(), PT.mk09_gussets(),
               PT.mk09_farplate(), *PT.mk18(), PT.mk22_cage(), PT.mk22_saddle(), *PT.mk02_box(), PT.mk10_tube("long"),
               PT.mk10_collar("box"), PT.mk15_plate(), PT.mk15_riser(), PT.mk15_clamp(), PT.mk19_ring(),
               *PT.mk20_parts(), PT.mk12("box"), PT.mk17_bracket(), PT.mk07()]
        _PCS.update({pc.pid: pc for pc in pcs})
    return _PCS


# --------------------------------------------------------------------------------------------------------------------
# the flat designs, one function per machined piece: returns a list of Layers (part frame of that piece)
# --------------------------------------------------------------------------------------------------------------------
T_A = 0.5 * IN                     # MK-09a, MK-09d: 1/2 in. plate (12.7; the model's 12.0)
BRK_HY, BRK_HZ = 16.0, (8.0, 22.0)  # MK-09c's holes in its 1 in. leg (on the plate): 16 from the angle's outer corner,
                                    # side by side up the 30 mm height; the plates' bracket taps match (16 from each end)
DECK_T = 0.375 * IN
GUS_TOP = (-25.0, -40.0)               # gusset top-edge screws from the plate's outer face (parts.py -15, -40: at -15 the
                                       # slot crosses the vertical edge's slot at z 85 and cuts the corner off)
XS_TOP = (50.0, 110.0, 190.0, 260.0)   # top flange to flange plate (parts.py 40, 110, 190, 260: at 40 the slot, and parts.py's
                                       # tap, run into the front gusset's screw hole at (35.3, 85))
B_FROM_HEAD = 7.5                      # those screws 7.5 from the head face (parts.py 6.0, mid-plate): the M5 c'sink keeps
                                       # 1.8 mm to the top flange's edge


def f_mk01():
    pc = machined()["MK-01"]
    x0, x1 = PT.DECK_BOX_X
    y0, y1 = PT.YC - P["deck"][1] / 2, PT.YC + P["deck"][1] / 2

    def outline(t):
        s = rbox(x0, x1, y0, y1, 0, t, 3.0)
        cut, _ = PT.deck_cutout(t, t3=True)
        return s.cut(cut)
    L = plate_layer("MK-01", "MK-01", "Box deck plate 306 x 245, 3/8 in.", outline, mat="6061", t_in=0.375,
                    process="laser cut, tapped, countersunk")
    L.hole(0.0, 0.0, "plain", "20", d=20.0)                                  # rod hole (bore r 10)
    holes_from(L, pc, ("A", "A2", "B", "F"))
    holes_from(L, pc, ("D", "E"), kind_map={"tap": "plain"})                 # M3: cut at 2.5, tapped by hand
    for h in L.holes:
        if h["kind"] == "plain" and h["size"] == "M3":
            h["d"], h["size"] = OSH_TAP["M3"], "2.5 (M3 tap drill)"
    L.dfm += ["3/8 in. 6061-T6 at OSH Cut (9.525 +-0.43) in place of 1/2 in. 6061-T651 faced to 10.0 +-0.05. "
              "SendCutSend's 3/8 in. MIC-6 cast plate (+-0.13, flatter) was the first pick, but its 50 %-of-thickness "
              "minimum hole (4.8 mm) rules out the 19 M3 holes (tap drill 2.5, c'sink 3.4); OSH Cut cuts down to "
              "0.094 in. (2.39) in 3/8 in. 6061",
              "OSH Cut taps M3 only up to 3 x its major diameter (9 mm) deep, so the 11 M3 holes (8 for the "
              "X-LSM150B's base, 3 for the shield's foot) are cut at the 2.5 tap drill and tapped by hand; OSH Cut "
              "taps the 4 x M5 (up to 15 mm)",
              "2.5, 3.4 and 4.2 holes are under OSH Cut's recommended 0.188 in. (4.8) for 3/8 in. but over its "
              "minimum: a warning (edge quality), not an error",
              "flatness: rolled plate, not faced; check it on arrival against the 0.1 mm the stage and well blocks "
              "want (shim the stage's feet if not)",
              "the 8 standoff screws (A, A2) become M3 x 35 ISO 10642 flat heads, countersunk from below (flush on "
              "the box floor), in place of SHCS in c'bores",
              "the four Ø5.5 panel-stud holes are cut through; their two counterbores are a hand op: Ø11 x 3.5 from "
              "below for the stud's Ø10 weld base (ft_model: 3.0 tall, an estimate: measure it), Ø16 x 3.5 from above "
              "for the nut, leaving a 2.5 mm web (the machined deck's 4.5 + 3.5 in 10.0 left 2.0)"]
    return [L]


def f_mk09a():
    pc = machined()["MK-09a"]
    f = FR
    y0, y1 = f["y_f"] + f["h"], f["ry"][1] - f["h"]
    z0, z1 = f["hb"] + 5.0, f["zt"]
    Lp, Hp = y1 - y0, z1 - z0
    xi, zi = f["y_in"] - y0, f["z_in"] - z0
    xs_top = XS_TOP

    def outline(t):
        s = rbox(0, Lp, 0, Hp, 0, t, 3.0)
        for x in xs_top:                                                     # T-nut slots for the top flange
            s = s.cut(tnut_slot(x, Hp, -1))
        return s
    L = plate_layer("MK-09a", "MK-09a", "Scan-head flange plate, 1/2 in.", outline, mat="6061", t_in=0.5,
                    process="laser cut, tapped, countersunk")
    L.hole(xi, zi, "plain", "52", d=52.0)
    holes_from(L, pc, ("A", "C"))
    zb = f["z_beam"] - z0
    for x in (BRK_HY, Lp - BRK_HY):
        for dz in (-7.0, 7.0):
            L.hole(x, zb + dz, "tap", "M5")
    L.hardware = {"DIN 557 M5 square nut (top-flange T-nut slots)": 4}
    L.dfm += ["12.7 thick (the model's 12.0): the head face (z 0) stays the datum, the outer face moves 0.7 mm out; "
              "the brackets, gussets and the top flange's holes follow it",
              "head screws (A): M6 ISO 10642 flat heads, countersunk on the outer face, in place of SHCS in c'bores",
              "top edge: 4 T-nut slots (5.5 wide x 16 from the edge, an 8.4 x 4.4 window 9 mm down for a DIN 557 M5 "
              "square nut) in place of 4 x M5 x 10 tapped into the edge; M5 x 25 flat heads from the top flange. The "
              "first slot is at 50 mm from the front end, not 40: at 40 it (and parts.py's tap) meets the front "
              "gusset's screw hole at (35.3, 85)",
              "bracket taps (B): 2 per end, 16 mm from the end and 7 mm above and below the beam's center line (were "
              "10 and 25 mm from the end on the center line), for MK-09c's 1 in. leg: it clears the gusset at y "
              "-100.6 by 5 mm (parts.py's 1-1/2 in. leg overlaps it by 6.8 mm, and its holes at 14.8 / 29.8 from its "
              "corner never met the plate's 10 / 25)",
              "1/2 in. 6061 at OSH Cut is +-0.51 mm thick"]
    return [L]


def mk09c_angle():
    """MK-09c from bought 6061 unequal angle 1-1/2 x 1 x 3/16 in., sawn 30 long: leg B (38.1) on the beam, leg A (25.4)
    on the plate, 3 holes on the drill press. Part frame as parts.py's (leg A in x 0..t, leg B in y 0..t)"""
    t, a, b, hgt = 4.76, 38.1, 25.4, 30.0           # parts.py's 4.76 for 3/16 in.
    s = box(0, t, 0, b, 0, hgt).fuse(box(0, a, 0, t, 0, hgt)).clean()
    for z in BRK_HZ:
        s = s.cut(cq.Solid.makeCylinder(CLEAR["M5"] / 2, t + 2, V(-1, BRK_HY, z), V(1, 0, 0)))
    s = s.cut(cq.Solid.makeCylinder(CLEAR["M6"] / 2, t + 2, V(22.0, -1, hgt / 2), V(0, 1, 0)))
    return s


def f_mk09d():
    pc = machined()["MK-09d"]
    f = FR
    x0, x1 = f["fl_x0"] - P["head_flange"], f["fl_x1"]
    y0, y1 = f["y_f"] - f["h"], f["ry"][1] + f["h"]
    L = plate_layer("MK-09d", "MK-09d", "Head-plate top flange, 1/2 in.", lambda t: rbox(x0, x1, y0, y1, 0, t, 3.0),
                    mat="6061", t_in=0.5, process="laser cut, countersunk")
    dx_gus = -(T_A - 12.0)                 # the gussets move -0.7 in x with the plate's outer face
    yp0 = f["y_f"] + f["h"]
    for r in pc.holes:
        if r["id"] != "A":
            continue
        for p in r["pts"]:
            L.hole(p[0], p[1], "csk", r["size"], face="top")
    for gx in GUS_TOP:
        for gy in PT.GUSSET_Y:
            L.hole(f["fl_x0"] + dx_gus + gx, gy, "csk", "M5", face="top")
    for x in XS_TOP:
        L.hole(f["fl_x1"] - B_FROM_HEAD, yp0 + x, "csk", "M5", face="top")
    L.dfm += ["12.7 thick (the model's 12.0), on the beams' tops: its top face is 0.7 mm higher",
              "all 14 screws become ISO 10642 flat heads, countersunk on top (M6 x 25 into the beams' T-nuts, M5 x 25 "
              "into the plate's and gussets' T-nut slots)",
              "the 6 gusset holes sit 25 and 40 mm out from the 12.7 flange plate (parts.py 15 and 40 from the 12.0 "
              "plate); the 4 plate holes sit 7.5 mm from the "
              "head face (were mid-plate, 6.0: a Ø11.4 c'sink there would leave 0.65 mm to the edge; now 1.8), and "
              "the first is 50 mm from the plate's front end (was 40)"]
    return [L]


def f_mk09e():
    f = FR
    H = f["zt"] - (f["hb"] + 5.0)
    W = P["head_gusset_w"]                     # #364: the gussets stay 55 wide; the flange grew to 83
    tt = 0.375 * IN

    def outline(t):
        tri = cq.Workplane("XY").polyline([(0.0, 0.0), (0.0, H), (-W, H)]).close().extrude(t).val()
        for zz in PT.GUSSET_Z:                                               # slots in the vertical edge (u = 0)
            tri = tri.cut(xform(tnut_slot(zz, 0.0, -1), ((0, 1, 0), (1, 0, 0), (0, 0, 1)), (0, 0, 0)))
        for xx in GUS_TOP:                                                   # slots in the top edge (v = H)
            tri = tri.cut(tnut_slot(xx, H, -1))
        return tri
    L = Layer("MK-09e", "MK-09e", "Head-plate gusset, 3/8 in. (3)", mat="6061", t_in=0.375, qty=3,
              process="laser cut")
    L.base = outline(tt)
    # sheet (u, v, w) -> part (x = u - 0.7, y = t/2 - w, z = v): the gussets follow the 12.7 flange plate's outer face
    L.R = ((1, 0, 0), (0, 0, -1), (0, 1, 0))
    L.o = (-(T_A - 12.0), tt / 2, 0.0)
    L.hardware = {"DIN 557 M5 square nut (T-nut slots)": 4}
    L.dfm += ["3/8 in. (9.53) in place of 5/16 in. (7.94, not an OSH Cut stock): 20 % stiffer in its plane; 0.8 mm "
              "wider each side than the machined gusset",
              "the 4 edge taps become T-nut slots (5.5 x 16, 8.4 x 4.4 nut window 9 mm in): 2 in the vertical edge for "
              "M5 x 25 flat heads from the flange plate, 2 in the top edge for M5 x 25 flat heads from the top flange; "
              "the 8 mm DIN 557 nut sits inside the 9.53 plate",
              "the top-edge screws sit 25 and 40 mm from the vertical edge (parts.py 15 and 40): at 15 the top slot "
              "would cross the vertical edge's slot at z 85 and cut the corner off",
              "placed 0.7 mm further out (-x) than the model's, on the 12.7 flange plate's outer face"]
    return [L]


def f_mk09f():
    pc = machined()["MK-09f"]
    f = FR
    y0, y1 = f["y_f"] + f["h"], f["ry"][1] - f["h"]
    Lp, Hp = y1 - y0, 120.0
    L = plate_layer("MK-09f", "MK-09f", "Head far-side support plate, 3/8 in.", lambda t: rbox(0, Lp, 0, Hp, 0, t, 3.0),
                    mat="6061", t_in=0.375, process="laser cut, tapped, countersunk")
    holes_from(L, pc, ("A",))
    zb = f["z_beam"] - (f["hb"] + 5.0)
    for x in (BRK_HY, Lp - BRK_HY):
        for dz in (-7.0, 7.0):
            L.hole(x, zb + dz, "tap", "M5")
    L.dfm += ["3/8 in. (9.53) in place of 10.0: 5 % less in-plane stiffness, 14 % less in bending; the head face (z 0) "
              "stays, the outer face moves 0.48 mm in, and the far brackets with it",
              "head screws (A, a pattern estimate): M5 flat heads, countersunk on the outer face",
              "bracket taps 2 per end, 16 from the end, 7 above and below the beam's center line, as MK-09a"]
    return [L]


def f_mk18a():
    """the target stand as a 1/4 in. top plate on four bought M5 x 45 hex standoffs (the bent C-channel collided with
    OSH Cut's press brake)"""
    pc = machined()["MK-18a"]
    h = pc.solid.BoundingBox().zmax
    tt = 0.25 * IN
    L = plate_layer("MK-18a", "MK-18a", "Guide-laser target stand top plate, 1/4 in. (on 4 bought M5 standoffs)",
                    lambda t: rbox(-30, 30, -30, 30, 0, t, 3.0), mat="6061", t_in=0.25, z0=h - tt,
                    process="laser cut, tapped, countersunk")
    for sx in (-1, 1):
        for sy in (-1, 1):
            L.hole(sx * 12.5, sy * 12.5, "csk", "M5", face="top")
            L.hole(sx * 24.0, sy * 24.0, "tap", "M3")
    L.hardware = {"M5 x 45 hex standoff, aluminum, 8 mm AF, male-female (bought; male end into the deck's gland taps)": 4,
                  "M5 x 10 ISO 10642 flat head (plate to standoff)": 4}
    L.extra = [cq.Workplane("XY").polygon(6, 8.0 / math.cos(math.pi / 6)).extrude(h - tt).val().translate(
        V(sx * 12.5, sy * 12.5, 0)) for sx in (-1, 1) for sy in (-1, 1)]
    L.dfm += ["a 1/4 in. plate on four bought M5 x 45 male-female hex standoffs, their male ends in the deck's M5 "
              "gland taps, replaces the stand milled from 2-1/2 in. bar; the first flat version, a C-channel bent from "
              "1/8 in. 5052, collided with OSH Cut's press brake and had its M3 taps in the bends' keep-out",
              "top at 45.0 + 6.35 = 51.35 (the machined stand %.2f +-0.05): measure the stack on the deck and shim "
              "under the standoffs (0.1 mm shim washers) if the S1 check needs the +-0.05" % h,
              "the target's 4 x M3 taps at (+-24, +-24) as before (M3 in 1/4 in.: 6.35 deep, OSH Cut taps to 9); the "
              "M5 flat heads sit flush under the target plate",
              "the deck's 3/8 in. plate lowers the stand with everything else on the deck, the powder plane included"]
    return [L]


def f_mk18b():
    L = plate_layer("MK-18b", "MK-18b", "Target plate 80 x 80 x 1/8 in.", lambda tt: box(-40, 40, -40, 40, 0, tt),
                    mat="6061", t_in=0.125, qty=2, process="laser cut, countersunk")
    for sx in (-1, 1):
        for sy in (-1, 1):
            L.hole(sx * 24.0, sy * 24.0, "csk", "M3", face="top")
    L.dfm += ["already sheet: OSH Cut countersinks the 4 holes (1/8 in. 6061 allows it), so the hand countersinking "
              "goes", "black anodise outside, as before"]
    return [L]


def f_mk22a():
    L = plate_layer("MK-22a", "MK-22a", "Coaxial branch adapter plate, 3/16 in. (SM1 cage plate bought)",
                    lambda t: rbox(-30, 30, -30, 30, 0, t, 3.0), mat="6061", t_in=0.188,
                    process="laser cut, countersunk")
    L.hole(0.0, 0.0, "plain", "27", d=27.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            L.hole(sx * 15.0, sy * 15.0, "csk", "4-40", face="bot")       # ER rods' tapped ends, from the block face
            L.hole(sx * 22.0, sy * 22.0, "csk", "M4", face="top")         # to the mirror block, from the outer face
    L.hardware = {"Thorlabs CP33/M class SM1-threaded 30 mm cage plate (bought)": 1,
                  "Thorlabs ER-series Ø6 cage rods, 4-40 tapped end (bought)": 4,
                  "4-40 x 1/4 in. flat-head screw": 4}
    L.dfm += ["the SM1 thread (1.035-40) is not a tap OSH Cut or SendCutSend cut: the photodiode screws into a bought "
              "SM1-threaded cage plate on the 4 cage rods instead of into this plate",
              "the cage rods are held by 4-40 flat heads from the block face (82 deg c'sinks; OSH Cut taps 6-32 and up, "
              "not 4-40), not bonded or set-screwed; the 4 x M4 to the mirror block become flat heads (pattern est.)",
              "3/16 in. (4.76) in place of 8.0: the plate no longer carries the thread"]
    return [L]


def f_mk02b():
    W3 = P["win_t3"]
    ro = W3["ring_or"]
    wd, wt = W3["window"]
    rs = wd / 2 + 0.25
    fl_ir = W3["flange_ir"]
    sp_r, sp_h = W3["spigot_lo"]
    sx, sy = PT.TXB - PT.WX, PT.TYB - PT.WY
    t1, t2, t3 = 0.032 * IN, 0.188 * IN, 0.125 * IN
    bolts = [PT.polar(PT.STK_R, 45 * k) for k in range(8)]
    a = plate_layer("MK-02b-1", "MK-02b", "Window flange spacer (the 0.7 recess as a through-cut)",
                    lambda t: ring(ro, rs, 0, t), mat="5052", t_in=0.032, process="laser cut")
    for x, y in bolts:
        a.hole(x, y, "clear", "M3")
    b = plate_layer("MK-02b-2", "MK-02b", "Window flange plate, Ø88 bore about the tube",
                    lambda t: cyl(ro, 0, t).cut(cyl(fl_ir, -1, t + 1, sx, sy)), mat="6061", t_in=0.188, z0=t1,
                    process="laser cut, countersunk")
    for x, y in bolts:
        b.hole(x, y, "csk", "M3", face="top")
    c = plate_layer("MK-02b-3", "MK-02b", "Beam-tube spigot ring Ø91 x Ø88 (bonded on)",
                    lambda t: ring(sp_r, fl_ir, 0, t, sx, sy), mat="6061", t_in=0.125, z0=t1 + t2, process="laser cut")
    a.dfm += ["0.032 in. 5052 (0.81 +-0.08) for the machined 0.70 recess: the two 0.8 mm FKM gaskets go from 1.6 to "
              "1.31 mm (18 % squeeze, was 25 %); 0.024 in. 304 (0.61) would give 31 %"]
    b.dfm += ["3/16 in. (4.76) in place of 6.0: with the spacer the flange's top is at %.2f (was 6.0); the 8 M3 flat "
              "heads sit flush in it" % (t1 + t2)]
    c.dfm += ["1.5 mm wall in 1/8 in. plate (OSH Cut min wall t/3 = 1.06); bonded to the flange plate about its Ø88 "
              "bore (structural epoxy); spigot 3.18 tall (was 3.0) under the tube's 3.5 counterbore",
              "the tube sits on the flange plate's top, %.2f mm lower than on the machined flange: its upper end keeps "
              "%.1f mm of the collar's 3 mm spigot (or turn the tube %.1f longer)" % (6.0 - t1 - t2,
                                                                                    3.0 - (6.0 - t1 - t2),
                                                                                    6.0 - t1 - t2)]
    _ = (sp_h, t3)
    return [a, b, c]


def f_mk02c():
    pc = machined()["MK-02c"]
    W3 = P["win_t3"]
    tt = 0.25 * IN
    L = plate_layer("MK-02c", "MK-02c", "Inner clamp ring Ø120, 1/4 in.", lambda t: ring(W3["ring_or"], W3["ring_ir"], 0, t),
                    mat="6061", t_in=0.25, z0=6.0 - tt, process="laser cut, tapped")
    holes_from(L, pc, ("A", "B"))
    L.dfm += ["1/4 in. (6.35) in place of 6.0: its top stays on the door, so it reaches 0.35 mm lower and the holder "
              "hangs from there; 8 x M3 and 4 x M4 tapped through by OSH Cut"]
    return [L]


def slide_dz():
    """how much higher the slide sits on the flat holder than on the machined one"""
    hz = _holder_z()
    return hz["zs0"] - 4.4


def _holder_z():
    """the flat holder stack in the holder's part frame (z 0 = the machined holder's bottom, world cs_z - 4.4)"""
    roof_in = PT.L_BOX["roof_in"]
    z_ring_bot = (roof_in - 0.25 * IN) - (P["cs_z"] - 4.4)
    tc, ts, tb = 0.375 * IN, 0.063 * IN, 0.188 * IN
    zc0 = z_ring_bot - tc
    zs0 = zc0 - ts
    zb0 = zs0 - tb
    return dict(zb0=zb0, zs0=zs0, zc0=zc0, ztop=z_ring_bot, tb=tb, ts=ts, tc=tc)


def f_mk02d():
    W3 = P["win_t3"]
    cs_ri = W3["cs_id"] / 2
    sl_d, sl_t = W3["slide"]
    pr_ = sl_d / 2 + 0.3
    ho = 60.0
    hz = _holder_z()
    hp = [(PT.HOLD_R * math.cos(math.radians(a)), PT.HOLD_R * math.sin(math.radians(a))) for a in PT.HOLD_A]
    base = plate_layer("MK-02d-1", "MK-02d", "Cover-slide holder base, 3/16 in.", lambda t: ring(ho, cs_ri, 0, t),
                       mat="6061", t_in=0.188, z0=hz["zb0"], process="laser cut")

    def spacer(t):
        s = cyl(ho, 0, t).cut(cyl(pr_, -1, t + 1)).cut(box(0, ho + 5, -pr_, pr_, -1, t + 1))
        return s.cut(box(25.0, ho + 5, -ho - 5, ho + 5, -1, t + 1))          # trims the arms' knife edges
    sp = plate_layer("MK-02d-2", "MK-02d", "Cover-slide holder spacer, slide pocket through-cut", spacer,
                     mat="6061", t_in=0.063, z0=hz["zs0"], process="laser cut")
    for x, y in hp:
        base.hole(x, y, "clear", "M4")
        sp.hole(x, y, "clear", "M4")
    base.dfm += ["3/16 in. (4.76) in place of the 4.4 under the pocket: the stack hangs from the clamp ring, so the "
                 "base's bottom ends %.2f mm above the machined holder's" % hz["zb0"]]
    sp.dfm += ["0.063 in. (1.60 +-0.18) for the 1.3 mm pocket: the 1.1 slide gets 0.3-0.7 mm of play (a 0.05 in. sheet, "
               "1.27 +-0.18, could pinch it)",
               "the C's arms are trimmed at x 25 (3.4 mm wide there) so the laser leaves no knife edge"]
    return [base, sp]


def f_mk02e():
    W3 = P["win_t3"]
    hz = _holder_z()
    pce = machined()["MK-02e"]
    L = plate_layer("MK-02e", "MK-02e", "Cover-slide holder cover, 3/8 in.", lambda t: ring(60.0, W3["cs_id"] / 2, 0, t),
                    mat="6061", t_in=0.375, z0=hz["zc0"] - 5.7, process="laser cut")
    holes_from(L, pce, ("A",))
    L.dfm += ["3/8 in. (9.53) in place of 10.82: with the 1/4 in. clamp ring and the 1.6 spacer the slide sits %.2f mm "
              "higher (further from the bed) and the holder's bottom %.2f mm higher than in the model"
              % ((hz["zc0"] - hz["ts"]) - (5.7 - 1.3), hz["zb0"])]
    return [L]


def f_mk15a():
    pc = machined()["MK-15a"]
    h = 15.0
    ry = FR["ry"]
    y0, y1 = ry[0] - h, ry[1] + h
    L = plate_layer("MK-15a", "MK-15a", "Piston-stage bracket plate, 3/8 in.", lambda t: rbox(-90, 90, y0, y1, 0, t, 5.0),
                    mat="6061", t_in=0.375, process="laser cut, countersunk")
    holes_from(L, pc, ("A", "B"))
    L.dfm += ["3/8 in. (9.53) in place of 10.0 on the base rails: its top is 0.48 mm lower; the riser's shim takes "
              "most of it up", "riser screws (B): M5 flat heads countersunk from below, in place of SHCS in c'bores"]
    return [L]


def f_mk15b():
    import ft_vendor as VEN
    pc = machined()["MK-15b"]
    zb = -(10.0 - DECK_T)          # the flat bracket plate's top, in the riser's part frame
    ts, tr = 0.05 * IN, 0.375 * IN
    sh = plate_layer("MK-15b-1", "MK-15b", "Riser shim, 0.050 in.", lambda t: rbox(-32, 32, -32, 32, 0, t, 3.0),
                     mat="6061", t_in=0.05, z0=zb, process="laser cut")
    lo = plate_layer("MK-15b-2", "MK-15b", "Piston-stage riser, lower 3/8 in. plate (tapped)",
                     lambda t: rbox(-32, 32, -32, 32, 0, t, 3.0), mat="6061", t_in=0.375, z0=zb + ts,
                     process="laser cut, tapped")
    up = plate_layer("MK-15b-3", "MK-15b", "Piston-stage riser, upper 3/8 in. plate",
                     lambda t: rbox(-32, 32, -32, 32, 0, t, 3.0), mat="6061", t_in=0.375, z0=zb + ts + tr,
                     process="laser cut")
    for x, y in PT.RISER_TAPS:
        sh.hole(x, y, "clear", "M5")
        lo.hole(x, y, "tap", "M5")
        up.hole(x, y, "clear", "M5")
    for x, y in VEN.VSR["base_holes"]:
        sh.hole(x, y, "clear", "M6")
        lo.hole(x, y, "tap", "M6")
        up.hole(x, y, "clear", "M6")
    lo.dfm += ["two 3/8 in. plates in place of one 3/4 in.: OSH Cut's minimum hole in 3/4 in. 6061 is 0.188 in. "
               "(4.8), over the M5 tap drill (4.2); in 3/8 in. it is 0.094 in. (2.4)",
               "the stage's 4 x M6 (now 9.5 mm longer) pass the upper plate and clamp both plates into this one's "
               "taps; the bracket plate's 4 x M5 flat heads end in its M5 taps",
               "on the 3/8 in. bracket plate, the 0.050 in. shim and 2 x 3/8 in. the stage sits %.2f mm lower than "
               "in the model (nominal; 3/8 in. is +-0.43 mm a plate): measure the three plates and pick the shim "
               "(0.032-0.080 in.) to bring the stack to 30.0 +-0.2, or re-zero the stage"
               % (30.0 - (DECK_T + ts + 2 * tr))]
    sh.dfm += ["takes up the 3/8 in. plates: 9.53 + 1.27 + 2 x 9.53 = %.2f (machined 10.0 + 20.0)"
               % (DECK_T + ts + 2 * tr)]
    _ = pc
    return [sh, lo, up]


def f_mk20a():
    L = plate_layer("MK-20a", "MK-20a", "Camera post foot Ø30, 3/16 in.", lambda t: cyl(15.0, 0, t), mat="6061",
                    t_in=0.188, process="laser cut, tapped")
    L.hole(0.0, 0.0, "tap", "M6")
    L.dfm += ["a laser-cut disc tapped M6 through (4.8 threads) in place of the turned Ø30 x 6 foot with a blind M6: "
              "the post's height is set at its right-angle clamp, so the thinner foot moves nothing",
              "before bonding, put a greased M6 screw in the hole so the epoxy stays out of the thread; scuff the face"]
    return [L]


def _q_annulus(cy, cz, ri, ro, quad, x0, x1):
    """quarter annulus about (cy, cz) in the YZ plane, extruded x0..x1; quad = (sy, sz) the quadrant's signs"""
    c = cq.Solid.makeCylinder(ro, x1 - x0, V(x0, cy, cz), V(1, 0, 0)).cut(
        cq.Solid.makeCylinder(ri, x1 - x0 + 2, V(x0 - 1, cy, cz), V(1, 0, 0)))
    sy, sz = quad
    q = box(x0 - 1, x1 + 1, min(cy, cy + sy * (ro + 1)), max(cy, cy + sy * (ro + 1)),
            min(cz, cz + sz * (ro + 1)), max(cz, cz + sz * (ro + 1)))
    return c.intersect(q)


def _mk12_geom():
    yr, x0r, half, feet = PT.RC150["y"], PT.RC150["x0"], PT.RC150["travel"] / 2, PT.SHIELD_FOOT_X150
    ext = half - P["rc_travel"] / 2
    t = 0.036 * IN
    g = dict(yr=yr, feet=feet, x0=x0r - 78.0 - ext, x1=x0r + 88.0 + ext, y0=yr - 25.0, y1=yr + 25.0,
             sx0=x0r - half - 22.0, sx1=x0r + half + 22.0, sy0=yr - 24.0, sy1=yr - 7.0,
             t=t, ri=t, ro=2 * t, z_top=P["rc_h"] + 8.0)
    # the carriage slot: square ends (ft_model's), +y edge at yr - 7 (parts.py: yr - 12, round ends). The bent carriage
    # brackets (flat_b MK-08e, MK-28e) came within 0.02 mm of the round ends at both ends of travel, and OSH Cut's own
    # inside radius on them (R11.2 for 1/4 in. 304, not the drawn R6.35) puts the bend's fillet past yr - 12 at the
    # shield's underside
    g["ys"] = g["y0"] - 1.0                          # the skirt's outer face (parts.py, ft_model)
    return g


def mk12_bent():
    """MK-12 as made: one solid of uniform thickness (0.036 in.), inside radius 1 t. parts.py's top stops 0.09 mm short
    of its skirt (two bodies: OSH Cut read an assembly). Its carriage slot ended 1 mm from the top's edge, 0.2 mm from
    the bend: here the slot runs on through the bend and 1 mm into the skirt, so the top bends on its two end bridges.
    The slot is square-ended and 17 mm wide (see _mk12_geom)"""
    g = _mk12_geom()
    x0, x1, ys, y1, t, ri, ro, zt, yr = g["x0"], g["x1"], g["ys"], g["y1"], g["t"], g["ri"], g["ro"], g["z_top"], g["yr"]
    top = box(x0, x1, ys + ro, y1, zt, zt + t)
    b1 = _q_annulus(ys + ro, zt + t - ro, ri, ro, (-1, 1), x0, x1)
    skirt = box(x0, x1, ys, ys + t, ro, zt + t - ro)
    b2 = _q_annulus(ys + t - ro, ro, ri, ro, (1, -1), x0, x1)
    foot = box(x0, x1, g["y0"] - 11.0, ys + t - ro, 0, t)
    s = top.fuse(b1).fuse(skirt).fuse(b2).fuse(foot).clean()
    s = s.cut(box(g["sx0"], g["sx1"], g["sy0"], g["sy1"], zt - 1, zt + 2))
    s = s.cut(box(g["sx0"], g["sx1"], ys - 1.0, yr - 18.0, zt + t - ro - 1.0, zt + 2))
    for x in g["feet"]:
        s = s.cut(cyl(1.7, -1, 2, x, yr - 31.0))
    return s


def mk17b_bent():
    """MK-17b as made: one solid of uniform thickness (0.080 in.), inside radius 1 t: tab under the gland, 60 upright with
    the pigtail window, 20 shelf (parts.py's square corners read as non-uniform thickness)"""
    t = 0.080 * IN
    ri, ro = t, 2 * t
    hw, ht, hv, hs = 40.0, 14.0, 60.0, 20.0
    y_up = -34.0                                    # the upright's -y face
    x0, x1 = -hw / 2, hw / 2
    tab = box(x0, x1, y_up + ro, y_up + ht, -t, 0)
    b1 = _q_annulus(y_up + ro, -ro, ri, ro, (-1, 1), x0, x1)
    up = box(x0, x1, y_up, y_up + t, -hv + ro, -ro)
    b2 = _q_annulus(y_up + t - ro, -hv + ro, ri, ro, (1, -1), x0, x1)
    sh = box(x0, x1, y_up - hs, y_up + t - ro, -hv, -hv + t)
    s = tab.fuse(b1).fuse(up).fuse(b2).fuse(sh).clean()
    for x in (-12.0, 12.0):
        s = s.cut(cyl(1.7, -5, 1, x, -25.0))
    s = s.cut(box(-7.0, 7.0, -40, -28, -hv + 14.0, -hv + 26.0))
    for x in (-10.0, 10.0):
        s = s.cut(cyl(1.7, -hv - 1, -hv + 3, x, y_up - hs / 2))
    return s


def _bent_layer(pid, name, mat, t_in, ri, u0, u1, segs, lines, holes, cuts, bent, notes):
    """a sheet bent along u: segs = the straight lengths between bends (v from the first free edge), the flat drawn with
    OSH Cut's k-factor; holes (u, v, d) and cut-outs (solids) in that flat frame"""
    t, k = t_in * IN, OSH_K[mat]
    ba = bend_allow(t, ri, k)
    L = Layer(pid, pid, name, mat=mat, t_in=t_in, process="laser cut and bent")
    total = sum(segs) + ba * (len(segs) - 1)
    base = box(u0, u1, 0, total, 0, t)
    for c in cuts:
        base = base.cut(c)
    L.base = base
    for u, v, d in holes:
        L.hole(u, v, "plain", "%.1f" % d, d=d)
    vb, v = [], 0.0
    for sg in segs[:-1]:
        vb.append(v + sg + ba / 2)
        v += sg + ba
    L.bend_lines = [((u0, b), (u1, b)) for b in vb]
    L.bends = [dict(angle_deg=90.0, inside_r_mm=round(ri, 2), k=k, line=ln, bend_line_v_mm=round(b, 3),
                    allowance_mm=round(ba, 3)) for ln, b in zip(lines, vb)]
    L.bent = bent
    L.dfm += notes
    return L


def f_mk12():
    g = _mk12_geom()
    t, ri, ro, ys, yr, y1 = g["t"], g["ri"], g["ro"], g["ys"], g["yr"], g["y1"]
    ba = bend_allow(t, ri, OSH_K["304"])
    l_top, l_sk = y1 - (ys + ro), g["z_top"] + t - 2 * ro
    l_ft = (ys + t - ro) - (g["y0"] - 11.0)
    v_ft = l_top + ba + l_sk + ba
    holes = [(x, v_ft + (ys + t - ro) - (yr - 31.0), 3.4) for x in g["feet"]]
    cut = box(g["sx0"], g["sx1"], y1 - g["sy1"], y1 - g["sy0"], -1, t + 1).fuse(
        box(g["sx0"], g["sx1"], y1 - (yr - 18.0), l_top + ba + 1.0, -1, t + 1))
    return [_bent_layer("MK-12", "Stage shield, X-LSM150B (bent 304)", "304", 0.036, ri, g["x0"], g["x1"],
                        [l_top, l_sk, l_ft], ["top/skirt", "skirt/foot"], holes, [cut], mk12_bent(),
                        ["already sheet (bent 304, 0.036 in. / 20 Ga): OSH Cut stocks 304 #2B at 0.036 and bends it",
                         "STEP: one solid, 0.036 in. throughout, inside radius 1 t (OSH Cut sets its own); parts.py's "
                         "top stopped 0.09 mm short of the skirt, so OSH Cut read two bodies (an assembly)",
                         "the carriage slot ended 1 mm from the top's edge, 0.2 mm from the bend's tangent (inside the "
                         "minimum flange): it now runs on through the bend and 1 mm into the skirt, so the top/skirt "
                         "bend is on the two end bridges (6 and 16 mm wide); the slot opens 2.8 mm down the skirt",
                         "the foot's 3 x Ø3.4 holes: 2.4 mm from the foot's bend tangent, 4.2 from the skirt's inner "
                         "face (2.5 t + r = 3.2): keep the 10 mm foot",
                         "the carriage slot is square-ended (as ft_model draws it) and 17 mm wide, its +y edge at "
                         "yr - 7 instead of yr - 12: with parts.py's round ends the bent carriage brackets (MK-08e, "
                         "MK-28e) came within 0.02 mm of the shield at both ends of the recoater's travel, and OSH "
                         "Cut's R11.2 inside radius on them would cut 39 mm3 into the old edge; now 1.65 mm clear as "
                         "drawn (R6.35), 1.3 mm at R11.2"])]


def f_mk17b():
    t = 0.080 * IN
    ri, ro = t, 2 * t
    ht, hv, hs = 14.0, 60.0, 20.0
    ba = bend_allow(t, ri, OSH_K["5052"])
    l_tab, l_up, l_sh = ht - ro, hv - 2 * ro, hs + t - ro
    v_up, v_sh = l_tab + ba, l_tab + ba + l_up + ba
    holes = [(x, ht - 9.0, 3.4) for x in (-12.0, 12.0)] + [(x, v_sh + (t - ro) + hs / 2, 3.4) for x in (-10.0, 10.0)]
    win = box(-7.0, 7.0, v_up + (34.0 - ro), v_up + (46.0 - ro), -1, t + 1)
    return [_bent_layer("MK-17b", "FT-0 lead terminal bracket (bent 5052)", "5052", 0.080, ri, -20.0, 20.0,
                        [l_tab, l_up, l_sh], ["tab/upright", "upright/shelf"], holes, [win], mk17b_bent(),
                        ["already sheet (bent 0.080 in. 5052-H32): OSH Cut stocks it and bends it (k 0.40)",
                         "STEP: one solid, 0.080 in. throughout, inside radius 1 t (OSH Cut sets its own); parts.py's "
                         "square corners read as non-uniform thickness"])]


# blanks for pieces that stay machined (the laser cuts the outline and the through holes, the mill does the rest)
def blank_mk02a():
    W3 = P["win_t3"]
    L = plate_layer("MK-02a-blank", "MK-02a", "Window ring blank (laser cut; then one mill setup)",
                    lambda t: ring(W3["ring_or"], W3["ring_ir"], 0, t), mat="6061", t_in=0.375, process="laser cut")
    for k in range(8):
        x, y = PT.polar(PT.STK_R, 45 * k)
        L.hole(x, y, "clear", "M3")
    L.dfm += ["blank for the machined ring: outline Ø120, the Ø90 aperture and 8 x Ø3.4 cut; its rolled underside is "
              "the gasket face; the mill faces the top to 7.5 and cuts the Ø100.5 x 5.5 seat in one setup, screwed "
              "down through its own 8 holes"]
    L.sheet_step = True
    return [L]


def blank_mk19():
    L = plate_layer("MK-19-blank", "MK-19", "Port ring blank (laser cut; x3)", lambda t: ring(25.0, 10.0, 0, t),
                    mat="6061", t_in=0.375, qty=3, process="laser cut")
    for k in range(4):
        x, y = PT.polar(21.5, 45 + 90 * k)
        L.hole(x, y, "clear", "M3")
    L.dfm += ["blank: outline Ø50, Ø20 aperture, 4 x Ø3.4; the mill keeps its two setups (O-ring groove, window seat) "
              "but no longer profiles or drills"]
    L.sheet_step = True
    return [L]


def mk22b_simplified():
    """MK-22b from the 1 in. bar's own thickness (25.4): parts.py's block, 0.4 mm longer along the collimator"""
    pc = machined()["MK-22b"]
    bb = pc.solid.BoundingBox()
    H0, H1, th = bb.ymin, bb.ymax, 1.0 * IN
    s = box(-40, 40, H0, H1, 0, th).cut(cyl(20.05, -1, th + 1))
    for sx in (-1, 1):
        s = s.cut(PT.cylax(CLEAR["M6"] / 2, (sx * 30.0, H0 - 1, th / 2), (0, 1, 0), H1 - H0 + 2))
        s = s.cut(PT.cylax(11.0 / 2, (sx * 30.0, H0 - 1, th / 2), (0, 1, 0), 6.6 + 1))
    s = s.cut(PT.cylax(CLEAR["M5"] / 2, (41.0, H0 + 8.0, th / 2), (-1, 0, 0), 82.0))
    s = s.cut(PT.cylax(9.5 / 2, (41.0, H0 + 8.0, th / 2), (-1, 0, 0), 5.5 + 1))
    return s.cut(box(-0.75, 0.75, H0 - 1, -19.0, -1, th + 1))


def mk15c_simplified():
    pc = machined()["MK-15c"]
    return pc.solid.cut(box(-8, 8, -21, 8, -1.0, 4.01))


# --------------------------------------------------------------------------------------------------------------------
# the pieces: disposition and bookkeeping
# --------------------------------------------------------------------------------------------------------------------
PIECES = [
    dict(pid="MK-01", disp="flat", f=f_mk01, after=(0, 0),
         why="through features, taps and the overflow cut-out all laser-cut; only the 4 panel-stud counterbores stay "
             "(hand, drill press)",
         hand=[("counterbore the 4 panel-stud holes: Ø16 x 3.5 from above (nut), Ø11 x 3.5 from below (stud base); "
                "drill press, piloted counterbores on the Ø5.5 holes", 20),
               ("tap 11 x M3 through by hand in the cut Ø2.5 holes (OSH Cut taps M3 only to 9 mm deep)", 15)],
         model="deck_t 10.0 -> 9.525 +-0.43 (P['deck_t']): everything on the deck (X-LSM150B, recoater, both well "
               "blocks, plate) sits 0.48 mm lower, so the powder plane is 0.48 mm under the scan head's focal plane "
               "(set at commissioning; or keep ft_model's 10.0 with a 0.020 in. 304 shim sheet under the deck, cut "
               "with its holes: +0.03)"),
    dict(pid="MK-09a", disp="flat", f=f_mk09a, after=(0, 0),
         why="a plate with through holes: countersinks for the head screws and gussets, T-nut slots for the top flange",
         hand=[("drop the 4 DIN 557 M5 square nuts into the top-edge windows at assembly", 2)],
         model="the plate is 12.7 thick (outer face 0.7 mm further -x); its brackets and gussets move with it (see "
               "world_parts); ft_model draws 12.0"),
    dict(pid="MK-09c", disp="machined, simplified", f=None, after=(0, 0),
         why="OSH Cut's check rejected the bent 3/16 in. L (insufficient flange support: its 4.0 mm tooling radius and "
             "the holes inside the minimum flange), and the plate leg cannot grow (the front gusset): bought angle, "
             "sawn and drilled, needs no mill",
         simple="6061-T6 unequal angle 1-1/2 x 1 x 3/16 in. sawn 30 long (4 from one 6 in. length; PN not read): the "
                "1 in. leg on the plate (5 mm clear of the front gusset, where parts.py's 1-1/2 in. leg overlapped it "
                "by 6.8), the 1-1/2 in. leg on the beam as before; 2 x Ø5.5 and 1 x Ø6.6 on the drill press against "
                "a stop. Mill 2 -> 0",
         hand=[("drill press, 4 brackets against a stop: 2 x Ø5.5 in the 1 in. leg (16 from the corner, 8 and 22 up), "
                "1 x Ø6.6 in the 1-1/2 in. leg (22 from the corner, mid-height); deburr", 30)],
         model="the plates' bracket taps move to 16 mm from each end, 2 per end 7 mm either side of the beam's center "
               "line (parts.py 10 and 25 on it); the flange-side pair sits 0.7 mm further -x on the 12.7 plate"),
    dict(pid="MK-09d", disp="flat", f=f_mk09d, after=(0, 0),
         why="a plate with through holes; c'bores become countersinks for flat heads",
         hand=[], model="12.7 thick, top 0.7 mm higher; holes B and C follow the 12.7 flange plate"),
    dict(pid="MK-09e", disp="flat", f=f_mk09e, after=(0, 0),
         why="a triangle with 4 edge taps: the taps become T-nut slots with captive square nuts",
         hand=[("drop 4 DIN 557 M5 square nuts per gusset into its windows at assembly", 3)],
         model="3/8 in. gussets (ft_model 8 mm) 0.7 mm further -x"),
    dict(pid="MK-09f", disp="flat", f=f_mk09f, after=(0, 0),
         why="a plate with through holes", hand=[], model="9.53 thick (ft_model 10.0)"),
    dict(pid="MK-18a", disp="flat", f=f_mk18a, after=(0, 0),
         why="a block milled from 2-1/2 in. bar only to hold a target at the powder plane: a 1/4 in. plate on four "
             "bought M5 x 45 hex standoffs does it (OSH Cut's check rejected the bent C-channel: press-brake collision, "
             "taps in the bends' keep-out)",
         hand=[("measure the stand's top on the deck; shim washers under the standoffs if the S1 check needs +-0.05",
                10)],
         model="none (S1 only): top 51.35 by the stack (machined 51.43 +-0.05), shimmed"),
    dict(pid="MK-18b", disp="already sheet", f=f_mk18b, after=(0, 0),
         why="already a laser-cut plate; OSH Cut now countersinks its 4 holes", hand=[],
         model="none"),
    dict(pid="MK-22a", disp="flat", f=f_mk22a, after=(0, 0),
         why="the SM1 thread goes to a bought SM1-threaded cage plate; what is left is a plate with holes",
         hand=[], model="none (MK-22 is not in ft_model)"),
    dict(pid="MK-22b", disp="stays machined", f=None, after=(1, 0),
         why="the Ø40.10 clamp bore runs along the block's 25 mm thickness, and the 2 x M6 bolts to the beam run 67 mm "
             "through its height in the same plane: a plate stack cannot carry both (a stack across the bore puts the "
             "bolts in-plane, a stack along it staircases the bore)",
         simple="bore and outline only: saw 72 mm off the 1 x 3-1/2 in. bar and keep its 25.4 thickness (no flip to "
                "face 25.0: the block is 0.4 mm longer along the collimator, still under the beam); one mill setup "
                "cuts the outline and the Ø40.10 bore; the 2 x M6 (Ø6.6 x 67 through, Ø11 x 6.6 c'bore) and the M5 "
                "clamp-screw hole go to the drill press; the slit to the bandsaw as before. Mill 4 -> 1",
         hand=[("drill press: 2 x Ø6.6 through the 67 mm height (long-series drill, block on its side in the vise) "
                "with Ø11 x 6.6 piloted c'bores; the M5 clamp hole (Ø5.5 / c'bore Ø9.5 x 5.5, Ø4.2 and tap M5 in "
                "the far half)", 25)],
         model="none (MK-22 is not in ft_model); 25.4 thick, was 25.0"),
    dict(pid="MK-02a", disp="machined, simplified", f=blank_mk02a, after=(1, 0),
         simple="OSH Cut cuts a 3/8 in. blank with the Ø120 outline, the Ø90 aperture and 8 x Ø3.4; its rolled "
                "underside is the gasket face; one setup faces the top to 7.5 and cuts the Ø100.5 seat. Mill 2 -> 1",
         why="the window's seat (Ø100.5 +0.10/0, floor flat 0.02) is milled; the outline, aperture and holes come "
             "laser-cut on a 3/8 in. blank, so one setup remains",
         hand=[], model="none"),
    dict(pid="MK-02b", disp="flat", f=f_mk02b, after=(0, 0),
         why="a stack: a 0.032 in. spacer is the window recess, a 3/16 in. plate carries the bore and the countersinks, "
             "a 1/8 in. ring bonded on is the tube's spigot",
         hand=[("bond the spigot ring on the flange plate about its Ø88 bore (structural epoxy, by eye to 0.2 mm), "
                "cure overnight", 15)],
         model="the flange stack is 5.58 to its top face (was 6.0) and 8.75 to the spigot's (was 9.0): the beam tube "
               "sits 0.42 mm lower"),
    dict(pid="MK-02c", disp="flat", f=f_mk02c, after=(0, 0), why="a ring with taps", hand=[],
         model="6.35 thick (ft_model 6.0), 0.35 mm lower at its underside"),
    dict(pid="MK-02d", disp="flat", f=f_mk02d, after=(0, 0),
         why="the slide pocket becomes a through-cut in a 0.063 in. spacer on a 3/16 in. base", hand=[],
         model="holder stack 15.89 tall (ft_model 16.6), hung from the 6.35 clamp ring: the slide 0.6 mm higher"),
    dict(pid="MK-02e", disp="flat", f=f_mk02e, after=(0, 0), why="a ring with clearance holes", hand=[],
         model="see MK-02d"),
    dict(pid="MK-10a", disp="stays machined", f=None, after=(0, 2),
         simple="the 8 x M3 toggle-clamp taps go to the drill press (tube in a V-block, positions from a wrap-around "
                "paper template, before slitting); sawing, facing both ends and the lower end's counterbore stay on "
                "the lathe (two chuckings: both ends butt on the flange and the collar). Mill 2 -> 0, lathe 2 -> 2",
         why="OSH Cut's tube laser has no 3-3/4 in. tube: its 3.5 x 0.125 in. (ID 82.6) would clip the beam (needs Ø88), "
             "and its 4 x 0.125 in. (OD 101.6) would need both spigots re-cut and 3.2 mm more radius in the box; "
             "the bought 3-3/4 in. tube is sawn, faced, bored and slit as before",
         hand=[("drill press: 8 x M3 (Ø2.5, tap) for the two toggle clamps, tube in a V-block, from a paper template",
                25)], model="none"),
    dict(pid="MK-10c", disp="stays machined", f=None, after=(2, 0),
         why="the lens seat (Ø121.2 x 34 deep on a 6 mm floor) and the tube spigot under it are one 1-3/4 in. piece",
         simple="the on-its-side setup goes: the 2 x M3 interlock-switch taps and the 2 x M4 set-screw taps are radial "
                "holes, drilled and tapped on the drill press with the collar in a V-block. Mill 3 -> 2. A laser-cut "
                "stack (1/4 in. floor with the Ø80 bore, 3/4 + 1/2 in. rings cut Ø121.4, the Ø87 spigot as a bonded "
                "1/8 in. ring like MK-02b) would take it to 0, not drawn here",
         hand=[("drill press: 2 x M3 x 4 (interlock switch) and 2 x M4 through the wall (nylon-tip set screws), radial, "
                "collar in a V-block", 15)],
         model="none"),
    dict(pid="MK-15a", disp="flat", f=f_mk15a, after=(0, 0), why="a plate with through holes", hand=[],
         model="bracket plate 9.53 (ft_model 10.0), riser stack 20.32 on it: the stage 0.16 mm lower"),
    dict(pid="MK-15b", disp="flat", f=f_mk15b, after=(0, 0),
         why="a block with 8 taps: two 3/8 in. plates (the lower one tapped) on a 0.050 in. shim", hand=[],
         model="see MK-15a"),
    dict(pid="MK-15c", disp="machined, simplified", f=None, after=(2, 0),
         simple="lead pocket opened to the bottom (cut in the bottom-up setup), clamp-screw hole on the drill press: "
                "mill 4 -> 2",
         why="the AE face (flat 0.02, Ra 1.6) and the rod's path to the sensor must be one solid (each bolted joint in "
             "a stack attenuates acoustic emission), and the rod bore is held square to the base within 0.02. "
             "Simplified: the lead pocket opens to the bottom too (cut in the bottom-up setup, not its own), and the "
             "M4 clamp-screw hole goes to the drill press",
         hand=[("drill press: c'bore Ø8 x 4.5 and Ø4.5 from the AE face to the slit, Ø3.3 and tap M4 in the far half",
                15)],
         model="lead pocket open to the bottom (z 0-16, was 4-16): the X-VSR20A platform closes it"),
    dict(pid="MK-19", disp="machined, simplified", f=blank_mk19, after=(2, 0),
         simple="from OSH Cut blanks (outline, aperture, 4 holes cut); both setups stay (face groove below, window "
                "seat above) but no longer profile or drill",
         why="the AS568-026 face groove (floor Ra 0.8) and the window seat (flat 0.02) stay milled; the outline, "
             "aperture and holes come laser-cut",
         hand=[], model="none"),
    dict(pid="MK-20a", disp="flat", f=f_mk20a, after=(0, 0), why="a disc with one tapped hole", hand=[],
         model="none (the foot is 4.76 thick, was 6.0; the post's clamp sets the camera height)"),
    dict(pid="MK-20c", disp="stays machined", f=None, after=(0, 2),
         why="C-mount threads (1-32 UN, inside and outside) and the wedge faces at 1.67 / 3.39 / 2.34 deg: turned",
         simple="already the minimum: the two C-mount threads face opposite ways (two chuckings) and the angles need "
                "the sine vise; one batch of three shares the lathe set-ups. A bought C-mount tilt adapter would "
                "replace them (not sourced here)",
         hand=[], model="none"),
    dict(pid="MK-12", disp="already sheet", f=f_mk12, after=(0, 0),
         why="already bent sheet; re-drawn as one bent solid for OSH Cut, with the carriage slot run on through the "
             "top/skirt bend (it ended 0.2 mm from it), square-ended and 17 mm wide so the bent carriage brackets "
             "clear it", hand=[],
         model="the carriage slot is square-ended (ft_model's) and 17 mm wide, its +y edge at yr - 7 (parts.py and "
               "ft_model: 12 wide, to yr - 12), so the bent carriage brackets (MK-08e, MK-28e) clear it by 1.65 mm, "
               "1.3 at OSH Cut's R11.2 bend; the 1 mm lip between the slot and the skirt goes (the slot opens 2.8 mm "
               "down the skirt); 0.914 thick (parts.py 0.91); the bends' inside fillets are the containment excess"),
    dict(pid="MK-17b", disp="already sheet", f=f_mk17b, after=(0, 0),
         why="already bent sheet; re-drawn as one bent solid of uniform thickness for OSH Cut", hand=[],
         model="none (FT-0 only); the bends' inside fillets are the containment excess"),
    dict(pid="MK-07", disp="stays machined", f=None, after=(2, 1),
         why="two AS568-112 rod-seal grooves (Parker gland, Ra 0.8) in a 12.95 throat and a face O-ring groove (Ra 0.4 "
             "face): lathe and mill",
         simple="already the minimum: the top face (face seal, Ra 0.4) with its groove and the bottom face with the "
                "4 c'bores are two mill setups, and the throat with its two internal grooves one 4-jaw chucking. A "
                "laser-cut 1/2 in. blank (outline, 4 x Ø5.5, a Ø10 pilot) would shorten them, not remove one",
         hand=[], model="none"),
]


# --------------------------------------------------------------------------------------------------------------------
# containment: the flat layers (part frame) against the machined piece
# --------------------------------------------------------------------------------------------------------------------
def hole_fill(pc):
    """long cylinders through every hole and bore of a machined piece (its largest diameter)"""
    out = []
    for r in pc.holes:
        k, s = r["kind"], r["size"]
        d = {"cbore": PT.T.CBORE.get(s, (0,))[0], "csk": PT.T.CSK.get(s, 0)}.get(k) or \
            {"tap": PT.T.TAP_DRILL.get(s), "clear": PT.T.CLEAR.get(s)}.get(k) or float(s)
        u = PT.UNIT[r["axis"]]
        for p in r["pts"]:
            out.append(cq.Solid.makeCylinder(d / 2, 600.0, V(p[0] - 300 * u[0], p[1] - 300 * u[1], p[2] - 300 * u[2]),
                                             V(*u)))
    for f in pc.features:
        if f["kind"] == "bore" and f["axis"] in ("-z", "+z"):
            out.append(cyl(f["r"], -300, 300, *f["xy"]))
    if not pc.holes and pc.sheet and not pc.sheet.get("bends"):       # a flat sheet piece cut without a hole table
        for x, y, d in pc.sheet.get("holes", []):
            out.append(cyl(d / 2 + 2.0, -300, 300, x, y))                 # + its hand countersink (Ø7.2 at the face)
    return out


def containment(layers, pcs):
    F = fuse([L.part_solid() for L in layers] + [e for L in layers for e in L.extra])
    Mch = fuse([pc.solid for pc in pcs])
    out = F.cut(Mch)
    v_out = vol(out)
    fill = fuse([s for pc in pcs for s in hole_fill(pc)])
    v_beyond = vol(out.cut(fill)) if (fill is not None and v_out > 0.01) else v_out
    v_less = vol(Mch.cut(F))
    return dict(outside_mm3=round(v_out, 1), outside_beyond_holes_mm3=round(v_beyond, 1),
                machined_not_in_flat_mm3=round(v_less, 1), inside=bool(v_beyond < 1.0))


# --------------------------------------------------------------------------------------------------------------------
# world placement of the swapped parts (ft_model names), nominal pose
# --------------------------------------------------------------------------------------------------------------------
def _layers(pid):
    for d in PIECES:
        if d["pid"] == pid and d["f"] is not None:
            return d["f"]()
    return []


def world_parts(state="FT-1", bed="d40"):
    """[(ft_model Part name, world solid), ...] for the ft_model parts whose flat version is not contained in the
    machined piece (or moves with one that is not). Each solid is the complete replacement for that ft_model part."""
    f = FR
    xe, y0, y1, z0 = f["xe"], f["y_f"] + f["h"], f["ry"][1] - f["h"], f["hb"] + 5.0
    zb = f["z_beam"]
    xo = xe - T_A                                       # the flat flange plate's outer face
    out = []
    # scan-head flange plate: part (x, y, z) -> world (xe - z, y0 + x, z0 + y) (a mirrored frame)
    pl = _layers("MK-09a")[0].part_solid()
    out.append(("Scan-head flange plate (MK-09)", xform(pl, ((0, 0, -1), (1, 0, 0), (0, 1, 0)), (xe, y0, z0))))
    br = mk09c_angle()
    fb = xform(br, ((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (xo, y0, zb + 15.0))
    rb = xform(br, ((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (xo, y1, zb - 15.0))
    out.append(("Flange-to-beam angle brackets (MK-09)", fb.fuse(rb)))
    tf = _layers("MK-09d")[0].part_solid()
    out.append(("Head-plate top flange on both cross-beams (MK-09)", xform(tf, ID3, (0, 0, f["zt"]))))
    g = _layers("MK-09e")[0].part_solid()
    gs = [xform(g, ID3, (xe - 12.0, gy, z0)) for gy in PT.GUSSET_Y]
    out.append(("Head-plate gussets, 3 (MK-09)", fuse(gs)))
    fp = _layers("MK-09f")[0].part_solid()
    out.append(("Head far-side support plate, between both cross-beams (MK-09)",
                xform(fp, ((0, 0, 1), (1, 0, 0), (0, 1, 0)), (f["xf0"], y0, z0))))
    xf1 = f["xf0"] + DECK_T
    fb2 = xform(br, ID3, (xf1, y0, zb - 15.0))
    rb2 = xform(br, ((1, 0, 0), (0, -1, 0), (0, 0, -1)), (xf1, y1, zb + 15.0))
    out.append(("Far-side support angle brackets (MK-09)", fb2.fuse(rb2)))
    # window stack: the clamp ring (6.35, top on the door) and the holder stack hung from it
    W3 = P["win_t3"]
    roof_in = PT.L_BOX["roof_in"]
    cr = _layers("MK-02c")[0].part_solid()
    out.append(("Inner clamp ring, Ø%g (MK-02)" % (2 * W3["ring_or"]), xform(cr, ID3, (PT.WX, PT.WY, roof_in - 6.0))))
    hz0 = P["cs_z"] - 4.4
    hold = [L.part_solid() for L in _layers("MK-02d")]
    hold.append(xform(_layers("MK-02e")[0].part_solid(), ID3, (0, 0, 5.7)))
    out.append(("Cover-slide holder, Ø%g opening (MK-02)" % W3["cs_id"], xform(fuse(hold), ID3, (PT.CSX, PT.CSY, hz0))))
    # the slide rests on the flat base's top, SLIDE_DZ above the machined pocket's floor: ft_model's slide moves with it
    for prt in M.build(state, bed=bed):
        if prt.name.startswith("Cover slide, Ø%g" % W3["slide"][0]):
            out.append((prt.name, prt.shape.translate(V(0, 0, slide_dz()))))
        if prt.name == "Stage shield (MK-12)":            # part z 0 = the deck's top = ft_model's shield's underside
            out.append((prt.name, xform(mk12_bent(), ID3, (0, 0, prt.shape.BoundingBox().zmin))))
    # piston-stage bracket plate and riser (one ft_model part)
    zp = P["bench_z"] + 30.0
    bp = _layers("MK-15a")[0].part_solid()
    rs = [L.part_solid() for L in _layers("MK-15b")]
    out.append(("Piston-stage bracket plate and riser (MK-15)",
                fuse([xform(bp, ID3, (0, 0, zp))] + [xform(s, ID3, (0, 0, zp + 10.0)) for s in rs])))
    _ = (state, bed)
    return out


# --------------------------------------------------------------------------------------------------------------------
# export
# --------------------------------------------------------------------------------------------------------------------
def write_dxf(L, path):
    import ezdxf
    from cadquery.occ_impl.exporters.dxf import DxfDocument
    cs = L.cut_solid()
    face = cq.Workplane("XY").add(cs).faces("<Z").vals()
    dxf = DxfDocument(dxfversion="R2010", doc_units=4)
    for fc in face:
        dxf.add_shape(fc, layer="0")
    doc = dxf.document
    doc.units = ezdxf.units.MM
    if L.bend_lines:
        doc.layers.add("BEND", color=1)
        for p0, p1 in L.bend_lines:
            doc.modelspace().add_line(p0, p1, dxfattribs={"layer": "BEND"})
    doc.saveas(str(path))


def hours_before():
    rows = {}
    p = FT / "fab" / "out" / "hours.csv"
    if p.exists():
        with p.open() as fh:
            for r in csv.DictReader(fh):
                rows.setdefault(r["pid"], r)
    return rows


SIMPLIFIED = {"MK-15c": mk15c_simplified, "MK-22b": mk22b_simplified, "MK-09c": mk09c_angle}
SIMPLIFIED_NOTE = {"MK-15c": "material removed only", "MK-22b": "25.4 thick (bar as bought), 0.4 mm past z 25",
                   "MK-09c": "bought unequal angle: its 1 in. leg lies inside parts.py's 1-1/2 in. one; it keeps "
                             "material only where parts.py had holes"}


def main():
    import time
    t0 = time.time()
    for sub in ("dxf", "step", "step-machined"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    pcs = machined()
    hb = hours_before()
    recs = []
    for d in PIECES:
        pc = pcs[d["pid"]]
        layers = d["f"]() if d["f"] is not None else []
        flat_layers = [L for L in layers if not L.pid.endswith("-blank")]
        for L in layers:
            write_dxf(L, OUT / "dxf" / (L.pid + ".dxf"))
            s = L.made_solid() if L.sheet_step else L.part_solid()
            cq.exporters.export(cq.Workplane().add(s), str(OUT / "step" / (L.pid + ".step")))
        if not layers:                                   # no flat file for this piece (any earlier one is stale)
            for f_ in (OUT / "dxf" / (d["pid"] + ".dxf"), OUT / "step" / (d["pid"] + ".step")):
                if f_.exists():
                    f_.unlink()
        if d["disp"] in ("stays machined", "machined, simplified"):
            sol = SIMPLIFIED.get(d["pid"], lambda: pc.solid)()
            cq.exporters.export(cq.Workplane().add(sol), str(OUT / "step-machined" / (d["pid"] + ".step")))
        if flat_layers:
            cont = containment(flat_layers, [pc])
        elif d["pid"] in SIMPLIFIED:
            s = SIMPLIFIED[d["pid"]]()
            o_ = s.cut(pc.solid)
            vo = vol(o_)
            vb = vol(o_.cut(fuse(hole_fill(pc)))) if (pc.holes and vo > 0.01) else vo
            cont = dict(outside_mm3=round(vol(o_), 1), outside_beyond_holes_mm3=round(vb, 1),
                        machined_not_in_flat_mm3=round(vol(pc.solid.cut(s)), 1), inside=bool(vb < 1.0),
                        note="simplified machined piece: " + SIMPLIFIED_NOTE[d["pid"]])
        else:
            cont = dict(outside_mm3=0.0, outside_beyond_holes_mm3=0.0, machined_not_in_flat_mm3=0.0, inside=True,
                        note="geometry unchanged (parts.py's solid)")
        h = hb.get(d["pid"], {})
        rec = dict(pid=d["pid"], name=pc.name, state=pc.state, disposition=d["disp"], why=d["why"],
                   simplest_version=d.get("simple"),
                   layers=[L.record() for L in layers], hand_ops=[dict(what=w, minutes=m) for w, m in d["hand"]],
                   setups_before=dict(mill=len(pc.setups), lathe=int(h.get("lathe_setups") or 0)),
                   setups_after=dict(mill=d["after"][0], lathe=d["after"][1]),
                   shop_hours_before=float(h["total_h"]) if h.get("total_h") else None,
                   containment=cont, model_change=d["model"])
        recs.append(rec)
        for lr in rec["layers"]:
            if lr["osh_check"]["errors"] or lr["osh_check"]["notes"]:
                print("    %-12s OSH: %s | %s" % (lr["pid"], "; ".join(lr["osh_check"]["errors"]) or "ok",
                                               "; ".join(lr["osh_check"]["notes"])))
        print("%-7s %-22s layers %d  outside %8.1f  beyond holes %8.1f  inside %s  (%.0f s)"
              % (d["pid"], d["disp"], len(layers), cont["outside_mm3"], cont["outside_beyond_holes_mm3"],
                 cont["inside"], time.time() - t0), flush=True)
    # group containment: the flat layers of the pieces making one ft_model part against those machined pieces
    groups = {"MK-02c+d+e (clamp ring and holder)": ["MK-02c", "MK-02d", "MK-02e"],
              "MK-15a+b (bracket plate and riser)": ["MK-15a", "MK-15b"]}
    gres = {}
    for g, pids in groups.items():
        ls, ps = [], []
        for pid in pids:
            ls += _layers(pid)
            ps.append(pcs[pid])
        if g.startswith("MK-02"):
            # all in the holder's frame: clamp ring frame z 0 = world roof_in - 6; holder z 0 = cs_z - 4.4;
            # cover z 0 = holder 5.7
            dz_ring = (PT.L_BOX["roof_in"] - 6.0) - (P["cs_z"] - 4.4)
            dxy = (PT.WX - PT.CSX, PT.WY - PT.CSY)
            F = fuse([xform(ls[0].part_solid(), ID3, (dxy[0], dxy[1], dz_ring))] + [L.part_solid() for L in ls[1:3]]
                     + [xform(ls[3].part_solid(), ID3, (0, 0, 5.7))])
            Mch = fuse([xform(pcs["MK-02c"].solid, ID3, (dxy[0], dxy[1], dz_ring)), pcs["MK-02d"].solid,
                        xform(pcs["MK-02e"].solid, ID3, (0, 0, 5.7))])
        else:
            F = fuse([ls[0].part_solid()] + [xform(L.part_solid(), ID3, (0, 0, 10.0)) for L in ls[1:]])
            Mch = fuse([pcs["MK-15a"].solid, xform(pcs["MK-15b"].solid, ID3, (0, 0, 10.0))])
        out = F.cut(Mch)
        if g.startswith("MK-02"):
            fill = fuse([xform(c, ID3, (dxy[0], dxy[1], dz_ring)) for c in hole_fill(pcs["MK-02c"])]
                        + hole_fill(pcs["MK-02d"]) + [xform(c, ID3, (0, 0, 5.7)) for c in hole_fill(pcs["MK-02e"])])
        else:
            fill = fuse(hole_fill(pcs["MK-15a"]) + [xform(c, ID3, (0, 0, 10.0)) for c in hole_fill(pcs["MK-15b"])])
        gres[g] = dict(outside_mm3=round(vol(out), 1), outside_beyond_holes_mm3=round(vol(out.cut(fill)), 1))
        print("group", g, gres[g], flush=True)
    spec = dict(made=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
                frames="every layer and STEP is in its machined piece's part frame (parts.py 'pos'); blanks' STEPs in "
                       "their sheet frame",
                vendors="OSH Cut first for every flat layer (catalog read 2026-12-11 from its public API); "
                        "SendCutSend as second source (it draws taps and c'sinks at its own sizes: re-draw)",
                group_containment=gres, pieces=recs)
    (OUT / "flat_a.json").write_text(json.dumps(spec, indent=1))
    print("wrote %d pieces in %.0f s" % (len(recs), time.time() - t0))
    return spec


def check_world(beds=("d40", "t3"), state="FT-1"):
    """swap world_parts() into ft_model and run ft_checks' interference and beam checks; writes out/flat_a_checks.json.
    (The lead's full ft_checks run, with apertures, sweeps, the door and the tube removal, wraps M.build the same way.)"""
    import time
    import ft_checks as C
    res = {}
    for bed in beds:
        t0 = time.time()
        parts = M.build(state, bed=bed)
        swaps = world_parts(state, bed)
        by = {p.name: p for p in parts}
        for n, sh in swaps:
            by[n].shape = sh
        cl, co = C.interference(parts)
        hits, near = C.beam_check(state, parts, bed)
        names = [n for n, _ in swaps]
        gaps = []
        for n, sh in swaps:
            bb = sh.BoundingBox()
            for q in parts:
                if q.name != n and C.bb_overlap(bb, q.shape.BoundingBox(), pad=3.0):
                    d = sh.distance(q.shape)
                    if 0.0 < d < 3.0:
                        gaps.append(dict(a=n, b=q.name, clearance_mm=round(d, 2)))
        res[bed] = dict(state=state, swapped=names, clashes=cl, contacts=co, beam_hits=hits,
                        beam_near_swapped=[r for r in near if r["part"] in names],
                        under_3mm=sorted(gaps, key=lambda r: r["clearance_mm"]), seconds=round(time.time() - t0, 1))
        print("%s %s: %d clashes, %d contacts, %d beam hits" % (state, bed, len(cl), len(co), len(hits)), flush=True)
    (OUT / "flat_a_checks.json").write_text(json.dumps(res, indent=1))
    return res


def _fmt_counts(dct):
    return ", ".join("%s x %d" % (k, v) for k, v in dct.items()) or "-"


def write_md(spec=None, checks=None):
    """out/flat_a.md: one row per piece from flat_a.json (and flat_a_checks.json if there)"""
    spec = spec or json.loads((OUT / "flat_a.json").read_text())
    cp = OUT / "flat_a_checks.json"
    checks = checks or (json.loads(cp.read_text()) if cp.exists() else None)
    rows = []
    for r in spec["pieces"]:
        ls = [x for x in r["layers"]]
        mats = "; ".join("%s: %s %s in." % (x["pid"], x["material"].replace("Aluminum ", "").replace(
            "Stainless Steel ", "").replace(", #2B finish", ""), ("%.3f" % x["thickness_in"]).rstrip("0").rstrip(".")
            if x["thickness_in"] < 1 else x["thickness_in"]) + (" x %d" % x["qty"] if x["qty"] > 1 else "")
            for x in ls) or "-"
        bends = "; ".join("%s: %d x 90 deg, r %.1f" % (x["pid"], len(x["bends"]), x["bends"][0]["inside_r_mm"])
                          for x in ls if x["bends"]) or "-"
        taps, csk, hw = {}, {}, {}
        for x in ls:
            for k, v in x["taps"].items():
                taps[k] = taps.get(k, 0) + v
            for k, v in x["csk"].items():
                csk[k] = csk.get(k, 0) + v
            for k, v in x["hardware"].items():
                hw[k] = hw.get(k, 0) + v
        hand = "; ".join("%s (%d min)" % (h["what"].split(":")[0], h["minutes"]) for h in r["hand_ops"]) or "-"
        sb, sa = r["setups_before"], r["setups_after"]
        su = "%d+%d -> %d+%d" % (sb["mill"], sb["lathe"], sa["mill"], sa["lathe"])
        c = r["containment"]
        cont = "inside" if c["inside"] else "%.1f cm3 outside" % (c["outside_beyond_holes_mm3"] / 1000)
        vend = ", ".join(sorted({x["vendor_first"] for x in ls})) or "(shop)"
        what = r["disposition"] + ": " + r["why"] + (" **Simplest:** " + r["simplest_version"]
                                                      if r.get("simplest_version") else "")
        rows.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["pid"], what, vend, mats, bends, _fmt_counts(taps), _fmt_counts(csk), _fmt_counts(hw), hand, su, cont))
    ck = ""
    if checks:
        for bed, v in checks.items():
            ck += ("- **%s, bed %s:** %d clashes, %d beam hits, %d contacts (ft_checks' joint list) with %d ft_model "
                   "parts swapped for their flat versions" % (v["state"], bed, len(v["clashes"]), len(v["beam_hits"]),
                                                              len(v["contacts"]), len(v["swapped"])))
            if v["under_3mm"]:
                ck += "; gaps under 3 mm: " + ", ".join("%s to %s %.2f" % (g["a"].split(" (")[0], g["b"].split(" (")[0],
                                                                         g["clearance_mm"]) for g in v["under_3mm"])
            ck += ".\n"
    head = (FLAT_MD_HEAD.replace("{checks}", ck or "- (not run: `python flat/flat_a.py --check`)\n")
            .replace("{made}", spec["made"]))
    tbl = ("| Piece | Becomes / why it stays | Vendor | Material, thickness | Bends | Taps | C'sinks | Hardware | "
           "Hand work left | Setups mill+lathe | Containment |\n|---|---|---|---|---|---|---|---|---|---|---|\n")
    (OUT / "flat_a.md").write_text(head + tbl + "\n".join(rows) + "\n" + FLAT_MD_NOTES)


FLAT_MD_HEAD = """# Flat parts, worker A: 26 of FT-1's made pieces (#294)

Made {made} by `flat/flat_a.py` (`/tmp/venv/bin/python desktop-lpbf/fast-track/flat/flat_a.py`; `--check` adds the
assembly checks). Each flat layer is drawn in its machined piece's part frame (fab/parts.py's `pos`), so containment is a
boolean against parts.py's solid: *inside* means the flat version takes no space the machined piece did not (holes the
piece already had excepted). Files: `out/dxf/<pid>.dxf` (cut geometry on layer 0 at the cut size: taps at the tap drill,
c'sinks at the through hole; bend lines on `BEND`; mm), `out/step/<pid>.step` (as made, part frame; blanks in their
sheet frame), `out/step-machined/<pid>.step` (the pieces that stay machined, for a CNC quote), `out/flat_a.json`.
Vendors were not contacted; OSH Cut's rules are from its public catalog (read 2026-12-11), and every layer was checked
against them (hole sizes, walls, taps, c'sinks, bends, sheet size, one part per file): no errors.

**Assembly checks** (`world_parts()`, keyed by the ft_model Part *name*: ft_model's pid is `MK-09` for six parts):
{checks}
"""

FLAT_MD_NOTES = """
## Judgment calls

- **MK-01 deck: 3/8 in. 6061 at OSH Cut, not MIC-6.** SendCutSend's 3/8 in. MIC-6 (+-0.13, flat) was the first pick,
  but SendCutSend cuts no hole under half the thickness (4.8 mm), and the deck has 19 M3 holes. OSH Cut's 3/8 in. 6061
  is +-0.43 mm and rolled-flat. The deck is 0.48 mm thinner, so everything on it (stage, recoater, both well blocks)
  sits 0.48 mm lower and the powder plane is 0.48 mm under the focal plane: either set it at commissioning, or keep
  ft_model's 10.0 with a 0.020 in. 304 shim sheet under the deck (+0.03). The panel-stud counterbores are a 20 min hand
  job (Ø11 x 3.5 below, Ø16 x 3.5 above, a 2.5 mm web; the stud's weld base height is an estimate: measure it). OSH Cut
  taps M3 only to 3 x its major diameter (9 mm), under the 9.53 deck, so the 11 M3 holes (stage base, shield foot) are
  cut at the 2.5 tap drill and tapped by hand (15 min); OSH Cut taps the 4 x M5.
- **The gantry stays at least as stiff.** The flange plate and top flange go to 1/2 in. (12.7, was 12.0), the gussets to
  3/8 in. (was 5/16), the brackets are bought 6061 angle 1-1/2 x 1 x 3/16 in. (the beam leg as parts.py's, the plate
  leg 25.4 for 38.1). Only the far-side plate goes
  thinner (3/8 in., 9.53 for 10.0: 5 % less in-plane stiffness); give it 1/2 in. too if the FEA wants the margin
  (61.6 Hz against 60): it would stand 2.7 mm proud of its envelope toward the far brackets, which slide on their T-nuts.
- **Edge taps become T-nut slots.** The flange plate's top edge and each gusset's two edges get a 5.5 slot and an
  8.4 x 4.4 window for a DIN 557 M5 square nut (8 mm, inside the 12.7 and 9.53 plates). All SHCS in counterbores become
  ISO 10642 flat heads in OSH Cut countersinks.
- **Joints moved** (both sides are in this set): the bracket taps on both head plates go to 2 per end, 16 mm from the
  end and 7 mm either side of the beam's center line (were 10 and 25 on it), for the brackets' 1 in. leg on the plate.
  parts.py's 1-1/2 in. leg overlapped the gusset at y -100.6 by 6.8 mm, and its holes (14.8 and 29.8 from its corner)
  never met the plate's taps (10 and 25). The top flange's first plate screw moves from 40 to 50 mm (at 40 the slot,
  and parts.py's tap, run into the front gusset's screw hole) and sits 7.5 mm from the head face (was 6.0: the Ø11.4
  c'sink left 0.65 mm to the edge). The gussets' top-edge screws sit 25 and 40 mm out (were 15 and 40): at 15 the top
  slot crossed the vertical edge's slot and cut the corner off (OSH Cut found 3 parts in the DXF).
- **After OSH Cut's own check** (run by the quotes worker on the 03:19 files): the bent C-channel target stand (MK-18a)
  collided with the press brake, so it is a 1/4 in. plate on four bought M5 x 45 male-female hex standoffs in the deck's
  gland taps (target plate holes back at (+-24, +-24)); the bent 3/16 in. bracket (MK-09c) lacked flange support at
  OSH Cut's 4.0 mm radius and cannot grow, so it is bought angle on the drill press; MK-01's M3 taps were too deep (hand
  taps); MK-09e had 3 contours (fixed above); MK-12 and MK-17b are each one bent solid of uniform thickness. MK-12's
  carriage slot ended 0.2 mm from the top/skirt bend: it now runs on through the bend and 1 mm into the skirt, so that
  bend is on the two end bridges (6 and 16 mm) and the slot opens 2.8 mm down the skirt. MK-15b is 0.050 + 3/8 + 3/8 in.
  (the quote ran the earlier 3/4 in. layer). Every layer now passes the catalog rules and the one-part-per-file check;
  OSH Cut's own check has to be re-run on the new files.
- **Window stack.** MK-02b is three layers: a 0.032 in. 5052 spacer is the 0.7 recess (gasket squeeze 18 %, was 25 %), a
  3/16 in. plate with the Ø88 bore and the c'sinks, and a 1/8 in. Ø91 x Ø88 spigot ring bonded on. The tube then sits
  0.42 mm lower (its top keeps 2.6 mm of the collar's spigot, or turn it 0.4 longer). MK-02c is 1/4 in. (0.35 thicker
  downward); the holder is 3/16 + 0.063 + 3/8 in. (15.89, was 16.52) hung from it, so the slide sits 0.65 mm higher
  (ft_model's slide is moved with it in `world_parts`) and the holder's bottom 0.28 mm higher. The 0.063 in. spacer
  gives the 1.1 slide 0.3-0.7 mm of play; 0.050 in. sheet (1.27 +-0.18) could pinch it.
- **Piston stage.** Bracket plate 3/8 in.; the riser is two 3/8 in. plates on a 0.050 in. shim (OSH Cut's minimum
  hole in 3/4 in. is 4.8 mm, over the M5 tap drill). The stack is 29.85 (was 30.0): the stage sits 0.15 mm lower; with
  +-0.43 mm a plate, measure and pick the shim.
- **Stay machined, and why** (see the table): MK-07 (rod-seal glands), MK-10a (no 3-3/4 in. tube at OSH Cut; its 3.5 in.
  clips the beam, its 4 in. needs both spigots re-cut), MK-10c (lens seat), MK-20c (C-mount threads, wedge angles),
  MK-22b (a clamp bore along the block with two M6 through its height in the same plane). Simplified: MK-02a and MK-19
  from laser-cut blanks (MK-02a 2 -> 1 setup), MK-15c with the lead pocket opened to the bottom and the clamp-screw hole
  on the drill press (4 -> 2 setups); a stacked MK-15c was rejected because every bolted joint attenuates the
  acoustic emission between the rod and the AE face.
- **Tight spots to watch:** the 3/8 in. front gusset is 0.44 mm from the by-eye input-mirror block (each face sits
  0.76 mm further out than ft_model's 8 mm gusset); 1/4 in. gussets would give about 2 mm and stay inside
  the machined envelope, at 20 % less in-plane stiffness. Small holes: several tapped holes are under OSH Cut's
  recommended diameter (half the thickness) but over its minimum (taper possible); walls at the M3/M4 holes near the
  Ø120 rims (1.3-1.6 mm) are as the machined parts had them.
- Not done: OSH Cut's taps list (`/api/hardware`, `/api/taps`) was not queried, so tap-drill sizes are ISO (M3 2.5,
  M4 3.3, M5 4.2, M6 5.0); SendCutSend wants its own (M3 2.60 ... M6 5.16), so re-draw before sending there. Bend radii
  are taken as 1 t (OSH Cut's catalog gives k, not r): upload bent parts as STEP and let OSH Cut set the flat. The
  bent parts' containment excess is their inside bend fillets (and MK-12's 0.036 in. gauge, 0.914 for 0.91).
"""


if __name__ == "__main__":
    if "--check" in sys.argv:
        check_world()
        write_md()
    else:
        main()
        write_md()
