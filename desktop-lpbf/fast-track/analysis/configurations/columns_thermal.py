"""Headline thermal columns (thermal/results.json, from thermal_table.py; imported by columns_areas.py).

Machine rows: the heater power at 200 °C, the supply, warm-up, the recoater stage, and the plate's drift and the build
time that holds +10 K over the reference build (Ø40: 746 J a layer, 6.46 s layers, 333 layers; T3: 8,321 J, 39.9 s,
366 layers) at absorbed shares 0.3 and 0.6. Laser rows: AlSi10Mg at the laser's best power (process/results.json), the
same two builds at that power's energy a layer, and the window and cover slide.
"""
from __future__ import annotations

import columns as C

M, LZ = "machine", "laser"
AL = "AlSi10Mg"

for name, unit, meaning, metric, flt in [
    ("thermal_heater_held_200C_W", "W", "heater power that holds the substrate top and the block at 200 °C, argon on, box fan on (FE)",
     "heater_power_held_200C", {}),
    ("thermal_heater_supply_W", "W", "full power of all the bed's heater cartridges (24 V)", "heater_supply_full_power", {}),
    ("thermal_warmup_min", "min", "warm-up from 20 °C until the substrate and the block thermocouple are both at 199 °C, all cartridges, PI loops (FE)",
     "warmup_both_199C", {}),
    ("thermal_block_spread_K", "K", "hottest minus coolest point of the well block at the set point, argon on (FE)", "block_spread", {}),
    ("thermal_recoater_stage_max_C", "C", "hottest point of the recoater stage (rated 50 °C) at the set point with the box fan on (FE)",
     "recoater_stage_max", {}),
    ("thermal_plate_drift_no_dwell_A0.3_K", "K", "steady rise of the plate's cycle mean over 200 °C during the reference build with no dwell, "
     "30 % of the laser energy absorbed (FE steady sweep at the build's mean absorbed heat)", "plate_drift_no_dwell", dict(A=0.3)),
    ("thermal_plate_drift_no_dwell_A0.6_K", "K", "the same, 60 % absorbed", "plate_drift_no_dwell", dict(A=0.6)),
    ("thermal_build_time_plus10K_A0.3_h", "h", "reference build's time with the dwell that holds the plate within +10 K, 30 % absorbed",
     "build_time_plus10K", dict(A=0.3)),
    ("thermal_build_time_plus10K_A0.6_h", "h", "the same, 60 % absorbed", "build_time_plus10K", dict(A=0.6)),
]:
    C.col(name, unit, M, meaning, C.rec("thermal", metric, **flt))

for name, unit, meaning, metric, flt in [
    ("thermal_d40_plate_rise_no_dwell_K", "K", "Ø40 bed, AlSi10Mg at this laser's best power, the first coupons with no dwell, 30 % absorbed: "
     "steady rise of the substrate top over 200 °C (FE sweep, interpolated)", "plate_rise_no_dwell", dict(alloy=AL, bed="d40", A=0.3)),
    ("thermal_d40_build_time_plus10K_h", "h", "Ø40 bed, the same build with the dwell that holds +10 K", "build_time_plus10K",
     dict(alloy=AL, bed="d40", A=0.3)),
    ("thermal_t3_build_time_plus10K_h", "h", "T3 bed, AlSi10Mg at this laser's best power, the three 11 mm bars with the dwell that holds "
     "the blanks within +10 K, 30 % absorbed", "build_time_plus10K", dict(alloy=AL, bed="t3", A=0.3)),
    ("thermal_box_heat_d40_W", "W", "laser power reflected and scattered off the Ø40 bed into the box, mean over a no-dwell layer, "
     "70 % not absorbed (AlSi10Mg, best power)", "box_heat_mean_no_dwell", dict(alloy=AL, bed="d40", A=0.3)),
    ("thermal_optics_heat_W", "W", "heat absorbed in the window and cover slide while lasing (clean, 200 ppm a face + bulk; AlSi10Mg best power)",
     "optics_heat_absorbed", dict(alloy=AL, stack="d50.8-box", case="clean")),
    ("thermal_focus_shift_d40_mm", "mm", "largest focus shift from window + cover slide heating while a layer scans, Ø50.8 stack in the box, clean "
     "(the spot's Rayleigh length is 3.9 mm)", "focus_shift_scanning", dict(alloy=AL, stack="d50.8-box", case="clean")),
    ("thermal_focus_shift_t3_mm", "mm", "the same for T3's Ø100 window and slide", "focus_shift_scanning", dict(alloy=AL, stack="d100-t3", case="clean")),
    ("thermal_spot_growth_cube_worst_pct", "%", "FT-1V: how much wider the spot gets from the focus shift of the cube's higher window at the 0.1 % a face "
     "bound, sqrt(1 + (shift / Rayleigh range)^2) - 1 with this laser's Rayleigh range", "spot_growth_scanning",
     dict(alloy=AL, stack="d50.8-cube", case="bound")),
]:
    C.col(name, unit, LZ, meaning, C.rec("thermal", metric, **flt))
