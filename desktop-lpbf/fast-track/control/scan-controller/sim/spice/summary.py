"""Collect the headline numbers of the six simulations into out/summary.json (issue 551).

Reads out/{rs422,analog,gate,permit,input24,isosupply}.json, so run it after the drivers (run_all.py does). Every
entry has a value (or a min/max), a unit and a label saying where the number comes from.
"""
from __future__ import annotations

import json

import common as C


def load(name):
    return json.loads((C.OUT / f"{name}.json").read_text())


def q(value, unit, label, **kw):
    d = dict(value=value, unit=unit, label=label)
    d.update(kw)
    return d


def rng(lo, hi, unit, label, **kw):
    d = dict(min=lo, max=hi, unit=unit, label=label)
    d.update(kw)
    return d


def main():
    rs, an, ga, pm, i24, iso = (load(n) for n in ("rs422", "analog", "gate", "permit", "input24", "isosupply"))
    out = dict(label="headline numbers of the scan controller's ngspice simulations (issue 551); see README.md for "
                     "the setups and the models", date="2026-12-17")

    # 1. RS-422 to the head
    w = rs["cases"]["rs422_5m_worst"]
    b = rs["budget"]
    out["rs422"] = dict(
        eye_height_5m_worst=q(w["eye_height_V"], "V", "simulated (5 m, 100 ohm cable, weakest driver, 120 ohm "
                              "termination)", threshold="receiver +/-0.2 V",
                              margin_x=round(w["min_level_V"] / 0.2, 1)),
        eye_width_5m_worst=q(round(w["setup_ns"] + w["hold_ns"], 1), "ns", "simulated; time every trace stays beyond "
                             "+/-0.2 V, of a 500 ns bit", unit_interval_ns=500),
        setup_hold_margin_after_skew_5m_worst=q(b["setup_margin_5m_worst_after_skew_ns"], "ns",
                                                "simulated eye minus the worst-case skew budget (data-sheet maxima "
                                                "and estimates)", skew_budget_ns=b["skew_worst_case_ns"]),
        setup_hold_margin_after_skew_5m_typ=q(b["setup_margin_5m_typ_after_skew_ns"], "ns",
                                              "simulated eye minus the typical skew budget (estimate)"),
        clock_pp_at_head_5m_worst=q(w["vdiff_clock_pp"], "V", "simulated"),
    )

    # 2. 0-10 V laser power output
    r = an["results"]
    steps = r["steps_design_1k"]["steps"]
    big = [s for s in steps if "1 %" not in s["step"]]
    noise = r["noise_design_1k"]
    out["analog_output"] = dict(
        settle_to_1LSB_worst_step=q(max(s["settle_1LSB_us"] for s in big), "us", "simulated (full-scale and "
                                    "10-100 % steps into 10 kohm and 2 nF; R26 (spec R10) 1 k with C43 1 nF, as on the board)",
                                    lsb_mV=an["lsb_at_output_mV"]),
        settle_to_0p1pct_FS_worst_step=q(max(s["settle_0p1pct_FS_us"] for s in big), "us", "simulated"),
        slew_max=q(max(s["max_slew_V_per_us"] for s in big), "V/us", "simulated; set by the DAC8551's 1.8 V/us "
                   "(data sheet) and the 1 us R26/C43 input filter, times the gain of 4; the OPA197 slews 20 V/us"),
        amp_stage_peaking_2nF=q(r["ac_design_1k_2nF"]["amp_stage_peaking_dB"], "dB", "simulated (small signal, "
                                "OPA197 open-loop output impedance 375 ohm from the data sheet) with 2 nF of cable",
                                f_3dB_kHz=r["ac_design_1k_2nF"]["amp_stage_f_3dB_kHz"]),
        overshoot=q(max(s["overshoot_mV"] for s in big), "mV", "simulated"),
        full_scale_output=q(steps[0]["final_V"], "V", "simulated; 0.30 % under 10 V: the gain of 4.01 (30.1 k / 10.0 k) is "
                            "0.25 % high, and R29 (spec R11, 49.9 ohm), outside the feedback loop, loses 0.55 % "
                            "into the laser's ~10 kohm input (estimate) and R30's 100 k"),
        noise_10Hz_100kHz=q(noise["total_uVrms"], "uVrms", "estimate (data-sheet noise densities through the "
                            "simulated transfer function), full-scale code", lsb_rms=noise["total_LSB_rms"]),
        power_up_max=q(max(r["power_up_unarmed_design_1k"]["aout_max_mV"], r["power_up_armed_design_1k"]["aout_max_mV"]),
                       "mV", "simulated; 12 V_L ramping, DAC at its power-on zero"),
        power_loss_max=q(r["power_down_armed_design_1k"]["aout_max_V"], "V", "simulated; 12 V_L collapsing while "
                         "armed at full scale: the output only falls (never above the commanded level)",
                         monotonic_fall=r["power_down_armed_design_1k"]["aout_monotonic_fall"]),
        mcu_reset_clamped_level_worst=q(r["armdrop_design_1k_worst_hot"]["held_level_mV"], "mV",
                                        "simulated; ARM drops with the DAC still at full scale (the DAC keeps its "
                                        "code through an MCU reset); 2N7002 at its 7.5 ohm maximum x 1.4 hot "
                                        "(estimate); R26 (spec R10) = 1 k as on the board",
                                        with_R26_10k_C43_100pF_mV=r["armdrop_alt_10k_worst_hot"]["held_level_mV"]),
        mcu_reset_below_1V_after_last_sync=q(round(ga["results"]["gate_sync_stop_low_long"]
                                                   ["syncok_low_after_last_sync_edge_us"]
                                                   + r["armdrop_design_1k_worst_hot"]["below_1V_after_arm_drop_us"],
                                                   1), "us",
                                             "simulated: the frame watchdog's slowest corner plus the clamp pulling "
                                             "10 V below 1 V; it settles at the clamped level within about 5 us"),
    )

    # 3. watchdogs
    res = ga["results"]
    fr = [v["gate_below_1V_after_last_sync_edge_us"] for k, v in res.items() if k.startswith("gate_sync_stop_")]
    hb = [v["gate_below_1V_after_last_heartbeat_edge_ms"] for k, v in res.items() if k.startswith("gate_hb_stop_")]
    mc = res["monte_carlo"]
    out["watchdogs"] = dict(
        frame_lost_stream_to_gate_low=rng(min(fr), max(fr), "us", "simulated at the K, R, C and delay corners; "
                                          "from the last SYNC edge to GATE_OUT below 1 V",
                                          monte_carlo_max=mc["frame_gate_low_after_last_sync_edge_us"]["max"],
                                          frame_period_us=10, false_trip_margin_x=mc["frame_false_trip_margin_x"]),
        firmware_hang_to_gate_low=rng(min(hb), max(hb), "ms", "simulated at the corners; from the last heartbeat "
                                      "edge, frames still running", monte_carlo=mc["heartbeat_tw_ms"],
                                      heartbeat_period_ms=2, false_trip_margin_x=mc["heartbeat_false_trip_margin_x"]),
        gate_edge_delay_slowest=q(res["gate_edges_long"]["off_delay_ns"], "ns", "simulated, slowest parts; "
                                  "GATE_REQ to GATE_OUT at 6 V", on_delay_ns=res["gate_edges_long"]["on_delay_ns"]),
        gate_high_level_at_laser=q(res["gate_edges_long"]["gate_high_at_laser_V"], "V", "simulated, 12 V supply, "
                                   "6.8 mA laser input (estimate)"),
    )

    # 4. gate permit
    s = pm["summary"]
    pr = pm["results"]
    out["gate_permit"] = dict(
        p1_o2_or_valve_drop_to_gate_low=rng(s["p1_field_drop_to_gate_low_us"]["min"],
                                            s["p1_field_drop_to_gate_low_us"]["max"], "us",
                                            "simulated; the EL357N's turn-off (estimate, 40-200 us) dominates",
                                            logic_and_driver_ns_max=s["p1_input_to_gate_low_ns"]["max"]),
        p2_heartbeat_stop_to_gate_low=rng(s["p2_heartbeat_stop_to_gate_low_ms"]["min"],
                                          s["p2_heartbeat_stop_to_gate_low_ms"]["max"], "ms",
                                          "simulated over the tw corners (estimates), from the host's last edge; "
                                          "20 Hz heartbeat (spec.md's minimum); U51 as rewired (A = IN4, B = +3V3)",
                                          window_ms=[s["p2_tw_ms"]["min"], s["p2_tw_ms"]["max"]],
                                          heartbeat_period_ms=50,
                                          shortest_window_over_period_x=round(s["p2_tw_ms"]["min"] / 50.0, 2)),
        p3_dwell_T_max=rng(s["p3_T_max_ms"]["min"], s["p3_T_max_ms"]["max"], "ms", "simulated over the K, R, C "
                           "corners (estimates); JP2 open", longest_good_gate_ms=50.2),
        p3_dwell_T_max_jp2=rng(s["p3_T_max_jp2_ms"]["min"], s["p3_T_max_jp2_ms"]["max"], "ms", "simulated; JP2 "
                               "fitted", t3_contour_ms=293),
        p3_gate_low_after_window=q(s["p3_gate_low_after_window_ns"]["max"], "ns", "simulated, slowest parts"),
        p3_latch_clears_after_window=q(s["p3_latch_clear_after_window_us"]["max"], "us", "simulated; through the "
                                       "1 us filter at U53's VT+ maximum (2.2 V)"),
        dwell_filter_race_peak=q(s["race_fault_f_peak_mV"]["value"], "mV", "simulated; slowest U52/U53 and VT+ at "
                                 "its 1.3 V minimum", threshold_V=1.3,
                                 glitch_ns=pr["permit_race"]["fault_raw_glitch_ns_max"]),
        power_up_gate_before_reset=q(max(pr[k]["gate_max_before_reset_V"] for k in pr
                                         if k.startswith("permit_power_up_")), "V",
                                     "simulated; latch forced to power up set; firmware armed and pulsing"),
        power_up_no_host_gate_max=q(pr["permit_power_up_none"]["gate_max_V"], "V",
                                    "simulated; no host (IN4 high), RESET pressed at 100 ms: P2 never reads true, "
                                    "so the gate stays off (fixed on the board: U51 rewired to A = IN4, B = +3V3; "
                                    "before, P2 read true from 1.2 to 250 ms here)",
                                    p2_ever_true=pr["permit_power_up_none"]["p2ok_true_from_ms"] is not None),
        power_up_in4_low_p2_true_until=q(pr["permit_power_up_lit"]["p2ok_true_until_ms"], "ms",
                                         "simulated (typical tw); the host's output stuck at its lit level (IN4 "
                                         "low) from power-up: WD_CLR's rising edge triggers U51 once (CLR rising "
                                         "with A low and B high, data sheet), so P2 reads true for one window; "
                                         "with RESET at 100 ms the gate ran until gate_on_until_ms",
                                         p2_true_from_ms=pr["permit_power_up_lit"]["p2ok_true_from_ms"],
                                         gate_on_until_ms=pr["permit_power_up_lit"]["gate_on_until_ms"]),
    )

    # 5. 24 V entry
    c = i24 if "cases" not in i24 else i24["cases"]
    c = c.get("results", c)
    out["input_24V"] = dict(
        load_dump_clamped_58V_buck_input_peak=q(c["in24_iso16750_B_58V"]["vin_peak_V"], "V",
                                                "simulated (ISO 16750-2 test B, 58 V clamped, 1 ohm)",
                                                rating_V=100, tvs_conducts=c["in24_iso16750_B_58V"]["tvs_peak_A"] > 0.1),
        load_dump_unclamped_151V_buck_input_peak=q(c["in24_iso16750_A_151V"]["vin_peak_V"], "V",
                                                   "simulated (ISO 16750-2 test A, 151 V, 8 ohm, 100 ms)",
                                                   rating_V=100,
                                                   fuse_opens_ms=c["in24_iso16750_A_151V"].get("fuse_opens_at_ms"),
                                                   tvs_energy_until_fuse_opens_J=c["in24_iso16750_A_151V"].get(
                                                       "tvs_energy_until_fuse_opens_J")),
        surge_0p5kV_2ohm_buck_input_peak=q(c["in24_surge_pos_2ohm"]["vin_peak_V"], "V",
                                           "simulated (IEC 61000-4-5 0.5 kV, 2 ohm) with F1 held closed "
                                           "(conservative); F1 reaches its melting I^2t "
                                           f"{(c['in24_surge_pos_2ohm']['fuse_opens_at_ms'] - 0.1) * 1e3:.1f} us into "
                                           "the surge, so the surge blows it", rating_V=100,
                                           vin_peak_until_fuse_melts_V=c["in24_surge_pos_2ohm"]
                                           ["vin_peak_until_fuse_opens_V"],
                                           with_SMCJ58CA_at_J1_V=c["in24_surge_pos_2ohm_altSMC"]["vin_peak_V"],
                                           with_C1_ESR_1ohm_V=c["in24_surge_pos_2ohm_esr1"]["vin_peak_V"],
                                           with_C1_ESR_1ohm_until_fuse_melts_V=c["in24_surge_pos_2ohm_esr1"]
                                           ["vin_peak_until_fuse_opens_V"],
                                           with_C1_ESR_1ohm_SMBJ58CA_V=c["in24_surge_pos_2ohm_alt_esr1"]["vin_peak_V"],
                                           with_C1_ESR_1ohm_SMCJ58CA_V=c["in24_surge_pos_2ohm_altSMC_esr1"]["vin_peak_V"]),
        surge_d1_reverse_peak=q(max(c[k]["d1_reverse_peak_V"] for k in c if k.startswith("in24_surge_") and
                                    "_alt" not in k), "V",
                                "simulated; D1 (SS210) is rated 100 V and not avalanche-rated", rating_V=100),
        reverse_polarity_buck_input_min=q(c["in24_reverse_3m"]["vin_min_V"], "V", "simulated; -24 V hot-plugged "
                                          "through 3 m, read 1 ms in; at DC D1's leakage takes VIN to about -0.5 V "
                                          "(the deck audit's operating point), at microamps", dc_V=-0.5),
        reverse_polarity_d1_current_peak=q(round(c["in24_reverse_3m"]["d1_reverse_current_peak_A"] * 1e3, 1), "mA",
                                           "simulated; a capacitive spike while J1 rings to "
                                           f"{c['in24_reverse_3m']['j1_min_V']} V",
                                           steady_mA=c["in24_reverse_3m"].get("d1_current_end_mA"),
                                           d1_reverse_peak_V=c["in24_reverse_3m"]["d1_reverse_peak_V"]),
        hot_plug_ring_peak_at_J1=q(max(c[k]["j1_peak_V"] for k in c if k.startswith("in24_hotplug_")), "V",
                                   "simulated (1-3 m cable, ESR 0.3-1 ohm)",
                                   buck_input_peak_V=max(c[k]["vin_peak_V"] for k in c if k.startswith("in24_hotplug_"))),
        hot_plug_inrush_peak=q(max(c[k]["fuse_peak_A"] for k in c if k.startswith("in24_hotplug_")), "A",
                               "simulated",
                               fuse_I2t_fraction_max=max(c[k]["fuse_I2t_fraction"] for k in c
                                                         if k.startswith("in24_hotplug_"))),
    )

    # 6. isolated supplies
    ir = iso["results"]
    o = {}
    for mod, ldo in (("B0505S", "+3V3_H"), ("B0512S", "+5V_L")):
        cases = [v for k, v in ir.items() if k.startswith(f"iso_{mod}_")]
        mods = [v[t]["module_out_V"] for v in cases for t in ("empty", "light", "heavy") if t in v]
        ldos = [v[t]["ldo_out_V"] for v in cases for t in ("empty", "light", "heavy") if t in v]
        o[mod] = dict(module_output=rng(min(mods), max(mods), "V", "simulated (module model tuned to the data sheet's "
                                        "load regulation), 4.875-5.125 V in, empty to loaded"),
                      regulator_output=rng(min(ldos), max(ldos), "V", f"simulated, {ldo}"),
                      headroom_min=q(round(min(v["heavy"]["ldo_headroom_V"] for v in cases), 3), "V",
                                     "simulated, at the heaviest load and lowest input"))
    out["isolated_supplies"] = o
    C.save_json("summary", out)
    print(json.dumps(out, indent=1)[:3000])
    return out


if __name__ == "__main__":
    main()
