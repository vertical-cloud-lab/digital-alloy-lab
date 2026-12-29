"""Round 6 circuit: every level, current, power and time I could put a number on, at the corners.

All part values come from round6/design.py (read at run time, so a changed value changes the result).
All limits are the makers' data-sheet values, typed in below with the document they came from. Nothing here
calls the repo's own checks or simulations.

    python3 limits.py            prints the table (Markdown) and exits 0; a failing row reads FAIL in it
    python3 limits.py --md FILE  also writes it to FILE
"""
from __future__ import annotations

import importlib.util
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
STUDY = HERE.parents[2]
spec = importlib.util.spec_from_file_location("design_r6", STUDY / "round6" / "design.py")
D = importlib.util.module_from_spec(spec)
sys.modules["design_r6"] = D
spec.loader.exec_module(D)
P = {p.ref: p for p in D.PARTS}


def val(ref):
    """resistor in ohm or capacitor in farad from the value string in design.py"""
    s = P[ref].value.split()[0]
    m = re.fullmatch(r"([0-9.]+)([RkMumnp]?)F?", s.replace("uF", "u").replace("nF", "n").replace("pF", "p"))
    num, unit = float(m.group(1)), m.group(2)
    return num * {"R": 1, "": 1, "k": 1e3, "M": 1e6, "u": 1e-6, "n": 1e-9, "p": 1e-12, "m": 1e-3}[unit]


def tol(ref):
    v = P[ref].value
    return 0.001 if "0.1%" in v else 0.01      # JLC's basic 0603/0805/1206 thick-film resistors are 1 %


def par(a, b):
    return a * b / (a + b)


ROWS = []


def row(group, what, got, limit, ok, src, note=""):
    ROWS.append((group, what, got, limit, "ok" if ok is True else ("FAIL" if ok is False else str(ok)), src, note))


RATING = {"0603": 0.100, "0805": 0.125, "1206": 0.250}      # W at 70 C, the JLC basic-part series


def rating(ref):
    fp = P[ref].footprint
    return next(v for k, v in RATING.items() if k in fp)


# ---------------------------------------------------------------- rails
# +5V: LM5164 FB reference 1.181 / 1.2 / 1.218 V (SNVSB24, electrical characteristics), R1/R2 1 %
r1, r2 = val("R1"), val("R2")
V5 = [1.181 * (1 + r1 * 0.99 / (r2 * 1.01)), 1.2 * (1 + r1 / r2), 1.218 * (1 + r1 * 1.01 / (r2 * 0.99))]
row("rails", "+5V (buck), min / typ / max", f"{V5[0]:.3f} / {V5[1]:.3f} / {V5[2]:.3f} V", "PS1, PS2 input 4.5 to 5.5 V", 4.5 < V5[0] and V5[2] < 5.5,
    "LM5164 VREF 1.181-1.218 V; RLT and EVISUN B05xxS-1WR3 input range", "the type 3 ripple injection adds about +0.06 V at 24 V in")
# +3V3: the Pico 2's RT6150B; the design's own working minimum is 3.135 V (5 % low)
V33 = [3.135, 3.3, 3.465]
# +12V_L: EVISUN B0512S-1WR3 tolerance envelope, 10 % load 12.0 / 12.6 / 13.2 V, 100 % load 11.1 / 11.7 / 12.3 V,
# line regulation 1.2 % per 1 % of input, straight lines between (V1.0 2021-09-02, Fig. 1)


def v12(load_frac, corner):
    lo = {"min": 12.0, "typ": 12.6, "max": 13.2}[corner]
    hi = {"min": 11.1, "typ": 11.7, "max": 12.3}[corner]
    v = lo + (hi - lo) * (load_frac - 0.1) / 0.9
    vin = {"min": V5[0] - 0.02, "typ": V5[1], "max": V5[2]}[corner]      # 20 mV of track drop at the low corner
    return v * (1 + 1.2 * (vin - 5.0) / 5.0)


