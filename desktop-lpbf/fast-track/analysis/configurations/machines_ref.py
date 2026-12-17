#!/usr/bin/env python3
"""Reference numbers for the machine rows and the made-parts rows of the configuration comparison (PR 294, 2026-12-11).

    /tmp/venv/bin/python machines_ref.py            # tables, README and plots
    /tmp/venv/bin/python machines_ref.py --no-plots

Configurations: FT-0, FT-1-d40, FT-1T3, FT-1V, PR266 (machines) and FT-1-machined, FT-1-flat (made parts).

Nothing here is a new analysis. Each record is one of:
  generated  read by this script from a file another script wrote (out/costs.csv, out/schedule.csv, out/build.csv,
             out/purge.csv, fab/out/hours.json, flat/out/*.json);
  prose      typed in below from a README or a plan, with its section;
  computed   arithmetic done here on those values (status "hand calculation"), each with its inputs in the note.

It writes analysis/out/configurations/machines/{results.json, machines.csv, README.md} and three plots,
plots/machines-*.png. It edits no existing file. Prices are rounded to the nearest $500 (halves up), as the BOM is.
"""
from __future__ import annotations

import csv
import datetime
import io
import json
import math
import os
import pathlib
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cfgstyle as st  # noqa: E402

FT = st.FT
REPO = FT.parents[1]
OUT = st.OUT / "machines"
PR266_REF = "origin/claude/issue-260-20261113-2332"
PR266 = PR266_REF + ":desktop-lpbf/"
CONFIGS = ["FT-0", "FT-1-d40", "FT-1T3", "FT-1V", "PR266", "FT-1-machined", "FT-1-flat"]
PR266_USED = (90000, 152000)    # PR 266's BOM with its used listings, nearest $500 (its cost-scenarios.md, Short answer)
RATE = 65.0     # $/shop hour, parts.csv F2a-F2d and fab/out/hours.json rate_usd_h


def r500(x: float) -> int:
    """Nearest $500, halves up (fast_track.py r500)."""
    return int(math.floor(x / 500.0 + 0.5) * 500)


def usd500(x: float):
    """A price for a public table: nearest $500, or the text 'under $250' if that is 0."""
    v = r500(x)
    return v if v else "under $250"


def git_date(path: str, ref: str | None = None) -> str:
    """Committer date of the last commit that touched a file (read-only git)."""
    cmd = ["git", "-C", str(REPO), "log", "-1", "--format=%cI"] + ([ref] if ref else []) + ["--", path]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip() or "not found"
    except Exception:
        return "not found"


# ----------------------------------------------------------------------------------------------------------------
# records
# ----------------------------------------------------------------------------------------------------------------
RECORDS: list[dict] = []
ROW: dict[str, dict] = {c: {"config": c} for c in CONFIGS}


def add(config, metric, value, unit, status, source, note="", how="prose", col=None):
    """One record; `col` also puts the value in machines.csv under that column name."""
    RECORDS.append(dict(config=config, metric=metric, value=value, unit=unit, status=status, source=source,
                        note=note, read_from=how))
    if col:
        ROW[config][col] = value


def num(x):
    """A CSV cell as a number, an int if it is whole."""
    v = float(x)
    return int(v) if v == int(v) else v


def rng(lo, hi, nd=1):
    f = (lambda v: f"{v:,.0f}") if nd == 0 else (lambda v: f"{v:.{nd}f}")
    return f"{f(lo)}-{f(hi)}"


# ----------------------------------------------------------------------------------------------------------------
# 1. generated files
# ----------------------------------------------------------------------------------------------------------------
def read_costs():
    """out/costs.csv -> {option: {group: (low, high)}} with exact dollars."""
    res: dict[str, dict[str, tuple[float, float]]] = {}
    for r in csv.DictReader(open(FT / "out" / "costs.csv")):
        res.setdefault(r["option"], {})[r["group"]] = (float(r["low_usd"]), float(r["high_usd"]))
    return res


def rerun_costs():
    """fast_track.costs() in memory on today's parts.csv (nothing written). None if the import fails."""
    try:
        sys.path.insert(0, str(FT))
        import fast_track as ftk
        _, res = ftk.costs()
        sched = ftk.schedule()
        return res, sched
    except Exception as e:                                  # pragma: no cover
        print("re-run of fast_track.py failed:", e)
        return None, None


def parts_rows():
    return {r["id"]: r for r in csv.DictReader(open(FT / "parts.csv"))}


def pr266_bom():
    """PR 266's bom.csv as it is on its branch (git show, read-only): totals, and each line's low and high.
    None if the branch is not fetched."""
    try:
        txt = subprocess.run(["git", "-C", str(REPO), "show", PR266 + "bom.csv"], capture_output=True, text=True,
                             timeout=30, check=True).stdout
        by_id, sub = {}, {}
        for r in csv.DictReader(io.StringIO(txt)):
            q = float(r["qty"] or 0)
            v = (q * float(r["unit_low_usd"] or 0), q * float(r["unit_high_usd"] or 0))
            by_id[r["id"]] = v
            t = sub.setdefault(r["subsystem"], [0.0, 0.0])
            t[0] += v[0]
            t[1] += v[1]
        tot = (sum(v[0] for v in by_id.values()), sum(v[1] for v in by_id.values()))
        return dict(total=tot, by_id=by_id, sub=sub, n=len(by_id))
    except Exception as e:                                  # pragma: no cover
        print("PR 266's bom.csv not read:", e)
        return None


# The lines that are in FT-1 only for the three-bar bed, and what the Ø40 bed uses in their place (the same lines
# FT-0 and FT-1V carry). A positive qty is taken out of FT-1's total; a negative one is put in.
T3_ONLY = [("M1d", 1, "X-LSM150B recoater stage"), ("M1c", -1, "X-LSM100B in its place (FT-1V's)"),
           ("H1", 9, "9 of the 15 cartridges (T3's 8 and the Ø25's 1; the Ø40 uses 6)"),
           ("H4b", 1, "T3 block's ceramic standoffs"),
           ("G1b", 1, "regulator and RMC-104 for 86 L/min"), ("G1", -1, "the 0-70 SCFH flowmeter-regulator in its place"),
           ("G2b", 1, "second argon cylinder and manifold"),
           ("G3b", 1, "T3 gas plumbing"), ("G3", -1, "the Ø40's 1/4 in. plumbing in its place"),
           ("F1t", 1, "T3 stock"), ("F1e", 1, "wire EDM of the T3 bore"), ("F2d", 1, "shop time for FT-1T3's 22 pieces"),
           ("MON1b", 1, "8 mm camera lens")]


# Two more lines swap in parts.csv as checked out; out/costs.csv was generated before they were added.
T3_ONLY_TODAY = T3_ONLY + [("G10c", 1, "RMC-104 hose and adapters"), ("G10d", -1, "the panel inlet adapter in its place")]


def t3_delta(parts, lines=T3_ONLY):
    lo = sum(q * float(parts[i]["unit_low"]) for i, q, _ in lines)
    hi = sum(q * float(parts[i]["unit_high"]) for i, q, _ in lines)
    mon = (float(parts["MON1b"]["unit_low"]), float(parts["MON1b"]["unit_high"]))
    return lo, hi, mon


def milestones():
    """out/schedule.csv -> {(alternative, milestone): (weeks_low, weeks_high)} (finish days / 5)."""
    out = {}
    for r in csv.DictReader(open(FT / "out" / "schedule.csv")):
        if r["task"].startswith("FIRST "):
            out[(r["alternative"], r["task"])] = (float(r["finish_low_d"]) / 5, float(r["finish_high_d"]) / 5)
    return out


