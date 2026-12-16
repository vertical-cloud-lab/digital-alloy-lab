"""How far 200 W reaches for aluminum alloys (issue 450): melt pools, cooling rates and LPBF windows.

Reuses, unchanged:
  desktop-lpbf/fast-track/process/meltpool.py                       Eagar-Tsai pool, King's enthalpy, Gan's Ke
  desktop-lpbf/fast-track/analysis/configurations/process_model.py  the margin rule and the window search

Questions it settles
  1. Single tracks at 200 W on a bare cast surface (laser surface remelting, LSR) against a powder layer, for each
     alloy and substrate temperature: width, depth, length, King's number, and the cooling rate at the liquidus.
  2. The LPBF window at 200 W with the repo's margin rule (King <= 22.5, Tang <= 0.45, hatch >= 50 um,
     0.30-1.25 m/s), for each alloy, plate temperature, layer and spot.
  3. The reach map: the best LPBF area rate at 200 W over conductivity x absorptivity, at 25, 200 and 400 C.

Cooling rate: on the trailing centerline at the liquidus, dT/dt = G v with G = A P dF/dx (F the Eagar-Tsai
temperature per absorbed watt). Rosenthal's point source gives 2 pi k v (T_l - T0)^2 / (A P) there, and the two agree
once the pool is several spot radii long.

Run:  OMP_NUM_THREADS=1 /tmp/venv/bin/python desktop-lpbf/200w-induction/models/meltpool_200w.py
Writes desktop-lpbf/200w-induction/out/{tracks_200w.csv, windows_200w.csv, reach_map_200w.json, meltpool_200w.json}
With the argument compare400, writes out/windows_200_vs_400.csv instead (the same window search at 200 and 400 W).
With the argument trapp, writes out/trapp_onset.json instead (the model's melting onset for Trapp et al. 2017's
ground 1100, the check in README section 3.1).
With the argument delivered, writes out/windows_delivered.csv instead: the compare400 search, with 30, 20 and 15 um
layers, at the power that reaches the powder through the fast-track optics (0.870 as drawn, 0.927 with a V-coated
slide; the T_STACK products in desktop-lpbf/pareto/process/process_pareto.py). Everything else here takes the
laser's power at the surface, as the fast-track configuration runs do.
With the argument margins, writes out/windows_margins.csv, out/kempen_check.json and out/martucci_check.json
instead: the 30 um window search with Tang's sum capped at 0.45 (the repo's margin), 0.7 and 1.0 (Tang's own
limit); the absorptivity at which a set chosen at A = 0.20 reaches Tang's limit; Kempen et al. 2011's 99 % dense
AlSi10Mg sets on a 200 W Concept Laser M1 run through the same model; and Martucci et al. 2022's over 99 % dense
Scalmalloy sets at 95 W with 15 um layers, run through it with the Al-Mg proxy.
"""
from __future__ import annotations

import csv
import json
import math
import os
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"
DL = HERE.parents[1]
os.environ.setdefault("CFG_PROCESS_CACHE", "/tmp/cfg-process/cache-200w")
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(DL / "fast-track" / "analysis" / "configurations"))
import alloys as AL  # noqa: E402
import process_model as M  # noqa: E402

mp = M.mp
P_LASER = 200.0
SPOTS_UM = {"51 um (7.5 mm beam)": 51.0, "76 um (design, 5 mm beam)": 76.2, "110 um (defocused)": 110.0}
W0_76 = mp.W0[5.0]
PREHEATS = (25.0, 200.0, 300.0, 400.0, 500.0)
SPEEDS_TRACK = (0.1, 0.25, 0.5, 1.0)


def safe_preheat(mat, T0):
    """A substrate held within 30 C of the solidus would start to melt; such cases are skipped."""
    return T0 <= mat.T_sol - 30.0


