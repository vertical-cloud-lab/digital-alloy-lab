#!/usr/bin/env python
"""Independent axisymmetric (r, z) finite-volume enthalpy model of a stationary
Gaussian laser spot on a metal sheet.  Written from scratch for the lid check.

State variable: volumetric enthalpy H [J/m3] per cell (exactly conservative).
T(H) and k(H) come from 1 K tables.  Latent heat is spread linearly between
solidus and liquidus.  Heated face is z = 0, back face is z = L.

Model A (melt stays): stiff ODE integration (LSODA, banded Jacobian) with events.
Model B (melt removed as it forms): explicit stepping, a cell is deleted when it
is fully liquid (H >= H_liq), the beam then lands on the next cell of the column.
"""
import numpy as np
from scipy.integrate import solve_ivp

SIGMA = 5.670374419e-8
T_AMB = 293.0


class Material:
    def __init__(self, name, rho, Tcp, cp, Tk, k, T_sol, T_liq, Lf, cp_liq, k_liq,
                 Tmax=8000.0):
        self.name = name
        self.rho = rho
        self.T_sol = T_sol
        self.T_liq = T_liq
        self.Lf = Lf
        T = np.arange(200.0, Tmax + 0.5, 1.0)
        cp_s = np.interp(T, Tcp, cp)
        k_s = np.interp(T, Tk, k)
        fl = np.clip((T - T_sol) / (T_liq - T_sol), 0.0, 1.0)
        cpT = (1 - fl) * cp_s + fl * cp_liq
        kT = (1 - fl) * k_s + fl * k_liq
        h = np.concatenate([[0.0], np.cumsum(0.5 * (cpT[1:] + cpT[:-1]) * np.diff(T))])
        h = h + Lf * fl
        h = h - np.interp(T_AMB, T, h)
        self.T_tab = T
        self.h_tab = h                # J/kg above 293 K
        self.H_tab = rho * h          # J/m3
        self.k_tab = kT
        self.cp_tab = cpT
        self.H_sol = float(np.interp(T_sol, T, self.H_tab))
        self.H_liq = float(np.interp(T_liq, T, self.H_tab))
        self.alpha_max = float(np.max(kT / (rho * cpT)))

    def T_of_H(self, H):
        return np.interp(H, self.H_tab, self.T_tab)

    def k_of_H(self, H):
        return np.interp(H, self.H_tab, self.k_tab)

    def H_of_T(self, T):
        return np.interp(T, self.T_tab, self.H_tab)

    def k_of_T(self, T):
        return np.interp(T, self.T_tab, self.k_tab)


def ss304(k_liq=28.0, k_scale=1.0, cp_scale=1.0, Lf=270e3, T_sol=1673.0, T_liq=1727.0):
    """304 stainless, from memory (Mills 2002-like table; close to Kim 1975 ANL-75-55)."""
    Tcp = np.array([298, 373, 473, 573, 673, 773, 873, 973, 1073, 1173, 1273, 1373, 1473, 1573, 1673.0])
    cp = np.array([480, 500, 530, 540, 560, 570, 595, 600, 620, 630, 640, 660, 670, 690, 700.0]) * cp_scale
    Tk = np.array([298.0, 1673.0])
    k = np.array([14.8, 33.5]) * k_scale
    return Material("304", 7900.0, Tcp, cp, Tk, k, T_sol, T_liq, Lf, 800.0 * cp_scale, k_liq * k_scale)


def mild_steel(k_liq=35.0, Lf=250e3, T_sol=1768.0, T_liq=1798.0):
    """Low-carbon steel (1.0332 class).  Eurocode 3 (EN 1993-1-2) cp and k to 1200 C,
    extended to the melting range by me (cp 650 -> 720 J/kgK, k 27.3 -> 33 W/mK)."""
    th = np.arange(20.0, 1200.0 + 0.5, 1.0)
    with np.errstate(divide="ignore"):
        cp = np.where(th < 600, 425 + 0.773 * th - 1.69e-3 * th**2 + 2.22e-6 * th**3,
             np.where(th < 735, 666 + 13002.0 / (738.0 - th),
             np.where(th < 900, 545 + 17820.0 / (th - 731.0), 650.0)))
    Tcp = np.concatenate([th + 273.15, [T_sol]])
    cpv = np.concatenate([cp, [720.0]])
    k = np.where(th < 800, 54.0 - 3.33e-2 * th, 27.3)
    Tk = np.concatenate([th + 273.15, [T_sol]])
    kv = np.concatenate([k, [33.0]])
    return Material("mild", 7850.0, Tcp, cpv, Tk, kv, T_sol, T_liq, Lf, 820.0, k_liq)


