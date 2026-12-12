"""FT-1's made parts as flat parts, worker B (#294): the Ø40 bed, the T3 bed and their recoaters, gas parts and cups.

Each machined piece from ../fab/parts.py is either redesigned as laser-cut (and where needed bent) sheet and plate that
OSH Cut (first) or SendCutSend can make in days, or kept machined with its simplest version. Every flat part is built in
the machined piece's own part frame, so the two can be compared solid for solid (containment), and placed in
ft_model's world frame where it takes space the machined piece did not (world_parts, for ft_checks).

    /tmp/venv/bin/python desktop-lpbf/fast-track/flat/flat_b.py        # builds and exports everything below

writes flat/out/dxf/<pid>.dxf (flat pattern, 1:1 mm: cut geometry on layer 0, bend lines on layer BEND),
flat/out/step/<pid>.step (the part as made, bent if bent), flat/out/step-machined/<pid>.step (pieces that stay
machined, or their simplified version, for a CNC quote), flat/out/flat_b.json and flat/out/flat_b.md.

Vendor data: OSH Cut's public API (materials, read 2026-12-11 into /tmp/osh-api/materials.json; the rows used are
copied into SHEETS below so this file runs without it). Nothing here contacts a vendor.
"""
from __future__ import annotations

import dataclasses
import json
import math
import pathlib
import sys

import cadquery as cq
from shapely.geometry import MultiPolygon, Point, Polygon
from shapely.geometry import box as sbox
from shapely.ops import unary_union

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(FT / "fab"))
import parts as PT  # noqa: E402  (fab/parts.py: importing it builds nothing)

M = PT.M
P, T3, RC150, D25 = PT.P, PT.T3, PT.RC150, PT.D25
IN = 25.4
V = cq.Vector

# --------------------------------------------------------------------------------------------------------------------
# OSH Cut sheet rows used here (API materialSheets, 2026-12-11): thickness (in), tolerance, bend, tap, csk, min hole,
# min recommended hole, min recommended wall (in), k-factor. Catalog names are OSH Cut's materialTypes "name".
# --------------------------------------------------------------------------------------------------------------------
MAT = {"5052": "Aluminum 5052 H32", "6061": "Aluminum 6061 T6", "304-1": "Stainless Steel 304, #1 finish",
       "304-2B": "Stainless Steel 304, #2B finish"}
SHEETS = {
    ("5052", 0.032): ('+/- 0.003"', 1, 1, 0, 0.01, 0.02, 0.02, 0.4),
    ("5052", 0.063): ('+/- 0.006"', 1, 1, 1, 0.01575, 0.0315, 0.021, 0.4),
    ("5052", 0.08): ('+/- 0.007"', 1, 1, 1, 0.02, 0.04, 0.0266667, 0.4),
    ("5052", 0.09): ('+ 0.013", - 0.005"', 1, 1, 1, 0.0225, 0.045, 0.03, 0.4),
    ("5052", 0.1): ('+ 0.013", - 0.005"', 1, 1, 1, 0.025, 0.05, 0.0333333, 0.4),
    ("5052", 0.125): ('+/- 0.007"', 1, 1, 1, 0.03125, 0.0625, 0.0416667, 0.4),
    ("5052", 0.16): ('+/- 0.01"', 1, 1, 1, 0.04, 0.08, 0.0533333, 0.4),
    ("5052", 0.188): ('+/- 0.01"', 1, 1, 1, 0.047, 0.094, 0.0626667, 0.4),
    ("5052", 0.25): ('+/- 0.01"', 1, 1, 1, 0.0625, 0.125, 0.0833333, 0.4),
    ("6061", 0.09): ('+ 0.013", - 0.005"', 0, 1, 1, 0.0225, 0.045, 0.03, None),
    ("6061", 0.125): ('+ 0.008", - 0.005"', 0, 1, 1, 0.03125, 0.0625, 0.0416667, None),
    ("6061", 0.25): ('+/- 0.01"', 0, 1, 1, 0.0625, 0.125, 0.0833333, None),
    ("304-1", 0.25): ('+/- 0.01"', 1, 1, 1, 0.0625, 0.125, 0.0833333, 0.45),
}
TOL_MM = {('+/- 0.003"'): (0.076, 0.076), ('+/- 0.006"'): (0.152, 0.152), ('+/- 0.007"'): (0.178, 0.178),
          ('+ 0.013", - 0.005"'): (0.330, 0.127), ('+/- 0.01"'): (0.254, 0.254), ('+ 0.008", - 0.005"'): (0.203, 0.127)}
LASER_TOL = 0.13          # mm, laser profile (about +-0.005 in.)
FRAGILE = {0.032: (0.2 * IN, 10), 0.063: (0.15 * IN, 10), 0.08: (0.15 * IN, 10), 0.09: (0.15 * IN, 10),
           0.1: (0.15 * IN, 10), 0.125: (0.15 * IN, 10), 0.16: (0.1 * IN, 20), 0.188: (0.1 * IN, 20),
           0.25: (0.1 * IN, 10)}     # API fragile_feature_threshold (in.) and fragile_feature_aspect_ratio
TAP_DRILL = {"M2": 1.6, "M2.5": 2.05, "M3": 2.5, "M4": 3.3}     # parts.py / tools.py: hand-drilled and OSH Cut holes
TAP_DRILL_SCS = {"M2": 1.66, "M2.5": 2.11, "M3": 2.60, "M4": 3.41}   # SendCutSend's tap-drill holes to draw
CLEAR = PT.T.CLEAR
CSK = PT.T.CSK            # 90 deg countersink diameters at the face (M2 4.4, M3 6.9)


def sheet(mat, t_in, vendor="OSH Cut"):
    tol, bend, tap, csk, mh, mrh, mrw, k = SHEETS[(mat, t_in)]
    lo, hi = TOL_MM[tol][1], TOL_MM[tol][0]
    return dict(mat=mat, material=MAT[mat], thickness_in=t_in, t=round(t_in * IN, 3), tol=tol, t_min=t_in * IN - lo,
                t_max=t_in * IN + hi, bend=bool(bend), tap=bool(tap), csk=bool(csk), min_hole=mh * IN,
                min_rec_hole=mrh * IN, min_rec_wall=mrw * IN, k=k, vendor=vendor)


# --------------------------------------------------------------------------------------------------------------------
# geometry helpers
# --------------------------------------------------------------------------------------------------------------------
def rrect(x0, x1, y0, y1, r):
    if r <= 0:
        return sbox(x0, y0, x1, y1)
    return sbox(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=16)


def polys(g):
    if g.is_empty:
        return []
    return list(g.geoms) if isinstance(g, MultiPolygon) else [g]


def _wire(coords):
    pts = [V(x, y, 0) for x, y in list(coords)[:-1]]
    return cq.Wire.makePolygon(pts, close=True)


def extrude(g, holes, t):
    """shapely (Multi)Polygon + round holes [(u, v, d, ...)] -> solid(s) in the sheet frame, z 0..t"""
    sols = []
    for pg in polys(g):
        inner = [_wire(r.coords) for r in pg.interiors]
        for h in holes:
            if pg.buffer(-1e-3).contains(Point(h["u"], h["v"])):
                inner.append(cq.Wire.makeCircle(h["d"] / 2, V(h["u"], h["v"], 0), V(0, 0, 1)))
        f = cq.Face.makeFromWires(_wire(pg.exterior.coords), inner)
        s = cq.Solid.extrudeLinear(f, V(0, 0, t))
        for h in holes:
            if h.get("csk") and pg.contains(Point(h["u"], h["v"])):
                cd = h["csk"]
                ztop = t if h.get("csk_face", "top") == "top" else 0.0
                sgn = -1 if ztop == t else 1
                cone = cq.Solid.makeCone(cd / 2 + 0.5, 0.0, cd / 2 + 0.5, V(h["u"], h["v"], ztop - sgn * 0.5),
                                         V(0, 0, sgn))
                s = s.cut(cone)
        sols.append(s)
    return sols[0] if len(sols) == 1 else cq.Compound.makeCompound(sols)


def place(shape, R, t):
    """sheet frame -> part frame: p_part = R p_sheet + t (R a proper rotation)"""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.gp import gp_Trsf
    det = (R[0][0] * (R[1][1] * R[2][2] - R[1][2] * R[2][1]) - R[0][1] * (R[1][0] * R[2][2] - R[1][2] * R[2][0])
           + R[0][2] * (R[1][0] * R[2][1] - R[1][1] * R[2][0]))
    assert abs(det - 1.0) < 1e-9, "placement must be a rotation"
    tr = gp_Trsf()
    tr.SetValues(R[0][0], R[0][1], R[0][2], t[0], R[1][0], R[1][1], R[1][2], t[1], R[2][0], R[2][1], R[2][2], t[2])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())


I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
YZ_PLUS_X = ((0, 0, 1), (1, 0, 0), (0, 1, 0))       # sheet (u, v, w) -> part (w, u, v): plate in y-z, thickness +x
YZ_MINUS_X = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))    # sheet (u, v, w) -> part (-w, -u, v): thickness -x


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def vol(s):
    try:
        return s.Volume()
    except Exception:  # noqa: BLE001
        return float("nan")


def cut_vol(a, b):
    try:
        return a.cut(b).Volume()
    except Exception:  # noqa: BLE001
        return float("nan")


