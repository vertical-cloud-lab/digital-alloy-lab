#!/usr/bin/env python3
"""Audit check (cold pass): what loss of flow or loss of chilling does to the laser's water, what the flow switch can
and cannot see, and circuit C's current. Written from scratch (no import from cooling/*.py).

    python cooling_thermal_circuit.py <out_dir>

Labels: [sheet] a maker's document read for this audit, [repo] a value the design files give, [est] my estimate.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

CP_W, RHO_W = 4181.0, 0.9978           # J/kg/K, kg/L at 22 C

# ---- heat into the water ------------------------------------------------------------------------------------------
P_OPT = 400.0                          # W [repo: parts.csv L1]
WPE = (0.25, 0.30, 0.35)               # wall-plug efficiency of a 2015 single-mode YLR [est; the label's 10 A at
#                                        200-240 V is a ceiling, not a typical draw]
BOOSTER_W = (100.0, 130.0)             # W of pump work ending in the water [est; repo says about 130]
HEAD_W = (10.0, 60.0)                  # W from the head's branch [est; repo uses 60-190]

# ---- the laser with its flow stopped ------------------------------------------------------------------------------
PLATE_KG = (3.0, 10.0)                 # kg of aluminum-equivalent cold plate and pump modules that share the heat [est]
C_AL = 900.0
WATER_IN_LASER_L = 0.3                 # [est]
TRIP_RISE_K = (8.0, 20.0)              # how far the plates may rise before the laser's own sensor stops it [est; the
#                                        YLR-400-SM-EOS's manual is not in the repo]

# ---- the chiller --------------------------------------------------------------------------------------------------
TANK_L = {"CW-6000": 12.0, "CW-5200": 6.0}     # [sheet: TEYU's CW-6000 page; the seller's CW-5200 manual, 1.6 US gal]
LOOP_L = 2.0                           # hoses, laser, head [est]
T_SET, T_IPG_MAX = 22.0, 25.0          # C [repo; IPG sheet 21/22/25 C read for the YLR-1000-K]
E2_ABOVE_SET_K = 10.0                  # the high-water alarm's default, parameter F4, range 1-20 [sheet: the seller's
#                                        CW-5200 manual, T-503 controller; the CW-6000's T-506 not read: check on the unit]
CAP_KW = {"CW-6000": 3.14, "CW-5200": 1.43}    # nominal [sheet: TEYU's CW-6000 page; repo for the CW-5200. The seller's
#                                        CW-5200 manual gives 1.52 kW for the 110 V 60 Hz models]

# ---- the flow switch ----------------------------------------------------------------------------------------------
SET_GPM, ACC, DIFF = 0.50, 0.20, 0.20  # Gems FS-380 168433: +-20 % set point, 20 % differential at most, calibrated
#                                        on rising flow, horizontal [sheet: Gems catalog page G-8]
Q_IPG_MIN = 3.5                        # L/min [repo]

# ---- circuit C ----------------------------------------------------------------------------------------------------
BREAKER_A = 20.0
CHILLER_A = {"CW-6000DH": 10.1, "CW-6000DI": 10.1, "CW-6000DN": 17.4, "CW-5200 110 V": 6.7}
#             [sheet: TEYU's CW-6000 table read for this audit gives DH and DI 0.4-10.1 A and DN 7.5-17.4 A; the
#              CW-5200 at the repo's 6.7 A, the seller's manual gives 4.5-6.5 A for its 110 V models]
MOTOR_FLA = 5.0                        # A [sheet: seller's nameplate table, Marathon 4725, service factor 1.0]
MOTOR_LRA = (20.0, 30.0)               # A, locked rotor, 1/4 hp split phase [est]
COMP_LRA = (40.0, 60.0)                # A, the chiller's compressor at start [est; read the nameplate]


def main(out_dir: str) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    res = {}

    heat = {f"WPE {int(w * 100)} %": round(P_OPT / w - P_OPT) for w in WPE}
    q_lo = min(heat.values()) + BOOSTER_W[0] + HEAD_W[0]
    q_hi = max(heat.values()) + BOOSTER_W[1] + HEAD_W[1]
    res["heat_W"] = dict(laser=heat, loop_low=round(q_lo), loop_high=round(q_hi))

    # 1. flow stopped at the laser, emission still on
    stop = []
    for m in PLATE_KG:
        for q in (min(heat.values()), max(heat.values())):
            c = m * C_AL + WATER_IN_LASER_L * RHO_W * CP_W
            rate = q / c
            stop.append(dict(plate_kg=m, heat_W=q, K_per_min=round(rate * 60, 1),
                             s_to_trip_low=round(TRIP_RISE_K[0] / rate), s_to_trip_high=round(TRIP_RISE_K[1] / rate)))
    res["flow_stopped"] = stop

    # 2. reduced flow that the switch still passes
    close_lo, close_hi = SET_GPM * (1 - ACC) * 3.785, SET_GPM * (1 + ACC) * 3.785
    open_lo, open_hi = close_lo * (1 - DIFF), close_hi
    res["switch_lpm"] = dict(closes_rising=[round(close_lo, 2), round(close_hi, 2)],
                             opens_falling=[round(open_lo, 2), round(open_hi, 2)],
                             opens_as_share_of_ipg_min=[round(open_lo / Q_IPG_MIN, 2), round(open_hi / Q_IPG_MIN, 2)])
    rises = []
    for q_lpm in (open_lo, open_hi, Q_IPG_MIN, 4.5):
        mdot = q_lpm * RHO_W / 60
        rises.append(dict(lpm=round(q_lpm, 2), rise_K_low=round(min(heat.values()) / (mdot * CP_W), 1),
                          rise_K_high=round(max(heat.values()) / (mdot * CP_W), 1)))
    res["outlet_rise_at_400W"] = rises

    # 3. chilling lost (compressor stopped), pumps still running
    lost = []
    for name, tank in TANK_L.items():
        c = (tank + LOOP_L) * RHO_W * CP_W
        for q in (q_lo, q_hi):
            lost.append(dict(chiller=name, heat_W=round(q), K_per_min=round(q / c * 60, 2),
                             min_to_25C=round((T_IPG_MAX - T_SET) * c / q / 60, 1),
                             min_to_default_alarm=round(E2_ABOVE_SET_K * c / q / 60, 1)))
    res["chilling_lost"] = lost
    res["capacity_margin"] = {k: dict(load_low_W=round(q_lo), load_high_W=round(q_hi), nominal_W=round(v * 1000),
                                      share_of_nominal_high=round(q_hi / (v * 1000), 2)) for k, v in CAP_KW.items()}

    # 4. circuit C
    circ = []
    for name, amps in CHILLER_A.items():
        total = amps + MOTOR_FLA
        nec = 1.25 * max(amps, MOTOR_FLA) + min(amps, MOTOR_FLA)
        circ.append(dict(chiller=name, chiller_A=amps, with_booster_A=round(total, 1),
                         share_of_breaker=round(total / BREAKER_A, 2), under_16A=bool(total <= 0.8 * BREAKER_A),
                         largest_x1_25_plus_other_A=round(nec, 1), under_20A=bool(nec <= BREAKER_A),
                         start_both_A=[round(COMP_LRA[0] + MOTOR_LRA[0]), round(COMP_LRA[1] + MOTOR_LRA[1])]))
    res["circuit_C"] = circ
    (out / "cooling_thermal_circuit.json").write_text(json.dumps(res, indent=1) + "\n")

    L = ["# Loss of flow, loss of chilling, the flow switch's band and circuit C (generated by cooling_thermal_circuit.py)",
         "", f"Laser heat at 400 W out: {heat}. Whole loop: {q_lo:.0f}-{q_hi:.0f} W.", "",
         "## 1. Flow stopped at the laser, emission still on (estimate)", "",
         "| plate and modules, kg | heat, W | rise, K/min | s to an 8 K rise | s to a 20 K rise |", "|---:|---:|---:|---:|---:|"]
    L += [f"| {r['plate_kg']} | {r['heat_W']} | {r['K_per_min']} | {r['s_to_trip_low']} | {r['s_to_trip_high']} |" for r in stop]
    s = res["switch_lpm"]
    L += ["", "## 2. What the 0.5 gpm switch proves", "",
          f"Closes on rising flow at {s['closes_rising'][0]}-{s['closes_rising'][1]} L/min; opens on falling flow at "
          f"{s['opens_falling'][0]}-{s['opens_falling'][1]} L/min, which is {int(s['opens_as_share_of_ipg_min'][0] * 100)}-"
          f"{int(s['opens_as_share_of_ipg_min'][1] * 100)} % of the 3.5 L/min minimum.", "",
          "| flow, L/min | water's rise through the laser at 400 W, K |", "|---:|---:|"]
    L += [f"| {r['lpm']} | {r['rise_K_low']}-{r['rise_K_high']} |" for r in rises]
    L += ["", "## 3. Chilling lost with the pumps still running", "",
          "| chiller | heat, W | K/min | min from 22 to 25 C | min to a set + 10 K alarm |", "|---|---:|---:|---:|---:|"]
    L += [f"| {r['chiller']} | {r['heat_W']} | {r['K_per_min']} | {r['min_to_25C']} | {r['min_to_default_alarm']} |" for r in lost]
    L += ["", "## 4. Circuit C (120 V, 20 A)", "",
          "| chiller | chiller A | with the booster's 5.0 A | share of 20 A | at or under 16 A | 1.25 x largest + other, A | both starting together, A (estimate) |",
          "|---|---:|---:|---:|---|---:|---:|"]
    L += [f"| {r['chiller']} | {r['chiller_A']} | {r['with_booster_A']} | {int(r['share_of_breaker'] * 100)} % | "
          f"{'yes' if r['under_16A'] else 'NO'} | {r['largest_x1_25_plus_other_A']} | {r['start_both_A'][0]}-{r['start_both_A'][1]} |"
          for r in circ]
    (out / "cooling_thermal_circuit.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")
