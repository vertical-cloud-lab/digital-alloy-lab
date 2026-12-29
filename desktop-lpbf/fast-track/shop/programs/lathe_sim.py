#!/usr/bin/env python3
"""Simulate the ST-25Y programs (issue 486): read each .nc back, cut the blank, compare with the piece's STL.

Reads st25y/*.nc and out/st25y.json (st25y.py writes both; the JSON gives each program's frame, the turret's tool
shapes and the stock), and /tmp/ft-fab/pieces/<pid>.stl (parts.py). The motion comes only from the G-code text:
G00/G01, G71/G70 (expanded here as type I roughing, a pass along the allowance, then the profile), G81/G83 on the
axis and off it, G95 and G195 taps (as their tap drill), G241/G243 radial drilling, G76 (the thread's major
diameter over its length), G17/G19 Y-axis milling, C indexes with M14/M15.

Two models, one result:
  - turning: an r-z grid (0.05 mm) in the part's frame; each tool is its insert's outline (nose radius, 55 deg
    insert at 93 deg; blades; drill points), swept as convex hulls. Rapids that cut the material present at the
    time are counted.
  - live tools and the final check: a voxel grid of the blank (0.2-0.35 mm). The turned r-z region is revolved,
    holes are stamped as cylinders with their points, and Y-axis milling is a height map per tool direction.
    Gouge = the part's voxels that were removed, kept only where deeper than one voxel; left = what remains outside
    the part, with its thickness; the left material each piece expects (milled later, by hand) is named per piece.

Writes out/st25y-sim.json, out/st25y-sim.md and out/st25y-backplot/<file>.png (r-z backplot of every program).
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
sys.path.insert(0, str(FT.parent / "analysis" / "machining"))
SCR = pathlib.Path("/tmp/ft-fab")
RAPID = 24000.0         # mm/min, ST-25Y X and Z rapids (Haas spec: 24 m/min)

WORD = re.compile(r"([A-Z])\s*([-+]?\d*\.?\d+)")


def blocks(text):
    out = []
    for raw in text.splitlines():
        s = re.sub(r"\(.*?\)", "", raw).strip().upper()
        if not s or s == "%":
            continue
        w = {}
        gs, ms = [], []
        for k, v in WORD.findall(s):
            if k == "G":
                gs.append(float(v))
            elif k == "M":
                ms.append(int(float(v)))
            else:
                w[k] = float(v)
        out.append(dict(g=gs, m=ms, w=w, raw=s))
    return out


class Interp:
    """walks the blocks, yields motion records in the lathe frame"""

    def __init__(self, text, spec):
        self.b = blocks(text)
        self.spec = spec
        self.turret = spec["turret"]
        self.recs = []
        self.X, self.Y, self.Z, self.C = 300.0, 0.0, 300.0, 0.0
        self.tool = None
        self.mode = 0
        self.feedmode = 99
        self.css = False
        self.S = 0
        self.Smax = 4000
        self.F = 0.0
        self.live = False
        self.live_rpm = 0
        self.plane = 18
        self.cycle = None

    def rpm(self, x=None):
        if self.live:
            return self.live_rpm
        if self.css:
            d = max(abs(self.X if x is None else x), 1.0)
            return min(self.Smax, 1000.0 * self.S / (math.pi * d))
        return self.S

    def fpm(self, x=None):
        if self.feedmode == 98:
            return self.F
        return self.F * max(self.rpm(x), 1.0)

    def move(self, rapid, X=None, Y=None, Z=None, C=None, F=None, tag=""):
        p0 = (self.X, self.Y, self.Z, self.C)
        nx = self.X if X is None else X
        ny = self.Y if Y is None else Y
        nz = self.Z if Z is None else Z
        nc = self.C if C is None else C
        if F is not None:
            self.F = F
        L = math.dist((p0[0] / 2, p0[1], p0[2]), (nx / 2, ny, nz))
        if rapid:
            t = L / RAPID
        else:
            fm = self.fpm((p0[0] + nx) / 2)
            t = L / fm if fm > 0 else 0.0
        self.recs.append(dict(k="move", rapid=rapid, a=p0, b=(nx, ny, nz, nc), tool=self.tool, live=self.live,
                              plane=self.plane, t=t, tag=tag))
        self.X, self.Y, self.Z, self.C = nx, ny, nz, nc

    def run(self):
        bl = self.b
        i = 0
        while i < len(bl):
            blk = bl[i]
            g, m, w = blk["g"], blk["m"], blk["w"]
            i += 1
            if blk["raw"].startswith("O") or (not g and not m and set(w) <= {"N"}):
                continue
            for mm_ in m:
                if mm_ == 133:
                    self.live = True
                    self.live_rpm = w.get("P", 0)
                elif mm_ == 135:
                    self.live = False
                elif mm_ == 3:
                    pass
            if any(abs(x - 53) < 1e-6 for x in g):
                if "X" in w:
                    self.X = 300.0
                if "Z" in w:
                    self.Z = 300.0
                continue
            for gg in g:
                if gg in (0, 1):
                    self.mode = int(gg)
                elif gg in (98, 99):
                    self.feedmode = int(gg)
                elif gg == 96:
                    self.css = True
                elif gg == 97:
                    self.css = False
                elif gg == 50:
                    self.Smax = w.get("S", self.Smax)
                elif gg in (17, 18, 19):
                    self.plane = int(gg)
                elif gg == 80:
                    self.cycle = None
            if "T" in w and not g:
                self.tool = str(int(w["T"]) // 100)
                continue
            if "S" in w and not any(gg == 50 for gg in g):
                self.S = w["S"]
            if "F" in w:
                self.F = w["F"]
            if any(gg == 4 for gg in g):
                self.recs.append(dict(k="dwell", t=w.get("P", 0) / 60.0, tool=self.tool))
                continue
            if any(gg == 71 for gg in g):
                i = self.g71(w, bl, i)
                continue
            if any(gg == 70 for gg in g):
                self.g70(w, bl)
                continue
            if any(gg == 76 for gg in g):
                self.recs.append(dict(k="thread", tool=self.tool, x0=self.X, z0=self.Z, X=w["X"], Z=w["Z"],
                                      K=w.get("K"), F=w["F"]))
                n_pass = max(4, int(math.ceil((w.get("K", 0.4) / max(w.get("D", 0.1), 0.02)) ** 2)))
                self.recs.append(dict(k="dwell", t=n_pass * 2 * abs(w["Z"] - self.Z) / max(w["F"] * self.rpm(), 1)
                                      + n_pass * 0.03, tool=self.tool))
                continue
            cyc = [gg for gg in g if gg in (81, 83, 95, 241, 243, 195)]
            if cyc:
                self.canned(int(cyc[0]), w)
                continue
            if any(k in w for k in "XYZC"):
                rapid = self.mode == 0
                self.move(rapid, X=w.get("X"), Y=w.get("Y"), Z=w.get("Z"), C=w.get("C"))
        return self.recs

    def profile(self, w, bl, i_from):
        p, q = int(w["P"]), int(w["Q"])
        pts, k, started = [], i_from, False
        while k < len(bl):
            ww = bl[k]["w"]
            if "N" in ww and int(ww["N"]) == p:
                started = True
            if started:
                pts.append((ww.get("X"), ww.get("Z")))
                if "N" in ww and int(ww["N"]) == q:
                    return pts, k + 1
            k += 1
        raise ValueError("profile N%d-N%d not found" % (p, q))

    def find_profile(self, w):
        p = int(w["P"])
        for k, blk in enumerate(self.b):
            if "N" in blk["w"] and int(blk["w"]["N"]) == p:
                return self.profile(w, self.b, k)[0]
        raise ValueError("no N%d" % p)

    def resolve(self, raw, x0, z0):
        out, x, z = [], x0, z0
        for (px, pz) in raw:
            x = x if px is None else px
            z = z if pz is None else pz
            out.append((x, z))
        return out

    def g71(self, w, bl, i):
        raw, j = self.profile(w, bl, i)
        x0, z0 = self.X, self.Z
        prof = self.resolve(raw, x0, z0)
        U, W, D = w.get("U", 0.0), w.get("W", 0.0), w["D"]
        od = U >= 0
        off = [(x + U, z + W) for (x, z) in prof]
        # levels from the start diameter toward the profile
        xs = []
        lev = x0
        lim = min(x for x, _ in off[:-1]) if od else max(x for x, _ in off[:-1])
        while True:
            lev = lev - 2 * D if od else lev + 2 * D
            if (od and lev <= lim + 1e-9) or (not od and lev >= lim - 1e-9):
                break
            xs.append(lev)
        for lev in xs:
            zend = self.z_at(off, lev, od)
            self.move(True, X=lev)
            self.move(False, Z=zend, F=w.get("F"))
            self.move(False, X=lev + (1.0 if od else -1.0), Z=zend + 0.5)
            self.move(True, Z=z0)
        # the pass along the allowance, then back to the start
        self.move(True, X=off[0][0])
        for (x, z) in off[1:]:
            self.move(False, X=x, Z=z)
        self.move(True, X=x0)
        self.move(True, Z=z0)
        return j

    @staticmethod
    def z_at(off, lev, od):
        """Z where the offset profile reaches diameter lev (profile from the front, monotonic in X)"""
        for (xa, za), (xb, zb) in zip(off[:-1], off[1:]):
            if (od and xa <= lev <= xb) or (not od and xb <= lev <= xa):
                if abs(xb - xa) < 1e-9:
                    return za
                return za + (zb - za) * (lev - xa) / (xb - xa)
        return off[-1][1]

    def g70(self, w, bl):
        raw = self.find_profile(w)
        x0, z0 = self.X, self.Z
        prof = self.resolve(raw, x0, z0)
        if "F" in w:
            self.F = w["F"]
        self.move(True, X=prof[0][0])
        for (x, z) in prof[1:]:
            self.move(False, X=x, Z=z)
        self.move(True, X=x0)
        self.move(True, Z=z0)

    def canned(self, cyc, w):
        if cyc in (81, 83, 95):
            X = w.get("X", self.X)
            R, Z = w["R"], w["Z"]
            self.move(True, X=X, Z=R)
            f = w.get("F", self.F)
            if cyc == 95:
                self.live_rpm = w.get("S", self.live_rpm)
            fm = f if self.feedmode == 98 else f * max(self.rpm(), 1)
            n = int(math.ceil(abs(R - Z) / w["Q"])) if cyc == 83 else 1
            t = abs(R - Z) / fm * (2 if cyc == 95 else 1) + n * 2 * abs(R - Z) / 2 / RAPID
            self.recs.append(dict(k="axial", cyc=cyc, tool=self.tool, live=self.live, X=X, C=self.C, R=R, Z=Z, t=t))
            self.Z = R
        else:
            X, R, Z = w["X"], w["R"], w.get("Z", self.Z)
            Y = w.get("Y", self.Y)
            self.move(True, X=R, Y=Y, Z=Z)
            f = w.get("F", self.F)
            if cyc == 195:
                self.live_rpm = w.get("S", self.live_rpm)
            depth = abs(R - X) / 2
            fm = f if self.feedmode == 98 else f * max(self.rpm(), 1)
            t = depth / fm * (2 if cyc == 195 else 1) + 0.02
            self.recs.append(dict(k="radial", cyc=cyc, tool=self.tool, X=X, R=R, Y=Y, Z=Z, C=self.C, t=t))
            self.X = R


def run_minutes(text, spec):
    return sum(r.get("t", 0.0) for r in Interp(text, spec).run())


# ======================================================================== turning (r-z) ============================
def tool_poly(tl):
    """outline in (dr, dZ) about the programmed point (lathe frame: +dr outward, +dZ toward the turret)"""
    k = tl["kind"]
    if k in ("od", "bore"):
        rn = tl.get("rn", 0.4)
        sg = 1.0 if k == "od" else -1.0
        cx, cz = sg * rn, rn
        pts = [(cx + rn * math.cos(a), cz + rn * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
        L = 7.0
        for ang in (3.0, 58.0):
            a = math.radians(ang)
            pts.append((cx + sg * L * math.cos(a), cz + L * math.sin(a)))
        return pts
    if k == "groove_od":
        return [(0, 0), (12, 0), (12, tl["w"]), (0, tl["w"])]
    if k == "groove_id":
        return [(0, 0), (-5.5, 0), (-5.5, tl["w"]), (0, tl["w"])]
    if k == "face_groove":
        return [(0, 0), (-tl["w"], 0), (-tl["w"], 12), (0, 12)]
    if k == "drill":
        tipl = tl["d"] / 2 / math.tan(math.radians(tl.get("pt", 118.0) / 2))
        return [(0, 0), (tl["d"] / 2, tipl), (tl["d"] / 2, 80), (-tl["d"] / 2, 80), (-tl["d"] / 2, tipl)]
    return None


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


class RZ:
    def __init__(self, rmax, z0, z1, h=0.05):
        self.h = h
        self.r = (np.arange(int(rmax / h) + 1) + 0.5) * h
        self.z = z0 + (np.arange(int((z1 - z0) / h) + 1) + 0.5) * h
        self.z0 = z0
        self.cut = np.zeros((len(self.r), len(self.z)), bool)

    def stamp(self, poly):
        from matplotlib.path import Path
        pr = np.array(poly)
        r_lo, r_hi = max(pr[:, 0].min(), 0.0), pr[:, 0].max()
        if r_hi < 0:
            return np.zeros(0, int), np.zeros(0, int)
        i0, i1 = int(max(0, r_lo / self.h - 1)), int(min(len(self.r) - 1, r_hi / self.h + 1))
        j0 = int(max(0, (pr[:, 1].min() - self.z0) / self.h - 1))
        j1 = int(min(len(self.z) - 1, (pr[:, 1].max() - self.z0) / self.h + 1))
        if i1 < i0 or j1 < j0:
            return np.zeros(0, int), np.zeros(0, int)
        R, Z = np.meshgrid(self.r[i0:i1 + 1], self.z[j0:j1 + 1], indexing="ij")
        inside = Path(pr).contains_points(np.c_[R.ravel(), Z.ravel()], radius=1e-9).reshape(R.shape)
        # the mirror side: points with r < 0 in the polygon are at angle 180 (a drill across the axis)
        neg = pr.copy()
        neg[:, 0] = -neg[:, 0]
        if pr[:, 0].min() < 0:
            inside |= Path(neg).contains_points(np.c_[R.ravel(), Z.ravel()], radius=1e-9).reshape(R.shape)
        ii, jj = np.nonzero(inside)
        return ii + i0, jj + j0


def turn_sim(recs, spec, rz, blank_r, blank_z, blank_ri=0.0):
    """apply the turning records to rz (part frame); returns rapid hits [(raw move, mm2)]. A blade cut that leaves
    no material across its width parts the piece off: what lies on the chuck's side of it goes with the stub"""
    s, zf = spec["s"], spec["zf"]
    hits = []
    rr, zz = np.meshgrid(rz.r, rz.z, indexing="ij")
    mat0 = (rr <= blank_r) & (rr >= blank_ri) & (zz >= blank_z[0]) & (zz <= blank_z[1])
    for rec in recs:
        if rec["k"] == "thread":
            # the thread's annulus: from the bore up to the major diameter over its length
            za, zb = sorted((zf + s * rec["z0"], zf + s * rec["Z"]))
            m = (rr <= rec["X"] / 2) & (zz >= za) & (zz <= zb)
            rz.cut |= m
            continue
        if rec["k"] == "axial" and not rec["live"]:
            tl = spec["turret"][rec["tool"]]
            poly = tool_poly(tl)
            pa = [(x, zf + s * (rec["R"] + dz)) for (x, dz) in poly]
            pb = [(x, zf + s * (rec["Z"] + dz)) for (x, dz) in poly]
            ii, jj = rz.stamp(hull(pa + pb))
            rz.cut[ii, jj] = True
            continue
        if rec["k"] != "move" or rec["live"] or rec["tool"] is None:
            continue
        tl = spec["turret"][rec["tool"]]
        if tl["kind"].startswith("live"):
            continue
        poly = tool_poly(tl)
        if poly is None:
            continue
        a, b = rec["a"], rec["b"]
        if a[0] > 250 or a[2] > 250:
            continue
        pa = [(a[0] / 2 + dr, zf + s * (a[2] + dz)) for (dr, dz) in poly]
        pb = [(b[0] / 2 + dr, zf + s * (b[2] + dz)) for (dr, dz) in poly]
        ii, jj = rz.stamp(hull(pa + pb))
        if rec["rapid"] and len(ii):
            live_mat = mat0[ii, jj] & ~rz.cut[ii, jj]
            n = int(live_mat.sum())
            if n > 2:
                hits.append(dict(move=[round(v, 3) for v in a[:3]] + [round(v, 3) for v in b[:3]], tool=rec["tool"],
                                 mm2=round(n * rz.h ** 2, 3)))
        rz.cut[ii, jj] = True
        if tl["kind"] == "groove_od" and not rec["rapid"]:
            za, zb = sorted((zf + s * b[2], zf + s * (b[2] + tl["w"])))
            band = (rz.z > za + rz.h) & (rz.z < zb - rz.h)
            if band.any() and not (mat0[:, band] & ~rz.cut[:, band]).any():
                side = (rz.z < za) if s > 0 else (rz.z > zb)
                rz.cut[:, side] = True
    return hits


