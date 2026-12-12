#!/usr/bin/env python
"""Thermal records for the configuration comparison (PR 294, 2026-12-11).

Reads what has landed in analysis/out/configurations/thermal/fe_cases.json (thermal_fe.py, CalculiX-free: the repo's
own FE in analysis/fea/ft_thermal.py) and window_lens.json (thermal_window.py), and writes
analysis/out/configurations/thermal/results.json = {"records": [...], "convergence": [...]} atomically. Run it after
each case lands; a case that is missing leaves its records out.

Machine rows (FT-0, FT-1-d40, FT-1T3, FT-1V): heater power held at 200 °C, the heater supply, warm-up, plate and block
temperatures, box and stage temperatures, the plate's drift over the reference build with no dwell, and the layer
period and build time that hold +10 K. The reference builds are ft_thermal.py's: the Ø40 first-coupon program
(746 J delivered a layer, 6.46 s layers, 333 layers for 10 mm) and T3's three bars (8,321 J, 39.9 s, 366 layers for
11 mm), each at absorbed shares A = 0.3 and 0.6 (the range thermal.md uses).

Laser rows (every laser_id in lasers.csv): at the laser's best power per alloy (process/results.json, power_best and
area_rate_best), the energy a layer of the same two builds takes (E = P x (E_ref / 255 W) x (125 / area rate), as
process_model.py's build times), its mean over the no-dwell layer, the heat into the plate and the heat that leaves
the bed into the box at A = 0.3 and 0.6, the plate's steady rise with no dwell (the FE steady sweep, interpolated),
and the layer period and build time for +10 K. Window and cover slide: the heat absorbed and the focus shift at that
power (window_lens.json, interpolated in power).

    python thermal_table.py
"""
from __future__ import annotations

import csv
import json
import os
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUTC = HERE.parents[0] / "out" / "configurations"
OUT = OUTC / "thermal"
SRC_FE = "analysis/configurations/thermal_fe.py"
SRC_TAB = "analysis/configurations/thermal_table.py"
SRC_WIN = "analysis/configurations/thermal_window.py"

SET = 200.0
REF = {  # ft_thermal.py's reference builds
    "d40": dict(E=746.0, period=6.46, t_on=3.01, layers=333, height_mm=10.0, ref="sub_top",
                label="Ø40 first coupons (3 x 10 mm + 2 x 5 mm cubes), 10 mm", build="ft1_first_build"),
    "t3": dict(E=8321.0, period=39.9, t_on=33.0, layers=366, height_mm=11.0, ref="blanks_mean",
               label="T3 three bars, 11 mm", build="t3_three_bars"),
}
A_SET = (0.3, 0.6)
BAND = 10.0
BED_OF = {"FT-0": "d40", "FT-1-d40": "d40", "FT-1V": "d40", "FT-1T3": "t3"}
STEADY_OF = {"FT-0": "steady_ft0", "FT-1-d40": "steady_d40", "FT-1V": "steady_ft1v", "FT-1T3": "steady_t3"}
WARM_OF = {"FT-1-d40": "warmup_d40", "FT-1V": "warmup_d40", "FT-1T3": "warmup_t3"}
SUPPLY = {"d40": dict(plate=100.0, block=200.0, text="2 x 50 W plate + 4 x 50 W block cartridges, 24 V"),
          "t3": dict(plate=200.0, block=200.0, text="4 x 50 W plate + 4 x 50 W block cartridges, 24 V"),
          "d25": dict(plate=50.0, block=200.0, text="1 x 50 W sleeve + 4 x 50 W block cartridges, 24 V")}
STACK_OF = {"d40": "d50.8-box", "t3": "d100-t3", "cube": "d50.8-cube"}


def r(x, n=3):
    return None if x is None else float(f"{float(x):.{n}g}") if abs(float(x)) > 0 else 0.0


class Rec(list):
    def add(self, config, metric, value, unit, status, source, note="", **kw):
        if value is None or (isinstance(value, float) and not np.isfinite(value)):
            return
        if isinstance(value, (float, np.floating)):
            value = r(value, 4)
        self.append(dict(config=config, metric=metric, value=value, unit=unit, status=status, source=source, note=note, **kw))


def load_json(p):
    try:
        return json.loads(p.read_text())
    except Exception:  # noqa: BLE001
        return {}


