"""Parametric dental and intraoral shapes for the medical-instruments reconstructions (issue 580).

New for this field (not in aerospace-am-reference-parts). Every function takes plain numbers in mm; the calling
`build.py` owns the `Dim` records and their sources. Shapes are simplified on purpose (elliptical sections lofted
together, swept bars), good for size, mass, wall thickness and print behavior, not for occlusal anatomy.

Coordinates: z up (occlusal), x mesiodistal along a straight segment or across the arch, y buccolingual / along the
arch depth. Units mm.
"""
from __future__ import annotations

import math

import cadquery as cq


# --------------------------------------------------------------------------------------------------------------
# single units
# --------------------------------------------------------------------------------------------------------------
def _ellipse_loft(sections, ruled=False):
    """Loft through elliptical sections [(z, a, b), ...] (a along x, b along y; full widths)."""
    wp = cq.Workplane("XY")
    z0 = sections[0][0]
    wp = wp.workplane(offset=z0).ellipse(sections[0][1] / 2, sections[0][2] / 2)
    for (z, a, b), (zp, _, _) in zip(sections[1:], sections[:-1]):
        wp = wp.workplane(offset=z - zp).ellipse(a / 2, b / 2)
    return wp.loft(ruled=ruled, combine=True)


def prep_stump(md, bl, height, taper_deg=6.0, top_round=1.0):
    """A prepared tooth (die) as an elliptical frustum: cervical width md x bl, total convergence 2 x taper_deg,
    with the occlusal edge rounded by an extra short section. Returns a Workplane solid, base at z = 0."""
    t = math.tan(math.radians(taper_deg))
    h1 = height - top_round
    a1, b1 = md - 2 * h1 * t, bl - 2 * h1 * t
    a2, b2 = a1 - 2 * top_round * 0.75, b1 - 2 * top_round * 0.75
    return _ellipse_loft([(0.0, md, bl), (h1, a1, b1), (height, max(a2, 1.0), max(b2, 1.0))])


def coping(md, bl, height, wall, taper_deg=6.0, top_round=1.0, cement_gap=0.0, collar=0.0):
    """Metal coping (substructure of a metal-ceramic crown): a shell of thickness `wall` over a prep stump, open at
    the margin. `cement_gap` widens the inside; `collar` adds a thicker band at the margin (metal collar)."""
    g = cement_gap
    inner = prep_stump(md + 2 * g, bl + 2 * g, height + g, taper_deg, top_round)
    outer = prep_stump(md + 2 * (g + wall), bl + 2 * (g + wall), height + g + wall, taper_deg, top_round + wall * 0.5)
    shell = outer.cut(inner)
    if collar > 0:
        band = (cq.Workplane("XY").ellipse((md + 2 * (g + wall + collar)) / 2, (bl + 2 * (g + wall + collar)) / 2)
                .extrude(0.8).cut(inner))
        shell = shell.union(band)
    # trim anything below the margin plane
    return shell.intersect(cq.Workplane("XY").box(4 * md, 4 * bl, 4 * height, centered=(True, True, False)))


def anatomic_crown(md, bl, height, cusps=4, cusp_h=1.6, convex=1.08, waist=0.92):
    """Solid anatomic-ish crown body: lofted ellipses from the cervical line (waist) out to the height of contour
    (convex) and in to the occlusal table, with `cusps` spherical cusps on top. Base at z = 0."""
    s = [(0.0, md * waist, bl * waist), (height * 0.35, md * convex, bl * convex),
         (height - cusp_h, md * 0.92, bl * 0.90)]
    body = _ellipse_loft(s)
    r = min(md, bl) * 0.28
    zc = height - cusp_h - r + cusp_h
    if cusps >= 4:
        pts = [(sx * md * 0.22, sy * bl * 0.22) for sx in (-1, 1) for sy in (-1, 1)]
    elif cusps == 2:
        pts = [(0, -bl * 0.22), (0, bl * 0.22)]
    else:
        pts = [(0, 0)]
    for x, y in pts:
        body = body.union(cq.Workplane("XY").sphere(r).translate((x, y, zc)))
    # keep the cusps inside the occlusal outline
    clip = _ellipse_loft([(0.0, md * 2, bl * 2), (height + 2, md * 0.98, bl * 0.96)])
    return body.intersect(clip).intersect(cq.Workplane("XY").box(3 * md, 3 * bl, height, centered=(True, True, False)))


def full_crown(md, bl, height, prep_md, prep_bl, prep_h, taper_deg=6.0, cusps=4, cement_gap=0.03):
    """Full-contour metal crown: an anatomic body with the prep (plus cement gap) removed from below."""
    body = anatomic_crown(md, bl, height, cusps=cusps)
    die = prep_stump(prep_md + 2 * cement_gap, prep_bl + 2 * cement_gap, prep_h + cement_gap, taper_deg)
    return body.cut(die.translate((0, 0, -0.001)))


