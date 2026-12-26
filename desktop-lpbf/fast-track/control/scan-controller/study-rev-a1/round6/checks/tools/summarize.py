#!/usr/bin/env python3
"""Collect one board's check results (run_checks.sh) into <results dir>: raw/ and a flat summary.json.

    summarize.py <label> <scratch dir of the run> <results dir> <seconds the steps took> <study folder>

summary.json has one key per number in the comparison table (make_table.py names the rows). Each block of keys
comes from one step's raw JSON. If the step failed or its JSON cannot be read, every key of the block is set to
"NOT RUN: <reason>", so a missing check can never read as a pass. A block that has nothing to judge on this board
(no out/jlc/ files in the source folder, say) is set to "N/A: <reason>" instead. Scratch paths are taken out of
everything copied.
"""
import collections
import json
import os
import re
import shutil
import sys

label, W, RES, seconds, ST = sys.argv[1:6]
O = f"{W}/out"


def repo_root(start):
    """The checkout's top folder (the one with .git), so that paths in the results read from there."""
    d = os.path.abspath(start)
    while d != os.path.dirname(d):
        if os.path.exists(os.path.join(d, ".git")):
            return d
        d = os.path.dirname(d)
    return os.path.abspath(os.path.join(start, *[".."] * 5))


REPO = repo_root(ST)
S = {"label": label}
not_run = {}
not_applicable = {}

timings = {}
if os.path.exists(f"{W}/timings.tsv"):
    for line in open(f"{W}/timings.tsv"):
        n, rc, s = line.rstrip("\n").split("\t")
        timings[n] = (int(rc), float(s))


def J(name):
    return json.load(open(f"{O}/{name}"))


def why(step, exc):
    """A short reason: the step's exit code and the last line of its log, else the error raised here."""
    rc = timings.get(step, (None, None))[0]
    if rc is None:
        return "step %s was not run (ONLY or SKIP)" % step
    if rc != 0:
        last = ""
        try:
            lines = [l.strip() for l in open(f"{W}/log/{step}.log", errors="replace") if l.strip() and "Debug: Adding duplicate image handler" not in l]
            last = lines[-1][:300] if lines else ""
        except OSError:
            pass
        return "step %s failed (exit %d): %s" % (step, rc, last)
    return "step %s ran but its result could not be read: %s" % (step, str(exc)[:200])


class NotApplicable(Exception):
    """The check has nothing to judge on this board; the message is the reason shown ("N/A: ...")."""


class CannotRun(Exception):
    """The check could not run although its step did; the message is the reason shown ("NOT RUN: ...")."""


def block(step, keys):
    """Decorator: run fn() -> dict; on any error set every key of the block to NOT RUN (or N/A)."""
    def deco(fn):
        try:
            if timings.get(step, (1, 0))[0] != 0:
                raise RuntimeError("step did not finish")
            got = fn()
            missing = [k for k in keys if k not in got]
            if missing:
                raise KeyError("keys not produced: %s" % missing)
            S.update(got)
        except NotApplicable as e:
            not_applicable["%s: %s" % (step, keys[0])] = str(e)
            for k in keys:
                S[k] = "N/A: " + str(e)
        except Exception as e:  # noqa: BLE001
            reason = str(e) if isinstance(e, CannotRun) else why(step, e)
            not_run["%s: %s" % (step, keys[0])] = reason
            for k in keys:
                S[k] = "NOT RUN: " + reason
        return fn
    return deco


def strip(text):
    """Scratch and checkout paths out of a result. Some of the reviews' scripts write a path without its leading
    slash (assembly_checks.py: "tmp/..."), so both spellings are taken out."""
    root = os.path.dirname(W)
    for a, b in ((W + "/proj/scan-controller.kicad_pcb", "<board>"), (W + "/out/board.json", "<board dump>"), (W, "<scratch>"),
                 (W.lstrip("/"), "<scratch>"), (REPO + "/", ""), (REPO, ""), (REPO.lstrip("/") + "/", ""), (REPO.lstrip("/"), "")):
        text = text.replace(a, b)
    text = re.sub(r"/?" + re.escape(root.lstrip("/")) + r"(/[A-Za-z0-9_.\-]+)*", "<scratch>", text)
    text = re.sub(r"/tmp/[A-Za-z0-9_.\-]+(/[A-Za-z0-9_.\-]+)*", "<scratch>", text)
    text = re.sub(r"(?<![A-Za-z0-9_/.\-])tmp/[A-Za-z0-9_.\-]+(/[A-Za-z0-9_.\-]+)+", "<scratch>", text)
    return re.sub(r"/?home/runner/[A-Za-z0-9_.\-/]+", "<path>", text)


# ---------------------------------------------------------------------------------------------------------------
@block("prep", ["board_sha256", "rule_file", "netlist_components", "netlist_nets"])
def _():
    d = J("inputs.json")
    return {"board_file": d["board"], "board_sha256": d["board_sha256"][:16], "rule_file": d["rule_file"],
            "rule_file_is_the_boards_own": d["rule_file_is_the_boards_own"],
            "boards_own_project_file_differs_from_the_sources": d["boards_own_project_file_differs_from_the_sources"],
            "design_py_sha256": d["design_py_sha256"][:16], "schematic_sha256": d["schematic_sha256"],
            "netlist_components": d["netlist_components"], "netlist_nets": d["netlist_nets"]}


@block("drc", ["drc_errors", "drc_unconnected", "drc_parity", "drc_warnings", "drc_warnings_by_type", "drc_errors_by_type"])
def _():
    d = J("drc.json")
    c = collections.Counter((v["severity"], v["type"]) for v in d.get("violations", []))
    err = {t: n for (s, t), n in sorted(c.items()) if s == "error"}
    warn = {t: n for (s, t), n in sorted(c.items()) if s != "error"}
    return {"drc_errors": sum(err.values()), "drc_errors_by_type": err, "drc_unconnected": len(d.get("unconnected_items", [])),
            "drc_parity": len(d.get("schematic_parity", [])), "drc_parity_items": [p["description"][:160] for p in d.get("schematic_parity", [])][:40],
            "drc_warnings": sum(warn.values()), "drc_warnings_by_type": warn, "drc_kicad_version": d.get("kicad_version")}


