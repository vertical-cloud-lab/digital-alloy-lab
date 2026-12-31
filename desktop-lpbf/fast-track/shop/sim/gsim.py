"""gsim: cut a job's G-code on a voxel model of the blank, check it for crashes and clearances, and render it.

    python gsim.py path/to/job.json [--video] [--fps 30] [--max-seconds 120] [--no-stills] [--voxel MM]
    xvfb-run -a python gsim.py ...      (stills and video need a display; xvfb-run gives a virtual one)

Writes into the job's "out" folder: sim.json (everything), sim.md (a short report), stills/<setup>_*.png and, with
--video, <piece>.mp4. The job format is in this folder's test/make_test.py and in the docstring of load_job() below.

Frames
    PART frame: the blank and target STLs, and the voxel grid (one grid for all setups, so the stock carries over).
    WCS (G54): part_to_wcs (4x4) maps part points to WCS at A = 0. With "rotary": {"axis": "X"}, at A = theta the
        part and the "rotary" fixtures are turned by theta about the WCS X axis (right-hand rule, through the WCS
        origin): p_wcs = Rx(theta) (part_to_wcs p). The tool always points down the WCS -Z axis.
    Machine: tip machine position = tip WCS position + wcs_in_machine; the gauge line is gauge_len above the tip;
        Z home puts the gauge line at machine Z 0. Z travel limits apply to the gauge line, X and Y to the tip.

Method
    Material removal: every move is cut into straight pieces (arcs into chords with a sagitta under chord_tol, ramps
    into pieces at most dz_max deep, long moves into pieces at most 10 mm long). For each piece, every stock voxel
    inside the box around the swept cutting part is tested exactly against the swept solid of the vertical tool: its
    WCS point q is removed if q is within the cutting radius R of the piece in XY (distance d) and
    z_low + profile(d) <= q_z <= z_high + flute_len. That is exact for horizontal and vertical pieces and good to
    dz_max on ramps. A voxel is stock if its center is inside the blank, target if its center is inside the target.
    Crash and clearance: per setup and A index, the stock and each fixture are kept as a WCS height map (the top of
    the material in each column, on a grid of voxel_mm, "solid below the top"). Each body of the tool (cutting part,
    neck, shank, holder cylinders, spindle nose cylinders) is a vertical cylinder; its swept volume over a piece is
    a stadium in XY times a Z range, and its distance to a column of material is
    hypot(max(d - r, 0), max(z_bottom - top, 0)), so the minimum clearance and any overlap are computed exactly over
    every column for every piece: continuous along the path, no sampling in time; the lateral resolution is one
    column (voxel_mm). The stock map is cut down with each piece's lower envelope, so it is current at every move.
    The non-cutting bodies are checked against the stock after the piece's cut (the material the flutes take on the
    same piece doesn't count); the cutting part against fixtures and the table always, and against the stock on G00
    moves (RAPID INTO STOCK).
    A moves: the stock and the rotary fixtures sweep a solid of revolution about X; the tool's bodies (all of them)
    must stay outside the largest radius of material over their X range (a full-turn bound). If they don't, the
    move is sampled every <= 0.5 mm of arc at that radius and the stock voxels and fixture vertices are tested.
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import os
import pathlib
import re
import sys
import time

import numpy as np
from scipy import ndimage

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gcode  # noqa: E402

TOOL_TYPES = ("flat", "bull", "ball", "drill", "spot", "chamfer", "tap", "face")
MAX_VOX = 40e6            # voxel cap; the voxel size grows to stay under it (and says so)
MAX_PIECE_MM = 10.0       # long moves are split so the video's stock keeps up with the tool
TOL = 0.01                # mm: overlaps smaller than this are contact, not collision
TOOL_CHANGE_S = 3.0
DEFAULT_A_DEG_S = 100.0   # rotary index speed when the job gives none (assumed)
SEARCH_CAP = 150.0        # mm: clearances beyond this are reported as "> 150"
TABLE_WARN_MM = 5.0


# ----------------------------------------------------------------------------------------------- geometry input
def read_stl(path):
    """triangles (n, 3, 3) float64 from a binary or ASCII STL (from analysis/machining/camotics_sim.py)"""
    with open(path, "rb") as f:
        head = f.read(84)
        n = int.from_bytes(head[80:84], "little")
        size = os.path.getsize(path)
        if size == 84 + 50 * n:
            dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
            return np.fromfile(f, dtype=dt, count=n)["v"].astype(np.float64)
    txt = open(path, errors="replace").read()
    v = np.array(re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", txt), float)
    return v.reshape(-1, 3, 3)


class Grid:
    """voxel grid in the part frame: centers lo + (i + 0.5) h"""

    def __init__(self, lo, h, n):
        self.lo = np.asarray(lo, float)
        self.h = float(h)
        self.n = np.asarray(n, int)
        self.c = [self.lo[a] + (np.arange(self.n[a]) + 0.5) * self.h for a in range(3)]
        self.hi = self.lo + self.n * self.h


def make_grid(tris, h):
    lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    note = None
    while True:
        n = np.ceil((hi - lo) / h - 1e-9).astype(int) + 2
        if np.prod(n.astype(float)) <= MAX_VOX:
            break
        h *= 1.1
        note = "voxel size raised to %.3f mm to stay under %.0f M voxels" % (h, MAX_VOX / 1e6)
    return Grid(lo - h, h, n), note


def _scan(tris, cx, cy, lo_xy, h_xy, n_xy):
    """yields (column i, column j, z, sign, triangle index) for every column center inside a triangle's XY shadow
    (vectorized in chunks). sign = +1 where the surface faces down (entering the solid going up)."""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    area2 = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    keep = np.abs(area2) > 1e-12
    a, b, c, area2 = a[keep], b[keep], c[keep], area2[keep]
    sign = np.where(area2 > 0, -1, 1).astype(np.int16)
    eps = (1.234567e-6, 2.469134e-6)
    i0 = np.clip(np.ceil((np.minimum(np.minimum(a[:, 0], b[:, 0]), c[:, 0]) - lo_xy[0] - eps[0]) / h_xy - 0.5)
                 .astype(np.int64), 0, n_xy[0])
    i1 = np.clip(np.floor((np.maximum(np.maximum(a[:, 0], b[:, 0]), c[:, 0]) - lo_xy[0] - eps[0]) / h_xy - 0.5)
                 .astype(np.int64), -1, n_xy[0] - 1)
    j0 = np.clip(np.ceil((np.minimum(np.minimum(a[:, 1], b[:, 1]), c[:, 1]) - lo_xy[1] - eps[1]) / h_xy - 0.5)
                 .astype(np.int64), 0, n_xy[1])
    j1 = np.clip(np.floor((np.maximum(np.maximum(a[:, 1], b[:, 1]), c[:, 1]) - lo_xy[1] - eps[1]) / h_xy - 0.5)
                 .astype(np.int64), -1, n_xy[1] - 1)
    ni, nj = np.maximum(i1 - i0 + 1, 0), np.maximum(j1 - j0 + 1, 0)
    cnt = ni * nj
    start = 0
    while start < len(cnt):
        csum = np.cumsum(cnt[start:])
        stop = min(len(cnt), start + int(np.searchsorted(csum, 4_000_000, side="right")) + 1)
        cc = cnt[start:stop]
        tri = np.repeat(np.arange(start, stop), cc)
        if len(tri):
            offs = np.arange(len(tri)) - np.repeat(np.cumsum(cc) - cc, cc)
            ii = i0[tri] + offs // np.maximum(nj[tri], 1)
            jj = j0[tri] + offs % np.maximum(nj[tri], 1)
            px, py = cx[ii] + eps[0], cy[jj] + eps[1]
            A, B, C, ar = a[tri], b[tri], c[tri], area2[tri]
            w0 = ((B[:, 0] - px) * (C[:, 1] - py) - (B[:, 1] - py) * (C[:, 0] - px)) / ar
            w1 = ((C[:, 0] - px) * (A[:, 1] - py) - (C[:, 1] - py) * (A[:, 0] - px)) / ar
            w2 = 1 - w0 - w1
            ins = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            z = w0 * A[:, 2] + w1 * B[:, 2] + w2 * C[:, 2]
            yield ii[ins], jj[ins], z[ins], sign[tri][ins]
        start = stop


def voxelize(tris, grid):
    """voxel centers inside a closed mesh (scan lines along z, winding count; from camotics_sim.py)"""
    nz1 = grid.n[2] + 1
    acc = np.zeros(int(grid.n[0]) * int(grid.n[1]) * nz1, np.int16)
    for ii, jj, z, sg in _scan(tris, grid.c[0], grid.c[1], grid.lo[:2], grid.h, grid.n[:2]):
        k = np.clip(np.ceil((z - grid.lo[2]) / grid.h - 0.5).astype(np.int64), 0, grid.n[2])
        np.add.at(acc, (ii * grid.n[1] + jj) * nz1 + k, sg)
    acc = acc.reshape(grid.n[0], grid.n[1], nz1)
    return np.cumsum(acc, axis=2, dtype=np.int16)[:, :, :grid.n[2]] > 0


def _seg3(p, A, B):
    ab = B - A
    t = np.clip(((p - A) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-30), 0.0, 1.0)
    return np.linalg.norm(p - (A + t[:, None] * ab), axis=1)


def point_mesh_dist(p, tris):
    """exact distance from point p to a triangle mesh (brute force over the triangles given)"""
    if len(tris) == 0:
        return np.inf
    A, B, C = tris[:, 0], tris[:, 1], tris[:, 2]
    ab, ac = B - A, C - A
    n = np.cross(ab, ac)
    nn = np.maximum((n * n).sum(1), 1e-30)
    ap = p - A
    s = (ap * n).sum(1)
    proj = p - (s / nn)[:, None] * n
    v2 = proj - A
    d00, d01, d11 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1)
    d20, d21 = (v2 * ab).sum(1), (v2 * ac).sum(1)
    den = np.where(np.abs(d00 * d11 - d01 * d01) < 1e-30, 1e-30, d00 * d11 - d01 * d01)
    v = (d11 * d20 - d01 * d21) / den
    w = (d00 * d21 - d01 * d20) / den
    inside = (v >= 0) & (w >= 0) & (v + w <= 1)
    dplane = np.abs(s) / np.sqrt(nn)
    dedge = np.minimum(np.minimum(_seg3(p, A, B), _seg3(p, B, C)), _seg3(p, C, A))
    return float(np.where(inside, dplane, dedge).min())


def exact_extreme(mask, edt_mm, grid, tris, n=64):
    """among the n voxels of `mask` with the largest distance-transform estimate, the largest exact distance from
    a voxel center to the mesh, and where (part frame)"""
    idx = np.flatnonzero(mask)
    vals = edt_mm.ravel()[idx]
    top = idx[np.argsort(vals)[-n:]]
    tmin, tmax = tris.min(1), tris.max(1)
    best, at = -1.0, None
    for k in top:
        ijk = np.unravel_index(int(k), mask.shape)
        p = np.array([grid.c[a][ijk[a]] for a in range(3)])
        r = float(edt_mm.ravel()[k]) + 2 * grid.h
        near = np.all((tmin <= p + r) & (tmax >= p - r), axis=1)
        d = point_mesh_dist(p, tris[near])
        if d > best:
            best, at = d, p
    return best, [round(float(v), 3) for v in at]


# ----------------------------------------------------------------------------------------------- frames
def rot_x(deg):
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


class Orient:
    """part -> WCS at one A angle: q = M p + t"""

    def __init__(self, P, a_deg, rotary):
        Rx = rot_x(a_deg) if rotary else np.eye(3)
        self.M = Rx @ P[:3, :3]
        self.t = Rx @ P[:3, 3]
        self.a = a_deg
        r = np.round(self.M)
        self.aligned = bool(np.allclose(self.M, r, atol=1e-9) and np.all(np.abs(r).sum(0) == 1))
        if self.aligned:
            self.perm = [int(np.argmax(np.abs(r[i]))) for i in range(3)]
            self.sign = [int(r[i, self.perm[i]]) for i in range(3)]

    def to_wcs(self, p):
        return np.asarray(p, float) @ self.M.T + self.t

    def to_part(self, q):
        return (np.asarray(q, float) - self.t) @ self.M

    def matrix(self):
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = self.M, self.t
        return m

    def index_box(self, lo, hi, grid):
        """voxel index ranges (slices) of the part-frame box around a WCS box; None if it misses the grid"""
        cs = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        p = self.to_part(cs)
        plo, phi = p.min(0), p.max(0)
        i0 = np.maximum(np.ceil((plo - grid.lo) / grid.h - 0.5 - 1e-9).astype(int), 0)
        i1 = np.minimum(np.floor((phi - grid.lo) / grid.h - 0.5 + 1e-9).astype(int) + 1, grid.n)
        if np.any(i1 <= i0):
            return None
        return tuple(slice(int(i0[k]), int(i1[k])) for k in range(3))

    def view(self, arr, grid):
        """for an axis-aligned orientation: the array seen along WCS axes, and the WCS centers along each axis"""
        v = np.transpose(arr, self.perm)
        v = v[tuple(slice(None, None, -1) if s < 0 else slice(None) for s in self.sign)]
        co = []
        for i in range(3):
            c = grid.c[self.perm[i]]
            co.append(c + self.t[i] if self.sign[i] > 0 else -c[::-1] + self.t[i])
        return v, co


# ----------------------------------------------------------------------------------------------- tools
class Tool:
    """a tool from the job: the cutting part (radius R, profile, flute length L) and the bodies above it, each a
    vertical cylinder (label, z0, z1, r) measured up from the tip"""

    def __init__(self, num, spec, nose):
        self.num = int(num)
        self.spec = spec
        self.name = spec.get("name", "T%d" % self.num)
        self.type = spec["type"]
        if self.type not in TOOL_TYPES:
            raise ValueError("tool %s: type %r is not one of %s" % (num, self.type, ", ".join(TOOL_TYPES)))
        self.R = float(spec["d"]) / 2
        self.L = float(spec["flute_len"])
        self.gauge = float(spec["gauge_len"])
        self.rc = float(spec.get("rc", 0.0))
        default_angle = 118.0 if self.type == "drill" else 90.0
        self.angle = float(spec.get("point_angle", default_angle))
        self.k = 1.0 / math.tan(math.radians(self.angle / 2)) if self.type in ("drill", "spot", "chamfer") else 0.0
        if self.type == "bull" and not (0 < self.rc <= self.R):
            raise ValueError("tool %s: bull nose needs 0 < rc <= d/2" % num)
        self.L = max(self.L, float(self.prof(np.array([self.R]))[0]))
        bodies = []
        z = self.L
        neck = spec.get("neck")
        if neck:
            bodies.append(("neck", z, float(neck["to_z"]), float(neck["d"]) / 2))
            z = float(neck["to_z"])
        holder = [list(map(float, c)) for c in (spec.get("holder") or [])]
        hz0 = min(c[0] for c in holder) if holder else self.gauge
        if hz0 > z + 1e-9:
            bodies.append(("shank", z, hz0, float(spec.get("shank_d", spec["d"])) / 2))
        for c in holder:
            bodies.append(("holder", c[0], c[1], c[2]))
        for c in nose:
            bodies.append(("spindle nose", self.gauge + float(c[0]), self.gauge + float(c[1]), float(c[2])))
        self.bodies = bodies

    def prof(self, rho):
        """height of the cutting surface above the tip at radius rho (0 <= rho <= R)"""
        rho = np.minimum(np.asarray(rho, float), self.R)
        if self.type == "ball":
            return self.R - np.sqrt(np.maximum(self.R ** 2 - rho ** 2, 0.0))
        if self.type == "bull":
            e = np.maximum(rho - (self.R - self.rc), 0.0)
            return self.rc - np.sqrt(np.maximum(self.rc ** 2 - e ** 2, 0.0))
        if self.k:
            return self.k * rho
        return np.zeros_like(rho)

    def label(self):
        return "T%d %s" % (self.num, self.name)


# ----------------------------------------------------------------------------------------------- height maps
class HMap:
    """the top of the material in each WCS column (solid below it); -inf where there is none"""

    def __init__(self, name, lo, hm, T):
        self.name = name
        self.lo = np.asarray(lo, float)
        self.hm = float(hm)
        self.T = T.astype(np.float64)
        self.cx = self.lo[0] + (np.arange(T.shape[0]) + 0.5) * hm
        self.cy = self.lo[1] + (np.arange(T.shape[1]) + 0.5) * hm
        self.bounds()

    def bounds(self):
        ok = np.isfinite(self.T)
        self.empty = not ok.any()
        if self.empty:
            self.tmax, self.bbox = -np.inf, None
            return
        self.tmax = float(self.T[ok].max())
        ix, iy = np.nonzero(ok.any(1))[0], np.nonzero(ok.any(0))[0]
        h = self.hm / 2
        self.bbox = (self.cx[ix[0]] - h, self.cx[ix[-1]] + h, self.cy[iy[0]] - h, self.cy[iy[-1]] + h)

    def window(self, x0, x1, y0, y1):
        i0 = max(int(math.ceil((x0 - self.lo[0]) / self.hm - 0.5)), 0)
        i1 = min(int(math.floor((x1 - self.lo[0]) / self.hm - 0.5)) + 1, len(self.cx))
        j0 = max(int(math.ceil((y0 - self.lo[1]) / self.hm - 0.5)), 0)
        j1 = min(int(math.floor((y1 - self.lo[1]) / self.hm - 0.5)) + 1, len(self.cy))
        if i1 <= i0 or j1 <= j0:
            return None
        return slice(i0, i1), slice(j0, j1)

    def xy_gap(self, x0, x1, y0, y1):
        if self.bbox is None:
            return np.inf
        bx0, bx1, by0, by1 = self.bbox
        gx = max(bx0 - x1, x0 - bx1, 0.0)
        gy = max(by0 - y1, y0 - by1, 0.0)
        return math.hypot(gx, gy)


def mesh_map(name, tris, hm):
    """height map of a mesh (fixture) given in WCS, dilated by one column (thin walls, column-center sampling)"""
    lo = tris.reshape(-1, 3).min(0)[:2] - 2 * hm
    hi = tris.reshape(-1, 3).max(0)[:2] + 2 * hm
    n = np.ceil((hi - lo) / hm).astype(int)
    cx = lo[0] + (np.arange(n[0]) + 0.5) * hm
    cy = lo[1] + (np.arange(n[1]) + 0.5) * hm
    top = np.full(int(n[0]) * int(n[1]), -np.inf)
    for ii, jj, z, _ in _scan(tris, cx, cy, lo, hm, n):
        np.maximum.at(top, ii * n[1] + jj, z)
    top = top.reshape(n[0], n[1])
    top = ndimage.maximum_filter(top, size=3, mode="constant", cval=-np.inf)
    return HMap(name, lo, hm, top)


def stock_map(occ, grid, orient):
    """height map of the stock at one orientation (top face of the highest voxel in each column)"""
    h = grid.h
    if orient.aligned:
        v, co = orient.view(occ, grid)
        anyz = v.any(axis=2)
        ktop = v.shape[2] - 1 - np.argmax(v[:, :, ::-1], axis=2)
        T = np.where(anyz, co[2][ktop] + h / 2, -np.inf)
        return HMap("stock", (co[0][0] - h / 2, co[1][0] - h / 2), h, T)
    # any other angle: the surface voxels, turned into WCS, binned into columns (conservative: a voxel's corner)
    surf = occ & ~ndimage.binary_erosion(occ)
    ii, jj, kk = np.nonzero(surf)
    p = np.stack([grid.c[0][ii], grid.c[1][jj], grid.c[2][kk]], -1)
    q = orient.to_wcs(p)
    lo = q[:, :2].min(0) - 2 * h
    n = np.ceil((q[:, :2].max(0) + 2 * h - lo) / h).astype(int)
    ci = np.clip(((q[:, 0] - lo[0]) / h).astype(int), 0, n[0] - 1)
    cj = np.clip(((q[:, 1] - lo[1]) / h).astype(int), 0, n[1] - 1)
    top = np.full(int(n[0]) * int(n[1]), -np.inf)
    np.maximum.at(top, ci * n[1] + cj, q[:, 2] + h * math.sqrt(3) / 2)
    top = ndimage.maximum_filter(top.reshape(n[0], n[1]), size=3, mode="constant", cval=-np.inf)
    return HMap("stock", lo, h, top)


def closest_tip(a, b, xy):
    """the tip position on piece a-b nearest (in XY) to a column; the lower end for a vertical piece"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b[:2] - a[:2]
    L2 = float(d @ d)
    if L2 < 1e-12 or xy is None:
        return a if a[2] <= b[2] else b
    t = min(max(float((np.asarray(xy) - a[:2]) @ d) / L2, 0.0), 1.0)
    return a + t * (b - a)