# ------------------------------------------------------------------------------------------------
# FE helpers
# ------------------------------------------------------------------------------------------------
def sweep_curve(case, ref):
    """(absorbed W, steady rise K over 200 °C) of a steady sweep, rise made non-decreasing."""
    if not case:
        return None
    rows = [dict(case["base"], P_abs_W=0.0)] + case.get("rows", [])
    P = np.array([x["P_abs_W"] for x in rows], float)
    T = np.array([x[ref] for x in rows], float) - SET
    o = np.argsort(P)
    return P[o], np.maximum.accumulate(T[o]), [rows[i] for i in o]


def rise_at(curve, Pm):
    P, T, _ = curve
    if Pm > P[-1]:                                    # past the sweep: linear from its last two points
        return T[-1] + (T[-1] - T[-2]) / (P[-1] - P[-2]) * (Pm - P[-1]), True
    return float(np.interp(Pm, P, T)), False


def p_at_rise(curve, band=BAND):
    P, T, _ = curve
    if T[-1] < band:
        return None
    i = int(np.argmax(T >= band))
    if i == 0:
        return float(P[0])
    return float(P[i - 1] + (band - T[i - 1]) * (P[i] - P[i - 1]) / (T[i] - T[i - 1]))


def heater_at(curve, Pm, key):
    P, _, rows = curve
    return float(np.interp(Pm, P, [x[key] for x in rows]))