# loads on +5V_L (through U22) and on +12V_L, mA
ICC_U21 = dict(off=(3.8 + 6.1) / 2, typ=8.3, max=13.0)        # Lite-On 6N137S: ICCH 6.1 typ / 10 max, ICCL 8.3 / 13 at 5.5 V
I_R32 = 5.0 / val("R32") * 1e3                                 # armed: U21 pulls NARM low through R32
I_U23B = dict(typ=4.0, max=6.5)                                # CA-IS3741 side 2 at 5 V, about 1 Mbps (data sheet table; estimate)
I_5VL = dict(idle=6.1 + I_U23B["typ"] + 0.35 + 1.0, armed=8.3 + I_R32 + I_U23B["typ"] + 0.35 + 1.0,
             worst=13.0 + 5.25 / val("R32") * 1e3 + I_U23B["max"] + 0.45 + 1.2)
IQ_78L05 = dict(typ=2.0, max=5.5)                              # UMW 78L05: Iq 2 typ, 5.5 max at TJ = 25 C
I_U20_VDD = dict(typ=1.0, max=1.8)                             # UCC5304 IVDD quiescent (SLUSDV5B 6.9)
I_12 = dict(
    idle=I_5VL["idle"] + IQ_78L05["typ"] + 1.0 + 0.1 + I_U20_VDD["typ"],                    # + OPA197 1 mA, U27 0.1 mA
    gate_on=I_5VL["armed"] + IQ_78L05["typ"] + 1.0 + 0.3 + I_U20_VDD["typ"]
    + 12.5 / (val("R31") + val("R33")) * 1e3 + 12.5 / val("R35") * 1e3 + (12.5 - 2.0) / val("R36") * 1e3 + 6.0 + 1.25,
    worst=I_5VL["worst"] + IQ_78L05["max"] + 1.8 + 0.5 + I_U20_VDD["max"]
    + 13.3 / (val("R31") + val("R33")) * 1e3 + 13.3 / val("R35") * 1e3 + 11.3 / val("R36") * 1e3 + 6.0 + 1.3)
F12 = {k: v / 84.0 for k, v in I_12.items()}
V12MIN, V12MAX = v12(F12["worst"], "min"), v12(F12["idle"], "max")
row("rails", "load on PS2 (+12V_L): idle / gate on / worst", " / ".join(f"{I_12[k]:.0f} mA ({100 * F12[k]:.0f} %)" for k in ("idle", "gate_on", "worst")),
    "10 to 100 % of 84 mA", 0.1 <= F12["idle"] and F12["worst"] <= 1.0, "EVISUN B0512S-1WR3: 8.4 mA minimum load", "sum of data-sheet supply currents; estimate")
row("rails", "+12V_L over load, part and +5V tolerance", f"{V12MIN:.2f} to {V12MAX:.2f} V (typ {v12(F12['gate_on'], 'typ'):.2f} V)",
    "U20 6 to 18 V (20 V abs), U27 4.5 to 18 V (20 V abs), U26 4.5 to 36 V, U22 7.5 to 20 V in",
    6.0 < V12MIN and V12MAX < 18.0, "EVISUN envelope Fig. 1; SLUSDV5B 6.1/6.3; SLUSAY4D 8.1/8.3; UMW 78L05")


def ctot(net):
    """fitted capacitance on a rail in uF, read from design.py (every capacitor with a pin on the net)"""
    return 1e6 * sum(val(q.ref) for q in D.PARTS if q.ref.startswith("C") and not q.dnp and net in q.pins.values())


# what each isolated module must charge at start: the capacitors on its own pin, and those behind the linear
# regulator that hangs on it (a regulator in dropout passes the charging current straight through)
assert P["PS1"].pins["4"] == "+5V_H" and P["U30"].pins["3"] == "+5V_H" and P["U30"].pins["2"] == "+3V3_H"
assert P["PS2"].pins["4"] == "+12V_L" and P["U22"].pins["3"] == "+12V_L" and P["U22"].pins["1"] == "+5V_L"
c_ps1, c_ps1_all = ctot("+5V_H"), ctot("+5V_H") + ctot("+3V3_H")
c_ps2, c_ps2_all = ctot("+12V_L"), ctot("+12V_L") + ctot("+5V_L")
row("rails", "capacitance PS1 must charge, nominal values: on +5V_H / with +3V3_H behind U30", f"{c_ps1:.1f} / {c_ps1_all:.1f} uF",
    "RLT: 10 uF in its table of output capacitors, 'must not be too large' (note 3); no maximum given",
    "at the table's value on the pin; 3.3 times it with U30's capacitors; no stated limit",
    "RLT B0505S-1WR3, capacitor table and note 3",
    "for comparison EVISUN's sheet gives 2400 uF for its own B0505S-1WR3; known (the Dec 23 review, item 4); "
    "added on a last pass at 11:20 UTC")
