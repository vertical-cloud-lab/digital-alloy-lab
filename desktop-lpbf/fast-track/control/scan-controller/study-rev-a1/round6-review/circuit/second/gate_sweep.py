#!/usr/bin/env python3
"""Independent worst-case supply sweep of the laser gate, scan controller rev A1, rounds 4 and 6.

Run:   python3 -B second/gate_sweep.py            (about 25 s; prints everything, writes results.json next
                                                   to this file; reads the two design.py files, nothing else)
       python3 -B second/gate_sweep.py --quick     (main model only, no sensitivity variants)
       python3 -B second/gate_sweep.py --point round6 B 3.3 5.0 3.3     (one point, every node's interval)

What it does
  1. Loads round4/design.py and round6/design.py, checks that the gate's parts are wired the way this model assumes
     (every pin on every gate net is compared with an expected list) and reads the resistor values from them.
  2. Sweeps +3V3 0..3.6 V (0.05 V), +12V_L 0..16 V (0.1 V), +5V_L 0..min(5.5 V, +12V_L) (0.1 V): 545,748 points.
  3. At each point, for four cases (A no request/not armed, B no request/armed, C request/armed, D request/not armed),
     decides whether U27's output COULD be high, and for case C whether it MUST be high.

Rules (as given): where a data sheet is silent, the part does whatever is worst, limited by physics (an output is not
above its own rail, a divider divides, an unpowered part sources nothing); thresholds and lockouts may sit anywhere
between their minimum and maximum; every part is good.

Every analog node is carried as an interval (lowest possible, highest possible voltage). "Could be high" uses the
favorable end of every interval, "must be high" the unfavorable end.

Data-sheet numbers: file:line refer to the makers' data sheets as text (the PDFs from LCSC's part pages and from
the makers, through pdftotext). They are not in the repository; on the runner they were /tmp/r6c/ds/txt/<file>.txt
  C22046 = lcsc_C22046_TI_SN74LVC1G11DBVR      C7666 = lcsc_C7666_TI_SN74LVC1G08DBVR
  C92651 = lcsc_C92651_LITEON_6N137S-TA1-L     (liteon_6N137-L_series.txt, revision C, has the same numbers)
  C99395 = lcsc_C99395_TI_UCC27517DBVR         C2878299 = lcsc_C2878299_TI_UCC5304DWVR
  C347258 = lcsc_C347258_UMW_78L05
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True  # importing the two design.py files must not leave a __pycache__ in the repository

import argparse
import importlib.util
import json
import os
import re
import time
from dataclasses import dataclass, replace
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.abspath(os.path.join(HERE, "..", "..", ".."))  # study-rev-a1/ (was an absolute path on the runner)

# ------------------------------------------------------------------------------------------------------------------
# grid (integer millivolts, so that grid values compare exactly)
# ------------------------------------------------------------------------------------------------------------------
V3_GRID = list(range(0, 3600 + 1, 50))
V12_GRID = list(range(0, 16000 + 1, 100))
V5_GRID = list(range(0, 5500 + 1, 100))          # counted only where v5 <= v12


# ------------------------------------------------------------------------------------------------------------------
# data-sheet numbers (volts, amps, ohms)
# ------------------------------------------------------------------------------------------------------------------
class DS:
    # --- SN74LVC1G11 (U57) and SN74LVC1G08 (U13; U11, which makes ARM, is the same part) ---
    LVC_VCC_MIN = 1.65            # operating supply 1.65..5.5 V             C22046:127   C7666:222
    LVC_VOL = 0.10                # VOL max at 100 uA, 1.65..5.5 V           C22046:186   C7666:294
    # VOH: (supply of the row, current of the row, guaranteed drop below the rail)   C22046:178-183   C7666:287-292
    LVC_VOH_ROWS = ((1.65, 0.004, 0.45), (2.3, 0.008, 0.40), (3.0, 0.016, 0.60), (3.0, 0.024, 0.70))

    # --- Lite-On 6N137S-TA1-L (U21; U20 in round 4) ---
    OPTO_VCC_OK = ((2.7, 3.6), (4.5, 5.5))   # recommended supply: two ranges     C92651:224-226
    OPTO_IF_OFF = 250e-6          # IFL max (output guaranteed off)   C92651:228 ; IOH is measured at 250 uA: 294, 356
    OPTO_IF_ON = 5e-3             # IFH min / ITH max (output guaranteed on)      C92651:230, 270, 331
    OPTO_IOH = 100e-6             # output leakage when off, max                  C92651:293, 355
    OPTO_VOL = 0.60               # output low, max, at 13 mA                     C92651:297, 360
    LED_VF_MAX = 1.70             # at 10 mA, 25 C                                C92651:261, 322
    # the data sheet gives no minimum VF and (in the text) no low-current curve: see Assume.LED_VF_MIN

    # --- TI UCC27517 (U27) ---
    U27_VOFF_MIN = 3.45           # lowest voltage at which it can still be running     C99395:315
    U27_VON_MAX = 4.65            # highest start threshold, -40..140 C (4.5 at 25 C)   C99395:311-313
    U27_VINH_MAX = 2.4            # an input at or above this reads high                C99395:320
    U27_VINL_MIN = 1.0            # an input at or below this reads low                 C99395:323
    U27_RPD = 230e3               # IN+ pull-down, typical (block diagram)              C99395:820-826
    U27_RPU = 200e3               # IN- pull-up to VDD, typical (block diagram)         C99395:820-826
    U27_VDD_REC_MIN = 4.5         # recommended minimum                                 C99395:275

    # --- TI UCC5304 (U20 in round 6) ---
    U20_VCCI_OFF_MIN = 2.35       # input-side lockout, falling, min                    C2878299:394
    U20_VCCI_ON_MAX = 2.85        # input-side lockout, rising, max                     C2878299:393
    U20_VDD_OFF_MIN = 4.7         # output-side lockout, falling, min                   C2878299:398
    U20_VDD_ON_MAX = 5.9          # output-side lockout, rising, max                    C2878299:397
    U20_VINH_MAX = 2.0            # C2878299:401
    U20_VINL_MIN = 0.8            # C2878299:402
    U20_CLAMP = 2.1               # output when unpowered or locked out, max            C2878299:35-37, 420, 872-876
    U20_RPD = 200e3               # IN pull-down, typical                               C2878299:938
    U20_VCCI_REC_MIN = 3.0        # recommended operating minimum                       C2878299:218
    U20_VDD_REC_MIN = 6.0         # recommended operating minimum                       C2878299:219 (1180 says 9.2 V)

    # --- UMW 78L05 (U22) ---
    REG_OUT = (4.75, 5.25)        # 7.5 V <= VI <= 20 V, 1..40 mA                       C347258:163
    REG_DROPOUT_TYP = 1.7         # typical only, 25 C                                  C347258:197


class Assume:
    """Numbers no data sheet in the folder gives. Each is listed in the report."""
    R_TOL = 0.01                  # external resistors +-1 %
    INT_R_SPAN = (0.5, 2.0)       # internal pull resistors are "typical" only: taken as 0.5x .. 2x
    LED_VF_MIN = 0.90             # the optocoupler LED passes no more than 250 uA below this forward voltage
    IND_LED_VF_MIN = 1.4          # the red/yellow indicator LEDs on GATE_FINAL / ARM (through 1k): no current below
    U20_VOH_DROP = 0.1            # UCC5304 output high is within 0.1 V of VDD at ~1 mA (typ 50 mV at 10 mA, no max)
    Q2_ON_SURE = 2.0              # BSS138P (Vth 0.9..1.5 V at 25 C): with 2.0 V on its gate it holds ARM_L below 0.1 V
    Q2_OFF_SURE = 0.7             # ... and with 0.7 V or less it takes nothing from the 10k pull-up
    REG_DROPOUT_BAND = (1.0, 2.75)  # what a working 78L05 may drop: 1.7 V typ; 2.75 V = 7.5 V in - 4.75 V out


@dataclass(frozen=True)
class Opt:
    edge_worst: bool = True       # a value exactly on a threshold counts for "could", not for "must"
    strict_u20: bool = False      # sensitivity: UCC5304 between lockout release and recommended minimum = unspecified
    strict_u27: bool = False      # sensitivity: same for the UCC27517 (3.45 V .. 4.5 V)
    led_vf_min: float = Assume.LED_VF_MIN


# ------------------------------------------------------------------------------------------------------------------
# the two design files: load, check the wiring this model assumes, read the resistor values
# ------------------------------------------------------------------------------------------------------------------
def load_design(rnd: str):
    path = os.path.join(STUDY, rnd, "design.py")
    name = f"design_{rnd}"
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return {p.ref: p for p in mod.PARTS}, mod.nets()


def ohms(value: str) -> float:
    m = re.match(r"^\s*([0-9.]+)\s*([RkM])", value)
    if not m:
        raise ValueError(f"cannot read a resistance from {value!r}")
    return float(m.group(1)) * {"R": 1.0, "k": 1e3, "M": 1e6}[m.group(2)]


COMMON_NETS = {
    "GATE_FINAL": {"U57.4", "R12.1", "R15.1", "R17.1", "TP19.1"},
    "ARM": {"A1.19", "U11.4", "U13.2", "R13.1", "R14.1", "TP15.1"},
    "GATE_DRV": {"U13.4", "U52.2", "U52.3", "U54.1", "U57.1", "TP17.1"},
    "OPTO_A_A": {"R13.2", "U21.2"},
    "GATE_DRV_L": {"U27.5", "R34.1", "R36.1"},
    "GATE_OUT": {"R34.2", "D11.1", "R35.1", "C79.1", "J3.1", "TP44.1"},
}
EXPECT_NETS = {
    "round4": {**COMMON_NETS,
               "OPTO_G_A": {"R12.2", "U20.2"},
               "NGATE": {"U20.6", "R31.2", "U27.4"},
               "NARM": {"U21.6", "R32.2", "Q1.1", "Q2.1"},
               "ARM_L": {"Q2.3", "R33.2", "U27.3"}},
    "round6": {**COMMON_NETS,
               "GATE_IN": {"R12.2", "U20.1", "R39.1"},
               "GATE_ISO_OUT": {"U20.7", "R31.2"},
               "GATE_L": {"R31.1", "R33.2", "U27.3"},
               "NARM": {"U21.6", "R32.2", "Q1.1", "U27.4"}},
}
_LOGIC_PINS = {
    "U13": {"1": "GATE_REQ", "2": "ARM", "3": "GND", "4": "GATE_DRV", "5": "+3V3"},
    "U57": {"1": "GATE_DRV", "2": "GND", "3": "DWELL_WIN", "4": "GATE_FINAL", "5": "+3V3", "6": "PERMIT"},
    "U11": {"3": "GND", "4": "ARM", "5": "+3V3"},
    "R13": {"1": "ARM", "2": "OPTO_A_A"}, "R14": {"1": "ARM"}, "R15": {"1": "GATE_FINAL"},
    "U21": {"2": "OPTO_A_A", "3": "GND", "5": "GND_L", "6": "NARM", "7": "+5V_L", "8": "+5V_L"},
    "R32": {"1": "+5V_L", "2": "NARM"},
    "R34": {"1": "GATE_DRV_L", "2": "GATE_OUT"}, "R35": {"1": "GATE_OUT", "2": "GND_L"},
    "U22": {"3": "+12V_L", "2": "GND_L", "1": "+5V_L"},
}
EXPECT_PINS = {
    "round4": {**_LOGIC_PINS,
               "R12": {"1": "GATE_FINAL", "2": "OPTO_G_A"},
               "U20": {"2": "OPTO_G_A", "3": "GND", "5": "GND_L", "6": "NGATE", "7": "+5V_L", "8": "+5V_L"},
               "R31": {"1": "+5V_L", "2": "NGATE"}, "R33": {"1": "+5V_L", "2": "ARM_L"},
               "Q2": {"1": "NARM", "2": "GND_L", "3": "ARM_L"},
               "U27": {"1": "+12V_L", "2": "GND_L", "3": "ARM_L", "4": "NGATE", "5": "GATE_DRV_L"}},
    "round6": {**_LOGIC_PINS,
               "R12": {"1": "GATE_FINAL", "2": "GATE_IN"}, "R39": {"1": "GATE_IN", "2": "GND"},
               "U20": {"1": "GATE_IN", "2": "+3V3", "3": "+3V3", "4": "GND", "5": "GND_L", "6": "GND_L",
                       "7": "GATE_ISO_OUT", "8": "+12V_L"},
               "R31": {"1": "GATE_L", "2": "GATE_ISO_OUT"}, "R33": {"1": "GND_L", "2": "GATE_L"},
               "U27": {"1": "+12V_L", "2": "GND_L", "3": "GATE_L", "4": "NARM", "5": "GATE_DRV_L"}},
}
EXPECT_VALUE = {
    "round4": {"U13": "74LVC1G08", "U11": "74LVC1G08", "U57": "74LVC1G11", "U20": "6N137S-TA1-L",
               "U21": "6N137S-TA1-L", "Q2": "BSS138P", "U27": "UCC27517DBVR", "U22": "78L05"},
    "round6": {"U13": "74LVC1G08", "U11": "74LVC1G08", "U57": "74LVC1G11", "U20": "UCC5304DWVR",
               "U21": "6N137S-TA1-L", "U27": "UCC27517DBVR", "U22": "78L05"},
}
RES = {}                # round -> {resistor: ohms}, filled by check_design


def check_design(rnd: str):
    parts, nets = load_design(rnd)
    problems = []
    for ref, pins in EXPECT_PINS[rnd].items():
        if ref not in parts:
            problems.append(f"{ref} missing")
            continue
        for pin, net in pins.items():
            if parts[ref].pins.get(pin) != net:
                problems.append(f"{ref} pin {pin}: {parts[ref].pins.get(pin)!r}, expected {net!r}")
        if parts[ref].dnp:
            problems.append(f"{ref} is not fitted")
    for ref, val in EXPECT_VALUE[rnd].items():
        if ref in parts and parts[ref].value != val:
            problems.append(f"{ref} value {parts[ref].value!r}, expected {val!r}")
    for net, want in EXPECT_NETS[rnd].items():
        got = {f"{r}.{p}" for r, p in nets.get(net, [])}
        if got != want:
            problems.append(f"net {net}: {sorted(got)} != {sorted(want)}")
    if rnd == "round6" and "Q2" in parts:
        problems.append("Q2 present in round 6")
    if problems:
        raise SystemExit(f"{rnd}/design.py is not wired as this model assumes:\n  " + "\n  ".join(problems))
    names = ["R12", "R13", "R14", "R15", "R31", "R32", "R33", "R34", "R35"] + (["R39"] if rnd == "round6" else [])
    RES[rnd] = {k: ohms(parts[k].value) for k in names}
    return RES[rnd]


# ------------------------------------------------------------------------------------------------------------------
# small helpers
# ------------------------------------------------------------------------------------------------------------------
def par(a: float, b: float) -> float:
    return a * b / (a + b)


def lo_hi(r: float):
    return r * (1 - Assume.R_TOL), r * (1 + Assume.R_TOL)


def could_ge(x: float, thr: float, o: Opt) -> bool:      # x could reach a threshold that may be as low as thr
    return x >= thr if o.edge_worst else x > thr


def could_le(x: float, thr: float, o: Opt) -> bool:
    return x <= thr if o.edge_worst else x < thr


def must_ge(x: float, thr: float, o: Opt) -> bool:
    return x > thr if o.edge_worst else x >= thr


def must_le(x: float, thr: float, o: Opt) -> bool:
    return x < thr if o.edge_worst else x <= thr


# ------------------------------------------------------------------------------------------------------------------
# logic side (+3V3): depends on +3V3 and the case only
# ------------------------------------------------------------------------------------------------------------------
def lvc_out(v3: float, intent_high: bool, i_load: float):
    """(lowest, highest) voltage of a 74LVC output on a +3V3 rail of v3 volts, loads to ground only."""
    if v3 < DS.LVC_VCC_MIN:
        return (0.0, v3)                    # below 1.65 V the data sheet says nothing: anything up to its own rail
    if not intent_high:
        return (0.0, DS.LVC_VOL)
    # drop below the rail: a row applies at this supply or above and at this current or less (the output gets stronger
    # with supply and drops less at less current: physics, not a data-sheet line)
    drops = [d for (vrow, irow, d) in DS.LVC_VOH_ROWS if v3 >= vrow and i_load <= irow]
    return (max(0.0, v3 - min(drops)) if drops else 0.0, v3)


def ind_led_i_max(v3: float, r_series: float) -> float:
    return max(0.0, v3 - Assume.IND_LED_VF_MIN) / lo_hi(r_series)[0]


def opto_led(v3: float, intent_high: bool, r_led: float, r_ind: float, o: Opt) -> str:
    """An optocoupler LED driven from a 74LVC output through r_led: 'off' (<= 250 uA), 'on' (>= 5 mA) or 'maybe'."""
    r_lo, r_hi = lo_hi(r_led)
    # could it pass more than IFL(max)?  highest drive, lowest forward voltage, lowest resistor
    _, hi = lvc_out(v3, intent_high, 0.0)
    if not (hi - o.led_vf_min) > DS.OPTO_IF_OFF * r_lo:
        return "off"
    # is it certain to pass IFH(min)?  suppose it passed less than 5 mA: then the output carries less than
    # 5 mA + the indicator LED, its drop is at most the row's, and VF is at most VF(10 mA) max: contradiction if
    # that still gives 5 mA
    if intent_high and v3 >= DS.LVC_VCC_MIN:
        lo, _ = lvc_out(v3, True, DS.OPTO_IF_ON + ind_led_i_max(v3, r_ind))
        if (lo - DS.LED_VF_MAX) / r_hi >= DS.OPTO_IF_ON:
            return "on"
    return "maybe"


@lru_cache(maxsize=None)
def logic4(v3_mv: int, case: str, o: Opt):
    """Round 4: the states of the two optocoupler LEDs."""
    r = RES["round4"]
    gf_high, arm_high = CASES[case]
    v3 = v3_mv / 1000.0
    return (opto_led(v3, gf_high, r["R12"], r["R15"], o),         # U20's LED, from GATE_FINAL through R12
            opto_led(v3, arm_high, r["R13"], r["R14"], o))        # U21's LED, from ARM through R13


@lru_cache(maxsize=None)
def logic6_detail(v3_mv: int, case: str, o: Opt):
    """Round 6: GATE_FINAL and GATE_IN intervals, what U20's input side can do, and the arm LED."""
    r = RES["round6"]
    gf_high, arm_high = CASES[case]
    v3 = v3_mv / 1000.0
    r12_lo, r12_hi = lo_hi(r["R12"])
    r39_lo, r39_hi = lo_hi(r["R39"])
    i_load = v3 / (r12_lo + r39_lo) + ind_led_i_max(v3, r["R15"])
    gf = lvc_out(v3, gf_high, i_load)
    low_lo = par(r39_lo, DS.U20_RPD * Assume.INT_R_SPAN[0])       # R39 with U20's own pull-down
    low_hi = par(r39_hi, DS.U20_RPD * Assume.INT_R_SPAN[1])
    gin = (gf[0] * low_lo / (low_lo + r12_hi), gf[1] * low_hi / (low_hi + r12_lo))
    off_min, on_max = round(DS.U20_VCCI_OFF_MIN * 1000), round(DS.U20_VCCI_ON_MAX * 1000)
    if o.edge_worst:
        vcci_maybe, vcci_sure = v3_mv >= off_min, v3_mv > on_max
    else:
        vcci_maybe, vcci_sure = v3_mv > off_min, v3_mv >= on_max
    sig = (vcci_maybe, vcci_sure, could_ge(gin[1], DS.U20_VINL_MIN, o), must_ge(gin[0], DS.U20_VINH_MAX, o),
           v3 < DS.U20_VCCI_REC_MIN, opto_led(v3, arm_high, r["R13"], r["R14"], o))
    return sig, gf, gin


