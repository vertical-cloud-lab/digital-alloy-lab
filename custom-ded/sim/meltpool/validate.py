"""Check the analytic models against published laser DED results (issue 469).

Published points (details and sources in README.md, "Validation"):
  V1 Liu et al. 2023 (UCSD), blue 450 nm blown-powder DED of pure Cu: dense (99.6 %) at 650 W
     (power as given in the PR 245 survey; spot and speed not retrieved -> typical 1 mm, 5-15 mm/s).
  V2 Yadav et al. 2024 (RRCAT), IR fiber laser, pure Cu walls on a graded Cu-SS wall: 1200 W,
     0.3 m/min, 8 g/min (spot not stated -> 1-2 mm assumed).
  V3 Karnati et al. 2019, IR 1064 nm, Cu-rich (69 wt% Cu) Cu/Ni-alloy walls: 430 W average
     (1 kW at 43 % duty, 500 Hz), 2 mm spot, 500 mm/min, 0.15 mm layer step, walls 2.0 mm wide;
     continuous 400 W gave inconsistent deposits. CuNi 70/30 is used as the proxy alloy.
  V4 Siva Prasad et al. 2020, green 515 nm: the melting fraction of the laser power was 3.6x higher
     for a Cu wall (2.66 %) than for a single clad on a Cu plate (0.73 %).
For each point the model gives the minimum delivered power for fusion with the base absorptance
and the band from the low/high absorptance, plus the absorptance it would need to just fuse at
the published power ("implied absorptance").
"""
from __future__ import annotations

import json
import os

import numpy as np

import analytic as an
from materials import ALLOYS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def wall_need(akey, sigma, v, t, h, T0=298.15, capture_g_s=None, fill=0.8):
    a = ALLOYS[akey]
    k, al, rc = a.k_avg(T0), a.alpha_avg(T0), a.rho * a.c_avg(T0)
    dT = a.Tl - T0
    pw = an.profiles("wall2d", v, sigma, k, al, rc, 6e-3, t_wall=t)
    net = an.power_for(pw, "g_depth", 0.5 * h, dT)
    # only the beam fraction that lands on the wall counts
    from scipy.special import erf
    f_on = erf((t / 2) / (np.sqrt(2) * sigma))
    mdot = capture_g_s * 1e-3 if capture_g_s is not None else a.rho * fill * t * h * v
    pp = mdot * a.melt_enthalpy(T0)
    return (net + pp) / f_on, net, pp, f_on


def plate_need(akey, sigma, v, w, h, T0=298.15):
    a = ALLOYS[akey]
    k, al, rc = a.k_avg(T0), a.alpha_avg(T0), a.rho * a.c_avg(T0)
    dT = a.Tl - T0
    pe = an.profiles("et3d", v, sigma, k, al, rc, 4e-3)
    net = max(an.power_for(pe, "g_depth", 0.5 * h, dT), an.power_for(pe, "g_width", 0.5 * w, dT))
    pp = a.rho * (2 / 3) * w * h * v * a.melt_enthalpy(T0)
    return net + pp


