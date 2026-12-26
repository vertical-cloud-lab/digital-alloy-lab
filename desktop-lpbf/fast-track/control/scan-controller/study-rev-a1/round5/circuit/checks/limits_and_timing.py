"""Items 1 and 4 of the review: every stressed part against its data sheet limit, and the timing chain at worst case.

Part values are read from round4/design.py (not typed in again); data sheet numbers are the ones in
../datasheets/LIMITS-*.md, with the page given there. Each row says how its stress was worked out. Nothing here is a
simulation: it is arithmetic over supply tolerance, part tolerance and load.

Run: python limits_and_timing.py     (writes out/limits.md, out/timing.md and out/limits_and_timing.json)
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R4 = os.path.normpath(os.path.join(HERE, "..", "..", "..", "round4"))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

spec = importlib.util.spec_from_file_location("r4design", os.path.join(R4, "design.py"))
D = importlib.util.module_from_spec(spec)
sys.modules["r4design"] = D
spec.loader.exec_module(D)
P = {p.ref: p for p in D.PARTS}


def val(ref):
    """A resistor's ohms or a capacitor's farads from its value string in design.py."""
    s = P[ref].value.split()[0]
    m = re.match(r"^([0-9.]+)([RkMpnu]?)F?$", s.replace("uF", "u").replace("nF", "n").replace("pF", "p"))
    num, unit = float(m.group(1)), m.group(2)
    return num * {"R": 1.0, "": 1.0, "k": 1e3, "M": 1e6, "p": 1e-12, "n": 1e-9, "u": 1e-6}[unit]


rows = []


def row(part, what, stress, limit, unit, how, kind="max", note=""):
    """kind 'max': stress must stay under limit; 'min': stress must stay over limit. note: what follows if it is not."""
    margin = (limit - stress) / limit if kind == "max" else (stress - limit) / limit
    use = stress / limit if kind == "max" else limit / stress
    rows.append(dict(part=part, what=what, stress=stress, limit=limit, unit=unit, use_pct=round(100 * use, 1),
                     ok=margin >= 0, how=how, note=note))


# ---------------------------------------------------------------------------------------------- supplies
V24 = dict(lo=19.2, nom=24.0, hi=28.8)                 # 24 V -20 % / +20 % (EN 61131-2 range of a 24 V system)
VFB = dict(lo=1.181, nom=1.2, hi=1.218)                # LM5164 feedback, data sheet
r1, r2 = val("R1"), val("R2")
V5 = {k: VFB[k] * (1 + (r1 * (1.01 if k == "hi" else 0.99 if k == "lo" else 1)) /
                   (r2 * (0.99 if k == "hi" else 1.01 if k == "lo" else 1))) for k in VFB}
# unregulated modules: the tolerance envelope in the three data sheets (10 % load: 0..+10 %, full load: -7.5..+2.5 %),
# and the output follows the input one for one (line regulation 1.2 % per 1 %)
def module(vnom, load_frac, k):
    lo = vnom * (1 + (0.0 - 0.075 * (load_frac - 0.1) / 0.9))
    hi = vnom * (1 + (0.10 - 0.075 * (load_frac - 0.1) / 0.9))
    typ = vnom * (1 + (0.05 - 0.075 * (load_frac - 0.1) / 0.9))
    scale = {"lo": V5["lo"] / 5.0, "nom": V5["nom"] / 5.0, "hi": V5["hi"] / 5.0}[k]
    scale = 1 + 1.2 * (scale - 1)
    return {"lo": lo, "nom": typ, "hi": hi}[k] * scale

# loads (mA). 6N137-L, CA-IS374x, DAC8551, REF3025, 78L05, AMS1117, SP3485: data sheet typ / max
I5L = dict(nom=(6.1 + 8.3) / 2 + 8.3 + 4.7 + 2.5 + 4.1 + 0.16 + 0.04 + 0.9,       # U20 (half duty), U21 lit, R32, R31 half, U23 B, DAC, REF, D8
           hi=(10 + 13) / 2 + 13 + 5.25 + 2.6 + 6.2 + 0.25 + 0.06 + 1.1)
IQ78 = dict(nom=2.0, hi=5.5)
I12 = {k: I5L[k] + IQ78[k] + (1.0 if k == "nom" else 1.5) + 12.0 / 40.1 + 1.0 + (0.3 if k == "nom" else 0.4) + 6.0 * 0.5 + 1.2 * 0.5 + 2.0
       for k in ("nom", "hi")}                                                    # + OPA197, feedback, laser 1 mA, U27, gate 6 mA half, R35 half, D9 half
load2 = {k: I12[k] / 84.0 for k in I12}
V12 = dict(lo=module(12, load2["hi"], "lo"), nom=module(12, load2["nom"], "nom"), hi=module(12, load2["nom"] * 0.6, "hi"))
I3H = dict(nom=4 * (2.2 / 0.120 + 0.4) + 0.3 + 5.0 + 2.6 + 1.2 + 3.3 / 1.48 + 0.3,   # 4 drivers into 120 ohm, U38, U31 B, U32 B, bias, D7
           hi=4 * (3.3 / 0.120 + 2.0) + 1.5 + 9.0 + 3.3 + 1.9 + 3.4 / 1.48 + 0.5)
I5H = {k: I3H[k] + (5.0 if k == "nom" else 11.0) + 5.2 / val("R18") * 1e3 for k in I3H}
load1 = {k: I5H[k] / 200.0 for k in I5H}
V5H = dict(lo=module(5, load1["hi"], "lo"), nom=module(5, load1["nom"], "nom"), hi=module(5, 0.1, "hi"))

# ---------------------------------------------------------------------------------------------- the rows
i_in24 = lambda v, p_out: p_out / 0.85 / v
p5 = V5["nom"] * (0.068 + I5H["nom"] * V5H["nom"] / 0.81 / V5["nom"] / 1e3 + I12["nom"] * V12["nom"] / 0.80 / V5["nom"] / 1e3 + 0.001)
p5_hi = 5.0 * (0.10 + 0.257 + 0.254)
row("F1", "continuous current at 19.2 V in, typical load", i_in24(19.2, p5), 0.75, "A",
    "buck output power / 0.85 / 19.2 V; limit = 75 % of 1 A (Littelfuse rerating at 25 C)")
row("F1", "continuous current at the buck's 11.6 V turn-off, both modules at full load", i_in24(11.6, p5_hi), 0.60, "A",
    "worst load; limit = 60 % of 1 A (75 % x 80 % at 70 C)")
row("D1 SS210", "reverse voltage, J1 reversed at 28.8 V", 28.8, 100, "V", "blocks the reversed supply")
row("D2 SMBJ58A", "supply against stand-off", V24["hi"], 58, "V", "no conduction in normal use")
row("U1 LM5164", "input voltage with D2 clamping a surge", 93.6, 100, "V", "D2 clamp at 6.4 A (data sheet) against VIN absolute maximum")
row("U1 LM5164", "output current, typical", p5 / V5["nom"], 1.0, "A", "sum of the 5 V loads")
row("U1 LM5164", "output current, both modules at full load", p5_hi / 5.0, 1.0, "A", "Pico 100 mA + 257 mA + 254 mA")
row("L1", "peak current in overload against saturation", 1.75, 1.65, "A",
    "LM5164 peak limit maximum against Isat (30 % drop); only in a fault, the limit still acts each cycle",
    note="Only while the output is overloaded or shorted. The part loses 30 % of its inductance at 1.65 A, it does not fail, and the LM5164 limits every cycle. No change.")
row("L1", "peak current, typical load", p5 / V5["nom"] + 0.15, 1.65, "A", "load + half the 0.30 A ripple")
row("PS1 B0505S", "output current, head plugged in", I5H["nom"], 200, "mA", "+3V3_H load + AMS1117 quiescent + R18")
row("PS1 B0505S", "minimum load, head unplugged and no frames", 5.2 + 5.0 + 3 * 0.4 + 0.3 + 2.6 + 1.2 + 2.2 + 0.3, 20, "mA",
    "R18 + AMS1117 quiescent + idle drivers, isolators, bias, LED; the module wants 10 % (20 mA)", kind="min",
    note="Below 10 % load the module's output rises above its +10 % band. Everything on +5V_H is the AMS1117 (15 V maximum input) and R18, so nothing is stressed. No change.")
row("PS2 B0512S", "output current, armed and gating, typical", I12["nom"], 84, "mA", "+5V_L load + 78L05 + OPA197 + U27 + laser inputs")
row("PS2 B0512S", "output current, worst", I12["hi"], 84, "mA", "data sheet maxima")
row("U30 AMS1117", "input headroom at the lowest +5V_H", V5H["lo"] - 3.399, 1.3, "V",
    "lowest +5V_H minus the highest 3.3 V output, against the 1.3 V dropout at 0.8 A (less at 0.1 A)", kind="min",
    note="Only with every tolerance at its bad end and all four drivers at a current they cannot reach into 120 ohm. The result would be +3V3_H a few tens of mV low, and the drivers work down to 3.135 V. Bench: read TP30 with the head plugged in.")
row("U30 AMS1117", "dissipation", (V5H["nom"] - 3.3) * I3H["nom"] / 1e3 + V5H["nom"] * 0.005, 0.72, "W",
    "(Vin - 3.3) x load + Vin x 5 mA; limit for 125 C at 60 C board and 90 K/W")
row("SP3485 (U33-U36, U38)", "supply range, low", 3.201, 3.135, "V", "AMS1117 lowest output against VCC 3.3 V - 5 %", kind="min")
row("SP3485 (U33-U36, U38)", "supply range, high", 3.399, 3.465, "V", "AMS1117 highest output against VCC 3.3 V + 5 %")
p78 = {k: (V12["nom" if k == "nom" else "hi"] - (5.0 if k == "nom" else 4.75)) * I5L[k] / 1e3 + V12["nom" if k == "nom" else "hi"] * IQ78[k] / 1e3
       for k in ("nom", "hi")}
row("U22 78L05 (SOT-89)", "dissipation, armed and gating, typical", p78["nom"], 0.40, "W", "(+12V_L - 5) x load + +12V_L x quiescent; limit = UMW absolute maximum")
row("U22 78L05 (SOT-89)", "dissipation, worst", p78["hi"], 0.40, "W", "data sheet maxima and the highest +12V_L",
    note="Finding N1: the part's own absolute maximum, before any derating for the box temperature. Bench: its case temperature in the closed box, armed and gating.")
row("U22 78L05 (SOT-89)", "input headroom", V12["lo"] - 5.25, 1.7, "V", "lowest +12V_L minus the highest output against the dropout", kind="min")
row("U26 OPA197", "supply for 10.02 V out into 10 k", V12["lo"], 10.02 + 0.05 + 0.125, "V",
    "full scale + R29 drop + swing limit at 10 k (125 mV maximum)", kind="min")
row("U27 UCC27517", "supply", V12["hi"], 18, "V", "highest +12V_L against the recommended maximum (20 V absolute)")
row("D11 SMAJ15A", "gate high level against stand-off", V12["hi"], 15, "V", "highest +12V_L")
row("D10 SMAJ12A", "full scale against stand-off", 2.505 * (1 + 30.13 / 9.99), 12, "V", "REF3025 +0.2 %, resistors 0.1 %")
row("U24 DAC8551", "logic high from U23 at 5 V", 4.75 - 0.4, 0.7 * 5.25, "V", "isolator VOH (VDD - 0.4 V) against VIH = 0.7 x VDD", kind="min")
row("U24 DAC8551, U25, U23, U20, U21", "+5V_L against 5.5 V", 5.25, 5.5, "V", "78L05 highest output")
row("U20, U21 6N137-L", "LED current, nominal", (3.3 - 0.15 - 1.38) / val("R12") * 1e3, 15, "mA", "(3.3 V - 0.15 V gate output drop - 1.38 V typical VF) / 150 ohm against the recommended maximum")
row("U20, U21 6N137-L", "LED current, worst", (3.3 * 0.97 - 0.45 - 1.70) / val("R12") * 1e3, 5, "mA",
    "low rail, LVC output drop at 12 mA, highest VF; against the 5 mA threshold maximum", kind="min")
row("R12, R13", "dissipation", ((3.3 - 1.38) ** 2) / val("R12"), 0.1, "W", "0603")
for v in (19.2, 24.0, 28.8):
    i = (v - 3.0 - 1.2) / val("R41")
    row("R41-R43 (1206)", f"dissipation at {v} V", i * i * val("R41"), 0.25, "W", f"LED current {i*1e3:.1f} mA")
row("U41-U43 EL357N", "LED current at 19.2 V against what the pull-up needs", (19.2 - 3.0 - 1.2) / val("R41") * 1e3 * 0.5, 3.3 / val("R51") * 1e3 + 0.12,
    "mA", "collector current available at a saturated transfer ratio of 50 % (estimate) against 0.33 mA + 0.12 mA pad leakage", kind="min")
row("R44 (1206)", "dissipation with 5 V on IN4", (5.0 - 1.2) ** 2 / val("R44"), 0.25, "W", "the intended use")
row("R44 (1206)", "dissipation with 24 V on IN4 (a wrong landing)", (24.0 - 1.3) ** 2 / val("R44"), 0.25, "W", "X4:30 sits beside 24 V terminals",
    note="Finding C6.")
row("U44 EL357N", "LED current with 24 V on IN4", (24.0 - 1.3) / val("R44") * 1e3, 50, "mA", "absolute maximum")
row("R34 (0603)", "dissipation, gate high into a short", 12.3 ** 2 / val("R34"), 0.1, "W", "J3 pins 1-2 shorted",
    note="Finding C5.")
row("R34 (0603)", "dissipation, gate high into 6 mA", 0.006 ** 2 * val("R34"), 0.1, "W", "the laser's guide value")
row("R29 (0603)", "dissipation, AOUT shorted at full scale", 0.065 ** 2 * val("R29"), 0.1, "W", "OPA197 short-circuit current 65 mA",
    note="Only while marking at full power into a shorted cable; twice the 0603's rating. Later: an 0805 or 1206 in a new board.")
row("R37 (0805, 0 ohm)", "current with J1 reversed in the machine", 15.0, 2.0, "A", "supply-limited fault current against a jumper's rating (C1)",
    note="Finding C1.")
row("A1 Pico 2", "3V3 pin load", 45.0, 300, "mA", "LEDs, two opto LEDs, three isolators, logic: estimate")

# ---------------------------------------------------------------------------------------------- timing chain
def window(r_ref, c_refs, k_typ, k_tol, c_lo, c_hi):
    r = val(r_ref)
    c = sum(val(x) for x in c_refs)
    nom = k_typ * r * c
    return nom * 0.986 * c_lo * (1 - k_tol), nom, nom * 1.014 * c_hi * (1 + k_tol)

# capacitor factors: C0G 5 %; X7R: 10 % tolerance, about 5 % over 15 to 70 C, up to 7 % aging (low side only)
C0G = (0.95, 1.05)
X7R = (0.90 * 0.95 * 0.93, 1.10 * 1.04)
timing = []
def trow(name, ref, lo, nom, hi, unit, need, how):
    timing.append(dict(name=name, ref=ref, min=lo, nom=nom, max=hi, unit=unit, need=need, how=how))

lo, nom, hi = window("R10", ["C14"], 1.06, 0.10, *C0G)
trow("Frame watchdog window", "U10, R10, C14", lo * 1e6, nom * 1e6, hi * 1e6, "us",
     "frames every 10 us (PR 556): one missing frame is tolerated, two are not at the low end", "K 1.06 (Nexperia Fig. 16, 1 nF), +-10 % assumed; R 1 %; C0G 5 %")
lo12, nom12, hi12 = window("R38", ["C52"], 1.00, 0.07, *X7R)
trow("Firmware heartbeat window", "U12, R38, C52", lo12 * 1e3, nom12 * 1e3, hi12 * 1e3, "ms",
     "a rising edge every 2 ms (PR 556 tick): a tick late by more than (minimum - 2 ms) drops ARM", "K 1.00, +5 % maximum in the data sheet, -7 % assumed; X7R")
lo, nom, hi = window("R60", ["C60"], 0.99, 0.10, *X7R)
trow("Host heartbeat window (P2)", "U51, R60, C60", lo * 1e3 * 0.97, nom * 1e3, hi * 1e3 * 1.03, "ms",
     "a falling edge every 50 ms or less (>= 20 Hz): two beats may be lost", "K 0.99 (1 uF), +-10 % assumed; 3 % for 0.25 uA pin leakage against 249 k")
lo, nom, hi = window("R61", ["C61"], 0.99, 0.10, *X7R)
trow("T_max, JP2 open", "U52, R61, C61", lo * 1e3, nom * 1e3, hi * 1e3, "ms",
     "the firmware's per-bed gate limit must be below this board's measured value (PR 556 board_gate_max)", "as above")
lo, nom, hi = window("R61", ["C61", "C62"], 0.99, 0.10, *X7R)
trow("T_max, JP2 fitted", "U52, R61, C61 + C62", lo * 1e3, nom * 1e3, hi * 1e3, "ms", "as above", "as above")
tau = val("R62") * val("C63")
trow("Dwell fault filter", "R62, C63, U53", tau * 0.4 * 1e6, tau * 0.65 * 1e6, tau * 0.9 * 1e6 * 1.06, "us",
     "longer than the 5 to 16 ns race at each gate edge; shorter than anything a person sees", "RC time to U53's threshold (0.36 to 0.58 of the rail)")
tau = val("R11") * val("C15")
trow("Power-on clear", "R11, C15", tau * 0.45 * 1e3, tau * 0.65 * 1e3, tau * 0.86 * 1e3 * 1.14, "ms",
     "longer than the Pico regulator's 0.65 ms ramp (1 ms maximum, Richtek) for the clear to act", "RC time to VT+ (1.20 to 1.90 V of 3.3 V)")
trow("Gate turn-on delay, GATE_REQ to J3", "U13, U57, U20, U27, R34", 60, 110, 300, "ns",
     "the laser's guide value: 20 us response", "logic 2 x 1 to 5 ns; opto 25 to 100 ns; driver 4 to 30 ns; 100 ohm x (1 nF TVS + cable)")
trow("Frames stop to gate off", "U10, U11, U13, U57, U20, U27", timing[0]["min"], timing[0]["nom"], timing[0]["max"] + 0.3, "us",
     "bring-up step: 40 us or less", "the frame window plus the gate path")
trow("0-10 V step, 10 to 90 %", "U24, R26, C43, U26, C44", 2, 3, 5, "us", "the laser's guide value: 100 us", "DAC slew 1.8 V/us; two 1 us and 0.66 us poles")

md = ["| Part | What | Stress | Limit | Use of limit | Inside | How it was worked out | If not inside |", "|---|---|---|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['part']} | {r['what']} | {r['stress']:.3g} {r['unit']} | {r['limit']:.3g} {r['unit']} | {r['use_pct']:.0f} % | "
              f"{'yes' if r['ok'] else '**no**'} | {r['how']} | {r['note']} |")
with open(os.path.join(OUT, "limits.md"), "w") as f:
    f.write("\n".join(md) + "\n")
mt = ["| Timer | Parts | Minimum | Nominal | Maximum | Against | How |", "|---|---|---|---|---|---|---|"]
for t in timing:
    mt.append(f"| {t['name']} | {t['ref']} | {t['min']:.3g} {t['unit']} | {t['nom']:.3g} {t['unit']} | {t['max']:.3g} {t['unit']} | {t['need']} | {t['how']} |")
with open(os.path.join(OUT, "timing.md"), "w") as f:
    f.write("\n".join(mt) + "\n")
json.dump(dict(rails=dict(V5=V5, V12=V12, V5H=V5H, I5L=I5L, I12=I12, I3H=I3H, I5H=I5H), limits=rows, timing=timing),
          open(os.path.join(OUT, "limits_and_timing.json"), "w"), indent=1)

print("rails: +5V %.2f..%.2f V; +12V_L %.2f / %.2f / %.2f V; +5V_H %.2f / %.2f / %.2f V" %
      (V5["lo"], V5["hi"], V12["lo"], V12["nom"], V12["hi"], V5H["lo"], V5H["nom"], V5H["hi"]))
print("loads: +5V_L %.1f / %.1f mA; +12V_L %.1f / %.1f mA; +3V3_H %.1f / %.1f mA; +5V_H %.1f / %.1f mA" %
      (I5L["nom"], I5L["hi"], I12["nom"], I12["hi"], I3H["nom"], I3H["hi"], I5H["nom"], I5H["hi"]))
print()
for r in rows:
    flag = "" if r["ok"] else "   <-- over"
    print(f"{r['part']:32s} {r['what'][:58]:58s} {r['stress']:8.3g} / {r['limit']:<7.3g} {r['unit']:3s} {r['use_pct']:6.0f} %{flag}")
print()
for t in timing:
    print(f"{t['name']:36s} {t['min']:8.3g} {t['nom']:8.3g} {t['max']:8.3g} {t['unit']}")
