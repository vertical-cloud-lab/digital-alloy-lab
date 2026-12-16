"""Lagrangian powder-stream model of a coaxial laser powder DED nozzle (issue 469).

Particles from the lab's atomizer size distribution (C63000 NAB lot k7m2q9, sieved to 45-150 um) are
accelerated through the nozzle's powder channel (1D drag integration from the hose speed), leave it with a
random divergence (wall collisions, Gaussian with rms angle SIGMA_A, an estimate), then fly through the nozzle's
argon gas field with Schiller-Naumann drag, gravity and a discrete random walk for turbulent dispersion.

Gas field: superposition of self-similar round turbulent jets (Pope 2000, "Turbulent Flows", Ch. 5:
centerline U_c = U_0 B d / x with B = 5.8, Gaussian profile with half-width r_1/2 = S x, S = 0.094; potential
core x < B d), one per carrier jet (4-jet nozzle) or a ring of 36 sub-jets (annular nozzle), plus the central
(shield) gas jet through the laser aperture. Turbulence: u'_rms = 0.25 U_c on the axis (Hussein et al. 1994,
J. Fluid Mech. 258:31, doi:10.1017/S002211209400323X report 0.25-0.28), integral scale 0.4 r_1/2 (estimate).

Coordinates: z = 0 at the nozzle exit plane, z < 0 toward the work; the jets' axes meet at the geometric
focus (0, 0, -H). All nozzle dimensions are estimates for a generic Chinese 4-jet head and a generic annular
head unless a validation case sets them.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np

P_AMB = 86.0e3  # Pa, Provo (about 1,400 m): standard atmosphere 85.6 kPa (estimate for the lab)
T_GAS = 293.0
M_AR = 0.039948
R_U = 8.314462
RHO_G = P_AMB * M_AR / (R_U * T_GAS)  # 1.41 kg/m3
MU_G = 2.23e-5  # Pa s, argon at 20 C (Kestin et al. 1984, J. Phys. Chem. Ref. Data 13:229, doi:10.1063/1.555703)
G = 9.81
B_JET, S_JET, I_JET, ELL = 5.8, 0.094, 0.25, 0.4

# Lab C63000 NAB powder, lot k7m2q9: D10/D50/D90 = 45.8/103.7/208.5 um by volume (../../lab-fit/feedstock.md)
PSD_LAB = (45.8e-6, 103.7e-6, 208.5e-6)
RHO_P = {"NAB": 7580.0,  # C63000, Concast https://www.concast.com/c63000.php (0.274 lb/in3)
         "CuNi70": 8940.0, "Cu": 8960.0}


def sample_psd(n, rng, psd=PSD_LAB, lo=45e-6, hi=150e-6):
    """Mass-weighted samples of a split lognormal through D10/D50/D90 (by volume), truncated to [lo, hi]."""
    d10, d50, d90 = psd
    slo = np.log(d50 / d10) / 1.2816
    shi = np.log(d90 / d50) / 1.2816
    zlo = np.log(lo / d50) / slo if lo < d50 else np.log(lo / d50) / shi
    zhi = np.log(hi / d50) / shi if hi > d50 else np.log(hi / d50) / slo
    # sample z ~ N(0,1) truncated to [zlo, zhi] by inverse CDF
    from scipy.stats import norm
    u = rng.uniform(norm.cdf(zlo), norm.cdf(zhi), n)
    z = norm.ppf(u)
    return d50 * np.exp(np.where(z < 0, z * slo, z * shi))


@dataclass
class Nozzle:
    kind: str = "4jet"  # "4jet" (discrete jets, n_jets of them) or "annular"
    n_jets: int = 4
    H: float = 14e-3  # exit plane to geometric focus, m (estimate; 12-16 mm stand-off in the design)
    theta_deg: float = 27.5  # jet inclination to the axis (estimate, 25-30 deg)
    d_ch: float = 1.2e-3  # 4-jet channel bore (estimate)
    gap: float = 0.6e-3  # annular gap, normal to the flow (estimate)
    L_ch: float = 40e-3  # straight channel length (estimate)
    hose_id: float = 4e-3  # powder hose bore (estimate)
    D_c: float = 5e-3  # central gas exit diameter (laser aperture, estimate)
    n_ring: int = 36
    sigma_a_deg: float = 2.5  # rms exit divergence per transverse axis (estimate; wall-roughness angles 2-5 deg)
    v0_frac: float = 0.8  # particle speed entering the channel / hose gas speed (estimate)

    @property
    def theta(self):
        return np.radians(self.theta_deg)

    @property
    def R_e(self):
        return self.H * np.tan(self.theta)


@dataclass
class Flows:
    carrier_lpm: float = 4.0  # total carrier, standard L/min (all jets together)
    shield_lpm: float = 10.0  # central gas
    feed_g_min: float = 5.0

    def actual(self, lpm):
        """Standard L/min (20 C, 1 atm, as in shield.py and purge.py) -> actual m3/s at the lab's pressure."""
        return lpm / 60e3 * (101.325e3 / P_AMB) * (T_GAS / 293.15)


