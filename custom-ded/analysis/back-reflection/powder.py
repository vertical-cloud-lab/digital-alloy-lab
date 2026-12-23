"""A powder-covered work surface for the CuDED-1 back-reflection trace (issue 514): particle-resolved ray tracing.

What it models: the plate under the spot covered by blown powder before the pool forms (the "powder first" start),
from a sparse sprinkle up to a layer a few particles deep. Spheres of 45-150 um (log-normal, median 85 um: the DED cut;
69 % of the lab's C63000 lot falls in 45-150 um, lab-fit/feedstock.md) are dropped one at a time onto the plate in a
periodic square cell and kept at the lowest of several trial spots (ballistic deposition, as the LPBF study's
powder.py, after Boley et al. 2015, https://doi.org/10.1364/ao.54.002477). Each ray is followed through the particles
and the plate with Fresnel reflection at every hit (the particle and plate materials from materials.py) until it leaves
upward. Geometric optics only: the coherent backscatter peak (a wave effect, at most a factor of 2 on the multiply
scattered share within a few mrad of the reversed beam) is not in it; the README applies it as a factor.

Every value here is an estimate except the size cut.
"""
from __future__ import annotations

import math

import numpy as np

from head import Rays, norm, reflect
from surfaces import Work


def deposit(rng, coverage=None, mean_layers=None, cell=1.2, d_lo=0.045, d_hi=0.150, d50=0.085, sig=0.33,
            tries=8, max_n=6000):
    """Spheres (center xyz, radius) dropped onto z = 0 in a periodic cell of side `cell` (mm). Stops when their
    projected footprint covers `coverage` of the plate, or when the layer's mean top reaches mean_layers x d50."""
    cs, rs = [], []
    g = 160
    gx = (np.arange(g) + 0.5) * cell / g - cell / 2
    GX, GY = np.meshgrid(gx, gx)
    covered = np.zeros(GX.shape, bool)
    top = np.zeros(GX.shape)
    while len(cs) < max_n:
        d = float(np.clip(rng.lognormal(math.log(d50), sig), d_lo, d_hi))
        r = d / 2
        best = None
        for _ in range(tries):
            x, y = rng.uniform(-cell / 2, cell / 2, 2)
            z = r
            if cs:
                C = np.asarray(cs)
                R = np.asarray(rs)
                dx = (C[:, 0] - x + cell / 2) % cell - cell / 2
                dy = (C[:, 1] - y + cell / 2) % cell - cell / 2
                lat = np.hypot(dx, dy)
                touch = lat < R + r
                if touch.any():
                    z = max(z, float((C[touch, 2] + np.sqrt((R[touch] + r) ** 2 - lat[touch] ** 2)).max()))
            if best is None or z < best[2]:
                best = (x, y, z)
        cs.append(best)
        rs.append(r)
        x, y, z = best
        ddx = (GX - x + cell / 2) % cell - cell / 2
        ddy = (GY - y + cell / 2) % cell - cell / 2
        inside = ddx ** 2 + ddy ** 2 < r * r
        covered |= inside
        top = np.where(inside, np.maximum(top, z + np.sqrt(np.maximum(r * r - ddx ** 2 - ddy ** 2, 0))), top)
        if coverage is not None and covered.mean() >= coverage:
            break
        if mean_layers is not None and top.mean() >= mean_layers * d50:
            break
    return np.asarray(cs), np.asarray(rs), float(covered.mean()), float(top.mean())


