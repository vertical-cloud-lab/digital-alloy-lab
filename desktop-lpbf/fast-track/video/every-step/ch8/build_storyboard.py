#!/usr/bin/env python3
"""Chapter 8 of the every-step video (issue 476): maintenance and failure recovery.

Writes storyboard.json and the charts in assets/ from the reliability study (desktop-lpbf/reliability/, issue 448),
the supervisor's fault table and settings (desktop-lpbf/fast-track/control/ftctl/), the cooling design
(desktop-lpbf/fast-track/cooling/README.md) and the assembly video v4's timeline (for clips of the parts).
Every number on screen is read from those files here, or is written next to the file it comes from.

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch8/build_storyboard.py            # charts + storyboard
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch8/build_storyboard.py --no-charts
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
REL = HERE.relative_to(ROOT)
ASSETS = HERE / "assets"
REL_DIR = ROOT / "desktop-lpbf/reliability"
CTL = ROOT / "desktop-lpbf/fast-track/control"
V4 = ROOT / "desktop-lpbf/fast-track/video/v4"

# ------------------------------------------------------------------------------------------------------ the data
causes = {r["id"]: r for r in csv.DictReader(open(REL_DIR / "causes.csv"))}
mi = {(r["cause_id"], r["scenario"]): r for r in csv.DictReader(open(REL_DIR / "model-inputs.csv"))}
dbc = {(r["cause_id"], r["scenario"]): r for r in csv.DictReader(open(REL_DIR / "out/downtime_by_cause.csv"))}
chg = {r["cause_id"]: r for r in csv.DictReader(open(REL_DIR / "out/changes_ranked.csv"))}
LOG_COLS = next(csv.reader(open(REL_DIR / "downtime-log.csv")))
LOG_ROWS = sum(1 for _ in open(REL_DIR / "downtime-log.csv")) - 1
SUMMARY = (REL_DIR / "out/summary.md").read_text()
PLAN = (REL_DIR / "maintenance-plan.md").read_text()

SCEN = {"commercial": "Commercial, university lab", "commercial_premium": "Commercial, premium contract",
        "ours": "FT-1 as designed", "ours_changed": "FT-1 with the changes"}


def avail(label):
    """(P10, P50, P90, mean, days down, builds lost a year, per 250 running days) from out/summary.md."""
    m = re.search(r"^\| " + re.escape(label) + r" \| (\d+) % \| (\d+) % \| (\d+) % \| (\d+) % \| (\d+) \| ([\d.]+) \| ([\d.]+) \|",
                  SUMMARY, flags=re.M)
    return tuple(float(x) for x in m.groups())


AV = {k: avail(v) for k, v in SCEN.items()}


def split(scen):
    """Mean working days a year: hands-on, waiting for service, waiting for parts (out/summary.md)."""
    m = re.search(r"## " + re.escape(SCEN[scen]) + r": downtime by cause\n\nMean (\d+) working days a year: hands-on (\d+), "
                  r"waiting for a service visit (\d+), waiting for parts (\d+)", SUMMARY)
    return tuple(int(x) for x in m.groups())


SPLIT = {k: split(k) for k in SCEN}
ONLY = {}
for lab, key in (("Spares on the shelf only", "spares"), ("Monitoring, procedures and fixes only", "procs")):
    m = re.search(r"^\| " + re.escape(lab) + r"[^|]*\| (\d+) % \| (\d+) % \| (\d+) % \| (\d+) % \| (\d+) \|", SUMMARY, re.M)
    ONLY[key] = tuple(int(x) for x in m.groups())
SENS = {}
for lab in SCEN.values():
    m = re.search(r"^\| " + re.escape(lab) + r" \| (\d+) % \| (\d+) % \| (\d+) % \| (\d+) % \| (\d+) % \| (\d+) % \| (\d+) % \|$",
                  SUMMARY, re.M)
    SENS[lab] = [int(x) for x in m.groups()]
X4S = {}
for lab in ("FT-1 as designed", "FT-1 with the changes"):
    m = re.search(r"^\| " + re.escape(lab) + r" \| (\d+) % \((\d+) d\) \| (\d+) % \((\d+) d\) \| (\d+) % \((\d+) d\) \|$",
                  SUMMARY, re.M)
    X4S[lab] = [int(x) for x in m.groups()]
Y2 = re.search(r"^\| FT-1 with the changes \| \d+ % \(\d+ d\) \| (\d+)-(\d+) % \((\d+)-(\d+) d\) \|", SUMMARY, re.M).groups()


def D(cid, scen="ours"):
    return dbc[(cid, scen)]


def days(cid, scen="ours"):
    return float(D(cid, scen)["total_days"])


def ev(cid, scen="ours"):
    return float(D(cid, scen)["events_per_year"])


def inp(cid, scen="ours"):
    return mi[(cid, scen)]


def num(x):
    x = float(x)
    return f"{x:g}" if x != int(x) else f"{int(x)}"


def rng(lo, hi, unit=""):
    lo, hi = num(lo), num(hi)
    s = lo if lo == hi else f"{lo}–{hi}"
    return f"{s} {unit}".strip()


def money(lo, hi=None):
    f = lambda v: f"${float(v):,.0f}" if float(v) >= 1000 else f"${num(v)}"
    return f(lo) if hi is None or float(lo) == float(hi) else f"{f(lo)}–{f(hi)[1:]}"


# out/summary.md rounds the unrounded simulation means to one decimal; the CSV keeps two, so rounding the CSV
# again can differ by 0.1 (15.25 -> 15.2 against the summary's 15.3). On screen, use the summary's figures.
SUMD = {}
for _k, _lab in SCEN.items():
    _sec = SUMMARY.split(f"## {_lab}: downtime by cause", 1)[1].split("\n## ", 1)[0]
    for _m in re.finditer(r"^\| \d+ \| ([A-Z]\d) [^|]*\| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|",
                          _sec, re.M):
        SUMD[(_m.group(1), _k)] = {"ev": _m.group(2), "total": _m.group(6)}


def d1(cid, scen="ours"):
    """The summary's figure; the CSV's where the summary leaves a cause out (G2 with the changes)."""
    return SUMD[(cid, scen)]["total"] if (cid, scen) in SUMD else f"{days(cid, scen):.1f}"


def e1(cid, scen="ours"):
    return SUMD[(cid, scen)]["ev"] if (cid, scen) in SUMD else f"{ev(cid, scen):.1f}"


def dd(cid):
    """'15.3 → 14.1 d' days a year, as designed and with the changes."""
    return f"{d1(cid)} → {d1(cid, 'ours_changed')} d"


def gain(cid):
    return f"+{float(chg[cid]['availability_gain_pp']):.1f} points"


def saved(cid):
    return float(chg[cid]["builds_saved_per_250_running_days"])


def cost(cid):
    c = causes[cid]
    return money(c["change_cost_lo"], c["change_cost_hi"])


# the supervisor: fault codes, settings (tag from config.py's own comment), the log's fields
sys.path.insert(0, str(CTL))
from ftctl import config as ftcfg  # noqa: E402
from ftctl import faults as ftfaults  # noqa: E402
from ftctl.logger import SAMPLE_FIELDS  # noqa: E402

CFG = ftcfg.Config()
CFG_SRC = (CTL / "ftctl/config.py").read_text().splitlines()
N_CODES = len(list(ftfaults.Code))


def cfg(group, name):
    """(value, tag): the value from config.py; 'estimate' if its comment says so, else 'source'."""
    val = getattr(getattr(CFG, group), name)
    line = next(ln for ln in CFG_SRC if re.match(rf"\s+{name}: ", ln))
    return val, ("estimate" if "estimate" in line.lower() else "source")


O2_START, O2_START_T = cfg("gas", "o2_start_ppm")
O2_TRIP, O2_TRIP_T = cfg("gas", "o2_trip_ppm")
O2_HOLD, O2_HOLD_T = cfg("gas", "o2_hold_timeout_s")
SETTLE, SETTLE_T = cfg("gas", "trace_settle_s")
SETTLE_T = "estimate"                  # 3 x analyzer_t90_s, itself an estimate in config.py
ROOM, ROOM_T = cfg("gas", "room_alarm_pct")
WARN_C, WARN_T = cfg("thermal", "window_warn_C")
FAULT_C, FAULT_T = cfg("thermal", "window_fault_C")
STRAY_C, STRAY_T = cfg("thermal", "stray_switch_C")
SOFT_C, SOFT_T = cfg("thermal", "soft_limit_C")
LIMIT_C, LIMIT_T = cfg("thermal", "limit_C")
SET_C, SET_T = cfg("thermal", "setpoint_C")
BAND_K, BAND_T = cfg("thermal", "ready_band_K")
HEAT_TO, HEAT_TO_T = cfg("thermal", "heat_timeout_s")
AIR_HOLD, AIR_HOLD_T = cfg("thermal", "box_air_hold_C")
AIR_FAULT, AIR_FAULT_T = cfg("thermal", "box_air_fault_C")
OPEN_C, OPEN_C_T = cfg("thermal", "open_plate_C")
BEAMTUBE_C, BEAMTUBE_T = cfg("thermal", "beam_tube_fault_C")

# the maintenance plan's tables: (check, cause, time) rows under each heading
def plan_table(after: str, before: str | None = None):
    s = PLAN.split(after, 1)[1]
    if before:
        s = s.split(before, 1)[0]
    rows = []
    for ln in s.splitlines():
        if ln.startswith("| ") and not ln.startswith("| Check") and not ln.startswith("|---"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            rows.append(cells)
        elif rows and not ln.startswith("|"):
            break
    return rows


def minutes(t: str):
    """'6-8 min, mostly waiting' -> (6, 8); 'automatic' -> (0, 0)."""
    m = re.match(r"(\d+)(?:-(\d+))? min", t)
    if not m:
        return (0, 0)
    return (int(m.group(1)), int(m.group(2) or m.group(1)))


P_DAILY = plan_table("## Daily, on days the machine runs", "## Every build")
P_BEFORE = plan_table("**Before**", "**During**")
P_AFTER = plan_table("**After**", "## Weekly")
P_WEEKLY = plan_table("## Weekly, or every 10 builds", "## Monthly")
P_MONTHLY = plan_table("## Monthly", "## Every six months")


def tot(rows):
    lo = sum(minutes(r[2])[0] for r in rows)
    hi = sum(minutes(r[2])[1] for r in rows)
    return lo, hi


T_DAILY, T_BEFORE, T_AFTER, T_WEEKLY, T_MONTHLY = map(tot, (P_DAILY, P_BEFORE, P_AFTER, P_WEEKLY, P_MONTHLY))
SPARES = plan_table("## Spares to keep", "Without the second laser")
SPARES = [r for r in SPARES if not r[0].startswith("**Total") and r[0] != "Spare"]

# the v4 assembly video: clips of the parts
TL = json.load(open(V4 / "out/timeline.json"))


def v4(ch: int, first: str, last: str | None = None, caption: str = "", lead: float = 0.0, max_s: float = 14.0):
    """A clip of v4's chapter ch from the first event whose title contains `first` to the end of the last that contains
    `last` (or of the first), cut to max_s."""
    evs = TL[str(ch)]["ev"]
    a = next(e for e in evs if first in e["title"])
    b = a if last is None else next(e for e in evs if last in e["title"] and e["t0"] >= a["t0"])
    t0 = max(0.0, a["t0"] - lead)
    t1 = min(b["t1"], t0 + max_s)
    return {"type": "clip", "path": f"desktop-lpbf/fast-track/video/v4/out/chapters/ch{ch}-720p.mp4",
            "t0": round(t0, 2), "t1": round(t1, 2), "crop": "v4",
            "caption": caption or f"From the assembly video (v4, chapter {ch})"}


# ------------------------------------------------------------------------------------------------------ the charts
BG, FG, DIM, GRID = "#0d1117", "#e6edf3", "#8b949e", "#30363d"
C_HANDS, C_SERV, C_PARTS = "#338ced", "#e76624", "#00a888"     # dataviz dark slots 1-3, validated on #0d1117
TAGC = {"source": "#3fb950", "model": "#58a6ff", "estimate": "#d29922", "gap": "#f85149"}
SHORT = {
    "X4": "First-year design faults", "O1": "Window and cover-slide fouling", "X1": "No trained operator free",
    "L1": "Laser source failure", "O3": "Scan head and scan card", "X3": "Planned checks", "G4": "Leaks and failed purges",
    "G3": "O₂ sensor drift or failure", "S1": "Controls, software, sensors", "G1": "Filter loading and changes",
    "G5": "Argon runs out", "X2": "Safety lockout", "O2": "Window or lens damage", "L2": "Back reflection, fiber",
    "P1": "Piston or platform jam", "C1": "Cooling water", "L3": "Interlock trips", "H1": "Powder handling",
    "H2": "Short feeds and dosing", "P2": "Heater or thermocouple", "R1": "Blade wear", "R2": "Recoater crash",
    "R3": "Crash damages the drive", "F2": "Room conditions", "S2": "Licenses, IT, network", "G2": "Box fan",
    "F1": "Power interruptions",
}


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


def legend3(f, y=0.965):
    import matplotlib.patches as mp
    hs = [mp.Patch(color=c, label=l) for c, l in ((C_HANDS, "hands-on"), (C_SERV, "waiting for a person"),
                                                  (C_PARTS, "waiting for parts"))]
    f.legend(handles=hs, loc="upper center", ncol=3, frameon=False, fontsize=19, bbox_to_anchor=(0.5, y),
             handlelength=1.2, columnspacing=1.6)


def foot(f, text, y=0.02):
    f.text(0.015, y, text, color=DIM, fontsize=14.5, ha="left", va="bottom")


def chart_availability():
    plt, f = fig()
    ax = f.add_axes([0.33, 0.17, 0.52, 0.72], facecolor=BG)
    order = ["ours", "ours_changed", "commercial", "commercial_premium"]
    names = ["FT-1 as designed", "FT-1 with the changes", "Commercial machine,\nuniversity lab",
             "Commercial machine,\npremium contract"]
    for i, k in enumerate(order):
        p10, p50, p90, mean, dn, _, _ = AV[k]
        y = len(order) - 1 - i
        col = C_HANDS if k.startswith("ours") else DIM
        ax.plot([p10, p90], [y, y], color=col, lw=4, solid_capstyle="round")
        ax.plot([mean], [y], "o", ms=18, color=col, mec=BG, mew=2)
        ax.text(p90 + 1.2, y, f"{mean:.0f} %  ({p10:.0f}–{p90:.0f})", va="center", fontsize=21, color=FG)
        ax.text(mean, y - 0.3, f"{dn:.0f} working days down", va="center", ha="center", fontsize=17, color=DIM)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(names[::-1], fontsize=21)
    ax.set_xlim(30, 100)
    ax.set_ylim(-0.6, len(order) - 0.4)
    ax.tick_params(axis="x", labelsize=18)
    ax.set_xlabel("Available, % of working days in the first year", fontsize=19, color=FG)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    f.text(0.33, 0.93, "dot: mean · line: P10–P90", fontsize=17, color=DIM)
    foot(f, "Model: desktop-lpbf/reliability/availability_model.py, 20,000 simulated years each; inputs mostly estimates")
    save(plt, f, "availability.png")


def chart_split():
    plt, f = fig()
    ax = f.add_axes([0.33, 0.17, 0.62, 0.68], facecolor=BG)
    order = ["ours", "ours_changed", "commercial", "commercial_premium"]
    names = ["FT-1 as designed", "FT-1 with the changes", "Commercial,\nuniversity lab", "Commercial,\npremium contract"]
    for i, k in enumerate(order):
        tot_, h, s, p = SPLIT[k]
        y = len(order) - 1 - i
        x = 0
        for v, c in ((h, C_HANDS), (s, C_SERV), (p, C_PARTS)):
            ax.barh(y, v, left=x, height=0.62, color=c, edgecolor=BG, lw=2)
            if v >= 7:
                ax.text(x + v / 2, y, f"{v}", ha="center", va="center", fontsize=19, color="#0d1117", weight="bold")
            x += v
        ax.text(x + 1.5, y, f"{tot_} days", va="center", fontsize=21, color=FG)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(names[::-1], fontsize=21)
    ax.set_xlim(0, 122)
    ax.tick_params(axis="x", labelsize=18)
    ax.set_xlabel("Working days down in a year (mean)", fontsize=19)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    legend3(f, 0.95)
    foot(f, "Model: desktop-lpbf/reliability/out/summary.md (means of 20,000 simulated years)")
    save(plt, f, "downtime-split.png")


def chart_schedule():
    plt, f = fig()
    ax = f.add_axes([0.34, 0.14, 0.48, 0.76], facecolor=BG)
    rows = [("Daily, once a day it runs", T_DAILY, len(P_DAILY)),
            ("Before each build", T_BEFORE, len(P_BEFORE)),
            ("After each build", T_AFTER, len(P_AFTER)),
            ("Weekly, or every 10 builds", T_WEEKLY, len(P_WEEKLY)),
            ("Monthly", T_MONTHLY, len(P_MONTHLY)),
            ("Every six months", None, 2),
            ("Filter change, by pressure drop", (30, 120), 1)]
    for i, (lab, t, n) in enumerate(rows):
        y = len(rows) - 1 - i
        if t is None:
            ax.text(2, y, "time not given in the plan", va="center", fontsize=18, color=TAGC["gap"])
        else:
            lo, hi = t
            ax.barh(y, lo, height=0.56, color=C_HANDS, edgecolor=BG, lw=2)
            if hi > lo:
                ax.barh(y, hi - lo, left=lo, height=0.56, color=C_HANDS, alpha=0.4, edgecolor=BG, lw=2)
            ax.text(hi + 3, y, f"{lo}–{hi} min" if hi > lo else f"{lo} min", va="center", fontsize=20, color=FG)
        ax.text(170, y, f"{n} task{'s' if n > 1 else ''}", fontsize=18, color=DIM, va="center")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=20)
    ax.set_xlim(0, 150)
    ax.tick_params(axis="x", labelsize=17)
    ax.set_xlabel("Minutes for one trained person, per session", fontsize=18)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    f.text(0.34, 0.93, "pale: the upper end of a range", fontsize=16, color=DIM)
    f.text(0.97, 0.93, "estimate", fontsize=18, color=TAGC["estimate"], ha="right", weight="bold")
    foot(f, "Sums of the per-task times in desktop-lpbf/reliability/maintenance-plan.md (estimates); "
            "filter change: the model's 0.5–2 h")
    save(plt, f, "schedule.png")


def chart_ranked(ids, name, title_note):
    plt, f = fig()
    n = len(ids)
    ax = f.add_axes([0.37, 0.12, 0.55, 0.76], facecolor=BG)
    xmax = max(days(c) for c in ids)
    for i, c in enumerate(ids):
        y = n - 1 - i
        r = D(c)
        x = 0
        for v, col in ((float(r["hands_on_days"]), C_HANDS), (float(r["service_wait_days"]), C_SERV),
                       (float(r["parts_wait_days"]), C_PARTS)):
            if v > 0:
                ax.barh(y, v, left=x, height=0.64, color=col, edgecolor=BG, lw=2)
            x += v
        ch = days(c, "ours_changed")
        ax.plot([ch, ch], [y - 0.38, y + 0.38], color=FG, lw=3, solid_capstyle="butt")
        ax.text(max(x, ch) + xmax * 0.02, y, f"{d1(c)} → {d1(c, 'ours_changed')}", va="center", fontsize=18, color=FG)
    ax.set_yticks(range(n))
    ax.set_yticklabels([f"{SHORT[c]} ({c})" for c in ids][::-1], fontsize=18)
    ax.set_xlim(0, xmax * 1.25)
    ax.tick_params(axis="x", labelsize=16)
    ax.set_xlabel("Working days down a year: bars as designed, white tick with the changes", fontsize=17)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    legend3(f, 0.975)
    f.text(0.37, 0.895, title_note, fontsize=16, color=DIM)
    foot(f, "Model: desktop-lpbf/reliability/out/downtime_by_cause.csv (means; inputs are estimates)")
    save(plt, f, name)


def chart_events():
    plt, f = fig()
    ids = sorted(SHORT, key=lambda c: -ev(c))[:14]
    n = len(ids)
    ax = f.add_axes([0.37, 0.12, 0.55, 0.78], facecolor=BG)
    xmax = max(ev(c) for c in ids)
    for i, c in enumerate(ids):
        y = n - 1 - i
        e, ec = ev(c), ev(c, "ours_changed")
        ax.barh(y, e, height=0.64, color=C_HANDS, edgecolor=BG, lw=2)
        ax.plot([ec, ec], [y - 0.38, y + 0.38], color=FG, lw=3)
        ax.text(max(e, ec) + xmax * 0.02, y, f"{e1(c)} → {e1(c, 'ours_changed')}", va="center", fontsize=18, color=FG)
    ax.set_yticks(range(n))
    ax.set_yticklabels([f"{SHORT[c]} ({c})" for c in ids][::-1], fontsize=18)
    ax.set_xlim(0, xmax * 1.25)
    ax.tick_params(axis="x", labelsize=16)
    ax.set_xlabel("Events a year: bars as designed, white tick with the changes", fontsize=17)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    f.text(0.37, 0.93, "The 14 most frequent; planned checks follow the calendar", fontsize=16, color=DIM)
    foot(f, "Model: desktop-lpbf/reliability/out/downtime_by_cause.csv (means; inputs are estimates)")
    save(plt, f, "events.png")


def chart_group(ids, name):
    """Each cause in the group: FT-1 as designed and with the changes, days a year by component."""
    plt, f = fig()
    rows = []
    for c in ids:
        rows += [(c, "ours"), (c, "ours_changed")]
    n = len(rows)
    ax = f.add_axes([0.42, 0.14, 0.47, 0.72], facecolor=BG)
    xmax = max(days(c, s) for c, s in rows)
    labels = []
    for i, (c, s) in enumerate(rows):
        y = n - 1 - i - (i // 2) * 0.5
        r = D(c, s)
        x = 0
        for v, col in ((float(r["hands_on_days"]), C_HANDS), (float(r["service_wait_days"]), C_SERV),
                       (float(r["parts_wait_days"]), C_PARTS)):
            if v > 0:
                ax.barh(y, v, left=x, height=0.7, color=col, edgecolor=BG, lw=2)
            x += v
        ax.text(x + xmax * 0.02, y, f"{d1(c, s)} d", va="center", fontsize=20, color=FG)
        labels.append((y, f"{SHORT[c]} ({c})" if s == "ours" else "with the changes", s))
    ax.set_yticks([l[0] for l in labels])
    ax.set_yticklabels([l[1] for l in labels], fontsize=18)
    for t, l in zip(ax.get_yticklabels(), labels):
        t.set_color(FG if l[2] == "ours" else DIM)
    ax.set_xlim(0, max(xmax * 1.3, 1.0))
    ax.set_ylim(min(l[0] for l in labels) - 0.7, max(l[0] for l in labels) + 0.7)
    ax.tick_params(axis="x", labelsize=17)
    ax.set_xlabel("Working days down a year, first year (mean)", fontsize=18)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    legend3(f, 0.95)
    foot(f, "Model: desktop-lpbf/reliability/out/downtime_by_cause.csv; inputs in model-inputs.csv (estimates)")
    save(plt, f, name)


def chart_flow():
    """What happens on a fault: the hardware first, then the supervisor's safe stop; the proposed hold."""
    import matplotlib.patches as mp
    plt, f = fig()
    ax = f.add_axes([0, 0, 1, 1], facecolor=BG)
    ax.set_xlim(0, 1300)
    ax.set_ylim(880, 0)
    ax.axis("off")

    def box(x, y, w, h, title, lines, edge, dashed=False):
        ax.add_patch(mp.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=4,rounding_size=14", fc="#161b22", ec=edge,
                                       lw=3, ls="--" if dashed else "-"))
        ax.text(x + 20, y + 40, title, fontsize=22, weight="bold", color=FG, va="center")
        for i, ln in enumerate(lines):
            ax.text(x + 20, y + 86 + i * 38, ln, fontsize=18, color=FG if not dashed else DIM, va="center")

    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=DIM, lw=3,
                                                                      mutation_scale=28))

    box(30, 30, 600, 230, "1  A sensor or a status trips",
        ["interlock contact, laser status word,", "O₂, a thermocouple, a stage flag,", "the Pi's link, the cooling flow"],
        GRID)
    box(670, 30, 600, 230, "2  Hardware acts on its own",
        ["safety relay opens both laser loops", "limit controller opens the heaters", "room O₂ relay closes the argon"],
        TAGC["source"])
    box(30, 330, 1240, 300, "3  The supervisor's safe stop (supervisor.py, safe_stop)",
        ["stop the scan list  →  emission off  →  both stages stop where they are  →  vibrator off",
         "heaters off (not on a lost Pi link: the Pi's own watchdog drops them)",
         "argon keeps flowing, unless the room's O₂ is low",
         "the layer in progress is logged incomplete; the fault code goes in the event log",
         "state: SAFE_STOP → STOPPED.  The build ends."], C_HANDS)
    box(30, 700, 1240, 150, "4  Proposed, not written: hold and resume",
        ["argon on, plate hot, layer recorded; clear the fault, re-home, resume (reliability study, §3.1)"],
        TAGC["gap"], dashed=True)
    arrow(630, 145, 670, 145)
    arrow(950, 262, 950, 328)
    arrow(330, 262, 330, 328)
    arrow(650, 632, 650, 698)
    save(plt, f, "fault-flow.png")