# ======================================================================== voxels ===================================
class Grid:
    def __init__(self, lo, hi, h):
        self.lo, self.hi, self.h = np.array(lo, float), np.array(hi, float), h
        self.n = np.ceil((self.hi - self.lo) / h).astype(int)
        self.c = [self.lo[a] + (np.arange(self.n[a]) + 0.5) * h for a in range(3)]


def rot_x(tris, deg):
    a = math.radians(deg)
    R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    return tris @ R.T


def to_part_dir(spec, C, du, dv):
    """lathe XY direction (du, dv) at spindle angle C -> part (dx, dy)"""
    a = math.radians(-C)
    x = du * math.cos(a) - dv * math.sin(a)
    y = du * math.sin(a) + dv * math.cos(a)
    return x, spec["s"] * y


def to_part_pt(spec, C, u, v, Z):
    x, y = to_part_dir(spec, C, u, v)
    return x, y, spec["zf"] + spec["s"] * Z


def stamp_cyl(rem, g, p0, d, R, L, tip=None):
    """voxels within R of the segment p0 + t d, t in [0, L]; a cone of length tip past the end"""
    p0, d = np.array(p0, float), np.array(d, float)
    d = d / np.linalg.norm(d)
    p1 = p0 + d * (L + (tip or 0.0))
    lo = np.minimum(p0, p1) - R - g.h
    hi = np.maximum(p0, p1) + R + g.h
    idx = [np.nonzero((g.c[a] >= lo[a]) & (g.c[a] <= hi[a]))[0] for a in range(3)]
    if any(len(ix) == 0 for ix in idx):
        return
    X, Y, Z = np.meshgrid(g.c[0][idx[0]], g.c[1][idx[1]], g.c[2][idx[2]], indexing="ij")
    vx, vy, vz = X - p0[0], Y - p0[1], Z - p0[2]
    t = vx * d[0] + vy * d[1] + vz * d[2]
    r2 = vx * vx + vy * vy + vz * vz - t * t
    rad = np.where(t <= L, R, R * np.clip((L + (tip or 0.0) - t) / max(tip or 1e-9, 1e-9), 0, 1))
    m = (t >= 0) & (t <= L + (tip or 0.0)) & (r2 <= rad * rad)
    sub = rem[np.ix_(idx[0], idx[1], idx[2])]
    sub |= m
    rem[np.ix_(idx[0], idx[1], idx[2])] = sub