def cooling(mat, w0, v, P, A, T0):
    """(G K/m, dT/dt K/s, solidification time at the centerline s) at the liquidus on the trailing centerline."""
    pl = M.pool(mat, w0, v)
    t = pl.tables()
    F_th = (mat.T_liq - T0) / (A * P)
    xc, Fc = t["xc"], t["Fc"]
    inside = np.where(Fc >= F_th)[0]
    if len(inside) == 0 or inside[0] == 0:
        return float("nan"), float("nan"), float("nan")
    i0 = inside[0]
    # dF/dx between the two grid points that straddle the trailing crossing
    dFdx = (Fc[i0] - Fc[i0 - 1]) / (xc[i0] - xc[i0 - 1])
    G = A * P * dFdx
    Tdot = G * v
    # time for the centerline to fall from liquidus to solidus (approximate: the field between the two isotherms)
    F_sol = (mat.T_sol - T0) / (A * P)
    js = np.where(Fc >= F_sol)[0]
    if len(js) == 0 or js[0] == 0 or mat.T_sol >= mat.T_liq:
        t_sol = float("nan")
    else:
        j0 = js[0]
        x_l = xc[i0 - 1] + (F_th - Fc[i0 - 1]) * (xc[i0] - xc[i0 - 1]) / (Fc[i0] - Fc[i0 - 1])
        x_s = xc[j0 - 1] + (F_sol - Fc[j0 - 1]) * (xc[j0] - xc[j0 - 1]) / (Fc[j0] - Fc[j0 - 1])
        t_sol = abs(x_l - x_s) / v
    return float(G), float(Tdot), float(t_sol)


def rosenthal_tdot(mat, v, P, A, T0):
    return 2 * math.pi * mat.k * v * (mat.T_liq - T0) ** 2 / (A * P)


def tracks():
    rows = []
    surfaces = (("powder layer (LPBF)", AL.A_POWDER), ("bare plate, bead-blasted", AL.A_BARE),
                ("bare plate, ground", AL.A_POLISHED))
    for name, mat in AL.ALLOYS.items():
        for T0 in PREHEATS:
            if not safe_preheat(mat, T0):
                continue
            for surf, A in surfaces:
                for v in SPEEDS_TRACK:
                    for spot_name, d_um in SPOTS_UM.items():
                        w0 = d_um * 0.5e-6
                        W, D, L = M.dims(mat, w0, v, P_LASER, A, T0)
                        G, Tdot, t_sol = cooling(mat, w0, v, P_LASER, A, T0)
                        rows.append(dict(alloy=name, T0_C=T0, surface=surf, A=A, spot_um=d_um, v_m_s=v, P_W=P_LASER,
                                         W_um=W, D_um=D, L_um=L, D_over_W=(D / W if W > 0 else float("nan")),
                                         king=M.king(mat, P_LASER, v, A, w0), Ke=M.ke(mat, P_LASER, v, A, T0, w0),
                                         G_K_per_mm=G * 1e-3, Tdot_K_s=Tdot,
                                         Tdot_rosenthal_K_s=rosenthal_tdot(mat, v, P_LASER, A, T0),
                                         t_freeze_ms=t_sol * 1e3))
        M.flush()
    return rows


KE_COND = 12.0    # Patel et al. 2022 (via process/README.md 2.1): AlSi10Mg stays in conduction mode below Ke = 12


def best_point_ke(mat, w0, A, T0, P_cap, t_um, ke_max=KE_COND):
    """process_model.best_point with one more cap: Gan's keyhole number Ke <= ke_max. King's enthalpy does not see the
    plate temperature, but Ke = A P / ((T_l - T0) pi rho c sqrt(alpha v w0^3)) does, so a hot plate reaches the
    keyhole band at a lower power. This variant is the conservative reading of the window on a hot plate."""
    best = None
    for v in M.V_OPT:
        v = float(v)
        P = min(P_cap, M.p_at_king(mat, v, A, w0, M.KING_MARGIN), ke_max / M.ke(mat, 1.0, v, A, T0, w0))
        r = M.point(mat, w0, A, T0, P, v, t_um, M.TANG_MARGIN)
        if r["hatch_um"] < M.H_MIN_UM:
            continue
        if best is None or r["area_rate_mm2_s"] > best["area_rate_mm2_s"] * (1 + 1e-9):
            best = r
    return best