def main(plots=True):
    OUT.mkdir(parents=True, exist_ok=True)
    costs = read_costs()
    rerun, resched = rerun_costs()
    parts = parts_rows()
    ms = milestones()
    hours = json.load(open(FT / "fab" / "out" / "hours.json"))
    hflat = json.load(open(FT / "flat" / "out" / "hours_flat.json"))
    pflat = json.load(open(FT / "flat" / "out" / "plan_flat.json"))
    sflat = json.load(open(FT / "flat" / "out" / "schedule_flat.json"))
    build = list(csv.DictReader(open(FT / "out" / "build.csv")))
    purge = {r["target_ppm"]: r for r in csv.DictReader(open(FT / "out" / "purge.csv"))}

    S_COST = "out/costs.csv"
    S_SUM = "out/summary.md"
    S_SCH = "out/schedule.csv"

    # ---- cost: FT-0, FT-1T3 (parts.csv's FT1 column carries the three-bar bed), FT-1V ----------------------------
    d_lo, d_hi, d_mon = t3_delta(parts)
    opt_of = {"FT-0": "FT0", "FT-1T3": "FT1", "FT-1V": "FT1V"}
    cost_plot = {}
    for cfg, opt in opt_of.items():
        lo, hi = costs[opt]["TOTAL"]
        mlo, mhi = costs[opt]["Monitoring"]
        note = (f"parts.csv column {opt} (exact sums in out/costs.csv), used laser chain with its cooling, shop time at "
                f"${RATE:.0f}/h (the low hours at the low end, the expected hours at the high end), a glovebox at the high "
                "end only")
        if cfg == "FT-1T3":
            note += "; FT-1's column carries both beds (the three-bar bed, with the Ø40 and Ø25 as hand swaps)"
        add(cfg, "cost_low", r500(lo), "USD", "from repo", f"{S_COST}:{opt},TOTAL,low_usd", note, "generated", "cost_low_usd")
        add(cfg, "cost_high", r500(hi), "USD", "from repo", f"{S_COST}:{opt},TOTAL,high_usd", note, "generated", "cost_high_usd")
        add(cfg, "cost_no_monitoring_low", r500(lo - mlo), "USD", "from repo", f"{S_COST}:{opt},TOTAL minus Monitoring",
            f"monitoring group ${r500(mlo):,}-{r500(mhi):,} (camera, raking lights, coaxial photodiode, acoustic emission, "
            f"digitizer); the same figure is in {S_SUM}", "generated", "cost_no_monitoring_low_usd")
        add(cfg, "cost_no_monitoring_high", r500(hi - mhi), "USD", "from repo", f"{S_COST}:{opt},TOTAL minus Monitoring",
            "", "generated", "cost_no_monitoring_high_usd")
        cost_plot[cfg] = (lo, hi, lo - mlo, hi - mhi)
        if rerun:
            rr = rerun[opt]
            rm = rr["groups"].get("Monitoring", (0, 0))
            add(cfg, "cost_rerun_low", rr["low_r"], "USD", "hand calculation",
                "fast_track.py costs() run in memory on parts.csv as checked out",
                "parts.csv is newer than out/costs.csv (see meta.file_dates). Since out/ was generated it gained the fiber "
                "supports (L12), thermocouple extensions (C7), the cylinder stand (G10b), hose adapters (G10c, G10d) and a "
                "scope cable (MON8b); the gas panel hardware (G10) fell; FT-1V's heater control became H2b",
                "computed", "cost_rerun_low_usd")
            add(cfg, "cost_rerun_high", rr["high_r"], "USD", "hand calculation",
                "fast_track.py costs() run in memory on parts.csv as checked out", "", "computed", "cost_rerun_high_usd")
            add(cfg, "cost_rerun_no_monitoring", f"{r500(rr['low'] - rm[0])}-{r500(rr['high'] - rm[1])}", "USD",
                "hand calculation", "fast_track.py costs() run in memory on parts.csv as checked out", "", "computed")
        ROW[cfg]["cost_source"] = S_COST + " (generated 2026-12-10)"
    for opt, cfg in (("FT0", "FT-0"), ("FT1", "FT-1T3"), ("FT1V", "FT-1V")):
        g = costs[opt]["Laser and optics (used)"]
        add(cfg, "cost_group_laser_and_optics", f"{r500(g[0])}-{r500(g[1])}", "USD", "from repo",
            f"{S_COST}:{opt},Laser and optics (used)",
            "the group holds the laser (L1), scan head, lens, window, beam dump, cooling (the building-water loop L10w; "
            "the chiller L10 until 2026-12-16, #493) and fiber supports",
            "generated")
    l1, l10 = parts["L1"], parts["L10w"]   # #493: the building-water loop replaced the chiller L10 on 2026-12-16
    for cfg in ("FT-0", "FT-1-d40", "FT-1T3", "FT-1V"):
        add(cfg, "cost_line_laser_L1", f"{usd500(float(l1['unit_low']))}-{usd500(float(l1['unit_high']))}", "USD",
            "from repo", "parts.csv:L1",
            "the planned used 400 W single-mode laser's own line, to swap for another laser's price; its cooling is "
            f"line L10w, the building-water loop, ${usd500(float(l10['unit_low'])):,}-{usd500(float(l10['unit_high'])):,}",
            "generated")

    # ---- cost: FT-1 with the Ø40 bed only (a hand calculation: no file totals it) ------------------------------
    lo, hi = costs["FT1"]["TOTAL"]
    mlo, mhi = costs["FT1"]["Monitoring"]
    d40 = (lo - d_lo, hi - d_hi)
    d40_nm = (lo - d_lo - (mlo - d_mon[0]), hi - d_hi - (mhi - d_mon[1]))
    swap = "; ".join(f"{'-' if q > 0 else '+'}{abs(q)} x {i} ({w})" for i, q, w in T3_ONLY)
    note = (f"FT-1's total (${r500(lo):,}-{r500(hi):,}) less the lines it carries only for the three-bar bed "
            f"(${r500(d_lo):,}-{r500(d_hi):,}, summed before rounding): {swap}. Not a total in any repo file: parts.csv has one FT-1 column, with both "
            "beds. The Ø100 window and the 600 W heater supply stay, as the BOM gives them to FT-0 and FT-1V too. The "
            "README (§FT-1T3) puts FT-1T3's lines at $10.4k-16.2k 'some of them in place of the Ø40's'")
    add("FT-1-d40", "cost_low", r500(d40[0]), "USD", "hand calculation",
        "analysis/configurations/machines_ref.py t3_delta() on out/costs.csv and parts.csv", note, "computed", "cost_low_usd")
    add("FT-1-d40", "cost_high", r500(d40[1]), "USD", "hand calculation",
        "analysis/configurations/machines_ref.py t3_delta() on out/costs.csv and parts.csv", "", "computed", "cost_high_usd")
    add("FT-1-d40", "cost_no_monitoring_low", r500(d40_nm[0]), "USD", "hand calculation",
        "analysis/configurations/machines_ref.py t3_delta()", "the monitoring group less the 8 mm lens (MON1b)",
        "computed", "cost_no_monitoring_low_usd")
    add("FT-1-d40", "cost_no_monitoring_high", r500(d40_nm[1]), "USD", "hand calculation",
        "analysis/configurations/machines_ref.py t3_delta()", "", "computed", "cost_no_monitoring_high_usd")
    add("FT-1-d40", "cost_t3_bed_adds", f"{r500(d_lo)}-{r500(d_hi)}", "USD", "hand calculation",
        "analysis/configurations/machines_ref.py t3_delta() on parts.csv", "what the three-bar bed adds to an Ø40-only FT-1",
        "computed")
    ROW["FT-1-d40"]["cost_source"] = "hand calculation: FT-1's total in out/costs.csv less its three-bar-bed lines in parts.csv"
    cost_plot["FT-1-d40"] = (d40[0], d40[1], d40_nm[0], d40_nm[1])
    if rerun:
        rr = rerun["FT1"]
        t_lo, t_hi, _ = t3_delta(parts, T3_ONLY_TODAY)
        add("FT-1-d40", "cost_rerun_low", r500(rr["low"] - t_lo), "USD", "hand calculation",
            "fast_track.py costs() in memory, less t3_delta(T3_ONLY_TODAY)",
            "as cost_low, on parts.csv as checked out; the hose and adapter lines G10c / G10d swap too", "computed",
            "cost_rerun_low_usd")
        add("FT-1-d40", "cost_rerun_high", r500(rr["high"] - t_hi), "USD", "hand calculation",
            "fast_track.py costs() in memory, less t3_delta(T3_ONLY_TODAY)", "", "computed", "cost_rerun_high_usd")

    # the README's cost table (older)
    for cfg, t, nm in (("FT-0", "24,500-41,000", "19,500-34,500"), ("FT-1T3", "37,500-61,500", "32,000-53,500"),
                       ("FT-1V", "44,000-66,000", "38,500-58,000")):
        add(cfg, "cost_readme_table", t, "USD", "from repo", "README.md §3.8 and Short answer",
            f"without monitoring ${nm}. Older than out/costs.csv: the README's table was written on 2026-12-09 and not "
            "updated when out/ was re-run on 2026-12-10", "prose")

    # ---- weeks to the milestones (fast_track.py's forward pass, 5-8 shop hours a working day) --------------------
    A0, A1, AV = "FT-0 single-track bench", "FT-1 purge-box LPBF (stages on PCards)", "FT-1V same, in a stock vacuum chamber"
    wk_note = ("working days / 5; the early end has the low shop hours at 8 h a working day, the late end the full hours "
               "at 5 h; orders and approvals at the short and long ends of their ranges")
    sched_plot = {}

    def weeks(cfg, alt, task, stem, extra=""):
        lo_, hi_ = ms[(alt, task)]
        add(cfg, stem + "_low", round(lo_, 1), "weeks", "from repo", f"{S_SCH}:{alt},{task},finish_low_d", wk_note + extra,
            "generated", stem + "_weeks_low")
        add(cfg, stem + "_high", round(hi_, 1), "weeks", "from repo", f"{S_SCH}:{alt},{task},finish_high_d", "",
            "generated", stem + "_weeks_high")
        return lo_, hi_

    sched_plot["FT-0"] = weeks("FT-0", A0, "FIRST TRACKS", "first_tracks")
    add("FT-0", "first_coupons_low", None, "weeks", "from repo", "README.md §2 (table, row FT-0)",
        "FT-0 has no piston or recoater: 'single layers and pads only'; its coupons are FT-1's", "prose",
        "first_coupons_weeks_low")
    for cfg in ("FT-1-d40", "FT-1T3"):
        weeks(cfg, A1, "FIRST TRACKS", "first_tracks")
        c = weeks(cfg, A1, "FIRST COUPONS", "first_coupons",
                  "; the first coupons come off the Ø40 bed whichever bed follows" if cfg == "FT-1T3" else "")
        if cfg == "FT-1-d40":
            sched_plot[cfg] = c
    sched_plot["FT-1T3"] = weeks("FT-1T3", A1, "FIRST BARS", "first_bars",
                                 "; after the first coupons: T3 pieces, wire EDM of the bore (6-16 working days, not "
                                 "quoted) and the 86 L/min line")
    weeks("FT-1V", AV, "FIRST TRACKS", "first_tracks")
    sched_plot["FT-1V"] = weeks("FT-1V", AV, "FIRST COUPONS", "first_coupons", "; two POs (stages, chamber)")
    for cfg in ("FT-0", "FT-1-d40", "FT-1T3", "FT-1V"):
        ROW[cfg]["schedule_source"] = S_SCH + " (generated 2026-12-10; fast_track.py forward pass)"
    if resched:
        for cfg, alt, tasks in (("FT-0", A0, ["FIRST TRACKS"]), ("FT-1-d40", A1, ["FIRST TRACKS", "FIRST COUPONS"]),
                                ("FT-1T3", A1, ["FIRST TRACKS", "FIRST COUPONS", "FIRST BARS"]), ("FT-1V", AV, ["FIRST TRACKS", "FIRST COUPONS"])):
            for t in tasks:
                d = resched[alt][t]
                add(cfg, t.lower().replace(" ", "_") + "_rerun", rng(d[2] / 5, d[3] / 5), "weeks", "hand calculation",
                    "fast_track.py schedule() run in memory on fab/out/hours.json as checked out",
                    "fab/out/hours.json was re-run on 2026-12-11, after out/schedule.csv (2026-12-10), which still has "
                    "80.8-163.8 h to FT-1 against today's 87.7-171.8", "computed")
    for cfg, metric, v in (("FT-0", "first_tracks_readme", "2.4-6.9"), ("FT-1-d40", "first_tracks_readme", "3.2-9.0"),
                           ("FT-1-d40", "first_coupons_readme", "4.2-11.0"), ("FT-1T3", "first_coupons_readme", "4.2-11.0"),
                           ("FT-1T3", "first_bars_readme", "4.6-12.0"), ("FT-1V", "first_coupons_readme", "5.2-13.9")):
        add(cfg, metric, v, "weeks", "from repo", "README.md Short answer",
            "written 2026-12-09; out/summary.md (2026-12-10) is newer and differs by 0.1 week", "prose")
    add("FT-1V", "first_coupons_readme_table2", "4.9-12.8", "weeks", "from repo", "README.md §2 (table, row FT-1V)",
        "round 3's figure (2026-11-28), with first tracks 3.9-10.8; superseded by the Short answer's 5.2-13.9 and "
        "out/summary.md's 5.2-13.8", "prose")
    add("FT-1-d40", "first_coupons_12_shop_h_a_day", "3.5-7.1", "weeks", "from repo",
        f"{S_SUM} (Shop throughput, 12 shop h a working day)", "at 8 h: 4.2-8.5; at 5 h: 5.4-10.9", "generated")
    add("FT-1T3", "first_bars_12_shop_h_a_day", "3.9-8.1", "weeks", "from repo",
        f"{S_SUM} (Shop throughput, 12 shop h a working day)", "at 8 h: 4.6-9.5; at 5 h: 5.8-11.9", "generated")
    add("FT-1-d40", "first_coupons_execution_plan", "week 5", "weeks", "from repo", "execution-plan.md §4.2 (case A)",
        "the week of 2027-01-18 for orders on 2026-12-14; it counts steps the schedules leave out (the laser's emission "
        "check inside its 30-day return window, the fire code's additive-manufacturing permit, a dust hazard analysis and "
        "perhaps a UL 2011 field evaluation); +1 week if the laser fails with a backup bought, +2-3 without", "prose")
    add("FT-1T3", "first_bars_execution_plan", "weeks 6-7", "weeks", "from repo", "execution-plan.md §4.2 (case A)", "",
        "prose")
    add("FT-1-d40", "first_coupons_progression_path", "3.7-9.8", "weeks", "from repo",
        "README.md §FT-1T3 (Schedule), from cad/out/progression.md", "on the progression's path, FT-0 first; bars 4.1-11.6",
        "prose")

    # ---- bed, envelope, powder --------------------------------------------------------------------------------
    b10, b15 = build[0], build[1]
    add("FT-0", "bed", "Ø40 mm heated plate at 200 °C in the purge box; no piston or recoater, layers spread by hand with a "
        "48 mm bar", "", "from repo", "README.md Short answer (FT-0) and §2", "", "prose", "bed")
    add("FT-0", "build_envelope", "single tracks and single-layer pads on the Ø40 plate", "", "from repo",
        "README.md Short answer (FT-0)", "", "prose", "build_envelope")
    add("FT-0", "max_build_height", 0, "mm", "from repo", "README.md §2 (table, row FT-0)", "single layers only", "prose",
        "max_build_height_mm")
    add("FT-0", "smallest_powder_load", None, "g", "from repo", "README.md §3.11 and §3.3",
        "no figure in the files read: one hand-spread layer on a Ø40 disc (rung 2 of the commissioning ladder)", "prose",
        "smallest_powder_load_g")

    add("FT-1-d40", "bed", "Ø39.8 x 6 mm 6061 substrate disc on a heated plate in a Ø40.00 heated well (80 x 80 x 40 mm block), "
        "X-VSR20A piston, hopper and blade on the recoater stage", "", "from repo", "README.md §3.3 and §FT-1T3 (table, 'Was')",
        "", "prose", "bed")
    add("FT-1-d40", "build_envelope", "Ø30 mm build area inside the disc's screws x 15 mm", "", "from repo", "README.md §3.3",
        "the scan field the openings pass is far larger (Ø106 on the Ø40 bed)", "prose", "build_envelope")
    add("FT-1-d40", "max_build_height", 15, "mm", "from repo", "README.md §3.3 (20 mm of travel gives 15 mm builds)", "",
        "prose", "max_build_height_mm")
    add("FT-1-d40", "smallest_powder_load", num(b10["powder_g"]), "g", "from repo", "out/build.csv:build_mm 10,powder_g",
        f"a 10 mm build at a 1.8x dose; {b15['powder_g']} g for 15 mm. The Ø25 sleeve that takes 15 g loads belongs to "
        "FT-1T3's piece set (MK-29a-d)", "generated", "smallest_powder_load_g")

    add("FT-1T3", "bed", "112 x 51 x 6 mm 6061 substrate on a heated plate in a 136 x 91 x 40 mm heated well block (bore by wire "
        "EDM), X-LSM150B recoater; the Ø40 and a Ø25 sleeve swap in by hand", "", "from repo", "README.md §FT-1T3 (table)",
        "", "prose", "bed")
    add("FT-1T3", "build_envelope", "112 x 51 mm plate: three 104 x 13 mm sub-size E8 blanks, 11 mm tall", "", "from repo",
        "README.md §FT-1T3 (table, 'Plate')", "", "prose", "build_envelope")
    add("FT-1T3", "max_build_height", 11, "mm", "from repo", "README.md §FT-1T3 ('11 mm builds')",
        "the bars' height (366 layers); the piston's travel is 20 mm", "prose", "max_build_height_mm")
    add("FT-1T3", "smallest_powder_load", 164, "g", "from repo", "README.md §FT-1T3 (table, 'Hopper') and §3.3",
        "the three-bar bed's smallest build load, from PR 339 §10.2; the hopper holds about 125 cm3. Its hand swaps take "
        f"less: {b10['powder_g']} g for a 10 mm build on the Ø40, and 15 g in the Ø25 sleeve", "prose", "smallest_powder_load_g")
    add("FT-1T3", "smallest_powder_load_d25_sleeve", 15, "g", "from repo", "README.md §FT-1T3 (table, 'Small loads')",
        "a Ø25 sleeve in the Ø40 well, a Ø24.8 plate with one cartridge and a 30 mm insert in the Ø40 hopper's outlet",
        "prose", "smallest_powder_load_small_swap_g")

    add("FT-1V", "bed", "the Ø40 bed (as FT-1-d40) on a 245 mm deck in a 12 in. stock vacuum cube (289.6 mm inside), "
        "X-LSM100B recoater, Ø50.8 window", "", "from repo", "README.md §FT-1T3 (first paragraph) and §3.3", "", "prose", "bed")
    add("FT-1V", "build_envelope", "Ø30 mm build area x 15 mm, as FT-1-d40; the cube can't take the three-bar bed", "",
        "from repo", "README.md §FT-1T3 (decision 1) and §3.3", "the X-LSM150B is 290 mm long", "prose", "build_envelope")
    add("FT-1V", "max_build_height", 15, "mm", "from repo", "README.md §3.3", "", "prose", "max_build_height_mm")
    add("FT-1V", "smallest_powder_load", num(b10["powder_g"]), "g", "from repo", "out/build.csv:build_mm 10,powder_g",
        "the Ø40 bed's figure", "generated", "smallest_powder_load_g")

    # ---- O2, argon, purge, build time ---------------------------------------------------------------------------
    p1000, p100 = purge["1000"], purge["100"]
    for cfg in ("FT-0", "FT-1-d40", "FT-1T3"):
        add(cfg, "o2_expected", "100-1000", "ppm", "estimate", "README.md Short answer ('What FT-1 gives up') and §2",
            "flow purge, no vacuum; with the lid seated and the box at +5-10 mbar the leak budget holds the exhaust at 2-6 ppm "
            "at 27 L/min (a 0-D estimate, §3.4); nothing measured yet: FT-0's O2 log answers it", "prose", "o2_expected_ppm")
    add("FT-1V", "o2_expected", "under 100", "ppm", "estimate", "README.md §2 (table, row FT-1V)",
        "pump-purge, 2-3 cycles; two pump cycles to 1 mbar give about 2 ppm in 5.0 min (README.md §3.4, round 3 CFD); "
        "cad/out/checks.md: 2 cycles, 7 min, about 45 L of argon", "prose", "o2_expected_ppm")
    for cfg in ("FT-0", "FT-1-d40", "FT-1V"):
        add(cfg, "argon_flow_lasing", num(b10["nozzle_L_min"]), "L/min", "from repo", "out/build.csv:nozzle_L_min",
            "45 x 4 mm slot at 2.5 m/s; 20 L/min during the purge", "generated", "argon_flow_lasing_L_min")
    add("FT-1T3", "argon_flow_lasing", 86, "L/min", "from repo", f"{S_SUM} (FT-1T3's argon line)",
        "120 x 4 mm slot; 72.5 std L/min at Provo's pressure; 2 L/min between scans", "prose", "argon_flow_lasing_L_min")
    for cfg in ("FT-1-d40", "FT-1V"):
        add(cfg, "argon_per_build", f"{b10['argon_m3_low']}-{b10['argon_m3_high']}", "m3", "from repo",
            "out/build.csv:build_mm 10,argon_m3_low/high",
            f"a 10 mm build; {b15['argon_m3_low']}-{b15['argon_m3_high']} m3 for 15 mm; {b10['builds_per_cylinder']} builds a "
            "size-300 cylinder. README.md §3.4 gives 1.6-3.0 m3 while building a 15 mm build with a 5 L/min hold in dwells, "
            "plus about 0.4 m3 while the plate heats and 0.06-0.18 m3 for the purge (round 2's simulated builds; the purge "
            "since issue 493)" + ("; the cube's pump-purge takes about 45 L instead of "
            "the flow purge" if cfg == "FT-1V" else ""), "generated", "argon_per_build_m3")
        add(cfg, "argon_cost_per_build", b10["argon_usd"], "USD", "from repo", "out/build.csv:build_mm 10,argon_usd",
            f"{b15['argon_usd']} for 15 mm; before rental and delivery. An operating-cost estimate from a $/m3 figure, "
            "not a vendor's price: to the nearest $500 it is 'under $250'", "generated", "argon_usd_per_build")
        add(cfg, "build_time", "0.8-1.6", "h", "from repo", "process/README.md §R3.3 (table, 10 mm, block 20 K below)",
            "a 10 mm build (333 layers) on CAD v2 with the dwell the thermal FE asks for, absorptivity 0.3-0.6, the block "
            "20 K under the plate; 1.5-3.0 h with the block at the set point; 0.60 h with no dwell; 15 mm: 1.2-2.3 h. The "
            "README's Short answer quotes the same figures", "prose", "build_time_h")
        add(cfg, "build_time_out_build_csv", f"{b10['hours_low']}-{b10['hours_high']}", "h", "estimate",
            "out/build.csv:build_mm 10,hours_low/high",
            "fast_track.py's round-1 estimate, scanning and spreading only, with 8-15 s a layer to dose, spread and return; "
            "process/README.md §R3.3 computes the recoat at 3.1-8.4 s and adds the dwell", "generated")
    add("FT-0", "argon_per_build", None, "m3", "from repo", "out/build.csv",
        "no build: tracks and pads; the purge alone takes " + f"{float(p100['argon_L_low']) / 1000:.2f}-{float(p100['argon_L_high']) / 1000:.2f}"
        " m3 to 100 ppm (out/purge.csv)", "generated", "argon_per_build_m3")
    add("FT-1T3", "argon_per_build", "14.9-15.3", "std m3", "from repo", f"{S_SUM} (FT-1T3's argon a build, last row)",
        "start to safe-to-open: 14.86-15.32 std m3 at Provo (17.62-18.16 m3 at the box's pressure); about 1.6 size-300 "
        "cylinders, so two on a manifold", "prose", "argon_per_build_m3")
    add("FT-1T3", "argon_cost_per_build", "175-490", "USD", "estimate", f"{S_SUM} (FT-1T3's argon a build)",
        "11.8-32 $/std m3: the low end a public refill price, the high end an estimate; before rental and delivery. An "
        "operating-cost estimate: to the nearest $500 it is 'under $250' to $500", "prose", "argon_usd_per_build")
    add("FT-1T3", "build_time", "4.1-6.2", "h", "from repo", "README.md §FT-1T3 (Heat)",
        "three bars, 11 mm, with the block 20 K under the plate; 5.5-11.0 h with both at 200 °C; 4.06 h with no dwell",
        "prose", "build_time_h")
    ptxt = (f"{float(p1000['real_min_low']):.0f}-{float(p1000['real_min_high']):.0f} to 1000 ppm, "
            f"{float(p100['real_min_low']):.0f}-{float(p100['real_min_high']):.0f} to 100 ppm")
    for cfg in ("FT-0", "FT-1-d40"):
        add(cfg, "purge_time", ptxt, "min", "estimate", "out/purge.csv:real_min_low/high",
            "at 20 L/min through G9's low diffuser with a vent at the top of the door: from the round 3 CFD's 3.1 min to "
            "1000 ppm and about 4.9 min to 100 ppm to perfect mixing, the slow end (README.md §3.4; issue 493)", "generated",
            "purge_time_min")
        add(cfg, "purge_time_cfd", "3.1 to 1000 ppm, about 4.9 to 100 ppm", "min", "from repo", "README.md §3.4 (round 3's CFD)",
            "OpenFOAM, isothermal, leak-free, box average", "prose")
    add("FT-1T3", "purge_time", "4-10 to 100 ppm at 86 L/min", "min", "estimate", "README.md §FT-1T3 (decision 2)",
        "by §3.4's pre-CFD mixing model; the Ø40 box's CFD reaches 100 ppm in about 4.9 min at 20 L/min through the low "
        "diffuser; the box's 23.6 L turns over every 16 s while lasing", "prose",
        "purge_time_min")
    add("FT-1V", "purge_time", "about 7 (two pump cycles to 1 mbar)", "min", "from repo", "README.md §3.4 (Box gas volume) "
        "and cad/out/checks.md", "about 44-45 L of argon; a flow purge of the cube reaches 1000 / 100 ppm in 2.1 / 3.5 min "
        "(round 3 CFD)", "prose", "purge_time_min")
    for cfg in ("FT-0", "FT-1-d40", "FT-1T3", "FT-1V"):
        add(cfg, "laser_planned", "used 400 W single-mode CW fiber laser (IPG YLR-400-SM-EOS), 1070 nm, water-cooled; "
            "used hurrySCAN 25, f = 254 mm lens, RTC4; 76 µm spot", "", "from repo", "README.md Short answer and parts.csv:L1",
            "its eBay listing ended 2026-12-06; the same unit was on the seller's own store on 2026-12-11 "
            "(execution-plan.md, short version 1)", "prose", "laser_planned")

    # ---- shop hours, machined (fab/out/hours.json, newest) ----------------------------------------------------
    cum = hours["cumulative"]
    by = hours["by_state"]
    for cfg, state in (("FT-0", "FT-0"), ("FT-1-d40", "FT-1"), ("FT-1T3", "FT-1T3"), ("FT-1V", "FT-1V")):
        c = cum[state]
        note = (f"cumulative from S1, {c['n']} kinds of piece, low / expected / high allowances; this state's own pieces: "
                f"{by[state]['low']:.1f} / {by[state]['h']:.1f} / {by[state]['high']:.1f} h")
        if state == "FT-1T3":
            note += ("; plus wire EDM of the block's bore outside: $500-1,500 (nearest $500; the estimate is in "
                     "fab/out/hours.md), 6-16 working days, not quoted")
        if state == "FT-1V":
            note += "; FT-1V builds on FT-1 and does not include FT-1T3's pieces"
        add(cfg, "shop_hours_low", round(c["low"], 1), "h", "from repo", f"fab/out/hours.json:cumulative.{state}.low", note,
            "generated", "shop_hours_low_h")
        add(cfg, "shop_hours_expected", round(c["h"], 1), "h", "from repo", f"fab/out/hours.json:cumulative.{state}.h", "",
            "generated", "shop_hours_expected_h")
        add(cfg, "shop_hours_high", round(c["high"], 1), "h", "from repo", f"fab/out/hours.json:cumulative.{state}.high", "",
            "generated", "shop_hours_high_h")
        ROW[cfg]["shop_hours_source"] = "fab/out/hours.json cumulative (2026-12-11), all pieces machined in house"
    rv = hours["reviewed"]["cumulative"]
    for cfg, state in (("FT-0", "FT-0"), ("FT-1-d40", "FT-1"), ("FT-1T3", "FT-1T3"), ("FT-1V", "FT-1V")):
        r = rv[state]
        add(cfg, "shop_hours_reviewed_machinist", rng(r["machinist_low"], r["machinist_high"]), "h", "estimate",
            f"fab/out/hours.json:reviewed.cumulative.{state}",
            f"round 3's reviewed case, programs fixed and proven out; with a student doing half: "
            f"{rng(r['student_low'], r['student_high'])} h", "generated")
    for cfg, v in (("FT-0", "66-132"), ("FT-1-d40", "81-165"), ("FT-1V", "114-228"), ("FT-1T3", "81-165 plus 44-90 (139 high)")):
        add(cfg, "shop_hours_readme", v, "h", "from repo", "README.md §3.9 and parts.csv F2a-F2d",
            "low-expected, written 2026-12-09 on a set of 76 kinds of piece; fab/out/hours.json is newer (re-run 2026-12-11, "
            "79 kinds). The README also prints 81-164 (Short answer) and 81-166 (§7 item 4) for FT-1", "prose")

    # ---- made parts: machined against flat (flat/out, like for like on the flat study's 62 pieces) -------------
    cf = hflat["cumulative"]
    for cfg, key in (("FT-1-machined", "machined"), ("FT-1-flat", "flat")):
        a, b = cf["FT-1"][key], cf["FT-1T3"][key]
        src = f"flat/out/hours_flat.json:cumulative.FT-1.{key}"
        note = (f"S1 to FT-1, {cf['FT-1']['n']} kinds of piece ({cf['FT-1']['flat_n']} cut flat), to the first coupons; "
                f"with the three-bar bed ({cf['FT-1T3']['n']} pieces, {cf['FT-1T3']['flat_n']} flat): "
                f"{b[0]:.1f} / {b[1]:.1f} / {b[2]:.1f} h")
        if key == "machined":
            note += (". The flat study's baseline is the fab set as it stood when the study ran; fab/out/hours.json as checked "
                     f"out has {cum['FT-1']['n']} kinds of piece to FT-1 and {cum['FT-1']['low']:.1f} / {cum['FT-1']['h']:.1f} / "
                     f"{cum['FT-1']['high']:.1f} h")
        else:
            note += ("; in-house hours only (flat patterns, receiving, hand work and the pieces that stay machined); a "
                     "simplified piece's machine time is scaled by its setups, an estimate")
        add(cfg, "shop_hours_low", a[0], "h", "from repo", src, note, "generated", "shop_hours_low_h")
        add(cfg, "shop_hours_expected", a[1], "h", "from repo", src, "", "generated", "shop_hours_expected_h")
        add(cfg, "shop_hours_high", a[2], "h", "from repo", src, "", "generated", "shop_hours_high_h")
        add(cfg, "shop_hours_with_t3_bed", f"{b[0]:.1f} / {b[1]:.1f} / {b[2]:.1f}", "h", "from repo",
            f"flat/out/hours_flat.json:cumulative.FT-1T3.{key}", "low / expected / high", "generated", "shop_hours_with_t3_bed_h")
        ROW[cfg]["shop_hours_source"] = "flat/out/hours_flat.json cumulative.FT-1 (2026-12-11), to the first coupons"
        ROW[cfg]["bed"] = "FT-1's made parts (MK-01 to MK-30), both beds"
        ROW[cfg]["laser_planned"] = "as FT-1"
    sv = cf["FT-1"]["saved"]
    add("FT-1-flat", "shop_hours_saved", f"{sv[0]:.1f} / {sv[1]:.1f} / {sv[2]:.1f}", "h", "from repo",
        "flat/out/hours_flat.json:cumulative.FT-1.saved", "low / expected / high, to the first coupons", "generated")

    # calendar: plan_flat.json (weeks) and schedule_flat.json (dates), expected hours, early / late end
    def run_of(block, case, people):
        return next(r for r in pflat[block]["runs"] if r["case"] == case and r["people"] == people)

    def date_txt(iso):
        return datetime.date.fromisoformat(iso).strftime("%a %b %-d %Y")

    dates = {(r["case"], r["people"]): r for r in sflat["first_coupons_dates_by_run"]}
    for cfg, key in (("FT-1-machined", "machined"), ("FT-1-flat", "flat")):
        for people in (1, 2):
            who = {1: "one_person", 2: "two_people"}[people]
            who_txt = {1: "one person who both programs and cuts", 2: "two people who both program and cut"}[people]
            r = run_of(key, "exp", people)
            m = r["milestones"]
            k = next(x for x in m if "FIRST COUPONS" in x and "FT-1V" not in x)
            d = dates[("exp", people)][key]
            add(cfg, f"first_coupons_date_{who}_early", d[0], "date", "from repo",
                f"flat/out/schedule_flat.json:first_coupons_dates_by_run (exp, {people}).{key}[0]",
                f"{date_txt(d[0])}; orders out Mon 2026-12-14, expected hours, {who_txt} 8 h a working day, every order "
                "and approval at the short end of its range; BYU holidays skipped", "generated",
                f"first_coupons_date_{who}_early")
            add(cfg, f"first_coupons_date_{who}_late", d[1], "date", "from repo",
                f"flat/out/schedule_flat.json:first_coupons_dates_by_run (exp, {people}).{key}[1]",
                f"{date_txt(d[1])}; every order, approval and assembly step at the long end: the approvals set it, not the shop",
                "generated", f"first_coupons_date_{who}_late")
            add(cfg, f"first_coupons_weeks_{who}", f"{m[k]['early_wk']:.1f} / {m[k]['late_wk']:.1f}", "weeks",
                "from repo", f"flat/out/plan_flat.json:{key}.runs (exp, {people}).milestones",
                "early / late end, working days / 5 on the progression network (FT-0 first)", "generated",
                f"first_coupons_weeks_{who}_early_late")
            add(cfg, f"ft1_pieces_done_day_{who}", round(r["done_day"]["FT-1"], 1), "working day", "from repo",
                f"flat/out/plan_flat.json:{key}.runs (exp, {people}).done_day.FT-1", "", "generated",
                f"ft1_pieces_done_working_day_{who}")
        for case in ("low", "high"):
            for people in (1, 2):
                d = dates[(case, people)][key]
                add(cfg, f"first_coupons_date_{case}_hours_{ {1: 'one_person', 2: 'two_people'}[people] }", f"{d[0]} / {d[1]}", "date", "from repo",
                    f"flat/out/schedule_flat.json:first_coupons_dates_by_run ({case}, {people}).{key}", "early / late end",
                    "generated")
    add("FT-1-machined", "first_coupons_fab_plan", "5.7 (1 person), 3.6 (2 people), 4.7 (2 people, high hours)", "weeks",
        "from repo", "fab/out/plan.md (rows expected 1, expected 2, high 2; FT-1 coupons)",
        "the fab's own calendar on the set as checked out (79 kinds of piece, 2026-12-11), newer than the 5.5 / 3.5 / 4.6 in README.md §3.9, "
        "flat/README.md and execution-plan.md §4.1", "generated")
    add("FT-1-flat", "critical_path", "LSO registration and SOP -> S1 -> S2 -> FT-0 first tracks -> FT-1 powder layers -> first "
        "coupons: 14 working days at the shortest, 33 at the longest", "", "from repo", "flat/README.md 'The 3-week schedule'",
        "with two people the made parts are off the critical path (0.8 and 2.1 working days of slack); three calendar weeks "
        "from 2026-12-14 hold 11 BYU working days", "prose")

    # the flat order: instant quotes read 2026-12-11, nothing ordered; rounded to the nearest $500 here
    Q = "quotes/README.md 'Totals'"
    osh = (("priority_rush", 2285.82, 2, 509.99), ("expedited", 2128.08, 3, 464.98), ("standard", 1576.44, 4, 300.02))
    for name, usd, days, t3 in osh:
        add("FT-1-flat", f"flat_order_oshcut_{name}", usd500(usd), "USD", "from repo", f"{Q} (FT-1 flat set, OSH Cut)",
            f"one cart, 41 parts (S1 to FT-1), taps, countersinks and bends in, before shipping and tax; ships in {days} "
            f"business days; the three-bar bed's 12 flat parts add {usd500(t3)} (rounded). An instant quote, no account, "
            "valid until 2026-12-11 17:30 UTC; exact figures are in quotes/README.md", "prose",
            f"flat_order_oshcut_{name}_usd")
        add("FT-1-flat", f"flat_order_oshcut_{name}_ship", days, "business days", "from repo", f"{Q} (FT-1 flat set, OSH Cut)",
            "plus about a day in transit: in hand on working day " + str(days + 1), "prose",
            f"flat_ship_oshcut_{name}_business_days")
    add("FT-1-flat", "flat_order_sendcutsend", usd500(1290.31), "USD", "from repo",
        f"{Q} (SendCutSend: per-set sums) and Summary", "41 of FT-1's 42 flat layers at their quantities, shipping free on "
        "the guest cart; the three-bar bed's 11 of 13 layers: " + str(usd500(182.90)) + "; no rush tiers before checkout",
        "prose", "flat_order_sendcutsend_usd")
    add("FT-1-flat", "flat_order_sendcutsend_ship", "arrives as soon as Dec 16 for a quote read the evening of Dec 10", "",
        "from repo", f"{Q} (SendCutSend: per-set sums)", "about 4 business days; add 2 business days for an order on Dec 14",
        "prose", "flat_ship_sendcutsend")
    add("FT-1-flat", "cheapest_complete_set", usd500(2230), "USD", "from repo", "quotes/README.md 'Cheapest complete set'",
        "SendCutSend flat layers, three parts at OSH Cut Standard, 15 machined 6061 pieces at an overseas CNC service's "
        "economy build with shipping; too slow for 3 weeks (the machined pieces land about Dec 31 to Jan 5)", "prose")
    add("FT-1-flat", "fastest_complete_set", usd500(7990), "USD", "from repo", "quotes/README.md 'Fastest complete set'",
        "OSH Cut Priority Rush for both flat sets, SendCutSend for the hopper walls and clamp plates, SendCutSend CNC for "
        "15 machined 6061 shapes without their fits; or " + f"{usd500(2846):,}" + " plus shop time if the shop machines them",
        "prose")
    add("FT-1-flat", "pieces", "25 flat, 7 with some shop work left, 7 already sheet, 3 bought, 20 stay machined (of 62)",
        "", "from repo", "flat/README.md Short answer and flat/out/hours_flat.json:dispositions", str(hflat["dispositions"]),
        "prose", "pieces")
    add("FT-1-flat", "stays_machined", "20 pieces: the bores and sliding fits, the turned parts, the gland, the optical seats "
        "and the three-bar bed's CFD-checked gas parts (13 of them in a simpler version). To the first coupons, 9: the well "
        "block and its Macor standoffs, the heater plate, the rod, the gland, the beam tube, the lens collar, the C-mount "
        "wedges and the collimator clamp (34 of the 76 h)", "", "from repo",
        "flat/README.md Short answer and 'Hours and calendar days saved'", "", "prose", "stays_machined")
    add("FT-1-machined", "pieces", "62 kinds of piece in the flat study (40 to the first coupons, 22 for the three-bar bed); "
        "79 in fab/out/hours.json today with FT-1V's", "", "from repo", "flat/README.md Short answer and fab/out/hours.md",
        "", "prose", "pieces")
    add("FT-1-machined", "stays_machined", "all of them: 2.5-D milling and turning from McMaster stock, no 4th axis, honing "
        "or welding; the three-bar block's bore goes out for wire EDM", "", "from repo", "README.md §3.9", "", "prose",
        "stays_machined")
    add("FT-1-flat", "printed_instead", "4 pieces (target stand, camera post foot, C-mount wedges, a terminal bracket) could be "
        "printed in PC: 9.4 shop hours off (7.6-13.9)", "h", "from repo", "printed/README.md Short answer",
        "everything inside the box stays metal", "prose")

    # made-parts cost at the BOM's shop rate (hand calculation)
    m_, f_ = cf["FT-1"]["machined"], cf["FT-1"]["flat"]
    order = 2285.82 + 50.19
    add("FT-1-machined", "made_parts_cost_expected", r500(m_[1] * RATE), "USD", "hand calculation",
        "analysis/configurations/machines_ref.py", f"{m_[1]:.1f} h x ${RATE:.0f}/h (parts.csv F2b's rate), stock not counted; "
        f"low / high hours: {r500(m_[0] * RATE):,} / {r500(m_[2] * RATE):,}", "computed", "made_parts_cost_expected_usd")
    add("FT-1-flat", "made_parts_cost_expected", r500(f_[1] * RATE + order), "USD", "hand calculation",
        "analysis/configurations/machines_ref.py", f"{f_[1]:.1f} h x ${RATE:.0f}/h plus the flat order at OSH Cut Priority Rush "
        "and the hopper walls and clamp plates at SendCutSend (quotes/README.md 'Fastest complete set'), stock not counted; "
        f"low / high hours: {r500(f_[0] * RATE + order):,} / {r500(f_[2] * RATE + order):,}", "computed",
        "made_parts_cost_expected_usd")

    # ---- PR 266, the full machine (its own branch is newer than this checkout's copy) --------------------------
    P = "PR266"
    bom = pr266_bom()
    p_tot = bom["total"] if bom else (123499.0, 196221.0)
    p_how = "generated" if bom else "prose"
    p_src = (PR266 + "bom.csv (sum of qty x unit_low_usd / unit_high_usd)") if bom else (
        PR266 + "README.md (status block, 'Cost') and cost-scenarios.md")
    add(P, "cost_low", r500(p_tot[0]), "USD", "from repo", p_src,
        "the BOM, 71 lines, all new (2026-12-09, after D8), the same total as its README's status block and "
        "cost-scenarios.md give; monitoring hardware is in it. With used parts $90,000-152,000; at the "
        "design's spec $134.9k all new, $91.4k-97.1k with used majors. Three options are outside the total (a robotic powder "
        "station, lot checks, closed-loop hardware)", p_how, "cost_low_usd")
    add(P, "cost_high", r500(p_tot[1]), "USD", "from repo", p_src, "", p_how, "cost_high_usd")
    p_nm = None
    if bom:
        mon = [bom["by_id"][i] for i in ("T2", "T4")]
        p_nm = (p_tot[0] - sum(m[0] for m in mon), p_tot[1] - sum(m[1] for m in mon))
        add(P, "cost_no_monitoring_low", r500(p_nm[0]), "USD", "hand calculation", PR266 + "bom.csv less lines T2 and T4",
            f"the total less the melt-pool photodiode (T2, ${r500(mon[0][0]):,}-{r500(mon[0][1]):,}) and in-situ monitoring "
            f"steps 0-6 (T4, ${r500(mon[1][0]):,}-{r500(mon[1][1]):,}); the power sensor and calibration tools (T1, T3) "
            "stay, as commissioning tools. The choice of lines is this script's: no file gives this figure", "computed",
            "cost_no_monitoring_low_usd")
        add(P, "cost_no_monitoring_high", r500(p_nm[1]), "USD", "hand calculation", PR266 + "bom.csv less lines T2 and T4",
            "", "computed", "cost_no_monitoring_high_usd")
        lo_ = bom["sub"].get("Laser & optics")
        if lo_:
            add(P, "cost_group_laser_and_optics", f"{r500(lo_[0])}-{r500(lo_[1])}", "USD", "from repo",
                PR266 + "bom.csv subsystem 'Laser & optics' (L1-L7)", "all new", "generated")
    else:
        add(P, "cost_no_monitoring_low", None, "USD", "from repo", PR266 + "bom.csv", "not read: the branch is not fetched",
            "prose", "cost_no_monitoring_low_usd")
    add(P, "cost_first_version", "about 17,000-33,000 less than the BOM", "USD", "estimate",
        PR266 + "execution-plan.md 'The short answer'",
        "the first version (the three-bar module only, by hand) leaves out 21 parts and 100.3 h of machining: the round "
        "modules, robot tooling, later monitoring steps, closed-loop hardware", "prose")
    add(P, "cost_used_parts", f"{PR266_USED[0]}-{PR266_USED[1]}", "USD", "from repo", PR266 + "cost-scenarios.md Short answer",
        "the BOM's range with the used listings taken where there is one (the laser chain above all); with cheaper "
        "same-spec catalog parts as well $86,500-146,500", "prose")
    add(P, "cost_fast_track_readme", "70,500-154,100", "USD", "from repo", "README.md Short answer ('Cost')",
        "the fast-track README's figure for PR 266's BOM, from an earlier BOM (2026-11-26 to 12-05); PR 266's branch is newer",
        "prose")
    ROW[P]["cost_source"] = PR266 + "README.md status block (2026-12-09 BOM, all new)"
    cost_plot[P] = (p_tot[0], p_tot[1], p_nm[0] if p_nm else None, p_nm[1] if p_nm else None)
    add(P, "first_coupons_low", 8, "weeks", "estimate", PR266 + "execution-plan.md §4.2 (first prints)",
        "first prints (tracks, then cubes, then three bars) of the first version, counted from the design freeze, not from "
        "today: week 8-9 with a used or borrowed single-mode laser at the shops' standard lead times. Paying for speed: "
        "week 6-8, or 4-5 if the blower comes off the path. Shop times are estimates until shops quote", "prose",
        "first_coupons_weeks_low")
    add(P, "first_coupons_high", 14, "weeks", "estimate", PR266 + "execution-plan.md §4.2 (first prints)",
        "week 13-14 waiting for a new IPG laser (10-12 weeks after the order); 15-16 at BYU with its purchase-order time",
        "prose", "first_coupons_weeks_high")
    add(P, "first_coupons_fast_track_readme", "12-15", "weeks", "estimate", "README.md §2 (table, row A)",
        "PR 266's design with used majors, swapped switches and an outsourcing split: first tracks about 11.3-13.5 weeks; "
        "from robot-build/lead-times.md (2026-11-25), older than PR 266's execution plan (2026-12-11)", "prose")
    ROW[P]["schedule_source"] = PR266 + "execution-plan.md §4.2 (weeks from the design freeze; used laser to new laser)"
    add(P, "o2_expected", "under 100, ideally about 10", "ppm", "estimate", PR266 + "README.md §4 (requirements table)",
        "pump and purge: three cycles of about 4 min reach the argon's own impurity, 1-2 ppm in theory (§3.4); the "
        "fast-track README quotes it as 1-10 ppm", "prose", "o2_expected_ppm")
    add(P, "purge_time", "about 12 (three pump cycles of about 4 min)", "min", "estimate", PR266 + "README.md §3.4",
        "dry scroll pump to 1 mbar in about 1.5 min with a throttled start", "prose", "purge_time_min")
    add(P, "laser_planned", "new IPG YLR-500-U3-SM-AC: 500 W single-mode CW, 1070 nm, air-cooled; 10-12 weeks after the "
        "order", "", "from repo", PR266 + "README.md §3.2 and §6 (line L1)",
        "its price is BOM line L1 in PR 266's README §6, not repeated here; f = 160 mm f-theta. A used single-mode laser "
        "is the execution plan's faster option", "prose", "laser_planned")
    add(P, "bed", "five build modules on zero-point clamps: Ø25, Ø50 and Ø75 (40 mm stroke), Ø50 with a 110 mm stroke, and a "
        "112 x 51 mm three-bar module; heated plate; pump-and-purge chamber; robot-served", "", "from repo",
        PR266 + "README.md §6 (line B1) and status block", "the first version in its execution plan is the 112 x 51 mm module only, "
        "worked by hand", "prose", "bed")
    add(P, "build_envelope", "Ø25 / Ø50 / Ø75 x 40 mm; Ø50 x 110 mm; 112 x 51 mm for three flat E8 bars", "", "from repo",
        PR266 + "README.md §6 (line B1)", "", "prose", "build_envelope")
    add(P, "max_build_height", 110, "mm", "from repo", PR266 + "README.md §6 (line B1)",
        "the Ø50 module with the 110 mm stroke; 40 mm on the other round modules", "prose", "max_build_height_mm")
    add(P, "smallest_powder_load", 187, "g", "from repo", PR266 + "execution-plan.md §1.1",
        "the three-bar module's smallest load, which is the whole first version (152 g dosed for three bars, about 2.9 h a "
        "build). The round modules take less: see smallest_powder_load_round_modules", "prose", "smallest_powder_load_g")
    add(P, "smallest_powder_load_round_modules", "about 20-80", "g", "estimate", PR266 + "README.md §6 (list under the total)",
        "'Ø25-53 mm builds from ~20-80 g of powder': the first concept's figure, still printed under the BOM; not re-derived "
        "for today's Ø25 / Ø50 / Ø75 modules", "prose", "smallest_powder_load_small_swap_g")
    add(P, "argon_flow_lasing", 240, "L/min", "from repo", PR266 + "execution-plan.md §1.1 (Gas) and §5.1",
        "recirculated in a sealed loop (200 + 40 L/min), not consumed; the gas-tight blower is not chosen yet", "prose",
        "argon_flow_lasing_L_min")
    add(P, "argon_per_build", "recirculated; about 42 m3 only if run once-through", "m3", "estimate",
        PR266 + "execution-plan.md §5.1 ('Volume')", "240 L/min for a 2.9 h build", "prose", "argon_per_build_m3")
    add(P, "build_time", "about 2.9 (three bars)", "h", "from repo", PR266 + "execution-plan.md §1.1", "", "prose", "build_time_h")
    add(P, "shop_hours_expected", 359.1, "h", "from repo", PR266 + "README.md (status block, 'Checked on 2026-12-09')",
        "74 machined parts with the 4th axis; the execution plan's first version is 70 parts and about 350 h. Older figures: "
        "287.3 h for 57 parts (fast-track README §1, from 2026-11-25) and 287-302 h (flat/README.md)", "prose",
        "shop_hours_expected_h")
    add(P, "shop_hours_fast_track_readme", 287.3, "h", "from repo", "README.md §1 (table, '57 machined parts')",
        "older than PR 266's branch (359.1 h, 74 parts, 2026-12-09)", "prose")
    add(P, "shop_hours_flat_parts_could_save", "45-85", "h", "estimate", "flat/README.md Short answer ('For PR 266')",
        "about 20 of its 57 machined parts could be cut flat (counted on the older 287-302 h set)", "prose")
    ROW[P]["shop_hours_source"] = PR266 + "README.md status block (2026-12-09)"

    # ---- write ---------------------------------------------------------------------------------------------------
    files = ["README.md", "out/summary.md", "out/costs.csv", "out/schedule.csv", "out/build.csv", "out/purge.csv", "parts.csv",
             "fast_track.py", "fab/out/hours.json", "fab/out/hours.md", "fab/out/plan.md", "execution-plan.md",
             "flat/README.md", "flat/out/hours_flat.json", "flat/out/plan_flat.json", "flat/out/schedule_flat.json",
             "quotes/README.md", "printed/README.md", "cad/out/progression.md", "process/README.md", "cad/out/checks.md"]
    fdates = {f: git_date("desktop-lpbf/fast-track/" + f) for f in files}
    for f in ("README.md", "cost-scenarios.md", "execution-plan.md", "decisions.md"):
        fdates[PR266 + f] = git_date("desktop-lpbf/" + f, PR266_REF)
    meta = dict(
        written_utc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        script="analysis/configurations/machines_ref.py",
        configs=CONFIGS,
        rounding="prices to the nearest $500, halves up; a price that rounds to 0 is 'under $250'",
        status_values={"from repo": "read from a repo file (read_from says whether by the script or typed from prose)",
                       "hand calculation": "arithmetic in this script on repo values",
                       "estimate": "the source itself calls it an estimate, or it is a model's prediction not yet measured"},
        read_from_values={"generated": "read by this script at run time from a generated file",
                          "prose": "typed into this script from a README or plan",
                          "computed": "computed in this script"},
        file_dates=fdates,
        paths_relative_to="desktop-lpbf/fast-track/ unless the source starts with origin/",
        disagreements=DISAGREEMENTS,
        not_found=["FT-0 smallest powder load in grams (one hand-spread layer; no figure in the files read)",
                   "PR266 powder load on today's Ø25 module (only the first concept's 'about 20-80 g' was found)"],
    )
    tmp = OUT / "results.json.tmp"
    tmp.write_text(json.dumps(dict(records=RECORDS, meta=meta), indent=1, ensure_ascii=False) + "\n")
    os.replace(tmp, OUT / "results.json")

    cols = ["config", "bed", "build_envelope", "max_build_height_mm", "smallest_powder_load_g", "laser_planned",
            "o2_expected_ppm", "argon_flow_lasing_L_min", "argon_per_build_m3", "argon_usd_per_build", "purge_time_min",
            "build_time_h",
            "cost_low_usd", "cost_high_usd", "cost_no_monitoring_low_usd", "cost_no_monitoring_high_usd", "cost_source",
            "cost_rerun_low_usd", "cost_rerun_high_usd",
            "first_tracks_weeks_low", "first_tracks_weeks_high", "first_coupons_weeks_low", "first_coupons_weeks_high",
            "first_bars_weeks_low", "first_bars_weeks_high", "schedule_source",
            "shop_hours_low_h", "shop_hours_expected_h", "shop_hours_high_h", "shop_hours_with_t3_bed_h", "shop_hours_source",
            "first_coupons_weeks_one_person_early_late", "first_coupons_weeks_two_people_early_late",
            "first_coupons_date_one_person_early", "first_coupons_date_one_person_late",
            "first_coupons_date_two_people_early", "first_coupons_date_two_people_late",
            "ft1_pieces_done_working_day_one_person", "ft1_pieces_done_working_day_two_people",
            "made_parts_cost_expected_usd",
            "flat_order_oshcut_priority_rush_usd", "flat_ship_oshcut_priority_rush_business_days",
            "flat_order_oshcut_expedited_usd", "flat_ship_oshcut_expedited_business_days",
            "flat_order_oshcut_standard_usd", "flat_ship_oshcut_standard_business_days",
            "flat_order_sendcutsend_usd", "flat_ship_sendcutsend", "pieces", "stays_machined"]
    cols.insert(cols.index("smallest_powder_load_g") + 1, "smallest_powder_load_small_swap_g")
    tmp = OUT / "machines.csv.tmp"
    with open(tmp, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        wr.writeheader()
        for c in CONFIGS:
            wr.writerow({k: ("" if ROW[c].get(k) is None else ROW[c].get(k)) for k in cols})
    os.replace(tmp, OUT / "machines.csv")
    tmp = OUT / "disagreements.csv.tmp"
    with open(tmp, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=["what", "one_file", "another_file", "newer", "used_here"])
        wr.writeheader()
        for x in DISAGREEMENTS:
            wr.writerow(dict(what=x["what"], one_file=x["a"], another_file=x["b"], newer=x["newer"], used_here=x["used"]))
    os.replace(tmp, OUT / "disagreements.csv")
    # The plots and the README's short table show what configurations.csv shows: fast_track.py on today's parts.csv
    # and fab hours where the in-memory re-run worked, the committed out/ of 2026-12-10 otherwise. (The 2026-12-10
    # values stay in the cost_low / cost_high and first_*_low / _high records and in the cost_dec10_* columns.)
    cost_tab, sched_tab = dict(cost_plot), dict(sched_plot)
    sched_tab["FT-1T3 coupons"] = ms[(A1, "FIRST COUPONS")]
    if rerun:
        for cfg, opt in opt_of.items():
            rr = rerun[opt]
            rm = rr["groups"].get("Monitoring", (0, 0))
            cost_tab[cfg] = (rr["low_r"], rr["high_r"], rr["low"] - rm[0], rr["high"] - rm[1])
        rr = rerun["FT1"]
        rm = rr["groups"].get("Monitoring", (0, 0))
        t_lo, t_hi, t_mon = t3_delta(parts, T3_ONLY_TODAY)
        cost_tab["FT-1-d40"] = (rr["low"] - t_lo, rr["high"] - t_hi, rr["low"] - t_lo - (rm[0] - t_mon[0]),
                                rr["high"] - t_hi - (rm[1] - t_mon[1]))
    if resched:
        for key, alt, t in (("FT-0", A0, "FIRST TRACKS"), ("FT-1-d40", A1, "FIRST COUPONS"), ("FT-1T3", A1, "FIRST BARS"),
                            ("FT-1V", AV, "FIRST COUPONS"), ("FT-1T3 coupons", A1, "FIRST COUPONS")):
            d = resched[alt][t]
            sched_tab[key] = (d[2] / 5, d[3] / 5)
    write_readme(meta, cost_tab, sched_tab, cf, cum, rerun, resched, (A0, A1, AV), ms)
    if plots:
        make_plots(cost_tab, sched_tab, cf)
    print(f"{len(RECORDS)} records -> {OUT / 'results.json'}")
    return cost_plot, sched_plot


# ----------------------------------------------------------------------------------------------------------------
# where two files disagree (both values, and which is newer; dates are in meta.file_dates)
# ----------------------------------------------------------------------------------------------------------------
DISAGREEMENTS = [
    dict(what="cost totals of FT-0 / FT-1 / FT-1V",
         a="README.md §3.8 and Short answer: $24,500-41,000 / $37,500-61,500 / $44,000-66,000 (text of 2026-12-09)",
         b="out/costs.csv and out/summary.md: $28,500-46,000 / $42,000-66,500 / $48,000-70,500 (re-run 2026-12-10)",
         newer="out/costs.csv; and parts.csv is newer still (2026-12-11): fast_track.py run in memory on it gives "
               "$29,000-46,500 / $42,500-67,500 / $49,000-71,500",
         used="out/costs.csv, with the in-memory re-run in the cost_rerun columns"),
    dict(what="cost without monitoring",
         a="README.md §3.8: $19,500-34,500 / $32,000-53,500 / $38,500-58,000",
         b="out/summary.md: $22,500-38,500 / $35,000-57,500 / $41,500-62,000",
         newer="out/summary.md", used="out/costs.csv (same as out/summary.md)"),
    dict(what="weeks to the milestones",
         a="README.md Short answer: FT-0 tracks 2.4-6.9; FT-1 tracks 3.2-9.0, coupons 4.2-11.0, bars 4.6-12.0; FT-1V coupons "
           "5.2-13.9 (its §2 table still has round 3's 4.9-12.8 for FT-1V)",
         b="out/summary.md and out/schedule.csv: 2.5-6.8; 3.2-8.9, 4.2-10.9, 4.6-11.9; FT-1V 5.2-13.8",
         newer="out/schedule.csv; fab/out/hours.json is newer still: fast_track.py run in memory on it gives 2.6-7.1; "
               "3.4-9.3, 4.4-11.3, 4.8-12.3; FT-1V 5.4-14.2",
         used="out/schedule.csv"),
    dict(what="first coupons, by which analysis",
         a="fast_track.py's forward pass (out/summary.md): 4.2-10.9 weeks at 5-8 shop hours a working day",
         b="flat/out/plan_flat.md on the progression network with one to three people in the shop: machined 5.5 (1 person) or 3.5 (2 people) at "
           "the early end and 6.6-6.9 at the late end; flat 3.4 or 2.8, and 6.6. execution-plan.md §4.2: week 5, counting "
           "the laser's return-window check and the fire code's permit steps",
         newer="all three are current; they model different things (shop throughput ranges; staffing; approvals)",
         used="out/schedule.csv for the machine rows, flat/out for the made-parts rows, the execution plan as a record"),
    dict(what="build time of a 10 mm build on the Ø40 bed",
         a="out/build.csv: 1.19-1.84 h, scanning and spreading only, with 8-15 s a layer for the recoat (fast_track.py's "
           "round-1 estimate, regenerated 2026-12-09)",
         b="process/README.md §R3.3 and README.md Short answer: 0.60 h with no dwell, 0.8-1.6 h with the dwell and the block "
           "20 K under the plate, 1.5-3.0 h with the block at the set point (round 3, CAD v2)",
         newer="process/README.md is the later analysis; out/build.csv is the later file",
         used="process/README.md §R3.3, as the README's Short answer does"),
    dict(what="argon a build on the Ø40 bed",
         a="out/build.csv: 2.1-3.2 m3 for 10 mm and 3.1-4.7 m3 for 15 mm (27 L/min for the whole build, plus the purge)",
         b="README.md §3.4: 1.6-3.0 m3 while building 15 mm with a 5 L/min hold in dwells, plus about 0.4 m3 while the plate "
           "heats and 0.06-0.18 m3 for the purge (round 2's simulated builds; the purge since issue 493); about three times "
           "that without the low flow in dwells",
         newer="out/build.csv is the later file; they assume different flows in the dwells",
         used="out/build.csv, with the README's figure in the note"),
    dict(what="shop hours to FT-1, all machined (low / expected / high)",
         a="README.md §3.9, flat/README.md and flat/out/hours_flat.json: 81.3 / 165.4 / 248.2 h (40 kinds of piece); the "
           "README also prints 81-164 and 81-166",
         b="fab/out/hours.md and hours.json: 87.7 / 171.8 / 256.8 h (43 kinds of piece)",
         newer="fab/out/hours.json (re-run 2026-12-11 15:47 UTC; the flat study is of 04:27 UTC the same day)",
         used="fab/out/hours.json for the machine rows; the flat study's own pair for machined against flat"),
    dict(what="FT-1 first coupons on the fab's calendar, all machined (1 person / 2 people / 2 people at the high hours)",
         a="README.md §3.9 and §7, flat/README.md, execution-plan.md §4.1: 5.5 / 3.5 / 4.6 weeks",
         b="fab/out/plan.md: 5.7 / 3.6 / 4.7 weeks", newer="fab/out/plan.md (2026-12-11)",
         used="flat/out (5.5 / 3.5), so that machined and flat are like for like; fab/out/plan.md recorded"),
    dict(what="PR 266's cost",
         a="fast-track README.md Short answer: $70.5k-154.1k",
         b="PR 266's branch README.md, bom.csv and cost-scenarios.md: $123,500-196,000 (71 lines, 2026-12-09); "
           "$90,000-152,000 with used parts", newer="PR 266's branch", used="PR 266's branch"),
    dict(what="PR 266's shop hours",
         a="fast-track README.md §1: 287.3 h, 57 machined parts; flat/README.md: 287-302 h",
         b="PR 266's branch README.md: 359.1 h, 74 machined parts (2026-12-09); its execution plan's first version: 70 parts, "
           "about 350 h", newer="PR 266's branch", used="PR 266's branch"),
    dict(what="PR 266's weeks to first prints",
         a="fast-track README.md §2 row A: first tracks 11.3-13.5, first coupons 12-15 weeks (used majors; "
           "robot-build/lead-times.md, 2026-11-25)",
         b="PR 266's execution-plan.md §4 (2026-12-11): week 8-9 from the design freeze with a used laser, 13-14 with a new "
           "one (15-16 at BYU); 6-8 paying for speed",
         newer="PR 266's execution-plan.md", used="PR 266's execution plan: 8-14 weeks from the design freeze"),
    dict(what="PR 266's O2 target",
         a="fast-track README.md: 1-10 ppm by pump-purge",
         b="PR 266's README.md §4: under 100 ppm, ideally about 10; three pump cycles reach 1-2 ppm in theory",
         newer="PR 266's branch", used="PR 266's README"),
    dict(what="this checkout's copy of PR 266's documents",
         a="desktop-lpbf/README.md and cost-scenarios.md in this checkout (2026-12-10 and 2026-11-20)",
         b="the same files on origin/claude/issue-260-20261113-2332 (2026-12-11 and 2026-12-09); decisions.md and "
           "execution-plan.md exist only there", newer="the branch", used="the branch"),
]


def write_readme(meta, cost_plot, sched_plot, cf, cum, rerun, resched, alts, ms):
    A0, A1, AV = alts
    d = meta["file_dates"]

    def money(lo, hi):
        return f"${r500(lo):,}-{r500(hi):,}"

    L = []
    L.append("# Machines and made parts: reference numbers for the configuration comparison\n")
    L.append("For PR 294, 2026-12-11. One row per machine (`FT-0`, `FT-1-d40`, `FT-1T3`, `FT-1V`, `PR266`) and per made-parts "
             "route (`FT-1-machined`, `FT-1-flat`), collected from files already in the repo by "
             "[`machines_ref.py`](../../../configurations/machines_ref.py). Nothing here is a new analysis, nothing has been "
             "bought or built, and no price is a held quote.\n")
    L.append("| File | What it is |\n|---|---|\n"
             "| `results.json` | every number as a record: config, metric, value, unit, status, source, note, and `read_from` "
             "(`generated`: read by the script from a generated file; `prose`: typed from a README or plan; `computed`: "
             "arithmetic in the script) |\n"
             "| `machines.csv` | one row per configuration, units in the column names |\n"
             "| `disagreements.csv` | where two files give different numbers: both, which is newer, which is used here |\n"
             "| `../plots/machines-cost-range.png` | cost range by machine |\n"
             "| `../plots/machines-weeks-to-first-coupons.png` | weeks to the first result by machine |\n"
             "| `../plots/machines-shop-hours.png` | shop hours, machined against flat |\n")
    L.append("## The table in short\n")
    L.append("| Config | Cost (nearest $500) | Without monitoring | First result | Bed and build | Expected O₂ | Argon while "
             "lasing | Shop hours, low / expected / high |\n|---|---|---|---|---|---|---|---|")

    def sh(state):
        c = cum[state]
        return f"{c['low']:.0f} / {c['h']:.0f} / {c['high']:.0f}"

    c = cost_plot
    L.append(f"| FT-0 | {money(*c['FT-0'][:2])} | {money(*c['FT-0'][2:])} | tracks at {rng(*sched_plot['FT-0'])} weeks; no "
             f"coupons | Ø40 plate, hand-spread single layers | 100-1000 ppm (flow purge) | 27 L/min | {sh('FT-0')} |")
    L.append(f"| FT-1-d40 | {money(*c['FT-1-d40'][:2])} (hand calculation) | {money(*c['FT-1-d40'][2:])} | coupons at "
             f"{rng(*sched_plot['FT-1-d40'])} weeks | Ø40 disc, 15 mm builds, 30 g a 10 mm build | "
             f"100-1000 ppm | 27 L/min, 2.1-3.2 m³ a 10 mm build | {sh('FT-1')} |")
    L.append(f"| FT-1T3 | {money(*c['FT-1T3'][:2])} | {money(*c['FT-1T3'][2:])} | coupons at {rng(*sched_plot['FT-1T3 coupons'])} "
             f"weeks on the Ø40, bars at {rng(*sched_plot['FT-1T3'])} | 112 × 51 mm plate, three E8 bars 11 mm tall, 164 g "
             f"smallest load (15 g in its Ø25 sleeve) | 100-1000 ppm | 86 L/min, about 15 std m³ a build | {sh('FT-1T3')} |")
    L.append(f"| FT-1V | {money(*c['FT-1V'][:2])} | {money(*c['FT-1V'][2:])} | coupons at {rng(*sched_plot['FT-1V'])} weeks | "
             f"the Ø40 bed in a 12 in. vacuum cube | under 100 ppm (pump-purge) | 27 L/min | {sh('FT-1V')} |")
    nm266 = money(*c["PR266"][2:]) + " (hand calculation)" if c["PR266"][2] else "not read"
    L.append(f"| PR266 | {money(*c['PR266'][:2])} all new ($90,000-152,000 with used parts) | {nm266} | first prints 8-14 weeks "
             "after the design freeze (used laser to new laser) | Ø25 / Ø50 / Ø75 modules, a 110 mm stroke, a 112 × 51 mm "
             "three-bar module | under 100, ideally about 10 ppm | 240 L/min, recirculated | 359 (74 machined parts) |")
    m_, f_ = cf["FT-1"]["machined"], cf["FT-1"]["flat"]
    L.append(f"| FT-1-machined | shop time only | | first coupons Tue Jan 12 2027 with two people, Wed Jan 27 with one "
             f"(early end) | all {cf['FT-1']['n']} kinds of piece to the first coupons milled or turned | | | "
             f"{m_[0]:.0f} / {m_[1]:.0f} / {m_[2]:.0f} |")
    L.append(f"| FT-1-flat | flat order $1,500-2,500 at OSH Cut (ships in 4 to 2 business days), $1,500 at SendCutSend | | "
             f"first coupons Wed Jan 6 2027 with two people, Mon Jan 11 with one (early end) | {cf['FT-1']['flat_n']} of "
             f"{cf['FT-1']['n']} cut flat; 9 stay machined to the first coupons | | | {f_[0]:.0f} / {f_[1]:.0f} / {f_[2]:.0f} |")
    L.append("")
    L.append("## Sources\n")
    L.append("Paths are under `desktop-lpbf/fast-track/`. The date is each file's last commit.\n")
    L.append("| Source | Last commit | Used for |\n|---|---|---|")
    used = [("out/costs.csv", "cost totals and the monitoring group (generated by `fast_track.py` from `parts.csv`)"),
            ("out/summary.md", "the same totals, FT-1T3's argon a build, the shop-throughput cases"),
            ("out/schedule.csv", "weeks to first tracks, coupons and bars (forward pass, 5-8 shop hours a working day)"),
            ("out/build.csv", "the Ø40 bed's powder and argon a build"), ("out/purge.csv", "purge times at 20 L/min"),
            ("process/README.md", "the Ø40 bed's build time with the dwell (§R3.3)"),
            ("parts.csv", "the lines FT-1 carries only for the three-bar bed; the laser's own line"),
            ("fab/out/hours.json", "shop hours by state, all machined; the reviewed case"),
            ("fab/out/plan.md", "the fab's own calendar"),
            ("flat/out/hours_flat.json", "machined against flat, hours"),
            ("flat/out/plan_flat.json", "machined against flat, weeks by people"),
            ("flat/out/schedule_flat.json", "machined against flat, calendar dates"),
            ("quotes/README.md", "flat-part order totals and ship days (instant quotes, read 2026-12-11, no account, nothing ordered)"),
            ("README.md", "beds, envelopes, O₂, purge CFD, build times; its cost and week figures are older than `out/`"),
            ("execution-plan.md", "first coupons in week 5 with the approval steps counted"),
            ("flat/README.md", "what stays machined, the critical path"), ("printed/README.md", "the four pieces that could be printed")]
    for f, w in used:
        L.append(f"| `{f}` | {d.get(f, '')[:10]} | {w} |")
    for f, w in (("README.md", "PR 266's cost, laser, modules, O₂ target, shop hours"),
                 ("cost-scenarios.md", "PR 266 with used parts"), ("execution-plan.md", "PR 266's weeks to first prints, powder, argon")):
        L.append(f"| `{PR266}{f}` | {d.get(PR266 + f, '')[:10]} | {w} |")
    L.append("")
    L.append("## Where two files disagree\n")
    L.append("| What | One file | Another | Newer | Used here |\n|---|---|---|---|---|")
    for x in DISAGREEMENTS:
        L.append(f"| {x['what']} | {x['a']} | {x['b']} | {x['newer']} | {x['used']} |")
    L.append("")
    L.append("## Assumptions\n")
    L.append("- **`FT-1-d40`'s cost is a hand calculation.** `parts.csv` has one FT-1 column, and since 2026-12-09 it carries the "
             "three-bar bed with the Ø40 as a hand swap. The Ø40-only figure is FT-1's total less the lines it carries only "
             "for the three-bar bed (the longer recoater stage, 9 cartridges, the 86 L/min regulator, flowmeter and plumbing, "
             "the second cylinder, the T3 stock, wire EDM and shop time, the 8 mm lens), with the Ø40's parts put back where "
             "one replaces another. The list is in `machines_ref.py` (`T3_ONLY`) and in the record's note.\n"
             "- **`FT-1-d40` and `FT-1T3` are one machine at two stages.** The first coupons come off the Ø40 bed either way; "
             "the three-bar bed goes in after them, so `FT-1T3`'s first-coupon weeks equal `FT-1-d40`'s and its own milestone "
             "is the first bars.\n"
             "- **Costs** are the BOM's low and high ends with the used laser chain and its chiller, shop time at $65 an hour "
             "(the low hours at the low end, the expected hours at the high end), and a glovebox at the high end only. They "
             "are rounded to the nearest $500, each line on its own. A different laser changes line L1 (and L10, the "
             "chiller): `cost_line_laser_L1` gives the planned laser's own line.\n"
             "- **Weeks** count from the day the orders go out, in working days divided by 5. The early end takes the low shop "
             "hours at 8 shop hours a working day; the late end the full hours at 5.\n"
             "- **`PR266`'s weeks count from its design freeze,** which is not today: its plan lists what has to close first. "
             "Its low end assumes a used or borrowed laser and its high end a new one. Its cost is its whole BOM, all new; with "
             "the used listings its notes found it is $90,000-152,000.\n"
             "- **Machined against flat** uses the flat study's own pair of numbers, on the 62 kinds of piece it screened, so "
             "that the two routes are like for like. The machine rows use the fab's newest hours.\n"
             "- **Made-parts cost** is in-house hours at $65 an hour, plus the flat order for the flat route. Stock is not "
             "counted in either.\n")
    L.append("## Limits\n")
    L.append("- Nothing has been bought, built, quoted by a person or measured. O₂ levels, purge times and build times are "
             "model results or estimates.\n"
             "- The flat-part prices are instant quotes read on 2026-12-11 with no account; they were valid until 17:30 UTC "
             "that day and are rounded to the nearest $500 here. The exact figures are in `quotes/README.md`.\n"
             "- `out/` was generated on 2026-12-10, before `parts.csv` and `fab/out/hours.json` changed on 2026-12-11. The "
             "`cost_rerun_*` columns and the `*_rerun` records give `fast_track.py`'s result on today's files, computed in "
             "memory; `out/` itself was not regenerated here. The short table above, the three plots and "
             "`configurations.csv` show those re-run values for the fast-track rows (the 2026-12-10 values are up to $1,000 "
             "and 0.4 weeks lower, and are in the `cost_low`, `cost_high` and `first_*_low` / `_high` records).\n"
             "- Not found: `FT-0`'s powder load in grams (one hand-spread layer), and the powder load of `PR266`'s Ø25 module as "
             "drawn today.\n"
             "- `PR266` without monitoring is its BOM less two lines chosen in the script (T2, the melt-pool photodiode, and "
             "T4, in-situ monitoring steps 0-6); no file gives that figure.\n"
             "- The README's Short answer and §3.8 still print the 2026-12-09 totals.\n")
    L.append("## Re-running\n")
    L.append("```\n/tmp/venv/bin/python desktop-lpbf/fast-track/analysis/configurations/machines_ref.py\n```\n")
    tmp = OUT / "README.md.tmp"
    tmp.write_text("\n".join(L))
    os.replace(tmp, OUT / "README.md")


def make_plots(cost_plot, sched_plot, cf):
    """Three plots, 1920 x 1080 px, no text under 20 pt. One hue for the fast-track machines and gray for the full
    machine, which is there for reference; blue and orange for machined against flat, with every value labeled
    (orange alone is under 3:1 against white)."""
    BLUE, ORANGE, GRAY, INK = st.C["blue"], st.C["orange"], st.C["gray"], "#222222"
    VAL = 24

    # ---- 1. cost range by machine ----------------------------------------------------------------------------
    rows = [("FT-0\nhand-spread bench", cost_plot["FT-0"][:2], BLUE),
            ("FT-1, Ø40 bed", cost_plot["FT-1-d40"][:2], BLUE),
            ("FT-1T3, three-bar bed", cost_plot["FT-1T3"][:2], BLUE),
            ("FT-1V, vacuum cube", cost_plot["FT-1V"][:2], BLUE),
            ("Full machine (PR 266),\nwith used parts", PR266_USED, GRAY),
            ("Full machine (PR 266),\nall new", cost_plot["PR266"][:2], GRAY)]
    f, ax = st.fig()
    for i, (name, (lo, hi), col) in enumerate(rows):
        ax.barh(i, (r500(hi) - r500(lo)) / 1000, left=r500(lo) / 1000, height=0.52, color=col, zorder=3)
        ax.text(r500(hi) / 1000 + 4, i, f"${r500(lo):,}–{r500(hi):,}", va="center", ha="left", fontsize=VAL, color=INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=st.TICK + 2)
    ax.invert_yaxis()
    ax.set_xlim(0, 262)
    ax.set_xticks(range(0, 251, 50))
    ax.set_xlabel("Parts and shop time, thousand US dollars")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.text(0.985, 0.955, "Low to high end of each parts list,\nmonitoring set included, nearest $500.\n"
            "Fast track: a used laser chain.", transform=ax.transAxes, ha="right", va="top", fontsize=st.NOTE + 1,
            color=INK, linespacing=1.35)
    lo_ft = min(r500(cost_plot[c][0]) for c in ("FT-0", "FT-1-d40", "FT-1T3", "FT-1V"))
    hi_ft = max(r500(cost_plot[c][1]) for c in ("FT-0", "FT-1-d40", "FT-1T3", "FT-1V"))
    ax.set_title(f"Fast-track machines: ${lo_ft:,}–{hi_ft:,}.\nFull machine: ${PR266_USED[0]:,}–{r500(cost_plot['PR266'][1]):,}.")
    st.save(f, "machines-cost-range.png")

    # ---- 2. weeks to the first result by machine ---------------------------------------------------------------
    rows = [("FT-0\nfirst tracks", [sched_plot["FT-0"]], BLUE, None),
            ("FT-1, Ø40 bed\nfirst coupons", [sched_plot["FT-1-d40"]], BLUE, None),
            ("FT-1T3, three-bar bed\nfirst bars", [sched_plot["FT-1T3"]], BLUE, None),
            ("FT-1V, vacuum cube\nfirst coupons", [sched_plot["FT-1V"]], BLUE, None),
            ("Full machine (PR 266)\nfirst prints", [(8, 9), (13, 14)], GRAY, "8–9 with a used laser,\n13–14 with a new one")]
    f, ax = st.fig()
    ax.axvspan(3, 6, color="#D9D9D9", alpha=0.55, zorder=1, lw=0)
    ax.text(4.5, -0.62, "3–6 week goal", ha="center", va="center", fontsize=st.NOTE + 2, color=INK)
    for i, (name, segs, col, label) in enumerate(rows):
        for lo, hi in segs:
            ax.barh(i, hi - lo, left=lo, height=0.5, color=col, zorder=3)
        lo, hi = segs[0][0], segs[-1][1]
        ax.text(hi + 0.3, i, label or f"{lo:.1f}–{hi:.1f} weeks", va="center", ha="left", fontsize=VAL, color=INK,
                linespacing=1.3)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=st.TICK + 2)
    ax.set_ylim(len(rows) - 0.45, -0.95)
    ax.set_xlim(0, 20.5)
    ax.set_xticks(range(0, 21, 2))
    ax.set_xlabel("Weeks after the orders go out (full machine: after its design freeze)")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.text(0.985, 0.975, "Each bar runs from the fastest case\nto the slowest: shop hours a day,\ndeliveries and approvals.",
            transform=ax.transAxes, ha="right", va="top", fontsize=st.NOTE + 1, color=INK, linespacing=1.35)
    c = sched_plot["FT-1-d40"]
    ax.set_title(f"First coupons: FT-1 in {c[0]:.1f}–{c[1]:.1f} weeks,\nthe full machine in 8–14")
    st.save(f, "machines-weeks-to-first-coupons.png")

    # ---- 3. shop hours, machined against flat ------------------------------------------------------------------
    groups = [(f"To first coupons\n(FT-1, {cf['FT-1']['n']} kinds of piece)", cf["FT-1"]),
              (f"With the three-bar bed\n(FT-1T3, {cf['FT-1T3']['n']} kinds of piece)", cf["FT-1T3"])]
    f, ax = st.fig()
    w = 0.34
    for gi, (name, d) in enumerate(groups):
        for si, (key, col, lab) in enumerate((("machined", BLUE, "Every piece machined in the shop"),
                                              ("flat", ORANGE, "With laser-cut flat parts"))):
            lo, ex, hi = d[key]
            x = gi + (si - 0.5) * (w + 0.03)
            ax.bar(x, ex, width=w, color=col, zorder=3, label=lab if gi == 0 else None)
            ax.plot([x, x], [lo, hi], color=INK, lw=3.5, zorder=4, solid_capstyle="butt")
            for yv in (lo, hi):
                ax.plot([x - 0.045, x + 0.045], [yv, yv], color=INK, lw=3.5, zorder=4)
            ax.text(x, hi + 9, f"{ex:.0f} h", ha="center", va="bottom", fontsize=30, fontweight="bold", color=INK)
            ax.text(x + 0.065, (ex + hi) / 2 if hi - ex > 40 else hi - 4, f"{lo:.0f}–{hi:.0f}", ha="left", va="center",
                    fontsize=st.NOTE + 1, color=INK)
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels([g[0] for g in groups], fontsize=st.TICK + 2)
    ax.set_xlim(-0.62, 1.62)
    ax.set_ylim(0, 470)
    ax.set_ylabel("In-house shop hours")
    ax.grid(axis="x", visible=False)
    ax.tick_params(axis="x", length=0)
    ax.legend(loc="upper left", title="Bar: expected hours. Line: low to high allowances.", title_fontsize=st.NOTE + 1,
              alignment="left")
    m_, f_ = cf["FT-1"]["machined"], cf["FT-1"]["flat"]
    ax.set_title(f"Flat parts halve the shop hours to first coupons:\n{m_[1]:.0f} h machined, {f_[1]:.0f} h flat")
    st.save(f, "machines-shop-hours.png")


if __name__ == "__main__":
    main(plots="--no-plots" not in sys.argv)