def seg_dist2(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 < 1e-12:
        return (px - ax) ** 2 + (py - ay) ** 2
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / L2, 0, 1)
    return (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2


class HMap:
    """one tool direction: a height map of the tool tip over a 2D grid (a, b) with height along +w (the tool body
    is on the +w side); remove voxels with w >= H(a, b)"""

    def __init__(self, a_rng, b_rng, h):
        self.h = h
        self.a = np.arange(a_rng[0], a_rng[1], h) + h / 2
        self.b = np.arange(b_rng[0], b_rng[1], h) + h / 2
        self.H = np.full((len(self.a), len(self.b)), np.inf)

    def sweep(self, a0, b0, a1, b1, w, R):
        lo_a, hi_a = min(a0, a1) - R, max(a0, a1) + R
        lo_b, hi_b = min(b0, b1) - R, max(b0, b1) + R
        ia = np.nonzero((self.a >= lo_a) & (self.a <= hi_a))[0]
        ib = np.nonzero((self.b >= lo_b) & (self.b <= hi_b))[0]
        if not len(ia) or not len(ib):
            return
        A, B = np.meshgrid(self.a[ia], self.b[ib], indexing="ij")
        m = seg_dist2(A, B, a0, b0, a1, b1) <= R * R
        sub = self.H[np.ix_(ia, ib)]
        sub[m] = np.minimum(sub[m], w)
        self.H[np.ix_(ia, ib)] = sub


def live_sim(recs, spec, g, rem):
    """stamp the live-tool records into rem (part-frame voxels); Y-axis milling into height maps, applied here"""
    s = spec["s"]
    tur = spec["turret"]
    hmaps = {}
    ext = max(abs(g.lo[0]), abs(g.hi[0]), abs(g.lo[1]), abs(g.hi[1])) + 6
    for rec in recs:
        if rec["k"] == "axial" and rec["live"]:
            tl = tur[rec["tool"]]
            r = rec["X"] / 2
            x, y = to_part_dir(spec, rec["C"], r, 0.0)
            z0 = spec["zf"] + s * rec["R"]
            z1 = spec["zf"] + s * rec["Z"]
            d = (0.0, 0.0, -s)
            if tl.get("sub") == "csk":
                ang = math.radians(tl.get("ang", 90.0) / 2)
                rmax = tl["d"] / 2
                tipl = rmax / math.tan(ang)
                # a cone with its tip at z1, opening back toward the R plane
                stamp_cyl(rem, g, (x, y, z1 + s * tipl), d, 0.0, 0.0, tip=tipl)
                ztop = z1 + s * tipl
                rr = rmax
                # fill the cone: stack of discs
                for k in range(1, 30):
                    zk = z1 + s * tipl * k / 30
                    stamp_cyl(rem, g, (x, y, zk + s * 0.5 * tipl / 30), d, tipl * k / 30 * math.tan(ang),
                              tipl / 30)
                del ztop, rr
                continue
            dd = tl.get("drill", tl["d"]) if tl.get("sub") == "tap" else tl["d"]
            pt = tl.get("pt", 118.0)
            tipl = 0.0 if tl.get("sub") == "em" else dd / 2 / math.tan(math.radians(pt / 2))
            L = abs(z1 - z0) - tipl
            stamp_cyl(rem, g, (x, y, z0), d, dd / 2, max(L, 0.0), tip=tipl)
        elif rec["k"] == "radial":
            tl = tur[rec["tool"]]
            dd = tl.get("drill", tl["d"]) if tl.get("sub") == "tap" else tl["d"]
            tipl = dd / 2 / math.tan(math.radians(tl.get("pt", 118.0) / 2))
            p0 = to_part_pt(spec, rec["C"], rec["R"] / 2, rec["Y"], rec["Z"])
            dx, dy = to_part_dir(spec, rec["C"], -1.0, 0.0)
            L = abs(rec["R"] - rec["X"]) / 2 - tipl
            stamp_cyl(rem, g, p0, (dx, dy, 0.0), dd / 2, max(L, 0.0), tip=tipl)
        elif rec["k"] == "move" and rec["live"] and not rec["rapid"]:
            tl = tur[rec["tool"]]
            R = tl["d"] / 2
            a, b = rec["a"], rec["b"]
            C = b[3]
            if rec["plane"] == 17:
                key = ("ax", s)
                if key not in hmaps:
                    hmaps[key] = HMap((-ext, ext), (-ext, ext), g.h)
                xa, ya, za = to_part_pt(spec, C, a[0] / 2, a[1], a[2])
                xb, yb, zb = to_part_pt(spec, C, b[0] / 2, b[1], b[2])
                # w = the tip's height along the tool body's side (+s z); the plunge takes the lower end
                hmaps[key].sweep(xa, ya, xb, yb, min(s * za, s * zb), R)
            elif rec["plane"] == 19:
                key = ("rad", round(C, 3), s)
                if key not in hmaps:
                    hmaps[key] = HMap((-ext, ext), (g.lo[2] - 5, g.hi[2] + 5), g.h)
                # frame: a = lathe Y, b = part z, height = u (X/2)
                za, zb = spec["zf"] + s * a[2], spec["zf"] + s * b[2]
                hmaps[key].sweep(a[1], za, b[1], zb, min(a[0], b[0]) / 2, R)
    X, Y, Z = np.meshgrid(*g.c, indexing="ij")
    for key, hm in hmaps.items():
        if key[0] == "ax":
            ia = np.clip(((X - hm.a[0]) / hm.h + 0.5).astype(int), 0, len(hm.a) - 1)
            ib = np.clip(((Y - hm.b[0]) / hm.h + 0.5).astype(int), 0, len(hm.b) - 1)
            rem |= (key[1] * Z) >= hm.H[ia, ib]
        else:
            C = key[1]
            a = math.radians(C)
            # lathe (u, v) of each voxel: rotate part (x, s y) by C
            u = X * math.cos(a) - key[2] * Y * math.sin(a)
            v = X * math.sin(a) + key[2] * Y * math.cos(a)
            ia = np.clip(((v - hm.a[0]) / hm.h + 0.5).astype(int), 0, len(hm.a) - 1)
            ib = np.clip(((Z - hm.b[0]) / hm.h + 0.5).astype(int), 0, len(hm.b) - 1)
            rem |= u >= hm.H[ia, ib]
    return len(hmaps)


# ======================================================================== per piece ================================
EXPECT = {
    "MK-02a": "none",
    "MK-02b": "none",
    "MK-04": "the 12 mm drill's point under the socket where the model draws a 12.95 drill's (a ring under 0.5 mm)",
    "MK-06a": "the notches' R1.5 corners (3 mm cutter); the model's notch is a sharp rectangle",
    "MK-06b": "the notches' R1.5 corners (3 mm cutter)",
    "MK-06c": "the notches' R1.5 corners (3 mm cutter)",
    "MK-06d": "none",
    "MK-05": "none (the first of ten discs; the rest repeat op 1b and op 2)",
    "MK-29b": "none (the first of ten discs)",
    "MK-07": "the face groove's and c'bores' corners",
    "MK-10a": "the 0.8 mm seam kerfs (slit on the VF-4, slit.py) and the 8 x M3 (VF-4)",
    "MK-10b": "the seam kerfs and the 8 x M3 (VF-4)",
    "MK-19b": "the flange plane, its outline and the boss below it: the VF-4's work (rotary.py)",
    "MK-21a": "the flange plane, its outline and the boss below it: the VF-4's work (rotary.py)",
}


def piece_target(pid, extra):
    import camotics_sim as CS
    key = pid + ("@%.1f" % extra["tilt"] if extra else "")
    tris = CS.read_stl("/tmp/st25y/targets/%s.stl" % key)
    if extra:
        tris = rot_x(tris, extra["tilt"])
    return tris


def sim_piece(pid, progs, plot_dir):
    import camotics_sim as CS
    from scipy import ndimage
    p0 = progs[0]
    extra = p0.get("port")
    tris = piece_target(pid, extra)
    lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    # the blank: the bar's radius and the stock's length, from the first program's first face and part-off
    texts = [(HERE / p["file"]).read_text() for p in progs]
    recs = [Interp(t, p).run() for t, p in zip(texts, progs)]
    bl_r = blank_radius(pid, extra)
    zmin_cut = min(zz for p, rr in zip(progs, recs) for zz in z_span(rr, p))
    zmax_cut = max(zz for p, rr in zip(progs, recs) for zz in z_span(rr, p))
    bz = (max(min(lo[2] - 3.0, zmin_cut), lo[2] - 25.0), min(max(hi[2] + 3.0, zmax_cut), hi[2] + 25.0))
    bz = blank_z(pid, extra, lo, hi, bz)
    rz = RZ(bl_r + 2.0, bz[0] - 1.0, bz[1] + 1.0)
    bl_ri = blank_bore(pid)
    hits = []
    for p, rr in zip(progs, recs):
        hits += [dict(h, prog=p["onum"]) for h in turn_sim(rr, p, rz, bl_r, bz, bl_ri)]
    vol = math.pi * bl_r ** 2 * (bz[1] - bz[0])
    h = float(np.clip((vol / 2.2e7) ** (1 / 3), 0.15, 0.4))
    g = Grid((-bl_r - 1, -bl_r - 1, bz[0] - 0.5), (bl_r + 1, bl_r + 1, bz[1] + 0.5), h)
    X, Y, Z = np.meshgrid(*g.c, indexing="ij")
    Rr = np.hypot(X, Y)
    blank = (Rr <= bl_r) & (Rr >= bl_ri) & (Z >= bz[0]) & (Z <= bz[1])
    ir = np.clip((Rr / rz.h).astype(int), 0, len(rz.r) - 1)
    jz = np.clip(((Z - rz.z0) / rz.h).astype(int), 0, len(rz.z) - 1)
    turned = rz.cut[ir, jz]
    del ir, jz
    rem = np.zeros(g.n, bool)
    nmaps = 0
    for p, rr in zip(progs, recs):
        nmaps += live_sim(rr, p, g, rem)
    removed = blank & (turned | rem)
    final = blank & ~removed
    target = CS.voxelize(tris, g)
    vox = h ** 3 / 1000.0
    gouge = removed & target
    gd = ndimage.distance_transform_edt(gouge, sampling=h) if gouge.any() else np.zeros(1)
    left = final & ~target
    ld = ndimage.distance_transform_edt(left, sampling=h) if left.any() else np.zeros(1)
    deep_g = gouge & (gd > 1.01 * h) if gouge.any() else gouge
    thick_l = left & (ld > 1.01 * h) if left.any() else left
    to_remove = blank & ~target
    res = dict(pid=pid, programs=[p["onum"] for p in progs], res_mm=round(h, 3), rz_mm=rz.h,
               blank=dict(r=round(bl_r, 3), z=[round(bz[0], 2), round(bz[1], 2)]),
               removed_pct=round(100.0 * (removed & to_remove).sum() / max(to_remove.sum(), 1), 1),
               gouge_cm3=round(float(gouge.sum() * vox), 3), gouge_deep_cm3=round(float(deep_g.sum() * vox), 4),
               gouge_max_mm=round(float(gd.max()), 2), left_cm3=round(float(left.sum() * vox), 3),
               left_thick_cm3=round(float(thick_l.sum() * vox), 3), left_max_mm=round(float(ld.max()), 2),
               rapid_hits=hits, height_maps=nmaps, expect=EXPECT.get(pid, ""),
               run_min=[round(sum(r.get("t", 0) for r in rr), 2) for rr in recs])
    res["gouge_at"] = clusters(deep_g, g, gd)
    res["left_at"] = clusters(thick_l, g, ld)
    if extra:
        res["port"] = extra
    # the part's r-z silhouette (any angle) and the turned region, for the backplots
    rbin = np.clip((Rr / h).astype(int), 0, int(bl_r / h) + 2)
    zbin = np.clip(((Z - bz[0]) / h).astype(int), 0, int((bz[1] - bz[0]) / h) + 2)
    occ = np.zeros((int(bl_r / h) + 3, int((bz[1] - bz[0]) / h) + 3), bool)
    occ[rbin[target], zbin[target]] = True
    sil = dict(occ=occ, h=h, z0=bz[0])
    for p, rr, t in zip(progs, recs, texts):
        backplot(p, rr, rz, plot_dir, sil, bz, bl_r)
    return res


def clusters(mask, g, depth, n=6):
    """the largest connected regions of mask: voxel count, bbox (part frame), max depth"""
    from scipy import ndimage
    if not mask.any():
        return []
    lab, k = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, k + 1))
    objs = ndimage.find_objects(lab)
    out = []
    for i in np.argsort(sizes)[::-1][:n]:
        sl = objs[i]
        bb = [round(float(g.c[a][sl[a].start]), 2) for a in range(3)] + \
             [round(float(g.c[a][sl[a].stop - 1]), 2) for a in range(3)]
        out.append(dict(cm3=round(float(sizes[i]) * g.h ** 3 / 1000, 4), bbox=bb,
                        max_mm=round(float(depth[lab == i + 1].max()), 2)))
    return out