# --------------------------------------------------------------------------------------------------------------------
# the flat part record
# --------------------------------------------------------------------------------------------------------------------
@dataclasses.dataclass
class Flat:
    pid: str
    name: str
    sh: dict                         # sheet(): material and thickness
    geom: object = None              # shapely (Multi)Polygon in the sheet frame (u, v), without the round holes
    holes: list = dataclasses.field(default_factory=list)   # dict(u, v, d (as cut), kind, size, csk, face, note)
    R: tuple = I3                    # sheet -> part frame
    t0: tuple = (0.0, 0.0, 0.0)
    qty: int = 1
    spare: bool = False
    process: str = "laser-cut"
    bends: list = dataclasses.field(default_factory=list)   # dict(angle, inside_r, flange, line=((u0, v0), (u1, v1)))
    solid3d: object = None           # as made in the part frame (bent parts: built directly)
    pieces: int = 1                  # separate pieces cut from this layer's pattern
    approx_step: bool = False        # the STEP is an approximate shape (fit only), not a sheet-metal model
    vendor_step: object = None       # the STEP to upload when it differs from solid() (folded sheet)
    notes: list = dataclasses.field(default_factory=list)
    hand: list = dataclasses.field(default_factory=list)

    def solid(self):
        if self.solid3d is not None:
            return self.solid3d
        return place(extrude(self.geom, self.holes, self.sh["t"]), self.R, self.t0)

    def flat_size(self):
        b = self.geom.bounds
        return [round(b[2] - b[0], 2), round(b[3] - b[1], 2), self.sh["t"]]

    def taps(self):
        d = {}
        for h in self.holes:
            if h["kind"] == "tap":
                d[h["size"]] = d.get(h["size"], 0) + 1
        return d

    def csks(self):
        d = {}
        for h in self.holes:
            if h.get("csk"):
                d[h["size"]] = d.get(h["size"], 0) + 1
        return d

    def dfm(self):
        """hole sizes and wall widths against the vendor's limits (OSH Cut's API rows)"""
        out = []
        sh = self.sh
        for h in self.holes:
            if h["d"] < sh["min_hole"] - 1e-6:
                out.append("hole %.2f under OSH Cut's minimum %.2f" % (h["d"], sh["min_hole"]))
            elif h["d"] < sh["min_rec_hole"] - 1e-6:
                out.append("hole %.2f (%s) under the recommended %.2f (0.5 x t): allowed, expect taper"
                           % (h["d"], h["size"], sh["min_rec_hole"]))
        g = self.geom
        for h in self.holes:
            g = g.difference(Point(h["u"], h["v"]).buffer(h["d"] / 2, quad_segs=16))
        w = sh["min_rec_wall"]
        # opening with mitred joins keeps square convex corners, so only webs narrower than w lose area
        lost = g.area - g.buffer(-w / 2 + 0.01, join_style=2).buffer(w / 2 - 0.01, join_style=2).intersection(g).area
        if lost > 0.5:
            out.append("%.1f mm2 of web narrower than the recommended wall %.2f (t/3)" % (lost, w))
        fw, far = FRAGILE.get(sh["thickness_in"], (None, None))
        if fw and sh["vendor"] == "OSH Cut":
            narrow = g.difference(g.buffer(-fw / 2 + 0.01, join_style=2).buffer(fw / 2 - 0.01, join_style=2))
            for q in polys(narrow):
                w_ = 2 * q.area / q.length if q.length else 0.0         # a strip's width, about
                if q.area > 5.0 and w_ > 0 and q.area / w_ ** 2 > far:
                    out.append("a %.1f mm wide strip about %.0f mm long: under OSH Cut's fragile-feature width %.2f "
                               "with an aspect over %d, so its check may flag it as fragile (it can warp under the "
                               "laser)" % (w_, q.area / w_, fw, far))
                    break
        if self.bends and not sh["bend"]:
            out.append("bent, but OSH Cut does not bend this sheet")
        if self.taps() and not sh["tap"]:
            out.append("tapped, but this sheet takes no taps")
        if self.csks() and not sh["csk"]:
            out.append("countersunk, but this sheet takes no countersinks")
        if any(s in ("M2", "M2.5") for s in self.taps()) and sh["vendor"] == "OSH Cut":
            out.append("M2 is not on OSH Cut's tap list: SendCutSend")
        return sorted(set(out))

    def dxf(self, path):
        import ezdxf
        doc = ezdxf.new("R2010")
        doc.units = ezdxf.units.MM
        if "BEND" not in doc.layers:
            doc.layers.add("BEND", color=1)
        msp = doc.modelspace()
        for pg in polys(self.geom):
            msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in pg.exterior.coords[:-1]], close=True,
                               dxfattribs={"layer": "0"})
            for r in pg.interiors:
                msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in r.coords[:-1]], close=True,
                                   dxfattribs={"layer": "0"})
        for h in self.holes:
            msp.add_circle((round(h["u"], 4), round(h["v"], 4)), round(h["d"] / 2, 4), dxfattribs={"layer": "0"})
        for b in self.bends:
            (u0, v0), (u1, v1) = b["line"]
            msp.add_line((u0, v0), (u1, v1), dxfattribs={"layer": "BEND"})
        doc.saveas(str(path))

    def record(self):
        return dict(pid=self.pid, name=self.name, process=self.process, vendor_first=self.sh["vendor"],
                    material=self.sh["material"], thickness_in=self.sh["thickness_in"], thickness_mm=self.sh["t"],
                    thickness_tol=self.sh["tol"], qty=self.qty, pieces_per_pattern=self.pieces, spare=self.spare,
                    bends=[{k: v for k, v in b.items() if k != "line"} for b in self.bends],
                    taps={k: v for k, v in self.taps().items()},
                    tap_face="either (through)" if self.taps() else "",
                    csk={k: v for k, v in self.csks().items()},
                    csk_face=sorted(set(h.get("csk_face", "top") for h in self.holes if h.get("csk"))),
                    hardware={}, flat_size_mm=self.flat_size(), dxf="flat/out/dxf/%s.dxf" % self.pid,
                    step="flat/out/step/%s%s.step" % (self.pid, "-shape" if self.approx_step else ""),
                    upload="DXF + the bend table" if self.approx_step else ("STEP" if self.bends else "DXF"),
                    dfm_notes=self.dfm() + self.notes)


def hole(u, v, d, kind="plain", size="", csk=None, face="top", note=""):
    return dict(u=u, v=v, d=d, kind=kind, size=size, csk=csk, csk_face=face, note=note)


def screw_hole(u, v, size, kind, vendor="OSH Cut"):
    """kind: clear | tap | csk (OSH Cut: draw the clearance, the 90 deg countersink is called out)"""
    if kind == "tap":
        return hole(u, v, (TAP_DRILL_SCS if vendor == "SendCutSend" else TAP_DRILL)[size], "tap", size)
    if kind == "csk":
        return hole(u, v, CLEAR[size], "csk", size, csk=CSK[size])
    return hole(u, v, CLEAR[size], "clear", size)


def xy_layer(pid, name, sh, geom, holes, z0, **kw):
    return Flat(pid, name, sh, geom=geom, holes=holes, R=I3, t0=(0.0, 0.0, z0), **kw)


# --------------------------------------------------------------------------------------------------------------------
# priority 1: the Ø40 bed
# --------------------------------------------------------------------------------------------------------------------
def half(g):
    """the +x piece of a layer the slot and the tube socket cut in two (the layer is symmetric about x 0)"""
    ps = [q for q in polys(g) if q.centroid.x > 0]
    assert len(ps) == 1
    return ps[0]


