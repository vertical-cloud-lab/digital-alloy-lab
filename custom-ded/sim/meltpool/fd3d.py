"""Transient 3D finite-volume conduction model of a moving Gaussian heat source (issue 469).

* Cell-centered finite volumes on a box (half domain, symmetry plane y = 0), uniform in x
  (the travel direction), geometrically graded in y and z away from the track.
* Backward-Euler time stepping; temperature-dependent conductivity k(T) (harmonic face
  means) and latent heat via the enthalpy method: each step solves the linearized system
  with the apparent heat capacity dH/dT at the old temperature, then corrects T from the
  updated enthalpy (so a cell that jumps across the mushy range still absorbs L).
* Absorptance switches with the surface cell's liquid fraction: A = A_s + (A_l - A_s) f_l,
  which reproduces the jump in coupling when copper melts under an IR beam.
* Top surface: linearized radiation (emissivity 0.3, estimate); other faces adiabatic, except that
  in the thin-wall runs the bottom face is held at T0 (the wall stands on a large substrate).
* "wall" mode: one cell across a half-thickness t/2 (2D heat flow in the wall plane).
No fluid flow (Marangoni), no evaporation, no powder: see README.md for the limits.
"""
from __future__ import annotations

import time

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import cg

try:  # algebraic multigrid preconditioner (pip install pyamg); falls back to Jacobi
    import pyamg
except ImportError:  # pragma: no cover
    pyamg = None

SIGMA_SB = 5.670e-8


def graded(d0, g, L):
    sizes = []
    tot = 0.0
    d = d0
    while tot < L:
        sizes.append(d)
        tot += d
        d *= g
    sizes = np.array(sizes)
    sizes[-1] -= tot - L
    if sizes[-1] < 0.3 * sizes[-2]:
        sizes[-2] += sizes[-1]
        sizes = sizes[:-1]
    return sizes


class EnthalpyTable:
    def __init__(self, alloy, Tmin=250.0, Tmax=4000.0, n=8000):
        T = np.linspace(Tmin, Tmax, n)
        c = alloy.c(T)
        hs = np.concatenate([[0.0], np.cumsum(0.5 * (c[1:] + c[:-1]) * np.diff(T))])
        fl = np.clip((T - alloy.Ts) / (alloy.Tl - alloy.Ts), 0, 1)
        self.T, self.H = T, alloy.rho * (hs + alloy.L * fl)  # J/m^3
        self.capp = np.gradient(self.H, T)
        self.alloy = alloy

    def H_of(self, T):
        return np.interp(T, self.T, self.H)

    def T_of(self, H):
        return np.interp(H, self.H, self.T)

    def capp_of(self, T):
        return np.interp(T, self.T, self.capp)


