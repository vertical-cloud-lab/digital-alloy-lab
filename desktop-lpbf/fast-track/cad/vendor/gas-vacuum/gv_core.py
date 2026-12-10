"""Core of the gas, vacuum and atmosphere-sensing parts (issue #351): a bought part as named bodies with its ports and
wrench flats, placement by a port, and tubes and hoses routed with real bend radii.

A part (``GP``) is built in its own frame and keeps, besides its bodies (one color each):
- ports: {name: Port(p, d, kind, size)}: p a point on the port's face, d the unit vector pointing out of the part (the
  way a tube leaves it), kind ("npt_f", "npt_m", "tube", "kf", "hose", "cga580", ...) and size (in.: 0.25 for 1/4 NPT or
  1/4 in. tube; the KF number for "kf");
- hexes: [Hex(name, c, a, af, h)]: the wrench flats a person turns (center, axis, across flats, length along the axis),
  for the wrench-clearance check (gv_checks.py).
Every frame is mm. ``GP.placed(origin, xdir, zdir)`` maps the local frame onto the world; ``GP.at_port(port, p, d,
roll)`` puts a port's point on p, its outward direction along d, turned by roll about d.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import cadquery as cq
import numpy as np

V = cq.Vector
IN = 25.4


# --------------------------------------------------------------------------------------------------
# Small geometry
# --------------------------------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r=2.0, edges="|Z"):
    w = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False)
    if r > 0:
        w = w.edges(edges).fillet(r)
    return w.val().translate(V(x0, y0, z0))


def cyl(r, p0, d, h):
    """Cylinder of radius r from p0 along the direction d (a 3-tuple, normalized here) for h."""
    return cq.Solid.makeCylinder(r, h, V(*p0), V(*d).normalized())


def cone(r0, r1, p0, d, h):
    return cq.Solid.makeCone(r0, r1, h, V(*p0), V(*d).normalized())


def revolve(pts, axis="z"):
    """Solid of revolution of a closed (r, z) profile about the local z axis (r >= 0)."""
    w = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
    return w


def hex_prism(af, h, p0=(0, 0, 0), d=(0, 0, 1), chamfer=True, rot=0.0):
    """A hex of across-flats af, h long, from p0 along d; corners turned (chamfered) to 0.95 x the across-corners."""
    s = cq.Workplane("XY").polygon(6, af / math.cos(math.pi / 6)).extrude(h).val()
    if rot:
        s = s.rotate(V(0, 0, 0), V(0, 0, 1), rot)
    if chamfer:
        s = s.intersect(cq.Solid.makeCylinder(0.5 * af / math.cos(math.pi / 6) * 0.95, h, V(0, 0, 0), V(0, 0, 1)))
    return _orient(s, p0, d)


def _orient(shape, p0, d):
    """Map a shape built along local +z from the origin onto p0 along d."""
    d = np.array(d, float)
    d /= np.linalg.norm(d)
    if abs(d[2]) > 0.999999:
        x = np.array([1.0, 0, 0])
        if d[2] < 0:
            x = np.array([1.0, 0, 0])
    else:
        x = np.cross([0, 0, 1.0], d)
        x /= np.linalg.norm(x)
    return shape.moved(cq.Location(cq.Plane(origin=V(*p0), xDir=V(*x), normal=V(*d))))


def fuse(shapes):
    shapes = [s for s in shapes if s is not None]
    out = shapes[0]
    for s in shapes[1:]:
        out = out.fuse(s)
    return out.clean()


def comp(shapes):
    return cq.Compound.makeCompound([s for s in shapes if s is not None])


def unit(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


# --------------------------------------------------------------------------------------------------
# Parts
# --------------------------------------------------------------------------------------------------
@dataclass
class Port:
    p: tuple
    d: tuple
    kind: str = ""
    size: float = 0.0


@dataclass
class Hex:
    """Wrench flats: center c, axis a, across flats af, height h. Turned by hand (af 0): ref is the wing's or lever's
    direction from c and reach how far the hand goes out along it (gv_checks.py)."""
    name: str
    c: tuple
    a: tuple
    af: float
    h: float
    ref: tuple = None
    reach: float = 0.0


@dataclass
class GP:
    """A bought (or made) part: named bodies with a color each, ports and wrench flats, in one frame."""
    key: str
    bodies: dict
    colors: dict = field(default_factory=dict)
    ports: dict = field(default_factory=dict)
    hexes: list = field(default_factory=list)

    def shape(self):
        return comp(list(self.bodies.values()))

    def _apply(self, R, o, loc):
        bodies = {k: v.moved(loc) for k, v in self.bodies.items()}
        ports = {k: Port(tuple(R @ np.array(p.p) + o), tuple(R @ np.array(p.d)), p.kind, p.size)
                 for k, p in self.ports.items()}
        hexes = [Hex(h.name, tuple(R @ np.array(h.c) + o), tuple(R @ np.array(h.a)), h.af, h.h,
                     None if h.ref is None else tuple(R @ np.array(h.ref)), h.reach) for h in self.hexes]
        return GP(self.key, bodies, dict(self.colors), ports, hexes)

    def placed(self, origin=(0, 0, 0), xdir=(1, 0, 0), zdir=(0, 0, 1)):
        """The part with its local x along xdir and local z along zdir, its origin at origin (world)."""
        z = unit(zdir)
        x = np.array(xdir, float)
        x = unit(x - z * (x @ z))
        y = np.cross(z, x)
        R = np.column_stack([x, y, z])
        loc = cq.Location(cq.Plane(origin=V(*origin), xDir=V(*x), normal=V(*z)))
        return self._apply(R, np.array(origin, float), loc)

    def at_port(self, port, p, d, roll=0.0, up=(0, 0, 1)):
        """The part moved so that its port `port` sits at p facing d (outward). roll (deg) turns it about d; at roll 0
        the part's local +z (or +x when the port is along z) is brought as close to `up` as d allows."""
        pt = self.ports[port]
        e = unit(pt.d)
        ref = np.array([0, 0, 1.0]) if abs(e[2]) < 0.9 else np.array([1.0, 0, 0])
        u_l = unit(ref - e * (ref @ e))
        Lm = np.column_stack([u_l, np.cross(e, u_l), e])            # local port frame
        dw = unit(d)
        upw = np.array(up, float)
        upw = upw - dw * (upw @ dw)
        if np.linalg.norm(upw) < 1e-6:
            upw = np.array([1.0, 0, 0]) - dw * dw[0]
        u_w = unit(upw)
        a = math.radians(roll)
        u_w = u_w * math.cos(a) + np.cross(dw, u_w) * math.sin(a)
        Wm = np.column_stack([u_w, np.cross(dw, u_w), dw])
        R = Wm @ Lm.T
        o = np.array(p, float) - R @ np.array(pt.p, float)
        xw, zw = R[:, 0], R[:, 2]
        loc = cq.Location(cq.Plane(origin=V(*o), xDir=V(*xw), normal=V(*zw)))
        return self._apply(R, o, loc)

    def parts(self, label):
        """(name, shape, color) per body, for ft_model's add(): '<label>: <body>' (one body: '<label>')."""
        out = []
        for k, s in self.bodies.items():
            nm = label if len(self.bodies) == 1 else f"{label}: {k.replace('_', ' ')}"
            out.append((nm, s, self.colors.get(k, "#a8b1b9")))
        return out


