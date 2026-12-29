"""Material removal and the pre-render checks, on a voxel grid in the part's frame.

Each setup sees the grid through a view turned to its own axes (a signed permutation, no copy), so a vertical tool
always removes "everything in its radius from its bottom up to the top of its flutes". A tool is a stack of
sections along its axis, measured from the programmed point: the flutes cut; the shank, the holder and a saw's
arbor only collide. Rapids cut nothing, so any material in any section during a rapid is a crash.

Checks (`Sim.run_op`): material in a non-cutting section (shank rub, holder or arbor hit), rapids into material,
any section meeting a fixture box (vise jaw, parallel, saw table), the clearance to each fixture, machine travel
for the work offset the scene chose, and (`leftover`) material left on or cut from the finished part.
"""
from __future__ import annotations

import math

import numpy as np


# ------------------------------------------------------------------------------------------------ the grid
class Grid:
    """occupancy on a box in the part frame: voxel (i, j, k) is centered at o + (i + 0.5, j + 0.5, k + 0.5) h"""

    def __init__(self, lo, hi, h):
        self.h = float(h)
        self.o = np.asarray(lo, float)
        self.n = np.maximum(np.ceil((np.asarray(hi, float) - self.o) / self.h).astype(int), 1)
        self.occ = np.zeros(tuple(self.n), dtype=bool, order="F")

    def centers(self, axis):
        return self.o[axis] + (np.arange(self.n[axis]) + 0.5) * self.h

    def fill_box(self, lo, hi, value=True):
        sl = []
        for ax in range(3):
            c = self.centers(ax)
            sl.append(slice(int(np.searchsorted(c, lo[ax])), int(np.searchsorted(c, hi[ax], side="right"))))
        self.occ[tuple(sl)] = value

    def fill_fn(self, fn, value=True):
        """set voxels where fn(X, Y, Z) (part-frame center coordinates, broadcast) is True"""
        X = self.centers(0)[:, None, None]
        Y = self.centers(1)[None, :, None]
        Z = self.centers(2)[None, None, :]
        m = np.broadcast_to(fn(X, Y, Z), self.occ.shape)
        self.occ[m] = value

    def volume(self, mask=None):
        return float((self.occ if mask is None else mask).sum()) * self.h ** 3

    def view(self, R, t=(0, 0, 0)):
        return SetupView(self, R, t)


class SetupView:
    """the grid seen in a setup's frame: p_setup = R p_part + t, R a signed permutation"""

    def __init__(self, g: Grid, R, t):
        R = np.asarray(R, float)
        perm, sgn = [], []
        for a in range(3):
            nz = np.nonzero(np.abs(R[a]) > 0.5)[0]
            if len(nz) != 1:
                raise ValueError("setup rotation must be a signed permutation (axis-aligned setups only)")
            perm.append(int(nz[0]))
            sgn.append(int(np.sign(R[a, nz[0]])))
        self.g, self.R, self.t, self.perm, self.sgn = g, R, np.asarray(t, float), perm, sgn
        V = g.occ.transpose(perm)
        V = V[tuple(slice(None, None, -1) if s < 0 else slice(None) for s in sgn)]
        self.V = V
        self.h = g.h
        self.n = np.array(V.shape)
        o = []
        for a in range(3):
            p = perm[a]
            o.append(g.o[p] + self.t[a] if sgn[a] > 0 else -(g.o[p] + g.n[p] * g.h) + self.t[a])
        self.o = np.array(o)

    def centers(self, axis, i0=0, i1=None):
        i1 = self.n[axis] if i1 is None else i1
        return self.o[axis] + (np.arange(i0, i1) + 0.5) * self.h

    def irange(self, axis, lo, hi):
        i0 = int(math.floor((lo - self.o[axis]) / self.h - 0.5)) + 1
        i1 = int(math.floor((hi - self.o[axis]) / self.h - 0.5)) + 1
        return max(i0, 0), min(i1, self.n[axis])

    def part_slices(self, i0, i1, j0, j1, k0, k1):
        """a box of view indices as part-grid index ranges"""
        rng = [(i0, i1), (j0, j1), (k0, k1)]
        out = [None] * 3
        for a in range(3):
            p = self.perm[a]
            lo, hi = rng[a]
            out[p] = (lo, hi) if self.sgn[a] > 0 else (self.g.n[p] - hi, self.g.n[p] - lo)
        return out

    def to_part(self, p):
        return np.linalg.solve(self.R, np.asarray(p, float) - self.t)

    def top_z(self):
        """the highest material in the setup frame (or None)"""
        ks = np.nonzero(self.V.any(axis=(0, 1)))[0]
        return None if len(ks) == 0 else float(self.o[2] + (ks[-1] + 1) * self.h)


