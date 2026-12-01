"""Small CadQuery helpers shared by the model, the checks and the renders (mm, +Z to the nose)."""

from __future__ import annotations

import math

import cadquery as cq
from cadquery import Vector as V


def rev(pts, a0=0.0, a1=360.0):
    """Revolve a closed (r, z) polygon about Z between angles a0..a1 (deg)."""
    w = cq.Workplane("XZ").polyline([(float(r), float(z)) for r, z in pts]).close()
    s = w.revolve(a1 - a0, (0, 0, 0), (0, 1, 0)).val()
    if a0:
        s = s.rotate(V(0, 0, 0), V(0, 0, 1), a0)
    return s


def tube(z0, z1, ro, ri):
    return rev([(ri, z0), (ro, z0), (ro, z1), (ri, z1)]) if ri > 0 else cyl(ro, z0, z1)


def cyl(r, z0, z1, x=0.0, y=0.0):
    return cq.Solid.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def cyl_axis(r, p0, p1):
    p0, p1 = V(*p0), V(*p1)
    d = p1 - p0
    return cq.Solid.makeCylinder(r, d.Length, p0, d.normalized())


def box(cx, cy, cz, sx, sy, sz):
    return cq.Solid.makeBox(sx, sy, sz, V(cx - sx / 2, cy - sy / 2, cz - sz / 2))


def polar(r, deg, z=0.0):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a), z)


def rotz(shape, deg):
    return shape.rotate(V(0, 0, 0), V(0, 0, 1), deg)


def fuse(*shapes):
    shapes = [s for s in shapes if s is not None]
    out = shapes[0]
    if len(shapes) > 1:
        out = out.fuse(*shapes[1:]).clean()
    return out


def cut(base, *tools):
    tools = [t for t in tools if t is not None]
    if not tools:
        return base
    return base.cut(*tools)


def compound(shapes):
    return cq.Compound.makeCompound(list(shapes))


def pipe(points, od, wall, bend_r):
    """Tube swept along a polyline with round bends of centre-line radius bend_r."""
    pts = [V(*p) for p in points]
    edges, cur = [], pts[0]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        d1, d2 = (b - a).normalized(), (c - b).normalized()
        ang = math.acos(max(-1.0, min(1.0, d1.dot(d2))))
        if ang < 1e-6:
            continue
        t = bend_r * math.tan(ang / 2)
        p1, p2 = b - d1 * t, b + d2 * t
        edges.append(cq.Edge.makeLine(cur, p1))
        bis = (d2 - d1).normalized()
        centre = b + bis * (bend_r / math.cos(ang / 2))
        mid = centre + (b - centre).normalized() * bend_r
        edges.append(cq.Edge.makeThreePointArc(p1, mid, p2))
        cur = p2
    edges.append(cq.Edge.makeLine(cur, pts[-1]))
    path = cq.Wire.assembleEdges(edges)
    d0 = (pts[1] - pts[0]).normalized()
    xd = V(1, 0, 0) if abs(d0.x) < 0.9 else V(0, 1, 0)
    xd = (xd - d0 * xd.dot(d0)).normalized()
    pl = cq.Plane(origin=pts[0], xDir=xd, normal=d0)
    wp = cq.Workplane(pl).circle(od / 2)
    if wall and wall < od / 2:
        wp = wp.circle(od / 2 - wall)
    return wp.sweep(cq.Workplane().add(path), transition="round").val()


def radial_bolts(n, z, r_surface, deg0=0.0, d=6.0, length=14.0, head_d=10.5, head_h=3.3):
    """Button-head screws pointing radially inward, head outside r_surface. Returns (bolts, hole_tools)."""
    bolts, holes = [], []
    for k in range(n):
        a = deg0 + 360.0 * k / n
        shank = cyl_axis(d / 2, polar(r_surface - length, a, z), polar(r_surface, a, z))
        head = cyl_axis(head_d / 2, polar(r_surface, a, z), polar(r_surface + head_h, a, z))
        bolts.append(fuse(shank, head))
        holes.append(cyl_axis(d / 2, polar(r_surface - length - 2.0, a, z), polar(r_surface + 0.01, a, z)))
    return compound(bolts), compound(holes)


def axial_bolts(n, r, deg0, z_head_top, z_nut_bot, d=6.0, head_d=10.0, head_h=6.0, nut_h=5.0, nut_d=11.0):
    """Socket-head cap screws (head below) through a stack, with nuts on top."""
    out, holes = [], []
    for k in range(n):
        x, y, _ = polar(r, deg0 + 360.0 * k / n)
        shank = cyl(d / 2, z_head_top, z_nut_bot + nut_h + 2.0, x, y)
        head = cyl(head_d / 2, z_head_top - head_h, z_head_top, x, y)
        nut = cq.Workplane("XY").polygon(6, nut_d / math.cos(math.pi / 6)).extrude(nut_h).val().translate(
            V(x, y, z_nut_bot))
        out.append(fuse(shank, head, nut))
        holes.append(cyl(d / 2 + 0.3, z_head_top - 0.01, z_nut_bot + 0.01, x, y))
    return compound(out), compound(holes)
