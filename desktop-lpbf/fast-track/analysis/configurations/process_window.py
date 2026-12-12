"""Process window per laser (PR 294, 2026-12-11): every candidate in out/configurations/lasers.csv, AlSi10Mg and 316L.

Writes out/configurations/process/results.json, process_by_laser.csv and the tables the README and the plots read.
Stage 1 (the per-laser table) is written first; the later stages (sensitivity, the 200 W / 300 W limits, the
larger-spot cases) are added to the same results.json, which is always replaced whole.

Run: OMP_NUM_THREADS=1 /tmp/venv/bin/python desktop-lpbf/fast-track/analysis/configurations/process_window.py
"""
from __future__ import annotations

import csv
import json
import math
import os
import sys
import time

import numpy as np

import process_model as M

OUT = M.FT / "analysis" / "out" / "configurations" / "process"
LASERS = M.FT / "analysis" / "out" / "configurations" / "lasers.csv"
SRC = "analysis/configurations/process_window.py"

A0 = {"AlSi10Mg": M.A_ALSI10MG, "316L": 0.32}
# (King max, Tang max): the margin rule for each alloy (README: "The margin rule")
RULES = {"AlSi10Mg": (M.KING_MARGIN, M.TANG_MARGIN), "316L": (M.KING_TH, 0.75)}
BOUNDS = (M.KING_TH, 1.0)
STATUS = {"AlSi10Mg": "simulated", "316L": "estimate"}
T0 = M.T_PLATE
ALLOYS = ("AlSi10Mg", "316L")