# ------------------------------------------------------------------------------------------------ tools
def sections_for(tool: dict, holder: dict) -> list:
    """the tool's stack along +Z from the programmed point: dicts z0, z1, r, role, profile"""
    d = tool["d"]
    shape = tool.get("shape", "endmill")
    so = tool.get("stickout", tool.get("length", 40.0))
    if shape == "band":
        return [dict(z0=0.0, z1=tool.get("stickout", 25.4), r=70.0, role="cut", profile="flat",
                     box=(70.0, tool.get("w", 1.4) / 2))]
    if shape == "saw":
        w = tool["w"]
        secs = [dict(z0=-tool.get("nut_h", 6.0), z1=0.0, r=tool.get("nut_d", 20.0) / 2, role="screw head",
                     profile="flat"),
                dict(z0=0.0, z1=w, r=d / 2, role="cut", profile="flat"),
                dict(z0=w, z1=w + tool.get("collar_h", 12.0), r=tool.get("hub_d", 38.0) / 2, role="collar",
                     profile="flat"),
                dict(z0=w + tool.get("collar_h", 12.0), z1=so, r=tool.get("arbor_d", 25.4) / 2, role="arbor",
                     profile="flat")]
    else:
        edge = min(tool.get("edge", so), so)
        prof = "flat"
        if shape in ("drill", "chamfer", "spot"):
            prof = ("cone", math.radians(tool.get("angle", 118.0)) / 2)
        elif shape == "ball":
            prof = ("ball", d / 2)
        elif shape == "tap":
            prof = ("cone", math.radians(118.0) / 2)
        secs = [dict(z0=0.0, z1=edge, r=d / 2, role="cut", profile=prof)]
        if so > edge + 1e-6:
            secs.append(dict(z0=edge, z1=so, r=tool.get("shank_d", d) / 2, role="shank", profile="flat"))
    z = so
    for k, (length, dia) in enumerate(holder.get("stack", [])):
        secs.append(dict(z0=z, z1=z + length, r=dia / 2, role="holder", profile="flat"))
        z += length
    return secs


def _profile(prof, rho):
    if prof == "flat":
        return np.zeros_like(rho)
    kind, p = prof
    if kind == "cone":
        return rho / math.tan(p)
    if kind == "ball":
        return p - np.sqrt(np.maximum(p * p - rho * rho, 0.0))
    return np.zeros_like(rho)