def jets(noz: Nozzle, fl: Flows):
    """List of (origin, unit axis, diameter, exit velocity) for the gas jets."""
    out = []
    th = noz.theta
    Qc = fl.actual(fl.carrier_lpm)
    if noz.kind == "4jet":
        Qj = Qc / noz.n_jets
        A = np.pi * noz.d_ch ** 2 / 4
        for k in range(noz.n_jets):
            ph = k * 2 * np.pi / noz.n_jets
            o = np.array([noz.R_e * np.cos(ph), noz.R_e * np.sin(ph), 0.0])
            e = np.array([-np.sin(th) * np.cos(ph), -np.sin(th) * np.sin(ph), -np.cos(th)])
            out.append((o, e, noz.d_ch, Qj / A))
    else:
        A = 2 * np.pi * noz.R_e * noz.gap
        n = noz.n_ring
        d = np.sqrt(4 * A / (np.pi * n))
        for k in range(n):
            ph = 2 * np.pi * k / n
            o = np.array([noz.R_e * np.cos(ph), noz.R_e * np.sin(ph), 0.0])
            e = np.array([-np.sin(th) * np.cos(ph), -np.sin(th) * np.sin(ph), -np.cos(th)])
            out.append((o, e, d, Qc / A))
    Qs = fl.actual(fl.shield_lpm)
    if Qs > 0:
        out.append((np.zeros(3), np.array([0.0, 0.0, -1.0]), noz.D_c, Qs / (np.pi * noz.D_c ** 2 / 4)))
    return out


# How overlapping jets combine. "momentum" (default): the momentum fluxes u^2 add as vectors (Reichardt's
# superposition for free turbulent jets), |U| = sqrt(|sum e_i u_i^2|). "velocity": velocities add (an upper bound;
# where the four jets meet it doubles the axial speed). "max": the locally fastest jet only (a lower bound).
SUPERPOSE = "momentum"


def gas_field(p, jl):
    """Mean velocity (n,3), u'_rms (n,) and integral length (n,) at points p (n,3)."""
    U = np.zeros_like(p)
    M = np.zeros_like(p)
    umax = np.zeros(len(p))
    Umax = np.zeros_like(p)
    k2 = np.zeros(len(p))
    lw = np.zeros(len(p))
    for o, e, d, U0 in jl:
        rel = p - o
        s = rel @ e
        rperp = np.linalg.norm(rel - s[:, None] * e, axis=1)
        sp_ = np.maximum(s, 1e-9)
        Uc = U0 * np.minimum(1.0, B_JET * d / sp_)
        rh = np.maximum(d / 2, S_JET * sp_)
        prof = np.exp(-np.log(2) * (rperp / rh) ** 2)
        on = s > 0
        u = np.where(on, Uc * prof, 0.0)
        U += u[:, None] * e
        M += (u ** 2)[:, None] * e
        big = u > umax
        umax = np.where(big, u, umax)
        Umax[big] = u[big, None] * e
        It = I_JET * np.minimum(1.0, sp_ / (B_JET * d))
        urms = np.where(on, It * Uc * np.exp(-0.5 * (rperp / (1.5 * rh)) ** 2), 0.0)
        k2 += urms ** 2
        lw += urms ** 2 * ELL * rh
    urms = np.sqrt(k2)
    ell = np.where(k2 > 0, lw / np.maximum(k2, 1e-30), 1e-3)
    if SUPERPOSE == "momentum":
        Mn = np.linalg.norm(M, axis=1)
        U = M / np.sqrt(np.maximum(Mn, 1e-30))[:, None]
    elif SUPERPOSE == "max":
        U = Umax
    return U, urms, ell


