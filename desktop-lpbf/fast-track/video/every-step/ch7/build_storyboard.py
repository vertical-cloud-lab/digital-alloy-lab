#!/usr/bin/env python3
"""Chapter 7 of the every-step video (issue 476), v2: operation.

Three parts, for FT-1 as it stands on 2026-12-18 (V2.md):
- the first build on the shallow Ø40 module: the coupon program (process/out/build_first_coupons_15mm.npz: five
  coupons, 15 mm tall, 500 layers of 30 um), from the powder to the coupons off the disc;
- normal operation: tensile bars in both orientations, the tall Ø40 module's three vertical bars and the T3's flat
  bars (open PR 562), with the gas each build takes against FT-1's one cylinder (open PR 561);
- swapping build modules, step by step (open PR 562), with ftctl's module checks.

Writes storyboard.json and the charts in assets/ from:
- ftctl's simulated runs of open PR 562's ftctl (sim_v2.py -> sim-v2.json: the first build as bought, the tall
  module's start-up and flush, the module checks), and the base's ftctl config (control/ftctl/config.py);
- open PR 562's build-modules/out/modules.json, its README, its CAD (cad/out/*.png, fit.json);
- open PR 505's procedures (procedures/06a-07i), PR 511's powder budget, PR 539's spreading at real size, PR 561's
  audit, PR 510's hold and resume and checks, PR 517's supply and gas notes, all read with es.pr_file at their pinned
  heads (es.OPEN_PRS);
- the base's process files (scan_program.json, rtc4.json, build_times_v2.csv), the maintenance plan, parts.csv and
  budget-35k, the v4 assembly video (clips), the DEM in feed-piston/out/dem and the robot study in feed-piston/out/mujoco.
Every number on screen is read from those files here, or is written next to the file it comes from.

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch7/build_storyboard.py             # charts + storyboard
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch7/build_storyboard.py --no-charts
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch7/build_storyboard.py --sim       # rerun sim_v2.py
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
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
SIM_JSON = HERE / "sim-v2.json"

sys.path.insert(0, str(HERE.parent))
import es  # noqa: E402

# ------------------------------------------------------------------------------------------------------ the data
sys.path.insert(0, str(CTL))
sys.dont_write_bytecode = True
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
SETTLE_S, _ = cfg("motion", "settle_s")
DOSE_D40 = ftcfg.DOSE_S["d40"]
CHOKE_D40 = ftcfg.CHOKE_S["d40"]
DOSE_T3 = ftcfg.DOSE_S["t3"]
FIELD_D40 = ftcfg.scan_field("FT-1", "d40")


def prf(pr: int, rel: str) -> Path:
    """A file on open PR `pr` at its pinned head (es.OPEN_PRS)."""
    return es.pr_file(pr, rel)


def rx(src, pat, grp=1):
    """The group of a regex in a text (or a file's text); fails loudly if the file no longer says it."""
    text = src if isinstance(src, str) else Path(src).read_text()
    m = re.search(pat, text, re.S)
    assert m, f"not found: {pat}"
    return m.group(grp)


def num(src, pat, grp=1):
    return float(rx(src, pat, grp).replace(",", ""))


# ---- ftctl's simulated runs on open PR 562's ftctl (sim_v2.py)
SIM2 = json.load(open(SIM_JSON)) if SIM_JSON.exists() else None

# ---- the base's scan program, its RTC timing and the thermal FE's build times
PROG = json.load(open(PROC / "out/scan_program.json"))
PSETS = PROG["psets"]
NOM, WIDE, SLOW = PSETS["nominal"], PSETS["wide"], PSETS["slow"]
RTC4 = json.load(open(PROC / "out/rtc4.json"))
BT2 = list(csv.DictReader(open(PROC / "out/build_times_v2.csv")))
_bt = next(r for r in BT2 if r["stroke_case"].startswith("v2 parks") and r["accel_mm_s2"] == "1000.0"
           and r["v_spread_mm_s"] == "40.0" and r["build_mm"] == "15.0")
BT_SET = [float(_bt[f"block at set point, A {a}: h"]) for a in ("0.3", "0.45", "0.6")]
BT_20K = [float(_bt[f"block 20 K below, A {a}: h"]) for a in ("0.3", "0.45", "0.6")]
BT_SET_S = float(_bt["block at set point, A 0.45: s a layer"])
BT_20K_S = float(_bt["block 20 K below, A 0.45: s a layer"])

# ---- the maintenance plan's per-build and daily tasks: (check, cause, time)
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
    r = next(r for r in rows if r[0].startswith(word) or word in r[0])
    return minutes(r[2])


T_DAILY_START = tuple(sum(minutes(r[2])[i] for r in P_DAILY if not r[0].startswith("End of day")) for i in (0, 1))
T_SLIDE = plan_min(P_BEFORE, "Fit a clean cover slide")
T_CORD = plan_min(P_BEFORE, "Look at the blade")
T_GAP = plan_min(P_BEFORE, "Vacuum the gap")
T_ARGON = plan_min(P_BEFORE, "Argon:")
T_COOL = plan_min(P_BEFORE, "Cooling:")
T_PLATE = plan_min(P_BEFORE, "The plate is bead-blasted")
T_LOG = plan_min(P_AFTER, "Log any stop")

# ---- parts.csv (with its phase under the $35,000 cap) and budget-35k's cut list
PARTS = {r["id"]: r for r in csv.DictReader(open(FT / "parts.csv"))}
BUDGET = (FT / "budget-35k/README.md").read_text()
CUTS = {}
for ln in BUDGET.split("<!-- BEGIN cuts -->", 1)[1].split("<!-- END cuts -->", 1)[0].splitlines():
    c = [x.strip() for x in ln.strip().strip("|").split("|")]
    if len(c) == 7 and c[0].isdigit():
        CUTS[c[1]] = {"rank": int(c[0]), "saved": c[3], "when": c[6]}


def cut(word):
    """The budget-35k cut whose name starts with `word`."""
    return next(v | {"name": k} for k, v in CUTS.items() if k.startswith(word))


def price(pid):
    r = PARTS[pid]
    lo, hi = float(r["unit_low"]), float(r["unit_high"])
    f = lambda v: f"${v:,.0f}" if v >= 100 else f"${v:,.2f}".replace(".00", "")   # noqa: E731
    return f(lo) if lo == hi else f"{f(lo)}–{f(hi)[1:]}"


def phase(pid):
    r = PARTS[pid]
    return r["phase_note"] or r["phase"]


GLOVE_BAG = next(r for r in csv.DictReader(open(FT / "budget-35k/adds.csv")) if r["add_id"] == "A01")

# ---- open PR 562: the build modules
B562 = "desktop-lpbf/fast-track/build-modules/"
MJ = json.load(open(prf(562, B562 + "out/modules.json")))
FIT = json.load(open(prf(562, B562 + "cad/out/fit.json")))
BMR = prf(562, B562 + "README.md").read_text()
POW = {p["module"]: p for p in MJ["powder"]}
BLD = {(b["module"], b["bars"], b["stage"]): b for b in MJ["builds"]}
B_V40, B_V40B = BLD[("v40", 3, "A")], BLD[("v40", 3, "B")]
B_T3_3, B_T3_1, B_T3T = BLD[("t3", 3, "A")], BLD[("t3", 1, "A")], BLD[("t3tall", 3, "A")]
B_D40 = BLD[("d40", 1, "A")]
CYL_M3 = sum(b["std_m3_full"][0] / b["cylinders_full"][0] for b in MJ["builds"]) / len(MJ["builds"])
DL = MJ["dead_leg_v40"]
HEATV = MJ["heat_v40"]
LIFT = FIT["lift_out_upward"]
SWAP_MIN = num(BMR, r"Each takes about (\d+) min, plus the purge")
SWAP_COLD_C = num(BMR, r"With the plate under (\d+) °C")
TUBE_HOT = rx(BMR, r"which runs about (\d+-\d+) °C in a\s+build")
SHALLOW_ROOM = rx(BMR, r"there is (\d+ mm) under the box for its (\d+ mm) of plate", 0)
OPENING = rx(BMR, r"opening of at least\s+(\d+ × \d+ mm) through the bench top")
MOTOR_MM = num(BMR, r"the motor (\d+) mm")
PORT_D = FIT["port"]["port_d"]
DOWELS = rx(BMR, r"The port plates use (two Ø\d+ dowels and four M\d+ screws)")
SEALS = rx(BMR, r"Port plate T's FKM O-rings and the gland cap's rod seals then sit at (\d+-\d+ °C)"
           if "then sit at" in BMR else r"port plate T's FKM O-rings and the gland cap's rod seals reach (\d+-\d+ °C)")
TUBE_COOL = rx(BMR, r"the tube's coolest point in the plate's travel is (\d+-\d+ °C)")
TUBE_DRAW = rx(BMR, r"it draws (\d+-\d+ W) from the well top")
STRESS_RELIEF = rx(BMR, r"for example (\d+ °C for \d+ h)")
V_DATES = rx(BMR, r"First vertical bars: about ([^*]+?)\.\*\*")
T_DATES = rx(BMR, r"first flat bars about ([^*]+?)\*\*")
BAR_EDGE = MJ["layout_v40"]["edge_margin_on_39_6"]
BLANK = MJ["blank"]

# ---- open PR 505: the written procedures
P505 = "desktop-lpbf/fast-track/procedures/"


def proc(name):
    return prf(505, P505 + name).read_text()


SOP, A07A, A07B, A07C, A07D, A07E, A07F, A07G, A07H, A07I = (
    proc(n) for n in ("06a-operating-sop.md", "07a-hopper-fill.md", "07b-spill-response.md",
                      "07c-cup-overflow-refill.md", "07d-substrate-disc.md", "07e-depowder.md",
                      "07f-powder-reuse.md", "07g-coupon-removal.md", "07h-fines-waste.md", "07i-attendance.md"))
TOOLS505 = list(csv.DictReader(open(prf(505, P505 + "tools-and-supplies.csv"))))
BAL505 = next(r for r in TOOLS505 if r["description"].startswith("Precision balance"))
OVEN505 = next(r for r in TOOLS505 if r["description"].startswith("Vacuum oven"))
POUR_CM = rx(A07A, r"no more than about (\d+) cm above")
RIM_GAP = rx(A07A, r"Stop (\d+) mm under the rim")
FILL_59 = rx(A07A, r"holds about (\d+) g")
NEED_53 = rx(A07A, r"needs about (\d+) g")
SPILL_G = rx(A07B, r"Up to about (\d+) g")
H2_L = rx(A07B, r"([\d.]+) L per gram of aluminum")
STOP_H = rx(A07C, r"About ([\d.]+) h a stop")
NOBODY = rx(A07C, r"(nobody opens FT-1 during a build to refill the hopper or empty the\s+overflow)")
TQ_FINAL = rx(A07D, r"Final torque: ([\d.]+) N·m")
TQ_SNUG = rx(A07D, r"Tighten to ([\d.]+) N·m, 1-2-3")
FLAT = rx(A07D, r"within ±([\d.]+) mm of their mean")
DISC_MIN = rx(A07D, r"under ([\d.]+) mm \(\*estimate\*\)")
BOW = rx(A07D, r"over ([\d.]+) mm \(\*estimate\*\)")
SKIM = rx(A07D, r"At about ([\d.]+) mm a skim")
DISC_BUILDS = rx(A07D, r"about (four) builds a disc")
UNLOAD = rx(A07E, r"unloading (\d+-\d+) min in all")
SIEVE_MIN = rx(A07E, r"recovery and sieving (\d+-\d+) min")
WIPE_MIN = rx(A07E, r"wipe-down (\d+) min")
REUSE = rx(A07F, r"(\d+ builds, \d+ days from first filling, or \d+ h of machine operation)")
SIEVE_UM = rx(A07F, r"sieve at (\d+) µm")
CARNEY = rx(A07F, r"Carney flow ≤ (\d+ s/\d+ g)")
APP_DEN = rx(A07F, r"apparent density ≥ ([\d.]+) g/cm³")
CUT_ABOVE = rx(A07G, r"about (\d+) mm above it")
SAW_MIN = rx(A07G, r"(\d+-\d+) min at the saw")
ACCEPT = rx(A07G, r"(98\.5 % of 2\.67 g/cm³)")
POROUS = rx(A07G, r"at most ([\d.]+) % porous")
OIL_CM = rx(A07H, r"at least\s+(\d+) cm over the solids")
PICKUP = rx(A07H, r"(half full or monthly)")
CHECK_MIN = rx(A07I, r"at least every (\d+) minutes")
ATTENDED = rx(A07I, r"At least (\d+) attended builds")

# ---- open PR 511: the Ø40 hopper and the powder a build takes
PB = json.load(open(prf(511, "desktop-lpbf/fast-track/process/out/powder_budget.json")))
PB15 = next(c for c in PB["cases"] if c["name"] == "first coupons, 15 mm" and c["rim_mm"] == PB["rim_new_mm"])
H35, H60 = PB["hoppers"]["35"], PB["hoppers"]["60"]
OVF = PB["overflow"]

# ---- open PR 539: spreading at real particle size
S539 = prf(539, "desktop-lpbf/analysis/spreading-3d/README.md").read_text()
LANDS = rx(S539, r"About (\d+) % of each dose lands on the plate")
RECOATS = rx(S539, r"Plan about (\d+) recoats before the first scan")
STROKES_275 = rx(S539, r"27\.5 g usable is about (\d+) strokes, (\d+) mm", 0)

# ---- open PR 561: the assumptions audit
A561 = prf(561, "desktop-lpbf/fast-track/assumptions-audit/README.md").read_text()
T3_NEEDS = rx(A561, r"the T3 build needs (\d+ g \(\d+-\d+)")
T3_BRIM = rx(A561, r"hopper's\s+~(\d+ g) brim fill")
DF_21 = rx(A561, r"so the dose factor is about ([\d.]+)")
D40_NEEDS = rx(A561, r"A Ø40 build of 10-15 mm cubes needs (\d+ g \(\d+-\d+\))")
R14 = prf(561, "desktop-lpbf/fast-track/assumptions-audit/recompute/R14-build-time-and-dwell/result.md").read_text()
T3_18H = rx(A561, r"A three-bar build takes ([\d.]+ h) unless")
LOWFLOW_OFF = "still off by default in ftctl" in A561

# ---- open PR 510: hold and resume, the stroke check
C510 = prf(510, "desktop-lpbf/fast-track/control/ftctl/config.py").read_text()
HOLD_ON = rx(C510, r"class Hold.*?enabled: bool = (\w+)")
HOLD_TO_H = float(rx(C510, r"class Hold.*?timeout_s: float = ([\d_.]+)").replace("_", "")) / 3600
HOLD_MAX = rx(C510, r"class Hold.*?max_per_layer: int = (\d+)")
GATE_S = float(rx(C510, r"gate_timeout_s: float = ([\d_.]+)").replace("_", ""))
SCREW_WARN = rx(C510, r"class Screw.*?warn_um: float = ([\d.]+)") if "class Screw" in C510 else "4.0"
SCREW_STOP = rx(C510, r"class Screw.*?stop_um: float = ([\d.]+)") if "class Screw" in C510 else "10.0"
VMAX = float(rx(C510, r"class Rehome:.*?vmax: float = ([\d.]+)"))
REHOME_N = rx(C510, r"class Rehome:.*?every_layers: int = (\d+)")
SPREAD_40 = CFG.motion.spread_speed

# ---- open PR 517: the powder order, the gauges, the filter
S517 = prf(517, "desktop-lpbf/fast-track/supply/README.md").read_text()
G517 = prf(517, "desktop-lpbf/fast-track/gas-monitoring/README.md").read_text()
POWDER_KG = rx(S517, r"(10 kg) of Carpenter Additive's PowderRange AlSi10Mg")
POWDER_USD = rx(S517, r"(\$[\d,]+), in stock")
POWDER_CANS = rx(S517, r"(two sealed \d+ kg containers)")
FIRST_NEED = rx(S517, r"(\d+-\d+ g) for commissioning and five builds")
OVEN517 = rx(S517, r"(MTI DZF-6020), 25 L")
BAL517 = rx(S517, r"(\d+ g × 0\.001 g)")
HEPA_RISE = rx(G517, r"\*\*(7\.5 mbar) \(3\.0 in\. w\.c\.\)\*\*")
HEPA_WARN = rx(G517, r"8\.5 \+ 5\.5 = ([\d.]+ mbar)")
HEPA_CHANGE = rx(G517, r"8\.5 \+ 7\.5 = ([\d.]+ mbar)")
PSIG_WARN = rx(G517, r"under (\d+ psig)")

# ---- the build-day steps a person does (minutes), with where each time comes from
PLAN_SRC = "maintenance-plan.md"
STEPS = [
    ("prep", "Start of day: room O₂, cooling, argon, log", *T_DAILY_START, PLAN_SRC),
    ("prep", "PPE on: coat, gloves, respirator", 3, 5, "ch7 estimate"),
    ("prep", "Powder weighed out in the purged glove bag", 15, 25, "ch7 estimate"),
    ("prep", "Lid open; hopper filled in the box", 7, 14, "ch7 estimate"),
    ("prep", "Disc fitted, torqued, level checked", 10, 15, "ch7 estimate"),
    ("prep", "Clean cover slide", *T_SLIDE, PLAN_SRC),
    ("prep", "Blade cord looked over", *T_CORD, PLAN_SRC),
    ("prep", "Piston gap vacuumed, full stroke", *T_GAP, PLAN_SRC),
    ("prep", "Plate is matte; argon and cooling", T_PLATE[0] + T_ARGON[0] + T_COOL[0],
     T_PLATE[1] + T_ARGON[1] + T_COOL[1], PLAN_SRC),
    ("prep", "Lid closed, decay check", 3, 5, "ch7 estimate"),
    ("prep", "Program loaded, checked, started", 2, 5, "ch7 estimate"),
    ("after", "Unloading and depowdering (PR 505)", *[int(x) for x in UNLOAD.split("-")], "PR 505 P-07e"),
    ("after", "Powder and waste put away", 5, 10, "ch7 estimate"),
    ("after", "Build log, lot record", *T_LOG, PLAN_SRC),
]
PREP = (sum(s[2] for s in STEPS if s[0] == "prep"), sum(s[3] for s in STEPS if s[0] == "prep"))
AFTER = (sum(s[2] for s in STEPS if s[0] == "after"), sum(s[3] for s in STEPS if s[0] == "after"))
DOSECAL = tuple(int(x) for x in rx(A07C, r"(\d+-\d+) min").split("-"))

LAYER_G = 0.050          # control/ftctl/commission.py layer_mass_g: one 30 um layer on the Ø40 in AlSi10Mg
TARGET_G = PB["target_g"]


def h_m(s):
    """seconds -> '4 h 21 min' or '14.6 min'."""
    m = s / 60
    if m < 60:
        return f"{m:.1f} min"
    return f"{int(m // 60)} h {int(round(m % 60)):02d} min"


def rng(a, b, fmt="{:.2f}"):
    return fmt.format(a) if abs(a - b) < 1e-9 else f"{fmt.format(a)}–{fmt.format(b)}"


# ------------------------------------------------------------------------------------------------------ the charts
BG, FG, DIM, GRID = "#0d1117", "#e6edf3", "#8b949e", "#30363d"
C_PERSON, C_MACHINE, C_THIRD = "#e76624", "#338ced", "#00a888"   # dataviz dark slots, validated on #0d1117
C_FOURTH = "#c862c9"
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


def clean(ax):
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)