@block("gerber_netlist", ["gerber_nets", "gerber_pins", "gerber_vector_shorts", "gerber_vector_opens", "gerber_vector_other_faults"])
def _():
    g = J("gerber_netlist.json")
    other = {k: len(g[k]) for k in ("schematic_pins_missing_on_board", "board_net_disagrees_with_copper", "plated_holes_touching_no_copper") if g.get(k)}
    return {"gerber_nets": g["schematic_nets"], "gerber_pins": g["schematic_pins"], "gerber_copper_groups": g["copper_groups_with_pads"],
            "gerber_vector_shorts": len(g["shorts"]), "gerber_vector_opens": len(g["opens"]),
            "gerber_vector_other_faults": sum(other.values()), "gerber_vector_other_faults_by_kind": other}


@block("raster_netlist", ["gerber_raster_shorts", "gerber_raster_opens", "gerber_raster_other_faults"])
def _():
    r = J("raster_netlist.json")
    n = lambda v: len(v) if isinstance(v, list) else int(v)
    other = {k: n(r[k]) for k in ("schematic_pins_not_found", "pads_with_no_copper_pixel") if r.get(k)}
    return {"gerber_raster_um_per_pixel": r["um_per_pixel"], "gerber_raster_nets": r["schematic_nets"], "gerber_raster_pins": r["schematic_pins"],
            "gerber_raster_shorts": n(r["shorts"]), "gerber_raster_opens": n(r["opens"]),
            "gerber_raster_other_faults": sum(other.values()), "gerber_raster_other_faults_by_kind": other}


def order_keys(which):
    return ["order_%s_%s" % (which, k) for k in ("passed", "fail_not_overridden", "fail_overridden", "warn", "pass", "overrides_used")]


def order_block(which):
    g = J("order_gate.json")
    r = g[which]
    if not r.get("ran"):
        raise (NotApplicable if r.get("not_applicable") else CannotRun)(r.get("why", "the gate left no record"))
    p = "order_%s_" % which
    return {p + "passed": r["passed"], p + "fail_not_overridden": len(r["fail_not_overridden"]), p + "fail_not_overridden_list": r["fail_not_overridden"],
            p + "fail_overridden": len(r["fail"]) - len(r["fail_not_overridden"]), p + "fail_list": r["fail"], p + "fail_summaries": r["fail_summaries"],
            p + "warn": len(r["warn"]), p + "warn_list": r["warn"], p + "pass": len(r["pass"]), p + "pass_list": r["pass"],
            p + "overrides_used": ["%s (count %s, at most %s)" % (o["check"], o["count_now"], o["max_count"]) for o in r["overrides_used"]],
            p + "refused_with_the_source_folders_own_overrides": r["refused_with_the_source_folders_own_overrides"],
            p + "rows_that_do_not_land": ["%s (%s: file %s, JLC's footprint needs %s; off by %s mm)" % (
                x["part"], x["kind"], x["cpl_rotation"], x["jlc_rotation_needed"], x["position_error_mm"]) for x in r["placement_rows_that_do_not_land"]],
            p + "checks": {k: "%s (%s)" % (v["state"], v["count"]) for k, v in r["checks"].items()},
            p + "counts": {k: v["count"] for k, v in r["checks"].items()},
            p + "from": r.get("from", "export.py check in scratch, on the source folder's out/jlc/ files"),
            p + "record_written_utc": r.get("written_utc")}


@block("order_gate", order_keys("filed"))
def _():
    return order_block("filed")


@block("order_gate", order_keys("fresh"))
def _():
    return order_block("fresh")


@block("order_gate", ["order_gate_patches", "order_gate_own_order_files"])
def _():
    g = J("order_gate.json")
    out = {"order_gate_patches": g["patches_applied_to_the_scratch_copy"],
           "order_gate_own_order_files": g["own_order_files"],
           "order_gate_overrides_in_the_source_folder": g["overrides_in_the_source_folder"],
           "order_files_in_the_source_folders_out_jlc": g["order_files_in_the_source_folders_out_jlc"]}
    d = g.get("fresh_against_filed")
    if d:
        out["order_files_fresh_against_filed"] = {"placement_rows_that_differ": d["placement_rows_that_differ"],
                                                  "placement_rows_only_filed": d["placement_rows_only_filed"],
                                                  "placement_rows_only_fresh": d["placement_rows_only_fresh"],
                                                  "bom_parts_that_differ": sorted(d["bom_parts_that_differ"]),
                                                  "bom_parts_only_filed": d["bom_parts_only_filed"], "bom_parts_only_fresh": d["bom_parts_only_fresh"]}
    return out


@block("order_gate", ["silk_on_pads_assembly_checks"])
def _():
    g = J("order_gate.json")
    r = g["fresh"] if g["fresh"].get("ran") else g["filed"]
    if not r.get("ran"):
        raise CannotRun(g["fresh"].get("why", "the order gate has no record for this board"))
    return {"silk_on_pads_assembly_checks": r["checks"]["silk_on_pads"]["count"]}


@block("order_gate", ["order_zip_differing_lines"])
def _():
    """The order's Gerber zip against a fresh plot of this board (review/layout/scripts/zip_vs_fresh_plot.sh)."""
    g = J("order_gate.json")
    if not os.path.exists(f"{O}/order_zip_vs_fresh_plot.json"):
        fr = g["fresh"]
        if g.get("order_zip_present"):
            raise CannotRun("zip_vs_fresh_plot.sh left no result: see the order_gate step's log")
        if not fr.get("ran"):
            raise CannotRun(fr.get("why", "no order files for this board"))
        raise NotApplicable("the gate refused the export, so no Gerber zip was written" if not fr.get("passed") else "no Gerber zip beside the order record")
    z = J("order_zip_vs_fresh_plot.json")
    both = [r for r in z["files"] if "differing_lines" in r]
    # export.py also zips a drawing of each drill file (--generate-map); zip_vs_fresh_plot.sh does not plot those, and
    # counts one "line" for each. They are named here and left out of the count; a layer the zip lacks is counted.
    not_plotted = [r["file"] for r in z["files"] if r.get("in_fresh_plot") is False]
    return {"order_zip_differing_lines": sum(r["differing_lines"] for r in both) + len(z["only_in_fresh_plot"]),
            "order_zip_files_compared": len(both), "order_zip_files_in_zip": z["files_in_zip"],
            "order_zip_files_the_zip_lacks": z["only_in_fresh_plot"], "order_zip_files_not_plotted_by_the_test": not_plotted,
            "order_zip_files_that_differ": [r["file"] for r in both if r["differing_lines"]],
            "order_zip_sha256": z["zip_sha256"][:16], "order_zip_board_sha256": z["board_sha256"][:16]}