# ------------------------------------------------------------------------------------------------
# Machines
# ------------------------------------------------------------------------------------------------
def machine_records(R, fe):
    for cfg, case in STEADY_OF.items():
        bed = BED_OF[cfg]
        s = fe.get(case)
        if not s:
            continue
        runs = s["runs"]
        src = f"{SRC_FE}:{case}"
        main = runs.get("gason_fan") or next(iter(runs.values()))
        mk = next(k for k, v in runs.items() if v is main)
        nn = f"{main['nodes']} nodes, mesh scale {s['mesh_scale']:g}"
        air = f"box air {main['T_in']:g} °C" + (" (cube air)" if cfg == "FT-1V" else "")
        R.add(cfg, "heater_power_held_200C", main["Q_total"], "W", "simulated", src,
              f"plate {main['Q_plate']:.1f} W + block {main['Q_block']:.1f} W to hold the substrate top center and the block TC at "
              f"200 °C; argon {'on' if main['gas_on'] else 'off'}, {air}; {nn}")
        for k, v in runs.items():
            R.add(cfg, "heater_power_held_200C_case", v["Q_total"], "W", "simulated", src,
                  f"plate {v['Q_plate']:.1f} + block {v['Q_block']:.1f} W; box air {v['T_in']:g} °C", case=k)
        if "gasoff_fan" in runs:
            R.add(cfg, "heater_power_idle_200C", runs["gasoff_fan"]["Q_total"], "W", "simulated", src,
                  "argon off (idle purge), fan on")
        if "gason_still" in runs:
            R.add(cfg, "heater_power_still_air_200C", runs["gason_still"]["Q_total"], "W", "simulated", src,
                  f"argon on, fan off (box air {runs['gason_still']['T_in']:g} °C)")
        sup = SUPPLY[bed]
        tot = sup["plate"] + sup["block"]
        R.add(cfg, "heater_supply_full_power", tot, "W", "from repo", "analysis/fea/ft_thermal.py:BED_SPEC", sup["text"])
        R.add(cfg, "heater_supply_current_24V", tot / 24.0, "A", "hand calculation", SRC_TAB, "full power of every cartridge at 24 V")
        R.add(cfg, "heater_supply_over_held", tot / main["Q_total"], "x", "hand calculation", SRC_TAB,
              f"full cartridge power over the power held at 200 °C ({mk})")
        R.add(cfg, "plate_mean_temperature", main["plate_mean"], "C", "simulated", src, f"substrate and heater plate, volume mean ({mk})")
        R.add(cfg, "plate_tc_reading", main["sensors"].get("tc_plate"), "C", "simulated", src,
              "what the plate thermocouple reads with the substrate top center at 200 °C (the plate loop's set point)")
        b = main.get("block") or {}
        R.add(cfg, "block_mean_temperature", b.get("mean"), "C", "simulated", src, mk)
        if b.get("min") is not None:
            R.add(cfg, "block_spread", b["max"] - b["min"], "K", "simulated", src, f"{b['min']:.1f}-{b['max']:.1f} °C ({mk})")
        if main.get("blanks"):
            R.add(cfg, "build_area_spread", main["blanks"]["max"] - main["blanks"]["min"], "K", "simulated", src,
                  "top face over the three blanks")
        if main.get("substrate_top_r15") and bed == "d40":
            x = main["substrate_top_r15"]
            if isinstance(x, dict) and "max" in x:
                R.add(cfg, "build_area_spread", x["max"] - x["min"], "K", "simulated", src, "substrate top over the Ø30 build area")
        for key, met, what in (("recoater", "recoater_stage_max", "recoater stage (50 °C rating), hottest point"),
                               ("platform", "piston_platform_mean", "piston stage platform (X-VSR20A, 0-50 °C), mean"),
                               ("deck", "deck_mean", "deck, mean")):
            v = main.get(key) or {}
            val = v.get("max" if met.endswith("max") else "mean")
            R.add(cfg, met, val, "C", "simulated", src, f"{what} ({mk})")
            st = runs.get("gason_still")
            if st and (st.get(key) or {}).get("max") is not None and met == "recoater_stage_max":
                R.add(cfg, "recoater_stage_max_still_air", st[key]["max"], "C", "simulated", src, "fan off")
        fl = main.get("flows") or {}
        R.add(cfg, "heater_heat_to_box_air", fl.get("box_air_load_W"), "W", "simulated", src,
              f"of the heater power, what the box air and walls take inside, the argon's share excluded ({mk})")
        if (main.get("gas") or {}).get("Q_W") is not None:
            R.add(cfg, "heater_heat_to_argon", main["gas"]["Q_W"], "W", "simulated", src, "carried out by the argon")
        elif fl.get("to_argon_W"):
            R.add(cfg, "heater_heat_to_argon", fl["to_argon_W"], "W", "simulated", src, "carried out by the argon")

    # from the repo, while the case here has not landed
    if "steady_ft1v" not in fe:
        R.add("FT-1V", "heater_power_held_200C", 57.7, "W", "from repo", "analysis/out/fea/thermal.md:Case 1",
              "10.9 W plate + 46.8 W block, cube air 36 °C with the fan (CAD v2 model; this run's steady_ft1v has not landed)")
        R.add("FT-1V", "recoater_stage_max", 36.0, "C", "from repo", "analysis/out/fea/thermal.md:Case 1", "cube air 36 °C with the fan")
        R.add("FT-1V", "recoater_stage_max_still_air", 61.0, "C", "from repo", "analysis/out/fea/thermal.md:Case 1", "fan off")
        R.add("FT-1V", "heater_supply_full_power", 300.0, "W", "from repo", "analysis/fea/ft_thermal.py:BED_SPEC", SUPPLY["d40"]["text"])
    if "warmup_t3" not in fe:
        for met, v in (("warmup_substrate_199C", 8.9), ("warmup_block_199C", 15.1), ("warmup_both_199C", 15.1)):
            R.add("FT-1T3", met, v, "min", "from repo", "analysis/out/fea/thermal_t3.md:Short answer",
                  "4 + 4 cartridges (400 W), MK-27 as drawn; this run's warmup_t3 has not landed", variant="8x50")

    # warm-up
    for cfg, case in WARM_OF.items():
        w = fe.get(case)
        if not w:
            continue
        src = f"{SRC_FE}:{case}"
        for vname, v in w["variants"].items():
            note = (f"{vname} cartridges ({v['total_W']:.0f} W, {v['amps_24V']} A at 24 V) from 20 °C under the PI loops, argon off, "
                    f"{v['nodes']} nodes, {v['dt_s']:g} s steps" + ("; the Ø40 cassette's case (FT-1V carries it over)" if cfg == "FT-1V" else ""))
            first = vname == next(iter(w["variants"]))
            for met, key in (("warmup_substrate_199C", "t_sub_199_s"), ("warmup_block_199C", "t_block_199_s"),
                             ("warmup_both_199C", "t_both_199_s"), ("warmup_substrate_settled_1K", "t_settle_sub_1K_s")):
                val = v.get(key)
                R.add(cfg, met if first else f"{met}_{vname}", None if val is None else val / 60.0, "min", "simulated", src, note, variant=vname)
            R.add(cfg, "warmup_substrate_overshoot" if first else f"warmup_substrate_overshoot_{vname}", v["sub_overshoot_K"], "K",
                  "simulated", src, note, variant=vname)
            R.add(cfg, "warmup_peak_power" if first else f"warmup_peak_power_{vname}", v["peak_W"], "W", "simulated", src, note, variant=vname)

    # the reference build: drift with no dwell, and the dwell for +10 K
    for cfg in ("FT-1-d40", "FT-1V", "FT-1T3"):
        bed = BED_OF[cfg]
        rb = REF[bed]
        case = f"laser_{bed}"
        cur = sweep_curve(fe.get(case), rb["ref"])
        if cur is None:
            continue
        src = f"{SRC_FE}:{case}"
        what = "substrate top center" if bed == "d40" else "mean of the three blanks' top"
        carry = "; the Ø40 cassette's case (thermal.md: FT-1V carries case 3 over)" if cfg == "FT-1V" else ""
        p10 = p_at_rise(cur)
        R.add(cfg, "laser_heat_allowed_plus10K", p10, "W", "simulated", src,
              f"mean absorbed laser heat that puts the {what}'s steady cycle mean 10 K over 200 °C, block held at 200 °C, plate loop on "
              f"its TC (FE steady sweep, {fe[case]['nodes']} nodes){carry}")
        for A in A_SET:
            Pm = A * rb["E"] / rb["period"]
            rise, extra = rise_at(cur, Pm)
            tr = (fe.get(f"lasertr_{bed}") or {}).get("runs", {}).get(f"set_A{A:g}")
            R.add(cfg, "plate_drift_no_dwell", rise, "K", "simulated", src,
                  f"{rb['label']}, {rb['period']:g} s layers, A = {A:g} ({Pm:.1f} W absorbed): steady rise of the {what}'s cycle mean"
                  + (" (past the sweep: extrapolated)" if extra else "") + carry, A=A)
            if tr:
                R.add(cfg, "plate_drift_no_dwell_transient", tr["rise_last_K"], "K", "simulated", f"{SRC_FE}:lasertr_{bed}",
                      f"after {tr['layers']} layers ({tr['t_end_s'] / 60:.0f} min), cycle mean; swing within a layer {tr['swing_last2_K']} K; "
                      f"+10 K at layer {tr['layer_at_plus10K']}{carry}", A=A)
                R.add(cfg, "block_tc_max_no_dwell", tr["tc_block_max"], "C", "simulated", f"{SRC_FE}:lasertr_{bed}", carry, A=A)
            R.add(cfg, "block_heater_no_dwell", heater_at(cur, Pm, "Q_block"), "W", "simulated", src,
                  "block heater power at that absorbed heat (0 means it has switched off and the block drifts up)" + carry, A=A)
            if p10:
                per = max(rb["period"], A * rb["E"] / p10)
                R.add(cfg, "layer_period_plus10K", per, "s", "simulated", src,
                      f"shortest layer that holds the cycle mean within +10 K: A E / P(+10 K) = {A:g} x {rb['E']:.0f} J / {p10:.1f} W"
                      + carry, A=A)
                R.add(cfg, "dwell_plus10K", per - rb["period"], "s", "simulated", src, "added to each layer" + carry, A=A)
                R.add(cfg, "build_time_plus10K", per * rb["layers"] / 3600.0, "h", "simulated", src,
                      f"{rb['label']}, {rb['layers']} layers{carry}", A=A)
            R.add(cfg, "build_time_no_dwell_ref", rb["period"] * rb["layers"] / 3600.0, "h", "from repo", "analysis/fea/ft_thermal.py",
                  f"{rb['label']} at {rb['period']:g} s a layer", A=A)
        lev = sweep_curve(fe.get(f"lever_{bed}") and dict(fe[f"lever_{bed}"], rows=fe[f"lever_{bed}"]["lever_rows"]), rb["ref"])
        if lev:
            p10l = p_at_rise(lev)
            R.add(cfg, "laser_heat_allowed_plus10K_block_minus20K", p10l, "W", "simulated", f"{SRC_FE}:lever_{bed}",
                  "the same with the block held at 180 °C and the plate heater off during the build" + carry)