def ellipsoid(a, b, c):
    """Solid ellipsoid with semi-axes a, b, c centered at the origin."""
    sph = cq.Solid.makeSphere(1.0, angleDegrees1=-90, angleDegrees2=90)
    return cq.Workplane("XY").add(sph.transformGeometry(cq.Matrix([[a, 0, 0, 0], [0, b, 0, 0], [0, 0, c, 0]])))


def pontic(md, bl, height, ridge_lap=1.0, cusps=4):
    """Pontic: an anatomic body whose underside is ovate (the lower part rounded by an ellipsoid), its lowest point
    `ridge_lap` above z = 0."""
    body = anatomic_crown(md, bl, height, cusps=cusps)
    rounder = ellipsoid(md * 0.62, bl * 0.62, height * 0.75).translate((0, 0, height * 0.72))
    upper = cq.Workplane("XY").box(md * 2, bl * 2, height, centered=(True, True, False)).translate((0, 0, height * 0.55))
    return body.intersect(rounder.union(upper)).translate((0, 0, ridge_lap))


def connector(p0, p1, width, height, z):
    """Bridge connector: an elliptical rod of the given width (buccolingual) and height (occluso-gingival) between
    two points (x, y) at height z. Cross-section area = pi/4 * width * height."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    rod = (cq.Workplane("YZ").ellipse(width / 2, height / 2).extrude(L)
           .rotate((0, 0, 0), (0, 0, 1), ang).translate((x0, y0, z)))
    return rod


# --------------------------------------------------------------------------------------------------------------
# arches
# --------------------------------------------------------------------------------------------------------------
def arch_point(t, width, depth, p=2.0):
    """Point on a dental arch y = depth * (1 - |x / (width/2)|^p): t in [-1, 1] runs from one end (x = -width/2,
    y = 0) through the midline (x = 0, y = depth) to the other end. p = 2 is a parabola; p of 2.5-3 gives the
    rounder front of a real arch (and keeps inward offsets from folding at the midline). Returns (x, y)."""
    x = t * width / 2
    y = depth * (1 - abs(t) ** p)
    return x, y


def arch_points(width, depth, n=41, t0=-1.0, t1=1.0, inset=0.0, p=2.0):
    """n points along the arch from t0 to t1, offset toward the inside of the arch by `inset` mm."""
    pts = [arch_point(t0 + (t1 - t0) * i / (n - 1), width, depth, p) for i in range(n)]
    return _offset_inward(pts, inset) if inset else pts


def _offset_inward(pts, inset):
    """Offset a polyline toward the concave side by `inset` (approximate, via averaged normals)."""
    out = []
    n = len(pts)
    for i in range(n):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty) or 1.0
        nx, ny = ty / L, -tx / L  # right normal of the direction of travel
        out.append((pts[i][0] + inset * nx, pts[i][1] + inset * ny))
    return out


def sweep_profile_along(points, profile_pts, z=0.0):
    """Sweep a closed 2D profile along a planar spline through `points` (x, y) at height z. The profile is given as
    [(u, v), ...] in the plane normal to the path at its start, u along the path's right-hand normal (in the XY plane)
    and v up (z). The binormal is held at +z, so the profile never twists."""
    p3 = [cq.Vector(x, y, z) for x, y in points]
    path = cq.Workplane("XY").spline([(p.x, p.y, p.z) for p in p3], includeCurrent=False)
    t0 = (p3[1] - p3[0]).normalized()
    right = cq.Vector(t0.y, -t0.x, 0).normalized()
    # normal = -t0 makes the plane's y axis +z (y = normal x xDir), so v in the profile points up
    plane = cq.Plane(origin=p3[0], xDir=right, normal=-t0)
    prof = cq.Workplane(plane).polyline(profile_pts).close()
    # the default (corrected Frenet) mode keeps a planar path's profile upright; the fixed-binormal mode
    # (normal=(0, 0, 1)) returns a degenerate solid in CadQuery 2.8, so it is not used
    return prof.sweep(path, isFrenet=False, transition="round")


def half_pear(height, thickness, n=12):
    """Half-pear lingual-bar cross-section: flat against the mucosa (u = 0), bulging toward the tongue (u > 0),
    thickest at the bottom and thinning to a rounded edge at the top. Closed polyline [(u, v), ...]."""
    pts = [(0.0, 0.0)]
    for i in range(0, n):
        v = height * i / n
        u = thickness * (1.0 - (v / height) ** 1.6) ** 0.7
        pts.append((max(u, 0.15 * thickness), v))
    pts.append((0.0, height))
    return pts


def round_rod_profile(r, n=16, center=(0.0, 0.0)):
    return [(center[0] + r * math.cos(2 * math.pi * i / n), center[1] + r * math.sin(2 * math.pi * i / n))
            for i in range(n)]


def tapered_arm(points, z, w0, w1, t0=None, t1=None, segments=None):
    """A clasp arm (or any tapered wire) as a chain of cones along a polyline in XY at height z, round in section,
    tapering from diameter w0 at the first point to w1 at the last, with a ball at each joint. (t0, t1 are accepted
    for a half-round arm but the section is drawn round: the difference is below this grade's uncertainty.)"""
    n = len(points)
    solid = None
    for i in range(n - 1):
        f0, f1 = i / (n - 1), (i + 1) / (n - 1)
        ra, rb = (w0 + (w1 - w0) * f0) / 2, (w0 + (w1 - w0) * f1) / 2
        (x0, y0), (x1, y1) = points[i], points[i + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6:
            continue
        d = cq.Vector((x1 - x0) / L, (y1 - y0) / L, 0)
        if abs(ra - rb) < 1e-6:  # OCC refuses a cone with equal radii
            cone = cq.Solid.makeCylinder(ra, L, cq.Vector(x0, y0, z), d)
        else:
            cone = cq.Solid.makeCone(ra, rb, L, cq.Vector(x0, y0, z), d)
        seg = cq.Workplane("XY").add(cone)
        if i < n - 2:
            seg = seg.union(cq.Workplane("XY").add(cq.Solid.makeSphere(rb * 1.001)).translate((x1, y1, z)))
        solid = seg if solid is None else solid.union(seg)
    tip = cq.Workplane("XY").add(cq.Solid.makeSphere(w1 / 2 * 1.001)).translate((points[-1][0], points[-1][1], z))
    return solid.union(tip)


def arc_points(cx, cy, r, a0_deg, a1_deg, n=9):
    return [(cx + r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / (n - 1))),
             cy + r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / (n - 1)))) for i in range(n)]