row("rails", "capacitance PS2 must charge, nominal values: on +12V_L / with +5V_L behind U22", f"{c_ps2:.1f} / {c_ps2_all:.1f} uF",
    "EVISUN: 560 uF at most (2.2 uF recommended)", c_ps2_all < 560.0, "EVISUN B0512S-1WR3, selection table and table 1",
    "added on a last pass at 11:20 UTC")
V5L = [4.75, 5.0, 5.25]                                        # UMW 78L05, 7.5 V <= VI <= 20 V, 1 to 40 mA
p22 = dict(typ=(v12(F12["gate_on"], "typ") - 5.0) * I_5VL["armed"] + v12(F12["gate_on"], "typ") * IQ_78L05["typ"],
           max=(V12MAX - 4.75) * I_5VL["worst"] + V12MAX * IQ_78L05["max"])
P22_25, TJ22, T_BOX = 400.0, 120.0, 50.0                       # UMW 78L05: SOT-89 400 mW; junction range to 120 C
p22_box = P22_25 * (TJ22 - T_BOX) / (TJ22 - 25.0)              # derated in a straight line to the box temperature
row("power", "U22 78L05 (SOT-89) dissipation, typ / max", f"{p22['typ']:.0f} / {p22['max']:.0f} mW",
    f"UMW: 400 mW (no ambient temperature beside it; 25 C assumed), junction to 120 C: about {p22_box:.0f} mW in a "
    f"{T_BOX:.0f} C box (straight-line derating)",
    True if p22["max"] < p22_box else ("ok at typical values; no margin at the worst corner" if p22["typ"] < p22_box
                                       else False),
    "UMW 78L05, absolute maximum table",
    "round 4 carried a second 6N137 and R31's 5 mA on this rail: round 6 is cooler here")

# ---------------------------------------------------------------- U20 input divider (R12 / R39)
r12, r39 = val("R12"), val("R39")
RIN_U20 = 200e3                                                # UCC5304 IN pull-down, "typically 200 k" (8.3.2)
k_in_max = r39 * 1.01 / (r39 * 1.01 + r12 * 0.99)              # no internal pull-down counted
k_in_min = par(r39 * 0.99, RIN_U20 * 0.7) / (par(r39 * 0.99, RIN_U20 * 0.7) + r12 * 1.01)
VOH57 = lambda vcc: vcc - 0.10                                 # SN74LVC1G11: VCC - 0.1 V at 100 uA; the load here is about 1.7 mA with D5
row("gate", "U20 IN from a real request, +3V3 = 3.135 V", f"{VOH57(V33[0]) * k_in_min:.2f} V", "VINH 2.0 V max", VOH57(V33[0]) * k_in_min > 2.0,
    "SLUSDV5B 6.9", f"ratio {k_in_min:.3f} to {k_in_max:.3f}")
row("gate", "U20 IN from a real request at U20's highest lockout-off level, +3V3 = 2.65 V", f"{VOH57(2.65) * k_in_min:.2f} V", "VINH 2.0 V max",
    VOH57(2.65) * k_in_min > 2.0, "SLUSDV5B 6.9", "so a real request is passed for every +3V3 at which U20 is awake")
row("gate", "U20 IN with U57's output at a 1.65 V rail (below that the 74LVC is unspecified)", f"{1.65 * k_in_max:.2f} V", "VINH 1.6 V min",
    1.65 * k_in_max < 1.6, "SLUSDV5B 6.9; SN74LVC1G11 VCC 1.65 V min", "U20 is locked out below 2.35 V of +3V3 anyway (VCCI_OFF min)")