# ------------------------------------------------------------------------------------------------
# Lasers
# ------------------------------------------------------------------------------------------------
def laser_records(R, fe, win):
    lasers = list(csv.DictReader(open(OUTC / "lasers.csv")))
    proc = load_json(OUTC / "process" / "results.json").get("per_laser", {})
    curves = {bed: sweep_curve(fe.get(f"laser_{bed}"), REF[bed]["ref"]) for bed in REF}
    rows = win.get("rows", [])

    def win_at(stack, element, case_kw, P, key):
        rr = sorted((x for x in rows if x["stack"] == stack and x["element"] == element and case_kw in x["case"]), key=lambda x: x["laser_W"])
        if not rr:
            return None
        Ps = np.array([x["laser_W"] for x in rr])
        V = np.array([x[key] for x in rr])
        if P > Ps[-1]:
            return float(V[-1] + (V[-1] - V[-2]) / (Ps[-1] - Ps[-2]) * (P - Ps[-1]))
        return float(np.interp(P, Ps, V))

    for la in lasers:
        lid = la["laser_id"]
        for alloy, pl in proc.get(lid, {}).items():
            P = pl.get("best_power_W")
            if not P:
                continue
            st_p = "estimate" if pl.get("status") == "estimate" else None
            for bed, rb in REF.items():
                bt = pl.get("ft1_first_build_no_dwell_h" if bed == "d40" else "t3_three_bars_no_dwell_h")
                if not bt:
                    continue
                nl = rb["layers"]
                E = P * (rb["E"] / 255.0) * (125.0 / pl["area_rate_mm2_s"])
                per0 = bt * 3600.0 / nl
                cfgs = "FT-1-d40, FT-1V, FT-0's plate" if bed == "d40" else "FT-1T3"
                base = dict(alloy=alloy, bed=bed)
                kw = f"{alloy} at {P:.0f} W (best point), {rb['label']}: {E:.0f} J delivered a layer, {per0:.2f} s layers with no dwell"
                R.add(lid, "layer_energy", E, "J", st_p or "hand calculation", SRC_TAB, kw, **base)
                R.add(lid, "build_time_no_dwell", bt, "h", pl.get("status", "simulated"), "analysis/configurations/process_window.py", kw, **base)
                for A in A_SET:
                    Pm = A * E / per0
                    b2 = dict(base, A=A)
                    R.add(lid, "plate_heat_mean_no_dwell", Pm, "W", st_p or "hand calculation", SRC_TAB,
                          f"{kw}; absorbed share A = {A:g}, mean over the layer", **b2)
                    R.add(lid, "box_heat_mean_no_dwell", (1 - A) * E / per0, "W", st_p or "hand calculation", SRC_TAB,
                          f"{kw}; the share not absorbed (1 - A), reflected and scattered off the bed into the box, mean over the layer", **b2)
                    cur = curves[bed]
                    if cur is None:
                        continue
                    rise, extra = rise_at(cur, Pm)
                    R.add(lid, "plate_rise_no_dwell", rise, "K", st_p or "simulated", f"{SRC_FE}:laser_{bed}",
                          f"{kw}; A = {A:g}; steady rise of the {'substrate top center' if bed == 'd40' else 'blanks'} cycle mean, FE sweep "
                          f"interpolated{' (past the sweep: extrapolated)' if extra else ''}; {cfgs}", **b2)
                    p10 = p_at_rise(cur)
                    if p10:
                        per = max(per0, A * E / p10)
                        R.add(lid, "layer_period_plus10K", per, "s", st_p or "simulated", f"{SRC_FE}:laser_{bed}",
                              f"{kw}; A = {A:g}; {p10:.1f} W allowed for +10 K", **b2)
                        R.add(lid, "dwell_plus10K", per - per0, "s", st_p or "simulated", f"{SRC_FE}:laser_{bed}", f"{kw}; A = {A:g}", **b2)
                        R.add(lid, "build_time_plus10K", per * nl / 3600.0, "h", st_p or "simulated", f"{SRC_FE}:laser_{bed}",
                              f"{kw}; A = {A:g}; {nl} layers", **b2)
            # window and cover slide (the beam passes them at its full power while lasing)
            for skey, stack in STACK_OF.items():
                bed = "t3" if skey == "t3" else "d40"
                cfgs = {"d40": "FT-0, FT-1-d40", "t3": "FT-1T3", "cube": "FT-1V"}[skey]
                b2 = dict(alloy=alloy, stack=stack, bed=bed)
                for case_kw, ctag in (("plausible", "clean"), ("bound", "bound")):
                    tot_abs, tot_dz, tot_dzp, tot_T = 0.0, 0.0, 0.0, None
                    for el in ("window", "slide"):
                        a = win_at(stack, el, case_kw, P, "P_abs_W")
                        if a is None:
                            continue
                        dz = win_at(stack, el, case_kw, P, "scanning_max_focus_shift_mm")
                        dzp = win_at(stack, el, case_kw, P, "parked_focus_shift_mm")
                        tm = win_at(stack, el, case_kw, P, "scanning_T_max_K")
                        nm = "window" if el == "window" else "cover_slide"
                        note = (f"{alloy} at {P:.0f} W; {cfgs} ({stack}); {'clean, 200 ppm absorbed a face' if ctag == 'clean' else 'bound, 0.1 % a face'} "
                                "+ 20 ppm/cm bulk")
                        R.add(lid, f"{nm}_heat_absorbed", a, "W", st_p or "hand calculation", f"{SRC_WIN}", note, case=ctag, **b2)
                        R.add(lid, f"{nm}_focus_shift_scanning", dz, "mm", st_p or "hand calculation", f"{SRC_WIN}",
                              note + "; largest shift while layer 1 scans (the repo's 255 W runs scaled by P and the absorbed share)", case=ctag, **b2)
                        R.add(lid, f"{nm}_temperature_rise_scanning", tm, "K", st_p or "hand calculation", f"{SRC_WIN}", note, case=ctag, **b2)
                        tot_abs += a
                        tot_dz += dz
                        tot_dzp += dzp
                    R.add(lid, "optics_heat_absorbed", tot_abs, "W", st_p or "hand calculation", SRC_WIN,
                          f"window + cover slide, {ctag}, {cfgs} ({stack}), {alloy} at {P:.0f} W", case=ctag, **b2)
                    R.add(lid, "focus_shift_scanning", tot_dz, "mm", st_p or "hand calculation", SRC_WIN,
                          f"window + cover slide added, {ctag}; the spot's Rayleigh length is {win.get('z_rayleigh_mm', 3.88):.2f} mm; {cfgs} ({stack})",
                          case=ctag, **b2)
                    try:
                        zr = float(la.get("rayleigh_mm") or win.get("z_rayleigh_mm", 3.88))
                    except ValueError:
                        zr = float(win.get("z_rayleigh_mm", 3.88))
                    R.add(lid, "spot_growth_scanning", 100.0 * (np.sqrt(1.0 + (tot_dz / zr) ** 2) - 1.0), "%", st_p or "hand calculation", SRC_TAB,
                          f"spot diameter growth at that focus shift, sqrt(1 + (dz / z_R)^2) - 1, with this laser's Rayleigh range {zr:.2f} mm "
                          f"(lasers.csv); {ctag}; {cfgs} ({stack}). The shift itself is for a 5 mm beam on the window", case=ctag, **b2)
                    R.add(lid, "focus_shift_parked", tot_dzp, "mm", st_p or "simulated", SRC_WIN,
                          f"window + cover slide added, {ctag}, beam parked until steady (a bound); {cfgs} ({stack})", case=ctag, **b2)