PG = ["placement_exit", "placement_fail_must", "placement_fail_should", "placement_fail_later", "placement_errors",
      "placement_baseline_exit", "placement_baseline_raised"]


@block("placement_gate", PG)
def _():
    d, b = J("placement_gate.json"), json.load(open(f"{W}/placement_gate_baseline_full.json"))
    lev = collections.Counter(r["level"] for r in d["results"] if r["status"] == "FAIL")
    raised = [r for r in b["results"] if r.get("level_rated")]
    gating = [r for r in d["results"] if (r["status"] == "FAIL" and r["level"] in d["fail_on"]) or r["status"] == "ERROR"]
    return {"placement_exit": int(open(f"{W}/placement_gate.rc").read()), "placement_gate": d["gate"], "placement_checks": len(d["results"]),
            "placement_fail_must": lev.get("must", 0), "placement_fail_should": lev.get("should", 0), "placement_fail_later": lev.get("later", 0),
            "placement_errors": sum(1 for r in d["results"] if r["status"] == "ERROR"),
            "placement_skipped": sum(1 for r in d["results"] if r["status"] == "SKIP"),
            "placement_failing_gate_checks": [{"id": r["id"], "level": r["level"], "status": r["status"], "text": r["text"][:200]} for r in gating][:40],
            "placement_baseline_exit": int(open(f"{W}/placement_gate_baseline.rc").read()), "placement_baseline_gate": b["gate"],
            "placement_baseline_raised": len(raised),
            "placement_baseline_raised_list": [{"id": r["id"], "rated": r["level_rated"], "baseline_ratio": r.get("baseline_ratio"),
                                                "ratio": r["ratio"], "text": r["text"][:240]} for r in raised][:60]}


ISO = ["iso_copper_in_bands_outside_pads_count", "iso_overlap_through_board_mm2", "iso_smallest_gap_tracks_vias_pours_mm", "iso_gaps_tracks_vias_pours_mm", "iso_gaps_gerber_copper_mm",
       "iso_bridging_parts_under_3_5_mm", "iso_bridging_parts", "iso_copper_in_bands_outside_pads", "iso_close_spots_under_3_49_mm",
       "iso_nets_in_two_domains", "iso_chassis_parts", "iso_chassis_gaps_mm"]


@block("isolation", ISO)
def _():
    t, c, g = J("through_board.json")["board"], J("creepage.json")["board"], J("copper_checks.json")
    pairs = {p["pair"]: p for p in t["pairs"]}
    bridging = [r for r in c["parts_bridging_two_domains"] if "CHASSIS" not in r["domains"]]
    chassis = [r for r in c["parts_bridging_two_domains"] if "CHASSIS" in r["domains"]]
    in_band = [r for r in t["tracks_vias_pours_inside_a_barrier_band"] if r["of_it_outside_any_pad_mm2"] > 1e-3]
    close = t["every_close_spot_under_3.49_mm_without_pads"]
    gg = {"%s | %s" % (r["a"], r["b"]): r for r in g["domain_gaps_mm"]}
    # pieces of one net on one layer in one band are one run (a track is several segments); its gap is the smallest
    # close spot that ends on it
    grouped = collections.defaultdict(list)
    for r in in_band:
        grouped[(r["net"], r["what"], r["band"].split(" (")[0])].append(r)
    runs = []
    for (net, what, band), rs in sorted(grouped.items()):
        x0, y0 = min(r["box"][0] for r in rs), min(r["box"][1] for r in rs)
        x1, y1 = max(r["box"][2] for r in rs), max(r["box"][3] for r in rs)
        inside = lambda p: x0 - 0.3 <= p[0] <= x1 + 0.3 and y0 - 0.3 <= p[1] <= y1 + 0.3
        gaps = [q["gap_mm"] for q in close if inside(q["at"]) or inside(q["other_at"])]
        runs.append("%s %s, x %.1f to %.1f: %.2f mm into the band (%s), %.2f mm2 outside pads, %s" % (
            net, what, x0, x1, max(r["reaches_into_band_mm"] for r in rs), band, sum(r["of_it_outside_any_pad_mm2"] for r in rs),
            ("%.2f mm from the other domain's tracks, vias and pours" % min(gaps)) if gaps else "no other-domain copper within 3.49 mm"))
    return {"iso_overlap_through_board_mm2": round(sum(p["tracks_vias_pours_overlap_seen_from_above_mm2"] for p in pairs.values()), 4),
            "iso_smallest_gap_tracks_vias_pours_mm": min(p["tracks_vias_pours_gap_seen_from_above_mm"] for p in pairs.values()),
            "iso_gaps_tracks_vias_pours_mm": {k: p["tracks_vias_pours_gap_seen_from_above_mm"] for k, p in pairs.items()},
            "iso_gaps_pad_to_pad_mm": {k: [p["nearest_pad_to_pad_mm"], p["nearest_pads"]] for k, p in pairs.items()},
            "iso_gaps_gerber_copper_mm": {k: r["any_layer_to_any_layer"] for k, r in gg.items() if "CHASSIS" not in k},
            "iso_gaps_gerber_copper_at": {k: r.get("nearest_pad") for k, r in gg.items() if "CHASSIS" not in k},
            "iso_chassis_gaps_mm": {k: r["any_layer_to_any_layer"] for k, r in gg.items() if "CHASSIS" in k},
            "iso_bridging_parts": {r["ref"]: r["smallest_pad_gap_mm"] for r in bridging},
            "iso_bridging_parts_not_fitted": [r["ref"] for r in bridging if not r["fitted"]],
            "iso_bridging_parts_under_3_5_mm": {r["ref"]: r["smallest_pad_gap_mm"] for r in bridging if r["smallest_pad_gap_mm"] < 3.5},
            "iso_chassis_parts": {r["ref"]: r["smallest_pad_gap_mm"] for r in chassis},
            "iso_copper_in_bands_outside_pads": runs, "iso_copper_in_bands_outside_pads_count": len(runs),
            "iso_close_spots_under_3_49_mm": len(close),
            "iso_closest_spot_without_pads": ("%s mm: %s to %s (%s)" % (close[0]["gap_mm"], close[0]["one"], close[0]["other"], close[0]["domains"])) if close else None,
            "iso_close_spots_by_other": dict(collections.Counter("%s | %s" % (r["one"].split(" on ")[0], r["other"].split(" on ")[0]) for r in close)),
            "iso_nets_in_two_domains": len(c["nets_with_pads_in_two_regions"]),
            "iso_gerber_copper_in_bands_or_two_domains": len(g["copper_in_barrier_bands_or_two_domains"]),
            "copper_spacing_min_mm": min(v["min_mm"] for v in g["different_net_spacing"].values() if v["min_mm"] is not None),
            "copper_ring_min_mm": min(g["annular_ring_min"].values()), "copper_hole_to_hole_min_mm": g["hole_to_hole"]["min_mm"],
            "copper_hole_to_other_net_min_mm": g["hole_wall_to_other_net_copper"]["min_mm"],
            "copper_to_edge_min_mm": min(g["copper_to_board_edge_mm"].values()),
            "copper_share_pct": {l: v["copper_pct"] for l, v in g["copper_share"].items()}}


