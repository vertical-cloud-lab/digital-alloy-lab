"""Later stages of process_window.py: sensitivity, the 200 W / 300 W limits, thicker layers and larger spots.

Each stage adds a block to the same results.json (replaced whole each time) and its own small CSV.
"""
from __future__ import annotations

import csv
import math
import os
import time

import numpy as np

import process_model as M

SRC = "analysis/configurations/process_stages.py"
P_CLASSES = (100.0, 150.0, 200.0, 250.0, 300.0, 350.0, 400.0, 500.0)
LAYERS = (20.0, 30.0, 40.0, 50.0, 60.0, 80.0, 100.0)
SPOT_FOCUS = 76.2
SPOTS = (76.2, 90.0, 100.0, 110.0, 125.0, 150.0, 175.0, 200.0)
V_EXT = np.round(np.concatenate([M.V_OPT, np.arange(1.35, 2.5001, 0.10), [2.75, 3.0, 3.5, 4.0]]), 3)
RAYLEIGH_76 = 3.88       # mm, lasers.csv, 5 mm beam, M2 1.1, 1070 nm


def _csv(path, rows):
    tmp = path.with_suffix(path.suffix + ".tmp")
    cols = []
    for r in rows:
        for k in r:
            if k not in cols:
                cols.append(k)
    with tmp.open("w", newline="") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


def r3(x, n=3):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else round(float(x), n)


def defocus_mm(spot_um, focus_um, rayleigh_mm):
    """Distance from focus at which a Gaussian beam's 1/e2 diameter has grown from focus_um to spot_um."""
    return rayleigh_mm * math.sqrt(max((spot_um / focus_um) ** 2 - 1.0, 0.0))


# ----------------------------------------------------------------------------------------------------------------
# Stage 2: sensitivity
# ----------------------------------------------------------------------------------------------------------------
def sensitivity(lasers, res, case, A0, RULES, STATUS, T0):
    rows, recs = [], []
    done = {}
    for L in lasers:
        assumed = L["M2_basis"].strip().lower().startswith("assumed")
        for alloy in ("AlSi10Mg", "316L"):
            A, spot, P_cap = A0[alloy], L["spot_um"], L["power_W"]
            mat, rule = M.MATS[alloy], RULES[alloy]
            variants = {"absorptivity -20 %": dict(A=0.8 * A), "absorptivity +20 %": dict(A=1.2 * A),
                        "spot -10 %": dict(spot=0.9 * spot), "spot +10 %": dict(spot=1.1 * spot),
                        "plate at 25 C": dict(T0=25.0)}
            if assumed:
                variants[f"M2 1.1 instead of the assumed {L['M2']:g}"] = dict(spot=spot * 1.1 / L["M2"])
                variants[f"M2 {L['M2'] + 0.2:g} instead of the assumed {L['M2']:g}"] = dict(spot=spot * (L["M2"] + 0.2) / L["M2"])
            base = case(alloy, P_cap, spot)
            bp = base["best"]
            for name, kw in variants.items():
                A_, s_, T_ = kw.get("A", A), kw.get("spot", spot), kw.get("T0", T0)
                key = (alloy, P_cap, round(s_, 3), round(A_, 5), T_)
                if key not in done:
                    c = case(alloy, P_cap, s_, A=A_, T0_=T_, with_window=False)
                    pt = None
                    if bp is not None:
                        pt = M.point(mat, s_ * 1e-6 / 2, A_, T_, bp["P_W"], bp["v_m_s"], M.LAYER_UM, hatch_um=bp["hatch_um"])
                    done[key] = (c, pt)
                c, pt = done[key]
                nb = c["best"]
                row = dict(laser_id=L["laser_id"], alloy=alloy, power_W=P_cap, spot_um=spot, variant=name,
                           nominal_rate_cm3_h=r3(bp["build_rate_cm3_h"], 2) if bp else None,
                           reoptimized_rate_cm3_h=r3(nb["build_rate_cm3_h"], 2) if nb else None,
                           rate_change_pct=r3(100 * (nb["build_rate_cm3_h"] / bp["build_rate_cm3_h"] - 1), 1) if (nb and bp) else None,
                           reoptimized_power_W=r3(nb["P_W"], 1) if nb else None, reoptimized_speed_m_s=r3(nb["v_m_s"], 2) if nb else None,
                           reoptimized_hatch_um=r3(nb["hatch_um"], 1) if nb else None,
                           nominal_set_king=r3(pt["king"], 2) if pt else None, nominal_set_tang=r3(pt["tang"], 3) if pt else None,
                           nominal_set_inside_bounds=(bool(pt["king"] <= M.KING_TH and pt["tang"] <= 1.0) if pt else None),
                           status=STATUS[alloy])
                rows.append(row)
                slug = (name.replace(" %", "pct").replace("absorptivity ", "A_").replace("spot ", "spot_").replace("plate at 25 C", "plate_25C")
                        .replace(" instead of the assumed ", "_not_").replace("M2 ", "M2_").replace("+", "plus").replace("-", "minus").replace(" ", ""))
                note = (f"{name}: the nominal set re-run gives King {row['nominal_set_king']}, Tang {row['nominal_set_tang']} "
                        f"({'inside' if row['nominal_set_inside_bounds'] else 'OUTSIDE'} the bounds King 30 and Tang 1); "
                        f"re-optimized under the same rule: {row['reoptimized_power_W']} W, {row['reoptimized_speed_m_s']} m/s, "
                        f"hatch {row['reoptimized_hatch_um']} um") if pt else f"{name}: no usable window at the nominal settings"
                recs.append(dict(config=L["laser_id"], alloy=alloy, metric=f"build_rate_best__{slug}", value=row["reoptimized_rate_cm3_h"],
                                 unit="cm3/h", status=STATUS[alloy], source=SRC, note=note))
        M.flush()
    return rows, recs


