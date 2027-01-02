#!/usr/bin/env python3
"""Flight, cooling, solidification and oxygen pickup of one atomized droplet (issue 456). SIMULATION.

A lumped-capacitance droplet (Biot number < 1e-3 for these sizes) leaves the plate at v0, slows by
drag in still argon and falls under gravity. It loses heat by convection (Ranz-Marshall) and radiation,
and solidifies along its alloy's Scheil curve (../data/scheil/*_scheil.csv, from scheil_powders.py):
H(T) = cp (T - Tref) + L (1 - fs(T)). No nucleation undercooling is modeled, so the fine droplets,
which undercool by 80-150 K in the literature (Trivedi 2003, doi:10.1016/S1359-6454(02)00226-4), solidify
faster and differently than shown here.

Oxygen pickup in flight is bounded by gas-phase mass transfer of O2 to the surface (Ranz-Marshall
Sherwood number, every O2 molecule that arrives reacts), integrated until the droplet is fully solid.
It is compared with a native film of thickness t on a sphere: w_O = 6 t rho_ox / (d rho_metal) x w_O
in the oxide (0.4707 for Al2O3), the model PR 194's charge_oxide_budget.py uses.

Property values are textbook-level estimates (listed in ALLOYS below with their basis), and the plate
ejection speed is unmeasured; run with --v0 to see its effect.

    python droplet_model.py            # writes ../data/droplet_model.csv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"

SIGMA = 5.670374e-8
R = 8.314462
G = 9.81
P = 101325.0
T_GAS = 300.0  # K, chamber argon

# Melt temperatures are the logged setpoints (atomizer-runs/runs.csv, PR 286). rho, cp and L are for
# the liquid; L for Al-12Si is between pure Al (397 kJ/kg) and the Si-weighted mix (~570 kJ/kg).
ALLOYS = {
    "al4047": dict(label="Al 4047", scheil="al4047_scheil.csv", T0_C=810.0, rho=2500.0, cp=1170.0, L=4.7e5,
                   eps=0.10, rho_ox=3950.0, wO_ox=0.4707, oxide="Al2O3"),
    "al6063": dict(label="Al 6063", scheil="al6063_scheil.csv", T0_C=840.0, rho=2380.0, cp=1180.0, L=3.9e5,
                   eps=0.10, rho_ox=3950.0, wO_ox=0.4707, oxide="Al2O3"),
    "nab_k7m2q9": dict(label="NAB C63000", scheil="nab_k7m2q9_scheil.csv", T0_C=1300.0, rho=6900.0, cp=540.0,
                       L=2.3e5, eps=0.20, rho_ox=3950.0, wO_ox=0.4707, oxide="Al2O3"),
}


def k_ar(T):  # W/m/K, argon thermal conductivity
    return 0.0177 * (T / 300.0) ** 0.73


def mu_ar(T):  # Pa s, argon viscosity
    return 2.27e-5 * (T / 300.0) ** 0.72


def d_o2(T):  # m2/s, O2 in Ar
    return 2.0e-5 * (T / 300.0) ** 1.75


CP_AR = 520.0
M_AR = 0.039948
M_O2 = 0.031998


def enthalpy_table(alloy: dict):
    s = pd.read_csv(DATA / "scheil" / alloy["scheil"])
    T_s = s["T_C"].to_numpy() + 273.15
    fs = s["fraction_solid"].to_numpy()
    # monotone fs(T) on a fine grid from well above the liquidus to well below the terminal temperature
    T_lo, T_hi = T_GAS, alloy["T0_C"] + 273.15 + 50.0
    T = np.linspace(T_lo, T_hi, 20001)
    order = np.argsort(T_s, kind="stable")
    Ta, fa = T_s[order], np.minimum.accumulate(fs[order])  # fs must not rise with T
    Tu, idx = np.unique(Ta, return_index=True)
    f = np.interp(T, Tu, fa[idx], left=1.0, right=0.0)
    H = alloy["cp"] * (T - T_GAS) + alloy["L"] * (1.0 - f)
    return T, H, f, float(T_s[np.argmax(fs > 1e-4)]), float(T_s[-1])


def simulate(alloy: dict, d_um: float, v0: float, x_o2: float):
    T_tab, H_tab, f_tab, T_liq, T_end = enthalpy_table(alloy)
    d = d_um * 1e-6
    rho = alloy["rho"]
    m = rho * np.pi * d ** 3 / 6.0
    A = np.pi * d ** 2

    def temp(H):
        return np.interp(H, H_tab, T_tab)

    def fsolid(H):
        return np.interp(H, H_tab, f_tab)

    def rhs(t, y):
        vx, vy, H, mO = y
        T = temp(H)
        Tf = 0.5 * (T + T_GAS)
        rho_g = P * M_AR / (R * Tf)
        v = np.hypot(vx, vy)
        Re = rho_g * v * d / mu_ar(Tf)
        Pr = CP_AR * mu_ar(Tf) / k_ar(Tf)
        Nu = 2.0 + 0.6 * Re ** 0.5 * Pr ** (1 / 3)
        h = Nu * k_ar(Tf) / d
        q = h * (T - T_GAS) + alloy["eps"] * SIGMA * (T ** 4 - T_GAS ** 4)
        Cd = 24.0 / max(Re, 1e-9) * (1 + 0.15 * Re ** 0.687)
        Fd = 0.5 * rho_g * Cd * (np.pi * d ** 2 / 4.0) * v
        ax = -Fd * vx / m
        ay = -Fd * vy / m - G
        Sc = mu_ar(Tf) / (rho_g * d_o2(Tf))
        Sh = 2.0 + 0.6 * Re ** 0.5 * Sc ** (1 / 3)
        km = Sh * d_o2(Tf) / d
        c_o2 = x_o2 * P / (R * Tf)  # mol/m3
        liquid = 1.0 if fsolid(H) < 0.999 else 0.0
        dmO = liquid * km * c_o2 * M_O2 * A / m  # kg O per kg metal per s
        return [ax, ay, -q * A / m, dmO]

    H0 = np.interp(alloy["T0_C"] + 273.15, T_tab, H_tab)
    H_solid = np.interp(T_end - 0.5, T_tab, H_tab)

    def solid(t, y):
        return y[2] - H_solid
    solid.terminal = True
    solid.direction = -1
    sol = solve_ivp(rhs, (0.0, 30.0), [v0, 0.0, H0, 0.0], events=solid, max_step=1e-4 * max(d_um / 50.0, 0.2) ** 2 + 2e-5,
                    rtol=1e-6, atol=[1e-6, 1e-6, 1e-3, 1e-12], dense_output=True)
    t = sol.t
    H = sol.y[2]
    T = temp(H)
    fs = fsolid(H)
    i_liq = int(np.argmax(T <= T_liq))
    # cooling rate of the liquid at 5 K above the liquidus, from the heat balance itself (sampling the
    # solution across the liquidus would mix in latent heat)
    i5 = max(int(np.argmax(T <= T_liq + 5.0)) - 1, 0)
    cr_liq = float(-rhs(t[i5], sol.y[:, i5])[2] / alloy["cp"])

    def t_at(fval):
        k = np.argmax(fs >= fval)
        return float(t[k]) if fs[k] >= fval else np.nan
    t_liq = float(t[i_liq])
    t50, t90, t99 = t_at(0.5), t_at(0.9), t_at(0.99)
    vx, vy = sol.y[0], sol.y[1]
    # flight path length until fully solid
    seg = np.hypot(np.diff(sol.y[0]) * np.diff(t), np.diff(sol.y[1]) * np.diff(t))
    path = float(np.sum(np.hypot(0.5 * (vx[1:] + vx[:-1]) * np.diff(t), 0.5 * (vy[1:] + vy[:-1]) * np.diff(t))))
    return dict(d_um=d_um, v0_m_s=v0, x_o2_ppm=x_o2 * 1e6, T_liquidus_C=T_liq - 273.15,
                cooling_rate_at_liquidus_K_s=cr_liq, t_to_liquidus_ms=1e3 * t_liq,
                t_liquidus_to_fs50_ms=1e3 * (t50 - t_liq), t_liquidus_to_fs90_ms=1e3 * (t90 - t_liq),
                t_liquidus_to_fs99_ms=1e3 * (t99 - t_liq), t_fully_solid_ms=1e3 * float(t[-1]),
                path_to_solid_mm=1e3 * path, O_inflight_ppm=1e6 * float(sol.y[3][-1]),
                O_film_2nm_ppm=1e6 * 6 * 2e-9 * alloy["rho_ox"] / (d * rho) * alloy["wO_ox"],
                O_film_4nm_ppm=1e6 * 6 * 4e-9 * alloy["rho_ox"] / (d * rho) * alloy["wO_ox"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--v0", type=float, nargs="*", default=[0.5, 2.0, 5.0], help="plate ejection speeds, m/s")
    ap.add_argument("--o2-ppm", type=float, nargs="*", default=[20.0, 240.0],
                    help="chamber O2 (20 ppm: typical pre-pour log; 240 ppm: mid-pour reading on Oct 27)")
    ap.add_argument("--out", type=Path, default=DATA / "droplet_model.csv")
    args = ap.parse_args(argv)
    diam = [10, 15, 20, 30, 45, 63, 90, 125, 180, 250]
    rows = []
    for key, alloy in ALLOYS.items():
        for v0 in args.v0:
            for x in args.o2_ppm:
                for d in diam:
                    r = simulate(alloy, float(d), v0, x * 1e-6)
                    rows.append({"alloy_key": key, "alloy": alloy["label"], **r})
            print(key, v0, "done", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(args.out, index=False, float_format="%.5g")
    print(df[(df.v0_m_s == 2.0) & (df.x_o2_ppm == 20.0)][["alloy", "d_um", "cooling_rate_at_liquidus_K_s",
                                                          "t_liquidus_to_fs90_ms", "t_fully_solid_ms",
                                                          "path_to_solid_mm", "O_inflight_ppm", "O_film_4nm_ppm"]].to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