GROUP_CHARTS = {"fault-x4.png": ["X4"], "fault-window.png": ["O1", "O2"], "fault-laser.png": ["L1", "L2"],
                "fault-scanhead.png": ["O3"], "fault-gas.png": ["G4", "G3", "G5"], "fault-software.png": ["S1", "S2"],
                "fault-filter.png": ["G1"], "fault-people.png": ["X1", "X2"], "fault-piston.png": ["P1"],
                "fault-cooling.png": ["C1"], "fault-interlock.png": ["L3"], "fault-feed.png": ["H2", "H1"],
                "fault-heat.png": ["P2"], "fault-recoater.png": ["R1", "R2", "R3"],
                "fault-power.png": ["F1"]}


def charts():
    ASSETS.mkdir(exist_ok=True)
    chart_availability()
    chart_split()
    chart_schedule()
    ranked = sorted(SHORT, key=lambda c: -days(c))
    chart_ranked(ranked[:14], "faults-ranked-1.png", "Ranks 1–14 of 27, by days down as designed")
    chart_ranked(ranked[14:], "faults-ranked-2.png", "Ranks 15–27 of 27, by days down as designed")
    chart_events()
    chart_flow()
    for name, ids in GROUP_CHARTS.items():
        chart_group(ids, name)


# ------------------------------------------------------------------------------------------------------ the beats
A = f"{REL}/assets"
BEATS: list[dict] = []
SECTION = [""]