BS = ["buck_sim_ripple_L1_mV", "buck_sim_ripple_L1_with_edges_mV", "buck_sim_ripple_PS1_mV", "buck_sim_ripple_PS2_mV", "buck_sim_ripple_VSYS_mV",
      "buck_sim_stable", "buck_sim_f_kHz"]


@block("buck_sim", BS)
def _():
    d = J("sim_buck.json")
    r = d["cases"]["as routed"]
    s = r["switching"]
    allc = {k: v.get("switching", {}) for k, v in d["cases"].items()}
    return {"buck_sim_ripple_L1_mV": round(r["L1.2"]["pp_20MHz_mV"], 1), "buck_sim_ripple_L1_with_edges_mV": round(r["L1.2"]["pp_mV"], 0),
            "buck_sim_ripple_PS1_mV": round(r["PS1.2"]["pp_20MHz_mV"], 1), "buck_sim_ripple_PS2_mV": round(r["PS2.2"]["pp_20MHz_mV"], 1),
            "buck_sim_ripple_VSYS_mV": round(r["VSYS"]["pp_20MHz_mV"], 1), "buck_sim_f_kHz": round(s["f_kHz"], 0),
            "buck_sim_jitter_pct": round(s["jitter_pct"], 2), "buck_sim_short_long_periods": [s["short_periods"], s["long_periods"]],
            "buck_sim_stable": bool(s["short_periods"] == 0 and s["long_periods"] == 0 and s["jitter_pct"] < 1.0),
            "buck_sim_all_cases_stable": all(v.get("short_periods") == 0 and v.get("long_periods") == 0 and v.get("jitter_pct", 9) < 1.0 for v in allc.values()),
            "buck_sim_ripple_L1_ideal_mV": round(d["cases"]["ideal: +5V as one node"]["L1.2"]["pp_20MHz_mV"], 1),
            "buck_sim_copper": {k: {q: round(x, 3) for q, x in v.items()} for k, v in d["copper"].items()}}


BR = ["rail_L1_to_C4_mm", "rail_L1_to_C5_mm", "rail_first_capacitor", "buck_model_ripple_L1_mV", "buck_model_ripple_PS1_mV",
      "buck_model_ripple_PS2_mV", "buck_model_ripple_VSYS_mV", "buck_model_f_kHz", "buck_model_jitter_pct"]


@block("buck_rail", BR)
def _():
    rows = J("rail_5V.json")["rows"]
    by = {r["pad"]: r for r in rows}
    caps = [r for r in rows if re.fullmatch(r"C\d+\.\d+", r["pad"]) and r["path_mm"] is not None and "nF" not in r["value"] and "pF" not in r["value"]]
    first = min(caps, key=lambda r: r["path_mm"])
    m = J("buck_rail_model.json")
    r, t = m["cases"]["routed"], m["cases"]["with_the_reviews_typed_lengths"]
    return {"rail_L1_to_C4_mm": by["C4.1"]["path_mm"], "rail_L1_to_C5_mm": by["C5.1"]["path_mm"],
            "rail_L1_to_D3_mm": by.get("D3.2", {}).get("path_mm"), "rail_L1_to_PS1_mm": by.get("PS1.2", {}).get("path_mm"),
            "rail_L1_to_PS2_mm": by.get("PS2.2", {}).get("path_mm"),
            "rail_first_capacitor": "%s (%s) at %s mm" % (first["pad"].split(".")[0], first["value"], first["path_mm"]),
            "rail_layer_changes_to_C4": by["C4.1"]["layer_changes"],
            "buck_model_topology": m["topology"], "buck_model_chain_holds": m.get("chain_holds"),
            "buck_model_ripple_L1_mV": r["vo1"]["ripple_pp_mV"], "buck_model_ripple_PS2_mV": r["n33"]["ripple_pp_mV"],
            "buck_model_ripple_PS1_mV": r["n18"]["ripple_pp_mV"], "buck_model_ripple_VSYS_mV": r["vsys"]["ripple_pp_mV"],
            "buck_model_f_kHz": r["f_sw_kHz"], "buck_model_jitter_pct": r["period_jitter_pct"],
            "buck_model_segments_mm_outer_inner": r["segments_mm_outer_inner"],
            "buck_model_ripple_L1_with_the_reviews_typed_lengths_mV": t["vo1"]["ripple_pp_mV"]}


SI = ["xtalk_worst_pct_of_limit", "xtalk_worst_pair", "xtalk_pairs", "ring_worst_overshoot_default_drive_V", "ring_worst_overshoot_strongest_drive_V",
      "ring_any_net_recrosses_threshold", "barrier_copper_in_bands_not_pads", "rs422_largest_skew_ps"]


