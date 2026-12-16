"""Reflection from the plate, the melt pool and the powder (issue 451, second pass).

Smooth and moderately rough surfaces (polished, ground, as-machined, bead-blasted plates, the conduction-mode melt pool)
use physical optics: the Kirchhoff (tangent-plane) approximation on a height map h(x, y) under the focused beam.
  - The reflected field at the plate is E_r = r E_in exp(i 2 k h), with E_in the incident Gaussian beam at the plate.
  - Into the fiber core: the reversed incident mode is the fiber's own mode (reciprocity), so the coupled share is
        eta(alpha) = |sum E_in^2 r exp(i 2 k h) exp(i k_eff alpha . x) dA|^2 / (sum |E_in|^2 dA)^2
    where alpha is the angle between the reflected chief ray and the reversed incident one, 2 (u + tau) for a field
    point whose chief ray leans u and a plate whose normal leans tau. One FFT of E_in^2 exp(i 2 k h) gives eta for every
    alpha at once. For a flat plate it is return_model.overlap: exp(-(alpha / theta0)^2), and 1 / (1 + (z / z_R)^2)
    with defocus.
  - Everywhere else (cladding, collimator, mirrors, head, stack): the far field |FFT(E_r)|^2 gives the reflected
    power against direction. Its shape about the specular direction barely changes with the angle of incidence at
    these angles (Harvey-Shack), so ray directions for the return trace are the specular direction plus offsets drawn
    from it.
  - Convention: the beam's envelope and its far-field half-angle use M2 lam (the first study's, conservative: the
    beam itself is taken as the fiber's mode); the surface's phase 2 k h uses the true lam.
The keyhole (steep walls, several reflections) is a geometric ray trace (keyhole_rays); the powder bed is a diffuse
reflector with a measured total reflectance and a backscatter peak (powder_rays).
"""
from __future__ import annotations

import math

import numpy as np

LAM_UM = 1.07
M2 = 1.1
LAM_EFF_UM = M2 * LAM_UM
W0_UM = 4 * M2 * LAM_UM * 254.4e3 / (math.pi * 5.0e3) / 2           # 38.1 um
ZR_UM = math.pi * W0_UM ** 2 / LAM_EFF_UM                           # 3,880 um


class Grid:
    def __init__(self, n=1024, dx=0.5):
        self.n, self.dx = n, dx
        x = (np.arange(n) - n // 2) * dx
        self.X, self.Y = np.meshgrid(x, x)
        f = np.fft.fftshift(np.fft.fftfreq(n, dx))                 # cycles per um
        self.f = f
        self.FX, self.FY = np.meshgrid(f, f)


def beam(g: Grid, z_um=0.0):
    """Incident Gaussian beam at z above its focus (converging as it comes down), unit power."""
    w = W0_UM * math.sqrt(1 + (z_um / ZR_UM) ** 2)
    r2 = g.X ** 2 + g.Y ** 2
    k = 2 * math.pi / LAM_EFF_UM
    phase = 0.0 if z_um == 0 else -k * r2 / (2 * (z_um + ZR_UM ** 2 / z_um))   # converging above focus
    E = np.exp(-r2 / w ** 2 + 1j * phase)
    return E / math.sqrt(np.sum(np.abs(E) ** 2) * g.dx ** 2)


def reflect_field(g: Grid, h_um, z_um=0.0, r=1.0):
    # The surface's phase uses the same effective wavelength as the beam (M^2 lam, the first study's convention: the
    # beam treated as one mode), so that a facet of slope s sends light to 2 s exactly and a curved surface focuses
    # as the first study's formula has it. With the true wavelength the angles from slopes come out M^2 too large.
    # The cost: phase-only (sub-wavelength) roughness scatters a little less (exp(-(4 pi sigma / lam)^2) with
    # lam 1.18 instead of 1.07 um), which only touches the polished plate's haze.
    # Sign: a surface higher by h shortens the round trip by 2 h, so the reflected field carries exp(-2 i k h); a
    # facet rising toward +y (normal leaning to -y) then sends the light toward -y, as it must (check_signs). Until
    # 2026-12-15 20:10 UTC this read exp(+2 i k h), which mirrored far_field (beta -> -beta): harmless for the
    # symmetric surfaces, but it swapped a lagging melt pool's scan direction in run_cladding.py and run_stray.py.
    k = 2 * math.pi / LAM_EFF_UM
    return beam(g, z_um) * r * np.exp(-2j * k * h_um)


def core_map(g: Grid, h_um, z_um=0.0):
    """eta(alpha) on the grid of alpha = lam_eff f (rad): |FFT(E_in^2 exp(i 2 k h))|^2, normalized to 1 for a flat
    surface at focus. Returns (alpha axis, eta 2D)."""
    k = 2 * math.pi / LAM_EFF_UM                                   # see reflect_field
    E = beam(g, z_um)
    gg = E ** 2 * np.exp(2j * k * h_um)
    G = np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(gg))) * g.dx ** 2
    return LAM_EFF_UM * g.f, np.abs(G) ** 2