def F(k, v, tag=None):
    d = {"k": k, "v": str(v)}
    if tag:
        d["tag"] = tag
    return d


SAY_FORMS = [(r"(\d) percent\b", r"\1 %"), (r"(\d) degrees?\b", r"\1 °C"), (r"(\d) parts per million", r"\1 ppm"),
             (r"(\d) millimeters?\b", r"\1 mm"), (r"(\d) watts?\b", r"\1 W"), (r"(\d) millibar", r"\1 mbar"),
             (r"plus (\d+) mbar", r"+\1 mbar"), (r"(\d) liters?\b", r"\1 L"), (r"(\d) volts?\b", r"\1 V"),
             (r"\bE H S\b", "EHS"), (r"\bI P G\b", "IPG"), (r"\bU P S\b", "UPS")]


def screen_forms(t: str) -> str:
    for a_, b_ in SAY_FORMS:
        t = re.sub(a_, b_, t)
    return t


def beat(heading, say, visual, facts=(), gap="", min_s=0):
    b = {"id": f"8.{len(BEATS) + 1:04d}", "section": SECTION[0], "heading": heading,
         "say": screen_forms(" ".join(say.split())),
         "visual": visual, "facts": list(facts), "gap": gap}
    if min_s:
        b["min_s"] = min_s
    BEATS.append(b)


def img(name, caption="", full=False):
    v = {"type": "image", "path": f"{A}/{name}"}
    if caption:
        v["caption"] = caption
    if full:
        v["full"] = True
    return v


def rimg(path, caption="", full=False):
    """A figure that already lives in the repo (path relative to the repository root)."""
    assert (ROOT / path).exists(), path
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


def i_(cid, key, scen="ours"):
    return inp(cid, scen)[key]


def rate(cid, scen="ours"):
    return rng(i_(cid, "rate_lo", scen), i_(cid, "rate_hi", scen), "a year")


def fixh(cid, scen="ours"):
    return rng(i_(cid, "fix_h_lo", scen), i_(cid, "fix_h_hi", scen), "h")


def partsw(cid, scen="ours"):
    return f"{float(i_(cid, 'p_parts', scen)) * 100:.0f} % of stops, {rng(i_(cid, 'parts_d_lo', scen), i_(cid, 'parts_d_hi', scen), 'd')}"


def kills(cid, scen="ours"):
    return f"{float(i_(cid, 'kills_build', scen)) * 100:.0f} % of stops"


