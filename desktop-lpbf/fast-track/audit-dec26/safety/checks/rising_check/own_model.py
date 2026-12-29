#!/usr/bin/env python
"""Independent check (helper): axisymmetric (r, z) enthalpy-method conduction model of a
304 stainless lid heated on one face by a Gaussian spot whose absorptance rises with the
face temperature. Explicit finite volume, numpy only. Written before opening the script
under review."""
import sys, json, time
import numpy as np
from multiprocessing import Pool

SIG = 5.670374419e-8
T_INF = 293.0
H_CONV = 10.0
RHO = 7900.0
T_SOL, T_LIQ, LAT = 1673.0, 1727.0, 2.7e5
W = 2.645e-3  # 1/e^2 radius, m

# 304 properties, my own choice (Incropera-style table for the solid, Mills-style liquid)
kT = np.array([293., 400, 600, 800, 1000, 1200, 1500, 1673, 1727, 6000])
kV = np.array([14.8, 16.6, 19.8, 22.6, 25.4, 28.0, 31.7, 33.5, 30.0, 30.0])
cV = np.array([475., 515, 557, 582, 611, 640, 682, 700, 770, 770])

Tg = np.arange(200.0, 6000.0, 0.5)
cpg = np.interp(Tg, kT, cV)
flg = np.clip((Tg - T_SOL) / (T_LIQ - T_SOL), 0.0, 1.0)
Hg = RHO * (np.concatenate([[0.0], np.cumsum(0.5 * (cpg[1:] + cpg[:-1]) * np.diff(Tg))]) + LAT * flg)
H_LIQ = float(np.interp(T_LIQ, Tg, Hg))


def absorptance(T, a0):
    # a0 up to 650 C, linear to 0.508 at 1000 C, linear to 0.653 at the liquidus, flat above
    return np.interp(T, [923.15, 1273.15, T_LIQ], [a0, 0.508, 0.653])