def const_material(k=25.0, cp=600.0, rho=7900.0):
    """Constant properties, no phase change (for the analytic checks)."""
    return Material("const", rho, np.array([200.0, 7000.0]), np.array([cp, cp]),
                    np.array([200.0, 7000.0]), np.array([k, k]), 7500.0, 7501.0, 0.0, cp, k)


class Model:
    def __init__(self, mat, L, w, P_abs, eps_f=0.0, eps_b=0.0, h_f=0.0, h_b=0.0,
                 nz=12, n_per_w=16, r_fine_w=3.0, growth=1.08, R=0.2,
                 profile="gauss", T0=T_AMB, T_amb=T_AMB):
        self.mat = mat
        self.L = L
        self.w = w
        self.P_abs = P_abs
        self.eps_f, self.eps_b, self.h_f, self.h_b = eps_f, eps_b, h_f, h_b
        self.T0, self.T_amb = T0, T_amb
        self.nz = nz
        dr0 = w / n_per_w
        nf = int(round(r_fine_w * n_per_w))
        edges = list(np.arange(nf + 1) * dr0)
        dr = dr0
        while edges[-1] < R:
            dr *= growth
            edges.append(edges[-1] + dr)
        re = np.array(edges)
        self.re = re
        self.nr = len(re) - 1
        self.rc = 0.5 * (re[1:] + re[:-1])
        self.rc[0] = 0.5 * re[1]
        self.dz = L / nz
        self.zc = (np.arange(nz) + 0.5) * self.dz
        self.area = np.pi * (re[1:]**2 - re[:-1]**2)             # annulus face area
        self.vol = self.area[:, None] * self.dz * np.ones((1, nz))
        rf = re[1:-1]
        self.geom_r = (2 * np.pi * rf * self.dz)[:, None]
        self.d1 = (rf - self.rc[:-1])[:, None]
        self.d2 = (self.rc[1:] - rf)[:, None]
        if profile == "gauss":
            # exact annulus integrals of 2P/(pi w^2) exp(-2 r^2 / w^2)
            self.Qlaser = P_abs * (np.exp(-2 * re[:-1]**2 / w**2) - np.exp(-2 * re[1:]**2 / w**2))
            self.q0 = 2 * P_abs / (np.pi * w**2)
        elif profile == "tophat":
            # uniform over radius w (here w is the top-hat radius)
            a_in = np.clip(re, 0, w)
            self.Qlaser = P_abs * (a_in[1:]**2 - a_in[:-1]**2) / w**2
            self.q0 = P_abs / (np.pi * w**2)
        else:
            raise ValueError(profile)
        self.dr_min = dr0

    # ---------------- surface loss ----------------
    def qloss(self, T, eps, h):
        return eps * SIGMA * (T**4 - self.T_amb**4) + h * (T - self.T_amb)

    # ---------------- model A right-hand side ----------------
    def rhs(self, y):
        m = self.mat
        H = y.reshape(self.nr, self.nz)
        T = np.interp(H, m.H_tab, m.T_tab)
        k = np.interp(H, m.H_tab, m.k_tab)
        Fr = self.geom_r * (T[:-1] - T[1:]) / (self.d1 / k[:-1] + self.d2 / k[1:])
        Fz = self.area[:, None] * (T[:, :-1] - T[:, 1:]) / (0.5 * self.dz * (1.0 / k[:, :-1] + 1.0 / k[:, 1:]))
        dE = np.zeros_like(H)
        dE[:-1] -= Fr
        dE[1:] += Fr
        dE[:, :-1] -= Fz
        dE[:, 1:] += Fz
        Tf = T[:, 0]
        Tb = T[:, -1]
        dE[:, 0] += self.Qlaser - self.area * self.qloss(Tf, self.eps_f, self.h_f)
        dE[:, -1] -= self.area * self.qloss(Tb, self.eps_b, self.h_b)
        return (dE / self.vol).ravel()

    def loss_power(self, y):
        m = self.mat
        H = y.reshape(self.nr, self.nz)
        T = np.interp(H, m.H_tab, m.T_tab)
        return float(np.sum(self.area * (self.qloss(T[:, 0], self.eps_f, self.h_f)
                                         + self.qloss(T[:, -1], self.eps_b, self.h_b))))

    def energy(self, y):
        return float(np.sum(y.reshape(self.nr, self.nz) * self.vol))

    # surface temperatures at r = 0 (half-cell extrapolation)
    def T_front(self, y):
        m = self.mat
        H0 = y[0]
        Tc = np.interp(H0, m.H_tab, m.T_tab)
        kc = np.interp(H0, m.H_tab, m.k_tab)
        return Tc + (self.q0 - self.qloss(Tc, self.eps_f, self.h_f)) * self.dz / (2 * kc)

    def T_back(self, y):
        m = self.mat
        H0 = y[self.nz - 1]
        Tc = np.interp(H0, m.H_tab, m.T_tab)
        kc = np.interp(H0, m.H_tab, m.k_tab)
        return Tc - self.qloss(Tc, self.eps_b, self.h_b) * self.dz / (2 * kc)

    def y0(self):
        return np.full(self.nr * self.nz, float(self.mat.H_of_T(self.T0)))

    # ---------------- model A driver ----------------
    def run_A(self, t_end=300.0, rtol=1e-6, atol=1e2, t_eval=None, stop_at_through=True,
              y_start=None, t_start=0.0, max_step=np.inf, H_event=None):
        m = self.mat
        if H_event is None:
            H_event = m.H_liq

        def mk(fn, terminal=False):
            def e(t, y):
                return fn(y)
            e.terminal = terminal
            e.direction = 1.0
            return e

        evs = [mk(lambda y: self.T_front(y) - m.T_sol),
               mk(lambda y: self.T_front(y) - m.T_liq),
               mk(lambda y: y[0] - H_event),
               mk(lambda y: self.T_back(y) - m.T_sol),
               mk(lambda y: self.T_back(y) - m.T_liq, terminal=stop_at_through)]
        y0 = self.y0() if y_start is None else y_start
        te = None
        if t_eval is not None:
            te = sorted(set([float(t) for t in t_eval if t_start < t < t_end] + [float(t_end)]))
        sol = solve_ivp(lambda t, y: self.rhs(y), (t_start, t_end), y0, method="LSODA",
                        lband=self.nz, uband=self.nz, rtol=rtol, atol=atol,
                        events=evs, t_eval=te, max_step=max_step)
        out = {"ok": sol.status >= 0, "nfev": sol.nfev}
        names = ["t_front_sol", "t_front_liq", "t_cell0_liq", "t_back_sol", "t_back_liq"]
        for n, tev in zip(names, sol.t_events):
            out[n] = float(tev[0]) if len(tev) else None
        out["y_cell0_liq"] = sol.y_events[2][0].copy() if len(sol.t_events[2]) else None
        ysamp = np.asarray(sol.y)
        tsamp = np.asarray(sol.t)
        if sol.status == 1:      # stopped by the terminal event (back face at the liquidus)
            out["y_end"] = sol.y_events[4][0].copy()
            out["t_last"] = float(sol.t_events[4][0])
        else:
            out["y_end"] = ysamp[:, -1].copy()
            out["t_last"] = float(tsamp[-1])
        if t_eval is not None:
            n = len(tsamp)
            out["t_eval"] = tsamp.copy()
            out["Tf_eval"] = np.array([self.T_front(ysamp[:, i]) for i in range(n)])
            out["Tb_eval"] = np.array([self.T_back(ysamp[:, i]) for i in range(n)])
        out["sol"] = sol
        return out

    # ---------------- explicit Euler (model A or B) ----------------
    def dt_stable(self, safety=0.8):
        return safety / (2 * self.mat.alpha_max * (1 / self.dr_min**2 + 1 / self.dz**2))

    def run_explicit(self, t_end, y_start=None, t_start=0.0, remove_melt=False, f_remove=1.0,
                     dt=None, record_every=None, stop_at_through=True, back_T_stop=None):
        """Explicit Euler.  remove_melt=False: model A.  remove_melt=True: model B, a cell is
        deleted when H >= H_sol + f_remove*(H_liq - H_sol).  Returns dict."""
        m = self.mat
        nr, nz = self.nr, self.nz
        H = (self.y0() if y_start is None else y_start.copy()).reshape(nr, nz).copy()
        alive = np.ones((nr, nz), dtype=bool)
        jf = np.zeros(nr, dtype=int)
        H_rm = m.H_sol + f_remove * (m.H_liq - m.H_sol)
        if dt is None:
            dt = self.dt_stable()
        t = t_start
        E_in = 0.0
        E_loss = 0.0
        E_removed = 0.0
        E0 = float(np.sum(H * self.vol))
        res = {"t_front_sol": None, "t_front_liq": None, "t_back_sol": None, "t_back_liq": None,
               "t_through_B": None, "t_first_removal": None, "hist": []}
        area = self.area
        cols_all = np.arange(nr)
        nstep = 0
        dz = self.dz
        Tprev_f = Tprev_b = None
        with np.errstate(divide="ignore", invalid="ignore"):
            while t < t_end - 1e-12:
                T = np.interp(H, m.H_tab, m.T_tab)
                k = np.interp(H, m.H_tab, m.k_tab)
                if remove_melt:
                    k = k * alive
                Fr = self.geom_r * (T[:-1] - T[1:]) / (self.d1 / k[:-1] + self.d2 / k[1:])
                Fz = area[:, None] * (T[:, :-1] - T[:, 1:]) / (0.5 * dz * (1.0 / k[:, :-1] + 1.0 / k[:, 1:]))
                if remove_melt:
                    Fr = np.nan_to_num(Fr, nan=0.0, posinf=0.0, neginf=0.0)
                    Fz = np.nan_to_num(Fz, nan=0.0, posinf=0.0, neginf=0.0)
                dE = np.zeros_like(H)
                dE[:-1] -= Fr
                dE[1:] += Fr
                dE[:, :-1] -= Fz
                dE[:, 1:] += Fz
                if remove_melt:
                    cols = cols_all[jf < nz]
                    jj = jf[cols]
                    Tf = T[cols, jj]
                    lossf = area[cols] * self.qloss(Tf, self.eps_f, self.h_f)
                    dE[cols, jj] += self.Qlaser[cols] - lossf
                    lossb = alive[:, -1] * area * self.qloss(T[:, -1], self.eps_b, self.h_b)
                    dE[:, -1] -= lossb
                    E_in += dt * float(np.sum(self.Qlaser[cols]))
                    E_loss += dt * float(np.sum(lossf) + np.sum(lossb))
                else:
                    lossf = area * self.qloss(T[:, 0], self.eps_f, self.h_f)
                    lossb = area * self.qloss(T[:, -1], self.eps_b, self.h_b)
                    dE[:, 0] += self.Qlaser - lossf
                    dE[:, -1] -= lossb
                    E_in += dt * self.P_abs_grid()
                    E_loss += dt * float(np.sum(lossf) + np.sum(lossb))
                H = H + dt * dE / self.vol
                t += dt
                nstep += 1
                if remove_melt:
                    rm = alive & (H >= H_rm)
                    if rm.any():
                        if res["t_first_removal"] is None:
                            res["t_first_removal"] = t
                        E_removed += float(np.sum(H[rm] * self.vol[rm]))
                        alive[rm] = False
                        H[rm] = 0.0
                        for i in np.nonzero(rm.any(axis=1))[0]:
                            a = np.nonzero(alive[i])[0]
                            jf[i] = a[0] if len(a) else nz
                        if jf[0] >= nz:
                            res["t_through_B"] = t
                            if stop_at_through:
                                break
                else:
                    y = H.ravel()
                    Tfs = self.T_front(y)
                    Tbs = self.T_back(y)
                    for nm, val, thr in (("t_front_sol", Tfs, m.T_sol), ("t_front_liq", Tfs, m.T_liq),
                                         ("t_back_sol", Tbs, m.T_sol), ("t_back_liq", Tbs, m.T_liq)):
                        if res[nm] is None and val >= thr:
                            prev = Tprev_f if nm.startswith("t_front") else Tprev_b
                            if prev is not None and val > prev:
                                res[nm] = t - dt * (val - thr) / (val - prev)
                            else:
                                res[nm] = t
                    Tprev_f, Tprev_b = Tfs, Tbs
                    if res["t_back_liq"] is not None and stop_at_through:
                        break
                if record_every and nstep % record_every == 0:
                    if remove_melt:
                        Tc = np.interp(H[0, min(jf[0], nz - 1)], m.H_tab, m.T_tab)
                        Tb = np.interp(H[0, -1], m.H_tab, m.T_tab)
                        res["hist"].append((t, int(jf[0]), float(Tc), float(Tb)))
                    else:
                        res["hist"].append((t, float(self.T_front(H.ravel())), float(self.T_back(H.ravel()))))
        res["t_end"] = t
        res["nstep"] = nstep
        res["dt"] = dt
        res["H"] = H
        res["alive"] = alive
        res["jf"] = jf
        res["E_in"] = E_in
        res["E_loss"] = E_loss
        res["E_removed"] = E_removed
        res["E_store"] = float(np.sum(H * self.vol)) - E0
        Tend = np.interp(H, m.H_tab, m.T_tab)
        res["T_back_center_end"] = float(Tend[0, -1]) if alive[0, -1] else None
        res["crater_depth_cells"] = int(jf[0])
        res["T_frontcell_end"] = float(Tend[0, min(jf[0], nz - 1)])
        return res

    def P_abs_grid(self):
        return float(np.sum(self.Qlaser))
