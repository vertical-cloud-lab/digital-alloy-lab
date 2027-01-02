"""Shared helpers for the orthodontic reconstructions (issue 580): round wires through 3D points, rings and partial
rings (bonding pads) around crowns, and an arch with an inward offset. The first three are the functions the hyrax
builds (smile-graf-remanium-star-cocr-hyrax-rpe and its siblings) define locally; they are collected here so the
later orthodontic builds share them.

Conventions follow _lib/dental.py: the arch runs y = depth at the midline (incisors) to y = 0 at its distal ends, x is
lateral, and z = 0 is the occlusal plane with the crowns standing in +z toward the gingiva (the palatal vault or the
floor of the mouth is at larger z).
"""
import math

import cadquery as cq

import dental


def wire3d(pts, dia):
    """Round wire of diameter dia through 3D points: cylinders with a full ball at every joint and both ends."""
    r = dia / 2
    out = None
    for i in range(len(pts) - 1):
        a, b = cq.Vector(*pts[i]), cq.Vector(*pts[i + 1])
        seg = cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (b - a).Length, a, (b - a).normalized()))
        out = seg if out is None else out.union(seg)
    for p in pts:
        out = out.union(cq.Workplane("XY").add(cq.Solid.makeSphere(r, cq.Vector(*p), angleDegrees1=-90,
                                                                   angleDegrees2=90)))
    return out


def ring_on_tooth(x, y, ang, md, bl, gap, t, z0, h):
    """Elliptical ring around a crown of md x bl (md axis along the arch tangent ang, deg), gap inside, t thick,
    from z0 to z0 + h."""
    outer = cq.Workplane("XY").ellipse(md / 2 + gap + t, bl / 2 + gap + t).extrude(h)
    inner = cq.Workplane("XY").workplane(offset=-0.1).ellipse(md / 2 + gap, bl / 2 + gap).extrude(h + 0.2)
    return outer.cut(inner).rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, z0))


def pad_on_tooth(x, y, ang, md, bl, gap, t, z0, h, inner_sign, keep=0.5):
    """Partial ring: the part of ring_on_tooth on one side of the crown (inner_sign = +1 keeps the side toward
    +local y before rotation, -1 the other), covering `keep` of the buccolingual width from that face (0.5 = the
    whole half). Used for palatal- or lingual-only bonding pads."""
    ring = cq.Workplane("XY").ellipse(md / 2 + gap + t, bl / 2 + gap + t).extrude(h)
    hole = cq.Workplane("XY").workplane(offset=-0.1).ellipse(md / 2 + gap, bl / 2 + gap).extrude(h + 0.2)
    ring = ring.cut(hole)
    big = 4 * (md + bl)
    y_cut = (bl / 2 + gap + t) * (1 - 2 * keep)
    half = cq.Workplane("XY").box(big, big, 4 * h).translate((0, inner_sign * (big / 2 + y_cut), h / 2))
    return ring.intersect(half).rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, z0))


def make_arch(tooth_list, W, Dp, P):
    """Teeth on an arch (dental.place_teeth_on_arch) keyed by (side, name) -> (x, y, angle_deg, md, bl, h), and a
    function inward(x, y, dist) giving the point dist mm toward the inside (palatal or lingual side) of the arch."""
    teeth = {(s, n): (x, y, a, md, bl, h) for s, n, x, y, a, md, bl, h, t in
             dental.place_teeth_on_arch(tooth_list, W, Dp, P)}

    def inward(x, y, dist):
        t = 2 * x / W
        e = 1e-4
        xa, ya = dental.arch_point(t - e, W, Dp, P)
        xb, yb = dental.arch_point(t + e, W, Dp, P)
        L = math.hypot(xb - xa, yb - ya)
        nx, ny = (yb - ya) / L, -(xb - xa) / L
        return x + dist * nx, y + dist * ny
    return teeth, inward


def inward_sign(x, y, ang, inward):
    """+1 if the crown's local +y axis (before rotation by ang) points toward the inside of the arch, else -1."""
    px, py = inward(x, y, 1.0)
    a = math.radians(ang)
    ly = (-math.sin(a), math.cos(a))
    return 1 if (px - x) * ly[0] + (py - y) * ly[1] > 0 else -1


def one_solid(body):
    sols = body.solids().vals()
    assert len(sols) == 1, f"{len(sols)} separate solids"
    return cq.Workplane("XY").add(sols[0])


def smooth_path(pts, n=6):
    """Catmull-Rom points through pts (3D tuples), n per span, ends included."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j])
                                    * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(3)))
    out.append(tuple(pts[-1]))
    return out