def build_beats():
    p10, p50, p90, mean, dn, _, _ = AV["ours"]
    c10, c50, c90, cmean, cdn, _, _ = AV["ours_changed"]
    u10, u50, u90, umean, udn, _, _ = AV["commercial"]
    s_tot, s_h, s_s, s_p = SPLIT["ours"]
    c_tot, c_h, c_s, c_p = SPLIT["ours_changed"]

    # ---------------------------------------------------------------------------------------------- opening
    sec("Chapter 8")
    beat("Maintenance and failure recovery",
         "Chapter eight: maintenance and failure recovery. First the scheduled service, task by task. Then the "
         "likely faults, ranked by the downtime they cost, and for each: the symptom, the diagnosis, the fix, "
         "the cost, and a safe restart.",
         title("8 · Maintenance and failure recovery",
               "Scheduled service, then the likely faults, ranked, and how to recover from each"))
    beat("Where this chapter's numbers come from",
         "Every number here comes from the reliability study for issue 448. Nobody publishes how often these "
         "machines are down, so most of its rates are estimates, and they are tagged that way.",
         lst("The reliability study (desktop-lpbf/reliability/)",
             [("Causes of downtime, each with mechanism and sources", str(len(causes)), "source"),
              ("Simulated years per scenario, Monte Carlo", "20,000", "model"),
              ("First-hand reports of outages, fires, failed makers", "38", "source"),
              ("University and lab equipment pages read", "65 of 73", "source"),
              ("Literature reviews on Edison", "8", "source"),
              ("Measured fleet downtime found", "none", "gap")]),
         [F("Study", "issue 448, merged 2026-12-15", "source"), F("Causes", f"{len(causes)}", "source"),
          F("Rates", "mostly estimates", "estimate"), F("Measured downtime", "none published", "gap")])
    beat(f"FT-1's first year: {mean:.0f} % available as designed",
         f"As designed, FT-1 would be available about {mean:.0f} percent of its first year: {dn:.0f} working "
         f"days down. With the study's changes, about {cmean:.0f} percent. A commercial machine in a university "
         f"lab: {umean:.0f} percent.",
         img("availability.png"),
         [F("As designed", f"{mean:.0f} % ({p10:.0f}–{p90:.0f})", "model"),
          F("With the changes", f"{cmean:.0f} % ({c10:.0f}–{c90:.0f})", "model"),
          F("Commercial, university lab", f"{umean:.0f} % ({u10:.0f}–{u90:.0f})", "model"),
          F("Days down a year", f"{dn:.0f} → {cdn:.0f}", "model")])
    beat("Most of the downtime is waiting for parts",
         f"Of those {s_tot} days, {s_p} are spent waiting for parts: the used laser, scan head, card and lens "
         f"have no spares. Spares on the shelf alone lift FT-1 to {ONLY['spares'][3]} percent.",
         img("downtime-split.png"),
         [F("As designed", f"{s_h} / {s_s} / {s_p} d", "model"), F("With the changes", f"{c_h} / {c_s} / {c_p} d", "model"),
          F("Split", "hands-on / person / parts"),
          F("Spares only", f"{ONLY['spares'][3]} %", "model"),
          F("Procedures and fixes only", f"{ONLY['procs'][3]} %", "model")])
    beat("This plan assumes the study's changes",
         "The service plan here assumes the study's changes. They are proposals, not yet in the design files. "
         "Where a step depends on one that isn't written or bought, a red banner says so.",
         lst("The changes, in five kinds",
             [("Spares on the shelf: slides, window, lens, head, card, laser", "$6,000–12,000", "estimate"),
              ("Gauges: HEPA pressure drop, box pressure, argon transducers", "", ""),
              ("Checks scripted in ftctl, hold and resume after a stop", "software", ""),
              ("Procedures agreed with EHS: filter change, incidents", "", ""),
              ("Three trained operators", "20–40 person-hours", "estimate")]),
         [F("All the changes", "$9,500–24,000", "estimate"), F("Spares", "$6,000–12,000", "estimate"),
          F("Without 2nd laser, head, card", "$3,000–5,500", "estimate"), F("Status", "proposals in causes.csv")],
         gap="Not adopted yet: the changes are proposals in desktop-lpbf/reliability/causes.csv")

    # ---------------------------------------------------------------------------------------------- schedule
    sec("Scheduled service")
    beat("The schedule at a glance",
         f"The whole schedule: about {T_DAILY[0]} minutes a day, half an hour before each build, up to an hour "
         f"after it, under an hour a week, and about two hours a month.",
         img("schedule.png"),
         [F("Daily", f"{T_DAILY[0]} min", "estimate"), F("Before a build", rng(*T_BEFORE, "min"), "estimate"),
          F("After a build", rng(*T_AFTER, "min"), "estimate"), F("Weekly", rng(*T_WEEKLY, "min"), "estimate"),
          F("Monthly", f"{T_MONTHLY[0]} min", "estimate"), F("Source", "maintenance-plan.md")])

    daily = [(r[0].split(";")[0].replace(" (*ftctl*)", ""), r[2].split(",")[0], "estimate") for r in P_DAILY]
    beat("Daily: room O₂, cooling, argon, the log",
         "Once a day it runs: the room oxygen monitor reads about 20.9 percent and self-tests, the cooling "
         "flows before the laser comes on, the argon covers the day's builds, and someone reads the filter's "
         "pressure drop and the log.",
         lst("Daily, on days the machine runs", daily),
         [F("Interval", "once a day it runs"), F("Time", f"{T_DAILY[0]} min", "estimate"),
          F("Guards against", "X2, G3, C1, G5, G1", "source"), F("Tools", "none"), F("Who", "one trained operator")],
         min_s=7)
    beat("Daily: shut down, and prove the chain",
         "At the end of the day: laser keyed off, argon closed, powder in closed metal cans. The control "
         "design also asks for a daily proof test of the interlock chain; the maintenance plan tests it "
         "monthly.",
         lst("End of the day, and the chain proof test",
             [("Laser off and keyed off", "", ""), ("Argon closed at the cylinders", "", ""),
              ("Powder and waste in closed, labeled metal containers", "5 min", "estimate"),
              ("Proof test: E-stop, key, lid, beam tube, one at a time", "daily?", "gap")]),
         [F("Time", "5 min", "estimate"), F("Proof test", "commission.chain_proof_test"),
          F("Control README", "daily, laser off"), F("Maintenance plan", "monthly")],
         gap="Open: the chain proof test is daily in control/README.md §2.2, monthly in the maintenance plan")

    sec("Every build: before")
    beat("Before each build: a fresh cover slide",
         "Before every build, fit a clean cover slide under the window; the lid is open anyway. Clean the old "
         "one with isopropanol, hold it to a light, and scrap it if it's pitted or burned.",
         v4(4, "Cover slide, Ø101.6", caption="The cover slide goes into its holder under the window (v4)", lead=0.5),
         [F("Part", "Ø100 × 1 mm fused-silica slide", "source"), F("Stock", "20 slides, $24.50–30.00 each", "source"),
          F("Tool", "by hand; isopropanol, lens tissue, gloves"), F("Time", "5 min", "estimate"),
          F("Guards against", "O1, O2", "source"), F("Worth", gain("O1"), "model")])
    beat("Before each build: the blade's silicone cord",
         "Look along the blade's silicone cord. At any nick, cut a new one from stock: a nick streaks every "
         "layer after it.",
         v4(6, "Silicone-cord blade", "2 x M2 button head", caption="The cord and its clamp on the hopper (v4)"),
         [F("Part", "3 mm silicone cord, 46 mm long", "source"), F("Fasteners", "2 × M2 button head", "source"),
          F("Tool", "1.3 mm hex key", "source"), F("Time", "2 min", "estimate"),
          F("Stock", "$20–50 a length", "estimate"), F("Guards against", "R1, R2", "source")])
    beat("Before each build: clear the piston gap",
         "Vacuum the gap around the plate, then run the piston through a full stroke while the supervisor "
         "reads its current. Rising current means fines in the 0.1 millimeter gap.",
         v4(5, "Well block, Ø40.00 bore", "Fibreglass rope wiper", caption="The plate, the well block and the rope "
            "wiper (v4)"),
         [F("Gap", "0.1 mm radial", "source"), F("Tool", "vacuum rated for metal dust"),
          F("Time", "5 min", "estimate"), F("Guards against", "P1", "source")],
         gap="Not written yet: the stroke-current check in ftctl")
    beat("Before each build: dried powder, dose set for the lot",
         "Load powder from a dried lot, sealed until now, and log its time in air: for aluminum, water matters "
         "more than oxygen. The hopper's dose is calibrated for each lot.",
         lst("Powder for this build",
             [("Dried in the vacuum oven, overnight, ahead of time", "", ""),
              ("Sealed until now; time in air logged", "", ""),
              ("Dose calibrated for this lot: 3 doses × 6 pulse lengths", "18 doses", "source"),
              ("Dose and spread test: 20 cycles, spread varies under 15 %", "CV < 15 %", "estimate")]),
         [F("Time", "5 min", "estimate"), F("Drying", "overnight, ahead of time"),
          F("Calibration", "commission.dose_calibration"), F("Guards against", "H1, H2", "source")])
    g5 = causes["G5"]
    beat("Before each build: argon and cooling",
         "The argon on the manifold must cover the build plus 30 percent, with a full cylinder standing by. A "
         "build of three test bars uses two or three cylinders. Then check the cooling flow.",
         v4(6, "Harris two-cylinder header", "regulator, 0-145 psig", caption="The two-cylinder header and its "
            "regulator (v4)"),
         [F("Argon, three test bars", "15–24 std m³", "model"), F("Margin", "build + 30 %", "estimate"),
          F("Cylinders", "2–3 size 300 a build", "model"), F("Time", "2 min", "estimate"),
          F("Guards against", "G5, C1", "source")],
         gap="Not in the design yet: pressure transducers on the argon manifold")
    beat("Before each build: a bead-blasted plate",
         "The plate must be bead-blasted: matte, with no mirror image of a lamp. It sends about 0.04 watts "
         "back toward the fiber; an as-machined plate, up to 2. The first layers go on powder.",
         rimg("desktop-lpbf/analysis/optics/back-reflection/img/surface_finish_16mm.png",
             caption="Back reflection by surface finish (back-reflection analysis, issue 451)"),
         [F("Bead-blasted", "about 0.04 W back", "model"), F("As-machined or ground", "0.2–2 W back", "model"),
          F("Time", "1 min", "estimate"), F("Guards against", "L2", "source")])
    beat("Arming: what the supervisor checks",
         "At arming, the supervisor checks the safety relay and the laser's status, and won't arm on a "
         "back-reflection alarm. The plan wants it to name an open contact, but only the lid has its own "
         "input.",
         lst("At arming (automatic)",
             [("Safety relay closed: E-stop, lid, beam tube, key, 4 thermal switches", "SAFETY_OK", "source"),
              ("Laser supply on, no fault bits", "STA word", "source"),
              ("No standing back-reflection alarm", "STA bit 3", "source"),
              ("Name the open contact", "lid only", "gap")]),
         [F("Time", "automatic"), F("Guards against", "L3, L2", "source"), F("Inputs to the Pi", "SAFETY_OK, LID_CLOSED")],
         gap="Not designed yet: an input per contact, so ftctl can name the open one")
    beat("The purge: a pressure-decay check, then O₂",
         f"Close the vent at plus 10 millibar and watch the pressure for 60 seconds; a fast decay means a leak, "
         f"likely the door gasket. Then purge to under {O2_START:.0f} parts per million, with both oxygen "
         f"sensors agreeing.",
         lst("Purge, before every build",
             [("Vent closed at +10 mbar, watch 60 s", "decay check", "estimate"),
              (f"Trace cell sampling at least", f"{SETTLE:.0f} s", SETTLE_T),
              ("Box O₂ before the first layer", f"< {O2_START:.0f} ppm", O2_START_T),
              ("Trace and percent sensors agree", "cross-check", ""),
              ("Purge time, CFD (low diffuser)", "3.1 min", "model"),
              ("Purge time, ftctl's simulated build", "14.6 min", "model")]),
         [F("Time", "6–8 min, mostly waiting", "estimate"), F("Guards against", "G4, G3", "source")],
         gap="Not in the design yet: the box-pressure transmitter; open: purge time, 3.1 min (CFD) vs 14.6 min (ftctl)")

    sec("Every build: during and after")
    beat("During the build: what stops it",
         "While it builds, the supervisor stops on high oxygen, a hot window ring or box air, a stage fault, "
         "or lost cooling. The plan adds trends: the window per layer, recoater current, and a camera frame "
         "per spread.",
         lst("Watched while it builds",
             [("Box O₂ while scanning: abort above", f"{O2_TRIP:.0f} ppm", O2_TRIP_T),
              ("Window ring: warn / stop", f"{WARN_C:.0f} / {FAULT_C:.0f} °C", WARN_T),
              ("Box air: hold / stop", f"{AIR_HOLD:.0f} / {AIR_FAULT:.0f} °C", AIR_FAULT_T),
              ("Stage: stall flag, or position error over", "0.05 mm", "source"),
              ("Scan-head cooling flow", "switch", "source"),
              ("Recoater current every stroke; camera frame each spread", "not written", "gap")]),
         [F("Fault codes", f"{N_CODES}", "source"), F("Polled", "every 0.05 s", "source")],
         gap="Not written yet: the per-stroke current log and the camera check (the Pi's camera code)")
    after = [(r[0].split(";")[0].split(", ground")[0].replace("Log any stop in [`downtime-log.csv`](downtime-log.csv) ([below](#the-downtime-log))",
                                                              "Log any stop in the downtime log"),
              r[2], "estimate" if minutes(r[2])[1] else "") for r in P_AFTER]
    beat("After the build: cool, recover, wipe down",
         "After the build, the plate cools under argon before air comes in. Sieve the powder in the glovebox "
         "or with a respirator, never blow it off with compressed air, and wipe the box down wet.",
         lst("After every build", after),
         [F("Vent below", f"plate {OPEN_C:.0f} °C", OPEN_C_T), F("Lid opens at", "O₂ ≥ 19.5 %", "source"),
          F("Time", rng(*T_AFTER, "min"), "estimate"), F("PPE", "respirator, nitrile gloves"),
          F("Guards against", "G1, H1, X2", "source")])
    beat("Every stop gets a row in the downtime log",
         "Every stop that takes FT-1 out of service gets a row in the downtime log. The columns are what the "
         "model needs, so after a year the log replaces the estimates.",
         tbl("desktop-lpbf/reliability/downtime-log.csv", ["Column", "What goes in it"],
             [["date, build_id", "the day it began; the build running"],
              ["cause_id", "the cause's id (G1, X3 ...), or NEW with a note"],
              ["during_build, build_lost", "1 or 0: was a build running; was it scrapped"],
              ["hands_on_h", "hours out of service for the work itself"],
              ["wait_service_d, wait_for", "working days waiting for a person, and whom"],
              ["wait_parts_d", "working days waiting for a part"],
              ["part, part_cost_usd", "the part replaced, and its cost"],
              ["notes", "anything else, such as the layer a held build resumed at"]]),
         [F("Rows logged so far", f"{LOG_ROWS}", "source"), F("Columns", f"{len(LOG_COLS)}", "source"),
          F("Time", "2 min a stop", "estimate"), F("At a year", "rates from the log (Jeffreys)")],
         min_s=10)

    sec("Weekly, monthly, six-monthly")
    weekly = [("Window top face, door gasket, rod's O-ring gland", "15 min", "estimate"),
              ("Fiber route (no bend under 200 mm), cap; coolant, strainer", "10 min", "estimate"),
              ("Trace analyzer zeroed on dry argon; room monitor self-test", "10 min", "estimate"),
              ("Plot the HEPA's pressure drop against builds", "5 min", "estimate"),
              ("Count the spares; reorder anything used", "5 min", "estimate"),
              ("If software changed: fresh PC and SD-card images", "15 min", "estimate")]
    beat("Weekly, or every 10 builds",
         "Weekly, or every ten builds: inspect the window's top face, the door gasket, the rod gland, the "
         "fiber's route and the coolant. Zero the analyzer, plot the filter's pressure drop, and count the "
         "spares.",
         lst("Weekly, or every 10 builds", weekly),
         [F("Time", rng(*T_WEEKLY, "min"), "estimate"), F("Clean HEPA", "about 0.25 kPa", "source"),
          F("HEPA limit", "the element's rated final drop", "gap"), F("Tool", "4 mm hex key for the gland plate", "source")],
         gap="Not chosen yet: the HEPA element's rated final pressure drop, which sets the change", min_s=7)
    beat("Monthly: laser power into the dump",
         "Monthly, fire the laser into the water-cooled dump at three settings and compare with the log. "
         "Lasers fade quietly: one Swiss center's gave 150 watts while showing 200.",
         v4(4, "Beam dump on its stand (L9, MK-31): laid out", "Beam dump on its stand (L9, MK-31): onto",
            caption="The water-cooled beam dump (v4)", max_s=9),
         [F("Settings", "3, against the log", "source"), F("Part", "water-cooled 1 kW beam dump", "source"),
          F("Time", "30 min", "estimate"), F("Pass band", "not set", "gap"), F("Guards against", "L1", "source")],
         gap="Not set yet: how far the measured power may drift before the laser is suspect")
    beat("Monthly: focus ladder and scanner grid",
         "Then a focus ladder and a scanner grid on a bead-blasted plate, level or leaning away from the lens "
         "axis. Never toward it: a polished plate tilted 10° can return over 200 watts into the fiber.",
         rimg("desktop-lpbf/analysis/optics/back-reflection/img/tilted_ladder_plate.png",
             caption="Power into the fiber from a tilted ladder plate (back-reflection analysis)"),
         [F("Ladder", "50 W, 500 mm/s, 5 mm lines", "source"), F("Plate heights", "−1 to +1 mm", "source"),
          F("Polished, 10° toward axis", "217–225 W back", "model"), F("Melt pool, tilted sideways", "23 W back", "model"),
          F("Time", "30 min", "estimate"), F("Guards against", "O1, O3, L2", "source")])
    monthly = [("Bump-test the room O₂ monitor with its kit", "10 min", "estimate"),
               ("Each interlock switch and the E-stop, guide laser only", "15 min", "estimate"),
               ("Slow leak test: closed box at +10 mbar for 10 min", "15 min", "estimate"),
               ("Heater leads: strain relief; each thermocouple vs a reference", "15 min", "estimate")]
    beat("Monthly: O₂, interlocks, leaks, heater leads",
         "Also monthly: bump-test the room oxygen monitor, test every interlock with the guide laser only, "
         "hold the closed box at plus 10 millibar for ten minutes, and check the heater leads and "
         "thermocouples.",
         lst("Monthly, the rest", monthly),
         [F("Monthly total", f"about {T_MONTHLY[0]} min", "estimate"), F("Sessions a year", "12 monthly + 2 six-monthly", "estimate"),
          F("Guards against", "G3, X2, L3, G4, P2", "source")],
         gap="Not written yet: the monthly checks scripted in ftctl's commissioning module")
    beat("Every six months, and at a year",
         "Every six months, span-check the trace analyzer against a certified gas, and service the cooling. At "
         "a year, the downtime log replaces the model's estimates.",
         lst("Every six months, and at a year",
             [("Trace analyzer: span check with certified low-O₂ gas", "6 months", "source"),
              ("Chiller coolant and filter, to its maker's schedule", "6 months", "source"),
              ("Building loop, if used: filter cartridge / water", "6 months / yearly", "source"),
              ("Log → model-inputs.csv → rerun the model", "at a year", "source")]),
         [F("Span gas", "$150–300", "estimate"), F("Spare cell", "$300–600", "estimate"),
          F("Time", "not given", "gap"), F("Guards against", "G3, C1", "source")],
         gap="Not quoted: the certified span gas and the spare analyzer cell")
    beat("The filter change: when, and why it matters",
         "The filter is changed by its pressure drop, not the calendar. It holds aluminum condensate that can "
         "ignite in air, and filter changes are when these fires happen. In Shanghai in 2023, one killed two "
         "people.",
         v4(5, "Exhaust HEPA filter on its cradle: laid out", "Exhaust HEPA filter on its cradle: onto",
            caption="The exhaust HEPA filter on its cradle (v4)"),
         [F("Changes", "2–8 per 250 running days", "estimate"), F("Time", "0.5–2 h once practiced", "estimate"),
          F("NIST's M270", "about 1 h, two people", "source"), F("AlSi10Mg dust, min. ignition", "80 mJ", "source"),
          F("Guards against", "G1, X2", "source")])
    beat("The filter change: what the procedure must settle",
         "The procedure isn't written. With EHS it must settle: two people in protective gear and no ignition "
         "sources; bagging the element out under argon; passivating it and venting any hydrogen; and grounding "
         "everything.",
         lst("The filter procedure must settle",
             [("Two people, PPE, no ignition sources, Class D or dry sand", "2 people", "source"),
              ("Bag-out under argon: the element never meets air", "", ""),
              ("Passivation or disposal; water on aluminum gives hydrogen", "", ""),
              ("Bonding and grounding: housing, bag or can, person", "", "")]),
         [F("Spare elements", "2 at $50–150", "estimate"), F("Agreed with", "EHS and the waste contractor"),
          F("When", "before the first aluminum build")],
         gap="Not written yet: the filter procedure, to be agreed with EHS before the first aluminum build")

    sec("Spares")
    def sp_rows(rs):
        out, tags = [], []
        for r in rs:
            name = re.sub(r"\s*\([^)]*\)", "", r[0].split(";")[0]).replace(", used", " (used)")
            out.append([name.replace(", tested on arrival", "")[:70], r[1], r[3], r[5]])
            tags.append("source" if "parts.csv" in r[4] else "estimate")
        return out, tags
    a, at = sp_rows(SPARES[:7])
    b, bt = sp_rows(SPARES[7:15])
    c, ct = sp_rows(SPARES[15:])
    beat("Spares on the shelf: the optics and the laser",
         "The spares start with the optics: twenty cover slides, a window, a lens, a second scan head and "
         "card, and a second used laser, worth buying once the first set has proven itself.",
         tbl("Spares (1 of 3)", ["Spare", "Qty", "Total", "For"], a, at, full=True), min_s=9)
    beat("Spares: switches, filters, seals, made parts",
         "Then an interlock switch and a safety relay, filter elements, a fan, an analyzer cell, seals, cord "
         "stock, and a spare plate and well block made with the first batch.",
         tbl("Spares (2 of 3)", ["Spare", "Qty", "Total", "For"], b, bt, full=True), min_s=10)
    beat("Spares: heat, feed and controls",
         "Last, heaters, thermocouples, a hopper, a sieve screen, a spare Pi and a drive for the disk image. "
         "In all, 6,000 to 12,000 dollars; 3,000 to 5,500 without the second laser, head and card.",
         tbl("Spares (3 of 3)", ["Spare", "Qty", "Total", "For"], c, ct, full=True), min_s=9)

    # ---------------------------------------------------------------------------------------------- fault handling
    sec("When something fails")
    beat("When something fails: hardware first",
         "When something fails, the hard-wired chain acts first: the safety relay cuts the laser, the limit "
         "controller cuts the heaters, the room monitor shuts the argon. Then the supervisor stops the scan "
         "and the stages and records the fault.",
         img("fault-flow.png"),
         [F("Fault codes", f"{N_CODES} in faults.py", "source"), F("Relay outputs drop", "within 15 ms", "source"),
          F("Laser diodes off", "within 500 ms", "source"), F("Pi watchdog", "5 s", "source"),
          F("Tests", "each fault ends in a safe stop")])
    beat("What the supervisor logs",
         "Events are written line by line, so they survive a crash. At the end, one file holds the samples, a "
         "row per layer marked complete or not, the fault codes, and the layer markers.",
         lst("The build log (logger.py)",
             [("Events as JSON lines while it runs: survive a crash", "", ""),
              (f"/samples: plate, block, O₂, window, box air, stages ...", f"{len(SAMPLE_FIELDS)} fields", "source"),
              ("/layers: one row per layer, with 'complete'", "", ""),
              ("/events: time, kind, fault code, text", "", ""),
              ("/markers: the scan card's layer start and end", "", ""),
              ("Slow signals from the Pi", "20 Hz", "source")]),
         [F("File", "one HDF5 a build", "source"), F("Time base", "the PC's monotonic clock")])
    beat("Today, a fault ends the build",
         "As the code stands, every fault ends the build. The study proposes hold and resume: keep the argon "
         "flowing and the plate hot, clear the fault, and carry on. Aluminum alloy paused for 24 hours kept "
         "its strength.",
         lst("Hold and resume, as proposed",
             [("After: interlock trip, cooling fault, argon change, power cut on a UPS, software stop", "", ""),
              ("Argon on, plate hot, layer recorded", "", ""),
              ("Builds saved by the control changes, per 250 running days", f"{saved('S1'):.1f}", "model"),
              ("AlSi10Mg paused 1 h and 24 h: no significant change", "NASA 2020", "source"),
              ("Paused 1–10 h: little change; 16 h: lower strength", "a 2024 study", "source")]),
         [F("Pause mark", "shortens as-built fatigue life", "source"), F("Status", "proposed, not written")],
         gap="Not written yet: hold and resume in ftctl (today SAFE_STOP → STOPPED, heaters off)")
    beat("Resuming a held build",
         "Once it's written, a resume goes: clear the fault, check the last camera frame, re-home, recoat once "
         "if the layer looks short, and go. Log the layer, and keep held builds out of fatigue tests.",
         lst("Resume, step by step (maintenance plan)",
             [("Keep the argon flowing and the plate at temperature", "", ""),
              ("Clear the fault", "", ""), ("Look at the last camera frame", "", ""),
              ("Re-home the stages", "", ""), ("Recoat once by hand if the layer looks short", "", ""),
              ("Resume; note the layer and the pause in the build log", "", ""),
              ("Mark the build: no fatigue tests unless the mark is machined", "", "")]),
         [F("Pause tolerated", "1–10 h", "source"), F("Not tolerated", "16 h", "source")],
         gap="Not written yet: hold and resume in ftctl", min_s=7)

    # ---------------------------------------------------------------------------------------------- ranking
    sec("The faults, ranked")
    rk = sorted(SHORT, key=lambda c: -days(c))
    beat("The faults, ranked by days down (1 of 2)",
         "FT-1's causes of downtime, ranked by working days down as designed; the white tick shows each one "
         "with the changes. Design faults lead, then the window, operators, the laser and the scan head.",
         img("faults-ranked-1.png"),
         [F(f"{SHORT[c]}", dd(c), "model") for c in rk[:5]] + [F("Source", "out/downtime_by_cause.csv")], min_s=12)
    beat("The faults, ranked (2 of 2)",
         "Further down: the piston, cooling, interlocks, powder, heat, the recoater and power. Small alone; "
         "together, many small faults and the waiting after each keep a machine down.",
         img("faults-ranked-2.png"), [F(f"{SHORT[c]}", dd(c), "model") for c in rk[14:19]], min_s=10)
    beat("How often each one happens",
         "Counted by events, the most frequent stops are the cover slide, software, planned checks, the blade "
         "and short feeds: about 86 unplanned stops in the first year, against 36 for a commercial machine.",
         img("events.png"),
         [F("Unplanned stops, year one", "86 vs 36 commercial", "model"),
          F("Per 250 running days", "148 vs 52", "model"), F("Most frequent", f"{SHORT[max(SHORT, key=ev)]}")],
         min_s=10)
    beat("The study's own chart",
         "The study's own chart. On the commercial machine, 63 of 77 days are waiting for a visit or parts. "
         "FT-1 never waits for a maker's engineer, but as designed it waits longer for parts.",
         rimg("desktop-lpbf/reliability/img/downtime-by-cause.png",
             full=True), min_s=8)

    # ---------------------------------------------------------------------------------------------- the faults
    sec("1 · First-year design faults")
    beat("1 · First-year design faults",
         f"The largest single cause is an unbuilt design meeting reality: parts that don't fit or wear too "
         f"fast, wiring and software fixes. The model expects 3 to 10 in year one, about {days('X4'):.0f} "
         f"working days.",
         img("fault-x4.png"),
         [F("How often", rate("X4"), "estimate"), F("Hands-on", f"{fixh('X4')} each", "estimate"),
          F("Remade parts", partsw("X4"), "estimate"), F("Days a year", dd("X4"), "model"),
          F("Share, with the changes", f"{days('X4', 'ours_changed') / SPLIT['ours_changed'][0] * 100:.0f} %", "model")])
    beat("Design faults: find, fix, restart",
         "There's no fault code for these: a part binds, cracks, leaks or wears. Keep spares of the made parts "
         "and shop time booked. After a fix, rerun that part's commissioning check from chapter six.",
         lst("A design fault",
             [("Symptom: binds, cracks, leaks, wears, or doesn't work as drawn", "", ""),
              ("Diagnose: against the CAD and the commissioning ladder", "", ""),
              ("Fix: a spare made part, or a redraw and a remake", f"{fixh('X4')} hands-on", "estimate"),
              ("Restart: rerun that part's commissioning check (chapter 6)", "", "")]),
         [F("Change", f"made-part spares, stock, shop time: {cost('X4')}", "estimate"), F("Worth", gain("X4"), "model"),
          F("Who", "the people who built it")])
    beat("Lab-built machines get redesigned",
         "Other lab-built machines show the pattern: NIST's mirror lost its coating, and Heriot-Watt's rigid "
         "spreaders jammed. None says how long it was down, so this stays the least certain input.",
         lst("Redesigned after commissioning (anecdotes.csv)",
             [("NIST: folding mirror lost its coating", "about 275 °C", "source"),
              ("Heriot-Watt: rigid spreaders jammed, became a silicone cord", "", ""),
              ("TU Berlin: vibration motors added to a clogging funnel", "", ""),
              ("New designs start at 0.15–0.47 of their mature MTBF", "MIL-HDBK-189C", "source")]),
         [F("Time lost", "not reported", "gap"), F("X4's rate", rate("X4"), "estimate")])

    sec("2 · Window, cover slide and lens")
    beat("2 · A sooted cover slide",
         f"Soot on the cover slide absorbs a little of the beam and makes a thermal lens, moving FT-1's focus "
         f"1.2 to 2.3 millimeters. The window ring runs warm: a warning at {WARN_C:.0f} degrees, a stop at "
         f"{FAULT_C:.0f}.",
         v4(4, "Surface thermocouples: beam tube, window ring", "Surface thermocouples' miniature plugs",
            caption="The window ring's thermocouple (v4)"),
         [F("Focus shift, sooted slide", "1.2–2.3 mm", "model"), F("Under the slide", "54–56 °C", "model"),
          F("Warn / stop", f"{WARN_C:.0f} / {FAULT_C:.0f} °C", WARN_T),
          F("Bimetal backstop", f"{STRAY_C:.0f} °C", STRAY_T), F("How often", rate("O1"), "estimate")])
    beat("Window fouling: diagnose and fix",
         "Trend the ring's temperature per layer, and hold the slide to a light. After a warning, burn a focus "
         "ladder before the next build. The fix is a fresh slide, in minutes; burned-in spots never clean off.",
         img("fault-window.png"),
         [F("Fix", f"{fixh('O1', 'ours_changed')}", "estimate"), F("Days a year", dd("O1"), "model"),
          F("Worth", gain("O1"), "model"), F("Builds saved", f"{saved('O1'):.1f} per 250 running days", "model"),
          F("Stock", "20 slides", "estimate")])
    beat("A cracked window or a damaged lens",
         "A sooted slide under a parked beam can crack, and spatter can fuse to glass. As designed there's no "
         "spare window or lens, so damage means days to weeks of waiting.",
         v4(4, "Window stack (MK-02): laid out", "Window stack (MK-02): onto", caption="The window stack (v4)",
            max_s=12),
         [F("Window", "Ø100 × 5 mm, $905", "source"), F("Used lens", "up to $540", "source"),
          F("Hands-on", fixh("O2"), "estimate"), F("Parts wait, as designed", partsw("O2"), "estimate"),
          F("Days a year", dd("O2"), "model"), F("Worth", gain("O2"), "model")])
    beat("Window: restart safely",
         "To restart: seat the glass, check that the ring's thermocouple still touches, close and purge with "
         "the decay check, then burn a 50 watt focus ladder on a bead-blasted plate.",
         lst("Restart after a window fault",
             [("Seat the slide or window; ring thermocouple in contact", "", ""),
              ("Lid closed; pressure-decay check; purge", f"< {O2_START:.0f} ppm", O2_START_T),
              ("Focus ladder on a bead-blasted plate", "50 W", "source"),
              ("Log the stop: O1 or O2", "", "")]),
         [F("Window swap", "0.5–2 h", "estimate"), F("Ladder", "50 W, 5 mm lines", "source")])

    sec("3 · The laser and its fiber")
    beat("3 · The laser loses power, or stops",
         "The laser is a used 400 watt fiber laser of unknown hours. A slow fade trips nothing; it shows as "
         "worse surfaces and porosity. A hard failure shows as a laser fault.",
         v4(3, "IPG YLR-400-SM-EOS", None, caption="The used 400 W fiber laser (v4)", lead=0.5),
         [F("Laser", "used IPG YLR-400-SM-EOS", "source"), F("How often", rate("L1"), "estimate"),
          F("Fault", "LASER_FAULT: Error/Ready, STA bits", "source"), F("Days a year", dd("L1"), "model"),
          F("Lost build", kills("L1"), "estimate")])
    beat("The laser: diagnose",
         "The supervisor logs the laser's status word and error code. Read its hours over the serial port, "
         "then measure the power into the dump at three settings. Low power with clean optics means the "
         "source.",
         lst("Diagnosing the laser",
             [("Status word and error code, logged with the fault", "STA, RMEC", "source"),
              ("Hours and firmware over RS-232", "RET, RFV", "source"),
              ("Serial link", "57,600 baud", "source"),
              ("Power into the dump at 3 settings vs the log", "monthly check", "source"),
              ("Clean the slide and window first; check the fiber route", "", "")]),
         [F("Hands-on", fixh("L1"), "estimate"), F("Who", "us; IPG for a repair")])
    beat("The laser: fix, and what it costs",
         "There's no repair in the lab. As designed, a replacement takes 10 to 60 working days to find, ship "
         "and test. With a tested second laser on the shelf, it's a swap. The backup listing was about 4,000 "
         "dollars.",
         img("fault-laser.png"),
         [F("Wait, as designed", partsw("L1"), "estimate"), F("Spare laser", money(causes['L1']['change_cost_lo'], causes['L1']['change_cost_hi']), "source"),
          F("Swap, with a spare", fixh("L1", "ours_changed"), "estimate"), F("Worth", gain("L1"), "model")])
    beat("Back reflection into the fiber",
         "Light reflected back up the fiber can burn the collimator. The head sits 30 millimeters off center, "
         "so a level plate's reflection misses. The supervisor polls the laser's back-reflection bit five "
         "times a second.",
         v4(3, "Collimator", None, caption="The collimator on the process fiber (v4)", lead=0.5),
         [F("Head offset", "30 mm", "source"), F("On axis it could return", "up to 342 W", "model"),
          F("Polled", "5 Hz while scanning", "source"), F("Fault", "BACK_REFLECTION", "source"),
          F("Days a year", dd("L2"), "model")])
    beat("After a back-reflection stop",
         "After a back-reflection stop, inspect the plate and the layer before anything else, then the fiber "
         "and the collimator. Restart with 50 watt lines. Whether this laser has back-reflection protection is "
         "still a question for IPG.",
         lst("Restart after a back-reflection stop",
             [("Inspect the plate and the layer before anything else", "", ""),
              ("Plate: bead-blasted, level or leaning away from the axis", "", ""),
              ("Fiber: no bend under 200 mm moving, 100 mm static", "200 / 100 mm", "source"),
              ("Collimator: look for heat damage", "", ""),
              ("First lines at 50 W, watching the bit", "50 W", "source")]),
         [F("Fiber tray", "$50–100", "estimate"), F("Ask IPG", "with the serial number")],
         gap="Open with IPG: does this unit have back-reflection protection, and at what power does it trip?")

    sec("4 · The scan head and its card")
    beat("4 · The scan head and its card",
         "The scan head is a used 2003 unit, driven by a used card in the PC. Galvos drift as they warm; hard "
         "failures are a galvo, its board, the supplies, the card or the cable.",
         v4(3, "hurrySCAN 25 (SN 28805", "hurrySCAN turret's lens cell", caption="The used scan head (v4)"),
         [F("Head", "used SCANLAB hurrySCAN 25, 2003", "source"), F("Card", "used RTC4 PCIe, $400", "source"),
          F("How often", rate("O3"), "estimate"), F("Faults", "SCANNER_FAULT, RTC_ERROR", "source"),
          F("Drift seen elsewhere", "53–68 µm in a build", "source")])
    beat("Scan head: diagnose and fix",
         "Read the head's status through the card, check its 15 volt supplies on a current-limited bench "
         "supply, then try the spare cable. As designed, a failed head waits 5 to 30 days for a used one.",
         img("fault-scanhead.png"),
         [F("Recalibration", "4–16 h", "estimate"), F("Wait, as designed", partsw("O3"), "estimate"),
          F("Spare head, card, cable", cost("O3"), "estimate"), F("Days a year", dd("O3"), "model"),
          F("Worth", gain("O3"), "model")])
    beat("Scan head: restart",
         "After a swap, load the correction file, check the guide laser on the target, burn a grid on a "
         "witness plate, and correct it before any build.",
         lst("Restart after a head or card swap",
             [("Head status read through the card: power OK, temperature OK", "", ""),
              ("Correction file loaded", "", ""), ("Guide laser on the target", "", ""),
              ("Grid on a bead-blasted witness plate; new correction", "", "")]),
         [F("Monthly", "grid on a witness plate"), F("Fallback", "a Teensy XY2-100 driver", "gap")],
         gap="Not written: the Teensy XY2-100 fallback controller named in the design")

    sec("5 · Gas: leaks, sensors, argon")
    beat("5 · Gas: O₂ climbs during a build",
         f"Rising oxygen means a leak, a sensor reading wrong, or argon running out. Over {O2_TRIP:.0f} parts "
         f"per million while scanning, the supervisor aborts the layer and stops, with the argon still flowing.",
         img("fault-gas.png"),
         [F("Abort while scanning", f"> {O2_TRIP:.0f} ppm", O2_TRIP_T), F("Hold before a layer", f"up to {O2_HOLD:.0f} s", O2_HOLD_T),
          F("Faults", "O2_HIGH, O2_TIMEOUT", "source"), F("Leaks (G4)", dd("G4"), "model"),
          F("Sensing (G3)", dd("G3"), "model"), F("Argon (G5)", dd("G5"), "model")])
    beat("Leaks: find them with the pressure decay",
         "The box runs slightly above the room, so gaps leak outward. Watch the pressure decay, swap the door "
         "gasket first, then check the rod gland and the fittings. The door lifts above 22 millibar.",
         v4(4, "Poured-in-place door gasket", None, caption="The door gasket (v4)", lead=0.5),
         [F("Box pressure", "+5–10 mbar", "source"), F("Door lifts above", "+22 mbar", "model"),
          F("Leak hunt", fixh("G4"), "estimate"), F("How often", rate("G4"), "estimate"),
          F("Spares", "gasket, O-rings: $50–150", "estimate")])
    beat("O₂ sensing: two sensors, one check",
         "The used trace analyzer's cell is of unknown age, and cells drift. Compare it with the percent "
         "sensor during the purge, and zero it on dry argon. A cell that never rises isn't seeing the box.",
         v4(5, "Trace O2 analyzer, Alpha Omega", "Exhaust percent O2 transmitter", caption="The trace analyzer and "
            "the exhaust's percent sensor (v4)"),
         [F("Analyzer", "used Alpha Omega Series 3000", "source"), F("Cell life", "3–4 months to 24 months", "source"),
          F("Spare cell", "$300–600", "estimate"), F("Fix", fixh("G3", "ours_changed"), "estimate"),
          F("Worth", gain("G3"), "model")])
    beat("Argon runs out, or the regulator fails",
         "There's no level alarm: the first sign is low flow and rising oxygen. Swap to the standing cylinder "
         "and check the regulator's outlet pressure. With no full cylinder on hand, it's one to three days.",
         v4(5, "Argon supply: size 300 cylinder 1", "Argon supply: flowmeter regulator", caption="A cylinder and its "
            "regulator (v4)"),
         [F("Swap", fixh("G5"), "estimate"), F("No full cylinder", "1–3 d", "estimate"),
          F("How often, as designed", rate("G5"), "estimate"), F("Tool", "wrench for the CGA 580 nut", "source"),
          F("Regulator fault rate", "not in the study", "gap")],
         gap="Not in the design yet: transducers on the manifold and an automatic changeover")
    beat("Gas: restart safely",
         f"To restart after a gas fault: close the lid, run the decay check, and purge to under {O2_START:.0f} "
         f"parts per million with both sensors agreeing. After a room alarm, nobody goes in until it reads "
         f"normal.",
         lst("Restart after a gas fault",
             [("Room O₂ normal first; alarm below", f"{ROOM:.1f} %", ROOM_T),
              ("Lid closed; pressure decay at +10 mbar for 60 s", "", ""),
              ("Purge; trace cell sampling", f"≥ {SETTLE:.0f} s", SETTLE_T),
              ("Box O₂ under", f"{O2_START:.0f} ppm", O2_START_T),
              ("Trace and percent sensors agree", "", "")]),
         [F("Room alarm", "closes the argon in hardware", "source")])

    sec("6 · The PC, the Pi and the software")
    beat("6 · The PC, the Pi and the software",
         "The supervisor is new code on a Windows PC, with a Raspberry Pi and the scan card. A crash, a lost "
         "link or a worn SD card stops the build: 10 to 40 times in year one.",
         v4(3, "PC with the RTC4: tower", "PC with the RTC4: SCANLAB RTC4 PCIe board", caption="The PC and its scan "
            "card (v4)"),
         [F("How often", rate("S1"), "estimate"), F("Faults", "IO_LINK_LOST, RTC_ERROR, INTERNAL_ERROR", "source"),
          F("Pi link lost after", "2 s", "source"), F("Days a year", dd("S1"), "model")])
    beat("Software stops: diagnose and fix",
         "Start from the event log, which survives a crash. A lost Pi link is two seconds without a reply: "
         "check power, cable and SD card. Restore the last good image instead of debugging on the machine.",
         img("fault-software.png"),
         [F("Hands-on", fixh("S1"), "estimate"), F("Spare Pi + I/O board", cost("S1"), "source"),
          F("Simulated 15 mm build", "about 13 s", "source"), F("Worth", gain("S1"), "model")],
         gap="Not done yet: PC and SD-card images, a read-only root on the Pi, a spare Pi")
    beat("Software: restart",
         "After a software stop, the heaters are off and the argon still on. Restart the supervisor and let it "
         "home hot; today the build is lost. Keep the PC off the campus network.",
         lst("Restart after a software stop",
             [("Read the event log; note the fault code", "", ""),
              ("Restore the image if the PC or the Pi won't come up", "", ""),
              ("Restart the supervisor; it purges, heats and homes hot", "", ""),
              ("The build: lost today; resumed with hold and resume", "", "")]),
         [F("Licenses, IT (S2)", dd("S2"), "model"), F("Builds saved, control changes", f"{saved('S1'):.1f} per 250 d", "model")])

    sec("7 · The filter")
    beat("7 · The filter clogs",
         "As the filter loads, the flow over the bed falls, the plume lingers, and porosity rises. As designed "
         "nothing reads the pressure drop, so the first sign may be the parts.",
         img("fault-filter.png"),
         [F("Changes, as designed", rate("G1"), "estimate"), F("Days a year", dd("G1"), "model"),
          F("Gauge, trap, 2 elements", cost("G1"), "estimate"), F("Worth", gain("G1"), "model")],
         gap="Not in the design yet: a pressure-drop gauge across the HEPA")
    beat("The filter: fix and restart",
         "Change the element by the procedure, with the box idle and cool. Restart with a purge and the decay "
         "check, and log the new element's pressure drop to plan the next change.",
         lst("Change and restart",
             [("Box idle, plate cool, argon off at the box", "", ""),
              ("Two people; bag-out under argon; passivate away from the machine", "", ""),
              ("New element; log its clean pressure drop", "~0.25 kPa", "source"),
              ("Purge from air, with the decay check", "", "")]),
         [F("Change", fixh("G1", "ours_changed"), "estimate"), F("Spare elements", "2", "estimate")],
         gap="Not written yet: the filter procedure")

    sec("8 · People and lockouts")
    beat("8 · No trained operator free",
         "When the one or two people who know the machine are away, it waits: about 7 days in year one. The "
         "fix costs no cash: train three operators and build checklists into the supervisor.",
         img("fault-people.png"),
         [F("Days a year (X1)", dd("X1"), "model"), F("Training", "20–40 person-hours", "estimate"),
          F("Worth", gain("X1"), "model"), F("Two-person job", "the filter change", "source")])
    beat("A safety lockout after an incident",
         "A fire, an oxygen alarm or a laser incident shuts the machine for weeks or months while EHS "
         "investigates. A dust hazard analysis and an incident plan come before the first aluminum build.",
         lst("Before the first aluminum build",
             [("Dust hazard analysis", "NFPA 660", "source"),
              ("Written procedures: filter, powder, cleaning", "", ""),
              ("Incident plan agreed with EHS and the LSO", "", ""),
              ("Lockout wait if it happens, as designed", f"{rng(i_('X2', 'service_d_lo'), i_('X2', 'service_d_hi'), 'd')}", "estimate")]),
         [F("How often", rate("X2"), "estimate"), F("Days a year (X2)", dd("X2"), "model"),
          F("Cost", "$0–500, mostly staff time", "estimate")],
         gap="Not done yet: the dust hazard analysis and the incident plan")

    sec("9 · The piston and its seal")
    beat("9 · The piston binds",
         "The plate rides in a heated well with a 0.1 millimeter gap and a rope wiper. Fines get past the "
         "wiper until the stage stalls, and a worn gland also lets oxygen in.",
         v4(5, "Rod gland plate with its seals (MK-07): laid out", "Rod gland plate with its seals (MK-07): onto",
            caption="The rod gland plate and its O-rings (v4)"),
         [F("Gap", "0.1 mm radial", "source"), F("Stall check", "flag, or position error > 0.05 mm", "source"),
          F("How often", rate("P1"), "estimate"), F("Days a year", dd("P1"), "model"),
          F("Lost build", kills("P1"), "estimate")])
    beat("The piston: diagnose and fix",
         "Check the stage current's trend, then cool the bed, vacuum the gap, and check the wiper and the "
         "gland's O-rings. Repeat the hot piston test: ten strokes at 200 degrees, then strokes at less and "
         "less motor current until it stalls.",
         img("fault-piston.png"),
         [F("Cleaning", fixh("P1"), "estimate"), F("Tool", "4 mm hex key, 4 × M5", "source"),
          F("Hot test", "10 strokes at 200 °C", "source"), F("Margin in simulation", "4× on 100 N", "model"),
          F("Spare plate + well block", cost("P1"), "estimate")])
    beat("The piston: restart",
         "Home the piston hot, so its zero is at working temperature, and check the plate sits level with the "
         "well. A stall usually scraps the build.",
         lst("Restart after a piston fault",
             [("Gap vacuumed; wiper and O-rings checked or replaced", "", ""),
              ("Hot piston test passes", "10 strokes", "source"),
              ("Home hot; plate level with the well top", "", ""),
              ("New build: a stall scraps the running one", kills("P1"), "estimate")]),
         [F("Builds saved, change", f"{saved('P1'):.1f} per 250 d", "model")],
         gap="Not written yet: the piston current logged each layer")

    sec("10 · Chilled water")
    beat("10 · The cooling water stops",
         "The laser and the scan head are water-cooled. If the building's chilled water stops, the loop warms "
         "2.2 degrees a minute and the laser stops within 1.6 to 2.9 minutes: safe, but the build is lost.",
         rimg("desktop-lpbf/fast-track/img/cad-cooling-skid.png",
             caption="The cooling skid (cooling/, issue 411)"),
         [F("Loop volume", "16.6 L", "model"), F("Warming", "2.2 K/min at 2.5 kW", "model"),
          F("Laser stops after", "1.6–2.9 min", "model"), F("Fault", "COOLING_FAULT (WATER_OK)", "source"),
          F("Days a year", dd("C1"), "model")])
    beat("Cooling: diagnose and fix",
         "The supervisor sees one input for the whole string, so check each contact by hand: the flow "
         "switches, tank level, the controller's alarms, the leak sensor. Then call Facilities, top up, clean "
         "the strainer or swap the pump.",
         img("fault-cooling.png"),
         [F("Top-up or cleaning", "0.5–2 h", "estimate"), F("Pump or chiller swap", "0.5–2 d", "estimate"),
          F("Trips", "20.5 / 25.5 °C", "source"), F("Worth", gain("C1"), "model")],
         gap="Open with Facilities: chilled-water shutdowns, and outage notices to the operator")
    beat("Cooling: restart",
         "Restart with the loop at 22 degrees and flowing. The design's dew-point check at arming isn't in the "
         "code yet.",
         lst("Restart after a cooling fault",
             [("Loop at its set point and flowing", "22 °C", "source"),
              ("Every contact in the string closed; safety relay reset", "", ""),
              ("Dew point at least 2 K below the supply", "2 K", "source"),
              ("New build, or resume once hold and resume exists", "", "")]),
         [F("Builds saved, change", f"{saved('C1'):.1f} per 250 d", "model")],
         gap="Not written yet: the dew-point check at arming (an SHT45 on the Pi)")

    sec("11 · Interlock trips")
    beat("11 · An interlock trips mid-build",
         "Any open contact, the E-stop, the lid, the beam tube, the key or a temperature switch, cuts the "
         "laser in hardware, and the supervisor stops. With new wiring and a sprung lid, expect 3 to 15 trips "
         "in year one.",
         v4(4, "Lid interlock: Omron D4NS-2CF", "Beam-tube interlock switch", caption="The lid switch, its key and the "
            "beam-tube switch (v4)"),
         [F("How often", rate("L3"), "estimate"), F("Fault", "INTERLOCK_OPEN", "source"),
          F("Switch life", "B10d 2,000,000 cycles", "source"), F("Days a year", dd("L3"), "model")])
    beat("Interlocks: find the open contact",
         "Only the lid has its own input, so check the rest by hand with the laser off. An opened temperature "
         "switch means something got hot: look for a stray beam first.",
         img("fault-interlock.png"),
         [F("Thermal switches", f"4, open at {STRAY_C:.0f} °C", STRAY_T), F("Diagnosis", fixh("L3"), "estimate"),
          F("Spare switch + relay", cost("L3"), "estimate"), F("Worth", gain("L3"), "model")],
         gap="Not designed yet: an input per contact, so ftctl can name the open one")
    beat("Interlocks: restart safely",
         "Close the contact, reset the safety relay, and start the laser's supply. Then run the proof test: "
         "open each device alone and check that the chain opens. It's the only way to find a stuck contact.",
         lst("Restart after a trip",
             [("Cause found and cleared", "", ""), ("SAFETY RESET, then LASER START", "", ""),
              ("Proof test: E-stop, key, lid, beam tube, one at a time", "", ""),
              ("Resume the build only once hold and resume exists", "", "")]),
         [F("Outputs drop", "within 15 ms", "source"), F("Builds saved, change", f"{saved('L3'):.1f} per 250 d", "model")])

    sec("12 · Powder and the feed")
    beat("12 · Short feeds and bridging",
         "The hopper feeds through a 1.5 millimeter slit. Too little powder leaves bare patches; a damp lot "
         "bridges and stops feeding. Expect 5 to 25 short feeds in year one, half of them losing the build.",
         v4(6, "Ø40 hopper and blade (MK-08, M3): laid out", "Vibration motor, QFF-130", caption="The hopper and its "
            "vibration motor (v4)"),
         [F("Slit", "1.5 mm", "source"), F("How often", rate("H2"), "estimate"), F("Fix", fixh("H2"), "estimate"),
          F("Lost build", kills("H2"), "estimate"), F("Days a year", dd("H2"), "model")])
    beat("The feed: diagnose and fix",
         "Look for bare patches in the camera frame, weigh a few doses against the lot's calibration, re-dry a "
         "damp lot, and fit the backup shutter if a lot runs free.",
         img("fault-feed.png"),
         [F("Calibration", "3 doses × 6 pulses", "source"), F("Shutter", "drawn, not in the first order", "source"),
          F("Spare hopper", cost("H2"), "source"), F("Worth", gain("H2"), "model")],
         gap="Not written yet: the camera capture and the spread check")
    beat("Powder handling",
         "Sieves blind and tear, and damp powder brings hydrogen. Keep two or three dried, sealed lots ready, "
         "log the humidity, and handle powder in the glovebox or with a respirator.",
         lst("Powder handling (H1)",
             [("Two or three dried, sealed lots ready", "", ""),
              ("Room humidity and each lot's time in air logged", "", ""),
              ("Spare sieve screen", "$50–150", "estimate"),
              ("Particles when an overflow door opened", "849,000 /cm³", "source")]),
         [F("How often", rate("H1"), "estimate"), F("Days a year", dd("H1"), "model"), F("Worth", gain("H1"), "model")])

    sec("13 · Heat")
    beat("13 · A heater or thermocouple fails",
         f"The heaters run at {SET_C:.0f} degrees, and their leads run down a moving rod. A broken thermocouple "
         f"reads open and the heaters drop; a dead heater shows as a plate that never gets hot.",
         v4(5, "Heater plate Ø39.8", "Plate thermocouple, 1/16", caption="The plate, its heaters and its "
            "thermocouple (v4)"),
         [F("Set point", f"{SET_C:.0f} °C", SET_T), F("Soft / hard limit", f"{SOFT_C:.0f} / {LIMIT_C:.0f} °C", SOFT_T),
          F("Heat-up timeout", f"{HEAT_TO / 60:.0f} min", HEAT_TO_T), F("Faults", "TC_OPEN, HEAT_TIMEOUT", "source"),
          F("How often", rate("P2"), "estimate")])
    beat("Heat: diagnose, fix, restart",
         f"Check each cartridge and thermocouple for continuity, power off, and swap from stock. If the "
         f"{LIMIT_C:.0f} degree limit tripped, it latches: find out why before resetting it. Then heat and hold "
         f"{SET_C:.0f} for a minute.",
         img("fault-heat.png"),
         [F("Swap", fixh("P2"), "estimate"), F("Cartridge", "24 V 50 W, $20–30", "source"),
          F("Thermocouple", "type K, $15–30", "estimate"), F("Ready", f"±{BAND_K:.0f} K for 60 s", BAND_T),
          F("Days a year", dd("P2"), "model")])

    sec("14 · The recoater and its blade")
    beat("14 · Streaks, a crash, a damaged drive",
         "A nicked cord streaks every later layer. A part that curls up gets hit by the blade: a crash. A hard "
         "strike can bend the carriage or jam the stage inside the box.",
         v4(6, "Cord clamp (MK-08)", "Carriage bracket and arm", caption="The cord clamp and the carriage arm (v4)"),
         [F("Blade wear (R1)", rate("R1"), "estimate"), F("Crash (R2)", rate("R2"), "estimate"),
          F("Drive damage (R3)", rate("R3"), "estimate"), F("Fault", "STAGE_FAULT", "source")])
    beat("The recoater: diagnose and fix",
         "Streaks show in the camera frame; swap the cord with a 1.3 millimeter hex key. After a crash, find "
         "the curled part and check the clamp and arm. A new stage ships in one to five days, for about 3,000 "
         "dollars.",
         img("fault-recoater.png"),
         [F("Cord swap", fixh("R1", "ours_changed"), "estimate"), F("Tool", "1.3 mm hex key", "source"),
          F("New stage", "about $3,000, 1–5 days", "source"), F("Breakaway mount, cover", cost("R3"), "estimate")],
         gap="Not designed yet: the breakaway blade mount and the cover over the stage")
    beat("The recoater: restart",
         "Re-home, run a dry stroke, and spread one layer while watching the camera. A crash usually scraps "
         "the build: what curled once will curl again.",
         lst("Restart after a recoater fault",
             [("Debris cleared; cord, clamp and arm checked", "", ""), ("Re-home; one dry stroke", "", ""),
              ("Spread one layer and look at the frame", "", ""),
              ("A crash scraps the build", kills("R2"), "estimate")]),
         [F("Builds saved, R2 change", f"{saved('R2'):.1f} per 250 d", "model"), F("Days a year, R1 + R2 + R3",
          f"{d1('R1')} + {d1('R2')} + {d1('R3')} d", "model"),
          F("With the changes", f"{d1('R1', 'ours_changed')} + {d1('R2', 'ours_changed')} + {d1('R3', 'ours_changed')} d",
            "model")])

    sec("15 · The box fan and the room")
    beat("15 · The box fan, and the room",
         f"The box fan keeps the stages under {AIR_FAULT:.0f} degrees; without it, the supervisor holds at "
         f"{AIR_HOLD:.0f} and stops at {AIR_FAULT:.0f}. A spare swaps in under an hour. Log the room's humidity "
         f"too.",
         v4(6, "Box fan (E7): laid out", "Box fan (E7): onto", caption="The box fan (v4)"),
         [F("Hold / stop", f"{AIR_HOLD:.0f} / {AIR_FAULT:.0f} °C", AIR_FAULT_T), F("Spare fan", cost("G2"), "source"),
          F("Fan (G2)", dd("G2"), "model"), F("Room (F2)", dd("F2"), "model")])

    sec("16 · Power loss mid-build")
    beat("16 · The power goes out mid-build",
         "On a power cut, everything fails safe: the argon valves close, the heaters drop, the laser loses "
         "power. With no UPS and no resume, the build is lost, but builds are hours, not days.",
         img("fault-power.png"),
         [F("How often", rate("F1"), "estimate"), F("Lost build, as designed", kills("F1"), "estimate"),
          F("Unpowered", "valves closed, heaters off", "source"), F("Days a year", dd("F1"), "model")])
    beat("After a power cut",
         "When power returns, nothing restarts on its own: the safety relay and the laser need resetting by "
         "hand. Check the room oxygen monitor, then purge again. The change is a UPS on the controls.",
         lst("When the power comes back",
             [("Room O₂ monitor reads normal", "", ""),
              ("PC, Pi and supervisor up; the log read", "", ""),
              ("Purge again before heating", "", ""),
              ("SAFETY RESET and LASER START by hand", "", ""),
              ("UPS on PC, Pi, stages, O₂ and heater control", cost("F1"), "source")]),
         [F("Saves", f"about {saved('F1'):.0f} build per 250 running days", "model"), F("UPS", "Eaton 5PX1500RTG2", "source")],
         gap="Not designed for FT-1 yet: a UPS on the controls, and hold and resume")

    # ---------------------------------------------------------------------------------------------- not settled
    sec("What the study could not settle")
    sa, sc = SENS["FT-1 as designed"], SENS["FT-1 with the changes"]
    beat("What the study could not settle",
         "What the study could not settle: nobody publishes measured downtime for these machines. Every rate "
         "here is an estimate or a vendor figure, so the order of the top ten is uncertain. That waiting "
         "dominates is not.",
         lst("What exists, and what doesn't",
             [("Fleet MTBF or MTTR for LPBF", "none found", "gap"),
              ("Makers' availability commitments", "EOS ≥ 95 %", "source"),
              ("Equipment pages that show a status", "10 of 65", "source"),
              ("Makers' service bulletins found", "none", "gap"),
              ("Calibration: EOS's 95 % under premium terms", "reproduced", "model")]),
         [F("Edison reviews", "8", "source"), F("Rates in the model", "estimates", "estimate")])
    beat("How much the estimates matter",
         f"The answers move most with the rates. Halve or double every rate, and FT-1 with the changes lands "
         f"between {sc[2]} and {sc[1]} percent, still above a commercial machine in a university lab.",
         tbl("Mean availability, % of working days (out/summary.md)",
             ["Every input of this kind", "FT-1 as designed", "FT-1 with the changes", "Commercial, university lab"],
             [[case] + [str(SENS[k][j]) for k in ("FT-1 as designed", "FT-1 with the changes",
                                                   "Commercial, university lab")]
              for j, case in enumerate(["As estimated", "Rates × 0.5", "Rates × 2", "Waits × 0.5", "Waits × 2",
                                        "Hands-on times × 0.5", "Hands-on times × 2"])],
             ["model"] * 7, full=True), min_s=10)
    xd, xc = X4S["FT-1 as designed"], X4S["FT-1 with the changes"]
    beat("The biggest unknown: first-year design faults",
         f"The least certain input is the largest: first-year design faults. Halved or doubled, FT-1 with the "
         f"changes comes to {xc[0]} or {xc[4]} percent. If they fall in year two as in development programs: {Y2[0]} to {Y2[1]} percent.",
         img("fault-x4.png"),
         [F("X4 × 0.5", f"{xc[0]} % ({xc[1]} d down)", "model"), F("As estimated", f"{xc[2]} % ({xc[3]} d)", "model"),
          F("X4 × 2", f"{xc[4]} % ({xc[5]} d)", "model"), F("Year two", f"{Y2[0]}–{Y2[1]} %", "model")])
    beat("Pieces this chapter relies on that don't exist yet",
         "Several pieces don't exist yet: hold and resume, the filter procedure, the gauges, the camera check, "
         "and the scripted monthly checks. And several prices were never quoted.",
         lst("Not written, designed, bought or quoted",
             [("Hold and resume in ftctl", "software", "gap"),
              ("Filter change procedure, agreed with EHS", "", "gap"),
              ("HEPA gauge, box-pressure transmitter, argon transducers", "", "gap"),
              ("Layer-camera capture and the spread check", "", "gap"),
              ("Monthly checks scripted; dew-point arming check", "", "gap"),
              ("An input per interlock contact", "", "gap"),
              ("Quotes: O₂ cell, span gas, safety relay, made spares", "", "gap"),
              ("IPG: back-reflection protection on this unit", "", "gap"),
              ("The window's argon sweep: not modeled, no CFD", "", "gap")]),
         [F("Status", "gaps, shown on screen")], gap="Not written or designed yet: the list on the left", min_s=10)
    beat("Where the files disagree",
         "A few files disagree: the interlock proof test is daily in one and monthly in another; the purge "
         "takes three minutes or nearly fifteen; and the causes file keeps an older plate figure.",
         lst("To settle",
             [("Chain proof test: control README daily, plan monthly", "", "gap"),
              ("Purge to 1000 ppm: CFD 3.1 min, ftctl simulation 14.6 min", "", "model"),
              ("Tilted polished plate: causes.csv 320–330 W, analysis 217–225 W", "", "model"),
              ("Fault codes: README says 22, faults.py has", f"{N_CODES}", "source"),
              ("Safe stop drops the heaters; the study's hold keeps them on", "", "gap")]),
         [F("For", "the build team")], min_s=8)
    beat("How this chapter gets better",
         "The fix is the downtime log. Log every stop; after a year the counts replace the estimates, and this "
         "chapter can be redrawn from FT-1's own record. That ends the walk-through, from the first order to "
         "routine maintenance.",
         title("End of chapter 8", "Log every stop: desktop-lpbf/reliability/downtime-log.csv"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-charts", action="store_true")
    a = ap.parse_args()
    if not a.no_charts:
        try:                                   # the shared renderer's slot lock: at most two heavy jobs on the runner
            sys.path.insert(0, str(HERE.parent))
            sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/video/every-step")
            from es import heavy_slot
        except ImportError:
            import contextlib
            heavy_slot = lambda label: contextlib.nullcontext()   # noqa: E731
        with heavy_slot("ch8 charts"):
            charts()
    build_beats()
    story = {"chapter": 8, "title": "Maintenance and failure recovery", "beats": BEATS}
    (HERE / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(BEATS)} beats -> {HERE / 'storyboard.json'}")


if __name__ == "__main__":
    main()
