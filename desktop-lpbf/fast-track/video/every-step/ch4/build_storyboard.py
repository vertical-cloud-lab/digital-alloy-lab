#!/usr/bin/env python3
"""Chapter 4 of the every-step video (issue 476), v2: wiring and gas.

v1 (4582bad) wired an RTC4 card in a Windows PC, a drawn RS-485 opto board and a gas panel with the main valve after
the meter, and showed most of the wiring and gas details as gaps. v2 follows the design as it stands on 2026-12-18
(V2.md): the cabinet with open PR 506's wire list, terminals, core maps, drawings and gas details; the scan controller
board (PR 555 merged, control/scan-controller/) and its Pico 2 firmware (open PR 556); the piston and hopper board
(PR 554 merged, control/custom-pcbs/); the interlocks with open PR 500's performance levels and PR 510's per-contact
inputs; the module ID and the screw drive's wiring (open PR 562); the gas monitoring of open PR 517; the 208 V laser
circuit's machine side (open PR 500); the cross-flow nozzle and collector and the settled purge (README §3.4,
analysis/out/cfd/, PR 509 merged); the once-through argon plan (analysis/argon/); the risks of open PR 561.

Writes storyboard.json and beat-sources.csv. Every number on screen is read here from the file named next to it;
the stills are drawn by make_assets.py.

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch4/make_assets.py      # the stills (once)
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch4/build_storyboard.py
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
REL = HERE.relative_to(ROOT)
A = f"{REL}/assets"
FT = ROOT / "desktop-lpbf/fast-track"
FTR = "desktop-lpbf/fast-track"
sys.path.insert(0, str(HERE.parent))
import es  # noqa: E402

sys.path.insert(0, str(FT / "control"))
sys.dont_write_bytecode = True
from ftctl import config as ftcfg  # noqa: E402


# ------------------------------------------------------------------------------------------------------ reading
def norm(p) -> str:
    """A file's text with its whitespace collapsed, so hard-wrapped Markdown reads as one line."""
    return " ".join(Path(p).read_text().split())


def rx(text, pat, grp=1):
    m = re.search(pat, text, re.S)
    assert m, f"not found: {pat}"
    return m.group(grp) if isinstance(grp, int) else m.groups()


def num(text, pat, grp=1):
    return float(rx(text, pat, grp).replace(",", ""))


def prf(pr, rel):
    return es.pr_file(pr, rel)


def rows(path):
    return list(csv.DictReader(open(path, newline="")))


def g(x):
    """A number as it reads best: 18.5, 30, 0.62."""
    return f"{x:g}"


# ---- open PR 506: wiring and gas details
W = "desktop-lpbf/fast-track/wiring"
R506 = norm(prf(506, f"{W}/README.md"))
GAS = norm(prf(506, f"{W}/GAS.md"))
BENCH = norm(prf(506, f"{W}/BENCH-TESTS.md"))
GC = json.load(open(prf(506, f"{W}/out/gas-calc.json")))
WL = rows(prf(506, f"{W}/out/wire-list.csv"))
TERM = rows(prf(506, f"{W}/out/terminals.csv"))
CM = rows(prf(506, f"{W}/out/core-maps.csv"))
FC = rows(prf(506, f"{W}/out/field-cables.csv"))
HB = rows(prf(506, f"{W}/out/holes-back-panel.csv"))
BOMR = rows(prf(506, f"{W}/out/bom-rows.csv"))

N_WIRES = len(WL)
HOOK = rx(R506, r"\*\*cut lengths, not spools\*\*: (\d+) m over (\d+) wires, (\d+) m with (\d+)% for routing", None)
BIG = rx(R506, r"The biggest is (\d+ AWG \w+): (\d+) m", None)
PANEL = rx(R506, r"give all (\d+) holes from the panel's lower-left corner: (\d+) rail screws, (\d+) duct screws, the "
                 r"heater supply's (\d+) side mounts and the PE stud", None)
assert int(PANEL[0]) == len(HB), (PANEL, len(HB))
GL = {t: rx(R506, rf"\| {t} \| (\d+)(?: \+ (\d+))? \|", None) for t in ("M16", "M20", "M25")}
FREE = dict(re.findall(r"\| ([ABCD]) \| ([\d.]+ mm|none) \|", R506))
X3_MOVE = rx(R506, r"X3 moves ([\d.]+) mm")
OPTO = rx(R506, r"a BYU-built (\d+)-input board \(budget row (W\d+), \$(\d+), estimate\)", None)
PULLUP = rx(R506, r"Each GPIO gets a (\d+) kΩ pull-up")
REELS = re.findall(r"\| ([A-Z]\d+-\d), ([^|]+?) \| ([^|]+?) \| ([\d,]+) \| ([\d,]+)(?: \([^)]*\))? \| (\w+) \|", R506)
assert len(REELS) == 5, REELS
SPARE18 = rx(R506, r"The 18-core reel has only (\d+) mm to spare")
NOW506 = rx(R506, r"\| now \| \$([\d,.]+) \|")
LATER506 = rx(R506, r"\| later \| \$([\d,.]+) \|")
CAP506 = rx(R506, r"now: \$([\d,]+) against \$35,000, \$(\d+) of headroom", None)
X4 = re.findall(r"\| (2[7-9]|3[0-2]) \| ([^|]+?) \| ([^|]+?) \|", R506)
assert len(X4) == 6, X4
N_STATION = sum(1 for r in CM if r["cable"] == "station")
LASER_ST = [r for r in CM if r["cable"] == "laser_status"]
N_FIELD_NEW = sum(1 for r in FC if r.get("change") == "new" or r.get("gland_status") == "new")

# GAS.md and gas_calc's numbers
GM = GC["model"]
O81 = next(r for r in GC["orifice"]["rows"] if r["size"] == 81)
REG = rx(GAS, r"Set to (\d+) psig and \*\*locked\*\*")
LRELIEF = rx(GAS, r"A \*\*(\d+) psig line relief\*\*")
PAL = GC["relief"]["pallets"][0]
VENT = GC["vent"]
SPLIT = GC["purge_split"]["rows"]
DECAY = GC["decay"]
PASS_S = next(r["s_5_to_3_inwc"] for r in DECAY["rows"] if abs(r["leak_Lpm_at_10mbar"] - 0.1) < 1e-9)
SOL = GC["solenoid"]
METER = GC["meter"]
LOW_PCT = rx(GAS, r"so it reads about (\d+)% low")
NEEDLE_CV = rx(GAS, r"\*\*Bought now: a second McMaster 7833K76\*\* \(Cv ([\d.]+)")
MAG = rx(GAS, r"\*\*Dwyer Magnehelic 2010\*\* \(0-10 in\. w\.c\., i\.e\. 0-([\d.]+) mbar")
MAG_P = rx(GAS, r"\(W13, \$(\d+) at Global Test Supply\)")
DOOR_LIFT = rx(GAS, r"the door's corners lift at \+(\d+)")
GAS_ROWS = re.findall(r"\| (W\d+ \(A\d+\)|B\d+) \| ([^|]+?) \| \$([\d.]+) \| ([^|]+?) \|", GAS)
assert len(GAS_ROWS) >= 9, GAS_ROWS

# ---- the scan controller (PR 555, merged) and its firmware (open PR 556)
SCD = FT / "control/scan-controller"
SC = norm(SCD / "README.md")
ENC = norm(SCD / "enclosure/README.md")
SPICE = norm(SCD / "sim/spice/README.md")
FIELDS = norm(SCD / "sim/fields/README.md")
SC_WH = rx(SC, r"(\d+) × (\d+) mm board", None)
SC_BARE = rx(SC, r"5 bare boards from JLCPCB: \*\*\$([\d.]+)\*\*")
SC_DELIV = rx(SC, r"that is \*\*\$(\d+)\*\*, about \$(\d+) a board", None)
SC_LEAD = rx(SC, r"Lead time:\*\* about ([\d-]+) working days")
SC_GATE = rx(SC, r"The gate drops ([\d-]+) µs after the scan stream stops, and ([\d.-]+) ms after a firmware hang", None)
SC_EYE = rx(SC, r"keeps (\d+)× its receivers' threshold at (\d+) m", None)
SC_NOISE = rx(SC, r"every critical net keeps at least (\d+) dB")
SC_CLAMP = rx(SC, r"clamped to (\d+) mV or less")
SC_HOT = rx(SC, r"hottest point is (\d+) °C in (\d+) °C air", None)
SC_HB = rx(SC, r"P2: a host heartbeat on IN4, about (\d+) ms")
SC_DWELL = rx(SC, r"ends any single gate-on after about (\d+) ms, or (\d+) ms with JP2", None)
SC_HOTPLUG = rx(SC, r"Hot-plugging\*\* the 24 V draws (\d+) % of F1's melting I²t")
SC_XCVR = rx(SC, r"(\d) × SP3485 RS-422 transceivers")
SC_BUDGET = rx(SC, r"Now is \*\*\$([\d,]+) against the \$35,000 cap, \$(\d+) of headroom\*\*", None)
ENC_COST = rx(ENC, r"Cost: \$([\d.]+) for all the enclosure's parts")
ENC_BOX = rx(ENC, r"The box itself is \$([\d.]+)")
ENC_DIM = rx(ENC, r"Outside: ([\d.]+) x ([\d.]+) x ([\d.]+)", None)
ENC_CLASH = rx(ENC, r"P3: \*\*(\d+) clashes\*\*")
EYE5 = rx(SPICE, r"\| \*\*5 m, worst\*\* \| \*\*([\d.]+) V\*\* \| \*\*(\d+) ns\*\*", None)
CABLES = rx(FIELDS, r"a ([\d.]+) m XY2-100 cable and a ([\d.]+) m laser", None)

XYD = "desktop-lpbf/fast-track/control/xy2-100"
XY = norm(prf(556, f"{XYD}/README.md"))
PROT = norm(prf(556, f"{XYD}/PROTOCOL.md"))
CAL = norm(prf(556, f"{XYD}/calibration.md"))
XY_FRAME = rx(XY, r"(\d) MHz clock, (\d+)-bit frames at (\d+) kHz", None)
XY_REQ = rx(XY, r"(\d+) of the (\d+) are done in code and (\d+) are partial", None)
XY_TESTS = [int(x) for x in re.findall(r"\((\d+) tests", XY)]
XY_FLASH = rx(XY, r"(\d+) KB of flash")
XY_PICO = rx(XY, r"a plain Pico 2 \(RP2350, \$([\d.]+)\)")
XY_COUPONS = rx(XY, r"That keeps first coupons at about (Jan [\d-]+)")
HOST_TO = rx(PROT, r"`host_timeout_ms` \| u16 \| (\d+) \|")
MCU_WD = rx(PROT, r"RP2350 watchdog:\*\* (\d+) ms")
STATUS_HZ = rx(PROT, r"The host sends STATUS at (\d+) Hz")
CAL_PTS = rx(CAL, r"\*\*(\d+) points:\*\* about \*\*(\d+) µm RMS and (\d+) µm at worst\*\*", None)

# ---- the piston and hopper board (PR 554, merged)
PHB = norm(FT / "control/custom-pcbs/README.md")
PHB_WD = rx(PHB, r"TPS3823 resets the Pico\*\* if the firmware stops toggling GP22 for ([\d.-]+) s")
PHB_QUIET = rx(PHB, r"if the Pi goes quiet for ([\d.]+) s during a move")
PHB_SIZE = rx(PHB, r"about (\d+) x (\d+) mm \(estimate\)", None)
PHB_NET = rx(PHB, r"(\d+) parts, (\d+) pins, (\d+) nets", None)
PHB_COST = rx(PHB, r"5 PCBs with 2 assembled \(one for FT-1, one spare\), \*\*\$([\d-]+)\*\*")
PHB_HALL = rx(PHB, r"Hall current sensor, \+/-(\d) A")
PHB_BUDGET = rx(PHB, r"\*\*\$([\d,]+), PASS\*\*")

# ---- open PR 562: the module plug, its ID and the screw drive
B562 = norm(prf(562, "desktop-lpbf/fast-track/build-modules/README.md"))
MOD = prf(562, "desktop-lpbf/fast-track/control/ftctl/modules.py").read_text()
ID_PULL = float(rx(MOD, r"ID_PULLUP_OHM = ([\d_.]+)").replace("_", ""))
ID_V = float(rx(MOD, r"ID_SUPPLY_V = ([\d.]+)"))
ID_TOL = float(rx(MOD, r"ID_TOLERANCE = ([\d.]+)"))
ID_CH = rx(B562, r"read by the Pi's MCC 128 on channel (\d+)")
PLUG_USD = rx(B562, r"\$(\d+) for the carriage and the three module sides")
ADDS = {r["add_id"]: r for r in rows(prf(562, "desktop-lpbf/fast-track/build-modules/base/adds.csv"))}

# ---- open PR 500: power and safety
P500 = "desktop-lpbf/fast-track/install"
PW = norm(prf(500, f"{P500}/power.md"))
PL = norm(prf(500, f"{P500}/safety-pl.md"))
F1_BUS = rx(PW, r"24 V bus carries ([\d.]+) A")
F1_HELD = rx(PW, r"held, the T3 bed takes ([\d.]+) A")
F1_45 = rx(PW, r"tabulates ([\d.]+) A for the 20 A size at the cabinet's 45 °C")
F1_PCT = rx(PW, r"So the warm-up is (\d+) % of what F1 carries there")
POLE = rx(PW, r"each pole then carries ([\d.]+) A of its (\d+) A DC-1 rating \((\d+) %\)", None)
Q1_15 = rx(PW, r"Change Q1 from 20 A to an Eaton \*\*(FAZ-C15-2-NA-L)\*\*")
LASER_A = rx(PW, r"\| The laser's current at 208 V \| ([\d.]+) A typical, ([\d.]+) A at most", None)
LASER_V = rx(PW, r"\| Voltage at the laser \| ([\d–-]+) V at 208 V")
FAC_COST = rx(PW, r"for about \$([\d,]+) and a day of work \(Facilities' estimate\)")
PL_DRAWN = rx(PL, r"As drawn, the lid, beam-tube and E-stop functions reach PL (\w), not PL (\w)\. The key reaches PL (\w)\.",
              None)
PL_RESP = rx(PL, r"The safety path takes up to (\d+) ms: (\d+) ms for the relay and (\d+) ms for the laser", None)
PL_DOLD = rx(PL, r"\| one Dold LG5925-48-61-24 \| \$(\d+) \|")
PL_DOLD2 = rx(PL, r"\| two Dold LG5925-48-61-24 \| \$(\d+) \|")
PL_LEFT = rx(PL, r"The cap has \$(\d+) left")

# ---- open PR 510: per-contact inputs
CONTACTS = prf(510, "desktop-lpbf/fast-track/control/ftctl/contacts.py").read_text()
CONT = dict(re.findall(r"^\s+(ESTOP_OK|LID_CLOSED|TUBE_CLOSED|KEY_ON)\s+(.+)$", CONTACTS, re.M))
assert len(CONT) == 4, CONT

# ---- open PR 517: gas monitoring
GMON = norm(prf(517, "desktop-lpbf/fast-track/gas-monitoring/README.md"))
GMON_ALL = rx(GMON, r"All together about \$([\d,]+) for FT-1 \(estimate")
G6B = rx(GMON, r"\| G6b \| box-pressure transmitter, ±15 in\. w\.c\., LCD \| Dwyer MSX-W24-IN-LCD \| \$([\d-]+)")
HEPA_EL = rx(GMON, r"\$([\d.]+) an element \(source\)")
HEPA_T3 = rx(GMON, r"\| T3, CB75, bigger bores \| 86 L/min \|[^|]*\|[^|]*\|[^|]*\| \*\*([\d.]+) mbar \(([\d.]+) in\. w\.c\.\)\*\*",
             None)
SPAN = rx(GMON, r"a check every ([\d-]+) months")
G2D = rx(GMON, r"\$([\d.]+) \+ \$([\d.]+) each \(source\)", None)
G16_CH = rx(GMON, r"\| G-16 \| Dwyer MSX-W24-IN-LCD \(G6b\) \|[^|]*\|[^|]*\| 250 Ω → MCC 128 ch (\d+) \|")

# ---- open PR 561: the assumptions audit
AUD = {r["id"]: r for r in rows(prf(561, "desktop-lpbf/fast-track/assumptions-audit/assumptions.csv"))}

