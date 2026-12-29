#!/usr/bin/env python3
"""Every "calculated" number in REPORT.md, from the data sheet limits typed in below (each with its source in the
report) and the BSS138P limit curves in bss138p_curves.json.

    python3 -I calc.py <bss138p_curves.json> <out.json>
"""
import json
import math
import sys

curves = json.load(open(sys.argv[1]))
out = {}

# ---- U20/U21: the LED side. I_F = (V_CC - V_F) / (R12 + R_out of the 74LVC1G gate)
R_OUT_MAX = (3.0 - 2.4) / 16e-3            # TI SN74LVC1G08/1G11: V_OH 2.4 V min at -16 mA, V_CC 3 V
VF_COLD = 1.70 + 1.5e-3 * 25               # Lite-On: 1.70 V max at 10 mA, -1.5 mV/C, taken as a 25 C limit moved to 0 C
led = {
    "R_out_of_the_gate_max_ohm": round(R_OUT_MAX, 1),
    "nominal_mA (3.3 V, V_F 1.38 V, 150 ohm, gate 20 ohm assumed)": round((3.3 - 1.38) / (150 + 20) * 1e3, 2),
    "low_corner_mA (3.135 V, V_F 1.74 V at 0 C, 151.5 ohm, gate 37.5 ohm)": round((3.135 - VF_COLD) / (151.5 + R_OUT_MAX) * 1e3, 2),
    "low_corner_3.0V_mA (the same with the rail at 3.0 V)": round((3.0 - VF_COLD) / (151.5 + R_OUT_MAX) * 1e3, 2),
    "high_corner_mA (3.465 V, V_F 1.20 V assumed hot, 148.5 ohm, gate 10 ohm)": round((3.465 - 1.20) / (148.5 + 10) * 1e3, 2),
    "high_corner_ideal_gate_mA (the same with a 0 ohm gate)": round((3.465 - 1.20) / 148.5 * 1e3, 2),
}
for k in list(led):
    if k.endswith(")") and "corner" in k or k.startswith("nominal"):
        led["over_the_5_mA_threshold_limit: " + k.split(" ")[0]] = round(led[k] / 5.0, 2)
out["u20_u21_led"] = led

# ---- U20/U21: the output side, R31/R32 = 1 kohm to +5V_L (4.75 to 5.25 V)
o = {
    "I_OL_max_mA (5.25 V, 990 ohm, V_OL 0)": round(5.25 / 990 * 1e3, 2),
    "I_OL_U20_with_the_driver_pull_up_mA (plus 12.6 V / 200 kohm)": round((5.25 / 990 + 12.6 / 200e3) * 1e3, 2),
    "I_OL_nominal_mA (5.0 V, 1 kohm, V_OL 0.3 V)": round((5.0 - 0.3) / 1000 * 1e3, 2),
    "share_of_the_13_mA_test_current": round(5.25 / 990 / 13e-3, 2),
    "V_high_min_V (4.75 V - 100 uA x 1010 ohm)": round(4.75 - 100e-6 * 1010, 2),
    "pull_up_current_at_V_O_2V_in_the_CMR_test_mA ((5 - 2) / 350)": round(3 / 350 * 1e3, 2),
    "pull_up_current_at_V_O_2V_on_the_board_mA ((4.75..5.25 - 2) / 1 kohm)": [round((4.75 - 2) / 1010 * 1e3, 2), round((5.25 - 2) / 990 * 1e3, 2)],
    "board_over_test": [round((4.75 - 2) / 1010 / (3 / 350), 2), round((5.25 - 2) / 990 / (3 / 350), 2)],
    "I_OL_with_R31_390_ohm_mA (5.25 V, 386 ohm)": round(5.25 / 386 * 1e3, 1),
    "I_OL_with_R31_360_ohm_mA (5.25 V, 356 ohm)": round(5.25 / 356 * 1e3, 1),
}
out["u20_u21_output"] = o

# ---- Q2: off with V_GS = the optocoupler's V_OL, ARM_L must stay above the UCC27517's IN+ high threshold
V5, R33, RPD, VIH, VOL = 4.75, 10.1e3, 230e3, 2.4, 0.60
rpar = R33 * RPD / (R33 + RPD)
i_limit = V5 / R33 - VIH / rpar
fig7, fig12 = curves["fig7_subthreshold_25C_VDS5V"]["minimum"], curves["fig12_threshold_at_250uA_vs_temperature"]["minimum"]
S25 = fig7["slope_mV_per_decade_10uA_to_100uA"] / 1000.0
q = {"I_D_limit_uA (+5V_L 4.75 V, R33 10.1 kohm, 230 kohm in U27, ARM_L 2.4 V)": round(i_limit * 1e6, 1),
     "I_D_limit_nominal_uA (5.0 V, 10 kohm)": round((5.0 / 10e3 - VIH * (1 / 10e3 + 1 / RPD)) * 1e6, 1),
     "method": "Fig. 7 minimum curve at 25 C (250 uA at %.3f V, %.0f mV/decade); hot: the curve moved by Fig. 12's "
               "minimum-threshold drift and its slope scaled with absolute temperature" % (fig7["V_GS_at_250uA"], S25 * 1e3),
     "by_temperature": {}}
