"""Round 4's laser gate and round 6's, under one set of worst-case rules.

Same method as gate_supply.py (which holds round 6's model): every node an interval, every chip asked "could its
output be high?", a chip outside its data sheet's range given the worst output, and +3V3, +12V_L and +5V_L swept as
independent numbers. Round 4's gate is modeled here from round4/design.py:

    U20  6N137S, LED from GATE_FINAL through R12 (150 ohm), output NGATE with R31 to +5V_L (low = gate on)
    U21  6N137S, LED from ARM, output NARM with R32 to +5V_L (low = armed)
    Q2   BSS138P, gate NARM, drain ARM_L with R33 to +5V_L (ARM_L high = armed)
    U27  UCC27517: IN+ = ARM_L, IN- = NGATE; output high only with IN+ high and IN- low

Data-sheet numbers used for round 4's extra parts:
    6N137S (Lite-On): specified for VCC 2.7-3.6 V and 4.5-5.5 V; output off for an LED current of 250 uA or less,
                      on for 5 mA or more; VOL 0.6 V max; LED about 1.0 V at 250 uA, 1.7 V max at 10 mA
    BSS138P (Nexperia): gate threshold 0.9 to 1.5 V at 250 uA

Three cases, each for both boards:
    A  no request, every part good
    B  no request, the arm channel's optocoupler output stuck low (one fault)
    C  GATE_FINAL high with ARM low (one fault on the logic side), which is what the arm channel is there to stop

    python3 gate_compare.py [--md FILE]
"""
from __future__ import annotations

import importlib.util
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
STUDY = HERE.parents[2]


def load(name, path, tolerate=False):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    try:
        spec.loader.exec_module(mod)
    except ImportError:
        if not tolerate:
            raise
    return mod


G6 = load("gate_supply", HERE / "gate_supply.py", tolerate=True)      # round 6's model; its report part is skipped
D4 = load("design_r4", STUDY / "round4" / "design.py")
P4 = {p.ref: p for p in D4.PARTS}


def val4(ref):
    m = re.fullmatch(r"([0-9.]+)([RkM]?)", P4[ref].value.split()[0])
    return float(m.group(1)) * {"R": 1, "": 1, "k": 1e3, "M": 1e6}[m.group(2)]


# round 4's wiring, checked so that a different round 4 stops the script
assert P4["U27"].pins["3"] == "ARM_L" and P4["U27"].pins["4"] == "NGATE"
assert P4["Q2"].pins == {"1": "NARM", "2": "GND_L", "3": "ARM_L"}
assert set(P4["R31"].pins.values()) == {"+5V_L", "NGATE"} and set(P4["R33"].pins.values()) == {"+5V_L", "ARM_L"}
assert P4["U20"].pins["6"] == "NGATE" and P4["U21"].pins["6"] == "NARM"
R12_4, R33_4 = val4("R12"), val4("R33")
assert set(P4["R13"].pins.values()) == {"ARM", "OPTO_A_A"} and val4("R13") == G6.val("R13")   # same arm LED drive

LED_OFF_V = 1.0 + 250e-6 * R12_4          # GATE_FINAL below this cannot push 250 uA through R12 and the LED
LED_ON_V = 1.7 + 5e-3 * R12_4             # GATE_FINAL above this surely pushes 5 mA
Q2_VTH = (0.9, 1.5)
OPTO_BANDS, OPTO_VOL, OPTO_IOH = G6.OPTO_BANDS, G6.OPTO_VOL, G6.OPTO_IOH
U27_OFF_MIN, U27_ON_MAX, U27_VIL_MIN, U27_VIH_MAX = G6.U27_OFF_MIN, G6.U27_ON_MAX, G6.U27_VIL_MIN, G6.U27_VIH_MAX