class PowderLayer(Work):
    """Powder on a flat plate, periodic in x and y. intersect() returns the distance to the layer's top plane;
    reflect() follows each ray through the layer and returns it where it leaves the top plane going up."""

    def __init__(self, mat_particle, mat_plate, coverage=None, mean_layers=None, cell=1.2, seed=11, **kw):
        super().__init__(**kw)
        rng = np.random.default_rng(seed)
        C, R, cov, mtop = deposit(rng, coverage=coverage, mean_layers=mean_layers, cell=cell)
        self.cell = cell
        self.coverage, self.mean_top = cov, mtop
        self.n_part = len(R)
        # periodic images of spheres near the edges
        reps = []
        rmax = R.max()
        for ox in (-cell, 0.0, cell):
            for oy in (-cell, 0.0, cell):
                Cs = C + np.array([ox, oy, 0.0])
                near = (np.abs(Cs[:, 0]) < cell / 2 + 2 * rmax) & (np.abs(Cs[:, 1]) < cell / 2 + 2 * rmax)
                reps.append((Cs[near], R[near]))
        self.C = np.concatenate([a for a, _ in reps])
        self.R = np.concatenate([b for _, b in reps])
        self.ztop = float((C[:, 2] + R).max()) + 1e-6
        self.mats = [mat_particle, mat_plate]
        self.name = f"powder cov {cov:.2f} mean top {mtop * 1e3:.0f} um ({self.n_part} particles)"

    def _t(self, ps, ds):
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (self.ztop - ps[:, 2]) / ds[:, 2]
        ok = (ps[:, 2] > self.ztop - 1e-9) & (ds[:, 2] < 0) & np.isfinite(t)
        return np.where(ok, np.maximum(t, 0.0), np.inf)

    def _first_hit(self, pw, d, chunk=4000):
        """Nearest sphere or plate hit for rays at wrapped positions pw. Returns t, kind (0 sphere, 1 plate, -1 none),
        sphere index."""
        n = len(pw)
        tbest = np.full(n, np.inf)
        jbest = np.full(n, -1)
        for a in range(0, n, chunk):
            p = pw[a:a + chunk]
            dd = d[a:a + chunk]
            oc = p[:, None, :] - self.C[None, :, :]
            b = np.einsum("ijk,ik->ij", oc, dd)
            c = np.einsum("ijk,ijk->ij", oc, oc) - self.R[None, :] ** 2
            disc = b * b - c
            sq = np.sqrt(np.maximum(disc, 0.0))
            t = -b - sq
            t = np.where((disc > 0) & (t > 1e-7), t, np.inf)
            j = np.argmin(t, axis=1)
            tb = t[np.arange(len(p)), j]
            tbest[a:a + chunk] = tb
            jbest[a:a + chunk] = np.where(np.isfinite(tb), j, -1)
        with np.errstate(divide="ignore", invalid="ignore"):
            tp = -pw[:, 2] / d[:, 2]
        tp = np.where((d[:, 2] < 0) & (tp > 1e-7), tp, np.inf)
        kind = np.where(tbest < tp, 0, np.where(np.isfinite(tp), 1, -1))
        t = np.minimum(tbest, tp)
        return t, kind, jbest

    def reflect(self, q, d, w, tally, key="work_abs"):
        ps, ds = self.to_s(q), self.to_s(d)
        L = self.cell
        p = ps.copy()
        dcur = ds.copy()
        wcur = w.copy()
        alive = np.ones(len(w), bool)
        out_p, out_d, out_w = [], [], []
        for _ in range(400):           # passes: hits, side wraps and exits (40 was too few once wraps counted;
                                       # fix of 2026-12-18, from the second code review)
            idx = np.nonzero(alive)[0]
            if len(idx) == 0:
                break
            pc, dc = p[idx], dcur[idx]
            shift = np.zeros_like(pc)
            shift[:, :2] = np.floor((pc[:, :2] + L / 2) / L) * L
            pw = pc - shift
            t, kind, j = self._first_hit(pw, dc)
            # rays that leave the cell sideways before any hit: move them to the edge and wrap (next pass)
            with np.errstate(divide="ignore", invalid="ignore"):
                tx = np.where(dc[:, 0] > 0, (L / 2 - pw[:, 0]) / dc[:, 0], np.where(dc[:, 0] < 0, (-L / 2 - pw[:, 0]) / dc[:, 0], np.inf))
                ty = np.where(dc[:, 1] > 0, (L / 2 - pw[:, 1]) / dc[:, 1], np.where(dc[:, 1] < 0, (-L / 2 - pw[:, 1]) / dc[:, 1], np.inf))
                tz = np.where(dc[:, 2] > 0, (self.ztop - pw[:, 2]) / dc[:, 2], np.inf)
            tedge = np.minimum(tx, ty)
            # leaving through the top
            up = (tz < t) & (tz <= tedge)
            if up.any():
                ii = idx[up]
                qq = pc[up] + tz[up, None] * dc[up]
                out_p.append(qq)
                out_d.append(dc[up])
                out_w.append(wcur[ii])
                alive[ii] = False
            side = (~up) & (tedge < t)
            if side.any():
                ii = idx[side]
                p[ii] = pc[side] + (tedge[side] + 1e-7)[:, None] * dc[side]
            hit = (~up) & (~side) & (kind >= 0)
            if hit.any():
                ii = idx[hit]
                qq = pw[hit] + t[hit, None] * dc[hit]
                nrm = np.tile([0.0, 0.0, 1.0], (int(hit.sum()), 1))
                sph = kind[hit] == 0
                nrm[sph] = norm(qq[sph] - self.C[j[hit][sph]])
                cosi = np.abs(np.sum(dc[hit] * nrm, axis=1))
                Rr = np.where(sph, self.mats[0].R(cosi), self.mats[1].R(cosi))
                tally.add(key, wcur[ii] * (1 - Rr))
                wcur[ii] = wcur[ii] * Rr
                dcur[ii] = reflect(dc[hit], nrm)
                p[ii] = qq + shift[hit] + 1e-7 * nrm
            lost = (~up) & (~side) & (kind < 0)
            if lost.any():
                tally.add(key, wcur[idx[lost]])
                alive[idx[lost]] = False
            small = alive & (wcur < 1e-9)
            tally.add(key, wcur[small])
            alive &= ~small
        if alive.any():
            tally.add("unresolved", wcur[alive])
        if not out_w:
            return Rays(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0))
        P = np.concatenate(out_p)
        D = np.concatenate(out_d)
        W = np.concatenate(out_w)
        return Rays(self.to_h(P), self.to_h(D), W)
