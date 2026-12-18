#!/usr/bin/env python3
"""Chapter 8 of the every-step video (issue 476), v2: maintenance and failure recovery.

For FT-1 as it stands on 2026-12-18 (V2.md): the $35,000 hardware cap, the scan controller board (Pico 2 XY2-100) in
place of the RTC4's Windows PC, the BYU-built screw piston with three build modules, the once-through argon from FT-1's
one cylinder, the TEYU chiller and the laser's 208 V circuit. Scheduled service task by task, the spares under the cap,
what the supervisor does when something fails (the safe stop, the logs, hold and resume), then the faults ranked by
the reliability study and the assumptions audit, and for each how it is found, diagnosed and fixed.

Writes storyboard.json and the charts in assets/ from:
- the base's reliability study (desktop-lpbf/reliability/: causes, model inputs, out/, the maintenance plan), the
  supervisor's config and fault table (control/ftctl/), the scan controller (control/scan-controller/), the piston and
  hopper board (control/custom-pcbs/), budget-35k and parts.csv, and the v4 assembly video's timeline (clips);
- open PRs, each read with es.pr_file at its pinned head (es.OPEN_PRS): 510 (ftctl: hold and resume, stroke and
  re-home checks, recovery.md), 562 (build modules: modules.py, modules.json, the README, the CAD, the budget under
  the cap), 561 (the assumptions audit's ranked risks and register), 517 (the HEPA's change point, the gauges, the
  span gas and cell), 505 (the HEPA change, incident and service procedures), 556 (the Pico 2 firmware: faults,
  watchdogs, flashing, the RTC4 fallback), 500 (the 208 V circuit, the chiller's hookup and bypass) and 506 (the box
  gauge).
Every number on screen is read from those files here, or is written next to the file it comes from.

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch8/build_storyboard.py            # charts + storyboard
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch8/build_storyboard.py --no-charts
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
REL = HERE.relative_to(ROOT)
ASSETS = HERE / "assets"
REL_DIR = ROOT / "desktop-lpbf/reliability"
FT = "desktop-lpbf/fast-track"
FTP = ROOT / FT
CTL = FTP / "control"
V4 = FTP / "video/v4"

sys.path.insert(0, str(HERE.parent))
sys.dont_write_bytecode = True
import es  # noqa: E402


def prf(pr: int, rel: str) -> Path:
    """A file on open PR `pr` at its pinned head (es.OPEN_PRS)."""
    return es.pr_file(pr, rel)


def rx(src, pat, grp=1):
    """The group of a regex in a text (or a file's text); fails loudly if the file no longer says it. A pattern with
    no table anchor (^ or |) is matched against the text with its line breaks and indents folded to single spaces."""
    text = src if isinstance(src, str) else Path(src).read_text()
    table = "^" in pat or r"\|" in pat
    if not table:
        text = " ".join(text.split())
    m = re.search(pat, text, re.M if table else re.S)
    assert m, f"not found: {pat}"
    return m.group(grp)


def load_mod(pr: int, rel: str, name: str):
    """A stdlib-only module of an open PR (ftctl's config.py, modules.py), loaded under its own name."""
    spec = importlib.util.spec_from_file_location(name, prf(pr, rel))
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


# ------------------------------------------------------------------------------------------------------ the study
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
    f = lambda v: f"${float(v):,.0f}" if float(v) >= 1000 else f"${num(v)}"   # noqa: E731
    return f(lo) if hi is None or float(lo) == float(hi) else f"{f(lo)}–{f(hi)[1:]}"


def say_money(v):
    """A price for the narration: over $1,000 rounded to the nearest $500 (V2.md)."""
    v = float(v)
    if v < 1000:
        return f"{v:,.0f} dollars"
    return f"about {round(v / 500) * 500:,.0f} dollars"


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


# ------------------------------------------------------------------------------------------------------ the base's ftctl
sys.path.insert(0, str(CTL))
from ftctl import config as ftcfg  # noqa: E402
from ftctl.logger import SAMPLE_FIELDS  # noqa: E402

CFG = ftcfg.Config()
CFG_SRC = (CTL / "ftctl/config.py").read_text().splitlines()


def cfg(group, name):
    """(value, tag): the value from the base's config.py; 'estimate' if its comment says so, else 'source'."""
    val = getattr(getattr(CFG, group), name)
    line = next(ln for ln in CFG_SRC if re.match(rf"\s+{name}: ", ln))
    return val, ("estimate" if "estimate" in line.lower() else "source")


O2_START, O2_START_T = cfg("gas", "o2_start_ppm")
O2_TRIP, O2_TRIP_T = cfg("gas", "o2_trip_ppm")
O2_HOLD, O2_HOLD_T = cfg("gas", "o2_hold_timeout_s")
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

# ------------------------------------------------------------------------------------------------------ PR 510: ftctl
C510_REL = f"{FT}/control/ftctl/config.py"
C510_MOD = load_mod(510, C510_REL, "ftctl_cfg_510")
C510 = C510_MOD.Config()
C510_SRC = prf(510, C510_REL).read_text().splitlines()


def cfg510(cls, name):
    """(value, tag) from PR 510's config.py: the attribute `name` of class `cls`; 'estimate' if its comment (with the
    comment lines that continue it) says so, else 'source'."""
    i0 = next(i for i, ln in enumerate(C510_SRC) if ln.startswith(f"class {cls}"))
    i = next(i for i in range(i0, len(C510_SRC)) if re.match(rf"\s+{name}: ", C510_SRC[i]))
    text = C510_SRC[i]
    for ln in C510_SRC[i + 1:]:
        if re.match(r"\s+#", ln):
            text += ln
        else:
            break
    val = getattr(getattr(C510_MOD, cls)(), name)
    return val, ("estimate" if "estimate" in text.lower() else "source")


HOLD_TO, HOLD_TO_T = cfg510("Hold", "timeout_s")
HOLD_HEAT, HOLD_HEAT_T = cfg510("Hold", "heat_max_ppm")
HOLD_GATE, HOLD_GATE_T = cfg510("Hold", "gate_timeout_s")
HOLD_MAXL, _ = cfg510("Hold", "max_per_layer")
HOLD_ON, _ = cfg510("Hold", "enabled")
HOLD_CODES = list(C510.hold.codes)
SP_WARN, SP_WARN_T = cfg510("ScrewPiston", "warn_um")
SP_STOP, SP_STOP_T = cfg510("ScrewPiston", "stop_um")
SP_WD, SP_WD_T = cfg510("ScrewPiston", "watchdog_s")
SP_THRUST, _ = cfg510("ScrewPiston", "thrust_N")
RH_EVERY, RH_EVERY_T = cfg510("Rehome", "every_layers")
RH_WARN, RH_WARN_T = cfg510("Rehome", "warn_um")
RH_STOP, RH_STOP_T = cfg510("Rehome", "stop_um")
RH_CUR, RH_CUR_T = cfg510("Rehome", "run_current")
RH_V, RH_V_T = cfg510("Rehome", "vmax")
BUMP, BUMP_T = cfg510("SpreadCheck", "bump_max_mm2")
BARE, _ = cfg510("SpreadCheck", "bare_max_mm2")
DEW, DEW_T = cfg510("Cooling", "dew_margin_K")
CHILLER_C, CHILLER_C_T = cfg510("Cooling", "chiller_C")
UPS_AFTER, UPS_AFTER_T = cfg510("Ups", "shutdown_after_s")
CODES510 = re.findall(r"^\s+([A-Z][A-Z0-9_]+) = \"", prf(510, f"{FT}/control/ftctl/faults.py").read_text(), re.M)
CONTACTS = re.findall(r"\(\"([A-Z_]+)\", \"(the [^\"]+)\"\)", prf(510, f"{FT}/control/ftctl/contacts.py").read_text())
CONTACT_EX = dict(CONTACTS)["TUBE_CLOSED"]                  # "the beam tube is off"
REC = prf(510, f"{FT}/control/recovery.md").read_text()
UPLOAD_MIN = int(rx(REC, r"copies the folder there every (\d+) min"))
RESUME_CMD = "python -m ftctl resume --name <build>"         # recovery.md §6 step 3 (README §14.1)
REC_SPARES = {r[0]: r for r in re.findall(r"^\| (A second [^|]+?) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", REC, re.M)}
SD_ROW = next(v for k, v in REC_SPARES.items() if k.startswith("A second SD card"))
PI_ROW = next(v for k, v in REC_SPARES.items() if k.startswith("A second Pi 5"))
SD_COST = rx(SD_ROW[3], r"(\$[\d.]+)")
PI_COST = rx(PI_ROW[3], r"(\$[\d.]+)")
PI_SWAP = rx(PI_ROW[2], r"^([\d-]+ min)")

# ------------------------------------------------------------------------------------------------------ PR 562: modules
B562 = f"{FT}/build-modules/"
MJ = json.load(open(prf(562, B562 + "out/modules.json")))
MOD562 = load_mod(562, f"{FT}/control/ftctl/modules.py", "ftctl_modules_562")
MODS = MOD562.MODULES
README562 = prf(562, B562 + "README.md").read_text()
ID = {k: f"{m.id_ohm / 1000:g} k" for k, m in MODS.items()}
SEAL_C = int(MODS["v40"].max_setpoint_C)
STROKE = int(MODS["v40"].stroke_mm)
HARD_STOPS = rx(README562, r"has ([\d.]+) mm between the hard stops")
SWAP_MIN = int(rx(README562, r"Swaps happen cold\. Each takes about (\d+) min"))
PLATE_COLD = int(rx(README562, r"With the plate under (\d+) °C"))
RISE = int(rx(README562, r"It must rise (\d+) mm"))
RISE_CLEAR = int(rx(README562, r"nothing touches up to (\d+) mm"))
SEAL_RANGE = rx(README562, r"rod seals reach ([\d-]+) °C")
TUBE_C = rx(README562, r"it sits at ([\d-]+) °C along its length")
TUBE_W = rx(README562, r"draws ([\d-]+) W from the well top")
OPENING = rx(README562, r"opening of at least ([\d ×]+ mm) through the bench top")
TRACE_OPEN = int(rx(README562, r"The trace cell opens on time,\*\* (\d+) s into the purge"))
FLUSH_PCT = rx(README562, r"once the box reads below ([\d.]+) % O₂")
DEADLEG = MJ["dead_leg_v40"]["volume_L"]
_b = MJ["builds"]
B_D40 = next(b for b in _b if b["module"] == "d40")
B_V40 = next(b for b in _b if b["module"] == "v40")                   # the first: 10.6 h, as the README gives
B_T3_3 = next(b for b in _b if b["module"] == "t3" and b["bars"] == 3)
B_T3_1 = next(b for b in _b if b["module"] == "t3" and b["bars"] == 1)


def r2(pair, fmt="{:g}"):
    a, b = pair
    return fmt.format(a) if a == b else f"{fmt.format(a)}–{fmt.format(b)}"


D40_ARGON = r2(B_D40["std_m3_full"])
SUM562 = json.load(open(prf(562, f"{FT}/budget-35k/out/summary.json")))
CAP, NOW_TOTAL, HEADROOM, LATER_HW = (SUM562[k] for k in ("cap", "now_total", "headroom", "later_hardware"))
LATER562 = {r["key"]: r for r in csv.DictReader(open(prf(562, f"{FT}/budget-35k/out/later.csv")))}
N_LATER = len(LATER562)
XLSM_NEW = float(LATER562["B0227"]["cost_before"])            # the X-LSM150B with its encoder, the plan before the cap
CH_HEAT = rx(LATER562["L10w"]["gives_up"], r"puts ([\d.-]+ kW) into the room")
BASE_TOTAL = MJ["totals"]["base"]["now_total"]

# ------------------------------------------------------------------------------------------------------ PR 561: audit
A561 = f"{FT}/assumptions-audit/"
AUD = prf(561, A561 + "README.md").read_text()
AROWS = {r["id"]: r for r in csv.DictReader(open(prf(561, A561 + "assumptions.csv")))}
N_AUD = len(AROWS)
RISK_RANK = {k: int(rx(AUD, rf"^(\d+)\. \*\*{pat}")) for k, pat in
             (("argon", "Argon"), ("chiller", "The chiller"), ("rails", "The screw piston's rails"),
              ("interlock", "Class 1 rests"), ("headroom", r"\$49 of headroom"))}
PUMP_BAR = rx(AUD, r"pump reaches ([\d.]+ / [\d.-]+ / [\d.]+) bar near shut-off")
IPG_BAR = rx(AROWS["THM-07"]["value"], r"([\d.]+-[\d.]+) bar")
TILT_C = rx(AROWS["STR-19"]["value"], r"/ ([\d-]+) \(C\)")
CYL_FULL = (rx(AROWS["GAS-20"]["value"], r"^([\d.]+) std m3"), rx(AROWS["GAS-20"]["value"], r"about ([\d.]+) usable"))
DAY0 = {int(m.group(1)): [c.strip() for c in m.group(2).split("|")]
        for m in re.finditer(r"^\| (\d+) \| (.+) \|$", AUD.split("## Cheap measurements on day 0 or 1", 1)[1]
                             .split("\n## ", 1)[0], re.M)}
DEADHEAD = rx(DAY0[1][3], r"under ([\d.]+) bar")
GAUGE_COST = rx(DAY0[1][1], r"\((\$[\d-]+)\)")
TILT_PASS = rx(DAY0[11][3], r"tilt change (\d+) µm or less")
SLIDE_LOSS = rx(DAY0[14][3], r"loss (\d+) % or less")
LPM_LIFT = rx(AUD, r"puts the onset at (\d+ L/min \([\d-]+\))")
USABLE = float(CYL_FULL[1])
BUILDS_PER_CYL = f"about {int(USABLE // B_D40['std_m3_full'][1])}"

# ------------------------------------------------------------------------------------------------------ PR 517: gas monitoring
GM = prf(517, f"{FT}/gas-monitoring/README.md").read_text()
_cp = rx(GM, r"^\| Ø40, CB75 check valve, CAD bores \|(.+)\|$").split("|")
CHG_D40 = rx(_cp[-2], r"\*\*([\d.]+) mbar")
WARN_D40 = rx(_cp[-1], r"([\d.]+) mbar")
CHG_T3 = rx(GM, r"^\| T3, CB75, bigger bores \|[^\n]*?\*\*([\d.]+) mbar")
SOLBERG = rx(GM, r"limit is a 250 mm w\.c\. \(([\d.]+ mbar)\) rise")
ELEMENT = rx(GM, r"\$([\d.]+) an element")
G4B_PRICE = rx(GM, r"^\| G4b \|[^\n]*?\| \$([\d.]+),")
G6B_PRICE = rx(GM, r"^\| G6b \| box-pressure[^\n]*?\| \$([\d-]+) \(estimate")
G2D_PRICE = rx(GM, r"^\| G2d \|[^\n]*?\| \$([\d.]+) \+")
G5B = (rx(GM, r"^\| G5b \|[^\n]*?\| (\$[\d.]+) \(source"), rx(GM, r"^\| G5b \|[^\n]*?\+ (\$[\d.]+) \(source\)"))
G5C = rx(GM, r"^\| G5c \|[^\n]*?\| (\$[\d.]+),")
MAGNEHELIC = rx(GM, r"isn't in this BOM or the \$34,957: (\$[\d-]+) there")

# ------------------------------------------------------------------------------------------------------ PR 505: procedures
P505 = f"{FT}/procedures/"
HEPA505 = prf(505, P505 + "08a-hepa-change.md").read_text()
INC505 = prf(505, P505 + "08c-incident-plan.md").read_text()
HEPA_BUILDS = rx(HEPA505, r"after (\d+) builds the first time")
OIL_L = rx(HEPA505, r"with about ([\d.]+) L of mineral oil")
HEPA_TIME = rx(HEPA505, r"\*\*Time:\*\* ([\d.–-]+ h) once written")
REENTRY_PCT = rx(INC505, r"O₂ reads at least ([\d.]+) % for")
REENTRY_MIN = rx(INC505, r"O₂ reads at least [\d.]+ % for (\d+) minutes")

# ------------------------------------------------------------------------------------------------------ PR 556: Pico 2 XY2-100
X556 = f"{FT}/control/xy2-100/"
XR = prf(556, X556 + "README.md").read_text()
XP = prf(556, X556 + "PROTOCOL.md").read_text()
HOST_WD = int(rx(XR, r"host watchdog \((\d+) ms, CONFIG\)"))
WD_MS = int(rx(XR, r"the RP2350 watchdog \((\d+) ms\)"))
SC_FAULTS = [f.split(" ", 1)[1] for f in rx(XP, r"\| `fault` \| u16 \| ([^|]+) \|").split(", ") if f[0] != "0"]
UF2 = rx(prf(556, X556 + "firmware/pico/CMakeLists.txt").read_text(), r"The image is build/(\S+\.uf2)")
FLASH_MIN = rx(XR, r"flash a spare in (\w+) minutes")
RTC4_WINDOW = rx(XR, r"its return window closes (about [A-Za-z]+ [\d-]+)")
OPTIPLEX = (rx(XR, r"or the (\$[\d.]+) OptiPlex, ([\d-]+) days", 1), rx(XR, r"or the \$[\d.]+ OptiPlex, ([\d-]+) days"))
REBOOT_KILLS = rx(XR, r"A forced reboot kills a ([\d-]+ h) build")
RTC4_ROW = rx(XR, r"RTC4 (\$\d+) \+ refurbished OptiPlex")

# ------------------------------------------------------------------------------------------------------ the base: boards, budget
SC = (CTL / "scan-controller/README.md").read_text()
GATE_STOP = rx(SC, r"The gate drops ([\d-]+ µs) after the scan stream stops")
GATE_HANG = rx(SC, r"and ([\d.-]+ ms) after a firmware hang")
F1_HOTPLUG = rx(SC, r"Hot-plugging\*\* the 24 V draws (\d+ %) of F1's melting")
ADDS = {r["add_id"]: r for r in csv.DictReader(open(FTP / "budget-35k/adds.csv"))}
N_SC_BOARDS = int(rx(ADDS["A30"]["item"], r"(\d+) assembled"))
CHILLER_PRICE = float(ADDS["A06"]["unit_usd"])
PCB = (CTL / "custom-pcbs/README.md").read_text()
PHB_QUIET = rx(PCB, r"if the Pi goes quiet for ([\d.]+ s) during a move")
PHB_WD = rx(PCB, r"for ([\d.-]+ s) \([\d.]+ s typical\)")
PHB_SPARE = rx(PCB, r"(5 PCBs with 2 assembled) \(one for FT-1, one spare\)")
PARTS = {r["id"]: r for r in csv.DictReader(open(FTP / "parts.csv"))}
SLIDES_NOW = {"two": 2, "three": 3, "four": 4}[rx(PARTS["L8b"]["item"], r"plus (\w+) Ø4 in")]

# ------------------------------------------------------------------------------------------------------ PR 500: power, chiller
CW = prf(500, f"{FT}/install/chilled-water.md").read_text()
PW = prf(500, f"{FT}/install/power.md").read_text()
SHUTOFF = rx(CW, r"leave that pump near shutoff, at about ([\d.]+) bar")
BYPASS_SET = rx(CW, r"holds its front-panel gauge at ([\d.]+) bar")
BYPASS_LO, BYPASS_HI = rx(CW, r"reads [\d.]+ bar \(([\d.]+)–[\d.]+ is fine\)"), rx(CW, r"reads [\d.]+ bar \([\d.]+–([\d.]+) is fine\)")
FLOW_PASS = rx(CW, r"Pass: ([\d.]+ L/min) or more")
TANK_L = rx(CW, r"The chiller's ([\d]+ L) tank and the lines take about")
CHILLER_A = rx(CW, r"up to ([\d.]+ A) at 110 V")
BREAKER = rx(PW, r"\| The breaker \| ([\d]+ A two-pole)")
LASER_A = rx(PW, r"\| The laser's current at 208 V \| ([^|]+?);")
V_LASER = rx(PW, r"\| Voltage at the laser \| ([\d–]+ V) at 208 V")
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
    """What happens on a fault (v2): the hardware first, then the supervisor's hold (PR 510) or its safe stop."""
    import matplotlib.patches as mp
    plt, f = fig()
    ax = f.add_axes([0, 0, 1, 1], facecolor=BG)
    ax.set_xlim(0, 1300)
    ax.set_ylim(880, 0)
    ax.axis("off")

    def box(x, y, w, h, title_, lines, edge, dashed=False):
        ax.add_patch(mp.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=4,rounding_size=14", fc="#161b22", ec=edge,
                                       lw=3, ls="--" if dashed else "-"))
        ax.text(x + 20, y + 38, title_, fontsize=21, weight="bold", color=FG, va="center")
        for i, ln in enumerate(lines):
            ax.text(x + 20, y + 80 + i * 34, ln, fontsize=17, color=FG, va="center")

    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=DIM, lw=3,
                                                                      mutation_scale=28))

    box(30, 24, 600, 216, "1  A sensor or a status trips",
        ["the safety chain, the laser's status word,", "O₂, a thermocouple, a stage or the scale,",
         "the Pi's node, the cooling string"], GRID)
    box(670, 24, 600, 216, "2  Hardware acts on its own",
        ["safety relay opens both laser loops", f"scan board drops its gate ({GATE_STOP})",
         "CN708 limit opens the heaters;", "room O₂ relay closes the argon"], TAGC["source"])
    box(30, 296, 600, 330, "3a  Hold (PR 510; off by default)",
        ["beam off, stages stopped", "argon at the idle flow", f"heaters on while O₂ < {HOLD_HEAT / 1e4:.0f} %",
         f"waits up to {HOLD_TO / 3600:.0f} h for a person", f"{len(HOLD_CODES)} fault codes may hold",
         "then: resume, and redo the layer"], C_SERV)
    box(670, 296, 600, 330, "3b  Safe stop (every other fault)",
        ["stop the scan list, emission off", "stages stop where they are", "heaters off; argon keeps flowing",
         "(unless the room's O₂ is low)", "the layer is logged incomplete",
         "SAFE_STOP → STOPPED: the build ends"], C_HANDS)
    box(30, 682, 1240, 170, "4  Under the cap, as bought (Config.now_set(), PR 510)",
        ["no input per contact, no UPS, no layer camera, no room dew-point sensor: each is a later line",
         "so a trip says the chain is open, not which contact; a power cut takes the Pi down"], TAGC["gap"],
        dashed=True)
    arrow(630, 132, 670, 132)
    arrow(330, 242, 330, 294)
    arrow(970, 242, 970, 294)
    arrow(650, 628, 650, 680)
    save(plt, f, "fault-flow.png")


