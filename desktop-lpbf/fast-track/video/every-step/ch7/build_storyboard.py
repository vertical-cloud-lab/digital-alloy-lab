#!/usr/bin/env python3
"""Chapter 7 of the every-step video (issue 476): operation, one full build on FT-1.

The build is the process worker's first-coupon program (desktop-lpbf/fast-track/process/out/build_first_coupons_15mm.npz:
five coupons, 15 mm tall, 500 layers of 30 um on the Ø40 bed), from the powder lot to the powder back in its can.

Writes storyboard.json and the charts in assets/ from:
- ftctl, the supervisor (desktop-lpbf/fast-track/control/ftctl/config.py, its README), and a simulated run of this build:
  `python -m ftctl simulate --state FT-1 --bed d40 --height 15` (its summary is kept in sim-15mm-d40.json; --sim reruns it);
- the process worker's files (process/out/scan_program.json, rtc4.json, build_times_v2.csv, the NPZ);
- the maintenance plan's per-build tasks and times (desktop-lpbf/reliability/maintenance-plan.md);
- parts.csv (the safety kit's lines), the fast-track README (§3.3-3.7a) and the CAD README (the lid);
- the v4 assembly video (clips) and, for the robot study, PR 474's branch (origin/claude/feed-piston-20261216).
Every number on screen is read from those files here, or is written next to the file it comes from.

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch7/build_storyboard.py             # charts + storyboard
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch7/build_storyboard.py --no-charts
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch7/build_storyboard.py --sim       # rerun ftctl's sim
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
REL = HERE.relative_to(ROOT)
ASSETS = HERE / "assets"
FT = ROOT / "desktop-lpbf/fast-track"
CTL = FT / "control"
PROC = FT / "process"
V4 = FT / "video/v4"
TMP = Path("/tmp/es/ch7")
BRANCH_474 = "origin/claude/feed-piston-20261216"
SIM_JSON = HERE / "sim-15mm-d40.json"

# ------------------------------------------------------------------------------------------------------ the data
sys.path.insert(0, str(CTL))
from ftctl import config as ftcfg  # noqa: E402
from ftctl import faults as ftfaults  # noqa: E402

CFG = ftcfg.Config()
CFG_SRC = (CTL / "ftctl/config.py").read_text().splitlines()
N_CODES = len(list(ftfaults.Code))


def cfg(group, name):
    """(value, tag): the value from config.py; 'estimate' if its comment says so, else 'source'."""
    val = getattr(getattr(CFG, group), name) if group else getattr(CFG, name)
    line = next(ln for ln in CFG_SRC if re.match(rf"\s+{name}: ", ln))
    return val, ("estimate" if "estimate" in line.lower() else "source")


O2_START, O2_START_T = cfg("gas", "o2_start_ppm")
O2_TRIP, O2_TRIP_T = cfg("gas", "o2_trip_ppm")
O2_HOLD, O2_HOLD_T = cfg("gas", "o2_hold_timeout_s")
PURGE_LPM, PURGE_LPM_T = cfg("gas", "purge_flow_Lpm")
BUILD_LPM, BUILD_LPM_T = cfg("gas", "build_flow_Lpm")
IDLE_LPM, IDLE_LPM_T = cfg("gas", "idle_flow_Lpm")
HEAT_BELOW, HEAT_BELOW_T = cfg("gas", "heat_below_ppm")
TRACE_PCT, TRACE_PCT_T = cfg("gas", "trace_open_below_pct")
SETTLE, _ = cfg("gas", "trace_settle_s")
VENT_LPM, VENT_LPM_T = cfg("gas", "vent_flow_Lpm")
OPEN_O2, OPEN_O2_T = cfg("gas", "open_o2_ppm")
ROOM, ROOM_T = cfg("gas", "room_alarm_pct")
SET_C, SET_T = cfg("thermal", "setpoint_C")
BAND_K, BAND_T = cfg("thermal", "ready_band_K")
HOLD_S, HOLD_S_T = cfg("thermal", "ready_hold_s")
HEAT_TO, HEAT_TO_T = cfg("thermal", "heat_timeout_s")
DWELL_K, DWELL_K_T = cfg("thermal", "dwell_band_K")
DWELL_MAX, DWELL_MAX_T = cfg("thermal", "dwell_max_s")
SOFT_C, SOFT_T = cfg("thermal", "soft_limit_C")
LIMIT_C, LIMIT_T = cfg("thermal", "limit_C")
AIR_HOLD, AIR_HOLD_T = cfg("thermal", "box_air_hold_C")
AIR_FAULT, AIR_FAULT_T = cfg("thermal", "box_air_fault_C")
WARN_C, WARN_T = cfg("thermal", "window_warn_C")
FAULT_C, FAULT_T = cfg("thermal", "window_fault_C")
OPEN_C, OPEN_C_T = cfg("thermal", "open_plate_C")
LAYER_MM, _ = cfg("motion", "layer_mm")
START_MM, START_MM_T = cfg("motion", "piston_build_start_mm")
TRAVEL_MM, _ = cfg("motion", "piston_travel_mm")
SPREAD_V, SPREAD_V_T = cfg("motion", "spread_speed")
RETURN_V, RETURN_V_T = cfg("motion", "return_speed")
SETTLE_S, _ = cfg("motion", "settle_s")
POLL_S = CFG.poll_s
PARK_L, PARK_R = ftcfg.PARKS["d40"]
DOSE_D40 = ftcfg.DOSE_S["d40"]
CHOKE_D40 = ftcfg.CHOKE_S["d40"]
DOSE_T3 = ftcfg.DOSE_S["t3"]
FIELD_D40 = ftcfg.scan_field("FT-1", "d40")


def run_sim():
    """ftctl's simulated build of this program on the Ø40 (26 s); keeps a trimmed summary next to this script."""
    TMP.mkdir(parents=True, exist_ok=True)
    out = TMP / "sim"
    subprocess.run([sys.executable, "-m", "ftctl", "simulate", "--state", "FT-1", "--bed", "d40", "--height", "15",
                    "--out", str(out), "--name", "coupons15"], cwd=CTL, check=True, stdout=subprocess.DEVNULL)
    s = json.load(open(out / "coupons15-summary.json"))
    ev = [json.loads(ln) for ln in open(out / "coupons15-events.jsonl")]
    keep = {k: s[k] for k in ("result", "layers_done", "height_mm", "times_s", "layer_period_s", "scan_s", "recoat_s",
                              "dwell_s", "energy_J", "sim")}
    first = {}
    for e in ev:
        key = f"{e['kind']}:{e['code']}"
        if key not in first and e["kind"] in ("info", "heaters", "state", "prompt", "armed", "recipe"):
            first[key] = {"t": round(e["t"], 1), "text": e["text"]}
    keep["first_events"] = first
    keep["br_rule"] = next(e["text"] for e in ev if e["code"] == "BR_RULE")
    keep["command"] = ("cd desktop-lpbf/fast-track/control && python -m ftctl simulate --state FT-1 --bed d40 "
                       "--height 15 --out /tmp/es/ch7/sim --name coupons15")
    keep["program"] = "desktop-lpbf/fast-track/process/out/build_first_coupons_15mm.npz"
    SIM_JSON.write_text(json.dumps(keep, indent=1) + "\n")


SIM = json.load(open(SIM_JSON)) if SIM_JSON.exists() else None

PROG = json.load(open(PROC / "out/scan_program.json"))
PSETS = PROG["psets"]
NOM, WIDE, SLOW = PSETS["nominal"], PSETS["wide"], PSETS["slow"]
RTC4 = json.load(open(PROC / "out/rtc4.json"))
BT2 = list(csv.DictReader(open(PROC / "out/build_times_v2.csv")))
_bt = next(r for r in BT2 if r["stroke_case"].startswith("v2 parks") and r["accel_mm_s2"] == "1000.0"
           and r["v_spread_mm_s"] == "40.0" and r["build_mm"] == "15.0")
BT_NODWELL = float(_bt["no_dwell_h"])
BT_SET = [float(_bt[f"block at set point, A {a}: h"]) for a in ("0.3", "0.45", "0.6")]
BT_20K = [float(_bt[f"block 20 K below, A {a}: h"]) for a in ("0.3", "0.45", "0.6")]
BT_SET_S = float(_bt["block at set point, A 0.45: s a layer"])
BT_20K_S = float(_bt["block 20 K below, A 0.45: s a layer"])
BT_NODWELL_S = 6.47           # process/README.md §R3.3, "Seconds a layer", no dwell

# the maintenance plan's per-build and daily tasks: (check, cause, time)
PLAN = (ROOT / "desktop-lpbf/reliability/maintenance-plan.md").read_text()


def plan_table(after: str, before: str | None = None):
    s = PLAN.split(after, 1)[1]
    if before:
        s = s.split(before, 1)[0]
    rows = []
    for ln in s.splitlines():
        if ln.startswith("| ") and not ln.startswith("| Check") and not ln.startswith("|---"):
            rows.append([c.strip() for c in ln.strip().strip("|").split("|")])
        elif rows and not ln.startswith("|"):
            break
    return rows


def minutes(t: str):
    m = re.match(r"(\d+)(?:-(\d+))? min", t)
    return (0, 0) if not m else (int(m.group(1)), int(m.group(2) or m.group(1)))


P_DAILY = plan_table("## Daily, on days the machine runs", "## Every build")
P_BEFORE = plan_table("**Before**", "**During**")
P_AFTER = plan_table("**After**", "## Weekly")


def plan_min(rows, word):
    """The plan's time for the row whose check starts with (or contains) `word`."""
    r = next(r for r in rows if r[0].startswith(word) or word in r[0])
    return minutes(r[2])


T_DAILY_START = tuple(sum(minutes(r[2])[i] for r in P_DAILY if not r[0].startswith("End of day")) for i in (0, 1))
T_SLIDE = plan_min(P_BEFORE, "Fit a clean cover slide")
T_CORD = plan_min(P_BEFORE, "Look at the blade")
T_GAP = plan_min(P_BEFORE, "Vacuum the gap")
T_POWDER = plan_min(P_BEFORE, "Powder:")
T_ARGON = plan_min(P_BEFORE, "Argon:")
T_COOL = plan_min(P_BEFORE, "Cooling:")
T_PLATE = plan_min(P_BEFORE, "The plate is bead-blasted")
T_SIEVE = plan_min(P_AFTER, "Recover and sieve")
T_WIPE = plan_min(P_AFTER, "Wipe the box")
T_LOG = plan_min(P_AFTER, "Log any stop")

# parts.csv: the safety kit and the glovebox (public catalog prices)
PARTS = {r["id"]: r for r in csv.DictReader(open(FT / "parts.csv"))}


def price(pid):
    r = PARTS[pid]
    lo, hi = float(r["unit_low"]), float(r["unit_high"])
    f = lambda v: f"${v:,.0f}" if v >= 100 else f"${v:,.2f}".replace(".00", "")   # noqa: E731
    return f(lo) if lo == hi else f"{f(lo)}–{f(hi)[1:]}"


# the v4 assembly video: clips of the parts, and its narration cues for the close-ups after each chapter's events
TL = json.load(open(V4 / "out/timeline.json"))
CUES = json.load(open(V4 / "out/narration_cues.json"))


def v4(ch: int, first: str, last: str | None = None, caption: str = "", lead: float = 0.0, max_s: float = 14.0):
    evs = TL[str(ch)]["ev"]
    a = next(e for e in evs if first in e["title"])
    b = a if last is None else next(e for e in evs if last in e["title"] and e["t0"] >= a["t0"])
    t0 = max(0.0, a["t0"] - lead)
    t1 = min(b["t1"], t0 + max_s)
    return {"type": "clip", "path": f"desktop-lpbf/fast-track/video/v4/out/chapters/ch{ch}-720p.mp4",
            "t0": round(t0, 2), "t1": round(t1, 2), "crop": "v4",
            "caption": caption or f"From the assembly video (v4, chapter {ch})"}


def cue(ch: int, start: str) -> float:
    return next(c["t"] for c in CUES[str(ch)] if c["text"].startswith(start))


V4_LEN = {"6": 496.34, "7": 318.63}   # ffprobe of v4/out/chapters/ch6-720p.mp4 and ch7-720p.mp4