# ----------------------------------------------------------------------------------------------------------------
# Stage 3: power classes, layers and spots
# ----------------------------------------------------------------------------------------------------------------
def best(alloy, P_cap, spot_um, layer_um, rule, A0, T0, v_grid=M.V_OPT):
    mat = M.MATS[alloy]
    return M.best_point(mat, spot_um * 1e-6 / 2, A0[alloy], T0, P_cap, layer_um, king_max=rule[0], tang_max=rule[1], v_grid=v_grid)


def max_layer(alloy, P_cap, spot_um, rule, A0, T0, lo=5.0, hi=400.0):
    """Thickest layer (um) for which the rule still leaves a usable point (hatch >= 0.05 mm)."""
    if best(alloy, P_cap, spot_um, lo, rule, A0, T0) is None:
        return 0.0
    for _ in range(22):
        mid = 0.5 * (lo + hi)
        if best(alloy, P_cap, spot_um, mid, rule, A0, T0) is None:
            hi = mid
        else:
            lo = mid
    return lo


def best_layer(alloy, P_cap, spot_um, rule, A0, T0, layers=np.arange(20.0, 200.1, 5.0)):
    top = None
    for t in layers:
        b = best(alloy, P_cap, spot_um, float(t), rule, A0, T0)
        if b is not None and (top is None or b["build_rate_cm3_h"] > top["build_rate_cm3_h"]):
            top = b
    return top