def with_mirror(L):
    """as made: every layer, plus the turned-over copy of each half-layer (qty 2) on the -x side"""
    out = []
    for f in L:
        s = f.solid()
        out.append(s)
        if f.qty == 2 and f.pid.endswith("-2"):
            zm = f.t0[2] + f.sh["t"] / 2
            out.append(place(s, ((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (0.0, 0.0, 2 * zm)))
    return out


def cbore_notches(scr, x_end, d=6.5):
    """Ø6.5 counterbores for the M3 heads, run out through the body's end: a round one at x 27 (29.5) would leave a
    0.25 mm sliver to the end at x 30.5 (33), as the machined part's does, which a laser cannot leave"""
    return unary_union([Point(x, y).buffer(d / 2, quad_segs=32).union(
        sbox(min(x, math.copysign(x_end + 1.0, x)), y - d / 2, max(x, math.copysign(x_end + 1.0, x)), y + d / 2))
        for x, y in scr])


def mk11a_flat():
    """slot nozzle 45 x 4 as a 4-layer laminate (5052): the slot's height is layer 2's sheet thickness"""
    out = sbox(-30.5, -46, 30.5, -27).union(sbox(-5.0, -52.0, 5.0, -45.5))
    plen = rrect(-22.5, 22.5, -39.0, -29.0, 1.6)
    plen13 = rrect(-22.5, 22.5, -39.0, -31.0, 1.6)        # layers 1 and 3: a 4 mm front wall (2 x 45 is a fragile strip)
    slot = sbox(-22.5, -30.6, 22.5, -26.0)                # through the 2 mm front wall, over the plenum's front corners
    chan = sbox(-3.2, -53.0, 3.2, -41.0)                  # the 1/4 in. feed tube's socket, open at the boss face
    throat = sbox(-2.25, -41.5, 2.25, -38.5)              # 4.5 wide: the tube's end stops on it (tube ID 4.57)
    scr = [(-27.0, -33.5), (27.0, -33.5)]
    s1, s2, s3, s4 = sheet("5052", 0.08), sheet("5052", 0.16), sheet("5052", 0.125), sheet("5052", 0.1)
    z1 = s1["t"]
    z2 = z1 + s2["t"]
    z3 = z2 + s3["t"]
    L = [xy_layer("MK-11a-1", "nozzle layer 1: floor frame round the plenum (the slot's floor)", s1,
                  out.difference(plen13), [screw_hole(x, y, "M3", "clear") for x, y in scr], 0.0),
         xy_layer("MK-11a-2", "nozzle layer 2: the slot layer (slot 45 x %.2f), plenum, feed socket: one half, "
                  "x2 (the second turned over for the -x side)" % s2["t"], s2,
                  half(out.difference(unary_union([plen, slot, chan, throat]))),
                  [screw_hole(x, y, "M3", "clear") for x, y in scr if x > 0], z1, qty=2),
         xy_layer("MK-11a-3", "nozzle layer 3: plenum and the feed socket's upper part", s3,
                  out.difference(unary_union([plen13, chan, throat])), [screw_hole(x, y, "M3", "clear") for x, y in scr],
                  z2),
         xy_layer("MK-11a-4", "nozzle layer 4: cap, Ø6.5 counterbores (open to the ends) for M3 low-head screws",
                  s4, out.difference(cbore_notches(scr, 30.5)), [], z3)]
    return L


def mk11b_flat():
    out = sbox(-33.0, 27.0, 33.0, 40.0).union(sbox(-8.0, 39.5, 8.0, 48.0))
    plen = rrect(-25.0, 25.0, 29.0, 36.0, 1.6)
    plen13 = rrect(-25.0, 25.0, 31.0, 36.0, 1.6)          # layers 1 and 3: a 4 mm front wall
    win = sbox(-25.0, 26.0, 25.0, 30.6)
    chan = sbox(-4.8, 39.0, 4.8, 49.0)                    # 3/8 in. exhaust tube's socket, the tube on the block top
    throat = sbox(-3.8, 35.5, 3.8, 39.5)                  # 7.6 wide: the tube stops on it (tube ID 7.75)
    scr = [(-29.5, 33.5), (29.5, 33.5)]
    s1, s2, s3, s4 = sheet("5052", 0.08), sheet("5052", 0.25), sheet("5052", 0.125), sheet("5052", 0.09)
    z1 = s1["t"]
    z2 = z1 + s2["t"]
    z3 = z2 + s3["t"]
    tube = unary_union([plen, chan, throat])
    tube13 = unary_union([plen13, chan, throat])
    return [xy_layer("MK-11b-1", "collector layer 1: frame round the plenum and the tube socket (the window's floor)",
                     s1, out.difference(tube13), [screw_hole(x, y, "M3", "clear") for x, y in scr], 0.0),
            xy_layer("MK-11b-2", "collector layer 2: the inlet window layer (50 x %.2f), plenum, tube socket: one "
                     "half, x2 (the second turned over for the -x side)" % s2["t"], s2,
                     half(out.difference(unary_union([tube, win]))),
                     [screw_hole(x, y, "M3", "clear") for x, y in scr if x > 0], z1, qty=2),
            xy_layer("MK-11b-3", "collector layer 3: plenum and the tube socket's top", s3, out.difference(tube13),
                     [screw_hole(x, y, "M3", "clear") for x, y in scr], z2),
            xy_layer("MK-11b-4", "collector layer 4: cap, Ø6.5 counterbores (open to the ends) for M3 low-head "
                     "screws", s4, out.difference(cbore_notches(scr, 33.0)), [], z3)]


def cup_flat(pid, x0, x1, y0, y1, h, wall=1.6):
    """overflow cup as a bonded stack: a 0.063 in. bottom and 0.188 in. frames (walls 1.6, OSH Cut's minimum for
    0.188 in. is 1.59)"""
    # the machined cups' R1 corners stand 0.3-0.6 mm outside the deck cut-out's R4 corners (parts.deck_cutout: MK-16
    # 0.56 mm2 of outline outside it, MK-30 2.3 mm2): the flat cups follow the cut-out, 0.2 mm inside it
    outer = rrect(x0, x1, y0, y1, 1.0).intersection(PT.deck_cutout(10.0, True)[1].buffer(-0.2, quad_segs=16))
    inner = rrect(x0 + wall, x1 - wall, y0 + wall, y1 - wall, 1.0)
    sb, sf = sheet("5052", 0.063), sheet("5052", 0.188)
    L = [xy_layer(pid + "-1", "cup bottom plate", sb, outer, [], 0.0)]
    z = sb["t"]
    n = int((h - sb["t"]) // sf["t"])
    L.append(xy_layer(pid + "-2", "cup frame, %d alike, stacked" % n, sf, outer.difference(inner), [], z, qty=n))
    return L, n, z


def mk16_flat():
    h = P["so_l"] + P["deck_t"] - 1.0
    L, n, z = cup_flat("MK-16", 20.25, 30.75, -24.75, 24.75, h)
    return L, n, z


def mk30_flat():
    cy = T3["c"][1]
    h = P["so_l"] + P["deck_t"] - 1.0
    xc = (T3["ovf_x"][0] + T3["ovf_x"][1]) / 2
    return cup_flat("MK-30", xc - 5.2, xc + 5.2, cy - 30.5, cy + 30.5, h)


def disc_blank(pid, name, D_drawn, holes_r, angles, qty, faced=6.0):
    sh = sheet("6061", 0.25)
    g = Point(0, 0).buffer(D_drawn / 2, quad_segs=64)
    hs = [hole(*PT.polar(holes_r, a), 2.4, "plain", "M2", note="M2 flat head: countersink by hand after facing")
          for a in angles]
    f = xy_layer(pid, name, sh, g, hs, 0.0, qty=qty, spare=True)
    return f


def mk05_flat():
    return disc_blank("MK-05", "substrate disc blank Ø39.60 (laser-cut 1/4 in. 6061; top faced to 6.00 on the lathe)",
                      39.60, 17.1, [90 + 120 * k for k in range(3)], 10)


def mk08c_flat(top=12.0, zs=9.0):
    """the Ø40 cord clamp as three plates in the y-z plane, stacked out from wall A (part x 0 at the wall): the middle
    plate's lower edge is the cord groove's roof, the outer two its sides"""
    hw = P["hopper"][1]
    sa, sb = sheet("5052", 0.032, "SendCutSend"), sheet("6061", 0.09, "SendCutSend")
    zm = 1.5 + 1.6                       # groove roof (the machined slot's 3.1)
    w2 = sb["t"] / 2
    zl = 1.5 + math.sqrt(1.6 ** 2 - w2 ** 2)   # sides' lower edge: the Ø3.2 cord touches both edges and the roof
    side = sbox(-hw / 2, zl, hw / 2, top)
    mid = sbox(-hw / 2, zm, hw / 2, top)
    x1 = sa["t"]
    x2 = x1 + sb["t"]
    return [Flat("MK-08c-1", "cord clamp, wall-side plate", sa, geom=side,
                 holes=[screw_hole(u, zs, "M2", "clear") for u in (-15.0, 15.0)], R=YZ_PLUS_X, t0=(0.0, 0.0, 0.0)),
            Flat("MK-08c-2", "cord clamp, middle plate (M2 tapped; its edge is the groove's roof)", sb, geom=mid,
                 holes=[screw_hole(u, zs, "M2", "tap", "SendCutSend") for u in (-15.0, 15.0)], R=YZ_PLUS_X,
                 t0=(x1, 0.0, 0.0)),
            Flat("MK-08c-3", "cord clamp, outer plate (clearance for the M2 x 4 tips)", sa, geom=side,
                 holes=[screw_hole(u, zs, "M2", "clear") for u in (-15.0, 15.0)], R=YZ_PLUS_X, t0=(x2, 0.0, 0.0))], zl


def arm_flat(pid, name, y0, y1, y_hole):
    sh = sheet("6061", 0.25)
    g = sbox(-8.0, y0, 8.0, y1)
    return Flat(pid, name, sh, geom=g, holes=[screw_hole(0.0, y_hole, "M3", "csk")], R=I3, t0=(0.0, 0.0, 0.0),
                hand=[("drill 2.5 x 8 and tap M3 x 6 the two holes in the hopper end (x +-4, 4 mm above the underside) "
                       "through a drill guide", 15.0)])


BR_T = sheet("304-1", 0.25)
BR_RI = BR_T["t"]                 # inside bend radius taken as 1 x t (OSH Cut's press brake; check their quote)
BR_FOOT_END = 19.5                # foot to yr + 19.5 (machined + 18): the countersink at +15 keeps 1 mm to the end


def bracket_flat(pid, name, yr, z_car, z_top, rows):
    """L bracket bent from 1/4 in. 304: the upright's outer face where the machined upright's was (y yr - 22), the foot
    on the carriage (z z_car). Part frame: x about the hopper center, y world, z from the powder plane."""
    t, ri = BR_T["t"], BR_RI
    ro = ri + t
    k = BR_T["k"]
    yw0, yf1 = yr - 22.0, yr + BR_FOOT_END
    foot = box(-20, 20, yw0 + ro, yf1, z_car, z_car + t)
    upr = box(-20, 20, yw0, yw0 + t, z_car + ro, z_top)
    ax = (-20.0, yw0 + ro, z_car + ro)
    ann = cq.Solid.makeCylinder(ro, 40.0, V(*ax), V(1, 0, 0)).cut(cq.Solid.makeCylinder(ri, 40.0, V(*ax), V(1, 0, 0)))
    ann = ann.intersect(box(-20, 20, yw0 - 1, yw0 + ro, z_car - 1, z_car + ro))
    s = foot.fuse(upr).fuse(ann).clean()
    s = s.cut(box(-8.05, 8.05, yw0 - 1, yw0 + t + 1, z_top - 8.0, z_top + 1))
    y_tap = yw0 + t / 2          # the arm's M3 is drilled and tapped by hand into the upright's edge (not in the STEP)
    holes_xy = [(x, yr + r) for x in (-15.0, 15.0) for r in rows]
    for x, y in holes_xy:
        s = s.cut(cq.Solid.makeCylinder(CLEAR["M3"] / 2, t + 2, V(x, y, z_car - 1), V(0, 0, 1)))
        s = s.cut(cq.Solid.makeCone(CSK["M3"] / 2 + 0.5, 0.0, CSK["M3"] / 2 + 0.5, V(x, y, z_car + t + 0.5),
                                    V(0, 0, -1)))
    # flat pattern: v 0 at the foot's free end, up through the bend to the upright's top (the notch)
    Lf = yf1 - (yw0 + ro)
    BA = math.pi / 2 * (ri + k * t)
    Lu = z_top - (z_car + ro)
    Ltot = Lf + BA + Lu
    g = Polygon([(-20, 0), (20, 0), (20, Ltot), (8.05, Ltot), (8.05, Ltot - 8.0), (-8.05, Ltot - 8.0), (-8.05, Ltot),
                 (-20, Ltot)])
    hs = [hole(x, yf1 - y, CLEAR["M3"], "csk", "M3", csk=CSK["M3"], face="inside of the bend (the foot's top)")
          for x, y in holes_xy]
    f = Flat(pid, name, BR_T, geom=g, holes=hs, solid3d=s, process="laser-cut, bent 90 deg (press brake)",
             bends=[dict(angle=90.0, inside_radius_mm=round(ri, 2), k_factor=k, bend_allowance_mm=round(BA, 2),
                         flanges_mm=[round(yf1 - yw0, 2), round(z_top - z_car, 2)], line=((-20.0, Lf + BA / 2),
                                                                                         (20.0, Lf + BA / 2)))],
             hand=[("drill 2.5 x 8 and tap M3 x 6 into the upright's top edge at the notch floor (the arm screw), "
                    "drill guide", 10.0)])
    f.notes.append("bend line %.2f from the foot's end; flat %.1f x 40; flanges %.1f (foot, outside) and %.1f (upright, "
                   "outside); countersinks %.1f mm from the bend's tangent" % (Lf + BA / 2, Ltot, yf1 - yw0,
                                                                                 z_top - z_car,
                                                                                 min(y for _, y in holes_xy) - CSK["M3"] / 2
                                                                                 - (yw0 + ro)))
    return f, y_tap


def mk08_parts():
    hl, hw, hh = P["hopper"]
    yr = RC150["y"]
    z_car = PT.L_BOX["deck_top"] + P["rc_h"]
    br, y_tap = bracket_flat("MK-08e", "carriage bracket, bent 1/4 in. 304 (foot on the X-LSM150B carriage)", yr, z_car,
                             hh, (5.0, 15.0))
    arm = arm_flat("MK-08d", "hopper arm, 1/4 in. 6061 plate", hw / 2, yr - 14.0, y_tap)
    return br, arm, y_tap


def mk28_parts():
    hl, hw, hh = T3["hopper"]
    yr = RC150["y"]
    z_car = PT.L_BOX["deck_top"] + P["rc_h"]
    br, y_tap = bracket_flat("MK-28e", "T3 carriage bracket, bent 1/4 in. 304 (upright %.0f tall)" % (hh - z_car), yr,
                             z_car, hh, (5.0, 15.0))
    arm = arm_flat("MK-28d", "T3 hopper arm, 1/4 in. 6061 plate", T3["c"][1] + hw / 2, yr - 14.0, y_tap)
    return br, arm, y_tap


def mk28c_flat():
    """the T3 cord clamp as three plates (hopper frame: wall A's outside face at x -hl/2, the clamp outward)"""
    hl, hw, hh = T3["hopper"]
    zcs = T3["hopper_v"] + 6.0
    top = zcs + 6.0
    sa, sb = sheet("5052", 0.032, "SendCutSend"), sheet("6061", 0.09, "SendCutSend")
    zm = 3.1
    w2 = sb["t"] / 2
    zl = 1.5 + math.sqrt(1.6 ** 2 - w2 ** 2)
    side = sbox(-hw / 2, zl, hw / 2, top)
    mid = sbox(-hw / 2, zm, hw / 2, top)
    xw = -hl / 2
    x1 = xw - sa["t"]
    x2 = x1 - sb["t"]
    # YZ_MINUS_X maps sheet u to part -y: the clamp is symmetric in y
    return [Flat("MK-28c-1", "T3 cord clamp, wall-side plate", sa, geom=side,
                 holes=[screw_hole(u, zcs, "M2", "clear") for u in (-20.0, 20.0)], R=YZ_MINUS_X, t0=(xw, 0.0, 0.0)),
            Flat("MK-28c-2", "T3 cord clamp, middle plate (M2 tapped; its edge is the groove's roof)", sb, geom=mid,
                 holes=[screw_hole(u, zcs, "M2", "tap", "SendCutSend") for u in (-20.0, 20.0)], R=YZ_MINUS_X,
                 t0=(x1, 0.0, 0.0)),
            Flat("MK-28c-3", "T3 cord clamp, outer plate (clearance for the M2 x 4 tips)", sa, geom=side,
                 holes=[screw_hole(u, zcs, "M2", "clear") for u in (-20.0, 20.0)], R=YZ_MINUS_X, t0=(x2, 0.0, 0.0))]


def mk26_flat():
    cx, cy = T3["c"]
    u = 0.3                                                   # drawn 0.3 under a side
    sh = sheet("6061", 0.25)
    g = rrect(cx - 56 + u, cx + 56 - u, cy - 25.5 + u, cy + 25.5 - u, T3["plate_r"] - u)
    blank = xy_layer("MK-26", "T3 substrate blank 111.4 x 50.4 R4.6 (laser-cut 1/4 in. 6061; top faced to 6.00, blind "
                     "holes from below by hand)", sh, g, [], 0.0, qty=4, spare=True)
    sj = sheet("6061", 0.125)
    jh = ([hole(cx + a, cy + b, TAP_DRILL["M3"], "plain", "M3", note="drill guide for the M3 tap drill")
           for a, b in T3["sub_screws"]] +
          [hole(cx + a, cy + b, 4.2, "plain", "Ø4.2", note="drill guide for the dowel holes") for a, b in T3["dowels"]])
    jig = xy_layer("MK-26-J", "drill template for MK-26's blind holes (same outline: clamp both flush in a corner stop)",
                   sj, g, jh, -sj["t"], qty=1)
    return blank, jig


def mk29b_flat():
    return disc_blank("MK-29b", "Ø25 substrate disc blank Ø24.60 (laser-cut 1/4 in. 6061; top faced to 6.00)", 24.60,
                      PT.D25_DISC_R, [90.0, 270.0], 10)


def mk29d_flat():
    hl, hw = P["hopper"][0], P["hopper"][1]
    lx = hl - 2 * PT.SHEET_T - 0.4
    ly = hw / 2 - PT.SHEET_T - D25["insert_w"] / 2
    sh = sheet("6061", 0.25)
    return xy_layer("MK-29d", "hopper outlet insert %.2f x %.2f, 1/4 in. 6061 (7.0 machined)" % (lx, ly), sh,
                    sbox(-lx / 2, -ly / 2, lx / 2, ly / 2), [], 0.0, qty=2)


def faced(f, H=6.0, extra_holes=()):
    """the laser blank as made: faced to H on the top"""
    s = f.solid().intersect(box(-200, 200, -200, 200, 0.0, H))
    for hcut in extra_holes:
        s = s.cut(hcut)
    return s


# --------------------------------------------------------------------------------------------------------------------
# sheet pieces already designed (MK-08a/b, MK-28a/b): re-exported with bend lines
# --------------------------------------------------------------------------------------------------------------------
def fold_wall(pc):
    """the hopper wall as formed from its flat pattern: one solid of even thickness, every bend with outside radius =
    inside radius + t, square-cut flange ends, holes where the DXF puts them (lip and end bends from the bend table)"""
    s = pc.sheet
    t = s["thickness"]
    hl, hw, hh = P["hopper"] if pc.pid.startswith("MK-08") else T3["hopper"]
    us = [p[0] for p in s["outline"]]
    vs = [p[1] for p in s["outline"]]
    v_lip, h_wall, u1 = min(vs), max(vs), max(us)
    # #413: the panel's half-width between its end bends from the outline (the lip's corners), not hw / 2. Since #349
    # parts.py's flats are hw - 2r (A) and hw - 2r - 2t (B) there, so A folds to hw inside and B's flanges nest in A's
    # end walls; folding them from hw / 2 made the panel 2r too long and cut r off each end wall (STEPs re-made in #413)
    hp = max(abs(u) for u, v in s["outline"] if abs(v - v_lip) < 1e-6)
    bl = [b for b in s["bends"] if "lip" in b["line"]][0]
    be = [b for b in s["bends"] if "lip" not in b["line"]][0]
    r = bl["inside_r"]
    a, ro = t + r, r + t
    th = math.radians(bl["angle"])
    L_l = -v_lip - bl["allowance"]
    L_f = u1 - hp - be["allowance"]
    e_ = 1e-3
    strip = Polygon(s["outline"]).intersection(Polygon([(hp + e_, -1e3), (hp + be["allowance"] - e_, -1e3),
                                                               (hp + be["allowance"] - e_, 1e3), (hp + e_, 1e3)]))
    vb0, vb1 = strip.bounds[1], strip.bounds[3]
    d = (-math.cos(th), math.sin(th))

    def arcpt(R, ang):
        return (-R * math.sin(ang), a - R * math.cos(ang))
    po, pi_ = arcpt(ro, th), arcpt(r, th)
    side = (cq.Workplane("YZ").moveTo(h_wall, 0).lineTo(0, 0).threePointArc(arcpt(ro, th / 2), po)
            .lineTo(po[0] + L_l * d[0], po[1] + L_l * d[1]).lineTo(pi_[0] + L_l * d[0], pi_[1] + L_l * d[1])
            .lineTo(*pi_).threePointArc(arcpt(r, th / 2), (0, t)).lineTo(h_wall, t).close().extrude(hp, both=True))
    c45 = math.sqrt(0.5)
    h2 = hp
    top = (cq.Workplane("XZ", origin=(0, (vb0 + vb1) / 2, 0))
           .moveTo(h2 + ro, a).threePointArc((h2 + ro * c45, a - ro * c45), (h2, 0))
           .lineTo(-h2, 0).threePointArc((-h2 - ro * c45, a - ro * c45), (-h2 - ro, a))
           .lineTo(-h2 - r, a).threePointArc((-h2 - r * c45, a - r * c45), (-h2, t))
           .lineTo(h2, t).threePointArc((h2 + r * c45, a - r * c45), (h2 + r, a)).close()
           .extrude((vb1 - vb0) / 2, both=True))
    ba = be["allowance"]
    g = Polygon(s["outline"])
    fp = g.intersection(Polygon([(h2 + ba, -1e3), (1e3, -1e3), (1e3, 1e3), (h2 + ba, 1e3)]))
    fm = g.intersection(Polygon([(-1e3, -1e3), (-h2 - ba, -1e3), (-h2 - ba, 1e3), (-1e3, 1e3)]))
    fp, fm = [MultiPolygon([q for q in getattr(x, "geoms", [x]) if q.geom_type == "Polygon" and q.area > 1e-6])
              for x in (fp, fm)]
    fp, fm = [x.geoms[0] if len(x.geoms) == 1 else x for x in (fp, fm)]
    flp = place(extrude(fp, [], t), ((0, 0, -1), (0, 1, 0), (1, 0, 0)), (h2 + r + t, 0, a - h2 - ba))
    flm = place(extrude(fm, [], t), ((0, 0, 1), (0, 1, 0), (-1, 0, 0)), (-(h2 + r + t), 0, a - h2 - ba))
    sh = side.val().fuse(top.val()).fuse(flp).fuse(flm)
    cut = []
    for u, v, dia in s["holes"]:
        if abs(u) <= h2 and v >= 0:
            cut.append(cq.Solid.makeCylinder(dia / 2, t + 2, cq.Vector(u, v, -1), cq.Vector(0, 0, 1)))
        elif abs(u) >= h2 + be["allowance"]:
            sg = 1 if u > 0 else -1
            dd = abs(u) - h2 - be["allowance"]
            cut.append(cq.Solid.makeCylinder(dia / 2, t + 2, cq.Vector(sg * (h2 + r - 1), v, a + dd),
                                             cq.Vector(sg, 0, 0)))
        else:
            raise ValueError("%s: hole at (%s, %s) in a bend" % (pc.pid, u, v))
    for c in cut:
        sh = sh.cut(c)
    sh = sh.clean()
    z0 = hh - h_wall
    if pc.pid.endswith("a"):
        return place(sh, YZ_PLUS_X, (-hl / 2, 0, z0))
    return place(sh, YZ_MINUS_X, (hl / 2, 0, z0))


def sheet_piece(pc):
    s = pc.sheet
    sh = dict(sheet("5052", 0.032), mat="304", material="304 stainless 0.030-0.031 in. (SendCutSend's 304)",
              thickness_in=0.031, t=s["thickness"], tol="SendCutSend gauge", vendor="SendCutSend", k=s["k_factor"],
              min_hole=0.5 * s["thickness"], min_rec_hole=0.5 * s["thickness"], min_rec_wall=s["thickness"] / 3,
              bend=True, tap=False, csk=False)
    g = Polygon(s["outline"])
    hs = [hole(u, v, d, "plain", "rivet 3/32" if abs(d - 2.5) < 0.01 else ("M3" if d > 3 else "M2")) for u, v, d in
          s["holes"]]
    xs = [p[0] for p in s["outline"]]
    vs = [p[1] for p in s["outline"]]
    hw = (P["hopper"] if pc.pid.startswith("MK-08") else T3["hopper"])[1]
    hp = max(abs(u) for u, v in s["outline"] if abs(v - min(vs)) < 1e-6)   # #413: the panel's half-width (see fold_wall)
    bl = []
    for b in s["bends"]:
        if b["line"].startswith(("lip", "V lip")):
            v = -b["allowance"] / 2
            bl.append(dict(angle=b["angle"], inside_radius_mm=b["inside_r"], k_factor=s["k_factor"],
                           bend_allowance_mm=b["allowance"], what=b["line"], line=((-hp, v), (hp, v))))
        else:
            sg = -1 if "-y" in b["line"] else 1
            u = sg * (hp + b["allowance"] / 2)
            v0 = 0.0 if "end" in b["line"] else 2.0
            bl.append(dict(angle=b["angle"], inside_radius_mm=b["inside_r"], k_factor=s["k_factor"],
                           bend_allowance_mm=b["allowance"], what=b["line"], line=((u, v0), (u, max(vs)))))
    f = Flat(pc.pid, pc.name, sh, geom=g, holes=hs, solid3d=pc.solid, process="laser-cut, bent (press brake)",
             bends=bl, vendor_step=fold_wall(pc))
    f.notes += ["the STEP is this DXF folded (one solid of even thickness, inside radius = t, k %.2f, from the bend "
                "table); the fit and containment checks use parts.py's shell, which has square corners" % s["k_factor"]]
    if pc.pid.endswith("b"):
        r_, t_ = s["bends"][0]["inside_r"], s["thickness"]
        f.notes += ["as folded, this wall's end flanges sit at +-(%.2f .. %.2f), inside wall a's end walls (+-(%.2f .. "
                    "%.2f)): its panel is 2t shorter than a's (parts.py, #349; folded from the flat's own panel width "
                    "since #413)" % (hp + r_, hp + r_ + t_, hw / 2, hw / 2 + t_)]
    f.notes += ["OSH Cut stocks 304 #2B at 0.036 in. (0.91) but not 0.030-0.031 in. (its 0.024 in. row is disabled): "
                "kept at SendCutSend as designed; at OSH Cut the pattern would need re-unfolding for 0.91 mm (k 0.45)"]
    if pc.pid == "MK-08a":
        f.notes += ["the two M2 cord-clamp holes sit 3.0 above the lip's bend line (edge 1.8 from it, under the usual "
                    "2t + r = 2.4): watch for distortion; they set the flat cord clamp's M2 height (z 9)"]
    return f


# --------------------------------------------------------------------------------------------------------------------
# containment: flat (as made) against the machined piece, in the part frame
# --------------------------------------------------------------------------------------------------------------------
def containment(flats_solids, machined, envelope):
    """flats_solids: as-made solids (they do not overlap one another). outside: volume of the flat parts outside the
    machined solid; outside_envelope: outside the machined piece's outer envelope (holes and channels filled)"""
    out = sum(cut_vol(s, machined) for s in flats_solids)
    out_env = sum(cut_vol(s, envelope) for s in flats_solids)
    common = sum(vol(s) - cut_vol(s, machined) for s in flats_solids)
    m_minus_f = vol(machined) - common
    return dict(outside_mm3=round(out, 1), outside_envelope_mm3=round(out_env, 1), machined_minus_flat_mm3=round(
        m_minus_f, 1), inside=bool(out_env < 1.0))


# --------------------------------------------------------------------------------------------------------------------
# the whole set
# --------------------------------------------------------------------------------------------------------------------
STAYS = {}    # filled by build(): pid -> (solid to quote, simplified?)


def _pieces():
    pcs = {}
    for pc in [*PT.mk03(), PT.mk04(), PT.mk05(), PT.mk06("box"), PT.mk06("box", "t3"), PT.mk06("box", "d25"),
               *PT.mk08_hopper(), PT.mk08_clamp(), PT.mk08_arm("box"), PT.mk08_bracket(), PT.mk11_nozzle(),
               PT.mk11_collector(), PT.mk16(), PT.mk17_buy(), *PT.mk24(), PT.mk25(), PT.mk26(), *PT.mk27(),
               *PT.mk28(), *PT.mk29(), PT.mk30()]:
        pcs[pc.pid] = pc
    return pcs


def setups_of(pc):
    return dict(mill=len(pc.setups), lathe_ops=len(pc.lathe))


def build():
    """every record and flat part: returns (records, flats {pid: Flat}, as_made {pid: [solids]}, machined_steps)"""
    pcs = _pieces()
    recs, flats, made, msteps = [], {}, {}, {}

    def add(pc, disposition, why, layers, *, hand_ops=(), setups_after=None, model_change="none", cfd_note="",
            as_made=None, envelope=None, stays_solid=None, simplest=""):
        for f in layers:
            flats[f.pid] = f
        rec = dict(pid=pc.pid, name=pc.name, state=pc.state, disposition=disposition, why=why,
                   layers=[f.record() for f in layers],
                   hand_ops=[dict(what=w, minutes=m) for w, m in list(hand_ops) + [h for f in layers for h in f.hand]],
                   setups_before=setups_of(pc), setups_after=setups_after if setups_after is not None else dict(
                       mill=0, lathe_ops=0), model_change=model_change)
        if simplest:
            rec["simplest_version"] = simplest
        if cfd_note:
            rec["cfd_note"] = cfd_note
        if layers and pc.solid is not None:
            sols = as_made if as_made is not None else [f.solid() for f in layers]
            made[pc.pid] = sols
            rec["containment"] = containment(sols, pc.solid, envelope if envelope is not None else pc.solid)
        if disposition in ("stays machined", "machined, simplified"):
            msteps[pc.pid] = stays_solid if stays_solid is not None else pc.solid
            rec["step_machined"] = "flat/out/step-machined/%s.step" % pc.pid
        recs.append(rec)
        return rec

    # ---------------- priority 1: the Ø40 bed ----------------
    pc = pcs["MK-03"]
    add(pc, "stays machined", "the 40.00 H7 bore (boring head, Ra 0.8, cylindricity 0.01) and the 0.02-flat powder-plane "
        "top on a 40 mm block: no sheet is 40 thick (OSH Cut's 6061 stops at 0.75 in.) and a laser edge holds +-0.13, "
        "not H7", [], setups_after=dict(mill=2, lathe_ops=0),
        simplest="drill the four Ø6.1 x 21 heater holes and the TC hole in the -X face on the drill press (vise, fence, "
                 "depth stop) instead of a third mill setup: 3 -> 2 mill setups",
        hand_ops=[("heater and thermocouple holes in the -X face on the drill press (vise and fence), 6.1 drill", 25.0)])
    pc = pcs["MK-03s"]
    add(pc, "stays machined", "Macor (machinable ceramic) standoffs: no laser or waterjet vendor cuts it to 12.70 "
        "+-0.02 lengths; lathe or diamond saw", [], setups_after=dict(mill=0, lathe_ops=3),
        simplest="diamond-saw 4 lengths off the 5/16 in. rod, drill 3.4, lap the ends together in a holder to 12.70 "
                 "(no change in setups: lathe work only)")
    pc = pcs["MK-04"]
    add(pc, "stays machined", "turned 39.80 0/-0.025 sliding fit in the H7 bore, rope groove, rod socket 12.95 H, "
        "heater holes: lathe work", [], setups_after=dict(mill=2, lathe_ops=4),
        simplest="the radial M3 set-screw hole on the drill press in a V-block (tap by hand): 3 -> 2 mill setups",
        hand_ops=[("radial M3 set-screw hole on the drill press in a V-block, tap by hand", 10.0)])
    f05 = mk05_flat()
    m05 = faced(f05, 6.0)
    pc = pcs["MK-05"]
    add(pc, "machined, simplified", "laser-cut blank from 1/4 in. 6061 (6.35 +-0.25) replaces turning, parting and the "
        "csk setup. The outline is left as cut: drawn Ø39.60 so the worst laser edge (+0.13) still clears the 40.000 "
        "bore by 0.135 a side (0.135-0.265 a side as cut, against 0.10 machined); the heater plate under it (MK-04, "
        "machined) keeps the 0.10 guide fit and the rope seal, so the substrate only has to stay inside it. The top "
        "(powder reference, flatness 0.02) still needs one facing pass: rolled plate is not 0.02 flat",
        [f05], setups_after=dict(mill=0, lathe_ops=1),
        hand_ops=[("face the top of each disc to 6.00 +-0.05 in soft jaws (lathe), 10 discs", 30.0),
                  ("countersink the 3 x Ø2.4 holes 90 deg for the M2 flat heads after facing (drill press, depth stop), "
                   "10 discs", 15.0), ("deburr the laser edge", 10.0)],
        as_made=[m05], envelope=PT.cyl(P["plate_d"] / 2, 0, P["sub_t"]), stays_solid=m05,
        model_change="MK-05 Ø39.60 (was 39.80): no assembly change; the stack height stays 6.00 after facing")
    for pid in ("MK-06a", "MK-06c", "MK-06d"):
        pc = pcs[pid]
        nn = sum(s.get("repeat", 1) for s in pc.setups if s["up"] == "-Y")
        add(pc, "stays machined", "seamless 304 tube rod: its OD is the rod seal's sealing surface (polished, no weld "
            "seam); OSH Cut's tube laser stocks welded tube only", [], setups_after=dict(mill=0, lathe_ops=2),
            simplest="cut the %s and drill the 2.5 set-screw dimple on the drill press in a V-block: all mill setups go"
                     % ("%d lead notches 3 wide with a slitting disc and a file, from marked lines" % nn if nn else
                        "no notches (Ø25 rod)"),
            hand_ops=[("lead notches by slitting disc and file, set-screw dimple on the drill press in a V-block",
                       10.0 + 8.0 * nn)])
    for pid in ("MK-08a", "MK-08b"):
        pc = pcs[pid]
        f = sheet_piece(pc)
        add(pc, "already sheet", "bent 0.79 mm 304 shell (parts.py's flat pattern): re-exported with bend lines on "
            "layer BEND and the bent STEP", [f], hand_ops=list(pc.manual), setups_after=dict(mill=0, lathe_ops=0))
    # cord clamp (Ø40)
    pc = pcs["MK-08c"]
    L08c, zl08 = mk08c_flat()
    add(pc, "flat", "three plates stacked out from wall A replace the milled bar: the middle plate's lower edge is the "
        "cord groove's roof (z 3.1) and the two 0.81 mm side plates hang %.2f lower, so the Ø3.2 cord sits on both "
        "edges and the roof with its center at z 1.5, x 1.96 (machined 1.5 and 2.0); groove 2.29 wide (machined "
        "3.2). The M2 move to z 9.0 to meet MK-08a's holes (3.0 above the lip's bend line in its flat pattern: the "
        "machined clamp's z 6 is on that bend), so the clamp runs up to z 12 (ft_model's top; the machined 10.5)"
        % (zl08 - 1.5), L08c,
        hand_ops=[("bond the outer plate to the middle one (high-temperature epoxy), RTV the cord into the groove", 15.0),
                  ("deburr", 5.0)],
        model_change="clamp z 2.62-12.0 (machined 1.5-10.5; ft_model 3-12), 3.91 thick (machined 4.0); M2 at z 9 "
                     "(machined 6, which missed MK-08a's holes)",
        envelope=box(0, 4.0, -P["hopper"][1] / 2, P["hopper"][1] / 2, 1.5, 10.5))
    br8, arm8, ytap8 = mk08_parts()
    pc = pcs["MK-08d"]
    add(pc, "flat", "laser-cut 1/4 in. 6061 plate (6.35 thick, machined 8): it sits on the bracket's notch floor (z 27) "
        "as before, and the hopper still hangs from MK-08a's screw holes, so the blade height does not change; the "
        "arm is half as stiff in bending (t^3) but a 69 mm cantilever of it deflects ~0.005 mm under a 1 N hopper. "
        "The bracket screw becomes an M3 flat head in an OSH Cut countersink, moved to y %.3f to meet the bent "
        "bracket's tap (the upright is 6.35 thick, so its centre is 0.825 mm forward)" % ytap8, [arm8],
        envelope=PT.box(-8, 8, P["hopper"][1] / 2, RC150["y"] - 14.0, 0, 8.0),
        hand_ops=[("deburr", 5.0)], model_change="arm 6.35 thick (z 27-33.35, was 27-35); bracket screw hole at y %.2f "
                                                  "(was %.2f), M3 x 10 flat head" % (ytap8, RC150["y"] - 18.0))
    pc = pcs["MK-08e"]
    add(pc, "flat", "L bent from 1/4 in. 304 #1 (OSH Cut bends 304 to 0.5 in.): upright EI 1.4x the machined 6061 "
        "8 mm upright's (E 193 vs 69 GPa), sideways 2.2x; the foot 6.35 thick (machined 6) leaves 1.65 mm under the "
        "stage shield (was 2.0). Inside bend radius = t (6.35), like the machined R6.5 fillet. The foot's four M3 "
        "move to the carriage rows at +5/+15 (MK-28e's; the -5 row would sit in the bend), flat heads in OSH Cut "
        "countersinks, and the foot runs 1.5 mm longer (to +19.5) so the +15 countersinks keep 1 mm of edge. The "
        "upright's height (z 27 notch floor) comes from the flat length and the bend (+-0.25): shim under the arm to "
        "set the blade", [br8], envelope=bracket_env(P["hopper"][2]), hand_ops=[("deburr; check the notch floor height on the carriage, shim if needed", 10.0)],
        model_change="bracket foot z -31.7 to -25.35 (was -25.7), to y +19.5 (was +18); upright 6.35 thick (y -22 to "
                     "-15.65 from the carriage centre, was -22 to -14); outer corner R12.7; foot screws at carriage "
                     "rows +5/+15 (was -5/+15)")
    pc = pcs["MK-11a"]
    L11a = mk11a_flat()
    zs = [round(sum(f.sh["t"] for f in L11a[:k]), 3) for k in range(5)]
    add(pc, "flat", "four laser-cut 5052 layers screwed down by the same two M3 into MK-03: layer 2 (0.16 in., "
        "4.06 +-0.25) is the slot, so the slot is %.2f tall at z %.2f-%.2f (machined 4.00 +-0.05 at z 2-6), 45 wide "
        "and 4 deep (machined 2: layers 1 and 3 keep a 4 mm front wall, since a 2 x 45 strip is under OSH Cut's "
        "fragile-feature width); the plenum is the same 45 x 10 R1.6, open to the block top, "
        "%.2f tall (machined 8). The round 1/4 in. feed socket becomes a 6.4-wide slot through layers 2-3 "
        "(%.2f tall), the tube resting on layer 1 (axis z %.2f, machined 6) and stopping on a 4.5 throat 11 mm in, "
        "bonded with high-temperature epoxy that fills %.1f-%.1f mm above it. Total %.2f tall (machined 12): M3 "
        "low-head screws (DIN 7984) in Ø6.5 counterbores cut through the cap"
        % (L11a[1].sh["t"], zs[1], zs[2], zs[3], L11a[1].sh["t"] + L11a[2].sh["t"], zs[1] + 6.35 / 2,
           L11a[1].sh["t_min"] + L11a[2].sh["t_min"] - 6.35, L11a[1].sh["t_max"] + L11a[2].sh["t_max"] - 6.35, zs[4]),
        L11a, as_made=with_mirror(L11a), hand_ops=[("deburr the layers; stack them on two M3 with a thin film of high-temperature RTV (wiped "
                         "thin: the slot is layer 2 plus two films), clamp to the block; check the slot with pin "
                         "gauges", 25.0), ("bond the 1/4 in. feed tube into its socket with high-temperature epoxy",
                                           10.0)],
        envelope=PT.box(-30.5, 30.5, -46, -27, 0, 12.0).fuse(PT.box(-5.0, 5.0, -52.0, -45.5, 0.0, 12.0)),
        model_change="none (inside the machined envelope; screws M3 x 14 DIN 7984 low head instead of ISO 4762)",
        cfd_note="no CFD covers the Ø40 nozzle; its slot is 4.06 +-0.25 (+1.6 % nominal) at z 2.03, the plenum 16 % "
                 "taller, the feed enters 0.8 mm lower through a square socket")
    pc = pcs["MK-11b"]
    L11b = mk11b_flat()
    zb = [round(sum(f.sh["t"] for f in L11b[:k]), 3) for k in range(5)]
    add(pc, "flat", "four laser-cut 5052 layers on the same two M3: layer 2 (1/4 in., 6.35 +-0.25) is the inlet "
        "window, so it is 50 x %.2f at z %.2f-%.2f (machined 50 x 6.00 at z 2-8), 4 deep (machined 2, as the "
        "nozzle's); plenum 50 x 7 R1.6 as machined, "
        "%.2f tall (machined 10). The 3/8 in. exhaust tube's round socket becomes a 9.6-wide slot through layers 1-3 "
        "(%.2f tall): the tube rests on the block top (axis z 4.76, machined 7) and stops on a 7.6 throat 8.5 mm in, "
        "bonded with epoxy. Total %.2f tall (machined 14); M3 low-head screws in Ø6.5 counterbores in the cap"
        % (L11b[1].sh["t"], zb[1], zb[2], zb[3], zb[3], zb[4]), L11b, as_made=with_mirror(L11b),
        hand_ops=[("deburr; stack on the two M3 with thin high-temperature RTV films, clamp to the block", 20.0),
                  ("bond the 3/8 in. exhaust tube into its socket with high-temperature epoxy", 10.0)],
        envelope=PT.box(-33, 33, 27, 40, 0, 14.0).fuse(PT.box(-8.0, 8.0, 39.5, 48.0, 0.0, 14.0)),
        model_change="exhaust tube axis 2.2 mm lower (z 4.76): the hose route from the collector moves with it; "
                     "screws M3 x 16 DIN 7984 low head (were ISO 4762)",
        cfd_note="no CFD covers the Ø40 collector; window 6.35 tall (+5.8 %), plenum 16 % taller")
    pc = pcs["MK-16"]
    L16, n16, z16 = mk16_flat()
    add(pc, "flat", "a 0.063 in. bottom and %d bonded 0.188 in. frames replace the 20.7 mm deep milled pocket: the "
        "frames' corners are continuous (no bent-tray corner seams for powder to leak through); walls 1.6 (OSH Cut's "
        "minimum for 0.188 in.; machined 1.5), so the cup is 7.3 x 46.3 inside, %.1f deep (machined 7.5 x 46.5 x "
        "20.7). A bent tray 10.5 wide with 21 mm walls is too narrow for a press brake" % (n16, z16 + n16 * L16[1].sh["t"]
                                                                                           - L16[0].sh["t"]), L16,
        hand_ops=[("bond the stack with high-temperature epoxy in a corner jig, fillet the inside corners", 20.0),
                  ("deburr", 5.0)], envelope=PT.rbox(20.25, 30.75, -24.75, 24.75, 0, P["so_l"] + P["deck_t"] - 1.0,
                                                      1.0),
        model_change="cup top at z %.2f (machined 21.7): 1 mm lower under the block; outer corners follow the deck "
                     "cut-out's R4 (the machined R1 corners stand 0.3 mm outside it)" % (z16 + n16 * L16[1].sh["t"]))
    pc = pcs["MK-17"]
    add(pc, "bought", "catalogue clamp collar (Ruland MCL-8-A class, 1/2 in. bore), as parts.py", [],
        setups_after=dict(mill=0, lathe_ops=0))

    # ---------------- priority 2: the T3 bed ----------------
    pc = pcs["MK-24"]
    add(pc, "stays machined", "the 112.2 x 51.2 R5 bore 40 deep (+0.03/0, square within 0.02) is wire EDM; OSH Cut's "
        "6061 stops at 0.75 in. and a laser edge holds +-0.13, so no laser-cut stack reaches it. A blank with the bore "
        "roughed through (waterjet, 1-3/4 in.) would not save the EDM's rough pass: wire time goes with the cut "
        "length times the height (the slug drops out whole), not with the metal removed, so a pre-roughed bore still "
        "takes the same first pass, just at a skim's engagement", [], setups_after=dict(mill=2, lathe_ops=0),
        simplest="drill the four end-face heater holes and the TC hole on the drill press (vise, fence, depth stop): "
                 "4 -> 2 mill setups",
        hand_ops=[("four heater holes and the TC hole in the two end faces on the drill press", 30.0)])
    pc = pcs["MK-24s"]
    add(pc, "stays machined", "Macor standoffs, as MK-03s", [], setups_after=dict(mill=0, lathe_ops=3),
        simplest="as MK-03s")
    pc = pcs["MK-25"]
    add(pc, "stays machined", "the 112.00 x 51.00 0/-0.03 outline slides in the bore with 0.1 a side and carries the "
        "rope groove; 24 mm is past OSH Cut's 0.75 in. 6061, and a laminated plate would put joints across the heat "
        "path", [], setups_after=dict(mill=2, lathe_ops=0),
        simplest="tap the front-face M3 set-screw hole on the drill press: 3 -> 2 mill setups",
        hand_ops=[("front-face M3 set-screw hole on the drill press, tap by hand", 10.0)])
    b26, j26 = mk26_flat()
    pc = pcs["MK-26"]
    cx, cy = T3["c"]
    blind = []
    for a, b in T3["sub_screws"]:
        blind.append(PT.cyl(TAP_DRILL["M3"] / 2, -0.01, 5.0, cx + a, cy + b))
    for a, b in T3["dowels"]:
        blind.append(PT.cyl(2.1, -0.01, 3.2, cx + a, cy + b))
    m26 = faced(b26, 6.0, blind)
    add(pc, "machined, simplified", "laser-cut 1/4 in. 6061 blanks replace the 2-1/4 in. bar, the sawing and the outline "
        "contour. The outline is left as cut, drawn 0.3 under a side (111.4 x 50.4 R4.6): with the laser's +-0.13 and "
        "the dowels' play it stays inside the heater plate (MK-25, machined), which keeps the 0.1 guide fit. The six "
        "holes stay blind from below (they sit under the bars: the blanks span x +-52, y +-22.5, the screws are at "
        "(+-50, +-19), the dowels at (+-50, 0)), so they are drilled by hand through a laser-cut template; the top "
        "(powder face) is faced to 6.00 in one setup, screwed down from below",
        [b26, j26], setups_after=dict(mill=1, lathe_ops=0),
        hand_ops=[("per substrate: clamp the template flush in a corner stop, drill 4 x 2.5 x 6 and 2 x 4.2 x 3.2 "
                   "blind (depth stop), tap M3 x 4 (bottoming tap); x4", 48.0), ("deburr", 8.0)],
        as_made=[m26], envelope=PT.t3_outline(0, T3["sub_t"]), stays_solid=m26,
        model_change="MK-26 111.4 x 50.4 (was 112.0 x 51.0): the substrate rides 0.3 inside the heater plate's edge")
    for pid in ("MK-27a", "MK-27c"):
        pc = pcs[pid]
        noz = pid == "MK-27a"
        add(pc, "stays machined", ("the CFD-validated internals (analysis/out/cfd/ft1t3.md): %s. A laminate cannot cut "
                                   "horizontal round holes, and replacing them changes the flow: rectangular notches "
                                   "the full height of a layer would cut the web into loose teeth (or, at the same "
                                   "open area, be %s wide, under OSH Cut's minimum slot), and vertical holes through "
                                   "a separator plate turn the jets 90 deg so that %s. FT-1T3 goes in after the first "
                                   "coupons, so it keeps the geometry the CFD and its mesh study checked")
            % (("30 Ø1.5 distributor holes at 4 mm pitch across a 2.5 web at the slot's mid-height, the 120 x 4 slot "
                "and the screen pack 4 mm after the web", "0.44 mm",
                "the jets hit the screen pack from above") if noz else
               ("25 Ø3 baffle holes at 5 mm pitch through a 1.5 web between the 125 x 6 opening and the rear "
                "manifold, and the end ports", "1.2 mm", "the baffle's pressure drop and the 43/43 port split no "
                "longer apply")), [],
            setups_after=dict(mill=3, lathe_ops=0),
            simplest=("the feed socket and bore (Ø9.6 x 6, Ø6.6 to the plenum) on the drill press in a vise from the "
                      "boss face: 4 -> 3 mill setups" if noz else
                      "the two Ø9.6 end ports on the drill press in a vise: 5 -> 3 mill setups"),
            hand_ops=[(("feed socket and bore" if noz else "two end ports") + " on the drill press", 10.0 if noz else 20.0)],
            cfd_note=("unchanged: kept machined so ft1t3.md applies. A laminate version would need the CFD re-run "
                      "(mesh study, slot-exit CoV, shear over the blanks, fume capture) for its distributor (vertical "
                      "holes or notches), its slot height (4.06 +-0.25 from 0.16 in. sheet against 4.00 +-0.05) and "
                      "the screen pack's seat"))
    for pid in ("MK-27b", "MK-27d"):
        pc = pcs[pid]
        add(pc, "stays machined", "2.0 mm PEEK, the thermal FE's insulator under the 6061 bodies: OSH Cut cuts metal "
            "only; SendCutSend routes plastics and G-10/FR-4, but FR-4's Tg (~130-140 C) is under the 200 C block, and "
            "neither lists PEEK. %s" % ("The screen pack's 0.5 mm floor groove is a blind feature, so the mill stays "
                                        "anyway" if pid == "MK-27b" else "A waterjet shop could cut it, but it is one "
                                        "setup on a sacrificial plate here"), [],
            setups_after=dict(mill=1, lathe_ops=0), simplest="unchanged: one setup on a taped sacrificial plate")
    pc = pcs["MK-27e"]
    add(pc, "bought", "screen pack: cut by hand from bought 304 wire cloth (100 and 12 mesh)", [],
        hand_ops=list(pc.manual))
    pc = pcs["MK-27f"]
    add(pc, "bought", "stock Ø4 x 12 m6 dowel pin", [])
    for pid in ("MK-28a", "MK-28b"):
        pc = pcs[pid]
        f = sheet_piece(pc)
        add(pc, "already sheet", "bent 0.79 mm 304 shell (parts.py's flat pattern): re-exported with bend lines on "
            "layer BEND and the bent STEP", [f], hand_ops=list(pc.manual))
    pc = pcs["MK-28c"]
    L28c = mk28c_flat()
    hl3, hw3 = T3["hopper"][0], T3["hopper"][1]
    add(pc, "flat", "as MK-08c: three plates (0.81 / 2.29 tapped M2 / 0.81) stacked out from wall A, the middle one's "
        "edge the cord groove's roof; the M2 stay at z %.0f (MK-28a's holes)" % (T3["hopper_v"] + 6.0), L28c,
        hand_ops=[("bond the outer plate (epoxy), RTV the cord", 15.0), ("deburr", 5.0)],
        envelope=PT.box(-hl3 / 2 - 4.0, -hl3 / 2, -hw3 / 2, hw3 / 2, 1.5, T3["hopper_v"] + 12.0),
        model_change="none (inside the machined clamp: 3.91 thick, z 2.62-42)")
    br28, arm28, ytap28 = mk28_parts()
    pc = pcs["MK-28d"]
    add(pc, "flat", "as MK-08d: laser-cut 1/4 in. 6061, M3 flat head to the bent bracket's tap at y %.3f" % ytap28,
        [arm28], hand_ops=[("deburr", 5.0)],
        envelope=PT.box(-8, 8, T3["c"][1] + T3["hopper"][1] / 2, RC150["y"] - 14.0, 0, 8.0),
        model_change="arm 6.35 thick (was 8); bracket screw hole at y %.2f (was %.2f)" % (ytap28, RC150["y"] - 18.0))
    pc = pcs["MK-28e"]
    add(pc, "flat", "as MK-08e, bent 1/4 in. 304 #1, upright %.1f tall: EI 1.4x the machined upright's; foot screws "
        "on the +5/+15 rows as machined, foot 1.5 longer" % (T3["hopper"][2] - (PT.L_BOX["deck_top"] + P["rc_h"])),
        [br28], hand_ops=[("deburr; check the notch floor height, shim if needed", 10.0)],
        envelope=bracket_env(T3["hopper"][2]),
        model_change="bracket foot z -31.7 to -25.35 (was -25.7), to y +19.5 (was +18); upright 6.35 thick; outer "
                     "corner R12.7")
    pc = pcs["MK-29a"]
    add(pc, "stays machined", "Ø25.000 H7 bore and Ø39.80 0/-0.025 in the Ø40 bore: turned", [],
        setups_after=dict(mill=1, lathe_ops=3), simplest="unchanged (one mill setup for the flat and the screw holes)")
    f29b = mk29b_flat()
    m29b = faced(f29b, 6.0)
    pc = pcs["MK-29b"]
    add(pc, "machined, simplified", "as MK-05 (the suggested 'stays machined' changed: these are the same kind of disc): "
        "laser-cut 1/4 in. 6061 drawn Ø24.60, so the worst laser edge still clears the Ø25.000 sleeve bore by 0.135 a "
        "side; the heater plate (MK-29c) keeps the guide fit. Top faced to 6.00 on the lathe, csk by hand", [f29b],
        setups_after=dict(mill=0, lathe_ops=1),
        hand_ops=[("face the top of each disc to 6.00 in soft jaws, 10 discs", 30.0),
                  ("countersink 2 x Ø2.4 for M2 flat heads after facing, 10 discs", 10.0), ("deburr", 8.0)],
        as_made=[m29b], envelope=PT.cyl(D25["plate_d"] / 2, 0, P["sub_t"]), stays_solid=m29b,
        model_change="MK-29b Ø24.60 (was 24.80)")
    pc = pcs["MK-29c"]
    add(pc, "stays machined", "turned Ø24.80 0/-0.021 sliding fit in the H7 sleeve, rope groove, socket", [],
        setups_after=dict(mill=2, lathe_ops=4),
        simplest="the radial M3 set-screw hole on the drill press in a V-block: 3 -> 2 mill setups",
        hand_ops=[("radial M3 on the drill press, tap by hand", 10.0)])
    pc = pcs["MK-29d"]
    f29d = mk29d_flat()
    add(pc, "flat", "two filler blocks: one 1/4 in. 6061 layer (6.35 tall, machined 7.0); they only block the hopper's "
        "ends", [f29d], hand_ops=list(pc.manual), model_change="inserts 6.35 tall (z 7-13.35), were 7.0")
    pc = pcs["MK-30"]
    L30, n30, z30 = mk30_flat()
    add(pc, "flat", "as MK-16: a 0.063 in. bottom and %d bonded 0.188 in. frames, walls 1.6 (inside 7.2 x 57.8, "
        "machined 7.4 x 58)" % n30, L30,
        hand_ops=[("bond the stack in a corner jig, fillet the inside corners", 20.0), ("deburr", 5.0)],
        envelope=PT.rbox((T3["ovf_x"][0] + T3["ovf_x"][1]) / 2 - 5.2, (T3["ovf_x"][0] + T3["ovf_x"][1]) / 2 + 5.2,
                         T3["c"][1] - 30.5, T3["c"][1] + 30.5, 0, P["so_l"] + P["deck_t"] - 1.0, 1.0),
        model_change="cup top at z %.2f (machined 21.7); outer corners follow the deck cut-out (the machined R1 "
                     "corners stand 0.6 mm outside it)" % (z30 + n30 * L30[1].sh["t"]))
    # the containment of the parts whose as-made solid is not the layers' (stacks with qty > 1 per layer)
    for pid, L, n, z0 in (("MK-16", L16, n16, z16), ("MK-30", L30, n30, z30)):
        sols = [L[0].solid()] + [L[1].solid().translate(V(0, 0, k * L[1].sh["t"])) for k in range(n)]
        made[pid] = sols
        rec = next(r for r in recs if r["pid"] == pid)
        rec["containment"] = containment(sols, pcs[pid].solid, rec_env(pid))
    return recs, flats, made, msteps, pcs


def bracket_env(z_top):
    """the machined L bracket's outer envelope (its holes and the arm notch filled)"""
    yr = RC150["y"]
    z_car = PT.L_BOX["deck_top"] + P["rc_h"]
    yw0, yw1, yf1 = yr - 22.0, yr - 14.0, yr + 18.0
    rf = 6.5
    s = PT.box(-20, 20, yw0, yw1, z_car, z_top).fuse(PT.box(-20, 20, yw0, yf1, z_car, z_car + 6.0))
    fil = PT.box(-20, 20, yw1, yw1 + rf, z_car + 6.0, z_car + 6.0 + rf).cut(
        PT.cylax(rf, (-21, yw1 + rf, z_car + 6.0 + rf), (1, 0, 0), 42))
    return s.fuse(fil).clean()


def rec_env(pid):
    h = P["so_l"] + P["deck_t"] - 1.0
    if pid == "MK-16":
        return PT.rbox(20.25, 30.75, -24.75, 24.75, 0, h, 1.0)
    xc = (T3["ovf_x"][0] + T3["ovf_x"][1]) / 2
    return PT.rbox(xc - 5.2, xc + 5.2, T3["c"][1] - 30.5, T3["c"][1] + 30.5, 0, h, 1.0)


# --------------------------------------------------------------------------------------------------------------------
# world placement of the parts that stick out, for ft_checks
# --------------------------------------------------------------------------------------------------------------------
def _hopper_x(parts, pid):
    hop = next(p for p in parts if p.pid == pid and p.name.startswith("Hopper"))
    bb = hop.shape.BoundingBox()
    return (bb.xmin + bb.xmax) / 2


def world_parts(state="FT-1", bed=None, parts=None):
    """[(ft_model part name, world solid)] at the nominal pose (hx=None, pz=0): the complete replacement shape for each
    ft_model part whose flat version is not contained in its machined piece. Keyed by the part's name, because
    ft_model's pids are shared (MK-08: hopper, cord clamp, bracket and arm; MK-28 the same)."""
    bed = M.bed_of(state, bed) if hasattr(M, "bed_of") else (bed or "d40")
    if state not in ("FT-1", "FT-1T3"):
        return []
    parts = parts if parts is not None else M.build(state, bed=bed)
    out = []
    if bed in ("d40", "d25"):
        xc = _hopper_x(parts, "MK-08")
        hl = P["hopper"][0]
        L08c, _ = mk08c_flat()
        rz = ((-1, 0, 0), (0, -1, 0), (0, 0, 1))          # part +x points away from wall A: world -x
        clamp = cq.Compound.makeCompound([place(f.solid(), rz, (xc - hl / 2, 0.0, 0.0)) for f in L08c])
        br, arm, _ = mk08_parts()
        hh = P["hopper"][2]
        ba = cq.Compound.makeCompound([br.solid().translate(V(xc, 0, 0)),
                                       arm.solid().translate(V(xc, 0, hh - 8.0))])
        out += [("Cord clamp (MK-08)", clamp), ("Carriage bracket and arm (MK-08)", ba)]
    if bed == "t3":
        xc = _hopper_x(parts, "MK-28")
        br, arm, _ = mk28_parts()
        hh = T3["hopper"][2]
        ba = cq.Compound.makeCompound([br.solid().translate(V(xc, 0, 0)),
                                       arm.solid().translate(V(xc, 0, hh - 8.0))])
        out += [("Carriage bracket and arm (MK-28)", ba)]
    names = {p.name for p in parts}
    for n, _ in out:
        assert n in names, "no ft_model part named %r" % n
    return out


def swapped(parts, swaps):
    d = dict(swaps)
    return [dataclasses.replace(p, shape=d[p.name]) if p.name in d else p for p in parts]


def run_checks(state="FT-1", bed="d40", n_sweep=13):
    """interference, beam and recoater sweep with the swaps in place (ft_checks' own functions)"""
    import ft_checks as C
    parts = M.build(state, bed=bed)
    sw = world_parts(state, bed, parts)
    if not sw:
        return dict(state=state, bed=bed, swaps=[])
    new = swapped(parts, sw)
    clashes, contacts = C.interference(new)
    hits, near = C.beam_check(state, new, bed)
    pid = "MK-28" if bed == "t3" else "MK-08"
    x_nom = _hopper_x(parts, pid)
    orig = M.build

    def build_swapped(st, *a, **kw):
        ps = orig(st, *a, **kw)
        try:
            dx = _hopper_x(ps, pid) - x_nom
        except StopIteration:
            return ps
        d = {n: s.translate(V(dx, 0, 0)) for n, s in sw}
        return [dataclasses.replace(p, shape=d[p.name]) if p.name in d else p for p in ps]

    M.build = build_swapped
    try:
        rc_clashes, rc_gaps = C.recoater_sweep(state, n=n_sweep, bed=bed)
    finally:
        M.build = orig
    mine = {n for n, _ in sw}
    _, rc_gaps0 = C.recoater_sweep(state, n=n_sweep, bed=bed)          # the same sweep with ft_model's own parts
    g0 = {(g["mover"], g["part"]): g["min_gap_mm"] for g in rc_gaps0}
    for g in rc_gaps:
        g["ft_model_gap_mm"] = g0.get((g["mover"], g["part"]))
    return dict(state=state, bed=bed, swaps=sorted(mine),
                clashes=[c for c in clashes], contacts_with_swapped=[c for c in contacts if c["a"] in mine or
                                                                     c["b"] in mine],
                beam_hits=hits, beam_near_swapped=[r for r in near if r["part"] in mine],
                recoater_clashes=rc_clashes, recoater_gaps_swapped=[r for r in rc_gaps if r["mover"] in mine][:8])


# --------------------------------------------------------------------------------------------------------------------
# export
# --------------------------------------------------------------------------------------------------------------------
def export(recs, flats, made, msteps, checks=None):
    for d in ("dxf", "step", "step-machined"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    for pid, f in flats.items():
        f.dxf(OUT / "dxf" / (pid + ".dxf"))
        s = f.vendor_step if f.vendor_step is not None else f.solid()
        if not f.approx_step and (OUT / "step" / (pid + "-shape.step")).exists():
            (OUT / "step" / (pid + "-shape.step")).unlink()
        cq.exporters.export(cq.Workplane().add(s), str(OUT / "step" / (pid + ("-shape" if f.approx_step else "")
                                                                          + ".step")))
        if f.approx_step and (OUT / "step" / (pid + ".step")).exists():
            (OUT / "step" / (pid + ".step")).unlink()
    for pid, s in msteps.items():
        cq.exporters.export(cq.Workplane().add(s), str(OUT / "step-machined" / (pid + ".step")))
    import time
    doc = dict(made=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), source="flat/flat_b.py",
               vendor_data="OSH Cut public API materials, read 2026-12-11 (rows in SHEETS)", pieces=recs,
               checks=checks or [])
    (OUT / "flat_b.json").write_text(json.dumps(doc, indent=1))
    (OUT / "flat_b.md").write_text(md(recs, checks or []))


def _fmt_layers(r):
    if not r["layers"]:
        return "-"
    out = []
    for L in r["layers"]:
        out.append("%s: %s %.3f in.%s" % (L["pid"], L["material"].replace("Aluminum ", "").replace(
            "Stainless Steel ", ""), L["thickness_in"], " x%d" % L["qty"] if L["qty"] > 1 else ""))
    return "; ".join(out)


def _short(t, n=230):
    """the first sentence, cut at a word under n characters"""
    t = t.split(". ")[0].strip()
    if len(t) > n:
        t = t[:n].rsplit(" ", 1)[0] + " ..."
    return t.rstrip(".") + "."


def md(recs, checks):
    rows = ["| Piece | Becomes (or why it stays) | Vendor | Material, thickness | Bends | Taps | Csk | PEM | Hand work "
            "left | Setups (mill / lathe ops) before -> after | Containment / checks |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in recs:
        L = r["layers"]
        vend = ", ".join(sorted(set(x["vendor_first"] for x in L))) or "-"
        bends = ", ".join("%g deg R%.2f" % (b["angle"], b["inside_radius_mm"]) for x in L for b in x["bends"]) or "-"
        taps, csk = {}, {}
        for x in L:
            for k, v in x["taps"].items():
                taps[k] = taps.get(k, 0) + v * x["qty"]
            for k, v in x["csk"].items():
                csk[k] = csk.get(k, 0) + v * x["qty"]
        hand = sum(h["minutes"] for h in r["hand_ops"])
        c = r.get("containment")
        if c:
            cs = ("contained (%.1f mm3 outside the envelope)" % c["outside_envelope_mm3"]) if c["inside"] else \
                "sticks out %.0f mm3: checked with the swap (below)" % c["outside_envelope_mm3"]
        else:
            cs = "-"
        what = r["disposition"]
        txt_ = _short(r["why"]) + ((" Simplest: " + r["simplest_version"]) if r.get("simplest_version") else "")
        rows.append("| %s %s | **%s**: %s | %s | %s | %s | %s | %s | none | %s | %d / %d -> %d / %d | %s |" % (
            r["pid"], r["name"].replace("|", "/"), what, txt_.replace("|", "/"), vend, _fmt_layers(r), bends,
            ", ".join("%s x%d" % kv for kv in taps.items()) or "-", ", ".join("%s x%d" % kv for kv in csk.items()) or "-",
            ("%.0f min" % hand) if hand else "-", r["setups_before"]["mill"], r["setups_before"]["lathe_ops"],
            r["setups_after"]["mill"], r["setups_after"]["lathe_ops"], cs))
    txt = ["# FT-1 flat parts, worker B (Ø40 bed, T3 bed, recoaters, gas parts, cups)", "",
           "Built by `flat/flat_b.py` from `fab/parts.py`'s pieces, in each piece's part frame. DXFs: 1:1 mm, cut "
           "geometry on layer 0 (tapped holes at the tap drill, countersunk holes at the clearance with the 90 deg "
           "countersink called out in flat_b.json), bend lines on layer BEND. Vendor limits from OSH Cut's public API "
           "(2026-12-11). Containment: the flat part's volume outside the machined piece's outer envelope (its holes "
           "and channels filled), in the part frame; under 1 mm3 means the assembly checks carry over.", "",
           *rows, "", "## Checks with the swapped parts", ""]
    for ck in checks:
        if not ck.get("swaps"):
            continue
        txt.append("- %s, bed %s, swapped: %s. Interference: %d clashes%s; beam: %d hits; recoater sweep: %d "
                   "clashes; nearest gaps of the swapped parts: %s" % (
                       ck["state"], ck["bed"], ", ".join(ck["swaps"]), len(ck["clashes"]),
                       (" (" + "; ".join("%s / %s %.1f mm3" % (c["a"], c["b"], c["volume_mm3"]) for c in ck["clashes"])
                        + ")") if ck["clashes"] else "", len(ck["beam_hits"]), len(ck["recoater_clashes"]),
                       "; ".join("%s to %s %.2f mm (ft_model's own part: %s)" % (
                           g["mover"], g["part"], g["min_gap_mm"], g.get("ft_model_gap_mm"))
                                 for g in ck["recoater_gaps_swapped"][:4]) or "-"))
    txt.append("")
    txt.append("The bent brackets' nearest approach is their inside bend radius (R6.35) to the stage shield's slot edge "
               "(y yr - 12, z -23.7): 0.93 mm. ft_model's bracket has no fillet there (1.95-2.0 mm); the machined "
               "piece's R6.5 fillet (parts.py) would come within about 0.14 mm of that edge, so the bent part is the "
               "safer of the two. The flat cord clamp hangs to z 2.62 (ft_model's clamp to z 3.0), 2.62 mm over the "
               "well block and substrate.")
    txt += ["", "## Judgment calls", ""] + NOTES
    return "\n".join(txt) + "\n"


NOTES = [
    "- **Gas parts, Ø40 (MK-11a/b): laminated.** No CFD covers them, and their internals are a plenum and a slot (or "
    "window) in a front wall, which a stack of through-cut layers draws exactly; the internal sizes then come from "
    "sheet thicknesses: the nozzle's slot from 0.16 in. 5052 (4.06 +-0.25, machined 4.00 +-0.05), the collector's "
    "window from 1/4 in. (6.35 +-0.25, machined 6.00). Measure the sheet and pick the layer-2 sheet nearest 4.00 if "
    "the slot matters more than the quote. The RTV films between layers add to the slot: wipe them thin (or use an "
    "anaerobic flange sealant) and check with pin gauges. Each layer-2 is two halves (the slot or window and the "
    "tube socket cut it through); each half is held by its M3 and the bond, and its position only moves the slot's "
    "ends. The round tube sockets become slots as wide as the tube and taller than it at the worst sheet "
    "tolerance, the tube bonded with high-temperature epoxy.",
    "- **Gas parts, T3 (MK-27a/c): kept machined.** Their 30-hole distributor and 25-hole baffle are what the CFD "
    "(ft1t3.md, 1.48 M cell mesh study) validated. Horizontal round holes cannot be cut in a laminate; notches the "
    "full layer height would cut the web into loose teeth, or at the same open area be 0.44 mm (nozzle) or 1.2 mm "
    "(collector) wide; vertical holes in a separator plate turn the jets. Re-running the CFD for a laminate would "
    "need: the distributor's new hole shape and position, the slot height 4.06 +-0.25 in place of 4.00, the screen "
    "pack's seat, then the mesh study, slot-exit CoV, wall shear over the blanks, port split and fume capture. "
    "Simplest machined versions: ports and feed on the drill press (nozzle 4 -> 3 setups, collector 5 -> 3).",
    "- **Substrates (MK-05, MK-29b, MK-26): laser-cut blanks, outline as cut.** A laser edge (+-0.13) cannot hold the "
    "0.10 mm a side guide fit, so each blank is drawn small enough that its worst edge still clears the bore (Ø39.60, "
    "Ø24.60, 111.4 x 50.4) and the machined heater plate under it keeps the guide fit and the rope seal. The "
    "powder-face still gets one facing pass (rolled 1/4 in. plate is not 0.02 flat), which also brings the 6.35 "
    "+-0.25 sheet to 6.00. MIC6 cast plate (OSH Cut, 1/4 in. +-0.005 in., ground flat) would skip the facing but "
    "changes the substrate alloy: not chosen. MK-26's holes stay blind from below because they sit under the bars.",
    "- **Overflow cups (MK-16, MK-30): bonded frame stacks.** A bent tray 10.5 wide with 21 mm walls cannot be formed "
    "on a press brake (the second flange hits the punch) and leaves corner seams; frames cut from one sheet have "
    "continuous corners. Walls 1.6 (OSH Cut's minimum for 0.188 in.). Found on the way: the machined cups' R1 corners "
    "stand 0.3-0.6 mm outside the deck cut-out's R4 corners (MK-16 0.56 mm2 of outline, MK-30 2.3 mm2, against "
    "parts.deck_cutout); ft_model's smaller cups hide it from the checks. The flat cups' corners follow the cut-out "
    "0.2 mm inside it.",
    "- **Carriage brackets (MK-08e, MK-28e): bent 1/4 in. 304.** 5052 at 1/4 in. would be half as stiff as the "
    "machined 6061 8 mm upright and 3/8 in. 5052 would make the foot 9.5 thick, into the stage shield; 304 at 6.35 "
    "is 1.4x as stiff and the foot is 0.35 thicker (1.65 mm left under the shield). The bend's inside radius is "
    "assumed 1 x t: OSH Cut's quote sets it, and the flat length moves with it (the notch floor's height is "
    "set by shimming under the arm anyway).",
    "- **Cord clamps (MK-08c, MK-28c): three plates.** A groove along a laser-cut plate cannot be cut, so the groove is "
    "built: the middle plate's edge is its roof, the two thin plates its sides. MK-08c's M2 move to z 9 to meet "
    "MK-08a's existing holes (the machined clamp's z 6 is on the lip's bend line); the clamp grows to z 12 "
    "(ft_model's height) and is swapped in the checks. M2 is not on OSH Cut's tap list: SendCutSend.",
    "- **Hopper walls (MK-08a/b, MK-28a/b):** OSH Cut has no 0.030-0.031 in. 304 (0.036 in. is its nearest), so "
    "they stay at SendCutSend as designed; re-exported with bend lines (layer BEND) and the bent STEP.",
]


def main():
    import time
    t0 = time.time()
    recs, flats, made, msteps, pcs = build()
    print("built %d records, %d flat parts in %.1f s" % (len(recs), len(flats), time.time() - t0))
    checks = []
    for state, bed in (() if "--no-checks" in sys.argv else (("FT-1", "d40"), ("FT-1", "t3"))):
        t1 = time.time()
        ck = run_checks(state, bed)
        checks.append(ck)
        print("checks %s %s: %d clashes, %d beam hits, %d recoater clashes (%.0f s)" % (
            state, bed, len(ck.get("clashes", [])), len(ck.get("beam_hits", [])), len(ck.get("recoater_clashes", [])),
            time.time() - t1))
    for r in recs:                     # the check results on the records of the pieces that were swapped in
        c = r.get("containment")
        if c and not c["inside"]:
            r["checks"] = [dict(state=ck["state"], bed=ck["bed"], swaps=ck["swaps"], clashes=len(ck["clashes"]),
                                beam_hits=len(ck["beam_hits"]), recoater_clashes=len(ck["recoater_clashes"]),
                                nearest=[g for g in ck["recoater_gaps_swapped"]][:3]) for ck in checks
                           if ck.get("swaps") and (("MK-28" in r["pid"]) == (ck["bed"] == "t3"))]
    export(recs, flats, made, msteps, checks)
    for r in recs:
        c = r.get("containment") or {}
        print("%-7s %-22s %s" % (r["pid"], r["disposition"], c))
    print("done in %.1f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
