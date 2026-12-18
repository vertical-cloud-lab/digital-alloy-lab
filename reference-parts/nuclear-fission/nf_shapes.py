"""Parametric CadQuery builders shared by the nuclear-fission reconstructions (issue 576).

Each builder takes plain numbers (mm); the calling build.py holds the `Dim` records with their sources and passes
`float(dim)`. Nothing here encodes a particular maker's geometry: these are the generic shapes of a part class
(a shrouded radial impeller, a perforated end-fitting plate, a flanged elbow), which each build.py sizes from its
sources.
"""
from __future__ import annotations

import math

import cadquery as cq


def _arc_blade_points(r1, r2, beta1_deg, beta2_deg, t, theta0=0.0, n=24):
    """A 2D blade between radii r1 and r2 whose angle to the tangent goes linearly from beta1 to beta2 (degrees).
    Returns a closed polygon (list of (x, y)) of thickness t, centered on the camber line."""
    rs = [r1 + (r2 - r1) * i / (n - 1) for i in range(n)]
    th = [theta0]
    for i in range(1, n):
        rm = 0.5 * (rs[i] + rs[i - 1])
        b = math.radians(beta1_deg + (beta2_deg - beta1_deg) * (rm - r1) / max(r2 - r1, 1e-9))
        th.append(th[-1] + (rs[i] - rs[i - 1]) / (rm * math.tan(b)))
    left, right = [], []
    for r, a in zip(rs, th):
        da = (t / 2) / r
        left.append((r * math.cos(a + da), r * math.sin(a + da)))
        right.append((r * math.cos(a - da), r * math.sin(a - da)))
    return left + right[::-1]


def radial_impeller(D2, D_eye, b2, n_blades, blade_t, hub_d, bore_d, shroud_t, hub_len=0.0, beta1=20.0, beta2=25.0,
                    r1=None, closed=True, eye_neck_h=0.0, eye_neck_t=None, b1=None, keyway_w=0.0, keyway_d=0.0):
    """Shrouded (closed) or open radial impeller, axis z, back shroud on z=0..shroud_t.

    D2 outlet diameter; D_eye front-shroud eye diameter; b2 blade height at the outlet (b1 at the inlet, default
    b2: the front shroud is then a cone from b1 at the eye to b2 at the rim); blades from r1 (default 0.55*D_eye/2
    ... the eye radius) to D2/2, backward-curved with inlet/outlet angles beta1/beta2 to the tangent; hub boss of
    diameter hub_d extends hub_len below the back shroud; bore_d through; optional neck (wear ring) above the eye."""
    R2 = D2 / 2.0
    r_eye = D_eye / 2.0
    r1 = r1 if r1 is not None else max(hub_d / 2.0 + blade_t, 0.75 * r_eye)
    b1 = b1 if b1 is not None else b2
    body = cq.Workplane("XY").circle(R2).extrude(shroud_t)
    if hub_len > 0:
        body = body.union(cq.Workplane("XY").workplane(offset=-hub_len).circle(hub_d / 2.0).extrude(hub_len + shroud_t))
    hmax = max(b1, b2)
    for i in range(n_blades):
        pts = _arc_blade_points(r1, R2 - 0.2, beta1, beta2, blade_t, theta0=2 * math.pi * i / n_blades)
        blade = cq.Workplane("XY").workplane(offset=shroud_t - 0.01).polyline(pts).close().extrude(hmax + 0.02)
        body = body.union(blade)
    # trim the blades under the front-shroud cone (from b1 at r1 to b2 at R2)
    if abs(b1 - b2) > 1e-6:
        prof = (cq.Workplane("XZ").polyline([(0, shroud_t + b1 + 0.01 * 0), (r1, shroud_t + b1), (R2 + 1, shroud_t + b2),
                                               (R2 + 1, shroud_t + hmax + 50), (0, shroud_t + hmax + 50)]).close()
                .revolve(360, (0, 0, 0), (0, 1, 0)))
        body = body.cut(prof)
    if closed:
        top = shroud_t + b2
        if abs(b1 - b2) > 1e-6:
            # conical front shroud: revolve a strip of thickness shroud_t following the cone
            pts = [(r_eye, shroud_t + b1), (R2, shroud_t + b2), (R2, shroud_t + b2 + shroud_t), (r_eye, shroud_t + b1 + shroud_t)]
            front = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
            top = shroud_t + b1
        else:
            front = cq.Workplane("XY").workplane(offset=shroud_t + b2).circle(R2).circle(r_eye).extrude(shroud_t)
        body = body.union(front)
        if eye_neck_h > 0:
            nt = eye_neck_t if eye_neck_t is not None else shroud_t
            body = body.union(cq.Workplane("XY").workplane(offset=top + shroud_t - 0.01).circle(r_eye + nt).circle(r_eye)
                              .extrude(eye_neck_h + 0.01))
    body = body.cut(cq.Workplane("XY").workplane(offset=-hub_len - 1).circle(bore_d / 2.0).extrude(hub_len + 4 * shroud_t + hmax + 10))
    if keyway_w > 0 and keyway_d > 0:
        kw = (cq.Workplane("XY").workplane(offset=-hub_len - 1).center(bore_d / 2.0 + keyway_d / 2.0 - 0.5, 0)
              .rect(keyway_d + 1.0, keyway_w).extrude(hub_len + 2 * shroud_t + 2))
        body = body.cut(kw)
    return body