def windows():
    rows = []
    for name, mat in AL.ALLOYS.items():
        for T0 in (25.0, 200.0, 300.0, 400.0):
            if not safe_preheat(mat, T0):
                continue
            for layer in (20.0, 30.0):
                for spot_name, d_um in SPOTS_UM.items():
                    w0 = d_um * 0.5e-6
                    for A in (AL.A_POWDER, 0.15):
                        bp = M.best_point(mat, w0, A, T0, P_LASER, t_um=layer)
                        wn = M.window(mat, w0, A, T0, P_LASER, t_um=layer)
                        bk = best_point_ke(mat, w0, A, T0, P_LASER, layer)
                        r = dict(alloy=name, T0_C=T0, layer_um=layer, spot_um=d_um, A=A,
                                 window_area_W_m_s=wn["area_W_m_s"], v_open_min=wn["v_open_min"],
                                 v_open_max=wn["v_open_max"])
                        if bp is None:
                            r.update(open=False)
                        else:
                            r.update(open=True, P_W=bp["P_W"], v_m_s=bp["v_m_s"], hatch_um=bp["hatch_um"],
                                     W_um=bp["W_um"], D_um=bp["D_um"], king=bp["king"], Ke=bp["Ke"],
                                     area_rate_mm2_s=bp["area_rate_mm2_s"], build_rate_cm3_h=bp["build_rate_cm3_h"],
                                     Ev_J_mm3=bp["Ev_J_mm3"], limited_by=bp["limited_by"])
                        r.update(area_rate_ke12_mm2_s=(0.0 if bk is None else bk["area_rate_mm2_s"]),
                                 P_ke12_W=(None if bk is None else bk["P_W"]),
                                 v_ke12_m_s=(None if bk is None else bk["v_m_s"]))
                        rows.append(r)
            M.flush()
    return rows


def equivalent_power(T0, T_l, T_ref=200.0, P=P_LASER):
    """In Eagar-Tsai and Rosenthal the pool depends on A P / (T_l - T0) only, so a plate at T0 grows the pool as much as
    raising the power at T_ref to P (T_l - T_ref) / (T_l - T0)."""
    return P * (T_l - T_ref) / (T_l - T0)


def reach_map():
    ks = np.arange(70.0, 241.0, 10.0)
    As = np.round(np.arange(0.08, 0.3601, 0.02), 3)
    out = dict(k=ks.tolist(), A=As.tolist(), cases={})
    for T0 in (25.0, 200.0, 400.0):
        for layer in (30.0, 20.0):
            rate = np.zeros((len(As), len(ks)))
            for j, k in enumerate(ks):
                mat = AL.generic(k)
                for i, A in enumerate(As):
                    bp = M.best_point(mat, W0_76, float(A), T0, P_LASER, t_um=layer)
                    rate[i, j] = 0.0 if bp is None else bp["area_rate_mm2_s"]
                M.flush()
            out["cases"][f"T0={T0:.0f}C, layer={layer:.0f}um"] = rate.tolist()
    return out


def write_csv(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 4) if isinstance(v, float) and math.isfinite(v) else v) for k, v in r.items()})


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return None if not math.isfinite(float(o)) else round(float(o), 5)
    if isinstance(o, np.integer):
        return int(o)
    return o