def mesh_strip(points, z, width, bar_w, bar_t, pitch):
    """Retention meshwork over an edentulous ridge: two rails along `points` (offset +-width/2) with rungs every
    `pitch` mm, all bar_w wide and bar_t thick. Returns a Workplane solid."""
    left = _offset_inward(points, width / 2)
    right = _offset_inward(points, -width / 2)
    prof = [(-bar_w / 2, 0), (bar_w / 2, 0), (bar_w / 2, bar_t), (-bar_w / 2, bar_t)]
    body = sweep_profile_along(left, prof, z).union(sweep_profile_along(right, prof, z))
    # rungs
    acc = 0.0
    for i in range(1, len(points)):
        seg = math.dist(points[i - 1], points[i])
        acc += seg
        if acc >= pitch:
            acc = 0.0
            (xa, ya), (xb, yb) = left[i], right[i]
            L = math.hypot(xb - xa, yb - ya)
            ang = math.degrees(math.atan2(yb - ya, xb - xa))
            rung = (cq.Workplane("XY").box(L, bar_w, bar_t, centered=(False, True, False))
                    .rotate((0, 0, 0), (0, 0, 1), ang).translate((xa, ya, z)))
            body = body.union(rung)
    return body


# --------------------------------------------------------------------------------------------------------------
# a simple jaw model (for context views and fit checks)
# --------------------------------------------------------------------------------------------------------------
# Mean crown widths, mm (mesiodistal x buccolingual x crown height), maxillary and mandibular permanent teeth, from
# the usual dental-anatomy tables (Nelson, Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., 2015,
# tooth-measurement tables): rounded values, used only to place teeth and size copings.
MAX_TEETH = [("central incisor", 8.5, 7.0, 10.5), ("lateral incisor", 6.5, 6.0, 9.0), ("canine", 7.5, 8.0, 10.0),
             ("first premolar", 7.0, 9.0, 8.5), ("second premolar", 6.5, 9.0, 8.5), ("first molar", 10.0, 11.0, 7.5),
             ("second molar", 9.0, 11.0, 7.0)]
MAND_TEETH = [("central incisor", 5.0, 6.0, 9.0), ("lateral incisor", 5.5, 6.5, 9.5), ("canine", 7.0, 7.5, 11.0),
              ("first premolar", 7.0, 7.5, 8.5), ("second premolar", 7.0, 8.0, 8.0), ("first molar", 11.0, 10.5, 7.5),
              ("second molar", 10.5, 10.0, 7.0)]