# --------------------------------------------------------------------------------------------------
# Tubes and hoses
# --------------------------------------------------------------------------------------------------
@dataclass
class Route:
    """A routed tube or hose: its solid and what the bend-radius check reads."""
    name: str
    shape: cq.Shape
    od: float
    kind: str                 # "tube" (bent rigid tube) or "hose" (flexible)
    min_r: float              # the radius it must not go under (tube: the bender's; hose: the maker's minimum)
    radii: list               # the radii it has (tube: one per bend; hose: the smallest of the spline, sampled)
    straights: list           # tube: straight lengths between bends and at the ends
    min_straight: float = 0.0
    length: float = 0.0
    ends: tuple = ()          # (p0, d0, p1, d1): end points and directions out of the route
    wall: float = 0.0         # tube: its wall (gv_flow.py reads the bore)
    angles: list = field(default_factory=list)   # tube: each bend's angle, deg (gv_flow.py)


def _arc_corner(p0, p1, p2, r):
    """Fillet the corner p1 between p0 -> p1 -> p2 with a centerline radius r: tangent points and the arc's mid."""
    u = unit(np.array(p1) - np.array(p0))
    v = unit(np.array(p2) - np.array(p1))
    c = float(np.clip(u @ v, -1, 1))
    th = math.acos(c)                                            # deflection angle
    if th < 1e-6:
        return None
    t = r * math.tan(th / 2)
    a = np.array(p1) - u * t
    b = np.array(p1) + v * t
    bis = unit(v - u)
    ctr = np.array(p1) + bis * (r / math.cos(th / 2))
    m = ctr + unit(np.array(p1) - ctr) * r
    return a, m, b, t, th