for T in (25, 50, 70, 85):
    dv = fig12["V_at_%dC" % T] - fig12["V_at_25C"]
    v250 = fig7["V_GS_at_250uA"] + dv
    s = S25 * (T + 273.15) / 298.15
    i_d = fig7["I_D_at_0.60V_uA"] * 1e-6 if T == 25 else 250e-6 * 10 ** ((VOL - v250) / s)
    arm = (V5 / R33 - i_d) * rpar
    v_at_limit = v250 + s * math.log10(i_limit / 250e-6)
    q["by_temperature"]["%d C" % T] = {
        "V_GS_for_250uA_min_part_V": round(v250, 3), "slope_mV_per_decade": round(s * 1e3, 1),
        "I_D_at_V_GS_0.60V_uA": round(i_d * 1e6, 1), "ARM_L_V": round(arm, 2), "ARM_L_over_2.4V_V": round(arm - VIH, 2),
        "limit_over_I_D": round(i_limit / i_d, 1), "V_GS_that_reaches_the_limit_V": round(v_at_limit, 3),
        "room_above_V_OL_0.60V_V": round(v_at_limit - VOL, 3)}
# the other candidates on the same footing (their sheets give one limit point each; slope and drift are the BSS138P's)
others = {"onsemi BSS138 (0.8 V min at 1 mA)": (0.8, 1e-3), "onsemi BSS138L rev 15 (0.85 V min at 1 mA)": (0.85, 1e-3),
          "onsemi BSS138L rev 8, 2013 (0.5 V min at 1 mA)": (0.5, 1e-3), "Diodes BSS138 (0.5 V min at 250 uA)": (0.5, 250e-6),
          "Infineon BSS138N (0.6 V min at 26 uA)": (0.6, 26e-6), "onsemi BSS138K (0.6 V min at 250 uA)": (0.6, 250e-6),
          "Nexperia BSS138P from its one table point (0.9 V min at 250 uA)": (0.9, 250e-6)}
q["other_candidates_I_D_at_0.60V_uA (assumed slope and drift)"] = {}
for name, (vth, ith) in others.items():
    row = {}
    for T in (25, 70):
        dv = fig12["V_at_%dC" % T] - fig12["V_at_25C"]
        s = S25 * (T + 273.15) / 298.15
        i_d = ith * 10 ** ((VOL - (vth + dv)) / s)
        row["%d C" % T] = round(i_d * 1e6, 1) if i_d < 2e-3 else "over 2000 (on)"
    q["other_candidates_I_D_at_0.60V_uA (assumed slope and drift)"][name] = row
# what R33 would buy
q["R33_lever"] = {}
for r in (10e3, 4.7e3, 2.2e3):
    rp = r * 1.01 * RPD / (r * 1.01 + RPD)
    lim = V5 / (r * 1.01) - VIH / rp
    s70 = S25 * 343.15 / 298.15
    v250_70 = fig7["V_GS_at_250uA"] + fig12["V_at_70C"] - fig12["V_at_25C"]
    q["R33_lever"]["%g kohm" % (r / 1e3)] = {"I_D_limit_uA": round(lim * 1e6, 0),
                                             "room_above_V_OL_at_70C_V": round(v250_70 + s70 * math.log10(lim / 250e-6) - VOL, 3)}
out["q2_off_state"] = q