def compare_power(powers=(200.0, 400.0), t_um=30.0):
    """The same LPBF window search at 200 W and at 400 W (L1, the fast-track plan's laser): 76 um spot, t_um layers
    (30 by default), powder absorptivity 0.20 and 0.15, plates at 25 and 200 C.
    Run: python models/meltpool_200w.py compare400"""
    rows = []
    for name, mat in AL.ALLOYS.items():
        for T0 in (25.0, 200.0):
            if not safe_preheat(mat, T0):
                continue
            for A in (AL.A_POWDER, 0.15):
                for P in powers:
                    bp = M.best_point(mat, W0_76, A, T0, P, t_um=t_um)
                    r = dict(alloy=name, T0_C=T0, A=A, P_cap_W=P, open=bp is not None)
                    if bp is not None:
                        r.update(P_W=round(bp["P_W"], 1), v_m_s=round(bp["v_m_s"], 3), hatch_um=round(bp["hatch_um"], 1),
                                 area_rate_mm2_s=round(bp["area_rate_mm2_s"], 1), limited_by=bp["limited_by"])
                    rows.append(r)
        M.flush()
    return rows


def trapp_onset():
    """Trapp et al. 2017 (doi:10.1016/j.apmt.2017.08.006) measured A ~ 0.08 on ground 1100 at 1.5 m/s with a
    60 +/- 5 um spot (taken as the 1/e2 diameter) and saw melting begin at 100 +/- 15 W. The model's onset is the power
    at which the Eagar-Tsai peak surface temperature reaches the liquidus (and the solidus) on a 25 C plate.
    Run: python models/meltpool_200w.py trapp"""
    mat = AL.ALLOYS["1100 (pure Al)"]
    A, v, T0 = 0.08, 1.5, 25.0
    model = {}
    for d_um in (55.0, 60.0, 65.0):
        Fp = M.pool(mat, d_um / 2 * 1e-6, v).tables()["Fpeak"]
        model[f"{d_um:.0f} um spot"] = dict(P_onset_liquidus_W=(mat.T_liq - T0) / (A * Fp),
                                            P_onset_solidus_W=(mat.T_sol - T0) / (A * Fp))
    return dict(case="Trapp et al. 2017: ground 1100, A 0.08, 1.5 m/s, 60 +/- 5 um spot, 25 C plate",
                source="https://doi.org/10.1016/j.apmt.2017.08.006", measured_onset_W="100 +/- 15", model=model)


# One-way transmission from the collimator to the powder, as in desktop-lpbf/pareto/process/process_pareto.py T_STACK:
# scan mirrors 0.99, LINOS f-theta 0.96, window 0.98, and the cover slide uncoated (3.37 % a face) or V-coated (0.25 %).
T_AS_DRAWN = 0.99 * 0.96 * 0.98 * (1 - 0.0337) ** 2
T_V_SLIDE = 0.99 * 0.96 * 0.98 * (1 - 0.0025) ** 2


def delivered_windows():
    """compare_power at the power that reaches the powder from a 200 W and a 400 W laser, with 30, 20 and 15 um layers
    (layer_um). Run: ... delivered"""
    rows = []
    for t_um in (30.0, 20.0, 15.0):
        for T_name, T in (("as drawn", T_AS_DRAWN), ("V-coated slide", T_V_SLIDE)):
            P_list = [round(200.0 * T, 1), round(400.0 * T, 1)]
            for r in compare_power(powers=tuple(P_list), t_um=t_um):
                r = dict(r)
                r["optics"] = T_name
                r["optics_T"] = round(T, 4)
                r["laser_W"] = 200.0 if r["P_cap_W"] == P_list[0] else 400.0
                r["layer_um"] = t_um
                rows.append(r)
    return rows


