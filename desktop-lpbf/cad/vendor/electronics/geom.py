"""Geometry helpers for the electronics parts (#352): solids, hole and slot patterns, terminal rows, and cables routed
as straight runs joined by true circular bends (so a cable's bend radius is a number the checks can read).

Every builder in this package works in mm and returns an ``Item``: its bodies (each with a color key), its named ports
(a point and an outward unit direction: where a cable plugs in, and the way the plug comes off) and its mounting
reference. ``Item.placed(origin, xdir, normal)`` maps the whole item, ports included, into another frame.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import cadquery as cq

V = cq.Vector
IN = 25.4

# Color keys -> hex. ft_electrical.py maps them onto the fast-track model's parts.
COLORS = dict(
    mw="#c9ccd0",          # Mean Well's bare aluminum / zinc-plated steel cases
    mw_dark="#8d9298",
    din="#b7bcc2",         # zinc-plated steel DIN rail
    gray="#7d838a", light_gray="#d5d8dc", dark="#2a2d31", black="#151719",
    term="#3a8f4a",        # green terminal blocks (pluggable) and PCB terminals
    term_gray="#a9adb3",   # Phoenix UT gray feed-through terminals
    pe="#3c9a3c", pe_yellow="#e0c21a",
    blue="#2b6cd2", relay="#5b6066", red="#d22b2b", yellow="#f0c419", amber="#f39a1e", green="#2bb24c",
    white="#f2f2f2", cream="#e9e4d4", copper="#c87533", brass="#c9a646", pcb="#2f7d4f", pcb_blue="#1f4f8a", pcb_green="#3c8a3a", term_green="#2e9e4f",
    steel="#aab2ba", enclosure="#e3e5e7", enclosure_ss="#a8b1b9", glass="#9fd3ff", cable="#202326",
    cable_gray="#5a6068", cable_blue="#2a5fa8", cable_orange="#e07b25", cable_yellow="#d8b62a", hose_blue="#4f9fd8", orange="#f08a1c",
    duct="#9aa1a8", fan="#26292d", label="#f6f6f0",
)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r=2.0, edges="|Z"):
    w = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False)
    if r > 0:
        try:
            w = w.edges(edges).fillet(r)
        except Exception:  # noqa: BLE001  (a fillet that OCC refuses: keep the sharp box)
            pass
    return w.val().translate(V(x0, y0, z0))


_AX = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1), "-x": (-1, 0, 0), "-y": (0, -1, 0), "-z": (0, 0, -1)}


def axis_vec(a):
    return V(*_AX[a]) if isinstance(a, str) else V(*a).normalized()


def cyl(r, p0, axis, length):
    return cq.Solid.makeCylinder(r, length, V(*p0), axis_vec(axis))


def tube(ro, ri, p0, axis, length):
    return cyl(ro, p0, axis, length).cut(cyl(ri, p0, axis, length))


def cone(r0, r1, p0, axis, length):
    return cq.Solid.makeCone(r0, r1, length, V(*p0), axis_vec(axis))


def hexagon(af, p0, axis, length):
    """A hexagonal prism, across flats af (a nut or a gland's wrench flats)."""
    r = af / math.sqrt(3.0)
    pts = [(r * math.cos(math.radians(60 * k)), r * math.sin(math.radians(60 * k))) for k in range(6)]
    s = cq.Workplane("XY").polyline(pts).close().extrude(length).val()
    return place(s, p0, _perp(axis_vec(axis)), tuple(axis_vec(axis)))


def _perp(n):
    n = V(*n) if not isinstance(n, cq.Vector) else n
    a = V(1, 0, 0) if abs(n.x) < 0.9 else V(0, 1, 0)
    return tuple(a.cross(n).normalized())


def comp(shapes):
    shapes = [s for s in shapes if s is not None]
    if not shapes:
        return None
    return cq.Compound.makeCompound(shapes)


def fuse(shapes):
    shapes = [s for s in shapes if s is not None]
    out = shapes[0]
    for s in shapes[1:]:
        out = out.fuse(s)
    return out.clean()


def cut_all(shape, cutters):
    cutters = [c for c in cutters if c is not None]
    if not cutters:
        return shape
    return shape.cut(comp(cutters) if len(cutters) > 1 else cutters[0])


def place(shape, origin, xdir, normal):
    """Map a shape from its local frame onto origin + (xdir, normal)."""
    return shape.moved(cq.Location(cq.Plane(origin=V(*origin), xDir=V(*xdir), normal=V(*normal))))


def holes(pts, r, z0, depth, axis="z"):
    """Cylinders to cut a hole pattern: pts in the plane normal to axis, from z0 along axis."""
    out = []
    for (a, b) in pts:
        if axis == "z":
            out.append(cyl(r, (a, b, z0), "z", depth))
        elif axis == "x":
            out.append(cyl(r, (z0, a, b), "x", depth))
        else:
            out.append(cyl(r, (a, z0, b), "y", depth))
    return out


def slot_row(n, pitch, w, L, x0, y0, z0, depth, along="x", axis="z"):
    """n slots (w wide, L long) along x (or y) from (x0, y0), cut from z0 down/along axis by depth: vent louvers."""
    out = []
    for k in range(n):
        if along == "x":
            cx = x0 + k * pitch
            out.append(box(cx - w / 2, cx + w / 2, y0 - L / 2, y0 + L / 2, z0, z0 + depth))
        else:
            cy = y0 + k * pitch
            out.append(box(x0 - L / 2, x0 + L / 2, cy - w / 2, cy + w / 2, z0, z0 + depth))
    return out


def screw_terminal_row(n, pitch, w, d, h, x0, y0, z0, screw_r=1.6, along="x"):
    """A row of n screw terminals on a block: block (n * pitch x d x h) from (x0, y0, z0), a screw recess on top of
    each, and a wire entry on the +y face. Returns (block, screws, entries) as solids (entries are for cutting)."""
    L = n * pitch
    blk = box(x0, x0 + L, y0, y0 + d, z0, z0 + h) if along == "x" else box(x0, x0 + d, y0, y0 + L, z0, z0 + h)
    screws, entries = [], []
    for k in range(n):
        c = x0 + (k + 0.5) * pitch if along == "x" else y0 + (k + 0.5) * pitch
        if along == "x":
            screws.append(cyl(screw_r, (c, y0 + d * 0.4, z0 + h - 1.5), "z", 1.5))
            entries.append(box(c - w / 2, c + w / 2, y0 + d - 3.0, y0 + d + 0.1, z0 + 1.0, z0 + 1.0 + w))
        else:
            screws.append(cyl(screw_r, (x0 + d * 0.4, c, z0 + h - 1.5), "z", 1.5))
            entries.append(box(x0 + d - 3.0, x0 + d + 0.1, c - w / 2, c + w / 2, z0 + 1.0, z0 + 1.0 + w))
    return blk, screws, entries


@dataclass
class Item:
    """A bought part: bodies by color key, ports (point, outward direction), and where it came from (catalog key)."""
    key: str
    label: str
    bodies: list = field(default_factory=list)     # [(suffix, shape, color_key)]
    ports: dict = field(default_factory=dict)      # name -> ((x, y, z), (dx, dy, dz))
    meta: dict = field(default_factory=dict)

    def add(self, suffix, shape, color):
        if shape is not None:
            self.bodies.append((suffix, shape, color))
        return self

    def port(self, name, p, d):
        n = V(*d).normalized()
        self.ports[name] = ((float(p[0]), float(p[1]), float(p[2])), (n.x, n.y, n.z))
        return self

    def placed(self, origin, xdir, normal):
        pl = cq.Plane(origin=V(*origin), xDir=V(*xdir), normal=V(*normal))
        loc = cq.Location(pl)
        out = Item(self.key, self.label, meta=dict(self.meta))
        out.bodies = [(s, sh.moved(loc), c) for s, sh, c in self.bodies]
        for k, (p, d) in self.ports.items():
            gp = pl.toWorldCoords(V(*p))
            gd = pl.toWorldCoords(V(*d)) - pl.toWorldCoords(V(0, 0, 0))
            out.ports[k] = ((gp.x, gp.y, gp.z), (gd.x, gd.y, gd.z))
        return out

    def translated(self, d):
        return self.placed(d, (1, 0, 0), (0, 0, 1))

    def shape(self):
        return comp([b[1] for b in self.bodies])

    def bbox(self):
        return self.shape().BoundingBox()


# --------------------------------------------------------------------------------------------------
# Cables: straight runs joined by circular bends of a set radius
# --------------------------------------------------------------------------------------------------
@dataclass
class Route:
    shape: cq.Shape
    length: float          # along the centerline, mm
    min_bend: float        # the smallest bend radius drawn, mm (inf for a straight cable)
    bends: list            # [(corner point, turn angle deg, radius drawn)]
    pts: list              # the corner points as given
    d: float


def _arc_solid(center, axis, start_pt, angle_deg, r_minor):
    """A torus section: the circle of radius r_minor about start_pt (normal to the arc's tangent) revolved about the
    axis through center by angle_deg."""
    c = V(*center)
    a = V(*axis).normalized()
    s = V(*start_pt)
    radial = (s - c).normalized()
    tangent = a.cross(radial).normalized()
    circ = cq.Wire.makeCircle(r_minor, s, tangent)
    face = cq.Face.makeFromWires(circ)
    return cq.Solid.revolve(face, angle_deg, c, c + a)


def route(points, d, r_bend, min_seg=0.5):
    """A cable of diameter d through the corner points, each corner rounded to r_bend (reduced, and reported, where
    the neighboring runs are too short for it). Returns a Route."""
    P = [V(*p) for p in points]
    # drop repeated points
    Q = [P[0]]
    for p in P[1:]:
        if (p - Q[-1]).Length > 1e-6:
            Q.append(p)
    P = Q
    n = len(P)
    r = d / 2.0
    if n < 2:
        raise ValueError("a route needs two points")
    seg_len = [(P[i + 1] - P[i]).Length for i in range(n - 1)]
    dirs = [(P[i + 1] - P[i]).normalized() for i in range(n - 1)]
    # tangent length at each interior corner, limited to half of each neighboring run
    tl = [0.0] * n
    rad = [0.0] * n
    ang = [0.0] * n
    for i in range(1, n - 1):
        u, v = dirs[i - 1], dirs[i]
        cosang = max(-1.0, min(1.0, u.dot(v)))
        th = math.acos(cosang)
        ang[i] = th
        if th < 1e-4:
            continue
        t_need = r_bend * math.tan(th / 2)
        # a run between two bends gives each half of its length; the first and last runs (from a port) give all
        t_max = min(seg_len[i - 1] * (1.0 if i - 1 == 0 else 0.5), seg_len[i] * (1.0 if i == n - 2 else 0.5))
        t = min(t_need, t_max)
        tl[i] = t
        rad[i] = t / math.tan(th / 2)
    solids = []
    length = 0.0
    bends = []
    start = P[0]
    for i in range(1, n):
        end = P[i] - dirs[i - 1] * tl[i] if i < n - 1 else P[i]
        L = (end - start).Length
        if L > min_seg:
            solids.append(cq.Solid.makeCylinder(r, L, start, dirs[i - 1]))
        length += L
        if i < n - 1 and tl[i] > 0:
            u, v = dirs[i - 1], dirs[i]
            th = ang[i]
            R = rad[i]
            bis = (v - u).normalized()
            center = P[i] + bis * (R / math.cos(th / 2))
            axis = u.cross(v).normalized()
            try:
                solids.append(_arc_solid(center, axis, end, math.degrees(th), r))
            except Exception:  # noqa: BLE001  (fall back to a sphere at a corner OCC can't revolve)
                solids.append(cq.Solid.makeSphere(r, P[i], V(0, 0, 1), -90, 90, 360))
            length += R * th
            bends.append(((P[i].x, P[i].y, P[i].z), math.degrees(th), R))
            start = P[i] + v * tl[i]
        else:
            start = end
    min_bend = min((b[2] for b in bends), default=float("inf"))
    return Route(comp(solids), length, min_bend, bends, [(p.x, p.y, p.z) for p in P], d)
