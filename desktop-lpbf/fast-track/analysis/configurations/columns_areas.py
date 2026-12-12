"""Headline columns taken from the areas' results.json (imported by columns.py; see build_table.py).

Rows are machines, made-parts variants and lasers. A machine-level result that depends on the laser (plate drift, head
load, circuits) is also read into each laser row at that laser's own power, head load or supply; the column's meaning
says which rule was used.
"""
from __future__ import annotations

import re

import columns as C

M, MP, LZ = "machine", "made parts", "laser"


def recs():
    return C._RECS or []


def pick(area, config, metric, pred=None):
    for r in recs():
        if r.get("area") == area and r.get("config") == config and r.get("metric") == metric and r.get("value") not in (None, ""):
            if pred is None or pred(r):
                return r
    return None


def got(r):
    return None if r is None else (r["value"], r.get("status", ""), r.get("source", ""))


def lo_hi(text, i):
    """'4.4-11.3' -> 4.4 (i = 0) or 11.3 (i = 1)."""
    m = re.findall(r"\d+(?:\.\d+)?", str(text).replace(",", ""))
    return float(m[i]) if len(m) > i else None


# ----------------------------------------------------------------------------------------------------------------------
# Machines: what each one is, what it costs and when it runs (machines/results.json: from fast_track.py, README, fab/, flat/)
# ----------------------------------------------------------------------------------------------------------------------
for name, metric, unit, meaning in [
    ("bed", "bed", "", "the bed and what moves it"),
    ("build_envelope", "build_envelope", "", "what one build can hold"),
    ("max_build_height_mm", "max_build_height", "mm", "tallest part the piston and bed allow"),
    ("laser_planned", "laser_planned", "", "the laser the design assumes"),
    ("o2_expected_ppm", "o2_expected", "ppm", "oxygen level expected while lasing (an estimate until FT-0's O2 log exists)"),
    ("argon_flow_L_min", "argon_flow_lasing", "L/min", "argon through the cross-flow nozzle while lasing"),
    ("argon_per_build_m3", "argon_per_build", "m3", "argon used by one build, purge included"),
    ("build_time_h", "build_time", "h", "the reference build's time with the plate's cooling dwell (Ø40: 3 x 10 mm + 2 x 5 mm cubes; T3: three 11 mm bars)"),
    ("purge_time_min", "purge_time", "min", "time to purge before lasing"),
    ("smallest_powder_load_g", "smallest_powder_load", "g", "least AlSi10Mg powder a build needs"),
]:
    C.col(name, unit, M, meaning, C.rec("machines", metric))


def cost(i):
    def g(row):
        r = pick("machines", row["config_id"], "cost_rerun_low" if i == 0 else "cost_rerun_high") or \
            pick("machines", row["config_id"], "cost_low" if i == 0 else "cost_high")
        return got(r)
    return g


C.col("cost_low_usd", "USD", M, "parts plus shop time at $65/h, low end, nearest $500. FT rows: fast_track.py run on parts.csv and the "
      "fab hours as merged on 2026-12-11 (the committed out/costs.csv of 2026-12-10 is up to $1,000 lower; see cost_dec10_*). PR266: its own cost scenarios", cost(0))
C.col("cost_high_usd", "USD", M, "as cost_low_usd, high end", cost(1))
C.col("cost_dec10_low_usd", "USD", M, "the committed out/costs.csv of 2026-12-10, low end (the README's text of 2026-12-09 is older and lower)", C.rec("machines", "cost_low"))
C.col("cost_dec10_high_usd", "USD", M, "the committed out/costs.csv of 2026-12-10, high end", C.rec("machines", "cost_high"))
C.col("cost_no_monitoring_low_usd", "USD", M, "cost without the monitoring set, low end (out/costs.csv)", C.rec("machines", "cost_no_monitoring_low"))
C.col("cost_no_monitoring_high_usd", "USD", M, "cost without the monitoring set, high end (out/costs.csv)", C.rec("machines", "cost_no_monitoring_high"))

