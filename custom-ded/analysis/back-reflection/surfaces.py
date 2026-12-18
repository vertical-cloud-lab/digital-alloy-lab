"""Work surfaces for the CuDED-1 back-reflection trace (issue 514).

Each surface lives in its own frame (z normal to the plate, x along the scan) and is turned into the head frame by
the head tilt: the plate's normal leans `tilt_deg` from the beam axis, and `azim_deg` is the angle between the scan
direction (x) and the axis the head tilts about. azim 0: the head leans across the track (tilted about the track
direction); azim 90: it leans along the track. The tilt turns about the beam spot, so the spot stays put.

Surfaces (every shape and roughness value is an estimate; see the README for the ranges run):
  Plane     flat plate: polished (specular), or rough with a facet model (RMS slope sigma; grit-blasted 0.3-0.5 rad,
            machined or ground 0.03-0.15 rad, as the LPBF study's surfaces.py), with a specular share
            exp(-(4 pi Rq cos(theta) / lambda)^2) (Bennett and Porteus 1961, https://doi.org/10.1364/JOSA.51.000123).
  Cap       a melt pool as a spherical cap (convex dome, or a concave dish when Rc < 0) on a flat plate.
  Bead      a blown-powder track: a pool whose surface rises from the plate at its front edge to the bead height h at
            its tail, with a parabolic cross-section of width w; on a plate, on top of a thin wall (no plate beside
            it), or beside the previous track of a pad (hatch spacing s).
Materials come from materials.py; Fresnel reflectance at the local angle.
"""
from __future__ import annotations

import math

import numpy as np

from head import Rays, norm, reflect, t_sphere

TMIN = 1e-6


def rot(tilt_deg, azim_deg):
    a, s = math.radians(tilt_deg), math.radians(azim_deg)
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Rz = np.array([[math.cos(s), -math.sin(s), 0], [math.sin(s), math.cos(s), 0], [0, 0, 1]])
    return Rx @ Rz


class Work:
    """Base class: frame handling, Fresnel reflection, optional facet roughness."""

    name = "work"

    def __init__(self, tilt_deg=0.0, azim_deg=0.0):
        self.tilt, self.azim = tilt_deg, azim_deg
        self.Rm = rot(tilt_deg, azim_deg)
        self.rng = np.random.default_rng(0)

    def to_s(self, v):
        return v @ self.Rm

    def to_h(self, v):
        return v @ self.Rm.T

    # subclasses: _t(ps, ds) -> t ; _local(qs) -> (normal_s, material list index array, sigma array, rq array)
    def intersect(self, p, d, skip_self=False):
        return self._t(self.to_s(p), self.to_s(d))

    def reflect(self, q, d, w, tally, key="work_abs"):
        qs, ds = self.to_s(q), self.to_s(d)
        nrm, mid, sig, rq = self._local(qs)
        n = len(w)
        wout = w.copy()
        dout = np.empty_like(ds)
        cos0 = np.abs(np.sum(ds * nrm, axis=1))
        # specular share of a slightly rough surface
        spec = np.ones(n, bool)
        if np.any(rq > 0):
            p_spec = np.exp(-(4 * math.pi * rq * cos0 / 1.080e-3) ** 2)
            spec = self.rng.random(n) < p_spec
        facet = (~spec) | (sig > 0) & (rq == 0)
        nf = nrm.copy()
        if facet.any():
            nf[facet] = self._facets(ds[facet], nrm[facet], np.maximum(sig[facet], 1e-6))
        cos_i = np.abs(np.sum(ds * nf, axis=1))
        R = np.empty(n)
        for i, mat in enumerate(self.mats):
            m = mid == i
            if m.any():
                R[m] = mat.R(cos_i[m])
        tally.add(key, wout * (1 - R))
        wout = wout * R
        dout = reflect(ds, nf)
        # a facet ray sent into the mean surface scatters again (multiple scattering, at most 4 more bounces)
        for _ in range(4):
            down = np.sum(dout * nrm, axis=1) < 0
            if not down.any():
                break
            nf2 = self._facets(dout[down], nrm[down], np.maximum(sig[down], 1e-6))
            c2 = np.abs(np.sum(dout[down] * nf2, axis=1))
            R2 = np.empty(int(down.sum()))
            for i, mat in enumerate(self.mats):
                m = mid[down] == i
                if m.any():
                    R2[m] = mat.R(c2[m])
            tally.add(key, wout[down] * (1 - R2))
            wout[down] = wout[down] * R2
            dout[down] = reflect(dout[down], nf2)
        down = np.sum(dout * nrm, axis=1) < 0
        if down.any():
            tally.add(key, wout[down])
            wout[down] = 0.0
        keep = wout > 0
        qh = q[keep] + 1e-7 * self.to_h(nrm[keep])
        return Rays(qh, self.to_h(dout[keep]), wout[keep])

    def _facets(self, ds, n0, sig):
        """Facet normals about n0 with Gaussian slopes (total RMS slope sig), chosen in proportion to the area each
        presents to the ray. Slopes drawn from the Gaussian are already weighted by their area on the mean plane, so a
        facet m is kept with probability proportional to max(-d.m, 0) / (m.n0), the area it shows the ray per unit
        of mean plane, which is cos(theta_i) plus sin(theta_i) times the slope along the ray's tangential direction
        (rejection sampling, redrawn until kept). Fix of 2026-12-18, from the second code review: the weight was
        max(-d.m, 0), which under-weights steep facets by m.n0, and a ray not kept in 6 tries fell back to n0, a
        specular reflection that re-formed a rippled cat's eye."""
        k = len(ds)
        out = n0.copy()
        todo = np.ones(k, bool)
        # local tangent frame
        t1 = np.cross(n0, np.array([0.0, 1.0, 0.0]))
        bad = np.linalg.norm(t1, axis=1) < 1e-6
        t1[bad] = np.cross(n0[bad], np.array([1.0, 0.0, 0.0]))
        t1 = norm(t1)
        t2 = np.cross(n0, t1)
        cos_i = np.clip(-np.sum(ds * n0, axis=1), 0.0, 1.0)
        sin_i = np.sqrt(1.0 - cos_i ** 2)
        bound = cos_i + sin_i * 4.5 * sig / math.sqrt(2.0) + 1e-9     # the weight's bound, out to 4.5 sigma
        for _ in range(400):
            idx = np.nonzero(todo)[0]
            if len(idx) == 0:
                break
            s = sig[idx] / math.sqrt(2.0)
            sx, sy = self.rng.normal(0, 1, len(idx)) * s, self.rng.normal(0, 1, len(idx)) * s
            nf = norm(n0[idx] - sx[:, None] * t1[idx] - sy[:, None] * t2[idx])
            weight = np.maximum(-np.sum(ds[idx] * nf, axis=1), 0.0) / np.sum(nf * n0[idx], axis=1)
            accept = self.rng.random(len(idx)) * bound[idx] < weight
            out[idx[accept]] = nf[accept]
            todo[idx[accept]] = False
        return out