# ---- R8/R9 = 4.7 kohm
r = {
    "I_at_3.3V_mA": round(3.3 / 4700 * 1e3, 3), "I_max_mA (3.465 V, 4.653 kohm)": round(3.465 / 4653 * 1e3, 3),
    "source_resistance_bound_ohm (0.68 V at the rated current)": {"2 mA": 340, "4 mA": 170, "8 mA": 85, "12 mA": round(0.68 / 12e-3, 1)},
    "V_OH_floor_at_0.70mA_V (IOVDD 3.3 V, linear bound)": {k: round(3.3 - 3.3 / (4700 + v) * v, 3) for k, v in
                                                          {"2 mA": 340, "4 mA": 170, "8 mA": 85, "12 mA": 56.7}.items()},
    "E9_typical_120uA_x_4.7kohm_V": round(120e-6 * 4700, 3), "E9_typical_120uA_x_8.2kohm_V": round(120e-6 * 8200, 3),
    "gate_input_leakage_5uA_x_4.7kohm_mV": round(5e-6 * 4700 * 1e3, 1),
    "pull_down_with_the_pad_kohm (4.7 kohm with 36 to 113 kohm)": [round(4.7 * 36 / (4.7 + 36), 2), round(4.7 * 113 / (4.7 + 113), 2)],
    "generator_50ohm_3.3V_open_circuit_gives_V": [round(3.3 * 4160 / 4210, 3), round(3.3 * 4510 / 4560, 3)],
    "generator_current_mA": round(3.3 / 4210 * 1e3, 2),
    "supply_mA": {"each_pin_high": round(3.3 / 4700 * 1e3, 2), "WD_HB_average_at_50_percent": round(3.3 / 4700 * 1e3 / 2, 2),
                  "both_worst_case_average (gate high all the time)": round(3.3 / 4700 * 1e3 * 1.5, 2), "today_with_100k_each_high": 0.033},
    "power_per_resistor_mW": round(3.3 ** 2 / 4700 * 1e3, 2),
}
out["r8_r9"] = r

# ---- do the makers' leads sit on the board's pads? (distances from the part's center line, mm)
def lead_fit(span, span_tol, foot, foot_tol, lead_w_max, pad_center, pad_len, pad_w, maker_land=None):
    inner, outer = pad_center - pad_len / 2, pad_center + pad_len / 2
    tip = (span - span_tol) / 2, span / 2, (span + span_tol) / 2
    heel_nom = span / 2 - foot
    heel_min = (span - span_tol) / 2 - (foot + foot_tol)       # shortest span with the longest foot
    heel_max = (span + span_tol) / 2 - (foot - foot_tol)
    d = {"board_pad_from_to_mm": [round(inner, 3), round(outer, 3)], "board_pad_width_mm": pad_w,
         "lead_tip_min_nom_max_mm": [round(v, 3) for v in tip],
         "toe_room_min_nom_mm (pad outer edge - tip)": [round(outer - tip[2], 3), round(outer - tip[1], 3)],
         "heel_min_nom_max_mm": [round(heel_min, 3), round(heel_nom, 3), round(heel_max, 3)],
         "heel_room_min_nom_mm (heel - pad inner edge; negative = off the pad)": [round(heel_min - inner, 3), round(heel_nom - inner, 3)],
         "share_of_the_longest_foot_on_the_pad_at_the_shortest_span": round(min(1.0, (tip[0] - max(inner, heel_min)) / (foot + foot_tol)), 3),
         "side_room_at_the_widest_lead_mm": round((pad_w - lead_w_max) / 2, 3)}
    if maker_land:
        d["maker_land_from_to_mm"] = [round(maker_land[0], 3), round(maker_land[1], 3)]
        d["maker_land_width_mm"] = maker_land[2]
        d["board_pad_covers_the_maker_land"] = inner <= maker_land[0] and outer >= maker_land[1] and pad_w >= maker_land[2]
    return d


out["lead_fit"] = {
    # Lite-On 6N137S-L drawing (p. 2/19): span 10.16 +/- 0.3, foot 1.0 +/- 0.25, lead 1.2 +/- 0.1; land (p. 18/19): 1.3 long x 1.5, rows 9.0 apart
    "U20_U21 Lite-On 6N137S-L on Package_DIP:SMDIP-8_W9.53mm (pads 2.00 x 1.78 at 4.765)":
        lead_fit(10.16, 0.3, 1.0, 0.25, 1.3, 4.765, 2.0, 1.78, maker_land=(4.5 - 0.65, 4.5 + 0.65, 1.5)),
    # Nexperia SOT23 outline (BSS138P Fig. 18, p. 11): H_E 2.1 to 2.5, L_p 0.15 to 0.45, b_p 0.38 to 0.48; reflow land (Fig. 19, p. 12): 0.7 long x 0.6, rows 2.0 apart
    "Q2 Nexperia BSS138P (SOT23) on Package_TO_SOT_SMD:SOT-23 (pads 1.475 x 0.60 at 0.9375)":
        lead_fit(2.3, 0.2, 0.30, 0.15, 0.48, 0.9375, 1.475, 0.6, maker_land=(1.0 - 0.35, 1.0 + 0.35, 0.6)),
}

json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps(out, indent=1))
