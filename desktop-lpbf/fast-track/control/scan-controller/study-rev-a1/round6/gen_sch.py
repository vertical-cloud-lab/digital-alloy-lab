#!/usr/bin/env python3
"""Generate the FT-1 scan controller schematic (KiCad 9) from design.py (issue 551).

design.py is the one source for the parts and nets; this script draws them. It writes

  scan-controller.kicad_sch   root sheet: overview, isolation note, one sheet symbol per block group
  power / mcu / head / laser / field.kicad_sch   the five sub-sheets
  sym-lib-table, fp-lib-table  the project's `scan_controller` library (./lib)
  scan-controller.kicad_pro    created if missing; otherwise only its sheet list is updated

Every pin gets a short wire stub ending in a net label: a global label when the net appears on more than one sheet,
a local label otherwise. Pins with no net get a no-connect flag. Nets fed only through passives (fuse, diode,
inductor) get a PWR_FLAG so ERC knows they are driven. Symbols come from KiCad 9's stock libraries (derived symbols
are flattened into the schematic's lib_symbols) and ./lib. Layout: parts are packed into framed groups, one group per
circuit block, and the groups are packed onto the smallest A-size sheet that holds them; everything is on the 1.27 mm
grid. The output is deterministic (UUIDs are derived from names), so rerunning without design changes gives the same
files.

Then (unless --no-export) it runs ERC, exports the netlist and checks it against design.nets() (check_netlist.py),
and exports out/schematic.pdf, per-sheet SVGs in out/, and 1920x1080 PNGs per block in renders/schematic/.

    python3 gen_sch.py              # everything
    python3 gen_sch.py --no-export  # schematic files only
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import os
import re
import subprocess
import sys
import textwrap
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design  # noqa: E402

PROJECT = "scan-controller"
STOCK = Path(os.environ.get("KICAD9_SYMBOL_DIR", "/usr/share/kicad/symbols"))
OUT = HERE / "out"
RENDERS = HERE / "renders" / "schematic"
G = 1.27                     # grid (mm)
STUB = 2.54                  # pin stub length (mm)
NS = uuid.UUID("5c0e1f3a-551a-4d2b-9b6e-0f71c0de0551")
TITLE = dict(title="FT-1 scan controller", date="2026-12-26", rev="A1 round 6 (study, not ordered)", company="BYU Vertical Cloud Lab")
PAPERS = [("A3", 420.0, 297.0), ("A2", 594.0, 420.0), ("A1", 841.0, 594.0), ("A0", 1189.0, 841.0)]


# ------------------------------------------------------------------------------------------------
# S-expressions
# ------------------------------------------------------------------------------------------------
class Q(str):
    """A quoted string atom."""


_TOK = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


def _unescape(s):
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), s)


def parse(text):
    stack = [[]]
    for m in _TOK.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append([])
        elif t == ")":
            x = stack.pop()
            stack[-1].append(x)
        elif t[0] == '"':
            stack[-1].append(Q(_unescape(t[1:-1])))
        else:
            stack[-1].append(t)
    return stack[0][0]


def atom(a):
    if isinstance(a, Q):
        return '"' + a.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    if isinstance(a, bool):
        return "yes" if a else "no"
    if isinstance(a, int):
        return str(a)
    if isinstance(a, float):
        s = f"{a:.4f}".rstrip("0").rstrip(".")
        return "0" if s in ("-0", "") else s
    return str(a)


def flat(n):
    return "(" + " ".join(flat(c) for c in n) + ")" if isinstance(n, list) else atom(n)


def dump(n, ind=0):
    if not isinstance(n, list):
        return atom(n)
    one = flat(n)
    if len(one) + 4 * ind <= 110:
        return one
    i, head = 0, []
    while i < len(n) and not isinstance(n[i], list):
        head.append(atom(n[i]))
        i += 1
    s = "(" + " ".join(head)
    for c in n[i:]:
        s += "\n" + "\t" * (ind + 1) + dump(c, ind + 1)
    return s + "\n" + "\t" * ind + ")"


def find(n, key):
    for c in n:
        if isinstance(c, list) and c and c[0] == key:
            return c
    return None


def findall(n, key):
    return [c for c in n if isinstance(c, list) and c and c[0] == key]


def uid(*key):
    return Q(str(uuid.uuid5(NS, "/".join(map(str, key)))))


def font(size=1.27, bold=False):
    f = ["font", ["size", size, size]]
    if bold:
        f += [["thickness", round(size * 0.2, 4)], ["bold", "yes"]]
    return f


def effects(size=1.27, justify=None, hide=False, bold=False):
    e = ["effects", font(size, bold)]
    if justify:
        e.append(["justify", *justify.split()])
    if hide:
        e.append(["hide", "yes"])
    return e


# ------------------------------------------------------------------------------------------------
# symbol libraries
# ------------------------------------------------------------------------------------------------
_LIBS: dict = {}
_FLAT: dict = {}


def lib(nick):
    if nick not in _LIBS:
        path = HERE / "lib" / "scan_controller.kicad_sym" if nick == "scan_controller" else STOCK / f"{nick}.kicad_sym"
        _LIBS[nick] = {str(c[1]): c for c in findall(parse(path.read_text()), "symbol")}
    return _LIBS[nick]


def flat_symbol(lib_id):
    """The library symbol as a schematic needs it: named "Lib:Name", with any `extends` chain flattened."""
    if lib_id not in _FLAT:
        nick, name = lib_id.split(":", 1)
        node = lib(nick)[name]
        ext = find(node, "extends")
        if ext is None:
            out = copy.deepcopy(node)
        else:
            out = flat_symbol(f"{nick}:{ext[1]}")
            for u in findall(out, "symbol"):
                _, a, b = str(u[1]).rsplit("_", 2)
                u[1] = Q(f"{name}_{a}_{b}")
            dprops = {str(p[1]): p for p in findall(node, "property")}
            res, last = [out[0], out[1]], 2
            for c in out[2:]:
                if isinstance(c, list) and c[0] == "property":
                    if str(c[1]) in dprops:
                        c = copy.deepcopy(dprops.pop(str(c[1])))
                    res.append(c)
                    last = len(res)
                else:
                    res.append(c)
            res[last:last] = [copy.deepcopy(p) for p in dprops.values()]
            for c in node[2:]:
                if isinstance(c, list) and c[0] not in ("property", "extends", "symbol"):
                    for j, d in enumerate(res):
                        if isinstance(d, list) and d[0] == c[0]:
                            res[j] = copy.deepcopy(c)
                            break
                    else:
                        res.insert(2, copy.deepcopy(c))
            out = res
        out[1] = Q(lib_id)
        _FLAT[lib_id] = out
    return copy.deepcopy(_FLAT[lib_id])


def _f(x):
    return float(x)


def symbol_units(lib_id):
    """unit -> {"pins": [...], "pts": [...]} (unit 0 = common to all units; body style 1 only)."""
    sym = flat_symbol(lib_id)
    res = {}
    for u in findall(sym, "symbol"):
        _, a, b = str(u[1]).rsplit("_", 2)
        a, b = int(a), int(b)
        if b not in (0, 1):
            continue
        d = res.setdefault(a, {"pins": [], "pts": []})
        for c in u[2:]:
            if not isinstance(c, list):
                continue
            k = c[0]
            if k == "pin":
                at = find(c, "at")
                ln = _f(find(c, "length")[1]) if find(c, "length") else 0.0
                x, y = _f(at[1]), _f(at[2])
                ang = int(round(_f(at[3]))) % 360 if len(at) > 3 else 0
                d["pins"].append(dict(num=str(find(c, "number")[1]), name=str(find(c, "name")[1]), etype=str(c[1]),
                                      x=x, y=y, ang=ang))
                d["pts"] += [(x, y), (x + ln * math.cos(math.radians(ang)), y + ln * math.sin(math.radians(ang)))]
            elif k == "rectangle":
                s, e = find(c, "start"), find(c, "end")
                d["pts"] += [(_f(s[1]), _f(s[2])), (_f(e[1]), _f(e[2]))]
            elif k in ("polyline", "bezier"):
                d["pts"] += [(_f(p[1]), _f(p[2])) for p in findall(find(c, "pts"), "xy")]
            elif k == "circle":
                cc, r = find(c, "center"), _f(find(c, "radius")[1])
                d["pts"] += [(_f(cc[1]) - r, _f(cc[2]) - r), (_f(cc[1]) + r, _f(cc[2]) + r)]
            elif k == "arc":
                d["pts"] += [(_f(find(c, kk)[1]), _f(find(c, kk)[2])) for kk in ("start", "mid", "end")]
    return res


def tf(x, y, rot):
    """library point (y up) -> schematic offset (y down) for a symbol at angle `rot`."""
    sx, sy = x, -y
    return {0: (sx, sy), 90: (sy, -sx), 180: (-sx, -sy), 270: (-sy, sx)}[rot]


# ------------------------------------------------------------------------------------------------
# sheets and groups
# ------------------------------------------------------------------------------------------------
SHEETS = {
    "power": ("Power", "power.kicad_sch", "POWER: 24 V entry, protection and the 5 V buck"),
    "mcu": ("MCU", "mcu.kicad_sch", "LOGIC: Pico 2, watchdogs, gate logic, LEDs and headers"),
    "head": ("Head", "head.kicad_sch", "HEAD: isolated XY2-100 (RS-422) to the hurrySCAN 25"),
    "laser": ("Laser", "laser.kicad_sch", "LASER: isolated 0-10 V power set point and laser gate"),
    "field": ("Field", "field.kicad_sch", "FIELD: isolated inputs: O2 OK, sample valve, SAFETY_OK, host heartbeat"),
    "permit": ("Permit", "permit.kicad_sch", "GATE PERMIT: O2, host heartbeat and dwell permits, latched (no code)"),
}
SHEET_DESC = {
    "power": "J1 24 V in, fuse, reverse-polarity diode, TVS; LM5164 buck to +5V; GND to chassis (CHASSIS_E); "
             "mounting holes.",
    "mcu": "Pico 2 (XY2-100 by PIO, DAC SPI, gate request), frame and firmware watchdogs, ARM / GATE logic, LEDs, "
           "UART and AUX headers, optional W5500 Ethernet.",
    "head": "B0505S isolated 5 V, digital isolators, four SP3485 RS-422 drivers (a fifth, Z, not fitted) and the STATUS "
            "receiver, SM712 ESD, "
            "DB-25 to the scan head.",
    "laser": "B0512S isolated 12 V, SPI isolator, DAC8551 + REF3025, 0-10 V op-amp stage with arm clamp, gate isolator "
             "(UCC5304), arm opto and UCC27517 driver, laser connector.",
    "field": "Four inputs through EL357N optos (read only, never in the safety chain): IN1 O2 OK relay and IN2 "
             "sample valve (both feed permit P1), IN3 SAFETY_OK (G9SE auxiliary), IN4 host heartbeat (3.3-5 V, P2).",
    "permit": "Issue 550's gate-permit board, stage 1, as a separate section: GATE_FINAL = GATE_DRV AND DWELL_WIN AND "
              "PERMIT. The latch sets only from RESET with P1, P2 and no dwell fault; the RP2350 only reads it.",
}


def _refs(*names):
    """Group predicate for an explicit ref list; the list order is also the drawing order (signal flow)."""
    s = set(names)
    f = lambda p: p.ref in s  # noqa: E731
    f.order = list(names)
    return f


GROUPS = [
    ("power", "24 V entry and protection",
     "24 V from the machine (J1) through a 1 A fast fuse (F1), a reverse-polarity Schottky (D1) and a 58 V TVS (D2). "
     "Logic GND meets chassis only here, on CHASSIS_E: R37 is 0R (or 1M, with C51 fitted).",
     lambda p: p.block == "ENTRY"),
    ("power", "Buck, 24 V to 5 V (LM5164)",
     "LM5164 constant-on-time buck. R3 (RON, to GND) sets the switching frequency, 396 kHz; R1/R2 set 5 V (1.2 V "
     "feedback), R4/R5 are the enable divider (on at 12.4 V, off at 11.6 V), and R6, C7, C8 inject ripple (type 3) for the COT loop. "
     "D4 shows +5V.", lambda p: p.block == "BUCK"),
    ("power", "Mounting holes and chassis", "@chassis", lambda p: p.block == "MECH"),
    ("mcu", "Pico 2",
     "Raspberry Pi Pico 2 (RP2350). PIO drives XY2-100 (CLK, SYNC, X, Y, Z) and reads STATUS; SPI to the DAC "
     "through U23; GATE_REQ goes to the gate logic and the heartbeat WD_HB to the firmware watchdog; IN1-IN4 read "
     "the status inputs. Powered "
     "from +5V through D3 (VSYS); its 3V3 output feeds the logic side. GP0 and GP20 read PERMIT and HOST_OK back "
     "through 1k; GP1 reads the SERVICE jumper (JP1).",
     lambda p: p.block == "MCU"),
    ("mcu", "Frame watchdog (U10)",
     "Frame watchdog: one-shot retriggered by SYNC every 10 us (one edge per XY2-100 frame). SYNC_OK stays high "
     "while frames keep coming and falls about 30 us (R10, C14) after they stop. R11/C15 clear both one-shots at "
     "power-up.", _refs("U10", "R10", "C14", "C16", "R11", "C15")),
    ("mcu", "Firmware watchdog (U12)",
     "Firmware watchdog: one-shot retriggered by the firmware heartbeat WD_HB. HB_OK falls about 5 ms (R38, C52) "
     "after the last pulse. R9 holds WD_HB low while the Pico boots.", _refs("U12", "R38", "C52", "C53", "R9")),
    ("mcu", "Gate logic (U11, U13)",
     "ARM = SYNC_OK AND HB_OK (U11); GATE_DRV = GATE_REQ AND ARM (U13). R8 holds GATE_REQ low while the Pico "
     "boots. GATE_DRV goes to the gate-permit section (sheet Permit), whose GATE_FINAL drives the gate isolator U20; "
     "ARM reaches the LASER side through U21.",
     _refs("U11", "C17", "U13", "C54", "R8")),
    ("mcu", "Status LEDs and AUX header",
     "ARMED (D6) and GATE (D5, on GATE_FINAL) indicators. J7 (not fitted) brings out AUX1 (layer marker) and a "
     "copy of GATE_FINAL (LASERON) for a recorder.", _refs("R14", "D6", "R15", "D5", "R16", "R17", "J7")),
    ("mcu", "Logic test points", "", lambda p: p.block == "WD" and p.ref.startswith("TP")),
    ("mcu", "Other watchdog parts", "", lambda p: p.block == "WD"),
    ("mcu", "Ethernet option (not fitted)",
     "Optional W5500 Ethernet module on J6, with its own 3.3 V regulator (U2). Not fitted.",
     lambda p: p.block == "ETH"),
    ("mcu", "Other logic parts", "", lambda p: p.domain == "LOGIC" and p.block in ("MCU", "WD", "ETH")),
    ("permit", "P1: O2 and sample valve (U50)",
     "P1_OK = NOT IN1 AND NOT IN2: true only while the trace analyzer's alarm relay holds (O2 under the trip) and "
     "the TRACE_SAMPLE valve's coil is energized (a cell sealed in argon reads low, so the valve is ANDed in). D60 "
     "shows it.", _refs("U50", "C65", "R67", "D60")),
    ("permit", "P2: host heartbeat (U51)",
     "One-shot retriggered by the host's heartbeat on IN4 (a USB GPIO adapter on the Pi, 10 Hz or more). P2_OK "
     "falls about 250 ms (R60, C60) after the last edge, so a line stuck high or low drops it. D61 shows it.",
     _refs("U51", "R60", "C60", "C66", "R68", "D61")),
    ("permit", "P3: dwell timer (U52, U53, U54)",
     "Window one-shot started by the gate's rising edge and cleared when it falls. T_max is about 100 ms (R61, C61), "
     "or about 430 ms with JP2 fitted (C62 added, T3 bars). If the gate is still high when the window ends, "
     "FAULT_RAW rises; R62/C63 ignore the nanosecond race at each gate edge, and U53 squares it up.",
     _refs("U52", "R61", "C61", "C62", "JP2", "C67", "U53", "C68", "U54", "C69", "R62", "C63")),
    ("permit", "Latch, RESET and the final AND (U55, U56, U57)",
     "PERMITS_OK = P1 AND P2 AND no dwell fault (U55) clears the latch (U56) the moment one drops; RESET (SW2, or "
     + ("the station's PERMIT RESET button on J4 pin 6 through U45" if getattr(design, "RESET_INPUT", False)
        else "a panel button on J9")
     + ") sets it again only while all hold. GATE_FINAL = GATE_DRV AND DWELL_WIN AND PERMIT (U57) "
     "feeds the gate isolator U20. D62 shows PERMIT.",
     _refs("U55", "C70", "U56", "C71", "R63", "C64", "SW2", "J9", "U57", "C72", "R69", "D62")),
    ("permit", "Read-backs and SERVICE jumper",
     "The RP2350 reads PERMIT (GP0) and P2_OK (GP20) through 1k resistors and the SERVICE jumper (GP1, JP1); it "
     "has no output into this section.", _refs("R64", "R65", "R66", "JP1", "TP19", "TP20", "TP21", "TP22")),
    ("permit", "Other permit parts", "", lambda p: p.block == "PERMIT"),
    ("head", "Isolated 5 V and 3.3 V (HEAD side)",
     "PS1 (B0505S-1WR3): 5 V to isolated 5 V, 1 W, 1 kVDC. U30 makes +3V3_H. R18 is the module's minimum load; "
     "D7 shows HEAD power.", _refs("PS1", "C18", "C19", "R18", "U30", "C20", "R19", "D7", "TP30", "TP31")),
    ("head", "Digital isolators",
     "U31 (CA-IS3740, four channels forward: CLK, SYNC, X, Y) and U32 (CA-IS3722: Z forward, STATUS back) carry "
     "the XY2-100 signals across the barrier.", _refs("U31", "C22", "C23", "U32", "C24", "C25")),
    ("head", "RS-422 drivers and STATUS receiver",
     "Four SP3485 drivers (DE high, receiver off) make the CLK, SYNC, X and Y pairs. U37 (Z) is not fitted: DB-25 "
     "pins 5/18 are do-not-connect without the head's z option. U38 receives STATUS, with a 120 R termination (R20) "
     "and 680 R fail-safe bias (R21, R22).",
     lambda p: p.ref in {"U33", "U34", "U35", "U36", "U37", "U38", "R20", "R21", "R22"}
     or (p.block == "HEAD" and p.symbol == "Device:C" and set(p.pins.values()) == {"+3V3_H", "GND_H"})),
    ("head", "ESD protection and DB-25 (XY2-100)",
     "SM712 TVS (-7/+12 V) on every fitted pair (D24, on Z, is not fitted). DB-25 female (J2) to the hurrySCAN 25; its shell is on CHASSIS. GND_H "
     "bleeds to CHASSIS through R23 (1M) and C32 (4.7 nF, 1 kV).",
     lambda p: (p.domain == "HEAD" and p.ref.startswith("D2")) or p.ref in ("J2", "R23", "C32")),
    ("head", "Other HEAD parts", "", lambda p: p.domain == "HEAD"),
    ("laser", "Isolated 12 V and 5 V (LASER side)",
     "PS2 (B0512S-1WR3): 5 V to isolated 12 V, 1 W, 1.5 kVDC. U22 (78L05) makes +5V_L. D8 shows LASER power.",
     _refs("PS2", "C33", "C34", "U22", "C35", "C36", "R24", "D8")),
    ("laser", "SPI isolator, DAC and reference",
     "U23 (CA-IS3741: three forward, one back) carries SCLK, MOSI and CS to the DAC and LASER_PG back (high when the laser side is "
     "powered). U24: DAC8551, 16 bit, powers up at zero scale; U25: REF3025 2.5 V reference. C47 is the capacitor at "
     "U23's pin 16 (until round 6 it was drawn with U20, which shared it).",
     _refs("U23", "C37", "C38", "C47", "U24", "C39", "C40", "U25", "C41", "C42")),
    ("laser", "0-10 V output stage",
     "R26/C43 filter the DAC output; U26 (OPA197) with R27/R28 gains it by 4 (0-2.5 V to 0-10 V). Q1 clamps the "
     "op-amp input to 0 V unless the board is armed (NARM low). R29 and D10 protect AOUT; R30 holds it at 0 V.",
     _refs("R26", "C43", "Q1", "U26", "R27", "R28", "C44", "C45", "C46", "R29", "D10", "R30")),
    ("laser", "Laser gate",
     "Round 6: U20 is an isolated gate driver (UCC5304) on +3V3 and +12V_L. R12 and R39 put 0.81 of GATE_FINAL on "
     "its input. Its output is low whenever either supply is below its lockout; R31 and R33 put 0.32 of it on "
     "GATE_L. C81 and C82 are at its two supply pins. R13 "
     "drives the arm opto U21 (6N137) from ARM; its output NARM is low while armed. U27 (UCC27517) drives "
     "GATE_DRV_L = GATE_L AND NOT NARM, so GATE_OUT is high only while the board is armed and gated. R34, D11 "
     "protect GATE_OUT; R35 holds it low; D9 shows it. C79 (not fitted) is a place for a 10 nF filter at J3.",
     _refs("R12", "R39", "R13", "U20", "C81", "C82", "R31", "R33", "U21", "R32", "C48", "U27", "C49", "C50", "R34", "D11",
           "R35", "C79", "R36", "D9")),
    ("laser", "Laser connector and test points",
     "J3 to the laser: GATE_OUT (0-12 V) and AOUT (0-10 V power set point), each with its own GND_L return.",
     lambda p: p.ref == "J3" or (p.domain == "LASER" and p.ref.startswith("TP"))),
    ("laser", "Other LASER parts", "", lambda p: p.domain == "LASER"),
]
if getattr(design, "RESET_INPUT", False):
    GROUPS.append(("field", "Status connector", "J4: the four status inputs, their 0 V (0V_F) and, on pin 6, the "
                   "PERMIT RESET input; all isolated from the logic side.", lambda p: p.ref == "J4"))
else:
    GROUPS.append(("field", "Status connector", "J4: the four 24 V inputs and their 0 V (0V_F), isolated from the "
                   "logic side.", lambda p: p.ref == "J4"))
for _i in range(1, 5):
    GROUPS.append(("field", f"Status input {_i}",
                   f"R4{_i} (4.7k) limits the current, D4{_i} lights while the input is on, D5{_i} takes reverse "
                   f"voltage, and U4{_i} (EL357N) crosses the barrier and pulls IN{_i} low; R5{_i} is its logic-side "
                   f"pull-up. Read only, never in the safety chain.",
                   _refs(f"R4{_i}", f"D4{_i}", f"D5{_i}", f"U4{_i}", f"R5{_i}")))
if getattr(design, "RESET_INPUT", False):
    GROUPS.append(("field", "PERMIT RESET input (round 4, item 6)",
                   "A 24 V push button at the station on J4 pin 6. R45 (4.7k) limits the current, C80 (1 uF) makes a "
                   "press last about 1.1 ms at 24 V before it counts, D45 lights while it is pressed, D55 takes reverse "
                   "voltage, and U45 (EL357N) crosses the barrier and pulls BTN_RC low, in parallel with SW2 on the "
                   "permit sheet.", _refs("R45", "C80", "D45", "D55", "U45")))
GROUPS += [
    ("field", "Other FIELD parts", "", lambda p: p.domain == "FIELD"),
    ("power", "Other parts", "", lambda p: True),
]
FLAG_NOTE = "PWR_FLAG marks nets fed only through passives (fuse, diode, inductor) as driven, for ERC."


# ------------------------------------------------------------------------------------------------
# geometry of one placed symbol unit ("cell")
# ------------------------------------------------------------------------------------------------
def text_w(s, size=1.27, k=1.15):
    return len(s) * size * k / 1.27


class Unit:
    def __init__(self, part, unit, is_global):
        self.part, self.unit = part, unit
        self.lib_id = part.symbol
        units = symbol_units(self.lib_id)
        pins = units.get(0, {"pins": []})["pins"] + units.get(unit, {"pins": []})["pins"]
        pts = units.get(0, {"pts": []})["pts"] + units.get(unit, {"pts": []})["pts"]
        # two-pin and one-pin symbols drawn vertically are turned to horizontal, so their labels read left to right
        vert = all(pp["ang"] in (90, 270) for pp in pins)
        self.rot = 90 if (vert and len(pins) <= 2) else 0
        self.pin_nums = [pp["num"] for pp in pins]
        bx = [tf(x, y, self.rot) for x, y in pts] or [(0.0, 0.0)]
        self.body = [min(p[0] for p in bx), min(p[1] for p in bx), max(p[0] for p in bx), max(p[1] for p in bx)]
        r = list(self.body)
        self.stubs, self.ncs = [], []
        byloc = {}
        for pp in pins:
            sx, sy = tf(pp["x"], pp["y"], self.rot)
            a = math.radians(pp["ang"])
            dx, dy = tf(-math.cos(a), -math.sin(a), self.rot)
            key = (round(sx, 3), round(sy, 3))
            net = part.pins.get(pp["num"])
            if net is None:
                print(f"warning: {part.ref} pin {pp['num']} ({pp['name']}) is not in design.py; no-connect",
                      file=sys.stderr)
                net = ""
            byloc.setdefault(key, []).append((pp, net, (round(dx), round(dy))))
        for key, lst in byloc.items():
            nets = {n for _, n, _ in lst}
            if len(nets) > 1:
                raise SystemExit(f"{part.ref}: stacked pins {[q['num'] for q, _, _ in lst]} on different nets {nets}")
            net, d = lst[0][1], lst[0][2]
            x, y = key
            if not net:
                self.ncs.append((x, y))
                r = _union(r, [x - 1.0, y - 1.0, x + 1.0, y + 1.0])
                continue
            ex, ey = x + STUB * d[0], y + STUB * d[1]
            glob = is_global(net)
            ln = text_w(net) + (4.2 if glob else 1.6)
            th = 1.6
            lr = {(-1, 0): [ex - ln, ey - th, ex, ey + th], (1, 0): [ex, ey - th, ex + ln, ey + th],
                  (0, -1): [ex - th, ey - ln, ex + th, ey], (0, 1): [ex - th, ey, ex + th, ey + ln]}[d]
            self.stubs.append(dict(p=(x, y), e=(ex, ey), d=d, net=net, glob=glob))
            r = _union(r, lr)
        cx = (self.body[0] + self.body[2]) / 2
        ref, val = part.ref, part.value
        self.ref_at = (cx, r[1] - 1.9)
        self.val_at = (cx, r[3] + 1.9)
        wr, wv = text_w(ref) + 1, text_w(val) + 1
        r = _union(r, [cx - wr / 2, r[1] - 3.2, cx + wr / 2, r[1]])
        r = _union(r, [cx - wv / 2, r[3], cx + wv / 2, r[3] + 3.2])
        self.rect = r
        self.ox = math.ceil((-r[0] + 0.6) / G - 1e-6)
        self.oy = math.ceil((-r[1] + 0.6) / G - 1e-6)
        self.w = self.ox + math.ceil((r[2] + 0.6) / G - 1e-6)
        self.h = self.oy + math.ceil((r[3] + 0.6) / G - 1e-6)
        self.origin = (0.0, 0.0)

    def place(self, gx, gy):
        self.origin = (round((gx + self.ox) * G, 4), round((gy + self.oy) * G, 4))


def _union(a, b):
    return [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]


def pack(items, width):
    """Skyline packing in grid units: items [(w, h)] -> positions [(x, y)], used width, height."""
    width = max([width] + [w for w, _ in items])
    hm = [0] * width
    pos = []
    for w, h in items:
        best = None
        cands = [0] + [i for i in range(1, width) if hm[i] != hm[i - 1]]
        for x in cands:
            if x + w > width:
                continue
            y = max(hm[x:x + w])
            if best is None or y < best[1]:
                best = (x, y)
        x, y = best
        for i in range(x, x + w):
            hm[i] = y + h
        pos.append((x, y))
    used = max((x + w for (x, _), (w, _) in zip(pos, items)), default=0)
    return pos, used, max(hm) if items else 0


class Group:
    PAD = 2           # grid units inside the frame
    GAP = 2           # grid units between cells

    def __init__(self, sheet, title, note, cells):
        self.sheet, self.title, self.note, self.cells = sheet, title, note, cells

    def layout(self, aspect=1.8):
        dims = [(c.w + self.GAP, c.h + self.GAP) for c in self.cells]
        area = sum(w * h for w, h in dims)
        target = max(max(w for w, _ in dims), int(math.sqrt(area * aspect)))
        pos, used, hgt = pack(dims, target)
        min_w = math.ceil(max(text_w(self.title, 2.032, 1.05) + 4, 80 if self.note else 0) / G)
        inner_w = max(used, min_w)
        chars = max(30, int((inner_w * G - 2.5) / 1.12))
        self.lines = textwrap.wrap(self.note, chars) if self.note else []
        head_mm = 4.5 + 2.2 * len(self.lines) + (1.5 if self.lines else 0)
        self.head = math.ceil(head_mm / G)
        self.cell_pos = pos
        self.w = inner_w + 2 * self.PAD
        self.h = self.head + hgt + 2 * self.PAD

    def place(self, gx, gy):
        self.gx, self.gy = gx, gy
        for c, (x, y) in zip(self.cells, self.cell_pos):
            c.place(gx + self.PAD + x, gy + self.PAD + self.head + y)

    def rect_mm(self):
        return [self.gx * G, self.gy * G, (self.gx + self.w) * G, (self.gy + self.h - self.GAP) * G]


# ------------------------------------------------------------------------------------------------
# build
# ------------------------------------------------------------------------------------------------
class PwrFlag:
    def __init__(self, ref, net):
        self.ref, self.value, self.symbol, self.footprint = ref, "PWR_FLAG", "power:PWR_FLAG", ""
        self.pins, self.lcsc, self.mpn, self.dnp, self.fields, self.domain, self.block = {"1": net}, "", "", False, {}, "", ""


def assign_groups():
    out = {}
    for p in design.PARTS:
        for gi, (sheet, title, note, pred) in enumerate(GROUPS):
            if pred(p):
                out[p.ref] = gi
                break
    return out


def pin_types():
    t = {}
    for p in design.PARTS:
        for u in symbol_units(p.symbol).values():
            for pp in u["pins"]:
                t[(p.ref, pp["num"])] = pp["etype"]
    return t


def build():
    nets = design.nets()
    gmap = assign_groups()
    sheet_of = {p.ref: GROUPS[gmap[p.ref]][0] for p in design.PARTS}
    # PWR_FLAGs: nets with power inputs and no power output
    ptype = pin_types()
    flags = []
    for net in sorted(nets):
        types = {ptype.get(n, "passive") for n in nets[net]}
        if "power_in" in types and "power_out" not in types:
            flags.append(PwrFlag(f"#FLG{len(flags) + 1:02d}", net))
    flag_sheet = {f.ref: sheet_of[nets[f.pins["1"]][0][0]] for f in flags}
    net_sheets = {}
    for net, nodes in nets.items():
        net_sheets[net] = {sheet_of[r] for r, _ in nodes}
    for f in flags:
        net_sheets[f.pins["1"]].add(flag_sheet[f.ref])

    def is_global(net):
        # every named net is a global label, so the netlist names match design.py (and the board) exactly:
        # a sheet-local label would become "/Sheet/NET" and fail the board's schematic-parity check
        return True

    groups = []
    for gi, (sheet, title, note, pred) in enumerate(GROUPS):
        parts = [p for p in design.PARTS if gmap[p.ref] == gi]
        if not parts:
            continue
        if hasattr(pred, "order"):
            parts.sort(key=lambda p: pred.order.index(p.ref))
        cells = []
        for p in parts:
            units = symbol_units(p.symbol)
            for u in sorted(k for k in units if k > 0 and units[k]["pins"]) or [1]:
                cells.append(Unit(p, u, is_global))
        if note == "@chassis":
            note = "Plated M3 holes, to the box through metal standoffs. " + chassis_note()
        groups.append(Group(sheet, title, note, cells))
    for sheet in SHEETS:
        fl = [f for f in flags if flag_sheet[f.ref] == sheet]
        if fl:
            groups.append(Group(sheet, "Power flags", FLAG_NOTE, [Unit(f, 1, is_global) for f in fl]))
    return groups, flags, net_sheets, is_global


TOP = 20                                   # grid units: groups start 25.4 mm down, below the sheet header


def layout_sheet(groups):
    """Pack the groups onto the smallest A-size sheet where they clear the border and the title block."""
    left = 12                              # grid units (15.24 mm)

    def attempt(order, pw, ph):
        dims = [(groups[i].w + 3, groups[i].h + 3) for i in order]
        pos, _, _ = pack(dims, int((pw - 2 * 15.24) / G))
        tb = (pw - 10.0 - 122.0, ph - 10.0 - 40.0)          # title block's top-left corner (mm)
        for (x, y), (w, h) in zip(pos, dims):
            x1, y1 = (left + x + w - 3) * G, (TOP + y + h - 3) * G
            if x1 > pw - 15.24 or y1 > ph - 15.24 or (x1 > tb[0] and y1 > tb[1]):
                return None
        return pos

    best = None                            # (paper index, aspect, order, positions)
    for aspect in (1.8, 1.2, 2.6, 0.8, 1.5, 2.2, 1.0, 3.2):
        for g in groups:
            g.layout(aspect)
        n = len(groups)
        for order in (list(range(n)), sorted(range(n), key=lambda i: -groups[i].h),
                      sorted(range(n), key=lambda i: -groups[i].w)):
            for pi, (name, pw, ph) in enumerate(PAPERS):
                if best is not None and pi >= best[0]:
                    break
                pos = attempt(order, pw, ph)
                if pos is not None:
                    best = (pi, aspect, order, pos)
                    break
    if best is None:
        best = (len(PAPERS) - 1, 1.8, list(range(len(groups))), None)
    pi, aspect, order, pos = best
    for g in groups:
        g.layout(aspect)
    name, pw, ph = PAPERS[pi]
    if pos is None:
        pos = attempt(order, pw, ph) or pack([(groups[i].w + 3, groups[i].h + 3) for i in order],
                                            int((pw - 2 * 15.24) / G))[0]
    for i, (x, y) in zip(order, pos):
        groups[i].place(left + x, TOP + y)
    return name, pw, ph


ROOT_UUID = uid("root")


def paper_w(name):
    return {n: w for n, w, _ in PAPERS}[name]


def sheet_uuid(key):
    return uid("sheet", key)


def title_block(comment2):
    return ["title_block", ["title", Q(TITLE["title"])], ["date", Q(TITLE["date"])], ["rev", Q(TITLE["rev"])],
            ["company", Q(TITLE["company"])], ["comment", 1, Q("issue 551")], ["comment", 2, Q(comment2)],
            ["comment", 3, Q("Generated by gen_sch.py from design.py: edit design.py and rerun, not this file")]]


def text_item(s, x, y, key, size=1.27, bold=False, justify="left top"):
    return ["text", Q(s), ["exclude_from_sim", "no"], ["at", round(x, 4), round(y, 4), 0],
            effects(size, justify, bold=bold), ["uuid", uid("text", key)]]


def rect_item(r, key, width=0.254, kind="dash"):
    return ["rectangle", ["start", round(r[0], 4), round(r[1], 4)], ["end", round(r[2], 4), round(r[3], 4)],
            ["stroke", ["width", width], ["type", kind]], ["fill", ["type", "none"]], ["uuid", uid("rect", key)]]


def symbol_item(c, path):
    p = c.part
    ox, oy = c.origin
    rot = c.rot
    dnp = bool(getattr(p, "dnp", False))
    lsym = flat_symbol(c.lib_id)
    lprops = {str(q[1]): str(q[2]) for q in findall(lsym, "property")}
    is_power = find(lsym, "power") is not None
    node = ["symbol", ["lib_id", Q(c.lib_id)], ["at", ox, oy, rot], ["unit", c.unit], ["exclude_from_sim", "no"],
            ["in_bom", "no" if (dnp or is_power or p.ref.startswith(("TP", "MH"))) else "yes"], ["on_board", "no" if is_power else "yes"],
            ["dnp", "yes" if dnp else "no"], ["uuid", uid("sym", p.ref, c.unit)]]

    def prop(name, value, at=None, hide=True):
        x, y = at if at else (ox, oy)
        node.append(["property", Q(name), Q(value), ["at", round(x, 4), round(y, 4), rot],
                     effects(1.27, None, hide=hide)])

    prop("Reference", p.ref, (ox + c.ref_at[0], oy + c.ref_at[1]), hide=is_power)
    prop("Value", p.value, (ox + c.val_at[0], oy + c.val_at[1]), hide=False)
    prop("Footprint", p.footprint)
    prop("Datasheet", lprops.get("Datasheet", "~"))
    prop("Description", lprops.get("Description", ""))
    if not is_power:
        prop("LCSC", p.lcsc)
        if p.mpn:
            prop("MPN", p.mpn)
    for n in c.pin_nums:
        node.append(["pin", Q(n), ["uuid", uid("pin", p.ref, c.unit, n)]])
    node.append(["instances", ["project", Q(PROJECT), ["path", Q(path), ["reference", Q(p.ref)], ["unit", c.unit]]]])
    return node


def wiring_items(c):
    items = []
    ox, oy = c.origin
    for s in c.stubs:
        (px, py), (ex, ey), d = s["p"], s["e"], s["d"]
        a = {(-1, 0): 180, (1, 0): 0, (0, -1): 90, (0, 1): 270}[d]
        P = (round(ox + px, 4), round(oy + py, 4))
        E = (round(ox + ex, 4), round(oy + ey, 4))
        key = (c.part.ref, c.unit, px, py)
        items.append(["wire", ["pts", ["xy", *P], ["xy", *E]], ["stroke", ["width", 0], ["type", "default"]],
                      ["uuid", uid("wire", *key)]])
        if s["glob"]:
            just = "left" if a in (0, 90) else "right"
            items.append(["global_label", Q(s["net"]), ["shape", "passive"], ["at", E[0], E[1], a],
                          effects(1.27, just), ["uuid", uid("glabel", *key)],
                          ["property", Q("Intersheetrefs"), Q("${INTERSHEET_REFS}"), ["at", E[0], E[1], 0],
                           effects(1.27, "left", hide=True)]])
        else:
            just = "left bottom" if a in (0, 90) else "right bottom"
            items.append(["label", Q(s["net"]), ["at", E[0], E[1], a], effects(1.27, just),
                          ["uuid", uid("label", *key)]])
    for (px, py) in c.ncs:
        items.append(["no_connect", ["at", round(ox + px, 4), round(oy + py, 4)],
                      ["uuid", uid("nc", c.part.ref, c.unit, px, py)]])
    return items


def chassis_note():
    """Which mounting holes carry which chassis net (design.py splits it so no chassis track crosses a barrier)."""
    nets = design.nets()
    ch = sorted(n for n in nets if n.startswith("CHASSIS"))
    parts = {n: ", ".join(r if pin == "1" or not r.startswith("J") else f"{r} shell" for r, pin in nets[n]) for n in ch}
    loose = [p.ref for p in design.PARTS if p.block == "MECH" and not any(p.pins.values())]
    s = "Chassis: " + "; ".join(f"{n} = {parts[n]}" for n in ch) + "."
    if len(ch) > 1:
        s += f" {' and '.join(ch)} are joined by the enclosure (through the metal standoffs), not on the board, " \
             "so no chassis track crosses an isolation barrier."
    if loose:
        s += f" {', '.join(loose)}: mechanical only, no net."
    return s


def crossing_parts():
    """Parts that bridge LOGIC and an isolated domain, by domain."""
    out = {}
    for p in design.PARTS:
        if p.block == "LOGIC_ISO" and p.domain not in ("LOGIC", "CHASSIS"):
            out.setdefault(p.domain, []).append(p.ref)
    return out


def write_sheet(key, groups, paper, page):
    name, fname, header = SHEETS[key]
    sid = sheet_uuid(key)
    path = f"/{ROOT_UUID}/{sid}"
    used = []
    for g in groups:
        for c in g.cells:
            if c.lib_id not in used:
                used.append(c.lib_id)
    items = []
    items.append(text_item(header, 15.24, 13.97, (key, "header"), size=3.0, bold=True))
    cross = crossing_parts()
    dom = {"head": "HEAD", "laser": "LASER", "field": "FIELD"}.get(key)
    sub = SHEET_DESC[key]
    if dom:
        gnd = design.DOMAINS[dom][0]
        sub += (f"  Isolated domain {dom} ({gnd}); parts that cross the barrier: {', '.join(cross.get(dom, []))}. "
                f"Global labels (flag shape) are nets shared with other sheets.")
    else:
        sub += "  Global labels (flag shape) are nets shared with other sheets; plain labels stay on this sheet."
    items.append(text_item("\n".join(textwrap.wrap(sub, int((paper_w(paper) - 40) / 1.12))[:2]), 15.24, 18.5,
                           (key, "sub"), size=1.27))
    for gi, g in enumerate(groups):
        r = g.rect_mm()
        items.append(rect_item(r, (key, gi, g.title)))
        items.append(text_item(g.title, r[0] + 1.27, r[1] + 1.27, (key, gi, "title"), size=2.032, bold=True))
        if g.lines:
            items.append(text_item("\n".join(g.lines), r[0] + 1.27, r[1] + 4.6, (key, gi, "note")))
        for c in g.cells:
            items.append(symbol_item(c, path))
            items += wiring_items(c)
    doc = ["kicad_sch", ["version", 20250114], ["generator", Q("eeschema")], ["generator_version", Q("9.0")],
           ["uuid", uid("file", key)], ["paper", Q(paper)], title_block(f"Sheet {page}: {name}. {header}"),
           ["lib_symbols", *[flat_symbol(l) for l in used]], *items, ["embedded_fonts", "no"]]
    (HERE / fname).write_text(dump(doc) + "\n")


def write_root(pages, flags):
    items = []
    items.append(text_item("FT-1 scan controller", 15.24, 17.78, "root-title", size=5.0, bold=True))
    overview = ("Raspberry Pi Pico 2 driving: isolated XY2-100 (RS-422) to the hurrySCAN 25 scan head, an isolated "
                "0-10 V laser power set point, an isolated laser gate held off by two hardware watchdogs, and four "
                "isolated 24 V status inputs. Board 166 x 100 mm, 4 layers, in a Hammond 1590D. Circuit: "
                "../design/spec.md. Parts and nets: design.py (one source for this schematic, the board and the BOM).")
    items.append(text_item("\n".join(textwrap.wrap(overview, 135)), 15.24, 27.94, "root-overview", size=1.778))
    x0, y0, w, h, step = 15.24, 55.88, 63.5, 30.48, 78.74
    sheets = []
    for i, key in enumerate(SHEETS):
        name, fname, header = SHEETS[key]
        x = x0 + i * step
        sheets.append(["sheet", ["at", x, y0], ["size", w, h], ["exclude_from_sim", "no"], ["in_bom", "yes"],
                       ["on_board", "yes"], ["dnp", "no"], ["stroke", ["width", 0.1524], ["type", "solid"]],
                       ["fill", ["color", 0, 0, 0, 0.0]], ["uuid", sheet_uuid(key)],
                       ["property", Q("Sheetname"), Q(name), ["at", x, round(y0 - 0.7112, 4), 0],
                        effects(1.27, "left bottom")],
                       ["property", Q("Sheetfile"), Q(fname), ["at", x, round(y0 + h + 0.5928, 4), 0],
                        effects(1.27, "left top")],
                       ["instances", ["project", Q(PROJECT), ["path", Q(f"/{ROOT_UUID}"), ["page", Q(str(pages[key]))]]]]])
        items.append(text_item("\n".join(textwrap.wrap(header, 34)), x + 1.27, y0 + 2.54, ("root", key, "hdr"),
                               size=1.524, bold=True))
        items.append(text_item("\n".join(textwrap.wrap(SHEET_DESC[key], 40)), x, y0 + h + 3.81, ("root", key, "desc")))
    cross = crossing_parts()
    iso = ("ISOLATION BARRIERS. Four ground domains: LOGIC (GND, tied to chassis only at the 24 V entry: R37 to "
           "CHASSIS_E), "
           "HEAD (GND_H), LASER (GND_L) and FIELD (0V_F). Only these parts cross a barrier: "
           + "; ".join(f"{d}: {', '.join(v)}" for d, v in cross.items())
           + f". On the board each barrier is a {2 * design.BAR_HW:.1f} mm keep-out on all layers, and the 1 W "
             "DC-DC modules (1.5 kVDC) set the isolation rating. GND_H bleeds to CHASSIS through R23 (1M) and C32 "
             "(4.7 nF, 1 kV). " + chassis_note() + " The laser gate needs both the gate isolator (U20) on and the arm opto (U21) lit; ARM needs "
             "both watchdogs (SYNC frames and the firmware heartbeat) alive.")
    lines = textwrap.wrap(iso, 120)
    yb = 115.57
    hb = 6.0 + 2.6 * len(lines) + 2.5
    items.append(rect_item([15.24, yb, 15.24 + 120 * 1.36 + 8, yb + hb], "root-iso", width=0.508, kind="dash_dot"))
    items.append(text_item("Isolation", 17.78, yb + 1.27, "root-iso-title", size=2.032, bold=True))
    items.append(text_item("\n".join(lines), 17.78, yb + 5.08, "root-iso-text", size=1.524))
    paths = ("SIGNAL PATHS. Scan head: Pico 2 PIO -> U31/U32 isolators -> four SP3485 drivers -> SM712 ESD -> DB-25 "
             "J2 -> hurrySCAN 25 (XY2-100: CLK, SYNC, X, Y out; Z not fitted; STATUS back through U38 and U32). Laser power: "
             "Pico 2 SPI -> U23 -> DAC8551 (REF3025 2.5 V) -> OPA197 x4 -> AOUT 0-10 V on J3, clamped to 0 V by Q1 "
             "unless armed. Laser gate: Pico GATE_REQ AND ARM (frame watchdog U10 AND firmware watchdog U12) -> "
             "U20 (gate isolator) and U21 (arm opto) -> UCC27517 -> GATE_OUT on J3. Status: J4 24 V inputs -> EL357N optos -> IN1-IN4.")
    yp = yb + hb + 5.08
    plines = textwrap.wrap(paths, 120)
    items.append(text_item("\n".join(plines), 17.78, yp, "root-paths", size=1.524))
    yl = yp + 2.6 * len(plines) + 5.08
    legend = ("Reading the sheets: every pin ends in a short wire and a net label. Flag-shaped (global) labels are "
              "nets shared between sheets; plain labels are local to their sheet. X marks an unused pin. Grayed, "
              "crossed parts are not fitted (DNP). Footprint, LCSC and MPN are fields on each symbol. "
              f"PWR_FLAGs ({', '.join(f.pins['1'] for f in flags)}) only tell ERC that a net is driven.")
    items.append(text_item("\n".join(textwrap.wrap(legend, 120)), 17.78, yl, "root-legend", size=1.524))
    doc = ["kicad_sch", ["version", 20250114], ["generator", Q("eeschema")], ["generator_version", Q("9.0")],
           ["uuid", ROOT_UUID], ["paper", Q("A3")], title_block("Sheet 1: root (block overview)"),
           ["lib_symbols"], *items, *sheets, ["sheet_instances", ["path", Q("/"), ["page", Q("1")]]],
           ["embedded_fonts", "no"]]
    (HERE / f"{PROJECT}.kicad_sch").write_text(dump(doc) + "\n")


def write_project(pages):
    (HERE / "sym-lib-table").write_text(
        '(sym_lib_table\n  (version 7)\n  (lib (name "scan_controller")(type "KiCad")'
        '(uri "${KIPRJMOD}/lib/scan_controller.kicad_sym")(options "")(descr "FT-1 scan controller symbols"))\n)\n')
    (HERE / "fp-lib-table").write_text(
        '(fp_lib_table\n  (version 7)\n  (lib (name "scan_controller")(type "KiCad")'
        '(uri "${KIPRJMOD}/lib/scan_controller.pretty")(options "")(descr "FT-1 scan controller footprints"))\n)\n')
    pro = HERE / f"{PROJECT}.kicad_pro"
    if pro.exists():
        data = json.loads(pro.read_text())
    else:
        tmpl = Path("/usr/share/kicad/template/kicad.kicad_pro")
        data = json.loads(tmpl.read_text()) if tmpl.exists() else {}
        for k in ("board", "net_settings"):          # gen_pcb.py owns these
            data.pop(k, None)
    data.setdefault("meta", {})["filename"] = f"{PROJECT}.kicad_pro"
    data["meta"].setdefault("version", 3)
    data["sheets"] = [[str(ROOT_UUID), "Root"]] + [[str(sheet_uuid(k)), SHEETS[k][0]] for k in SHEETS]
    # tighter global-label boxes and local-label offsets, so labels on adjacent 2.54 mm pins don't overlap
    data.setdefault("schematic", {}).setdefault("drawing", {}).update({"label_size_ratio": 0.2,
                                                                       "text_offset_ratio": 0.08})
    pro.write_text(json.dumps(data, indent=2) + "\n")


def generate():
    groups, flags, net_sheets, _ = build()
    pages = {k: i + 2 for i, k in enumerate(SHEETS)}
    layout = {"sheets": {}}
    for key in SHEETS:
        gs = [g for g in groups if g.sheet == key]
        paper, pw, ph = layout_sheet(gs)
        write_sheet(key, gs, paper, pages[key])
        layout["sheets"][key] = {"name": SHEETS[key][0], "file": SHEETS[key][1], "page": pages[key], "paper": paper,
                                 "size_mm": [pw, ph],
                                 "groups": [{"title": g.title, "rect_mm": [round(v, 2) for v in g.rect_mm()],
                                             "refs": sorted({c.part.ref for c in g.cells})} for g in gs]}
        print(f"{key:6s} {paper}  {len(gs)} groups, {sum(len(g.cells) for g in gs)} symbol units")
    write_root(pages, flags)
    write_project(pages)
    OUT.mkdir(exist_ok=True)
    layout["flags"] = {f.ref: f.pins["1"] for f in flags}
    layout["global_nets"] = sorted(n for n, s in net_sheets.items() if len(s) > 1)
    (OUT / "schematic_layout.json").write_text(json.dumps(layout, indent=1) + "\n")
    print(f"{len(design.PARTS)} parts, {len(design.nets())} nets, {len(flags)} PWR_FLAGs, "
          f"{len(layout['global_nets'])} global nets")
    return layout


# ------------------------------------------------------------------------------------------------
# ERC, netlist check, PDF / SVG / PNG
# ------------------------------------------------------------------------------------------------
def run(cmd):
    r = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-2000:], file=sys.stderr)
    return r


# ERC findings that are accepted, with the reason recorded in the project file as an exclusion:
# (type, regex every item's description must match, comment)
ACCEPTED_ERC = [
    ("pin_to_pin", r"^Symbol A1 Pin \d+ \[(GND|AGND), Power output",
     "The stock RaspberryPi_Pico symbol types GND and AGND as power outputs; design.py ties AGND to GND as the "
     "Pico datasheet allows when the ADC needs no separate ground, so this is not a short (issue 551)."),
]


def set_erc_exclusions(excl):
    pro = HERE / f"{PROJECT}.kicad_pro"
    data = json.loads(pro.read_text())
    erc = data.setdefault("erc", {})
    erc["erc_exclusions"] = excl
    erc.setdefault("meta", {"version": 0})
    pro.write_text(json.dumps(data, indent=2) + "\n")


def accepted_exclusions(erc_json):
    """Exclusion keys (KiCad's SCH_MARKER serialization) for the ERC findings listed in ACCEPTED_ERC."""
    excl = []
    for sh in erc_json.get("sheets", []):
        path = sh.get("uuid_path", "")
        for v in sh.get("violations", []):
            for typ, rx, why in ACCEPTED_ERC:
                items = v.get("items", [])
                if v.get("type") == typ and items and all(re.search(rx, i["description"]) for i in items):
                    x, y = items[0]["pos"]["x"], items[0]["pos"]["y"]
                    ids = [i["uuid"] for i in items] + [""] * (2 - len(items))
                    excl.append([f"{typ}|{round(x * 1e6)}|{round(y * 1e6)}|{ids[0]}|{ids[1]}|{path}|{path}|{path}",
                                 why])
    return excl


def export(layout):
    sch = f"{PROJECT}.kicad_sch"
    OUT.mkdir(exist_ok=True)
    set_erc_exclusions([])
    run(["kicad-cli", "sch", "erc", "--format", "json", "--severity-all", "-o", str(OUT / "erc.json"), sch])
    excl = accepted_exclusions(json.loads((OUT / "erc.json").read_text()))
    set_erc_exclusions(excl)
    run(["kicad-cli", "sch", "erc", "--format", "report", "-o", str(OUT / "erc.rpt"), sch])
    run(["kicad-cli", "sch", "erc", "--format", "json", "--severity-all", "-o", str(OUT / "erc.json"), sch])
    print(f"ERC: {len(excl)} accepted finding(s) excluded in {PROJECT}.kicad_pro (see ACCEPTED_ERC)")
    rpt = (OUT / "erc.rpt").read_text() if (OUT / "erc.rpt").exists() else ""
    m = re.search(r"\*\* ERC messages: (\d+)\s+Errors (\d+)\s+Warnings (\d+)", rpt)
    print("ERC:", m.group(0).replace("\n", " ") if m else "no summary (see out/erc.rpt)")
    run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", str(OUT / f"{PROJECT}.net"), sch])
    symbol_paths()
    chk = run([sys.executable, str(HERE / "check_netlist.py")])
    print(chk.stdout.strip())
    run(["kicad-cli", "sch", "export", "pdf", "-o", str(OUT / "schematic.pdf"), sch])
    run(["kicad-cli", "sch", "export", "svg", "-o", str(OUT), sch])
    renders(layout)
    return chk.returncode


def symbol_paths():
    """out/symbol_paths.json: ref -> the KiCad path a board footprint needs to link to its symbol
    (footprint.SetPath(KIID_PATH(path)), plus the Sheetname / Sheetfile fields), read from the exported netlist."""
    tree = parse((OUT / f"{PROJECT}.net").read_text())
    res = {}
    for c in findall(find(tree, "components"), "comp"):
        ref = str(find(c, "ref")[1])
        if ref.startswith("#"):
            continue
        sp = find(c, "sheetpath")
        props = {str(find(q, "name")[1]): str(find(q, "value")[1]) for q in findall(c, "property") if find(q, "value")}
        res[ref] = {"path": str(find(sp, "tstamps")[1]) + str(find(c, "tstamps")[1]),
                    "sheetname": props.get("Sheetname", ""), "sheetfile": props.get("Sheetfile", "")}
    (OUT / "symbol_paths.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")


def renders(layout):
    """1920x1080 PNGs: one per sheet (whole sheet) and one per group, from the PDF."""
    try:
        from PIL import Image
    except ImportError:
        print("PIL missing: no PNG renders", file=sys.stderr)
        return
    RENDERS.mkdir(parents=True, exist_ok=True)
    for f in RENDERS.glob("*.png"):
        f.unlink()
    pdf = OUT / "schematic.pdf"
    W, H = 1920, 1080

    def crop(page, rect, out, margin=4.0):
        x0, y0, x1, y1 = rect[0] - margin, rect[1] - margin, rect[2] + margin, rect[3] + margin
        wmm, hmm = x1 - x0, y1 - y0
        dpi = min(W / (wmm / 25.4), H / (hmm / 25.4), 600.0)
        px = lambda v: int(round(v / 25.4 * dpi))  # noqa: E731
        tmp = RENDERS / "_tmp"
        r = subprocess.run(["pdftoppm", "-png", "-r", f"{dpi:.3f}", "-f", str(page), "-l", str(page),
                            "-x", str(px(x0)), "-y", str(px(y0)), "-W", str(px(wmm)), "-H", str(px(hmm)),
                            "-singlefile", str(pdf), str(tmp)], capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stderr, file=sys.stderr)
            return
        im = Image.open(f"{tmp}.png").convert("RGB")
        im.thumbnail((W, H))
        canvas = Image.new("RGB", (W, H), "white")
        canvas.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
        canvas.save(out)
        Path(f"{tmp}.png").unlink()

    crop(1, [10, 10, 410, 287], RENDERS / "00_root.png", margin=0)
    for key, s in layout["sheets"].items():
        pw, ph = s["size_mm"]
        crop(s["page"], [8, 8, pw - 8, ph - 8], RENDERS / f"{s['page']:02d}_{key}.png", margin=0)
        for i, g in enumerate(s["groups"], start=1):
            slug = re.sub(r"[^a-z0-9]+", "-", g["title"].lower()).strip("-")
            crop(s["page"], g["rect_mm"], RENDERS / f"{s['page']:02d}_{key}_{i:02d}_{slug}.png")
    print(f"renders: {len(list(RENDERS.glob('*.png')))} PNGs in {RENDERS.relative_to(HERE)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--no-export", action="store_true", help="write the schematic files only")
    a = ap.parse_args()
    layout = generate()
    if not a.no_export:
        sys.exit(export(layout))


if __name__ == "__main__":
    main()