def jd(o):
    if isinstance(o, (np.floating, np.integer)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def clean(o):
    """NaN and inf to None so the JSON is strict."""
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    if isinstance(o, (float, np.floating)):
        return None if not math.isfinite(float(o)) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    return o


def write_json(res):
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "results.json.tmp"
    tmp.write_text(json.dumps(clean(res), indent=1, allow_nan=False))
    json.loads(tmp.read_text())
    os.replace(tmp, OUT / "results.json")


def read_lasers():
    rows = list(csv.DictReader(LASERS.open()))
    for r in rows:
        for k in ("power_W", "wavelength_nm", "M2", "beam_mm", "spot_um", "rayleigh_mm"):
            r[k] = float(r[k])
    return rows


def r3(x, n=3):
    return None if x is None or not math.isfinite(x) else round(float(x), n)


# ----------------------------------------------------------------------------------------------------------------
# One (alloy, power cap, spot) case
# ----------------------------------------------------------------------------------------------------------------
_CASE: dict = {}


def case(alloy, P_cap, spot_um, layer_um=M.LAYER_UM, A=None, T0_=None, rule=None, with_window=True):
    A = A0[alloy] if A is None else A
    T0_ = T0 if T0_ is None else T0_
    rule = RULES[alloy] if rule is None else rule
    key = (alloy, round(P_cap, 2), round(spot_um, 2), layer_um, round(A, 5), T0_, rule, with_window)
    if key in _CASE:
        return _CASE[key]
    mat = M.MATS[alloy]
    w0 = spot_um * 1e-6 / 2
    bp = M.best_point(mat, w0, A, T0_, P_cap, layer_um, king_max=rule[0], tang_max=rule[1])
    out = dict(alloy=alloy, P_cap_W=P_cap, spot_um=spot_um, layer_um=layer_um, absorptivity=A, plate_C=T0_,
               rule_king_max=rule[0], rule_tang_max=rule[1])
    vq = M.V_CAP
    out["P_keyhole_bound_W_at_vcap"] = M.p_at_king(mat, vq, A, w0, M.KING_TH)
    out["P_keyhole_rule_W_at_vcap"] = M.p_at_king(mat, vq, A, w0, rule[0])
    out["P_lof_bound_W_at_vcap_min_hatch"] = M.p_lof(mat, w0, vq, A, T0_, layer_um, M.H_MIN_UM, 1.0)
    out["P_lof_bound_W_at_vcap_ref_hatch"] = M.p_lof(mat, w0, vq, A, T0_, layer_um, M.H_REF_UM, 1.0)
    # the pool at the round-2 reference point (255 W, 1.25 m/s), or at the rating if the laser cannot reach it
    Pr = min(M.P_REF, P_cap)
    ref = M.point(mat, w0, A, T0_, Pr, M.V_REF, layer_um, rule[1])
    out["ref"] = dict(P_W=Pr, v_m_s=M.V_REF, reachable=bool(P_cap >= M.P_REF), W_um=ref["W_um"], D_um=ref["D_um"],
                      L_um=ref["L_um"], king=ref["king"], Ke=ref["Ke"], tang_at_ref_hatch=M.tang(ref["W_um"], ref["D_um"], M.H_REF_UM, layer_um))
    if bp is None:
        out.update(best=None, window_open=False)
    else:
        v = bp["v_m_s"]
        Pk30 = M.p_at_king(mat, v, A, w0, M.KING_TH)
        Plof = M.p_lof(mat, w0, v, A, T0_, layer_um, bp["hatch_um"], 1.0)
        bp.update(P_keyhole_bound_W=Pk30, P_lof_bound_W=Plof, margin_keyhole_W=Pk30 - bp["P_W"],
                  margin_keyhole_frac=1 - bp["king"] / M.KING_TH, margin_lof_W=bp["P_W"] - Plof,
                  margin_lof_frac=1 - bp["tang"], margin_balling=math.pi / bp["LW"],
                  laser_load_frac=bp["P_W"] / P_cap, builds=M.build_times(bp["area_rate_mm2_s"], layer_um))
        out.update(best=bp, window_open=True)
    if with_window:
        w = M.window(mat, w0, A, T0_, P_cap, layer_um, king_max=rule[0], tang_max=rule[1])
        j = -1
        out["window"] = dict(area_W_m_s=w["area_W_m_s"], v_open_min_m_s=w["v_open_min"], v_open_max_m_s=w["v_open_max"],
                             P_lo_W_at_vcap=float(w["P_lo"][j]), P_hi_W_at_vcap=float(w["P_hi"][j]),
                             width_W_at_vcap=float(w["width"][j]), v=w["v"], P_lo=w["P_lo"], P_hi=w["P_hi"])
        wb = M.window(mat, w0, A, T0_, P_cap, layer_um, king_max=BOUNDS[0], tang_max=BOUNDS[1])
        out["window_at_bounds"] = dict(area_W_m_s=wb["area_W_m_s"], P_lo_W_at_vcap=float(wb["P_lo"][j]),
                                       P_hi_W_at_vcap=float(wb["P_hi"][j]), v=wb["v"], P_lo=wb["P_lo"], P_hi=wb["P_hi"])
        bb = M.best_point(mat, w0, A, T0_, P_cap, layer_um, king_max=BOUNDS[0], tang_max=BOUNDS[1])
        out["best_at_bounds"] = bb
    _CASE[key] = out
    return out


def flat_row(L, c):
    b = c["best"] or {}
    bl = b.get("builds", {})
    w = c.get("window", {})
    bb = c.get("best_at_bounds") or {}
    g = lambda d, k: d.get(k) if d else None
    return {
        "laser_id": L["laser_id"], "name": L["name"], "group": L["group"], "alloy": c["alloy"],
        "power_W": L["power_W"], "wavelength_nm": L["wavelength_nm"], "M2": L["M2"], "M2_basis": L["M2_basis"],
        "spot_um": L["spot_um"], "absorptivity": c["absorptivity"], "plate_C": c["plate_C"], "layer_um": c["layer_um"],
        "rule_king_max": c["rule_king_max"], "rule_tang_max": c["rule_tang_max"],
        "P_keyhole_bound_W_at_1.25_m_s": r3(c["P_keyhole_bound_W_at_vcap"], 1),
        "P_keyhole_rule_W_at_1.25_m_s": r3(c["P_keyhole_rule_W_at_vcap"], 1),
        "P_lof_bound_W_at_1.25_m_s_hatch_50um": r3(c["P_lof_bound_W_at_vcap_min_hatch"], 1),
        "P_lof_bound_W_at_1.25_m_s_hatch_100um": r3(c["P_lof_bound_W_at_vcap_ref_hatch"], 1),
        "window_open": c["window_open"],
        "window_area_W_m_s": r3(g(w, "area_W_m_s"), 1),
        "window_P_lo_W_at_1.25_m_s": r3(g(w, "P_lo_W_at_vcap"), 1), "window_P_hi_W_at_1.25_m_s": r3(g(w, "P_hi_W_at_vcap"), 1),
        "window_v_min_m_s": r3(g(w, "v_open_min_m_s"), 2), "window_v_max_m_s": r3(g(w, "v_open_max_m_s"), 2),
        "best_power_W": r3(g(b, "P_W"), 1), "best_speed_m_s": r3(g(b, "v_m_s"), 2), "best_hatch_um": r3(g(b, "hatch_um"), 1),
        "pool_width_um": r3(g(b, "W_um"), 1), "pool_depth_um": r3(g(b, "D_um"), 1), "pool_L_over_W": r3(g(b, "LW"), 2),
        "king_at_best": r3(g(b, "king"), 2), "keyhole_number_at_best": r3(g(b, "Ke"), 2), "tang_at_best": r3(g(b, "tang"), 3),
        "energy_density_J_mm3": r3(g(b, "Ev_J_mm3"), 1),
        "area_rate_mm2_s": r3(g(b, "area_rate_mm2_s"), 1), "build_rate_cm3_h": r3(g(b, "build_rate_cm3_h"), 2),
        "limited_by": g(b, "limited_by"),
        "margin_keyhole_W": r3(g(b, "margin_keyhole_W"), 1), "margin_lof_W": r3(g(b, "margin_lof_W"), 1),
        "laser_load_frac": r3(g(b, "laser_load_frac"), 3),
        "ft1_first_build_scan_h": r3(bl["ft1_first_build"]["scan_h"], 3) if bl else None,
        "ft1_first_build_no_dwell_h": r3(bl["ft1_first_build"]["build_no_dwell_h"], 3) if bl else None,
        "t3_three_bars_scan_h": r3(bl["t3_three_bars"]["scan_h"], 2) if bl else None,
        "t3_three_bars_no_dwell_h": r3(bl["t3_three_bars"]["build_no_dwell_h"], 2) if bl else None,
        "ref_255W_reachable": c["ref"]["reachable"], "ref_power_W": c["ref"]["P_W"],
        "ref_pool_width_um": r3(c["ref"]["W_um"], 1), "ref_pool_depth_um": r3(c["ref"]["D_um"], 1),
        "ref_king": r3(c["ref"]["king"], 2),
        "rate_at_bounds_cm3_h": r3(g(bb, "build_rate_cm3_h"), 2), "power_at_bounds_W": r3(g(bb, "P_W"), 1),
        "status": STATUS[c["alloy"]],
    }


RECORD_METRICS = [
    # (metric, unit, key in the flat row, note)
    ("spot_1e2_diameter", "um", "spot_um", "from lasers.csv"),
    ("keyhole_bound_power_at_1.25_m_s", "W", "P_keyhole_bound_W_at_1.25_m_s", "King's normalized enthalpy = 30"),
    ("lack_of_fusion_bound_power_at_1.25_m_s", "W", "P_lof_bound_W_at_1.25_m_s_hatch_50um",
     "Tang's sum = 1 with a 0.05 mm hatch, 30 um layers: below this no usable hatch makes a dense part"),
    ("window_area", "W*m/s", "window_area_W_m_s", "usable window (the margin rule), 0.30-1.25 m/s, up to the laser's rating"),
    ("window_power_min_at_1.25_m_s", "W", "window_P_lo_W_at_1.25_m_s", "lower edge of the usable window at the speed limit"),
    ("window_power_max_at_1.25_m_s", "W", "window_P_hi_W_at_1.25_m_s", "upper edge: the laser's rating or the keyhole rule"),
    ("power_best", "W", "best_power_W", "power at the bed at the best point"),
    ("speed_best", "m/s", "best_speed_m_s", ""),
    ("hatch_best", "um", "best_hatch_um", "the widest hatch the lack-of-fusion rule allows"),
    ("pool_width", "um", "pool_width_um", "at the best point"),
    ("pool_depth", "um", "pool_depth_um", "at the best point"),
    ("king_enthalpy_best", "-", "king_at_best", "keyhole mode starts at 30"),
    ("tang_sum_best", "-", "tang_at_best", "lack of fusion above 1"),
    ("margin_to_keyhole_bound", "W", "margin_keyhole_W", "power that could be added at this speed before King = 30"),
    ("margin_to_lack_of_fusion_bound", "W", "margin_lof_W", "power that could be lost at this speed and hatch before Tang = 1"),
    ("laser_load", "fraction of rating", "laser_load_frac", ""),
    ("area_rate_best", "mm2/s", "area_rate_mm2_s", "speed x hatch"),
    ("build_rate_best", "cm3/h", "build_rate_cm3_h", "speed x hatch x layer"),
    ("scan_time_ft1_first_build", "h", "ft1_first_build_scan_h", "Ø40 first build, 10 mm; list time only"),
    ("build_time_ft1_first_build_no_dwell", "h", "ft1_first_build_no_dwell_h", "with the repo's 3.07 s recoat a layer, no thermal dwell"),
    ("scan_time_t3_three_bars", "h", "t3_three_bars_scan_h", "T3 three bars, 11 mm; list time only"),
    ("build_time_t3_three_bars_no_dwell", "h", "t3_three_bars_no_dwell_h", "with the repo's 5.6 s recoat a layer, no thermal dwell"),
    ("pool_width_at_255W_1.25_m_s", "um", "ref_pool_width_um", "at the round-2 reference point, or at the rating if lower"),
    ("pool_depth_at_255W_1.25_m_s", "um", "ref_pool_depth_um", "at the round-2 reference point, or at the rating if lower"),
    ("build_rate_at_bounds", "cm3/h", "rate_at_bounds_cm3_h", "no margin: King = 30 and Tang = 1; an upper limit, not a set to run"),
]


def records_for(rows):
    recs = []
    for r in rows:
        rule = f"rule: King <= {r['rule_king_max']:g}, Tang <= {r['rule_tang_max']:g}; A {r['absorptivity']:g}, plate {r['plate_C']:.0f} C, {r['layer_um']:.0f} um layers"
        for metric, unit, key, note in RECORD_METRICS:
            v = r.get(key)
            st = "from repo" if metric == "spot_1e2_diameter" else r["status"]
            n = note if metric == "spot_1e2_diameter" else (note + ("; " if note else "") + rule)
            if metric.startswith("pool_") and metric.endswith("1.25_m_s") and not r["ref_255W_reachable"]:
                n = f"at the laser's {r['ref_power_W']:.0f} W (it cannot reach 255 W); " + rule
            recs.append(dict(config=r["laser_id"], alloy=r["alloy"], metric=metric, value=v, unit=unit, status=st,
                             source=SRC, note=n))
        recs.append(dict(config=r["laser_id"], alloy=r["alloy"], metric="limited_by", value=r["limited_by"] or "no usable window",
                         unit="-", status=r["status"], source=SRC, note=rule))
    return recs


def stage1(lasers, res):
    rows, per = [], {}
    for L in lasers:
        per[L["laser_id"]] = {}
        for alloy in ALLOYS:
            c = case(alloy, L["power_W"], L["spot_um"])
            fr = flat_row(L, c)
            rows.append(fr)
            per[L["laser_id"]][alloy] = {k: v for k, v in fr.items() if k not in ("laser_id",)}
        M.flush()
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "process_by_laser.csv.tmp"
    with tmp.open("w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, OUT / "process_by_laser.csv")
    res["records"] = records_for(rows)
    res["per_laser"] = per
    return rows


def meta(cal):
    return {
        "model": "Eagar-Tsai (Gaussian surface source, constant properties, no latent heat), process/meltpool.py unchanged",
        "criteria": {"keyhole": "King et al. 2014 normalized enthalpy, threshold 30 (doi:10.1016/j.jmatprotec.2014.06.005)",
                     "lack_of_fusion": "Tang, Pistorius and Beuth 2017, (H/W)^2 + (t/D)^2 <= 1 (doi:10.1016/j.addma.2016.12.001)",
                     "balling": "L/W > pi (Yadroitsev et al. 2010); never reached for AlSi10Mg; not applied to 316L (see README)"},
        "margin_rule": {a: {"king_max": RULES[a][0], "tang_max": RULES[a][1], "hatch_min_um": M.H_MIN_UM} for a in ALLOYS},
        "absorptivity": A0,
        "materials": {a: {"rho_kg_m3": M.MATS[a].rho, "cp_J_kgK": M.MATS[a].cp, "k_W_mK": M.MATS[a].k,
                          "T_liquidus_C": M.MATS[a].T_liq, "note": M.MATS[a].note} for a in ALLOYS},
        "calibration": {
            "AlSi10Mg": "A = 0.199 fitted to 15 published track widths (Bosio 2019, Kempen 2011, Tang 2017), rms log error 0.17 "
                        "(process/README.md 2.1); 0.20 used, as in sourcing/power_120v_check.py",
            "316L": cal,
        },
        "speed_limit_m_s": M.V_CAP, "speed_limit_note": "hurrySCAN 25 marking speed 1.27 m/s at f = 254.4 mm; the repo's sets stop at 1.25",
        "speed_min_m_s": M.V_MIN, "layer_um": M.LAYER_UM, "plate_C": T0,
        "plate_note": "200 C is FT-1's plate set point; it is used for both alloys (316L does not need it; the cold-plate case is in the sensitivity table)",
        "power_note": "the model's power is at the powder; the laser's rating is used as the ceiling with no optics loss",
        "builds": M.BUILDS, "build_time_method": "laser-on time a layer (E/255 W) scaled by 125 mm2/s over the area rate; jumps, delays and recoat unchanged (as sourcing/power_120v_check.py)",
        "status_by_alloy": STATUS,
    }


def main():
    t0 = time.time()
    lasers = read_lasers()
    cal = M.calibrate_316l()
    A = A0["316L"]
    kt = M.kamath_table(A)
    kp = M.kamath_pillars(A)
    cal_block = dict(source="Kamath et al. 2014, doi:10.1007/s00170-014-5954-9 (OSTI 1116929), Tables 3 and 4: Concept Laser M2, "
                            "D4sigma 54 um, 30 um layers",
                     fits=cal, A_used=A, tracks=kt, pillars=kp)
    res = dict(records=[], per_laser={}, meta=meta(cal_block))
    rows = stage1(lasers, res)
    write_json(res)
    print(f"stage 1 written: {len(rows)} rows, {len(res['records'])} records, {time.time() - t0:.0f} s", flush=True)
    import process_stages as S           # the later stages (sensitivity, limits, spots); added to the same file
    S.run(lasers, res, write_json, case, t0)


if __name__ == "__main__":
    main()
