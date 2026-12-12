"""Process at 300 W for each plate size of the Pareto study (issue 390, 2026-12-12).

What it computes, for each laser x optics x alloy x layer (and, for build times, x plate):
  - the fastest parameter set inside the margin rule (process_model.best_point, unchanged): power used, speed, hatch,
    melt pool, King's normalized enthalpy, Tang's lack-of-fusion sum, energy density, build rate;
  - the density window at that set's speed and hatch: the power range between Tang's lack-of-fusion bound
    (sum = 1) and King's keyhole bound (30) or the laser's rating, whichever is lower; and the window's area over speed;
  - where 300 W stops working: the largest spot at which the window still opens for each layer thickness;
  - the build time of each plate's first coupons, with no dwell and with the dwell that holds the plate within 10 K
    (t_layer >= a E_layer / Q10, the rule of analysis/out/configurations/thermal; Q10 per plate from the FE).

It reuses desktop-lpbf/fast-track/analysis/configurations/process_model.py, which reuses process/meltpool.py:
Eagar-Tsai with constant properties, A = 0.20 (AlSi10Mg, fitted to 15 published tracks) and 0.32 (316L, fitted to
Kamath 2014's 14 tracks; an estimate). Margin rule: AlSi10Mg King <= 22.5, Tang <= 0.45; 316L King <= 30, Tang <=
0.75 (as the configurations run); hatch >= 50 um; plate at 200 C.

Run (repo root):  OMP_NUM_THREADS=2 python3 desktop-lpbf/pareto/process/process_pareto.py
Writes desktop-lpbf/pareto/process/out/process_results.json and process_rows.csv.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
FT = REPO / "desktop-lpbf" / "fast-track"
OUT = HERE / "out"
sys.path.insert(0, str(FT / "analysis" / "configurations"))
import process_model as M  # noqa: E402

A0 = {"AlSi10Mg": M.A_ALSI10MG, "316L": 0.32}
RULES = {"AlSi10Mg": (M.KING_MARGIN, M.TANG_MARGIN), "316L": (M.KING_TH, 0.75)}
STATUS = {"AlSi10Mg": "simulation", "316L": "estimate"}
T0 = M.T_PLATE                     # 200 C
ALLOYS = ("AlSi10Mg", "316L")

# ---------------------------------------------------------------------------------------------------------------
# Lasers and optics
# ---------------------------------------------------------------------------------------------------------------
LASERS = {   # rating, beam quality, wavelength (um), collimated beam (mm)
    "YLR-300-AC": dict(P=300.0, M2=1.1, lam=1.070, D=5.0, label="IPG YLR-300-AC (300 W, M2 < 1.1, 5 mm)"),
    "YLR-200-AC": dict(P=200.0, M2=1.1, lam=1.070, D=5.0, label="IPG YLR-200-AC (200 W)"),
    "YLM-400-AC": dict(P=400.0, M2=1.05, lam=1.070, D=5.0, label="IPG YLM-400-AC + 48 V (400 W, M2 < 1.05)"),
    "QUBE-AC-300": dict(P=300.0, M2=1.1, lam=1.080, D=5.0, label="SPI redPOWER QUBE AC 300 (1080 nm, M2 1.1)"),
}
# Scan-speed ceiling: SCANLAB gives the hurrySCAN 25 0.8 m/s marking speed at f = 160 mm (scan_program.py), i.e.
# 1.27 m/s at f = 254.4; the repo stops at 1.25. A longer lens scales it with f (same galvo angular speed).
HEAD_MARK_F160 = 0.8
# SCANLAB's intelliSCAN III 20 (LO-HEAD-08, air-cooled, 1,000 W): 1.0 m/s at f = 160 (scanlab.de print-product 622,
# read 2026-12-12T09:21Z), so 1.55 m/s at f = 254.4 on the grid. Run for the recommended defocused set only.
HEAD_MARK_F160_IS3 = 1.0


def vcap_for(f_mm, mark_f160=HEAD_MARK_F160):
    return math.floor(mark_f160 * f_mm / 160.0 / 0.05 + 1e-9) * 0.05


OPTICS = {   # lens focal length (mm), collimated beam (mm, None = the laser's), defocus to a spot (um, None = focus)
    "f254": dict(f=254.4, D=None, label="LINOS f = 254.4, in focus (the design)"),
    "f254_c2p5": dict(f=254.4, D=2.5, label="LINOS f = 254.4 with IPG's 2.5 mm collimator option"),
    "f254_c7p5": dict(f=254.4, D=7.5, label="LINOS f = 254.4 with IPG's 7.5 mm collimator option"),
    "f330": dict(f=330.0, D=None, label="f = 330 mm lens, in focus (head 1.3x faster in the field)"),
    "f420": dict(f=420.0, D=None, label="f = 420 mm lens, in focus (head 1.65x faster in the field)"),
    "f160": dict(f=160.0, D=None, label="f = 160 mm lens, in focus (smaller field and spot, slower)"),
}


# One-way transmission from the laser's collimator to the powder (the model's power is at the powder):
#   scan mirrors 0.99 (two dielectric mirrors, >= 99.5 % each: estimate), LINOS f-theta 0.96 (its data sheet, as
#   process/optics.py LINOS["T"]), Ø100 window with the NIR II coat 0.98 (<= 1.0 % a face, ft1t3-optics.md), cover
#   slide uncoated 0.934 (3.37 % a face, ft1t3-optics.md section 4.1) or V-coated 0.995 (0.25 % a face).
T_STACK = {"as drawn (uncoated slide)": 0.99 * 0.96 * 0.98 * (1 - 0.0337) ** 2,
           # Edmund 29-621, Ø100 x 2 NIR II slide (Rabs <= 1.0 % at 800-1550 nm), read 2026-12-12: needs a holder change
           "NIR II slide (Edmund 29-621)": 0.99 * 0.96 * 0.98 * (1 - 0.010) ** 2,
           "V-coated slide": 0.99 * 0.96 * 0.98 * (1 - 0.0025) ** 2,
           # Edmund 29-608 YAG-BBAR window (Rabs < 0.25 % at 1064 nm) in place of 29-606, with the NIR II slide
           "YAG-BBAR window + NIR II slide": 0.99 * 0.96 * (1 - 0.0025) ** 2 * (1 - 0.010) ** 2,
           # a free-space isolator after the collimator: the one rated for 300 W that takes a randomly polarized beam is
           # CASTECH's polarization-independent type (> 93 %, options_data.py LO-ISO-02; read 2026-12-12)
           "as drawn + PI isolator (0.93)": 0.99 * 0.96 * 0.98 * (1 - 0.0337) ** 2 * 0.93,
           "NIR II slide + PI isolator (0.93)": 0.99 * 0.96 * 0.98 * (1 - 0.010) ** 2 * 0.93,
           "no loss (configurations run)": 1.0}
T_DESIGN = T_STACK["as drawn (uncoated slide)"]


def spot_um(M2, lam_um, f_mm, D_mm):
    return 4 * M2 * lam_um * 1e-3 * f_mm / (math.pi * D_mm) * 1e3


def rayleigh_mm(M2, lam_um, f_mm, D_mm):
    w0 = spot_um(M2, lam_um, f_mm, D_mm) * 1e-3 / 2
    return math.pi * w0 ** 2 / (M2 * lam_um * 1e-3)


def defocus_mm(spot_target_um, M2, lam_um, f_mm, D_mm):
    d0 = spot_um(M2, lam_um, f_mm, D_mm)
    if spot_target_um <= d0:
        return 0.0
    return rayleigh_mm(M2, lam_um, f_mm, D_mm) * math.sqrt((spot_target_um / d0) ** 2 - 1)


# ---------------------------------------------------------------------------------------------------------------
# Plates and their first-coupon builds
# ---------------------------------------------------------------------------------------------------------------
# Reference scans (process/README.md, the figures power_120v_check.py and process_model.BUILDS scale): laser-on time a
# layer at the 255 W, 1.25 m/s, 0.10 mm set = E / 255 W, at 125 mm2/s. Q10: the laser heat the plate can absorb with
# its substrate within 10 K of 200 C (analysis/out/configurations/thermal/README.md: Ø40 14.5 W, three-bar 45.5 W;
# with the block held 20 K below the plate, 26.6 and 81.7 W). Ø25 and the single-bar plate: thermal_pareto.py.
RATE_REF = 125.0      # mm2/s
P_REF = 255.0
PLATES = {
    "d25": dict(label="Ø25 (Ø24.8 plate in a sleeve in the Ø40 well): two 8 mm density cubes, 10 mm tall",
                coupons="2 x 8 mm cubes", n_bars=0, height_mm=10.0,
                scan_mm2=128.0 * (746.0 / P_REF * RATE_REF) / 350.0,          # the Ø40's contour share, scaled
                overhead_s=0.475 * 2 / 5, recoat_s=3.07, Q10=None, Q10_cool=None,
                note="coupon set assumed here (two 8 mm cubes fit a Ø24.8 plate); recoat as the Ø40's X-LSM100B"),
    "d40": dict(label="Ø40: three 10 mm and two 5 mm density cubes, 10 mm tall (the repo's first build)",
                coupons="3 x 10 mm + 2 x 5 mm cubes", n_bars=0, height_mm=10.0,
                scan_mm2=746.0 / P_REF * RATE_REF, overhead_s=3.40 - 746.0 / P_REF, recoat_s=3.07,
                Q10=14.5, Q10_cool=26.6, note="process/README.md first build; thermal FE (configurations)"),
    "t3": dict(label="112 x 51 mm three-bar plate: three sub-size E8 bar blanks 104 x 13 mm, 11 mm tall",
               coupons="3 sub-size E8 bar blanks", n_bars=3, height_mm=11.0,
               scan_mm2=8321.0 / P_REF * RATE_REF, overhead_s=34.3 - 8321.0 / P_REF, recoat_s=5.6,
               Q10=45.5, Q10_cool=81.7, note="FT-1T3 build (process/out/ft1t3-optics, thermal_t3); thermal FE"),
    "bar1": dict(label="Single bar: one 104 x 13 mm sub-size E8 blank, 11 mm tall, on the 112 x 51 mm plate",
                 coupons="1 sub-size E8 bar blank", n_bars=1, height_mm=11.0,
                 scan_mm2=8321.0 / P_REF * RATE_REF / 3, overhead_s=(34.3 - 8321.0 / P_REF) / 3, recoat_s=5.6,
                 Q10=45.5, Q10_cool=81.7, note="one of the T3's three blanks on the same plate and block"),
    # The bed run's B1 (claude/pareto-bed-recoater-20261212, sim/thermal/thermal_scaling.py, commit 7c369502): a 112 x 22 mm
    # plate on a narrowed block. Its Q10 is scaled (area + perimeter through the Ø40 and T3 FE), an ESTIMATE; the same
    # scaling gives the Ø25 8.1 W, which thermal_pareto.py's FE matches (8.1 W, fine mesh).
    "bar1n": dict(label="Single bar on its own 112 x 22 mm plate (the bed run's B1): one 104 x 13 mm blank, 11 mm tall",
                  coupons="1 sub-size E8 bar blank", n_bars=1, height_mm=11.0,
                  scan_mm2=8321.0 / P_REF * RATE_REF / 3, overhead_s=(34.3 - 8321.0 / P_REF) / 3, recoat_s=5.6,
                  Q10=30.4, Q10_cool=56.0,
                  note="the bed run's B1 plate (112 x 22 mm, narrowed T3 block); Q10 30.4 W and 56.0 W with the block "
                       "20 K low are that run's scaled estimates (thermal_scaling.py), not FE"),
}
ABSORBED = (0.30, 0.60)       # share of the laser energy the plate takes (configurations thermal: a range, not measured)


def load_q10():
    """Q10 and the steady rise curves per plate, from thermal_pareto.py's results if present (it also carries the
    configurations' Ø40 and three-bar sweeps)."""
    p = OUT / "thermal_results.json"
    if not p.exists():
        return {}
    d = json.loads(p.read_text())
    q = {k: dict(v) for k, v in d.get("q10", {}).items()}
    for v in q.values():                       # the finer mesh's limit where a mesh check ran (the lower: conservative)
        if v.get("Q10_fine"):
            v["Q10_coarse"], v["Q10"] = v["Q10"], min(v["Q10"], v["Q10_fine"])
    for k, c in d.get("curves", {}).items():
        q.setdefault(k, {})["curve"] = c
    return q