def sweep(v: SetupView, a, b, sec, grow=0.0):
    """the region a section sweeps from a to b (setup frame), over the cells of its XY box:
    (i0, i1, j0, j1, cov, zlo, zhi), or None outside the grid"""
    r = sec["r"] + grow
    ax, ay, az = a
    bx, by, bz = b
    if "box" in sec:            # a band: a slab hx x hy about the axis, moving only in Z
        hx, hy = sec["box"]
        i0, i1 = v.irange(0, ax - hx, ax + hx)
        j0, j1 = v.irange(1, ay - hy, ay + hy)
        if i1 <= i0 or j1 <= j0:
            return None
        shp = (i1 - i0, j1 - j0)
        return (i0, i1, j0, j1, np.ones(shp, bool), np.full(shp, min(az, bz) + sec["z0"]),
                np.full(shp, max(az, bz) + sec["z1"]))
    i0, i1 = v.irange(0, min(ax, bx) - r, max(ax, bx) + r)
    j0, j1 = v.irange(1, min(ay, by) - r, max(ay, by) + r)
    if i1 <= i0 or j1 <= j0:
        return None
    X = v.centers(0, i0, i1)[:, None]
    Y = v.centers(1, j0, j1)[None, :]
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    wx, wy = X - ax, Y - ay
    if L2 < 1e-12:
        rho = np.sqrt(wx * wx + wy * wy)
        cov = rho <= r
        zmin, zmax = min(az, bz), max(az, bz)
        zlo = zmin + sec["z0"] + _profile(sec["profile"], rho) if sec["profile"] != "flat" else \
            np.full(rho.shape, zmin + sec["z0"])
        zhi = np.full(rho.shape, zmax + sec["z1"])
        return i0, i1, j0, j1, cov, zlo, zhi
    wd = wx * dx + wy * dy
    tc = np.clip(wd / L2, 0.0, 1.0)
    px, py = ax + tc * dx - X, ay + tc * dy - Y
    rho = np.sqrt(px * px + py * py)
    cov = rho <= r
    if abs(bz - az) < 1e-9:
        zlo = az + sec["z0"] + _profile(sec["profile"], rho)
        zhi = np.full(rho.shape, az + sec["z1"])
        return i0, i1, j0, j1, cov, zlo, zhi
    # z varies: the covering parameter interval, exact for a flat bottom
    ww = wx * wx + wy * wy
    disc = np.maximum(wd * wd - L2 * (ww - r * r), 0.0)
    sq = np.sqrt(disc)
    tlo = np.clip((wd - sq) / L2, 0.0, 1.0)
    thi = np.clip((wd + sq) / L2, 0.0, 1.0)
    za, zb = az + tlo * (bz - az), az + thi * (bz - az)
    zlo = np.minimum(za, zb) + sec["z0"]
    zhi = np.maximum(za, zb) + sec["z1"]
    if sec["profile"] != "flat":
        # sample the segment for a pointed or round bottom
        n = max(2, int(math.sqrt(L2 + (bz - az) ** 2) / (v.h * 0.5)) + 1)
        best = np.full(rho.shape, np.inf)
        for s in np.linspace(0.0, 1.0, n):
            qx, qy, qz = ax + s * dx, ay + s * dy, az + s * (bz - az)
            rr = np.sqrt((X - qx) ** 2 + (Y - qy) ** 2)
            zz = np.where(rr <= r, qz + sec["z0"] + _profile(sec["profile"], rr), np.inf)
            best = np.minimum(best, zz)
        zlo = best
    return i0, i1, j0, j1, cov, zlo, zhi


def apply_section(v: SetupView, a, b, sec, remove: bool, grow=0.0, dirty=None):
    """count material in the section's swept region; remove it when `remove`. Returns the count."""
    sw = sweep(v, a, b, sec, grow)
    if sw is None:
        return 0
    i0, i1, j0, j1, cov, zlo, zhi = sw
    if not cov.any():
        return 0
    zl = float(np.min(zlo[cov]))
    zh = float(np.max(zhi[cov]))
    k0, k1 = v.irange(2, zl, zh)
    if k1 <= k0:
        return 0
    zc = v.centers(2, k0, k1)[None, None, :]
    zone = cov[:, :, None] & (zc >= zlo[:, :, None] - 1e-9) & (zc <= zhi[:, :, None] + 1e-9)
    blk = v.V[i0:i1, j0:j1, k0:k1]
    hit = blk & zone
    n = int(hit.sum())
    if remove and n:
        blk &= ~zone
        if dirty is not None:
            dirty.append(v.part_slices(i0, i1, j0, j1, k0, k1))
    return n


# ------------------------------------------------------------------------------------------------ fixtures
def seg_rect_dist(a, b, rect):
    """2-D distance from segment ab to the rectangle (x0, y0, x1, y1)"""
    x0, y0, x1, y1 = rect

    def inside(p):
        return x0 <= p[0] <= x1 and y0 <= p[1] <= y1

    if inside(a) or inside(b):
        return 0.0
    # segment crossing an edge
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for k in range(4):
        if _seg_cross(a, b, corners[k], corners[(k + 1) % 4]):
            return 0.0

    def pd(p, q0, q1):
        qx, qy = q1[0] - q0[0], q1[1] - q0[1]
        L = qx * qx + qy * qy
        t = 0.0 if L < 1e-12 else max(0.0, min(1.0, ((p[0] - q0[0]) * qx + (p[1] - q0[1]) * qy) / L))
        return math.hypot(q0[0] + t * qx - p[0], q0[1] + t * qy - p[1])

    ds = [pd(c, a, b) for c in corners]
    for p in (a, b):
        cx, cy = min(max(p[0], x0), x1), min(max(p[1], y0), y1)
        ds.append(math.hypot(p[0] - cx, p[1] - cy))
    return min(ds)