def far_field(g: Grid, h_um, z_um=0.0):
    """Reflected power per grid cell against direction offset beta = lam_eff f (rad, direction cosines), summing to 1
    (r = 1)."""
    Er = reflect_field(g, h_um, z_um)
    A = np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(Er)))
    I = np.abs(A) ** 2
    return LAM_EFF_UM * g.f, I / I.sum()


def check_signs(s=0.02):
    """A plane rising toward +y with slope s: its reflection leaves toward -y (far_field peaks at beta_y = -2 s), and
    it returns the light into the core when the level plate's specular ray sits 2 s on the +y side of the retro
    direction (core_map peaks at alpha_y = +2 s, the convention of returns.geometry's alpha)."""
    g = Grid(1024, 0.5)
    h = s * g.Y
    b, I = far_field(g, h)
    j, i = np.unravel_index(np.argmax(I), I.shape)
    a, eta = core_map(g, h)
    jj, ii = np.unravel_index(np.argmax(eta), eta.shape)
    ok = abs(b[j] + 2 * s) < 3 * (b[1] - b[0]) and abs(a[jj] - 2 * s) < 3 * (a[1] - a[0]) and abs(b[i]) < 1e-9 + (b[1] - b[0])
    return dict(far_field_peak_beta_y=float(b[j]), core_map_peak_alpha_y=float(a[jj]), ok=bool(ok))


def eta_at(alpha_axis, eta, ax, ay):
    """Bilinear lookup of eta at alpha = (ax, ay) (arrays), on the grid from core_map."""
    a = alpha_axis
    da = a[1] - a[0]
    fx = (np.asarray(ax) - a[0]) / da
    fy = (np.asarray(ay) - a[0]) / da
    i0 = np.clip(np.floor(fx).astype(int), 0, len(a) - 2)
    j0 = np.clip(np.floor(fy).astype(int), 0, len(a) - 2)
    tx = np.clip(fx - i0, 0, 1)
    ty = np.clip(fy - j0, 0, 1)
    L = np.log(np.maximum(eta, 1e-300))                               # log-linear: the tails are Gaussian-like
    v = np.exp(L[j0, i0] * (1 - tx) * (1 - ty) + L[j0, i0 + 1] * tx * (1 - ty) + L[j0 + 1, i0] * (1 - tx) * ty
               + L[j0 + 1, i0 + 1] * tx * ty)
    out = np.where((fx < 0) | (fy < 0) | (fx > len(a) - 1) | (fy > len(a) - 1), 0.0, v)
    return out


def sample_dirs(beta_axis, I, n, rng):
    """Draw n direction offsets (bx, by) from the far-field cells (uniform within a cell)."""
    p = I.ravel() / I.sum()
    idx = rng.choice(p.size, size=n, p=p)
    j, i = np.unravel_index(idx, I.shape)
    db = beta_axis[1] - beta_axis[0]
    return np.stack([beta_axis[i] + (rng.random(n) - 0.5) * db, beta_axis[j] + (rng.random(n) - 0.5) * db], -1)


# ---------------------------------------------------------------------------------------------------------------
# Height maps (um)
# ---------------------------------------------------------------------------------------------------------------
def gaussian_surface(g: Grid, sigma_um, lc_x_um, lc_y_um, rng):
    """Gaussian random surface with a Gaussian autocorrelation (correlation lengths along x and y): RMS slope per axis
    sqrt(2) sigma / lc."""
    W = rng.normal(size=(g.n, g.n))
    H = np.fft.fft2(W)
    fx = np.fft.fftfreq(g.n, g.dx)
    FX, FY = np.meshgrid(fx, fx)
    filt = np.exp(-(math.pi ** 2) * ((FX * lc_x_um) ** 2 + (FY * lc_y_um) ** 2) / 2.0)
    h = np.real(np.fft.ifft2(H * filt))
    h -= h.mean()
    return h * (sigma_um / h.std())