def rise_at(curve, Pm):
    """Steady rise (K) at a mean absorbed heat, from an FE sweep; linear past its last two points."""
    P, T = np.array(curve["P"]), np.array(curve["rise_K"])
    if Pm > P[-1]:
        return float(T[-1] + (T[-1] - T[-2]) / (P[-1] - P[-2]) * (Pm - P[-1]))
    return float(np.interp(Pm, P, T))


# ---------------------------------------------------------------------------------------------------------------
# One case
# ---------------------------------------------------------------------------------------------------------------
def v_grid(vcap):
    return np.round(np.arange(M.V_MIN, vcap + 1e-9, 0.05), 3)


def case(alloy, laser, optic, layer_um=30.0, spot_override_um=None, P_cap=None, A=None, T_opt=None,
         mark_f160=HEAD_MARK_F160):
    L = LASERS[laser]
    O = OPTICS[optic]
    D = O["D"] or L["D"]
    f = O["f"]
    d_focus = spot_um(L["M2"], L["lam"], f, D)
    spot = spot_override_um or d_focus
    dz = defocus_mm(spot, L["M2"], L["lam"], f, D)
    T_opt = T_DESIGN if T_opt is None else T_opt
    P_cap = P_cap or L["P"] * T_opt
    A = A or A0[alloy]
    mat = M.MATS[alloy]
    w0 = spot * 1e-6 / 2
    vg = v_grid(vcap_for(f, mark_f160))   # the head's marking speed at f = 160 sets the ceiling (head_speed.py varies it)
    kmax, tmax = RULES[alloy]
    bp = M.best_point(mat, w0, A, T0, P_cap, layer_um, king_max=kmax, tang_max=tmax, v_grid=vg)
    out = dict(alloy=alloy, laser=laser, optic=optic, f_mm=f, beam_mm=D, spot_um=spot, spot_focus_um=d_focus,
               defocus_mm=dz, rayleigh_mm=rayleigh_mm(L["M2"], L["lam"], f, D), P_cap_W=P_cap, layer_um=layer_um,
               laser_W=L["P"], optics_T=T_opt,
               v_cap_m_s=float(vg[-1]), absorptivity=A, status=STATUS[alloy], window_open=bp is not None)
    if bp is None:
        return out
    v, h = bp["v_m_s"], bp["hatch_um"]
    P_lof = M.p_lof(mat, w0, v, A, T0, layer_um, h, 1.0)                # Tang's sum = 1 at the set's hatch
    P_kh = M.p_at_king(mat, v, A, w0, M.KING_TH)                       # King = 30
    P_hi = min(P_cap, P_kh)
    win = M.window(mat, w0, A, T0, P_cap, layer_um, king_max=kmax, tang_max=tmax, v_grid=vg)
    out.update(best=dict(P_W=bp["P_W"], v_m_s=v, hatch_um=h, W_um=bp["W_um"], D_um=bp["D_um"], LW=bp["LW"],
                         king=bp["king"], tang=bp["tang"], Ev_J_mm3=bp["Ev_J_mm3"],
                         area_rate_mm2_s=bp["area_rate_mm2_s"], build_rate_cm3_h=bp["build_rate_cm3_h"],
                         limited_by=bp["limited_by"], laser_load=bp["P_W"] / P_cap,
                         laser_W_needed=bp["P_W"] / T_opt),
               density_window=dict(P_lof_W=P_lof, P_keyhole_W=P_kh, P_hi_W=P_hi,
                                   width_W=max(P_hi - P_lof, 0.0) if math.isfinite(P_lof) else 0.0,
                                   width_frac_of_set=(max(P_hi - P_lof, 0.0) / bp["P_W"]) if math.isfinite(P_lof) else 0.0),
               window_area_W_m_s=win["area_W_m_s"], window_v_open=(win["v_open_min"], win["v_open_max"]))
    return out


