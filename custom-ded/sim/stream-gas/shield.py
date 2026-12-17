"""Oxygen at the melt pool under a coaxial DED nozzle: jet-entrainment ("stagnation mixing") model (issue 469).

The gas that reaches the pool (the stagnation point under the nozzle) is a mix of
  (a) the central (shield) gas jet, whose centerline is pure nozzle gas inside its potential core and is
      diluted beyond it as a self-similar round jet: X_s = 1 - K d*/x, K = 5.0, d* = D sqrt(rho_j/rho_a)
      (Thring & Newby 1953 effective diameter; K is an estimate within the 4.4-5.6 range of round-jet data,
      Pope 2000 "Turbulent Flows" Ch. 5); the stagnation point takes the free-jet value at x = H (impinging-jet
      correction: the impingement zone, about 1.2 D deep, adds little mixing on the axis);
  (b) the carrier gas (four round jets, or an annular sheet), which entrains surrounding gas on its way to the
      focus: round jets by Ricou & Spalding (1961, J. Fluid Mech. 11:21, doi:10.1017/S0022112061000834),
      m/m0 = 0.32 (s/d) sqrt(rho_a/rho_j); a thin annular sheet as a plane jet, Q/Q0 = 0.62 sqrt(s/b0)
      (Albertson et al. 1950, Trans. ASCE 115:639). A fraction PHI = 0.5 of what a carrier jet entrains is
      ambient gas, the rest central argon (estimate). Thin, slow carrier jets are laminar and entrain far less:
      the turbulent entrainment is multiplied by eta(Re) = 1 / (1 + (Re_t/Re)^n), with Re_t and n fitted to the
      open-air O2 measurements of Keller et al. 2023 (Appl. Sci. 13:9470, doi:10.3390/app13169470).
The two streams share the stagnation point in proportion to their axial momentum fluxes (estimate).

Pool O2 = X_amb * O2_ambient + (1 - X_amb) * O2_supply.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize

R_U = 8.314462
M_AR, M_AIR = 0.039948, 0.028965
MU_AR = 2.23e-5
K_C = 5.0
PHI = 0.5
O2_AIR = 209_460.0  # ppm


def gas(P, T=293.0):
    rho_ar = P * M_AR / (R_U * T)
    rho_air = P * M_AIR / (R_U * T)
    return rho_ar, rho_air, MU_AR / rho_ar


def actual(lpm_std, P, T=293.0):
    """Standard L/min (20 C, 101.325 kPa) to actual m3/s."""
    return lpm_std / 60e3 * (101.325e3 / P) * (T / 293.0)


def eta(Re, Re_t, n):
    return 1.0 / (1.0 + (Re_t / np.maximum(Re, 1e-9)) ** n)


@dataclass
class Head:
    kind: str = "4jet"  # "4jet" (round carrier jets) or "annular" (carrier sheet)
    n_jets: int = 4
    d_jet: float = 1.2e-3  # round carrier jet bore (estimate for the lab's 4-jet head)
    gap: float = 0.2e-3  # annular sheet gap
    R_ring: float = 3.5e-3  # annular exit radius
    theta_deg: float = 27.5
    D_c: float = 5e-3  # central gas exit diameter (estimate)
    recess: float = 0.0  # central exit height above the carrier exits


def model(head: Head, carrier_lpm, shield_lpm, H, P=86e3, Re_t=1400.0, n=5.6, phi=PHI, detail=False):
    rho_ar, rho_air, nu = gas(P)
    th = np.radians(head.theta_deg)
    Qc, Qs = actual(carrier_lpm, P), actual(shield_lpm, P)
    s = H / np.cos(th)
    if head.kind == "4jet":
        A = head.n_jets * np.pi * head.d_jet ** 2 / 4
        Uc = Qc / A
        Re = Uc * head.d_jet / nu
        m = max(1.0, 0.32 * s / head.d_jet * np.sqrt(rho_air / rho_ar))
    else:
        A = 2 * np.pi * head.R_ring * head.gap
        Uc = Qc / A
        Re = Uc * 2 * head.gap / nu
        m = max(1.0, 0.62 * np.sqrt(s / head.gap))
    fe = 1.0 - 1.0 / m
    Mc = rho_ar * Qc * Uc * np.cos(th)
    As = np.pi * head.D_c ** 2 / 4
    Us = Qs / As if Qs > 0 else 0.0
    Ms = rho_ar * Qs * Us
    wc = Mc / (Mc + Ms) if (Mc + Ms) > 0 else 0.0
    dstar = head.D_c * np.sqrt(rho_ar / rho_air)
    xs = H + head.recess
    Xs = 0.0 if xs <= K_C * dstar else 1.0 - K_C * dstar / xs
    if Qs <= 0:
        Xs = 1.0
    et = eta(Re, Re_t, n)
    X = wc * et * phi * fe + (1 - wc) * Xs
    if detail:
        return dict(X=X, wc=wc, eta=et, fe=fe, Re_carrier=Re, U_carrier=Uc, U_shield=Us, Xs=Xs,
                    core_len_mm=K_C * dstar * 1e3)
    return X


def pool_o2(X, amb_ppm, supply_ppm=5.0):
    return X * amb_ppm + (1 - X) * supply_ppm


# --------------------------------------------------------------------------------------------------
# Keller et al. 2023 (Appl. Sci. 13:9470): Fraunhofer ILT Coax 40S, 200 um annular cavity, stand-off 7 mm,
# argon carrier and shield, gas only, Dansensor ISM-3 through a 1/16 in. tube at the work plane (open air,
# center values read from their Figs. 10-11, approximate): shield 7.5 L/min -> about 250 / 6,600 / 38,000 ppm
# at carrier 4 / 8 / 12 L/min; shield >= 15 L/min -> near zero. Ring radius 3.5 mm and central aperture 4 mm are
# estimates (not in the paper). Lab pressure in Zurich about 96 kPa (estimate, ~430 m).
KELLER_HEAD = Head(kind="annular", gap=0.2e-3, R_ring=3.5e-3, theta_deg=25.0, D_c=4e-3)
KELLER_P = 96e3
KELLER_PTS = [(4.0, 7.5, 250.0), (8.0, 7.5, 6600.0), (12.0, 7.5, 38000.0)]
KELLER_CHECK = [(4.0, 15.0, "near zero on a 40,000 ppm axis"), (4.0, 22.5, "near zero"), (4.0, 30.0, "near zero")]
# Keller inside an argon chamber (<150 ppm after 10 min of argon): center 165-130 ppm at shield 7.5, 120-100 at 15,
# 95-85 at 22.5, 55-45 at 30 L/min (their Fig. 13, approximate; carrier not restated, 4 L/min assumed).
KELLER_CHAMBER = [(7.5, 147.5), (15.0, 110.0), (22.5, 90.0), (30.0, 50.0)]


def fit_keller(supply_ppm=5.0):
    def loss(p):
        Re_t, n = np.exp(p[0]), p[1]
        e = 0.0
        for qc, qs, meas in KELLER_PTS:
            X = model(KELLER_HEAD, qc, qs, 7e-3, P=KELLER_P, Re_t=Re_t, n=n)
            e += (np.log(pool_o2(X, O2_AIR, supply_ppm)) - np.log(meas)) ** 2
        return e
    best = None
    for Re0 in (600.0, 1000.0, 1500.0, 2500.0):
        for n0 in (2.0, 4.0, 6.0):
            r = minimize(loss, [np.log(Re0), n0], method="Nelder-Mead", options=dict(xatol=1e-6, fatol=1e-10, maxiter=4000))
            if best is None or r.fun < best.fun:
                best = r
    return float(np.exp(best.x[0])), float(best.x[1]), float(best.fun)


# Zhang et al. 2023, Int. J. Adv. Manuf. Technol., doi:10.1007/s00170-023-11995-w (preprint rs-2254578, CC BY):
# double coaxial shield, outlets 16.5 / 30 mm, stand-off 20.5 mm, total flow 10 -> 48 L/min gives 23,400 -> 370 ppm
# at the center. The central nozzle's own gas is not given, so only the shield part can be modeled.
ZHANG = [((10.0, 0.0), 23400.0), ((12.0, 2.0), 15800.0), ((14.0, 4.0), 5600.0), ((17.0, 7.0), 1170.0),
         ((20.0, 10.0), 1000.0), ((23.0, 13.0), 420.0), ((29.0, 19.0), 370.0)]
