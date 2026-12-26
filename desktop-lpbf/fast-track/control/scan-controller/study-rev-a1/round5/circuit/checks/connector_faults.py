#!/usr/bin/env python3
"""Item 6: every off-board pin, each cable fault, and what it does to the board and to the far end.

Fresh review 2 of 2 (issue 551). The part values and sizes are read from round 4's exported netlist; the far ends are PR 506's wiring
plan (files) and the public documents in ../datasheets/FAR-END-documents.md. Each row is *calculated* unless it says
otherwise. "Outcome" is one of:
  safe      the laser gate ends up off, nothing is damaged
  unnoticed the board keeps working and nothing shows the fault
  damage    a named part is overloaded
  unsafe    a permit can read true when it should not
  unknown   depends on a far-end property that is not public

Run:  python3 connector_faults.py     (writes out/connector_faults.md and .json)
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
# The exported netlist carries every part's value and footprint, including the parts design.py makes in loops;
# netlist_three_ways.py shows it equals design.py and the board file pin for pin.
net = (HERE.parents[2] / "round4" / "out" / "scan-controller.net").read_text()
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
PARTS = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(
    r'\(comp \(ref "([^"]+)"\)\s*\(value "([^"]*)"\)\s*\(footprint "([^"]*)"\)', net)}
assert len(PARTS) == 227, len(PARTS)


def rval(ref):
    t = PARTS[ref][0].split()[0]
    mult = 1.0
    if t.endswith("k"):
        mult, t = 1e3, t[:-1]
    elif t.endswith("M"):
        mult, t = 1e6, t[:-1]
    elif t.endswith("R"):
        t = t[:-1]
    return float(t) * mult


def rsize(ref):
    m = re.search(r"R_(\d{4})_", PARTS[ref][1])
    assert m, (ref, PARTS[ref])
    return m.group(1)


RATED = {"0603": 0.1, "0805": 0.125, "1206": 0.25}       # W, the usual thick-film ratings at 70 C
R34, R29, R35, R30 = rval("R34"), rval("R29"), rval("R35"), rval("R30")
R41, R44 = rval("R41"), rval("R44")
R20, R21, R22 = rval("R20"), rval("R21"), rval("R22")
R51 = rval("R51")
V24 = (19.2, 24.0, 28.8)                 # the 24 V rail's range used throughout this review
V12L = (11.01, 12.22, 13.48)             # limits_and_timing.py
VF_GREEN, VF_OPTO, VF_DIODE = 3.0, 1.2, 0.7   # green: 2.6 to 3.1 V at 5 mA (KENTO sheet); as first_pass.py

rows = []


def row(conn, pin, fault, effect, outcome, basis="calculated", known=""):
    rows.append(dict(conn=conn, pin=pin, fault=fault, effect=effect, outcome=outcome, basis=basis, known=known))


# ---------------------------------------------------------------------------------------------------------- J1
row("J1", "1 +24V_IN", "open", "board off; with USB in, the Pico and the logic stay up (USB-only state): gate and "
    "0-10 V at 0 V, LASER_PG low", "safe", "files")
row("J1", "2 GND", "open", "the board keeps running: its 0.1 to 0.2 A returns through R37, the box and PE, and "
    "through the USB shield", "unnoticed", "files", "C9")
row("J1", "1-2", "shorted in the cable or plug", "not through the board: the cabinet supply's 10 A (15 A for 2 to 3 s "
    "at a time) through 20 AWG cores, and no DC fuse in the feed", "damage (cable, off-board)", "files", "C1")
row("J1", "1-2", "swapped", "+24 V on board GND: 7 to 10 A through R37 (0805 jumper), 4 to 5 A through the USB "
    "ground; F1 and D1 are not in the loop", "damage (R37, USB cable, the Pi's ground)", "j1_reversed.py", "C1")
row("J1", "1", "plugged live", "13 to 53 % of F1's melting figure per plug", "safe", "f1_hotplug.py (simulated)")

# ---------------------------------------------------------------------------------------------------------- J4
i_on = [(v - VF_GREEN - VF_OPTO) / R41 for v in V24]
p_on = [i * i * R41 for i in i_on]
row("J4", "1-3 FIN1-FIN3", "normal, on", f"{1e3 * i_on[0]:.1f} / {1e3 * i_on[1]:.1f} / {1e3 * i_on[2]:.1f} mA, "
    f"{p_on[2]:.2f} W at most in a {RATED[rsize('R41')]} W resistor", "safe")
i_rev = (V24[2] - VF_DIODE) / R41
row("J4", "1-3", "reversed against 0V_F", f"{1e3 * i_rev:.1f} mA through the 1N4148W, {i_rev ** 2 * R41:.2f} W in "
    "the resistor; the LEDs see 0.7 V", "safe")
row("J4", "1-3", "open, or shorted to 0V_F or the shield", "input off: no permit (IN1, IN2) or SAFETY_OK false "
    "(IN3). A short to 0 V also shorts the 24 V source behind it, which has no fuse", "safe for the board", "files")
row("J4", "1-2 FIN1-FIN2", "shorted together", "each input follows the other, so P1 becomes O2_OK OR valve-open "
    "instead of AND: with the valve open and the oxygen high, P1 reads true", "unsafe", "files",
    "in the gate review's fault list as 'the two bridged'")
row("J4", "1-3", "shorted to a +24 V core", "the input reads on whatever its source does", "unsafe", "files",
    "same class as the row above")
row("J4", "2 FIN2", "valve G-04 switched off with no diode across its coil", "0.4 to 2 kV across R42, 3 to 97 mJ "
    "in it, for 0.05 to 1 ms each time", "damage (R42, in time)", "in2_coil_kick.py (simulated)", "C15")
i4 = [(v - VF_OPTO) / R44 for v in (3.0, 3.3, 5.0)]
row("J4", "4 FIN4", "normal, 3.0 / 3.3 / 5.0 V high level", f"{1e3 * i4[0]:.1f} / {1e3 * i4[1]:.1f} / "
    f"{1e3 * i4[2]:.1f} mA; the opto has to sink {1e3 * 3.3 / R51:.2f} mA", "safe")
i4_24 = [(v - VF_OPTO) / R44 for v in V24]
row("J4", "3-4 FIN3-FIN4, or 4 to +24 V", "shorted", f"{1e3 * i4_24[1]:.0f} mA (LED limit 50 mA) and "
    f"{i4_24[1] ** 2 * R44:.1f} W in a {RATED[rsize('R44')]} W resistor (up to {i4_24[2] ** 2 * R44:.1f} W at "
    "28.8 V); 24 V also reaches the heartbeat source's output pin", "damage (R44, U44, the heartbeat source)",
    "calculated", "C6")
row("J4", "4 FIN4", "open, shorted to 0V_F, or stuck high", "no falling edges: P2 drops within 169 to 324 ms",
    "safe", "limits_and_timing.py")
row("J4", "5 0V_F", "open", "all four inputs dark", "safe", "files")
row("J4", "plug", "the laser's 4-pin plug put in J4 (two positions fit)", "the laser's inputs meet resistors and "
    "LEDs; J4 drives nothing", "safe", "files; header type from LCSC's part record")
row("J4", "plug", "J4's 5-pin plug offered to J3", "does not enter: the header is the closed type, 4 positions",
    "safe", "LCSC's part record and photo for C441184")

# ---------------------------------------------------------------------------------------------------------- J3
p34 = [v * v / R34 for v in V12L]
row("J3", "1 GATE_OUT", "shorted to GND_L (pin 2) while the gate is high", f"{p34[0]:.2f} / {p34[1]:.2f} / "
    f"{p34[2]:.2f} W in R34, a {RATED[rsize('R34')]} W part; it burns open and the gate is dead",
    "damage (R34), then safe", "calculated", "C5")
for rin in (50.0, 2000.0, 4000.0):
    v = V12L[1] * rin / (R34 + rin) if rin > 100 else V12L[1] * rin / (R34 + rin)
    p = (V12L[1] / (R34 + rin)) ** 2 * R34
    row("J3", "1 GATE_OUT", f"a laser input of {rin:.0f} ohm", f"{v:.1f} V at the laser, {1e3 * p:.0f} mW in R34",
        "safe" if p <= RATED[rsize("R34")] else "damage (R34)", "calculated",
        "IPG's guide: 6 mA sink, 5 to 24 V" if rin > 100 else "a 50 ohm input would be C5 again")
row("J3", "1 GATE_OUT", "open", "the laser's modulation input is left to itself", "unknown", "document",
    "C11: measure the open input on arrival")
i_sc = 0.065
row("J3", "3 AOUT", "shorted to GND_L (pin 2 or 4) at a high set point", f"the amplifier limits at about "
    f"{1e3 * i_sc:.0f} mA: {i_sc ** 2 * R29:.2f} W in R29, a {RATED[rsize('R29')]} W part, and PS2 at about "
    f"{38 + 65} to {54 + 65} mA against its 83 mA rating", "damage (R29 in time; PS2 overloaded)", "calculated",
    "C22")
row("J3", "3 AOUT", "open", "the laser's analog input is left to itself", "unknown", "document", "C11")
row("J3", "2, 4 GND_L", "one open", "the other carries both returns", "unnoticed", "files")
row("J3", "1, 3", "24 V put on the pin by a wiring error at the laser end", "D11 (15 V) or D10 (12 V) conducts "
    "with the laser side's supply behind it, if GND_L finds that supply's return", "damage (D10 or D11)",
    "suspected", "meter the harness at the laser end before it meets the laser")
row("J3", "plug", "plugged or pulled live", "gate low and output at its set point through 100 and 49.9 ohm: no "
    "stress on the board. What the laser does when its inputs open with emission on is not public", "unknown",
    "document", "C11")

# ---------------------------------------------------------------------------------------------------------- J2
row("J2", "CLK, SYNC, X or Y pair", "one wire or the pair open", "the head gets no valid frame or one dead channel; "
    "whether its status word shows that is not public. Nothing in hardware ties the gate to it", "unknown",
    "document", "C8: pull each pair once at bring-up and watch STATUS and the firmware")
p_drv = 3.3 * 0.25
row("J2", "CLK, SYNC, X or Y pair", "the two wires shorted together", f"the driver's limit is up to 250 mA: "
    f"{p_drv:.2f} W in a 0.6 W package with no thermal shutdown in its data sheet, and PS1 (200 mA) overloaded, so "
    "the head side sags; STATUS then reads all ones and the firmware stops", "damage (driver, PS1, in time)",
    "data sheet, calculated", "C22")
row("J2", "ST pair", "open or head off", f"fail-safe bias {1e3 * 3.3 * R20 / (R20 + R21 + R22):.0f} mV: STATUS "
    "reads all ones, the firmware refuses to arm", "safe", "link_and_analog.py")
row("J2", "ST pair", "head on, board off", "the head's driver feeds +3V3_H backwards through R21 and R22 (680 ohm "
    "each): 2 mA at most, so the rail floats to about 1 V and the drivers, whose enables are tied to that rail, are "
    "starved rather than driving", "safe", "estimate", "bench: +3V3_H at TP30 with only the head powered")
row("J2", "any line", "shorted to the shell or the cable's shield", "GND_H is tied to the box only through 1 Mohm "
    "and 4.7 nF, so no current flows", "unnoticed", "files")
row("J2", "5, 18 (Z)", "as built", "not driven (U37 and D24 not fitted); SCANLAB marks them do-not-connect without "
    "the z option", "safe", "files, document")
row("J2", "plug", "plugged live", "the shell meets first and both chassis are at PE; the lines are RS-485 pins "
    "(15 V absolute) behind SM712 diodes", "safe", "data sheet")

# ---------------------------------------------------------------------------------------------------------- J9, USB
row("J9", "1-2", "shorted, or the button stuck", "the latch clocks only on the press's edge: no RESET is possible "
    "after the next permit loss", "safe", "files")
row("J9", "1 BTN_RC", "a wire leaving the box", "a logic input with 10 kohm and 100 nF and no series resistor or "
    "clamp: an 8 kV contact discharge (150 pF) lifts it by about 12 V against a 6.5 V absolute maximum",
    "damage (U53) if the wire leaves the box", "calculated", "keep the button and its wires on the box itself")
row("USB", "shield and ground", "as wired", "ties board GND to the Pi's ground, which PR 506 ties to the cabinet's "
    "0 V: a third return path, and the fault path of a swapped J1", "unnoticed", "files", "C1, C9")
row("USB", "plug", "plugged or pulled live", "D3 keeps the board's +5 V and the USB supply apart; the Pico's VBUS pin "
    "is not connected on the board", "safe", "files")

md = ["# Every off-board pin and its cable faults (item 6)", "",
      "Written by `checks/connector_faults.py` from `design.py`'s values, PR 506's wiring plan and the public "
      "documents. *Calculated* unless the basis column says otherwise.", "",
      "| Connector | Pin | Fault or condition | What happens | Outcome | Basis | Finding or note |",
      "|---|---|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['conn']} | {r['pin']} | {r['fault']} | {r['effect']} | {r['outcome']} | {r['basis']} | "
              f"{r['known']} |")
counts = {}
for r in rows:
    k = r["outcome"].split(" ")[0].rstrip(",")
    counts[k] = counts.get(k, 0) + 1
md += ["", "Outcomes: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) + f" ({len(rows)} rows)."]
(OUT / "connector_faults.md").write_text("\n".join(md) + "\n")
(OUT / "connector_faults.json").write_text(json.dumps(dict(rows=rows, counts=counts), indent=1))
for r in rows:
    print(f"{r['outcome'][:9]:9s} {r['conn']} {r['pin']}: {r['fault']}")
print(counts, len(rows), "rows")