def classes(res, A0, RULES, STATUS, T0):
    BOUNDS = (M.KING_TH, 1.0)
    rows = []
    for alloy in ("AlSi10Mg", "316L"):
        for spot in SPOTS:
            for P in P_CLASSES:
                for rname, rule in (("margin rule", RULES[alloy]), ("at the bounds", BOUNDS)):
                    for t in LAYERS:
                        b = best(alloy, P, spot, t, rule, A0, T0)
                        bt = M.build_times(b["area_rate_mm2_s"], t) if b else None
                        rows.append(dict(alloy=alloy, spot_um=spot, defocus_mm_from_76um=r3(defocus_mm(spot, SPOT_FOCUS, RAYLEIGH_76), 2),
                                         laser_W=P, layer_um=t, rule=rname, king_max=rule[0], tang_max=rule[1], dense=b is not None,
                                         power_W=r3(b["P_W"], 1) if b else None, speed_m_s=r3(b["v_m_s"], 2) if b else None,
                                         hatch_um=r3(b["hatch_um"], 1) if b else None, pool_width_um=r3(b["W_um"], 1) if b else None,
                                         pool_depth_um=r3(b["D_um"], 1) if b else None, king=r3(b["king"], 2) if b else None,
                                         area_rate_mm2_s=r3(b["area_rate_mm2_s"], 1) if b else None,
                                         build_rate_cm3_h=r3(b["build_rate_cm3_h"], 2) if b else None,
                                         limited_by=b["limited_by"] if b else "no dense point",
                                         ft1_first_build_no_dwell_h=r3(bt["ft1_first_build"]["build_no_dwell_h"], 3) if bt else None,
                                         t3_three_bars_no_dwell_h=r3(bt["t3_three_bars"]["build_no_dwell_h"], 2) if bt else None,
                                         status=STATUS[alloy]))
            M.flush()
    summ = []
    for alloy in ("AlSi10Mg", "316L"):
        for spot in SPOTS:
            for P in P_CLASSES:
                row = dict(alloy=alloy, spot_um=spot, laser_W=P)
                for rname, rule in (("rule", RULES[alloy]), ("bounds", BOUNDS)):
                    row[f"max_dense_layer_um_{rname}"] = r3(max_layer(alloy, P, spot, rule, A0, T0), 1)
                    bl = best_layer(alloy, P, spot, rule, A0, T0)
                    row[f"best_layer_um_{rname}"] = bl["layer_um"] if bl else None
                    row[f"best_layer_rate_cm3_h_{rname}"] = r3(bl["build_rate_cm3_h"], 2) if bl else None
                    row[f"best_layer_power_W_{rname}"] = r3(bl["P_W"], 1) if bl else None
                    row[f"best_layer_hatch_um_{rname}"] = r3(bl["hatch_um"], 1) if bl else None
                    row[f"best_layer_speed_m_s_{rname}"] = r3(bl["v_m_s"], 2) if bl else None
                    b30 = best(alloy, P, spot, 30.0, rule, A0, T0)
                    row[f"rate_30um_cm3_h_{rname}"] = r3(b30["build_rate_cm3_h"], 2) if b30 else None
                row["status"] = STATUS[alloy]
                summ.append(row)
    return rows, summ