def seg_dist(X, Y, a, b):
    """XY distance from points to the segment a-b"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    px, py = X - a[0], Y - a[1]
    if L2 < 1e-12:
        return np.hypot(px, py)
    t = np.clip((px * dx + py * dy) / L2, 0.0, 1.0)
    return np.hypot(px - t * dx, py - t * dy)


# ----------------------------------------------------------------------------------------------- the job
def load_job(path):
    """job.json (all paths relative to the job file):
      piece, out, units ("mm"), blank_stl, target_stl (part frame), voxel_mm,
      machine: name, travel {X, Y, Z: [lo, hi]} (Z for the gauge line), table {size, top_z_machine,
               center_xy_machine}, spindle_nose [[z0, z1, r], ...] up from the gauge line, rapid_mm_min,
               optional rapid_a_deg_s (A index speed, default 100), optional canned_delta_z (Haas Setting 22, 1.27)
      setups: [{name, title, gcode, part_to_wcs (4x4), wcs_in_machine [x, y, z], rotary (null or {"axis": "X"}),
                optional machine (a whole machine block for this setup, e.g. the last setup on another mill),
                fixtures [{name, stl, frame: "wcs" | "rotary", color}], tools {"6": {name, type, d, rc, point_angle,
                flute_len, neck {to_z, d}, shank_d, gauge_len, holder [[z0, z1, r], ...]}}}]"""
    path = pathlib.Path(path).resolve()
    text = path.read_text()
    try:
        job = json.loads(text)
    except json.JSONDecodeError:      # allow // comments outside strings, as in the format's examples
        job = json.loads(re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*', lambda m: m.group(1) or "", text))
    job["_dir"] = path.parent
    if job.get("units", "mm") != "mm":
        raise ValueError("only units = mm are supported")
    for su in job["setups"]:
        rot = su.get("rotary")
        if rot and str(rot.get("axis", "X")).upper() != "X":
            raise ValueError("setup %s: only a rotary about X (the A axis) is supported" % su["name"])
    return job


def rel(job, p):
    p = pathlib.Path(p)
    return p if p.is_absolute() else job["_dir"] / p


# ----------------------------------------------------------------------------------------------- the simulation
class Sim:
    def __init__(self, job, args):
        self.job = job
        self.args = args
        self.out = rel(job, job["out"])
        (self.out / "stills").mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        blank = read_stl(rel(job, job["blank_stl"]))
        h = float(args.voxel or job.get("voxel_mm", 0.5))
        self.grid, self.grid_note = make_grid(blank, h)
        g = self.grid
        self.occ = voxelize(blank, g)
        self.blank_occ = np.packbits(self.occ)     # kept small; unpacked once at the end
        self.blank_vox = int(self.occ.sum())
        self.target = None
        if job.get("target_stl"):
            self.target_tris = read_stl(rel(job, job["target_stl"]))
            self.target = voxelize(self.target_tris, g)
            # depth of each target voxel's center below the target surface (mm, +-h/2)
            self.tdepth = ((ndimage.distance_transform_edt(self.target) - 0.5) * g.h).astype(np.float32)
        self.vox_mm3 = g.h ** 3
        self.chord_tol = max(0.005, min(0.05, g.h / 8))
        self.dz_max = g.h / 4
        job["_machine0"] = job["machine"]
        m = job["machine"]
        self.rapid = float(m.get("rapid_mm_min", 25400.0))
        self.a_rate = float(m.get("rapid_a_deg_s", DEFAULT_A_DEG_S))
        self.delta_z = float(m.get("canned_delta_z", 1.27))
        self.nose = m.get("spindle_nose") or []
        self.setup_s = round(time.time() - t0, 1)
        self.results = []
        self.renderer = None
        self.seg_global = 0

    def use_machine(self, su):
        """a setup may carry its own machine block (setups.machine); otherwise the job's"""
        m = su.get("machine") or self.job["_machine0"]
        self.job["machine"] = m
        self.rapid = float(m.get("rapid_mm_min", 25400.0))
        self.a_rate = float(m.get("rapid_a_deg_s", DEFAULT_A_DEG_S))
        self.delta_z = float(m.get("canned_delta_z", 1.27))
        self.nose = m.get("spindle_nose") or []

    # ------------------------------------------------------------------ program to timed pieces
    def plan_setup(self, su):
        """parse a setup's program into moves with times (s), and the straight pieces of each move"""
        self.use_machine(su)
        job = self.job
        tools = {int(k): Tool(k, v, self.nose) for k, v in su["tools"].items()}
        text = rel(job, su["gcode"]).read_text()
        W = np.asarray(su["wcs_in_machine"], float)
        moves, warns = gcode.parse(text, {k: t.gauge for k, t in tools.items()}, W[2], self.delta_z)
        t = 0.0
        for mv in moves:
            k = mv["kind"]
            if k == "toolchange":
                dt = TOOL_CHANGE_S
            elif k == "dwell":
                dt = mv["seconds"]
            elif k == "a":
                dt = abs(mv["a1"] - mv["a0"]) / self.a_rate
            else:
                pts = np.array(gcode.arc_points(mv, self.chord_tol))
                length = float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())
                mv["length"] = length
                rate = self.rapid if k == "rapid" else mv["feed"]
                dt = length / rate * 60.0 if rate else 0.0
                if abs(mv["a1"] - mv["a0"]) > 1e-9:
                    dt += abs(mv["a1"] - mv["a0"]) / self.a_rate
                mv["pts"] = pts
            mv["t0"], mv["t1"] = t, t + dt
            t += dt
        return tools, moves, warns, t

    def pieces(self, mv):
        """straight pieces (a, b, t0, t1) of a move: chords of arcs, ramps cut to dz_max, at most MAX_PIECE_MM"""
        pts = mv["pts"]
        out = []
        seglen = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        total = max(float(seglen.sum()), 1e-12)
        tcur = mv["t0"]
        dur = mv["t1"] - mv["t0"]
        for (a, b), L in zip(zip(pts[:-1], pts[1:]), seglen):
            dxy = math.hypot(b[0] - a[0], b[1] - a[1])
            dz = abs(b[2] - a[2])
            n = 1
            if dxy > 1e-6 and dz > self.dz_max:
                n = int(math.ceil(dz / self.dz_max))
            n = max(n, int(math.ceil(L / MAX_PIECE_MM)))
            dt = dur * (L / total)
            for s in range(n):
                pa = a + (b - a) * (s / n)
                pb = a + (b - a) * ((s + 1) / n)
                out.append((pa, pb, tcur + dt * s / n, tcur + dt * (s + 1) / n))
            tcur += dt
        return out

    # ------------------------------------------------------------------ one setup
    def run_setup(self, si, su, plan):
        g = self.grid
        self.use_machine(su)
        tools, moves, warns, total_s = plan
        P = np.asarray(su["part_to_wcs"], float)
        rotary = bool(su.get("rotary"))
        W = np.asarray(su["wcs_in_machine"], float)
        mach = self.job["machine"]
        tbl = mach.get("table") or {}
        z_table = float(tbl["top_z_machine"]) - W[2] if "top_z_machine" in tbl else None
        # fixtures: triangles in WCS at A = 0 (frame "rotary": they turn with A)
        fixtures = []
        for fx in su.get("fixtures", []):
            tris = read_stl(rel(self.job, fx["stl"]))
            fixtures.append(dict(name=fx["name"], frame=fx.get("frame", "wcs"), tris=tris, color=fx.get("color")))
        names = [f["name"] for f in fixtures]
        if len(set(names)) != len(names):
            raise ValueError("setup %s: fixture names must be unique" % su["name"])
        R = dict(name=su["name"], title=su.get("title", su["name"]), gcode=str(su["gcode"]), warnings=list(warns),
                 lines=len(rel(self.job, su["gcode"]).read_text().splitlines()), moves=len(moves),
                 rotary=rotary)
        st = dict(a=0.0, orient=None, smap=None, fmaps={}, tool=None)
        clear = {}       # (body, obstacle) -> dict(mm, line, ...)
        coll = {}        # (line, body, hit) -> event
        rapid_hits = {}  # line -> event
        gouge_lines = {}
        a_checks = []
        spindle_off_cuts = {}
        brake_notes = {}
        travel = dict(X=[np.inf, -np.inf], Y=[np.inf, -np.inf], Z_gauge=[np.inf, -np.inf], A=[0.0, 0.0])
        table_min = {}
        stats = dict(removed=0, pieces=0, feed_mm=0.0, rapid_mm=0.0, feed_s=0.0, rapid_s=0.0, tc=0, tc_s=0.0,
                     dwell_s=0.0, a_s=0.0)
        best_holder = dict(mm=np.inf)
        snap = {}

        def set_orient(a_deg):
            st["a"] = a_deg
            st["orient"] = Orient(P, a_deg, rotary)
            st["smap"] = stock_map(self.occ, g, st["orient"])
            Rx = rot_x(a_deg) if rotary else np.eye(3)
            for f in fixtures:
                if f["frame"] == "rotary" or f["name"] not in st["fmaps"]:
                    tr = f["tris"] @ Rx.T if f["frame"] == "rotary" else f["tris"]
                    st["fmaps"][f["name"]] = mesh_map(f["name"], tr, g.h)

        set_orient(0.0)
        if self.renderer:
            self.renderer.begin_setup(si, su, self, fixtures, st["orient"], z_table, tbl, W, total_s)

        def note_clear(body, obstacle, dist, mv, tip, where):
            key = (body, obstacle)
            cur = clear.get(key)
            if cur is None or dist < cur["mm"] - 1e-9:
                clear[key] = dict(mm=float(dist), line=mv["line"], n=mv["n"], src=mv["src"], op=mv["op"],
                                  tool=mv["tool"], tip_wcs=[round(float(v), 3) for v in tip],
                                  at_wcs_xy=[round(float(v), 3) for v in where] if where is not None else None,
                                  a=st["a"])
                return True
            return False

        def note_coll(body, hit, depth, mv, tip, where, gidx):
            key = (mv["line"], body, hit)
            ev = coll.get(key)
            if ev is None:
                coll[key] = ev = dict(line=mv["line"], n=mv["n"], src=mv["src"], op=mv["op"], tool=mv["tool"],
                                      body=body, hit=hit, depth_mm=0.0, rapid=mv["kind"] == "rapid",
                                      tip_wcs=[round(float(v), 3) for v in tip],
                                      at_wcs_xy=[round(float(v), 3) for v in where], a=st["a"])
            if depth > ev["depth_mm"]:
                ev["depth_mm"] = round(float(depth), 3)
                ev["tip_wcs"] = [round(float(v), 3) for v in tip]
                ev["at_wcs_xy"] = [round(float(v), 3) for v in where]
            if self.renderer:
                self.renderer.flag(gidx, body)

        def body_vs_map(mp, a, b, r, zlo, zhi, prof=None, footprint=False, search=SEARCH_CAP):
            """min distance and overlap between a body swept from a to b (radius r, bottom zlo + prof(d), top zhi)
            and a height map; columns farther than r + search in XY can't be nearer than `search` (the best so far),
            so the window stops there. Returns (dist, where_xy, depth, depth_xy), or None if no column is in it."""
            x0, x1 = min(a[0], b[0]) - r - search, max(a[0], b[0]) + r + search
            y0, y1 = min(a[1], b[1]) - r - search, max(a[1], b[1]) + r + search
            w = mp.window(x0, x1, y0, y1)
            if w is None:
                return None
            Tw = mp.T[w]
            X, Y = mp.cx[w[0]][:, None], mp.cy[w[1]][None, :]
            d = seg_dist(X, Y, a, b)
            bot = zlo + prof(d) if prof is not None else zlo
            with np.errstate(invalid="ignore"):
                dist = np.hypot(np.maximum(d - r, 0.0), np.maximum(bot - Tw, 0.0))
            dist = np.where(np.isfinite(Tw) & ((d <= r) if footprint else True), dist, np.inf)
            k = np.unravel_index(int(np.argmin(dist)), dist.shape)
            dmin = float(dist[k])
            where = (float(X[k[0], 0]), float(Y[0, k[1]]))
            depth, dxy = 0.0, None
            col = np.isfinite(Tw) & (d <= r) & (Tw > bot + TOL)
            if col.any():
                pen = np.where(col, np.minimum(Tw - bot, r - d), -np.inf)
                kk = np.unravel_index(int(np.argmax(pen)), pen.shape)
                depth = float(pen[kk])
                dxy = (float(X[kk[0], 0]), float(Y[0, kk[1]]))
            return dmin, where, depth, dxy

        def lower_bound(mp, a, b, r, zbottom):
            if mp.empty:
                return np.inf
            gx = mp.xy_gap(min(a[0], b[0]) - r, max(a[0], b[0]) + r, min(a[1], b[1]) - r, max(a[1], b[1]) + r)
            return math.hypot(gx, max(zbottom - mp.tmax, 0.0))

        def check(body, r, zlo, zhi, obstacle, mp, a, b, mv, gidx, prof=None, track=True, footprint=False):
            """clearance and collision of one body against one height map over one piece"""
            key = (body, obstacle)
            best = clear[key]["mm"] if key in clear else np.inf
            lb = lower_bound(mp, a, b, r, zlo)
            if lb > 0 and lb >= best:
                return
            res = body_vs_map(mp, a, b, r, zlo, zhi, prof, footprint, min(best, SEARCH_CAP) + mp.hm)
            if res is None:
                return
            dmin, where, depth, dxy = res
            tip = closest_tip(a, b, where)
            if track and dmin < np.inf:
                improved = note_clear(body, obstacle, dmin, mv, tip, where)
                if improved and body == "holder" and dmin < best_holder["mm"] and self.renderer:
                    best_holder.update(mm=dmin, line=mv["line"], obstacle=obstacle)
                    snap.update(occ=np.packbits(self.occ), shape=self.occ.shape, tip=tip.copy(), a=st["a"],
                                tool=st["tool"], line=mv["line"], op=mv["op"], mm=dmin, obstacle=obstacle)
            if depth > 0:
                note_coll(body, obstacle, depth, mv, closest_tip(a, b, dxy), dxy, gidx)

        for mv in moves:
            kind = mv["kind"]
            if kind == "toolchange":
                stats["tc"] += 1
                stats["tc_s"] += TOOL_CHANGE_S
                st["tool"] = tools[mv["tool"]]
                if self.renderer:
                    self.renderer.set_tool(st["tool"], mv)
                continue
            if kind == "dwell":
                stats["dwell_s"] += mv["seconds"]
                continue
            tool = tools.get(mv["tool"]) if mv["tool"] is not None else None
            if tool is None:
                R["warnings"].append("line %d: a move with no tool defined: not simulated" % mv["line"])
                continue
            st["tool"] = tool
            if kind == "a" or abs(mv["a1"] - mv["a0"]) > 1e-9:
                if not rotary:
                    R["warnings"].append("line %d: an A move in a setup with no rotary: ignored" % mv["line"])
                else:
                    a_checks.append(self.a_move_check(mv, tool, P, fixtures, st))
                    if mv.get("brake") is True:
                        brake_notes.setdefault("a_with_brake_on", []).append(mv["line"])
                    stats["a_s"] += abs(mv["a1"] - mv["a0"]) / self.a_rate
                    if self.renderer:
                        self.renderer.a_move(mv, st["orient"], P, rotary)
                    set_orient(mv["a1"])
                    travel["A"] = [min(travel["A"][0], mv["a1"]), max(travel["A"][1], mv["a1"])]
                    if self.renderer:
                        self.renderer.set_orient(st["orient"], P, rotary)
                if kind == "a":
                    continue
            rapid = kind == "rapid"
            length = mv.get("length", 0.0)
            if rapid:
                stats["rapid_mm"] += length
                stats["rapid_s"] += length / self.rapid * 60
            else:
                stats["feed_mm"] += length
                stats["feed_s"] += length / mv["feed"] * 60 if mv["feed"] else 0.0
                if rotary and mv.get("brake") is False:
                    brake_notes.setdefault("cut_with_brake_released", []).append(mv["line"])
            for a, b, t0, t1 in self.pieces(mv):
                gidx = self.seg_global
                self.seg_global += 1
                stats["pieces"] += 1
                smap = st["smap"]
                # travel (tip machine X, Y; gauge line machine Z)
                for p in (a, b):
                    m = p + W
                    travel["X"] = [min(travel["X"][0], m[0]), max(travel["X"][1], m[0])]
                    travel["Y"] = [min(travel["Y"][0], m[1]), max(travel["Y"][1], m[1])]
                    zg = m[2] + tool.gauge
                    travel["Z_gauge"] = [min(travel["Z_gauge"][0], zg), max(travel["Z_gauge"][1], zg)]
                zmin, zmax = min(a[2], b[2]), max(a[2], b[2])
                # G00: the cutting part against the stock as it is before this piece
                if rapid:
                    retract = math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-6 and b[2] > a[2]
                    check("cutter (G00)", tool.R, zmin, zmax + tool.L, "stock", smap, a, b, mv, gidx,
                          prof=tool.prof, track=not retract, footprint=True)
                    ev = coll.pop((mv["line"], "cutter (G00)", "stock"), None)
                    if ev is not None:
                        old = rapid_hits.get(mv["line"])
                        if old is None or ev["depth_mm"] > old["depth_mm"]:
                            rapid_hits[mv["line"]] = ev
                n_rm, n_tg, dmax = self.cut(a, b, tool, st["orient"], smap)
                if n_rm:
                    stats["removed"] += n_rm
                    if self.renderer:
                        self.renderer.dirty = True
                    if not mv["spindle"]:
                        spindle_off_cuts.setdefault(mv["line"], 0)
                        spindle_off_cuts[mv["line"]] += n_rm
                    if rapid and mv["line"] in rapid_hits:
                        rapid_hits[mv["line"]]["voxels"] = rapid_hits[mv["line"]].get("voxels", 0) + n_rm
                    elif rapid:
                        rapid_hits[mv["line"]] = dict(line=mv["line"], n=mv["n"], src=mv["src"], op=mv["op"],
                                                      tool=mv["tool"], body="cutter (G00)", hit="stock",
                                                      depth_mm=0.0, rapid=True, voxels=n_rm,
                                                      tip_wcs=[round(float(v), 3) for v in (a + b) / 2], a=st["a"])
                if n_tg:
                    e = gouge_lines.setdefault(mv["line"], dict(line=mv["line"], n=mv["n"], src=mv["src"],
                                                                op=mv["op"], tool=mv["tool"], voxels=0,
                                                                max_depth_mm=0.0))
                    e["voxels"] += n_tg
                    e["max_depth_mm"] = round(max(e["max_depth_mm"], dmax), 3)
                # the bodies above the cutting part, against the stock (after this piece's cut) and the fixtures
                for body, z0, z1, r in tool.bodies:
                    check(body, r, zmin + z0, zmax + z1, "stock", smap, a, b, mv, gidx)
                    for f in fixtures:
                        check(body, r, zmin + z0, zmax + z1, f["name"], st["fmaps"][f["name"]], a, b, mv, gidx)
                    if z_table is not None:
                        c = zmin + z0 - z_table
                        tm = table_min.get(body)
                        if tm is None or c < tm["mm"]:
                            table_min[body] = dict(mm=round(float(c), 3), line=mv["line"], n=mv["n"])
                # the cutting part against the fixtures and the table
                for f in fixtures:
                    check("cutter", tool.R, zmin, zmax + tool.L, f["name"], st["fmaps"][f["name"]], a, b, mv,
                          gidx, prof=tool.prof)
                if z_table is not None:
                    c = zmin - z_table
                    tm = table_min.get("cutter")
                    if tm is None or c < tm["mm"]:
                        table_min["cutter"] = dict(mm=round(float(c), 3), line=mv["line"], n=mv["n"])
                    if c < -TOL:
                        note_coll("cutter", "table", -c, mv, (a + b) / 2, (a + b)[:2] / 2, gidx)
                if self.renderer:
                    self.renderer.piece(a, b, t0, t1, mv, tool)
        # ---- results of this setup
        if self.renderer:
            self.renderer.end_setup(si, su, self, snap)
        R["time_s"] = dict(feed=round(stats["feed_s"], 1), rapid=round(stats["rapid_s"], 1),
                           tool_changes=round(stats["tc_s"], 1), dwell=round(stats["dwell_s"], 1),
                           a_index=round(stats["a_s"], 1),
                           total=round(stats["feed_s"] + stats["rapid_s"] + stats["tc_s"] + stats["dwell_s"]
                                       + stats["a_s"], 1))
        R["tool_changes"] = stats["tc"]
        R["feed_mm"] = round(stats["feed_mm"], 1)
        R["rapid_mm"] = round(stats["rapid_mm"], 1)
        R["pieces"] = stats["pieces"]
        R["removed_mm3"] = round(stats["removed"] * self.vox_mm3, 1)
        R["tools_used"] = sorted({mv["tool"] for mv in moves if mv["tool"] is not None})
        R["tools"] = {str(k): t.label() for k, t in tools.items() if k in R["tools_used"]}
        R["collisions"] = sorted(coll.values(), key=lambda e: (e["line"], e["body"]))
        R["rapids_into_stock"] = sorted(rapid_hits.values(), key=lambda e: e["line"])
        R["a_moves"] = a_checks
        R["gouging_lines"] = sorted(gouge_lines.values(), key=lambda e: -e["max_depth_mm"])[:25]
        R["n_gouging_lines"] = len(gouge_lines)
        R["cuts_with_spindle_off"] = [dict(line=k, voxels=v) for k, v in sorted(spindle_off_cuts.items())]
        R["brake"] = {k: sorted(set(v))[:20] for k, v in brake_notes.items()}
        cl = {}
        for (body, obstacle), v in sorted(clear.items()):
            v = dict(v)
            v["mm"] = round(v["mm"], 3) if v["mm"] < SEARCH_CAP else "> %d" % SEARCH_CAP
            cl.setdefault(body, {})[obstacle] = v
        R["clearance"] = cl
        R["table"] = dict(top_z_wcs=None if z_table is None else round(z_table, 3), min_clearance=table_min,
                          within_5_mm=sorted(b for b, v in table_min.items() if b in ("holder", "spindle nose")
                                             and v["mm"] < TABLE_WARN_MM))
        trav = {}
        lim = mach.get("travel") or {}
        for ax, key in (("X", "X"), ("Y", "Y"), ("Z_gauge", "Z")):
            lo, hi = travel[ax]
            ok = None
            if key in lim:
                ok = bool(lo >= lim[key][0] - 1e-6 and hi <= lim[key][1] + 1e-6)
            trav[ax] = dict(min=round(float(lo), 3), max=round(float(hi), 3), limits=lim.get(key), inside=ok)
        trav["A"] = dict(min=travel["A"][0], max=travel["A"][1])
        R["travel_machine"] = trav
        R["best_holder"] = {k: v for k, v in best_holder.items()}
        return R

    # ------------------------------------------------------------------ removal
    def cut(self, a, b, tool, orient, smap):
        """remove the stock voxels inside the cutting part swept from a to b (WCS tips); update the stock height
        map; returns (voxels removed, of them target voxels, deepest target voxel removed in mm)"""
        g = self.grid
        R, L = tool.R, tool.L
        zmin, zmax = min(a[2], b[2]), max(a[2], b[2])
        lo = (min(a[0], b[0]) - R, min(a[1], b[1]) - R, zmin)
        hi = (max(a[0], b[0]) + R, max(a[1], b[1]) + R, zmax + L)
        n_rm = n_tg = 0
        dmax = 0.0
        sl = orient.index_box(lo, hi, g)
        if sl is not None:
            sub = self.occ[sl]
            if sub.any():
                ii, jj, kk = np.nonzero(sub)
                px = g.c[0][sl[0].start + ii]
                py = g.c[1][sl[1].start + jj]
                pz = g.c[2][sl[2].start + kk]
                M, t = orient.M, orient.t
                qx = M[0, 0] * px + M[0, 1] * py + M[0, 2] * pz + t[0]
                qy = M[1, 0] * px + M[1, 1] * py + M[1, 2] * pz + t[1]
                qz = M[2, 0] * px + M[2, 1] * py + M[2, 2] * pz + t[2]
                d = seg_dist(qx, qy, a, b)
                ins = (d <= R) & (qz <= zmax + L)
                if ins.any():
                    w = np.nonzero(ins)[0]
                    w = w[qz[w] >= zmin + tool.prof(d[w])]
                    if len(w):
                        I = (sl[0].start + ii[w], sl[1].start + jj[w], sl[2].start + kk[w])
                        self.occ[I] = False
                        n_rm = len(w)
                        if self.target is not None:
                            tg = self.target[I]
                            if tg.any():
                                n_tg = int(tg.sum())
                                dmax = float(self.tdepth[I][tg].max())
        # the stock height map: columns the cut reaches the top of drop to the cut's lower envelope
        win = smap.window(lo[0], hi[0], lo[1], hi[1])
        if win is not None:
            X, Y = smap.cx[win[0]][:, None], smap.cy[win[1]][None, :]
            d = seg_dist(X, Y, a, b)
            zl = zmin + tool.prof(d)
            Tw = smap.T[win]
            upd = (d <= R) & (zmax + L >= Tw) & (zl < Tw)
            if upd.any():
                Tw[upd] = zl[upd]
        return n_rm, n_tg, dmax

    # ------------------------------------------------------------------ A moves
    def a_move_check(self, mv, tool, P, fixtures, st):
        """the stock and the rotary fixtures turn about X while the tool stands still"""
        g = self.grid
        p = np.asarray(mv["p1"], float)
        a0, a1 = mv["a0"], mv["a1"]
        o0 = Orient(P, 0.0, True)
        # material radius about the X axis, per X slice (WCS x at A = 0; turning about X keeps x and the radius)
        surf = self.occ & ~ndimage.binary_erosion(self.occ)
        ii, jj, kk = np.nonzero(surf)
        q = o0.to_wcs(np.stack([g.c[0][ii], g.c[1][jj], g.c[2][kk]], -1))
        rr = np.hypot(q[:, 1], q[:, 2]) + g.h * math.sqrt(3) / 2
        objs = [("stock", q[:, 0], rr)]
        for f in fixtures:
            if f["frame"] == "rotary":
                v = f["tris"].reshape(-1, 3)
                objs.append((f["name"], v[:, 0], np.hypot(v[:, 1], v[:, 2])))
        bodies = [("cutter", 0.0, tool.L, tool.R)] + [(b, z0, z1, r) for b, z0, z1, r in tool.bodies]
        out = dict(line=mv["line"], n=mv["n"], src=mv["src"], from_deg=a0, to_deg=a1,
                   tip_wcs=[round(float(v), 3) for v in p], radial_clearance_mm={}, collisions=[])
        need_detail = []
        for name, xs, rs in objs:
            best = np.inf
            for body, z0, z1, r in bodies:
                sel = (xs >= p[0] - r) & (xs <= p[0] + r)
                if not sel.any():
                    continue
                rmax = float(rs[sel].max())
                ymin = 0.0 if (p[1] - r) <= 0 <= (p[1] + r) else min(abs(p[1] - r), abs(p[1] + r))
                zlo, zhi = p[2] + z0, p[2] + z1
                zmn = 0.0 if zlo <= 0 <= zhi else min(abs(zlo), abs(zhi))
                c = math.hypot(ymin, zmn) - rmax
                best = min(best, c)
            out["radial_clearance_mm"][name] = round(best, 3) if np.isfinite(best) else None
            if best < 0:
                need_detail.append(name)
        if need_detail:
            # turn in steps of <= 0.5 mm of arc at the largest radius and test what is inside the tool's bodies
            rmax = max(float(rs.max()) for _, _, rs in objs)
            n = int(min(2000, max(2, math.ceil(abs(a1 - a0) * math.pi / 180 * rmax / 0.5))))
            for ang in np.linspace(a0, a1, n):
                o = Orient(P, ang, True)
                for body, z0, z1, r in bodies:
                    lo = (p[0] - r, p[1] - r, p[2] + z0)
                    hi = (p[0] + r, p[1] + r, p[2] + z1)
                    hit = None
                    if "stock" in need_detail:
                        sl = o.index_box(lo, hi, g)
                        if sl is not None and self.occ[sl].any():
                            i2, j2, k2 = np.nonzero(self.occ[sl])
                            qq = o.to_wcs(np.stack([g.c[0][sl[0].start + i2], g.c[1][sl[1].start + j2],
                                                    g.c[2][sl[2].start + k2]], -1))
                            ins = (np.hypot(qq[:, 0] - p[0], qq[:, 1] - p[1]) <= r) & (qq[:, 2] >= lo[2]) & \
                                  (qq[:, 2] <= hi[2])
                            if ins.any():
                                hit = "stock"
                    for f in fixtures:
                        if hit or f["frame"] != "rotary" or f["name"] not in need_detail:
                            continue
                        v = f["tris"].reshape(-1, 3)
                        cen = f["tris"].mean(1)
                        pts = np.concatenate([v, cen]) @ rot_x(ang).T
                        ins = (np.hypot(pts[:, 0] - p[0], pts[:, 1] - p[1]) <= r) & (pts[:, 2] >= lo[2]) & \
                              (pts[:, 2] <= hi[2])
                        if ins.any():
                            hit = f["name"]
                    if hit:
                        key = (body, hit)
                        if key not in {(c["body"], c["hit"]) for c in out["collisions"]}:
                            out["collisions"].append(dict(body=body, hit=hit, at_deg=round(float(ang), 2)))
        out["ok"] = not out["collisions"]
        return out

    # ------------------------------------------------------------------ the finished piece
    def final(self):
        g = self.grid
        v = self.vox_mm3
        occ = self.occ
        out = dict(blank_mm3=round(self.blank_vox * v, 1), stock_mm3=round(float(occ.sum()) * v, 1))
        lab, nlab = ndimage.label(occ)
        loose = []
        if nlab > 1:
            sizes = np.bincount(lab.ravel())
            sizes[0] = 0
            if self.target is not None:
                tsz = np.bincount(lab[self.target & occ].ravel(), minlength=len(sizes))
                tsz[0] = 0
                main = int(np.argmax(tsz)) if tsz.max() > 0 else int(np.argmax(sizes))
            else:
                main = int(np.argmax(sizes))
            for k, sl in enumerate(ndimage.find_objects(lab), 1):
                if k == main or sl is None:
                    continue
                bb = [[round(float(g.c[a][sl[a].start] - g.h / 2), 2), round(float(g.c[a][sl[a].stop - 1] + g.h / 2), 2)]
                      for a in range(3)]
                loose.append(dict(mm3=round(float(sizes[k]) * v, 1), bbox_part=bb))
            loose.sort(key=lambda e: -e["mm3"])
            occ = lab == main
        out["loose_pieces"] = loose[:20]
        out["n_loose_pieces"] = len(loose)
        out["loose_mm3"] = round(sum(e["mm3"] for e in loose), 1)
        if self.target is None:
            return out
        tg = self.target
        start_in = int(tg.sum())
        out["target_mm3"] = round(start_in * v, 1)
        gouge = tg & ~occ
        left = occ & ~tg
        out["removed_mm3"] = round((self.blank_vox - float(occ.sum())) * v, 1)

        gd = self.tdepth
        if gouge.any():
            dx, at = exact_extreme(gouge, gd, g, self.target_tris)
            out["gouge"] = dict(voxels=int(gouge.sum()), mm3=round(float(gouge.sum()) * v, 2),
                                max_depth_mm=round(dx, 3), deepest_at_part=at,
                                max_depth_edt_mm=round(float(gd[gouge].max()), 3),
                                voxels_deeper_than_1_voxel=int((gouge & (gd >= g.h)).sum()),
                                mm3_deeper_than_1_voxel=round(float((gouge & (gd >= g.h)).sum()) * v, 2))
        else:
            out["gouge"] = dict(voxels=0, mm3=0.0, max_depth_mm=0.0)
        if left.any():
            ld = ((ndimage.distance_transform_edt(~tg) - 0.5) * g.h).astype(np.float32)
            dx, at = exact_extreme(left, ld, g, self.target_tris)
            out["left"] = dict(voxels=int(left.sum()), mm3=round(float(left.sum()) * v, 2),
                               max_thickness_mm=round(dx, 3), thickest_at_part=at,
                               max_thickness_edt_mm=round(float(ld[left].max()), 3),
                               voxels_thicker_than_1_voxel=int((left & (ld >= g.h)).sum()),
                               mm3_thicker_than_1_voxel=round(float((left & (ld >= g.h)).sum()) * v, 2))
            del ld
        else:
            out["left"] = dict(voxels=0, mm3=0.0, max_thickness_mm=0.0)
        # expected removal: blank voxels that are not target voxels
        blank = np.unpackbits(self.blank_occ, count=tg.size).reshape(tg.shape).astype(bool)
        expect = self.blank_vox - int((tg & blank).sum())
        del blank
        out["expected_removal_mm3"] = round(expect * v, 1)
        out["removed_pct_of_expected"] = round(100.0 * (self.blank_vox - float(occ.sum())) / expect, 1) if expect else None
        return out