def gate_r4(v33, v12, v5l, request, armed, fault=None, strict=frozenset()):
    in_band = any(a <= v5l <= b for a, b in OPTO_BANDS)
    if v33 >= G6.LVC_MIN:
        gf = (max(0.0, v33 - 0.3), v33) if request else (0.0, 0.1)
    else:
        gf = (0.0, v33)
    led_can, led_must = gf[1] > LED_OFF_V, gf[0] >= LED_ON_V
    if not in_band:
        ngate = (0.0, v5l)
    elif led_must:
        ngate = (0.0, OPTO_VOL)
    elif led_can:
        ngate = (0.0, v5l)
    else:
        ngate = (v5l - OPTO_IOH * 1e3, v5l)
    if fault == "U21 output stuck low":
        narm = (0.0, 0.1)
    elif not in_band:
        narm = (0.0, v5l)
    elif armed:
        narm = (0.0, OPTO_VOL)
    elif G6.ARM_LED_OFF_V < v33 < G6.LVC_MIN:
        narm = (0.0, v5l)                                # ARM's own gate is unspecified: the LED may be lit
    else:
        narm = (v5l - OPTO_IOH * 1e3, v5l)
    if narm[0] >= Q2_VTH[1] + 0.2:                       # Q2 surely on
        arml = (0.0, 0.1)
    elif narm[1] <= Q2_VTH[0] - 0.2:                     # Q2 surely off: R33 against U27's own 230 k
        arml = (v5l * 115e3 / (115e3 + R33_4), v5l)
    else:
        arml = (0.0, v5l)
    en_can, en_must = v12 >= U27_OFF_MIN, v12 >= U27_ON_MAX
    can = en_can and arml[1] >= U27_VIL_MIN and ngate[0] < U27_VIH_MAX
    must = en_must and arml[0] >= U27_VIH_MAX and ngate[1] < U27_VIL_MIN
    if "U27" in strict and en_can and v12 < G6.U27_REC_MIN:
        can, must = True, False                          # stricter reading: under its recommended minimum
    return can, must, {"NGATE": ngate, "NARM": narm, "ARM_L": arml}


def gate_r6(v33, v12, v5l, request, armed, fault=None, strict=frozenset()):
    return G6.gate(v33, v12, v5l, request, armed, False, fault, strict)


def u22_can_hold(v12, v5l):
    """+5V_L values a working 78L05 can sit at for a given +12V_L (dropout taken as 1.0 to 2.0 V)"""
    if v12 >= 7.25:
        return 4.75 <= v5l <= 5.25
    return max(0.0, v12 - 2.0) - 1e-9 <= v5l <= min(5.25, max(0.0, v12 - 1.0)) + 1e-9


V33S, V12S, V5LS = G6.V33S, G6.V12S, G6.V5LS


def count(model, request, armed, fault=None, v33s=V33S, strict=frozenset()):
    every, held = [], []
    n_every = n_held = 0
    for v33 in v33s:
        for v12 in V12S:
            for v5l in V5LS:
                if v5l > v12:
                    continue
                hold = u22_can_hold(v12, v5l)
                n_every += 1
                n_held += hold
                if model(v33, v12, v5l, request, armed, fault, strict)[0]:
                    every.append((v33, v12, v5l))
                    if hold:
                        held.append((v33, v12, v5l))
    return every, n_every, held, n_held


def box(hits):
    if not hits:
        return ""
    f = lambda i: f"{min(h[i] for h in hits):.1f}-{max(h[i] for h in hits):.1f}"
    return f" (+3V3 {f(0)} V, +12V_L {f(1)} V, +5V_L {f(2)} V)"


CASES = [
    ("A. No request, every part good, not armed", dict(request=False, armed=False), V33S),
    ("A. No request, every part good, armed", dict(request=False, armed=True), V33S),
    ("B. No request, arm optocoupler's output stuck low", dict(request=False, armed=False, fault="U21 output stuck low"),
     V33S),
    ("C. GATE_FINAL high with ARM low (logic-side fault), +3V3 at 3.3 V", dict(request=True, armed=False), [3.3]),
]

out = []
w = out.append
w("# Round 4's gate and round 6's under the same worst-case rules\n")
w("Supply points where GATE_OUT **could** be high. \"Every combination\" treats the three supplies as independent; "
  "\"U22 working\" keeps only the +5V_L values a working 78L05 can hold for that +12V_L (in regulation, or 1.0 to "
  "2.0 V below its input).\n")
w("| Case | Round 4, every combination | Round 4, U22 working | Round 6, every combination | Round 6, U22 working |")
w("|---|---|---|---|---|")
res = {}
for name, kw, v33s in CASES:
    cells = []
    for model in (gate_r4, gate_r6):
        every, n_every, held, n_held = count(model, v33s=v33s, **kw)
        res[(name, model.__name__)] = (every, held)
        cells.append(f"{len(every)} of {n_every}{box(every)}")
        cells.append(f"{len(held)} of {n_held}{box(held)}")
    w(f"| {name} | " + " | ".join(cells) + " |")
w("")

# what each board has that the other lacks, point by point, in case C
c4 = set(res[(CASES[3][0], "gate_r4")][0])
c6 = set(res[(CASES[3][0], "gate_r6")][0])
only6 = sorted(c6 - c4)
only4 = sorted(c4 - c6)
w("## Case C point by point\n")
w(f"- Points where round 6 could pass the gate and round 4 could not: {len(only6)}{box(only6)}. This is what round 6 "
  f"gives up: with +5V_L under about 1 V, round 4's ARM_L cannot reach U27's threshold, so round 4 holds the gate off; "
  f"round 6's NARM is then low, which U27 reads as armed.")