class Plane(Work):
    """A flat plate (z = 0 in its frame)."""

    def __init__(self, mat, sigma=0.0, rq=0.0, **kw):
        super().__init__(**kw)
        self.mats = [mat]
        self.sigma, self.rq = sigma, rq
        self.name = f"plane {mat.name}" + (f", slope {sigma:g}" if sigma else "")

    def _t(self, ps, ds):
        with np.errstate(divide="ignore", invalid="ignore"):
            t = -ps[:, 2] / ds[:, 2]
        return np.where((t > TMIN) & np.isfinite(t), t, np.inf)

    def _local(self, qs):
        n = len(qs)
        return (np.tile([0.0, 0.0, 1.0], (n, 1)), np.zeros(n, int), np.full(n, self.sigma), np.full(n, self.rq))


class Cap(Work):
    """A melt pool as a spherical cap of base width w on a flat plate. Rc > 0: convex dome; Rc < 0: concave dish;
    Rc = inf: a flat pool (the plate's level, pool material inside r < w/2)."""

    def __init__(self, Rc, w, mat_pool, mat_sub, sub_sigma=0.0, x0=0.0, y0=0.0, pool_sigma=0.0, **kw):
        super().__init__(**kw)
        self.Rc, self.w = Rc, w
        self.mats = [mat_pool, mat_sub]
        self.sub_sigma = sub_sigma
        self.pool_sigma = pool_sigma       # ripple on the pool: RMS facet slope, rad (run_ripple.py); 0 = smooth
        self.x0, self.y0 = x0, y0          # pool center offset from the beam axis, in the plate frame
        a = w / 2
        if math.isfinite(Rc):
            R = abs(Rc)
            if R < a:
                raise ValueError("cap radius below half its width")
            self.sag = R - math.sqrt(R * R - a * a)
            self.cz = (self.sag - R) if Rc > 0 else (R - self.sag)
        self.name = f"cap Rc {Rc:g} w {w:g}"

    def _t(self, ps, ds):
        p = ps.copy()
        p[:, 0] -= self.x0
        p[:, 1] -= self.y0
        a = self.w / 2
        with np.errstate(divide="ignore", invalid="ignore"):
            tp = -p[:, 2] / ds[:, 2]
        qp = p + np.where(np.isfinite(tp), tp, 0)[:, None] * ds
        rp = np.hypot(qp[:, 0], qp[:, 1])
        if not math.isfinite(self.Rc):
            return np.where((tp > TMIN) & np.isfinite(tp), tp, np.inf)
        tp = np.where((tp > TMIN) & np.isfinite(tp) & (rp >= a), tp, np.inf)
        R = abs(self.Rc)
        ts = t_sphere(p, ds, self.cz, R, "upper" if self.Rc > 0 else "lower")
        qs = p + np.where(np.isfinite(ts), ts, 0)[:, None] * ds
        rs = np.hypot(qs[:, 0], qs[:, 1])
        ts = np.where(np.isfinite(ts) & (ts > TMIN) & (rs <= a), ts, np.inf)
        return np.minimum(tp, ts)

    def _local(self, qs):
        q = qs.copy()
        q[:, 0] -= self.x0
        q[:, 1] -= self.y0
        n = len(q)
        r = np.hypot(q[:, 0], q[:, 1])
        inpool = r < self.w / 2
        nrm = np.tile([0.0, 0.0, 1.0], (n, 1))
        if math.isfinite(self.Rc):
            c = np.array([0.0, 0.0, self.cz])
            v = q[inpool] - c
            nn = norm(v) if self.Rc > 0 else norm(-v)
            nrm[inpool] = nn
        mid = np.where(inpool, 0, 1)
        sig = np.where(inpool, self.pool_sigma, self.sub_sigma)
        return nrm, mid, sig, np.zeros(n)