# ------------------------------------------------------------------------------------------------------------------
# laser side (+12V_L, +5V_L)
# ------------------------------------------------------------------------------------------------------------------
def opto_vcc_ok(v5_mv: int) -> bool:
    return any(round(a * 1000) <= v5_mv <= round(b * 1000) for a, b in DS.OPTO_VCC_OK)


def opto_node(v5_mv: int, v12: float, led: str, r_pull: float, in_minus_pullup: bool):
    """(lowest, highest) voltage of a 6N137 open-collector output with r_pull to +5V_L.
    in_minus_pullup: the node also sits on U27's IN-, which has an internal pull-up to +12V_L."""
    v5 = v5_mv / 1000.0
    _, r_hi = lo_hi(r_pull)
    off_lo = max(0.0, v5 - DS.OPTO_IOH * r_hi)                   # transistor off, worst leakage
    off_hi = v5
    if in_minus_pullup and v12 > v5:
        off_hi = v5 + (v12 - v5) * r_hi / (r_hi + DS.U27_RPU * Assume.INT_R_SPAN[0])
    if opto_vcc_ok(v5_mv):
        if led == "off":
            return (off_lo, off_hi)
        if led == "on":
            return (0.0, DS.OPTO_VOL)
        return (0.0, off_hi)
    return (0.0, off_hi)                                          # supply outside both ranges: on or off (rule 1)


