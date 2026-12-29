"""The lid under the deck's mirror reflection, with an absorptance that rises as the face heats in air.

Why: every lid run so far (two models of mine, one a helper wrote independently) holds the absorptance constant
through the run, and all three reports name that as the thing they could not settle. At S2 the box is in air and
the lid is new: it starts bright and oxidizes as it heats. This script takes the helper's model
(checks/lid_independent/lidmodel.py, checked there against two exact solutions) and changes one thing: the
absorptance, and with it the emissivity, follows the local face temperature.

The curve, for 304 in air at 1.07 um (Hipp, Mahrle and Beyer 2019, Materials 12, 2802, as relayed in
literature.md section C1; polished disks, not read at first hand): constant up to about 650 C, rising to 0.508 at
1000 C, and 0.653 in the liquid. Below 650 C the value is not in my notes: 0.30, 0.35 and 0.40 are tried. Between
1000 C and the liquidus I join the two published points with a straight line (my assumption).

Both melt treatments are run: A, the melt stays in place (through = back face at the liquidus); B, each cell is
removed the moment it is fully liquid (a lower bound). Emissivity = the local absorptance on the heated face and
the same curve on the back face (which is in room air). 10 W/m2K on both faces. Spot 5.29 mm (the CAD's lid height).

Run:  python lid_rising_absorptance.py   (about 6 minutes on 4 cores)
"""
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for cand in (os.path.join(HERE, "lid_independent"), HERE):
    if os.path.exists(os.path.join(cand, "lidmodel.py")):
        sys.path.insert(0, cand)
        break
from lidmodel import Model, ss304  # noqa: E402

T_FLAT, T_MID, A_MID, A_LIQ = 923.15, 1273.15, 0.508, 0.653
W_SPOT = 2.645e-3


def make_curve(a0, t_liq=1727.0):
    xs = np.array([0.0, T_FLAT, T_MID, t_liq, 1.0e5])
    ys = np.array([a0, a0, max(a0, A_MID), max(a0, A_LIQ), max(a0, A_LIQ)])
    return lambda T: np.interp(T, xs, ys)