def build(c, plate, q10):
    """First-coupon build time on one plate for a case's set; no dwell, and with the dwell that holds +10 K."""
    pl = PLATES[plate]
    b = c["best"]
    layers = int(math.ceil(pl["height_mm"] * 1000.0 / c["layer_um"] - 1e-9))
    on_s = pl["scan_mm2"] / b["area_rate_mm2_s"]                      # laser-on a layer
    list_s = on_s + pl["overhead_s"]
    E = b["P_W"] * on_s                                                # J a layer
    nodwell = list_s + pl["recoat_s"]
    res = dict(plate=plate, layers=layers, laser_on_s=on_s, list_s=list_s, recoat_s=pl["recoat_s"], E_layer_J=E,
               no_dwell_s=nodwell, no_dwell_h=nodwell * layers / 3600.0)
    Q = q10.get(plate, {}).get("Q10") or pl["Q10"]
    Qc = q10.get(plate, {}).get("Q10_cool") or pl["Q10_cool"]
    for tag, qq in (("", Q), ("_cool", Qc)):
        if qq is None:
            continue
        for a in ABSORBED:
            t = max(nodwell, a * E / qq)
            res[f"dwell{tag}_{int(a * 100)}_s"] = t
            res[f"build{tag}_{int(a * 100)}_h"] = t * layers / 3600.0
            res[f"heat_mean_W{tag}_{int(a * 100)}"] = a * E / t
        res[f"Q10{tag}_W"] = qq
    # drift with no dwell: the plate's steady rise at the build's mean absorbed heat, read off the FE sweep
    cur = q10.get(plate, {}).get("curve") or (q10.get("t3", {}).get("curve") if plate == "bar1" else None)
    for a in ABSORBED:
        if cur:
            res[f"drift_no_dwell_{int(a * 100)}_K"] = rise_at(cur, a * E / nodwell)
        elif Q:
            res[f"drift_no_dwell_{int(a * 100)}_K"] = 10.0 * (a * E / nodwell) / Q     # linear (low bound)
            res["drift_basis"] = "linear in heat from Q10 (an under-estimate past +10 K)"
    # light the bed does not take: into the box, averaged over the layer period (no dwell / with the 30 % dwell)
    res["box_light_W_no_dwell"] = (1 - ABSORBED[0]) * E / nodwell
    return res