def run(alloy, P, v, sigma, A_s, A_l, T0=298.0, mode="thick", t_wall=1.0e-3,
        dx=0.1e-3, d0=0.05e-3, growth=1.15, Ly=8e-3, Lz=8e-3, travel=10e-3, margin=3e-3,
        eps=0.3, rtol=1e-5, verbose=False, snapshot=False, amg_every=20, bottom="adiabatic", dt_factor=1.0):
    t_start = time.time()
    Lx = travel + 2 * margin
    nx = int(round(Lx / dx))
    dxs = np.full(nx, dx)
    xc = (np.arange(nx) + 0.5) * dx
    if mode == "thick":
        dys = graded(d0, growth, Ly)
    else:
        dys = np.array([t_wall / 2])
    dzs = graded(d0, growth, Lz)
    yc = np.cumsum(dys) - dys / 2
    zc = np.cumsum(dzs) - dzs / 2
    ny, nz = dys.size, dzs.size
    N = nx * ny * nz
    DX, DY, DZ = np.meshgrid(dxs, dys, dzs, indexing="ij")
    V = DX * DY * DZ
    tab = EnthalpyTable(alloy)
    T = np.full((nx, ny, nz), float(T0))
    H = tab.H_of(T)
    dt = dt_factor * dx / v
    nsteps = int(round(travel / (v * dt)))
    x0 = margin
    # Gaussian flux integrated over each top-cell footprint (y-direction exact via erf)
    from scipy.special import erf
    if mode == "thick":
        yf = np.concatenate([[0.0], np.cumsum(dys)])
        fy = 0.5 * (erf(yf[1:] / (np.sqrt(2) * sigma)) - erf(yf[:-1] / (np.sqrt(2) * sigma)))
        # fy sums to 1/2 over the half domain: the half domain receives half the power
    else:
        fy = np.array([0.5 * erf((t_wall / 2) / (np.sqrt(2) * sigma))])
    xf = np.concatenate([[0.0], np.cumsum(dxs)])
    hist = []
    snap = None
    dT_prev = np.zeros(N)
    for n in range(nsteps):
        xs = x0 + (n + 1) * v * dt
        fx = 0.5 * (erf((xf[1:] - xs) / (np.sqrt(2) * sigma)) - erf((xf[:-1] - xs) / (np.sqrt(2) * sigma)))
        Ttop = T[:, :, 0]
        fl_top = np.clip((Ttop - alloy.Ts) / (alloy.Tl - alloy.Ts), 0, 1)
        A = A_s + (A_l - A_s) * fl_top
        Q = P * A * fx[:, None] * fy[None, :]  # W into each top cell (half domain)
        k = alloy.k(T)
        capp = tab.capp_of(T)
        Cdt = capp * V / dt
        # face conductances
        Kx = (DY[:-1] * DZ[:-1]) / (0.5 * DX[:-1] / k[:-1] + 0.5 * DX[1:] / k[1:])
        Ky = (DX[:, :-1] * DZ[:, :-1]) / (0.5 * DY[:, :-1] / k[:, :-1] + 0.5 * DY[:, 1:] / k[:, 1:])
        Kz = (DX[:, :, :-1] * DY[:, :, :-1]) / (0.5 * DZ[:, :, :-1] / k[:, :, :-1] + 0.5 * DZ[:, :, 1:] / k[:, :, 1:])
        diag = Cdt.copy()
        diag[:-1] += Kx
        diag[1:] += Kx
        diag[:, :-1] += Ky
        diag[:, 1:] += Ky
        diag[:, :, :-1] += Kz
        diag[:, :, 1:] += Kz
        # radiation, linearized about the old temperature
        hr = eps * SIGMA_SB * (Ttop**2 + T0**2) * (Ttop + T0)
        Arad = DX[:, :, 0] * DY[:, :, 0]
        diag[:, :, 0] += hr * Arad
        rhs = Cdt * T
        rhs[:, :, 0] += Q + hr * Arad * T0
        if bottom == "T0":  # bottom face held at T0 (wall standing on a large heat sink)
            Kb = k[:, :, -1] * DX[:, :, -1] * DY[:, :, -1] / (0.5 * DZ[:, :, -1])
            diag[:, :, -1] += Kb
            rhs[:, :, -1] += Kb * T0
        # assemble: index = (i*ny + j)*nz + kz
        offz = np.zeros((nx, ny, nz))
        offz[:, :, :-1] = -Kz
        offy = np.zeros((nx, ny, nz))
        offy[:, :-1, :] = -Ky
        offx = np.zeros((nx, ny, nz))
        offx[:-1] = -Kx
        oz = offz.ravel()[:-1]
        oy = offy.ravel()[:-nz] if ny > 1 else None
        ox = offx.ravel()[:-ny * nz]
        diags = [diag.ravel(), oz, oz, ox, ox]
        offs = [0, 1, -1, ny * nz, -ny * nz]
        if ny > 1:
            diags += [oy, oy]
            offs += [nz, -nz]
        M = sp.diags(diags, offs, shape=(N, N), format="csr")
        if pyamg is not None:
            if n % amg_every == 0:
                prec = pyamg.smoothed_aggregation_solver(M).aspreconditioner(cycle="V")
        else:
            prec = sp.diags(1.0 / diag.ravel())
        # solve for the increment so the tolerance applies to the change, not to T itself
        b = rhs.ravel() - M @ T.ravel()
        dT, info = cg(M, b, x0=dT_prev, rtol=rtol, maxiter=3000, M=prec)
        dT_prev = dT
        Tn = T + dT.reshape(T.shape)
        # enthalpy correction
        H = H + capp * (Tn - T)
        T = tab.T_of(H)
        # pool size (liquidus isotherm) on the symmetry plane / top layer
        liq = T >= alloy.Tl
        depth = width = length = 0.0
        if liq[:, 0, 0].any():
            col = T[:, 0, :]
            dmax = 0.0
            for i in np.where(liq[:, 0, 0])[0]:
                prof = col[i]
                kk = np.where(prof < alloy.Tl)[0]
                if kk.size == 0:
                    d = zc[-1]
                else:
                    j = kk[0]
                    d = zc[0] if j == 0 else zc[j - 1] + (prof[j - 1] - alloy.Tl) / (prof[j - 1] - prof[j]) * (zc[j] - zc[j - 1])
                dmax = max(dmax, d)
            depth = dmax
            if mode == "thick":
                wmax = 0.0
                for i in np.where(liq[:, 0, 0])[0]:
                    prof = T[i, :, 0]
                    kk = np.where(prof < alloy.Tl)[0]
                    if kk.size == 0:
                        w = yc[-1]
                    else:
                        j = kk[0]
                        w = yc[0] if j == 0 else yc[j - 1] + (prof[j - 1] - alloy.Tl) / (prof[j - 1] - prof[j]) * (yc[j] - yc[j - 1])
                    wmax = max(wmax, w)
                width = 2 * wmax
            else:
                width = t_wall
            length = liq[:, 0, 0].sum() * dx
        hist.append((xs, depth, width, length, float(T[:, :, 0].max()), int(info)))
        if snapshot and n == int(0.8 * nsteps):
            snap = dict(x=xc - xs, z=zc, y=yc, Txz=T[:, 0, :].copy(), Txy=T[:, :, 0].copy())
        if verbose and n % 20 == 0:
            print(f"step {n}/{nsteps} x={xs*1e3:.1f} mm depth={depth*1e3:.3f} width={width*1e3:.3f} Tmax={T.max():.0f}")
    hist = np.array(hist)
    q = hist[int(0.6 * len(hist)):]
    res = dict(depth=float(np.mean(q[:, 1])), width=float(np.mean(q[:, 2])), length=float(np.mean(q[:, 3])),
               Tpeak=float(np.mean(q[:, 4])), cells=N, steps=nsteps, seconds=time.time() - t_start,
               cg_fail=int((hist[:, 5] != 0).sum()), hist=hist)
    if snapshot:
        res["snap"] = snap
    return res


if __name__ == "__main__":
    from materials import ALLOYS
    a = ALLOYS["Cu"]
    r = run(a, 2000.0, 0.01, 0.25e-3, 0.15, 0.15, verbose=True)
    print({k: v for k, v in r.items() if k != "hist"})