# ------------------------------------------------------------------------------------------------
# Convergence
# ------------------------------------------------------------------------------------------------
CONV = [  # (label, base case, base scale, [refined cases], quantity getters)
    ("steady_d40", "steady_d40", ["conv_steady_d40_1.3", "conv_steady_d40_0.7"]),
    ("steady_t3", "steady_t3", ["conv_steady_t3_1.3", "conv_steady_t3_0.8"]),
    ("steady_d25", "steady_d25", ["conv_steady_d25_1.3", "conv_steady_d25_0.7"]),
    ("warmup_d40", "warmup_d40", ["conv_warmup_d40_1.0", "conv_warmup_d40_0.8", "conv_warmup_d40_dt1"]),
    ("warmup_t3", "warmup_t3", ["conv_warmup_t3_1.0", "conv_warmup_t3_0.85", "conv_warmup_t3_dt1"]),
    ("warmup_d25", "warmup_d25", ["conv_warmup_d25_1.0", "conv_warmup_d25_0.8"]),
    ("laser_d40", "laser_d40", ["conv_laser_d40_1.0"]),
    ("laser_t3", "laser_t3", ["conv_laser_t3_1.0"]),
    ("lasertr_d40", "lasertr_d40", ["conv_lasertr_d40_1.0"]),
    ("lasertr_t3", "lasertr_t3", ["conv_lasertr_t3_1.0"]),
]


