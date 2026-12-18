"""Layered TPMS (gyroid) solids for CadQuery reconstructions.

New in this field folder (not from the aerospace repo). A sheet gyroid |f(x, y, z)| <= t is sliced into horizontal
layers; each layer's cross-section at its mid-height is traced with contourpy (marching squares), simplified, and
extruded by the layer thickness. The result is a stair-stepped solid, the way a powder-bed printer builds it, with
steps of `dz` (0.25-0.5 mm here, against FT-1's 30-50 um layers). It is a geometry stand-in for renders, FT-1 fits
and test prints, not a smooth surface model.

    from tpms import gyroid_sheet_layers, gyroid_level_for_thickness
    t = gyroid_level_for_thickness(1.2, cell=(10, 10, 5))
    solid = gyroid_sheet_layers((0, 100), (-25, 25), (0, 10), cell=(10, 10, 5), level=t, dz=0.5)

f(x, y, z) = sin X cos Y + sin Y cos Z + sin Z cos X with X = 2 pi x / a, Y = 2 pi y / b, Z = 2 pi z / c.
"""
from __future__ import annotations

import math

import numpy as np
import cadquery as cq


def gyroid(x, y, z, cell, phase=(0.0, 0.0, 0.0)):
    a, b, c = cell
    X = 2 * math.pi * (x - phase[0]) / a
    Y = 2 * math.pi * (y - phase[1]) / b
    Z = 2 * math.pi * (z - phase[2]) / c
    return np.sin(X) * np.cos(Y) + np.sin(Y) * np.cos(Z) + np.sin(Z) * np.cos(X)


def gyroid_level_for_thickness(thickness, cell, n=60):
    """Level t such that the sheet |f| <= t has the given mean wall thickness (mm), measured along the normal.

    Wall thickness ~ 2 t / |grad f| near f = 0; averaged over the f = 0 surface on an n^3 grid of one cell."""
    a, b, c = cell
    xs = np.linspace(0, a, n, endpoint=False)
    ys = np.linspace(0, b, n, endpoint=False)
    zs = np.linspace(0, c, n, endpoint=False)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    f = gyroid(X, Y, Z, cell)
    kx, ky, kz = 2 * math.pi / a, 2 * math.pi / b, 2 * math.pi / c
    Xa, Ya, Za = kx * X, ky * Y, kz * Z
    gx = kx * (np.cos(Xa) * np.cos(Ya) - np.sin(Za) * np.sin(Xa))
    gy = ky * (-np.sin(Xa) * np.sin(Ya) + np.cos(Ya) * np.cos(Za))
    gz = kz * (-np.sin(Ya) * np.sin(Za) + np.cos(Za) * np.cos(Xa))
    g = np.sqrt(gx ** 2 + gy ** 2 + gz ** 2)
    near = np.abs(f) < 0.05
    gmean = float(np.mean(g[near]))
    return thickness * gmean / 2.0


def gyroid_level_for_fraction(fraction, cell, n=72):
    """Level t such that the sheet |f| <= t fills the given volume fraction of a cell (bisection on an n^3 grid)."""
    a, b, c = cell
    g = np.linspace(0, 1, n, endpoint=False)
    X, Y, Z = np.meshgrid(g * a, g * b, g * c, indexing="ij")
    af = np.abs(gyroid(X, Y, Z, cell)).ravel()
    return float(np.quantile(af, fraction))


def _rdp(pts, eps):
    """Ramer-Douglas-Peucker on an open polyline (N x 2)."""
    if len(pts) < 3:
        return pts
    keep = np.zeros(len(pts), dtype=bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        p, q = pts[i], pts[j]
        d = q - p
        L = math.hypot(d[0], d[1])
        seg = pts[i + 1:j] - p
        if L < 1e-12:
            dist = np.hypot(seg[:, 0], seg[:, 1])
        else:
            dist = np.abs(d[0] * seg[:, 1] - d[1] * seg[:, 0]) / L
        k = int(np.argmax(dist))
        if dist[k] > eps:
            m = i + 1 + k
            keep[m] = True
            stack.append((i, m))
            stack.append((m, j))
    return pts[keep]


def _ring(pts, eps):
    """Closed ring (first point repeated or not) -> simplified list of (x, y) without the repeat, or None."""
    pts = np.asarray(pts, dtype=float)
    if np.allclose(pts[0], pts[-1]):
        pts = pts[:-1]
    if len(pts) < 3:
        return None
    # split the ring at its farthest point from the start so RDP keeps the shape
    far = int(np.argmax(np.hypot(*(pts - pts[0]).T)))
    a = _rdp(pts[:far + 1], eps)
    b = _rdp(np.vstack([pts[far:], pts[:1]]), eps)
    ring = np.vstack([a, b[1:-1]])
    if len(ring) < 3:
        return None
    area = 0.5 * np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1])
    if abs(area) < 1e-3:
        return None
    return [(float(x), float(y)) for x, y in ring]