for what, label in (("first_tracks", "first single tracks"), ("first_coupons", "first multi-layer coupons"), ("first_bars", "first tensile bars (T3 bed)")):
    for i, end in enumerate(("low", "high")):
        def g(row, what=what, i=i, end=end):
            r = pick("machines", row["config_id"], f"{what}_rerun")
            if r is not None and lo_hi(r["value"], i) is not None:
                return lo_hi(r["value"], i), r.get("status", ""), r.get("source", "")
            return got(pick("machines", row["config_id"], f"{what}_{end}"))
        C.col(f"{what}_weeks_{end}", "weeks", M, f"weeks from orders out to {label}, {end} end, at 5-8 shop hours a working day: fast_track.py "
              "on the fab hours as merged on 2026-12-11 (the committed out/schedule.csv is up to 0.4 weeks shorter). PR266: its execution plan", g)

for end in ("low", "expected", "high"):
    C.col(f"shop_hours_{end}_h", "h", f"{M}|{MP}", f"shop hours to this state, {end} (CAM, setups, cutting, deburring; fab/out/hours.json for machines, "
          "flat/out/hours_flat.json for the made-parts rows)", C.rec("machines", f"shop_hours_{end}"))

# ----------------------------------------------------------------------------------------------------------------------
# Made parts: machined against the laser-cut flat redesign (machines/results.json, from flat/ and quotes/)
# ----------------------------------------------------------------------------------------------------------------------
for name, metric, unit, meaning in [
    ("pieces", "pieces", "", "what the made-parts set consists of"),
    ("stays_machined", "stays_machined", "", "which pieces still need the mill or lathe"),
    ("first_coupons_weeks_one_person", "first_coupons_weeks_one_person", "weeks", "weeks to first coupons with one person in the shop: early / late approvals (flat/out/schedule_flat)"),
    ("first_coupons_weeks_two_people", "first_coupons_weeks_two_people", "weeks", "the same with two people"),
    ("first_coupons_date_one_person_early", "first_coupons_date_one_person_early", "date", "first coupons if orders go out Mon 2026-12-14, one person, early approvals"),
    ("first_coupons_date_two_people_early", "first_coupons_date_two_people_early", "date", "the same with two people"),
    ("ft1_pieces_done_working_day_two_people", "ft1_pieces_done_day_two_people", "working day", "working day on which FT-1's made pieces are finished, two people"),
    ("made_parts_cost_expected_usd", "made_parts_cost_expected", "USD", "stock, outside orders and shop time at $65/h for the set, expected hours, nearest $500"),
    ("flat_order_oshcut_priority_rush_usd", "flat_order_oshcut_priority_rush", "USD", "OSH Cut's quote for the flat set at Priority Rush, nearest $500 (read 2026-12-11; shipping and tax extra)"),
    ("flat_order_oshcut_priority_rush_ship_days", "flat_order_oshcut_priority_rush_ship", "business days", "business days until that order ships"),
    ("flat_order_oshcut_standard_usd", "flat_order_oshcut_standard", "USD", "OSH Cut's quote at Standard, nearest $500"),
    ("shop_hours_saved_h", "shop_hours_saved", "h", "shop hours the flat redesign saves: low / expected / high"),
]:
    C.col(name, unit, MP, meaning, C.rec("machines", metric))

# ----------------------------------------------------------------------------------------------------------------------
# Gas flow over the bed (gas/results.json: OpenFOAM v2406, simpleFoam, k-omega SST)
# ----------------------------------------------------------------------------------------------------------------------
def gas(metric, status=None):
    def g(row):
        cfg = row["config_id"]
        best = None
        for r in recs():
            if r.get("area") != "gas" or r.get("config") != cfg or r.get("metric") != metric or r.get("value") in (None, ""):
                continue
            if status and r.get("status") != status:
                continue
            if cfg == "FT-1T3" and not str(r.get("variant", "")).startswith("fix"):
                continue                      # T3's headline is the nozzle with the three screens and the pin, as now drawn
            score = (1 if r.get("headline") else 0, 1 if r.get("status") == "simulated" else 0, r.get("cells") or 0)
            if best is None or score > best[0]:
                best = (score, r)
        return got(best[1]) if best else None
    return g