def chart_timeline():
    """The first build's day: the person's steps, ftctl's states (PR 562's ftctl, as bought), no robot."""
    import matplotlib.patches as mp
    S = SIM2["runs"]["first"]
    t = S["times_s"]
    plt, f = fig(18.4, 8.8)
    ax = f.add_axes([0.12, 0.20, 0.86, 0.62], facecolor=BG)
    prep_h = (PREP[0] + PREP[1]) / 2 / 60
    m0 = prep_h
    segs = [("purge", t["purge_s"]), ("heat", t["heat_s"]), ("arm", t["home_s"] + 6.0),
            ("500 layers", t["build_s"]), ("cool", t["cooldown_s"]), ("vent", t["vent_s"])]
    x = m0
    for name, s in segs:
        w = s / 3600
        ax.barh(1, w, left=x, height=0.5, color=C_MACHINE, edgecolor=BG, lw=2)
        if w > 0.6:
            ax.text(x + w / 2, 1, name, ha="center", va="center", fontsize=20, color=BG, weight="bold")
        x += w
    ax.text(m0, 0.62, f"purge {t['purge_s'] / 60:.0f} min,\nheat {t['heat_s'] / 60:.0f} min", ha="left", va="top",
            fontsize=16, color=FG)
    xc = m0 + (t["startup_s"] + t["build_s"]) / 3600
    ax.text(xc + t["cooldown_s"] / 7200, 0.62, f"cool {t['cooldown_s'] / 60:.0f} min", ha="center", va="top",
            fontsize=16, color=FG)
    ax.text(xc + (t["cooldown_s"] + t["vent_s"] / 2) / 3600 + 0.15, 0.62,
            f"vent {t['vent_s'] / 60:.0f} min\n(timed)", ha="left", va="top", fontsize=16, color=FG)
    m1 = x
    after_h = (AFTER[0] + AFTER[1]) / 2 / 60
    ax.barh(2, prep_h, left=0, height=0.5, color=C_PERSON, edgecolor=BG, lw=2)
    ax.text(prep_h / 2, 2, "prep", ha="center", va="center", fontsize=20, color=BG, weight="bold")
    arm_t = m0 + (t["purge_s"] + t["heat_s"]) / 3600
    ax.barh(2, 0.12, left=arm_t, height=0.5, color=C_PERSON, edgecolor=BG, lw=1)
    ax.annotate("arm: SAFETY RESET,\nLASER START", (arm_t + 0.06, 2.27), (arm_t + 0.35, 2.62), fontsize=17, color=FG,
                arrowprops=dict(arrowstyle="-", color=DIM))
    ax.barh(2, m1 - arm_t - 0.12, left=arm_t + 0.12, height=0.5, color="none", edgecolor=C_PERSON, lw=1.5,
            hatch="//")
    ax.text((arm_t + m1) / 2, 2, f"in the room, checks every {CHECK_MIN} min (PR 505)", ha="center", va="center",
            fontsize=18, color=FG, bbox=dict(boxstyle="round,pad=0.2", fc=BG, ec="none"))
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
    clean(ax)
    hs = [mp.Patch(color=C_PERSON, label="a person (estimates; PR 505)"),
          mp.Patch(color=C_MACHINE, label="ftctl, simulated (model)")]
    f.legend(handles=hs, loc="upper left", ncol=2, frameon=False, fontsize=19, bbox_to_anchor=(0.12, 0.97))
    f.text(0.98, 0.93, f"start to safe-to-open {t['total_s'] / 3600:.1f} h; the day ≈ {end:.1f} h",
           fontsize=19, color=FG, ha="right")
    foot(f, "Machine: open PR 562's ftctl, simulated as bought (no percent O₂ sensor, X-LSM150A at 26 mm/s, the "
            "block at the set point). People: maintenance-plan.md, PR 505 and ch7 estimates.")
    save(plt, f, "timeline.png")
    return end


def chart_layer_time():
    S = SIM2["runs"]["first"]
    plt, f = fig()
    ax = f.add_axes([0.36, 0.17, 0.58, 0.68], facecolor=BG)
    sc, rc, dw = S["scan_s"]["mean"], S["recoat_s"]["mean"], S["dwell_s"]["mean"]
    rows = [("ftctl's simulation,\nas bought (26 mm/s)", [(sc, C_MACHINE, "scan"), (rc, C_THIRD, "recoat"),
                                                          (dw, C_PERSON, "dwell")]),
            ("FE layer, block at\nthe set point (A 0.45)", [(BT_SET_S, DIM, "")]),
            ("FE layer, block\n20 K below (A 0.45)", [(BT_20K_S, DIM, "")]),
            ("No dwell: scan and\nrecoat (simulated)", [(sc + rc, DIM, "")])]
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
    ax.set_xlim(0, 40)
    ax.set_ylim(-0.5, len(rows) - 0.1)
    ax.tick_params(axis="x", labelsize=18)
    ax.set_xlabel("Seconds a layer", fontsize=19)
    clean(ax)
    f.text(0.36, 0.92, "One layer of the 15 mm build, shallow Ø40", fontsize=24, color=FG, weight="bold")
    foot(f, "Top: open PR 562's ftctl, simulated as bought (sim-v2.json). FE rows: process/out/build_times_v2.csv\n"
            "(thermal FE, +10 K band, spread at 40 mm/s)", y=0.015)
    save(plt, f, "layer-time.png")


def decode_layers():
    import numpy as np
    z = np.load(PROC / "out/build_first_coupons_15mm.npz", allow_pickle=True)
    seg = np.cumsum(z["seg_delta_um"].astype(np.int64), axis=0) / 1000.0     # delta-coded by column, um -> mm
    return seg, z["kind"], z["part"], z["layer_ptr"], json.loads(str(z["meta"]))


def chart_layers():
    """Layers 1 and 2 of the program: every 6th hatch line (they are 0.1 mm apart), all contours."""
    import matplotlib.patches as mp
    seg, kind, part, ptr, meta = decode_layers()
    plt, f = fig()
    for j, k in enumerate((0, 1)):
        ax = f.add_axes([0.02 + j * 0.49, 0.12, 0.47, 0.72], facecolor=BG)
        a, b = ptr[k], ptr[k + 1]
        s, kd = seg[a:b], kind[a:b]
        ax.add_patch(mp.Circle((0, 0), 39.8 / 2, fc="#21262d", ec=DIM, lw=2))
        ax.add_patch(mp.Circle((0, 0), 15.0, fc="none", ec=DIM, lw=1, ls="--"))
        for x0, y0, x1, y1 in s[kd == 0][::6]:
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


def chart_hopper_d40():
    """The Ø40 hopper against the 15 mm build: what each source says (PRs 511, 562, 561, 539)."""
    plt, f = fig()
    ax = f.add_axes([0.40, 0.16, 0.55, 0.68], facecolor=BG)
    pp = SIM2["powder_plan"]["d40_500"]
    need = [("PR 562 / ftctl: dosed, 1.8×", pp["dosed_g"], C_MACHINE, "model"),
            ("PR 511: fill needed, 2.0×", PB15["hopper_needs_g"], C_MACHINE, "model"),
            (f"PR 561: needs (range {D40_NEEDS.split('(')[1][:-1]})", float(D40_NEEDS.split()[0]), C_MACHINE, "model")]
    have = [("MK-08 as drawn: usable (PR 511)", H35["usable_g"], C_PERSON, "model"),
            ("MK-08 in ftctl's registry (PR 562)", MJ["powder"][0]["hopper_g"], C_PERSON, "model"),
            ("MK-08, rim raised to 60 mm (PR 511)", H60["usable_g"], C_THIRD, "model")]
    rows = need + have
    for i, (lab, v, c, _) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y, v, height=0.62, color=c, edgecolor=BG)
        ax.text(v + 0.8, y, f"{v:.0f} g", va="center", fontsize=21, color=FG)
    lo, hi = [float(x) for x in D40_NEEDS.split("(")[1][:-1].split("-")]
    ax.plot([lo, hi], [len(rows) - 3] * 2, color=FG, lw=2.5)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=17)
    ax.axhline(2.5, color=GRID, lw=1.5)
    ax.text(-0.5, 4.75, "the build needs", fontsize=19, color=DIM, ha="right", transform=ax.transData)
    ax.text(-0.5, 1.75, "the hopper gives", fontsize=19, color=DIM, ha="right")
    ax.set_xlim(0, 95)
    ax.tick_params(axis="x", labelsize=18)
    ax.set_xlabel("grams of AlSi10Mg", fontsize=19)
    clean(ax)
    f.text(0.03, 0.92, "Does one fill of the Ø40 hopper last the 15 mm build?", fontsize=24, color=FG, weight="bold")
    foot(f, f"ftctl (PR 562): runs dry after layer {pp['hopper_dry_after_layer']} of 500 · PR 511: raise the rim, "
            f"one fill · PR 505: nobody refills mid-build\nPR 539 at real size: 27.5 g ≈ 275 strokes ≈ 8 mm of build",
         y=0.015)
    save(plt, f, "hopper-d40.png")


def chart_modules_powder():
    """Powder per build against each module's hopper (PR 562's modules.json), with PR 561's T3 figure."""
    plt, f = fig()
    ax = f.add_axes([0.30, 0.16, 0.64, 0.68], facecolor=BG)
    names = {"d40": "shallow Ø40, 15 mm", "v40": "tall Ø40, 3 vertical bars", "t3": "T3, 3 flat bars",
             "t3tall": "a tall T3 (rejected)"}
    rows = [p for p in MJ["powder"]]
    for i, p in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y + 0.18, p["dosed_g"], height=0.34, color=C_MACHINE, edgecolor=BG)
        ax.barh(y - 0.18, p["hopper_g"], height=0.34, color=C_PERSON, edgecolor=BG)
        ax.text(min(p["dosed_g"], 1500) + 12, y + 0.18, f"{p['dosed_g']:,} g dosed", va="center", fontsize=18,
                color=FG)
        ax.text(p["hopper_g"] + 12, y - 0.18, f"{p['hopper_g']} g hopper" +
                (f", {p['refills']} refill{'s' if p['refills'] > 1 else ''}" if p["refills"] else ""),
                va="center", fontsize=18, color=FG)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([names[p["module"]] for p in rows][::-1], fontsize=19)
    ax.set_xlim(0, 2000)
    ax.tick_params(axis="x", labelsize=18)
    ax.set_xlabel("grams of AlSi10Mg a build (packing 0.50, dose factor 1.8)", fontsize=18)
    clean(ax)
    f.text(0.03, 0.92, "Powder a build against the module's hopper", fontsize=24, color=FG, weight="bold")
    foot(f, f"Open PR 562, build-modules/out/modules.json. PR 561 puts the T3 build at {T3_NEEDS})"
            f" g against a ~{T3_BRIM} brim fill,\nand the dose factor at about {DF_21} (PR 539 at real size)", y=0.015)
    save(plt, f, "modules-powder.png")


def chart_gas():
    """Cylinders a build: full flow through every recoat (ftctl's default) against the low flow between scans."""
    plt, f = fig()
    ax = f.add_axes([0.34, 0.17, 0.60, 0.66], facecolor=BG)
    S, SL = SIM2["runs"]["first"], SIM2["runs"]["first_low"]
    rows = [("first build, shallow Ø40\n(ftctl, simulated)", S["sim"]["argon_used_L"] / 1000 / CYL_M3,
             SL["sim"]["argon_used_L"] / 1000 / CYL_M3),
            (f"tall Ø40, 3 vertical bars\n({B_V40['hours']:.1f} h)", B_V40["cylinders_full"][1],
             B_V40["cylinders_low"][1]),
            (f"T3, 1 flat bar\n({B_T3_1['hours']:.1f} h)", B_T3_1["cylinders_full"][1], B_T3_1["cylinders_low"][1]),
            (f"T3, 3 flat bars\n({B_T3_3['hours']:.1f} h)", B_T3_3["cylinders_full"][1], B_T3_3["cylinders_low"][1])]
    for i, (lab, full, low) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y + 0.18, full, height=0.34, color=C_PERSON, edgecolor=BG)
        ax.barh(y - 0.18, low, height=0.34, color=C_THIRD, edgecolor=BG)
        ax.text(full + 0.04, y + 0.18, f"{full:.2f}", va="center", fontsize=19, color=FG)
        ax.text(low + 0.04, y - 0.18, f"{low:.2f}", va="center", fontsize=19, color=FG)
    ax.axvline(1.0, color=TAGC["gap"], lw=2.5, ls="--")
    ax.text(1.02, len(rows) - 0.45, "FT-1's one\ncylinder", color=TAGC["gap"], fontsize=18, va="top")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=18)
    ax.set_xlim(0, 2.6)
    ax.tick_params(axis="x", labelsize=18)
    ax.set_xlabel(f"size-300 argon cylinders a build ({CYL_M3:.1f} std m³ each)", fontsize=19)
    clean(ax)
    import matplotlib.patches as mp
    f.legend(handles=[mp.Patch(color=C_PERSON, label="full flow through every recoat (ftctl's default)"),
                      mp.Patch(color=C_THIRD, label="low flow between scans (off by default)")],
             loc="upper left", ncol=1, frameon=False, fontsize=18, bbox_to_anchor=(0.03, 0.97))
    foot(f, "First build: PR 562's ftctl, simulated (argon count / cylinder). Bars: PR 562's modules.json "
            "(high end of each range).\nPR 561, risk 1: the low flow stays off until a build shows the gas sheet "
            "recovers in time.", y=0.012)
    save(plt, f, "gas-cylinders.png")


def chart_hours():
    """Hours a build, against a working day."""
    plt, f = fig()
    ax = f.add_axes([0.38, 0.16, 0.56, 0.68], facecolor=BG)
    S = SIM2["runs"]["first"]
    rows = [("first build, shallow Ø40:\nstart to safe-to-open", S["times_s"]["total_s"] / 3600, C_MACHINE),
            ("tall Ø40, 3 vertical bars\n(X-LSM150A, no dwell)", B_V40["hours"], C_PERSON),
            ("the same on the\nX-LSM150B (later)", B_V40B["hours"], DIM),
            ("T3, 1 flat bar\n(no dwell)", B_T3_1["hours"], C_THIRD),
            ("T3, 3 flat bars\n(no dwell)", B_T3_3["hours"], C_THIRD),
            ("T3, 3 bars with the dwell,\nblock at set point (PR 561)", float(T3_18H.split()[0]), TAGC["gap"])]
    for i, (lab, v, c) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y, v, height=0.6, color=c, edgecolor=BG)
        ax.text(v + 0.2, y, f"{v:.1f} h", va="center", fontsize=20, color=FG)
    ax.axvline(8.0, color=FG, lw=1.5, ls=":")
    ax.text(8.1, len(rows) - 0.4, "a working day", fontsize=17, color=FG, va="top")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=17)
    ax.set_xlim(0, 21)
    ax.tick_params(axis="x", labelsize=18)
    ax.set_xlabel("hours", fontsize=19)
    clean(ax)
    f.text(0.03, 0.92, "How long a build runs", fontsize=24, color=FG, weight="bold")
    foot(f, "First build: PR 562's ftctl, simulated. Bars: PR 562's modules.json (scan + recoat, no dwell).\n"
            "PR 561's recompute R14: with the dwell the three-bar T3 build is 7.3-62 h; 5.4 h with the block 20 K "
            "below.", y=0.015)
    save(plt, f, "build-hours.png")