def stop_points(A0, RULES, STATUS, T0):
    """Where a laser of a given power stops making a dense part at the 76 um spot: the widest hatch and the thickest
    layer at the scan head's 1.25 m/s, and the speed at which full power no longer fuses a 30 um layer."""
    out = []
    w0 = SPOT_FOCUS * 1e-6 / 2
    for alloy in ("AlSi10Mg", "316L"):
        mat, A, rule = M.MATS[alloy], A0[alloy], RULES[alloy]
        for P in (150.0, 200.0, 250.0, 300.0, 400.0, 500.0):
            row = dict(alloy=alloy, laser_W=P, spot_um=SPOT_FOCUS)
            for rname, (kmax, tmax) in (("rule", rule), ("bounds", (M.KING_TH, 1.0))):
                Pu = min(P, M.p_at_king(mat, M.V_CAP, A, w0, kmax))
                W, D, L = M.dims(mat, w0, M.V_CAP, Pu, A, T0)
                row[f"power_used_W_at_1.25_{rname}"] = r3(Pu, 1)
                row[f"pool_W_um_{rname}"] = r3(W, 1)
                row[f"pool_D_um_{rname}"] = r3(D, 1)
                row[f"max_hatch_um_30um_layer_{rname}"] = r3(M.hatch_allowed(W, D, 30.0, tmax), 1)
                # thickest layer with the narrowest usable hatch (0.05 mm), at 1.25 m/s
                r = tmax - (M.H_MIN_UM / W) ** 2
                row[f"max_layer_um_at_1.25_hatch_50um_{rname}"] = r3(D * math.sqrt(r), 1) if r > 0 else 0.0
                for t in (40.0, 50.0, 60.0):
                    row[f"max_hatch_um_{t:.0f}um_layer_{rname}"] = r3(M.hatch_allowed(W, D, t, tmax), 1)
            # the speed at which full power stops fusing a 30 um layer (no scan-head limit, no keyhole rule)
            for H in (50.0, 100.0):
                vs, ts = [], []
                for v in V_EXT:
                    W, D, L = M.dims(mat, w0, float(v), P, A, T0)
                    vs.append(float(v))
                    ts.append(M.tang(W, D, H, 30.0))
                ts = np.array(ts)
                ok = ts <= 1.0
                if ok.all():
                    vstop = f">{vs[-1]:g}"
                elif not ok.any():
                    vstop = f"<{vs[0]:g}"
                else:
                    i = int(np.where(ok)[0][-1])
                    vstop = vs[i] if i == len(vs) - 1 else round(vs[i] + (1.0 - ts[i]) * (vs[i + 1] - vs[i]) / (ts[i + 1] - ts[i]), 2)
                row[f"speed_where_full_power_stops_fusing_m_s_hatch_{H:.0f}um"] = vstop
            row["status"] = STATUS[alloy]
            out.append(row)
        M.flush()
    return out