def conv_row(name, c):
    """The few numbers of a case that the comparison reports, for the mesh / time-step check."""
    o = dict(case=name, mesh_scale=c.get("mesh_scale"), nodes=c.get("nodes"))
    if "runs" in c and isinstance(c["runs"], dict) and "gason_fan" in c["runs"]:
        x = c["runs"]["gason_fan"]
        o.update(Q_total_W=x["Q_total"], Q_plate_W=x["Q_plate"], Q_block_W=x["Q_block"], block_mean_C=x["block_mean"],
                 plate_tc_C=x["sensors"].get("tc_plate"), deck_mean_C=(x.get("deck") or {}).get("mean"))
    elif "variants" in c:
        v = next(iter(c["variants"].values()))
        o.update(variant=next(iter(c["variants"])), dt_s=v["dt_s"], t_sub_199_min=r((v["t_sub_199_s"] or np.nan) / 60.0, 4),
                 t_block_199_min=r((v["t_block_199_s"] or np.nan) / 60.0, 4) if v["t_block_199_s"] else None,
                 sub_overshoot_K=v["sub_overshoot_K"], block_at_600s_C=v["block_at_s"].get("600"))
    elif "rows" in c and not isinstance(c["runs"] if "runs" in c else None, dict):
        ref = "blanks_mean" if c.get("bed") == "t3" else "sub_top"
        o["rise_K_at_W"] = {f"{x['P_abs_W']:g}": r(x[ref] - SET, 4) for x in c["rows"]}
        o["Q_block_W_at_W"] = {f"{x['P_abs_W']:g}": x["Q_block"] for x in c["rows"]}
    elif "runs" in c:
        for k, v in c["runs"].items():
            o[f"{k}_rise_last_K"] = v["rise_last_K"]
            o[f"{k}_swing_K"] = v["swing_last2_K"]
            o["dt_s"] = c.get("dt_s")
    return o