def main():
    rows = []
    # V1: blue, pure Cu, 650 W, dense. Small parts (1000 mm3) behave more like walls than plates.
    A = ALLOYS["Cu"].A["B450"][1]
    for v_mm in (5, 10, 15):
        for T0 in (298.15, 673.15):
            need_abs, net, pp, f = wall_need("Cu", 0.25e-3, v_mm * 1e-3, 1.0e-3, 0.5e-3, T0)
            rows.append(dict(case="V1 blue Cu (Liu 2023), 1 mm wall", v_mm_s=v_mm, T0_C=round(T0 - 273.15),
                             P_pub=650.0, outcome="dense", P_min_base=need_abs / A[1], P_min_lo=need_abs / A[2],
                             P_min_hi=need_abs / A[0], A_implied=need_abs / 650.0, A_lit=f"{A[0]}-{A[2]}"))
            need_pl = plate_need("Cu", 0.25e-3, v_mm * 1e-3, 1.0e-3, 0.5e-3, T0)
            rows.append(dict(case="V1 blue Cu (Liu 2023), thick plate", v_mm_s=v_mm, T0_C=round(T0 - 273.15),
                             P_pub=650.0, outcome="dense", P_min_base=need_pl / A[1], P_min_lo=need_pl / A[2],
                             P_min_hi=need_pl / A[0], A_implied=need_pl / 650.0, A_lit=f"{A[0]}-{A[2]}"))
    # V2: IR, pure Cu walls, 1200 W, 5 mm/s, 8 g/min (half captured, assumption)
    A = ALLOYS["Cu"].A["IR1070"][1]
    for D in (1.0e-3, 1.5e-3, 2.0e-3):
        for T0 in (298.15, 673.15):
            need_abs, net, pp, f = wall_need("Cu", D / 4, 5e-3, 1.25 * D, 0.5e-3, T0, capture_g_s=0.5 * 8 / 60)
            rows.append(dict(case=f"V2 IR Cu walls (Yadav 2024), spot {D*1e3:.1f} mm", v_mm_s=5, T0_C=round(T0 - 273.15),
                             P_pub=1200.0, outcome="walls built", P_min_base=need_abs / A[1], P_min_lo=need_abs / A[2],
                             P_min_hi=need_abs / A[0], A_implied=need_abs / 1200.0, A_lit=f"{A[0]}-{A[2]}"))
    # V3: IR, CuNi 70/30 proxy walls, 2 mm spot, 8.33 mm/s, 0.15 mm layers, 2.1 mm wall
    A = ALLOYS["CuNi70"].A["IR1070"][1]
    for T0 in (298.15, 473.15, 673.15):
        need_abs, net, pp, f = wall_need("CuNi70", 0.5e-3, 8.333e-3, 2.1e-3, 0.15e-3, T0)
        rows.append(dict(case="V3 IR Cu-30Ni-type walls (Karnati 2019)", v_mm_s=8.33, T0_C=round(T0 - 273.15),
                         P_pub=430.0, outcome="walls 2.0-2.2 mm; CW 400 W inconsistent", P_min_base=need_abs / A[1],
                         P_min_lo=need_abs / A[2], P_min_hi=need_abs / A[0], A_implied=need_abs / 430.0,
                         A_lit=f"{A[0]}-{A[2]}"))
    # V4: ratio of melting fractions wall / plate, each at its own fusion threshold (experiments are
    # run near the lowest power that gives a bead), over a grid of spot sizes and speeds (green, Cu)
    a = ALLOYS["Cu"]
    ratios = []
    h = 0.5e-3
    for D in (0.6e-3, 0.8e-3, 1.0e-3):
        for v_mm in (5, 10, 15):
            sig, v = D / 4, v_mm * 1e-3
            k, al, rc = a.k_avg(298.15), a.alpha_avg(298.15), a.rho * a.c_avg(298.15)
            dT = a.Tl - 298.15
            pe = an.profiles("et3d", v, sig, k, al, rc, 4e-3)
            t = 1.25 * D
            pw = an.profiles("wall2d", v, sig, k, al, rc, 4e-3, t_wall=t)
            P_pl = max(an.power_for(pe, "g_depth", 0.5 * h, dT), an.power_for(pe, "g_width", 0.5 * D, dT))
            P_wa = an.power_for(pw, "g_depth", 0.5 * h, dT)
            d = an.size_at(pe, "g_depth", P_pl, dT)
            w = 2 * an.size_at(pe, "g_width", P_pl, dT)
            area_plate = np.pi / 4 * w * d
            area_wall = t * 0.5 * h
            ratios.append((area_wall / P_wa) / (area_plate / P_pl))
    ratios = np.array(ratios)
    v4 = dict(case="V4 green Cu, melt fraction wall/plate at each fusion threshold (Siva Prasad 2020)",
              published=2.66 / 0.73, model_median=float(np.median(ratios)), model_min=float(ratios.min()),
              model_max=float(ratios.max()), n=int(ratios.size))
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(rows=rows, v4=v4), open(os.path.join(OUT, "validation.json"), "w"), indent=1)
    with open(os.path.join(HERE, "validation.csv"), "w") as f:
        keys = list(rows[0].keys())
        f.write(",".join(keys) + "\n")
        for r in rows:
            f.write(",".join(f"{r[k]:.4g}" if isinstance(r[k], float) else f'"{r[k]}"' for k in keys) + "\n")
    for r in rows:
        print(f"{r['case']:48s} v={r['v_mm_s']:5} T0={r['T0_C']:3d}  P_pub={r['P_pub']:6.0f}  P_min(base)={r['P_min_base']:7.0f} "
              f"[{r['P_min_lo']:6.0f}-{r['P_min_hi']:6.0f}]  A_implied={r['A_implied']:.3f} (lit {r['A_lit']})")
    print(v4)


if __name__ == "__main__":
    main()