def closeup(ch: int, a: str, b: str | None, caption: str, max_s: float = 14.0, speed: float = 1.0,
            skip: float = 0.0):
    """A stretch of v4's close-up after chapter ch's assembly: from the cue starting `a` (plus skip seconds) to the
    cue starting `b` (or the chapter's end)."""
    t0 = cue(ch, a) + skip
    t1 = cue(ch, b) if b else V4_LEN[str(ch)] - 0.1
    t1 = min(t1, t0 + max_s)
    v = {"type": "clip", "path": f"desktop-lpbf/fast-track/video/v4/out/chapters/ch{ch}-720p.mp4",
         "t0": round(t0, 2), "t1": round(t1, 2), "crop": "v4", "caption": caption}
    if speed != 1.0:
        v["speed"] = speed
    return v


# ------------------------------------------------------------------------------------------------------ the steps
# The people's steps of one build with their times (minutes). Times from the maintenance plan are its estimates; the
# others are this chapter's estimates (README). Each row: (phase, label, lo, hi, source of the time)
PLAN_SRC = "maintenance-plan.md"
STEPS = [
    ("prep", "Start of day: room O₂, cooling, argon, log", *T_DAILY_START, PLAN_SRC),
    ("prep", "PPE on: coat, gloves, respirator", 3, 5, "ch7 estimate"),
    ("prep", "Powder weighed out in the glovebox", 10, 20, "ch7 estimate"),
    ("prep", "Lid open: beam-tube half-shells out", 2, 4, "ch7 estimate"),
    ("prep", "Hopper filled", 5, 10, "ch7 estimate"),
    ("prep", "Fresh blasted substrate disc fitted", 5, 10, "ch7 estimate"),
    ("prep", "Clean cover slide", *T_SLIDE, PLAN_SRC),
    ("prep", "Blade cord looked over", *T_CORD, PLAN_SRC),
    ("prep", "Piston gap vacuumed, full stroke", *T_GAP, PLAN_SRC),
    ("prep", "Plate is matte; argon and cooling", T_PLATE[0] + T_ARGON[0] + T_COOL[0],
     T_PLATE[1] + T_ARGON[1] + T_COOL[1], PLAN_SRC),
    ("prep", "Lid closed, shells back, decay check", 3, 5, "ch7 estimate"),
    ("prep", "Program loaded, checked, started", 2, 5, "ch7 estimate"),
    ("after", "Respirator on; lid opened; look", 4, 8, "ch7 estimate"),
    ("after", "Recover and sieve the powder", *T_SIEVE, PLAN_SRC),
    ("after", "Disc and coupons lifted out", 5, 10, "ch7 estimate"),
    ("after", "Wipe the box down wet", *T_WIPE, PLAN_SRC),
    ("after", "Powder and waste put away", 5, 10, "ch7 estimate"),
    ("after", "Build log, lot record", *T_LOG, PLAN_SRC),
]
PREP = (sum(s[2] for s in STEPS if s[0] == "prep"), sum(s[3] for s in STEPS if s[0] == "prep"))
AFTER = (sum(s[2] for s in STEPS if s[0] == "after"), sum(s[3] for s in STEPS if s[0] == "after"))
DOSECAL = (40, 60)      # ch7 estimate: 18 weighed strokes, then 20 dose-and-spread cycles, each weighed

# powder for this build
LAYER_G = 0.050          # control/ftctl/commission.py layer_mass_g: one 30 um layer on the Ø40 in AlSi10Mg
TARGET_G = 0.100         # commission.dose_calibration's target, 2 layers' worth
FT_POWDER_G = 45         # fast-track README §3.3: a 15 mm build takes about 45 g at a 1.8x dose (fast_track.py)
HOPPER_CM3, BULK = 30, 1.40   # README §3.3 (~30 cm³); powder-deposit.md §6 (1.40 g/cm³)
HOPPER_G = 42            # analysis/out/configurations/configurations_long.csv: hopper_capacity_alsi10mg 42 g
OVERFLOW_CM3 = 12        # powder-deposit.md §6: the Ø40's 12 cm³ overflow slot


def h_m(s):
    """seconds -> '4 h 21 min' or '14.6 min'."""
    m = s / 60
    if m < 60:
        return f"{m:.1f} min"
    return f"{int(m // 60)} h {int(round(m % 60)):02d} min"


# ------------------------------------------------------------------------------------------------------ the charts
BG, FG, DIM, GRID = "#0d1117", "#e6edf3", "#8b949e", "#30363d"
C_PERSON, C_MACHINE, C_THIRD = "#e76624", "#338ced", "#00a888"   # dataviz dark slots, validated on #0d1117
TAGC = {"source": "#3fb950", "model": "#58a6ff", "estimate": "#d29922", "gap": "#f85149"}


def fig(w=13.0, h=8.8):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": FG, "axes.labelcolor": FG,
                         "xtick.color": DIM, "ytick.color": FG, "axes.edgecolor": GRID})
    f = plt.figure(figsize=(w, h), dpi=100, facecolor=BG)
    return plt, f


def save(plt, f, name):
    f.savefig(ASSETS / name, dpi=100, facecolor=BG)
    plt.close(f)


def foot(f, text, y=0.02):
    f.text(0.015, y, text, color=DIM, fontsize=15, ha="left", va="bottom")


def chart_timeline():
    """The build day: the person's steps, ftctl's states (the simulation), and the robot's lane (empty)."""
    import matplotlib.patches as mp
    plt, f = fig(18.4, 8.8)
    ax = f.add_axes([0.12, 0.20, 0.86, 0.62], facecolor=BG)
    t = SIM["times_s"]
    prep_h = (PREP[0] + PREP[1]) / 2 / 60
    m0 = prep_h
    segs = [("purge", t["purge_s"]), ("heat", t["heat_s"]), ("arm", t["home_s"] + 6.0),
            ("500 layers", t["build_s"]), ("cool", t["cooldown_s"]), ("vent", t["vent_s"])]
    x = m0
    above = []
    for name, s in segs:
        w = s / 3600
        ax.barh(1, w, left=x, height=0.5, color=C_MACHINE, edgecolor=BG, lw=2)
        if w > 0.6:
            ax.text(x + w / 2, 1, name, ha="center", va="center", fontsize=20, color=BG, weight="bold")
        elif name != "arm":
            above.append((x + w / 2, f"{name}\n{s / 60:.0f} min"))
        x += w
    ax.text(m0, 0.62, f"purge {t['purge_s'] / 60:.0f} min,\nheat {t['heat_s'] / 60:.0f} min", ha="left", va="top",
            fontsize=16, color=FG)
    xv, lv = above[-1]
    ax.text(xv, 0.62, lv, ha="center", va="top", fontsize=16, color=FG)
    m1 = x
    after_h = (AFTER[0] + AFTER[1]) / 2 / 60
    ax.barh(2, prep_h, left=0, height=0.5, color=C_PERSON, edgecolor=BG, lw=2)
    ax.text(prep_h / 2, 2, "prep", ha="center", va="center", fontsize=20, color=BG, weight="bold")
    arm_t = m0 + (t["purge_s"] + t["heat_s"]) / 3600
    ax.barh(2, 0.12, left=arm_t, height=0.5, color=C_PERSON, edgecolor=BG, lw=1)
    ax.annotate("arm: SAFETY RESET,\nLASER START", (arm_t + 0.06, 2.27), (arm_t + 0.35, 2.62), fontsize=17, color=FG,
                arrowprops=dict(arrowstyle="-", color=DIM))
    ax.barh(2, m1 - arm_t - 0.12, left=arm_t + 0.12, height=0.5, color="none", edgecolor=DIM, lw=1.5, hatch="//")
    ax.text((arm_t + m1) / 2, 2, "watching: rule not written", ha="center", va="center", fontsize=18, color=FG,
            bbox=dict(boxstyle="round,pad=0.2", fc=BG, ec="none"))
    ax.barh(2, after_h, left=m1, height=0.5, color=C_PERSON, edgecolor=BG, lw=2)
    ax.text(m1 + after_h / 2, 2, "unload", ha="center", va="center", fontsize=20, color=BG, weight="bold")
    ax.text(0.1, -0.05, "no robot in FT-1's design", va="center", fontsize=20, color=DIM, style="italic")
    ax.set_yticks([0, 1, 2])
    ax.set_yticklabels(["Robot", "ftctl\n(the machine)", "Person"], fontsize=21)
    end = m1 + after_h
    ax.set_xlim(0, end + 0.2)
    ax.set_ylim(-0.6, 2.9)
    ax.set_xticks(range(0, int(end) + 1))
    ax.tick_params(axis="x", labelsize=19)
    ax.set_xlabel("Hours from the start of the day", fontsize=20)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    hs = [mp.Patch(color=C_PERSON, label="a person (estimates)"),
          mp.Patch(color=C_MACHINE, label="ftctl, simulated (model)")]
    f.legend(handles=hs, loc="upper left", ncol=2, frameon=False, fontsize=19, bbox_to_anchor=(0.12, 0.97))
    f.text(0.98, 0.93, f"start to safe-to-open {t['total_s'] / 3600:.1f} h; the day ≈ {end:.1f} h",
           fontsize=19, color=FG, ha="right")
    foot(f, "Machine: ftctl simulate --bed d40 --height 15, block at the set point (20 K below: ~1.6 h of layers). "
            "People: maintenance-plan.md and ch7 estimates.")
    save(plt, f, "timeline.png")
    return end


def chart_layer_time():
    plt, f = fig()
    ax = f.add_axes([0.36, 0.17, 0.58, 0.68], facecolor=BG)
    sc, rc, dw = SIM["scan_s"]["mean"], SIM["recoat_s"]["mean"], SIM["dwell_s"]["mean"]
    rows = [("ftctl's simulation\n(block at the set point)", [(sc, C_MACHINE, "scan"), (rc, C_THIRD, "recoat"),
                                                              (dw, C_PERSON, "dwell")]),
            ("FE layer, block at\nthe set point (A 0.45)", [(BT_SET_S, DIM, "")]),
            ("FE layer, block\n20 K below (A 0.45)", [(BT_20K_S, DIM, "")]),
            ("No dwell: scan\nand recoat only", [(BT_NODWELL_S, DIM, "")])]
    for i, (lab, parts) in enumerate(rows):
        y = len(rows) - 1 - i
        x = 0
        for v, c, name in parts:
            ax.barh(y, v, left=x, height=0.6, color=c, edgecolor=BG, lw=2)
            if name and v > 8:
                ax.text(x + v / 2, y, f"{name} {v:.1f} s", ha="center", va="center", fontsize=19, color=BG,
                        weight="bold")
            elif name:
                ax.text(x + v / 2, y + 0.36, f"{name}\n{v:.1f} s", ha="center", va="bottom", fontsize=17, color=FG)
            x += v
        ax.text(x + 0.6, y, f"{x:.1f} s", va="center", fontsize=21, color=FG)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=19)
    ax.set_xlim(0, 38)
    ax.set_ylim(-0.5, len(rows) - 0.1)
    ax.tick_params(axis="x", labelsize=18)
    ax.set_xlabel("Seconds a layer", fontsize=19)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    f.text(0.36, 0.92, "One layer of the 15 mm build, Ø40 bed", fontsize=24, color=FG, weight="bold")
    foot(f, "Top: ftctl's simulated build (sim-15mm-d40.json). Others: process/out/build_times_v2.csv\n"
            "(thermal FE, +10 K band) and process/README.md §R3.3", y=0.015)
    save(plt, f, "layer-time.png")


def decode_layers():
    import numpy as np
    z = np.load(PROC / "out/build_first_coupons_15mm.npz", allow_pickle=True)
    seg = np.cumsum(z["seg_delta_um"].astype(np.int64), axis=0) / 1000.0     # delta-coded by column, um -> mm
    return seg, z["kind"], z["part"], z["layer_ptr"], json.loads(str(z["meta"]))