class HeightField(Work):
    """z = S(x, y) in the plate frame, intersected by safe-step marching then Newton (slopes bounded by Lmax)."""

    zmax = 1.0
    zmin = 0.0
    Lmax = 3.0

    def _t(self, ps, ds):
        n = len(ps)
        t = np.zeros(n)
        hit = np.zeros(n, bool)
        alive = np.ones(n, bool)
        # start at the bounding plane for rays above it and descending
        above = (ps[:, 2] > self.zmax) & (ds[:, 2] < 0)
        t[above] = (self.zmax - ps[above, 2]) / ds[above, 2]
        alive &= ~((ps[:, 2] > self.zmax) & (ds[:, 2] >= 0))
        t += TMIN * 10
        dxy = np.hypot(ds[:, 0], ds[:, 1])
        rate = -ds[:, 2] + self.Lmax * dxy          # fastest the gap can shrink per unit t
        alive &= rate > 0
        for _ in range(600):
            idx = np.nonzero(alive & ~hit)[0]
            if len(idx) == 0:
                break
            q = ps[idx] + t[idx, None] * ds[idx]
            f = q[:, 2] - self.S(q[:, 0], q[:, 1])
            gone = ((q[:, 2] > self.zmax + 1e-9) & (ds[idx, 2] >= 0)) | (q[:, 2] < self.zmin - 1.0)
            alive[idx[gone]] = False
            # A hit only where the ray is closing on the surface (df/dt < 0), or is already under it. A ray that has
            # just left the surface at a grazing angle stays inside the tolerance for a step or two, and without this
            # test it would hit the point it left (fix of 2026-12-17).
            gx, gy = self.grad(q[:, 0], q[:, 1])
            closing = (ds[idx, 2] - gx * ds[idx, 0] - gy * ds[idx, 1]) < 0
            done = (((f < 2e-6) & closing) | (f < -2e-5)) & ~gone
            hit[idx[done]] = True
            step = np.where(done | gone, 0.0, np.maximum(f, 0) / rate[idx])
            t[idx] += np.maximum(step, 2e-5)
        # polish with Newton on the hits
        idx = np.nonzero(hit)[0]
        for _ in range(4):
            q = ps[idx] + t[idx, None] * ds[idx]
            f = q[:, 2] - self.S(q[:, 0], q[:, 1])
            gx, gy = self.grad(q[:, 0], q[:, 1])
            fp = ds[idx, 2] - gx * ds[idx, 0] - gy * ds[idx, 1]
            ok = np.abs(fp) > 1e-6
            t[idx[ok]] -= f[ok] / fp[ok]
        out = np.where(hit & (t > TMIN), t, np.inf)
        return out

    def _normal_s(self, qs):
        gx, gy = self.grad(qs[:, 0], qs[:, 1])
        return norm(np.stack([-gx, -gy, np.ones(len(qs))], axis=1))


def smoothstep(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3 - 2 * u)


def dsmoothstep(u):
    inside = (u > 0) & (u < 1)
    return np.where(inside, 6 * u * (1 - u), 0.0)