def u27(v12: float, inp, inn, o: Opt):
    """UCC27517: OUT = IN+ AND NOT IN-, low while locked out. Returns (could be high, must be high)."""
    could = (v12 >= DS.U27_VOFF_MIN and could_ge(inp[1], DS.U27_VINL_MIN, o) and could_le(inn[0], DS.U27_VINH_MAX, o))
    must = (v12 > DS.U27_VON_MAX and must_ge(inp[0], DS.U27_VINH_MAX, o) and must_le(inn[1], DS.U27_VINL_MIN, o))
    if o.strict_u27 and DS.U27_VOFF_MIN <= v12 < DS.U27_VDD_REC_MIN:
        could, must = True, False                                 # sensitivity only
    return could, must


@lru_cache(maxsize=None)
def laser4(sig, v12_mv: int, v5_mv: int, o: Opt):
    r = RES["round4"]
    led_g, led_a = sig
    v12, v5 = v12_mv / 1000.0, v5_mv / 1000.0
    ngate = opto_node(v5_mv, v12, led_g, r["R31"], True)          # U27 IN-
    narm = opto_node(v5_mv, v12, led_a, r["R32"], False)          # Q2's gate (and Q1's)
    # Q2 pulls ARM_L (R33 to +5V_L, U27's IN+ pull-down to ground) low when NARM is high
    r33_lo, r33_hi = lo_hi(r["R33"])
    rpd_lo, rpd_hi = DS.U27_RPD * Assume.INT_R_SPAN[0], DS.U27_RPD * Assume.INT_R_SPAN[1]
    up_lo, up_hi = v5 * rpd_lo / (rpd_lo + r33_hi), v5 * rpd_hi / (rpd_hi + r33_lo)
    if narm[0] >= Assume.Q2_ON_SURE:
        arm_l = (0.0, min(0.1, up_hi))
    elif narm[1] <= Assume.Q2_OFF_SURE:
        arm_l = (up_lo, up_hi)
    else:
        arm_l = (0.0, up_hi)
    could, must = u27(v12, arm_l, ngate, o)
    return could, must, dict(NGATE=ngate, NARM=narm, ARM_L=arm_l)