# ---------------------------------------------------------------------------------------------------------------
# Studies
# ---------------------------------------------------------------------------------------------------------------
def spot_sweep(alloy, laser, layers=(30.0, 40.0, 50.0, 60.0), spots=None, T_opt=None):
    """Build rate and window against spot (defocus of the f = 254.4 beam) at the laser's rating x the optics."""
    spots = spots or [76.2, 85, 95, 105, 115, 125, 140, 155, 170, 190, 210, 240, 270, 300, 340, 380]
    rows = []
    for t in layers:
        for s in spots:
            c = case(alloy, laser, "f254", t, spot_override_um=s, T_opt=T_opt)
            r = dict(alloy=alloy, laser=laser, layer_um=t, spot_um=s, defocus_mm=c["defocus_mm"],
                     optics_T=c["optics_T"], window_open=c["window_open"])
            if c["window_open"]:
                b = c["best"]
                r.update(P_W=b["P_W"], v_m_s=b["v_m_s"], hatch_um=b["hatch_um"], rate_cm3_h=b["build_rate_cm3_h"],
                         Ev=b["Ev_J_mm3"], limited_by=b["limited_by"], width_W=c["density_window"]["width_W"],
                         area_W_m_s=c["window_area_W_m_s"])
            rows.append(r)
    M.flush()
    return rows


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    q10 = load_q10()
    res = dict(meta=dict(script="desktop-lpbf/pareto/process/process_pareto.py",
                         reuses="desktop-lpbf/fast-track/analysis/configurations/process_model.py (process/meltpool.py)",
                         absorptivity=A0, rules=RULES, plate_C=T0, absorbed_share=ABSORBED, optics_T=T_STACK,
                         head_mark_speed_f160_m_s=HEAD_MARK_F160,
                         head_mark_speed_f160_m_s_intelliscan_iii_20=HEAD_MARK_F160_IS3, plates={k: {kk: vv for kk, vv in v.items()}
                                                                          for k, v in PLATES.items()},
                         q10_from_thermal_pareto=q10),
               cases=[], spot_sweep=[], stop=[])
    # 1. the main grid: every laser on the design optics, 30 um; the 300 W on every optic; layers 30-50 for 300 W
    grid = [(lz, "f254", 30.0) for lz in LASERS]
    grid += [("YLR-300-AC", o, 30.0) for o in OPTICS if o != "f254"]
    grid += [("YLR-300-AC", o, t) for o in ("f254", "f254_c2p5", "f330", "f420") for t in (40.0, 50.0)]
    grid += [("YLM-400-AC", o, t) for o in ("f254_c2p5", "f330") for t in (30.0, 40.0, 50.0)]
    grid = [(lz, o, t, None) for (lz, o, t) in grid]
    grid += [("YLR-300-AC", o, 30.0, T_STACK[k]) for o in ("f254", "f254_c2p5", "f330")
             for k in ("NIR II slide (Edmund 29-621)", "V-coated slide", "YAG-BBAR window + NIR II slide",
                       "as drawn + PI isolator (0.93)", "NIR II slide + PI isolator (0.93)",
                       "no loss (configurations run)")]
    grid += [("YLM-400-AC", "f254", 30.0, T_STACK["no loss (configurations run)"])]
    for alloy in ALLOYS:
        for (lz, o, t, T_opt) in grid:
            c = case(alloy, lz, o, t, T_opt=T_opt)
            if c["window_open"]:
                c["builds"] = {p: build(c, p, q10) for p in PLATES}
            res["cases"].append(c)
        # the recommended first set: the f = 254.4 beam defocused to a 110 um spot (Edison's 100-120 um; first_build.py)
        for T_opt in (None, T_STACK["NIR II slide (Edmund 29-621)"], T_STACK["V-coated slide"]):
            c = case(alloy, "YLR-300-AC", "f254", 30.0, spot_override_um=110.0, T_opt=T_opt)
            c["optic"] = "f254_d110"
            if c["window_open"]:
                c["builds"] = {p: build(c, p, q10) for p in PLATES}
            res["cases"].append(c)
        # the same set on the faster, air-cooled intelliSCAN III 20 (head_speed.py), optics as drawn
        c = case(alloy, "YLR-300-AC", "f254", 30.0, spot_override_um=110.0, mark_f160=HEAD_MARK_F160_IS3)
        c["optic"] = "f254_d110_is3"
        if c["window_open"]:
            c["builds"] = {p: build(c, p, q10) for p in PLATES}
        res["cases"].append(c)
        M.flush()
        print(f"{alloy}: {len(grid)} cases, {time.time() - t0:.0f} s", flush=True)
    res["sensitivity"] = []
    for alloy in ALLOYS:
        for lz in ("YLR-300-AC", "YLM-400-AC", "YLR-200-AC"):
            for fA in (0.8, 1.0, 1.2):
                for k, T_opt in T_STACK.items():
                    c = case(alloy, lz, "f254", 30.0, A=A0[alloy] * fA, T_opt=T_opt)
                    res["sensitivity"].append(dict(alloy=alloy, laser=lz, A_factor=fA, optics=k, optics_T=T_opt,
                                                   rate_cm3_h=c["best"]["build_rate_cm3_h"] if c["window_open"] else 0.0,
                                                   P_W=c["best"]["P_W"] if c["window_open"] else None,
                                                   limited_by=c["best"]["limited_by"] if c["window_open"] else "closed"))
    M.flush()
    # 2. where 300 W stops, and what a larger spot buys (defocus sweep), with the 400 W for comparison
    for alloy in ALLOYS:
        for lz in ("YLR-300-AC", "YLM-400-AC", "YLR-200-AC"):
            res["spot_sweep"] += spot_sweep(alloy, lz)
        print(f"{alloy}: spot sweep, {time.time() - t0:.0f} s", flush=True)
    for alloy in ALLOYS:
        for lz in ("YLR-300-AC", "YLM-400-AC", "YLR-200-AC"):
            for t in (30.0, 40.0, 50.0, 60.0):
                rr = [r for r in res["spot_sweep"] if r["alloy"] == alloy and r["laser"] == lz and r["layer_um"] == t]
                open_ = [r for r in rr if r["window_open"]]
                best = max(open_, key=lambda r: r["rate_cm3_h"]) if open_ else None
                res["stop"].append(dict(alloy=alloy, laser=lz, layer_um=t,
                                        largest_open_spot_um=max((r["spot_um"] for r in open_), default=None),
                                        smallest_open_spot_um=min((r["spot_um"] for r in open_), default=None),
                                        best_spot_um=best["spot_um"] if best else None,
                                        best_rate_cm3_h=best["rate_cm3_h"] if best else None))
    (OUT / "process_results.json").write_text(json.dumps(clean(res), indent=1, allow_nan=False))
    write_rows(res)
    print(f"done in {time.time() - t0:.0f} s")
    return res


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not math.isfinite(float(o)) else round(float(o), 6)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def write_rows(res):
    cols = ["alloy", "laser", "optic", "optics_T", "layer_um", "spot_um", "defocus_mm", "P_cap_W", "v_cap_m_s", "window_open",
            "P_W", "v_m_s", "hatch_um", "W_um", "D_um", "king", "tang", "Ev_J_mm3", "build_rate_cm3_h", "limited_by",
            "P_lof_W", "P_hi_W", "window_width_W", "window_area_W_m_s"]
    for p in PLATES:
        cols += [f"{p}_no_dwell_h", f"{p}_build_30_h", f"{p}_build_60_h"]
    with (OUT / "process_rows.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for c in res["cases"]:
            row = [c["alloy"], c["laser"], c["optic"], round(c["optics_T"], 3), c["layer_um"], round(c["spot_um"], 1),
                   round(c["defocus_mm"], 2),
                   c["P_cap_W"], c["v_cap_m_s"], c["window_open"]]
            if c["window_open"]:
                b, d = c["best"], c["density_window"]
                row += [round(b["P_W"], 1), b["v_m_s"], round(b["hatch_um"], 1), round(b["W_um"], 1), round(b["D_um"], 1),
                        round(b["king"], 2), round(b["tang"], 3), round(b["Ev_J_mm3"], 1), round(b["build_rate_cm3_h"], 2),
                        b["limited_by"], round(d["P_lof_W"], 1) if math.isfinite(d["P_lof_W"]) else "",
                        round(d["P_hi_W"], 1), round(d["width_W"], 1), round(c["window_area_W_m_s"], 1)]
                for p in PLATES:
                    bb = c["builds"][p]
                    row += [round(bb["no_dwell_h"], 2), round(bb.get("build_30_h", float("nan")), 2),
                            round(bb.get("build_60_h", float("nan")), 2)]
            w.writerow(row)


if __name__ == "__main__":
    main()
