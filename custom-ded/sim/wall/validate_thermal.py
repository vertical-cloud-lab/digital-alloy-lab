"""Analytic checks of the wall thermal solver (thermal.py), run on its own grid and time steps.

1. Slab with a constant flux on top and an insulated bottom (Carslaw and Jaeger, Conduction of Heat in Solids,
   2nd ed., 1959, section 3.3): the 150 x 150 x 10 mm plate with constant properties, no losses and a uniform
   flux on its top face, at the solver's graded plate grid and at the 0.5 s pass step (and a 4x finer step).
2. Lumped (Newtonian) cooling of the same plate by convection only (Biot number 0.003), which checks the
   exposed-face bookkeeping and the convective boundary condition.

Writes out/validate_thermal.json. Runs in about 10 s on one core.
"""
from __future__ import annotations

import json
import os

import numpy as np

import props
from thermal import WallCase, WallThermal

HERE = os.path.dirname(os.path.abspath(__file__))
K, RHO, CP = 50.0, 8000.0, 400.0  # constant test properties (W/m K, kg/m3, J/kg K)


class ConstMat:
    """Constant-property stand-in for props.Mat with the methods thermal.py uses (no melting in range)."""
    key, name, rho, eps_rad = "CONST", "constant-property test solid", RHO, 0.0

    def k(self, T):
        return np.full(np.shape(T), K)

    def H(self, T):
        return CP * np.asarray(T, float)

    def c_app(self, T):
        return np.full(np.shape(T), CP)


props.MATS["CONST"] = ConstMat()


def slab_flux(zeta, t, q, L, k=K, a=K / (RHO * CP), nterm=200):
    """Temperature rise in a slab 0<x<L, flux q into x=L, x=0 insulated; zeta = x/L (C&J sec. 3.3)."""
    n = np.arange(1, nterm + 1)[:, None]
    s = np.sum((-1.0) ** n / n ** 2 * np.exp(-a * n ** 2 * np.pi ** 2 * t / L ** 2) * np.cos(n * np.pi * zeta), 0)
    return q * t / (RHO * CP * L) + q * L / k * ((3 * zeta ** 2 - 1) / 6 - 2 / np.pi ** 2 * s)


def check_slab(dt, t_end=60.0, q=2.0e5):
    c = WallCase(mat="CONST", T_pre_C=25.0, n_layers=1, h_conv=1e-9, h_contact=1e-9, T_amb_C=25.0)
    th = WallThermal(c)
    top = th.plate_cell[:, :, -1].ravel()
    bot = th.plate_cell[:, :, 0].ravel()
    Q = np.zeros(th.N)
    Q[top] = q * th.dx[th.ci[top]] * th.dy[th.cj[top]]
    L = c.plate_t
    z_top = th.zc[th.nzp - 1] + L  # distance of the cell centers from the insulated bottom
    z_bot = th.zc[0] + L
    rows = []
    n = int(round(t_end / dt))
    for i in range(n):
        th.step(dt, Q)
        t = (i + 1) * dt
        if abs(t - round(t)) < 1e-9 and int(round(t)) in (1, 2, 5, 10, 20, 30, 60):
            Tt = float(th.T[top].mean() - 273.15 - 25.0)
            Tb = float(th.T[bot].mean() - 273.15 - 25.0)
            At = float(np.squeeze(slab_flux(z_top / L, t, q, L)))
            Ab = float(np.squeeze(slab_flux(z_bot / L, t, q, L)))
            rows.append(dict(t=t, top_model=Tt, top_exact=At, bot_model=Tb, bot_exact=Ab))
    err = max(max(abs(r["top_model"] - r["top_exact"]), abs(r["bot_model"] - r["bot_exact"])) for r in rows)
    scale = max(r["top_exact"] for r in rows)
    return dict(dt=dt, q=q, rows=rows, max_abs_err_K=err, max_rel_err=err / scale,
                top_cell_dz_mm=float(th.dz[th.nzp - 1] * 1e3), n_plate_cells_z=int(th.nzp))


def check_lumped(h=15.0, T0=400.0, t_end=1500.0, dtmax=50.0):
    c = WallCase(mat="CONST", T_pre_C=T0, n_layers=1, h_conv=h, h_contact=1e-9, T_amb_C=25.0)
    th = WallThermal(c)
    V = c.plate_L * c.plate_W / 2 * c.plate_t  # half model
    A = c.plate_L * c.plate_W / 2 + 2 * (c.plate_W / 2) * c.plate_t + c.plate_L * c.plate_t  # top, two ends, far side
    tau = RHO * CP * V / (h * A)
    Q = np.zeros(th.N)
    t, dt, rows = 0.0, 1.0, []
    while t < t_end - 1e-9:
        h_ = min(dt, t_end - t)
        th.step(h_, Q)
        t += h_
        dt = min(dt * 1.2, dtmax)
        Tm = float(np.sum(th.T * th.vol) / th.vol.sum() - 273.15)
        rows.append((t, Tm, 25.0 + (T0 - 25.0) * np.exp(-t / tau)))
    err = max(abs(a - b) for _, a, b in rows)
    return dict(h=h, dtmax=dtmax, tau_s=tau, Biot=h * c.plate_t / K, t_end=t_end, T_end_model=rows[-1][1],
                T_end_exact=rows[-1][2], max_abs_err_K=err, max_rel_err=err / (T0 - 25.0))


if __name__ == "__main__":
    out = dict(slab_dt0p5=check_slab(0.5), slab_dt0p125=check_slab(0.125), lumped_dt50=check_lumped(), lumped_dt5=check_lumped(dtmax=5.0))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "validate_thermal.json"), "w"), indent=1)
    for k_, v in out.items():
        print(k_, {kk: (round(vv, 5) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk != "rows"})
    for r in out["slab_dt0p5"]["rows"]:
        print({kk: round(vv, 3) for kk, vv in r.items()})