@lru_cache(maxsize=None)
def laser6(sig, v12_mv: int, v5_mv: int, o: Opt):
    r = RES["round6"]
    vcci_maybe, vcci_sure, in_could_high, in_must_high, vcci_below_rec, led_a = sig
    v12 = v12_mv / 1000.0
    # U20 (UCC5304): OUT = IN when both lockouts are released, else low (clamped to 2.1 V at most)
    off_min, on_max = round(DS.U20_VDD_OFF_MIN * 1000), round(DS.U20_VDD_ON_MAX * 1000)
    if o.edge_worst:
        vdd_maybe, vdd_sure = v12_mv >= off_min, v12_mv > on_max
    else:
        vdd_maybe, vdd_sure = v12_mv > off_min, v12_mv >= on_max
    could_h = vcci_maybe and vdd_maybe and in_could_high
    must_h = vcci_sure and vdd_sure and in_must_high
    if o.strict_u20:                                              # sensitivity only
        if vdd_maybe and v12 < DS.U20_VDD_REC_MIN:
            could_h, must_h = True, False
        if vdd_maybe and vcci_maybe and vcci_below_rec:
            could_h, must_h = True, False
    out = (max(0.0, v12 - Assume.U20_VOH_DROP) if must_h else 0.0, v12 if could_h else min(DS.U20_CLAMP, v12))
    # R31 / R33 (and U27's IN+ pull-down) -> U27 IN+
    r31_lo, r31_hi = lo_hi(r["R31"])
    r33_lo, r33_hi = lo_hi(r["R33"])
    b_lo = par(r33_lo, DS.U27_RPD * Assume.INT_R_SPAN[0])
    b_hi = par(r33_hi, DS.U27_RPD * Assume.INT_R_SPAN[1])
    gate_l = (out[0] * b_lo / (b_lo + r31_hi), out[1] * b_hi / (b_hi + r31_lo))
    narm = opto_node(v5_mv, v12, led_a, r["R32"], True)           # U27 IN-
    could, must = u27(v12, gate_l, narm, o)
    return could, must, dict(U20_could_drive_high=could_h, U20_must_drive_high=must_h, GATE_ISO_OUT=out,
                             GATE_L=gate_l, NARM=narm)