class RisingModel(Model):
    """The helper's model with the absorbed flux and the emissivity following the local face temperature."""

    def __init__(self, mat, L, w, p_inc, a_of_T, h=10.0, **kw):
        super().__init__(mat, L, w, 1.0, eps_f=0.0, eps_b=0.0, h_f=h, h_b=h, **kw)
        self.frac = self.Qlaser.copy()          # share of the beam's power on each ring
        self.q0_inc = 2.0 * p_inc / (np.pi * w ** 2)
        self.p_inc = p_inc
        self.a_of_T = a_of_T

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
        Tf, Tb = T[:, 0], T[:, -1]
        Af, Ab = self.a_of_T(Tf), self.a_of_T(Tb)
        dE[:, 0] += self.p_inc * self.frac * Af - self.area * self.qloss(Tf, Af, self.h_f)
        dE[:, -1] -= self.area * self.qloss(Tb, Ab, self.h_b)
        return (dE / self.vol).ravel()

    def T_front(self, y):
        m = self.mat
        Tc = np.interp(y[0], m.H_tab, m.T_tab)
        kc = np.interp(y[0], m.H_tab, m.k_tab)
        A = float(self.a_of_T(Tc))
        return Tc + (A * self.q0_inc - self.qloss(Tc, A, self.h_f)) * self.dz / (2 * kc)

    def T_back(self, y):
        m = self.mat
        H0 = y[self.nz - 1]
        Tc = np.interp(H0, m.H_tab, m.T_tab)
        kc = np.interp(H0, m.H_tab, m.k_tab)
        return Tc - self.qloss(Tc, float(self.a_of_T(Tc)), self.h_b) * self.dz / (2 * kc)

    def run_B(self, t_end=300.0):
        """Explicit Euler from t = 0 with each cell removed when fully liquid (the helper's model B, re-coded here
        because its loop has the constant absorbed power built in)."""
        m = self.mat
        nr, nz = self.nr, self.nz
        H = self.y0().reshape(nr, nz).copy()
        alive = np.ones((nr, nz), dtype=bool)
        jf = np.zeros(nr, dtype=int)
        dt = self.dt_stable()
        t, area, dz = 0.0, self.area, self.dz
        cols_all = np.arange(nr)
        e_in = e_loss = e_rem = 0.0
        e0 = float(np.sum(H * self.vol))
        t_first = None
        with np.errstate(divide="ignore", invalid="ignore"):
            while t < t_end - 1e-12:
                T = np.interp(H, m.H_tab, m.T_tab)
                k = np.interp(H, m.H_tab, m.k_tab) * alive
                Fr = np.nan_to_num(self.geom_r * (T[:-1] - T[1:]) / (self.d1 / k[:-1] + self.d2 / k[1:]),
                                   nan=0.0, posinf=0.0, neginf=0.0)
                Fz = np.nan_to_num(area[:, None] * (T[:, :-1] - T[:, 1:])
                                   / (0.5 * dz * (1.0 / k[:, :-1] + 1.0 / k[:, 1:])), nan=0.0, posinf=0.0, neginf=0.0)
                dE = np.zeros_like(H)
                dE[:-1] -= Fr
                dE[1:] += Fr
                dE[:, :-1] -= Fz
                dE[:, 1:] += Fz
                cols = cols_all[jf < nz]
                jj = jf[cols]
                Tf = T[cols, jj]
                Af = self.a_of_T(Tf)
                qin = self.p_inc * self.frac[cols] * Af
                lossf = area[cols] * self.qloss(Tf, Af, self.h_f)
                dE[cols, jj] += qin - lossf
                Tb = T[:, -1]
                lossb = alive[:, -1] * area * self.qloss(Tb, self.a_of_T(Tb), self.h_b)
                dE[:, -1] -= lossb
                e_in += dt * float(np.sum(qin))
                e_loss += dt * float(np.sum(lossf) + np.sum(lossb))
                H = H + dt * dE / self.vol
                t += dt
                rm = alive & (H >= m.H_liq)
                if rm.any():
                    if t_first is None:
                        t_first = t
                    e_rem += float(np.sum(H[rm] * self.vol[rm]))
                    alive[rm] = False
                    H[rm] = 0.0
                    for i in np.nonzero(rm.any(axis=1))[0]:
                        a = np.nonzero(alive[i])[0]
                        jf[i] = a[0] if len(a) else nz
                    if jf[0] >= nz:
                        return {"t_through_B": t, "t_first_removal": t_first, "crater_cells": nz,
                                "balance": (e_in - e_loss - e_rem - (float(np.sum(H * self.vol)) - e0)) / max(e_in, 1e-9)}
        Tend = np.interp(H, m.H_tab, m.T_tab)
        return {"t_through_B": None, "t_first_removal": t_first, "crater_cells": int(jf[0]),
                "T_back_end": float(Tend[0, -1]) if alive[0, -1] else None,
                "balance": (e_in - e_loss - e_rem - (float(np.sum(H * self.vol)) - e0)) / max(e_in, 1e-9)}


def run_case(c):
    mat = ss304()
    t0 = time.time()
    mod = RisingModel(mat, c["L_mm"] * 1e-3, W_SPOT, c["P"], make_curve(c["a0"]))
    out = dict(c)
    if c["model"] == "A":
        r = mod.run_A(t_end=300.0, t_eval=[300.0])
        for kname in ("t_front_sol", "t_front_liq", "t_back_sol", "t_back_liq"):
            out[kname] = r[kname]
        if r["t_back_liq"] is None:
            out["Tf_300"] = float(mod.T_front(r["y_end"]))
            out["Tb_300"] = float(mod.T_back(r["y_end"]))
        out["ok"] = bool(r["ok"])
    else:
        out.update(mod.run_B(300.0))
    out["wall_s"] = round(time.time() - t0, 1)
    return out


