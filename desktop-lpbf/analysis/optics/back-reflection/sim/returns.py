"""Watts returned into the fiber and onto everything on the way, for each surface, over the scan field (issue 451).

Combines beamline.py (where each field point's chief ray comes from, and where a ray leaving the plate in any direction
ends up) with surfaces.py (how much of the reflected light goes in which direction, and how much couples into the core).

Per field point (x, y) and configuration (k, offset, galvo, plate tilt, head tilt, plate height):
  - alpha = the angle between the specular direction and the reversed incident chief ray, from the traced chief ray;
  - into the core: P_refl x T_up x eta(alpha) (eta from surfaces.core_map, averaged over surface realizations);
  - every other bin: rays drawn from the far field about the specular direction, traced back through the stack, the
    lens, both mirrors, the input stack and the collimator (beamline.trace_return). The fiber bin minus the core is
    the cladding.
P_refl = P x T_lens x T_stack x R (the light reflected at the plate). T_lens 0.98 a pass (first study's estimate;
LINOS: T > 96 %). T_stack from the faces' coatings.
"""
from __future__ import annotations

import math

import numpy as np

import beamline as B
import surfaces as S

P_LASER = 400.0
T_LENS = 0.98

# T3 plate and blanks in the machine frame (cad/ft_model.py T3: plate 112 x 51 at (0, 8.5), blanks 104 x 13)
PLATE = (-56.0, 56.0, -17.0, 34.0)
BLANKS = ((-52.0, 52.0, -14.0, -1.0), (-52.0, 52.0, 2.0, 15.0), (-52.0, 52.0, 18.0, 31.0))


def stack_T(cfg: B.Config):
    return (1 - cfg.slide_R) ** 2 * (1 - cfg.win_R) ** 2


def plate_grid(step=2.0, rect=PLATE):
    xs = np.arange(rect[0], rect[1] + 1e-9, step)
    ys = np.arange(rect[2], rect[3] + 1e-9, step)
    X, Y = np.meshgrid(xs, ys)
    return xs, ys, np.c_[X.ravel(), Y.ravel()]


def in_blanks(xy):
    m = np.zeros(len(xy), bool)
    for x0, x1, y0, y1 in BLANKS:
        m |= (xy[:, 0] >= x0) & (xy[:, 0] <= x1) & (xy[:, 1] >= y0) & (xy[:, 1] <= y1)
    return m