CASES = {"A": (False, False), "B": (False, True), "C": (True, True), "D": (True, False)}   # (GATE_FINAL, ARM) intent
CASE_TEXT = {"A": "no request, not armed", "B": "no request, armed", "C": "request, armed",
             "D": "request, not armed"}


def signature(rnd: str, v3_mv: int, case: str, o: Opt):
    return logic4(v3_mv, case, o) if rnd == "round4" else logic6_detail(v3_mv, case, o)[0]


def laser(rnd: str, sig, v12_mv: int, v5_mv: int, o: Opt):
    return laser4(sig, v12_mv, v5_mv, o) if rnd == "round4" else laser6(sig, v12_mv, v5_mv, o)


# ------------------------------------------------------------------------------------------------------------------
# what a working 78L05 can put on +5V_L from a given +12V_L
# ------------------------------------------------------------------------------------------------------------------
def reg_ok(v12_mv: int, v5_mv: int, band) -> bool:
    d_min, d_max = round(band[0] * 1000), round(band[1] * 1000)
    out_lo, out_hi = round(DS.REG_OUT[0] * 1000), round(DS.REG_OUT[1] * 1000)
    lo = max(0, min(out_lo, v12_mv - d_max))
    hi = max(0, min(out_hi, v12_mv - d_min))
    return lo <= v5_mv <= hi