# ---- the base: README §3.4, the CFD, the argon plan, ftctl's gas limits
RM = norm(FT / "README.md")
T3_LPM = rx(RM, r"the three-bar bed runs (\d+) L/min through a (\d+) mm slot nozzle", None)
BLANKS = rx(RM, r"In the CFD, ([\d–]+) % of the blanks are at ([\d.]+) m/s or more", None)
SHEAR = rx(RM, r"bed shear is at most ([\d.]+) Pa")
BUILD_M3 = rx(RM, r"A build takes about (\d+) std m³ of argon")
O40 = rx(RM, r"a (\d+ × \d+) mm slot nozzle at ([\d.]+) m/s, ~(\d+) L/min", None)
CFDJ = json.load(open(FT / "analysis/out/cfd/cfd.json"))
PURGE = CFDJ["purge"]["v2-buoyant-LH"]["t_1000ppm_min"]
CFDR = norm(FT / "analysis/out/cfd/results.md")
FUME40 = rx(CFDR, r"carries ([\d–]+) % of the fume released")
T3MD = norm(FT / "analysis/out/cfd/ft1t3.md")
FUME3 = rx(T3MD, r"(\d+) % of the fume caught")
PICK = rx(CFDR, r"\| 63 µm \| ([\d.]+) Pa \| ([\d.]+) Pa \| ([\d.]+) Pa \|", None)
ARG = norm(FT / "analysis/argon/README.md")
ARG_CYL = rx(ARG, r"which is ([\d.]+) size-300 cylinders")
ARG_PRICE = rx(ARG, r"Prices are \$(\d+) \(industrial\) and \$(\d+) \(UHP\) per std m³", None)
ARGO = (FT / "analysis/out/argon/options.md").read_text()
OPT = {m.group(1): m.groups() for m in re.finditer(r"^\| ([A-L]) \| ([^|]+) \| ([\d.]+-[\d.]+) \| ([^|]+) \| ([^|]+) \|"
                                                    r" [^|]+ \| ([^|]+) \|", ARGO, re.M)}
LOOP = rx(norm(FT / "analysis/out/argon/options.md"), r"saving about \$([\d-]+) a build at the sourced prices, so "
                                                     r"\$([\d,$-]+) of parts pay back in ([\d-]+) builds", None)
CFG = ftcfg.Config()
GAS_CFG = CFG.gas
T3_CFG = ftcfg.Config().gas
CFG_SRC = (FT / "control/ftctl/config.py").read_text()


def cfgtag(name):
    ln = next(x for x in CFG_SRC.splitlines() if re.match(rf"\s+{name}: ", x))
    return "estimate" if "estimate" in ln.lower() else "source"


IOL = {r["id"]: r for r in rows(FT / "control/io-list.csv") if r.get("id")}

# ---- v2.1 (2026-12-22): PR 294's branch at es.BASE21, after the Dec 18 purchases (budget-35k/bought.csv) and the
# Dec 19 rubber-duck review (shop/rubber-duck-dec18.md; its Jan 4 list, shop/out/jan4.csv). A beat that uses these
# carries "v21". Each number is pulled out with a regex or a row lookup that fails if the file stops saying it.
BOUGHT = {r["row"]: r for r in rows(es.base_file(f"{FTR}/budget-35k/bought.csv"))}
assert not any("RTC4" in r["item"] or {"L5b", "C1"} & set(r["row"].replace("+", " ").split())
               for r in BOUGHT.values()), "an RTC4 (L5b) or its PC (C1) was bought?"
BA30, BG5, BH2B, BL6, BC3 = BOUGHT["A30"], BOUGHT["G5"], BOUGHT["H2b"], BOUGHT["L6"], BOUGHT["C3"]
assert BA30["status"] == "bought" and BG5["status"] == "bought" and BH2B["status"] == "bought", "Dec 18 buys"
assert BL6["status"] == "pending" and BC3["status"] == "pending", "Dec 18 pending orders"
assert "HRP-600-24" in BH2B["item"] and "HDR-150-15" in BL6["item"] and "24DIA16" in BC3["item"]
assert "CN708" in BOUGHT["H2b + M1e"]["item"] and BOUGHT["H2b + M1e"]["status"] == "bought"
A30_SPLIT = rx(BA30["notes"], r"the boards and assembly about \$(\d+), and UPS DDP shipping, duties and fees about \$(\d+)",
               None)


def spoken_date(t):
    """'Jan 4-7' -> 'January 4 to 7' for the narration (Kokoro reads 'Dec' as 'deck')."""
    for a, b in (("Jan ", "January "), ("Dec ", "December "), ("Fri ", "Friday, ")):
        t = t.replace(a, b)
    return t.replace("-", " to ")

def jday(s):
    """2027-01-04 -> Jan 4."""
    y, m, d = s.split("-")
    return f"{['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][int(m) - 1]} {int(d)}"


def jspan(lo, hi):
    a, b = jday(lo), jday(hi)
    return a if a == b else (f"{a}-{b.split()[1]}" if a.split()[0] == b.split()[0] else f"{a} - {b}")


A30_IN = jspan(BA30["arrives_low"], BA30["arrives_high"])
G5_IN = jspan(BG5["arrives_low"], BG5["arrives_high"])
JAN4 = rows(es.base_file(f"{FTR}/shop/out/jan4.csv"))


def j4(part=None, row=None, item=None):
    """The one Jan 4 line with this part number (or row label, or item text)."""
    hit = [r for r in JAN4 if (part is None or r["part_number"] == part) and (row is None or r["row"] == row)
           and (item is None or item in r["item"])]
    assert len(hit) == 1, (part, row, item, len(hit))
    return hit[0]


J_CORD = j4("PPA00017-6FT")                     # the laser's C13 cord
J_PLUG = j4("0701327")                          # PR 500's loose L6-20P (dropped)
J_XY = j4("Belden 8105 class")                  # the XY2-100 cable
J_DB25 = j4("DB-25 male solder cup")
J_PWR = j4("A3092012-1")                        # the head's power cable
J_DIODE = j4("15SQ045")
J_A30P = [r for r in JAN4 if r["row"] == "A30 (new)"]
J_RS232 = j4(row="L1/C2 (new)")
J_M12 = j4(row="L1 (new)", item="M12")
J_DA15 = j4(row="L7 (new)", item="DA-15")
J_FS = j4("Gems FS-380 168433")
J_DLR = j4("Digital Loggers IoT Power Relay v2")
J_MOTOR = j4("Marathon 4725")
J_L11 = j4(row="L11 (B0332)")
J_METER = j4("4350K47 (or equal)")
J_OX6 = j4("OX-6")
assert len(J_A30P) == 3, J_A30P
assert "15 A 250 V, 14 AWG" in J_CORD["item"] and "L6-15P" in J_CORD["item"], J_CORD["item"]
assert "5 pairs 24 AWG, foil + braid" in J_XY["item"] and "male-male" in J_DB25["note"]
assert "12 x 20 AWG, overall shield" in J_PWR["item"] and "three cores a rail" in J_PWR["item"]
assert "Schottky diode 15 A 45 V" in J_DIODE["item"] and J_DIODE["qty"] == "2"
XY_PAIRS = rx(J_XY["note"], r"Pairs ([\d/, ]+?);")
CORD_USD, PLUG_USD20 = float(J_CORD["price_each_usd"]), float(J_PLUG["price_each_usd"])
RS232_RANGE = rx(J_RS232["price_label"], r"\(\$([\d-]+) for the set\)")
M12_RANGE = rx(J_M12["price_label"], r"\(\$([\d-]+) each\)")
DA15_RANGE = rx(J_DA15["price_label"], r"\(\$([\d-]+)\)")
FS_USD, DLR_USD = float(J_FS["price_each_usd"]), float(J_DLR["price_each_usd"])
MOTOR_A = rx(J_MOTOR["item"], r"([\d.]+) A$")
L11_SET = rx(J_L11["item"], r"set point about (\d+) L/min")
KENTEK_LPM = rx(J_L11["item"], r"the Kentek wants ([\d.]+) L/min or more above (\d+) W", None)
assert "spare input of C3's 16-input board" in J_L11["note"], J_L11["note"]
METER_RANGE = rx(J_METER["item"], r"(\d+\.\d+-\d+ gpm \([\d.]+-[\d.]+ L/min\))")

REV = norm(es.base_file(f"{FTR}/shop/rubber-duck-dec18.md"))
assert re.search(r"the laser has an \*\*IEC C14 inlet\*\*", REV)
assert re.search(r"for a \*\*15 A two-pole breaker and an L6-15R\*\*: the laser's label reads 10 A, and IPG allows a "
                 r"breaker up to 20 A", REV)
assert re.search(r"If the circuit stays 20 A, buy PPA00017-6FT only once the electrician accepts a listed cord set on "
                 r"it in writing", REV)
assert re.search(r"PR 500's \$24 L6-20P may go unused", REV) and re.search(r"read IPG's manual before first power", REV)
assert re.search(r"Only A30 can drive the head: no RTC4 or PC was bought", REV)
HEAD_WIN = rx(REV, r"the head's eBay window closes \*\*(Jan [\d-]+)\*\*")
LASHUP = rx(REV, r"Finish by (Fri Jan \d+)")
GATE_FLOAT = rx(REV, r"\| scan controller board's bench gate \(issue 549\) \| Tue Jan 12 \| (\d+) \(Thu Jan 21\) \|")
FS_BAND = rx(REV, r"It closes on rising flow between ([\d.]+) and ([\d.]+) L/min and opens on falling flow between "
                  r"([\d.]+) and ([\d.]+) L/min", None)
TEYU_CONTACT = rx(REV, r"TEYU gives both NO and NC contacts, under (\d+) A and (\d+) V", None)
assert re.search(r"Ask Boss whether that contact opens when the chiller loses power", REV)
assert re.search(r"on a spare input of C3's board; until ftctl reads it, read the dump's flow at each power step \(a "
                 r"spinner, or a timed bucket at the drain\)", REV)
assert re.search(r"the start checklist reads 3\.5 L/min or more there", REV)
assert re.search(r"move PR 506's `water` cable's switch from the head's return to the laser's line \(same cable, same "
                 r"X3:17\)", REV)
DRY_MIN = rx(REV, r"Procon allows about (\d+) minutes dry")
POWER_IN = rx(REV, r"POWER IN is a DE-9 \*\*male\*\*: −15 V on ([\d, ]+); GND on ([\d, ]+); \+15 V on ([\d, ]*\d)",
              None)
assert re.search(r"The ±15 V midpoint's earth bond isn't stated", REV)
assert re.search(r"Both rails should come up together, and PR 506 already feeds both from Q2", REV)
HDR_115 = rx(REV, r"\*\*(8\.55) A \(128\.3 W\) at 115 VAC\*\*")
HDR_PEAK = rx(REV, r"\*\*(\d+) %, ([\d.]+) times\*\*", None)
PWR_DROP = rx(REV, r"Use a 9- or 12-core 20 AWG shielded cable, three cores a rail: ([\d.]+) V drop at (\d+) A on a "
                   r"([\d.]+) m cable", None)
assert re.search(r"two M12-type receptacles \(photos\); coding and pin count unknown", REV)
assert re.search(r"the laser has a DA-15 and a BNC, not a DB-25", REV)
assert re.search(r"PR 506's US232R-10 showed 0 in stock, 34 weeks", REV)
BUD21 = norm(es.base_file(f"{FTR}/budget-35k/README.md"))
assert re.search(r"\| 15 \| RTC4 card and its Windows PC \(L5b, C1\): none now", BUD21)
assert re.search(r"the head waits for a used card to be found and shipped \(about a week\)", BUD21)
RTC4_LIST = rx(BUD21, r"Dec 11's eBay listing was \$(\d+) \+ \$([\d.]+) shipping", None)
OPTIPLEX = rx(BUD21, r"OptiPlex 7060 \(Reebelo, \$([\d.]+)")
NOW21 = rx(BUD21, r"With the pending orders at the plan's prices the now total is \$([\d,]+) \(headroom \$(\d+)\)", None)
assert re.search(r"CAEDM's PC at \$0", BUD21)
# PR 556 (pinned) on the bench gate, and the checks it lists that need no RTC4
GATE556 = rx(XY, r"\*\*The gate, Jan 12\.\*\* The controller has to: 1\. (reproduce the RTC4's frames bit for bit); 2\. "
                 r"(trace the calibration grid with the guide beam); 3\. (drop the gate on each of the three watchdog "
                 r"tests)\.", None)
SIGROK = rx(XY, r"(check frames, parity and SYNC on the logic analyzer with sigrok's decoder)")
WD_TESTS = rx(XY, r"watchdog tests \((pull USB, pull power, stall the firmware)\)")
RTC4_B = rx(XY, r"A failed controller then needs an RTC4 bought at about \$(\d+) from Shenzhen, plus a PC: about (\d) weeks",
            None)
GOTO_MM = rx(PROT, r"a GOTO to \(\+1000, 0\) then \(−1000, 0\) must move the spot by about ±([\d.]+) mm")
assert "PowerOK, TempOK and the two PosAcks" in PROT
assert "sigrok's XY2-100 decoder" in XY
# the pass mark without RTC4 frames is PR 556's own gate less the RTC4 copy (the review gives no numeric mark); a
# used card if it misses: PR 556's Dec 17 listing and the budget README's Dec 11 one
RTC4_340 = rx(XY, r"the RTC4 card stays `?now`?, at \$(\d+) with free FedEx Ground\. That is the (Dec \d+) ", None)
# loop R, as chapters 1, 5 and 8 tell it: the chiller is not bought (order by Wed Jan 6) and draws 10.2 A or less
assert re.search(r"the chiller now draws at most about 10\.2 A, not the CW-6000DN's 17\.4 A", REV)
assert "Order by Wed Jan 6" in REV


# ------------------------------------------------------------------------------------------------------ beats
BEATS: list[dict] = []
SRC: list[tuple[str, str]] = []
SECTION = [""]


def F(k, v, tag=None):
    d = {"k": k, "v": str(v)}
    if tag:
        d["tag"] = tag
    return d


def beat(heading, say, visual, facts=(), gap="", min_s=0, prs=(), src="", v21=""):
    """v21: "changed" or "new" for a beat v2.1 changed or added (es.py shows a blue badge in its header)."""
    assert v21 in ("", "changed", "new"), v21
    b = {"id": f"4.{len(BEATS) + 1:04d}", "section": SECTION[0], "heading": heading,
         "say": " ".join(say.split()), "visual": visual, "facts": list(facts), "gap": gap}
    if prs:
        b["prs"] = sorted(set(prs))
    if min_s:
        b["min_s"] = min_s
    if v21:
        b["v21"] = v21
    for f_ in b["facts"]:
        if re.search(r"\d", f_["v"]) and "tag" not in f_:
            print(f"UNTAGGED {b['id']}: {f_}", file=sys.stderr)
    BEATS.append(b)
    SRC.append((b["id"], src))


def sec(s):
    SECTION[0] = s


def img(name, caption="", full=False):
    v = {"type": "image", "path": f"{A}/{name}"}
    if caption:
        v["caption"] = caption
    if full:
        v["full"] = True
    assert (ROOT / v["path"]).exists(), v["path"]
    return v


def rimg(path, caption="", full=False):
    assert (ROOT / path).exists(), path
    v = {"type": "image", "path": path}
    if caption:
        v["caption"] = caption
    if full:
        v["full"] = True
    return v


def clip(n, t0, t1, speed=1.0, caption=""):
    v = {"type": "clip", "path": f"{FTR}/video/v4/out/chapters/ch{n}-720p.mp4", "t0": t0, "t1": t1, "speed": speed,
         "crop": "v4"}
    if caption:
        v["caption"] = caption
    return v


def lst(title, rws, full=False):
    v = {"type": "list", "title": title,
         "rows": [dict(text=r[0], **({"value": r[1]} if len(r) > 1 and r[1] else {}),
                       **({"tag": r[2]} if len(r) > 2 and r[2] else {})) for r in rws]}
    if full:
        v["full"] = True
    return v


def tbl(title, cols, rws, tags=None, full=False):
    v = {"type": "table", "title": title, "cols": cols, "rows": rws}
    if tags:
        v["tags"] = tags
    if full:
        v["full"] = True
    return v


def title(text, sub=""):
    return {"type": "title", "text": text, "sub": sub}


def usd(x):
    return f"${x:,.0f}"


def say_usd(x):
    """Narration: over $1,000 to the nearest $500."""
    return f"${round(x / 500) * 500:,.0f}" if x > 1000 else f"${x:,.0f}"


SCK = "desktop-lpbf/fast-track/control/scan-controller"
CFDI = "desktop-lpbf/fast-track/analysis/out/cfd"