def blank_bore(pid):
    """tube stock's bore"""
    if pid.startswith("MK-06"):
        return 6.35 - 0.889
    return {"MK-10a": 3.75 * 25.4 / 2 - 0.125 * 25.4, "MK-10b": 27.0}.get(pid, 0.0)


def blank_radius(pid, extra):
    stock = {"MK-02a": 127.0, "MK-02b": 127.0, "MK-04": 44.45, "MK-07": 88.9, "MK-10a": 95.25, "MK-10b": 60.32,
             "MK-05": 44.45, "MK-29b": 25.4}
    if pid.startswith("MK-06"):
        return 6.35
    if extra:
        return extra["bar_in"] * 25.4 / 2
    return stock[pid] / 2


def blank_z(pid, extra, lo, hi, bz):
    fixed = {"MK-02a": (-7.0, 9.0), "MK-02b": (-7.0, 11.0), "MK-04": (-3.0, 31.0), "MK-07": (-20.0, 14.0),
             "MK-05": (-70.0, 8.0), "MK-29b": (-70.0, 8.0)}
    if pid in fixed:
        return fixed[pid]
    if pid.startswith("MK-06") or pid.startswith("MK-10"):
        return (lo[2] - 2.0, hi[2] + 2.0)
    if extra:
        return (extra["s_lo"] - 10.0, extra["s_end"] + 2.0)
    return bz