# ------------------------------------------------------------------------------------------------------------------
# sweep
# ------------------------------------------------------------------------------------------------------------------
def sweep(rnd: str, case: str, o: Opt):
    """Evaluates the whole box (also +5V_L > +12V_L, which is used only to describe the regions and never counted).
    Returns the set of points where the gate could be high and the set where it must be."""
    could, must = set(), set()
    per_sig = {}
    for v3 in V3_GRID:
        sig = signature(rnd, v3, case, o)
        if sig not in per_sig:
            c, m = [], []
            for v12 in V12_GRID:
                for v5 in V5_GRID:
                    cc, mm, _ = laser(rnd, sig, v12, v5, o)
                    if cc:
                        c.append((v12, v5))
                    if mm:
                        m.append((v12, v5))
            per_sig[sig] = (c, m)
        c, m = per_sig[sig]
        could.update((v3, a, b) for a, b in c)
        must.update((v3, a, b) for a, b in m)
    assert must <= could
    return could, must


def in_grid(p) -> bool:
    return p[2] <= p[1]


def count(points, band=None) -> int:
    return sum(1 for p in points if in_grid(p) and (band is None or reg_ok(p[1], p[2], band)))


def total(band=None) -> int:
    return sum(1 for v12 in V12_GRID for v5 in V5_GRID if v5 <= v12 and (band is None or reg_ok(v12, v5, band))) \
        * len(V3_GRID)


def runs(vals, step):
    out = []
    for v in sorted(vals):
        if out and v == out[-1][1] + step:
            out[-1][1] = v
        else:
            out.append([v, v])
    return out


def fmt_runs(vals, step, digits):
    return ", ".join((f"{a / 1000:.{digits}f}" if a == b else f"{a / 1000:.{digits}f}..{b / 1000:.{digits}f}")
                     for a, b in runs(vals, step)) or "none"


def describe(points, indent="    "):
    """Exact description of a set of points, grouped by +5V_L, then by +3V3."""
    if not points:
        return [indent + "(no point)"]
    by_v5 = {}
    for v3, v12, v5 in points:
        by_v5.setdefault(v5, set()).add((v3, v12))
    groups = []                                   # consecutive +5V_L values with the same (+3V3, +12V_L) footprint
    for v5 in sorted(by_v5):
        fp = frozenset(by_v5[v5])
        if groups and groups[-1][1] == fp and groups[-1][0][-1] == v5 - 100:
            groups[-1][0].append(v5)
        else:
            groups.append(([v5], fp))
    lines = []
    for v5s, fp in groups:
        by_v3 = {}
        for v3, v12 in fp:
            by_v3.setdefault(v3, set()).add(v12)
        sub = []                                  # consecutive +3V3 values with the same +12V_L set
        for v3 in sorted(by_v3):
            s = frozenset(by_v3[v3])
            if sub and sub[-1][1] == s and sub[-1][0][-1] == v3 - 50:
                sub[-1][0].append(v3)
            else:
                sub.append(([v3], s))
        for v3s, s in sub:
            lines.append(f"{indent}+5V_L {fmt_runs(v5s, 100, 1)} V | +3V3 {fmt_runs(v3s, 50, 2)} V | "
                         f"+12V_L {fmt_runs(s, 100, 1)} V")
    return lines