def bent_tube(points, od, wall, r_bend, name="", min_r=None, min_straight=0.0, hollow=True):
    """A rigid tube through the corner points, each corner bent at centerline radius r_bend (a hand bender's die):
    straight lines joined by tangent arcs, swept with the tube's annulus. Raises if two bends overlap."""
    pts = [np.array(p, float) for p in points]
    segs, straights, radii, angles = [], [], [], []
    cur = pts[0]
    tlen = 0.0
    prev_t = 0.0
    for i in range(1, len(pts) - 1):
        cr = _arc_corner(pts[i - 1], pts[i], pts[i + 1], r_bend)
        if cr is None:
            continue
        a, m, b, t, th = cr
        seg_len = np.linalg.norm(pts[i] - pts[i - 1])
        straight = seg_len - t - prev_t
        if straight < -1e-6:
            raise ValueError(f"{name}: bends overlap at corner {i} ({straight:.1f} mm)")
        straights.append(straight)
        if np.linalg.norm(a - cur) > 1e-6:
            segs.append(cq.Edge.makeLine(V(*cur), V(*a)))
        segs.append(cq.Edge.makeThreePointArc(V(*a), V(*m), V(*b)))
        radii.append(r_bend)
        angles.append(math.degrees(th))
        tlen += straight + r_bend * th
        cur = b
        prev_t = t
    last = np.linalg.norm(pts[-1] - pts[-2]) - prev_t
    straights.append(last)
    tlen += last
    if np.linalg.norm(pts[-1] - cur) > 1e-6:
        segs.append(cq.Edge.makeLine(V(*cur), V(*pts[-1])))
    path = cq.Wire.assembleEdges(segs)
    d0 = unit(pts[1] - pts[0])
    pl = cq.Plane(origin=V(*pts[0]), xDir=V(*_perp(d0)), normal=V(*d0))
    outer = cq.Wire.makeCircle(od / 2, pl.origin, pl.zDir)
    inner = [cq.Wire.makeCircle(od / 2 - wall, pl.origin, pl.zDir)] if hollow and wall > 0 else []
    sh = cq.Solid.sweep(outer, inner, path, makeSolid=True, isFrenet=False, mode=None, transitionMode="right")
    return Route(name, sh, od, "tube", r_bend if min_r is None else min_r, radii, straights, min_straight, tlen,
                 (tuple(pts[0]), tuple(-d0), tuple(pts[-1]), tuple(unit(pts[-1] - pts[-2]))), wall, angles)


def _perp(d):
    d = unit(d)
    ref = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    return unit(ref - d * (ref @ d))


def hose(points, od, idia, min_r, name="", tangents=None, n=120):
    """A flexible hose through points (a smooth spline; tangents fix its end directions), swept with its section.
    Returns the hose and its smallest radius of curvature (sampled) for the bend check."""
    vs = [V(*p) for p in points]
    if tangents:
        sp = cq.Edge.makeSpline(vs, tangents=[V(*tangents[0]), V(*tangents[1])], scale=True)
    else:
        sp = cq.Edge.makeSpline(vs)
    path = cq.Wire.assembleEdges([sp])
    d0 = sp.tangentAt(0)
    p0 = sp.positionAt(0)
    outer = cq.Wire.makeCircle(od / 2, p0, d0)
    inner = [cq.Wire.makeCircle(idia / 2, p0, d0)] if idia > 0 else []
    sh = cq.Solid.sweep(outer, inner, path, makeSolid=True, isFrenet=False, mode=None, transitionMode="right")
    rmin = min_radius_of(sp, n)
    L = sp.Length()
    p1, d1 = sp.positionAt(1), sp.tangentAt(1)
    return Route(name, sh, od, "hose", min_r, [rmin], [], 0.0, L,
                 (tuple(p0.toTuple()), tuple((-d0).toTuple()), tuple(p1.toTuple()), tuple(d1.toTuple())))


def min_radius_of(edge, n=120):
    """Smallest radius of curvature of an edge, from its sampled points (three-point circles)."""
    ps = [np.array(edge.positionAt(i / n).toTuple()) for i in range(n + 1)]
    rmin = float("inf")
    for a, b, c in zip(ps[:-2], ps[1:-1], ps[2:]):
        ab, bc, ca = np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(a - c)
        area2 = np.linalg.norm(np.cross(b - a, c - a))
        if area2 < 1e-9:
            continue
        rmin = min(rmin, ab * bc * ca / (2 * area2))
    return rmin


def hose_bent(points, od, idia, r, min_r, name=""):
    """A flexible hose laid through corner points as straights joined by arcs of radius r (>= the maker's minimum
    min_r): the bend check reads r, and the path is exact (a spline through few points can kink)."""
    rt = bent_tube(points, od, (od - idia) / 2, r, name, min_r=min_r, hollow=idia > 0)
    rt.kind = "hose"
    return rt