def build():
    # ============================================================================================ opener
    sec("Chapter 4")
    beat("Wiring and gas",
         "Chapter four: wiring and gas. Every cable and gas line a person fits on FT-1, in order: the cabinet, the two "
         "boards the lab designed, the safety chain, the heaters and the laser's 208 volt circuit, the sensors, and the "
         "argon, from the cylinder to the exhaust.",
         title("4 · Wiring and gas", "The cabinet, the scan controller and piston boards, the interlocks, the sensors, "
               "the gas panel, the purge and the once-through argon"))
    beat("Where this stands",
         f"Nothing here has been wired or powered yet, and no electrician, laser safety officer or EHS reviewer has "
         f"looked at it. Some of it is bought: on December 18 the lab ordered the five scan controller boards, the heater "
         f"supply, the limit controller and a used trace oxygen analyzer. The two 15 volt supplies for the head were still pending. And there is far "
         f"more than in the first cut: a list of {N_WIRES} wires, every terminal and core, and drawings for every plate.",
         lst("What exists today (2026-12-22)", [
             (f"Wire list: {N_WIRES} wires, from, to, size, color, length", "PR 506", "model"),
             ("Terminal strips X1-X5, every multicore's core map", "PR 506", "model"),
             ("Drawings: back panel, glands, gas panel, switch mounts", "PR 506", "model"),
             ("Scan controller: KiCad, renders, six simulations", "PR 555, merged", "model"),
             ("Pico 2 XY2-100 firmware, tested on the host", "PR 556", "model"),
             ("Piston and hopper board: schematic, no layout", "PR 554, merged", "model"),
             ("Gas details: flow cap, relief, gauge, decay test", "PR 506", "model"),
             ("Bought Dec 18: 5 scan boards, HRP-600-24, CN708, AO3000", "bought.csv", "source"),
             ("Pending since Dec 18: 2 × HDR-150-15, C3's input board", "bought.csv", "source"),
         ]),
         [F("Hardware wired", "none yet", "gap"), F("Electrician review", "not yet", "gap"),
          F("LSO review", "not yet", "gap"), F("EHS review", "not yet", "gap"),
          F("Scan boards arrive", f"{A30_IN} (vendor estimate)", "source")],
         gap="Not reviewed yet: electrician, laser safety officer, EHS", min_s=9, prs=[506, 556],
         src="wiring/README.md (PR 506); control/scan-controller/README.md; control/xy2-100/README.md (PR 556); "
             "budget-35k/bought.csv (BASE21)", v21="changed")
    beat("What changed since the first cut",
         "What changed since the first cut: a Pico 2 board now drives the galvo head, and no RTC4 was bought: it is a "
         "fallback, bought only if the board fails its bench gate. A second board runs the screw piston and the hopper. "
         "The drawn opto board was wrong. The gas panel was re-plumbed, with a flow cap, a relief and a gauge. And the "
         "laser's inlet takes a C13 cord, rated 15 amps at most.",
         tbl("Since v1", ["Was (v1)", "Now (v2.1)"], [
             ["RTC4 card in a Windows PC drives the head", "Pico 2 scan controller board; no RTC4 or PC bought"],
             ["Teensy and a perfboard drive the piston", "piston and hopper board (Pico 2)"],
             ["RS-485 16-input opto board", f"BYU-built {OPTO[0]}-input opto board"],
             ["Q1 20 A, F1 15 A", f"Q1 15 A, F1 20 A (PR 500)"],
             ["main valve after the flowmeter", "main valve and flow cap ahead of it"],
             ["box relief: a bought valve or bubbler", f"a BYU-built pallet at {g(PAL['R_mbar'])} mbar"],
             ["3-way purge valve", "a tee and a ball valve to a diffuser"],
             ["two cylinders on a header", "one cylinder now; the header waits on EHS"],
             ["laser on 120 V or 208 V, open", "208 V, two-pole: 15 A, or 20 A if the electrician OKs a C13 cord"],
         ], ["source", "model", "source", "source", "model", "model", "model", "source", "source"], full=True),
         min_s=12, prs=[500, 506, 517],
         src="V2.md; wiring/README.md §2.2, GAS.md (PR 506); install/power.md (PR 500); gas-monitoring (PR 517); "
             "rubber-duck-dec18.md §8, bought.csv (BASE21)", v21="changed")
    beat("Where everything sits",
         "This is FT-1 as modeled. The cabinet hangs at the bench's right end, the gas panel on the wall, the box in the "
         "middle and the scan head on the gantry. Where the PC tower stood, the scan controller's small box now sits.",
         rimg(f"{FTR}/img/electrical/overview-ft-1.png", "cad/ft_electrical.py: FT-1's cabinet, cables and box"),
         [F("Cabinet", "Saginaw SCE-24P24", "source"), F("Model", "cad/ft_electrical.py", "model"),
          F("Scan controller", "Hammond 1590D at P3", "source"), F("PC", "later (C1)", "source")],
         src="img/electrical/overview-ft-1.png; enclosure/README.md; budget-35k/README.md")

    # ============================================================================================ cabinet
    sec("The cabinet")
    beat("The cabinet",
         "Part one: the cabinet. Glands, the back panel, the rails, the wire list, earth and mains.",
         title("The cabinet", "Glands, back panel, rails A to D, 191 wires, earth and mains"))
    beat("The cabinet's stand",
         "The cabinet hangs on two 30 millimeter extrusion uprights joined by two tie bars and four corner brackets. "
         "Its four keyhole feet drop onto M6 button heads with fender washers, in T-nuts on the uprights' front slots.",
         clip(3, 115.4, 147.4, 2.0),
         [F("Uprights", "2 × 1039.5 mm, 30 series", "source"), F("Tie bars", "2 × 427 mm", "source"),
          F("Fasteners", "12 × M6×12 BHCS, 12 T-nuts", "source"), F("Feet", "4 × M6 + 6×18 mm fender washer", "source"),
          F("Tool", "4 mm hex key", "estimate")],
         gap="Not drawn: the stand's joining hardware (brackets are an estimate)", src="v1 ch4 4.0006; ft_electrical")
    m16, m20, m25 = GL["M16"], GL["M20"], GL["M25"]
    beat("Gland holes: the bottom and the right side",
         f"The glands now go through two walls: the bottom keeps its drawn holes, and the right side gets new ones, two of "
         f"them for the scan controller. That's {m16[0]} plus {m16[1]} M16 holes and {m20[0]} plus {m20[1]} M20. Punch, "
         f"deburr, and fit each locknut inside.",
         img("d-glands.png"),
         [F("M16", f"{m16[0]} drawn + {m16[1]} new, Ø16.5 hole", "model"),
          F("M20", f"{m20[0]} drawn + {m20[1]} new, Ø20.5 hole", "model"), F("M25", f"{m25[0]}, the heater cable", "model"),
          F("Glands", "Bimed polyamide, IP68", "source"), F("Backordered", "B0382, M20 6-12 mm", "source")],
         gap="Backordered at AutomationDirect: the M20 6-12 mm glands (B0382)", prs=[506],
         src="wiring/README.md §3.2; out/holes-cabinet-body.csv; drawings/cabinet-bottom, cabinet-right-side (PR 506)")
    beat("Drill and tap the back panel",
         f"The back panel now has a hole table: {PANEL[0]} holes from its lower left corner, {PANEL[1]} for rail screws, "
         f"{PANEL[2]} for the duct, {PANEL[3]} for the heater supply's side mounts, and the earth stud.",
         img("d-back-panel.png"),
         [F("Holes", f"{PANEL[0]}", "model"), F("Rail screws", f"{PANEL[1]}, M6 tapped", "model"),
          F("Duct screws", f"{PANEL[2]}, M4 tapped", "model"), F("Supply mounts", f"{PANEL[3]}, from behind", "model"),
          F("Panel", "1/8 in. steel, as supplied", "source"), F("v1 gap", "answered by PR 506", "source")],
         prs=[506], src="wiring/out/holes-back-panel.csv; drawings/back-panel (PR 506)")
    beat("Four DIN rails, A to D",
         f"Four DIN rails carry everything. After this design's changes, rail A has {FREE['A']} free, rail B {FREE['B']}, "
         f"rail C {FREE['C']}, and rail D none. The logic rail gains a BYU-built opto board, a GPIO breakout and 32 "
         f"terminals for the field.",
         img("cabinet-map.png"),
         [F("Rail A free", FREE["A"], "model"), F("Rail B free", FREE["B"], "model"),
          F("Rail C free", FREE["C"], "model"), F("Rail D", "full", "model"),
          F("Next module", "a short rail on the door (U12)", "source")],
         prs=[506], src="wiring/README.md §4.1 (PR 506); cad/ft_electrical.py")
    beat("Wiring duct and covers",
         "Slotted wiring duct runs along the top, between rails A and B, between B and C, and down the right side "
         "for the field cables. Sixteen M4 pan heads with washers hold it down.",
         rimg(f"{FTR}/img/electrical/cabinet-exploded.png", "cad/ft_electrical.py, exploded"),
         [F("Duct", "1 × 2 in. slotted, light gray", "source"), F("Runs", "top, A-B, B-C, right side", "model"),
          F("Screws", "16 × M4 pan + washer", "model"), F("Covers", "1 in. duct cover", "source")],
         src="cad/ft_electrical.py ducts; holes-back-panel.csv (PR 506)")
    beat("Rail A: breakers and supplies",
         "Rail A carries the breakers and supplies. Open PR 500 drops the main breaker from 20 to 15 amps, to protect the "
         "cabinet's 14 gauge wire, so the cabinet runs on a 15 amp receptacle. Then the branches, the 24, 15 and 5 volt "
         "supplies, and the serial adapter, moved here from rail B.",
         clip(3, 168.5, 224.9, 3.0),
         [F("Q1 main", f"2-pole 15 A, {Q1_15}", "source"), F("Q2, Q3", "6 A: ±15 V, 24 V control", "source"),
          F("Q4", "10 A: heater supply", "source"), F("Supplies", "G1 24 V; G2, G3 15 V; G4 5 V", "source"),
          F("U11", "USB-RS485, moved from rail B", "model"), F("Order", "close Q1, then Q4, Q3, Q2", "source")],
         prs=[500, 506], src="install/power.md (PR 500); wiring/README.md §4.1 (PR 506); v1 clip")
    beat("The drawn opto board was wrong",
         "A finding from the wiring run: the drawn sixteen channel opto board was an RS-485 Modbus module, but the pin map "
         "gives each input its own Pi pin, and safety inputs shouldn't wait on a polled bus. So FT-1 gets a small BYU-built "
         "board: three quad optocouplers, and a resistor, diode and LED per channel. But the base still ordered that "
         "Modbus module on December 18, not yet confirmed, so the two disagree until one wins.",
         lst("U10, the BYU-built opto board (PR 506 §2.2)", [
             ("Parts: three Lite-On LTV-847, 4 channels each", "12 ch", "source"),
             ("Per channel: 4.7 kΩ 0.5 W, a 1N4148, an LED", "", "source"),
             ("IN+ and IN− take the field signal", "", ""),
             ("Collector to the GPIO, emitter to Pi GND", "", ""),
             ("Channels used", "10 + 2 spare", "model"),
             (f"Pull-up per GPIO on X5 (not GPIO 2, 3)", f"{PULLUP} kΩ", "estimate"),
             ("Checked on the bench first", "BENCH-TESTS §3", "source"),
         ]),
         [F("Was", "RS-485 Modbus 16-input board", "source"), F("Why", "safety inputs off a polled bus"),
          F("Cost", f"${OPTO[2]}", "estimate"), F("Upgrade", "Phoenix PLC-OSC, later (W34)", "source"),
          F("C3, Dec 18 order", f"24DIA16 + USB-RS485, about ${BC3['paid_usd']}: pending", "source")],
         gap="Base and PR 506 disagree: C3's RS-485 input board was ordered Dec 18; PR 506 builds U10 instead",
         min_s=8, prs=[506], src="wiring/README.md §2.2; BENCH-TESTS.md §3 (PR 506); bought.csv C3 (BASE21)",
         v21="changed")
    beat("Rails C and D",
         f"Rail C switches the heaters: K1, K2, the two solid state relays, then F1, the heater fuse, in its new place before "
         f"the field terminals, which move {X3_MOVE} millimeters to make room. Rail D holds mains, earth, DC distribution "
         f"and the 12 volt converter.",
         lst("Rails C and D", [
             ("K1, K2 safety contactors", "", "source"),
             ("SSR 1, SSR 2 on heat sinks", "", "source"),
             ("F1, the heater fuse, 20 A (PR 500)", "new place", "source"),
             ("X3 field terminals", f"moves {X3_MOVE} mm", "model"),
             ("X1 mains terminals, L and N", "", "source"),
             ("PE blocks, green-yellow", "", "source"),
             ("X2 DC distribution, bridged groups", "", "source"),
             ("12 V converter for the vibrator", "", "source"),
         ]),
         [F("Rail C free", FREE["C"], "model"), F("Rail D free", "none", "model"),
          F("F1", "Eaton FAZ-B20-1-NA-L-SP", "source")], min_s=8, prs=[506, 500],
         src="wiring/README.md §4.2 (PR 506); install/power.md (PR 500)")
    beat(f"The wire list: {N_WIRES} wires",
         f"The cabinet now has a point-to-point wire list: {N_WIRES} wires, each with its ends, size, color, ferrule, length "
         f"and job. The wire comes from the PSC's stock, so the list gives cut lengths: {HOOK[0]} meters over {HOOK[1]} "
         f"wires, {HOOK[2]} with routing. No clamp takes more than two conductors.",
         img("c-wires.png"),
         [F("Wires", f"{N_WIRES}", "model"), F("Cut length", f"{HOOK[0]} m over {HOOK[1]} wires", "model"),
          F("With routing", f"{HOOK[2]} m (+{HOOK[3]} %)", "estimate"), F("Biggest", f"{BIG[0]}: {BIG[1]} m", "model"),
          F("Wire", "PSC stock, $0", "source"), F("v1 gap", "answered by PR 506", "source")],
         gap="Check on arrival: X1's 14 AWG pairs in twin ferrules (PR 506 §1.2)",
         prs=[506], src="wiring/out/wire-list.csv, hookup-cuts.csv; README.md §1.2 (PR 506)")
    beat("Wire numbers and colors",
         "Every conductor on one node carries the same number, with a suffix for each piece: hundreds for mains, two "
         "hundreds for 24 volt control, three hundreds for the safety chain, four hundreds for heaters, eight fifties for the "
         "scan controller. Orange marks the laser's own 24 volts, live with the cabinet off.",
         tbl("Wire numbers and colors (PR 506 §1)", ["Numbers", "Group", "Color"], [
             ["100s", "mains", "black L, white N"], ["PE", "earth bonds", "green/yellow"],
             ["200s", "24 V control, the Pi's 5 V", "blue +24 V, white/blue 0 V"],
             ["300s", "the safety chain (G9SE)", "blue"], ["400s", "the heater bus", "red and black pairs"],
             ["500s, 600s", "the Pi's outputs, the inputs", "violet logic"],
             ["700s", "analog and thermocouples", ""], ["810s", "reserved: one input per contact", ""],
             ["850s", "the scan controller", ""], ["—", "the laser's own 24 V", "orange: live with the cabinet off"],
         ], ["source"] * 10), min_s=10, prs=[506], src="wiring/README.md §1 (PR 506)")
    beat("Protective earth first",
         "Protective earth goes in first. Only the 24 volt control supply and the heater supply take an earth wire; the "
         "three smaller supplies are double insulated. The 0 volt rail meets earth at one point, X2 terminal 8 to X1 "
         "terminal 9. Check each bond with a four wire milliohm meter.",
         lst("Earth bonds", [
             ("Cord's earth to the PE blocks", "", ""),
             ("Back panel stud, door stud, body stud", "ring lugs", "estimate"),
             ("Each DIN rail", "", ""),
             ("G1 (24 V) and G5 (heaters) take PE", "2", "source"),
             ("G2, G3, G4: Class II, no FG terminal", "3", "source"),
             ("0 V to PE at one point: X2:8 to X1:9", "", "source"),
             ("Shield bar, bonded to X1:12", "", "source"),
             ("Machine frame and box to building ground", "chapter 5", ""),
         ]),
         [F("Tool", "four-wire milliohm meter"), F("Pass if", "≤ 0.1 Ω each bond", "estimate"),
          F("Rule", "EN 60204-1 9.4.3", "source")], min_s=8, prs=[506], src="wiring/README.md §2.1, §3.4 (PR 506)")
    beat("Mains cord and the main breaker",
         "The cabinet's cord is 12 gauge SJOOW with a 15 amp plug. The laser no longer shares that cable: its inlet "
         "takes a molded C13 cord, so the reel is the cabinet's alone. Plug the cabinet into one receptacle, and the "
         "stage supply into another. The emergency stop doesn't cut mains: it opens the laser's loops and the heater "
         "contactor.",
         # v2's segment (408.1-433.7) showed the RTC4's plugs and a DB-25 laser cable; v2.1 shows v4's mains gland
         # and cord instead (S1 steps "Cabinet gland M20, mains" and "Mains cord into the cabinet", v4 timeline.json)
         clip(3, 86.8, 94.4, 1.0, caption="v4's animation (v1 parts): the cord is 12/3 SJOOW now, not 14 AWG; "
                                          "no PC is bought"),
         [F("Cord", "12/3 SJOOW (PR 500), the cabinet's only", "source"), F("Plug", "NEMA 5-15P", "source"),
          F("Gland", "M20", "source"), F("Q1", "2-pole 15 A", "source"),
          F("Peak, held", "14.0 A, 10.8 A on circuit B", "model"),
          F("The laser's cord", "a molded C13 (part five)", "source")],
         gap="Open with Facilities: which CB 154 circuit carries B (chapter 5)", prs=[500],
         src="install/power.md short answer (PR 500); jan4.csv L1 (PR 500 A494-7) note (BASE21)", v21="changed")
    # ---- field cables
    sec("Field cables")
    reel_rows = [[r[0], r[1][:34], r[2][:30], r[3], r[4], r[5]] for r in REELS]
    beat("Field cables from five reels",
         f"The new multicores are cut from five reels, all from AutomationDirect. Each cable's length is its route "
         f"plus its run inside the cabinet, times 1.05, plus 300 millimeters. Measure each route on the machine "
         f"before cutting: the 18 core reel has only {SPARE18} millimeters to spare.",
         tbl("The five reels (PR 506 §3.1): need and bought, mm", ["Reel", "Cable", "For", "Need", "Bought", "Row"],
             reel_rows, ["model"] * len(reel_rows), full=True),
         min_s=10, prs=[506], src="wiring/README.md §3.1 (PR 506)")
    beat("The field cables, each with its gland",
         "Every field cable now has a route, a length and a gland: the oxygen instruments, four valve cords, the laser's "
         "status cable, the scan controller's two, the water flow switch and two more thermocouples. Since the review, "
         "that flow switch sits on the laser's water line, not the head's return. The scope's leads and the serial link "
         "stay outside the cabinet.",
         rimg(f"{FTR}/img/electrical/cables.png", "cable routes, cad/out/electrical.md (as drawn before PR 506)"),
         [F("Field cables", f"{len(FC)} rows", "model"), F("Rule", "(route + inside) × 1.05 + 300 mm", "source"),
          F("Off-cabinet", "scope × 6, serial link", "model"), F("v1 gap", "answered by PR 506", "source"),
          F("The water cable", "its switch moves to the laser's line, X3:17", "source")],
         prs=[506], src="wiring/out/field-cables.csv, off-cabinet-cables.csv (PR 506); rubber-duck-dec18.md §5 (BASE21)",
         v21="changed")
    beat("Shields: one end only",
         "Every shield lands at the cabinet end only, on the shield bar, bonded to earth, through its gland. At the "
         "far end it's cut back and left unconnected. Signal cables run in their own duct, apart from mains and the "
         "heater bus.",
         rimg(f"{FTR}/img/electrical/cabinet-panel.png", "cad/ft_electrical.py: the back panel and ducts"),
         [F("Shield bar", "bonded to X1:12 PE", "source"), F("Far end", "cut back, not connected", "source"),
          F("Rule", "electrical.md §7", "source"), F("Check", "no shield to any core")],
         prs=[506], src="wiring/README.md §3.4 (PR 506)")

    # ============================================================================================ scan controller
    sec("Scan controller")
    beat("The scan controller board",
         "Part two: the scan controller board. A Pico 2 speaking XY2-100 to the galvo head, in place of the RTC4 card "
         "and its Windows PC.",
         title("The scan controller board", "A Pico 2 speaking XY2-100 to the galvo, in a Hammond 1590D at P3; "
               "the RTC4 as returnable insurance"))
    beat("Three jobs on one board",
         f"This is the scan controller as routed: a Pico 2 on a four layer board, {SC_WH[0]} by {SC_WH[1]} millimeters. It "
         f"drives the hurrySCAN 25 head over isolated RS-422, gates the laser behind two hardware watchdogs and a gate "
         f"permit, and sets the laser's power with an isolated 0 to 10 volt output.",
         rimg(f"{SCK}/kicad/renders/hero-iso.png", "kicad/renders/hero-iso: the routed board (model)"),
         [F("Board", f"{SC_WH[0]} × {SC_WH[1]} mm, 4 layers", "source"), F("MCU", "Pico 2 (RP2350), socketed", "source"),
          F("Head", "XY2-100 over RS-422", "source"), F("Laser", "gate + 0-10 V, isolated", "source"),
          F("Built or measured", "nothing yet", "gap"), F("Replaces", "the RTC4 and a Windows PC", "source")],
         src="control/scan-controller/README.md (PR 555)")
    beat("Five boards from JLCPCB, bought Dec 18",
         f"Five were bought on December 18: rev A, assembled on the top side, with placement confirmation on. With "
         f"shipping, duties and fees they came to about ${BA30['paid_usd']}, and they're due {spoken_date(A30_IN)}, "
         f"in time for the board's bench gate on January 12. A custom build can't be returned.",
         rimg(f"{SCK}/kicad/out/jlc_live_pcba_2026-12-17.png", "JLC's live quote page, 2026-12-17; ordered Dec 18"),
         [F("Bought", f"{jday(BA30['bought'])}, 5 assembled, rev A", "source"),
          F("Paid", f"about ${BA30['paid_usd']}: ${A30_SPLIT[0]} boards, ${A30_SPLIT[1]} DDP", "source"),
          F("Arrives", f"{A30_IN} (vendor estimate)", "source"), F("Needed by", "Jan 12, the bench gate", "source"),
          F("Returns", "none: a custom build", "source"), F("Stackup", "JLC04161H-7628, 1.6 mm", "source")],
         src="control/scan-controller/README.md (PR 555); budget-35k/bought.csv A30 (BASE21)", v21="changed")
    beat("The head side: RS-422 to the hurrySCAN",
         f"The head side is isolated from the logic. {SC_XCVR} RS-422 transceivers with surge diodes drive the clock, "
         f"sync and three data channels down a 25 pin cable to the head. The board's socket and the head's are both "
         f"female, so the cable is male at both ends. The pinout is the same as the RTC4's head connector.",
         rimg(f"{SCK}/kicad/renders/block-head.png", "kicad/renders/block-head (model)"),
         [F("Transceivers", f"{SC_XCVR} × SP3485 + TVS", "source"), F("Connector J2", "DB-25 female, shell to chassis", "source"),
          F("Head's DIGITAL IN", "DB-25 female", "source"), F("Cable", f"DB-25 male to male, {CABLES[0]} m", "source"),
          F("Pairs", XY_PAIRS, "source")],
         prs=[556], src="scan-controller/README.md, design/spec.md; xy2-100/README.md (PR 556); jan4.csv L7 (BASE21)",
         v21="changed")
    beat("The XY2-100 frame",
         f"The protocol is old and simple: a {XY_FRAME[0]} megahertz clock and {XY_FRAME[1]} bit frames at {XY_FRAME[2]} "
         f"kilohertz, three control bits, sixteen data bits and a parity bit. On the Pico 2, one PIO state machine makes the "
         f"clock and data cycle-exact, with no CPU in the loop.",
         tbl("XY2-100 (open PR 556)", ["Field", "Value"], [
             ["Clock", f"{XY_FRAME[0]} MHz"], ["Frame", f"{XY_FRAME[1]} bits at {XY_FRAME[2]} kHz (10 µs)"],
             ["Control bits", "001"], ["Data", "16 bits, MSB first"], ["Parity", "even"],
             ["SYNC", "high for bits 0-18, low for bit 19"], ["Made by", "one PIO state machine at 30 MHz"],
             ["Frame jitter", "none: integer clock divider (simulated)"],
         ], ["source", "source", "source", "source", "source", "source", "source", "model"]),
         [F("Sources", "SCANLAB pin-out sheet, sigrok decoder", "source"), F("Pico 2", f"${XY_PICO}", "source"),
          F("Pins", "CLOCK 1−/14+, SYNC 2−/15+", "source")], min_s=9, prs=[556],
         src="control/xy2-100/README.md (PR 556)")
    beat("The link at 5 meters",
         f"The simulation drives that link down 2, 3.5 and 5 meters of cable. Even at 5 meters with the worst parts, "
         f"the eye at the head stays {EYE5[0]} volts tall and {EYE5[1]} nanoseconds wide, {SC_EYE[0]} times the "
         f"receivers' threshold. The cable to the head is {CABLES[0]} meters.",
         rimg(f"{SCK}/sim/spice/img/rs422_eyes.png", "sim/spice: the eye at 2, 3.5 and 5 m (simulated, ngspice)"),
         [F("Eye at 5 m, worst", f"{EYE5[0]} V, {EYE5[1]} ns", "model"), F("Margin", f"{SC_EYE[0]}× threshold", "model"),
          F("Cable", f"{CABLES[0]} m", "model"), F("Measured", "not yet", "gap")],
         src="scan-controller/sim/spice/README.md (PR 555)")
    beat("The head's two cables, as the review fixed them",
         f"The review found both of the head's cables under-specified. The XY2-100 cable is five twisted pairs under foil "
         f"and braid, male at both ends, with no ground pin. The power cable can't be "
         f"three 16 gauge cores, which won't go into a D-sub cup: it's a twelve core 20 gauge shielded cable, three cores "
         f"to a rail, about {PWR_DROP[0]} volts of drop at {PWR_DROP[1]} amps. The two 15 volt supplies get a reversed "
         f"diode across each output, and both come up from one switch.",
         img("v21-head-cables.png"),
         [F("XY2-100 cable", "5 pairs 24 AWG, foil + braid, DB-25 M-M", "source"),
          F("Power cable", "12 × 20 AWG shielded, 3 cores a rail", "source"),
          F("Drop at 6 A, 2.4 m", f"{PWR_DROP[0]} V", "model"),
          F("At the head's 6 A peak", f"{HDR_PEAK[0]} % of the pair's 8.4 A at its 15.3 V set point", "model"),
          F("Diodes", "2 × 15 A Schottky, about $1 each", "estimate"),
          F("Midpoint's earth bond", "not stated", "gap")],
         gap="Not stated: the ±15 V midpoint's earth bond (decide in PR 506 before the head's cable is made)",
         prs=[506], src="rubber-duck-dec18.md §8; jan4.csv L6, L7 (BASE21); wiring/README.md (PR 506)", v21="new")
    beat("The laser side: gate and power",
         f"The laser side is isolated too. A four pin plug carries the gate, 12 volts through 100 ohms, and the power "
         f"setting, 0 to 10 volts from a 16 bit DAC. On a reset, the simulation clamps the power input to {SC_CLAMP} "
         f"millivolts or less, with the gate off.",
         rimg(f"{SCK}/kicad/renders/block-laser.png", "kicad/renders/block-laser (model)"),
         [F("J3", "GATE+, GATE−, AOUT, AGND", "source"), F("Gate", "12 V through 100 Ω", "source"),
          F("Power", "0-10 V, DAC8551, 16 bit", "source"), F("On reset", f"≤ {SC_CLAMP} mV, gate off", "model"),
          F("Laser cable", f"{CABLES[1]} m", "model")],
         gap="Open on arrival: the 2015 laser's modulation and analog pins", prs=[556],
         src="scan-controller/design/spec.md; README.md (PR 555); PROTOCOL.md (PR 556)")
    beat("Four status inputs, never in the safety chain",
         "The field side reads four status inputs through optocouplers: the oxygen analyzer's alarm, the sample valve, "
         "SAFETY_OK and the host's heartbeat. They let the board refuse to fire, but they are never part of the safety chain.",
         rimg(f"{SCK}/kicad/renders/block-field.png", "kicad/renders/block-field (model)"),
         [F("J4", "IN1-IN4 and 0V_F", "source"), F("Couplers", "EL357N, CTR ≥ 50 %", "source"),
          F("IN3", "SAFETY_OK: stops the list, refuses ARM", "source"), F("IN4", "heartbeat ≥ 20 Hz", "source")],
         src="scan-controller/design/spec.md; README.md (PR 555)")
    x4r = [[f"X4:{n}", sig.split(":")[0].split(" (")[0], to] for n, sig, to in X4]
    beat("X4:27 to 32: where the cabinet meets the board",
         "In the cabinet, six terminals on X4 are the scan controller's. Four carry the status inputs and two its 24 "
         "volt supply, through two new glands in the cabinet's right side: a twelve core shielded cable for the status, "
         "and a five core for the power.",
         tbl("X4:27-32 to the scan controller (PR 506 §3.8)", ["Terminal", "Signal", "To the board"], x4r,
             ["model"] * len(x4r)),
         [F("Status cable", "12 cores, shielded, M20", "model"), F("Power cable", "5 cores, M16", "model"),
          F("Heartbeat adapter", "issue 549's choice", "gap")],
         gap="Open: the USB GPIO adapter that makes the host heartbeat (issue 549)", min_s=8, prs=[506],
         src="wiring/README.md §3.8; out/core-maps.csv (PR 506)")
    beat("The gate permit",
         f"The gate permit is logic with no code. Three permits must all be true: oxygen under the trip with the sample valve "
         f"open; the host's heartbeat, within about {SC_HB} milliseconds; and no single gate-on past {SC_DWELL[0]} "
         f"milliseconds, or {SC_DWELL[1]} with a jumper. Once dropped, it latches until a person resets it. The Pico can read "
         f"it, never drive it.",
         rimg(f"{SCK}/kicad/renders/block-permit.png", "kicad/renders/block-permit (model)"),
         [F("P1", "O₂ OK and sample valve open", "source"), F("P2", f"host heartbeat, about {SC_HB} ms", "source"),
          F("P3", f"dwell timer, {SC_DWELL[0]} ms ({SC_DWELL[1]} with JP2)", "source"), F("Latched", "until RESET", "source"),
          F("Fail-safe", "no power, no gate", "source")],
         src="scan-controller/README.md; custom-control/gate-permit-board.md (PR 555, 553)")
    beat("Two watchdogs drop the gate",
         f"Two hardware watchdogs sit under the firmware. If the frames stop, the gate drops {SC_GATE[0]} "
         f"microseconds later. If the firmware hangs, it drops in {SC_GATE[1]} milliseconds. The simulation runs both "
         f"across every corner of the parts' tolerances, and neither trips early.",
         rimg(f"{SCK}/sim/spice/img/gate_watchdog_summary.png", "sim/spice: trip times at every corner (simulated)"),
         [F("Frames stop", f"{SC_GATE[0]} µs", "model"), F("Firmware hangs", f"{SC_GATE[1]} ms", "model"),
          F("Frame period", "10 µs", "source"), F("Heartbeat", "toggled every 1 ms", "source"),
          F("Measured", "not yet", "gap")], src="scan-controller/README.md, sim/spice/README.md (PR 555)")
    beat("The firmware: lists checked, never clamped",
         f"The firmware works like the RTC4. The host loads a layer as a list over USB, and the board checks it against a "
         f"limits block in flash, refusing, never clamping, a list that breaks one. {HOST_TO} milliseconds without the host "
         f"stops it. It's tested on the host and in simulation, but it hasn't run on hardware yet.",
         tbl("The firmware (open PR 556)", ["What", "How"], [
             ["Link to the Pi 5", "USB CDC-ACM; no Wi-Fi in the path"], ["Packets", "COBS-encoded, 0x00 at the end"],
             ["A layer", "one list, checked at LIST_END"], ["Out of limits", "refused with a NAK, never clamped"],
             ["Limits block", "128 bytes in flash; writes need JP1"], ["Host watchdog", f"{HOST_TO} ms"],
             ["RP2350 watchdog", f"{MCU_WD} ms, fed while frames advance"], ["Power codes", "0-65535, 16-bit DAC"],
         ], ["source", "source", "source", "source", "source", "source", "source", "source"]),
         [F("Status", f"{STATUS_HZ} Hz while armed", "source"),
          F("Tests", f"{XY_TESTS[0]} + {XY_TESTS[1]} + {XY_TESTS[-1]}, on the host", "model"),
          F("Requirements", f"{XY_REQ[0]} of {XY_REQ[1]} done, {XY_REQ[2]} partial", "source"),
          F("Calibration", f"{CAL_PTS[1]} µm RMS, {CAL_PTS[0]} points", "model"),
          F("On hardware", "not yet", "gap")],
         gap="Not run on hardware yet: the firmware (open PR 556)", min_s=9, prs=[556],
         src="control/xy2-100/PROTOCOL.md, README.md (PR 556)")
    beat("Flexibility at the top, limits at the bottom",
         "The board is one layer of a stack. The supervisor checks each program in Python, the firmware again in the card's "
         "units, and the gate permit checks oxygen, the host and the dwell in logic. Under it all, the safety relay cuts both "
         "laser loops in hardware. People's safety never runs through code.",
         img("control-layers.png"),
         [F("L2", "ftctl: limits file, envelope", "source"), F("L1", "Pico 2 firmware: card-unit limits", "source"),
          F("L0", "gate permit; G9SE chain", "source"), F("Rule", "limits enforced at least twice", "source")],
         src="control/custom-control/README.md §3 (PR 553)")
    beat("The Hammond 1590D enclosure",
         f"The board goes in a Hammond 1590D, a die-cast aluminum box, {ENC_DIM[0]} by {ENC_DIM[1]} by {ENC_DIM[2]} "
         f"millimeters, with a bent hood over the plugs that carries the glands. BYU cuts and bends it in about four hours. "
         f"All its parts come to ${ENC_COST}.",
         rimg(f"{SCK}/enclosure/img/enclosure-exploded.png", "enclosure/img: lid, board on standoffs, box, hood (model)"),
         [F("Box", f"Hammond 1590D, ${ENC_BOX}", "source"), F("Outside", f"{ENC_DIM[0]} × {ENC_DIM[1]} × {ENC_DIM[2]} mm", "source"),
          F("All parts", f"${ENC_COST}", "source"), F("Shop", "about 4 h by hand", "estimate"),
          F("Who", "BYU cuts and bends")], src="scan-controller/enclosure/README.md (PR 555)")
    beat("Inside the box",
         "Inside, the board sits on four M3 standoffs, its connector edge at the hood. The DB-25's braid is bonded all "
         "the way around at the box, and the three pluggable terminals face the glands.",
         rimg(f"{SCK}/enclosure/img/enclosure-inside.png", "enclosure/img: lid off (model)"),
         [F("Standoffs", "4 × M3 × 8", "source"), F("Board", f"{SC_WH[0]} × {SC_WH[1]} mm", "source"),
          F("Glands", "M16 in the hood", "source"), F("Hottest point", f"{SC_HOT[0]} °C in {SC_HOT[1]} °C air", "model")],
         src="scan-controller/enclosure/README.md; README.md (PR 555)")
    beat("At P3, where the PC stood",
         f"The box sits on the bench where the PC tower stood, position P3. In the model it clashes with nothing "
         f"FT-1 keeps, and it keeps the PC's cable routes: {CABLES[0]} meters to the head and {CABLES[1]} to the laser.",
         rimg(f"{SCK}/enclosure/img/placement-P3-close.png", "enclosure/img: the box at P3 (model)"),
         [F("Clashes", f"{ENC_CLASH} with what stays", "model"), F("To the head", f"{CABLES[0]} m", "model"),
          F("To the laser", f"{CABLES[1]} m", "model"), F("Other spots", "P1 doesn't fit; P4 on the gantry", "model")],
         src="scan-controller/enclosure/README.md; sim/fields/README.md (PR 555)")
    beat("Noise at P3",
         f"P3 is near the cabinet's switching supplies, so the field simulation checks every critical net there. In the box, "
         f"with a braided cable, each keeps at least {SC_NOISE} decibels below its threshold. Without the box, two would not.",
         rimg(f"{SCK}/sim/fields/img/noise_p3.png", "sim/fields: margins at P3 with and without the box (model)"),
         [F("Worst net, in the box", f"≥ {SC_NOISE} dB", "model"), F("Others", "≥ 55 dB", "model"),
          F("Cable", "braid bonded 360°", "source"), F("Measured", "not yet", "gap")],
         src="scan-controller/sim/fields/README.md (PR 555)")
    beat("The RTC4: a fallback, not bought",
         f"No RTC4 card and no Windows PC were bought on December 18, so the scan controller board is the only thing "
         f"that can drive the head. If the board misses its January 12 bench gate, a used RTC4 is bought then, about "
         f"${RTC4_340[0]} to ${RTC4_LIST[0]} and about a week to find and ship, and it goes in CAEDM's PC or a refurbished "
         f"OptiPlex at about ${float(OPTIPLEX):.0f}. "
         f"The same 25 pin cable moves to the card, and two later cables come back: K3 to the card's hardware stop, and "
         f"the PC's link to the Pi.",
         rimg(f"{FTR}/img/electrical/pc.png", "the PC and its RTC4 as drawn: neither is bought (the fallback)"),
         [F("Bought Dec 18", "no RTC4, no PC", "source"),
          F("If Jan 12 is missed", "a used RTC4, about a week to find and ship", "source"),
          F("December's listings", f"${RTC4_340[0]} ({RTC4_340[1]}), ${RTC4_LIST[0]} + ${RTC4_LIST[1]} (Dec 11)",
            "source"),
          F("A PC", f"CAEDM's at $0, or an OptiPlex ${OPTIPLEX}", "source"),
          F("PR 556, option b", f"about ${RTC4_B[0]} from Shenzhen + a PC: {RTC4_B[1]} weeks", "source"),
          F("Head cable", "the same DB-25", "source")],
         gap="Only the board can drive the head: no RTC4 or PC was bought (review §8; budget-35k row 15)",
         prs=[506, 556, 561], src="budget-35k/bought.csv, budget-35k/README.md row 15, rubber-duck-dec18.md §8 "
                                  "(BASE21); wiring/README.md §3.8 (PR 506); xy2-100/README.md §7 (PR 556)",
         v21="changed")
    beat("The Jan 12 bench gate, with no RTC4 to compare",
         f"Pull request 556 wrote the gate around the RTC4: reproduce its frames bit for bit. With no card to copy, the "
         f"board passes if its frames decode cleanly with sigrok's XY2-100 decoder on a logic analyzer, a command of "
         f"plus or minus 1,000 moves the spot about {GOTO_MM} millimeters, it reads the head's status bits, Power OK, "
         f"Temp OK and Pos Ack, it traces the calibration grid with the guide beam, and it drops the gate on all three "
         f"watchdog tests: {WD_TESTS}. Then the head is driven from the board on a bench lash-up by "
         f"{spoken_date(LASHUP)}, inside its return window.",
         lst("The gate, Jan 12, without RTC4 frames", [
             (f"PR 556's step 1: {GATE556[0]}", "no card: dropped", "gap"),
             ("Frames decode cleanly: sigrok's XY2-100 decoder", "logic analyzer", "source"),
             (f"A command of ±1000 moves the spot about ±{GOTO_MM} mm", "PROTOCOL §6", "source"),
             ("Reads the head's status bits: PowerOK, TempOK, PosAck", "PROTOCOL §6", "source"),
             ("Traces the calibration grid with the guide beam", "PR 556 §7", "source"),
             (f"Gate drops on: {WD_TESTS}", "PR 556 §7", "source"),
             ("Then drive the head from the board on a bench lash-up", f"by {LASHUP}", "source"),
             ("The head's eBay return window closes", HEAD_WIN, "model"),
         ]),
         [F("Pass mark", "PR 556's checks, less the RTC4 copy", "source"),
          F("Float to S1's checks", f"{GATE_FLOAT} working days (to Thu Jan 21)", "model"),
          F("If it misses", f"a used RTC4, ${RTC4_340[0]}-{RTC4_LIST[0]}, about a week", "source"),
          F("Rank in the audit", "33 of 84", "source"),
          F("PR 561's audit (CTL-35)", AUD["CTL-35"]["check_status"], "gap")],
         gap="Unverified until Jan 12: the board's bench gate, now with no RTC4 to compare (PR 561, CTL-35)",
         min_s=12, prs=[556, 561],
         src="xy2-100/README.md §7, PROTOCOL.md §6 (PR 556); assumptions.csv CTL-35 (PR 561); "
             "rubber-duck-dec18.md §1, §8 (BASE21)", v21="changed")

    # ============================================================================================ piston and hopper
    sec("Piston and hopper board")
    beat("The piston and hopper board",
         "Part three: the piston and hopper board, the screw drive's wiring, and how a build module names itself.",
         title("The piston and hopper board", "A second Pico 2 for the screw piston and the vibrator; the module ID"))
    beat("What the board does",
         "The second board is also a Pico 2. It drives the screw piston's closed-loop driver with step and direction, pulses "
         "the hopper's vibrator, and measures currents with Hall sensors. It replaces a Teensy, a perfboard and the "
         "vibrator's relay.",
         img("phb-block-left.png"),
         [F("MCU", "Pico 2 (RP2350), socketed", "source"), F("Size", f"about {PHB_SIZE[0]} × {PHB_SIZE[1]} mm, 4 layers", "estimate"),
          F("Mount", "printed DIN carrier in the cabinet", "estimate"), F("Replaces", "Teensy 4.1 + perfboard + relay", "source"),
          F("Netlist", f"{PHB_NET[0]} parts, {PHB_NET[2]} nets", "model")], src="control/custom-pcbs/README.md (PR 554)")
    beat("Four domains, one barrier",
         "Its logic runs on the Pi's ground. Across an isolation barrier are three field domains: 24 volts for the switches, "
         "12 for the vibrator's H-bridge, and the stage's 48 volts, passing through with a Hall sensor, a 3 amp fuse and a "
         "surge diode on each feed.",
         img("phb-block-right.png"),
         [F("Isolated supply", "URB2405S-6WR3, 6 W", "source"), F("24 V", "switches, ISO1212 inputs", "source"),
          F("12 V", "DRV8876 H-bridge", "source"), F("48 V", "2 feeds, 3 A fuse + 58 V TVS", "source"),
          F("Hall sensors", f"ACS724, ±{PHB_HALL} A", "source")], src="control/custom-pcbs/README.md (PR 554)")
    beat("The Pico 2 and the driver",
         "A buffer drives the closed-loop driver's opto inputs, pulse, direction and enable, single ended at 5 "
         "volts. So the driver's S3 switch has to be set to 5 volt inputs before it's wired: 24 is its default. "
         "Its alarm and brake outputs come back to the Pico.",
         img("phb-sch-logic.png"),
         [F("Buffer", "SN74ACT126", "source"), F("Driver", "CL42T: PUL, DIR, ENA", "source"),
          F("Set first", "the CL42T's S3 to 5 V", "source"), F("Back", "ALM, BRK", "source"),
          F("Plugs", "J8, J10: 3.81 mm, 6-way", "source")], src="control/custom-pcbs/README.md (PR 554)")
    beat("A watchdog, but not a safety function",
         f"A supervisor chip resets the Pico if its heartbeat stops for {PHB_WD} seconds, and a Pi that goes quiet for "
         f"{PHB_QUIET} seconds stops the piston. None of this is a safety function. And the board has no layout yet: no "
         f"KiCad project and no Gerbers.",
         lst("The piston and hopper board's state (PR 554)", [
             ("Watchdog: TPS3823 resets the Pico", f"{PHB_WD} s", "source"),
             ("Pi quiet during a move: stop and brake", f"{PHB_QUIET} s", "source"),
             ("A safety function", "none", "source"),
             ("Schematic", "drafted, three sheets", "model"),
             ("KiCad project, layout, Gerbers", "not yet", "gap"),
             ("5 PCBs, 2 assembled", f"${PHB_COST}", "estimate"),
             ("Its own budget run", f"${PHB_BUDGET}, pass", "source"),
         ]),
         [F("Heat", "about 1 W, in the cabinet", "estimate"), F("Order by", "about Dec 22", "estimate")],
         gap="Not designed yet: the piston and hopper board's layout and Gerbers", min_s=8,
         src="control/custom-pcbs/README.md (PR 554)")
    a09, a12, a13, a14 = ADDS["A09"], ADDS["A12"], ADDS["A13"], ADDS["A14"]
    beat("The screw drive's motor and switches",
         f"The screw drive comes as a kit: a closed-loop NEMA 17 motor with a 1000 line encoder, and its driver. Two "
         f"inductive switches, home at the top of the travel and over-travel, plug in on 2 meter cables, and the motor takes "
         f"flexible four core cable.",
         rimg("desktop-lpbf/fast-track/video/every-step/ch0/assets/iso-below.png",
              "build-modules (open PR 562): FT-1 from below, the screw drive at the bottom of its stroke"),
         [F("Motor kit", f"NEMA 17, 52 N·cm, CL42T, ${a09['unit_usd']}", "source"),
          F("Switches", f"2 × M8 prox, ${a12['unit_usd']} each", "source"),
          F("Sensor cables", f"2 × 2 m, ${a13['unit_usd']} each", "source"),
          F("Motor cable", f"CM-20, ${a14['unit_usd']}/m", "source"), F("Homes", "up, to the top switch", "source")],
         gap="Not drawn: the motor and encoder plug's pinout (PR 562 has none)", prs=[562],
         src="build-modules/base/adds.csv A09-A14; README (PR 562); custom-pcbs README (PR 554)")
    beat("Module ID: a resistor in the plug",
         f"Each build module names itself. Its plug carries a 1 percent resistor, read on the Pi's analog board through a "
         f"{g(ID_PULL / 1000)} kilohm pull-up from {g(ID_V)} volts. Within {ID_TOL:.0%} of a module's value, that's the "
         f"module. An open plug reads {g(ID_V)} volts: no module, and nothing moves or heats. The plug's six pole block keeps "
         f"the ID pair away from the heater leads.",
         img("module-id.png"),
         [F("Plug", "3 Powerpole PP15/45 pairs + 2 mini type K", "source"), F("Read on", f"MCC 128 ch {ID_CH}", "source"),
          F("Pull-up", f"{g(ID_PULL / 1000)} kΩ from {g(ID_V)} V", "source"), F("Fault", "MODULE_MISMATCH, before the purge", "source"),
          F("Plug parts", f"${PLUG_USD}, carriage + 3 sides", "source")],
         gap=f"Open PRs disagree: PR 517 also puts its box-pressure transmitter on MCC 128 ch {G16_CH}",
         prs=[562, 517], src="build-modules/README.md; control/ftctl/modules.py (PR 562); gas-monitoring README (PR 517)")
    # ============================================================================================ safety chain
    sec("Safety chain")
    beat("The safety chain",
         "Part four: the safety chain. The station, the lid, the beam tube, four temperature switches and the stack "
         "light, all through one safety relay.",
         title("The safety chain", "Station, lid, beam tube, 75 °C switches, the safety relay, the stack light"))
    beat("Two channels, one safety relay",
         "The chain is two channels, each through one contact of every device in series: the emergency stop, the key, the "
         "lid, both beam-tube switches, and the 75 degree switches. The safety relay closes the laser's two loops only when "
         "both channels are closed and a person presses reset.",
         img("safety-chain.png"),
         [F("Safety relay", "Omron G9SE-201, PL e", "source"), F("Channel 1", "T11-T12", "source"),
          F("Channel 2", "T21-T22", "source"), F("Outputs", "13-14, 23-24: laser loops", "source"),
          F("Status", "X1: SAFETY_OK", "source")], prs=[506],
         src="wiring/out/core-maps.csv (PR 506); control/README.md §2.1")
    beat("The 24 volt ladder",
         "Here is the whole chain as a ladder. Both channels from the relay's own test outputs, the reset, the two "
         "laser loops, the status output to K3 and the Pi, and the laser's remote start and remote key.",
         img("pr500-ladder-chain.png"),
         [F("Chain", "from the G9SE's T11/T21, not the rail", "source"), F("Reset", "SAFETY RESET (NO)", "source"),
          F("Loops", "laser pins 1-4 and 2-3", "source"), F("Remote key", "laser pins 8-9", "source")],
         prs=[500], src="control/diagrams/interlock-ladder (PR 500)")
    st = [r for r in CM if r["cable"] == "station"][:10]
    beat(f"The interlock station: {N_STATION} cores",
         f"The interlock station holds the emergency stop, the key, the blue reset and the lamp. Its cable is now "
         f"{N_STATION} cores, cut from the same reel as the lid's and the gantry trunk's.",
         clip(4, 195.1, 219.9, 2.0),
         [F("Cable", f"{N_STATION} × 20 AWG, Lapp OLFLEX 190", "source"), F("Reel", "L602018-1, 24 ft", "source"),
          F("Gland", "M20, BMSPX-23-W", "source"), F("START", "a third button, FB3W-512Z box", "source"),
          F("Core map", "out/core-maps.csv", "model")], prs=[506],
         src="wiring/out/core-maps.csv, field-cables.csv (PR 506); v1 clip")
    beat("Station cable, core by core",
         "The core map gives each core's job: the terminal it lands on in the cabinet, and the contact at the far end. Inside "
         "the station, short links join the emergency stop to the key in each channel.",
         tbl("Station cable, cores 1-10 (PR 506)", ["Core", "Cabinet end", "Station end"],
             [[r["core"], r["cabinet_end"][:34], r["far_end"][:30]] for r in st], ["model"] * len(st)),
         [F("Cores", f"{N_STATION}", "model"), F("Links", "0.5 mm² inside the station", "source"),
          F("Spares", "coiled, not landed", "source")], min_s=10, prs=[506], src="wiring/out/core-maps.csv (PR 506)")
    beat("The stack light's plate",
         "The stack light goes on the back right gantry post, on a small plate: 3 millimeter aluminum, 85 by 50, with "
         "three holes for the light's base and three for the post. The first cut of this video showed this mount as "
         "not designed.",
         img("d-stack-plate.png"),
         [F("Light", "PATLITE LR4, red, amber, green", "source"), F("Plate", "3 mm 6061, 85 × 50 mm", "model"),
          F("Post", "80/20 45-4545", "source"), F("Cable", "5 × 20 AWG, M16", "model"), F("v1 gap", "answered by PR 506", "source")],
         prs=[506], src="wiring/drawings/stack-light-plate; README.md (PR 506)")
    beat("The lid switch",
         "The lid switch is an Omron safety switch on the box's front wall, its key on a bracket on the door's top. Its two "
         "normally closed contacts go into the chain, and its normally open one to the Pi as LID_CLOSED.",
         img("d-lid-switch.png"),
         [F("Switch", "Omron D4NS-4CF, M20 entry", "source"), F("Key", "D4DS-K1 on the door's top", "source"),
          F("Body screws", "0.5-0.7 N·m", "source"), F("Key screws", "2.4-2.8 N·m", "source"),
          F("Insert force", "≤ 15 N", "source")], prs=[506], src="wiring/drawings/lid-switch-*; BENCH-TESTS.md §1 (PR 506)")
    beat("Two beam-tube switches",
         "The beam tube gets two of the same switches, one for each half-shell, on a bracket hung from the lens "
         "collar. Each half-shell carries its own key arm, so taking off either half opens both channels. Both "
         "switches wire to J1, a junction box on the gantry.",
         img("d-tube-switch.png"),
         [F("Switches", "2 × D4NS-4CF at the +y seam", "source"), F("Bracket", "3 mm 5052-H32", "model"),
          F("Key arms", "one per half-shell", "model"), F("Wiring", "J1 on the gantry", "model"),
          F("Check", "either half off opens the chain", "source")], prs=[506],
         src="wiring/drawings/tube-switch-*; BENCH-TESTS.md §1 (PR 506)")
    beat("Four 75 °C switches",
         "Four bimetal switches open at 75 degrees: two on the window ring, screwed into two M3 taps in its top face, "
         "and two on the beam tube, on saddles in its channels. They have no spare contact, so the thermocouple next "
         "to each pair names which one opened.",
         img("d-temp-switch.png"),
         [F("Switch", "Sensata-Airpax 67L075, SPST-NC", "source"), F("Opens", "75 ± 5 °C, resets 50 °C", "source"),
          F("Rating", "0.5 A at 48 V DC", "source"), F("Bench test", "heat the tab, as the machine will", "source"),
          F("M3 torque", "0.5 N·m", "estimate")], prs=[506], src="wiring/drawings/ts-*; BENCH-TESTS.md §2 (PR 506)")
    beat("Bench-test the switches first",
         "Every switch is bench tested before it goes on, one line in the build log for each: the safety switches' contacts, "
         "resistance, forces and opening travel, and each temperature switch heated on a block until it opens.",
         lst("Bench tests (PR 506's BENCH-TESTS.md)", [
             ("Key out: 11-12 and 21-22 open, 33-34 closed", "", "source"),
             ("Key in: 11-12, 21-22 closed", "< 25 mΩ", "source"),
             ("Key insertion force", "≤ 15 N", "source"),
             ("Key extraction force", "≤ 30 N", "source"),
             ("Opens within the first 10 mm of withdrawal", "", "source"),
             ("A screwdriver instead of the key", "contacts stay open", "source"),
             ("20 cycles at 24 V, 10 mA", "no missed state", "source"),
             ("67L075 on a heated block: opens, then resets", "75 ± 5, 50 °C", "source"),
         ]),
         [F("Tools", "milliohm meter, force gauge, hot plate"), F("Log", "one line a test", "source")], min_s=9,
         prs=[506], src="wiring/BENCH-TESTS.md §1-2 (PR 506)")
    beat("One input per safety contact",
         "The safety relay only says the chain is open. To name the device, open PR 510 reads each one's spare contact on its "
         "own input, and the wiring run reserves terminals for them. The catch is the key: its switch takes three contact "
         "blocks, and all three are used.",
         tbl("Per-contact inputs (PR 510's contacts.py; PR 506's X4)", ["Input", "What it reads"],
             [[k, v[:60]] for k, v in CONT.items()] + [["X4:24-26", "reserved: tube NO, E-stop NO, KEY_ON"],
                                                       ["U12", "an 8-input Modbus module on the door, later"]],
             ["source"] * 4 + ["model", "estimate"]),
         [F("Fault", "INTERLOCK_OPEN, naming the device", "source"), F("KEY_ON", "no free contact block", "gap")],
         gap="Open: KEY_ON has no free contact block on the key switch (PR 506 §2.4)", min_s=9, prs=[510, 506],
         src="control/ftctl/contacts.py (PR 510); wiring/README.md §2.4 (PR 506)")
    beat("Which way LID_CLOSED reads",
         "A finding for the reviewers. PR 506's bench note says the switch's open contact is closed with the key out, so "
         "LID_CLOSED reads on with the lid open. PR 510's code reads it the other way. The first bench test of a real switch "
         "settles it.",
         lst("LID_CLOSED's polarity", [
             ("D4NS's NO, 33-34: closed with the key out", "PR 506", "source"),
             ("So LID_CLOSED is on with the lid open", "PR 506", "source"),
             ("ftctl reads LID_CLOSED low = lid open", "PR 510", "source"),
             ("Settled by bench test step 1.1", "on arrival", "gap"),
         ]),
         [F("Newer, more specific", "PR 506's bench note", "source"), F("Tell", "the supervisor run, PR 510", "source")],
         gap="Open PRs disagree: LID_CLOSED's polarity (PR 506 vs PR 510)", min_s=7, prs=[506, 510],
         src="BENCH-TESTS.md §1 (PR 506); contacts.py (PR 510)")
    beat("Performance level: PL c as drawn",
         f"PR 500 rated the chain by the standard's method. As drawn, the lid, beam tube and emergency stop reach "
         f"performance level {PL_DRAWN[0]}, not the {PL_DRAWN[1]} they need, and the key {PL_DRAWN[2]}. A relay of its own "
         f"for each tube switch lifts them to {PL_DRAWN[1]}, for ${PL_DOLD2}, and the budget has ${PL_LEFT} left. The laser "
         f"stops within {PL_RESP[0]} milliseconds of the chain opening.",
         tbl("Performance levels (PR 500's safety-pl.md)", ["Function", "As drawn", "Needs"], [
             ["SF1 lid open → emission off", PL_DRAWN[0], PL_DRAWN[1]], ["SF2 beam tube off", PL_DRAWN[0], PL_DRAWN[1]],
             ["SF3 E-stop", PL_DRAWN[0], PL_DRAWN[1]], ["SF4 key", PL_DRAWN[2], "—"],
             [f"Fix: one Dold LG5925 relay", f"${PL_DOLD}", "one tube switch"],
             [f"Fix: two, one per tube switch", f"${PL_DOLD2}", f"all to PL {PL_DRAWN[1]}"],
         ], ["model", "model", "model", "model", "source", "source"]),
         [F("G9SE-201", "PL e, Cat. 4", "source"), F("Cap left", f"${PL_LEFT}", "source"),
          F("Audit rank", "1 of 84 (CTL-12)", "source"),
          F("Stop", f"{PL_RESP[0]} ms: relay {PL_RESP[1]}, laser {PL_RESP[2]}", "source")],
         gap=f"Open: PL {PL_DRAWN[0]} as drawn against PL {PL_DRAWN[1]} required (PR 500; PR 561 CTL-12)", min_s=10,
         prs=[500, 561], src="install/safety-pl.md (PR 500); assumptions.csv CTL-12 (PR 561)")
    beat("K4: room oxygen cuts the argon",
         "The room oxygen monitor's alarm relay is in K4's coil circuit. If the room's oxygen falls to 19.5 percent, "
         "K4 drops and both argon valves close in hardware, whatever the Pi asks for. Every valve is normally "
         "closed: no power, no argon.",
         img("gas-ladder.png"),
         [F("Monitor", "Macurco OX-6, G-07", "source"), F("Alarm", "19.5 % O₂", "source"),
          F("K4 cuts", "G-01 main, G-02 low flow", "source"), F("Valves", "all normally closed", "source"),
          F("Height for argon", "0.3-0.45 m off the floor", "source")],
         gap=f"Mismatch: the room monitor's height for argon (PR 561, GAS-29: {AUD['GAS-29']['check_status']})",
         prs=[506, 561], src="control/io-list.csv G-07; wiring/README.md §3.5 (PR 506); GAS-29 (PR 561)")
    ls = [r for r in LASER_ST if r["core"].isdigit()][:9]
    beat("Laser status, remote key and START",
         "One shielded twelve core cable carries the laser's status, ready, supply active and emission, to the inputs and "
         "lamps, plus the remote key and the remote start. Four cores are spare. The laser's end stays open until its manual "
         "arrives. Its serial port, which turns the guide beam on, needs a U S B to R S 232 set that no list had.",
         tbl("laser_status, cores (PR 506)", ["#", "Cabinet end", "Signal"],
             [[r["core"], r["cabinet_end"][:30], r["signal"][:34]] for r in ls], ["model"] * len(ls)),
         [F("Cable", "12 × 20 AWG, shielded, M20", "source"), F("Laser end", "the generic 24-pin YLR map, a guide", "estimate"),
          F("Serial", "57,600 8N1 (PR 506)", "estimate"),
          F("USB-RS232 set", f"FTDI adapter, extension, null modem: ${RS232_RANGE}", "estimate"),
          F("PR 506's US232R-10", "0 in stock, 34 weeks", "source")],
         gap="Open on arrival: the 2015 laser's connector, pins and interlock wiring", min_s=9, prs=[506],
         src="wiring/out/core-maps.csv; README.md §3.3 (PR 506); rubber-duck-dec18.md §8, jan4.csv L1/C2 (BASE21)",
         v21="changed")
    beat("The interlock cable to the laser",
         "The safety relay's two outputs reach the laser's interlock socket on a four core shielded cable: 13 to 14 "
         "is loop one, 23 to 24 is loop two. These loops run on the laser's own 24 volts, which is why they are "
         "orange, and live even with the cabinet off. The listing's photos show the interlock and reset sockets as M12 "
         "type receptacles, but not their coding or pin count, so the mating plugs are bought after the unboxing. "
         "Never jumper the loops.",
         clip(4, 272.9, 275.0, 1.0),
         [F("Cable", "4 × 0.5 mm² + shield, M16", "source"), F("Loop 1", "G9SE 13-14", "source"),
          F("Loop 2", "G9SE 23-24", "source"), F("Color", "orange: the laser's own 24 V", "source"),
          F("INTERLOCK, RESET", "M12-type: coding and pins unknown", "gap"),
          F("Two mates", f"${M12_RANGE} each, after the photos", "estimate")],
         gap="Open on arrival: the INTERLOCK and RESET M12 receptacles' coding and pin count (review §8)",
         prs=[506], src="wiring/out/field-cables.csv; README.md §1 (PR 506); rubber-duck-dec18.md §8, jan4.csv L1 "
                        "(BASE21)", v21="changed")
    beat("The laser's rear panel: what plugs in",
         f"Here is everything that plugs into the laser's rear panel, as the review lists it. Mains comes in on an I E C "
         f"C14 inlet. The serial port takes the U S B set. The analog and modulation inputs take a lead from the scan "
         f"controller's gate and 0 to 10 volt plug: the laser has a 15 pin D-sub and a B N C, not the 25 pin plug the RTC4 era "
         f"assumed. The interlock and reset sockets wait on their coding. Read all of it the working day after the laser "
         f"lands.",
         img("v21-laser-panel.png"),
         [F("Mains", "IEC C14: a C13 cord, 15 A max", "source"),
          F("RS-232", f"DE-9, gender unknown: USB set ${RS232_RANGE}", "estimate"),
          F("Gate and 0-10 V", f"DA-15 + BNC lead, ${DA15_RANGE}", "estimate"),
          F("INTERLOCK, RESET", "M12-type, coding unknown", "gap"),
          F("Read on arrival", "rear-panel photos, Dec 29 - Jan 5", "source")],
         gap="Open on arrival: the laser's RS-232 gender and the M12 receptacles' coding",
         prs=[506], src="rubber-duck-dec18.md §8 (What to do 2-4), jan4.csv L1, L1/C2, L7 (BASE21)", v21="new")
    beat("Thermocouples on the window and tube",
         "Type K thermocouples sit next to the temperature switches, on the window ring and the beam tube, and run "
         "to the Pi's thermocouple board. The wiring run adds two more: the box air, and the stage body.",
         clip(4, 241.1, 246.5, 1.0),
         [F("MCC 134 ch 0", "window ring", "source"), F("ch 1", "beam tube", "source"), F("ch 2", "box air (new cable)", "model"),
          F("ch 3", "stage body (new cable)", "model"), F("Cable", "Labfacility XS-752-D", "source")],
         prs=[506], src="control/io-list.csv P-02; wiring/out/field-cables.csv (PR 506)")

    # ============================================================================================ heaters + 208 V
    sec("Heaters and the laser circuit")
    beat("Heaters and the laser's 208 volt circuit",
         "Part five: the heater circuit, its fuse, and the laser's 208 volt circuit on the machine side. The "
         "building side is chapter 5.",
         title("Heaters and the 208 V laser circuit", "F1 at 20 A, K1, K2 and the SSRs; the laser's cord and disconnect"))
    beat("The heater circuit",
         "The heaters run from their own 24 volt supply through F1, a pole of K1 and a pole of K2, then a solid state relay "
         "for each zone. K1 drops with the emergency stop or when the Pi takes HEAT_EN away; K2 drops, and latches, when the "
         "limit controller trips.",
         img("pr500-ladder-heat.png"),
         [F("Supply", "Mean Well HRP-600-24", "source"), F("F1", "20 A, B curve", "source"),
          F("K1", "E-stop 3rd contact + HEAT_EN", "source"), F("K2", "limit controller, latching", "source"),
          F("Zones", "plate and well block, 4 × 50 W each (T3)", "source")], prs=[500],
         src="control/diagrams/interlock-ladder (PR 500)")
    beat("F1: 15 amps was too small",
         f"FT-0's 15 amp fuse is too small for FT-1. With every heater on, the bus carries {F1_BUS} amps during warm-up. At "
         f"the cabinet's 45 degrees a 20 amp breaker carries {F1_45}, so that's {F1_PCT} percent. F1 becomes a 20 amp "
         f"breaker on 10 gauge, with each zone on 12 gauge through its own pole.",
         img("c-f1.png"),
         [F("Bus, warm-up", f"{F1_BUS} A", "source"), F("Held, T3", f"{F1_HELD} A", "model"),
          F("F1", "Eaton FAZ-B20-1-NA-L-SP, $29", "source"), F("At 45 °C", f"{F1_45} A ({F1_PCT} %)", "source"),
          F("Feed", "10 AWG; zones 12 AWG", "source")], prs=[500], src="install/power.md short answer (PR 500)")
    beat("K1, K2 and the solid state relays",
         f"Each heater zone gets its own pole of K1 and of K2. Each pole then carries {POLE[0]} amps of its {POLE[1]} "
         f"amp DC rating, {POLE[2]} percent, instead of nearly all of it. Both zone leads fit F1's load terminal.",
         clip(5, 710.7, 727.7, 2.0),
         [F("Per pole", f"{POLE[0]} A of {POLE[1]} A DC-1", "source"), F("Load", f"{POLE[2]} %", "source"),
          F("SSRs", "D1D20, one a zone", "source"), F("Heater legs", "12 AWG, not 16 AWG", "source")],
         gap="Open: bom-full's 16 AWG heater legs need 12 AWG or a 10 A breaker a zone (PR 500)", prs=[500, 506],
         src="install/power.md (PR 500); wiring/README.md §1.2 (PR 506)")
    beat("Heater harness and the bed's plug",
         "The heater and thermocouple harness runs from the cabinet's M25 gland to the module carriage, where the "
         "module plug from part three takes over.",
         clip(5, 128.6, 173.7, 3.0),
         [F("Harness", "heater pairs + 2 type K, sleeved", "source"), F("Gland", "M25, BM-ENX-23-W", "source"),
          F("Module end", "Powerpole + mini type K (PR 562)", "source")], prs=[506, 562],
         src="wiring/out/field-cables.csv (PR 506); build-modules README (PR 562)")
    beat("The laser's 208 volt circuit",
         f"The laser gets its own circuit: 208 volts, single phase, on a two pole breaker that Facilities is adding, "
         f"with a lockable disconnect near the machine. 220 or 240 would need a transformer, so 208 is the design "
         f"voltage. Facilities' estimate is about {say_usd(float(FAC_COST.replace(',', '')))} and a day, outside the "
         f"hardware cap, but it has no date yet. This one-line still shows 20 amps; the laser's cord now asks for 15.",
         img("pr500-power.png", "Drawn before the Dec 19 review: the chiller now draws 10.2 A or less, not 17.4 A, "
                                "and the laser's cord asks for 15 A", full=True),
         [], gap="Open with Facilities: the 208 V circuit's date, and a 15 A or 20 A breaker (the C13 cord)",
         prs=[500], src="install/power.md §2a; control/diagrams/power-single-line (PR 500); rubber-duck-dec18.md §1, "
                        "§8 (BASE21)", v21="changed")
    beat("The laser's cord: a C13, rated 15 A",
         f"The laser has an I E C C14 inlet, so its cord ends in a C13, and a C13 cord is rated 15 amps at most. Pull "
         f"request 500's 12 gauge cord with a locking 20 amp plug can't be made up with a C13, so that plug may go "
         f"unused. So ask Facilities for a 15 amp two pole breaker and a locking 15 amp receptacle, which the laser's 10 "
         f"amp label and IPG's 20 amp limit both allow, or get the electrician's written OK for a listed 15 amp cord set "
         f"on the planned 20 amp breaker. Buy the cord on the card the day Facilities names the receptacle. On 208 volts "
         f"the second leg lands on the neutral terminal, so both are live: read IPG's manual before first power.",
         lst("Circuit A, the machine side (review §8; PR 500)", [
             ("The laser's inlet: IEC C14", "listing photos", "source"),
             ("So a C13 cord: L-com PPA00017-6FT, 14 AWG", f"15 A 250 V, ${CORD_USD}", "source"),
             ("PR 500's 12/3 SJOOW + L6-20P: no C13 takes 12 AWG", f"${PLUG_USD20:.0f} plug may go unused", "source"),
             ("Ask Facilities: 15 A two-pole breaker + L6-15R", "label 10 A; IPG ≤ 20 A", "source"),
             ("Or the electrician's written OK: 15 A cord set on 20 A", "", "source"),
             ("Buy the cord on the card when Facilities names it", "an L6-15P or L6-20P end", "source"),
             ("Laser's current at 208 V", f"{LASER_A[0]} A typical, {LASER_A[1]} A max", "model"),
             ("Second leg on N: both terminals live; label 1/N/PE", "", "source"),
             ("Read IPG's manual before first power", "both lines fused, switched?", "source"),
         ]),
         [F("Receptacle and breaker", "Facilities' answer: not yet", "gap"),
          F("Off and lockout", "at the two-pole disconnect, S26 padlocks", "source"),
          F("Voltage at the laser", f"{LASER_V} V", "model"),
          F("Laser minimum", "200 V; 208 V is 4 % over", "source")],
         gap="Open with Facilities: a 15 A two-pole + L6-15R, or the electrician's OK for a 15 A cord on 20 A",
         min_s=12, prs=[500, 561],
         src="rubber-duck-dec18.md §8; jan4.csv L1 (new), L1 (PR 500 A494-7) (BASE21); install/power.md §2a (PR 500); "
             "THM-15 (PR 561)", v21="changed")

    # ============================================================================================ sensors
    sec("Sensors")
    beat("Sensors",
         "Part six: the sensors. Oxygen in the box and in the room, the box's pressure, the thermocouples, and the "
         "cooling water's flow switches.",
         title("Sensors", "Trace and room oxygen, box pressure, thermocouples, the cooling string; what's now and "
               "what's later"), v21="changed")
    io5, io6, io7 = IOL["G-05"], IOL["G-06"], IOL["G-07"]
    beat("Oxygen: three instruments, two now",
         f"Two oxygen instruments are in the now plan. The trace analyzer, bought used on December 18 and due "
         f"{spoken_date(G5_IN)}, reads the box in parts per million on a current loop, and its alarm contact "
         f"goes to the scan controller as O 2 OK. The room monitor, on the January 4 list, reads percent, and its alarm "
         f"relay drops K4. A third, a percent sensor on the exhaust, is later.",
         tbl("Oxygen instruments (io-list; PR 506 §3.5)", ["Tag: instrument", "Signal", "Phase"], [
             ["G-05: Alpha Omega Series 3000, trace", "4-20 mA on MCC 128 CH0; alarm to X4:27", "now"],
             ["G-07: Macurco OX-6, the room", "4-20 mA on CH2; relay NC in K4's coil", "now"],
             ["G-06: Macurco OX-6, the exhaust", "4-20 mA on CH1", "later"],
         ], ["source", "source", "source"]),
         [F("Trace range", "0-10,000 ppm", "source"), F("Room alarm", "19.5 % O₂", "source"),
          F("Cables", "12-core shielded, M20", "model"),
          F("AO3000", f"bought Dec 18, used, about ${BG5['paid_usd']}; due {G5_IN}", "source"),
          F("OX-6", f"Jan 4 list, ${float(J_OX6['price_each_usd']):.2f}", "source")],
         gap="Open on arrival: the AO3000's alarm setting", min_s=8, prs=[506],
         src="control/io-list.csv G-05..G-07; wiring/README.md §3.5 (PR 506); bought.csv G5, jan4.csv S4 (BASE21)",
         v21="changed")
    g24 = AUD["GAS-24"]
    beat("The trace analyzer's range",
         "The audit flags the trace analyzer. It reads 0 to 10,000 parts per million to within 100, while a layer starts "
         "below 1000 and trips at 1500. Its span gas and a spare cell are on the later list.",
         lst("Trace O₂ (PR 561 GAS-24; PR 517)", [
             ("Range", "0-10,000 ppm", "source"),
             ("Accuracy", "± 100 ppm (1 % FS)", "source"),
             ("A layer starts below", f"{g(GAS_CFG.o2_start_ppm)} ppm", cfgtag("o2_start_ppm")),
             ("A running layer trips above", f"{g(GAS_CFG.o2_trip_ppm)} ppm", cfgtag("o2_trip_ppm")),
             ("Audit status", g24["check_status"], "gap"),
             ("Span gas and regulator (G5b)", "later", "source"),
             ("Spare cell (G5c)", "later", "source"),
             ("Span check", f"every {SPAN} months", "estimate"),
         ]),
         [F("Unit", "used, from eBay", "source"), F("Audit rank", "54 of 84", "source")],
         gap="Mismatch: the analyzer's ±100 ppm against a 1000 ppm start (PR 561, GAS-24)", min_s=8, prs=[561, 517],
         src="assumptions.csv GAS-24 (PR 561); gas-monitoring README (PR 517); ftctl config.py")
    beat("Box pressure: a gauge on the panel",
         f"The box's pressure shows on a Magnehelic gauge on the panel, right of the flowmeter, so the operator sees it while "
         f"turning the needle valve. Its 0 to 10 inches of water, about {MAG} millibar, covers the relief and the door. A tap "
         f"high on the back wall feeds it.",
         img("panel-ft1.jpg"),
         [F("Gauge", f"Dwyer Magnehelic 2010, ${MAG_P}", "source"), F("Range", f"0-10 in. w.c. (0-{MAG} mbar)", "source"),
          F("Accuracy", "± 2 % FS (± 0.5 mbar)", "source"), F("Tap", "1/8 NPT bulkhead, back wall", "estimate"),
          F("Not on the door", "a line across the hinge kinks", "source")], prs=[506],
         src="wiring/GAS.md §6 (PR 506)")
    beat("Pressure transmitters: later",
         f"PR 517 adds electronic pressure readings, all later: transducers on the cylinder, a box transmitter that tees into "
         f"the gauge's line, and one across the HEPA, about {say_usd(float(GMON_ALL.replace(',', '')))} in all. Until then, "
         f"the operator reads the regulator's gauge and the Magnehelic.",
         tbl("Gas monitoring (open PR 517): later", ["Tag", "Part", "Price", "Until then"], [
             ["G2d", "ProSense SPTD25-20 + cable", f"${G2D[0]} + ${G2D[1]}", "the 25GX's inlet gauge"],
             ["G6b", "Dwyer MSX-W24-IN-LCD, box", f"${G6B}", "PR 506's Magnehelic"],
             ["G4b", "Dwyer MSX-W12-IN-LCD, HEPA", "$254.80", "the element's change point"],
             ["G5b", "span gas + regulator", "$120.99 + $409.95", "no span check"],
             ["C3b", "a second analog board, MCC 118", "$102.00", "—"],
         ], ["source", "estimate", "source", "source", "source"]),
         [F("All of it", f"about ${GMON_ALL}", "estimate"), F("Phase", "later, under the cap", "source")],
         min_s=9, prs=[517], src="gas-monitoring/README.md parts table (PR 517)")
    beat("The cooling string: WATER_OK, on the laser's line",
         f"The review's loop changed the cooling string. The chiller's alarm contact, closed while it runs without an "
         f"alarm, is in series with a half gallon a minute flow switch, which now sits in the laser's line after the "
         f"head's tee, not in the head's return. It's the same cable to the same terminal, 17 on X3. The booster's power "
         f"relay takes its control input from that loop, between the two, so a low tank or a pump fault stops the "
         f"booster before it runs dry.",
         img("v21-cooling-string.png"),
         [F("Flow switch", f"Gems FS-380 168433, 0.5 gpm, ${FS_USD}", "source"),
          F("Closes; opens", f"{FS_BAND[0]}-{FS_BAND[1]} L/min rising; {FS_BAND[2]}-{FS_BAND[3]} falling", "model"),
          F("Chiller's alarm", f"NO and NC, < {TEYU_CONTACT[0]} A, < {TEYU_CONTACT[1]} V (TEYU)", "source"),
          F("Booster relay", f"Digital Loggers IoT relay, ${DLR_USD}; motor {MOTOR_A} A", "source"),
          F("Booster dry", f"about {DRY_MIN} min allowed (Procon)", "source"),
          F("Power lost", "does the alarm contact open? Ask Boss", "gap")],
         gap="Not bought: the chiller (order by Wed Jan 6; chapter 5): does its alarm contact open on power loss?",
         prs=[506], src="rubber-duck-dec18.md §5 (interlock and gauges; What to do 7); jan4.csv A40, Digital Loggers, "
                        "A37 (BASE21); wiring/README.md §3.9, out/core-maps.csv water (PR 506)", v21="new")
    beat("The dump's flow switch: on the tap line",
         f"The beam dump now runs on tap water to the drain, apart from the chiller, so the laser's switch says nothing "
         f"about it. L11's flow switch moves to the dump's tap line, set at about {L11_SET} liters a minute, because the "
         f"Kentek wants {KENTEK_LPM[0]} or more above {KENTEK_LPM[1]} watts. It lands on a spare input of the "
         f"16-input board, for S2's mode in ftctl. Until ftctl reads it, read the dump's flow at each power step, with a "
         f"spinner or a timed bucket at the drain. And the start checklist reads the laser's own flow on its rotameter: "
         f"3.5 liters a minute or more.",
         img("v21-cooling-string.png"),
         [F("L11 switch", f"about {L11_SET} L/min, about ${float(J_L11['price_each_usd']):.0f}", "estimate"),
          F("Kentek, above 200 W", f"≥ {KENTEK_LPM[0]} L/min", "source"),
          F("Input", "a spare on C3's 16-input board", "source"),
          F("ftctl's S2 mode", "doesn't read it yet", "gap"),
          F("Laser's rotameter", f"≥ 3.5 L/min at start ({METER_RANGE.split(' (')[1].rstrip(')')} meter)", "source")],
         gap="Not written: ftctl reading the dump's flow switch (until then, read the flow at each power step)",
         prs=[], src="rubber-duck-dec18.md §5, §6 rows 6 and 10; jan4.csv L11, the flowmeter (BASE21)", v21="new")
    # ============================================================================================ gas
    sec("Gas")
    beat("Gas",
         "Part seven, the last: the gas. Once-through argon from a cylinder, the re-plumbed panel, the cross-flow "
         "nozzle and collector, the exhaust, the relief, and the purge.",
         title("Gas", "Once-through argon, the panel, the flow cap, the nozzle and collector, the relief, the purge"))
    oa, ok = OPT["A"], OPT["K"]
    beat("Once-through, from the cylinder",
         f"FT-1 runs its argon once through, from the cylinder over the bed to the building's exhaust. A T3 build takes about "
         f"{BUILD_M3} standard cubic meters, {ARG_CYL} size 300 cylinders. A recirculating loop would cut that to "
         f"{ok[2].replace('-', ' to ')}, but it needs a gas-tight blower, a dryer and a dust hazard review, so it waits.",
         img("c-argon.png"),
         [F("A T3 build", f"{oa[2]} std m³", "model"), F("Cylinders", f"{ARG_CYL} size 300", "model"),
          F("Argon", f"${ARG_PRICE[0]}-{ARG_PRICE[1]}/std m³", "source"), F("Loop", "later", "source"),
          F("Loop pays back", f"in {LOOP[2]} builds", "estimate")],
         src="analysis/argon/README.md; analysis/out/argon/options.md; README §3.4")
    beat("One cylinder now",
         "Here the base and an open PR disagree. The base keeps a second cylinder on a header, waiting on EHS. PR 517, newer, "
         "moves the header to later, so FT-1 starts with one cylinder, and a T3 build, at 1.6 cylinders, needs a change "
         "partway through.",
         clip(6, 343.6, 368.0, 2.0, "v4: two cylinders on a header, as drawn before PR 517"),
         [F("Now", "one size-300 cylinder (PR 517)", "source"), F("EHS ruling", "≤ 2 cylinders, not manifolded", "source"),
          F("A T3 build", f"{ARG_CYL} cylinders", "model"), F("Changeover", "G2c, later", "source")],
         gap="Open with EHS: a second cylinder on a manifold for the T3 bed (PR 561, EHS-19)", prs=[517, 561],
         src="gas-monitoring README (PR 517); EHS-18, EHS-19 (PR 561); budget-35k README")
    beat("The argon line, re-plumbed",
         "This is the argon line as PR 506 re-plumbs it: regulator, line relief, hose, then a flow cap orifice, then two "
         "branches, the main valve with its needle and the low-flow needle with its valve, joining ahead of the flowmeter. "
         "After the meter, the vent tee, then the nozzle feed and the purge branch.",
         img("gas-pid.png", full=True), min_s=10, prs=[506], src="wiring/GAS.md §1 (PR 506)")
    beat("Regulator locked, and a line relief",
         f"The regulator is set to {REG} psig and locked, with a tamper cap or its knob wired, because the flow cap only holds "
         f"at that pressure. A {LRELIEF} psig line relief follows it: the regulator turns to 145.",
         img("supply-ft1.jpg"),
         [F("Regulator", f"Harris 25GX, {REG} psig, locked", "source"), F("Line relief", f"{LRELIEF} psig, brass 1/4 NPT", "estimate"),
          F("Relief price", "$40, make not chosen", "estimate"), F("G-01's limit", "55 psi", "source")],
         gap=f"Not chosen yet: the {LRELIEF} psig line relief's make (PR 506)", prs=[506], src="wiring/GAS.md §2 (PR 506)")
    beat("The flow cap: an orifice after the regulator",
         f"The flow cap is a drilled orifice right after the regulator: O'Keefe's number {O81['size']}, "
         f"{O81['d_mm']} millimeters. Choked at {REG} psig it passes {O81['slpm_30psig']} standard liters a minute, "
         f"{O81['box_Lpm_30psig']} in the box, and nothing downstream can raise that. At the relief's {LRELIEF} psig, "
         f"{O81['box_Lpm_40psig']}.",
         img("c-orifice.png"),
         [F("Orifice", f"No. {O81['size']}, Ø{O81['d_mm']} mm, 303 SS", "source"),
          F("At 30 psig", f"{O81['slpm_30psig']} std L/min", "model"), F("In the box", f"{O81['box_Lpm_30psig']} L/min", "model"),
          F("The T3 needs", f"{GM['T3_std_Lpm']} std, {GM['T3_box_Lpm']} box", "model"), F("Price", "$30", "estimate")],
         gap="Check with O'Keefe: the part number E-81-SS is inferred from their scheme", prs=[506],
         src="wiring/GAS.md §2; out/gas-calc.json (PR 506)")
    beat("The gas panel plate",
         "The panel is a quarter inch aluminum plate on the wall. The drawn panel had the main valve at the meter's "
         "outlet; this drawing re-lays it, with the flow cap and the main valve ahead of the meter, the gauge to its "
         "right, and the room monitor's box.",
         img("d-gas-panel.png"),
         [F("Plate", "1/4 in. 6061, 380 × 460 mm", "model"), F("Main valve", "G-01, 8077K237", "source"),
          F("Meter", "Dwyer RMC-104", "source"), F("Gauge", "Magnehelic, holes G1-G4", "model"),
          F("v1 gap", "answered by PR 506", "source")], prs=[506], src="wiring/drawings/gas-panel-plate (PR 506)")
    beat("Why the main valve moves ahead of the meter",
         f"Why move it? At 86 liters a minute the main valve drops {SOL['upstream_drop_psi']} psi at 30 psig, which "
         f"nothing downstream notices. After the meter it drops {SOL['downstream_drop_mbar']} millibar at the line's "
         f"pressure, which adds to the meter tube's pressure, so the meter reads about {LOW_PCT} percent low.",
         img("d-gas-brackets.png"),
         [F("Ahead of the meter", f"{SOL['upstream_drop_psi']} psi drop", "model"),
          F("After the meter", f"{SOL['downstream_drop_mbar']} mbar drop", "model"),
          F("Meter error", f"about {LOW_PCT} % low", "model"), F("Brackets", "B1-B5, flat patterns", "model")],
         prs=[506], src="wiring/GAS.md §1; drawings/gas-bracket-B1..B5 (PR 506)")
    beat("Needle valves and the meter's scale",
         f"A second needle valve sets the main flow. The meter reads air, so its numbers need correcting: at 86 liters a "
         f"minute it reads {METER['lasing']} SCFH. Its scale starts at {METER['box_lo']} liters a minute in the box, so the "
         f"2 liter dwell flow reads as nothing.",
         tbl("The flowmeter in Provo (PR 506, gas_calc.py)", ["Flow in the box", "The RMC-104 reads"], [
             ["the 2 L/min dwell", "nothing: under the scale"], [f"the 20 L/min purge", f"{METER['purge']} SCFH air"],
             [f"the T3's {g(GM['T3_box_Lpm'])} L/min", f"{METER['lasing']} SCFH air"],
             [f"the cap, {O81['box_Lpm_30psig']} L/min", f"{METER['cap']} SCFH air"],
             ["the scale's bottom", f"{METER['box_lo']} L/min in the box"],
         ], ["model"] * 5),
         [F("Main needle", f"McMaster 7833K76, Cv {NEEDLE_CV}", "source"), F("Price", "$41.68", "source"),
          F("Fallback", "set the flow on the regulator", "model")], min_s=8, prs=[506], src="wiring/GAS.md §1 (PR 506)")
    beat("Valve cords and junction boxes",
         "Four valve cords run from X3 to the valves. The main valve's cord goes straight to its DIN plug. The low-"
         "flow and vent valves come through a small junction box on the gas panel's back, and the trace cell's valve "
         "through one at the valve.",
         clip(5, 506.2, 572.6, 3.0, "v4: the panel's valves going on (the layout as drawn before PR 506)"),
         [F("Cords", "4 × SJOOW 16/3, M16", "source"), F("Terminals", "X3:19-22", "model"),
          F("J2", "4 × 4 × 2 in. box, panel's back", "model"), F("J3", "at G-04's conduit hub", "model"),
          F("Reel", "H11131603-1, 40 ft", "source")], prs=[506], src="wiring/README.md §3.5; core-maps.csv (PR 506)")
    beat("Feed line through the left wall",
         "The 3/8 inch feed runs from the panel's last tee to a bulkhead in the box's left wall, and on to the "
         "nozzle. It has no valve: the nozzle's path is always open.",
         clip(5, 577.2, 580.5, 1.0),
         [F("Tube", "3/8 in.", "source"), F("Bulkhead", "left wall", "source"), F("Valve", "none: always open", "source")],
         prs=[506], src="wiring/GAS.md §1, §5 (PR 506)")
    beat("The cross-flow nozzle and collector",
         f"Inside the box, the T3 bed's gas runs across the plate: {T3_LPM[0]} liters a minute through a "
         f"{T3_LPM[1]} millimeter slot nozzle with a screen pack, a few millimeters above the plate, into an "
         f"even-draw collector on the far side with two ports.",
         rimg(f"{FTR}/img/cad-ft-1-bed-t3.png", "img/cad-ft-1-bed-t3: the T3 bed, its nozzle (blue) and collector"),
         [F("Flow", f"{T3_LPM[0]} L/min", "model"), F("Slot", f"{T3_LPM[1]} × 4 mm", "model"),
          F("Screens", "three 100 × 100 mesh, 304", "model"), F("Ports", "two, split 49.7-50.0 %", "model"),
          F("Ø40 bed", f"{O40[0]} mm at {O40[1]} m/s, ~{O40[2]} L/min", "model")],
         src="README §3.4; analysis/out/cfd/ft1t3.md")
    beat("What the CFD says about the nozzle",
         f"The CFD sized it. With the screens in, {BLANKS[0]} percent of the bars' blanks see {BLANKS[1]} meters a second or "
         f"more, 3 millimeters up, and the highest shear on the plate is {SHEAR} pascals, against the {PICK[2]} at which 63 "
         f"micron powder may start to lift.",
         rimg(f"{CFDI}/ft1t3_speed_3mm.png", "analysis/out/cfd: speed 3 mm up, as drawn vs the fixes (model)"),
         [F("Blanks at ≥ 2.5 m/s", f"{BLANKS[0]} %", "model"), F("Shear, max", f"{SHEAR} Pa", "model"),
          F("Lift starts", f"{PICK[0]}-{PICK[2]} Pa", "source"), F("Measured", "not yet", "gap")],
         src="README §3.4; analysis/out/cfd/ft1t3.md, results.md")
    beat("Fume into the collector",
         f"Tracers released half a millimeter to 3 millimeters over the bed show where the fume goes. On the 40 "
         f"millimeter bed, {FUME40} percent ends in the collector; on the T3, {FUME3} percent.",
         rimg(f"{CFDI}/cross_tracers.png", "analysis/out/cfd: tracers into the collector (model)"),
         [F("Ø40 bed", f"{FUME40} % into the collector", "model"), F("T3 bed", f"{FUME3} %", "model"),
          F("Collector", "54 mm downstream, Ø40", "model")], src="analysis/out/cfd/results.md, ft1t3.md")
    beat("Exhaust out of the box",
         "The gas leaves through the collector's ports to bulkheads in the right and back walls, a 3/4 inch tee, a "
         "check valve, and the HEPA filter, then to the building's exhaust.",
         rimg(f"{FTR}/img/gas-vacuum/exploded-exhaust-ft-1.png", "img/gas-vacuum: the exhaust train, exploded"),
         [F("Check valve", "Control Devices CB75, 0.1 psi", "source"), F("HEPA", "McMaster 5169K72 + 9179K14", "source"),
          F("Tee", "3/4 in.", "source"), F("Then", "the building's exhaust, chapter five")],
         src="README §3.4; parts.csv G3b, G4")
    beat("The HEPA's change point",
         f"As the HEPA loads, the box's pressure rises toward the relief. PR 517 sets the change point: on the T3 bed, change "
         f"the element at a rise of {HEPA_T3[0]} millibar on the Magnehelic. That's small on its scale, so read it with care.",
         img("exhaust-ft1.jpg"),
         [F("Change at", f"+{HEPA_T3[0]} mbar ({HEPA_T3[1]} in. w.c.)", "model"), F("Element", f"${HEPA_EL}", "source"),
          F("Spares", "G4b, later", "source"), F("Read on", "the Magnehelic", "source")],
         prs=[517, 506], src="gas-monitoring README §3.3 (PR 517)")
    beat("The box relief: a pallet on the door",
         f"If the exhaust blocks, the box rises fast, so it needs a passive relief on the box itself: a weighted pallet on the "
         f"door's top, made at BYU. A {g(PAL['seat_d_mm'])} millimeter seat and a {g(round(PAL['mass_g']))} gram pallet lift "
         f"at {g(PAL['R_mbar'])} millibar. No spring to drift: the set point is as good as a balance.",
         img("d-relief.png"),
         [F("Set", f"{g(PAL['R_mbar'])} mbar", "model"), F("Seat", f"Ø{g(PAL['seat_d_mm'])} mm", "model"),
          F("Pallet", f"{g(round(PAL['mass_g']))} g, 304", "model"), F("Trim", f"{PAL['g_per_mbar']:.1f} g/mbar, washers", "model"),
          F("Lift at the cap", f"{PAL['lift_at_cap_mm']} mm", "model"), F("Cost", "$30, from stock", "estimate")],
         prs=[506], src="wiring/GAS.md §3; out/gas-calc.json (PR 506)")
    beat("Why 18.5 millibar",
         f"The relief must stay shut while lasing with a loaded filter, and pass the whole flow cap under 20 millibar, because "
         f"the door's corners lift at {DOOR_LIFT}. With the exhaust as drawn there's no window; with the bigger bores the "
         f"design asks for, it's 18.5 to 20.",
         img("c-relief.png"),
         [F("Window", "18.5-20 mbar", "model"), F("Door lifts", f"+{DOOR_LIFT} mbar", "model"),
          F("As drawn", "no window: needs the bigger bores", "model"), F("Low-crack check valve", "re-trim to 15 mbar", "model")],
         prs=[506], src="wiring/GAS.md §3; out/gas-calc.json (PR 506)")
    beat("Setting the relief on the bench",
         "Set the relief before it goes on. Trim the pallet's mass to the gram. Then on the box, cap the exhaust, close the "
         "vent and the purge valve, open the main needle wide so the orifice sets the flow, and read the gauge.",
         lst("Setting and proving the relief (PR 506 GAS.md §3)", [
             ("Trim the pallet to its mass", f"± 1 g = ± 0.1 mbar", "model"),
             ("Cap the exhaust at the HEPA outlet", "", "source"),
             ("Close the vent and the purge ball valve", "", "source"),
             ("Open the main needle wide: the cap sets the flow", "", "source"),
             ("Pass: the box levels off", "under +20 mbar", "model"),
             ("It lifts at", f"{g(PAL['R_mbar'])} ± 0.5 mbar", "estimate"),
             ("Uncap; at 86 L/min the gauge shows the model's", "± 3 mbar", "estimate"),
         ]),
         [F("Tool", "a balance, the Magnehelic"), F("Gauge", "8.0 in. w.c. = 20 mbar", "source")], min_s=8,
         prs=[506], src="wiring/GAS.md §3 (PR 506)")
    beat("The door top: relief and vent",
         f"The door's top carries the relief and the purge vent, so no hose crosses the hinge. The vent is a bulkhead and a "
         f"ball valve at the door's highest point, where the last air collects. It drops {VENT['purge_drop_mbar']} millibar "
         f"at the purge flow, and it's shut for every build.",
         img("d-door-top.png"),
         [F("Vent", "3/8 in. bulkhead + ball valve", "source"), F("Drop", f"{VENT['purge_drop_mbar']} mbar at 20 L/min", "model"),
          F("During a build", "shut", "source"), F("Analyzer", "samples the vent line", "source"),
          F("Position", "50 mm from the back edge", "estimate")], prs=[506], src="wiring/GAS.md §4; drawings/door-top (PR 506)")
    s20, s86 = SPLIT[0], SPLIT[1]
    beat("The purge path: a diffuser low on the left wall",
         f"For the purge, argon also enters through a sintered stainless muffler low on the left wall, fed from a tee "
         f"and a ball valve. The nozzle's path has no valve, so with the purge valve open the 20 liters split: about "
         f"{s20['diffuser_Lpm']} through the diffuser and {s20['nozzle_Lpm']} through the nozzle, by the model.",
         rimg(f"{CFDI}/purge_sections_v2.png", "analysis/out/cfd: O₂ at 1, 2, 3 and 3.5 min; the last air under the door"),
         [F("Diffuser", "sintered 316, 1/4 NPT, 40 µm", "source"), F("Valve", "3/8 in. brass ball, W15", "estimate"),
          F("Split at 20 L/min", f"{s20['diffuser_Lpm']} / {s20['nozzle_Lpm']} L/min", "model"),
          F("Replaces", "a 3-way valve", "source")], gap="To measure: the purge split, with the AO3000 (PR 506)",
         prs=[506], src="wiring/GAS.md §5; out/gas-calc.json (PR 506); analysis/out/cfd")
    beat("The purge time, settled",
         f"The purge time is settled on the CFD: {PURGE['box']:.1f} minutes to 1000 parts per million in the box, and "
         f"{PURGE['exhaust']:.1f} at the exhaust where the trace cell samples. The first cut of this video carried an "
         f"older guess of 13 to 31 minutes. Perfect mixing would take {PURGE['well_mixed_ideal']:.1f}: the buoyant "
         f"argon pushes the air out from below.",
         rimg(f"{CFDI}/purge_buoyant.png", "analysis/out/cfd: the buoyant purge, diffuser low, vent high (model)"),
         [F("Box to 1000 ppm", f"{PURGE['box']:.1f} min", "model"), F("At the exhaust", f"{PURGE['exhaust']:.1f} min", "model"),
          F("Perfect mixing", f"{PURGE['well_mixed_ideal']:.1f} min", "model"), F("Flow", f"{g(GAS_CFG.purge_flow_Lpm)} L/min", cfgtag("purge_flow_Lpm")),
          F("Settled by", "PR 509 (issue 493)", "source")],
         src="analysis/out/cfd/cfd.json, results.md; README §3.4; control/ftctl/config.py")
    beat("Left open during a build",
         f"One trap. Left open during a build, the purge valve sends {s86['diffuser_Lpm']:.0f} of the 86 liters to the "
         f"diffuser and leaves the nozzle {s86['nozzle_Lpm']:.0f}, and the meter still reads the full 86. Nothing "
         f"flags it. So the written procedure checks the valve is shut before arming.",
         lst("The purge valve (PR 506 GAS.md §5)", [
             ("Open during a build: to the diffuser", f"{s86['diffuser_Lpm']:.0f} L/min", "model"),
             ("Left for the nozzle", f"{s86['nozzle_Lpm']:.0f} L/min", "model"),
             ("The meter reads", "the full 86", "model"),
             ("The procedure checks it's shut before ARM", "", "source"),
             ("A switch on its handle", "not drawn", "gap"),
             ("A second valve on the nozzle's path", "not bought", "estimate"),
         ]),
         [F("Decides", "the supervisor run"), F("No position", "starves the nozzle outright", "source")],
         gap="Open: a limit switch on the purge valve's handle (the supervisor run's call)", min_s=7, prs=[506],
         src="wiring/GAS.md §5 (PR 506)")
    g09 = AUD["GAS-09"]
    beat("The pressure-decay test",
         f"Before the first build, the box gets a leak test. Plug the exhaust, bring the box up on the low-flow valve, then "
         f"time the gauge from 5 down to 3 inches of water. Pass: at least {PASS_S} seconds. Run it cold: one kelvin moves the "
         f"box {DECAY['kelvin_mbar']} millibar. If it fails, look at the door gasket, the bulkheads and the relief's seat.",
         img("c-decay.png"),
         [F("Pass", f"≥ {PASS_S} s, 5.0 → 3.0 in. w.c.", "model"), F("Leak", "≤ 0.1 L/min at +10 mbar", "estimate"),
          F("1 K", f"{DECAY['kelvin_mbar']} mbar", "model"), F("Repeat", "3 times, the shortest counts", "source"),
          F("PR 510's mark", "≤ 5 mbar in 10 min", "source")],
         gap="Open PRs disagree on the pass mark: PR 506 ≥ 83 s, PR 510 ≤ 5 mbar in 10 min (PR 561 GAS-09)",
         prs=[506, 510, 561], src="wiring/GAS.md §7 (PR 506); assumptions.csv GAS-09 (PR 561)")
    # ============================================================================================ wrap-up
    sec("Before power")
    beat("Each PR ran the budget on its own branch",
         f"A finding for the reviewers: each open pull request re-ran the $35,000 budget on its own branch, so their headroom "
         f"figures don't add up. The wiring run leaves ${CAP506[1]} under the cap, the merged base ${SC_BUDGET[1]}, and the "
         f"build-module PR $971. Since then the base has recorded the December 18 buys, with ${NOW21[1]} left before "
         f"the review's additions. Merged, they need one more pass.",
         tbl("The cap, by branch", ["Branch", "Now", "Under the cap"], [
             ["base after the Dec 18 buys (Dec 19)", f"${NOW21[0]}", f"${NOW21[1]}"],
             ["base (PRs 554, 555 merged)", f"${SC_BUDGET[0]}", f"${SC_BUDGET[1]}"],
             ["PR 506, wiring and gas", f"${CAP506[0]}", f"${CAP506[1]}"],
             ["PR 562, build modules", "$34,029", "$971"],
             ["PR 554's own run (merged)", f"${PHB_BUDGET}", "$106"],
             ["PR 506's lines alone", f"${NOW506} now", f"${LATER506} later"],
         ], ["source", "source", "source", "source", "source", "source"]),
         [F("Cap", "$35,000", "source"), F("Fix", "one merged budget run", "estimate")],
         gap="Open PRs disagree: each re-ran the budget on its own branch", min_s=10, prs=[506, 562],
         src="budget-35k/README.md (BASE21 for the first row); wiring/README.md §5 (PR 506); V2.md (PR 562); "
             "custom-pcbs README (PR 554)", v21="changed")
    beat("What's still open",
         "Here is what's still open in this chapter. Most waits for a part or an answer: the laser's rear panel, "
         "Facilities' breaker, the board's bench gate with no RTC4 to compare, and the chiller, which isn't bought. The "
         "rest are decisions for a reviewer.",
         lst("Open in wiring and gas", [
             ("The laser: C14, RS-232 gender, M12 coding, pins, interlock", "Dec 29 - Jan 5", "gap"),
             ("Facilities: 208 V date; 15 A + L6-15R, or an OK on 20 A", "the C13 cord", "gap"),
             ("The board's bench gate, with no RTC4 to compare", "Jan 12", "gap"),
             ("KEY_ON's contact block; LID_CLOSED's polarity", "PR 506, 510", "gap"),
             ("PL c as drawn, PL d required", "PR 500", "gap"),
             ("The ±15 V midpoint's earth bond; C3's board or U10", "PR 506", "gap"),
             ("The chiller's alarm on power loss; the AO3000's alarm setting", "on arrival", "gap"),
             ("O'Keefe's part number, the 40 psig relief, the purge split", "PR 506", "gap"),
             ("Piston and hopper board: layout, Gerbers", "PR 554", "gap"),
         ]),
         [F("Owned elsewhere", "the heartbeat adapter, issue 549", "source"), F("Audit", "PR 561's ranked list", "source"),
          F("Added by the review", "the cord, the cables, the cooling string", "source")],
         gap="Open: nine items in wiring and gas, listed here", min_s=11, prs=[506, 510, 500, 561],
         src="wiring/README.md §6, GAS.md §8 (PR 506); PR 500; PR 561; rubber-duck-dec18.md §5, §8 (BASE21)",
         v21="changed")
    beat("Before anything is powered",
         "Before anything is powered, chapter 6 runs these checks: every cable rung out, every earth bond and the insulation "
         "measured, the safety chain opened device by device, the oxygen relay's power-off state, and the box's leak test.",
         lst("Checks before power (chapter 6 runs them)", [
             ("Every conductor end to end; none to another or the shield", "", "estimate"),
             ("Earth bonds", "≤ 0.1 Ω", "estimate"),
             ("Insulation, L + N to PE", "≥ 1 MΩ at 500 V DC", "estimate"),
             ("Each switch bench-tested and logged", "PR 506", "source"),
             ("Chain: each device opens both channels", "", "source"),
             ("OX-6 relay: open with its power off", "BENCH-TESTS §4", "source"),
             ("Pressure-decay test", f"≥ {PASS_S} s", "model"),
             ("First power in steps: Q1, then Q4, Q3, Q2", "clamp meter", "source"),
             ("Relief lifts under +20 mbar at the cap", "", "model"),
         ]),
         [F("Who", "an electrician, then the build team"), F("Log", "every reading, in the build log")], min_s=9,
         prs=[506], src="wiring/BENCH-TESTS.md, GAS.md (PR 506)")
    beat("Next: chapter 5",
         "Next, chapter 5: installation in C B 154. The bench and its opening, anchoring, the building side of the "
         "208 volt circuit, the chiller, and the cylinder.",
         title("Next: chapter 5", "Installation in CB 154: the bench, the 208 V circuit's building side, the chiller, "
               "the cylinder"))


def main():
    build()
    story = {"chapter": 4, "title": "Wiring and gas", "beats": BEATS}
    (HERE / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    with open(HERE / "beat-sources.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["beat", "heading", "prs", "sources"])
        for b, (_, s) in zip(BEATS, SRC):
            w.writerow([b["id"], b["heading"], " ".join(str(p) for p in b.get("prs", [])), s])
    n = len(BEATS)
    pic = sum(1 for b in BEATS if b["visual"]["type"] in {"image", "clip"})
    gaps = sum(1 for b in BEATS if b.get("gap"))
    prs = sorted({p for b in BEATS for p in b.get("prs", [])})
    print(f"ch4: {n} beats, {pic} images or clips ({pic / n:.0%}), {gaps} gap banners, open PRs {prs}")


if __name__ == "__main__":
    main()