@block("si", SI)
def _():
    x, s = J("crosstalk_compare.json"), J("si_compare.json")
    b = x["boards"]["board"]
    w = b["worst_pairs"][0]
    ring, rs = s["ringing"]["board"], s["rs422_pairs"]["board"]
    bar = s["barrier"]["board"]
    wd = max(ring, key=lambda k: ring[k]["default_drive_overshoot_V"])
    ws = max(ring, key=lambda k: ring[k]["worst_overshoot_V"])
    return {"xtalk_worst_pct_of_limit": round(100 * w["share_of_limit"], 1), "xtalk_worst_pair": "%s onto %s" % (w["aggressor"], w["victim"]),
            "xtalk_pairs": b["pairs"], "xtalk_tracks_read": b["tracks_read"], "xtalk_vias_read": b["vias_read"],
            "xtalk_next_worst": ["%s onto %s %.1f %%" % (p["aggressor"], p["victim"], 100 * p["share_of_limit"]) for p in b["worst_pairs"][1:4]],
            "xtalk_largest_difference_from_committed_rev_A_pct_of_limit": round(100 * x["rerun_of_first_board_against_committed"]["largest_difference_in_share_of_limit"], 2),
            "xtalk_same_pairs_as_committed_rev_A": x["rerun_of_first_board_against_committed"]["same_pairs"],
            "ring_worst_overshoot_default_drive_V": ring[wd]["default_drive_overshoot_V"], "ring_worst_net_default_drive": wd,
            "ring_worst_overshoot_strongest_drive_V": ring[ws]["worst_overshoot_V"], "ring_worst_net_strongest_drive": ws,
            "ring_any_net_recrosses_threshold": any(v["recrosses_VIH"] for v in ring.values()),
            "ring_longest_line_mm": max(v["length_mm"] for v in ring.values()),
            "ring_lines": {k: {"length_mm": v["length_mm"], "default_V": v["default_drive_overshoot_V"], "strongest_V": v["worst_overshoot_V"]} for k, v in ring.items()},
            "barrier_values": bar["values"], "barrier_copper_in_bands_not_pads": len(bar["copper_in_barrier_bands_other_than_pads"]),
            "barrier_copper_in_bands_not_pads_list": bar["copper_in_barrier_bands_other_than_pads"],
            "barrier_nets_in_two_domains": len(bar["nets_in_two_domains"]),
            "rs422_largest_skew_ps": max(v["skew_ps"] for v in rs.values()),
            "rs422_longest_leg_mm": max(max(v["legs_mm"].values()) for v in rs.values()),
            "rs422_gives_committed_rev_A_skews": s["rerun_of_first_board_gives_committed_skews"]}


TH = ["thermal_hottest_typ_25C", "thermal_hottest_typ_44C", "thermal_hottest_any_case_C", "thermal_cases", "thermal_smallest_part_margin_K"]


@block("thermal", TH)
def _():
    t = J("thermal_compare.json")
    b = t["boards"]["board"]
    cases = b["cases"]
    inp = J("thermal_inputs.json")

    def pick(amb):
        ks = [k for k in cases if "1590D_shelf" in k and "typ" in k.lower() and k.endswith(amb)]
        if len(ks) != 1:
            raise KeyError("no single typical-load shelf case at %s among %s" % (amb, list(cases)[:6]))
        return cases[ks[0]], ks[0]
    c25, k25 = pick("25C")
    c44, k44 = pick("44C")
    return {"thermal_hottest_typ_25C": c25, "thermal_hottest_typ_44C": c44, "thermal_case_names": [k25, k44],
            "thermal_hottest_any_case_C": b["hottest_board_C"], "thermal_hottest_case": b["hottest_case"],
            "thermal_cases": len(cases), "thermal_smallest_part_margin_K": b["smallest_part_margin"]["margin_K"],
            "thermal_smallest_margin_part": "%s in %s" % (b["smallest_part_margin"]["part"], b["smallest_part_margin"]["case"]),
            "thermal_largest_difference_from_committed_rev_A_C": t["rerun_of_first_board_against_committed_max_difference_C"],
            "thermal_cases_C": {k: v["board_max_C"] for k, v in inp["cases"].items()},
            "thermal_placement_source": inp.get("placement"), "thermal_copper_source": inp.get("copper"), "thermal_power_W": inp.get("power")}


VI = ["via_count", "via_holes_in_or_touching_pad", "via_holes_under_0_10_mm", "via_holes_under_0_15_mm", "via_holes_under_0_20_mm",
      "via_hole_closest_mm", "via_holes_under_paste", "via_beside_other_net_pad_0_20", "via_beside_other_net_pad_0_30", "via_other_net_via_pairs_0_30",
      "via_between_pads", "via_between_pads_near_other_pad", "sharp_corners", "segments_on_top_of_another"]


@block("vias", VI)
def _():
    v = J("via_pad.json")
    u1 = [r for r in v["rows"] if r["pad"].startswith("U1.") and r["hole_to_pad"] == 0]       # U1's locked thermal vias, intended
    rows = [r for r in v["rows"] if not (r["pad"].startswith("U1.") and r["hole_to_pad"] == 0)]
    o = J("via_other_net.json")["b"]
    b = list(J("vias_between_pads.json").values())[0]
    near = [r for r in b if 0 <= r["ring_to_other_pad"] < 0.3]
    p = J("via_under_paste.json")["board"]
    c = J("sharp_corners.json")["board"]
    close = min(rows, key=lambda r: r["hole_to_pad"])
    return {"via_count": v["vias"], "via_holes_in_U1_thermal_pad": len(u1),
            "via_holes_in_or_touching_pad": sum(1 for r in rows if r["hole_to_pad"] <= 0),
            "via_holes_under_0_10_mm": sum(1 for r in rows if r["hole_to_pad"] < 0.0999),
            "via_holes_under_0_15_mm": sum(1 for r in rows if r["hole_to_pad"] < 0.1499),
            "via_holes_under_0_20_mm": sum(1 for r in rows if r["hole_to_pad"] < 0.1999),
            "via_hole_closest_mm": round(close["hole_to_pad"], 3), "via_hole_closest_pad": close["pad"],
            "via_holes_under_paste": p["holes_under_paste"], "via_holes_under_paste_by_part": p["holes_under_paste_by_part"],
            "via_beside_other_net_pad_0_20": sum(1 for q in o["pairs"] if q["ring_to_pad_mm"] <= 0.2005),
            "via_beside_other_net_pad_0_30": o["via_pad_pairs"], "via_beside_other_net_pad_by_distance": o["by_distance"],
            "via_other_net_via_pairs_0_30": o["via_via_pairs"],
            "via_between_pads": len(b), "via_between_pads_near_other_pad": len(near), "via_between_pads_near_other_pad_parts": sorted(r["ref"] for r in near),
            "sharp_corners": c["sharp_corners"], "sharp_corners_per_layer": c["per_layer"], "segments_on_top_of_another": c["segments_on_top_of_another"],
            "sharp_branches": c.get("branches_under_89_degrees")}


JL = ["jlc_rows_under_limit", "jlc_rows_under_recommended", "jlc_rule_hits_copper_drill", "jlc_vias_within_0_35_of_pad_opening", "track_angle_kicad_hits"]