def place_teeth_on_arch(teeth, width, depth, p=2.0):
    """Centers and tangent angles (deg) of the teeth of one quadrant pair along the arch, from the midline out,
    using their mesiodistal widths as arc lengths. Returns [(side, name, x, y, angle_deg, md, bl, h, t)]."""
    import numpy as np
    ts = np.linspace(0, 1, 4001)
    xy = np.array([arch_point(t, width, depth, p) for t in ts])
    seg = np.hypot(np.diff(xy[:, 0]), np.diff(xy[:, 1]))
    s = np.concatenate([[0], np.cumsum(seg)])
    out = []
    for side in (1, -1):
        acc = 0.0
        for name, md, bl, h in teeth:
            sc = acc + md / 2
            acc += md
            i = int(np.searchsorted(s, sc))
            i = min(i, len(ts) - 2)
            x, y = xy[i]
            dx, dy = xy[i + 1] - xy[i]
            ang = math.degrees(math.atan2(dy, dx))
            out.append((side, name, side * x, y, ang if side > 0 else 180 - ang, md, bl, h, side * ts[i]))
    return out


# --------------------------------------------------------------------------------------------------------------
# axisymmetric dies and copings (for in-vitro studies that use a turned metal master die)
# --------------------------------------------------------------------------------------------------------------
def die_profile(base_dia, top_dia, axial_h, margin="chamfer", margin_w=0.5, top_round=0.5, base_h=0.0):
    """Half-profile [(r, z), ...] of a turned master die: the margin at z = 0 (a chamfer or shoulder of width
    margin_w), an axial wall tapering from base_dia to top_dia over axial_h, and a rounded occlusal edge.
    base_h > 0 adds a cylindrical root below the margin (part of the die, not of the coping)."""
    rb, rt = base_dia / 2, top_dia / 2
    pts = []
    if base_h > 0:
        pts += [(0.0, -base_h), (rb + margin_w, -base_h)]
    else:
        pts += [(0.0, 0.0)]
    if margin == "shoulder":
        pts += [(rb + margin_w, 0.0), (rb, 0.0)]
    elif margin == "chamfer":
        pts += [(rb + margin_w, 0.0), (rb, margin_w)]
    else:  # knife edge
        pts += [(rb, 0.0)]
    z_wall0 = pts[-1][1]
    # rounded top edge: approximate the quarter round by a few points
    n = 6
    zt = z_wall0 + axial_h
    for i in range(n + 1):
        a = math.pi / 2 * i / n
        r = rt - top_round + top_round * math.cos(a)
        z = zt - top_round + top_round * math.sin(a)
        pts.append((r, z))
    pts.append((0.0, zt))
    out = []
    for p in pts:
        if not out or math.dist(p, out[-1]) > 1e-6:
            out.append(p)
    return out


def revolve_profile(pts):
    """Revolve a closed half-profile [(r, z), ...] (r >= 0, closed along the axis) about z."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def revolved_coping(die_pts, wall, gap, margin_short=0.0, gap_starts_above=0.0, z_margin=0.0, r_margin=None):
    """Coping over a turned die: inside = die grown by `gap` (zero gap for the first `gap_starts_above` mm above the
    margin), outside = inside grown by `wall`; trimmed `margin_short` above the die margin at z_margin, and (for a
    shoulder) cut flush at radius r_margin. Uses shapely buffers on the half-profile, then revolves.
    Returns (coping, die) Workplanes."""
    from shapely.geometry import Polygon, box
    die = Polygon(die_pts)
    keep = box(0.0, z_margin + margin_short, 1e3, 1e3)
    inner = die.buffer(gap, join_style=1, quad_segs=8) if gap > 0 else die
    if gap > 0 and gap_starts_above > 0:
        low = box(0.0, -1e3, 1e3, z_margin + gap_starts_above)
        inner = die.intersection(low).union(inner.difference(low))
    outer = die.buffer(gap + wall, join_style=1, quad_segs=8)
    shell = outer.difference(inner).intersection(keep).intersection(box(0.0, -1e3, 1e3, 1e3))
    if r_margin is not None:  # end flush with the outer edge of a shoulder margin
        shell = shell.intersection(box(0.0, -1e3, r_margin, 1e3))
    if shell.geom_type != "Polygon":
        shell = max(shell.geoms, key=lambda g: g.area)
    ring = [(max(0.0, r), z) for r, z in list(shell.exterior.coords)[:-1]]
    coping = revolve_profile(_clean_ring(ring))
    return coping, revolve_profile(die_pts)


def _clean_ring(ring, tol=1e-4):
    out = []
    for p in ring:
        if not out or math.dist(p, out[-1]) > tol:
            out.append(p)
    if math.dist(out[0], out[-1]) <= tol:
        out.pop()
    return out