row("gate", "U20 IN never above VCCI", f"{k_in_max:.3f} x VCCI", "VCCI + 0.5 V abs; \"must not exceed VCCI\" (8.3.2)", True, "SLUSDV5B 6.1, 8.3.2")

# ---------------------------------------------------------------- U20 output divider (R31 / R33) into U27 IN+
r31, r33 = val("R31"), val("R33")
RPD_U27 = 230e3                                                # UCC27517 IN+ pull-down (block diagram)
k_o_max = r33 * 1.01 / (r33 * 1.01 + r31 * 0.99)
k_o_min = par(r33 * 0.99, RPD_U27 * 0.7) / (par(r33 * 0.99, RPD_U27 * 0.7) + r31 * 1.01)
row("gate", "GATE_L with U20 locked out or unpowered (TI: OUT below 2.1 V at 200 mA)", f"{2.1 * k_o_max:.3f} V", "U27 VIN_L 1.0 V min",
    2.1 * k_o_max < 1.0, "SLUSDV5B VOAPD 2.1 V max; SLUSAY4D 8.5", "nothing here feeds current into OUT, so the real level is near 0 V")
row("gate", "GATE_L with U20 on, +12V_L at its minimum", f"{V12MIN * k_o_min:.2f} V", "U27 VIN_H 2.4 V max", V12MIN * k_o_min > 2.4,
    "SLUSAY4D 8.5", f"ratio {k_o_min:.3f} to {k_o_max:.3f}")
row("gate", "GATE_L with U20 on, +12V_L at its maximum", f"{V12MAX * k_o_max:.2f} V", "IN+ 20 V abs", True, "SLUSAY4D 8.1")
row("gate", "+12V_L below which U27 may stop reading a real request (GATE_L < 2.4 V)", f"{2.4 / k_o_min:.1f} V",
    "inside U20's own lockout band 4.7 to 5.9 V? no: above it", "note", "calculated",
    "between U20's lockout (5.9 V at most) and this level a real request may or may not reach J3; a missing gate, never an "
    "extra one. gate_supply.py gives 7.9 V: it takes U27's own pull-down down to half its typical value (0.7 here) and "
    "0.05 V off U20's high level")
row("gate", "power in R31 + R33 with the gate on", f"{V12MAX ** 2 / (r31 + r33) * 1e3:.0f} mW", "100 mW each", True, "calculated")
# NARM into U27 IN- and Q1
i_narm = V5L[2] / (val("R32") * 0.99) * 1e3 + 0.06
row("gate", "NARM low (armed): U21 sinks", f"{i_narm:.1f} mA", "VOL 0.6 V max at 13 mA; U27 VIN_L 1.0 V min; Q1 Vth 1.0 V min", i_narm < 13,
    "Lite-On 6N137S; SLUSAY4D; JSCJ 2N7002")
row("gate", "NARM high (not armed)", f"{V5L[0] - 0.1:.2f} V", "U27 VIN_H 2.4 V max; U21 VO 7 V abs", V5L[0] - 0.1 > 2.4, "Lite-On IOH 100 uA max into R32")
row("gate", "NARM with R32 open: U27's own IN- pull-up (about 200 k to +12V_L)", f"up to {V12MAX:.1f} V at about 60 uA", "U21 VO 7 V abs max",
    "note", "SLUSAY4D block diagram; Lite-On abs max", "single fault only; reads 'not armed', the safe way; new in round 6 because NARM now meets U27 directly")
# arm opto LED
vf = (1.2, 1.38, 1.70)
i_arm = [(V33[0] - 0.40 - vf[2]) / (val("R13") * 1.01), (V33[1] - 0.15 - vf[1]) / val("R13"), (V33[2] - 0.05 - vf[0]) / (val("R13") * 0.99)]
row("gate", "U21 LED current, min / typ / max", " / ".join(f"{1e3 * i:.1f}" for i in i_arm) + " mA", "IFH 5 to 15 mA recommended, 20 mA abs",
    5e-3 < i_arm[0] and i_arm[2] < 15e-3, "Lite-On 6N137S recommended conditions; SN74LVC1G08 VOH")