def z_span(recs, spec):
    zs = []
    for r in recs:
        if r["k"] == "move" and r["b"][2] < 250:
            zs.append(spec["zf"] + spec["s"] * r["b"][2])
    return zs or [0.0]


def backplot(spec, recs, rz, plot_dir, sil, bz, bl_r):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    s, zf = spec["s"], spec["zf"]
    fig, ax = plt.subplots(figsize=(8.5, 4.6), dpi=110)
    # the part's r-z silhouette (its voxels at any angle), gray
    occ = sil["occ"]
    ax.imshow(np.where(occ, 1.0, np.nan), origin="lower", cmap="Greys", vmin=0, vmax=2.5, aspect="equal",
              extent=(sil["z0"], sil["z0"] + occ.shape[1] * sil["h"], 0, occ.shape[0] * sil["h"]))
    ax.plot([], [], color="#bdc1c6", lw=6, label="part (any angle)")
    ax.add_patch(plt.Rectangle((bz[0], 0), bz[1] - bz[0], bl_r, fill=False, ec="#5f6368", lw=0.8, ls="--",
                               label="blank"))
    for rec in recs:
        if rec["k"] == "move":
            a, b = rec["a"], rec["b"]
            if a[0] > 250 or b[0] > 250 or a[2] > 250 or b[2] > 250:
                continue
            col = "#d93025" if rec["rapid"] else ("#1a73e8" if not rec["live"] else "#188038")
            ax.plot([zf + s * a[2], zf + s * b[2]], [abs(a[0]) / 2, abs(b[0]) / 2], color=col,
                    lw=0.5 if rec["rapid"] else 0.8, ls=":" if rec["rapid"] else "-")
        elif rec["k"] == "axial":
            col = "#188038" if rec["live"] else "#1a73e8"
            ax.plot([zf + s * rec["R"], zf + s * rec["Z"]], [rec["X"] / 2] * 2, color=col, lw=1.4)
        elif rec["k"] == "radial":
            ax.plot([zf + s * rec["Z"]] * 2, [rec["R"] / 2, rec["X"] / 2], color="#188038", lw=1.4)
        elif rec["k"] == "thread":
            ax.plot([zf + s * rec["z0"], zf + s * rec["Z"]], [rec["X"] / 2] * 2, color="#9334e6", lw=1.4)
    ax.set_xlabel("part z (mm)")
    ax.set_ylabel("r (mm)")
    ax.set_aspect("equal")
    ax.set_title("O%05d %s op %d: blue turning, green live tools, red dotted rapids" % (spec["onum"], spec["pid"],
                                                                                        spec["op"]), fontsize=9)
    ax.legend(fontsize=7, loc="upper right")
    fig.tight_layout()
    fig.savefig(plot_dir / (pathlib.Path(spec["file"]).stem + ".png"))
    plt.close(fig)


