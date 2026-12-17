"""Headline numbers of the on-board signal-integrity study (issue 551), from the other scripts' outputs.

    python3 summary.py        # out/summary.json

Run after extract_board.py, routed_geometry.py, pairs.py, rs422_routed.py, crosstalk.py, ringing.py and barrier.py. Every number
carries its label: measured (from the routed board), simulated, data sheet or estimate.
"""
from __future__ import annotations

import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"


def r(x, n=1):
    return None if x is None else round(float(x), n)


def main():
    bs = json.load(open(OUT / "board_summary.json"))
    geo = json.load(open(OUT / "routed_geometry.json"))
    val = json.load(open(OUT / "validation.json"))
    pr = json.load(open(OUT / "pairs.json"))
    rs = json.load(open(OUT / "rs422_routed.json"))
    xt = json.load(open(OUT / "crosstalk.json"))
    br = json.load(open(OUT / "barrier.json"))
    rg = json.load(open(OUT / "ringing.json"))
    pads = list(rg["pads"])
    ring = {pad: dict(worst_overshoot_V=r(max(n["pads"][pad]["overshoot_V"] for n in rg["nets"].values()), 2),
                      lowest_ringback_V=r(min(n["pads"][pad]["ringback_min_V"] for n in rg["nets"].values()), 2),
                      any_recross_VIH=any(n["pads"][pad]["recrosses_VIH"] for n in rg["nets"].values()))
            for pad in pads}

    pairs = rs["pairs"]
    z0 = [v for p in pairs.values() for v in p["Z0_range_ohm"]]
    z0cp = [v for p in pairs.values() for v in p["Z0_range_with_coplanar_pour_ohm"]]
    zc = [c["Zdiff"] for p in pairs.values() for c in p["coupled_sections"].values()]
    lens = [L["total"] for p in pairs.values() for L in p["legs_mm"].values()]
    worst = xt["pairs"][0]
    cells = {k: dict(worst=v["worst"], domain=v["domain"], coupled_mm=r(v["coupled_mm"]),
                     peak_mV=r(v["peak_V"] * 1e3, 0), limit_mV=r(v["limit_V"] * 1e3, 0),
                     share_of_limit_pct=r(v["ratio"] * 100, 0))
             for k, v in xt["group_matrix"].items()}
    bars = {k: dict(length_mm=r(v["length_mm"]), C_total_pF=r(v["C_total_pF"]),
                    I_at_5kV_per_us_mA=r(v["currents"]["5 kV/us"]["I_total_mA"], 0),
                    lowest_CMTI_kV_per_us=v["lowest_CMTI_kV_per_us"], min_copper_gap_mm=v["min_copper_gap_mm"])
            for k, v in br["barriers"].items()}
    out = dict(
        issue=551,
        board=dict(file=bs["board"], tracks=bs["n_tracks"], vias=bs["n_vias"], pads=bs["n_pads"],
                   label="measured (pcbnew); the extraction matches the final board: 1115 tracks, 343 vias (the "
                         "'(via' text count of 360 includes 17 '(vias not_allowed)' keep-out rules)"),
        solver_validation=dict(
            label="simulated vs published",
            stripline_exact_err_pct=r(val["stripline"]["rows"][2]["err_pct"], 2),
            microstrip_hammerstad_jensen_max_err_pct=r(max(abs(x["err_pct"]) for x in val["microstrip"]["rows"]), 2),
            atlc_Zdiff_err_pct=r(val["atlc_finer"]["compare"]["Zdiff"]["diff_b9_pct"], 2)),
        rs422_pairs=dict(
            label="simulated cross-sections (fieldsolve2d) on lengths measured on the routed board",
            leg_length_mm=[r(min(lens)), r(max(lens))],
            Z0_single_leg_ohm=[r(min(z0)), r(max(z0))],
            Z0_single_leg_with_coplanar_pour_ohm=[r(min(z0cp)), r(max(z0cp))],
            Z0_where_adjacent_pour_is_cut_ohm={k: r(v["Z0"]) for k, v in
                                              rs["single_ended_without_adjacent_pour"].items()},
            Zdiff_uncoupled_legs_ohm=[r(2 * min(z0cp)), r(2 * max(z0))],
            Zdiff_coupled_sections_ohm=[r(min(zc)), r(max(zc))],
            Zdiff_net_class_pair_0p25_0p20_on_L1_ohm=r(pr["planned_pair_L1_over_L2"]["Zdiff"]),
            one_way_delay_ps=[r(min(p["one_way_delay_ps"] for p in pairs.values()), 0),
                              r(max(p["one_way_delay_ps"] for p in pairs.values()), 0)],
            worst_skew_ps=r(max(p["skew_ps"] for p in pairs.values()), 0),
            critical_length_mm_for_5ns_edges=r(min(rs["critical_length_mm_on_In2"].values()), 0),
            edge_over_delay_min=r(min(min(p["edge_over_delay"].values()) for p in pairs.values()), 0),
            verdict="electrically short: impedance on the board does not matter at 2 MHz with 5-20 ns edges; "
                    "the cable and the head's termination set the eye (../spice)"),
        crosstalk=dict(
            label=xt["label"],
            cases=len(xt["pairs"]),
            worst=dict(aggressor=worst["aggressor"], victim=worst["victim"], domain=worst["domain"],
                       coupled_mm=r(worst["coupled_mm"]), spacing_mm=r(worst["sim_spacing_mm"], 3),
                       peak_mV=r(max(worst["sim_peak_V"], worst["next_V"], worst["far_open_bound_V"]) * 1e3, 0),
                       limit_mV=r(worst["limit_V"] * 1e3, 0), share_of_limit_pct=r(worst["ratio"] * 100, 0)),
            over_limit=[f"{x['aggressor']} -> {x['victim']}" for x in xt["pairs"] if x["ratio"] >= 1.0],
            by_group=cells),
        long_lines=dict(
            label=rg["label"],
            nets={k: dict(length_mm=v["length_mm"], one_way_delay_ns=v["one_way_delay_ns"]) for k, v in
                  rg["nets"].items()},
            by_pad_setting=ring,
            verdict="clean at the SDK's default pads (4 mA, slow slew); 1.1 V of overshoot and no double edge at "
                    "12 mA fast slew, so keep GP2-GP6 at the default or add 33 ohm series resistors"),
        barrier=dict(
            label=br["label"],
            edge_C_fF_per_mm=r(br["edge_C_fF_per_mm"], 1),
            barriers=bars,
            nets_in_two_domains=len(br["checks"]["nets_in_two_domains"]),
            copper_in_barrier_bands_not_pads=len(br["checks"]["copper_in_bands_not_pads"]),
            min_gap_note="0.95 mm (measured) between pins 2 and 3 of PS1 and PS2 (the SIP-4 modules' 2.54 mm pitch); "
                         "3.5 mm everywhere else",
            share_of_fast_cm_step_across_LOGIC_LASER_pct=r(br["step_division"]["LASER"]
                                                          ["share_of_step_across_barrier"] * 100, 0),
            same_with_4n7_GND_L_to_chassis_pct=r(br["step_division"]["LASER"]["share_with_4n7_to_chassis"] * 100, 1)),
    )
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