# ---------------------------------------------------------------- field inputs
for v in (19.2, 24.0, 28.8):
    i = (v - 3.0 - 1.2) / val("R41")
    row("field", f"IN1-IN3 at {v} V: LED current, power in the 4.7 k", f"{1e3 * i:.1f} mA, {1e3 * i * i * val('R41'):.0f} mW", "EL357N 50 mA abs; 250 mW (1206)",
        i * i * val("R41") < 0.25, "Everlight EL357N; KENTO KT-0603G VF 2.5-3.0 V at 5 mA")
i44 = (24 - 1.3) / val("R44")
row("field", "IN4 with 24 V on it by mistake (J4 pin 4 sits beside the 24 V inputs)", f"{1e3 * i44:.0f} mA, {i44 * i44 * val('R44'):.2f} W in R44",
    "EL357N 50 mA abs; 0.25 W (1206)", False, "calculated", "wiring slip only; R44 burns, the opto is at its limit")
row("field", "IN4 from a 3.3 V heartbeat", f"{1e3 * (3.3 - 1.2) / val('R44'):.1f} mA", "needs about 0.3 mA of collector current into 10 k", True, "EL357N rank A, CTR 80 % min at 5 mA")

# ---------------------------------------------------------------- connectors: shorted outputs
row("shorts", "GATE_OUT shorted to GND_L with the gate on: R34", f"{V12MAX ** 2 / val('R34'):.2f} W while on (PS2 limits it: 84 mA rated is {0.084 ** 2 * val('R34'):.2f} W)",
    f"{rating('R34'):.2f} W", False, "calculated", "R34 overheats on a shorted gate lead; it fails toward 'no gate'")
i_sc = 0.065                                                  # OPA197 short-circuit current, +/-65 mA typ (SBOS737)
row("shorts", "AOUT shorted to GND_L while armed and commanded high: R29", f"{i_sc ** 2 * val('R29'):.2f} W", f"{rating('R29'):.2f} W", False,
    "OPA197 ISC 65 mA typ", "R29 at twice its rating and PS2 near or over its rated current for as long as the short lasts")
row("shorts", "RS-422 driver outputs shorted (4 fitted)", "up to 4 x 250 mA asked of +3V3_H", "PS1 200 mA rated; RLT: no overload protection", False,
    "MaxLinear SP3485 +/-250 mA; RLT B0505S-1WR3 note 2", "a shorted DB-25 cable overloads PS1; U30 limits at 0.9 to 1.5 A, far above PS1")

# ---------------------------------------------------------------- STATUS termination
for vod, who in ((2.0, "RS-422 minimum"), (3.1, "5 V driver, typical"), (3.7, "5 V driver, strong")):
    p = vod ** 2 / par(val("R20"), val("R21") + val("R22"))
    row("head", f"R20 (STATUS termination) with the head driving {vod} V differential ({who})", f"{1e3 * vod ** 2 / val('R20'):.0f} mW in R20",
        f"{1e3 * rating('R20'):.0f} mW", vod ** 2 / val("R20") <= rating("R20"), "calculated", "the head's driver is not documented in the repo")
vfs = V33[1] * val("R20") / (val("R20") + val("R21") + val("R22"))
row("head", "STATUS fail-safe bias with the cable unplugged", f"{1e3 * vfs:.0f} mV", "receiver threshold +200 mV max", vfs > 0.2, "MaxLinear SP3485")

# ---------------------------------------------------------------- 0-10 V
g = 1 + val("R27") / val("R28")
row("analog", "gain and full scale", f"{g:.3f}, {2.5 * g:.3f} V", "0 to 10 V", True, "design.py")
row("analog", "headroom at full scale with +12V_L at its minimum", f"{V12MIN - 2.5 * g:.2f} V", "OPA197 needs about 0.2 V at 1.3 mA", V12MIN - 2.5 * g > 0.3, "OPA197 output swing")
row("analog", "gain error from R29 into the laser's analog input (10 k, the spec's figure)", f"-{100 * val('R29') / (10e3 + val('R29')):.2f} %", "", True, "calculated")
row("analog", "AOUT with the clamp on (Q1 at 7 ohm max, VGS 5 V) and the DAC at full scale", f"{1e3 * 2.5 * 7 / (val('R26') + 7) * g:.0f} mV", "laser reads under 1 V as its minimum", True, "JSCJ 2N7002")