def main():
    only = sys.argv[1:]
    spec = json.loads((HERE / "out" / "st25y.json").read_text())
    plot_dir = HERE / "out" / "st25y-backplot"
    plot_dir.mkdir(parents=True, exist_ok=True)
    by = {}
    for p in spec["programs"]:
        key = p["pid"] + ("@%.1f" % p["port"]["tilt"] if "port" in p else "")
        by.setdefault(key, []).append(p)
    old = {}
    jp = HERE / "out" / "st25y-sim.json"
    if only and jp.exists():
        old = {r["key"]: r for r in json.loads(jp.read_text())["pieces"]}
    out = []
    for key, progs in by.items():
        if only and not any(key.startswith(o) for o in only):
            if key in old:
                out.append(old[key])
            continue
        r = sim_piece(progs[0]["pid"], progs, plot_dir)
        r["key"] = key
        out.append(r)
        print("%-12s res %.2f  removed %5.1f%%  gouge %.3f cm3 (deep %.4f, max %.2f mm)  left %.3f cm3 (thick %.3f, "
              "max %.2f mm)  rapid hits %d  %s min" % (key, r["res_mm"], r["removed_pct"], r["gouge_cm3"],
                                                       r["gouge_deep_cm3"], r["gouge_max_mm"], r["left_cm3"],
                                                       r["left_thick_cm3"], r["left_max_mm"], len(r["rapid_hits"]),
                                                       "/".join("%.1f" % t for t in r["run_min"])))
    jp.write_text(json.dumps(dict(pieces=out), indent=1))


if __name__ == "__main__":
    main()