def chart_hold():
    """Hold and resume as PR 510 writes it: the states and what a person does."""
    import matplotlib.patches as mp
    plt, f = fig()
    ax = f.add_axes([0, 0, 1, 1], facecolor=BG)
    ax.set_xlim(0, 1300)
    ax.set_ylim(880, 0)
    ax.axis("off")
    ax.text(30, 46, "Hold and resume (PR 510: config.Hold, supervisor.py)", fontsize=24, weight="bold", color=FG)
    states = [("LAYER", 60, C_HANDS), ("HELD", 300, C_SERV), ("PURGE", 540, GRID), ("HEAT", 720, GRID),
              ("HOME", 900, GRID), ("LAYER", 1080, TAGC["source"])]
    for name, x, col in states:
        ax.add_patch(mp.FancyBboxPatch((x, 120), 160, 90, boxstyle="round,pad=4,rounding_size=14", fc="#161b22",
                                       ec=col, lw=3))
        ax.text(x + 80, 165, name, fontsize=22, weight="bold", color=FG, ha="center", va="center")
    for (_, x0, _), (_, x1, _) in zip(states[:-1], states[1:]):
        ax.annotate("", xy=(x1 - 6, 165), xytext=(x0 + 166, 165),
                    arrowprops=dict(arrowstyle="-|>", color=DIM, lw=3, mutation_scale=26))
    ax.text(230, 104, "a fault", fontsize=16, color=DIM, ha="center")
    ax.text(460, 104, "resume", fontsize=16, color=DIM, ha="center")
    ax.text(1160, 236, "redo the layer", fontsize=16, color=DIM, ha="center")
    rows = [("While held", [f"argon on at the idle flow; heaters on while O₂ < {HOLD_HEAT / 1e4:.0f} %",
                            "the beam off, the stages stopped, the layer marked held",
                            f"after {HOLD_TO / 3600:.0f} h: HOLD_TIMEOUT ends the build",
                            f"a third hold on one layer ends it too (at most {HOLD_MAXL} a layer)"]),
            ("A person", ["clears the cause; runs  python -m ftctl resume --name <build>",
                          f"at the machine within {HOLD_GATE / 60:.0f} min: key off and on, then SAFETY RESET",
                          "then LASER START by hand, when the supervisor asks"]),
            ("The supervisor", [f"purges under {O2_START:,.0f} ppm, heats, re-homes both stages hot",
                                "moves the plate to the layer's height; redoes the layer from its spread"])]
    y = 290
    for head, lines in rows:
        ax.text(40, y, head, fontsize=21, weight="bold", color=C_SERV if head == "While held" else FG)
        for i, ln in enumerate(lines):
            ax.text(300, y + i * 38, ln, fontsize=18, color=FG)
        y += 38 * len(lines) + 34
    ax.text(40, 850, f"Off by default (Hold.enabled = {HOLD_ON}) until the first builds and the LSO's and EHS's review",
            fontsize=17, color=TAGC["gap"])
    save(plt, f, "hold-resume.png")


def chart_chiller():
    """The chiller's pump against the laser's pressure limit (PR 561's THM-07 and risk 3; PR 500's bypass)."""
    plt, f = fig()
    ax = f.add_axes([0.33, 0.17, 0.60, 0.62], facecolor=BG)
    lo, hi = (float(x) for x in IPG_BAR.split("-"))
    pa, pb, pc_ = PUMP_BAR.split(" / ")
    pb_lo, pb_hi = (float(x) for x in pb.split("-"))
    rows = [("IPG: water pressure\nat the laser", lo, hi, TAGC["source"]),
            ("TEYU pump near shut-off:\nthree readings (PR 561)", float(pa), float(pc_), TAGC["gap"]),
            ("PR 500: shut-off with\nthe machine on (model)", float(SHUTOFF), float(SHUTOFF), TAGC["gap"]),
            ("PR 500: the bypass set\non the chiller's gauge", float(BYPASS_LO), float(BYPASS_HI), C_PARTS)]
    for i, (lab, a, b, col) in enumerate(rows):
        y = len(rows) - 1 - i
        w = max(b - a, 0.06)
        ax.barh(y, w, left=a - (0.03 if b == a else 0), height=0.5, color=col, alpha=0.9, edgecolor=BG)
        ax.text(max(a, b) + 0.12, y, f"{a:g}–{b:g} bar" if b != a else f"{a:g} bar", va="center", fontsize=19,
                color=FG)
    ax.axvline(hi, color=FG, lw=2.5, ls="--")
    ax.text(hi, len(rows) - 0.45, f"IPG's limit {hi:g} bar", color=FG, fontsize=17, ha="center")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=18)
    ax.set_xlim(0, 7)
    ax.set_ylim(-0.6, len(rows) - 0.2)
    ax.tick_params(axis="x", labelsize=17)
    ax.set_xlabel("bar", fontsize=18)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    f.text(0.03, 0.93, "The chiller can push past the laser's 3.5 bar: a bypass holds it, no relief valve",
           fontsize=21, color=FG, weight="bold")
    f.text(0.03, 0.885, f"Assumptions audit (PR 561) risk {RISK_RANK['chiller']}; PR 500's ball-valve bypass is "
           f"bought now; the relief valve and gauges wait with the loop", fontsize=15.5, color=DIM)
    foot(f, "Sources: PR 561 assumptions.csv THM-07, THM-32, README risk 3; PR 500 install/chilled-water.md §0 (model)")
    save(plt, f, "chiller-pressure.png")


def chart_argon():
    """Argon a build against FT-1's one size-300 cylinder (PR 562's modules.json; PR 561's GAS-20)."""
    plt, f = fig()
    ax = f.add_axes([0.36, 0.15, 0.55, 0.70], facecolor=BG)
    rows = [("shallow Ø40, coupons, full flow", B_D40["std_m3_full"]),
            ("tall Ø40, 3 bars, low flow", B_V40["std_m3_low"]),
            ("tall Ø40, 3 bars, full flow", B_V40["std_m3_full"]),
            ("T3, 1 bar, low flow", B_T3_1["std_m3_low"]),
            ("T3, 1 bar, full flow", B_T3_1["std_m3_full"]),
            ("T3, 3 bars, low flow", B_T3_3["std_m3_low"]),
            ("T3, 3 bars, full flow", B_T3_3["std_m3_full"])]
    for i, (lab, (a, b)) in enumerate(rows):
        y = len(rows) - 1 - i
        col = C_PARTS if b <= USABLE else C_SERV
        ax.barh(y, b, height=0.6, color=col, edgecolor=BG)
        ax.text(b + 0.3, y, f"{a:g}–{b:g}", va="center", fontsize=18, color=FG)
    ax.axvline(USABLE, color=FG, lw=2.5, ls="--")
    ax.text(USABLE + 0.25, len(rows) - 0.45, f"one cylinder: about {USABLE:g} usable\n({CYL_FULL[0]} std m³ full)",
            fontsize=16, color=FG, va="bottom")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=18)
    ax.set_xlim(0, 25)
    ax.set_ylim(-0.6, len(rows) + 0.6)
    ax.tick_params(axis="x", labelsize=16)
    ax.set_xlabel("argon a build, std m³ (green: fits one cylinder)", fontsize=18)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    f.text(0.03, 0.94, "FT-1 has one cylinder: change it before a build, never during one", fontsize=22, color=FG,
           weight="bold")
    f.text(0.03, 0.895, "Low flow between scans is off by default in ftctl until a build shows the gas sheet recovers",
           fontsize=16, color=DIM)
    foot(f, "Model: PR 562 build-modules/out/modules.json (builds); the cylinder: PR 561 assumptions.csv GAS-20")
    save(plt, f, "argon-per-build.png")