w(f"- Points where round 4 could pass the gate and round 6 could not: {len(only4)}{box(only4)}.")


def bands(vals):
    """Runs of neighboring grid values, as text: the boxes above are bounding boxes, not the exact sets."""
    runs = []
    for v in sorted(vals):
        if runs and round(v - runs[-1][1], 4) <= 0.1001:
            runs[-1][1] = v
        else:
            runs.append([v, v])
    return ", ".join(f"{a:.1f} to {b:.1f}" if a != b else f"{a:.1f}" for a, b in runs) or "none"


V12_FULL = 12.0
p4 = sorted(h[2] for h in c4 if h[1] == V12_FULL)
p6 = sorted(h[2] for h in c6 if h[1] == V12_FULL)
blocked = [v for v in V5LS if v <= V12_FULL and v not in p4 and v not in p6]
w(f"- The exact +5V_L values, at +12V_L = {V12_FULL:.1f} V: round 4 could pass it at {bands(p4)} V, round 6 at "
  f"{bands(p6)} V. Both block it at {bands(blocked)} V, where the arm optocoupler is inside one of the two supply "
  f"ranges its data sheet covers.")
w("")
w("In case C the gate is at +12V_L's level, so points with +12V_L under the laser input's threshold do not matter "
  "to the laser; the table counts them anyway.\n")

# ---------------------------------------------------------------------------------------------------------------
# sensitivity: the stricter reading of TI's two data sheets (raised by the second, independent sweep)
w("## Sensitivity: a stricter reading of TI's data sheets\n")
w("The table above takes a UCC5304 or UCC27517 that is out of lockout as working, which is what TI's logic tables "
  "say. TI's levels and thresholds are tabled at 3.3 V or 5 V and 12 V (UCC5304) and at 12 V (UCC27517); its "
  "recommended minimum supplies are 3.0 V and 6.0 V (UCC5304) and 4.5 V (UCC27517). Here a chip between its lowest "
  "lockout threshold and that minimum is treated as "
  "unspecified, output anywhere. No request, every part good, every combination of the three supplies:\n")
w("| Reading | Round 4, not armed | Round 4, armed | Round 6, not armed | Round 6, armed |")
w("|---|---|---|---|---|")
sens = {}
for label, strict in (("As in the table above", frozenset()),
                      ("U20 (UCC5304, round 6 only) unspecified from 2.35 to 3.0 V and from 4.7 to 6.0 V",
                       frozenset({"U20"})),
                      ("and U27 (UCC27517, both rounds) unspecified from 3.45 to 4.5 V", frozenset({"U20", "U27"}))):
    cells = []
    for model in (gate_r4, gate_r6):
        for armed in (False, True):
            every, n_every, held, n_held = count(model, request=False, armed=armed, strict=strict)
            sens[(label, model.__name__, armed)] = every
            cells.append(f"{len(every)} of {n_every}")
    w(f"| {label} | " + " | ".join(cells) + " |")
w("")
s6 = sens[("U20 (UCC5304, round 6 only) unspecified from 2.35 to 3.0 V and from 4.7 to 6.0 V", "gate_r6", True)]
low12 = [h for h in s6 if h[1] < G6.U20_VDD_REC_MIN]
rest = [h for h in s6 if h[1] >= G6.U20_VDD_REC_MIN]
assert all(G6.U20_VCCI_OFF_MIN <= h[0] < G6.U20_VCCI_REC_MIN for h in rest)
w(f"- Where round 6's points are under the stricter reading of U20, armed: {len(low12)} have +12V_L from "
  f"{min(h[1] for h in low12):.1f} to {max(h[1] for h in low12):.1f} V (any +3V3), and the other {len(rest)} have "
  f"+3V3 from {min(h[0] for h in rest):.2f} to {max(h[0] for h in rest):.2f} V with +12V_L at "
  f"{G6.U20_VDD_REC_MIN:.1f} V or more. Nowhere else.")
w("- The bench list in `ROUNDS.md` stops inside both bands on every board (steps 1 and 2: 5.0 and 5.5 V of "
  "+12V_L; step 3b: 2.8, 2.6 and 2.4 V of +3V3), at room temperature.")
w("")

text = "\n".join(out)
print(text)
if "--md" in sys.argv:
    pathlib.Path(sys.argv[sys.argv.index("--md") + 1]).write_text(text + "\n")