@block("jlc", JL)
def _():
    t = J("jlc_table.json")["boards"]["board"]
    bad = sorted(k for k, r in t.items() if isinstance(r, dict) and r.get("meets_limit") is False)
    rec = sorted(k for k, r in t.items() if isinstance(r, dict) and r.get("meets_recommended") is False)
    k = J("jlc_drc.json")["boards"]["board"]["by_rule"]
    cu = {n: v["count"] for n, v in k.items() if "JLC" in n and "silk" not in n.lower() and "text" not in n.lower()}
    si = {n.split(" | ")[0]: v["count"] for n, v in k.items() if "JLC" in n and ("silk" in n.lower() or "text" in n.lower())}
    a = J("track_angle_kicad.json")["boards"]["board"]["by_rule"]
    ang = sum(v["count"] for n, v in a.items() if n.startswith("track_angle"))
    smallest = {r: t[r]["measured_mm"] for r in t if isinstance(t[r], dict) and "measured_mm" in t[r]}
    return {"jlc_rows_under_limit": len(bad), "jlc_rows_under_limit_list": bad, "jlc_rows_under_recommended": len(rec),
            "jlc_rows_under_recommended_list": rec, "jlc_rows_measured": sum(1 for r in t.values() if isinstance(r, dict) and "meets_limit" in r),
            "jlc_smallest_mm": smallest, "jlc_rule_hits_copper_drill": sum(cu.values()), "jlc_rule_hits_copper_drill_by_rule": cu,
            "jlc_rule_hits_silkscreen_capped_at_199": si,
            "jlc_vias_within_0_35_of_pad_opening": t["plugged_vias_note"]["vias_closer_than_0.35_mm_to_a_front_pad_opening"],
            "track_angle_kicad_hits": ang}


@block("refill", ["refill_changed", "refill_zone_layers", "refill_largest_area_change_mm2"])
def _():
    # "changed" is refill_check.py's own count: any vertex of a pour differs after a refill. KiCad's filler does not
    # give the same vertices every time (round 2: 1 pour in three runs, 2 in a fourth, areas equal to 0.0001 mm2), so
    # the number that is compared between boards is the change in area.
    r = J("refill_check.json")
    moved = [abs(c["area_after"] - c["area_before"]) for c in r["largest_changes"]]
    return {"refill_changed": r["changed"], "refill_zone_layers": r["zone_layers"], "refill_area_before_mm2": r["area_before_mm2"],
            "refill_area_after_mm2": r["area_after_mm2"], "refill_largest_area_change_mm2": round(max(moved, default=0.0), 4),
            "refill_pours_whose_area_changes": sum(1 for m in moved if m >= 1e-4),
            "refill_total_area_change_mm2": round(abs(r["area_after_mm2"] - r["area_before_mm2"]), 4)}


MH = ["mh_track_min_mm", "mh_via_min_mm", "mh_pour_min_mm", "mh_pad_min_mm", "mh_tracks_vias_under_0_5_mm", "mh_pour_layers_under_0_5_mm",
      "mh_per_hole", "mh_under_7_mm_washer", "mh_review_script_smallest_gap_mm"]


@block("mounting_holes", MH)
def _():
    m, d = J("mounting_holes.json"), J("mh_distance.json")
    sm = d["smallest"]
    val = lambda k: sm[k]["gap_mm"] if sm[k] else None
    where = lambda k: ("%s %s %s" % (sm[k]["hole"], sm[k]["layer"], sm[k]["net"])) if sm[k] else "none within 3 mm"
    per = {}
    for h in d["holes"]:
        row = {}
        for kind in ("track", "via", "pour"):
            vals = [(v[kind]["gap_mm"], l, v[kind].get("net")) for l, v in h["layers"].items() if v[kind]["gap_mm"] is not None]
            row[kind] = ("%.3f (%s, %s)" % min(vals)) if vals else "none within 3 mm"
            row[kind + "_per_layer"] = {l: v[kind]["gap_mm"] for l, v in h["layers"].items()}
        per[h["ref"]] = row
    under = {h["ref"]: {k: len(v) for k, v in h["under_hardware"].items() if v} for h in m["holes"]}
    washer = sum(len(h["under_hardware"].get("standard washer, 7 mm", [])) for h in m["holes"])
    n = d["items_closer_than_limit"]
    return {"mh_track_min_mm": val("track"), "mh_track_min_at": where("track"), "mh_via_min_mm": val("via"), "mh_via_min_at": where("via"),
            "mh_pour_min_mm": val("pour"), "mh_pour_min_at": where("pour"), "mh_pad_min_mm": val("pad"), "mh_pad_min_at": where("pad"),
            "mh_tracks_vias_under_0_5_mm": n["track"] + n["via"] + n["pad"], "mh_pour_layers_under_0_5_mm": n["pour"],
            "mh_per_hole": {k: {q: v[q] for q in ("track", "via", "pour")} for k, v in per.items()},
            "mh_pour_per_hole_per_layer": {k: v["pour_per_layer"] for k, v in per.items()},
            "mh_track_per_hole_per_layer": {k: v["track_per_layer"] for k, v in per.items()},
            "mh_nets": {h["ref"]: h["net"] or "no net" for h in d["holes"]},
            "mh_under_7_mm_washer": washer, "mh_under_hardware": {k: v for k, v in under.items() if v},
            "mh_review_script_smallest_gap_mm": min(g["mm"] for h in m["holes"] for g in h["gap_to_other_copper"].values())}


SK = ["silk_texts", "silk_texts_under_1_0_mm", "silk_texts_under_0_15_mm_stroke", "silk_smallest_height_mm", "silk_smallest_stroke_mm",
      "silk_texts_box_overlaps_text", "silk_texts_strokes_touch_text", "silk_texts_cross_drawing", "silk_texts_clipped_by_mask_opening",
      "silk_texts_over_15_pct_clipped", "silk_strokes_clipped_by_mask_opening", "silk_items_clipped_total", "silk_overlap_kicad_hits",
      "silk_text_height_kicad_hits", "silk_text_stroke_kicad_hits", "silk_ref_texts_overlapping_test_repair", "silk_ref_texts_15_to_50_pct_removed_test_repair",
      "silk_ref_texts_over_half_removed_test_repair", "silk_ref_texts_under_another_body_test_repair", "silk_test_points_with_printed_name", "silk_labels"]