def perforated_plate(w, d, t, holes, hole_d, corner_r=0.0):
    """Rectangular plate (centered, z=0..t) with round through-holes at the given (x, y) points."""
    p = cq.Workplane("XY").rect(w, d).extrude(t)
    if corner_r > 0:
        p = p.edges("|Z").fillet(corner_r)
    if holes:
        p = p.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(holes).circle(hole_d / 2.0).extrude(t + 2))
    return p


def flanged_elbow(pipe_od, wall, bend_r, angle_deg, flange_od=0.0, flange_t=0.0, straight=0.0, n_bolts=0,
                  bolt_d=0.0, bolt_pcd=0.0):
    """A pipe bend of `angle_deg` about bend radius `bend_r` (centerline), in the XZ plane, starting at the origin
    heading +z, with optional straight ends and bolted flanges."""
    path = cq.Workplane("XZ")
    a = math.radians(angle_deg)
    # centerline: straight up, then arc turning toward +x
    pts = []
    if straight > 0:
        path = path.lineTo(0, straight)
    cx = bend_r
    mid = (cx - bend_r * math.cos(a / 2), straight + bend_r * math.sin(a / 2))
    end = (cx - bend_r * math.cos(a), straight + bend_r * math.sin(a))
    path = path.threePointArc(mid, end)
    tx, tz = math.sin(a), math.cos(a)
    if straight > 0:
        path = path.lineTo(end[0] + straight * tx, end[1] + straight * tz)
    prof = cq.Workplane("XY").circle(pipe_od / 2.0).circle(pipe_od / 2.0 - wall)
    body = prof.sweep(path, transition="round")
    if flange_od > 0 and flange_t > 0:
        f0 = cq.Workplane("XY").circle(flange_od / 2.0).circle(pipe_od / 2.0 - wall).extrude(flange_t)
        if n_bolts:
            f0 = f0.cut(cq.Workplane("XY").workplane(offset=-1).polarArray(bolt_pcd / 2.0, 0, 360, n_bolts)
                        .circle(bolt_d / 2.0).extrude(flange_t + 2))
        body = body.union(f0)
        # second flange at the far end, oriented along the end tangent
        ex = end[0] + straight * tx
        ez = end[1] + straight * tz
        f1 = f0.rotate((0, 0, 0), (0, 1, 0), angle_deg).translate((ex - flange_t * tx, 0, ez - flange_t * tz))
        body = body.union(f1)
    return body


def bolt_circle(r, n, start_deg=0.0):
    return [(r * math.cos(math.radians(start_deg + 360.0 * i / n)), r * math.sin(math.radians(start_deg + 360.0 * i / n)))
            for i in range(n)]