def gas_field(field):
    def g(row):
        x = gas("sheet_speed_3mm_mean")(row)
        if x is None:
            return None
        for r in recs():
            if r.get("area") == "gas" and r.get("config") == row["config_id"] and r.get("metric") == "sheet_speed_3mm_mean" and r.get("value") == x[0]:
                return (r.get(field), r.get("status", ""), r.get("source", "")) if r.get(field) not in (None, "") else None
        return None
    return g


C.col("gas_case", "", M, "which CFD case the gas columns are from (T3: the nozzle with three 100 mesh screens and a deflector pin, as now drawn)", gas_field("variant"))
C.col("gas_mesh_cells", "cells", M, "cell count of the mesh the gas columns quote (the fine level; the Ø40 cases also ran one level finer as a check)", gas_field("cells"))
C.col("gas_sheet_speed_mean_m_s", "m/s", M, "mean horizontal argon speed 3 mm above the bed over the build area (Ø30 for the Ø40 bed; the three blanks for T3). Target 2.5 m/s", gas("sheet_speed_3mm_mean"))
C.col("gas_sheet_speed_min_m_s", "m/s", M, "lowest speed in the same area", gas("sheet_speed_3mm_min"))
C.col("gas_share_at_2p5_m_s_pct", "%", M, "share of the same area at 2.5 m/s or more, 3 mm up", gas("sheet_speed_3mm_share_ge_2p5"))
C.col("gas_bed_shear_max_Pa", "Pa", M, "peak wall shear on the build area. 63 um powder starts to lift between 0.053 and 0.118 Pa", gas("bed_shear_max"))
C.col("gas_shear_over_pickup_pct", "%", M, "share of the build area above 0.118 Pa (powder there would lift)", gas("bed_shear_share_above_pickup_high"))
C.col("gas_fume_caught_pct", "%", M, "massless tracers released 0.5-3 mm over the build area that enter the collector on the first pass", gas("fume_caught"))
C.col("gas_fume_escaped_pct", "%", M, "tracers that leave the sheet into the enclosure (the rest stall on a wall or recirculate)", gas("fume_escaped"))
C.col("gas_box_pressure_Pa", "Pa", M, "enclosure pressure over the collector's port in the CFD (hose, tee and filter losses not included)", gas("box_pressure"))

# ----------------------------------------------------------------------------------------------------------------------
# Powder: hopper and recoat (powder/results.json: PR 355's DEM, the doser line, hand scaling for 316L)
# ----------------------------------------------------------------------------------------------------------------------
for name, metric, unit, meaning in [
    ("recoater", "recoater_type", "", "how a layer is laid"),
    ("hopper_volume_cm3", "hopper_volume", "cm3", "hopper volume"),
    ("dose_per_stroke_as_drawn_g", "dose_per_stroke_as_drawn", "g", "powder released in one stroke with the hopper vibrating the whole way (PR 355's hopper DEM, scaled by slit length)"),
    ("dose_factor_as_drawn", "dose_factor_as_drawn", "x layer", "that dose over the mass of one 40 um layer: far above 1 means most of it goes to the overflow"),
    ("dose_factor_pulsed", "dose_factor_pulsed", "x layer", "the dose factor if the vibration is pulsed as PR 355 proposes"),
    ("deposit_even_line", "deposit_even_line", "", "does the hopper lay an even line (PR 355's DEM)"),
    ("layer_packing_fraction", "layer_packing_still_cord", "fraction", "packing of the spread layer in the spread DEM (blade with a still cord)"),
    ("layer_coverage_pct", "layer_coverage_still_cord", "%", "share of the plate covered after one spread in the DEM"),
    ("strokes_per_full_hopper_pulsed", "strokes_per_full_hopper_pulsed", "strokes", "strokes one full hopper lasts with the pulsed dose"),
    ("dose_per_stroke_parked_g", "dose_per_stroke_parked", "g", "powder out of the Ø40 hopper's re-cut 1.5 mm slit a stroke, dosed parked (issue 413's DEM, base AlSi10Mg lot): the pulse, the brake and the choke, then the stroke and return with the vibrator off"),
    ("dose_factor_parked", "dose_factor_parked", "x layer", "that dose over the mass of one 40 um layer"),
    ("strokes_per_full_hopper_parked", "strokes_per_full_hopper_parked", "strokes", "strokes one full hopper (or the Ø25's 15 g load) lasts, dosed parked"),
    ("layers_to_fill_overflow_parked", "layers_to_fill_overflow_parked", "layers", "30 um layers until the overflow slot (12.3 cm3) is full, dosed parked (base AlSi10Mg lot)"),
    ("dose_per_stroke_316L_parked_g", "dose_per_stroke_316l_parked", "g", "the same for 316L at the AlSi10Mg lot's pulse (issue 413's DEM; the bench calibration sets 316L's own pulse)"),
    ("layers_needed_30um", "layers_needed_30um", "layers", "layers the tallest build needs at 30 um"),
    ("recoat_time_per_layer_s", "recoat_time_per_layer", "s", "time to lay one layer"),
    ("dose_per_stroke_316L_scaled_g", "dose_per_stroke_as_drawn_316l_scaled", "g", "the as-drawn dose scaled to 316L by density (hand calculation, not a DEM run)"),
    ("powder_what_changes", "what_changes_for_powder", "", "what this configuration changes for the powder"),
    ("powder_dem_covers_it", "existing_dem_covers_it", "", "whether the DEM in hand covers this configuration"),
]:
    C.col(name, unit, M, meaning, C.rec("powder", metric))