def constant_check():
    """With a flat curve the subclass must reproduce the helper's own numbers (its table 4a)."""
    mat = ss304()
    rows = []
    for P, a, L, want in ((360, 0.60, 1.52, 7.75), (360, 0.80, 1.90, 7.71), (360, 0.60, 1.98, 36.1)):
        mod = RisingModel(mat, L * 1e-3, W_SPOT, P, lambda T, a=a: np.full_like(np.asarray(T, dtype=float), a))
        r = mod.run_A(t_end=300.0)
        rows.append((P, a, L, r["t_back_liq"], want))
    return rows


def fmt(v, nd=1):
    return "-" if v is None else f"{v:.{nd}f}"


if __name__ == "__main__":
    out_dir = os.path.join(HERE, "out")
    os.makedirs(out_dir, exist_ok=True)
    chk = constant_check()
    cases = []
    for a0 in (0.30, 0.35, 0.40):
        for P in (360, 225, 180, 90):
            for L in (1.52, 1.59, 1.90, 1.98):
                cases.append({"model": "A", "a0": a0, "P": P, "L_mm": L})
    for P in (360, 225, 180):
        for L in (1.52, 1.59, 1.90, 1.98):
            cases.append({"model": "B", "a0": 0.35, "P": P, "L_mm": L})
    with Pool(4) as pool:
        res = pool.map(run_case, cases, chunksize=1)
    json.dump({"constant_check": chk, "cases": res}, open(os.path.join(out_dir, "lid_rising_absorptance.json"), "w"), indent=1)

    A = {(r["a0"], r["P"], r["L_mm"]): r for r in res if r["model"] == "A"}
    B = {(r["P"], r["L_mm"]): r for r in res if r["model"] == "B"}
    lines = ["## The lid in air, with an absorptance that rises as the face heats",
             "",
             "Spot Ø5.29 mm (1/e²), 304 sheet, 300 s. The absorptance is flat up to 650 °C, rises to 0.508 at 1000 °C and "
             "to 0.653 in the liquid (Hipp and others 2019, polished 304 in air at 1.07 µm, as relayed in `literature.md`); "
             "the emissivity follows it. \"Through\" is the back face at the liquidus with the melt left in place; "
             "the last column removes each cell of melt as it forms (a lower bound).",
             "",
             "Check that the changed model is still the helper's: with a flat curve it gives "
             + "; ".join(f"{fmt(t, 2)} s where the helper's table has {w} s ({P} W, {a}, {L} mm)" for P, a, L, t, w in chk) + ".",
             "",
             "| Power on the lid, W (the laser's step) | Sheet, mm | Cold absorptance 0.30: through, s | 0.35: face starts to melt, s | 0.35: through, s | 0.40: through, s | 0.35, melt removed as it forms: through, s |",
             "|---|---|---|---|---|---|---|"]
    step = {360: "400 W", 225: "the recipe's 250 W", 180: "200 W", 90: "100 W"}

    def cellA(a0, P, L):
        r = A[(a0, P, L)]
        if r["t_back_liq"] is not None:
            return f"{r['t_back_liq']:.1f}"
        return f"holds (back {r['Tb_300']:.0f} K)"

    def cellB(P, L):
        r = B.get((P, L))
        if r is None:
            return "not run"
        if r["t_through_B"] is not None:
            return f"{r['t_through_B']:.1f}"
        return "holds" + (f" (crater {100 * r['crater_cells'] / 12:.0f} % of the thickness)" if r["crater_cells"] else "")

    for P in (360, 225, 180, 90):
        for L in (1.52, 1.59, 1.90, 1.98):
            r35 = A[(0.35, P, L)]
            lines.append(f"| {P} ({step[P]}) | {L:.2f} | {cellA(0.30, P, L)} | {fmt(r35['t_front_sol'])} | {cellA(0.35, P, L)} | "
                         f"{cellA(0.40, P, L)} | {cellB(P, L)} |")
    lines += ["",
              "Limits: one published curve, for polished disks heated for 5 s, relayed and not read at first hand; the "
              "straight line between its two points is mine; real sheet (the box's No. 3 polish) starts from an unknown "
              "value; no test exists at these conditions. The melt-removed runs use explicit time steps from the start "
              "and converge from below on finer meshes, as the helper's did."]
    open(os.path.join(out_dir, "lid_rising_absorptance.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
