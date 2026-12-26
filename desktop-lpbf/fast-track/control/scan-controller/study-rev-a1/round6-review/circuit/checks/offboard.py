#!/usr/bin/env python3
"""Round 6 circuit review: what the board meets at the far end of each connector.

Three short calculations from round6/design.py's own values, each a second way of reaching a number another
review reached by simulation, plus the wiring of the 24 V entry read from the part list:

  1. J1 with its two wires swapped in the machine: which parts are in the loop.
  2. J4 pin 2 (IN2) on a valve coil with no diode: voltage on R42 and the energy it takes at switch-off.
  2b. J4 pin 3 (IN3) on the node of a relay coil: the most that can appear across R43.
  3. J3 pin 1 (GATE_OUT) into the laser's unmeasured input: the three cases that matter.
  4. The firmware heartbeat's window against late ticks.

Nothing here is measured. Values that come from outside the board (coil current, inductance, the laser's input) are
marked as estimates. Run:  python3 offboard.py [--md FILE]
"""
from __future__ import annotations

import importlib.util
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
STUDY = HERE.parents[2]


def load(path):
    spec = importlib.util.spec_from_file_location("design_r6_offboard", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


D = load(STUDY / "round6" / "design.py")
P = {p.ref: p for p in D.PARTS}


def ohms(ref):
    v = P[ref].value.split()[0]
    m = re.fullmatch(r"([0-9.]+)([RkM]?)", v)
    return float(m.group(1)) * {"": 1.0, "R": 1.0, "k": 1e3, "M": 1e6}[m.group(2)]


out = []
w = out.append

# ---------------------------------------------------------------------------------------------------------------
w("# Off-board loads at each connector (round 6)\n")
w("Written by `checks/offboard.py` from `round6/design.py`. Calculated; nothing measured.\n")

# 1. J1 swapped
w("## 1. J1's two wires swapped in the machine\n")
j1, f1, d1, r37 = P["J1"], P["F1"], P["D1"], P["R37"]
assert j1.pins == {"1": "+24V_IN", "2": "GND"}, j1.pins
assert set(f1.pins.values()) == {"+24V_IN", "+24V_F"} and set(d1.pins.values()) == {"+24V_F", "+24V"}
assert set(r37.pins.values()) == {"GND", "CHASSIS_E"} and r37.value == "0R" and not r37.dnp
mh3 = P["MH3"]
assert mh3.pins["1"] == "CHASSIS_E"
pico_gnd = sorted(int(k) for k, v in P["A1"].pins.items() if v == "GND")
w(f"- J1 pin 1 is `{j1.pins['1']}` and pin 2 is `{j1.pins['2']}`. F1 ({f1.value}) and D1 ({d1.value}) are both in "
  "the pin 1 leg, so with the wires swapped D1 blocks and the board's own circuits see nothing.")
w(f"- Pin 2 is the board's `GND`, and R37 ({r37.value}, 0805, fitted) joins `GND` to `CHASSIS_E` at mounting hole MH3, "
  "which touches the box through a metal standoff. The Pico's ground pins "
  f"({', '.join(str(n) for n in pico_gnd)}) are the same net, and so is its USB shell.")
w("- So a swapped pair puts the cabinet's +24 V on the box and on the USB cable's ground. If the cabinet's 0 V is "
  "bonded to earth, as PR 506 draws it, that is a short of the 24 V supply through R37 and the USB ground, and "
  "neither F1 nor D1 is in that loop. A 10 A supply against an 0805 jumper: R37 opens first, then the USB ground "
  "carries it. On a floating bench supply the same swap does nothing, so a bench test would not show it.")
w("- Smallest fix, no board change: a fuse of 1 to 2 A in the cabinet's feed to X4:31, and a meter check of polarity "
  "at the loose plug before J1 is first plugged in the machine.\n")

# 2. IN2 on a coil
w("## 2. IN2 (J4 pin 2) on valve G-04's coil with no diode across the coil\n")
r42 = ohms("R42")
assert P["D52"].pins == {"1": "FA2", "2": "0V_F"}        # cathode on FA2: conducts when the pin goes negative
w(f"When the relay opens, the coil's current has one path left: up through D52 and back through R42 ({r42/1e3:.1f} k, "
  "1206). The pin goes negative by the coil current times R42, unless the relay's contact arcs first.\n")
w("| Coil current (estimate) | Inductance (estimate) | Voltage across R42 with a clean break | Time constant L/R | Energy, shared by R42 and the arc |")
w("|---|---|---|---|---|")
for i in (0.25, 0.44):
    for L in (0.1, 0.3, 1.0):
        w(f"| {i:.2f} A | {L:.1f} H | {i * r42:,.0f} V | {L / r42 * 1e6:.0f} us | {0.5 * L * i * i * 1e3:.0f} mJ |")
w("")
w("R42 is a 0.25 W part with a 200 V working voltage (LCSC's record). Every row is far above that, at every "
  "switch-off of the valve. The likely end is R42 drifting high or opening, which reads as \"valve shut\": no permit. "
  "With a diode across the coil the pin stays within a volt of 0 V. The fix is the diode, at the coil; nothing on "
  "the board.\n")

# 2b. IN3 on the node of K3's coil (added 11:29 UTC on the review day)
w("## 2b. IN3 (J4 pin 3) on the safety relay's auxiliary output, which also feeds relay K3's coil\n")
r43 = ohms("R43")
assert P["D53"].pins == {"1": "FA3", "2": "0V_F"} and P["R43"].pins == {"1": "FIN3", "2": "FA3"}
w("PR 506's wire list puts IN3 on the safety relay's auxiliary transistor output (wire 330-4), the node that also "
  "feeds K3's coil, the Pi's optocoupler and, as an option, the door-sign relay K5 (wires 330-1 to 330-3). No "
  "diode is drawn across those coils either. When the output switches off, the coil current that returns through "
  f"D53 and R43 ({r43/1e3:.1f} k, 1206) is at most all of it. PR 506's io-list calls K3 a \"24 VDC signal "
  "relay\"; its `wiring/make_wiring.py` names the part, Phoenix PLC-RSC-24DC/21 (2966171), and the installed "
  "review gives 9 mA a coil for it. If that module carries its own freewheeling diode (not checked: no file here "
  "says so), K3 adds nothing. The other rows are a range for such relays.\n")
w("| Coil current on the node (assumed) | Coil power at 24 V | Most across R43 | Against 200 V |")
w("|---|---|---|---|")
for i in (0.009, 0.019, 0.030):
    w(f"| {i * 1e3:.0f} mA | {24 * i:.2f} W | {i * r43:.0f} V | {'inside' if i * r43 < 200 else 'OVER'} |")
w("")
w(f"R43 stays inside its 200 V up to {int(200 / r43 * 1e3)} mA of coil current on the node (about 1 W of coils at "
  "24 V), and the other loads on the node take part of it. A signal relay or two are well under that, where the "
  "valve on IN2 is six to ten times over. No fix is needed.\n")

# 3. the laser's gate input
w("## 3. GATE_OUT (J3 pin 1) into the laser's gate input, which nobody has measured\n")
r34, r35 = ohms("R34"), ohms("R35")
w(f"The board gives +12V_L (11.0 to 13.6 V) through R34 ({r34:.0f} ohm, 0603, 0.1 W), with R35 ({r35/1e3:.0f} k) to "
  "`GND_L`.\n")
w("| If the laser's input is | Voltage at the input | Current | Power in R34 while the gate is high | Result |")
w("|---|---|---|---|---|")
for v in (11.0, 12.25, 13.6):
    i = 6e-3
    w(f"| a 6 mA sink (IPG's guide for the 24-pin interface), +12V_L {v:.2f} V | {v - i * r34:.1f} V | 6 mA | "
      f"{i * i * r34 * 1e3:.1f} mW | fine |")
for v in (11.0, 12.25, 13.6):
    i = v / (r34 + 50.0)
    w(f"| 50 ohm to its ground, +12V_L {v:.2f} V | {i * 50:.1f} V | {i * 1e3:.0f} mA | {i * i * r34:.2f} W | "
      "R34 at 5 to 8 times its rating; PS2 (84 mA) overloaded |")
for v in (11.0, 12.25, 13.6):
    i = (v - 5.7) / r34
    w(f"| a 5 V logic input with a clamp diode to its 5 V rail, +12V_L {v:.2f} V | about 5.7 V | {i * 1e3:.0f} mA "
      f"into the clamp | {i * i * r34:.2f} W | the laser's input protection carries {i * 1e3:.0f} mA for as long "
      "as the gate is high |")
w("")
w("The second and third rows are why J3 must not be plugged into the laser until its input has been measured "
  "(resistance first, then current against voltage up to 5 V), which the whole-machine review already asks for.\n")

# 4. heartbeat
w("## 4. The firmware heartbeat against late ticks\n")
r38, c52 = ohms("R38"), 100e-9
lo, nom, hi = r38 * 0.99 * c52 * 0.95 * 0.9 * 0.85, r38 * c52, r38 * 1.01 * c52 * 1.05 * 1.1 * 1.15
w(f"U12's window is R38 x C52 = {nom * 1e3:.2f} ms nominal; {lo * 1e3:.1f} to {hi * 1e3:.1f} ms with the one-shot's "
  "constant at 0.95 to 1.05, a 1 % resistor, the X7R capacitor's 10 % tolerance and its 15 % over temperature. It is "
  "fed by "
  "WD_HB's rising edges.\n")
w("| What the firmware does (PR 556, its own notes) | Rising edges apart | Shortest board (" + f"{lo * 1e3:.1f}" +
  " ms) | Nominal board (" + f"{nom * 1e3:.1f}" + " ms) |")
w("|---|---|---|---|")
for name, gap in (("normal: toggles every 1 ms", 2.0), ("one tick held 1.3 ms in EXECUTE", 3.3),
                  ("one tick held 2 ms on a USB reply the host does not read", 4.0),
                  ("both in the same period", 5.3)):
    g = gap * 1e-3
    w(f"| {name} | {gap:.1f} ms | {'ok' if g < lo else 'ARM drops'} | {'ok' if g < nom else 'ARM drops'} |")
w("")
w("A dropped ARM here cuts the gate and raises a hardware fault: a build that stops for no visible reason, not a "
  "hazard. The firmware fix is to toggle WD_HB from a timer that does not wait on USB; the board fix would be a "
  "larger R38, which lengthens the time a hung firmware keeps the gate.\n")

text = "\n".join(out)
if "--md" in sys.argv:
    pathlib.Path(sys.argv[sys.argv.index("--md") + 1]).write_text(text)
print(text)