def per_laser_gain(lasers, res, case, A0, RULES, STATUS, T0):
    """What each laser's power buys beyond its in-focus spot at 30 um: the best rate over larger spots (defocus or a
    shorter collimator) and over layer thickness."""
    rows, recs = [], []
    memo = {}
    for L in lasers:
        for alloy in ("AlSi10Mg", "316L"):
            rule = RULES[alloy]
            key = (alloy, L["power_W"], L["spot_um"])
            if key not in memo:
                nom = best(alloy, L["power_W"], L["spot_um"], 30.0, rule, A0, T0)
                spots = [L["spot_um"]] + [s for s in SPOTS if s > L["spot_um"] + 1.0]
                top30, topany = None, None
                for s in spots:
                    for t in (30.0, 40.0, 50.0, 60.0):
                        b = best(alloy, L["power_W"], s, t, rule, A0, T0)
                        if b is None:
                            continue
                        b = dict(b, spot_um=s)
                        if t == 30.0 and (top30 is None or b["build_rate_cm3_h"] > top30["build_rate_cm3_h"]):
                            top30 = b
                        if topany is None or b["build_rate_cm3_h"] > topany["build_rate_cm3_h"]:
                            topany = b
                memo[key] = (nom, top30, topany)
            nom, top30, topany = memo[key]
            nr = nom["build_rate_cm3_h"] if nom else None

            def pack(b):
                if b is None:
                    return dict(rate=None)
                return dict(rate=r3(b["build_rate_cm3_h"], 2), spot_um=b["spot_um"], layer_um=b["layer_um"], power_W=r3(b["P_W"], 1),
                            speed_m_s=r3(b["v_m_s"], 2), hatch_um=r3(b["hatch_um"], 1),
                            defocus_mm=r3(defocus_mm(b["spot_um"], L["spot_um"], L["rayleigh_mm"]), 2),
                            gain_pct=r3(100 * (b["build_rate_cm3_h"] / nr - 1), 0) if nr else None,
                            t3_no_dwell_h=r3(M.build_times(b["area_rate_mm2_s"], b["layer_um"])["t3_three_bars"]["build_no_dwell_h"], 2),
                            ft1_no_dwell_h=r3(M.build_times(b["area_rate_mm2_s"], b["layer_um"])["ft1_first_build"]["build_no_dwell_h"], 3))
            a, b_ = pack(top30), pack(topany)
            rows.append(dict(laser_id=L["laser_id"], alloy=alloy, power_W=L["power_W"], focus_spot_um=L["spot_um"],
                             rate_in_focus_30um_cm3_h=r3(nr, 2) if nr else None,
                             rate_best_spot_30um_cm3_h=a["rate"], best_spot_um_30um=a.get("spot_um"), defocus_mm_30um=a.get("defocus_mm"),
                             power_W_30um=a.get("power_W"), hatch_um_30um=a.get("hatch_um"), gain_pct_30um=a.get("gain_pct"),
                             t3_no_dwell_h_best_spot_30um=a.get("t3_no_dwell_h"),
                             rate_best_spot_and_layer_cm3_h=b_["rate"], best_spot_um=b_.get("spot_um"), best_layer_um=b_.get("layer_um"),
                             defocus_mm=b_.get("defocus_mm"), power_W_best=b_.get("power_W"), hatch_um_best=b_.get("hatch_um"),
                             speed_m_s_best=b_.get("speed_m_s"), gain_pct=b_.get("gain_pct"), t3_no_dwell_h_best=b_.get("t3_no_dwell_h"),
                             ft1_no_dwell_h_best=b_.get("ft1_no_dwell_h"), status=STATUS[alloy]))
            rulenote = f"rule: King <= {rule[0]:g}, Tang <= {rule[1]:g}"
            if a["rate"] is not None:
                recs.append(dict(config=L["laser_id"], alloy=alloy, metric="build_rate_best_larger_spot_30um", value=a["rate"], unit="cm3/h",
                                 status=STATUS[alloy], source=SRC,
                                 note=f"spot {a['spot_um']:g} um ({a['defocus_mm']} mm out of focus, or a smaller collimated beam), "
                                      f"{a['power_W']} W, hatch {a['hatch_um']} um, 30 um layers: {a['gain_pct']:+.0f} % against the in-focus spot; {rulenote}"))
            if b_["rate"] is not None:
                recs.append(dict(config=L["laser_id"], alloy=alloy, metric="build_rate_best_larger_spot_and_layer", value=b_["rate"], unit="cm3/h",
                                 status=STATUS[alloy], source=SRC,
                                 note=f"spot {b_['spot_um']:g} um ({b_['defocus_mm']} mm out of focus), {b_['layer_um']:g} um layers, {b_['power_W']} W, "
                                      f"{b_['speed_m_s']} m/s, hatch {b_['hatch_um']} um: {b_['gain_pct']:+.0f} % against the in-focus spot at 30 um; "
                                      f"spots up to 200 um and layers of 30-60 um searched; {rulenote}"))
                recs.append(dict(config=L["laser_id"], alloy=alloy, metric="build_time_t3_three_bars_no_dwell_best_spot_and_layer", value=b_["t3_no_dwell_h"],
                                 unit="h", status=STATUS[alloy], source=SRC, note=f"at the spot and layer above; recoat 5.6 s a layer from the repo; {rulenote}"))
        M.flush()
    return rows, recs