def chart_id():
    """The module plug's ID resistor: what the MCC 128 reads for each module (PR 562's ftctl/modules.py)."""
    plt, f = fig()
    ax = f.add_axes([0.10, 0.17, 0.84, 0.64], facecolor=BG)
    mods = SIM2["modules"]
    vs, pull = SIM2["id_supply_V"], SIM2["id_pullup_ohm"]
    cols = {"d40": C_MACHINE, "d25": C_FOURTH, "t3": C_THIRD, "v40": C_PERSON}
    for i, (b, m) in enumerate(sorted(mods.items(), key=lambda kv: kv[1]["id_ohm"])):
        r = m["id_ohm"]
        lo, hi = vs * r * 0.95 / (pull + r * 0.95), vs * r * 1.05 / (pull + r * 1.05)
        ax.axvspan(lo, hi, color=cols[b], alpha=0.35)
        ax.axvline(m["id_volts"], color=cols[b], lw=3)
        ax.text(m["id_volts"], 0.92 - 0.2 * i, f"{r / 1000:g} kΩ: {b}\n{m['id_volts']:.2f} V", color=FG,
                fontsize=19, ha="center", va="top", bbox=dict(boxstyle="round,pad=0.25", fc=BG, ec=cols[b]))
    ax.axvline(vs, color=TAGC["gap"], lw=3, ls="--")
    ax.text(vs - 0.03, 0.15, "open:\nnothing\nplugged in", color=TAGC["gap"], fontsize=18, ha="right")
    ax.set_xlim(0, vs + 0.1)
    ax.set_ylim(0, 1)
    ax.set_yticks([])
    ax.tick_params(axis="x", labelsize=18)
    ax.set_xlabel(f"volts on the MCC 128's channel 6 ({vs:g} V through {pull / 1000:g} kΩ to the module's "
                  f"resistor)", fontsize=19)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    f.text(0.03, 0.92, "Each module says which it is: a 1 % resistor in its plug", fontsize=24, color=FG,
           weight="bold")
    foot(f, "Open PR 562, control/ftctl/modules.py: a reading within 5 % of a module's resistor is that module; "
            "shaded: ±5 %.", y=0.02)
    save(plt, f, "module-id.png")


def chart_deadleg():
    """The tall module's tube after a swap: its O2 after each flush stroke, and what it would add to the box."""
    plt, f = fig()
    ax = f.add_axes([0.10, 0.17, 0.50, 0.64], facecolor=BG)
    air, box, k = 20.9, DL["box_pct_at_flush"], DL["left_per_stroke"]
    xs = list(range(DL["strokes"] + 1))
    ys = [box + (air - box) * k ** n for n in xs]
    ax.plot(xs, ys, color=C_PERSON, lw=3.5, marker="o", ms=12)
    for x_, y_ in zip(xs, ys):
        ax.text(x_ + 0.08, y_ + 0.6, f"{y_:.1f} %", fontsize=19, color=FG)
    ax.axhline(box, color=C_MACHINE, lw=2, ls="--")
    ax.text(2.0, box + 1.0, f"the box when the strokes start: {box:g} %", color=C_MACHINE, fontsize=18)
    ax.set_xticks(xs)
    ax.set_xlabel("flush strokes, bare plate, in the purge", fontsize=19)
    ax.set_ylabel("O₂ in the tube under the plate (%)", fontsize=19)
    ax.tick_params(labelsize=18)
    ax.set_ylim(0, 23)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.grid(color=GRID, lw=1)
    ax2 = f.add_axes([0.70, 0.17, 0.26, 0.64], facecolor=BG)
    bars = [("mixed into\nthe box", DL["ppm_if_mixed_into_box"], TAGC["gap"]),
            ("bled at 2 L/min,\nunflushed", DL["bleed_ppm_at_2Lpm_no_flush"], C_PERSON),
            ("bled at 2 L/min,\nflushed", DL["bleed_ppm_at_2Lpm_flushed"], C_THIRD)]
    for i, (lab, v, c) in enumerate(bars):
        ax2.bar(i, v, color=c, width=0.65)
        ax2.text(i, v + 25, f"{v:,.0f}" if v >= 10 else f"{v:.1f}", ha="center", fontsize=19, color=FG)
    ax2.axhline(O2_START, color=FG, lw=1.5, ls=":")
    ax2.text(2.4, O2_START + 30, f"start limit\n{O2_START:,.0f} ppm", fontsize=16, color=FG, ha="right")
    ax2.set_xticks(range(3))
    ax2.set_xticklabels([b[0] for b in bars], fontsize=14)
    ax2.set_ylabel("ppm O₂ the tube adds to the box", fontsize=17)
    ax2.tick_params(axis="y", labelsize=16)
    ax2.set_ylim(0, 1450)
    for s_ in ("top", "right"):
        ax2.spines[s_].set_visible(False)
    f.text(0.03, 0.92, f"The tall module's dead leg: {DL['volume_L']:.3f} L of air under the plate after a swap",
           fontsize=23, color=FG, weight="bold")
    foot(f, "Open PR 562, build-modules/out/modules.json (dead_leg_v40) and its README, 'The dead-leg flush'.",
         y=0.02)
    save(plt, f, "deadleg.png")


def chart_layout_v40():
    """Three vertical blanks in a row on the tall module's Ø39.6 plate, from above."""
    import matplotlib.patches as mp
    plt, f = fig()
    ax = f.add_axes([0.04, 0.10, 0.60, 0.78], facecolor=BG)
    ax.add_patch(mp.Circle((0, 0), 39.6 / 2, fc="#21262d", ec=DIM, lw=2.5))
    ax.add_patch(mp.Circle((0, 0), 20.0, fc="none", ec=DIM, lw=1, ls="--"))
    w, t_ = BLANK["width"], BLANK["thick"]
    xs = MJ["layout_v40"]["row_mm"]
    centers = [xs[0] + (xs[1] - xs[0]) * i / 2 for i in range(3)] if len(xs) == 2 else xs
    for i, cx in enumerate(centers):
        ax.add_patch(mp.Rectangle((cx - w / 2, -t_ / 2), w, t_, fc=C_PERSON, ec=FG, lw=1.5))
        ax.text(cx, 0, f"bar {i + 1}", ha="center", va="center", fontsize=17, color=BG, weight="bold")
    ax.annotate("", (19, -15), (-19, -15), arrowprops=dict(arrowstyle="->", color=C_MACHINE, lw=3))
    ax.text(0, -17.5, "recoater stroke (+x)", ha="center", fontsize=18, color=C_MACHINE)
    ax.annotate("", (0, 18), (0, 10.5), arrowprops=dict(arrowstyle="->", color=C_THIRD, lw=3))
    ax.text(1.2, 14, "argon\ncross-flow", fontsize=17, color=C_THIRD, va="center")
    ax.set_xlim(-22, 22)
    ax.set_ylim(-21, 21)
    ax.set_aspect("equal")
    ax.axis("off")
    e = MJ["e8_sub_size"]
    txt = (f"Each blank {BLANK['length']:g} × {w:g} × {t_:g} mm,\nupright on a {BLANK['base']:g} mm solid base:\n"
           f"{BLANK['length'] + BLANK['base']:g} mm of build,\n{B_V40['layers']:,} layers of 30 µm\n\n"
           f"{BAR_EDGE:g} mm to the plate's edge\n\nMachined to ASTM E8's\nsub-size flat bar:\n"
           f"L ≥ {e['L_min']:g}, gauge {e['G']:g} × {e['W']:g} mm")
    f.text(0.66, 0.80, txt, fontsize=20, color=FG, va="top", linespacing=1.35)
    f.text(0.03, 0.93, "The tall Ø40: three vertical blanks a build, from above", fontsize=24, color=FG,
           weight="bold")
    foot(f, "Open PR 562, build-modules/out/modules.json (blank, layout_v40, e8_sub_size). The row runs along the "
            "stroke and across the gas, so no bar sits in another's plume.", y=0.015)
    save(plt, f, "v40-layout.png")


def chart_lift():
    """Lifting the tall module out: the CAD's sweep (PR 562's cad/out/fit.json)."""
    plt, f = fig()
    ax = f.add_axes([0.12, 0.14, 0.50, 0.72], facecolor=BG)
    lv = FIT["levels"]
    steps = LIFT["steps"]
    for s in steps:
        x_ = s["lift_mm"]
        c = TAGC["gap"] if s["hits"] else C_PERSON
        ax.plot([x_, x_], [s["module_bottom_z"], s["module_top_z"]], color=c, lw=7, solid_capstyle="butt")
    for name, z, c in (("deck top", lv["deck_top"], FG), ("box floor (inside)", lv["box_floor_inside"], DIM),
                       ("powder plane", 0.0, C_MACHINE)):
        ax.axhline(z, color=c, lw=1.6, ls="--")
        ax.text(-14, z + 3, name, fontsize=16, color=c)
    ax.axvline(LIFT["lift_to_clear_deck_mm"], color=C_THIRD, lw=2)
    ax.text(LIFT["lift_to_clear_deck_mm"] - 2, -235, f"clear of the\ndeck at\n{LIFT['lift_to_clear_deck_mm']:g} mm",
            fontsize=17, color=C_THIRD, ha="right")
    ax.set_xlabel("lift (mm)", fontsize=19)
    ax.set_ylabel("z (mm), powder plane = 0", fontsize=19)
    ax.tick_params(labelsize=17)
    ax.set_xlim(-15, 150)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.grid(color=GRID, lw=1)
    f.text(0.66, 0.82, f"The module: {LIFT['module_length_mm']:g} mm,\nwell top to gland cap\n\n"
                       f"It rises {LIFT['lift_to_clear_deck_mm']:g} mm to clear\nthe deck; nothing touches\n"
                       f"up to {steps[-1]['lift_mm']:g} mm in the sweep\n\n"
                       f"A radial purge fitting\non the gland cap would hit\nthe box floor at "
                       f"{LIFT['first_contact_lift_mm']:g} mm:\nso the port is on the\ncap's underside, plugged",
           fontsize=19, color=FG, va="top", linespacing=1.3)
    f.text(0.03, 0.92, "Lifting the tall Ø40 out: the CAD's sweep", fontsize=24, color=FG, weight="bold")
    foot(f, "Open PR 562, build-modules/cad/out/fit.json (lift_out_upward): each bar is the module at one lift, "
            "every 10 mm.", y=0.015)
    save(plt, f, "lift-out.png")


def crops_562():
    """PR 562's CAD stills, copied into assets (committed): the section, cut into its two halves, and the view from
    below."""
    from PIL import Image
    src = Image.open(prf(562, B562 + "cad/out/section-y0.png")).convert("RGB")
    # the left panel (top of the stroke) and the right one (bottom of the stroke), powder plane to below the bench
    src.crop((90, 130, 840, 1010)).save(ASSETS / "pr562-section-top.png")
    src.crop((900, 130, 1650, 1010)).save(ASSETS / "pr562-section-bottom.png")
    src.crop((90, 640, 840, 1560)).save(ASSETS / "pr562-section-drive.png")
    iso = Image.open(prf(562, B562 + "cad/out/iso-below.png")).convert("RGB")
    iso.save(ASSETS / "pr562-iso-below.png")
    full = Image.open(prf(539, "desktop-lpbf/analysis/spreading-3d/out/fullplate.png")).convert("RGB")
    full.save(ASSETS / "pr539-fullplate.png")


def media_robot(slot):
    """The robot study's MuJoCo sequence (the dose-chamber variant on the T3) as an MP4 in /tmp, and one reach-test
    still in assets/, both from the base's feed-piston/out/mujoco (PR 474, merged)."""
    TMP.mkdir(parents=True, exist_ok=True)
    mj = FT / "feed-piston/out/mujoco"
    shutil.copyfile(mj / "robot_access_hopper_refill_lance_door21.png", ASSETS / "robot-reach-lance.png")
    gif = mj / "sequence_t3_piston.gif"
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
    chart_hopper_d40()
    chart_modules_powder()
    chart_gas()
    chart_hours()
    chart_id()
    chart_deadleg()
    chart_layout_v40()
    chart_lift()
    crops_562()


# the v4 assembly video: clips of the parts, and its narration cues for the close-ups after each chapter's events
TL = json.load(open(V4 / "out/timeline.json"))
CUES = json.load(open(V4 / "out/narration_cues.json"))
V4_LEN = {"6": 496.34, "7": 318.63}   # ffprobe of v4/out/chapters/ch6-720p.mp4 and ch7-720p.mp4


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


def closeup(ch: int, a: str, b: str | None, caption: str, max_s: float = 14.0, speed: float = 1.0,
            skip: float = 0.0):
    t0 = cue(ch, a) + skip
    t1 = cue(ch, b) if b else V4_LEN[str(ch)] - 0.1
    t1 = min(t1, t0 + max_s)
    v = {"type": "clip", "path": f"desktop-lpbf/fast-track/video/v4/out/chapters/ch{ch}-720p.mp4",
         "t0": round(t0, 2), "t1": round(t1, 2), "crop": "v4", "caption": caption}
    if speed != 1.0:
        v["speed"] = speed
    return v


# ------------------------------------------------------------------------------------------------------ the beats
A = f"{REL}/assets"
BEATS: list[dict] = []
SECTION = [""]


def F(k, v, tag=None):
    d = {"k": k, "v": str(v)}
    if tag:
        d["tag"] = tag
    return d