def _rot(v, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    v = np.asarray(v, float)
    return np.stack([c * v[..., 0] - s * v[..., 1], s * v[..., 0] + c * v[..., 1]], -1)


def geometry(cfg: B.Config, xy):
    """Chief ray and specular direction at each bed point, in the machine frame. For offset_galvo 'x' the head is
    turned 90 deg about the lens axis: each point is traced in the head's frame and the results turned back.
    Returns u (chief-ray lean, 2-vectors), alpha (2-vectors), the specular direction, galvo angles."""
    ax = np.array(cfg.axis)
    rel = np.asarray(xy, float) - ax
    turn = 90.0 if cfg.offset_galvo == "x" else 0.0
    rel_h = _rot(rel, -turn)
    tau = np.array(cfg.plate_tilt) + np.array(cfg.head_tilt)
    tau_h = _rot(tau, -turn)
    ca = B.chief_angles(cfg.with_(plate_tilt=(0.0, 0.0), head_tilt=(0.0, 0.0)), rel_h + ax)
    d = ca["d"]
    n = B.unit(np.c_[np.full(len(d), tau_h[0]), np.full(len(d), tau_h[1]), np.ones(len(d))])
    dr = d - 2 * np.sum(d * n, 1, keepdims=True) * n
    alpha_h = (dr + d)[:, :2]                       # transverse deviation of the specular ray from the retro direction
    return dict(u=_rot(ca["u"], turn), alpha=_rot(alpha_h, turn), dr_h=dr, phi1=ca["phi1"], phi2=ca["phi2"],
                p_h=ca["p"], turn=turn)


class Surface:
    """A surface family: its far field and its core map, averaged over realizations (physical optics), or a diffuse
    reflector (powder)."""

    def __init__(self, name, R, make=None, n_real=1, diffuse=False, backscatter=(1.0, 2.0), note="", z_um=0.0,
                 grid=(1024, 0.5), seed=0):
        self.name, self.R, self.note, self.diffuse, self.backscatter = name, R, note, diffuse, backscatter
        self.z_um = z_um
        if diffuse:
            return
        g = S.Grid(*grid)
        rng = np.random.default_rng(seed)
        etas, Is, slopes = [], [], []
        for _ in range(n_real):
            h = make(g, rng)
            a, eta = S.core_map(g, h, z_um)
            b, I = S.far_field(g, h, z_um)
            etas.append(eta)
            Is.append(I)
            slopes.append(S.rms_slopes(g, h))
            self.h_example = h
        self.alpha_axis, self.beta_axis = a, b
        E = np.array(etas)
        self.eta = E.mean(0)
        self.eta_p99 = np.quantile(E, 0.99, axis=0) if n_real >= 8 else E.max(0)
        self.I = np.array(Is).mean(0)
        self.slopes = np.array(slopes).mean(0)
        bb = np.hypot(*np.meshgrid(b, b))
        self.spec_share = float(self.I[bb < 0.012].sum())      # within ~1.2 theta0 of specular

    def core_share(self, alpha, p99=False):
        """Share of the reflected power that couples into the core at deviation alpha (2-vectors)."""
        if self.diffuse:
            th0 = B.TH0
            lo, hi = self.backscatter
            # Lambertian: radiance R/pi into one mode's etendue pi th0^2 (first study, G) -> R th0^2 (x backscatter peak)
            return np.full(len(alpha), th0 ** 2 * (hi if p99 else lo))
        e = self.eta_p99 if p99 else self.eta
        return S.eta_at(self.alpha_axis, e, alpha[:, 0], alpha[:, 1])

    def sample(self, n, rng):
        if self.diffuse:
            return None
        return S.sample_dirs(self.beta_axis, self.I, n, rng)


def core_watts(cfg: B.Config, surf: Surface, xy, p99=False):
    geo = geometry(cfg, xy)
    T = stack_T(cfg)
    P_refl = P_LASER * T_LENS * T * surf.R
    return P_refl * T * T_LENS * surf.core_share(geo["alpha"], p99), geo


BIN_KEYS = ("stack", "tube", "lens_nose", "lens_inside", "head_missY", "head_missX", "entrance", "turret", "fold",
            "coll_housing", "fiber")


def bins_watts(cfg: B.Config, surf: Surface, xy, n_rays=800, seed=1, chunk=150):
    """Watts in each bin of beamline.BINS, on each mirror, in the core and the cladding, per bed point (MC)."""
    rng = np.random.default_rng(seed)
    xy = np.atleast_2d(xy)
    out = {k: np.zeros(len(xy)) for k in BIN_KEYS + ("on_Y", "on_X", "core", "cladding")}
    T = stack_T(cfg)
    P_refl = P_LASER * T_LENS * T * surf.R
    core, geo = core_watts(cfg, surf, xy)
    out["core"] = core
    ax = np.array(cfg.axis)
    for i0 in range(0, len(xy), chunk):
        sl = slice(i0, min(i0 + chunk, len(xy)))
        m = sl.stop - sl.start
        dr = geo["dr_h"][sl]
        p = geo["p_h"][sl]
        ok = np.ones(m * n_rays, bool)
        if surf.diffuse:
            # cosine-weighted directions about the plate normal (diffuse powder)
            dd = S.powder_dirs(m * n_rays, rng)
            d = dd
        else:
            off = surf.sample(m * n_rays, rng)
            base = np.repeat(dr, n_rays, 0)
            bx, by = base[:, 0] + off[:, 0], base[:, 1] + off[:, 1]
            # beyond grazing (|beta| >= 1; a fifth of the blasted plate's light, none of the others'): dropped and the
            # rest renormalized to R, as run_stray.scatter (before 2026-12-15 these rays were simply lost)
            ok = bx ** 2 + by ** 2 < 1
            d = B.unit(np.c_[bx, by, np.sqrt(np.clip(1 - bx ** 2 - by ** 2, 1e-9, 1))])
        pp = np.repeat(p, n_rays, 0)
        pp[:, 2] = 1e-3
        ph1 = np.repeat(geo["phi1"][sl], n_rays)
        ph2 = np.repeat(geo["phi2"][sl], n_rays)
        res = B.trace_return(cfg.with_(plate_tilt=(0.0, 0.0), head_tilt=(0.0, 0.0)), pp, d, ph1, ph2)
        idx0 = np.repeat(np.arange(m), n_rays)
        n_ok = np.bincount(idx0, ok.astype(float), minlength=m)
        w = np.where(ok, P_refl / np.maximum(n_ok[idx0], 1.0), 0.0)
        # glass transmission for rays that passed the stack; the lens's for those that entered it
        passed = res["bin"] >= 2
        w = np.where(passed, w * res["T"], w)
        w = np.where(res["bin"] >= 3, w * T_LENS, w)
        idx = np.repeat(np.arange(m), n_rays)
        for b, key in enumerate(BIN_KEYS):
            sel = res["bin"] == b
            out[key][sl] = np.bincount(idx[sel], w[sel], minlength=m)
        out["on_Y"][sl] = np.bincount(idx[res["on_Y"]], w[res["on_Y"]], minlength=m)
        out["on_X"][sl] = np.bincount(idx[res["on_X"]], w[res["on_X"]], minlength=m)
    out["cladding"] = np.maximum(out["fiber"] - out["core"], 0.0)
    return out


# ---------------------------------------------------------------------------------------------------------------
# Surface families (parameters: sources or estimates in NOTES)
# ---------------------------------------------------------------------------------------------------------------
def families(n_real=12, quick=False):
    nr = 4 if quick else n_real
    fam = {}
    fam["polished"] = Surface("polished (Rq 0.02 um)", 0.90, lambda g, r: S.gaussian_surface(g, 0.02, 5.0, 5.0, r), 1,
                              note="lapped and polished; R 0.90 as the fast track")
    fam["ground_x"] = Surface("surface-ground, lay along x (Rq 0.3 um)", 0.80,
                              lambda g, r: S.gaussian_surface(g, 0.30, 60.0, 6.0, r), nr,
                              note="grinding marks along x: slopes across them (y) ~0.07 rad (estimate)")
    fam["ground_y"] = Surface("surface-ground, lay along y (Rq 0.3 um)", 0.80,
                              lambda g, r: S.gaussian_surface(g, 0.30, 6.0, 60.0, r), nr,
                              note="grinding marks along y: slopes across them (x)")
    fam["milled_x"] = Surface("fly-cut or face-milled, marks along x (feed 0.15 mm, nose R 0.8 mm)", 0.80,
                              lambda g, r: S.tool_marks(g, 150.0, 800.0, 0.0, r.uniform(0, 150), 0.1, r, 3.0), nr,
                              note="parabolic cusps, peak-to-valley 3.5 um (Ra ~0.9 um), max slope 0.094 rad")
    fam["milled_y"] = Surface("fly-cut or face-milled, marks along y", 0.80,
                              lambda g, r: S.tool_marks(g, 150.0, 800.0, 90.0, r.uniform(0, 150), 0.1, r, 3.0), nr)
    fam["blasted"] = Surface("glass-bead blasted (Rq 2 um, lc 10 um)", 0.70,
                             lambda g, r: S.gaussian_surface(g, 2.0, 10.0, 10.0, r), nr,
                             note="RMS slope ~0.28 rad (estimate); total R 0.7 (estimate)")
    fam["powder"] = Surface("powder layer (diffuse)", 0.50, diffuse=True, backscatter=(1.0, 2.0),
                            note="AlSi10Mg powder 1 - A: 0.39-0.59 (Brandau 2022, Leis 2020); backscatter peak x1-2")
    return fam