def convergence(fe):
    out = []
    for label, base, refs in CONV:
        have = [n for n in [base] + refs if n in fe]
        if len(have) < 2:
            out.append(dict(check=label, status="not run" if base in fe else "base case not run", cases=have))
            continue
        out.append(dict(check=label, status="run", rows=[conv_row(n, fe[n]) for n in have]))
    return out


H_SUB = {"d40": 2.0, "t3": 2.5, "d25": 1.6}     # ft_thermal.bodies(): the substrate's element size (mm) at mesh scale 1
PAIRS = [  # (check, coarse case, fine case, kind)
    ("steady_d40", "conv_steady_d40_1.3", "steady_d40", "steady"), ("steady_d40", "steady_d40", "conv_steady_d40_0.7", "steady"),
    ("steady_t3", "conv_steady_t3_1.3", "steady_t3", "steady"), ("steady_t3", "steady_t3", "conv_steady_t3_0.8", "steady"),
    ("steady_d25", "conv_steady_d25_1.3", "steady_d25", "steady"), ("steady_d25", "steady_d25", "conv_steady_d25_0.7", "steady"),
    ("warmup_d40", "warmup_d40", "conv_warmup_d40_1.0", "warm"), ("warmup_d40", "conv_warmup_d40_1.0", "conv_warmup_d40_0.8", "warm"),
    ("warmup_d40", "warmup_d40", "conv_warmup_d40_dt1", "warm"),
    ("warmup_t3", "warmup_t3", "conv_warmup_t3_1.0", "warm"), ("warmup_t3", "conv_warmup_t3_1.0", "conv_warmup_t3_0.85", "warm"),
    ("warmup_t3", "warmup_t3", "conv_warmup_t3_dt1", "warm"),
    ("warmup_d25", "warmup_d25", "conv_warmup_d25_1.0", "warm"), ("warmup_d25", "conv_warmup_d25_1.0", "conv_warmup_d25_0.8", "warm"),
    ("laser_d40", "laser_d40", "conv_laser_d40_1.0", "laser"), ("laser_t3", "laser_t3", "conv_laser_t3_1.0", "laser"),
    ("lasertr_d40", "lasertr_d40", "conv_lasertr_d40_1.0", "tr"), ("lasertr_t3", "lasertr_t3", "conv_lasertr_t3_1.0", "tr"),
    ("lever_d40", "lever_d40", "conv_lever_d40_0.8", "lever"), ("lever_t3", "lever_t3", "conv_lever_t3_0.8", "lever"),
    ("steady_d25", "steady_d25", "conv_steady_d25_0.8", "steady"), ("warmup_d25", "warmup_d25", "conv_warmup_d25_dt1", "warm"),
]
CONV_HEADER = ["case", "metric", "coarse_h_mm", "fine_h_mm", "coarse", "fine", "change_pct", "coarse_nodes", "fine_nodes", "note"]


def _bed(name):
    return "t3" if "t3" in name else "d25" if "d25" in name else "d40"


def conv_quantities(c, kind, variant=None):
    """{metric: value} of one case for the check."""
    if kind == "steady":
        x = c["runs"]["gason_fan"]
        return {"heater_power_total_W": x["Q_total"], "heater_power_plate_W": x["Q_plate"], "heater_power_block_W": x["Q_block"],
                "plate_tc_reading_C": x["sensors"].get("tc_plate"), "block_mean_C": x["block_mean"]}
    if kind == "warm":
        v = c["variants"].get(variant) if variant else next(iter(c["variants"].values()))
        if v is None:
            return {}
        f = lambda s: None if s is None else s / 60.0  # noqa: E731
        return {"warmup_substrate_199C_min": f(v["t_sub_199_s"]), "warmup_block_199C_min": f(v["t_block_199_s"]),
                "warmup_substrate_overshoot_K": v["sub_overshoot_K"]}
    if kind == "laser":
        ref = "blanks_mean" if c.get("bed") == "t3" else "sub_top"
        return {f"plate_rise_at_{x['P_abs_W']:g}W_K": x[ref] - SET for x in c["rows"]}
    if kind == "tr":
        o = {}
        for k, v in c["runs"].items():
            o[f"{k}_drift_end_of_build_K"] = v["rise_last_K"]
            o[f"{k}_swing_in_a_layer_K"] = v["swing_last2_K"]
        return o
    return {}