def check_120v(A0, T0):
    """Reproduce sourcing/2026-12-11-120v-lasers.md section 5.1 with its own search (quantized hatch and power)."""
    import meltpool as mp
    doc = {150.0: (150, 1.05, 0.06, 0.50), 200.0: (200, 1.20, 0.08, 0.77), 250.0: (250, 1.20, 0.10, 0.96),
           300.0: (255, 1.25, 0.10, 1.00), 400.0: (255, 1.25, 0.10, 1.00)}
    rows = []
    for cap, d in doc.items():
        q = M.quantized_set(M.ALSI10MG, mp.W0[5.0], 0.20, T0, cap)
        rows.append(dict(laser_W=cap, power_W=q["P_W"], speed_m_s=q["v_m_s"], hatch_mm=q["hatch_mm"], pool_W_um=r3(q["W_um"], 0),
                         pool_D_um=r3(q["D_um"], 0), tang=r3(q["tang"], 2), king=r3(q["king"], 1), J_mm3=r3(q["Ev_J_mm3"], 0),
                         area_rate_vs_255W_set=r3(q["area_rate_vs_ref"], 2), doc_power_W=d[0], doc_speed_m_s=d[1], doc_hatch_mm=d[2],
                         doc_area_rate=d[3],
                         matches=bool(q["P_W"] == d[0] and abs(q["v_m_s"] - d[1]) < 1e-6 and abs(q["hatch_mm"] - d[2]) < 1e-6
                                      and abs(round(q["area_rate_vs_ref"], 2) - d[3]) < 0.006)))
    M.flush()
    return rows


def run(lasers, res, write_json, case, t0):
    import process_window as PW
    A0, RULES, STATUS, T0 = PW.A0, PW.RULES, PW.STATUS, PW.T0
    OUT = PW.OUT
    # the 120 V study's table
    res["check_120v_study"] = dict(source="sourcing/2026-12-11-120v-lasers.md section 5.1 (power_120v_check.py)", rows=check_120v(A0, T0))
    write_json(res)
    print(f"120 V check: {[r['matches'] for r in res['check_120v_study']['rows']]}, {time.time() - t0:.0f} s", flush=True)
    # stage 3 first (the decision numbers), then per-laser gains, then sensitivity
    sp = stop_points(A0, RULES, STATUS, T0)
    _csv(OUT / "process_stop_points.csv", sp)
    res["stop_points"] = sp
    write_json(res)
    print(f"stop points written, {time.time() - t0:.0f} s", flush=True)
    rows, summ = classes(res, A0, RULES, STATUS, T0)
    _csv(OUT / "process_classes.csv", rows)
    _csv(OUT / "process_class_summary.csv", summ)
    res["classes"] = dict(note="best point for a laser of each power at each spot (defocused or re-collimated) and layer; 'margin rule' and "
                               "'at the bounds' (King 30, Tang 1)", rows=rows, summary=summ)
    write_json(res)
    print(f"classes written: {len(rows)} rows, {time.time() - t0:.0f} s", flush=True)
    grow, grec = per_laser_gain(lasers, res, case, A0, RULES, STATUS, T0)
    _csv(OUT / "process_gain_by_laser.csv", grow)
    res["records"] = [r for r in res["records"] if not r["metric"].startswith(("build_rate_best_larger", "build_time_t3_three_bars_no_dwell_best"))] + grec
    for g in grow:
        res["per_laser"][g["laser_id"]][g["alloy"]]["larger_spot_and_layer"] = {k: v for k, v in g.items() if k not in ("laser_id", "alloy")}
    write_json(res)
    print(f"per-laser gains written, {time.time() - t0:.0f} s", flush=True)
    srow, srec = sensitivity(lasers, res, case, A0, RULES, STATUS, T0)
    _csv(OUT / "process_sensitivity.csv", srow)
    res["records"] = [r for r in res["records"] if "__" not in r["metric"]] + srec
    for s in srow:
        res["per_laser"][s["laser_id"]][s["alloy"]].setdefault("sensitivity", {})[s["variant"]] = {
            k: v for k, v in s.items() if k not in ("laser_id", "alloy", "variant", "power_W", "spot_um", "status")}
    res["meta"]["sensitivity_note"] = ("absorptivity +-20 %, spot +-10 %, a cold plate, and M2 where lasers.csv marks it assumed; for each, the nominal "
                                       "set is re-run (does it stay inside King 30 and Tang 1?) and the best point is searched again under the same rule")
    write_json(res)
    print(f"sensitivity written: {len(srow)} rows, {time.time() - t0:.0f} s", flush=True)
    return res