def show_point(rnd: str, case: str, v3: float, v12: float, v5: float, o: Opt):
    v3_mv, v12_mv, v5_mv = round(v3 * 1000), round(v12 * 1000), round(v5 * 1000)
    print(f"{rnd}, case {case} ({CASE_TEXT[case]}): +3V3 {v3} V, +12V_L {v12} V, +5V_L {v5} V   {o}")
    if rnd == "round4":
        sig = logic4(v3_mv, case, o)
        print(f"  gate LED (U20) {sig[0]}, arm LED (U21) {sig[1]}")
    else:
        sig, gf, gin = logic6_detail(v3_mv, case, o)
        print(f"  GATE_FINAL {gf[0]:.3f}..{gf[1]:.3f} V, GATE_IN {gin[0]:.3f}..{gin[1]:.3f} V, U20 input lockout "
              f"{'may be released' if sig[0] else 'certain'}, arm LED (U21) {sig[5]}")
    could, must, d = laser(rnd, sig, v12_mv, v5_mv, o)
    for k, v in d.items():
        print(f"  {k}: " + (f"{v[0]:.3f}..{v[1]:.3f} V" if isinstance(v, tuple) else str(v)))
    print(f"  U27 output could be high: {could}; must be high: {must}; a working 78L05 gives this +5V_L: "
          f"{reg_ok(v12_mv, v5_mv, Assume.REG_DROPOUT_BAND)}")