# ----------------------------------------------------------------------------------------------------------------------
# Process window per laser (process/results.json: Eagar-Tsai, process/meltpool.py, 30 um layers, plate at 200 C)
# ----------------------------------------------------------------------------------------------------------------------
for alloy, pre in (("AlSi10Mg", "alsi10mg"), ("316L", "ss316l")):
    for name, metric, unit, meaning in [
        ("keyhole_bound_W", "keyhole_bound_power_at_1.25_m_s", "W", "power at which the pool turns to keyhole mode at the scan head's 1.25 m/s (King's normalized enthalpy = 30) for this laser's spot"),
        ("lack_of_fusion_bound_W", "lack_of_fusion_bound_power_at_1.25_m_s", "W", "power below which tracks no longer overlap fully at 1.25 m/s (Tang's rule)"),
        ("window_power_min_W", "window_power_min_at_1.25_m_s", "W", "lowest power inside the usable window at 1.25 m/s, with the margins"),
        ("window_power_max_W", "window_power_max_at_1.25_m_s", "W", "highest usable power at 1.25 m/s: the keyhole margin or the laser's rating, whichever is lower"),
        ("best_power_W", "power_best", "W", "power at the best point (highest build rate inside the window)"),
        ("best_speed_m_s", "speed_best", "m/s", "scan speed at the best point (the scan head's limit is 1.25 m/s)"),
        ("best_hatch_um", "hatch_best", "um", "hatch at the best point, from Tang's rule with the margin"),
        ("pool_width_um", "pool_width", "um", "melt-pool width at the best point"),
        ("pool_depth_um", "pool_depth", "um", "melt-pool depth at the best point (conduction mode)"),
        ("build_rate_cm3_h", "build_rate_best", "cm3/h", "hatch x layer x speed at the best point, while the beam is on"),
        ("laser_load_fraction", "laser_load", "fraction", "best power over the laser's rating: under 1 means the laser has power it can't use at this spot and speed"),
        ("limited_by", "limited_by", "", "what stops a higher build rate"),
        ("d40_first_build_no_dwell_h", "build_time_ft1_first_build_no_dwell", "h", "time for the Ø40's first build (3 x 10 mm + 2 x 5 mm cubes), scanning and recoating, no cooling dwell"),
        ("t3_bars_no_dwell_h", "build_time_t3_three_bars_no_dwell", "h", "time for T3's three 11 mm bars, scanning and recoating, no cooling dwell"),
    ]:
        C.col(f"{pre}_{name}", unit, LZ, f"{alloy}: {meaning}", C.rec("process", metric, alloy=alloy))


# ----------------------------------------------------------------------------------------------------------------------
# Areas finished by the resumed run (2026-12-11): each keeps its headline columns in its own file, so they can be
# written side by side. A missing file leaves its columns out.
# ----------------------------------------------------------------------------------------------------------------------
for _m in ("columns_power", "columns_thermal", "columns_struct", "columns_gas"):
    try:
        __import__(_m)
    except ImportError:
        pass