def _seg_cross(p1, p2, p3, p4):
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2 = orient(p3, p4, p1), orient(p3, p4, p2)
    d3, d4 = orient(p1, p2, p3), orient(p1, p2, p4)
    return (d1 * d2 < 0) and (d3 * d4 < 0)


def fixture_clearance(a, b, sec, box):
    """clearance from a section swept a -> b to an axis-aligned box (lo, hi) in the setup frame; <= 0 is a hit.
    Uses the larger of the XY gap and the Z gap, so it is a lower bound on the true 3-D clearance."""
    lo, hi = box
    dxy = seg_rect_dist((a[0], a[1]), (b[0], b[1]), (lo[0], lo[1], hi[0], hi[1])) - sec["r"]
    zl = min(a[2], b[2]) + sec["z0"]
    zh = max(a[2], b[2]) + sec["z1"]
    dz = max(lo[2] - zh, zl - hi[2])
    if dxy > 0 and dz > 0:
        return math.hypot(dxy, dz)
    return max(dxy, dz)


# ------------------------------------------------------------------------------------------------ the run
class Sim:
    def __init__(self, grid: Grid):
        self.g = grid
        self.dirty = None        # a list to collect the part-grid boxes each removal changes (the renderer's)

    def setup(self, R, t=(0, 0, 0)):
        return self.g.view(R, t)

    def step(self, v: SetupView, m, secs, fixtures=(), near=2.0, remove=True):
        """one move: remove what the flutes cut, and report hits. Returns dict(removed, hits, clear)"""
        a, b = m.a, m.b
        hits = {}
        removed = 0
        rapid = m.kind != "feed"
        for sec in secs:
            role = sec["role"]
            if role == "cut" and not rapid:
                continue
            n = apply_section(v, a, b, sec, remove=False)
            if n:
                key = "rapid into material" if (rapid and role == "cut") else \
                    ("rapid: " + role if rapid else role)
                hits[key] = hits.get(key, 0) + n
            elif role == "holder" and near > 0:
                nn = apply_section(v, a, b, sec, remove=False, grow=near)
                if nn:
                    hits["holder within %.0f mm" % near] = hits.get("holder within %.0f mm" % near, 0) + nn
        if not rapid and remove:
            for sec in secs:
                if sec["role"] == "cut":
                    removed += apply_section(v, a, b, sec, remove=True, dirty=self.dirty)
        clear = {}
        for name, box in fixtures:
            c = min(fixture_clearance(a, b, sec, box) for sec in secs)
            clear[name] = c
        return dict(removed=removed, hits=hits, clear=clear)


def leftover(g: Grid, part_mask: np.ndarray, min_mm=0.5):
    """material left outside the part and part material cut away, as clusters thicker than min_mm"""
    from scipy import ndimage
    out = {}
    h = g.h
    for name, m in (("left", g.occ & ~part_mask), ("gouged", ~g.occ & part_mask)):
        dt = ndimage.distance_transform_edt(m) * h
        core = dt >= min_mm / 2.0
        lab, n = ndimage.label(m)
        keep = np.unique(lab[core])
        keep = keep[keep > 0]
        clusters = []
        for k in keep:
            sel = lab == k
            idx = np.argwhere(sel)
            lo = g.o + idx.min(0) * h
            hi = g.o + (idx.max(0) + 1) * h
            clusters.append(dict(volume_mm3=round(float(sel.sum()) * h ** 3, 1),
                                 thickness_mm=round(float(2 * dt[sel].max()), 2),
                                 lo=[round(float(x), 1) for x in lo], hi=[round(float(x), 1) for x in hi]))
        clusters.sort(key=lambda c: -c["volume_mm3"])
        out[name] = clusters
    return out