def drag_f(re):
    return 1.0 + 0.15 * re ** 0.687  # Schiller & Naumann (1933), Re < 1000


def channel_exit_speed(noz: Nozzle, fl: Flows, d, rho_p, n_sub=400):
    """Axial particle speed at the channel exit: 1D drag + gravity from the hose speed (vectorized over d)."""
    Qc = fl.actual(fl.carrier_lpm)
    if noz.kind == "4jet":
        Qj = Qc / noz.n_jets
        Uch = Qj / (np.pi * noz.d_ch ** 2 / 4)
        Uh = Qj / (np.pi * noz.hose_id ** 2 / 4)
    else:
        Uch = Qc / (2 * np.pi * noz.R_e * noz.gap)
        Uh = Qc / (4 * np.pi * noz.hose_id ** 2 / 4)  # four hoses feed the annulus (estimate)
    v = np.full(len(d), noz.v0_frac * Uh)
    x = np.zeros(len(d))
    tau = rho_p * d ** 2 / (18 * MU_G)
    gax = G * np.cos(noz.theta)
    dt = 2e-5
    for _ in range(20000):
        mv = x < noz.L_ch
        if not mv.any():
            break
        re = RHO_G * np.abs(Uch - v) * d / MU_G
        a = (Uch - v) * drag_f(re) / tau + gax
        v = np.where(mv, v + a * dt, v)
        x = np.where(mv, x + v * dt, x)
    return v, Uch


@dataclass
class StreamResult:
    noz: Nozzle
    fl: Flows
    d: np.ndarray
    zplanes: np.ndarray
    xy: np.ndarray  # (n_planes, n, 2), NaN where not crossed
    v_exit: np.ndarray
    v_arrive: np.ndarray
    E_abs_per_I: np.ndarray  # integral of I/P along the path times projected area (m2 s / m2 = s): see heat()
    tau_per_g_s: float  # optical depth per (g/s) of feed, for Q_ext = 1
    beam: dict = field(default_factory=dict)


def beam_radius(z, beam):
    """1/e2 radius of the defocused beam at height z (z = -H is the work plane)."""
    zf = beam["z_focus"]
    return np.sqrt(beam["w0"] ** 2 + (beam["theta"] * (z - zf)) ** 2)