def rms_slopes(g: Grid, h):
    gy, gx = np.gradient(h, g.dx)
    return float(gx.std()), float(gy.std())


def tool_marks(g: Grid, feed_um, nose_r_um, lay_deg, phase_um=0.0, sigma_um=0.0, rng=None, lc_um=5.0):
    """Turned, faced or fly-cut marks: parabolic cusps x^2 / (2 R) of pitch `feed` (the tool's nose radius R), the
    grooves running along lay_deg (0 = along x), plus optional fine random roughness. Peak-to-valley feed^2 / (8 R)."""
    a = math.radians(lay_deg)
    s = -g.X * math.sin(a) + g.Y * math.cos(a) + phase_um        # across the lay
    sm = np.mod(s + feed_um / 2, feed_um) - feed_um / 2
    h = sm ** 2 / (2 * nose_r_um)
    h -= h.mean()
    if sigma_um > 0:
        h = h + gaussian_surface(g, sigma_um, lc_um, lc_um, rng)
    return h


def pool_surface(g: Grid, depth_um, width_um, lag_um, scan_deg):
    """A melt pool's dimple under the beam: a Gaussian depression of the given depth and 1/e half-width, its center
    lag_um behind the beam's center along the scan direction scan_deg (0 = +x). With a lag the beam rides the
    depression's front wall, whose normal leans back, against the scan direction."""
    a = math.radians(scan_deg)
    cx, cy = -lag_um * math.cos(a), -lag_um * math.sin(a)
    return -depth_um * np.exp(-((g.X - cx) ** 2 + (g.Y - cy) ** 2) / width_um ** 2)


# ---------------------------------------------------------------------------------------------------------------
# Optical constants for the geometric traces
# ---------------------------------------------------------------------------------------------------------------
def fresnel_metal(cos_i, n_c):
    """Unpolarized reflectance of a metal of complex index n_c (n + i k) from air."""
    cos_i = np.clip(np.abs(cos_i), 1e-9, 1.0)
    sin2 = 1 - cos_i ** 2
    ct = np.sqrt(n_c ** 2 - sin2 + 0j) / n_c
    rs = (cos_i - n_c * ct) / (cos_i + n_c * ct)
    rp = (n_c * cos_i - ct) / (n_c * cos_i + ct)
    return 0.5 * (np.abs(rs) ** 2 + np.abs(rp) ** 2)


# Solid Al at 1.07 um: n + ik = 1.37 + 10.2i gives R 0.948 at normal incidence (Rakic 1995 tabulation, via
# refractiveindex.info; the README's 95.3-95.5 % for ideal pure Al). Liquid Al near the melting point: a Drude estimate
# from its resistivity (about 0.24 uOhm m): R 0.85-0.90 (first study, gaps answer §1.3); n_c = 2.6 + 8.0i gives 0.88.
N_AL_SOLID = 1.37 + 10.2j
N_AL_LIQUID = 2.6 + 8.0j