def run(P, th, a0, remove=False, nz=7, dr0=0.3e-3, r_fine=9e-3, growth=1.15, R=0.15,
        t_end=300.0, safety=0.4, const_abs=False, face_extrap=True, eps0=None):
    edges = list(np.arange(0.0, r_fine + 1e-12, dr0))
    dr = dr0
    while edges[-1] < R:
        dr *= growth
        edges.append(edges[-1] + dr)
    re = np.array(edges)
    nr = len(re) - 1
    rc = 0.5 * (re[1:] + re[:-1])
    dz = th / nz
    Az = np.pi * (re[1:] ** 2 - re[:-1] ** 2)
    V = np.ones((nz, 1)) * Az[None, :] * dz
    Cr = 2 * np.pi * re[1:-1] * dz / (rc[1:] - rc[:-1])
    Cz = Az / dz
    share = np.exp(-2 * re[:-1] ** 2 / W ** 2) - np.exp(-2 * re[1:] ** 2 / W ** 2)
    alpha_max = 33.5 / (RHO * 700.0)
    dt = safety / (2 * alpha_max * (1 / dr0 ** 2 + 1 / dz ** 2))
    H0 = float(np.interp(T_INF, Tg, Hg))
    H = np.full((nz, nr), H0)
    T = np.full((nz, nr), T_INF)
    Tf = T[0].copy()
    Tb = T[-1].copy()
    alive = np.ones((nz, nr), dtype=bool)
    s = np.zeros(nr, dtype=int)
    cols = np.arange(nr)
    t = 0.0
    n = 0
    E_in = 0.0
    E_loss = 0.0
    peak_back = T_INF
    peak_front = T_INF
    t_through = None
    t_front_liq = None
    t_back_sol = None
    wall0 = time.time()
    while t < t_end:
        k = np.interp(T, kT, kV)
        Fr = 0.5 * (k[:, 1:] + k[:, :-1]) * (T[:, 1:] - T[:, :-1]) * Cr
        Fz = 0.5 * (k[1:] + k[:-1]) * (T[1:] - T[:-1]) * Cz
        if remove:
            Fr = Fr * (alive[:, 1:] & alive[:, :-1])
            Fz = Fz * (alive[1:] & alive[:-1])
        Q = np.zeros_like(T)
        Q[:, :-1] += Fr
        Q[:, 1:] -= Fr
        Q[:-1] += Fz
        Q[1:] -= Fz
        Af = np.full(nr, a0) if const_abs else absorptance(Tf, a0)
        qa = P * share * Af
        Ef = Af if eps0 is None else absorptance(Tf, eps0)
        lf = (H_CONV * (Tf - T_INF) + Ef * SIG * (Tf ** 4 - T_INF ** 4)) * Az
        Ab = np.full(nr, a0) if const_abs else absorptance(Tb, a0)
        Eb = Ab if eps0 is None else absorptance(Tb, eps0)
        lb = (H_CONV * (Tb - T_INF) + Eb * SIG * (Tb ** 4 - T_INF ** 4)) * Az
        if remove:
            Q[s, cols] += qa - lf
            Q[-1] -= lb * alive[-1]
            Q *= alive
            ks = k[s, cols]
        else:
            Q[0] += qa - lf
            Q[-1] -= lb
            ks = k[0]
        H += dt * Q / V
        T = np.interp(H, Hg, Tg)
        E_in += dt * qa.sum()
        E_loss += dt * (lf.sum() + lb.sum())
        t += dt
        n += 1
        if remove:
            newly = alive & (H >= H_LIQ)
            if newly.any():
                alive &= ~newly
                anyalive = alive.any(axis=0)
                if not anyalive.all():
                    t_through = t
                    break
                s = alive.argmax(axis=0)
            Tff = T[s, cols] + (qa - lf) / Az * dz / (2 * ks)
            Tcell = T[s, cols]
        else:
            Tff = T[0] + (qa - lf) / Az * dz / (2 * ks)
            Tcell = T[0]
        Tbf = T[-1] - lb / Az * dz / (2 * k[-1])
        Tf = Tff if face_extrap else Tcell.copy()
        Tb = Tbf if face_extrap else T[-1].copy()
        tbm = Tbf.max()
        tfm = Tff.max()
        if tbm > peak_back:
            peak_back = tbm
        if tfm > peak_front:
            peak_front = tfm
        if t_front_liq is None and tfm >= T_LIQ:
            t_front_liq = t
        if t_back_sol is None and tbm >= T_SOL:
            t_back_sol = t
        if (not remove) and tbm >= T_LIQ:
            t_through = t
            break
    dE = float(((H - H0) * V).sum())
    return dict(P=P, th_mm=th * 1e3, a0=a0, model='B' if remove else 'A', const_abs=const_abs,
                nz=nz, nr=nr, R_mm=re[-1] * 1e3, dt=dt, steps=n, t_end=t,
                t_through=t_through, t_front_liq=t_front_liq, t_back_solidus=t_back_sol,
                peak_back_K=float(peak_back), back_axis_end_K=float(Tbf.max()), face_extrap=face_extrap,
                peak_front_K=float(peak_front), front_end_K=float(Tff.max()),
                E_in_J=E_in, E_loss_J=E_loss, dE_J=dE,
                removed_cells=int((~alive).sum()),
                eff_abs=E_in / (P * t) if t > 0 else None,
                wall_s=time.time() - wall0)


def _job(a):
    kw = dict(a)
    tag = kw.pop('tag')
    r = run(**kw)
    r['tag'] = tag
    with open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'out_%s.json' % tag), 'w') as f:
        json.dump(r, f, indent=1)
    print(json.dumps(r), flush=True)
    return r


CASES = [
    dict(tag='A_225_152_030', P=225, th=1.52e-3, a0=0.30),
    dict(tag='A_225_198_035', P=225, th=1.98e-3, a0=0.35),
    dict(tag='A_180_152_035', P=180, th=1.52e-3, a0=0.35),
    dict(tag='A_090_152_040', P=90, th=1.52e-3, a0=0.40),
    dict(tag='A_360_198_035', P=360, th=1.98e-3, a0=0.35),
    dict(tag='A_360_159_035', P=360, th=1.59e-3, a0=0.35),
    dict(tag='B_360_198_035', P=360, th=1.98e-3, a0=0.35, remove=True),
]

EXTRA = [
    dict(tag='A_225_152_035', P=225, th=1.52e-3, a0=0.35),
    dict(tag='A_225_152_040', P=225, th=1.52e-3, a0=0.40),
    dict(tag='A_180_152_040', P=180, th=1.52e-3, a0=0.40),
    dict(tag='A_225_152_030_R40', P=225, th=1.52e-3, a0=0.30, R=0.04),
    dict(tag='B_360_159_035', P=360, th=1.59e-3, a0=0.35, remove=True),
    dict(tag='A_360_152_035', P=360, th=1.52e-3, a0=0.35),
    dict(tag='A_360_190_035', P=360, th=1.90e-3, a0=0.35),
]

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'main'
    cases = CASES if which == 'main' else EXTRA
    with Pool(4) as p:
        p.map(_job, cases, chunksize=1)