def track(noz: Nozzle, fl: Flows, n=20000, seed=1, mat="NAB", zspan=6e-3, dzp=0.25e-3, dt=1e-5,
          beam=None, z_end=None, turb=True, z_work=None, psd=PSD_LAB, size_range=(45e-6, 150e-6)):
    """Track n mass-weighted particles. The beam interaction is integrated only above z_work (the substrate,
    default the geometric focus plane z = -H), since the part blocks the beam below it."""
    rng = np.random.default_rng(seed)
    rho_p = RHO_P[mat] if isinstance(mat, str) else float(mat)
    d = sample_psd(n, rng, psd, *size_range)
    if z_work is None:
        z_work = -noz.H
    jl = jets(noz, fl)
    vex, _ = channel_exit_speed(noz, fl, d, rho_p)
    th = noz.theta
    sa = np.radians(noz.sigma_a_deg)
    # exit position and direction
    if noz.kind == "4jet":
        k = rng.integers(0, noz.n_jets, n)
        ph = k * 2 * np.pi / noz.n_jets
        # uniform over the bore, in the plane normal to the jet axis
        rr = noz.d_ch / 2 * np.sqrt(rng.uniform(0, 1, n))
        aa = rng.uniform(0, 2 * np.pi, n)
    else:
        ph = rng.uniform(0, 2 * np.pi, n)
        rr = rng.uniform(-noz.gap / 2, noz.gap / 2, n)
        aa = np.zeros(n)
    e = np.stack([-np.sin(th) * np.cos(ph), -np.sin(th) * np.sin(ph), -np.full(n, np.cos(th))], axis=1)
    # two unit vectors normal to e: radial-in-plane (meridional) and azimuthal
    t1 = np.stack([np.cos(th) * np.cos(ph), np.cos(th) * np.sin(ph), -np.full(n, np.sin(th))], axis=1)
    t2 = np.stack([-np.sin(ph), np.cos(ph), np.zeros(n)], axis=1)
    o = np.stack([noz.R_e * np.cos(ph), noz.R_e * np.sin(ph), np.zeros(n)], axis=1)
    if noz.kind == "4jet":
        pos = o + (rr * np.cos(aa))[:, None] * t1 + (rr * np.sin(aa))[:, None] * t2
    else:
        pos = o + rr[:, None] * t1
    # project exit points onto z = 0 plane along e (small correction)
    pos = pos - (pos[:, 2] / e[:, 2])[:, None] * e
    a1 = rng.normal(0, sa, n)
    a2 = rng.normal(0, sa, n)
    dirn = e + np.tan(a1)[:, None] * t1 + np.tan(a2)[:, None] * t2
    vel = dirn / np.linalg.norm(dirn, axis=1)[:, None] * vex[:, None]
    tau = rho_p * d ** 2 / (18 * MU_G)
    zp = -noz.H + np.arange(zspan, -zspan - 1e-12, -dzp)
    xy = np.full((len(zp), n, 2), np.nan)
    z0p = zp[0]
    if z_end is None:
        z_end = zp[-1] - 1e-4
    uturb = np.zeros((n, 3))
    tleft = np.zeros(n)
    Eint = np.zeros(n)
    tauint = 0.0
    alive = np.ones(n, bool)
    if beam is None:
        beam = dict(w0=50e-6, theta=0.11, z_focus=-noz.H - 6.8e-3)
    for step in range(200000):
        if not alive.any():
            break
        idx = np.nonzero(alive)[0]
        p, v = pos[idx], vel[idx]
        U, urms, ell = gas_field(p, jl)
        if turb:
            tl = tleft[idx] - dt
            need = tl <= 0
            if need.any():
                m = idx[need]
                uturb[m] = rng.normal(size=(need.sum(), 3)) * urms[need, None]
                rel = np.linalg.norm(U[need] + uturb[m] - v[need], axis=1)
                te = ell[need] / np.maximum(urms[need], 1e-6)
                tc = ell[need] / np.maximum(rel, 1e-6)
                tl[need] = np.minimum(te, tc)
            tleft[idx] = tl
            ug = U + uturb[idx]
        else:
            ug = U
        rel = ug - v
        re = RHO_G * np.linalg.norm(rel, axis=1) * d[idx] / MU_G
        lam = drag_f(re) / tau[idx]
        ex = np.exp(-lam * dt)
        gvec = np.array([0.0, 0.0, -G])
        vn = ug + (v - ug) * ex[:, None] + (gvec[None, :] / lam[:, None]) * (1 - ex[:, None])
        pn = p + 0.5 * (v + vn) * dt
        # beam interaction (absorbed energy per unit intensity-normalized power, and optical depth)
        w = beam_radius(0.5 * (p[:, 2] + pn[:, 2]), beam)
        r2 = (0.5 * (p[:, 0] + pn[:, 0])) ** 2 + (0.5 * (p[:, 1] + pn[:, 1])) ** 2
        Inorm = 2.0 / (np.pi * w ** 2) * np.exp(-2 * r2 / w ** 2)  # I/P, 1/m2
        Ap = np.pi * d[idx] ** 2 / 4
        above = 0.5 * (p[:, 2] + pn[:, 2]) > z_work
        Eint[idx] += np.where(above, Inorm * Ap * dt, 0.0)
        # plane crossings
        k0 = np.floor((z0p - p[:, 2]) / dzp + 1e-12).astype(int)
        k1 = np.floor((z0p - pn[:, 2]) / dzp + 1e-12).astype(int)
        cross = (k1 > k0)
        if cross.any():
            ci = np.nonzero(cross)[0]
            for kk in range(1, int((k1 - k0)[ci].max()) + 1):
                sel = ci[(k1[ci] - k0[ci]) >= kk]
                kp = k0[sel] + kk
                ok = (kp >= 0) & (kp < len(zp))
                sel, kp = sel[ok], kp[ok]
                f = (p[sel, 2] - zp[kp]) / (p[sel, 2] - pn[sel, 2])
                xy[kp, idx[sel], 0] = p[sel, 0] + f * (pn[sel, 0] - p[sel, 0])
                xy[kp, idx[sel], 1] = p[sel, 1] + f * (pn[sel, 1] - p[sel, 1])
        pos[idx], vel[idx] = pn, vn
        done = (pn[:, 2] < z_end) | (np.abs(pn[:, 0]) > 0.05) | (np.abs(pn[:, 1]) > 0.05) | (pn[:, 2] > 5e-3)
        alive[idx[done]] = False
    # optical depth per unit feed rate: sum over computational particles of N_dot_i * int(I/P * Ap dt)
    m_p = rho_p * np.pi * d ** 3 / 6
    ndot_per_gs = (1e-3 / n) / m_p  # real particles per second per computational particle, per g/s of feed
    tau_per = float(np.sum(ndot_per_gs * Eint))
    return StreamResult(noz=noz, fl=fl, d=d, zplanes=zp, xy=xy, v_exit=vex, v_arrive=np.linalg.norm(vel, axis=1),
                        E_abs_per_I=Eint, tau_per_g_s=tau_per, beam=beam)