def layer_polygons(xr, yr, z, cell, level, res=0.1, eps=0.02, phase=(0.0, 0.0, 0.0), keepout=()):
    """Filled polygons (outer ring, [hole rings]) of the sheet |f| <= level at height z, clipped to the rectangle.

    keepout: circles (x, y, r, z0, z1) left empty (for sleeves or holes that pass through the lattice)."""
    import contourpy
    nx = max(int(round((xr[1] - xr[0]) / res)) + 1, 3)
    ny = max(int(round((yr[1] - yr[0]) / res)) + 1, 3)
    xs = np.linspace(xr[0], xr[1], nx)
    ys = np.linspace(yr[0], yr[1], ny)
    Xg, Yg = np.meshgrid(xs, ys)
    g = np.abs(gyroid(Xg, Yg, z, cell, phase)) - level
    for cx, cy, cr, cz0, cz1 in keepout:
        if cz0 <= z <= cz1:
            d = cr - np.hypot(Xg - cx, Yg - cy)  # > 0 inside the circle
            g = np.maximum(g, d)
    gen = contourpy.contour_generator(xs, ys, g, fill_type=contourpy.FillType.OuterOffset)
    pts_list, offs_list = gen.filled(-1e9, 0.0)
    polys = []
    for pts, offs in zip(pts_list, offs_list):
        rings = [pts[offs[k]:offs[k + 1]] for k in range(len(offs) - 1)]
        outer = _ring(rings[0], eps)
        if outer is None:
            continue
        holes = [h for h in (_ring(r, eps) for r in rings[1:]) if h is not None]
        polys.append((outer, holes))
    return polys


def _spline_or_line(pts):
    pts = [cq.Vector(x, y, 0) for x, y in pts]
    if len(pts) == 2 or (len(pts) > 2 and (pts[-1] - pts[0]).Length < 1e-6 and len(pts) < 4):
        return cq.Edge.makeLine(pts[0], pts[-1])
    return cq.Edge.makeSpline(pts)


def _ring_edges(ring, bounds, step):
    """Edges of a closed ring: straight lines along the clipping rectangle, B-splines elsewhere.

    ring: list of (x, y) without repeat; bounds: (x0, x1, y0, y1); step: spacing (mm) of spline points."""
    x0, x1, y0, y1 = bounds
    tol = 1e-6

    def side(p):
        if abs(p[0] - x0) < tol: return "x0"
        if abs(p[0] - x1) < tol: return "x1"
        if abs(p[1] - y0) < tol: return "y0"
        if abs(p[1] - y1) < tol: return "y1"
        return None
    n = len(ring)
    sides = [side(p) for p in ring]
    if all(s is None for s in sides):  # a hole or an island: one periodic spline
        pts = np.asarray(ring)
        keep = _subsample(pts, step, closed=True)
        if len(keep) < 5:
            return [cq.Edge.makeLine(cq.Vector(*a, 0), cq.Vector(*b, 0)) for a, b in zip(keep, np.roll(keep, -1, 0))]
        return [cq.Edge.makeSpline([cq.Vector(x, y, 0) for x, y in keep], periodic=True)]
    # rotate so the ring starts at a boundary point that follows an interior point (or any boundary point)
    start = next((i for i in range(n) if sides[i] is not None and sides[i - 1] is None), None)
    if start is None:
        start = next(i for i in range(n) if sides[i] is not None)
    R = ring[start:] + ring[:start] + [ring[start]]
    S = sides[start:] + sides[:start] + [sides[start]]
    edges, i = [], 0
    while i < len(R) - 1:
        if S[i] is not None and S[i + 1] is not None and (S[i] == S[i + 1] or _same_line(R[i], R[i + 1], bounds)):
            j = i + 1  # straight run along one side of the rectangle
            while j < len(R) - 1 and S[j + 1] is not None and _same_line(R[i], R[j + 1], bounds):
                j += 1
            edges.append(cq.Edge.makeLine(cq.Vector(*R[i], 0), cq.Vector(*R[j], 0)))
            i = j
        else:
            j = i + 1  # interior run up to the next boundary point
            while j < len(R) - 1 and S[j] is None:
                j += 1
            run = np.asarray(R[i:j + 1])
            keep = _subsample(run, step, closed=False)
            edges.append(_spline_or_line([tuple(p) for p in keep]))
            i = j
    return edges