# ----------------------------------------------------------------------------------------------- reports
def fmt_mm(v):
    return v if isinstance(v, str) else "%.2f" % v


def write_md(res, path):
    L = []
    j = res
    L.append("# %s: G-code simulation" % j["piece"])
    L.append("")
    L.append("Simulated by `shop/sim/gsim.py` on %s: voxels %.3f mm (grid %s, %.1f M voxels), %s. "
             "This is a simulation of the programs, not a record of a cut." %
             (j["generated_utc"], j["voxel_mm"], "x".join(map(str, j["grid"])), j["grid_voxels_m"], j["machine"]))
    if j.get("grid_note"):
        L.append("")
        L.append("Note: " + j["grid_note"])
    L.append("")
    L.append("## Verdict")
    L.append("")
    for s in j["verdict"]:
        L.append("- " + s)
    L.append("")
    L.append("## Setups")
    L.append("")
    L.append("| Setup | Program | Moves | Feed / rapid (m) | Run time (min) | Removed (cm3) | Collisions | "
             "Rapids into stock | Sim (s) |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for s in j["setups"]:
        L.append("| %s | `%s` | %d | %.2f / %.2f | %.1f | %.2f | %d | %d | %.0f |" % (
            s["name"], pathlib.Path(s["gcode"]).name, s["moves"], s["feed_mm"] / 1000, s["rapid_mm"] / 1000,
            s["time_s"]["total"] / 60, s["removed_mm3"] / 1000, len(s["collisions"]), len(s["rapids_into_stock"]),
            s["compute_s"]))
    for s in j["setups"]:
        L.append("")
        L.append("### %s" % s["title"])
        L.append("")
        t = s["time_s"]
        L.append("Run time %.1f min: feeds %.1f, rapids %.1f, %d tool changes %.1f, dwells %.1f, A indexes %.1f "
                 "(min)." % (t["total"] / 60, t["feed"] / 60, t["rapid"] / 60, s["tool_changes"],
                             t["tool_changes"] / 60, t["dwell"] / 60, t["a_index"] / 60))
        L.append("Tools: " + "; ".join(s["tools"][k] for k in sorted(s["tools"], key=int)) + ".")
        L.append("")
        if s["collisions"]:
            L.append("**COLLISIONS (%d):**" % len(s["collisions"]))
            L.append("")
            L.append("| Line | N | Body | Hit | Depth (mm) | Tip (WCS) | Move | Operation |")
            L.append("|---|---|---|---|---|---|---|---|")
            for c in s["collisions"][:30]:
                L.append("| %d | %s | %s | %s | %.2f | %s | %s | %s |" % (
                    c["line"], c["n"] or "", c["body"], c["hit"], c["depth_mm"],
                    ", ".join("%.2f" % v for v in c["tip_wcs"]), "G00" if c["rapid"] else "feed",
                    (c["op"] or "")[:50]))
            L.append("")
        else:
            L.append("No collisions.")
            L.append("")
        if s["rapids_into_stock"]:
            L.append("**RAPID INTO STOCK (%d):** " % len(s["rapids_into_stock"]) + "; ".join(
                "line %d (%s, %.2f mm deep, %d voxels)" % (r["line"], r["src"][:40], r["depth_mm"], r.get("voxels", 0))
                for r in s["rapids_into_stock"][:10]))
            L.append("")
        if s["a_moves"]:
            bad = [a for a in s["a_moves"] if not a["ok"]]
            L.append("A moves: %d, %s." % (len(s["a_moves"]), "all clear" if not bad else "%d with the tool in the "
                     "way: " % len(bad) + "; ".join("line %d %s->%s %s" % (a["line"], a["from_deg"], a["to_deg"],
                                                                          a["collisions"]) for a in bad[:5])))
            mins = {}
            for a in s["a_moves"]:
                for k, v in a["radial_clearance_mm"].items():
                    if v is not None and (k not in mins or v < mins[k][0]):
                        mins[k] = (v, a["line"])
            if mins:
                L.append("Smallest full-turn radial clearance during A moves: " + ", ".join(
                    "%s %.1f mm (line %d)" % (k, v[0], v[1]) for k, v in mins.items()) + ".")
            L.append("")
        if s["cuts_with_spindle_off"]:
            L.append("**Cutting with the spindle off** at lines " + ", ".join(
                str(c["line"]) for c in s["cuts_with_spindle_off"][:20]) + ".")
            L.append("")
        if s.get("brake"):
            for k, v in s["brake"].items():
                L.append("Brake: %s at lines %s." % (k.replace("_", " "), ", ".join(map(str, v))))
            L.append("")
        L.append("Minimum clearances (mm, line):")
        L.append("")
        obst = sorted({o for b in s["clearance"].values() for o in b})
        L.append("| Body | " + " | ".join(obst) + " | table |")
        L.append("|---|" + "---|" * (len(obst) + 1))
        tmin = s["table"]["min_clearance"]
        for body in ("cutter (G00)", "cutter", "neck", "shank", "holder", "spindle nose"):
            row = s["clearance"].get(body, {})
            if not row and body not in tmin:
                continue
            cells = []
            for o in obst:
                v = row.get(o)
                cells.append("" if v is None else "%s (%d)" % (fmt_mm(v["mm"]), v["line"]))
            tb = tmin.get(body.split(" (")[0])
            cells.append("" if tb is None or body == "cutter (G00)" else "%.1f (%d)" % (tb["mm"], tb["line"]))
            L.append("| %s | %s |" % (body, " | ".join(cells)))
        L.append("")
        tr = s["travel_machine"]
        L.append("Machine travel (tip X and Y, gauge line Z): " + "; ".join(
            "%s %.1f to %.1f%s" % (ax, tr[ax]["min"], tr[ax]["max"],
                                   "" if tr[ax]["inside"] is None else (" inside" if tr[ax]["inside"]
                                                                        else " **OUTSIDE %s**" % tr[ax]["limits"]))
            for ax in ("X", "Y", "Z_gauge")) + (("; A %g to %g" % (tr["A"]["min"], tr["A"]["max"]))
                                                if s["rotary"] else "") + ".")
        if s["table"]["within_5_mm"]:
            L.append("**Within 5 mm of the table top:** " + ", ".join(s["table"]["within_5_mm"]) + ".")
        if s["gouging_lines"]:
            L.append("")
            L.append("Lines that removed target voxels (deepest first): " + "; ".join(
                "%d (%d vox, %.2f mm)" % (e["line"], e["voxels"], e["max_depth_mm"]) for e in s["gouging_lines"][:8])
                + (" (%d lines in all)." % s["n_gouging_lines"]))
        if s["warnings"]:
            L.append("")
            L.append("Warnings: " + " ".join("(%d) %s" % (i + 1, w) for i, w in enumerate(s["warnings"][:15])))
    f = j["final"]
    L.append("")
    L.append("## Stills and video")
    L.append("")
    if j.get("render_error"):
        L.append("Not rendered: %s" % j["render_error"])
    L.append("Stills: " + (", ".join("`%s`" % p for p in j["stills"]) or "none") + ".")
    v = j.get("video")
    if v:
        L.append("Video: `%s`, %.1f s at %d fps (%.2f MB); per setup %s s of video, sped up %s times." % (
            v["path"], v["seconds"], v["fps"], v["mb"], v["setup_seconds"], v["speedup"]))
    L.append("")
    L.append("## The finished piece against the target")
    L.append("")
    if "target_mm3" in f:
        g, lf = f["gouge"], f["left"]
        L.append("Blank %.2f cm3, target %.2f cm3, left after all setups %.2f cm3; removed %.2f of %.2f cm3 "
                 "expected (%s%%)." % (f["blank_mm3"] / 1000, f["target_mm3"] / 1000, f["stock_mm3"] / 1000,
                                       f["removed_mm3"] / 1000, f["expected_removal_mm3"] / 1000,
                                       f["removed_pct_of_expected"]))
        L.append("")
        L.append("- Gouges (target voxels removed): %d voxels, %.2f mm3; deepest %.2f mm at part %s; deeper than one "
                 "voxel: %d voxels (%.2f mm3)." % (g["voxels"], g["mm3"], g["max_depth_mm"],
                                                   g.get("deepest_at_part", "-"),
                                                   g.get("voxels_deeper_than_1_voxel", 0),
                                                   g.get("mm3_deeper_than_1_voxel", 0.0)))
        L.append("- Material left (stock voxels outside the target): %d voxels, %.2f mm3; thickest %.2f mm at part %s; "
                 "thicker than one voxel: %d voxels (%.2f mm3)." % (
                     lf["voxels"], lf["mm3"], lf["max_thickness_mm"], lf.get("thickest_at_part", "-"),
                     lf.get("voxels_thicker_than_1_voxel", 0), lf.get("mm3_thicker_than_1_voxel", 0.0)))
    if f["n_loose_pieces"]:
        L.append("- Loose pieces (no longer joined to the part, left out of the comparison): %d, %.1f mm3." %
                 (f["n_loose_pieces"], f["loose_mm3"]))
    L.append("")
    L.append("## How exact this is")
    L.append("")
    for s in j["method_notes"]:
        L.append("- " + s)
    L.append("")
    pathlib.Path(path).write_text("\n".join(L))


def verdict(res):
    out = []
    n_coll = sum(len(s["collisions"]) for s in res["setups"])
    n_rap = sum(len(s["rapids_into_stock"]) for s in res["setups"])
    n_a = sum(1 for s in res["setups"] for a in s["a_moves"] if not a["ok"])
    n_out = sum(1 for s in res["setups"] for ax in ("X", "Y", "Z_gauge") if s["travel_machine"][ax]["inside"] is False)
    n_tab = sum(len(s["table"]["within_5_mm"]) for s in res["setups"])
    n_sp = sum(len(s["cuts_with_spindle_off"]) for s in res["setups"])
    out.append("%s: %d collision events, %d rapids into stock, %d A moves with the tool in the way, %d axes outside "
               "travel, %d holder/nose bodies within 5 mm of the table, %d cutting lines with the spindle off." %
               ("FAIL" if (n_coll or n_rap or n_a or n_out or n_sp) else "PASS", n_coll, n_rap, n_a, n_out, n_tab,
                n_sp))
    for s in res["setups"]:
        for c in s["collisions"][:3]:
            out.append("%s line %d: %s hits %s, %.2f mm deep (%s)." % (s["name"], c["line"], c["body"], c["hit"],
                                                                       c["depth_mm"], c["src"][:50]))
    f = res["final"]
    if "gouge" in f:
        out.append("Gouges: %.2f mm3 in all, deepest %.2f mm (voxel %.2f mm); material left: thickest %.2f mm." % (
            f["gouge"]["mm3"], f["gouge"]["max_depth_mm"], res["voxel_mm"], f["left"]["max_thickness_mm"]))
    return out


METHOD_NOTES = [
    "Voxels: a voxel is stock or target if its center is inside the mesh, so every surface is good to half a voxel. "
    "Gouge depth and leftover thickness: the exact distance from the target mesh to the center of the deepest "
    "removed target voxel (the thickest stock voxel left), among the 64 a distance transform ranks first. The true "
    "value lies between that and one voxel more; results under one voxel are at the noise level of the grid.",
    "Removal is exact for the tool shapes given (flat, bull, ball, cone, a tap as a cylinder) on straight and vertical "
    "moves; arcs are split into chords (sagitta under %(chord)s mm) and ramps into steps at most %(dz)s mm deep.",
    "The cutter on G00 moves (\"cutter (G00)\") is checked for material under its footprint only (the rapid's "
    "height above the stock; RAPID INTO STOCK if it goes in); pure G00 retracts are checked for overlap only.",
    "Clearances and collisions use WCS height maps of the stock and each fixture (column spacing = voxel size, "
    "material taken as solid below its top) against each tool body as a vertical cylinder swept along each piece: "
    "continuous along the path, exact in Z for cut surfaces, half a voxel for surfaces voxelized at the start of a "
    "setup or A index. Undercuts in a fixture or the stock are filled in (conservative: clearances can only read low).",
    "A moves: a full-turn bound on the radius of the stock and rotary fixtures over the tool's X range; when that "
    "bound is not met, the index is sampled every 0.5 mm of arc and tested against stock voxels and fixture vertices.",
    "Rapids are straight lines at %(rapid)s mm/min (Haas dogleg rapids are not modeled); A indexes at %(arate)s deg/s; "
    "tool changes %(tc)s s; Setting 22 (G73/G83 delta) %(dz22)s mm.",
    "Downsampled only in the video: the stock there is re-meshed from a block average of the voxels. All checks run on "
    "the full grid.",
]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("job")
    ap.add_argument("--video", action="store_true", help="render an MP4 of the whole job")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--max-seconds", type=float, default=120.0, help="cap on the video's length")
    ap.add_argument("--no-stills", action="store_true", help="skip the stills (no display needed)")
    ap.add_argument("--voxel", type=float, default=None, help="override voxel_mm")
    args = ap.parse_args(argv)
    t_start = time.time()
    job = load_job(args.job)
    sim = Sim(job, args)
    plans = [sim.plan_setup(su) for su in job["setups"]]
    if args.video or not args.no_stills:
        try:
            import render
            sim.renderer = render.Renderer(sim, plans, video=args.video, fps=args.fps, max_seconds=args.max_seconds)
        except Exception as e:  # no display, no GL: the checks still run
            print("rendering off: %s" % e, flush=True)
            sim.render_error = str(e)
    setups = []
    for si, (su, plan) in enumerate(zip(job["setups"], plans)):
        t0 = time.time()
        r = sim.run_setup(si, su, plan)
        r["compute_s"] = round(time.time() - t0, 1)
        r["machine"] = job["machine"].get("name", "")
        setups.append(r)
        print("setup %s: %d moves, %d pieces, removed %.2f cm3, %d collisions, %d rapids into stock, %.1f s" % (
            r["name"], r["moves"], r["pieces"], r["removed_mm3"] / 1000, len(r["collisions"]),
            len(r["rapids_into_stock"]), r["compute_s"]), flush=True)
    fin = sim.final()
    video = None
    if sim.renderer:
        video = sim.renderer.close()
    g = sim.grid
    job["machine"] = job["_machine0"]
    names = list(dict.fromkeys(s.get("machine", "") for s in setups))
    res = dict(piece=job.get("piece", ""), job=str(pathlib.Path(args.job)), generated_utc=datetime.datetime.now(
        datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), machine=", ".join(n for n in names if n),
        voxel_mm=round(g.h, 4),
        grid=[int(v) for v in g.n], grid_voxels_m=round(float(np.prod(g.n.astype(float))) / 1e6, 2),
        grid_lo_part=[round(float(v), 4) for v in g.lo], grid_note=sim.grid_note, setups=setups, final=fin,
        video=video, render_error=getattr(sim, "render_error", None),
        stills=sorted(str(p.relative_to(sim.out)) for p in (sim.out / "stills").glob("*.png")),
        method_notes=[s % dict(chord=round(sim.chord_tol, 3), dz=round(sim.dz_max, 3), rapid=int(sim.rapid),
                               arate=sim.a_rate, tc=TOOL_CHANGE_S, dz22=sim.delta_z) for s in METHOD_NOTES],
        compute_s=round(time.time() - t_start, 1))
    res["verdict"] = verdict(res)
    (sim.out / "sim.json").write_text(json.dumps(res, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist")
                                                 else str(o)))
    write_md(res, sim.out / "sim.md")
    print("\n".join(res["verdict"]))
    print("wrote %s (%.0f s)" % (sim.out / "sim.json", res["compute_s"]), flush=True)
    return res


if __name__ == "__main__":
    main()