def beat(heading, say, visual, facts=(), gap="", min_s=0, prs=()):
    b = {"id": f"7.{len(BEATS) + 1:04d}", "section": SECTION[0], "heading": heading,
         "say": " ".join(say.split()), "visual": visual, "facts": list(facts), "gap": gap}
    if prs:
        b["prs"] = sorted(set(prs))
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
    S, SL = SIM2["runs"]["first"], SIM2["runs"]["first_low"]
    SV = SIM2["runs"]["v40_start"]
    t = S["times_s"]
    fe = S["first_events"]
    purge_m, heat_m = t["purge_s"] / 60, t["heat_s"] / 60
    ready_m = t["ready_from_start_s"] / 60
    build_h = t["build_s"] / 3600
    cool_m, vent_m = t["cooldown_s"] / 60, t["vent_s"] / 60
    trace_s, heat_on_m = fe["info:TRACE_SAMPLE"]["t"], fe["heaters:ON"]["t"] / 60
    argon_m3 = S["sim"]["argon_used_L"] / 1000
    argon_low_m3 = SL["sim"]["argon_used_L"] / 1000
    cyl1, cyl1_low = argon_m3 / CYL_M3, argon_low_m3 / CYL_M3
    laser_min = S["sim"]["laser_on_s"] / 60
    period, scan_s, recoat_s, dwell_s = (S["layer_period_s"]["mean"], S["scan_s"]["mean"],
                                         S["recoat_s"]["mean"], S["dwell_s"]["mean"])
    n_turned = int(re.search(r"(\d+) vector", fe["recipe:BR_RULE"]["text"]).group(1))
    plate_open = re.search(r"plate (\d+) C", fe["state:SAFE_TO_OPEN"]["text"]).group(1)
    n_layers = S["layers_done"]
    pp40 = SIM2["powder_plan"]["d40_500"]
    dry_at = pp40["hopper_dry_after_layer"]
    l1 = RTC4["layer1"]
    mods = SIM2["modules"]
    m40, mv40, mt3 = mods["d40"], mods["v40"], mods["t3"]
    v6_end = TL["6"]["ev"][-1]["t1"]
    mm_msg = SIM2["runs"]["mismatch"]["fault"]["message"]
    un_msg = SIM2["runs"]["unplugged"]["fault"]["message"]
    seal_msg = SIM2["runs"]["seal_limit"]["fault"]["message"]
    tall_msg = SIM2["runs"]["too_tall"]["fault"]["message"]
    vpow = SIM2["runs"]["v40_recipe"]["first_events"]["recipe:POWDER"]["text"]
    deadleg_s = SV["times_s"]["deadleg_s"]
    vent_timed_m = S["config"]["timed_vent_s"] / 60

    # ---------------------------------------------------------------------------------------------- opening
    sec("Chapter 7")
    beat("Operation",
         "Chapter seven: operation. First, one full build on the shallow 40 millimeter module, from the powder to the "
         "coupons off the disc. Then normal operation, with tensile bars in both orientations. Then swapping build "
         "modules, step by step. Where a step isn't designed or written yet, a red banner says so.",
         title("7 · Operation", "The first build, bars in both orientations, and swapping build modules"))
    beat("Three build modules, one screw drive",
         f"FT-1 now has three build modules on one drive that BYU builds. The shallow 40 millimeter module makes the "
         f"first tracks and coupons. A tall 40 millimeter module makes three vertical bars a build, and the T3 makes "
         f"flat bars. A person swaps them by hand, and each one names itself to the machine.",
         tbl("The three modules (open PR 562)", ["", "shallow Ø40", "tall Ø40", "T3"],
             [["builds", "tracks, coupons", "3 vertical bars", "flat bars"],
              ["stroke", f"{m40['stroke_mm']:g} mm", f"{mv40['stroke_mm']:g} mm", f"{mt3['stroke_mm']:g} mm"],
              ["tallest build", f"{m40['build_mm']:g} mm", f"{mv40['build_mm']:g} mm", f"{mt3['build_mm']:g} mm"],
              ["hopper", f"{m40['hopper_g']:g} g", f"{mv40['hopper_g']:g} g", f"{mt3['hopper_g']:g} g"],
              ["ID resistor", f"{m40['id_ohm'] / 1000:g} kΩ", f"{mv40['id_ohm'] / 1000:g} kΩ",
               f"{mt3['id_ohm'] / 1000:g} kΩ"],
              ["well set point at most", "—", f"{mv40['max_setpoint_C']:g} °C", "—"],
              ["first build", "about Jan 14 (tracks)", f"about {V_DATES}", f"about {T_DATES}"]],
             ["", "source", "source", "source", "source", "source", "estimate"], full=True),
         min_s=10, prs=[562])
    beat("Who does what",
         "A trained person does every step that touches powder, plates, parts or modules. The supervisor, ftctl, "
         "runs the machine from the purge to safe-to-open, and checks the module before anything moves. A person "
         "arms it, and stays in the room. FT-1 has no robot.",
         tbl("Who does each part of a build", ["Steps", "Who"],
             [["Powder: weighing, filling, sieving, storage", "a trained person"],
              ["Disc, cover slide, blade, lid", "a trained person"],
              ["Module check, recipe check, purge, heat, home", "ftctl"],
              ["Arming: SAFETY RESET, LASER START", "a person at the machine"],
              ["Layers, cool-down, vent, safe to open", "ftctl"],
              ["Staying with a running build", "a trained operator (PR 505)"],
              ["Opening, depowdering, removal, cleaning", "a trained person"],
              ["Swapping a build module", "a trained person; ftctl reads its ID"],
              ["Any step at all", "no robot in FT-1's design"]],
             ["", "", "", "", "", "source", "", "source", "source"]),
         [F("Machine", "ftctl, from purge to safe to open"), F("Hands", "a trained person"),
          F("Robot", "none", "source"), F("Attendance", "PR 505's P-07i", "source")], min_s=9, prs=[505, 562])
    beat("The first build's day at a glance",
         f"Here is the first build's day. An hour or more of hands-on work before the start. Then the machine's own "
         f"run, simulated with the machine as it will be bought: {ready_m:.0f} minutes to purge and heat, about "
         f"{build_h:.1f} hours of layers, and {cool_m + vent_m:.0f} minutes to cool and vent. Then over an hour to "
         f"get the parts and the powder out. About {day_h:.0f} hours in all.",
         img("timeline.png", full=True), min_s=10, prs=[562, 505])

    # ---------------------------------------------------------------------------------------------- before the day
    sec("First build · before the day")
    beat("The powder: one 10 kilogram order",
         f"FT-1's powder is one order of AlSi10Mg, 20 to 63 microns, in two sealed 5 kilogram containers. "
         f"Commissioning and the first five builds take under a kilogram, so most of it waits for the bars. The "
         f"order waits on EHS saying where 22 pounds may be stored.",
         lst("The powder order (open PR 517)",
             [("PowderRange AlSi10Mg, 20–63 µm", POWDER_KG, "source"),
              ("As", POWDER_CANS, "source"),
              ("Price, in stock", POWDER_USD, "source"),
              ("Commissioning and five builds", FIRST_NEED, "source"),
              ("A 15 mm build on the shallow Ø40", f"{pp40['dosed_g']:.0f}–{PB15['dosed_g']:.0f} g", "model"),
              ("Where 22 lb may be stored", "EHS to say", "gap")]),
         [F("Kept", "sealed, in the atomizer's storage", "source"), F("Lot record", "PR 517's form", "source"),
          F("Supplier's limits", "≤ 10 % over, ≤ 10 % under", "source")],
         gap="Open with EHS: where 22 lb of powder may be stored", prs=[517])
    beat("Drying: written, but no oven yet",
         f"For aluminum, water matters more than oxygen, so the procedure dries each lot under vacuum, at about "
         f"200 °C, for 2 hours, in a cycle started the evening before. But no vacuum oven is bought, so until one is "
         f"found, each build takes fresh powder from a sealed container, and the powder log says not dried.",
         lst("Drying the lot (PRs 505, 511, 517)",
             [("Under vacuum, about 200 °C", "2 h", "source"),
              ("Started", "the evening before", "source"),
              ("Then cooled under vacuum, back-filled with argon", "", "estimate"),
              ("Vacuum oven, PR 505's list", f"${float(OVEN505['pack_usd']):,.0f}, qty {OVEN505['qty_FT-1']}", "source"),
              ("Vacuum oven, PR 517's pick", f"{OVEN517}, later", "source"),
              ("Until then", "fresh powder, sealed; 'not dried'", "source")]),
         [F("Setting", "vacuum, ~200 °C, 2 h", "source"), F("If pores show", "16 h at 200 °C", "source"),
          F("Who", "a trained person")],
         gap="Not bought: a vacuum oven (PR 505 and PR 517 name different ones)", prs=[505, 511, 517])
    beat("Enough argon: FT-1 has one cylinder",
         f"Check the argon before the day starts. FT-1 has one cylinder of its own, a third in the gas booth. In the "
         f"simulation the first build takes {argon_m3:.1f} cubic meters, about {cyl1:.1f} of a cylinder. The "
         f"cylinder's gauges aren't read by the machine yet: read the regulator's inlet gauge before each build.",
         img("gas-cylinders.png"),
         [F("This build", f"{argon_m3:.1f} m³, {cyl1:.2f} cylinder", "model"),
          F("A size-300 cylinder", f"{CYL_M3:.1f} std m³", "model"),
          F("Warn below", PSIG_WARN, "estimate"), F("Transducers", "later (PR 517)", "source"),
          F("Third cylinder", "ask the hygienist", "gap"), F("Time", f"{T_ARGON[0]} min", "estimate")],
         gap="Open with the industrial hygienist: FT-1's cylinder is a third in the booth, where the rule allows two",
         prs=[562, 561, 517])

    # ---------------------------------------------------------------------------------------------- start of the day
    sec("First build · start of the day")
    daily = [(r[0].split(";")[0].replace(" (*ftctl*)", "").replace("Start of day: ", ""), r[2].split(",")[0],
              "estimate") for r in P_DAILY if not r[0].startswith("End of day")]
    beat("Start of the day: four checks",
         "Once a day, before anything else: the room oxygen monitor reads about 20.9 percent and passes its "
         "self-test. The chiller runs before the laser is switched on. Read the argon cylinder's gauge. Read the "
         "filter's pressure drop and yesterday's log.",
         lst("Start of the day (maintenance plan)", daily),
         [F("Time", f"{T_DAILY_START[0]} min", "estimate"), F("Room O₂ alarm", f"{ROOM:g} %", ROOM_T),
          F("Monitor", "Macurco OX-6", "source"), F("Cooling", "TEYU CW-6000DN chiller", "source"),
          F("Who", "a trained person")], min_s=7)
    beat("Power up: the Pi and the scan controller",
         "Switch on the control cabinet and the Pi. There is no Windows PC now: a scan controller board with a "
         "Raspberry Pi Pico 2 drives the scan head and gates the laser, in a die-cast box on the bench where the PC "
         "stood. The key stays off for now.",
         rimg("desktop-lpbf/fast-track/control/scan-controller/enclosure/img/placement-P3-close.png",
              caption="The scan controller's box on the bench (CAD, issue 551)"),
         [F("Scan path", "Pico 2 board, XY2-100", "source"), F("Insurance", "the RTC4, returnable", "source"),
          F("Decides", "the Jan 12 bench gate", "source"), F("Key", "off until arming"),
          F("Time", "5 min", "estimate")])
    resp = PARTS["S13"]
    beat("PPE for powder",
         "Before the powder comes out: a flame-resistant lab coat, nitrile gloves, and a fit-tested respirator with "
         "P100 filters. Under the budget cap the respirators are the lab's own. Nitrile insulates the hand, so the "
         "can and the scoop are bonded with cables instead.",
         lst("Powder PPE (parts.csv, PR 505)",
             [("Flame-resistant lab coat, Nomex IIIA", price("S15"), "source"),
              ("Nitrile gloves, 6 mil, powder-free (carton)", price("S16"), "source"),
              ("Respirator and P100 filters", phase("S13"), "source"),
              ("Bonding: retracting cable, two clamps", price("S17"), "source"),
              ("Heat-resistant gloves, for unloading", "2 pairs", "source"),
              ("Respirator required or voluntary", "EHS to say", "gap")]),
         [F("Fit test", "medical clearance, then yearly", "source"), F("Time", "3–5 min", "estimate")],
         gap="Open with EHS: respirator required or voluntary, and the operators' fit tests", prs=[505])

    # ---------------------------------------------------------------------------------------------- powder
    sec("First build · powder into the hopper")
    beat("Does one fill last 500 layers?",
         f"The sources disagree on the first question of the day. The registry in ftctl says this build doses about "
         f"{pp40['dosed_g']:.0f} grams from a 40 gram hopper, so it runs dry after layer {dry_at}. The hopper study "
         f"says the hopper as drawn gives only {H35['usable_g']:.1f} grams usable, and raising its rim to 60 "
         f"millimeters gives {H60['usable_g']:.0f}: one fill, no stop.",
         img("hopper-d40.png"),
         [F("ftctl (PR 562)", f"dry after layer {dry_at}", "model"),
          F("MK-08 as drawn", f"{H35['usable_g']:.1f} g usable", "model"),
          F("Rim at 60 mm", f"{H60['usable_g']:.1f} g usable", "model"),
          F("Fill needed", f"{PB15['hopper_needs_g']:.0f} g (PR 511)", "model"),
          F("Mid-build refill", "not allowed (PR 505)", "source")],
         gap="Not settled: MK-08's taller rim (PR 511) or a refill pause (PR 562); PR 505 allows no refill",
         prs=[511, 562, 561, 539, 505])
    beat("Why the numbers differ",
         f"They differ in two places. The dose factor: ftctl and the module plan use 1.8 times a layer, the hopper "
         f"study 2.0, and the real-size spreading puts it near {DF_21}, since only about {LANDS} percent of a dose "
         f"lands on the plate. And the hopper: its outside volume is 30 cubic centimeters, but what it holds to 5 "
         f"millimeters under the rim, less the heel, is much less.",
         tbl("The 15 mm build on the shallow Ø40, by source", ["Source", "Dose factor", "Dosed", "Hopper gives"],
             [["PR 562's modules.py and ftctl", "1.8", f"{pp40['dosed_g']:.0f} g", f"{pp40['hopper_g']:.0f} g"],
              ["PR 511's powder budget", "2.0", f"{PB15['dosed_g']:.0f} g",
               f"{H35['usable_g']:.1f} g; {H60['usable_g']:.1f} g at rim 60"],
              ["PR 561's audit", f"about {DF_21}", D40_NEEDS, f"{H35['usable_g']:.1f} g usable"],
              ["PR 539, real particle size", f"{LANDS} % lands", "", STROKES_275]],
             ["model", "model", "model", "model"], full=True),
         min_s=9, prs=[562, 511, 561, 539])
    beat("Weigh it out in the glove bag",
         f"There is no glovebox now: a two-hand glove bag, purged with argon three times. Bond the container, open it "
         f"in the bag, and weigh the build's powder into a closed transfer can. The two follow-up pull requests name "
         f"different balances; either reads a milligram.",
         lst("Weighing out (PR 505's P-07a)",
             [("Glove bag, two hands, argon-flushed", f"${float(GLOVE_BAG['unit_usd']):,.0f}", "source"),
              ("Purged before it opens", rx(A07A, r"fill it with argon and flatten it, (three times)"), "estimate"),
              ("Balance, PR 505", BAL505["description"].split(",")[1].strip() + f", ${float(BAL505['pack_usd']):,.0f}", "source"),
              ("Balance, PR 517", f"Ohaus STX223, {BAL517}", "source"),
              ("Nothing reads O₂ in the bag", "not designed", "gap")]),
         [F("Fill to take", f"{NEED_53} g for 15 mm", "model"),
          F("Tool", "bronze scoop, bonded can", "source"), F("Time", "15–25 min", "estimate")],
         gap="Not designed: an O₂ reading in the glove bag, or an argon hose to it", prs=[505, 517])
    beat("Hopper to its left park, lid open",
         "Send the hopper to its left park and take the key out. With the powder PPE on, slide the beam tube's two "
         "half-shells out, undo the two latches, and raise the lid: it swings up 25 degrees.",
         rimg("desktop-lpbf/fast-track/img/cad-door-open-ft-1.png",
              caption="Lid open, half-shells out (CAD at 24°; it swings free to 25°)"),
         [F("Half-shells slide", "−x 54 mm, +x 60 mm", "model"), F("Latches", "2, quarter-turn", "source"),
          F("Lid opens", "25°", "model"), F("Plate", "under 60 °C", "estimate"),
          F("Time", "2–4 min", "estimate")], prs=[505])
    beat("Fill the hopper, in the box",
         f"The hopper is filled where it sits, in the box: it carries the blade, so it stays on its carriage. Start "
         f"the time-in-air clock as the can opens. Pour through the funnel from no more than about {POUR_CM} "
         f"centimeters above it, and stop {RIM_GAP} millimeters under the rim.",
         v4(6, "Ø40 hopper and blade (MK-08, M3): onto the machine", "4 x M3 socket head",
            caption="The shallow Ø40's hopper on its carriage (v4)"),
         [F("Pour from", f"≤ {POUR_CM} cm above", "estimate"), F("Stop", f"{RIM_GAP} mm under the rim", "estimate"),
          F("Slit", "1.5 mm, lips 1.0 mm up", "source"), F("Clock", "time in air, logged", "source"),
          F("Then", "lid shut, purge at once", "source")], prs=[505])
    beat("If powder spills",
         f"A spill of up to about {SPILL_G} grams is swept gently with the bronze dustpan and horsehair brushes into "
         f"a steel can, and wiped with oil-damp wipes, never water: water on aluminum gives off {H2_L} liters of "
         f"hydrogen a gram. If anything burns: E-stop, keep the lid shut, leave, pull the alarm and call 911.",
         rimg("desktop-lpbf/fast-track/img/cad-safety-inside.png",
              caption="Inside the strip doors: extinguisher, spill kit, powder cabinet (CAD)"),
         [F("Small spill", f"≤ {SPILL_G} g", "estimate"), F("Spill kit", price("S19"), "source"),
          F("Class D", "the room's Amerex B570", "source"), F("Wipes", "oil-damp; water open with EHS", "gap"),
          F("Procedure", "PR 505's P-07b", "source")], prs=[505])
    beat("The overflow: room for this build",
         f"Check the overflow is empty: the slot and the cup hold {OVF['total_cm3']:.1f} cubic centimeters, "
         f"{OVF['usable_cm3']:.1f} usable. This build sends about {PB15['to_overflow_g']:.0f} grams there, "
         f"{PB15['overflow_used'] * 100:.0f} percent of it. A new lot's calibration adds "
         f"{PB['calibration']['total_g']:.1f} grams, so empty the cup before every build.",
         lst("The overflow (PR 511's powder budget)",
             [("Slot + cup MK-16", f"{OVF['slot_cm3']:.1f} + {OVF['cup_cm3']:.1f} cm³", "model"),
              ("Usable, 5 mm under the top", f"{OVF['usable_cm3']:.1f} cm³ ≈ {OVF['usable_g']:.0f} g", "model"),
              ("15 mm build, to the overflow", f"{PB15['to_overflow_g']:.0f} g, {PB15['overflow_used'] * 100:.0f} %",
               "model"),
              ("A bare plate: all of it", f"{next(c for c in PB['cases'] if 'bare' in c.get('name', ''))['to_overflow_g']:.0f} g"
               if any('bare' in c.get('name', '') for c in PB['cases']) else "100 %", "model"),
              ("A new lot's calibration", f"{PB['calibration']['total_g']:.1f} g, {PB['calibration']['strokes']} strokes",
               "model")]),
         [F("Rule", "empty the cup before each build", "source"), F("Emptying mid-build", "not allowed", "source")],
         prs=[511, 505])

    # ---------------------------------------------------------------------------------------------- dose
    sec("First build · the dose for this lot")
    beat("A new lot: calibrate the dose",
         "A lot's first build on a bed starts with a calibration. It runs in air, cold, with the lid open, weighing "
         "the whole cup: weigh it empty, hands out, one stroke, weigh again. Six pulse lengths, three strokes each, "
         "on a balance that reads a milligram.",
         rimg("desktop-lpbf/fast-track/video/every-step/ch6/assets/dose.png", caption="The calibration's doses "
              "(chapter 6)"),
         [F("Pulses", "0, 0.03, 0.06, 0.11, 0.16, 0.25 s", "source"), F("Strokes", "6 × 3 = 18", "source"),
          F("One layer, Ø40", f"{LAYER_G:.3f} g", "model"), F("Target", f"{TARGET_G:.3f} g", "source"),
          F("Balance", "0.001 g", "source"), F("Time", f"{DOSECAL[0]}–{DOSECAL[1]} min", "estimate")],
         gap="Not in ftctl: running the calibration from IDLE (PR 505 asks for it)", prs=[505])
    beat("The dose and the spread, in the DEM",
         "The design's dose comes from simulations of the powder. Here, FT-1's hopper pile, below, against a dose "
         "chamber, above, spread by the 3 millimeter silicone cord over a first layer. A single layer describes the "
         "start, not the build.",
         {"type": "clip", "path": "desktop-lpbf/fast-track/feed-piston/out/dem/dose_spread_pair.mp4", "t0": 0.0,
          "t1": 5.9, "caption": "DEM: a dose chamber (top) and FT-1's hopper pile (bottom), one layer"},
         [F("Hopper, dose factor 2", "31 % coverage", "model"), F("Chamber, vibrated", "44 %", "model"),
          F("Cord", "3 mm silicone", "source"), F("Gap", "40 µm", "model"),
          F("Source", "feed-piston/out/dem", "model")])
    beat("At real particle size: about half lands",
         f"An open study ran the spread with one sphere for every powder particle. About {LANDS} percent of each dose "
         f"lands on the plate; the rest goes to the overflow. The first layers cover a third of the plate, so plan "
         f"about {RECOATS} recoats before the first scan.",
         img("pr539-fullplate.png", full=True),
         min_s=8, prs=[539])
    beat("Pick the pulse; check the lot doesn't run free",
         f"The pulse for 0.1 grams is read between the two that bracket it; the model says about {DOSE_D40:g} "
         f"seconds. If strokes with no pulse let out more than 25 milligrams, the lot runs free, and the shutter goes "
         f"on. The audit's recompute expects arching in the slit, not free flow, so the shutter is cheap insurance.",
         lst("Reading the result",
             [("Pulse for the target, interpolated", f"model: ~{DOSE_D40:g} s", "model"),
              ("No-pulse strokes over half a layer", "> 0.025 g", "source"),
              ("Then", "fit the shutter", "source"),
              ("PR 561's R17: AlSi10Mg in the 1.5 mm slit", "arches", "model"),
              ("Where the pulse goes", "DOSE_S, by hand", "source")]),
         [F("Ø40 default", f"{DOSE_D40:g} s (DEM)", "model"), F("Brake, then choke", f"{CHOKE_D40:g} s", "model"),
          F("Shutter", "cheap insurance", "model")], prs=[561])
    beat("Confirm: 20 dose-and-spread cycles",
         "Then 20 full cycles with the new pulse: dose, spread, lower the plate one layer, and weigh what reaches the "
         "cup. The spread of those weights must be under 15 percent. The powder from all of this goes into the "
         "recovered can.",
         closeup(6, "With the new one and a half", "Then the laser", "One dose-and-spread cycle (v4's FT-1 close-up)"),
         [F("Cycles", "20", "source"), F("Pass if", "CV < 15 %", "source"), F("Fail", "recalibrate"),
          F("Routine, commission.py", "dose_spread_test")])

    # ---------------------------------------------------------------------------------------------- plate
    sec("First build · the plate")
    beat("A fresh substrate disc",
         "The part is built on a substrate disc: 6061, 39.8 mm across and 6 mm thick. Three countersunk M2 screws "
         "hold it to the heater plate, outside the 30 mm build area. The disc comes out with the coupons, so there "
         "are several, each logged.",
         v4(5, "Substrate disc Ø39.8 x 6", caption="The substrate disc onto the heater plate (v4)", lead=0.5),
         [F("Disc", "Ø39.8 × 6 mm, 6061", "source"), F("Screws", "3 × M2 countersunk, r 17.1 mm", "source"),
          F("Build area", "Ø30 mm", "source"), F("Log", "disc-log.csv (PR 505)", "source")], prs=[505])
    beat("Bead-blasted, never shiny",
         "The disc's top is glass-bead blasted until it is evenly matte. A polished or freshly machined face sends "
         "far more laser light back toward the fiber. Check it before it goes in: no mirror image of a lamp.",
         rimg("desktop-lpbf/analysis/optics/back-reflection/img/surface_finish_16mm.png",
              caption="Back reflection by surface finish (issue 451)"),
         [F("Blast", "fine glass beads, ~2–3 bar", "source"), F("Finish", "Ra ~1.5–3 µm", "source"),
          F("Flatness after", "0.02 mm", "source"), F("Check", "no mirror image of a lamp"),
          F("Time", f"{T_PLATE[0]} min", "estimate")],
         gap="Not in parts.csv: a bead blaster (the shop's is assumed)")
    beat(f"Screw the disc down: {TQ_FINAL} N·m",
         f"Raise the piston, hands out. Seat the disc, run the three screws down until the heads just touch, in the "
         f"order one, two, three. Tighten to {TQ_SNUG}, then to the final {TQ_FINAL} newton meters, twice round. "
         f"Then check it sits level: every feeler gap within {FLAT} millimeters of their mean.",
         rimg("desktop-lpbf/fast-track/img/cad-ft-1-bed-d40.png", caption="The shallow Ø40 bed in FT-1 (CAD)"),
         [F("Order", "1-2-3, then once more", "source"), F("Snug", f"{TQ_SNUG} N·m", "source"),
          F("Final", f"{TQ_FINAL} N·m, cold", "model"), F("Level", f"±{FLAT} mm", "estimate"),
          F("Tool", "Wera 7430, 0.10–0.34 N·m", "source"), F("Time", "10–15 min", "estimate")],
         gap="Torque from open PR 498's schedule; the 1.27 mm bit is 0.03 mm under the socket", prs=[505, 498])
    beat("The rope wiper and the gap",
         f"A fiberglass rope round the plate keeps powder out of the 0.1 millimeter gap. Vacuum the gap, then run the "
         f"piston through a full stroke. A follow-up gives ftctl a stroke check: on the screw piston, the scale's lag "
         f"warns at {SCREW_WARN} microns and stops the build at {SCREW_STOP}.",
         v4(5, "Fibreglass rope wiper", "Overflow cup (MK-16)", caption="The rope wiper, then the overflow cup (v4)"),
         [F("Gap", "0.1 mm radial", "source"), F("Warn", f"{SCREW_WARN} µm lag, ~80 N", "estimate"),
          F("Stop", f"{SCREW_STOP} µm: STROKE_LOAD", "estimate"), F("Vacuum", "the lab's Nilfisk, if listed", "gap"),
          F("Time", f"{T_GAP[0]} min", "estimate")],
         gap="Open: the Nilfisk's Class II Group E nameplate and its maker's OK for AlSi10Mg", prs=[510])
    beat("A clean cover slide, a sound blade",
         "Fit a clean cover slide under the window: clean the old one with isopropanol and lens tissue, hold it to "
         "a light, and scrap it if it's pitted or burned. Look along the blade's silicone cord, and cut a new one at "
         "any nick.",
         v4(4, "Cover slide, Ø101.6", caption="The cover slide into its holder (v4)", lead=0.5),
         [F("Cover slide", f"{T_SLIDE[0]} min", "estimate"), F("Cord", f"3 mm silicone, {T_CORD[0]} min", "estimate"),
          F("Tools", "isopropanol, lens tissue, gloves"), F("Detail", "in chapter eight")])
    beat("Empty cup, clean gasket, lid down",
         "Check the overflow cup is empty. Wipe any powder off the gasket: it would hold the lid open a hair and let "
         "air in. Lower the lid, close both latches, slide the beam tube's half-shells back, and start the purge at "
         "once, so the powder spends as little time in air as it can.",
         rimg("desktop-lpbf/fast-track/img/cad-ft-1.png", caption="FT-1 closed (CAD, drawn with the T3 plate)"),
         [F("Overflow cup", "empty", "source"), F("Gasket", "poured-in-place, clean"), F("Latches", "2", "source"),
          F("Beam tube", "half-shells back in"), F("Time", "3–5 min", "estimate")], prs=[505, 511])

    # ---------------------------------------------------------------------------------------------- start
    sec("First build · the recipe and the purge")
    beat("Load the program; ftctl checks it",
         f"Load the program. Before anything moves, heats or flows, ftctl reads the module's ID: the shallow 40, "
         f"{m40['id_ohm']:,.0f} ohms. It checks every vector against the field, the bed and the back-reflection rules, "
         f"and turns {n_turned:,} hatch vectors toward the lens axis. And it warns that the hopper runs dry after "
         f"layer {dry_at}.",
         lst("The recipe check (PR 562's ftctl, simulated)",
             [("Module ID read on MCC 128 channel 6", f"{m40['id_ohm']:,.0f} Ω: shallow Ø40", "model"),
              ("Every vector inside the field", f"Ø{FIELD_D40.d_mm:g} mm about (0, 0)", "source"),
              ("Keep-out about the lens axis", "15 mm", "source"),
              ("Hatch turned toward the axis", f"{n_turned:,} vectors", "model"),
              ("Recipe no taller than the module", f"{n_layers * LAYER_MM:g} ≤ {m40['build_mm']:g} mm", "model"),
              ("Powder against the hopper", f"dry after layer {dry_at}", "model")]),
         [F("Time", "2–5 min", "estimate"), F("Fail", "nothing moves"),
          F("Codes", "MODULE_MISMATCH, FIELD_LIMIT, BR_RULE")], prs=[562])
    beat("Choose the dwell: block at set point or 20 K below",
         f"One setting changes the build's length more than any other. With the well block at the set point, the "
         f"plate sheds the laser's heat slowly: here about {build_h:.1f} hours of layers. With the block 20 K below, "
         f"much less. The audit finds the same for the three-bar T3: {T3_18H} at the set point. Which is routine isn't "
         f"decided.",
         lst("The block's offset (Thermal.block_offset_K)",
             [("Block at the set point (the default)", f"{build_h:.1f} h of layers", "model"),
              ("FE range, absorptivity 0.3–0.6", f"{BT_SET[0]:.1f}–{BT_SET[2]:.1f} h", "model"),
              ("FE, block 20 K below", f"{BT_20K[0]:.1f}–{BT_20K[2]:.1f} h", "model"),
              ("PR 561's R14, T3 3 bars, at set point", T3_18H, "model"),
              ("PR 561's R14, T3, block 20 K below", rx(R14, r"block 20 K below[^|]*\|\s*([\d.]+ h)") if
               re.search(r"block 20 K below[^|]*\|\s*([\d.]+ h)", R14) else "5.4 h", "model")]),
         [F("Default", "0 K offset", "source"), F("Routine choice", "not decided", "gap")],
         gap="Not decided: whether routine builds run the well block 20 K below the plate", prs=[561])
    beat("A pressure-decay check",
         "Bring the box up to plus 10 millibar, close the vent, and watch the pressure for 60 seconds. A fast decay "
         "means a leak, most likely at the lid's gasket. The box-pressure transmitter this needs isn't in the design.",
         lst("Leak check before the purge (maintenance plan)",
             [("Box at", "+10 mbar", "estimate"), ("Watch", "60 s", "estimate"),
              ("Fast decay", "check the gasket", ""), ("Box pressure transmitter", "not designed", "gap")]),
         [F("Time", "2 min", "estimate"), F("Who", "a person, ftctl to log it")],
         gap="Not in the design yet: the box-pressure transmitter")
    beat("The purge, without the percent sensor",
         f"Argon flows in low on one wall at {PURGE_LPM:g} liters a minute, with the nozzle off and the vent open. "
         f"The exhaust's percent sensor waits until after the first coupons, so ftctl opens the trace cell on time, "
         f"{trace_s:.0f} seconds in, and it must then read high. The heaters start at {heat_on_m:.1f} minutes, and "
         f"the purge ends under 1000 ppm at {purge_m:.1f} minutes.",
         rimg("desktop-lpbf/fast-track/control/img/sim-build-2mm.png", caption="ftctl's simulated build: O₂, heat, "
              "layers (2 mm, base)"),
         [F("Argon", f"{PURGE_LPM:g} L/min", PURGE_LPM_T), F("Trace cell opens", f"{trace_s:.0f} s, on time", "model"),
          F("It must read", "≥ 2,000 ppm, or O2_HIGH", "source"), F("Heaters on", f"{heat_on_m:.1f} min", "model"),
          F("Purge done", f"< {O2_START:.0f} ppm, {purge_m:.1f} min", "model"),
          F("Percent sensor", "later", "source")], prs=[562])
    beat("Two sources on purging without it",
         "The two open pull requests disagree here. The procedures' operating SOP says ftctl can't purge without the "
         "percent sensor. The build-module branch changed ftctl so that it can, on time, and tested it. The video "
         "shows the newer one, and the SOP needs the change.",
         lst("Purging without the exhaust's percent O₂ sensor",
             [("PR 505's operating SOP (P-06a)", "'ftctl can't purge'", "source"),
              ("PR 562's ftctl, --no-pct", "trace cell on time", "source"),
              ("Its tests", "tests/test_no_pct.py, 6", "source"),
              ("CFD, low diffuser, to 1000 ppm", "3.1 min", "model"),
              ("Perfect mixing, the slow end", "6.3 min", "model"),
              ("Stalls above", "~500 ppm: gasket first", "estimate")]),
         [F("Newer", "PR 562", "source"), F("Measured by", "the first real purge")], prs=[505, 562])

    # ---------------------------------------------------------------------------------------------- heat, arm
    sec("First build · heat, home and arm")
    beat("Heat to 200 °C",
         f"The plate and the well block heat together to {SET_C:.0f} °C. They are ready when both hold within "
         f"{BAND_K:.0f} degrees for a minute. In the simulation that takes {heat_m:.1f} minutes, so the machine is "
         f"ready {ready_m:.0f} minutes after the start.",
         v4(5, "SOLO SL4848-VR-D, zone 1", "CN708 limit controller", caption="The plate's controller and the "
            "independent limit (v4)"),
         [F("Set point", f"{SET_C:.0f} °C", SET_T), F("Ready", f"±{BAND_K:.0f} K for {HOLD_S:.0f} s", "source"),
          F("Heat", f"{heat_m:.1f} min", "model"), F("Ready at", f"{ready_m:.1f} min", "model"),
          F("Timeout", f"{HEAT_TO / 60:.0f} min", HEAT_TO_T)], prs=[562])
    beat("Two limits on the heat",
         f"The heater controllers run on their own, so a crash can't overheat the plate. ftctl stops the build "
         f"above {SOFT_C:.0f} °C. Separately, a limit controller on its own thermocouple opens the heater contactor "
         f"at {LIMIT_C:.0f} °C, and stays open until a person resets it.",
         lst("Over-temperature, three layers deep",
             [("Heater PID, own controller", "runs without ftctl", "source"),
              ("ftctl: PLATE_OVERTEMP", f"> {SOFT_C:.0f} °C", SOFT_T),
              ("CN708 opens K2, latching", f"{LIMIT_C:.0f} °C", LIMIT_T),
              ("Dwell over", f"{DWELL_MAX / 60:.0f} min is a fault", DWELL_MAX_T)]),
         [F("Reset", "a person, at the limit controller"), F("Codes", "PLATE_OVERTEMP, LIMIT_TRIPPED")])
    win = S["config"]["piston_window_mm"]
    beat("Home: the screw drive homes up",
         f"The recoater homes first, then the piston: the BYU screw drive homes up, to a switch at the top of its "
         f"travel. The shallow module uses only the top 20 millimeters of it, from {win[0]:g} down to {win[1]:g}. "
         f"Then the plate goes to the build start and the hopper to its left park.",
         img("pr562-section-top.png", caption="The BYU screw drive beside the tall module, top of the stroke "
             "(PR 562's CAD)"),
         [F("Home", f"{t['home_s']:.0f} s", "model"), F("Drive travel", f"{SIM2['drives_mm']['byu-screw']:g} mm",
                                                         "source"),
          F("Shallow window", f"{win[0]:g}–{win[1]:g} mm", "model"),
          F("Left park", f"x {S['config']['parks_mm'][0]:g} mm", "source"),
          F("Backend", "the screw piston's: not written", "gap")],
         gap="Not written: ftctl's backend for the BYU screw piston (PR 505 flags it)", prs=[562, 505])
    beat("Arm: a person at the machine",
         f"About {ready_m:.0f} minutes after the start, ftctl asks for a person. Close the lid, turn the key on, "
         f"press SAFETY RESET, then LASER START. The procedures add a PERMIT RESET for the scan controller's gate, "
         f"but no station has that button yet, so no build runs unless the laser safety officer agrees another way.",
         v4(4, "Interlock station (IDEC FB3W) 2/6", "Interlock station (IDEC FB3W) 3/6",
            caption="The E-stop and the key switch on the interlock station (v4)", lead=1.0),
         [F("Prompt 1", "close the lid, key on, SAFETY RESET"), F("Prompt 2", "LASER START"),
          F("Then", "PERMIT RESET (PR 505)", "source"), F("PERMIT RESET button", "on no station", "gap"),
          F("At", f"≈ {ready_m:.0f} min from the start", "model")],
         gap="Not designed: a PERMIT RESET button on the interlock station", prs=[505])
    beat("Class 1: no eyewear for a build",
         "The closed box is a Class 1 enclosure, so nobody in the room needs laser eyewear during a build. There is "
         "no viewing window, and under the budget cap no layer camera yet either: the emission lamp shows the laser "
         "is on.",
         v4(4, "Emission lamp (PATLITE LR4): laid out", "Emission lamp (PATLITE LR4): onto the machine",
            caption="The emission lamp on the frame (v4)"),
         [F("Enclosure", "Class 1 by construction", "source"), F("Eyewear", "first light only"),
          F("Window", "none", "source"), F("Layer camera", cut("Layer camera")["when"], "source")])

    # ---------------------------------------------------------------------------------------------- one layer
    sec("First build · one layer")
    beat("One layer, eight steps",
         f"Every layer runs the same steps, with no one touching the machine. In the simulation a layer takes about "
         f"{period:.0f} seconds, and most of it is waiting for the plate to cool.",
         lst("Each layer (control README §1.1, PR 562)",
             [("1  Preflight: O₂ < 1000 ppm and box air < 45 °C", "else HOLD", "source"),
              ("2  Return the hopper-blade, vibrator off", f"{VMAX:g} mm/s", "source"),
              ("3  Plate down one layer, settle", f"{LAYER_MM * 1000:.0f} µm", "source"),
              ("4  Dose, parked: pulse, brake, choke", f"{DOSE_D40:g} + {CHOKE_D40:g} s", "model"),
              ("5  Spread into the overflow", f"{VMAX:g} mm/s", "source"),
              ("6  Let the frame settle, then check the field", "0.3 s", "estimate"),
              ("7  Scan the layer; log it", f"~{l1['dry_run_s']:.1f} s", "model"),
              ("8  Dwell until the plate is back in its band", f"~{dwell_s:.0f} s", "model")]),
         [F("Layer, simulated", f"{period:.1f} s", "model"), F("Layers", f"{n_layers}", "source")], min_s=10,
         prs=[562, 510])
    beat("Return over the scanned layer",
         f"The hopper-blade returns over the scanned layer with the vibrator off, to its left park. The recoater is a "
         f"used stage with a top speed of {VMAX:g} millimeters a second, and no encoder: every {REHOME_N} layers "
         f"ftctl checks it against its home sensor.",
         closeup(6, "The hopper goes back", "With the new one and a half", "Return and step (v4's FT-1 close-up)"),
         [F("Speed", f"{VMAX:g} mm/s", "source"), F("Stage", "used X-LSM150A", "source"),
          F("Drift check", f"every {REHOME_N} layers", "estimate"), F("Vibrator", "off")], prs=[510])
    beat("The plate steps down 30 µm",
         f"The piston lowers the plate one layer, {LAYER_MM * 1000:.0f} microns, and waits a tenth of a second to "
         f"settle. The audit's recompute rates the screw piston's step error at about 2 microns, and its tilt over "
         f"15 millimeters at 20 to 25.",
         rimg("desktop-lpbf/fast-track/img/cad-section-ft-1.png",
              caption="Section through the rod (CAD, drawn with the T3 plate and the older piston)"),
         [F("Step", f"{LAYER_MM * 1000:.0f} µm", "source"), F("Settle", f"{SETTLE_S:g} s", "source"),
          F("Step error", "±2 µm", "model"), F("Tilt, 15 mm", "20–25 µm", "model"),
          F("Drive", "BYU screw, closed-loop NEMA 17", "source")], prs=[561])
    beat("The dose, with the hopper parked",
         f"At the left park, the vibrator runs {DOSE_D40:g} seconds and is braked: its relay shorts the motor, "
         f"which stops in nine hundredths of a second. The stage waits {CHOKE_D40:g} seconds more while the heap "
         f"chokes the slit. ftctl checks the vibrator is off before the hopper moves.",
         closeup(6, "With the new one and a half", "Then the stroke", "The parked dose (v4's FT-1 close-up)"),
         [F("Pulse", f"{DOSE_D40:g} s", "model"), F("Brake", "0.09 s, not 0.46 s coasting", "model"),
          F("Choke", f"{CHOKE_D40:g} s", "model"), F("Check", "vibrator off before it leaves")])
    beat(f"The spread, at {VMAX:g} mm/s",
         f"Then the stroke, with the vibrator off, to the right park. The powder studies spread at "
         f"{SPREAD_40:g} millimeters a second; the used stage tops out at {VMAX:g}, so the dose and the layer's "
         f"quality need checking again at that speed. The rest of the dose falls into the overflow.",
         closeup(6, "Then the stroke", "Then the laser", "The stroke (v4's FT-1 close-up)"),
         [F("Speed", f"{VMAX:g} mm/s, not {SPREAD_40:g}", "source"),
          F("To", f"x {S['config']['parks_mm'][1]:g} mm", "source"),
          F("Dose", f"~{TARGET_G:.1f} g", "model"), F("Lands", f"about {LANDS} %", "model"),
          F("Recoat, simulated", f"{recoat_s:.1f} s", "model")],
         gap="Not checked: the dose and the layer at 26 mm/s", prs=[510, 539])
    mon = [cut(w) for w in ("Layer camera", "Raking lights", "PicoScope", "Coaxial photodiode", "Acoustic emission")]
    beat("No layer camera yet: judged by eye",
         "The in-situ monitoring waits until after the first coupons: the layer camera, its raking lights, the "
         "photodiode, the acoustic sensor and the digitizer. So no frame is checked for bumps or bare patches. "
         "Spreading is judged by eye through the opened lid, on the test layers.",
         rimg("desktop-lpbf/fast-track/img/cad-monitoring-ft-1.png",
              caption="Monitoring as drawn: layer camera, raking lights, photodiode, AE (all later)"),
         [F(m["name"].split(" (")[0][:22], f"{m['saved']}, later", "source") for m in mon[:4]] +
         [F("Spread check", "off in now_set()", "source")],
         gap="Later, after first coupons: all in-situ monitoring; no layer is imaged", prs=[510])
    beat("The scan",
         f"Just before loading, the layer's list is checked against the field once more. Then the scan controller "
         f"runs it: the hatch at 255 watts and 1.25 meters a second, a contour at 150 watts. Layer one is "
         f"{l1['commands']} commands and {l1['dry_run_s']:.1f} seconds, about {l1['energy_J']:.0f} joules.",
         closeup(6, "Then the laser", "Five hundred layers", "The hatch's first track, slowed (v4)", max_s=13),
         [F("Hatch", f"{NOM['P_hatch']:.0f} W, {NOM['v_hatch'] / 1000:g} m/s, {NOM['hatch']} mm", "model"),
          F("Contour", f"{NOM['P_contour']:.0f} W, {NOM['v_contour'] / 1000:g} m/s", "model"),
          F("List, layer 1", f"{l1['dry_run_s']:.2f} s", "model"), F("Energy", f"{l1['energy_J']:.0f} J", "model"),
          F("Scan path", "Pico 2 board, or the RTC4", "source")])
    beat("Five coupons, three settings",
         f"Coupon A uses the starting set. B widens the hatch to {WIDE['hatch']} mm; C slows to "
         f"{SLOW['v_hatch'] / 1000:g} meter{'' if SLOW['v_hatch'] == 1000 else 's'} a second. The two small ones use "
         f"the starting set. The hatch turns {NOM['rot_deg']:.0f} degrees each layer, skipping 30 degrees either side "
         f"of the gas flow.",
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
         [F("Codes", f"{N_CODES} in faults.py, base", "source"), F("PR 562 adds", "MODULE_MISMATCH", "source"),
          F("Then", "a safe stop")], prs=[562])
    beat("Log, then wait for the plate",
         f"After the scan the layer goes into the log. Then the plate must come back under "
         f"{SET_C + DWELL_K:.0f} °C before the next layer. In the simulation that dwell is about {dwell_s:.0f} "
         f"seconds a layer, with the argon turned down to {IDLE_LPM:g} liters a minute meanwhile.",
         closeup(6, "Five hundred layers", None, "The first layers (v4's FT-1 close-up)", max_s=5.0),
         [F("Next layer below", f"{SET_C + DWELL_K:.0f} °C", DWELL_K_T), F("Dwell, simulated", f"{dwell_s:.1f} s", "model"),
          F("Argon in a dwell", f"{IDLE_LPM:g} L/min", IDLE_LPM_T),
          F("Plate peak", f"{S['sim']['plate_max_C']:.0f} °C", "model")], prs=[562])
    beat("Where one layer's time goes",
         f"So a layer is about {scan_s:.0f} seconds of scanning, {recoat_s:.0f} of recoating at the slower speed, "
         f"and {dwell_s:.0f} of waiting. The thermal model puts the wait lower, and running the block 20 K cooler "
         f"cuts a layer to about {BT_20K_S:.0f} seconds.",
         img("layer-time.png"),
         [F("Scan", f"{scan_s:.1f} s", "model"), F("Recoat", f"{recoat_s:.1f} s", "model"),
          F("Dwell", f"{dwell_s:.1f} s", "model"), F("Block 20 K below", f"{BT_20K_S:.1f} s", "model"),
          F("No dwell", f"{scan_s + recoat_s:.1f} s", "model")], prs=[562])

    # ---------------------------------------------------------------------------------------------- 500 layers
    sec("First build · five hundred layers")
    beat(f"{n_layers} layers: about {build_h:.1f} hours",
         f"{n_layers} layers take {h_m(t['build_s'])} in the simulation, with the block at the set point. The "
         f"laser is on for only {laser_min:.0f} minutes of that. The thermal model's range for the same build is "
         f"{BT_SET[0]:.1f} to {BT_SET[2]:.1f} hours, depending on how much light the plate absorbs.",
         closeup(6, "Five hundred layers", None, "The coupons growing, layer 41 to 471 (v4's FT-1 close-up)",
                 max_s=7.5, skip=4.5),
         [F("Layers, simulated", h_m(t["build_s"]), "model"), F("Laser on", f"{laser_min:.0f} min", "model"),
          F("FE range", f"{BT_SET[0]:.1f}–{BT_SET[2]:.1f} h", "model"),
          F("Energy", f"{S['energy_J']['total'] / 1000:.0f} kJ", "model")], prs=[562])
    beat("A hold before a layer",
         f"Before each layer, ftctl checks the oxygen and the box air. Oxygen at {O2_START:.0f} ppm or more, or box "
         f"air at {AIR_HOLD:.0f} °C, holds the layer. If the oxygen isn't back under the limit in "
         f"{O2_HOLD / 60:.0f} minutes, the build stops.",
         lst("Waiting before a layer",
             [("Box O₂ at or above", f"{O2_START:.0f} ppm", O2_START_T),
              ("Box air at or above", f"{AIR_HOLD:.0f} °C (resume at 42)", AIR_HOLD_T),
              ("O₂ not back in", f"{O2_HOLD / 60:.0f} min: O2_TIMEOUT", O2_HOLD_T),
              ("Plate above its band for", f"{DWELL_MAX / 60:.0f} min: DWELL_TIMEOUT", DWELL_MAX_T)]),
         [F("The machine", "waits; nothing to do"), F("A person", "looks for the cause")])
    beat("Hold and resume: written, off by default",
         f"A follow-up gives ftctl a real hold: the beam off, the stages stopped, the heaters on under argon. A person "
         f"clears the cause, runs resume, and at the machine turns the key, presses SAFETY RESET within "
         f"{GATE_S / 60:.0f} minutes, and LASER START. ftctl purges, heats, re-homes and redoes the layer. It stays "
         f"off until the first builds have been reviewed.",
         lst("Hold and resume (open PR 510)",
             [("Hold", f"Hold.enabled = {HOLD_ON}", "source"),
              ("Resume", "python -m ftctl resume", "source"),
              ("At the machine within", f"{GATE_S / 60:.0f} min", "source"),
              ("Then", "purge, heat, re-home hot, redo the layer", "source"),
              ("Longest hold", f"{HOLD_TO_H:.0f} h", "source"),
              ("Holds on one layer", f"{HOLD_MAX}, then the build ends", "source")]),
         [F("For", "a cylinder change, a look at the bed", "source"),
          F("Until", "LSO and EHS review it", "source")], prs=[510])
    beat("Who stays with a running build",
         f"The procedures now answer this. A named operator, or a second trained one, stays in the room from the "
         f"purge to safe-to-open, checks the oxygen trend and the cylinder gauge at least every {CHECK_MIN} minutes, "
         f"and hands over only in person. No overnight or unattended builds until EHS and the laser safety officer "
         f"agree in writing.",
         lst("Attendance (PR 505's P-07i)",
             [("In the room", "purge to safe-to-open", "source"),
              ("Checks", f"at least every {CHECK_MIN} min", "estimate"),
              ("Hand-over", "in person only", "source"),
              ("Overnight or unattended", "not allowed yet", "source"),
              ("Before any overnight build", f"≥ {ATTENDED} attended builds", "estimate"),
              ("Alarm reaching anyone outside the room", "none", "gap")]),
         [F("Log", "attendance-log.csv", "source"), F("Never", "leave a build in HOLD", "source")],
         gap="Not designed: an alarm that reaches anyone outside the room", prs=[505])
    beat("Argon while it builds",
         f"During recoat and scan, argon crosses the plate at {BUILD_LPM:g} liters a minute and carries the fume to "
         f"the filter; in dwells it drops to {IDLE_LPM:g}. This build uses about {argon_m3:.1f} cubic meters. Turning "
         f"the flow down between scans too would save a quarter, but that is off by default until a build shows the "
         f"gas sheet recovers in time.",
         rimg("desktop-lpbf/fast-track/img/cad-ft-1-bed-d40.png", caption="The nozzle and the collector across the "
              "shallow Ø40 bed (CAD)"),
         [F("Cross-flow", f"{BUILD_LPM:g} L/min", BUILD_LPM_T), F("In dwells", f"{IDLE_LPM:g} L/min", IDLE_LPM_T),
          F("This build", f"{argon_m3:.1f} m³", "model"), F("Low between scans", f"{argon_low_m3:.1f} m³", "model"),
          F("Default", "off (PR 561, risk 1)", "source")], prs=[561, 562])
    beat("The data each layer leaves",
         "Every layer leaves ftctl's record on one time base: the slow channels each second, the layer's times, and "
         "every event. Without the camera and the digitizer, that is all for now: no frames, and no photodiode or "
         "acoustic traces.",
         lst("The record, as bought",
             [("ftctl: samples, layers, events (one HDF5)", "1 s slow channels", "source"),
              ("Camera frames", "later", "source"),
              ("PicoScope: photodiode, AE, gate", "later", "source"),
              ("Per-layer traces in ftctl", "recorder off in now_set()", "source")]),
         [F("Time base", "one clock"), F("Monitoring", "after first coupons", "source")], prs=[510])
    beat("If something trips",
         "Any fault ends in the same safe stop: the list stops, emission off, the stages stop where they are, the "
         "vibrator and heaters off, and the argon keeps flowing unless the room's oxygen is low. With holds turned "
         "on, a few causes, such as a lid switch, would hold instead. Chapter eight covers the recovery.",
         lst("Safe stop, in this order",
             [("Stop the scan list", "", ""), ("EMOFF", "", ""), ("Both stages stopped where they are", "", ""),
              ("Vibrator off, heaters off (K1 dropped)", "", ""),
              ("Argon on, unless the room's O₂ is low", f"< {ROOM:g} %", ROOM_T),
              ("Holdable instead, with holds on", "15 codes (PR 510)", "source")]),
         [F("Layer in progress", "logged incomplete"), F("Resume", "PR 510, off by default", "source")], prs=[510])
    beat("The last layer",
         f"Layer {n_layers} scans, and ftctl logs: all layers scanned. It sends emission off at once.",
         closeup(6, "Five hundred layers", None, "The last layers and contours (v4's FT-1 close-up)", max_s=14,
                 skip=11.5),
         [F("Layers", f"{n_layers}", "source"), F("Height", f"{n_layers * LAYER_MM:g} mm", "source"),
          F("Then", "EMOFF")])

    # ---------------------------------------------------------------------------------------------- cool and vent
    sec("First build · cool and vent")
    beat("Cool under argon",
         f"With the laser off, the heaters go off and the argon drops to {IDLE_LPM:g} liters a minute, holding the "
         f"box above the room's pressure. ftctl waits for the plate to fall under {OPEN_C:.0f} °C: "
         f"{cool_m:.0f} minutes in the simulation.",
         rimg("desktop-lpbf/fast-track/img/ft1-section.png", caption="FT-1's side section (sketch, to scale)"),
         [F("Argon", f"{IDLE_LPM:g} L/min", IDLE_LPM_T), F("Until the plate is", f"< {OPEN_C:.0f} °C", OPEN_C_T),
          F("Cool, simulated", f"{cool_m:.1f} min", "model"), F("Who", "ftctl; the operator stays")], prs=[562])
    beat("Vent: a timed 28 minutes",
         f"Then the argon stops, the trace cell is closed off, and air comes in through the inlet filter at about "
         f"{VENT_LPM:g} liters a minute. With no percent sensor to read, the vent is timed: {vent_timed_m:.0f} "
         f"minutes, one and a half times the slow-mixing time to 19.5 percent.",
         lst("Vent, as bought (PR 562's ftctl)",
             [("Argon off; trace cell isolated", "", ""),
              ("Air through the inlet filter", f"~{VENT_LPM:g} L/min", VENT_LPM_T),
              ("Timed, no percent sensor", f"{vent_timed_m:.0f} min", "model"),
              ("Its basis", "1.5 × the slow-mixing time", "model"),
              ("With the sensor fitted later", f"until ≥ {OPEN_O2 / 1e4:.1f} %", OPEN_O2_T)]),
         [F("Rule", "NIST AMMT's 19.5 %", "source"), F("Why slowly", "passivates the condensate", "source"),
          F("People", "the room O₂ monitor still guards", "source")], prs=[562])
    beat("Safe to open",
         f"Safe to open: {h_m(t['total_s'])} after the start, with the plate at {plate_open} °C. The simulated "
         f"build used {argon_m3:.1f} cubic meters of argon. Opening the lid opens the interlock chain, so the laser "
         f"can't emit.",
         rimg("desktop-lpbf/fast-track/control/img/sim-build-2mm.png", caption="The same sequence, simulated for "
              "2 mm (base)"),
         [F("Start to safe-to-open", h_m(t["total_s"]), "model"), F("Plate", f"{plate_open} °C", "model"),
          F("Argon", f"{argon_m3:.1f} m³", "model"), F("Laser", "chain open with the lid")], prs=[562])

    # ---------------------------------------------------------------------------------------------- unload
    sec("First build · open and depowder")
    beat("Respirator on before the lid opens",
         "Back in the powder PPE before the lid opens: coat, nitrile gloves and the respirator, and the "
         "heat-resistant gloves too. Wait for safe to open, then photograph everything before touching it.",
         lst("At the lid, after a build (PR 505's P-07e)",
             [("Wait for", "SAFE TO OPEN", "source"),
              ("Respirator with P100 filters", "before the lid opens", "source"),
              ("Coat, nitrile gloves, heat-resistant gloves", "", "source"),
              ("Plate", f"~{plate_open} °C (simulated)", "model"),
              ("Bonding cable on the receiving can", "", "source")]),
         [F("Time", "2–3 min", "estimate"), F("Procedure", "P-07e", "source")], prs=[505])
    beat("Shells out, lid up, look first",
         "Slide out the beam tube's half-shells, undo the latches and raise the lid. Look before touching anything: "
         "the coupons, soot on the cover slide, how full the overflow is, and powder on the gasket. Photograph it "
         "for the build log.",
         rimg("desktop-lpbf/fast-track/img/cad-door-open-ft-1.png", caption="The lid open (CAD at 24°; it swings "
              "free to 25°)"),
         [F("Lid", "25°", "model"), F("Look at", "coupons, slide, overflow, gasket"), F("Time", "2–5 min", "estimate")])
    beat("Empty the overflow, scoop the hopper",
         "Empty the overflow slot first, then slide the cup out along plus x, weigh it, and tip it into the "
         "recovered-powder can. Scoop what is left in the hopper. Raise the piston and brush the loose powder off the "
         "bed into the can. No compressed gas, even argon, and no vacuum on fresh surfaces.",
         rimg("desktop-lpbf/fast-track/img/cad-ft-1-bed-d40.png", caption="The shallow Ø40 bed: hopper, plate, "
              "overflow (CAD)"),
         [F("Order", "slot, then the cup along +x", "source"), F("Weigh", "the cup, for the log", "source"),
          F("Never", "compressed gas; vacuum on fresh condensate", "source"),
          F("Recovery and sieving", f"{SIEVE_MIN} min", "estimate")], prs=[505])
    beat("Lift the disc and coupons out",
         "Raise the piston to the top of its travel. Undo the three screws, and the disc lifts out with the coupons "
         "on it, into a closed tray for the glove bag.",
         v4(5, "Ø40 cassette: well block, heaters, plate: onto the machine",
            caption="The shallow Ø40's well and plate going in; it comes out the same way (v4)"),
         [F("Screws", "3 × M2", "source"), F("Into", "a closed tray", "source"),
          F("Time", "5–10 min", "estimate")], prs=[505])
    beat("Depowder in the glove bag",
         "In the argon-flushed glove bag, with everything bonded, brush the coupons off over a can, and weigh what "
         "comes off. Close the cans before the bag is unzipped, with the respirator on. The open box is the fallback.",
         lst("Depowdering (PR 505's P-07e)",
             [("Where", "the argon-flushed glove bag", "source"),
              ("Brush off over a bonded can", "", "source"),
              ("Weigh what comes off", "for the powder log", "source"),
              ("Never", "compressed gas; vacuum on fresh surfaces", "source"),
              ("Unloading in all", f"{UNLOAD} min", "estimate"),
              ("Time in the bag", "not known", "gap")]),
         [F("Fallback", "FT-1's open box", "source"), F("Respirator", "on to unzip", "source")],
         gap="Open with EHS: depowdering in the bag, and how long it may take", prs=[505])
    beat(f"Sieve at {SIEVE_UM} µm, or don't reuse",
         f"Recovered powder is sieved in the bag at {SIEVE_UM} microns, a top cut only, shaking by hand. The oversize "
         f"is waste; what passes becomes a new can with the lot's name and a reuse count. But the sieve is on the "
         f"later list, so for now: no sieve, no reuse.",
         lst("Sieving (PR 505's P-07f, PR 517)",
             [("Sieve, ASTM E11 No. 230", f"{SIEVE_UM} µm", "source"),
              ("Its price", "$109.80, later", "source"),
              ("Shake", "about 5-10 min", "estimate"),
              ("Oversize", "waste", "source"),
              ("Undersize", "<lot>-R<n>, a new can", "source"),
              ("Until the sieve is bought", "no reuse", "source")]),
         [F("Where", "the glove bag", "source"), F("Time", f"{SIEVE_MIN} min", "estimate")],
         gap="Later: the sieve; until then recovered powder is not reused", prs=[505, 517])
    beat("Wipe the box down",
         f"Wipe the inside of the box with oil-damp wipes, then isopropanol. The fines and the wipes go into a "
         f"labeled, closed steel can. Water on aluminum fines gives off hydrogen: whether it may be used at all is "
         f"for EHS.",
         rimg("desktop-lpbf/fast-track/img/cad-section-ft-1.png", caption="Inside the box (CAD section, drawn with "
              "the T3 plate)"),
         [F("Time", f"{WIPE_MIN} min", "estimate"), F("Wipes", "oil-damp, then isopropanol", "source"),
          F("Waste", "labeled, closed steel can", "source"), F("Never", "compressed air")], prs=[505])

    # ---------------------------------------------------------------------------------------------- part and plate
    sec("First build · part and plate")
    beat("The coupons off the disc",
         f"Label each coupon by its place, A, B and C, then d and e, and mark plus x. By default they come off on the "
         f"abrasive cut-off saw in the building's student shop, cut about {CUT_ABOVE} millimeter above the disc "
         f"under coolant, by an operator the shop has trained. Wire EDM is for bases that must stay flat.",
         img("layers.png", caption="Positions on the disc: A, B, C, d, e"),
         [F("Label", "build id, lot, A–e, +x"), F("Cut", f"~{CUT_ABOVE} mm above the disc", "estimate"),
          F("Where", "ME Project Support Center saw", "source"), F("Time", f"{SAW_MIN} min at the saw", "estimate"),
          F("Asked yet", "no", "gap")],
         gap="Not asked yet: the student shop for the saw and its training, or PF for wire EDM", prs=[505])
    beat("What the coupons are for",
         f"The coupons are the build's result. The commissioning pass marks set it: density at least {ACCEPT}, at "
         f"most {POROUS} percent porous. Chapter six covers how they are measured.",
         lst("Acceptance (PRs 505 and 508)",
             [("Density, at least", ACCEPT, "source"),
              ("Porosity, at most", f"{POROUS} %", "source"),
              ("Each 15 mm coupon keeps", "14 mm after the cut", "source"),
              ("Method", "chapter 6", "source")]),
         [F("Pass marks", "open PR 508", "source")], prs=[505, 508])
    beat("The used disc: skim, blast, reuse",
         f"Once the coupons are off, measure the disc's bow, skim about {SKIM} millimeters off the face, recut the "
         f"countersinks and blast it again. Retire it under {DISC_MIN} millimeters thick, or when it bows over "
         f"{BOW}: about {DISC_BUILDS} builds a disc.",
         lst("Reconditioning a disc (PR 505's P-07d)",
             [("Skim the face", f"about {SKIM} mm", "estimate"), ("Glass-bead blast again", "Ra ~1.5–3 µm", "source"),
              ("Retire under", f"{DISC_MIN} mm thick", "estimate"), ("Or a bow over", f"{BOW} mm", "estimate"),
              ("Builds a disc", f"about {DISC_BUILDS}", "estimate"), ("One alloy a disc", "", "estimate")]),
         [F("Log", "disc-log.csv", "source")], prs=[505])
    beat("Powder reuse: limits and tests",
         f"A reused lot keeps count against limits taken from an earlier powder spec: {REUSE}, whichever comes "
         f"first. Before it is used it is dried, flow-tested, and spread once with no streaks or bare patches, and "
         f"it gets its own dose calibration.",
         lst("Reuse (PR 505's P-07f)",
             [("Limits", REUSE.replace(" from first filling", "").replace(" of machine operation", ""), "source"),
              ("Carney flow, at most", CARNEY, "source"),
              ("Apparent density, at least", f"{APP_DEN} g/cm³", "source"),
              ("Oxygen over 0.10 %", "ends reuse", "source"),
              ("A test spread", "no streaks or bare patches", "source"),
              ("Lab tests, first -R1 lot", "about $500–1,000", "source")]),
         [F("Virgin top-up", "never", "source"), F("Blends", "a new lot", "source")], prs=[505])
    beat("Waste: fines under oil",
         f"Fines, sieve oversize, sweepings and wipes go in a bonded steel can in the purged bag, never plastic. The "
         f"draft passivates them under mineral oil, at least {OIL_CM} centimeters over the solids, watched for an "
         f"hour. The oil is on the later list, so for now they wait dry and sealed.",
         lst("Fines and waste (PR 505's P-07h)",
             [("Bonded steel can, never plastic", "", "source"),
              ("Mineral oil over the solids", f"≥ {OIL_CM} cm", "estimate"),
              ("Watch it", "an hour", "estimate"),
              ("Pickup", PICKUP, "estimate"),
              ("The oil", "later: wait dry and sealed", "source"),
              ("Method and contractor", "EHS's to choose", "gap")]),
         [F("Label", "'Do not add water'", "source"), F("Through", "BYU's unwanted-material process", "source")],
         gap="Open with EHS: the passivation method and who takes the waste", prs=[505])
    beat("The filter: when to change it",
         f"The exhaust filter holds the build's condensate, which can ignite in air. Log its pressure drop after every "
         f"build. On the shallow 40 bed, warn and order a spare at {HEPA_WARN} on the box gauge, and change it at "
         f"{HEPA_CHANGE}, before the next build, never mid-build.",
         rimg("desktop-lpbf/fast-track/img/cad-ft-1.png", caption="FT-1 (CAD, drawn with the T3 plate)"),
         [F("Warn", HEPA_WARN, "model"), F("Change", HEPA_CHANGE, "model"), F("Rise over clean", HEPA_RISE, "model"),
          F("When", "before the next build", "source"), F("Change", "in chapter eight")], prs=[517])
    beat("End of the day",
         "At the end of the day: the laser off and keyed off, the argon closed at the cylinder, powder and waste in "
         "closed, labeled steel cans. Log the build, the powder's time in air, the disc, and any stop in the "
         "downtime log.",
         lst("End of the day, and the logs",
             [("Laser off and keyed off", "", ""), ("Argon closed at the cylinder", "", ""),
              ("Powder and waste in closed, labeled steel cans", "5 min", "estimate"),
              ("Build log, powder log, disc log", f"{T_LOG[0]} min", "estimate"),
              ("Any stop: a row in the downtime log", "", "source")]),
         [F("Time", "5–7 min", "estimate"), F("Forms", "PR 505's forms/", "source")], prs=[505])

    # ---------------------------------------------------------------------------------------------- bars
    sec("Normal operation · bars in both orientations")
    beat("Normal operation: tensile bars",
         "After the coupons, FT-1's routine work is tensile bars, built both upright and flat, since the vertical "
         "direction is usually the weak one in this alloy.",
         title("Normal operation", "Tensile bars in both orientations: the tall Ø40 and the T3"), prs=[562])
    beat("Why both orientations",
         "The guide for testing printed metals asks for the build orientation. Vertical bars of this alloy usually "
         "stretch less than flat ones, because they fail along the boundaries between layers. So the tall module "
         "builds three bars upright, here at the bottom of its 120 millimeter stroke.",
         img("pr562-section-bottom.png", caption="The tall Ø40 at the bottom of its stroke: three bars in the tube "
             "(PR 562's CAD)"),
         [F("Standard", "ASTM E8 sub-size, F3122", "source"), F("Vertical", "3 bars a build, tall Ø40", "source"),
          F("Flat", "the T3", "source"), F("Stroke", f"{mv40['stroke_mm']:g} mm", "source"),
          F("First vertical bars", f"about {V_DATES}", "estimate")], prs=[562])
    beat("Three blanks in a row",
         f"Each blank is {BLANK['length']:g} by {BLANK['width']:g} by {BLANK['thick']:g} millimeters, upright on a "
         f"{BLANK['base']:g} millimeter solid base: {BLANK['length'] + BLANK['base']:g} millimeters of build, "
         f"{B_V40['layers']:,} layers. Three fit in a row on the 39.6 millimeter plate, along the stroke and across "
         f"the gas, so no bar sits in another's plume.",
         img("v40-layout.png"),
         [F("Blank", f"{BLANK['length']:g} × {BLANK['width']:g} × {BLANK['thick']:g} mm", "source"),
          F("Build", f"{BLANK['length'] + BLANK['base']:g} mm, {B_V40['layers']:,} layers", "model"),
          F("To the edge", f"{BAR_EDGE:g} mm", "model"),
          F("Blade drag", f"{MJ['collision']['deflection_um']:g} µm deflection", "model"),
          F("Supports", "none: a solid base", "source")], prs=[562])
    beat("The tall build's powder: one fill",
         f"The tall build doses about {POW['v40']['dosed_g']} grams, two thirds of a half-kilogram lot, from its own "
         f"hopper, which holds {POW['v40']['hopper_g']}: no refill. A tall T3 for both orientations would have taken "
         f"{POW['t3tall']['dosed_g']:,} grams and eight refills, which is why it was rejected.",
         img("modules-powder.png"),
         [F("Tall Ø40", f"{POW['v40']['dosed_g']} g of {POW['v40']['hopper_g']} g", "model"),
          F("Its hopper", "MK-41, ~275 cm³, not drawn", "gap"),
          F("ftctl's check", vpow.split(";")[0], "model"),
          F("A tall T3", f"{POW['t3tall']['dosed_g']:,} g, {POW['t3tall']['refills']} refills", "model")],
         gap="Not drawn yet: the tall module's MK-41 hopper (an estimate of about 275 cm³)", prs=[562])
    beat(f"{B_V40['hours']:.1f} hours: past a working day",
         f"Three vertical bars take {B_V40['hours']:.1f} hours of scanning and recoating on the used stage, before any "
         f"dwell, so the build runs past a working day. The module plan says run it on a long attended day, or pause "
         f"it overnight with the bars in their top grips. But holds are off by default, and the procedures say never "
         f"leave a build in hold.",
         img("build-hours.png"),
         [F("Tall Ø40", f"{B_V40['hours']:.1f} h, no dwell", "model"),
          F("With the X-LSM150B", f"{B_V40B['hours']:.1f} h", "model"),
          F("Gauge to +30 K", f"{HEATV['build_h_for_30K']:.1f} h builds", "model"),
          F("Hold limit", f"{HOLD_TO_H:.0f} h (PR 510)", "source"),
          F("Overnight", "not allowed yet (PR 505)", "source")],
         gap="Conflict: PR 562 pauses the tall build overnight; PR 505 allows no overnight build or hold",
         prs=[562, 510, 505, 561])
    beat("The tall build on one cylinder",
         f"At full flow through every recoat, which is ftctl's default, the tall build takes "
         f"{B_V40['cylinders_full'][1]:.2f} cylinders, and FT-1 has one. With the flow down between scans it takes "
         f"{B_V40['cylinders_low'][1]:.2f}. So routine bars need the low flow turned on, which needs a build that "
         f"shows the gas sheet recovers in time.",
         img("gas-cylinders.png"),
         [F("Full flow", f"{rng(*B_V40['std_m3_full'], '{:.1f}')} std m³", "model"),
          F("Low between scans", f"{rng(*B_V40['std_m3_low'], '{:.1f}')} std m³", "model"),
          F("Cylinders", f"{B_V40['cylinders_full'][1]:.2f} or {B_V40['cylinders_low'][1]:.2f}", "model"),
          F("Low flow", "off by default", "source"), F("Settle it", "an anemometer bench test", "source")],
         gap="Not shown yet: that the gas sheet recovers between scans, so the low flow can be turned on",
         prs=[562, 561, 510])
    beat("The tall tube runs hot",
         f"The tall module's tube is one piece with its 200 °C well top, so it carries the heat down: its coolest point "
         f"in the plate's travel is {TUBE_COOL}, and it draws {TUBE_DRAW}. Its seals sit at {SEALS}, inside their "
         f"200 °C rating only up to a 200 °C set point. Under the box it gets a guard and a hot-surface label.",
         img("pr562-section-top.png", caption="The tall well top and its Ø52 tube through port plate T (PR 562's CAD)"),
         [F("Tube, coolest", TUBE_COOL, "model"), F("Draws", TUBE_DRAW, "model"),
          F("Seals", SEALS, "model"), F("Set point, at most", f"{mv40['max_setpoint_C']:g} °C", "source"),
          F("Under the box", "a guard, a label", "estimate")], prs=[562])
    beat("Heat in the bars",
         f"Each upright bar is a fin fed at its tip: its top runs about {HEATV['tip_K']} K over the plate, and the "
         f"gauge was about {HEATV['gauge_K_when_built']} K over while it was built. Holding it to 30 K would need "
         f"{HEATV['layer_s_for_30K']:.0f} second layers. So compare both orientations after the same stress relief, "
         f"for example {STRESS_RELIEF}.",
         lst("The vertical bars' heat (PR 562)",
             [("Each bar takes, averaged", f"{HEATV['watts_per_bar']:g} W", "model"),
              ("Top over the plate", f"{HEATV['tip_K']} K", "model"),
              ("Gauge, while built", f"+{HEATV['gauge_K_when_built']} K", "model"),
              ("To hold +30 K", f"{HEATV['layer_s_for_30K']:g} s layers, {HEATV['build_h_for_30K']:g} h", "model"),
              ("Then", f"the same stress relief, {STRESS_RELIEF}", "estimate")]),
         [F("Why", "orientation vs. time at heat"), F("First mode, a bar", f"{MJ['collision']['first_mode_Hz']} Hz",
                                                       "model")], prs=[562])
    beat("Flat bars on the T3: one at a time",
         f"The T3 builds the flat bars, {B_T3_1['layers']} layers. Three bars a build need "
         f"{B_T3_3['cylinders_low'][1]:.1f} to {B_T3_3['cylinders_full'][1]:.1f} cylinders, so on FT-1's one "
         f"cylinder it builds one bar at a time: {B_T3_1['hours']:.1f} hours and {B_T3_1['cylinders_low'][1]:.2f} of "
         f"a cylinder, with the low flow. Three at once wait for the hygienist's OK for a header.",
         rimg("desktop-lpbf/fast-track/img/cad-ft-1-bed-t3.png", caption="The T3 bed in FT-1 (CAD)"),
         [F("One bar", f"{B_T3_1['hours']:.1f} h, {rng(*B_T3_1['cylinders_low'])} cyl, low flow", "model"),
          F("At full flow", f"{rng(*B_T3_1['cylinders_full'])} cylinder", "model"),
          F("Three bars", f"{rng(*B_T3_3['cylinders_low'], '{:.1f}')}–{B_T3_3['cylinders_full'][1]:.1f} cyl",
            "model"),
          F("Cross-flow", "86 L/min", "source"), F("First flat bars", f"about {T_DATES}", "estimate")],
         gap="Open with the industrial hygienist: a header for two cylinders, for three bars a build",
         prs=[562, 561])
    beat("The T3 hopper is short",
         f"The T3's hopper may not last its build either. The module plan puts three bars at "
         f"{POW['t3']['dosed_g']} grams against a {POW['t3']['hopper_g']} gram hopper. The audit counts the denser "
         f"melted layers over the bars and gets {T3_NEEDS}) grams, above its {T3_BRIM} brim fill. The fast-track "
         f"notes themselves say both no refill and one refill.",
         tbl("The T3's three-bar build against its hopper", ["Source", "Needs", "Hopper", "Refill?"],
             [["PR 562's modules.py", f"{POW['t3']['dosed_g']} g", f"{POW['t3']['hopper_g']} g", "none"],
              ["PR 561's audit (R09)", f"{T3_NEEDS}) g", f"~{T3_BRIM} brim", "a refill or a taller hopper"],
              ["fast-track README", "164 g", "~125 cm³", "'without a refill'"],
              ["configurations' powder.md", "164 g", "175 g", "'one refill'"]],
             ["model", "model", "source", "source"], full=True),
         min_s=9, gap="Not settled: the T3's hopper against its build; one bar a build needs a third as much",
         prs=[562, 561])
    beat("The T3's dose: the moving pulse",
         "The T3 keeps the moving pulse: the vibrator starts at the left park, the stage follows, and it is braked "
         "at fifteen hundredths of a second. At real particle size the hopper flows about 30 percent faster, so the "
         "hopper empties a quarter sooner.",
         closeup(7, "The T3 keeps the moving pulse", None, "The T3 close-up (v4)", max_s=14),
         [F("Pulse", f"{DOSE_T3:g} s, moving", "model"), F("Dose", "~0.60 g a stroke", "model"),
          F("Layers", f"{B_T3_1['layers']} of 30 µm", "source"), F("Bars", "104 × 13 × 8 mm", "source")],
         prs=[561, 539])
    beat("Bars off the plate",
         "The bars stand on a solid base with no lattice supports. They come off by wire EDM, the usual way to free "
         "tensile bars, at the campus manufacturing shop by work order, or by saw. Then both orientations get the "
         "same stress relief before they are machined to the sub-size bar.",
         lst("Taking the bars off (PRs 562, 505)",
             [("Tall Ø40: three blanks on a 3 mm base", "saw or wire EDM", "source"),
              ("T3 bars", "wire EDM, by work order", "source"),
              ("Rate, last published (2021)", "$65/h", "source"),
              ("Turnaround", "days, not hours", "estimate"),
              ("Then", f"stress relief, {STRESS_RELIEF}", "estimate"),
              ("Machined to", "E8 sub-size flat bar", "source")]),
         [F("Asked yet", "no", "gap")], gap="Not asked yet: PF's wire EDM for the bars", prs=[562, 505])

    # ---------------------------------------------------------------------------------------------- swap
    sec("Swapping build modules")
    beat("Swapping build modules",
         f"Next, swapping a build module, step by step. A swap is done cold, and takes about {SWAP_MIN:.0f} "
         f"minutes plus the purge.",
         title("Swapping build modules", f"About {SWAP_MIN:.0f} min, cold, plus the purge"), prs=[562])
    beat("What swaps, and what stays",
         "A module is everything above the drive's clamp: the well, its plate stack, its rod with the leads potted "
         "in it, and the port plate that seals the box floor. The drive, the deck, the gas panel, the heater supply "
         "and the recoater stay on the machine.",
         img("pr562-iso-below.png", caption="From below: the tall module and the BYU drive at the bottom of the "
             "stroke (PR 562's CAD)"),
         [F("Swaps", "well, plate stack, rod, port plate", "source"), F("Stays", "drive, deck, gas, recoater",
                                                                       "source"),
          F("Port", f"Ø{PORT_D:g} through deck and floor", "source"),
          F("Locating", DOWELS, "source"), F("Time", f"about {SWAP_MIN:.0f} min", "estimate")], prs=[562])
    beat("1 · Cool down, then clear the bed",
         f"Swaps happen cold: the plate under {SWAP_COLD_C:.0f} °C, and on the tall module the tube too, which runs "
         f"about {TUBE_HOT} °C in a build. With the box open, the powder comes out first, with the vacuum listed for "
         f"aluminum dust.",
         img("pr562-section-top.png", caption="The tall module's tube, the hottest part under the box (PR 562's CAD)"),
         [F("Plate", f"under {SWAP_COLD_C:.0f} °C", "source"), F("Tall tube in a build", f"{TUBE_HOT} °C", "model"),
          F("Vacuum", "NFPA 484, the lab's Nilfisk", "source"), F("Then", "depowder as for a build")],
         gap="Open: whether the lab's Nilfisk is listed for aluminum dust", prs=[562])
    beat("2 · Release it, from above and below",
         f"Unscrew the well from its standoffs. From below, open the rod clamp, unplug the module, and take out the "
         f"port plate's four screws. The drive's motor hangs {MOTOR_MM:.0f} millimeters under the bench top, through "
         f"a {OPENING} opening.",
         img("pr562-iso-below.png", caption="The rod clamp, the plug and the port plate are reached from below "
             "(PR 562's CAD)"),
         [F("Above", "well off its Macor standoffs", "source"), F("Below", "rod clamp, plug, 4 screws", "source"),
          F("Bench opening", OPENING, "model"), F("Motor below the top", f"{MOTOR_MM:.0f} mm", "model")],
         gap="Not cut yet: the bench's opening; 162 mm risers are the fallback", prs=[562])
    beat("3 · Lift it out",
         f"A shallow module goes down: drive the arm to the bottom first, so there is room under the box for its "
         f"plate stack and rod. The tall module goes up: it must rise {LIFT['lift_to_clear_deck_mm']:.0f} millimeters, "
         f"and nothing touches. Its port plate comes off downward afterward.",
         img("lift-out.png"),
         [F("Shallow", SHALLOW_ROOM.replace("there is ", "").replace(" under the box for its ", " for "), "model"),
          F("Tall: rise", f"{LIFT['lift_to_clear_deck_mm']:g} mm", "model"),
          F("Nothing touches to", f"{LIFT['steps'][-1]['lift_mm']:g} mm", "model"),
          F("Port plate T", "off downward", "source")], prs=[562])
    beat("4 · The next module in",
         f"Seat the new module's well on the same Macor standoffs with the same screws, so the powder plane is the "
         f"same for all three. Fit its port plate on {DOWELS}, its rod in the clamp, and its plug.",
         v4(5, "Ø40 cassette: well block, heaters, plate: onto the machine",
            caption="A well, its heaters and its plate going in (v4's shallow Ø40)"),
         [F("Well", "same standoffs, same screws", "source"), F("Port plate", DOWELS, "source"),
          F("Rod", "into the quick clamp", "source"), F("Plug", "3 Powerpole pairs, 2 TC", "source")], prs=[562])
    beat("5 · The plug names the module",
         f"The plug carries a 1 percent resistor across two ID pins, which the Pi's analog board reads. Each module has "
         f"its own: 1 kilohm for the shallow 40, 2.2 for its 25 millimeter sleeve, 4.7 for the T3 and 10 for the tall "
         f"40. Unplugged, the pin reads the full {SIM2['id_supply_V']:g} volts.",
         img("module-id.png"),
         [F("Read on", "MCC 128, channel 6", "source"), F("Pull-up", f"{SIM2['id_pullup_ohm'] / 1000:g} kΩ to "
                                                                    f"{SIM2['id_supply_V']:g} V", "source"),
          F("Tolerance", "±5 %", "source"), F("Shallow Ø40", f"{m40['id_volts']:.2f} V", "model"),
          F("Tall Ø40", f"{mv40['id_volts']:.2f} V", "model")], prs=[562])
    beat("ftctl's module registry",
         "ftctl keeps a registry of the modules: each one's stroke, tallest build, ID resistor, hopper, the flush "
         "strokes it needs, and the hottest well its seals allow. The recipe names its bed, and the registry says "
         "what that bed can do.",
         tbl("The registry (PR 562's control/ftctl/modules.py)",
             ["Module", "Stroke", "Build", "ID", "Hopper", "Flush", "Well max"],
             [[b, f"{m['stroke_mm']:g} mm", f"{m['build_mm']:g} mm", f"{m['id_ohm'] / 1000:g} kΩ",
               f"{m['hopper_g']:g} g", f"{m['deadleg_strokes']}",
               f"{m['max_setpoint_C']:g} °C" if m["max_setpoint_C"] else "—"] for b, m in mods.items()],
             ["source"] * len(mods), full=True), min_s=8, prs=[562])
    beat("MODULE_MISMATCH: before anything moves",
         "Before the purge, ftctl compares the plug with the recipe. In the simulation, the T3's recipe with the "
         "shallow 40 still in stops at once, as does an empty plug, or a recipe taller than its module. Nothing has "
         "moved, heated or flowed.",
         lst("ftctl's refusals, simulated (PR 562)",
             [(mm_msg[:62], "", "model"),
              (un_msg, "", "model"),
              (tall_msg[:62], "", "model"),
              ("Stages homed, heaters on, argon on", "none", "model"),
              ("Tests", "tests/test_modules.py, 13", "source")]),
         [F("Code", "MODULE_MISMATCH", "source"), F("Checked", "before the purge", "source"),
          F("ID not wired, BYU drive", "refused", "source")], prs=[562])
    beat("The tall module's seal limit: 200 °C",
         "The tall module's seals are FKM, rated to 200 °C. So a recipe that would run its well hotter, counting "
         "any block offset, is refused the same way, before anything moves or heats. Seals rated higher would lift "
         "the limit, but aren't priced.",
         lst("Refused: a 250 °C recipe on the tall Ø40 (simulated)",
             [("ftctl says", seal_msg.split(";")[0].replace("(three vertical E8 sub-size bars)", "")[:60], "model"),
              ("Its FKM seals allow", f"{mv40['max_setpoint_C']:g} °C", "source"),
              ("Seals at a 200 °C set point", SEALS, "model"),
              ("FFKM seals", "not priced", "gap")]),
         [F("Code", "MODULE_MISMATCH", "source"), F("Other modules", "no limit", "source")], prs=[562])
    beat("6 · Home, then the purge and the flush",
         f"Home the drive and close the box. After a swap the tall tube holds {DL['volume_L']:.3f} liters of air "
         f"under the plate, {DL['ppm_if_mixed_into_box']:,} ppm if it mixed into the box. So once the box is below "
         f"{DL['box_pct_at_flush']:g} percent, ftctl strokes the bare plate {DL['strokes']} times, each leaving "
         f"{DL['left_per_stroke'] * 100:.1f} percent of the old gas: {deadleg_s:.0f} seconds in the simulation.",
         img("deadleg.png"),
         [F("Dead leg", f"{DL['volume_L']:.3f} L", "model"),
          F("Flush below", f"{DL['box_pct_at_flush']:g} % O₂", "source"),
          F("Strokes", f"{DL['strokes']}, bare plate", "source"),
          F("Flush, simulated", f"{deadleg_s:.0f} s", "model"),
          F("Purge valve", "later, only if needed", "source")], prs=[562])
    beat("The rod's own pocket",
         f"The CAD found one more pocket the strokes can't sweep: {FIT['dead_leg']['rod_bore_to_potted_plug_L'] * 1000:.0f} "
         f"milliliters inside the hollow rod, open under the plate through the lead grooves. So the rod's top end is "
         f"potted around the leads, as its bottom is.",
         img("pr562-section-bottom.png", caption="The rod under the plate at the bottom of the stroke (PR 562's CAD)"),
         [F("In the rod", f"{FIT['dead_leg']['rod_bore_to_potted_plug_L'] * 1000:.0f} mL", "model"),
          F("Around the rod", f"{FIT['dead_leg']['annulus_L']:.3f} L", "model"),
          F("Fix", "pot the rod's top end", "source")], prs=[562])
    PK = {"d40": S["config"]["parks_mm"], "v40": SV["config"]["parks_mm"],
          "t3": SIM2["runs"]["mismatch"]["config"]["parks_mm"]}
    beat("7 · The module's own parts",
         "Last, each module needs its own hopper, its nozzle and collector, and its parks for the recoater. The "
         "tall 40 shares the shallow one's nozzle and flow; the T3 has its own nozzle and regulator at 86 liters a "
         "minute.",
         tbl("Each module's own parts (PR 562)", ["", "shallow Ø40", "tall Ø40", "T3"],
             [["hopper", "MK-08, 30 cm³", "MK-41, ~275 cm³", "MK-28, 125 cm³"],
              ["parks", f"{PK['d40'][0]:g} / +{PK['d40'][1]:g} mm", f"{PK['v40'][0]:g} / +{PK['v40'][1]:g} mm",
               f"{PK['t3'][0]:g} / +{PK['t3'][1]:g} mm"],
              ["gas", "27 L/min, Ø40 nozzle", "the same", "86 L/min, T3 nozzle"],
              ["heaters", "6 × 50 W, 12.5 A", "6 × 50 W, 12.5 A", "8 × 50 W, 16.7 A"],
              ["port plate", "S", "T", "S"]],
             ["source", "source", "source", "source", "source"], full=True), min_s=8, prs=[562])

    # ---------------------------------------------------------------------------------------------- robot
    sec("The robot")
    beat("FT-1 has no robot",
         "In FT-1's design, no robot takes part in a build or a swap. Every axis is under Python control now, and "
         "robot features come later. So every hands-on step in this chapter is a person's.",
         lst("What the fast-track README says",
             [("'No VLM tray fit, no robot features ...", "for the first print'", "source"),
              ("Robot-tended (PR 266): drawbar, grip blocks, AprilTags", "not in FT-1", "source"),
              ("A module swap by robot", "not designed", "source"),
              ("A robot step in FT-1's operation", "none", "gap")]),
         [F("Robot in FT-1", "none", "source"), F("Every handling step", "a person")])
    beat("Could an arm reach FT-1's hopper?",
         "An earlier study put an arm against FT-1 as drawn, at the T3's hopper. With the lid at 21 degrees a powder "
         "bottle collides, but a 260 millimeter fill lance reaches the hopper with 4 millimeters to spare. FT-1 has "
         "no robot features yet, so a larger door would change all of this.",
         img("robot-reach-lance.png", caption="MuJoCo: a UR10e on a MiR250, 260 mm lance at the T3 hopper, lid at 21°"),
         [F("Hopper tested", "the T3's, 30 × 57 mm", "source"), F("Bottle, lid at 21°", "collides", "model"),
          F("Fill lance", "+4.0 mm; +9.1 mm out", "model"), F("Status", "PR 474, merged", "source")],
         gap="Not in FT-1's design: any robot step")
    if fp_clip:
        beat("The feed, in MuJoCo: motors only",
             "The same study timed the feed in MuJoCo, motors only: about three and a half seconds a recoat on the 40 "
             "millimeter bed. The clip shows a dose-chamber variant on the T3 that was not adopted; FT-1 keeps the "
             "vibrated hopper.",
             {"type": "clip", "path": str(fp_clip), "t0": 0.0, "t1": round(clip_len(fp_clip) - 0.05, 2),
              "caption": "PR 474's dose-chamber variant on the T3, played twice (not adopted)"},
             [F("Ø40 hopper: recoat", "3.42 s", "model"), F("T3 hopper: recoat", "5.68 s", "model"),
              F("Dose chamber", "not adopted", "source"), F("Who", "motors; no person, no robot")])

    # ---------------------------------------------------------------------------------------------- wrap-up
    sec("Wrap-up")
    beat("The time ledger",
         f"Added up for the first build: {PREP[0]} to {PREP[1]} minutes of preparation, {h_m(t['total_s'])} of "
         f"machine time, and {AFTER[0]} to {AFTER[1]} minutes to unload. A new lot adds the calibration, the coupons "
         f"take time at the saw, and a module swap takes about half an hour plus the purge.",
         tbl("One build, by who does it", ["Part", "Who", "Time"],
             [["Preparation, " + f"{sum(1 for s in STEPS if s[0] == 'prep')} steps", "a person", f"{PREP[0]}–{PREP[1]} min"],
              ["Dose calibration, a new lot only", "a person", f"{DOSECAL[0]}–{DOSECAL[1]} min"],
              ["Purge, heat, home", "ftctl", f"{ready_m:.0f} min"],
              [f"{n_layers} layers", "ftctl; a person in the room", h_m(t["build_s"])],
              ["Cool and a timed vent", "ftctl", f"{cool_m + vent_m:.0f} min"],
              ["Unloading, " + f"{sum(1 for s in STEPS if s[0] == 'after')} steps", "a person", f"{AFTER[0]}–{AFTER[1]} min"],
              ["Coupons off at the saw", "a trained operator", f"{SAW_MIN} min"],
              ["A module swap", "a person; ftctl checks", f"~{SWAP_MIN:.0f} min + purge"],
              ["The tall Ø40's three bars", "ftctl; a person in the room", f"{B_V40['hours']:.1f} h + dwell"]],
             ["estimate", "estimate", "model", "model", "model", "estimate", "estimate", "estimate", "model"]),
         min_s=10, prs=[505, 562])
    beat("The biggest gaps in operation",
         "These are the gaps this chapter found. Several are disagreements between open pull requests, which the "
         "reviewers can settle. Each one is a place to comment.",
         lst("Gaps found in chapter 7",
             [("Ø40 hopper: taller rim, refill pause, or no refill", "", "gap"),
              ("The T3 hopper against its build", "", "gap"),
              ("A third argon cylinder; the low flow between scans", "", "gap"),
              ("The tall build: overnight pause vs. no overnight", "", "gap"),
              ("Vacuum oven, sieve, oil: later; no reuse yet", "", "gap"),
              ("PERMIT RESET button; screw piston backend", "", "gap"),
              ("EHS: storage, waste, the Nilfisk, the bag", "", "gap"),
              ("No in-situ monitoring before the coupons", "", "gap"),
              ("No robot step in FT-1's design", "", "gap")]),
         [F("Gaps", "9 kinds", "gap")], min_s=10)
    beat("Next: maintenance",
         "That's operation: the first build, bars in both orientations, and swapping modules. Chapter eight picks up "
         "with maintenance: the scheduled service, and how to recover from each likely fault.",
         title("Next: 8 · Maintenance and failure recovery",
               "Scheduled service, the likely faults, and how to recover from each"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-charts", action="store_true")
    ap.add_argument("--sim", action="store_true", help="rerun sim_v2.py first (about 1 min, in a heavy slot)")
    a = ap.parse_args()
    global SIM2
    if a.sim or SIM2 is None:
        subprocess.run([sys.executable, str(HERE / "sim_v2.py")], check=True)
        SIM2 = json.load(open(SIM_JSON))
    fp_clip = None
    try:
        fp_clip = media_robot(es.heavy_slot)
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"robot media not made: {e}", file=sys.stderr)
    if not a.no_charts:
        with es.heavy_slot("ch7 charts"):
            charts()
    t = SIM2["runs"]["first"]["times_s"]
    day_h = ((PREP[0] + PREP[1]) / 2 + (AFTER[0] + AFTER[1]) / 2) / 60 + t["total_s"] / 3600
    build_beats(day_h, fp_clip)
    import v21  # v2.1 (2026-12-22): the Dec 18 orders and the Dec 19 review, laid over v2's beats
    BEATS[:] = v21.apply(BEATS)
    story = {"chapter": 7, "title": "Operation", "beats": BEATS}
    (HERE / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(BEATS)} beats -> {HERE / 'storyboard.json'}")


if __name__ == "__main__":
    main()