def copies():
    """Copies and crops of open PRs' figures, so the storyboard's paths resolve in this repo."""
    from PIL import Image
    sec_ = Image.open(prf(562, f"{FT}/build-modules/cad/out/section-y0.png")).convert("RGB")
    w, h = sec_.size
    sec_.crop((0, 120, w // 2 + 10, h)).save(ASSETS / "drive-section-top.png")
    sec_.crop((w // 2 - 10, 120, w, h)).save(ASSETS / "drive-section-bottom.png")
    sec_.crop((380, 430, 860, 960)).resize((960, 1060)).save(ASSETS / "module-seals.png")
    Image.open(prf(562, f"{FT}/build-modules/cad/out/iso-below.png")).convert("RGB").save(ASSETS / "drive-below.png")
    psl = Image.open(prf(500, f"{FT}/control/diagrams/power-single-line.png")).convert("RGB")
    psl.thumbnail((1840, 880))
    psl.save(ASSETS / "power-single-line-pr500.png")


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
    chart_hold()
    chart_chiller()
    chart_argon()
    for name, ids in GROUP_CHARTS.items():
        chart_group(ids, name)
    copies()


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


def beat(heading, say, visual, facts=(), gap="", min_s=0, prs=()):
    b = {"id": f"8.{len(BEATS) + 1:04d}", "section": SECTION[0], "heading": heading,
         "say": screen_forms(" ".join(say.split())),
         "visual": visual, "facts": list(facts), "gap": gap}
    if prs:
        b["prs"] = sorted(set(int(p) for p in prs))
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



# ------------------------------------------------------------------------------------------------------ derived, for the beats
CYL_T3 = f"{B_T3_3['cylinders_low'][0]:g}–{B_T3_3['cylinders_full'][1]:g}"
CYL_T3_1 = f"{B_T3_1['cylinders_low'][0]:g}–{B_T3_1['cylinders_full'][1]:g}"
CYL_TALL = f"{B_V40['cylinders_low'][0]:g}–{B_V40['cylinders_full'][1]:g}"
CYL_TALL_LOW = r2(B_V40["cylinders_low"])
PL_D_RELAYS = rx(AUD, r"PL d needs one or two Dold LG5925 relays \((\$[\d-]+)\)")
LAS23 = AROWS["LAS-23"]["value"]
SP_CAP = {"Cover slides": f"{SLIDES_NOW} with the window; the 20 later", "Chamber window": "later",
          "f-theta lens": "later", "Scan head": "later", "Scan card": "now: the fallback scan path",
          "XY2-100 cable and ±15 V supply": "later", "Single-mode fiber laser": "later",
          "Tongue switch with key": "later", "Safety relay": "later", "HEPA elements": "later, with G4b",
          "Box fan": "later", "Trace-analyzer cell": f"later: G5c, {G5C}", "Door gasket": "later",
          "Silicone cord": "later", "Plate": "later", "Cartridge heaters": "later", "Thermocouples": "later",
          "Hopper and blade clamp": "later", "Sieve screen": "later", "Raspberry Pi 5 with SD card": f"later: {PI_COST} + {SD_COST}",
          "MCC 134 or MCC 128 HAT for the Pi": "later",
          "SSD for the PC's disk image": "not needed: images go to the cloud"}


def sp_key(name):
    for k in sorted(SP_CAP, key=len, reverse=True):
        if name.startswith(k):
            return k
    return None


def build_beats():
    p10, p50, p90, mean, dn, _, _ = AV["ours"]
    c10, c50, c90, cmean, cdn, _, _ = AV["ours_changed"]
    u10, u50, u90, umean, udn, _, _ = AV["commercial"]
    s_tot, s_h, s_s, s_p = SPLIT["ours"]
    c_tot, c_h, c_s, c_p = SPLIT["ours_changed"]
    hold_h = HOLD_TO / 3600

    # ---------------------------------------------------------------------------------------------- opening
    sec("Chapter 8")
    beat("Maintenance and failure recovery",
         "Chapter eight: maintenance and failure recovery, for FT-1 as it stands under the 35,000 dollar cap. "
         "First the scheduled service, task by task, and the service the new parts need. Then what the supervisor "
         "does when something fails, and the likely faults, ranked by the downtime they cost, each with its "
         "symptom, diagnosis, fix and a safe restart.",
         title("8 · Maintenance and failure recovery",
               "Scheduled service, the new parts, the spares, what ftctl does on a fault, then the faults, ranked"))
    beat("Where this chapter's numbers come from",
         "The downtime figures come from the reliability study for issue 448. Nobody publishes how often these "
         "machines are down, so most of its rates are estimates, tagged that way. The procedures, the fault "
         "handling and the new parts come from seven open pull requests; the header names one wherever a step "
         "rests on it.",
         lst("Sources",
             [("Reliability study: causes of downtime, 20,000 simulated years each", str(len(causes)), "source"),
              ("PR 562: build modules, the budget under the cap", "open", ""),
              ("PR 510: ftctl's hold and resume, checks, recovery", "open", ""),
              ("PR 505: the HEPA change, incident and service procedures", "open", ""),
              ("PR 517: gas monitoring, the HEPA's change point", "open", ""),
              ("PR 556: the Pico 2 scan firmware", "open", ""),
              ("PR 561: the assumptions audit, risks ranked", f"{N_AUD} rows", "source"),
              ("PR 500: the 208 V circuit, the chiller's bypass", "open", ""),
              ("Measured fleet downtime found", "none", "gap")]),
         [F("Study", "issue 448, merged 2026-12-15", "source"), F("Causes", f"{len(causes)}", "source"),
          F("Rates", "mostly estimates", "estimate"), F("Measured downtime", "none published", "gap"),
          F("Design read at", "2026-12-18", "source")],
         prs=[562, 510, 505, 517, 556, 561, 500], min_s=9)
    beat(f"FT-1's first year: {mean:.0f} % available as designed",
         f"As the study modeled it, FT-1 would be available about {mean:.0f} percent of its first year: {dn:.0f} "
         f"working days down. With the study's changes, about {cmean:.0f} percent. A commercial machine in a "
         f"university lab: {umean:.0f} percent. The study predates the cap, so read these as a guide, not a "
         f"forecast.",
         img("availability.png"),
         [F("As designed", f"{mean:.0f} % ({p10:.0f}–{p90:.0f})", "model"),
          F("With the changes", f"{cmean:.0f} % ({c10:.0f}–{c90:.0f})", "model"),
          F("Commercial, university lab", f"{umean:.0f} % ({u10:.0f}–{u90:.0f})", "model"),
          F("Days down a year", f"{dn:.0f} → {cdn:.0f}", "model"),
          F("Modeled", "FT-1 before the $35,000 cap", "source")])
    beat("Most of the downtime is waiting for parts",
         f"Of those {s_tot} days, {s_p} are spent waiting for parts: the used laser, scan head and lens have no "
         f"spares. In the study, spares on the shelf alone lift FT-1 to {ONLY['spares'][3]} percent. Under the cap "
         f"almost none are bought.",
         img("downtime-split.png"),
         [F("As designed", f"{s_h} / {s_s} / {s_p} d", "model"), F("With the changes", f"{c_h} / {c_s} / {c_p} d", "model"),
          F("Split", "hands-on / person / parts"),
          F("Spares only", f"{ONLY['spares'][3]} %", "model"),
          F("Procedures and fixes only", f"{ONLY['procs'][3]} %", "model")])
    beat("What the cap changes for service",
         f"Under the cap, FT-1 is bought without much that the study leaned on: no layer camera, no window "
         f"thermocouples, no percent oxygen sensor, no bump-test kit, no input per interlock contact, no UPS, no "
         f"Windows PC. Each waits on the later list, {say_money(LATER_HW)} of hardware in all.",
         lst("Waiting under the cap (PR 562's budget-35k/out/later.csv)",
             [("No layer camera: the spread is judged by eye", "MON1", "source"),
              ("No window-ring, beam-tube or box-air thermocouples", "MON6", "source"),
              ("No percent O₂ sensor: the vent is timed", "G6", "source"),
              ("No bump-test kit for the room O₂ monitor", "S23", "source"),
              ("No contact inputs, UPS or room dew-point sensor", "now_set()", "source"),
              ("No Windows PC: the RTC4 card is the fallback", "C1", "source"),
              ("A glove bag, not a glovebox", "P1", "source"),
              ("A used recoater with no encoder", "B0227", "source"),
              ("Hardware that waits, in all", money(LATER_HW), "source")]),
         [F("Bought now (PR 562)", money(NOW_TOTAL), "source"), F("Under the cap by", money(HEADROOM), "source"),
          F("Merged base", f"{money(BASE_TOTAL)}, {money(CAP - BASE_TOTAL)} under", "source"),
          F("Later lines", f"{N_LATER}", "source"), F("Cap", money(CAP), "source")],
         prs=[562, 510], min_s=9)
    beat("The study's changes, under the cap",
         "The service plan assumes the study's changes. Under the cap, the software ones are now written in open "
         "pull requests, and the procedures are drafted, but most spares and every gauge wait. Where a step needs "
         "one, a red banner says so.",
         lst("The study's changes, and where they stand",
             [("Spares on the shelf", f"{SLIDES_NOW} slides, {N_SC_BOARDS - 1} scan boards", "source"),
              ("HEPA pressure-drop transmitter (G4b)", f"${G4B_PRICE}, later", "source"),
              ("Box-pressure transmitter (G6b)", f"${G6B_PRICE}, later", "estimate"),
              ("A pressure transducer on the cylinder (G2d)", f"${G2D_PRICE}, later", "source"),
              ("Hold and resume, stroke and re-home checks in ftctl", "written (PR 510)", ""),
              ("Filter change, incident and service procedures", "drafts (PR 505)", ""),
              ("Three trained operators", "20–40 person-hours", "estimate")]),
         [F("All the changes, study", "$9,500–24,000", "estimate"), F("Spares, study", "$6,000–12,000", "estimate"),
          F("Left under the cap", money(HEADROOM), "source"), F("Status", "mostly later")],
         gap="Not bought under the cap: most of the study's spares and all of its gauges (budget-35k, PR 562)",
         prs=[562, 510, 505, 517], min_s=8)

    # ---------------------------------------------------------------------------------------------- schedule
    sec("Scheduled service")
    beat("The schedule at a glance",
         f"The whole schedule: about {T_DAILY[0]} minutes a day, half an hour before each build, up to an hour "
         f"after it, under an hour a week, and under two hours a month.",
         img("schedule.png"),
         [F("Daily", rng(*T_DAILY, "min"), "estimate"), F("Before a build", rng(*T_BEFORE, "min"), "estimate"),
          F("After a build", rng(*T_AFTER, "min"), "estimate"), F("Weekly", rng(*T_WEEKLY, "min"), "estimate"),
          F("Monthly", f"{T_MONTHLY[0]} min", "estimate"), F("Source", "maintenance-plan.md")])
    dm = {r[1]: r[2].split(",")[0] for r in P_DAILY}
    beat("Daily: room O₂, the chiller, argon, the log",
         "Once a day it runs: the room oxygen monitor reads about 20.9 percent and self-tests, the chiller runs and "
         "flows before the laser comes on, the one argon cylinder covers the day's builds, and someone reads the "
         "filter's pressure drop and the log.",
         lst("Daily, on days the machine runs (maintenance plan, under the cap)",
             [("Room O₂ monitor reads about 20.9 %; self-test passes", dm["X2, G3"], "estimate"),
              ("Chiller on, at its set point and flowing before the laser", dm["C1"], "estimate"),
              ("FT-1's one cylinder: its gauge covers the day's builds", dm["G5"], "estimate"),
              ("HEPA's drop (on the box gauge) and yesterday's log", dm["G1, all"], "estimate"),
              ("Proof test of the interlock chain, laser off", dm["L3"], "estimate"),
              ("End of day: laser keyed off, argon closed, powder in cans", dm["X2, G5"], "estimate")]),
         [F("Interval", "once a day it runs"), F("Time", rng(*T_DAILY, "min"), "estimate"),
          F("Room O₂ monitor", "Macurco OX-6 (S4), bought now", "source"),
          F("Box gauge", f"PR 506's Magnehelic, {MAGNEHELIC}", "source"),
          F("Guards against", "X2, G3, C1, G5, G1, L3", "source")],
         gap="Not in the budget's total: the box gauge the HEPA's drop is read on (PR 506; PR 517 §3.3)",
         prs=[506, 517], min_s=8)
    beat("Daily: shut down, and prove the chain",
         "Before the day's work, with the laser off, the proof test opens the E-stop, the key, the lid and the beam "
         "tube one at a time. A stuck contact in a series chain shows only when its own device is opened. At the "
         "end of the day: laser keyed off, argon closed, powder in closed metal cans.",
         v4(4, "Lid interlock: Omron D4NS-2CF", "Lid interlock key", caption="The lid switch and its key (v4)"),
         [F("Proof test", "commission.chain_proof_test"), F("Time", dm["L3"], "estimate"),
          F("Interval", "daily, laser off", "source"), F("End of day", dm["X2, G5"], "estimate"),
          F("Why daily", "control §2.2's contact model", "source")])

    sec("Every build: before")
    beat("Before each build: a fresh cover slide",
         f"Before every build, fit a clean cover slide under the window. Clean the old one with isopropanol, hold "
         f"it to a light, and scrap it if it's pitted or burned. The cap buys {SLIDES_NOW} slides with the window, "
         f"not the plan's twenty. The audit's rule: replace a slide that loses more than {SLIDE_LOSS} percent.",
         v4(4, "Cover slide, Ø101.6", caption="The cover slide goes into its holder under the window (v4)", lead=0.5),
         [F("Part", "Ø100 × 1 mm fused-silica slide", "source"), F("Bought now", f"{SLIDES_NOW}, with the window (L8b)", "source"),
          F("The plan's stock", "20 slides, $24.50–30.00 each", "source"), F("Replace above", f"{SLIDE_LOSS} % loss", "estimate"),
          F("Time", "5 min", "estimate"), F("Guards against", "O1, O2", "source")],
         gap="Not bought under the cap: the plan's stock of 20 cover slides", prs=[561])
    beat("Before each build: the blade's silicone cord",
         "Look along the blade's silicone cord. At any nick, cut a new one from stock: a nick streaks every "
         "layer after it.",
         v4(6, "Silicone-cord blade", "2 x M2 button head", caption="The cord and its clamp on the hopper (v4)"),
         [F("Part", "3 mm silicone cord, 46 mm long", "source"), F("Fasteners", "2 × M2 button head", "source"),
          F("Tool", "1.3 mm hex key", "source"), F("Time", "2 min", "estimate"),
          F("Stock", "$20–50 a length", "estimate"), F("Guards against", "R1, R2", "source")])
    beat("Before each build: clear the piston gap",
         f"Vacuum the gap around the plate, then run the piston through a full stroke. The screw piston has a "
         f"magnetic scale on its platen: if the platen lags the step pulses by more than {SP_WARN:g} micrometers, "
         f"fines are dragging in the 0.1 millimeter gap.",
         v4(5, "Well block, Ø40.00 bore", "Fibreglass rope wiper", caption="The shallow Ø40: its plate, well block "
            "and rope wiper (v4)"),
         [F("Gap", "0.1 mm radial", "source"), F("Scale lag: warn", f"{SP_WARN:g} µm", SP_WARN_T),
          F("Scale lag: stop", f"{SP_STOP:g} µm (STROKE_LOAD)", SP_STOP_T), F("Tool", "vacuum rated for metal dust"),
          F("Time", "5 min", "estimate"), F("Guards against", "P1", "source")], prs=[510])
    beat("Before each build: dried powder, dose set for the lot",
         "Load powder from a dried lot, sealed until now, and log its time in air: for aluminum, water matters "
         "more than oxygen. Under the cap it's loaded in an argon-flushed glove bag, not a glovebox. The hopper's "
         "dose is calibrated for each lot.",
         lst("Powder for this build",
             [("Dried in the vacuum oven, overnight, ahead of time", "", ""),
              ("Sealed until now; time in air logged", "", ""),
              ("Loaded in an argon-flushed glove bag (P1)", "", ""),
              ("Dose calibrated for this lot: 3 doses × 6 pulse lengths", "18 doses", "source"),
              ("Dose and spread test: 20 cycles, spread varies under 15 %", "CV < 15 %", "estimate")]),
         [F("Time", "5 min", "estimate"), F("Drying", "overnight, ahead of time"),
          F("Calibration", "commission.dose_calibration"), F("Guards against", "H1, H2", "source")])
    beat("Before each build: the one argon cylinder",
         f"FT-1 has one cylinder of its own. Read the regulator's inlet gauge: a full one holds {CYL_FULL[0]} "
         f"standard cubic meters, and a shallow build takes up to {B_D40['std_m3_full'][1]:g}. If what's left won't "
         f"cover the build plus 30 percent, change the cylinder before the build, never during it.",
         v4(5, "Unpack: Local gas supplier", caption="Argon arrives from the local gas supplier (v4; FT-1 now has "
            "one cylinder)"),
         [F("Full", f"{CYL_FULL[0]} std m³", "source"), F("Usable to 200 psig", f"about {CYL_FULL[1]} std m³", "model"),
          F("Shallow Ø40 build", f"{D40_ARGON} std m³", "model"),
          F("Shallow builds a cylinder", BUILDS_PER_CYL, "model"), F("Margin", "the build + 30 %", "source"),
          F("Transducer (G2d)", f"${G2D_PRICE}, later", "source")],
         gap="Not bought under the cap: a transducer on the cylinder; the gauge is read by eye",
         prs=[505, 517, 561, 562])
    beat("Before each build: the chiller, under 3.5 bar",
         f"Start the chiller and check it flows before the laser comes on. The used laser takes {IPG_BAR.replace('-', ' to ')} "
         f"bar. The chiller's pump can push past that near shut-off, so pull request 500 puts a ball-valve bypass "
         f"across the chiller, set to {BYPASS_SET} bar on its own gauge. The relief valve waits on the later list: "
         f"before the laser is ever connected, dead-head the pump into a gauge.",
         img("chiller-pressure.png"),
         [F("Chiller", f"TEYU CW-6000DN, bought now, {money(CHILLER_PRICE)}", "source"),
          F("Set point", f"{CHILLER_C:g} °C, constant mode", CHILLER_C_T),
          F("Laser's water", f"{IPG_BAR} bar", "source"), F("Pump near shut-off", f"{PUMP_BAR} bar", "source"),
          F("Bypass, on its gauge", f"{BYPASS_SET} bar ({BYPASS_LO}–{BYPASS_HI})", "model"),
          F("Gauge for the dead-head test", GAUGE_COST, "estimate")],
         gap="Not bought under the cap: a relief valve on the chiller's outlet (PR 561, THM-32)",
         prs=[500, 510, 561])
    beat("Before each build: a bead-blasted plate",
         "The plate must be bead-blasted: matte, with no mirror image of a lamp. It sends about 0.04 watts "
         "back toward the fiber; an as-machined plate, up to 2. The first layers go on powder.",
         rimg("desktop-lpbf/analysis/optics/back-reflection/img/surface_finish_16mm.png",
              caption="Back reflection by surface finish (back-reflection analysis, issue 451)"),
         [F("Bead-blasted", "about 0.04 W back", "model"), F("As-machined or ground", "0.2–2 W back", "model"),
          F("Time", "1 min", "estimate"), F("Guards against", "L2", "source")])
    beat("Before each build: the right module, plugged in",
         "Three build modules share one screw drive. Each module's plug carries an ID resistor that the Pi reads: "
         "if it doesn't name the recipe's module, the run stops with a module mismatch before anything moves or "
         "heats. The tall module also refuses a well hotter than its seals allow.",
         img("drive-below.png", caption="The tall Ø40 module and the BYU screw drive from below (PR 562's CAD)"),
         [F("Shallow Ø40", f"{ID['d40']}Ω", "source"), F("Its Ø25 sleeve", f"{ID['d25']}Ω", "source"),
          F("T3", f"{ID['t3']}Ω", "source"), F("Tall Ø40", f"{ID['v40']}Ω", "source"),
          F("Mismatch", "MODULE_MISMATCH, before the purge", "source"),
          F("Tall module's limit", f"{SEAL_C} °C set point", "source")], prs=[562])
    beat("Arming: what the supervisor checks",
         "At arming, the supervisor checks the safety relay and the laser's status, and won't arm on a "
         "back-reflection alarm. Open pull request 510 gives each contact its own input, so a trip names the open "
         "one, but that input module is a later line: as bought, it says only that the chain is open.",
         lst("At arming (automatic)",
             [("Safety relay closed: E-stop, lid, beam tube, key, 4 thermal switches", "SAFETY_OK", "source"),
              ("Laser supply on, no fault bits", "STA word", "source"),
              ("No standing back-reflection alarm", "STA bit 3", "source"),
              ("Module ID matches the recipe", "PR 562", "source"),
              ("Name the open contact", "PR 510; input module later", "gap")]),
         [F("Time", "automatic"), F("Guards against", "L3, L2", "source"),
          F("With the input module", f"“{CONTACT_EX}”", "source"), F("Inputs, as bought", "SAFETY_OK, LID_CLOSED")],
         gap="Later under the cap: the input module (io-list P-10), so ftctl can't yet name the open contact",
         prs=[510, 562])
    beat("The purge: a pressure-decay check, then O₂",
         f"Close the vent at plus 10 millibar and watch the pressure for 60 seconds; a fast decay means a leak, "
         f"likely the door gasket. With no percent oxygen sensor, the trace cell opens on time, {TRACE_OPEN} seconds "
         f"in. The box must fall under {O2_START:,.0f} parts per million. On the tall module, three strokes flush "
         f"the tube.",
         lst("Purge, before every build",
             [("Vent closed at +10 mbar, watch 60 s", "decay check", "estimate"),
              ("Trace cell opens on time (no percent sensor)", f"{TRACE_OPEN} s", "source"),
              ("Box O₂ before the first layer", f"< {O2_START:,.0f} ppm", O2_START_T),
              ("Tall module: 3 flush strokes once the box is under", f"{FLUSH_PCT} % O₂", "source"),
              ("Purge time, CFD (argon from the floor diffuser)", "3.1 min", "model"),
              ("Box-pressure transmitter (G6b)", f"${G6B_PRICE}, later", "estimate")]),
         [F("Time", "6–8 min, mostly waiting", "estimate"), F("Guards against", "G4, G3", "source"),
          F("Dead leg after a swap", f"{DEADLEG:g} L of air", "model"),
          F("Box gauge", f"PR 506's Magnehelic, {MAGNEHELIC}", "source")],
         gap="Not in the budget's total: a box gauge to read the decay (PR 506's Magnehelic; G6b later, PR 517)",
         prs=[506, 517, 562])

    sec("Every build: during and after")
    beat("During the build: what stops it",
         f"While it builds, the supervisor stops on high oxygen, a stage fault, lost cooling, or a stroke that "
         f"drags. Every {RH_EVERY} layers it sends the recoater to its home sensor to see if it lost steps. "
         f"With no layer camera, nobody checks the spread but the operator's eye.",
         lst("Watched while it builds",
             [("Box O₂ while scanning: abort above", f"{O2_TRIP:,.0f} ppm", O2_TRIP_T),
              ("Piston: the scale's lag, stop at", f"{SP_STOP:g} µm", SP_STOP_T),
              (f"Recoater: lost steps, checked every {RH_EVERY} layers; stop at", f"{RH_STOP:g} µm", RH_STOP_T),
              ("Stage or driver alarm", "STAGE_FAULT", "source"),
              ("Cooling string: the head's flow switch, the chiller's alarm", "WATER_OK", "source"),
              ("Window ring: warn / stop (no sensor until MON6)", f"{WARN_C:.0f} / {FAULT_C:.0f} °C", WARN_T),
              (f"Spread check: bumps over {BUMP:g} mm² (no camera until MON1)", "off", "gap")]),
         [F("Fault codes", f"{len(CODES510)} (PR 510)", "source"), F("Polled", "every 0.05 s", "source"),
          F("Re-home interval", f"{RH_EVERY} layers", RH_EVERY_T)],
         gap="Later under the cap: the layer camera (MON1) and the window-ring thermocouple (MON6)", prs=[500, 510])
    am = {r[1]: r[2] for r in P_AFTER}
    beat("After the build: cool, recover, wipe down",
         "After the build, the plate cools under argon before air comes in. With no percent sensor, the lid opens "
         "after a timed air purge. Sieve the powder in the glove bag or with a respirator, never blow it off with "
         "compressed air, and wipe the box down wet.",
         lst("After every build (maintenance plan, under the cap)",
             [("Cool under argon; log the HEPA's drop", am["G1"], ""),
              ("Recover and sieve the powder: glove bag, or a respirator and gloves", am["H1, X2"], "estimate"),
              ("Ground the containers; never clear powder with compressed air", "", ""),
              ("Wipe the box down wet; fines into a closed metal can", am["X2"], "estimate"),
              ("Log any stop in the downtime log", am["all"], "estimate")]),
         [F("Vent below", f"plate {OPEN_C:.0f} °C", OPEN_C_T), F("Lid opens", "after a timed air purge", "source"),
          F("Time", rng(*T_AFTER, "min"), "estimate"), F("PPE", "respirator, nitrile gloves"),
          F("Guards against", "G1, H1, X2", "source")], prs=[562])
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
    weekly = [("Window top face, door gasket, the module's rod seals", "15 min", "estimate"),
              ("Fiber route (no bend under 200 mm), cap; the chiller's water level", "10 min", "estimate"),
              ("Trace analyzer zeroed on dry argon; room monitor self-test", "10 min", "estimate"),
              ("Plot the HEPA's rise on the box gauge against builds", "5 min", "estimate"),
              ("Count the spares; reorder anything used", "5 min", "estimate"),
              ("If software changed: a fresh image of the Pi's card", "15 min", "source")]
    beat("Weekly, or every 10 builds",
         "Weekly, or every ten builds: inspect the window's top face, the door gasket, the module's rod seals, the "
         "fiber's route and the chiller's water level. Zero the analyzer, plot the filter's rise, count the "
         "spares, and if any software changed, image the Pi's card.",
         lst("Weekly, or every 10 builds", weekly),
         [F("Time", rng(*T_WEEKLY, "min"), "estimate"), F("Clean HEPA", "about 0.25 kPa", "source"),
          F("Card images", "to the lab's cloud storage, last two kept", "source"),
          F("No PC", "the Pi runs ftctl under the cap", "source")], prs=[510], min_s=7)
    beat("Monthly: laser power into the dump",
         "Monthly, fire the laser into the water-cooled dump at three settings and compare with the log. "
         "Lasers fade quietly: one Swiss center's gave 150 watts while showing 200. The audit now gives the pass "
         "mark: within 5 percent of the set curve.",
         v4(4, "Beam dump on its stand (L9, MK-31): laid out", "Beam dump on its stand (L9, MK-31): onto",
            caption="The water-cooled beam dump (v4)", max_s=9),
         [F("Settings", "3, against the log", "source"), F("Part", "water-cooled 1 kW beam dump, bought now", "source"),
          F("Pass", "within ±5 % of the set curve", "estimate"), F("At the plate", "about 0.87 of set", "model"),
          F("Time", "30 min", "estimate"), F("Guards against", "L1", "source")], prs=[561])
    beat("Monthly: focus ladder and scanner grid",
         "Then a focus ladder and a scanner grid on a bead-blasted plate, level or leaning away from the lens "
         "axis. Never toward it: a polished plate tilted 10° can return over 200 watts into the fiber.",
         rimg("desktop-lpbf/analysis/optics/back-reflection/img/tilted_ladder_plate.png",
              caption="Power into the fiber from a tilted ladder plate (back-reflection analysis)"),
         [F("Ladder", "50 W, 500 mm/s, 5 mm lines", "source"), F("Plate heights", "−1 to +1 mm", "source"),
          F("Polished, 10° toward axis", "217–225 W back", "model"), F("Melt pool, tilted sideways", "23 W back", "model"),
          F("Time", "30 min", "estimate"), F("Guards against", "O1, O3, L2", "source")])
    beat("Monthly: O₂, leaks, heater leads, module plugs",
         "Also monthly: bump-test the room oxygen monitor, hold the closed box at plus 10 millibar for ten minutes, "
         "and check the heater leads, the thermocouples and each module's plug. The bump-test kit waits under the "
         "cap, so borrow EHS's test gas.",
         lst("Monthly, the rest",
             [("Bump-test the room O₂ monitor (kit later: EHS's gas)", "10 min", "estimate"),
              ("Slow leak test: closed box at +10 mbar for 10 min", "15 min", "estimate"),
              ("Heater leads: strain relief; each thermocouple vs a reference", "15 min", "estimate"),
              ("Each module's plug: Powerpole contacts, ID resistor, TC plugs", "", "")]),
         [F("Monthly total", f"about {T_MONTHLY[0]} min", "estimate"), F("Sessions a year", "12 monthly + 2 six-monthly", "estimate"),
          F("Kit", "Macurco OX-FTK (S23), later", "source"), F("Guards against", "G3, X2, G4, P2", "source")],
         gap="Later under the cap: the room O₂ monitor's bump-test kit (S23); until then, EHS's test gas",
         prs=[562])
    beat("Every six months: the analyzer and the chiller",
         "Every six months, span-check the trace analyzer against a certified gas, and change the chiller's "
         "coolant and filter to its maker's schedule. Gas monitoring has now priced the span gas and a spare cell; "
         "both wait. At a year, the downtime log replaces the model's estimates.",
         lst("Every six months, and at a year",
             [("Trace analyzer: span check, 500 ppm O₂ in N₂ (G5b)", "6 months", "source"),
              ("Span gas and its regulator", f"{G5B[0]} + {G5B[1]}", "source"),
              ("Spare analyzer cell (G5c), when the span drifts", G5C, "source"),
              ("Chiller: coolant and filter, to TEYU's schedule", "6 months", "source"),
              ("Chiller refill: distilled water to the green band", TANK_L + " tank", "source"),
              ("Log → model-inputs.csv → rerun the model", "at a year", "source")]),
         [F("Span gas", "before the first span check", "source"), F("Time", "not given", "gap"),
          F("Guards against", "G3, C1", "source")], prs=[500, 517])
    beat("The filter change: when",
         f"The filter is changed by its pressure drop, not the calendar. No rated final drop is published, so gas "
         f"monitoring sets it from the box's relief: change at a rise of {CHG_D40} millibar on the Ø40 bed, "
         f"{CHG_T3} on the T3, or after {HEPA_BUILDS} builds the first time. It holds aluminum condensate that can "
         f"ignite in air.",
         v4(5, "Exhaust HEPA filter on its cradle: laid out", "Exhaust HEPA filter on its cradle: onto",
            caption="The exhaust HEPA filter on its cradle (v4)"),
         [F("Change, Ø40 bed", f"a rise of {CHG_D40} mbar", "model"), F("Warn, Ø40 bed", f"a rise of {WARN_D40} mbar", "model"),
          F("Change, T3 bed", f"a rise of {CHG_T3} mbar", "model"), F("First change", f"after {HEPA_BUILDS} builds at most", "estimate"),
          F("Element's own limit", f"a {SOLBERG} rise", "estimate"), F("Element", f"${ELEMENT}", "source")],
         prs=[505, 517])
    beat("The filter change: the procedure",
         f"The procedure is now drafted. Two trained people, the cylinder closed and tagged, the cabinet locked "
         f"out. Full-face respirators. The housing is opened in the argon-flushed glove bag, and the element goes "
         f"straight into about {OIL_L} liters of mineral oil, with everything bonded to ground. Never water.",
         rimg(f"{FT}/img/gas-vacuum/exploded-exhaust-ft-1.png",
              caption="The exhaust train: the element leaves through the housing's lid"),
         [F("People", "2, trained to level D", "source"), F("Time", f"{HEPA_TIME} once practiced", "estimate"),
          F("Into", f"about {OIL_L} L of mineral oil", "source"), F("PPE", "full-face respirators, FR coat"),
          F("Agreed with", "EHS and the waste contractor")],
         gap="A draft: no HEPA change after an aluminum build until EHS answers its questions (PR 505)", prs=[505])

    # ---------------------------------------------------------------------------------------------- the new parts
    sec("Servicing the new parts")
    beat("The screw drive: keep the plate level",
         f"Under the bench, one BYU-built screw drive moves all three modules, {STROKE} millimeters of stroke on two "
         f"rails. The audit flags the rails: ordinary class C rails could change the plate's tilt by {TILT_C} "
         f"micrometers over a 15 millimeter build. Check it with a dial indicator at four heights.",
         img("drive-section-top.png", caption="The tall Ø40 module and the screw drive, top of the stroke (PR 562)"),
         [F("Stroke", f"{STROKE} mm", "source"), F("Between hard stops", f"{HARD_STOPS} mm", "model"),
          F("Tilt change, class C rails", f"{TILT_C} µm over 15 mm", "source"),
          F("Pass", f"tilt change ≤ {TILT_PASS} µm", "estimate"), F("Check", "dial indicator at z 0, 5, 10, 15 mm", "source"),
          F("Homes", "up, to a switch at the top", "source")],
         gap=f"Not settled: whether the rails keep the plate's tilt within the pass mark (PR 561, risk {RISK_RANK['rails']})",
         prs=[561, 562])
    beat("Swapping a module, cold",
         f"Swaps happen cold, with the plate under {PLATE_COLD} degrees. Vacuum the bed, open the rod clamp, unplug "
         f"the module and take out the four port-plate screws. The tall module lifts out upward, {RISE} "
         f"millimeters. About {SWAP_MIN} minutes, then the purge.",
         img("drive-section-bottom.png", caption="The tall Ø40 module at the bottom of its stroke (PR 562)"),
         [F("Time", f"about {SWAP_MIN} min + the purge", "estimate"), F("Plate below", f"{PLATE_COLD} °C", "source"),
          F("Tall module lifts", f"{RISE} mm (clear to {RISE_CLEAR})", "model"),
          F("Port plates", "2 Ø6 dowels, 4 × M5", "source"), F("Vacuum", "NFPA 484, for metal dust", "source"),
          F("Then", "ID check, home, purge, flush")], prs=[562])
    beat("The module's seals: FKM, good to 200 °C",
         f"Where each module passes the box floor, FKM O-rings seal it. On the tall module the tube runs nearly as "
         f"hot as the well, so its seals reach {SEAL_RANGE.replace('-', ' to ')} degrees at a {SEAL_C} degree well. "
         f"ftctl refuses a hotter recipe for it. Inspect the seals at every swap.",
         img("module-seals.png", caption="Port plate T, the tube and the gland cap (PR 562's section)"),
         [F("Seal rating", f"FKM, {SEAL_C} °C", "source"), F("Tall module's seals", f"{SEAL_RANGE} °C", "model"),
          F("Hotter recipe", "MODULE_MISMATCH", "source"), F("Higher, later", "FFKM, not priced", "gap"),
          F("Spare seals", "none bought; the sets in the module lines")], prs=[562])
    beat("The tall module's tube runs hot",
         f"The tall module's tube is one piece with its 200 degree well top, so it sits at "
         f"{TUBE_C.replace('-', ' to ')} degrees along its length and draws {TUBE_W.replace('-', ' to ')} watts. "
         f"It gets four well-top heaters, a thermocouple for each zone and a guard under the box. Touch nothing "
         f"there until it has cooled.",
         rimg(f"{FT}/img/cad-ft-1-bed-d40.png", caption="FT-1's Ø40 bed in the box (CAD)"),
         [F("Tube", f"{TUBE_C} °C", "model"), F("Heat it draws", f"{TUBE_W} W", "model"),
          F("Well-top heaters", "4 × 50 W", "source"), F("Guard", "on the tube, under the box", "source"),
          F("Thermocouples", "one each zone", "source")], prs=[562])
    beat("The cross-flow nozzle and collector",
         "Each width has its own slot nozzle and collector. The T3's nozzle spreads its argon through thirty small "
         "holes and three fine screens, and the collector draws through a baffle, so condensate and fines can "
         "clog them. Look at both at every swap, and before the T3 builds. No procedure says how to clean them yet.",
         rimg(f"{FT}/analysis/out/cfd/cross_box_section.png",
              caption="The cross-flow over the Ø40 bed, nozzle to collector (CFD, analysis/out/cfd)"),
         [F("Ø40 nozzle", "27 L/min", "source"), F("T3 nozzle", "86 L/min, 120 × 4 mm slot", "source"),
          F("T3's distributor", "30 Ø1.5 holes, 3 × 100 mesh screens", "source"),
          F("Slot jet", "2.6–2.7 m/s over the build", "model"), F("Fume to the collector", "96–99 %", "model"),
          F("Lift onset, AlSi10Mg", LPM_LIFT, "estimate")],
         gap="Not written yet: when and how to clean the nozzle's screens and the collector's baffle",
         prs=[561, 562])
    beat("The chiller: fill, set, and its alarm",
         f"The chiller's own service is short. Keep its tank in the green band with distilled water. Set it to "
         f"constant temperature at {CHILLER_C:g} degrees, never the mode that follows the room. Its alarm contact "
         f"is wired in series with the head's flow switch, so any chiller alarm stops the laser. Until the laser "
         f"branch gets its own flow switch, time a bucket fill after any change: at least {FLOW_PASS.split()[0]} "
         f"liters a minute.",
         lst("The chiller (PR 500, install/chilled-water.md §0)",
             [("Fill: distilled water to the level gauge's green band", TANK_L + " tank", "source"),
              ("Mode: constant temperature, not intelligent", f"{CHILLER_C:g} °C", CHILLER_C_T),
              ("Bypass: the chiller's gauge at", f"{BYPASS_SET} bar", "model"),
              ("Laser branch: 30 s bucket fill after any change", f"≥ {FLOW_PASS}", "source"),
              ("Alarm contact + head flow switch, in series", "WATER_OK", "source"),
              ("Its own 120 V circuit: draws up to", CHILLER_A, "source"),
              ("Coolant and filter", "6 months", "source")]),
         [F("Chiller", "TEYU CW-6000DN", "source"), F("Fault", "COOLING_FAULT", "source"),
          F("Laser branch switch", "FS-150, later", "source"), F("Heat into the room", CH_HEAT, "source")],
         prs=[500, 510], min_s=9)
    beat("The laser's 208 V circuit and its breaker",
         f"The laser runs on its own 208 volt circuit, on a {BREAKER.split()[0]} amp two-pole breaker that Facilities "
         f"is adding, with a lockable disconnect by the machine. On 208 volts both of the laser's terminals are "
         f"live, so switch it off at that disconnect before opening anything. If the breaker trips, the laser "
         f"drops out and the supervisor stops on a laser fault: find out why before resetting it.",
         img("power-single-line-pr500.png", caption="FT-1's power, one line (PR 500's control/diagrams)"),
         [F("Breaker", BREAKER, "source"), F("Laser's current", LASER_A, "estimate"),
          F("Voltage at the laser", V_LASER, "model"), F("Lockout point", "the two-pole disconnect", "source"),
          F("Measure", "at commissioning: 208 V is 4 % over 200 V", "source")],
         gap="Open with Facilities: the circuit is requested, not yet installed (work order of Dec 17)", prs=[500])
    beat("The scan controller board: what fails",
         f"The scan controller board replaces the Windows PC's card. What can fail on it: the input fuse, a driver "
         f"or connector, or the Pico 2 itself. Its gate drops within {GATE_STOP.replace('-', ' to ')} after the scan "
         f"stream stops. The order buys {N_SC_BOARDS} boards, so {N_SC_BOARDS - 1} are spares, each a 10 minute swap.",
         rimg(f"{FT}/control/scan-controller/kicad/renders/hero-iso.png",
              caption="The scan controller board, rev A (KiCad render)"),
         [F("Boards bought", f"{N_SC_BOARDS} assembled (A30)", "source"), F("Swap", "10 min", "estimate"),
          F("Gate drop, stream stops", GATE_STOP, "model"), F("Gate drop, firmware hang", GATE_HANG, "model"),
          F("Hot-plugging the 24 V", f"{F1_HOTPLUG} of F1's melting I²t", "model"), F("On hardware", "nothing run yet", "gap")],
         prs=[510])
    beat("Reflashing the Pico 2",
         f"A new or corrupted board gets its firmware by hand: hold the BOOTSEL button, plug in the USB cable, and "
         f"copy the image over. A spare flashes in {FLASH_MIN} minutes. A fresh Pico refuses to arm until its limits "
         f"are written with the service jumper fitted.",
         rimg(f"{FT}/control/scan-controller/kicad/renders/top.png", caption="The board from above: the Pico 2 at "
              "the right (KiCad render)"),
         [F("Image", UF2, "source"), F("Flash", "BOOTSEL held, USB, copy", "source"),
          F("Chip watchdog", f"{WD_MS} ms", "source"), F("Host watchdog", f"{HOST_WD} ms", "source"),
          F("New board", "NAK LIMITS until the limits are written", "source")], prs=[556])
    beat("Falling back to the RTC4",
         f"If the board misses its January 12 bench gate, the used RTC4 card goes in a Windows PC: a borrowed one, "
         f"or a refurbished tower bought in {OPTIPLEX[1].replace('-', ' to ')} days. Test the card before its "
         f"return window closes. Keep that PC off automatic updates: a forced reboot kills a long build.",
         v4(3, "PC with the RTC4: SCANLAB RTC4 PCIe board", caption="The used RTC4 card (v4)"),
         [F("RTC4 card", f"bought now: $400 budgeted, {RTC4_ROW} listed", "source"), F("Return window closes", RTC4_WINDOW, "source"),
          F("PC", f"borrowed, or {OPTIPLEX[0]} in {OPTIPLEX[1]} days", "source"),
          F("Windows", "10: SCANLAB's RTC4 package lists 10, 8, 7", "source"),
          F("Forced reboot kills", f"a {REBOOT_KILLS} build", "source")], prs=[556, 561])
    beat("The piston's controller: the files disagree",
         f"The survey of custom boards puts the screw piston on a new piston and hopper board, whose watchdog stops "
         f"the pulses if the Pi goes quiet for {PHB_QUIET.replace(' s', ' seconds')}. The budget and ftctl's "
         f"recovery notes still drive it from a Teensy, reflashed from the Pi. Either way, keep a flashed spare.",
         rimg(f"{FT}/control/custom-pcbs/img/phb-block.png", caption="The piston and hopper board, block diagram "
              "(custom-pcbs)", full=True),
         gap="Files disagree: custom-pcbs' board (5 PCBs, 2 assembled), or the Teensy 4.1 (A11) budget-35k and PR 510 keep",
         prs=[510])
    beat("The used recoater: no encoder",
         f"The recoater is a used stage with no encoder, so a lost step isn't seen when it happens. Every "
         f"{RH_EVERY} layers the supervisor drives it to its Hall sensor and measures the drift. Its current is "
         f"capped, so a blade that meets a curled part slips instead of pushing.",
         v4(6, "Cord clamp (MK-08)", "Carriage bracket and arm", caption="The cord clamp and the carriage arm on the "
            "recoater stage (v4)"),
         [F("Stage", "used Zaber X-LSM150A, no encoder", "source"), F("Drift: warn", f"{RH_WARN:g} µm", RH_WARN_T),
          F("Drift: stop", f"{RH_STOP:g} µm", RH_STOP_T), F("Current cap", f"{RH_CUR:g} of its run current", RH_CUR_T),
          F("Top speed", f"{RH_V:g} mm/s", RH_V_T), F("Bought", "the last unit, 30-day returns", "source")],
         prs=[510])

    # ---------------------------------------------------------------------------------------------- spares
    sec("Spares under the cap")
    beat("Spares bought now",
         "Under the cap, few spares are bought. Two cover slides come with the window. The scan controller order "
         "brings four spare boards, and the used RTC4 card is the scan path's fallback. The rest of the plan's "
         "spares wait.",
         lst("Spares in the now list",
             [("Cover slides, with the window (L8b)", f"{SLIDES_NOW}", "source"),
              ("Scan controller boards beyond the one fitted (A30)", f"{N_SC_BOARDS - 1}", "source"),
              ("RTC4 card: the fallback scan path (L5b)", "$400", "source"),
              ("Piston and hopper board, if built: one spare", PHB_SPARE, "source"),
              ("Respirators: the lab's two full-face sets", "", ""),
              ("Everything else in the plan's spares list", "later", "source")]),
         [F("Plan's spares", "$6,000–12,000", "estimate"), F("Left under the cap", money(HEADROOM), "source"),
          F("Cheapest to bring forward", f"a second Pi card, {SD_COST}", "source")],
         prs=[505, 510, 562])

    def sp_rows(rs):
        out, tags = [], []
        for r in rs:
            name = re.sub(r"\s*\([^)]*\)", "", r[0].split(";")[0]).replace(", used", " (used)")
            out.append([name.replace(", tested on arrival", "")[:52], r[1], r[3], SP_CAP.get(sp_key(r[0]), "later")])
            tags.append("source" if "parts.csv" in r[4] else "estimate")
        return out, tags
    # 22 rows: the SSD for the PC's image isn't needed (recovery.md keeps the images in the cloud), and the Pi and
    # its HAT share a row, so the two tables keep to 10 rows each
    sp = [r for r in SPARES if not r[0].startswith("SSD")]
    pi = next(i for i, r in enumerate(sp) if r[0].startswith("Raspberry Pi 5"))
    hat = sp.pop(pi + 1)
    sp[pi] = ["Raspberry Pi 5 with SD card; an MCC HAT", f"{sp[pi][1]} + {hat[1]}", "",
              f"{sp[pi][3]} + {hat[3]}", sp[pi][4], sp[pi][5]]
    a_, at = sp_rows(sp[:10])
    b_, bt = sp_rows(sp[10:])
    beat("The plan's spares: what waits (1 of 2)",
         "The plan's spares, and where each stands. The optics and the laser wait: a spare window, lens, scan head "
         "and a second used laser. The card is the one exception, bought now as the fallback.",
         tbl("Spares (1 of 2): the maintenance plan, under the cap", ["Spare", "Qty", "Total", "Under the cap"], a_, at,
             full=True), min_s=11, prs=[510, 517, 562])
    beat("The plan's spares: what waits (2 of 2)",
         f"Then filters, the fan, an analyzer cell, seals, cord, made parts, heaters, a spare Pi and its card. None "
         f"is in the now list. The cheapest to bring forward is a second card for the Pi, at {SD_COST.strip('$')} "
         f"dollars.",
         tbl("Spares (2 of 2): the maintenance plan, under the cap", ["Spare", "Qty", "Total", "Under the cap"], b_, bt,
             full=True), min_s=11, prs=[510, 517, 562])

    # ---------------------------------------------------------------------------------------------- fault handling
    sec("When something fails")
    beat("When something fails: hardware first",
         "When something fails, the hard-wired chain acts first: the safety relay cuts the laser, the scan board "
         "drops its gate, the limit controller cuts the heaters, the room monitor shuts the argon. Then the "
         "supervisor either holds the build or ends it.",
         img("fault-flow.png"),
         [F("Fault codes", f"{len(CODES510)} (PR 510)", "source"), F("Relay outputs drop", "within 15 ms", "source"),
          F("Laser diodes off", "within 500 ms", "source"), F("Scan board's gate", GATE_STOP, "model"),
          F("Piston controller's watchdog", f"{SP_WD:g} s", SP_WD_T)], prs=[510])
    beat("What the supervisor logs, and where",
         f"Under the cap the Pi runs the supervisor itself. Events are written line by line, so they survive a "
         f"crash, and a state file is written after every layer. The build's folder sits on a writable part of the "
         f"Pi's card and goes to the cloud every {UPLOAD_MIN} minutes.",
         lst("The build log (PR 510, recovery.md §3.1)",
             [("Events as JSON lines while it runs: survive a crash", "", ""),
              ("/samples: plate, block, O₂, stages ...", f"{len(SAMPLE_FIELDS)} fields", "source"),
              ("/layers: one row per layer; held and redone layers marked", "", ""),
              ("/events: time, kind, fault code, text", "", ""),
              ("A state file after every layer, for a resume", "", ""),
              ("Copied to the lab's cloud storage every", f"{UPLOAD_MIN} min", "source")]),
         [F("File", "one HDF5 a build", "source"), F("Where", "/srv/ft1, a writable partition of the card", "source"),
          F("A 400-layer build", "about 4 MB", "model")], prs=[510])
    beat("Hold and resume, now written",
         f"v1 had every fault end the build. Open pull request 510 adds a hold: the beam off, the argon on, the "
         f"heaters on while the box stays under 1 percent oxygen, for up to {hold_h:.0f} hours. It ships turned off "
         f"until the first builds and a safety review.",
         img("hold-resume.png"),
         [F("Faults that may hold", f"{len(HOLD_CODES)}", "source"), F("Hold limit", f"{hold_h:.0f} h", HOLD_TO_T),
          F("Heaters on below", f"{HOLD_HEAT:,.0f} ppm O₂", HOLD_HEAT_T),
          F("Reset at the machine within", f"{HOLD_GATE / 60:.0f} min", HOLD_GATE_T),
          F("Default", "off (Hold.enabled False)", "source"), F("Paused 1–10 h", "AlSi10Mg kept its properties", "source")],
         prs=[510])
    beat("Resuming a held build",
         "To resume: fix the cause, run the resume command, then at the machine turn the key off and on and press "
         "safety reset. The supervisor purges, heats, re-homes hot, and asks for laser start by hand. It redoes the "
         "interrupted layer. Keep held builds out of fatigue tests.",
         lst("Resume, step by step (PR 510, README §14.1)",
             [("Clear the cause; read the fault in the log", "", ""),
              (RESUME_CMD, "", ""),
              ("At the machine: key off and on, then SAFETY RESET", f"{HOLD_GATE / 60:.0f} min", HOLD_GATE_T),
              ("ftctl purges, heats, re-homes both stages hot", "", ""),
              ("LASER START by hand when asked", "", ""),
              ("The interrupted layer is redone from its spread", "", ""),
              ("Mark the build: no fatigue tests unless the mark is machined", "", "")]),
         [F("A Pi restart", "resumes from the state file", "source"), F("Holds a layer", f"at most {HOLD_MAXL}", "source")],
         prs=[510], min_s=8)

    # ---------------------------------------------------------------------------------------------- ranking
    sec("The faults, ranked")
    rk = sorted(SHORT, key=lambda c: -days(c))
    beat("The faults, ranked by days down (1 of 2)",
         "FT-1's causes of downtime, ranked by working days down as the study modeled it; the white tick shows "
         "each with the changes. Design faults lead, then the window, operators, the laser and the scan head.",
         img("faults-ranked-1.png"),
         [F(f"{SHORT[c]}", dd(c), "model") for c in rk[:5]] + [F("Source", "out/downtime_by_cause.csv")], min_s=12)
    beat("The faults, ranked (2 of 2)",
         "Further down: the piston, cooling, interlocks, powder, heat, the recoater and power. Small alone; "
         "together, many small faults and the waiting after each keep a machine down.",
         img("faults-ranked-2.png"), [F(f"{SHORT[c]}", dd(c), "model") for c in rk[14:19]], min_s=10)
    unpl = sum(ev(c) for c in SHORT if c != "X3")
    unpl_c = sum(float(r["events_per_year"]) for (c, s_), r in dbc.items() if s_ == "commercial" and c != "X3")
    beat("How often each one happens",
         f"Counted by events, the most frequent stops are the cover slide, software, planned checks, the blade "
         f"and short feeds: about {unpl:.0f} unplanned stops in the first year, against {unpl_c:.0f} for a commercial "
         f"machine.",
         img("events.png"),
         [F("Unplanned stops, year one", f"{unpl:.0f} vs {unpl_c:.0f} commercial", "model"),
          F("Most frequent", f"{SHORT[max(SHORT, key=ev)]}")],
         min_s=10)
    beat("The study's own chart",
         "The study's own chart. On the commercial machine, most of the days down are spent waiting for a visit "
         "or for parts. FT-1 never waits for a maker's engineer, but as designed it waits longer for parts.",
         rimg("desktop-lpbf/reliability/img/downtime-by-cause.png",
              full=True), min_s=8)

    # ---------------------------------------------------------------------------------------------- the faults
    sec("1 · First-year design faults")
    beat("1 · First-year design faults",
         f"The largest single cause is an unbuilt design meeting reality: parts that don't fit or wear too "
         f"fast, wiring and software fixes. FT-1 now has more BYU-built parts than the study saw: the screw drive, "
         f"three modules, two boards. The model expects 3 to 10 such faults in year one, about {days('X4'):.0f} "
         f"working days.",
         img("fault-x4.png"),
         [F("How often", rate("X4"), "estimate"), F("Hands-on", f"{fixh('X4')} each", "estimate"),
          F("Remade parts", partsw("X4"), "estimate"), F("Days a year", dd("X4"), "model"),
          F("Share, with the changes", f"{days('X4', 'ours_changed') / SPLIT['ours_changed'][0] * 100:.0f} %", "model")])
    aud_rows = [["Argon: a three-bar T3 build", f"{CYL_T3} cylinders", "runs out mid-build", f"risk {RISK_RANK['argon']}"],
                ["Class 1: the interlocks as drawn", "PL c, not PL d", f"the LSO may refuse; relays {PL_D_RELAYS}",
                 f"risk {RISK_RANK['interlock']}"],
                ["Chiller pump near shut-off", f"{PUMP_BAR} bar", "over IPG's 3.5 bar", f"risk {RISK_RANK['chiller']}"],
                ["Screw piston's rails, class C", f"{TILT_C} µm tilt change", "plate tilts over a build",
                 f"risk {RISK_RANK['rails']}"],
                ["Soot on the cover slide", f"{LAS23} % of the beam", "focus shifts, slide cracks", "LAS-23"],
                ["The scan board on the bench", "not run yet", "RTC4 and a PC instead", "CTL-10"],
                ["The recoater's speed", f"{RH_V:g} vs 40 mm/s", "spread not as studied", "PW-16"]]
    beat("Risks that would show up as faults",
         "The assumptions audit ranks every load-bearing number by what a wrong one would cost. Seven of its risks "
         "would reach the operator as faults: argon running out mid-build, interlocks the laser safety officer may "
         "not accept, the chiller over the laser's limit, the plate tilting on its rails, a sooted slide, the scan "
         "board, and the slow recoater.",
         tbl(f"The assumptions audit (PR 561, {N_AUD} rows): risks that become faults",
             ["Assumption", "Value", "If wrong", "Rank or row"], aud_rows,
             ["model", "source", "source", "estimate", "estimate", "gap", "source"], full=True), prs=[561, 562], min_s=12)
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
         f"1.2 to 2.3 millimeters. The study watched the window ring's temperature; under the cap that thermocouple "
         f"waits, so the slide is inspected every build instead.",
         v4(4, "Window stack (MK-02): laid out", "Window stack (MK-02): onto", caption="The window stack (v4)",
            max_s=12),
         [F("Focus shift, sooted slide", "1.2–2.3 mm", "model"), F("Soot absorbs", f"{LAS23} % of the beam", "estimate"),
          F("Warn / stop", f"{WARN_C:.0f} / {FAULT_C:.0f} °C", WARN_T), F("Ring thermocouple", "MON6, later", "source"),
          F("Bimetal backstop", f"{STRAY_C:.0f} °C, bought now", STRAY_T), F("How often", rate("O1"), "estimate")],
         prs=[561])
    beat("Window fouling: diagnose and fix",
         "Hold the slide to a light after each build. If the parts change, burn a focus ladder before the next "
         "build. The fix is a fresh slide, in minutes; burned-in spots never clean off. With two slides on hand, "
         "order more before the second is in.",
         img("fault-window.png"),
         [F("Fix", f"{fixh('O1', 'ours_changed')}", "estimate"), F("Days a year", dd("O1"), "model"),
          F("Worth", gain("O1"), "model"), F("Builds saved", f"{saved('O1'):.1f} per 250 running days", "model"),
          F("Slides on hand", f"{SLIDES_NOW}", "source")])
    beat("A cracked window or a damaged lens",
         "A sooted slide under a parked beam can crack, and spatter can fuse to glass. There's no spare window or "
         "lens under the cap, so damage means days to weeks of waiting.",
         rimg(f"{FT}/img/lo-lens.png", caption="The f-theta lens (laser optics CAD)"),
         [F("Window", "Ø100 × 5 mm, $905", "source"), F("Used lens", "up to $540", "source"),
          F("Hands-on", fixh("O2"), "estimate"), F("Parts wait, as designed", partsw("O2"), "estimate"),
          F("Days a year", dd("O2"), "model"), F("Worth", gain("O2"), "model")])
    beat("Window: restart safely",
         "To restart: seat the glass, close and purge with the decay check, then burn a 50 watt focus ladder on a "
         "bead-blasted plate.",
         lst("Restart after a window fault",
             [("Seat the slide or window; retaining flange even", "", ""),
              ("Lid closed; pressure-decay check; purge", f"< {O2_START:,.0f} ppm", O2_START_T),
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
         "source. Check its 208 volt supply too: under 200 volts, ask the maker before running at full power.",
         lst("Diagnosing the laser",
             [("Status word and error code, logged with the fault", "STA, RMEC", "source"),
              ("Hours and firmware over RS-232", "RET, RFV", "source"),
              ("Serial link", "57,600 baud", "source"),
              ("Power into the dump at 3 settings vs the log", "±5 %", "estimate"),
              ("The chiller's gauge; the laser's inlet sits lower", f"≤ {IPG_BAR.split('-')[1]} bar", "source"),
              ("Voltage at the receptacle, loaded", "≥ 200 V", "source"),
              ("Clean the slide and window first; check the fiber route", "", "")]),
         [F("Hands-on", fixh("L1"), "estimate"), F("Who", "us; IPG for a repair")], prs=[500, 561])
    beat("The laser: fix, and what it costs",
         "There's no repair in the lab. As designed, a replacement takes 10 to 60 working days to find, ship "
         "and test. With a tested second laser on the shelf, it's a swap, but under the cap there's none.",
         img("fault-laser.png"),
         [F("Wait, as designed", partsw("L1"), "estimate"), F("Spare laser", money(causes['L1']['change_cost_lo'], causes['L1']['change_cost_hi']), "source"),
          F("Swap, with a spare", fixh("L1", "ours_changed"), "estimate"), F("Worth", gain("L1"), "model"),
          F("Under the cap", "no spare laser", "source")], prs=[562])
    beat("Back reflection into the fiber",
         "Light reflected back up the fiber can burn the collimator. The head sits 30 millimeters off center, "
         "so a level plate's reflection misses. The supervisor polls the laser's back-reflection bit five "
         "times a second.",
         v4(3, "Collimator", None, caption="The collimator on the process fiber (v4)", lead=0.5),
         [F("Head offset", "30 mm", "source"), F("On axis it could return", "up to 342 W", "model"),
          F("Polled", "5 Hz while scanning", "source"), F("Fault", "BACK_REFLECTION: never held", "source"),
          F("Days a year", dd("L2"), "model")], prs=[510])
    beat("After a back-reflection stop",
         "After a back-reflection stop, inspect the plate and the layer before anything else, then the fiber "
         "and the collimator. Restart with 50 watt lines. Whether this laser trips on back reflection, and at what "
         "level, is still a question for its maker.",
         rimg(f"{FT}/img/lo-collimator.png", caption="The collimator (laser optics CAD)"),
         [F("Plate", "bead-blasted, level or leaning away"), F("Fiber bend", "≥ 200 mm moving, 100 mm static", "source"),
          F("First lines", "50 W, watching the bit", "source"), F("Worst non-flat return", "4.4–4.65 W into the core", "model"),
          F("Ask IPG", "the trip level, by serial number")],
         gap="Open with IPG: the back-reflection trip level of this unit (PR 561, LAS-18 and LAS-19)", prs=[561])

    sec("4 · The scan head and its controller")
    beat("4 · The scan head and its controller",
         "The scan head is a used 2003 unit. It's driven now by the scan controller board, not a card in a PC. "
         "Galvos drift as they warm; hard failures are a galvo, its board, the supplies, the controller or the "
         "cable.",
         v4(3, "hurrySCAN 25 (SN 28805", "hurrySCAN turret's lens cell", caption="The used scan head (v4)"),
         [F("Head", "used SCANLAB hurrySCAN 25, 2003", "source"), F("Driven by", "the Pico 2 scan board", "source"),
          F("How often", rate("O3"), "estimate"), F("Faults", "SCANNER_FAULT, RTC_ERROR", "source"),
          F("Drift seen elsewhere", "53–68 µm in a build", "source")], prs=[556])
    beat("Scan head: diagnose and fix",
         "Read the head's status through the board, check its 15 volt supplies on a current-limited bench "
         "supply, then try the spare cable. As designed, a failed head waits 5 to 30 days for a used one, and the "
         "cap buys no spare head.",
         img("fault-scanhead.png"),
         [F("Recalibration", "4–16 h", "estimate"), F("Wait, as designed", partsw("O3"), "estimate"),
          F("Spare head, card, cable", cost("O3"), "estimate"), F("Days a year", dd("O3"), "model"),
          F("Worth", gain("O3"), "model")])
    beat("The scan board's own faults",
         f"The board reports its own faults: the host went quiet for {HOST_WD} milliseconds, the interlock opened, "
         f"the frame stream ran dry, or the chip's watchdog fired. Each drops the gate. A latched fault clears only "
         f"once its cause is gone, and then the board must be armed again.",
         rimg(f"{FT}/control/scan-controller/kicad/renders/block-permit.png",
              caption="The board's permit block: the latch a person resets (KiCad render)"),
         [F("Fault codes", f"{len(SC_FAULTS)}", "source"), F("For example", ", ".join(SC_FAULTS[:3]), "source"),
          F("Host watchdog", f"{HOST_WD} ms", "source"), F("Chip watchdog", f"{WD_MS} ms", "source"),
          F("On a stop", "gate off, power 0, galvos hold", "source"), F("Latched", "RESET_FAULT, then ARM", "source")],
         prs=[556])
    beat("Scan head: restart",
         "After a swap, load the correction, check the guide laser on the target, burn a grid on a witness "
         "plate, and correct it before any build. The Pico 2 controller that the first cut lacked is now written, "
         "but it hasn't run on hardware.",
         rimg(f"{FT}/control/scan-controller/kicad/renders/block-head.png",
              caption="The board's head block: RS-422 drivers to the XY2-100 port (KiCad render)"),
         [F("Head status", "power OK, temperature OK"), F("Then", "correction, guide laser, grid"),
          F("Monthly", "grid on a witness plate"), F("Firmware tests", "simulated only", "source")],
         gap="Not run on hardware yet: the Pico 2 XY2-100 controller (PR 556); the Jan 12 bench gate decides",
         prs=[556])

    sec("5 · Gas: leaks, sensors, argon")
    beat("5 · Gas: O₂ climbs during a build",
         f"Rising oxygen means a leak, a sensor reading wrong, or argon running out. Over {O2_TRIP:,.0f} parts "
         f"per million while scanning, the supervisor aborts the layer, with the argon still flowing; with the hold "
         f"turned on, it holds instead.",
         img("fault-gas.png"),
         [F("Abort while scanning", f"> {O2_TRIP:,.0f} ppm", O2_TRIP_T), F("Hold before a layer", f"up to {O2_HOLD:.0f} s", O2_HOLD_T),
          F("Faults", "O2_HIGH, O2_TIMEOUT: may hold", "source"), F("Leaks (G4)", dd("G4"), "model"),
          F("Sensing (G3)", dd("G3"), "model"), F("Argon (G5)", dd("G5"), "model")], prs=[510])
    beat("Leaks: find them with the pressure decay",
         "The box runs slightly above the room, so gaps leak outward. Watch the pressure decay, swap the door "
         "gasket first, then check the module's port seals and the fittings. The door lifts above 22 millibar.",
         v4(4, "Poured-in-place door gasket", None, caption="The door gasket (v4)", lead=0.5),
         [F("Box pressure", "+5–10 mbar", "source"), F("Door lifts above", "+22 mbar", "model"),
          F("Leak hunt", fixh("G4"), "estimate"), F("How often", rate("G4"), "estimate"),
          F("Spares", "gasket, O-rings: $50–150", "estimate")], prs=[517])
    beat("O₂ sensing: one trace cell",
         "The used trace analyzer's cell is of unknown age, and cells drift. Under the cap there's no percent sensor "
         "to cross-check it, so zero it on dry argon weekly. A cell that never reads 2,000 parts per million in the "
         "purge isn't seeing the box.",
         v4(5, "Unpack: eBay: O2 analyzer", None, caption="The used trace O₂ analyzer arrives (v4)", lead=0.3),
         [F("Analyzer", "used Alpha Omega Series 3000", "source"), F("Spare cell", f"{G5C}, later (G5c)", "source"),
          F("Percent sensor", "G6, later", "source"), F("A dead cell", "stops builds for days", "source"),
          F("Fix", fixh("G3", "ours_changed"), "estimate"), F("Worth", gain("G3"), "model")], prs=[517, 562])
    beat("Argon runs out mid-build",
         f"FT-1's one cylinder holds about {USABLE:g} usable cubic meters. A shallow build fits easily. A three-bar "
         f"T3 build doesn't, even at low flow, so the T3 builds one bar at a time. If a cylinder must change "
         f"mid-build, the operator holds the build between layers.",
         img("argon-per-build.png"),
         [F("Cylinders", "one, FT-1's own", "source"), F("T3, three bars", f"{CYL_T3} cylinders", "model"),
          F("T3, one bar", f"{CYL_T3_1} cylinders", "model"), F("Tall Ø40, low flow", f"{CYL_TALL_LOW} cylinder", "model"),
          F("Mid-build change", "OPERATOR_HOLD", "source"), F("How often, as designed", rate("G5"), "estimate")],
         gap="Not bought under the cap: a cylinder transducer or a changeover; a second cylinder needs EHS's OK",
         prs=[505, 510, 561, 562])
    beat("Gas: restart safely",
         f"To restart after a gas fault: close the lid, run the decay check, and purge to under {O2_START:,.0f} "
         f"parts per million. After a room alarm, nobody goes back in until every sensor has read at least "
         f"{REENTRY_PCT} percent for {REENTRY_MIN} minutes.",
         lst("Restart after a gas fault",
             [("Room O₂: re-entry only at or above", f"{REENTRY_PCT} % for {REENTRY_MIN} min", "source"),
              ("Room alarm below", f"{ROOM:.1f} %", ROOM_T),
              ("Lid closed; pressure decay at +10 mbar for 60 s", "", ""),
              ("Purge; the trace cell opens on time", f"{TRACE_OPEN} s", "source"),
              ("Box O₂ under", f"{O2_START:,.0f} ppm", O2_START_T)]),
         [F("Room alarm", "closes the argon in hardware", "source"), F("Re-entry", "EHS's call (EHS-O6)", "source")],
         prs=[505, 562])

    sec("6 · The Pi, the boards and the software")
    beat("6 · The Pi, the boards and the software",
         "Under the cap there's no PC: the Raspberry Pi runs the supervisor, with the scan board and the piston's "
         "controller on USB. A crash, a lost link or a worn SD card stops the build: 10 to 40 times in year one, in "
         "the study's model.",
         rimg(f"{FT}/control/scan-controller/enclosure/img/enclosure-inside.png",
              caption="The scan controller board in its die-cast box (enclosure CAD)"),
         [F("How often", rate("S1"), "estimate"), F("Faults", "IO_LINK_LOST, RTC_ERROR, INTERNAL_ERROR", "source"),
          F("Pi link lost after", "2 s", "source"), F("Days a year", dd("S1"), "model"),
          F("Computers", "Pi 5, Pico 2, the piston's controller", "source")], prs=[510])
    beat("Software stops: diagnose and fix",
         "Start from the event log, which survives a crash. If the node stopped, its service restarts. If the Pi "
         "won't boot, swap in the spare card, then the spare Pi. The recovery procedure now exists: card images, "
         "a read-only root, the spares. The spares themselves wait.",
         img("fault-software.png"),
         [F("Spare card", f"5 min swap, {SD_COST}, later", "source"), F("Spare Pi", f"{PI_SWAP}, {PI_COST}, later", "source"),
          F("Images", "after any software change", "source"), F("Hands-on", fixh("S1"), "estimate"),
          F("Worth", gain("S1"), "model")],
         gap="Later under the cap: the spare SD card and the spare Pi (recovery.md, PR 510)", prs=[510])
    beat("Software: restart",
         "After a software stop, restart the Pi and check its data partition is mounted. If the build was inside "
         "the hold limits, the resume command takes it up from its state file. If the card died, end the build: "
         "the spare card's state is older than the build.",
         lst("Restart after a software stop (recovery.md §6)",
             [("Read the fault and the last events in the build's log", "", ""),
              ("Node down: its service restarts; else power-cycle the Pi", "", ""),
              ("Won't boot: the spare card, then the spare Pi", "", ""),
              ("Check the data partition is mounted", "", ""),
              ("Inside the hold limits: resume from the state file", f"{hold_h:.0f} h", HOLD_TO_T),
              ("Card died: end the build; don't resume from the cloud copy", "", ""),
              ("The piston's controller: replug, else reflash from the Pi", "", "")]),
         [F("Licenses, IT (S2)", dd("S2"), "model"), F("Builds saved, control changes", f"{saved('S1'):.1f} per 250 d", "model")],
         prs=[510], min_s=8)

    sec("7 · The filter")
    beat("7 · The filter clogs",
         f"As the filter loads, the flow over the bed falls, the plume lingers, and porosity rises. Under the cap "
         f"no gauge reads the filter alone, so read the box's own rise at the build's flow, and change at a rise of "
         f"{CHG_D40} millibar on the Ø40 bed.",
         img("fault-filter.png"),
         [F("Changes, as designed", rate("G1"), "estimate"), F("Days a year", dd("G1"), "model"),
          F("Gauge (G4b)", f"${G4B_PRICE}, later", "source"), F("Change at a rise of", f"{CHG_D40} mbar (Ø40)", "model"),
          F("Worth", gain("G1"), "model")],
         gap="Not bought under the cap: a pressure-drop gauge across the HEPA (G4b, PR 517)", prs=[505, 517])
    beat("The filter: fix and restart",
         "Change the element by the procedure, with the box idle and the line bled. Restart with a purge and the "
         "decay check, and log the new element's reading to plan the next change.",
         lst("Change and restart (PR 505, P-08a)",
             [("Box idle; cylinder closed and tagged; line bled; cabinet locked out", "", ""),
              ("Two people at level D; full-face respirators; bonded to ground", "2", "source"),
              ("Opened in the glove bag; the element straight into mineral oil", f"{OIL_L} L", "source"),
              ("New element; log its clean reading and the box's p₀", "", ""),
              ("Purge from air, with the decay check", "", "")]),
         [F("Change", HEPA_TIME, "estimate"), F("Element", f"${ELEMENT}", "source"),
          F("Never", "water on the element")], prs=[505, 517])

    sec("8 · People and lockouts")
    beat("8 · No trained operator free",
         "When the one or two people who know the machine are away, it waits: about 7 days in year one. The "
         "fix costs no cash: train three operators, and keep the written procedures where they work.",
         img("fault-people.png"),
         [F("Days a year (X1)", dd("X1"), "model"), F("Training", "20–40 person-hours", "estimate"),
          F("Worth", gain("X1"), "model"), F("Two-person job", "the filter change", "source")], prs=[505])
    beat("After an incident: the plan",
         "A fire, an oxygen alarm or a laser incident shuts the machine for weeks while EHS investigates. The "
         "incident plan is now drafted: what to do first for each, whom to call by role, and a restart only with "
         "EHS's written OK.",
         lst("The incident plan (PR 505, P-08c)",
             [("Fire in the box: E-stop, lid shut; never water, CO₂, foam or air", "", ""),
              ("Metal fire outside: Class D agent or sand, by a trained person", "", ""),
              ("Room O₂ alarm: leave; re-entry at", f"{REENTRY_PCT} % for {REENTRY_MIN} min", "source"),
              ("Laser exposure: E-stop, key off, seen the same hour", "", ""),
              ("Chiller leak: E-stop, keep the water off the powder", "", ""),
              ("Restart only with EHS's written OK", "", ""),
              ("Lockout days a year, as designed / with the plan", f"{d1('X2')} / {d1('X2', 'ours_changed')}", "model")]),
         [F("How often", rate("X2"), "estimate"), F("Calls", "by role only"),
          F("Drills", "once a year", "estimate")],
         gap="Drafts awaiting EHS: the incident plan and the dust hazard analysis (PR 505)", prs=[505])

    sec("9 · The piston and the modules")
    beat("9 · The piston binds",
         f"Each plate rides in a heated well with a 0.1 millimeter gap and a rope wiper. Fines get past the wiper "
         f"until the drive stalls. The screw piston's scale sees the drag first: a lag over {SP_STOP:g} micrometers "
         f"stops the build, or holds it.",
         img("drive-section-top.png", caption="The screw drive and the tall module's rod clamp (PR 562)"),
         [F("Gap", "0.1 mm radial", "source"), F("Scale lag: stop", f"{SP_STOP:g} µm", SP_STOP_T),
          F("Driver alarm", "STAGE_FAULT", "source"), F("How often", rate("P1"), "estimate"),
          F("Days a year", dd("P1"), "model"), F("Lost build", kills("P1"), "estimate")], prs=[510, 562])
    beat("The piston: diagnose and fix",
         "Read the scale's lag over the build, then cool the bed, vacuum the gap, and check the wiper and the "
         "module's seals. Repeat the hot piston test: ten strokes at 200 degrees, then strokes at less and less "
         "motor current until it stalls.",
         img("fault-piston.png"),
         [F("Cleaning", fixh("P1"), "estimate"), F("Hot test", "10 strokes at 200 °C", "source"),
          F("Drive's thrust", f"{SP_THRUST:g} N, usable", "model"), F("Margin in simulation", "4× on 100 N", "model"),
          F("Spare plate + well block", cost("P1"), "estimate")], prs=[510])
    beat("The piston: restart",
         "Plug the module back in and let the supervisor read its ID. The screw drive homes up to its top switch "
         "after the recoater is clear; home it hot, so its zero is at working temperature. A stall usually scraps "
         "the build.",
         img("drive-below.png", caption=f"The drive from below: the motor hangs under the bench's {OPENING} opening (PR 562)"),
         [F("ID check", "MODULE_MISMATCH", "source"), F("Homes", "up, after the recoater", "source"),
          F("Hot test", "10 strokes", "source"), F("A stall scraps the build", kills("P1"), "estimate"),
          F("Builds saved, change", f"{saved('P1'):.1f} per 250 d", "model")], prs=[510, 562])

    sec("10 · Cooling: the chiller")
    beat("10 · The chiller stops, or pushes too hard",
         f"The laser and the scan head are water-cooled, now from a chiller beside the machine, not the building's "
         f"water. If it stops, the laser stops: safe, but the build is lost or held. If its pump pushes past "
         f"{IPG_BAR.split('-')[1]} bar, it can harm the used laser, which is why the bypass is there.",
         img("chiller-pressure.png"),
         [F("Chiller", "TEYU CW-6000DN", "source"), F("Heat into the room", CH_HEAT, "source"),
          F("Fault", "COOLING_FAULT: may hold", "source"), F("Ride-through", "not computed for the chiller", "gap"),
          F("Days a year, as studied", dd("C1"), "model")], prs=[500, 510, 561])
    beat("Cooling: diagnose and fix",
         "The supervisor sees one input for the whole cooling string: the head's flow switch and the chiller's "
         "alarm contact in series. So check each by hand: the chiller's display and its alarm, its water level and "
         "filter, the head's flow. A failed chiller has no spare under the cap.",
         img("fault-cooling.png"),
         [F("Top-up or cleaning", "0.5–2 h", "estimate"), F("Chiller swap", "0.5–2 d", "estimate"),
          F("Laser's flow, bucket test", f"≥ {FLOW_PASS}", "source"), F("Chiller bought now", money(CHILLER_PRICE), "source"),
          F("Worth", gain("C1"), "model")],
         gap="Not studied yet: the chiller in place of building water; the study's cooling rates are for the loop",
         prs=[500])
    beat("Cooling: restart",
         "Restart with the chiller at its set point and flowing. The dew-point check at arming is now written, but "
         "its room sensor came with the water loop, so under the cap it waits: read a hygrometer before arming.",
         lst("Restart after a cooling fault",
             [("Chiller at its set point and flowing", f"{CHILLER_C:g} °C", CHILLER_C_T),
              ("Every contact in the string closed; safety relay reset", "", ""),
              ("Dew point at least this far below the supply", f"{DEW:g} K", DEW_T),
              ("A held build resumes; otherwise a new build", "", "")]),
         [F("Builds saved, change", f"{saved('C1'):.1f} per 250 d", "model"), F("Fault", "DEW_POINT (PR 510)", "source"),
          F("Hygrometer", "$15", "estimate")],
         gap="Later under the cap: the room's dew-point sensor, so DEW_POINT can't trip yet", prs=[510, 561])

    sec("11 · Interlock trips")
    beat("11 · An interlock trips mid-build",
         "Any open contact, the E-stop, the lid, the beam tube, the key or a temperature switch, cuts the "
         "laser in hardware, and the supervisor stops or holds. With new wiring and a sprung lid, expect 3 to 15 "
         "trips in year one.",
         v4(4, "Lid interlock: Omron D4NS-2CF", "Beam-tube interlock switch", caption="The lid switch, its key and the "
            "beam-tube switch (v4)"),
         [F("How often", rate("L3"), "estimate"), F("Fault", "INTERLOCK_OPEN: may hold", "source"),
          F("Switch life", "B10d 2,000,000 cycles", "source"), F("Days a year", dd("L3"), "model")], prs=[510])
    beat("Interlocks: find the open contact",
         "With the input module, the fault names the open contact: for example, the beam tube is off. Under the cap "
         "that module waits, so check each contact by hand with the laser off. An opened temperature switch means "
         "something got hot: look for a stray beam first.",
         img("fault-interlock.png"),
         [F("With the module", f"“{CONTACT_EX}”", "source"), F("Thermal switches", f"4, open at {STRAY_C:.0f} °C", STRAY_T),
          F("Diagnosis", fixh("L3"), "estimate"), F("Spare switch + relay", cost("L3"), "estimate"),
          F("Worth", gain("L3"), "model")],
         gap="Later under the cap: the input module (io-list P-10) that names the open contact", prs=[510])
    beat("Interlocks: restart safely",
         "Close the contact, reset the safety relay, and start the laser's supply. Then run the proof test: "
         "open each device alone and check that the chain opens. It's the only way to find a stuck contact.",
         v4(4, "Lid interlock key", None, caption="The lid's key on its bracket (v4)", lead=0.3),
         [F("Then", "SAFETY RESET, LASER START"), F("Proof test", "each device opened alone"),
          F("Outputs drop", "within 15 ms", "source"), F("Builds saved, change", f"{saved('L3'):.1f} per 250 d", "model")],
         prs=[505])

    sec("12 · Powder and the feed")
    beat("12 · Short feeds and bridging",
         "The hopper feeds through a 1.5 millimeter slit. Too little powder leaves bare patches; a damp lot "
         "bridges and stops feeding. Expect 5 to 25 short feeds in year one, half of them losing the build.",
         v4(6, "Ø40 hopper and blade (MK-08, M3): laid out", "Vibration motor, QFF-1", caption="The hopper and its "
            "vibration motor (v4)"),
         [F("Slit", "1.5 mm", "source"), F("How often", rate("H2"), "estimate"), F("Fix", fixh("H2"), "estimate"),
          F("Lost build", kills("H2"), "estimate"), F("Days a year", dd("H2"), "model")])
    beat("The feed: diagnose and fix",
         "With no layer camera, look at each test layer through the door. Weigh a few doses against the lot's "
         "calibration, re-dry a damp lot, and fit the backup shutter if a lot runs free. The spread check is "
         "written, waiting for the camera.",
         img("fault-feed.png"),
         [F("Calibration", "3 doses × 6 pulses", "source"), F("Spread check", f"bumps > {BUMP:g} mm², bare > {BARE:g} mm²", BUMP_T),
          F("Camera", "MON1, later", "source"), F("Spare hopper", cost("H2"), "source"), F("Worth", gain("H2"), "model")],
         gap="Later under the cap: the layer camera (MON1), so the spread is judged by eye", prs=[510, 562])
    beat("Powder handling",
         "Sieves blind and tear, and damp powder brings hydrogen. Keep two or three dried, sealed lots ready, "
         "log the humidity, and handle powder in the glove bag or with a respirator. A spill has its own procedure.",
         lst("Powder handling (H1)",
             [("Two or three dried, sealed lots ready", "", ""),
              ("Room humidity and each lot's time in air logged", "", ""),
              ("An argon-flushed glove bag, single use (P1)", "", ""),
              ("Spare sieve screen", "$50–150", "estimate"),
              ("A spill: P-07b, wet wipe and a metal-dust vacuum, no sweeping", "", ""),
              ("Particles when an overflow door opened", "849,000 /cm³", "source")]),
         [F("How often", rate("H1"), "estimate"), F("Days a year", dd("H1"), "model"), F("Worth", gain("H1"), "model")],
         prs=[505])

    sec("13 · Heat")
    beat("13 · A heater or thermocouple fails",
         f"The heaters run at {SET_C:.0f} degrees, and their leads run down a moving rod to each module's plug. A "
         f"broken thermocouple reads open and the heaters drop; a dead heater shows as a plate that never gets hot.",
         v4(5, "Heater plate Ø39.8", "Plate thermocouple, 1/16", caption="The plate, its heaters and its "
            "thermocouple (v4)"),
         [F("Set point", f"{SET_C:.0f} °C", SET_T), F("Soft / hard limit", f"{SOFT_C:.0f} / {LIMIT_C:.0f} °C", SOFT_T),
          F("Heat-up timeout", f"{HEAT_TO / 60:.0f} min", HEAT_TO_T), F("Faults", "TC_OPEN, HEAT_TIMEOUT", "source"),
          F("How often", rate("P2"), "estimate")], prs=[562])
    beat("Heat: diagnose, fix, restart",
         f"Check each cartridge and thermocouple for continuity, power off, and check the module's plug. If the "
         f"{LIMIT_C:.0f} degree limit tripped, it latches: find out why before resetting it. Then heat and hold "
         f"{SET_C:.0f} for a minute.",
         img("fault-heat.png"),
         [F("Swap", fixh("P2"), "estimate"), F("Cartridge", "24 V 50 W, $20–30", "source"),
          F("Thermocouple", "type K, $15–30", "estimate"), F("Ready", f"±{BAND_K:.0f} K for 60 s", BAND_T),
          F("Days a year", dd("P2"), "model")], prs=[562])

    sec("14 · The recoater and its blade")
    beat("14 · Streaks, a crash, lost steps",
         "A nicked cord streaks every later layer. A part that curls up gets hit by the blade: a crash. On the "
         "used stage, a hit slips steps instead of bending the carriage, and the next re-home finds them.",
         v4(6, "Silicone-cord blade", "Cord clamp (MK-08)", caption="The cord and its clamp (v4)"),
         [F("Blade wear (R1)", rate("R1"), "estimate"), F("Crash (R2)", rate("R2"), "estimate"),
          F("Drive damage (R3)", rate("R3"), "estimate"), F("Faults", "STROKE_LOAD, STAGE_FAULT", "source")],
         prs=[510])
    beat("The recoater: diagnose and fix",
         f"Streaks show by eye through the door; swap the cord with a 1.3 millimeter hex key. After a crash or a "
         f"drift over {RH_STOP:g} micrometers, find the curled part and check the clamp and arm. The used stage was "
         f"the last unit; the new stage with an encoder is {say_money(XLSM_NEW)}.",
         img("fault-recoater.png"),
         [F("Cord swap", fixh("R1", "ours_changed"), "estimate"), F("Tool", "1.3 mm hex key", "source"),
          F("Drift: stop", f"{RH_STOP:g} µm", RH_STOP_T), F("New stage, with encoder", money(XLSM_NEW), "source"),
          F("Breakaway mount, cover", cost("R3"), "estimate")],
         gap="Not designed yet: the breakaway blade mount and the cover over the stage", prs=[510, 562])
    beat("The recoater: restart",
         "Re-home on the Hall sensor, run a dry stroke, and spread one layer while watching through the door. A "
         "crash usually scraps the build: what curled once will curl again.",
         lst("Restart after a recoater fault",
             [("Debris cleared; cord, clamp and arm checked", "", ""),
              ("Re-home on the Hall sensor; one dry stroke", "", ""),
              ("Spread one layer and look through the door", "", ""),
              ("A crash scraps the build", kills("R2"), "estimate")]),
         [F("Builds saved, R2 change", f"{saved('R2'):.1f} per 250 d", "model"), F("Days a year, R1 + R2 + R3",
          f"{d1('R1')} + {d1('R2')} + {d1('R3')} d", "model"),
          F("With the changes", f"{d1('R1', 'ours_changed')} + {d1('R2', 'ours_changed')} + {d1('R3', 'ours_changed')} d",
            "model")], prs=[510])

    sec("15 · The box fan and the room")
    beat("15 · The box fan, and the room",
         f"The box fan keeps the stages cool. The study's box-air probe waits under the cap, so the hold at "
         f"{AIR_HOLD:.0f} degrees and the stop at {AIR_FAULT:.0f} have no sensor yet. A spare fan swaps in under an "
         f"hour. The chiller now puts about 2 kilowatts into the room; log its temperature and humidity.",
         v4(6, "Box fan (E7): laid out", "Box fan (E7): onto", caption="The box fan (v4)"),
         [F("Hold / stop", f"{AIR_HOLD:.0f} / {AIR_FAULT:.0f} °C", AIR_FAULT_T), F("Box-air probe", "MON6, later", "source"),
          F("Spare fan", cost("G2"), "source"), F("Chiller's heat", CH_HEAT, "source"),
          F("Fan (G2)", dd("G2"), "model"), F("Room (F2)", dd("F2"), "model")], prs=[562])

    sec("16 · Power loss mid-build")
    beat("16 · The power goes out mid-build",
         "On a power cut, everything fails safe: the argon valves close, the heaters drop, the laser loses "
         "power. Under the cap the Pi has no UPS, so the supervisor goes down too, but its state file lets the "
         "build be taken up if the hold limits allow.",
         img("fault-power.png"),
         [F("How often", rate("F1"), "estimate"), F("Lost build, as designed", kills("F1"), "estimate"),
          F("Unpowered", "valves closed, heaters off", "source"), F("Days a year", dd("F1"), "model"),
          F("UPS", "NUT set up in PR 510; the UPS later", "source")], prs=[510])
    beat("After a power cut",
         "When power returns, nothing restarts on its own: the safety relay and the laser need resetting by "
         "hand, and the chiller's circuit and the laser's 208 volt breaker should both be checked. Check the room "
         "oxygen monitor, bring the Pi up, check its data partition, then purge again.",
         lst("When the power comes back",
             [("Room O₂ monitor reads normal", "", ""),
              ("Breakers: the laser's 208 V two-pole, the chiller's 120 V", "", ""),
              ("Pi up; data partition mounted; the log read", "", ""),
              ("Resume from the state file, inside the hold limits", f"{hold_h:.0f} h", HOLD_TO_T),
              ("Purge again before heating", "", ""),
              ("SAFETY RESET and LASER START by hand", "", ""),
              ("Later: a UPS on the Pi, stages, O₂ and heater control", cost("F1"), "estimate")]),
         [F("Saves", f"about {saved('F1'):.0f} build per 250 running days", "model"), F("UPS", "Eaton 5PX1500RTG2", "source"),
          F("On battery, ends the build after", f"{UPS_AFTER / 60:.0f} min", UPS_AFTER_T)],
         gap="Later under the cap: a UPS on the controls", prs=[500, 510])

    # ---------------------------------------------------------------------------------------------- not settled
    sec("What is not settled")
    sc = SENS["FT-1 with the changes"]
    beat("What the study could not settle",
         "What the study could not settle: nobody publishes measured downtime for these machines. Every rate "
         "here is an estimate or a vendor figure, and the study predates the cap, so the order of the top ten is "
         "uncertain. That waiting dominates is not.",
         lst("What exists, and what doesn't",
             [("Fleet MTBF or MTTR for LPBF", "none found", "gap"),
              ("Makers' availability commitments", "EOS ≥ 95 %", "source"),
              ("Equipment pages that show a status", "10 of 65", "source"),
              ("Makers' service bulletins found", "none", "gap"),
              ("Calibration: EOS's 95 % under premium terms", "reproduced", "model"),
              ("The model rerun for FT-1 under the cap", "not yet", "gap")]),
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
    xc = X4S["FT-1 with the changes"]
    beat("The biggest unknown: first-year design faults",
         f"The least certain input is the largest: first-year design faults. Halved or doubled, FT-1 with the "
         f"changes comes to {xc[0]} or {xc[4]} percent. If they fall in year two as in development programs: "
         f"{Y2[0]} to {Y2[1]} percent.",
         img("fault-x4.png"),
         [F("X4 × 0.5", f"{xc[0]} % ({xc[1]} d down)", "model"), F("As estimated", f"{xc[2]} % ({xc[3]} d)", "model"),
          F("X4 × 2", f"{xc[4]} % ({xc[5]} d)", "model"), F("Year two", f"{Y2[0]}–{Y2[1]} %", "model")])
    beat("What this chapter still lacks",
         "Several pieces still don't exist. Some are written but not bought under the cap: the camera, the contact "
         "inputs, the gauges, the spares. Some wait on people: EHS's review of the procedures, Facilities' circuit, "
         "and the laser maker's answer on back reflection.",
         lst("Not bought, approved, run or answered yet",
             [("Spares: window, lens, head, laser, cells, Pi", "later", "gap"),
              ("Gauges: HEPA drop, box pressure, the cylinder", "later", "gap"),
              ("Layer camera, contact inputs, UPS, dew point", "later", "gap"),
              ("HEPA change, incident plan: EHS's review", "drafts", "gap"),
              ("Hold and resume: on after the first builds", "off", "gap"),
              ("The scan board and its firmware on hardware", "Jan 12", "gap"),
              ("A relief valve on the chiller; the nozzle's cleaning", "", "gap"),
              ("IPG: the back-reflection trip level of this unit", "", "gap"),
              ("The reliability model rerun for FT-1 as bought", "", "gap")]),
         [F("Status", "gaps, shown on screen")], gap="Not bought, approved, run or answered yet: the list on the left",
         prs=[500, 505, 510, 556, 561, 562], min_s=10)
    beat("Where the files disagree",
         "Several files still disagree. The reviewers should settle each one.",
         lst("To settle",
             [("The piston's controller: a new board, or the Teensy", "custom-pcbs vs budget, PR 510", "source"),
              ("The budget: three PRs each re-ran it", f"{money(HEADROOM)} under (PR 562)", "source"),
              ("Argon for a three-bar T3: PR 562 vs the audit", f"{CYL_T3} vs 1.6–3 cylinders", "model"),
              ("The box gauge: in PR 506's rows, not in the budget's total", MAGNEHELIC, "source"),
              ("Cooling README: the loop first; the budget buys the chiller", "", "source"),
              ("Tilted polished plate: causes.csv 320–330 W, analysis 217–225 W", "", "model"),
              ("The safe stop drops the heaters; the hold keeps them on", "", "source")]),
         [F("For", "the build team")], prs=[506, 510, 561, 562], min_s=10)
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
        with es.heavy_slot("ch8 charts"):
            charts()
    build_beats()
    story = {"chapter": 8, "title": "Maintenance and failure recovery", "beats": BEATS}
    (HERE / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(BEATS)} beats -> {HERE / 'storyboard.json'}")


if __name__ == "__main__":
    main()