def spread(res: StreamResult, mask=None, frac=0.865):
    """Diameter containing `frac` of the mass at each plane, centered on the axis."""
    xy = res.xy if mask is None else res.xy[:, mask]
    r = np.sqrt(xy[..., 0] ** 2 + xy[..., 1] ** 2)
    out = np.full(len(res.zplanes), np.nan)
    for i in range(len(res.zplanes)):
        ri = r[i][~np.isnan(r[i])]
        if len(ri) > 50:
            out[i] = 2 * np.quantile(ri, frac)
    return out


def waist(res: StreamResult, mask=None, frac=0.865):
    D = spread(res, mask, frac)
    if not np.isfinite(D).any():
        return dict(D_waist=float("nan"), z_waist=float("nan"), focus_below_exit=float("nan"), D_profile=D)
    i = int(np.nanargmin(D))
    # parabolic refinement
    if 0 < i < len(D) - 1 and np.isfinite(D[i - 1]) and np.isfinite(D[i + 1]):
        y0, y1, y2 = D[i - 1], D[i], D[i + 1]
        den = y0 - 2 * y1 + y2
        sh = 0.5 * (y0 - y2) / den if den > 0 else 0.0
    else:
        sh = 0.0
    dz = res.zplanes[1] - res.zplanes[0]
    zw = res.zplanes[i] + sh * dz
    return dict(D_waist=float(D[i]), z_waist=float(zw), focus_below_exit=float(-zw), D_profile=D)


def catchment(res: StreamResult, z_sub, D_pool, mask=None):
    """Mass fraction landing inside a centered circle of diameter D_pool on the plane closest to z_sub."""
    i = int(np.argmin(np.abs(res.zplanes - z_sub)))
    xy = res.xy[i] if mask is None else res.xy[i][mask]
    r = np.sqrt(xy[:, 0] ** 2 + xy[:, 1] ** 2)
    n = len(r)
    return float(np.sum(r[~np.isnan(r)] < D_pool / 2) / n)