# Kempen et al. 2011 (SFF, https://utw10945.utweb.utexas.edu/Manuscripts/2011/2011-37-Kempen.pdf): a 200 W fiber laser
# on a Concept Laser M1, beam about 150 um across at 99 % of the power, 30 um layers (4.4 mm3/s at 1.4 m/s and 105 um),
# 99 % dense AlSi10Mg at 200 W and 1.2-1.4 m/s with a 105 um hatch; no plate heating is mentioned, so 25 C is taken.
KEMPEN_D99_UM = 150.0
KEMPEN_D_E2_UM = KEMPEN_D99_UM / math.sqrt(math.log(100.0) / 2.0)   # a Gaussian holds 99 % within 1.517 w
# Martucci et al. 2022 (doi:10.3390/ma15093123, checked in the PMC copy, PMC9100034): Scalmalloy on a Concept Laser
# Mlab cusing R, 95 W, a 50 um spot (definition not given), 15 um layers, 105 um hatch, on an Al substrate with no
# preheat stated; over 99 % dense at 0.2-0.345 m/s (175-300 J/mm3), 95.6 % at about 0.8 m/s (75 J/mm3).
MARTUCCI_SPOTS_UM = {"50 um at 1/e2": 50.0,
                     "50 um as FWHM (85 um at 1/e2)": 50.0 / math.sqrt(math.log(2.0) / 2.0)}


def margins():
    """How much of the 200 W answer is the margin. Run: python models/meltpool_200w.py margins"""
    rows = []
    for P in (200.0, round(200.0 * T_AS_DRAWN, 1)):
        for T0 in (25.0, 200.0):
            for A in (AL.A_POWDER, 0.15):
                for tang_max in (M.TANG_MARGIN, 0.7, 1.0):
                    for name, mat in AL.ALLOYS.items():
                        if not safe_preheat(mat, T0):
                            continue
                        bp = M.best_point(mat, W0_76, A, T0, P, t_um=30.0, tang_max=tang_max)
                        r = dict(alloy=name, P_W=P, T0_C=T0, A=A, tang_max=tang_max, open=bp is not None)
                        if bp is not None:
                            r.update(v_m_s=round(bp["v_m_s"], 3), hatch_um=round(bp["hatch_um"], 1),
                                     area_rate_mm2_s=round(bp["area_rate_mm2_s"], 1), limited_by=bp["limited_by"])
                        rows.append(r)
        M.flush()
    # the absorptivity at which each 200 W, 25 C best set (chosen at A = 0.20, Tang 0.45) reaches Tang's sum of 1
    a_floor = {}
    for name, mat in AL.ALLOYS.items():
        bp = M.best_point(mat, W0_76, AL.A_POWDER, 25.0, 200.0, t_um=30.0)
        if bp is None:
            continue
        lo, hi = 0.01, AL.A_POWDER
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            t = M.point(mat, W0_76, mid, 25.0, bp["P_W"], bp["v_m_s"], 30.0, hatch_um=bp["hatch_um"])["tang"]
            lo, hi = (mid, hi) if t > 1.0 else (lo, mid)
        a_floor[name] = dict(P_W=bp["P_W"], v_m_s=bp["v_m_s"], hatch_um=round(bp["hatch_um"], 1),
                             A_at_tang_1=round(hi, 4))
    mat = AL.ALLOYS["AlSi10Mg"]
    w0 = KEMPEN_D_E2_UM * 0.5e-6
    sets = {}
    for v in (1.2, 1.4):
        pt = M.point(mat, w0, AL.A_POWDER, 25.0, 200.0, v, 30.0, hatch_um=105.0)
        sets[f"200 W, {v} m/s, 105 um"] = {k: round(pt[k], 3) for k in ("W_um", "D_um", "tang", "king", "Ke",
                                                                        "area_rate_mm2_s")}
    best = {}
    for label, ww in (("Kempen's spot", w0), ("76 um spot", W0_76)):
        for tm in (M.TANG_MARGIN, 1.0):
            bp = M.best_point(mat, ww, AL.A_POWDER, 25.0, 200.0, t_um=30.0, tang_max=tm)
            best[f"{label}, Tang <= {tm}"] = {k: round(bp[k], 3) for k in ("v_m_s", "hatch_um", "area_rate_mm2_s")}
    M.flush()
    kem = dict(source="https://utw10945.utweb.utexas.edu/Manuscripts/2011/2011-37-Kempen.pdf",
               measured="99 % dense AlSi10Mg at 200 W, 1.2-1.4 m/s, 105 um hatch, 30 um layers (Archimedes)",
               spot_d99_um=KEMPEN_D99_UM, spot_1e2_um=round(KEMPEN_D_E2_UM, 1), A=AL.A_POWDER, T0_C=25.0,
               kempen_sets_in_model=sets, model_best_AlSi10Mg_200W_25C=best,
               A_at_which_the_200W_25C_best_set_reaches_tang_1=a_floor)
    mat = AL.ALLOYS["Al-Mg (5083, for Al-Mg-Sc-Zr)"]
    msets = {}
    for label, d_um in MARTUCCI_SPOTS_UM.items():
        ww = d_um * 0.5e-6
        for v in (0.2, 0.345, 0.8):
            pt = M.point(mat, ww, AL.A_POWDER, 25.0, 95.0, v, 15.0, hatch_um=105.0)
            lo, hi = 0.05, 0.95
            for _ in range(40):
                mid = 0.5 * (lo + hi)
                t = M.point(mat, ww, mid, 25.0, 95.0, v, 15.0, hatch_um=105.0)["tang"]
                lo, hi = (mid, hi) if t > 1.0 else (lo, mid)
            r = {k: round(pt[k], 3) for k in ("W_um", "D_um", "tang", "king", "Ke", "area_rate_mm2_s")}
            r["A_at_tang_1"] = round(hi, 4)
            msets[f"{label}, 95 W, {v} m/s"] = r
    M.flush()
    mar = dict(source="https://doi.org/10.3390/ma15093123",
               measured="Scalmalloy over 99 % dense at 95 W, 0.2-0.345 m/s, 105 um hatch, 15 um layers; 95.6 % at "
                        "about 0.8 m/s (polished sections)",
               alloy_in_model="Al-Mg (5083, for Al-Mg-Sc-Zr)", A=AL.A_POWDER, T0_C=25.0, sets_in_model=msets)
    return rows, kem, mar