@block("silk", SK)
def _():
    s, t, k, r = J("silk_checks.json"), J("test_repair.json"), J("silk_overlap_kicad.json"), J("silk_text_drc.json")["boards"]["board"]["by_rule"]
    m, tt = s["mask_openings_against_silkscreen"], s["text_against_text"]
    hits = lambda key: sum(v["count"] for n, v in r.items() if n.startswith(key + " |"))
    return {"silk_texts": s["texts"], "silk_texts_by_kind": s["texts_by_kind"], "silk_strokes": s["strokes"],
            "silk_texts_under_1_0_mm": s["sizes"]["texts_under_min_height"], "silk_texts_under_0_15_mm_stroke": s["sizes"]["texts_under_min_stroke"],
            "silk_smallest_height_mm": s["sizes"]["smallest_height_mm"], "silk_smallest_stroke_mm": s["sizes"]["smallest_stroke_mm"],
            "silk_sizes": s["sizes"]["by_height_and_stroke"],
            "silk_texts_box_overlaps_text": tt["texts_whose_box_overlaps_another_texts_box"],
            "silk_texts_strokes_touch_text": tt["texts_whose_strokes_touch_another_texts_strokes"],
            "silk_ref_texts_box_overlaps_ref_text": tt["reference_texts_whose_box_overlaps_another_reference_texts"],
            "silk_ref_texts_strokes_touch_ref_text": tt["reference_texts_whose_strokes_touch_another_reference_texts"],
            "silk_texts_cross_drawing": s["text_against_drawings"]["texts_whose_strokes_cross_a_silkscreen_drawing"],
            "silk_text_drawing_pairs": s["text_against_drawings"]["text_and_drawing_pairs"],
            "silk_texts_clipped_by_mask_opening": m["texts_clipped_by_an_opening"], "silk_texts_over_15_pct_clipped": m["texts_with_more_than_15_pct_clipped"],
            "silk_texts_over_half_clipped": m["texts_with_more_than_half_clipped"],
            "silk_texts_within_0_15_of_opening": m["texts_within_clearance_of_an_opening"],
            "silk_strokes_clipped_by_mask_opening": m["strokes_clipped_by_an_opening"],
            "silk_strokes_within_0_15_of_opening": m["strokes_within_clearance_of_an_opening"],
            "silk_items_clipped_total": m["texts_clipped_by_an_opening"] + m["strokes_clipped_by_an_opening"],
            "silk_area_clipped_mm2": m["silkscreen_area_clipped_mm2"],
            "silk_overlap_kicad_hits": k["silk_overlap_hits"], "silk_overlap_kicad_by_kind": k["by_kind"],
            "silk_ref_texts_touching_kicad": k["reference_texts_touching_another_reference_text"],
            "silk_text_height_kicad_hits": hits("text_height"), "silk_text_stroke_kicad_hits": hits("text_thickness"),
            "silk_ref_texts_overlapping_test_repair": t["counts"]["overlapping_another_reference"],
            "silk_ref_texts_15_to_50_pct_removed_test_repair": t["counts"]["15_to_50_pct_removed"],
            "silk_ref_texts_over_half_removed_test_repair": t["counts"]["more_than_half_removed_near_pads"],
            "silk_ref_texts_under_another_body_test_repair": t["counts"]["under_another_parts_body"],
            "silk_labels": len(t["silkscreen_labels"]), "silk_test_points": len(t["test_points"]),
            "silk_test_points_with_printed_name": sum(bool(p["name_printed_nearby"]) for p in t["test_points"])}


@block("silk", ["silk_test_points_own_name_beside", "silk_test_points_other_label_beside"])
def _():
    """Test point names (tools/silk_checks.py): whether the label beside each test point is its own name. The count of
    test_repair.py above takes any label in a 4 by 3 mm window, whatever it says."""
    t = J("silk_checks.json")["test_points"]
    rows = t["rows"]
    lim = 2.0
    other = [r for r in rows if r["nearest_other_label_gap_mm"] is not None and r["nearest_other_label_gap_mm"] <= lim
             and (r["own_name_label_gap_mm"] is None or r["nearest_other_label_gap_mm"] < r["own_name_label_gap_mm"])]
    show = lambda r: "%s %s" % (r["ref"], r["net"])
    return {"silk_test_points_own_name_beside": sum(r["state"] == "named" for r in rows), "silk_test_points_measured": t["test_points"],
            "silk_test_points_by_state": t["by_state"],
            "silk_test_points_other_label_beside": len(other),
            "silk_test_points_other_label_beside_list": ["%s: \"%s\" at %.2f mm (its own name %s)" % (
                show(r), r["nearest_other_label"], r["nearest_other_label_gap_mm"],
                "nowhere" if r["own_name_label_gap_mm"] is None else "at %.2f mm" % r["own_name_label_gap_mm"]) for r in other],
            "silk_test_points_name_farther_than_2_mm": ["%s (%.1f mm)" % (show(r), r["own_name_label_gap_mm"]) for r in rows if r["state"].startswith("its name is farther")],
            "silk_test_points_label_nearer_to_another": ["%s (its label is nearer to %s)" % (show(r), r["its_label_is_nearest_to"]) for r in rows
                                                         if r.get("its_label_is_nearest_to") not in (None, r["ref"])],
            "silk_test_points_no_label_with_name": [show(r) for r in rows if r["state"] == "no label with its name"]}


@block("silk", ["silk_part_refs_far_from_own_part"])
def _():
    """Each part's printed reference against its own part (tools/silk_checks.py; test points apart)."""
    r = J("silk_checks.json")["references"]
    return {"silk_part_refs_far_from_own_part": r["farther_than_limit"],
            "silk_part_refs_far_and_nearer_to_another": r["farther_than_limit_and_nearer_to_another_part"],
            "silk_part_refs_printed": r["printed"], "silk_part_refs_not_printed": r["not_printed"],
            "silk_part_refs_largest_distance_mm": r["largest_distance_mm"],
            "silk_part_refs_far_list": ["%s %.1f mm (%s at %.1f mm)" % (q["ref"], q["to_own_part_mm"], q["nearest_other_part"], q["to_it_mm"])
                                        for q in r["farther_than_limit_rows"]]}