# ------------------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="main model only")
    ap.add_argument("--point", nargs=5, metavar=("ROUND", "CASE", "V3", "V12", "V5"),
                    help="show one point, for example: round6 B 3.3 5.0 3.3")
    ap.add_argument("--strict-u20", action="store_true", help="with --point: the UCC5304 sensitivity variant")
    args = ap.parse_args()
    t0 = time.time()
    for rnd in ("round4", "round6"):
        check_design(rnd)
    if args.point:
        rnd, case, v3, v12, v5 = args.point
        show_point(rnd, case, float(v3), float(v12), float(v5), Opt(strict_u20=args.strict_u20))
        return
    print("wiring of both design.py files matches the model; resistor values read from them:")
    for rnd, r in RES.items():
        print(f"  {rnd}: " + ", ".join(f"{k} {v:g}" for k, v in sorted(r.items())))

    band = Assume.REG_DROPOUT_BAND
    typ = (DS.REG_DROPOUT_TYP, DS.REG_DROPOUT_TYP)
    n_all, n_band, n_typ = total(), total(band), total(typ)
    print(f"\ngrid: {len(V3_GRID)} x +3V3, {len(V12_GRID)} x +12V_L, +5V_L <= min(5.5 V, +12V_L): {n_all} points")
    print(f"  with +5V_L limited to what a working 78L05 gives (dropout {band[0]}..{band[1]} V, output "
          f"{DS.REG_OUT[0]}..{DS.REG_OUT[1]} V): {n_band} points; with the typical {typ[0]} V dropout only: {n_typ}")

    o = Opt()
    out = {"grid_points": n_all, "grid_points_78L05_band": n_band, "grid_points_78L05_typ": n_typ, "cases": {}}
    table = []
    sets = {}
    for rnd in ("round4", "round6"):
        for case in "ABCD":
            could, must = sweep(rnd, case, o)
            row = dict(round=rnd, case=case, could=count(could), could_band=count(could, band),
                       could_typ=count(could, typ), must=count(must), must_band=count(must, band),
                       must_typ=count(must, typ))
            table.append(row)
            out["cases"][f"{rnd}/{case}"] = row
            print(f"\n=== {rnd}, case {case} ({CASE_TEXT[case]}) ===")
            print(f"  gate COULD be high: {row['could']} of {n_all}; 78L05 band: {row['could_band']} of {n_band}; "
                  f"78L05 typical: {row['could_typ']} of {n_typ}")
            print("  where (full box; only +5V_L <= +12V_L is counted):")
            for line in describe(could):
                print(line)
            if case in "CD":
                print(f"  gate MUST be high: {row['must']} of {n_all}; 78L05 band: {row['must_band']} of {n_band}; "
                      f"78L05 typical: {row['must_typ']} of {n_typ}")
                for line in describe(must):
                    print(line)
            sets[(rnd, case)] = could
            inb = [p for p in could if in_grid(p) and reg_ok(p[1], p[2], band)]
            if inb:
                print(f"  could be high inside the 78L05 band (dropout {band[0]}..{band[1]} V):")
                for line in describe(inb):
                    print(line)
            int_ = [p for p in could if in_grid(p) and reg_ok(p[1], p[2], typ)]
            if int_:
                print("  could be high along the typical 78L05 curve (+5V_L = +12V_L - 1.7 V, then 4.8..5.2 V):")
                for line in describe(int_):
                    print(line)

    print("\nsummary: points where the gate could be high (C and D: also where it must be high)")
    print(f"  {'round':7} {'case':5} {'of ' + str(n_all):>12} {'78L05 band, of ' + str(n_band):>24} "
          f"{'78L05 typ, of ' + str(n_typ):>22}")
    for row in table:
        print(f"  {row['round']:7} {row['case']:5} {row['could']:>12} {row['could_band']:>24} {row['could_typ']:>22}")
        if row["case"] in "CD":
            print(f"  {'':7} {'must':5} {row['must']:>12} {row['must_band']:>24} {row['must_typ']:>22}")

    # ---- round 4: are A, B and D one set, and what is behind each part of it? ----
    a4 = sets[("round4", "A")]
    print(f"\nround 4: cases A, B and D are the same set of points: "
          f"{a4 == sets[('round4', 'B')] == sets[('round4', 'D')]}")
    opto_out = [p for p in a4 if in_grid(p) and not opto_vcc_ok(p[2])]
    logic_win = [p for p in a4 if in_grid(p) and opto_vcc_ok(p[2])]
    print(f"  with +5V_L outside the optocouplers' two supply ranges: {len(opto_out)} "
          f"(78L05 band: {count(opto_out, band)})")
    print(f"  with +5V_L inside them (all at +3V3 {fmt_runs({p[0] for p in logic_win}, 50, 2)} V, where the 74LVC "
          f"outputs are unspecified and can light both LEDs): {len(logic_win)} (78L05 band: {count(logic_win, band)})")
    d6 = sets[("round6", "D")]
    print(f"round 6, case D: every point has +5V_L outside the arm optocoupler's supply ranges: "
          f"{all(not opto_vcc_ok(p[2]) for p in d6)}; of these, +5V_L below 1.1 V (where round 4's gate cannot open): "
          f"{sum(1 for p in d6 if in_grid(p) and p[2] < 1100)}")

    # ---- round 6, cases A and B: how far from "high" is every point? ----
    print("\nround 6 margins, cases A and B (worst over every counted grid point)")
    worst = dict(gate_l=0.0, gin_all=0.0, gin_unlocked=0.0)
    for case in "AB":
        for v3 in V3_GRID:
            sig, gf, gin = logic6_detail(v3, case, o)
            worst["gin_all"] = max(worst["gin_all"], gin[1])
            if sig[0]:
                worst["gin_unlocked"] = max(worst["gin_unlocked"], gin[1])
            for v12 in V12_GRID:
                for v5 in V5_GRID:
                    if v5 <= v12:
                        worst["gate_l"] = max(worst["gate_l"], laser6(sig, v12, v5, o)[2]["GATE_L"][1])
    print(f"  highest possible U27 IN+ (GATE_L): {worst['gate_l']:.3f} V; U27 reads low up to {DS.U27_VINL_MIN} V")
    print(f"  highest possible U20 IN (GATE_IN) at any +3V3: {worst['gin_all']:.3f} V (only below +3V3 = "
          f"{DS.LVC_VCC_MIN} V, where U20's input lockout, {DS.U20_VCCI_OFF_MIN} V at least, is certain)")
    print(f"  highest possible U20 IN with +3V3 >= {DS.U20_VCCI_OFF_MIN} V: {worst['gin_unlocked']:.3f} V; "
          f"U20 reads low up to {DS.U20_VINL_MIN} V")
    out["round6_AB_margins"] = worst

    if not args.quick:
        print("\nsensitivity: points where the gate could be high, all / inside the 78L05 band")
        variants = [
            ("values exactly on a threshold do not count", replace(o, edge_worst=False)),
            ("optocoupler LED needs 1.1 V, not 0.9 V, to pass 250 uA", replace(o, led_vf_min=1.1)),
            ("UCC5304 unspecified between lockout release and its recommended minimum supply",
             replace(o, strict_u20=True)),
            ("the same for the UCC27517 as well", replace(o, strict_u20=True, strict_u27=True)),
        ]
        out["sensitivity"] = {}
        for name, ov in variants:
            print(f"  -- {name}")
            for rnd in ("round4", "round6"):
                cells = []
                for case in "ABCD":
                    could, must = sweep(rnd, case, ov)
                    cells.append(f"{case} {count(could)} / {count(could, band)}"
                                 + (f" (must {count(must)} / {count(must, band)})" if case == "C" else ""))
                    out["sensitivity"][f"{name} | {rnd}/{case}"] = [count(could), count(could, band), count(must),
                                                                     count(must, band)]
                    if ov.strict_u20 and not ov.strict_u27 and rnd == "round6" and case in "AB":
                        print(f"     round6 case {case} in this variant:")
                        for line in describe(could, indent="        "):
                            print(line)
                print(f"     {rnd}: " + "; ".join(cells))

    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(f"\nwrote {os.path.join(HERE, 'results.json')}  ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
