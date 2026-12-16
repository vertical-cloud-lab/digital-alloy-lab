"""Argon flow purge of the DED chamber and door-seal leakage (issue 469).

1. Purge from air to 500 and 100 ppm O2:
   - well-mixed (dilution) purge, C(t) = Cin + (C0 - Cin) exp(-eps Q t / V), with a mixing efficiency eps
     (1 = well mixed; < 1 = short-circuiting; > 1 = partial displacement, argon in low and out high);
   - a two-zone model (a dead pocket of volume fraction f exchanging with the swept zone at beta Q), which gives
     the slow tail that a single eps cannot.
2. Leakage at a door-seal gap: plane Poiseuille flow through a gap of height h, depth Ls and length (door
   perimeter) Lp, q = Lp h^3 dP / (12 mu Ls); oxygen back-diffusion against the outflow through the gap,
   J = u C_air / (exp(Pe) - 1) per unit area, Pe = u Ls / D (1D advection-diffusion); steady chamber O2 from the
   balance with the process flow. Argon's extra weight lowers the overpressure at the top of the door by
   (rho_Ar - rho_air) g h.
Writes out/purge.json; tables go in README.md.
"""
from __future__ import annotations

import json
import os

import numpy as np
from scipy.linalg import expm

HERE = os.path.dirname(os.path.abspath(__file__))
P_LAB = 86.0e3  # Pa, Provo (estimate, standard atmosphere at about 1,400 m)
ACT_PER_STD = 101.325e3 / P_LAB  # actual liters at the lab (20 C) per standard liter (20 C, 1 atm)
C0 = 209_460.0  # ppm O2 in air
SUPPLY = {"welding grade 99.996 % (5 ppm O2, estimate)": 5.0, "UHP 99.999 % (1 ppm O2, estimate)": 1.0}
V_TASK = 0.40  # m3, the task's chamber
# design/gas_budget.py: chamber 0.850 x 0.750 x 0.600 m less 0.020 m3 of parts plus the extended bellows
V_DESIGN = 0.850 * 0.750 * 0.600 - 0.020 + np.pi / 4 * 0.22 ** 2 * 0.26
FLOWS = (50.0, 100.0, 200.0)  # standard L/min
MU_AIR, D_O2 = 1.8e-5, 2.0e-5 * (101.325e3 / P_LAB)  # O2 diffusivity in Ar/air at 20 C, 1 atm about 0.20 cm2/s


def well_mixed(V, Q_std, target, cin, eps=1.0):
    Qa = Q_std / 1e3 * ACT_PER_STD  # actual m3/min
    n = np.log((C0 - cin) / (target - cin)) / eps
    t = n * V / Qa
    return dict(volume_changes=n * eps, minutes=t, argon_std_m3=t * Q_std / 1e3)


def two_zone(V, Q_std, target, cin, f_dead=0.15, beta=0.05, tmax=600.0):
    """Swept zone (1-f)V, dead pocket fV exchanging beta*Q with it. Returns minutes to reach target at the outlet."""
    Qa = Q_std / 1e3 * ACT_PER_STD
    V1, V2, Qx = (1 - f_dead) * V, f_dead * V, beta * Qa
    A = np.array([[-(Qa + Qx) / V1, Qx / V1], [Qx / V2, -Qx / V2]])
    b = np.array([Qa * cin / V1, 0.0])
    # augmented system for the constant source
    M = np.zeros((3, 3)); M[:2, :2] = A; M[:2, 2] = b
    x0 = np.array([C0, C0, 1.0])
    ts = np.linspace(0, tmax, 6001)
    E = expm(M * (ts[1] - ts[0]))
    x = x0.copy(); out = []
    for t in ts:
        out.append(x[0])
        x = E @ x
    out = np.array(out)
    hit = np.nonzero(out <= target)[0]
    t = float(ts[hit[0]]) if len(hit) else float("nan")
    return dict(minutes=t, argon_std_m3=t * Q_std / 1e3 if np.isfinite(t) else float("nan"))


def gap_flow(h, dP, Ls=0.015, Lp=2.5):
    """Volumetric flow (m3/s) through a door-seal gap of height h (m) for overpressure dP (Pa)."""
    return Lp * h ** 3 * dP / (12 * MU_AIR * Ls)


def chamber_o2_with_gap(h, dP, Q_proc_std=25.0, cin=5.0, Ls=0.015, Lp=2.5):
    """Steady chamber O2 (ppm) with process flow Q_proc and a door gap at overpressure dP (negative = suction)."""
    Qp = Q_proc_std / 60e3 * ACT_PER_STD  # actual m3/s
    A = Lp * h
    q = gap_flow(h, abs(dP), Ls, Lp)
    u = q / A if A > 0 else 0.0
    if dP < 0:  # air flows in: advection plus diffusion through the gap, J = u A C0 / (1 - exp(-Pe))
        Pe = u * Ls / D_O2
        J = D_O2 * C0 / Ls * A if Pe < 1e-9 else u * C0 * A / -np.expm1(-min(Pe, 700.0))
        return (Qp * cin + J) / (Qp + q)
    Pe = u * Ls / D_O2
    if Pe < 1e-9:
        J = D_O2 * C0 / Ls * A  # pure diffusion, ppm m3/s
    else:
        J = u * C0 / np.expm1(min(Pe, 700.0)) * A
    return (Qp * cin + J) / Qp


def main():
    res = dict(V_design_m3=V_DESIGN, purge={}, two_zone={}, gap={})
    for V, lab in ((V_TASK, "0.40 m3 (task)"), (V_DESIGN, f"{V_DESIGN:.3f} m3 (design gas volume)")):
        for target in (500.0, 100.0):
            for sname, cin in SUPPLY.items():
                for eps in (0.5, 0.7, 1.0, 1.5):
                    for Q in FLOWS:
                        res["purge"][f"{lab}|{target:.0f}|{sname}|eps{eps}|Q{Q:.0f}"] = well_mixed(V, Q, target, cin, eps)
            for Q in FLOWS:
                for f, b in ((0.10, 0.10), (0.15, 0.05), (0.25, 0.02)):
                    res["two_zone"][f"{lab}|{target:.0f}|f{f}|b{b}|Q{Q:.0f}"] = two_zone(V, Q, target, 5.0, f, b)
    rho_ar = P_LAB * 0.039948 / (8.314 * 293.0)
    rho_air = P_LAB * 0.028965 / (8.314 * 293.0)
    res["stack_dP_Pa"] = (rho_ar - rho_air) * 9.81 * 0.6
    for h in (0.05e-3, 0.1e-3, 0.2e-3, 0.5e-3, 1.0e-3):
        for dP in (-1.0, 0.0, 1.0, 3.0, 10.0, 30.0):
            res["gap"][f"h{h * 1e3:.2f}|dP{dP:+.0f}"] = dict(
                leak_out_lpm=gap_flow(h, max(dP, 0.0)) * 60e3, o2_ppm=chamber_o2_with_gap(h, dP))
    return res


if __name__ == "__main__":
    r = main()
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(r, open(os.path.join(HERE, "out", "purge.json"), "w"), indent=1)
    for k, v in r["purge"].items():
        if "|eps1.0|" in k and "welding" in k:
            print(k, {a: round(b, 2) for a, b in v.items()})
    for k, v in r["two_zone"].items():
        print("two-zone", k, {a: round(b, 1) for a, b in v.items()})
    print("stack dP (Pa)", round(r["stack_dP_Pa"], 2))
    for k, v in r["gap"].items():
        print("gap", k, {a: round(b, 3) for a, b in v.items()})