def convergence_csv(fe):
    lines = []
    for check, a, b, kind in PAIRS:
        if a not in fe or b not in fe:
            continue
        ca, cb = fe[a], fe[b]
        lever = kind == "lever"
        if lever:                                  # the cooler-block sweep: block at 180 °C, plate heater off
            ca, cb, kind = dict(ca, rows=ca["lever_rows"]), dict(cb, rows=cb["lever_rows"]), "laser"
        var = None
        if kind == "warm":
            common = [v for v in cb["variants"] if v in ca["variants"]]
            if not common:
                continue
            var = common[0]
        qa, qb = conv_quantities(ca, kind, var), conv_quantities(cb, kind, var)
        extra = ""
        if kind == "laser":                       # compare on the powers both sweeps ran, and +10 K from those powers only
            ref = "blanks_mean" if ca.get("bed") == "t3" else "sub_top"
            Pc = {x["P_abs_W"] for x in ca["rows"]} & {x["P_abs_W"] for x in cb["rows"]}
            for q, c in ((qa, ca), (qb, cb)):
                for k in [k for k in q if k.startswith("plate_rise_at_") and float(k[14:-3]) not in Pc]:
                    del q[k]
                sub = dict(c, rows=[x for x in c["rows"] if x["P_abs_W"] in Pc])
                q["laser_heat_for_plus10K_W"] = p_at_rise(sweep_curve(sub, ref))
            extra = f"; +10 K power interpolated on the shared powers {', '.join(f'{x:g}' for x in sorted(Pc))} W only"
        h = H_SUB[_bed(check)]
        note = f"{a} against {b}" + ("; block held 20 K below the plate, plate heater off" if lever else "")
        if kind == "warm":
            note += f"; {var} cartridges; time steps {ca['variants'][var]['dt_s']:g} s and {cb['variants'][var]['dt_s']:g} s"
        if kind == "tr":
            note += f"; time step {ca.get('dt_s')} s"
        note += extra + "; h is the substrate's element size"
        for k in qa:
            if k not in qb or qa[k] is None or qb[k] is None:
                continue
            ch = (qb[k] - qa[k]) / abs(qa[k]) * 100.0 if qa[k] else None
            lines.append([check, k, r(h * ca.get("mesh_scale", 1.0), 3), r(h * cb.get("mesh_scale", 1.0), 3), r(qa[k], 5), r(qb[k], 5),
                          None if ch is None else round(ch, 2), ca.get("nodes"), cb.get("nodes"), note])
    tmp = OUT / "convergence.tmp"
    with open(tmp, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(CONV_HEADER)
        w.writerows(lines)
    os.replace(tmp, OUT / "convergence.csv")
    return lines


# ------------------------------------------------------------------------------------------------
def build():
    fe = load_json(OUT / "fe_cases.json")
    win = load_json(OUT / "window_lens.json")
    R = Rec()
    machine_records(R, fe)
    laser_records(R, fe, win)
    errors = {k[:-7]: v for k, v in fe.items() if k.endswith("__error")}
    meta = dict(fe_cases=sorted(k for k in fe if not k.startswith("_") and not k.endswith("__error")), fe_errors=errors,
                fe_model=fe.get("_meta"), window_lens=bool(win),
                reference_builds=REF, absorbed_share=list(A_SET), band_K=BAND,
                note="PR266: no thermal number for PR 266's machine is in the repo; left empty.")
    OUT.mkdir(parents=True, exist_ok=True)
    checks = [dict(zip(CONV_HEADER, x)) for x in convergence_csv(fe)]
    res = dict(records=R, convergence=convergence(fe), convergence_checks=checks, meta=meta)
    tmp = OUT / "results.tmp"
    tmp.write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False))
    os.replace(tmp, OUT / "results.json")
    return res


if __name__ == "__main__":
    res = build()
    from collections import Counter
    print(len(res["records"]), "records;", dict(Counter(x["config"] for x in res["records"] if not x["config"].startswith("L"))))
    print("FE cases:", res["meta"]["fe_cases"], "errors:", list(res["meta"]["fe_errors"]))