def _same_line(p, q, bounds):
    x0, x1, y0, y1 = bounds
    tol = 1e-6
    return ((abs(p[0] - x0) < tol and abs(q[0] - x0) < tol) or (abs(p[0] - x1) < tol and abs(q[0] - x1) < tol) or
            (abs(p[1] - y0) < tol and abs(q[1] - y0) < tol) or (abs(p[1] - y1) < tol and abs(q[1] - y1) < tol))


def _subsample(pts, step, closed):
    """Keep points about `step` apart along the polyline (always the first and, if open, the last)."""
    d = np.hypot(*np.diff(pts, axis=0).T)
    s = np.concatenate([[0], np.cumsum(d)])
    if s[-1] < 1e-9:
        return pts[:1]
    nseg = max(int(round(s[-1] / step)), 1 if not closed else 5)
    targets = np.linspace(0, s[-1], nseg + 1)
    idx = np.unique(np.searchsorted(s, targets).clip(0, len(pts) - 1))
    out = pts[idx]
    if not closed:
        if not np.allclose(out[-1], pts[-1]):
            out = np.vstack([out, pts[-1:]])
        if not np.allclose(out[0], pts[0]):
            out = np.vstack([pts[:1], out])
    else:
        if len(out) > 1 and np.allclose(out[0], out[-1]):
            out = out[:-1]
    return out


def _wire(ring, spline, bounds=None, step=0.6):
    if spline:
        return cq.Wire.assembleEdges(_ring_edges(list(ring), bounds, step))
    pts = [cq.Vector(x, y, 0) for x, y in ring]
    return cq.Wire.makePolygon(pts, close=True)


def _face(outer, holes, spline=False, bounds=None, step=0.6):
    return cq.Face.makeFromWires(_wire(outer, spline, bounds, step), [_wire(h, spline, bounds, step) for h in holes])


def gyroid_sheet_layers(xr, yr, zr, cell, level, dz=0.5, res=0.1, eps=0.02, phase=(0.0, 0.0, 0.0), spline=False,
                        step=0.6, fuse=False, keepout=()):
    """Stair-stepped sheet-gyroid solid filling the box xr x yr x zr (mm), as one compound of layer prisms.

    spline=True traces each ring with B-splines through points `step` mm apart, and straight lines where the ring runs
    along the box edge, instead of a polygon: far fewer faces and a much smaller STEP file. fuse=True glues the layer
    prisms into one solid (OCC's glue option, for shapes that only touch), so exported meshes are watertight."""
    solids = []
    nlay = max(int(round((zr[1] - zr[0]) / dz)), 1)
    h = (zr[1] - zr[0]) / nlay
    for k in range(nlay):
        z0 = zr[0] + k * h
        for outer, holes in layer_polygons(xr, yr, z0 + h / 2, cell, level, res, eps, phase, keepout):
            try:
                f = _face(outer, holes, spline, (xr[0], xr[1], yr[0], yr[1]), step)
                s = cq.Solid.extrudeLinear(f, cq.Vector(0, 0, h)).translate(cq.Vector(0, 0, z0))
                if s.isValid():
                    solids.append(s)
            except Exception:  # a degenerate sliver; skip it
                continue
    if fuse and len(solids) > 1:  # glue the stacked prisms into one solid (watertight meshes for test prints)
        return solids[0].fuse(*solids[1:], glue=True)
    return cq.Compound.makeCompound(solids)