class Bead(HeightField):
    """A blown-powder track (scan along +x in the plate frame), beam axis through the origin.

    The pool runs from its front edge at x = xf (ahead of the beam) back to xf - Lp. Its surface rises from the
    plate (or the previous layer) at the front edge to the bead height h at x = xf - Lr, with a smoothstep profile, and
    keeps a parabolic cross-section of width w: z = H(x) (1 - (2y/w)^2). Behind the pool the bead is solid.
    mode 'plate': a single track on a flat plate (plate at z = 0 around it).
    mode 'wall' : the track tops a thin wall of the same width; the previous layer's top is the same parabola, so
                  the new layer sits on z = -h (2y/w)^2 and the wall's sides drop away (no plate beside it).
    mode 'pad'  : a second track beside the previous one, at hatch spacing s (previous track centered at y = -s,
                  solid, full height h).
    """

    def __init__(self, w=2.0, h=0.5, xf=0.9, Lr=2.0, Lp=3.0, mode="plate", hatch=1.2, mat_pool=None,
                 mat_solid=None, mat_sub=None, sub_sigma=0.0, pool_sigma=0.0, solid_sigma=0.0, **kw):
        super().__init__(**kw)
        self.wb, self.h, self.xf, self.Lr, self.Lp = w, h, xf, Lr, Lp
        self.mode, self.hatch = mode, hatch
        self.mats = [mat_pool, mat_solid, mat_sub if mat_sub is not None else mat_solid]
        self.sub_sigma = sub_sigma
        # ripple: RMS facet slope (rad) on the liquid pool and on the solid bead behind it (run_ripple.py); 0 = smooth
        self.pool_sigma, self.solid_sigma = pool_sigma, solid_sigma
        self.zmax = h + 1e-6
        self.zmin = -h - 0.01 if mode == "wall" else 0.0
        # bound on |grad S| for the safe-step march: on a wall the new layer's parabola sits on the old one's, so the
        # cross slopes add (8 h / w at the edge); elsewhere 4 h / w. Plus the rise's 1.5 h / Lr (fix of 2026-12-17).
        self.Lmax = (8 if mode == "wall" else 4) * h / w + 1.6 * h / Lr + 0.05
        self.name = f"bead {mode} w {w:g} h {h:g} Lr {Lr:g}"

    def H(self, x):
        return self.h * smoothstep((self.xf - x) / self.Lr)

    def dH(self, x):
        return -self.h * dsmoothstep((self.xf - x) / self.Lr) / self.Lr

    def _prof(self, y, w):
        return np.clip(1 - (2 * y / w) ** 2, 0, None)

    def S(self, x, y):
        w = self.wb
        new = self.H(x) * self._prof(y, w)
        if self.mode == "plate":
            return new
        if self.mode == "wall":
            base = -self.h * (2 * y / w) ** 2
            inside = np.abs(y) <= w / 2
            return np.where(inside, base + new, -50.0)
        prev = self.h * self._prof(y + self.hatch, w)
        return np.maximum(new, prev)

    def grad(self, x, y):
        w = self.wb
        P = self._prof(y, w)
        inside = np.abs(y) < w / 2
        gx = self.dH(x) * P
        gy = np.where(inside, self.H(x) * (-8 * y / w ** 2), 0.0)
        if self.mode == "plate":
            return gx, gy
        if self.mode == "wall":
            gyb = np.where(inside, -self.h * 8 * y / w ** 2, 0.0)
            return np.where(inside, gx, 0.0), np.where(inside, gy + gyb, 0.0)
        new = self.H(x) * P
        prev = self.h * self._prof(y + self.hatch, w)
        inside_p = np.abs(y + self.hatch) < w / 2
        gyp = np.where(inside_p, self.h * (-8 * (y + self.hatch) / w ** 2), 0.0)
        use_prev = prev > new
        return np.where(use_prev, 0.0, gx), np.where(use_prev, gyp, gy)

    def _local(self, qs):
        n = len(qs)
        nrm = self._normal_s(qs)
        x, y = qs[:, 0], qs[:, 1]
        new = self.H(x) * self._prof(y, self.wb)
        # on the new layer wherever it has height (fix of 2026-12-18, from the second code review: a test on z > 0
        # labeled the pool's sides solid in wall mode, where the new layer sits on the old one's parabola, below 0)
        on_new = (np.abs(y) < self.wb / 2) & (new > 1e-6)
        if self.mode == "pad":
            prev = self.h * self._prof(y + self.hatch, self.wb)
            on_new &= new >= prev - 1e-9
        if self.mode == "plate":
            on_new &= new > 1e-6
        in_pool = on_new & (x <= self.xf) & (x >= self.xf - self.Lp)
        mid = np.where(in_pool, 0, np.where(on_new | (self.mode != "plate"), 1, 2))
        if self.mode == "pad":
            mid = np.where(in_pool, 0, 1)
        sig = np.where(mid == 2, self.sub_sigma, np.where(mid == 0, self.pool_sigma, self.solid_sigma))
        return nrm, mid, sig, np.zeros(n)