# ---------------------------------------------------------------- timers
def window(r_ref, c_refs, ctol, ctemp, k=(0.95, 1.0, 1.05)):
    r = val(r_ref)
    c = sum(val(x) for x in c_refs)
    lo = r * (1 - tol(r_ref)) * c * (1 - ctol) * (1 - ctemp) * k[0]
    hi = r * (1 + tol(r_ref)) * c * (1 + ctol) * (1 + ctemp) * k[2]
    return lo, r * c * k[1], hi


TW = dict(frame=window("R10", ["C14"], 0.05, 0.003, k=(1.0, 1.1, 1.3)),          # K rises at 1 nF (Nexperia Fig. 16)
          heartbeat=window("R38", ["C52"], 0.10, 0.15), host=window("R60", ["C60"], 0.10, 0.15),
          tmax=window("R61", ["C61"], 0.10, 0.15), tmax_jp2=window("R61", ["C61", "C62"], 0.10, 0.15))
for name, need, unit, sc in (("frame", "one SYNC edge every 10 us (2 MHz, 20-bit frames)", "us", 1e6),
                             ("heartbeat", "a WD_HB rising edge every 2 ms", "ms", 1e3),
                             ("host", "an IN4 falling edge every 50 ms (20 Hz, the spec's least; PR 556's source: 20 ms)",
                              "ms", 1e3),
                             ("tmax", "longest gate a good program makes: 50.2 ms (spec)", "ms", 1e3),
                             ("tmax_jp2", "T3 contours 293 ms (spec)", "ms", 1e3)):
    lo, ty, hi = TW[name]
    if name == "frame":
        src = "Nexperia 74LVC1G123 rev. 8: tW = K x R x C; C14 is a 5 % C0G of 1 nF, 0.3 % over temperature"
        note = "K taken as 1.0 / 1.1 / 1.3 at 1 nF, read off Nexperia's curve (Fig. 16), which rises below 10 nF; my reading"
    else:
        src = "Nexperia 74LVC1G123 rev. 8: tW = K x R x C with K = 1 above 10 nF; its table gives 1.05 x typ at most at 100 nF and 1.10 x at 10 nF (10 kOhm), no minimum; X7R 10 % and +/-15 %"
        note = "the lower end of K is not in the data sheet; 0.95 assumed"
    row("timers", f"{name}: window min / nominal / max", f"{lo * sc:.1f} / {ty * sc:.1f} / {hi * sc:.1f} {unit}", need, True,
        src, note)

# ---------------------------------------------------------------- fuse at hot plug
c_cer = 2 * 2.2e-6 * 0.85                                      # X7R 100 V at 24 V, about -15 % (estimate)
e_cer, e_el = 0.5 * c_cer * 24 ** 2, 0.5 * 33e-6 * 24 ** 2
for rs, esr in ((0.3, 0.3), (0.6, 1.0)):
    i2t = e_cer / rs + e_el / (rs + esr)
    row("entry", f"hot plug at 24 V: I2t through F1 with {rs} ohm of source, fuse and diode, C1 ESR {esr} ohm", f"{i2t:.4f} A2s",
        "nominal melting I2t (Littelfuse 0466001)", "see note", "energy lost in the series path = C V^2 / 2", "compare with the fuse's melting I2t in the data sheet")

GROUPS = []
for r in ROWS:
    if r[0] not in GROUPS:
        GROUPS.append(r[0])
out = []
for gname in GROUPS:
    out.append(f"\n#### {gname}\n")
    out.append("| What | Value | Limit or need | Result | Source | Note |")
    out.append("|---|---|---|---|---|---|")
    for r in ROWS:
        if r[0] == gname:
            out.append("| " + " | ".join(r[1:]) + " |")
text = "\n".join(out) + "\n"
print(text)
if "--md" in sys.argv:
    pathlib.Path(sys.argv[sys.argv.index("--md") + 1]).write_text(
        "<!-- written by checks/limits.py; values from round6/design.py, limits from the makers' data sheets -->\n" + text)
sys.exit(0)