def chart_layers():
    """Layers 1 and 2 of the program: every 6th hatch line (they are 0.1 mm apart), all contours."""
    import numpy as np
    import matplotlib.patches as mp
    seg, kind, part, ptr, meta = decode_layers()
    plt, f = fig()
    names = [p["name"] for p in meta["parts"]]
    for j, k in enumerate((0, 1)):
        ax = f.add_axes([0.02 + j * 0.49, 0.12, 0.47, 0.72], facecolor=BG)
        a, b = ptr[k], ptr[k + 1]
        s, kd = seg[a:b], kind[a:b]
        ax.add_patch(mp.Circle((0, 0), 39.8 / 2, fc="#21262d", ec=DIM, lw=2))
        ax.add_patch(mp.Circle((0, 0), 15.0, fc="none", ec=DIM, lw=1, ls="--"))
        h = s[kd == 0][::6]
        for x0, y0, x1, y1 in h:
            ax.plot([x0, x1], [y0, y1], color=C_PERSON, lw=0.9)
        for x0, y0, x1, y1 in s[kd == 1]:
            ax.plot([x0, x1], [y0, y1], color=FG, lw=1.4)
        for p in meta["parts"]:
            ax.text(p["cx"], p["cy"], p["name"], ha="center", va="center", fontsize=22, color=FG, weight="bold",
                    bbox=dict(boxstyle="round,pad=0.25", fc=BG, ec="none", alpha=0.9))
        ax.set_xlim(-21, 21)
        ax.set_ylim(-21, 21)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(f"Layer {k + 1} of {len(ptr) - 1}", fontsize=23, color=FG, pad=8)
    f.text(0.5, 0.93, f"A starting set: {NOM['hatch']} mm hatch · B wide: {WIDE['hatch']} mm · "
                      f"C slow: {SLOW['v_hatch'] / 1000:g} m/s · d, e: starting set",
           ha="center", fontsize=19, color=FG)
    foot(f, "process/out/build_first_coupons_15mm.npz: every 6th hatch line drawn (they are 0.1 mm apart),\n"
            "contours in white; dashed: the Ø30 build area; the hatch turns 67° a layer", y=0.015)
    save(plt, f, "layers.png")


def media_474(slot):
    """PR 474's MuJoCo sequence (the dose-chamber variant on the T3) as an MP4, and one reach-test still, in /tmp."""
    TMP.mkdir(parents=True, exist_ok=True)
    base = "desktop-lpbf/fast-track/feed-piston/out/mujoco/"
    out = {}
    for name in ("sequence_t3_piston.gif", "robot_access_hopper_refill_lance_door21.png"):
        dst = ASSETS / "robot-reach-lance.png" if name.endswith(".png") else TMP / name
        if not dst.exists():
            data = subprocess.run(["git", "show", f"{BRANCH_474}:{base}{name}"], cwd=ROOT, capture_output=True)
            if data.returncode != 0:
                continue
            dst.write_bytes(data.stdout)
        out[name] = dst
    gif = TMP / "sequence_t3_piston.gif"
    mp4 = TMP / "feed_piston_t3_x2.mp4"                        # the 6.3 s GIF played twice, at real time
    if gif.exists() and not mp4.exists():
        with slot("ch7 GIF to MP4"):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "1", "-i", str(gif), "-movflags",
                            "faststart", "-pix_fmt", "yuv420p", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", str(mp4)],
                           check=True)
    return mp4 if mp4.exists() else None