def hot_layers():
    """Single spread layers (or few-layer pads) of atomizer powder on a hot block of the same alloy, for the
    rePOWDER redo of issue 450. The window search as above, at the laser's power at the surface and through the
    fast-track optics as drawn, for a 200 W and a 400 W laser, with consolidated layers of 30 and 40 um (spread
    layers about twice as thick at a packing of about 0.5, so 60-80 um: the coarse end of a 15-63 um cut), on
    plates at 25, 200, 300 and 400 C. Both the repo's margin rule and the same with Gan's Ke <= 12 are kept, since a
    hot block reaches the keyhole band at lower power. Run: python models/meltpool_200w.py hotlayer"""
    rows = []
    for t_um in (30.0, 40.0):
        for laser in (200.0, 400.0):
            for optics, T in (("at the surface", 1.0), ("as drawn", T_AS_DRAWN)):
                P = round(laser * T, 1)
                for T0 in (25.0, 200.0, 300.0, 400.0):
                    for A in (AL.A_POWDER, 0.15):
                        for name, mat in AL.ALLOYS.items():
                            if not safe_preheat(mat, T0):
                                continue
                            bp = M.best_point(mat, W0_76, A, T0, P, t_um=t_um)
                            bk = best_point_ke(mat, W0_76, A, T0, P, t_um)
                            r = dict(alloy=name, laser_W=laser, optics=optics, P_W_cap=P, layer_um=t_um,
                                     spread_layer_um_at_packing_0p5=2 * t_um, T0_C=T0, A=A, open=bp is not None,
                                     open_ke12=bk is not None)
                            if bp is not None:
                                r.update(P_W=round(bp["P_W"], 1), v_m_s=round(bp["v_m_s"], 3),
                                         hatch_um=round(bp["hatch_um"], 1),
                                         area_rate_mm2_s=round(bp["area_rate_mm2_s"], 1), limited_by=bp["limited_by"])
                            if bk is not None:
                                r.update(area_rate_ke12_mm2_s=round(bk["area_rate_mm2_s"], 1),
                                         P_ke12_W=round(bk["P_W"], 1), v_ke12_m_s=round(bk["v_m_s"], 3))
                            rows.append(r)
                    M.flush()
    return rows


