#!/usr/bin/env python3
"""One table: each check on rev A, round 4 and round 6, from the summary.json run_checks.sh writes.

    python3 make_table.py [<rev A results dir> <second results dir> <third results dir>] [-o TABLE.md]

Defaults (round 6's copy): rev A's and round 4's results as round 4 committed them (../../round4/checks/revA and
../../round4/checks/round4, read only) and round6/ beside this script. Round 4's own table had round 2 in the middle;
with those three folders named, this script still writes round 4's TABLE.md byte for byte.
The last column compares the third board with the second (named "round 2" below, as in round 4's copy: the text in
the table follows the second folder's name). Each row says which way is better (ROWS below):
  low    a smaller number is better          high   a larger number is better
  yes    yes is better than no               no     no is better than yes
  None   shown for reference, never flagged
"worse than round 2" is written where the third board's number moved the wrong way, "better" where it moved the right
way, "NOT RUN" where either side has no number because a check could not run, and "n/a" where the row has nothing to
judge on one of the two boards (summary.json says why). Rows whose value is a list are compared by their count.
Two rows compare boards with each other (crosstalk pair by pair, temperatures case by case); they are computed here
from raw/crosstalk_pairs.json and raw/thermal_inputs.json of each results folder.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if a != "-o"]
out_path = os.path.join(HERE, "TABLE.md")
if "-o" in sys.argv:
    out_path = sys.argv[sys.argv.index("-o") + 1]
    args.remove(out_path)
if len(args) == 3:
    dirs = [os.path.abspath(a) for a in args]
else:
    R4 = os.path.normpath(os.path.join(HERE, "..", "..", "round4", "checks"))
    dirs = [os.path.join(R4, "revA"), os.path.join(R4, "round4"), os.path.join(HERE, "round6")]
NAMES = {"revA": "Rev A", "round2": "Round 2", "round4": "Round 4", "round6": "Round 6",
         "standin_round2b_no1": "Stand-in for round 4 (round 2b with No. 1 fixed)"}
names = [NAMES.get(os.path.basename(d), os.path.basename(d)) for d in dirs]
second = names[1].split(" (")[0]
second = second[0].lower() + second[1:]           # "round 2" in round 4's table, "round 4" in round 6's
S = []
for d in dirs:
    p = os.path.join(d, "summary.json")
    S.append(json.load(open(p)) if os.path.exists(p) else None)


def raw(i, name):
    p = os.path.join(dirs[i], "raw", name)
    return json.load(open(p)) if os.path.exists(p) else None


# ---- rows that compare boards with each other ---------------------------------------------------------------
def crosstalk_changes(i, ref):
    """Largest rise of any pair on board i against board ref, in points of the limit, and the pairs that changed most."""
    a, b = raw(ref, "crosstalk_pairs.json"), raw(i, "crosstalk_pairs.json")
    if a is None or b is None:
        return None, "NOT RUN: no crosstalk pairs for one of the two boards"
    A = {(p["aggressor"], p["victim"]): p["ratio"] for p in a["pairs"]}
    B = {(p["aggressor"], p["victim"]): p["ratio"] for p in b["pairs"]}
    d = sorted(((B[k] - A.get(k, 0.0), k) for k in B), reverse=True)
    falls = sorted(((B.get(k, 0.0) - A[k], k) for k in A))
    top = ["%s onto %s %.1f → %.1f %%" % (k[0], k[1], 100 * A.get(k, 0.0), 100 * B[k]) for v, k in d[:3] if v > 0.0005]
    low = ["%s onto %s %.1f → %.1f %%" % (k[0], k[1], 100 * A[k], 100 * B.get(k, 0.0)) for v, k in falls[:2] if v < -0.0005]
    rise = round(100 * max(d[0][0], 0.0), 1)
    text = "%.1f points" % rise
    if top:
        text += ": " + "; ".join(top)
    if low:
        text += ". Largest falls: " + "; ".join(low)
    new, gone = len(set(B) - set(A)), len(set(A) - set(B))
    if new or gone:
        text += ". Pairs new %d, gone %d" % (new, gone)
    return rise, text


def thermal_difference(i, ref):
    a, b = raw(ref, "thermal_inputs.json"), raw(i, "thermal_inputs.json")
    if a is None or b is None or "cases" not in a or "cases" not in b:
        return None, "NOT RUN: no thermal cases for one of the two boards"
    A, B = a["cases"], b["cases"]
    common = [k for k in B if k in A]
    if not common:
        return None, "NOT RUN: no case in common"
    k = max(common, key=lambda q: abs(B[q]["board_max_C"] - A[q]["board_max_C"]))
    d = B[k]["board_max_C"] - A[k]["board_max_C"]
    return round(abs(d), 2), "%.2f °C (%+.2f in %s; %d cases)" % (abs(d), d, k, len(common))


for i, s in enumerate(S):
    if s is None:
        continue
    if i == 0:
        s["x_xtalk_rise_vs_revA"], s["x_xtalk_rise_vs_revA_text"] = 0.0, "reference"
        s["x_thermal_diff_vs_revA"], s["x_thermal_diff_vs_revA_text"] = 0.0, "reference"
    elif S[0] is not None:
        s["x_xtalk_rise_vs_revA"], s["x_xtalk_rise_vs_revA_text"] = crosstalk_changes(i, 0)
        s["x_thermal_diff_vs_revA"], s["x_thermal_diff_vs_revA_text"] = thermal_difference(i, 0)
    if i == 2 and S[1] is not None:
        s["x_xtalk_rise_vs_round2"], s["x_xtalk_rise_vs_round2_text"] = crosstalk_changes(2, 1)
    elif i < 2:
        s["x_xtalk_rise_vs_round2"], s["x_xtalk_rise_vs_round2_text"] = (0.0, "reference") if i == 1 else (None, "")


# ---- the rows: (label, key, better, detail key or function, unit) ----------------------------------------
def by_type(key, n=8):
    def f(s):
        v = s.get(key)
        if not isinstance(v, dict):
            return ""
        items = sorted(v.items(), key=lambda kv: -kv[1])
        return ", ".join("%s %s" % (x, k) for k, x in items[:n]) + (" and %d more kinds" % (len(items) - n) if len(items) > n else "")
    return f


def lst(key, n=12):
    def f(s):
        v = s.get(key)
        if isinstance(v, dict):
            v = ["%s %s" % (k, x) for k, x in v.items()]
        if not isinstance(v, list) or not v:
            return ""
        return ", ".join(str(x) for x in v[:n]) + (" and %d more" % (len(v) - n) if len(v) > n else "")
    return f


def text(key):
    return lambda s: str(s.get(key) or "")


def cap(v, n):
    return ", ".join(str(x) for x in v[:n]) + (" and %d more" % (len(v) - n) if len(v) > n else "")


def per_hole(kind):
    def f(s):
        v = s.get("mh_per_hole")
        return "; ".join("%s %s" % (h, r[kind]) for h, r in v.items()) if isinstance(v, dict) else ""
    return f


def pour_per_layer(s):
    v = s.get("mh_pour_per_hole_per_layer")
    if not isinstance(v, dict) or not v:
        return ""
    layers = list(next(iter(v.values())))
    show = lambda x: "none within 3 mm" if x is None else "%.3f" % x
    return "on %s: " % " / ".join(layers) + "; ".join("%s %s" % (h, " / ".join(show(r.get(l)) for l in layers)) for h, r in v.items())


def pairs_min(key):
    def f(s):
        v = s.get(key)
        return "; ".join("%s %s" % (k.replace(" | ", "-"), x) for k, x in v.items()) if isinstance(v, dict) else ""
    return f


def order_note(which):
    def f(s):
        t = []
        if which == "fresh" and s.get("order_fresh_from"):
            t.append(s["order_fresh_from"])
        if s.get("order_gate_patches") and not (which == "fresh" and s.get("order_gate_own_order_files") == "record"):
            t.append("scratch copy patched with " + ", ".join(s["order_gate_patches"]))
        r = s.get("order_%s_refused_with_the_source_folders_own_overrides" % which)
        if r and s.get("order_%s_passed" % which) and s.get("order_gate_patches"):
            t.append("refused on %s with the source folder's overrides as they are" % ", ".join(r))
        return "; ".join(t)
    return f


def order_fails(which):
    def f(s):
        names = s.get("order_%s_fail_not_overridden_list" % which) or []
        t = ", ".join(names)
        rows = s.get("order_%s_rows_that_do_not_land" % which) or []
        if rows:
            t += ": " + "; ".join(rows[:8])
        elif names:
            sm = s.get("order_%s_fail_summaries" % which) or {}
            t += ": " + "; ".join("%s: %s" % (k, v[:200]) for k, v in sm.items() if any(n.startswith(k + " ") for n in names))
        return t
    return f


def cpl_note(which):
    def f(s):
        t = "of %s checked" % s.get("cpl_%s_two_pad_parts_checked" % which)
        if s.get("cpl_%s_two_pad_parts_off_paste_list" % which):
            t += ": " + ", ".join(s["cpl_%s_two_pad_parts_off_paste_list" % which])
        return t
    return f


SECTION = object()
ROWS = [
    (SECTION, "1. KiCad DRC with schematic parity (`kicad-cli pcb drc --schematic-parity --all-track-errors --severity-all`)"),
    ("Errors", "drc_errors", "low", by_type("drc_errors_by_type"), ""),
    ("Unconnected items", "drc_unconnected", "low", None, ""),
    ("Schematic parity differences", "drc_parity", "low", None, ""),
    ("Warnings", "drc_warnings", "low", by_type("drc_warnings_by_type"), ""),
    (SECTION, "2. Netlist rebuilt from freshly plotted Gerbers, against a netlist exported from the schematic"),
    ("Nets in the schematic netlist", "gerber_nets", None, None, ""),
    ("Pins in the schematic netlist", "gerber_pins", None, None, ""),
    ("Vector way (`gerber_netlist.py`): shorts", "gerber_vector_shorts", "low", None, ""),
    ("Vector way: opens", "gerber_vector_opens", "low", None, ""),
    ("Vector way: pins missing, board net against copper, plated holes on no copper", "gerber_vector_other_faults", "low", by_type("gerber_vector_other_faults_by_kind"), ""),
    ("Bitmap way (`raster_netlist.py`, gerbv at 20 µm): shorts", "gerber_raster_shorts", "low", None, ""),
    ("Bitmap way: opens", "gerber_raster_opens", "low", None, ""),
    ("Bitmap way: pins not found, pads with no copper", "gerber_raster_other_faults", "low", by_type("gerber_raster_other_faults_by_kind"), ""),
    (SECTION, "3. Order gate (`export.py`, `assembly_checks.py` from the board's source folder, on a scratch copy)"),
    ("The BOM and placement file filed in the source folder's `out/jlc/`, against this board (`export.py check`): gate passed", "order_filed_passed", "yes", order_note("filed"), ""),
    ("... checks failing with no override", "order_filed_fail_not_overridden", "low", order_fails("filed"), ""),
    ("... checks failing, overridden", "order_filed_fail_overridden", "low", lst("order_filed_overrides_used"), ""),
    ("... checks that warn (count of items in brackets)", "order_filed_warn", None, lst("order_filed_warn_list"), ""),
    ("This board's own order files (`export.py gerbers jlc`: the record in the source folder's `order/`, else exported in scratch): gate passed", "order_fresh_passed", "yes", order_note("fresh"), ""),
    ("... checks failing with no override", "order_fresh_fail_not_overridden", "low", order_fails("fresh"), ""),
    ("... checks failing, overridden", "order_fresh_fail_overridden", "low", lst("order_fresh_overrides_used"), ""),
    ("... checks that warn (count of items in brackets)", "order_fresh_warn", None, lst("order_fresh_warn_list"), ""),
    ("The order's Gerber zip against a fresh plot of this board (`zip_vs_fresh_plot.sh`): differing lines", "order_zip_differing_lines", "low",
     lambda s: "%s files compared%s%s%s" % (
         s.get("order_zip_files_compared"), ("; differ: " + ", ".join(s["order_zip_files_that_differ"])) if s.get("order_zip_files_that_differ") else "",
         ("; the zip lacks: " + ", ".join(s["order_zip_files_the_zip_lacks"])) if s.get("order_zip_files_the_zip_lacks") else "",
         ("; the test does not plot: " + ", ".join(s["order_zip_files_not_plotted_by_the_test"])) if s.get("order_zip_files_not_plotted_by_the_test") else ""), ""),
    (SECTION, "4. Placement gate (`placement_check.py` with `rules/scan-controller.json`)"),
    ("Exit code (0 passes, 1 fails, 2 a rule could not be evaluated)", "placement_exit", "low", None, ""),
    ("Failing checks rated must", "placement_fail_must", "low", None, ""),
    ("Failing checks rated should", "placement_fail_should", "low", lambda s: ", ".join(r["id"] for r in s.get("placement_failing_gate_checks", []) if isinstance(r, dict))[:400], ""),
    ("Failing checks rated later (never fail the gate)", "placement_fail_later", "low", None, ""),
    ("Rules that could not be evaluated", "placement_errors", "low", None, ""),
    ("With round 2's report as baseline: exit code", "placement_baseline_exit", "low", None, ""),
    ("With the baseline: checks raised to should", "placement_baseline_raised", "low", lambda s: "; ".join(r["id"] for r in s.get("placement_baseline_raised_list", []) if isinstance(r, dict))[:400], ""),
    (SECTION, "5. Isolation distances (`through_board.py`, `creepage.py`, `copper_checks.py`)"),
    ("Copper of one domain over another's, seen through the board", "iso_overlap_through_board_mm2", "low", None, "mm²"),
    ("Smallest gap, any copper with pads, per domain pair (from the Gerbers)", lambda s: min(s["iso_gaps_gerber_copper_mm"].values()), "high", pairs_min("iso_gaps_gerber_copper_mm"), "mm"),
    ("Smallest gap, tracks, vias and pours without pads, per domain pair (board file, any two layers)", "iso_smallest_gap_tracks_vias_pours_mm", "high", pairs_min("iso_gaps_tracks_vias_pours_mm"), "mm"),
    ("Exceptions: parts whose own pads bridge a barrier at under 3.5 mm", lambda s: len(s["iso_bridging_parts_under_3_5_mm"]), "low", lst("iso_bridging_parts_under_3_5_mm"), ""),
    ("Exceptions: runs of track, via or pour in a barrier band outside any pad", "iso_copper_in_bands_outside_pads_count", "low", lst("iso_copper_in_bands_outside_pads"), ""),
    ("Close spots under 3.49 mm between two domains' tracks, vias and pours (all at the exceptions above)", "iso_close_spots_under_3_49_mm", "low", by_type("iso_close_spots_by_other"), ""),
    ("Nets with pads in two domains", "iso_nets_in_two_domains", "low", None, ""),
    ("Other parts across a barrier, pad gap (their own package)", lambda s: min(v for k, v in s["iso_bridging_parts"].items() if k not in s["iso_bridging_parts_under_3_5_mm"]), "high",
     lambda s: ", ".join("%s %s" % (k, v) for k, v in s.get("iso_bridging_parts", {}).items() if k not in s.get("iso_bridging_parts_under_3_5_mm", {})) if isinstance(s.get("iso_bridging_parts"), dict) else "", "mm"),
    ("Parts from a domain to chassis, pad gap", lambda s: min(s["iso_chassis_parts"].values()), "high", lst("iso_chassis_parts"), "mm"),
    (SECTION, "6. Buck converter as routed (`sim_buck.py`; the layout review's ngspice rail model with this board's copper; `rail_path.py`)"),
    ("`sim_buck.py`: ripple at L1", "buck_sim_ripple_L1_mV", "low", None, "mV"),
    ("`sim_buck.py`: at L1 with the switching edges", "buck_sim_ripple_L1_with_edges_mV", "low", None, "mV"),
    ("`sim_buck.py`: ripple at PS1", "buck_sim_ripple_PS1_mV", "low", None, "mV"),
    ("`sim_buck.py`: ripple at PS2", "buck_sim_ripple_PS2_mV", "low", None, "mV"),
    ("`sim_buck.py`: ripple on VSYS", "buck_sim_ripple_VSYS_mV", "low", None, "mV"),
    ("`sim_buck.py`: stable as routed (no short or long period, jitter under 1 %)", "buck_sim_stable", "yes",
     lambda s: "%s kHz, jitter %s %%; all six cases stable: %s" % (s.get("buck_sim_f_kHz"), s.get("buck_sim_jitter_pct"), "yes" if s.get("buck_sim_all_cases_stable") else "no"), ""),
    ("ngspice rail model: ripple at L1", "buck_model_ripple_L1_mV", "low", text("buck_model_topology"), "mV"),
    ("ngspice rail model: ripple at PS1's node", "buck_model_ripple_PS1_mV", "low", None, "mV"),
    ("ngspice rail model: ripple at PS2's node", "buck_model_ripple_PS2_mV", "low", None, "mV"),
    ("ngspice rail model: ripple on VSYS", "buck_model_ripple_VSYS_mV", "low", None, "mV"),
    ("ngspice rail model: period jitter", "buck_model_jitter_pct", "low", lambda s: "%s kHz" % s.get("buck_model_f_kHz"), "%"),
    ("Copper from L1 to C4", "rail_L1_to_C4_mm", "low", None, "mm"),
    ("Copper from L1 to C5", "rail_L1_to_C5_mm", "low", None, "mm"),
    ("First capacitor of 1 µF or more along the rail from L1", None, None, text("rail_first_capacitor"), ""),
    (SECTION, "7. Crosstalk, ringing and the barrier (the repo's `sim/si/` model in a scratch copy)"),
    ("Worst pair, share of its limit", "xtalk_worst_pct_of_limit", "low", text("xtalk_worst_pair"), "%"),
    ("Largest rise of any pair against rev A", "x_xtalk_rise_vs_revA", "low", text("x_xtalk_rise_vs_revA_text"), "TEXT"),
    ("Largest rise of any pair against %s" % second, "x_xtalk_rise_vs_round2", "low", text("x_xtalk_rise_vs_round2_text"), "TEXT"),
    ("Net pairs in the model", "xtalk_pairs", None, None, ""),
    ("Ringing: largest overshoot at the default drive", "ring_worst_overshoot_default_drive_V", "low", text("ring_worst_net_default_drive"), "V"),
    ("Ringing: largest overshoot at the strongest drive", "ring_worst_overshoot_strongest_drive_V", "low", text("ring_worst_net_strongest_drive"), "V"),
    ("Ringing: a line comes back across the input threshold", "ring_any_net_recrosses_threshold", "no", None, ""),
    ("Longest of the modeled logic lines", "ring_longest_line_mm", "low", None, "mm"),
    ("Barrier model: copper in the bands other than pads", "barrier_copper_in_bands_not_pads", "low", None, ""),
    ("RS-422 pairs: largest skew", "rs422_largest_skew_ps", "low", None, "ps"),
    (SECTION, "8. Temperatures (the repo's `sim/thermal/` model in a scratch copy, part positions from this board)"),
    ("Hottest point, typical load, die-cast box on a shelf, 25 °C air", "thermal_hottest_typ_25C", "low", None, "°C"),
    ("Hottest point, typical load, 44 °C air", "thermal_hottest_typ_44C", "low", None, "°C"),
    ("Hottest point over all cases", "thermal_hottest_any_case_C", "low", text("thermal_hottest_case"), "°C"),
    ("Smallest part margin over all cases", "thermal_smallest_part_margin_K", "high", text("thermal_smallest_margin_part"), "K"),
    ("Largest difference from rev A over the cases", "x_thermal_diff_vs_revA", "low", text("x_thermal_diff_vs_revA_text"), "TEXT"),
    (SECTION, "9. Vias, JLCPCB's limits, corners, pours (the rest of `check_board.sh`)"),
    ("Vias", "via_count", None, None, ""),
    ("Via holes in or touching a pad (U1's thermal vias apart)", "via_holes_in_or_touching_pad", "low", None, ""),
    ("Via holes under printed paste", "via_holes_under_paste", "low", by_type("via_holes_under_paste_by_part"), ""),
    ("Via holes under 0.20 mm from a pad", "via_holes_under_0_20_mm", "low", lambda s: "under 0.15: %s; under 0.10: %s" % (s.get("via_holes_under_0_15_mm"), s.get("via_holes_under_0_10_mm")), ""),
    ("Closest via hole to a pad", "via_hole_closest_mm", "high", text("via_hole_closest_pad"), "mm"),
    ("Vias with the ring within 0.20 mm of another net's pad (pads as boxes)", "via_beside_other_net_pad_0_20", "low", None, ""),
    ("The same within 0.30 mm", "via_beside_other_net_pad_0_30", "low", None, ""),
    ("Pairs of other-net vias with rings within 0.30 mm", "via_other_net_via_pairs_0_30", "low", None, ""),
    ("Vias between a two-pad part's pads", "via_between_pads", "low", None, ""),
    ("Of them within 0.3 mm of the other net's pad", "via_between_pads_near_other_pad", "low", lst("via_between_pads_near_other_pad_parts"), ""),
    ("JLCPCB's table measured (`jlc_table.py`): rows under the limit", "jlc_rows_under_limit", "low", lst("jlc_rows_under_limit_list"), ""),
    ("JLCPCB's table measured: rows under a recommended value", "jlc_rows_under_recommended", "low", lst("jlc_rows_under_recommended_list"), ""),
    ("JLCPCB's limits as KiCad rules (`jlc_drc.py`): copper and drill hits", "jlc_rule_hits_copper_drill", "low", by_type("jlc_rule_hits_copper_drill_by_rule"), ""),
    ("Vias within 0.35 mm of a pad opening (rules out \"Plugged\")", "jlc_vias_within_0_35_of_pad_opening", "low", None, ""),
    ("Sharp track corners no via or pad covers (`sharp_corners.py`)", "sharp_corners", "low", by_type("sharp_corners_per_layer"), ""),
    ("Track pieces lying on top of another", "segments_on_top_of_another", "low", None, ""),
    ("KiCad's own track-angle rule: hits (each pair twice)", "track_angle_kicad_hits", "low", None, ""),
    ("Largest change in a pour's area when KiCad refills it (`refill_check.py`)", "refill_largest_area_change_mm2", "low",
     lambda s: "%s of %s pours change in area" % (s.get("refill_pours_whose_area_changes"), s.get("refill_zone_layers")), "mm²"),
    ("Pours with any vertex different after a refill (varies by one from run to run)", "refill_changed", None, lambda s: "of %s" % s.get("refill_zone_layers"), ""),
    (SECTION, "10. Mounting holes MH1 to MH4: from the 6.4 mm pad to copper of another net (`tools/mh_distance.py`; `mounting_holes.py`)"),
    ("Nearest track, any hole, any layer", "mh_track_min_mm", "high", per_hole("track"), "mm"),
    ("Nearest via, any hole, any layer", "mh_via_min_mm", "high", per_hole("via"), "mm"),
    ("Nearest pour, any hole, any layer", "mh_pour_min_mm", "high", pour_per_layer, "mm"),
    ("Tracks, vias and other parts' pads closer than 0.5 mm", "mh_tracks_vias_under_0_5_mm", "low", None, ""),
    ("Pours closer than 0.5 mm (4 holes × 4 layers)", "mh_pour_layers_under_0_5_mm", "low", None, ""),
    ("Tracks, pads or vias under a 7 mm washer with 0.2 mm of play (`mounting_holes.py`)", "mh_under_7_mm_washer", "low", None, ""),
    (SECTION, "11. Silkscreen (`tools/silk_checks.py`, exact counts; KiCad's own tests and `test_repair.py` as second ways)"),
    ("Texts on the silkscreen", "silk_texts", None, by_type("silk_texts_by_kind"), ""),
    ("Texts under 1.0 mm high (JLCPCB's minimum)", "silk_texts_under_1_0_mm", "low", lambda s: "smallest %s mm" % s.get("silk_smallest_height_mm"), ""),
    ("Texts with a stroke under 0.15 mm (JLCPCB's minimum)", "silk_texts_under_0_15_mm_stroke", "low", lambda s: "thinnest %s mm" % s.get("silk_smallest_stroke_mm"), ""),
    ("KiCad's rule engine with `silkscreen-text.kicad_dru`: height hits, stroke hits (199 = 199 or more)", lambda s: s["silk_text_height_kicad_hits"] + s["silk_text_stroke_kicad_hits"], "low",
     lambda s: "%s, %s" % (s.get("silk_text_height_kicad_hits"), s.get("silk_text_stroke_kicad_hits")), ""),
    ("Texts whose box overlaps another text's box", "silk_texts_box_overlaps_text", "low", lambda s: "reference texts among themselves: %s (`test_repair.py`: %s)" % (s.get("silk_ref_texts_box_overlaps_ref_text"), s.get("silk_ref_texts_overlapping_test_repair")), ""),
    ("Texts whose strokes touch another text's strokes", "silk_texts_strokes_touch_text", "low", lambda s: "reference texts among themselves: %s (KiCad: %s)" % (s.get("silk_ref_texts_strokes_touch_ref_text"), s.get("silk_ref_texts_touching_kicad")), ""),
    ("Texts whose strokes cross a silkscreen outline", "silk_texts_cross_drawing", "low", lambda s: "%s text and outline pairs" % s.get("silk_text_drawing_pairs"), ""),
    ("KiCad's silkscreen-overlap test switched on: hits", "silk_overlap_kicad_hits", "low", by_type("silk_overlap_kicad_by_kind"), ""),
    ("Texts partly in a solder-mask opening (clipped in the plot)", "silk_texts_clipped_by_mask_opening", "low", lambda s: "more than 15 %% of the text clipped: %s; more than half: %s" % (s.get("silk_texts_over_15_pct_clipped"), s.get("silk_texts_over_half_clipped")), ""),
    ("Silkscreen strokes (outlines, marks) clipped by a solder-mask opening", "silk_strokes_clipped_by_mask_opening", "low", lambda s: "%s mm² of silkscreen clipped in all" % s.get("silk_area_clipped_mm2"), ""),
    ("Texts and strokes clipped, together", "silk_items_clipped_total", "low", lambda s: "KiCad's own list (silk_over_copper): %s; the same items: %s" % (
        s.get("silk_clipped_kicad_hits"), {True: "yes", False: "no"}.get(s.get("silk_clipped_same_items_as_kicad"), s.get("silk_clipped_same_items_as_kicad"))), ""),
    ("Silkscreen items within 0.15 mm of a pad opening or hole (`assembly_checks.py`)", "silk_on_pads_assembly_checks", "low", lambda s: "texts within 0.15 mm: %s; strokes: %s (`tools/silk_checks.py`)" % (s.get("silk_texts_within_0_15_of_opening"), s.get("silk_strokes_within_0_15_of_opening")), ""),
    ("Reference texts with 15 to 50 % of their box within 0.15 mm of pads (`test_repair.py`)", "silk_ref_texts_15_to_50_pct_removed_test_repair", "low", lambda s: "more than half: %s" % s.get("silk_ref_texts_over_half_removed_test_repair"), ""),
    ("Reference texts more than a fifth inside another part's courtyard (`test_repair.py`)", "silk_ref_texts_under_another_body_test_repair", "low", None, ""),
    ("Part references printed more than 1.0 mm from their own part (strokes to pads and fab outline; test points apart)", "silk_part_refs_far_from_own_part", "low",
     lambda s: "of %s printed; nearer to another part: %s; farthest %s mm%s%s" % (
         s.get("silk_part_refs_printed"), s.get("silk_part_refs_far_and_nearer_to_another"), s.get("silk_part_refs_largest_distance_mm"),
         ("; not printed: " + ", ".join(s["silk_part_refs_not_printed"])) if s.get("silk_part_refs_not_printed") else "",
         ("; " + cap(s["silk_part_refs_far_list"], 8)) if s.get("silk_part_refs_far_list") else ""), ""),
    ("Test points with any label in a 4 by 3 mm window around them (`test_repair.py`; it does not read the label)", "silk_test_points_with_printed_name", "high", lambda s: "of %s" % s.get("silk_test_points"), ""),
    ("Test points with their own name beside them: within 2 mm of the pad, no other label nearer, no other test point nearer to the label (`tools/silk_checks.py`)",
     "silk_test_points_own_name_beside", "high", lambda s: "of %s%s%s%s" % (
         s.get("silk_test_points_measured"),
         ("; own name farther than 2 mm: " + ", ".join(s["silk_test_points_name_farther_than_2_mm"])) if s.get("silk_test_points_name_farther_than_2_mm") else "",
         ("; " + ", ".join(s["silk_test_points_label_nearer_to_another"])) if s.get("silk_test_points_label_nearer_to_another") else "",
         ("; no label with its name: " + cap(s["silk_test_points_no_label_with_name"], 4)) if s.get("silk_test_points_no_label_with_name") else ""), ""),
    ("Test points with another label beside them, nearer than their own name", "silk_test_points_other_label_beside", "low", lst("silk_test_points_other_label_beside_list", 30), ""),
    (SECTION, "12. Courtyards, capacitor ratings, placement file against paste"),
    ("Courtyards that overlap (`courtyards.py`)", "courtyard_overlaps", "low", None, ""),
    ("Footprints with no courtyard", "courtyard_missing", "low", None, ""),
    ("Fitted capacitors rated under twice their voltage (`cap_ratings.py`)", "caps_under_2x_rating", "low", lambda s: "of %s; lowest %s" % (s.get("caps_fitted"), (s.get("caps_lowest_rating_over_voltage") or {}).get("rated_over_voltage") if isinstance(s.get("caps_lowest_rating_over_voltage"), dict) else "?"), ""),
    ("Fitted capacitors with no rating found", "caps_no_rating_found", "low", lst("caps_no_rating_found_list"), ""),
    ("Fitted capacitors the stock table does not describe (value or part number changed)", "caps_not_covered_by_stock_table", "low", lst("caps_not_covered_by_stock_table_list"), ""),
    ("Two-pad parts whose placement point is off the middle of their paste openings (`cpl_vs_paste.py`), the placement file filed in `out/jlc/`", "cpl_filed_two_pad_parts_off_paste", "low", cpl_note("filed"), ""),
    ("The same, this board's own placement file", "cpl_fresh_two_pad_parts_off_paste", "low", cpl_note("fresh"), ""),
]


def value(s, key):
    if s is None:
        return "NOT RUN: no summary.json for this board"
    if key is None:
        return None
    try:
        return key(s) if callable(key) else s.get(key, "NOT RUN: key %s is not in summary.json" % key)
    except Exception as e:  # noqa: BLE001
        return "NOT RUN: this row's numbers are missing from summary.json (%r)" % e


def is_bad(v):
    return isinstance(v, str) and v.startswith("NOT RUN")


def is_na(v):
    return isinstance(v, str) and v.startswith("N/A")


def fmt(v, unit):
    if v is None:
        return ""
    if is_bad(v):
        return "**" + v[:260] + "**"
    if is_na(v):
        return "n/a: " + v[5:]
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        v = ("%.3f" % v).rstrip("0").rstrip(".") if abs(v) < 100 else ("%.1f" % v).rstrip("0").rstrip(".")
    return "%s%s" % (v, (" " + unit) if unit and unit != "TEXT" else "")


def cell(s, key, detail, unit):
    v = value(s, key)
    d = ""
    if detail is not None and s is not None and not is_bad(v) and not is_na(v):
        try:
            d = detail(s)
        except Exception:  # noqa: BLE001
            d = ""
    if unit == "TEXT":
        return (d or fmt(v, "")).replace("|", "\\|")
    t = fmt(v, unit)
    if d:
        t = (t + " (" + d + ")") if t else d
    return t.replace("|", "\\|")


def verdict(a, b, better):
    """The third board (b) against the second (a)."""
    if better is None:
        return ""
    if is_bad(a) or is_bad(b) or a is None or b is None:
        return "NOT RUN" if (is_bad(a) or is_bad(b)) else ""
    if is_na(a) or is_na(b):
        return "n/a"
    if better in ("yes", "no"):
        if a == b:
            return ""
        good = b if better == "yes" else (not b)
        return "better" if good else "**worse than %s**" % second
    try:
        a, b = float(a), float(b)
    except (TypeError, ValueError):
        return ""
    if abs(a - b) < 1e-9:
        return ""
    good = b < a if better == "low" else b > a
    return "better" if good else "**worse than %s**" % second


third_name = names[2].split(" (")[0]
lines = ["# Board checks: %s" % ", ".join(n.split(" (")[0] for n in names), "",
         "Written by `make_table.py` from each board's `summary.json` (`run_checks.sh`). Rows, sources and directions: `README.md`.",
         "The last column compares %s with %s: **worse than %s**, better, NOT RUN (a check could not run), or n/a" % (third_name, second, second),
         "(nothing to judge on one of the two boards); empty where the two are equal or the row is only for reference.", ""]
lines += ["| | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
lines.append("| Board file | " + " | ".join("`%s` (sha256 `%s…`)" % (s.get("board_file"), s.get("board_sha256")) if s else "none" for s in S) + " |")
lines.append("| Rule file | " + " | ".join("`%s`" % s.get("rule_file") if s else "" for s in S) + " |")
lines.append("| `design.py` of the source dir | " + " | ".join("sha256 `%s…`" % s.get("design_py_sha256") if s else "" for s in S) + " |")
lines.append("| Parts and nets in the schematic netlist | " + " | ".join("%s parts, %s nets" % (s.get("netlist_components"), s.get("netlist_nets")) if s else "" for s in S) + " |")
def grouped(d):
    """{"step: first key": reason} -> "key, key: reason; ..." with each reason written once."""
    by = {}
    for k, v in (d or {}).items():
        by.setdefault(v, []).append(k.split(": ")[1])
    return ("; ".join("%s: %s" % (", ".join(ks), v) for v, ks in by.items()) or "none").replace("|", "\\|")


lines.append("| Checks that did not run (first key of each block in `summary.json`) | " + " | ".join(grouped(s.get("not_run")) if s else "all" for s in S) + " |")
lines.append("| Rows that do not apply | " + " | ".join(grouped(s.get("not_applicable")) if s else "" for s in S) + " |")
lines.append("| Time for all steps | " + " | ".join("%s s" % s.get("seconds_all_steps") if s else "" for s in S) + " |")
lines.append("")
worse, better_n, notrun = [], 0, []
head = "| Check | " + " | ".join(names) + " | %s against %s |" % (third_name, second)
for row in ROWS:
    if row[0] is SECTION:
        lines += ["", "## " + row[1], "", head, "|---|" + "---|" * (len(names) + 1)]
        continue
    label, key, better, detail, unit = row
    vals = [value(s, key) for s in S]
    v = verdict(vals[1], vals[2], better)
    if "worse" in v:
        worse.append(label)
    elif v == "better":
        better_n += 1
    elif v == "NOT RUN":
        notrun.append(label)
    lines.append("| %s | %s | %s |" % (label, " | ".join(cell(s, key, detail, unit) for s in S), v))
lines += ["", "## Rows where %s is worse than %s" % (third_name, second), ""]
lines += ["- " + w for w in worse] or ["None."]
if notrun:
    lines += ["", "## Rows with a check that did not run", ""] + ["- " + w for w in notrun]
lines += ["", "%d rows better than %s, %d worse, %d with a check that did not run." % (better_n, second, len(worse), len(notrun)), ""]
open(out_path, "w").write("\n".join(lines))
print("wrote", os.path.relpath(out_path, HERE), "|", len([r for r in ROWS if r[0] is not SECTION]), "rows |", better_n, "better,", len(worse), "worse,", len(notrun), "not run")
for w in worse:
    print("   worse:", w)