def keyhole_rays(n, rng, depth_um, radius_um, front_deg, n_c=N_AL_LIQUID, w0_um=W0_UM, th0=None, max_bounce=30,
                 wall_slope_rms=0.0):
    """Geometric ray trace into a vapor depression: a paraboloid of revolution (depth, rim radius) sheared so that its
    axis leans front_deg back from the vertical against the scan direction (+x here): the front wall (at +x) is then
    steeper than the rear. Incident rays: the focused Gaussian beam (positions N(0, w0/2), directions N(0, th0/2) about
    the vertical, going down). Each wall hit reflects specularly with liquid Al's Fresnel reflectance; the rest is
    absorbed. Returns the escaping rays' exit points on the rim plane, directions (going up) and powers, plus the
    absorbed share and the number of bounces. wall_slope_rms tilts the wall's normal at random at each hit (ripples
    on a real, moving keyhole wall; the ideal paraboloid is a perfect cat's eye)."""
    th0 = th0 if th0 is not None else 2.5e3 / 254.4e3
    xy = rng.normal(0, w0_um / 2, (n, 2))
    ang = rng.normal(0, th0 / 2, (n, 2))
    p = np.c_[xy - ang * 50.0, np.full(n, 50.0)]                    # start 50 um above the rim
    d = np.c_[ang, -np.ones(n)]
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    w = np.ones(n)
    sh = math.tan(math.radians(front_deg))                            # shear: axis x0(z) = -sh * (-z) ... lean back
    a = depth_um / radius_um ** 2                                     # paraboloid z = -depth + a r^2 (r about the axis)

    def surf(q):                                                      # implicit F(q) < 0 inside the cavity (air)
        x0 = sh * q[:, 2]                                             # axis at depth z (z<0) is shifted by sh z (to -x)
        r2 = (q[:, 0] - x0) ** 2 + q[:, 1] ** 2
        return q[:, 2] - (-depth_um + a * r2)

    def grad(q):
        x0 = sh * q[:, 2]
        dx_ = q[:, 0] - x0
        gx = -2 * a * dx_
        gy = -2 * a * q[:, 1]
        gz = 1 + 2 * a * dx_ * sh
        gvec = np.c_[gx, gy, gz]
        return gvec / np.linalg.norm(gvec, axis=1, keepdims=True)

    # move rays to the rim plane z = 0
    t = -p[:, 2] / d[:, 2]
    p = p + t[:, None] * d
    inside_rim = surf(p) > 0                                          # above the paraboloid at z = 0: inside the hole
    # rays that land outside the rim hit the flat pool top (z = 0): specular there
    flat = ~inside_rim
    nb = np.zeros(n, int)
    R0 = fresnel_metal(np.abs(d[flat, 2]), n_c)
    w[flat] *= R0
    d[flat, 2] *= -1
    nb[flat] = 1
    act = inside_rim.copy()
    absorbed = np.zeros(n)
    absorbed[flat] = 1 - R0
    for _ in range(max_bounce):
        if not act.any():
            break
        idx = np.flatnonzero(act)
        q, e = p[idx], d[idx]
        # march to the wall: bisection on F along the ray (F > 0 in the cavity)
        lo = np.zeros(len(idx))
        hi = np.full(len(idx), 4 * depth_um + 4 * radius_um)
        # first find a step where F < 0 or the ray leaves through the rim (z > 0 going up)
        tt = np.linspace(0, 1, 400)[1:] * hi[:, None]
        pts = q[:, None, :] + tt[..., None] * e[:, None, :]
        Fv = surf(pts.reshape(-1, 3)).reshape(len(idx), -1)
        out_top = pts[..., 2] > 1e-6
        bad = (Fv < 0) | out_top
        first = np.argmax(bad, axis=1)
        none = ~bad.any(axis=1)
        esc = out_top[np.arange(len(idx)), first] & ~none
        wall = ~esc & ~none
        # escaping rays: stop at the rim plane
        if esc.any():
            ie = idx[esc]
            t = -p[ie, 2] / d[ie, 2]
            p[ie] = p[ie] + np.clip(t, 0, None)[:, None] * d[ie]
            act[ie] = False
        if none.any():
            act[idx[none]] = False
        if wall.any():
            iw = idx[wall]
            k = first[wall]
            lo = np.where(k > 0, tt[wall, np.maximum(k - 1, 0)], 0.0)
            hi = tt[wall, k]
            qq, ee = p[iw], d[iw]
            for _b in range(40):
                mid = 0.5 * (lo + hi)
                Fm = surf(qq + mid[:, None] * ee)
                lo = np.where(Fm > 0, mid, lo)
                hi = np.where(Fm > 0, hi, mid)
            hit = qq + lo[:, None] * ee
            nn = -grad(hit)                                           # normal pointing into the cavity
            if wall_slope_rms > 0:                                    # ripples on the wall: a random tilt at each hit
                nn = nn + rng.normal(0, wall_slope_rms, nn.shape)
                nn /= np.linalg.norm(nn, axis=1, keepdims=True)
            cosi = -np.sum(ee * nn, 1)
            Rr = fresnel_metal(cosi, n_c)
            absorbed[iw] += w[iw] * (1 - Rr)
            w[iw] *= Rr
            d[iw] = ee - 2 * np.sum(ee * nn, 1)[:, None] * nn
            p[iw] = hit
            nb[iw] += 1
    up = d[:, 2] > 0
    return dict(p=p, d=d, w=w, absorbed=absorbed, bounces=nb, escaped=up & ~act, flat=flat)


def powder_dirs(n, rng, lobe="lambert"):
    """Directions (going up) from a diffuse powder bed: cosine-weighted (Lambertian)."""
    u1, u2 = rng.random(n), rng.random(n)
    r = np.sqrt(u1)
    phi = 2 * math.pi * u2
    return np.c_[r * np.cos(phi), r * np.sin(phi), np.sqrt(1 - u1)]