def clip_len(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def charts():
    ASSETS.mkdir(exist_ok=True)
    chart_timeline()
    chart_layer_time()
    chart_layers()


# ------------------------------------------------------------------------------------------------------ the beats
A = f"{REL}/assets"
BEATS: list[dict] = []
SECTION = [""]


def F(k, v, tag=None):
    d = {"k": k, "v": str(v)}
    if tag:
        d["tag"] = tag
    return d


def beat(heading, say, visual, facts=(), gap="", min_s=0):
    b = {"id": f"7.{len(BEATS) + 1:04d}", "section": SECTION[0], "heading": heading,
         "say": " ".join(say.split()), "visual": visual, "facts": list(facts), "gap": gap}
    if min_s:
        b["min_s"] = min_s
    for fct in b["facts"]:
        if re.search(r"\d", fct["v"]) and "tag" not in fct:
            print(f"UNTAGGED {b['id']}: {fct}", file=sys.stderr)
    BEATS.append(b)


def img(name, caption="", full=False):
    v = {"type": "image", "path": f"{A}/{name}"}
    if caption:
        v["caption"] = caption
    if full:
        v["full"] = True
    return v


def rimg(path, caption="", full=False):
    """A figure that already lives in the repo (relative to the repository root), or one under /tmp/es/ch7."""
    assert (ROOT / path).exists() or Path(path).exists(), path
    v = {"type": "image", "path": path}
    if caption:
        v["caption"] = caption
    if full:
        v["full"] = True
    return v


def lst(title, rows):
    return {"type": "list", "title": title, "rows": [dict(text=r[0], **({"value": r[1]} if len(r) > 1 and r[1] else {}),
                                                          **({"tag": r[2]} if len(r) > 2 and r[2] else {}))
                                                     for r in rows]}


def tbl(title, cols, rows, tags=None, full=False):
    v = {"type": "table", "title": title, "cols": cols, "rows": rows}
    if tags:
        v["tags"] = tags
    if full:
        v["full"] = True
    return v


def title(text, sub=""):
    return {"type": "title", "text": text, "sub": sub}


def sec(s):
    SECTION[0] = s


def build_beats(day_h: float, fp_clip: Path | None):
    t = SIM["times_s"]
    fe = SIM["first_events"]
    purge_m, heat_m = t["purge_s"] / 60, t["heat_s"] / 60
    ready_m = t["ready_from_start_s"] / 60
    build_h = t["build_s"] / 3600
    cool_m, vent_m, total_h = t["cooldown_s"] / 60, t["vent_s"] / 60, t["total_s"] / 3600
    trace_m, heat_on_m = fe["info:TRACE_SAMPLE"]["t"] / 60, fe["heaters:ON"]["t"] / 60
    argon_m3 = SIM["sim"]["argon_used_L"] / 1000
    laser_min = SIM["sim"]["laser_on_s"] / 60
    period, scan_s, recoat_s, dwell_s = (SIM["layer_period_s"]["mean"], SIM["scan_s"]["mean"],
                                         SIM["recoat_s"]["mean"], SIM["dwell_s"]["mean"])
    n_turned = int(re.search(r"(\d+) vector", SIM["br_rule"]).group(1))
    safe_txt = fe["state:SAFE_TO_OPEN"]["text"]                # "O2 19.5 %, plate 42 C"
    plate_open = re.search(r"plate (\d+) C", safe_txt).group(1)
    n_layers = SIM["layers_done"]
    l1 = RTC4["layer1"]
    need_g = n_layers * TARGET_G
    excess_g = n_layers * (TARGET_G - LAYER_G)
    v6_end = TL["6"]["ev"][-1]["t1"]                         # the close-up starts where v4 ch6's assembly ends
    v7_end = TL["7"]["ev"][-1]["t1"]

    # ---------------------------------------------------------------------------------------------- opening
    sec("Chapter 7")
    beat("Operation",
         "Chapter seven: operation. One full build on FT-1, from loading the powder to putting it away. Every step a "
         "person takes is on screen, in order, with its tools, settings, checks and time. Where a step isn't designed "
         "or written yet, a red banner says so.",
         title("7 · Operation", "One full build on FT-1: powder in, five coupons out, powder away"))
    beat("The build: five coupons, 15 mm tall",
         f"The build is the first-coupon program: five cubes on the 40 mm plate. Three 10 mm cubes try the starting "
         f"set, a wider hatch and a slower speed; two 5 mm cubes use the starting set. {n_layers} layers of 30 microns "
         f"make them 15 mm tall, in AlSi10Mg.",
         {"type": "clip", "path": "desktop-lpbf/fast-track/video/v4/out/chapters/ch6-720p.mp4",
          "t0": round(v6_end + 0.1, 2), "t1": round(cue(6, "The hopper goes back"), 2), "crop": "v4",
          "caption": "The program, as v4's FT-1 close-up draws it"},
         [F("build_first_coupons_15mm.npz", "the program", "source"), F("Coupons", "3 × 10 mm, 2 × 5 mm", "source"),
          F("Height", f"15 mm, {n_layers} layers", "source"), F("Layer", f"{LAYER_MM * 1000:.0f} µm", "source"),
          F("Plate", "Ø39.8 mm, the Ø40 bed", "source"), F("Alloy", "AlSi10Mg", "source")], min_s=6)
    beat("Who does what",
         "A trained person does every step that touches powder, plates or parts. The supervisor, ftctl, runs the "
         "machine from the purge to safe-to-open, but a person must be there to arm it. FT-1 has no robot: its "
         "design leaves robot features for later.",
         tbl("Who does each part of a build", ["Steps", "Who"],
             [["Powder: drying, weighing, filling, sieving, storage", "a trained person"],
              ["Plate, cover slide, blade, lid, decay check", "a trained person"],
              ["Recipe check, purge, heat, home", "ftctl"],
              ["Arming: SAFETY RESET, LASER START", "a person at the machine"],
              ["500 layers, cool-down, vent, safe to open", "ftctl"],
              ["Watching the build", "a person: the rule isn't written"],
              ["Opening, depowdering, removal, cleaning", "a trained person"],
              ["Any step at all", "no robot in FT-1's design"]],
             ["", "", "", "", "", "gap", "", "source"]),
         [F("Machine", "ftctl, from purge to safe to open"), F("Hands", "a trained person"),
          F("Robot", "none: 'robot features later'", "source"), F("Source", "fast-track README")], min_s=9)
    beat("The day at a glance",
         f"Here is the whole day: an hour or more of hands-on work before the start. Then the machine's own run: "
         f"{ready_m:.0f} minutes to purge and heat, about {build_h:.1f} hours of layers, and {cool_m + vent_m:.0f} "
         f"minutes to cool and vent. Then another hour or so to get the parts and the powder out. About "
         f"{day_h:.0f} hours in all.",
         img("timeline.png", full=True), min_s=10)
    beat("What other chapters cover",
         "Chapter six set up what this build relies on: the dose method, the hot piston test and the first "
         "coupons. Chapter eight covers the checks around each build in depth, and what to do when something "
         "fails.",
         lst("Where else to look",
             [("Commissioning, the dose method, rung 4's first coupons", "chapter 6"),
              ("Per-build checks in depth, faults and recovery", "chapter 8"),
              ("Testing the coupons: density and acceptance", "not designed", "gap")]),
         [F("This chapter", "one routine build"), F("Bed", "Ø40; the T3 where noted", "source")])

    # ---------------------------------------------------------------------------------------------- before the day
    sec("The day before")
    beat("The night before: dry the powder",
         "For aluminum, water matters more than oxygen. So the lot to be used is dried in a vacuum oven ahead of "
         "time, the night before, and loaded dry. The drying in the repo is Edison's: under vacuum, about 200 °C, "
         "for two hours.",
         lst("Drying the lot",
             [("Vacuum oven, ahead of time (the night before)", "", ""),
              ("Under vacuum, about 200 °C", "2 h", "source"),
              ("Then sealed until it is loaded", "", ""),
              ("A vacuum oven in parts.csv", "none", "gap")]),
         [F("Setting", "vacuum, ~200 °C, 2 h", "source"), F("Why", "water, then hydrogen porosity"),
          F("Time", "overnight, unattended", "estimate"), F("Who", "a trained person")],
         gap="Not in parts.csv: the vacuum oven")
    beat("The lot and its record",
         "FT-1's powder is held to a specification: 20 to 63 microns, few fines, little oxygen. Every lot gets "
         "flow and density measured, and its record logs its time in air. FT-1's first lots set the "
         "specification's provisional numbers.",
         lst("What FT-1's powder is held to",
             [("Size", "20–63 µm", "source"),
              ("Over 63 µm, by sieve", "≤ 5 wt%", "source"),
              ("Under 20 µm, by laser diffraction", "≤ 5 vol%", "source"),
              ("Oxygen", "≤ 0.10 %", "source"),
              ("Flow and density", "every lot", "source"),
              ("Time in air", "logged", "source")]),
         [F("Spec", "PR 266's powder-spec.md", "source"), F("A lot over the fines cap", "development builds only"),
          F("FT-1's builds", "development builds")],
         gap="Not in this branch: powder-spec.md, which holds the lot record's form (§8)")
    beat("Enough argon for the build",
         f"Check the argon before the day starts. In ftctl's simulation this build uses about "
         f"{argon_m3:.1f} cubic meters. The plan wants the build's argon plus 30 percent on the manifold, and a full "
         f"cylinder standing by. Each cylinder is strapped to the wall twice.",
         v4(6, "Harris two-cylinder header", "regulator, 0-145 psig", caption="The two-cylinder header and its "
            "regulator (v4)"),
         [F("This build", f"{argon_m3:.1f} m³", "model"), F("15 mm builds a cylinder", "about 2–4, size 300", "model"),
          F("On the manifold", "build + 30 %", "estimate"), F("Straps", "2 a cylinder, at ⅓ and ⅔", "source"),
          F("Time", f"{T_ARGON[0]} min", "estimate")],
         gap="Not designed yet: the manifold's pressure transducers that the plan reads")

    # ---------------------------------------------------------------------------------------------- start of the day
    sec("Start of the day")
    daily = [(r[0].split(";")[0].replace(" (*ftctl*)", "").replace("Start of day: ", ""), r[2].split(",")[0],
              "estimate") for r in P_DAILY if not r[0].startswith("End of day")]
    beat("Start of the day: four checks",
         "Once a day, before anything else: the room oxygen monitor reads about 20.9 percent and passes its "
         "self-test. The cooling runs before the laser is switched on. Count the full argon cylinders. Read the "
         "filter's pressure drop and yesterday's log.",
         lst("Start of the day (maintenance plan)", daily),
         [F("Time", f"{T_DAILY_START[0]} min", "estimate"), F("Room O₂ alarm", f"{ROOM:g} %", ROOM_T),
          F("Monitor", "Macurco OX-6", "source"), F("Who", "a trained person")], min_s=7)
    beat("Power up: the PC, the Pi, the stages",
         "Switch on the control cabinet, the PC and the Pi. ftctl connects to the scan card, the laser and the Pi's "
         "inputs and outputs. The Pi reads the slow signals twenty times a second, and the key stays off for now.",
         rimg("desktop-lpbf/fast-track/control/diagrams/signal-flow.png", caption="Signal flow (control README §1.4)"),
         [F("Connected", "scan card, laser, I/O node", "model"), F("Slow signals", "20 Hz from the Pi", "source"),
          F("Poll", f"every {POLL_S:g} s", "source"), F("Key", "off until arming"),
          F("Time", "5 min", "estimate")])
    beat("PPE for powder",
         "Before the powder comes out: a flame-resistant lab coat, nitrile gloves, and a half-face respirator with "
         "P100 filters, after a fit test. The parts list says goggles go with the respirator, but has no goggles. Nitrile insulates the hand, "
         "so the can and the scoop are bonded with cables instead.",
         lst("Powder PPE (parts.csv)",
             [("Flame-resistant lab coat, Nomex IIIA", price("S15"), "source"),
              ("Nitrile gloves, 6 mil, powder-free (carton)", price("S16"), "source"),
              ("Half-face respirator", price("S13"), "source"),
              ("P100 filters, 2 a pack", price("S14"), "source"),
              ("Goggles, worn with the respirator", "no line", "gap"),
              ("Heat-resistant gloves, to 500 °F", "2 pairs", "source")]),
         [F("Fit test", "medical clearance, then yearly", "source"), F("Time", "3–5 min", "estimate"),
          F("Respirator required?", "open with EHS", "gap")],
         gap="Open with EHS: respirator required or voluntary, the FR coat, grounding the person; goggles have no line")

    # ---------------------------------------------------------------------------------------------- powder
    sec("Powder into the hopper")
    beat("How much powder this build takes",
         f"One 30 micron layer on the 40 mm plate is 50 milligrams. Each stroke doses two layers' worth, so "
         f"{n_layers} layers take about {need_g:.0f} grams; the design's sizing says {FT_POWDER_G}. At 1.4 grams "
         f"per cubic centimeter, that is over 30 cubic centimeters.",
         lst("Powder for 500 layers on the Ø40",
             [("One 30 µm layer, AlSi10Mg", f"{LAYER_G:.3f} g", "model"),
              ("Dose a stroke: two layers' worth", f"{TARGET_G:.3f} g", "source"),
              (f"{n_layers} strokes", f"≈ {need_g:.0f} g", "model"),
              ("fast_track.py, 1.8× dose", f"≈ {FT_POWDER_G} g", "model"),
              ("Bulk density", f"{BULK:.2f} g/cm³", "source"),
              ("Volume", f"≈ {FT_POWDER_G / BULK:.0f}–{need_g / BULK:.0f} cm³", "model")]),
         [F("Weigh out", f"{FT_POWDER_G}–{need_g:.0f} g", "model"), F("Tool", "bronze scoop, a balance"),
          F("Where", "the glovebox", "source")])
    beat("Will one hopper last 500 layers?",
         f"The 40 mm hopper holds about {HOPPER_CM3} cubic centimeters, about {HOPPER_G} grams: a little less than "
         f"this build needs. And about {excess_g:.0f} grams of excess goes to the overflow, more than its "
         f"{OVERFLOW_CM3} cubic centimeter slot holds. Neither a refill nor emptying the overflow mid-build is written.",
         lst("The hopper and the overflow, for a 15 mm build",
             [("Hopper, Ø40", f"~{HOPPER_CM3} cm³ ≈ {HOPPER_G} g", "source"),
              ("The build needs", f"{FT_POWDER_G}–{need_g:.0f} g", "model"),
              ("Excess to the overflow, 500 strokes", f"≈ {excess_g:.0f} g ≈ {excess_g / BULK:.0f} cm³", "estimate"),
              ("Overflow slot, Ø40", f"{OVERFLOW_CM3} cm³", "source"),
              ("T3: README says no refill; powder.md says one", "conflict", "gap")]),
         [F("Refill mid-build", "not written", "gap"), F("Empty the overflow", "not written", "gap"),
          F("Placeholder", "«AL_STROKES» unfilled", "gap")],
         gap="Not checked: whether the Ø40's hopper and overflow last a 15 mm build without a stop")
    beat("In the glovebox: weigh it out",
         "The lot's can opens only in the glovebox. Bond the can to the frame, scoop the build's powder into a "
         "closed transfer can with the bronze scoop, and weigh it. Close the lot's can before taking anything out.",
         lst("Powder handling kit (parts.csv)",
             [("Inert glovebox, if the lab has none free", price("P1"), "source"),
              ("Bonding: retracting cable, two clamps; ground wires", price("S17"), "source"),
              ("Bronze scoop and spatula, non-sparking", price("S18"), "source"),
              ("Steel cans with lids, 1 gal (in S21)", "34", "source"),
              ("A balance", "not in parts.csv", "gap")]),
         [F("Time", "10–20 min", "estimate"), F("PPE", "coat, gloves, respirator"),
          F("Glovebox", "the lab's, if one is free", "gap")],
         gap="Open: whether the lab has a glovebox free; not in parts.csv: a balance")
    beat("Open the lid: the beam tube comes off first",
         "The lid can't open with the beam tube in place. Slide the tube's two half-shells out sideways, which opens "
         "the beam-tube switch. Undo the two quarter-turn latches. The lid swings up only 25 degrees, so its front "
         "edge rises about 12 centimeters.",
         rimg("desktop-lpbf/fast-track/img/cad-door-open-ft-1.png", caption="Lid open, half-shells out (an older CAD render at 24°; it swings free to 25°)"),
         [F("Half-shells slide", "−x 54 mm, +x 60 mm", "model"), F("Latches", "2, quarter-turn", "source"),
          F("Lid opens", "25°, camera on or unclipped", "model"), F("Front edge", "124.8 mm up", "model"),
          F("Time", "2–4 min", "estimate"), F("CAD README", "'tight for plate changes'", "source")])
    beat("Fill the hopper",
         "The hopper rides on the recoater carriage inside the box. How it gets filled isn't written: through the "
         "25 degree lid, or taken off its carriage to the glovebox. Either way, it holds about 30 cubic "
         "centimeters, and feeds through a one and a half millimeter slit.",
         v4(6, "Ø40 hopper and blade (MK-08, M3): onto the machine", "4 x M3 socket head",
            caption="The Ø40 hopper going onto its carriage (v4)"),
         [F("Hopper", f"~{HOPPER_CM3} cm³", "source"), F("Slit", "1.5 mm, lips 1.0 mm up", "source"),
          F("Fixing", "2 × M3 to the carriage", "source"), F("Time", "5–10 min", "estimate"),
          F("Method", "not written", "gap")],
         gap="Not written: how the hopper is filled, in the box or off its carriage in the glovebox")
    beat("Time in air, and spills",
         "From the moment the transfer can opens, the powder is in air: note the time. A spill is swept with the "
         "bronze dustpan and horsehair brushes into a steel pail, never blown with compressed air, and never "
         "washed: water on aluminum fines gives off hydrogen.",
         rimg("desktop-lpbf/fast-track/img/cad-safety-inside.png",
              caption="Inside the strip doors: extinguisher, spill kit, powder cabinet (CAD)"),
         [F("Spill kit", price("S19"), "source"), F("Class D agent", "50 lb pail", "source"),
          F("Class D extinguisher", price("S3"), "source"), F("Time in air", "logged", "source"),
          F("Response", "not written for FT-1", "gap")],
         gap="Not written: FT-1's spill response (PR 266's fire steps: E-stop, leave, call 911)")
    beat("The lot goes back sealed",
         "Close the lot's can in the glovebox and put it back in the steel cabinet. The cabinet in the kit is rated "
         "for flammable liquids, so EHS picks the final one. Anyone storing 5 pounds of powder or more notifies the "
         "local emergency response agency and keeps a written plan.",
         lst("Storage",
             [("Double-wall steel cabinet and 34 steel cans", price("S21"), "source"),
              ("Cabinet choice", "EHS decides", "gap"),
              ("Notify and plan at", "≥ 5 lb", "source"),
              ("Powder kept", "small inventory", "source")]),
         [F("Rule", "NFPA 660 22.10.1.1", "source"), F("Time", "2 min", "estimate")])

    # ---------------------------------------------------------------------------------------------- dose
    sec("The dose for this lot")
    beat("A new lot: calibrate the dose",
         "A lot's first build on a bed starts with a calibration on the machine. The plate sits level with the "
         "well top, so everything a stroke lets out lands in the overflow cup. Six pulse lengths, three strokes "
         "each, and the cup is weighed after every stroke.",
         rimg("desktop-lpbf/fast-track/video/every-step/ch6/assets/dose.png", caption="The calibration's doses "
              "(chapter 6)"),
         [F("Pulses", "0, 0.03, 0.06, 0.11, 0.16, 0.25 s", "source"), F("Strokes", "6 × 3 = 18", "source"),
          F("One layer, Ø40", f"{LAYER_G:.3f} g", "model"), F("Target", f"{TARGET_G:.3f} g", "source"),
          F("When", "each lot's first build, per bed", "source"), F("Time", f"{DOSECAL[0]}–{DOSECAL[1]} min", "estimate")])
    beat("Weighing each dose",
         "The routine reads the cup's gain after each stroke, from a balance under the cup or the cup emptied onto "
         "one. The powder study asks for a scale reading 0.01 grams. The parts list has none, and how the cup is "
         "emptied, in air or under argon, isn't written.",
         lst("The weighing",
             [("What is weighed", "the cup's gain a stroke", "source"),
              ("Resolution asked for", "0.01 g", "source"),
              ("On a 0.1 g dose, that is", "10 %", "model"),
              ("Balance in parts.csv", "none", "gap"),
              ("Cup emptied in air or under argon", "not written", "gap")]),
         [F("Routine, commission.py", "dose_calibration"), F("Sets", "nothing by itself")],
         gap="Not in parts.csv: the balance; not written: how the cup is emptied, in air or under argon")
    beat("Pick the pulse; check the lot doesn't run free",
         f"The pulse for 0.1 grams is read between the two that bracket it; by the DEM, the base lot needs about "
         f"{DOSE_D40:g} seconds. If strokes with no pulse let out more than 25 milligrams, the lot runs free through "
         f"the slit, and the backup shutter goes on. The person types the pulse into ftctl.",
         img("dose-pick.png") if (ASSETS / "dose-pick.png").exists() else
         lst("Reading the result",
             [("Pulse for the target, interpolated", f"DEM: ~{DOSE_D40:g} s", "model"),
              ("No-pulse strokes over half a layer", "> 0.025 g", "source"),
              ("Then", "fit the shutter (qty 0)", "source"),
              ("Where the pulse goes", "DOSE_S, by hand", "source")]),
         [F("Ø40 default", f"{DOSE_D40:g} s (DEM, not measured)", "model"), F("Brake, then choke", f"{CHOKE_D40:g} s", "model"),
          F("316L", "runs free: shutter", "model"), F("Shutter", "parts.csv M3s, qty 0", "source")])
    beat("Confirm: 20 dose-and-spread cycles",
         "Then 20 full cycles with the new pulse: dose, spread, lower the plate one layer, and weigh what reaches the "
         "cup. The spread of those weights must be under 15 percent. The powder from all of this is sieved like any "
         "recovered powder.",
         closeup(6, "With the new one and a half", "Then the laser", "One dose-and-spread cycle (v4's FT-1 close-up)"),
         [F("Cycles", "20", "source"), F("Pass if", "CV < 15 %", "source"), F("Fail", "recalibrate"),
          F("Routine, commission.py", "dose_spread_test")])

    # ---------------------------------------------------------------------------------------------- plate
    sec("The plate")
    beat("A fresh substrate disc",
         "The part is built on a substrate disc: 6061, 39.8 mm across and 6 mm thick. Three countersunk M2 screws "
         "hold it to the heater plate, outside the 30 mm build area. The disc comes out with the coupons, so the "
         "design says make several.",
         v4(5, "Substrate disc Ø39.8 x 6", caption="The substrate disc onto the heater plate (v4)", lead=0.5),
         [F("Disc", "Ø39.8 × 6 mm, 6061", "source"), F("Screws", "3 × M2 countersunk, r 17.1 mm", "source"),
          F("Build area", "Ø30 mm", "source"), F("Stock", "several discs", "source")])
    beat("Bead-blasted, never shiny",
         "The disc's top is glass-bead blasted until it is evenly matte. A polished or freshly machined face sends "
         "far more laser light back toward the fiber. Check it before it goes in: no mirror image of a lamp.",
         rimg("desktop-lpbf/analysis/optics/back-reflection/img/surface_finish_16mm.png",
              caption="Back reflection by surface finish (issue 451)"),
         [F("Blast", "fine glass beads, ~2–3 bar", "source"), F("Finish", "Ra ~1.5–3 µm", "source"),
          F("Flatness after", "0.02 mm", "source"), F("Check", "no mirror image of a lamp"),
          F("Time", f"{T_PLATE[0]} min", "estimate")],
         gap="Not in parts.csv: a bead blaster (the shop's is assumed)")
    beat("Screw the disc down",
         "Raise the piston so the heater plate's face is reachable through the lid. Set the disc on it, and drive "
         "the three screws down evenly. Neither a torque nor this order is written; nor is a check that the disc "
         "sits flat.",
         rimg("desktop-lpbf/fast-track/img/cad-ft-1-bed-d40.png", caption="The Ø40 bed in FT-1 (CAD)"),
         [F("Screws", "3 × M2 countersunk", "source"), F("Tool", "1.3 mm hex key", "estimate"),
          F("Torque", "not set", "gap"), F("Time", "5–10 min", "estimate")],
         gap="Not written: the disc's screw torque, fitting order and flatness check")
    beat("The rope wiper and the gap",
         "A fiberglass rope round the plate keeps powder out of the 0.1 mm gap. Vacuum the gap with the dust-rated "
         "vacuum, then run the piston through a full stroke while ftctl reads its current. A rising current means "
         "fines in the gap.",
         v4(5, "Fibreglass rope wiper", "Overflow cup (MK-16)", caption="The rope wiper, then the overflow cup (v4)"),
         [F("Gap", "0.1 mm radial", "source"), F("Stroke", f"{TRAVEL_MM:g} mm", "source"),
          F("Time", f"{T_GAP[0]} min", "estimate"), F("Current check", "not written", "gap")],
         gap="Not written yet: the stroke-current check in ftctl")
    beat("A clean cover slide, a sound blade",
         "Fit a clean cover slide under the window: clean the old one with isopropanol and lens tissue, hold it to "
         "a light, and scrap it if it's pitted or burned. Look along the blade's silicone cord, and cut a new one at "
         "any nick.",
         v4(4, "Cover slide, Ø101.6", caption="The cover slide into its holder (v4)", lead=0.5),
         [F("Cover slide", f"{T_SLIDE[0]} min", "estimate"), F("Cord", f"3 mm silicone, {T_CORD[0]} min", "estimate"),
          F("Tools", "isopropanol, lens tissue, gloves"), F("Detail", "in chapter eight")])
    beat("Empty cup, clean gasket, lid down",
         "Check the overflow cup is empty from the last build. Wipe any powder off the gasket: it would hold the lid "
         "open a hair and let air in. Lower the lid, close both latches, and slide the beam tube's half-shells back.",
         rimg("desktop-lpbf/fast-track/img/cad-ft-1.png", caption="FT-1 closed (CAD, drawn with the T3 plate)"),
         [F("Overflow cup", "empty"), F("Gasket", "poured-in-place, clean"), F("Latches", "2", "source"),
          F("Beam tube", "half-shells back in"), F("Time", "3–5 min", "estimate")])

    # ---------------------------------------------------------------------------------------------- start
    sec("Start: the recipe and the purge")
    beat("Load the program; ftctl checks it",
         f"Load the program into ftctl. Before anything moves, heats or flows, it checks every vector against the "
         f"scan field and the bed, and against the back-reflection rules. It turns the hatch toward the lens axis: "
         f"{n_turned:,} vectors in this program. A recipe that fails stops here.",
         lst("The recipe check (ftctl's simulated run)",
             [("Every vector inside the field", f"Ø{FIELD_D40.d_mm:g} mm about (0, 0)", "source"),
              ("Every vector on the bed", "Ø39.8 mm", "source"),
              ("Keep-out about the lens axis", "15 mm", "source"),
              ("No beam slower than", "100 mm/s", "estimate"),
              ("Hatch turned toward the axis", f"{n_turned:,} vectors", "model")]),
         [F("Time", "2–5 min", "estimate"), F("Fail", "nothing moves"), F("Codes", "FIELD_LIMIT, BR_RULE")])
    beat("Choose the dwell: block at set point or 20 K below",
         "One setting changes the build's length more than any other. With the well block at the set point, the "
         "plate sheds the laser's heat slowly, and this build takes over four hours of layers. With the block 20 K "
         "below, about one and a half. Which is routine isn't decided.",
         lst("The block's offset (Thermal.block_offset_K)",
             [("Block at the set point (the default)", f"{build_h:.1f} h of layers", "model"),
              ("FE range, absorptivity 0.3–0.6", f"{BT_SET[0]:.1f}–{BT_SET[2]:.1f} h", "model"),
              ("Block 20 K below", "≈ 1.6 h", "model"),
              ("FE range, absorptivity 0.3–0.6", f"{BT_20K[0]:.1f}–{BT_20K[2]:.1f} h", "model"),
              ("Gap's clearance change, 20 K below", "~9 µm", "model")]),
         [F("Default", "0 K offset", "source"), F("Routine choice", "not decided", "gap")],
         gap="Not decided: whether routine builds run the well block 20 K below the plate")
    beat("A pressure-decay check",
         "Bring the box up to plus 10 millibar, close the vent, and watch the pressure for 60 seconds. A fast decay "
         "means a leak, most likely at the lid's gasket. The box-pressure gauge this needs isn't in the design yet.",
         lst("Leak check before the purge (maintenance plan)",
             [("Box at", "+10 mbar", "estimate"), ("Watch", "60 s", "estimate"),
              ("Fast decay", "check the gasket", ""), ("Box pressure transmitter", "not designed", "gap")]),
         [F("Time", "2 min", "estimate"), F("Who", "a person, ftctl to log it")],
         gap="Not in the design yet: the box-pressure transmitter")
    beat("The purge",
         f"Argon flows in low on one wall at {PURGE_LPM:g} liters a minute, with the nozzle off and the door's vent "
         f"open. In the simulation, the trace oxygen cell's valve opens once "
         f"the box is under 1.5 percent, at {trace_m:.0f} minutes. The heaters start under 1 percent. The purge ends "
         f"under 1000 ppm, after the cell has sampled for {SETTLE:.0f} seconds: {purge_m:.1f} minutes.",
         rimg("desktop-lpbf/fast-track/control/img/sim-build-2mm.png", caption="ftctl's simulated build: O₂, heat, "
              "layers (2 mm)"),
         [F("Argon", f"{PURGE_LPM:g} L/min", PURGE_LPM_T), F("Trace cell opens", f"< {TRACE_PCT:g} %, {trace_m:.1f} min", "model"),
          F("Heaters on", f"< 1 %, {heat_on_m:.1f} min", "model"), F("Purge done", f"< {O2_START:.0f} ppm, {purge_m:.1f} min", "model"),
          F("Timeout", "60 min", "source")])
    beat("How long a real purge takes",
         "With the argon coming in low and leaving at the top of the door, the CFD gets the box under 1000 ppm in "
         "about three minutes, and ftctl's simulation follows it. Through the nozzle alone it would take over half an "
         "hour. The first real purge measures it. If it stalls above 500 ppm, swap the gasket first.",
         lst("Purge to 1000 ppm",
             [("CFD on CAD v2, low diffuser, vent in the door", "3.1 min", "model"),
              ("CFD, slot nozzle alone (no diffuser)", "33–50 min", "model"),
              (f"ftctl's simulation, with the cell's {SETTLE:.0f} s", f"{purge_m:.1f} min", "model"),
              ("Perfect mixing, the slow end", "6.3 min", "model"),
              ("Stalls above", "~500 ppm: gasket, then FT-1V", "estimate")]),
         [F("Logged", "every build"), F("Measured by", "the first real purge")])

    # ---------------------------------------------------------------------------------------------- heat, arm
    sec("Heat, home and arm")
    beat("Heat to 200 °C",
         f"The plate and the well block heat together to {SET_C:.0f} °C. They are ready when both hold within "
         f"{BAND_K:.0f} degrees for a minute. In the simulation that takes {heat_m:.1f} minutes after the purge, so "
         f"the machine is ready {ready_m:.0f} minutes after the start.",
         v4(5, "SOLO SL4848-VR-D, zone 1", "CN708 limit controller", caption="The plate's controller and the "
            "independent limit (v4)"),
         [F("Set point", f"{SET_C:.0f} °C", SET_T), F("Ready", f"±{BAND_K:.0f} K for {HOLD_S:.0f} s", "source"),
          F("Heat", f"{heat_m:.1f} min", "model"), F("Ready at", f"{ready_m:.1f} min", "model"),
          F("Plate loop", "~201.7 °C (TC 1.7 K high)", "model"), F("Timeout", f"{HEAT_TO / 60:.0f} min", HEAT_TO_T)])
    beat("Two limits on the heat",
         f"The heater controllers run on their own, so a PC crash can't overheat the plate. ftctl stops the build "
         f"above {SOFT_C:.0f} °C. Separately, a limit controller on its own thermocouple opens the heater contactor "
         f"at {LIMIT_C:.0f} °C, and stays open until a person resets it.",
         lst("Over-temperature, three layers deep",
             [("Heater PID, own controller", "runs without the PC", "source"),
              ("ftctl: PLATE_OVERTEMP", f"> {SOFT_C:.0f} °C", SOFT_T),
              ("CN708 opens K2, latching", f"{LIMIT_C:.0f} °C", LIMIT_T),
              ("Dwell over", f"{DWELL_MAX / 60:.0f} min is a fault", DWELL_MAX_T)]),
         [F("Reset", "a person, at the limit controller"), F("Codes", "PLATE_OVERTEMP, LIMIT_TRIPPED")])
    beat("Home the stages, hot",
         f"Both stages home hot, so the piston's zero is at working temperature. The plate goes to the build start, "
         f"its top level with the well top, and the hopper to its left park. In the simulation, about "
         f"{t['home_s']:.0f} seconds.",
         rimg("desktop-lpbf/fast-track/img/cad-under-ft-1.png", caption="Under the box: the piston stage (CAD)"),
         [F("Home", f"{t['home_s']:.0f} s", "model"), F("Build start", f"{START_MM:g} mm", START_MM_T),
          F("Left park", f"x {PARK_L:g} mm", "source"), F("Piston travel", f"{TRAVEL_MM:g} mm", "source")])
    beat("Arm: a person at the machine",
         f"About {ready_m:.0f} minutes after the start, ftctl asks for a person. Close the lid, turn the key on, "
         f"press SAFETY RESET. Then press LASER START. ftctl reads the laser's status word, refuses on a standing "
         f"back-reflection alarm, and sends the emission-on command. The emission lamp lights.",
         v4(4, "Interlock station (IDEC FB3W) 2/6", "Interlock station (IDEC FB3W) 3/6",
            caption="The E-stop and the key switch on the interlock station (v4)", lead=1.0),
         [F("Prompt 1", "close the lid, key on, SAFETY RESET"), F("Prompt 2", "LASER START"),
          F("Checked first", "STA bit 3 clear", "source"), F("Then", "EEC EMOD DGM DLE ABF, EMON"),
          F("At", f"≈ {ready_m:.0f} min from the start", "model")])
    beat("Class 1: no eyewear for a build",
         "The closed box is a Class 1 enclosure, so nobody in the room needs laser eyewear during a build. The "
         "eyewear was for first light, before the safety officer's Class 1 check. There is no viewing window: a "
         "camera looks in through the lid.",
         v4(4, "Emission lamp (PATLITE LR4): laid out", "Emission lamp (PATLITE LR4): onto the machine",
            caption="The emission lamp on the frame (v4)"),
         [F("Enclosure", "Class 1 by construction", "source"), F("Eyewear", "first light only"),
          F("Window", "none: a camera", "source"), F("Lit door sign", "optional", "source")])

    # ---------------------------------------------------------------------------------------------- one layer
    sec("One layer")
    beat("One layer, nine steps",
         f"Every layer runs the same nine steps, with no one touching the machine. In the simulation a layer takes "
         f"about {period:.0f} seconds, and most of it is waiting for the plate to cool.",
         lst("Each layer (control README §1.1)",
             [("1  Preflight: O₂ < 1000 ppm and box air < 45 °C", "else HOLD", "source"),
              ("2  Return the hopper-blade, vibrator off", f"{RETURN_V:g} mm/s", "source"),
              ("3  Plate down one layer, settle", f"{LAYER_MM * 1000:.0f} µm", "source"),
              ("4  Dose, parked: pulse, brake, choke", f"{DOSE_D40:g} + {CHOKE_D40:g} s", "model"),
              ("5  Spread into the overflow", f"{SPREAD_V:g} mm/s", "estimate"),
              ("6  Camera: 'powder'", "", ""),
              ("7  Field check, then the layer's list", f"~{l1['dry_run_s']:.1f} s", "model"),
              ("8  Camera: 'scanned'; log the layer", "", ""),
              ("9  Dwell until the plate is back in its band", f"~{dwell_s:.0f} s", "model")]),
         [F("Layer, simulated", f"{period:.1f} s", "model"), F("Layers", f"{n_layers}", "source")], min_s=10)
    beat("Return over the scanned layer",
         f"The hopper-blade returns over the scanned layer at {RETURN_V:g} millimeters a second with the vibrator "
         f"off, to its left park. The silicone cord is soft, so it rides over any raised edge.",
         closeup(6, "The hopper goes back", "With the new one and a half", "Return and step (v4's FT-1 close-up)"),
         [F("Speed", f"{RETURN_V:g} mm/s", RETURN_V_T), F("To", f"x {PARK_L:g} mm", "source"),
          F("Vibrator", "off")])
    beat("The plate steps down 30 µm",
         f"The piston lowers the plate one layer, {LAYER_MM * 1000:.0f} microns, and waits a tenth of a second to "
         f"settle. It started level with the well top; after {n_layers} layers it is 15 mm down.",
         rimg("desktop-lpbf/fast-track/img/cad-section-ft-1.png", caption="Section through the rod (CAD, drawn with the T3 plate)"),
         [F("Step", f"{LAYER_MM * 1000:.0f} µm", "source"), F("Settle", f"{SETTLE_S:g} s", "source"),
          F("Stage", "X-VSR20A, 100 N", "source")])
    beat("The dose, with the hopper parked",
         f"At the left park, the vibrator runs {DOSE_D40:g} seconds and is braked: its relay shorts the motor, "
         f"which stops in nine hundredths of a second. The stage waits {CHOKE_D40:g} seconds more while the heap "
         f"chokes the slit. ftctl checks the vibrator is off before the hopper moves.",
         closeup(6, "With the new one and a half", "Then the stroke", "The parked dose (v4's FT-1 close-up)"),
         [F("Pulse", f"{DOSE_D40:g} s", "model"), F("Brake", "0.09 s, not 0.46 s coasting", "model"),
          F("Choke", f"{CHOKE_D40:g} s", "model"), F("Check", "vibrator off before it leaves")])
    beat("The spread",
         f"Then the stroke, with the vibrator off, at {SPREAD_V:g} millimeters a second to the right park. The cord "
         f"lays about a tenth of a gram, twice what the layer needs, so the far edge isn't short. The rest falls into "
         f"the overflow cup.",
         closeup(6, "Then the stroke", "Then the laser", "The stroke (v4's FT-1 close-up)"),
         [F("Speed", f"{SPREAD_V:g} mm/s", SPREAD_V_T), F("To", f"x {PARK_R:g} mm", "source"),
          F("Dose", f"~{TARGET_G:.1f} g", "model"), F("Layer", f"{LAYER_G:.3f} g", "model"),
          F("Recoat, simulated", f"{recoat_s:.1f} s", "model")])
    beat("A camera frame of the powder",
         "The layer camera takes a frame of the fresh powder under two raking lights, and another after the scan. "
         "The plan wants each frame checked for bumps and bare patches, which would mean a short feed or curl. That "
         "check isn't written.",
         rimg("desktop-lpbf/fast-track/img/cad-monitoring-ft-1.png",
              caption="Monitoring: layer camera, raking lights, photodiode, AE (CAD)"),
         [F("Camera", "Pi HQ, 16 mm lens on the Ø40", "source"), F("Lights", "2 raking LEDs", "source"),
          F("Frames", "'powder', 'scanned'"), F("Frame check", "not written", "gap")],
         gap="Not written yet: the check of each frame for bumps and bare patches")
    beat("The scan",
         f"Just before loading, the layer's list is checked against the field once more. Then the scan card runs "
         f"it: the hatch at 255 watts and 1.25 meters a second, a contour at 150 watts. Layer one is "
         f"{l1['commands']} commands and {l1['dry_run_s']:.1f} seconds, about {l1['energy_J']:.0f} joules.",
         closeup(6, "Then the laser", "Five hundred layers", "The hatch's first track, slowed (v4)", max_s=13),
         [F("Hatch", f"{NOM['P_hatch']:.0f} W, {NOM['v_hatch'] / 1000:g} m/s, {NOM['hatch']} mm", "model"),
          F("Contour", f"{NOM['P_contour']:.0f} W, {NOM['v_contour'] / 1000:g} m/s", "model"),
          F("Commands a layer", f"{RTC4['commands_min']}–{RTC4['commands_max']} of 4,000", "model"),
          F("List, layer 1", f"{l1['dry_run_s']:.2f} s", "model"), F("Energy", f"{l1['energy_J']:.0f} J", "model")])
    beat("Five coupons, three settings",
         f"Coupon A uses the starting set. B widens the hatch to {WIDE['hatch']} mm; C slows to "
         f"{SLOW['v_hatch'] / 1000:g} meter{'' if SLOW['v_hatch'] == 1000 else 's'} a second. The two small ones use the starting set. The hatch turns "
         f"{NOM['rot_deg']:.0f} degrees each layer, skipping 30 degrees either side of the gas flow.",
         img("layers.png"),
         [F("A, d, e", f"{NOM['hatch']} mm hatch, {NOM['v_hatch'] / 1000:g} m/s", "model"),
          F("B", f"{WIDE['hatch']} mm hatch", "model"), F("C", f"{SLOW['v_hatch'] / 1000:g} m/s", "model"),
          F("Turn", f"{NOM['rot_deg']:.0f}° a layer", "model"), F("Skipped", f"±{NOM['exclude_deg']:.0f}° of the gas", "model")])
    beat("Watched while the beam runs",
         f"While the list runs, ftctl keeps polling: the box oxygen, the laser's status word five times a second "
         f"for a back-reflection alarm, and the scan head's power and temperature. Oxygen over {O2_TRIP:.0f} ppm, "
         f"or any alarm, stops the layer at once.",
         lst("Polled during the scan",
             [("Box O₂: abort above", f"{O2_TRIP:.0f} ppm", O2_TRIP_T),
              ("Laser STA word (bit 3: back reflection)", "5 Hz", "source"),
              ("Scan head PowerOK, TempOK", "polled", "source"),
              ("List over its plan by", "> 1 s", "source"),
              ("Box air: hold, stop", f"{AIR_HOLD:.0f}, {AIR_FAULT:.0f} °C", AIR_FAULT_T),
              ("Window ring: warn, stop", f"{WARN_C:.0f}, {FAULT_C:.0f} °C", WARN_T)]),
         [F("Codes", f"{N_CODES} in faults.py", "source"), F("Then", "a safe stop")])
    beat("Log, then wait for the plate",
         f"After the scan: a camera frame, and the layer goes into the log. Then the plate must come back under "
         f"{SET_C + DWELL_K:.0f} °C before the next layer. In the simulation that dwell is about {dwell_s:.0f} "
         f"seconds a layer, with the argon turned down to {IDLE_LPM:g} liters a minute meanwhile.",
         closeup(6, "Five hundred layers", None, "The first layers (v4's FT-1 close-up)", max_s=5.0),
         [F("Next layer below", f"{SET_C + DWELL_K:.0f} °C", DWELL_K_T), F("Dwell, simulated", f"{dwell_s:.1f} s", "model"),
          F("Argon in a dwell", f"{IDLE_LPM:g} L/min", IDLE_LPM_T), F("Plate peak", f"{SIM['sim']['plate_max_C']:.0f} °C", "model")])
    beat("Where one layer's time goes",
         f"So a layer is about {scan_s:.0f} seconds of scanning, {recoat_s:.0f} of recoating and {dwell_s:.0f} of "
         f"waiting. The thermal model puts the wait lower, and running the block 20 K cooler cuts a layer to about "
         f"{BT_20K_S:.0f} seconds. With no dwell at all it would be {BT_NODWELL_S:.1f}.",
         img("layer-time.png"),
         [F("Scan", f"{scan_s:.1f} s", "model"), F("Recoat", f"{recoat_s:.1f} s", "model"),
          F("Dwell", f"{dwell_s:.1f} s", "model"), F("Block 20 K below", f"{BT_20K_S:.1f} s", "model"),
          F("No dwell", f"{BT_NODWELL_S:.2f} s", "model")])

    # ---------------------------------------------------------------------------------------------- 500 layers
    sec("Five hundred layers")
    beat(f"{n_layers} layers: about {build_h:.1f} hours",
         f"{n_layers} layers take {h_m(t['build_s'])} in the simulation, with the block at the set point. The "
         f"laser is on for only {laser_min:.0f} minutes of that. The thermal model's range for the same build is "
         f"{BT_SET[0]:.1f} to {BT_SET[2]:.1f} hours, depending on how much light the plate absorbs.",
         closeup(6, "Five hundred layers", None, "The coupons growing, layer 41 to 471 (v4's FT-1 close-up)",
                 max_s=7.5, skip=4.5),
         [F("Layers, simulated", h_m(t["build_s"]), "model"), F("Laser on", f"{laser_min:.0f} min", "model"),
          F("FE range", f"{BT_SET[0]:.1f}–{BT_SET[2]:.1f} h", "model"), F("No dwell", f"{BT_NODWELL:.1f} h", "model"),
          F("Energy", f"{SIM['energy_J']['total'] / 1000:.0f} kJ", "model")])
    beat("A hold before a layer",
         f"Before each layer, ftctl checks the oxygen and the box air. Oxygen at {O2_START:.0f} ppm or more, or box "
         f"air at {AIR_HOLD:.0f} °C, puts the build on hold. If the oxygen isn't back under the limit in "
         f"{O2_HOLD / 60:.0f} minutes, the hold becomes a fault and the build stops.",
         lst("HOLD before a layer",
             [("Box O₂ at or above", f"{O2_START:.0f} ppm", O2_START_T),
              ("Box air at or above", f"{AIR_HOLD:.0f} °C (resume at 42)", AIR_HOLD_T),
              ("O₂ not back in", f"{O2_HOLD / 60:.0f} min: O2_TIMEOUT", O2_HOLD_T),
              ("Plate above its band for", f"{DWELL_MAX / 60:.0f} min: DWELL_TIMEOUT", DWELL_MAX_T)]),
         [F("The machine", "waits; nothing to do"), F("A person", "looks for the cause")])
    beat("What a person watches",
         "A person watches the frames for streaks, bumps and bare patches; the oxygen trend; the window ring's "
         "temperature, where a sooting cover slide shows first; and the argon gauges, by eye. Whether someone must "
         "stay with a running build isn't written.",
         lst("Watched by a person, every few layers",
             [("Camera frames: streaks, bumps, bare patches", "", ""),
              ("O₂ trend, both sensors", "", ""),
              ("Window ring, trended", f"warn {WARN_C:.0f} °C", WARN_T),
              ("Plate and block temperatures", "", ""),
              ("Argon cylinders, by their gauges", "no transducers", "gap"),
              ("Staying with a running build", "rule not written", "gap")]),
         [F("Attendance", "not written", "gap"), F("Running alone", "not written", "gap")],
         gap="Not written: whether a build may run unattended, or overnight")
    beat("Argon while it builds",
         f"During recoat and scan, argon crosses the plate at {BUILD_LPM:g} liters a minute and carries the fume to "
         f"the filter; in dwells it drops to {IDLE_LPM:g}. This build uses about {argon_m3:.1f} cubic meters, so one "
         f"cylinder covers it. A cylinder change mid-build would be a hold that ftctl can't resume yet.",
         rimg("desktop-lpbf/fast-track/img/cad-ft-1-bed-d40.png", caption="The nozzle and the collector across the "
              "Ø40 bed (CAD)"),
         [F("Cross-flow", f"{BUILD_LPM:g} L/min", BUILD_LPM_T), F("In dwells", f"{IDLE_LPM:g} L/min", IDLE_LPM_T),
          F("This build", f"{argon_m3:.1f} m³", "model"), F("Size-300 cylinder", "2–4 such builds", "source"),
          F("Filter", "HEPA, a fire hazard", "source")])
    beat("The data each layer leaves",
         "Every layer leaves a record on one time base: ftctl's log, the scan card's own trace of the laser and the "
         "mirrors every 10 microseconds, the two camera frames, and the digitizer's photodiode and acoustic "
         "channels. The digitizer's acquisition code isn't written.",
         lst("The record",
             [("ftctl: samples, layers, events (one HDF5)", "1 s slow channels", "source"),
              ("Scan card: LASERON, X, Y, power", "every 10 µs", "source"),
              ("Camera frames", "2 a layer", "source"),
              ("PicoScope: photodiode, AE, gate, marker", "8 channels", "source"),
              ("PicoScope acquisition in ftctl", "not written", "gap")]),
         [F("Time base", "the PC's clock"), F("Tie", "the layer marker")],
         gap="Not written yet: ftctl's acquisition code for the PicoScope")
    beat("If something trips",
         "Any fault ends in the same safe stop: the list stops, emission off, the stages stop where they are, the "
         "vibrator and heaters off, and the argon keeps flowing unless the room's oxygen is low. Today a fault ends "
         "the build. Chapter eight covers the faults and the recovery.",
         lst("Safe stop, in this order",
             [("Stop the scan list", "", ""), ("EMOFF", "", ""), ("Both stages stopped where they are", "", ""),
              ("Vibrator off, heaters off (K1 dropped)", "", ""),
              ("Argon on, unless the room's O₂ is low", f"< {ROOM:g} %", ROOM_T),
              ("Hold and resume a build", "not written", "gap")]),
         [F("Layer in progress", "logged incomplete"), F("Resume", "not written", "gap")],
         gap="Not written yet: holding and resuming a build (chapter 8)")
    beat("The last layer",
         f"Layer {n_layers} scans with the plate 0.5 mm above its lowest point, and ftctl logs: all layers scanned. "
         f"It sends emission off at once.",
         closeup(6, "Five hundred layers", None, "The last layers and contours (v4's FT-1 close-up)", max_s=14,
                 skip=11.5),
         [F("Last layer", "z = 0.5 mm", "model"), F("First layer", "z = 15.47 mm", "model"),
          F("Travel", f"{TRAVEL_MM:g} mm", "source"), F("Then", "EMOFF")])

    # ---------------------------------------------------------------------------------------------- cool and vent
    sec("Cool and vent")
    beat("Cool under argon",
         f"With the laser off, the heaters go off and the argon drops to {IDLE_LPM:g} liters a minute, holding the "
         f"box above the room's pressure. ftctl waits for the plate to fall under {OPEN_C:.0f} °C: "
         f"{cool_m:.0f} minutes in the simulation.",
         rimg("desktop-lpbf/fast-track/img/ft1-section.png", caption="FT-1's side section (sketch, to scale)"),
         [F("Argon", f"{IDLE_LPM:g} L/min", IDLE_LPM_T), F("Until the plate is", f"< {OPEN_C:.0f} °C", OPEN_C_T),
          F("Cool, simulated", f"{cool_m:.1f} min", "model"), F("Who", "ftctl; nobody needed")])
    beat("Vent: air back in slowly",
         f"Then the argon stops, the trace cell is closed off, and air comes in through the inlet filter at about "
         f"{VENT_LPM:g} liters a minute. Coming in slowly, it oxidizes fresh condensate gently. The lid stays shut "
         f"until the percent sensor reads at least 19.5 percent: {vent_m:.0f} minutes in the simulation.",
         lst("Vent (control README §1.1)",
             [("Argon off; trace cell isolated", "", ""), ("Air through the inlet filter", f"~{VENT_LPM:g} L/min", VENT_LPM_T),
              ("Until O₂ reads at least", f"{OPEN_O2 / 1e4:.1f} %", OPEN_O2_T), ("Vent, simulated", f"{vent_m:.1f} min", "model")]),
         [F("Rule", "NIST AMMT's 19.5 %", "source"), F("Why slowly", "passivates the condensate", "source")])
    beat("Safe to open",
         f"Safe to open: {h_m(t['total_s'])} after the start, with the plate at {plate_open} °C. The simulated "
         f"build used {argon_m3:.1f} cubic meters of argon. Opening the lid opens the interlock chain, so the laser "
         f"can't emit.",
         rimg("desktop-lpbf/fast-track/control/img/sim-build-2mm.png", caption="The same sequence, simulated for "
              "2 mm"),
         [F("Start to safe-to-open", h_m(t["total_s"]), "model"), F("Plate", f"{plate_open} °C", "model"),
          F("Argon", f"{argon_m3:.1f} m³", "model"), F("Laser", "chain open with the lid")])

    # ---------------------------------------------------------------------------------------------- unload
    sec("Open and depowder")
    beat("Respirator on before the lid opens",
         "Back in the powder PPE before the lid opens: coat, nitrile gloves, goggles, and the respirator. The "
         "design asks for a respirator whenever the lid opens after a build. The plate is warm, so the "
         "heat-resistant gloves come too.",
         lst("At the lid, after a build",
             [("Respirator with P100 filters", "required here", "source"),
              ("Coat, nitrile gloves, goggles", "", ""),
              ("Heat-resistant gloves", f"plate ~{plate_open} °C", "model"),
              ("Bonding cable on the receiving can", "", "")]),
         [F("Time", "2–3 min", "estimate"), F("Source", "fast-track README §3.7", "source")])
    beat("Shells out, lid up, look first",
         "Slide out the beam tube's half-shells, undo the latches and raise the lid. Look before touching anything: "
         "the coupons, soot on the cover slide, how full the overflow is, and powder on the gasket. Photograph it "
         "for the build log.",
         rimg("desktop-lpbf/fast-track/img/cad-door-open-ft-1.png", caption="The lid open (an older CAD render at 24°; it swings free to 25°)"),
         [F("Lid", "25°", "model"), F("Look at", "coupons, slide, overflow, gasket"), F("Time", "2–5 min", "estimate")])
    beat("Recover the loose powder",
         f"Lift out the overflow cup and tip it into a bonded steel can. Scoop what is left in the hopper. Brush "
         f"the deck with the horsehair brushes, and use only a vacuum listed for aluminum dust, never compressed "
         f"air. If the room's vacuum isn't listed, a listed one costs about $3,000.",
         lst("Loose powder out",
             [("Overflow cup into a bonded steel can", "", ""),
              ("Hopper's remainder, with the bronze scoop", "", ""),
              ("Brushes and dustpan", "in the spill kit", "source"),
              ("Vacuum listed Class II Div 1 Group E", price("S20"), "source"),
              ("Compressed air", "never", "source")]),
         [F("Time", f"{T_SIEVE[0]}–{T_SIEVE[1]} min with sieving", "estimate"),
          F("Room's vacuum listed?", "unknown", "gap")],
         gap="Open: whether the room's air-powered vacuum is listed for Class II Group E")
    beat("Lift the disc and coupons out",
         "Raise the piston to the top of its travel: the 20 mm stroke leaves room to lift the plate for removal. "
         "Loose powder comes up with it and is brushed into the can. Undo the three screws, and the disc lifts out "
         "with the coupons on it.",
         v4(5, "Ø40 cassette: well block, heaters, plate: onto the machine", caption="The Ø40 cassette going in; it comes out the same way (v4)"),
         [F("Piston", f"up, {TRAVEL_MM:g} mm travel", "source"), F("Screws", "3 × M2", "source"),
          F("Time", "5–10 min", "estimate"), F("Into", "a closed tray to depowder")])
    beat("Depowder the coupons",
         "The coupons carry powder in every corner. Brush it off over a can, in the glovebox or with the "
         "respirator on. Don't vacuum fresh condensate, and don't blow it off. Where this happens and how is not "
         "written for FT-1.",
         lst("Depowdering",
             [("Brush off over a bonded can", "", ""),
              ("Glovebox, or respirator on", "", ""),
              ("Never compressed air", "", "source"),
              ("Don't vacuum fresh condensate", "", "source"),
              ("FT-1's depowder steps", "not written", "gap")]),
         [F("Time", "included above", "estimate")],
         gap="Not written: FT-1's depowdering steps and where they happen")
    beat("Sieve the recovered powder",
         "Sieve the recovered powder in the glovebox, or with the respirator on. The overflow is richer in coarse "
         "particles, so it is sieved too. Powder that has been through a hot build is its own lot: test its oxygen, "
         "size and flow before it is reused.",
         lst("Sieving and reuse",
             [("Sieve in the glovebox or with a respirator", f"{T_SIEVE[0]}–{T_SIEVE[1]} min", "estimate"),
              ("The overflow: coarse-enriched", "sieve it too", "source"),
              ("A hot build's powder", "its own lot", "source"),
              ("Before reuse: O, size, flow", "tested", "source"),
              ("The spec's cut (PR 266's powder-spec.md)", "20–63 µm", "source"),
              ("A sieve for recovered powder", "not in parts.csv", "gap"),
              ("Reuse limit", "not set", "gap")]),
         [F("Where", "glovebox or respirator", "source"), F("Over 63 µm", "≤ 5 wt%", "source")],
         gap="Not in parts.csv: a sieve for recovered powder; not set: a limit on reuse")
    beat("Wipe the box down wet",
         "Wipe the inside of the box with damp wipes. The fines and the wipes go into a labeled, closed metal "
         "container. Damp, not flooded: water on aluminum fines gives off hydrogen.",
         rimg("desktop-lpbf/fast-track/img/cad-section-ft-1.png", caption="Inside the box (CAD section, drawn with the T3 plate)"),
         [F("Time", f"{T_WIPE[0]} min", "estimate"), F("Waste", "labeled, closed metal can"),
          F("Never", "compressed air")])

    # ---------------------------------------------------------------------------------------------- part and plate
    sec("Part and plate")
    beat("The coupons off the disc",
         "Label the disc with the build and the lot, and each coupon by its place: A, B and C, then d and e. How the "
         "coupons come off the disc isn't chosen: the repo names sawing or EDM only for another machine's plates.",
         img("layers.png", caption="Positions on the disc: A, B, C, d, e"),
         [F("Label", "build id, lot, A–e"), F("Cut-off", "not chosen", "gap"), F("Time", "not estimated", "gap")],
         gap="Not chosen: how the coupons come off the disc (saw or wire EDM), or who does it")
    beat("What the coupons are for",
         "These coupons are the build's result, but how they pass isn't written: no density method and no limit. "
         "Chapter six shows the reference, under 1.5 percent porosity in a published study.",
         lst("After the build",
             [("Reference, published", "< 1.5 % porosity", "source"),
              ("Density method", "not set", "gap"),
              ("Acceptance limit", "not set", "gap")]),
         [F("Who", "not named", "gap")], gap="Not designed yet: the coupons' acceptance test")
    beat("The used disc: skim, blast, reuse",
         "Once the coupons are off, the used disc is skimmed flat on the lathe or mill, blasted again, and the media "
         "is cleaned off before it meets powder. How many skims a 6 mm disc can take isn't written.",
         lst("Reconditioning a disc",
             [("Skim the face", "", ""), ("Glass-bead blast again", "Ra ~1.5–3 µm", "source"),
              ("Flatness after blasting", "0.02 mm", "source"),
              ("Clean the media off before powder", "", "source"),
              ("Skims a disc can take", "not written", "gap")]),
         [F("Discs", "several, in rotation", "source")], gap="Not written: the reuse limit for a disc")
    beat("Ready for the next build",
         f"The next build starts again at the plate: a fresh blasted disc, a clean slide, the cord, the gap. "
         f"Unloading and preparing again take about {(AFTER[0] + PREP[0]) / 60:.1f} to "
         f"{(AFTER[1] + PREP[1]) / 60:.1f} hours of hands-on work between two builds.",
         img("timeline.png", full=True),
         [F("Unload", f"{AFTER[0]}–{AFTER[1]} min", "estimate"), F("Prep", f"{PREP[0]}–{PREP[1]} min", "estimate")])
    t3 = [["Plate", "Ø39.8 disc, 3 × M2 from above", "112 × 51, 2 dowels, 4 × M3 from below"],
          ["Powder", f"{FT_POWDER_G}–{need_g:.0f} g", "164 g, 94 % of a 175 g hopper"],
          ["Dose", f"parked, {DOSE_D40:g} s", f"moving, {DOSE_T3:g} s, ~0.60 g"],
          ["Cross-flow", f"{BUILD_LPM:g} L/min", "86 L/min"],
          ["Argon a build", f"~{argon_m3:.1f} m³ (simulated)", "~15 std m³: 2 cylinders + 1"],
          ["Layers", f"{n_layers} (15 mm)", "366 (11 mm)"],
          ["Time", f"{build_h:.1f} h of layers (simulated)", "4.06 h, no dwell; 5.5–11.0 h (FE)"],
          ["Removal", "the disc lifts out", "plate and rod out 104 mm; slide holder off"],
          ["Mid-build", "refill? (not checked)", "a refill; overflow emptied twice"]]
    beat("On the T3 plate, the day differs",
         "On the three-bar plate, the same day differs in places. More powder, more than three times the gas, and "
         "the plate and its rod come out together, lifted 104 mm, after the cover-slide holder comes off. Its "
         "overflow wants emptying twice mid-build, and nothing says how.",
         tbl("The Ø40 coupons against the T3's three bars", ["", "Ø40, this build", "T3 three-bar plate"], t3,
             ["source", "model", "model", "source", "model", "source", "model", "source", "gap"], full=True),
         min_s=11, gap="Not written: refilling the T3's hopper and emptying its overflow during a build")
    beat("The T3's dose and three bars",
         "The T3 keeps the moving pulse: the vibrator starts at the left park, the stage follows, and it is braked "
         "at fifteen hundredths of a second. Three hundred sixty-six layers make the eleven millimeter bars.",
         closeup(7, "The T3 keeps the moving pulse", None, "The T3 close-up (v4)", max_s=14),
         [F("Pulse", f"{DOSE_T3:g} s, moving", "model"), F("Dose", "~0.60 g a stroke", "model"),
          F("Layers", "366 of 30 µm", "source"), F("Bars", "3 × 104 × 13 mm", "source")])

    # ---------------------------------------------------------------------------------------------- powder away
    sec("Powder away")
    beat("Reusable powder back to the cabinet",
         "The sieved powder goes into a clean steel can, labeled with its lot, the builds it has been through, and "
         "its time in air. It is a new lot now, kept apart, and dried again before it is used.",
         rimg("desktop-lpbf/fast-track/img/cad-safety-inside.png", caption="The powder cabinet (CAD)"),
         [F("Container", "1 gal steel can, lidded", "source"), F("Label", "lot, builds, time in air"),
          F("Before reuse", "test, then dry", "source"), F("Time", "5–10 min", "estimate")])
    beat("Waste: fines, oversize, wipes",
         "Fines, sieve oversize, sweepings and wipes stay under argon in small, labeled, bonded containers until "
         "they are passivated. Passivation takes hours to overnight. The method, and who takes the waste, is chosen "
         "with EHS and the waste contractor.",
         lst("Waste",
             [("Fines: under argon, small labeled bonded cans", "", "source"),
              ("Lidded 5 gal steel waste pail", "in the spill kit", "source"),
              ("Passivation", "hours to overnight", "estimate"),
              ("Method and disposal", "with EHS", "gap")]),
         [F("Never", "water on loose fines"), F("Who", "EHS and the contractor", "gap")],
         gap="Open with EHS: how the fines are passivated and who takes them")
    beat("The filter: log it after every build",
         "The exhaust filter holds the build's condensate, and it can ignite on contact with air. After every build "
         "log its pressure drop. Changing it is a written procedure of its own, in chapter eight.",
         v4(6, "Argon supply: pigtail 1 ends", caption="The gas lines (v4)") if False else
         rimg("desktop-lpbf/fast-track/img/cad-ft-1.png", caption="FT-1 (CAD, drawn with the T3 plate)"),
         [F("Log", "HEPA pressure drop", "source"), F("Change", "in chapter eight"), F("Hazard", "fire on air", "source")])
    beat("End of the day",
         "At the end of the day: the laser off and keyed off, the argon closed at the cylinders, powder and waste in "
         "closed, labeled metal containers. Log anything unusual in the build log, and any stop in the downtime log.",
         lst("End of the day, and the logs",
             [("Laser off and keyed off", "", ""), ("Argon closed at the cylinders", "", ""),
              ("Powder and waste in closed, labeled metal cans", "5 min", "estimate"),
              ("Build log, lot record", f"{T_LOG[0]} min", "estimate"),
              ("Any stop: a row in the downtime log", "", "source")]),
         [F("Time", "5–7 min", "estimate"), F("Logs", "build, lot, downtime")])

    # ---------------------------------------------------------------------------------------------- robot
    sec("The robot")
    beat("FT-1 has no robot",
         "In FT-1's design, no robot takes part in a build. The fast track dropped robot features for the first "
         "print: every axis is under Python control now, and robot features come later. So every hands-on step in "
         "this chapter is a person's.",
         lst("What the fast-track README says",
             [("'No VLM tray fit, no robot features ...", "for the first print'", "source"),
              ("Robot-tended (PR 266): drawbar, grip blocks, AprilTags", "not in FT-1", "source"),
              ("'Python control of every axis now;", "robot features later'", "source"),
              ("A robot step in FT-1's operation", "none", "gap")]),
         [F("Robot in FT-1", "none", "source"), F("Every handling step", "a person")])
    beat("What a robot would do, in PR 266's design",
         "PR 266's low-profile machine does have a robot design: an arm with a two-finger gripper and a camera on a "
         "mobile base. Its simulated jobs take 8 to 31 seconds each. None of these exist on FT-1.",
         tbl("PR 266's robot jobs, simulated (analysis/out/robot/ops_r6b.md)", ["Job", "Time"],
             [["Plate out, drawbar", "24.7 s"], ["Overflow jar out", "22.7 s"], ["Cover-slide drawer out", "27.5 s"],
              ["Chamber vacuum, 3 lanes", "31.2 s"], ["Reservoir out", "23.6 s"], ["Build module out", "26.0 s"],
              ["Guard door open", "8.2 s"]], ["model"] * 7),
         [F("Arm", "UR12e, 2F-85, D405, MiR250", "source"), F("Machine", "PR 266's, not FT-1", "source"),
          F("Times", "fixed speeds", "estimate")], min_s=8)
    access = ASSETS / "robot-reach-lance.png"
    beat("Could an arm reach FT-1's hopper?",
         "PR 474's study put an arm against FT-1 as drawn, at the three-bar plate's hopper. With the lid at 21 "
         "degrees, a powder bottle collides, but a 260 mm fill lance reaches the hopper with 4 mm to spare, and gets "
         "back out only with the arm bolted to the bench. Its note: FT-1 has no robot features yet, so a larger door "
         "would change all of this.",
         img("robot-reach-lance.png", caption="PR 474, MuJoCo: a UR10e on a MiR250, 260 mm lance at the T3 hopper, "
             "lid at 21°")
         if access.exists() else
         lst("PR 474's reach test", [("Bottle, lid at 21°", "no", "model"),
                                     ("260 mm lance, arm on the bench", "+4.0 mm", "model")]),
         [F("Hopper tested", "the T3's, 30 × 57 mm", "source"), F("Bottle, lid at 21°", "collides", "model"),
          F("Fill lance", "+4.0 mm; +9.1 mm out", "model"), F("Way out", "only with the arm on the bench", "model"),
          F("Status", "PR 474, merged Dec 17", "source")],
         gap="Not in FT-1's design: any robot step. PR 474's study opened the lid to 21°, not its full 25°")
    beat("The feed, in MuJoCo: motors only",
         "The same study timed the feed in MuJoCo, motors only: about three and a half seconds a recoat on the 40 mm "
         "bed. The clip shows a dose-chamber variant on the T3 that was not adopted; FT-1 keeps the vibrated "
         "hopper.",
         ({"type": "clip", "path": str(fp_clip), "t0": 0.0, "t1": round(clip_len(fp_clip) - 0.05, 2),
           "caption": "PR 474's dose-chamber variant on the T3, played twice (not adopted)"} if fp_clip else
          lst("PR 474's sequence", [("Ø40, hopper: recoat a layer", "3.42 s", "model")])),
         [F("Ø40 hopper: recoat", "3.42 s", "model"), F("T3 hopper: recoat", "5.68 s", "model"),
          F("Dose chamber", "not adopted", "source"), F("Who", "motors; no person, no robot")])

    # ---------------------------------------------------------------------------------------------- wrap-up
    sec("Wrap-up")
    beat("The time ledger",
         f"Added up: {PREP[0]} to {PREP[1]} minutes of preparation, {h_m(t['total_s'])} of machine time, and "
         f"{AFTER[0]} to {AFTER[1]} minutes to unload. A new lot adds the dose calibration. Removing the coupons and "
         f"reconditioning the disc have no time yet.",
         tbl("One build, by who does it", ["Part", "Who", "Time"],
             [["Preparation, " + f"{sum(1 for s in STEPS if s[0] == 'prep')} steps", "a person", f"{PREP[0]}–{PREP[1]} min"],
              ["Dose calibration, a new lot only", "a person", f"{DOSECAL[0]}–{DOSECAL[1]} min"],
              ["Purge, heat, home", "ftctl", f"{ready_m:.0f} min"],
              ["Arming", "a person", "1 min"],
              [f"{n_layers} layers", "ftctl", h_m(t["build_s"])],
              ["Cool and vent", "ftctl", f"{cool_m + vent_m:.0f} min"],
              ["Unloading, " + f"{sum(1 for s in STEPS if s[0] == 'after')} steps", "a person", f"{AFTER[0]}–{AFTER[1]} min"],
              ["Coupons off the disc; disc reconditioned", "a person", "not estimated"]],
             ["estimate", "estimate", "model", "estimate", "model", "model", "estimate", "gap"]), min_s=9)
    beat("The biggest gaps in operation",
         "These are the gaps this chapter found. Most are procedures nobody has written yet, and a few are tools "
         "missing from the parts list. Each one is a place to comment.",
         lst("Gaps found in chapter 7",
             [("How the hopper is filled; refill and overflow mid-build", "", "gap"),
              ("Whether a build may run unattended", "", "gap"),
              ("Spill response and depowdering steps for FT-1", "", "gap"),
              ("Balance, sieve, vacuum oven, bead blaster: not in parts.csv", "", "gap"),
              ("Coupon removal from the disc; disc reuse limit", "", "gap"),
              ("Powder reuse limit; passivation and disposal with EHS", "", "gap"),
              ("Routine dwell mode: block at set point or 20 K below", "", "gap"),
              ("No robot step in FT-1's design", "", "gap")]),
         [F("Gaps", "8 kinds", "gap")], min_s=10)
    beat("Next: maintenance",
         "That's one full build, from the powder lot to the powder back in its can. Chapter eight picks up with "
         "maintenance: the scheduled service, and how to recover from each likely fault.",
         title("Next: 8 · Maintenance and failure recovery",
               "Scheduled service, the likely faults, and how to recover from each"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-charts", action="store_true")
    ap.add_argument("--sim", action="store_true", help="rerun ftctl's simulated build first (about 30 s)")
    a = ap.parse_args()
    global SIM
    try:                                   # the shared renderer's slot lock: at most two heavy jobs on the runner
        sys.path.insert(0, str(HERE.parent))
        sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/video/every-step")
        from es import heavy_slot
    except ImportError:
        import contextlib
        heavy_slot = lambda label: contextlib.nullcontext()   # noqa: E731
    if a.sim or SIM is None:
        with heavy_slot("ch7 ftctl sim"):
            run_sim()
        SIM = json.load(open(SIM_JSON))
    fp_clip = None
    try:
        fp_clip = media_474(heavy_slot)
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"PR 474's media not made: {e}", file=sys.stderr)
    day_h = 0.0
    if not a.no_charts:
        with heavy_slot("ch7 charts"):
            charts()
    t = SIM["times_s"]
    day_h = ((PREP[0] + PREP[1]) / 2 + (AFTER[0] + AFTER[1]) / 2) / 60 + t["total_s"] / 3600
    build_beats(day_h, fp_clip)
    story = {"chapter": 7, "title": "Operation", "beats": BEATS}
    (HERE / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(BEATS)} beats -> {HERE / 'storyboard.json'}")


if __name__ == "__main__":
    main()