if __name__ == "__main__" and sys.argv[1:] == ["hotlayer"]:
    OUT.mkdir(parents=True, exist_ok=True)
    hl = hot_layers()
    write_csv(OUT / "windows_hot_layers.csv", hl)
    print(f"{len(hl)} rows")
    sys.exit()


if __name__ == "__main__" and sys.argv[1:] == ["delivered"]:
    OUT.mkdir(parents=True, exist_ok=True)
    dw = delivered_windows()
    write_csv(OUT / "windows_delivered.csv", dw)
    print(f"{len(dw)} rows")
    sys.exit()


if __name__ == "__main__" and sys.argv[1:] == ["margins"]:
    OUT.mkdir(parents=True, exist_ok=True)
    mrows, kem, mar = margins()
    write_csv(OUT / "windows_margins.csv", mrows)
    (OUT / "kempen_check.json").write_text(json.dumps(clean(kem), indent=1))
    (OUT / "martucci_check.json").write_text(json.dumps(clean(mar), indent=1))
    print(f"{len(mrows)} rows")
    print(json.dumps(clean(kem), indent=1))
    sys.exit()


if __name__ == "__main__" and sys.argv[1:] == ["trapp"]:
    OUT.mkdir(parents=True, exist_ok=True)
    tro = trapp_onset()
    (OUT / "trapp_onset.json").write_text(json.dumps(clean(tro), indent=1))
    print(json.dumps(clean(tro), indent=1))
    sys.exit()


if __name__ == "__main__" and sys.argv[1:] == ["compare400"]:
    OUT.mkdir(parents=True, exist_ok=True)
    cp = compare_power()
    write_csv(OUT / "windows_200_vs_400.csv", cp)
    for r in cp:
        print(r)
    sys.exit()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    tr = tracks()
    write_csv(OUT / "tracks_200w.csv", tr)
    print(f"tracks: {len(tr)} rows, {time.time() - t0:.0f} s", flush=True)
    wi = windows()
    write_csv(OUT / "windows_200w.csv", wi)
    print(f"windows: {len(wi)} rows, {time.time() - t0:.0f} s", flush=True)
    rm = reach_map()
    (OUT / "reach_map_200w.json").write_text(json.dumps(clean(rm)))
    print(f"reach map done, {time.time() - t0:.0f} s", flush=True)
    eq = {name: {f"{T0:.0f} C": equivalent_power(T0, m.T_liq) for T0 in PREHEATS if safe_preheat(m, T0)}
          for name, m in AL.ALLOYS.items()}
    meta = dict(P_W=P_LASER, spots_um=SPOTS_UM, preheats_C=PREHEATS, speeds_track=SPEEDS_TRACK,
                equivalent_power_at_200C_W=eq,
                A_powder=AL.A_POWDER, A_bare=AL.A_BARE, A_polished=AL.A_POLISHED,
                margin_rule=dict(king_max=M.KING_MARGIN, tang_max=M.TANG_MARGIN, hatch_min_um=M.H_MIN_UM,
                                 v_min=M.V_MIN, v_max=M.V_CAP),
                alloys={k: dict(rho=m.rho, cp=m.cp, k=m.k, T_sol=m.T_sol, T_liq=m.T_liq, note=m.note)
                        for k, m in AL.ALLOYS.items()})
    (OUT / "meltpool_200w.json").write_text(json.dumps(clean(meta), indent=1))