@block("silk", ["silk_clipped_kicad_hits", "silk_clipped_same_items_as_kicad"])
def _():
    """The clipped silkscreen of tools/silk_checks.py against KiCad's own list (drc.json, silk_over_copper), item by item:
    reference texts by name, the other items by count."""
    if timings.get("drc", (1, 0))[0] != 0:
        raise CannotRun("no KiCad list to compare with: " + why("drc", ""))
    m = J("silk_checks.json")["mask_openings_against_silkscreen"]
    v = [x["items"][0]["description"] for x in J("drc.json").get("violations", []) if x["type"] == "silk_over_copper"]
    k_ref = collections.Counter(d[len("Reference field of "):] for d in v if d.startswith("Reference field of "))
    k_other_text = [d for d in v if not d.startswith("Reference field of ") and ("field" in d.lower() or "text" in d.lower())]
    k_strokes = [d for d in v if not d.startswith("Reference field of ") and d not in k_other_text]
    mine = [r for r in m["texts"] if r["area_in_an_opening_mm2"] > 1e-5]
    m_ref = collections.Counter(r["of"] for r in mine if r["kind"] == "reference")
    m_other_text = [r for r in mine if r["kind"] != "reference"]
    only_k = sorted((k_ref - m_ref).elements()) + (["%d other texts" % (len(k_other_text) - len(m_other_text))] if len(k_other_text) > len(m_other_text) else []) \
        + (["%d outline strokes" % (len(k_strokes) - m["strokes_clipped_by_an_opening"])] if len(k_strokes) > m["strokes_clipped_by_an_opening"] else [])
    only_m = sorted((m_ref - k_ref).elements()) + (["%d other texts" % (len(m_other_text) - len(k_other_text))] if len(m_other_text) > len(k_other_text) else []) \
        + (["%d outline strokes" % (m["strokes_clipped_by_an_opening"] - len(k_strokes))] if m["strokes_clipped_by_an_opening"] > len(k_strokes) else [])
    capped = len(v) >= 199
    return {"silk_clipped_kicad_hits": len(v), "silk_clipped_kicad_list_is_capped_at_199": capped,
            "silk_clipped_kicad_by_kind": {"reference texts": sum(k_ref.values()), "other texts": len(k_other_text), "outline strokes": len(k_strokes)},
            "silk_clipped_same_items_as_kicad": (not only_k and not only_m) if not capped else "KiCad's list is capped at 199",
            "silk_clipped_only_in_kicads_list": only_k, "silk_clipped_only_in_this_check": only_m}


@block("courtyards", ["courtyard_overlaps", "courtyard_missing"])
def _():
    c = J("courtyards.json")
    return {"courtyard_overlaps": len(c["overlaps"]), "courtyard_missing": len(c["no_courtyard"]), "courtyard_overlap_list": c["overlaps"][:20]}


@block("cap_ratings", ["caps_fitted", "caps_under_2x_rating", "caps_no_rating_found", "caps_not_covered_by_stock_table"])
def _():
    c, p = J("cap_ratings.json"), J("cap_ratings_parts.json")
    not_cov = [x["ref"] for x in p["value_or_part_number_differs_from_the_stock_table"]] + [x["ref"] for x in p["not_in_the_stock_table"]]
    return {"caps_fitted": c["fitted_capacitors"], "caps_under_2x_rating": len(c["under_2x"]), "caps_under_2x_rating_list": c["under_2x"],
            "caps_no_rating_found": len(c["no_rating_found"]), "caps_no_rating_found_list": c["no_rating_found"],
            "caps_lowest_rating_over_voltage": c["lowest"], "caps_not_covered_by_stock_table": len(not_cov), "caps_not_covered_by_stock_table_list": not_cov}


def cpl_block(which):
    if not os.path.exists(f"{O}/cpl_vs_paste_{which}.json"):
        r = J("order_gate.json")[which]
        if which == "filed" or r.get("ran"):
            raise NotApplicable("the source folder files no out/jlc/ placement file" if which == "filed" else "no placement file beside the order record")
        raise CannotRun(r.get("why", "no placement file for this board"))
    c = J(f"cpl_vs_paste_{which}.json")
    p = "cpl_%s_" % which
    return {p + "two_pad_parts_checked": c["two_pad_parts_checked"], p + "two_pad_parts_off_paste": len(c["off_by_more_than_0_02_mm"]),
            p + "two_pad_parts_off_paste_list": [r["ref"] for r in c["off_by_more_than_0_02_mm"]], p + "largest_offset_mm": c["largest_mm"],
            p + "no_paste_within_6_mm": c["no_paste_within_6_mm"]}


@block("order_gate", ["cpl_filed_two_pad_parts_checked", "cpl_filed_two_pad_parts_off_paste"])
def _():
    return cpl_block("filed")


@block("order_gate", ["cpl_fresh_two_pad_parts_checked", "cpl_fresh_two_pad_parts_off_paste"])
def _():
    return cpl_block("fresh")


# ---------------------------------------------------------------------------------------------------------------
S["not_run"] = not_run
S["not_applicable"] = not_applicable
S["seconds_all_steps"] = int(seconds)
S["seconds_per_step"] = {n: s for n, (rc, s) in timings.items()}
shutil.rmtree(f"{RES}/raw", ignore_errors=True)       # nothing of an earlier run stays beside this one's results
os.makedirs(f"{RES}/raw", exist_ok=True)
KEEP_OUT = {"board.json"}                     # the board dump is 5 MB and is the board file again
for f in sorted(os.listdir(O)):
    if f in KEEP_OUT or not f.endswith((".json", ".md")):
        continue
    open(f"{RES}/raw/{f}", "w").write(strip(open(f"{O}/{f}", errors="replace").read()))
# the placement gate against the baseline: the full report repeats placement_gate.json, so keep what the baseline changed
try:
    b = json.load(open(f"{W}/placement_gate_baseline_full.json"))
    json.dump({"baseline": "review/placement/out/round2.json" if "PLACEMENT_BASELINE" not in os.environ else os.path.basename(os.environ["PLACEMENT_BASELINE"]),
               "ratchet": b["ratchet"], "gate": b["gate"],
               "raised_by_the_baseline": [r for r in b["results"] if r.get("level_rated")],
               "failing_the_gate": [r for r in b["results"] if (r["status"] == "FAIL" and r["level"] in b["fail_on"]) or r["status"] == "ERROR"]},
              open(f"{RES}/raw/placement_gate_baseline.json", "w"), indent=1)
except Exception:  # noqa: BLE001
    pass
shutil.copy(f"{W}/timings.tsv", f"{RES}/timings.tsv")
open(f"{RES}/summary.json", "w").write(strip(json.dumps(S, indent=1)) + "\n")
print("== %s: summary.json has %d keys; checks not run: %s; not applicable: %s" % (label, len(S), not_run or "none", not_applicable or "none"))
print("   time per step (s):", ", ".join("%s %.0f" % (n, s) for n, (rc, s) in sorted(timings.items(), key=lambda kv: -kv[1][1])))
