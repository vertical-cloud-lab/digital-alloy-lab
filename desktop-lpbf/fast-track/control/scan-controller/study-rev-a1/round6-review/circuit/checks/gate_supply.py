"""Round 6 laser gate at every supply voltage: a worst-case sweep, written for this review.

Question: with +3V3, +12V_L and +5V_L each anywhere from 0 V to full (so rising, falling, stalled or lost alone
are all covered point by point), can J3's GATE_OUT be high when the logic has not asked for it?

Method: every node is an interval [lowest, highest] it could sit at, and every chip answers two questions,
"could its output be high?" and "must its output be high?". Inside a data sheet's guaranteed range the chip does
what the sheet says, at the worst corner of each threshold. Outside it (a 74LVC gate under 1.65 V, a 6N137S outside
its two specified supply bands) the worst is assumed: the output may be anywhere between its rails. A UCC5304 or a
UCC27517 between its lowest and highest lockout threshold is taken as locked out or working, whichever is worse:
TI's logic tables say it is one or the other. The three supplies are swept as independent numbers, which also
covers +5V_L lost with +12V_L present and every stall on the way up or down.

A stricter reading is the `strict` argument, reported as a sensitivity (the second, independent sweep raised it):
from its lowest lockout threshold up to its recommended minimum supply (3.0 V and 6.0 V for the UCC5304, 4.5 V for
the UCC27517) a chip is treated as unspecified, output anywhere. TI's tables give levels and thresholds only from
those minimums; its text gives the logic from the lockout up.

With +3V3 under 1.65 V the gate that makes ARM is unspecified too, so the arm optocoupler's LED may be lit whatever
the firmware intends: "not armed" cannot be promised there.

Resistor values are read from round6/design.py at run time. The thresholds are typed in from the makers' sheets:
  UCC5304   TI SLUSDV5B: VCCI lockout 2.35 V (lowest falling) to 2.85 V (highest rising); VDD lockout 4.7 to 5.9 V;
            IN high 1.6 to 2.0 V rising, low 0.8 to 1.25 V falling; IN pull-down about 200 k;
            output with a supply missing or locked out: "below 2.1 V" (active pull-down, tested at 200 mA into it)
  UCC27517  TI SLUSAY4D: lockout 3.45 V (lowest falling) to 4.65 V (highest rising); input high 2.4 V max,
            low 1.0 V min, at any VDD; IN+ pull-down and IN- pull-up about 230 k / 200 k; output low in lockout
  6N137S    Lite-On: specified for VCC 2.7-3.6 V and 4.5-5.5 V; VOL 0.6 V max; high-level leakage 100 uA max
  74LVC1G11 Nexperia / TI: specified from 1.65 V; VOH >= VCC - 0.1 V and VOL <= 0.1 V at 100 uA

    python3 gate_supply.py            prints the tables and exits 1 if an unrequested gate is possible with all parts good
    python3 gate_supply.py --md FILE  also writes them to FILE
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
    s = P[ref].value.split()[0]
    m = re.fullmatch(r"([0-9.]+)([RkM]?)", s)
    return float(m.group(1)) * {"R": 1, "": 1, "k": 1e3, "M": 1e6}[m.group(2)]


# the wiring this model assumes, checked against design.py so a changed circuit stops the script
assert P["U20"].pins == {"1": "GATE_IN", "2": "+3V3", "3": "+3V3", "4": "GND", "5": "GND_L", "6": "GND_L",
                         "7": "GATE_ISO_OUT", "8": "+12V_L"}, "U20 wiring changed"
assert P["U27"].pins == {"1": "+12V_L", "2": "GND_L", "3": "GATE_L", "4": "NARM", "5": "GATE_DRV_L"}, "U27 changed"
assert set(P["R12"].pins.values()) == {"GATE_FINAL", "GATE_IN"} and set(P["R39"].pins.values()) == {"GATE_IN", "GND"}
assert set(P["R31"].pins.values()) == {"GATE_ISO_OUT", "GATE_L"} and set(P["R33"].pins.values()) == {"GATE_L", "GND_L"}
assert set(P["R32"].pins.values()) == {"+5V_L", "NARM"} and P["U21"].pins["6"] == "NARM"
assert P["U57"].pins["4"] == "GATE_FINAL" and P["U57"].pins["5"] == "+3V3"

TOL = 0.01
R12, R39, R31, R33, R32 = (val(r) for r in ("R12", "R39", "R31", "R33", "R32"))

# data-sheet numbers (see the docstring)
LVC_MIN = 1.65
U20_VCCI_OFF_MIN, U20_VCCI_ON_MAX = 2.35, 2.85
U20_VDD_OFF_MIN, U20_VDD_ON_MAX = 4.7, 5.9
U20_VINH_MIN, U20_VINH_MAX, U20_VINL_MIN = 1.6, 2.0, 0.8
U20_OUT_LOCKED_MAX = 2.1
U20_PD = 200e3
U27_OFF_MIN, U27_ON_MAX = 3.45, 4.65
U27_VIL_MIN, U27_VIH_MAX = 1.0, 2.4
U27_INP_PD, U27_INM_PU = 230e3, 200e3
OPTO_BANDS = ((2.7, 3.6), (4.5, 5.5))
OPTO_VOL, OPTO_IOH = 0.6, 100e-6
U20_VCCI_REC_MIN, U20_VDD_REC_MIN, U27_REC_MIN = 3.0, 6.0, 4.5     # recommended minimum supplies (TI's tables)
assert set(P["R13"].pins.values()) == {"ARM", "OPTO_A_A"} and P["U21"].pins["2"] == "OPTO_A_A"
ARM_LED_OFF_V = 1.0 + 250e-6 * val("R13")     # ARM below this cannot push 250 uA through R13 and U21's LED


def divider(top, bottom, extra_pd, fault=None):
    """lowest and highest ratio of a two-resistor divider with 1 % parts and a chip's own pull-down in parallel
    (taken from half its typical value to absent)"""
    if fault == "top short" or fault == "bottom open":
        lo_b = (extra_pd / 2) if fault == "bottom open" else bottom * (1 - TOL)
        lo = 1.0 if fault == "top short" else (extra_pd / 2) / (top * (1 + TOL) + extra_pd / 2)
        return lo, 1.0
    if fault in ("top open", "bottom short"):
        return 0.0, 0.0
    b_lo = 1 / (1 / (bottom * (1 - TOL)) + 2 / extra_pd)
    b_hi = bottom * (1 + TOL)
    return b_lo / (top * (1 + TOL) + b_lo), b_hi / (top * (1 - TOL) + b_hi)


def gate(v33, v12, v5l, request, armed, was_on=False, fault=None, strict=frozenset()):
    """returns (could GATE_OUT be high, must it be high, the node intervals)

    strict: a set that may hold "U20" and "U27"; see the docstring's stricter reading."""
    # U57, GATE_FINAL
    if v33 >= LVC_MIN:
        gf = (max(0.0, v33 - 0.15), v33) if request else (0.0, 0.1)
    else:
        gf = (0.0, v33)                                   # not specified: anything between its rails
    lo, hi = divider(R12, R39, U20_PD, {"R12 short": "top short", "R39 open": "bottom open", "R12 open": "top open",
                                        "R39 short": "bottom short"}.get(fault))
    gin = (gf[0] * lo, gf[1] * hi)
    # U20
    vcci_can, vcci_must = v33 >= U20_VCCI_OFF_MIN, v33 >= U20_VCCI_ON_MAX
    vdd_can, vdd_must = v12 >= U20_VDD_OFF_MIN, v12 >= U20_VDD_ON_MAX
    in_can = gin[1] >= (U20_VINL_MIN if was_on else U20_VINH_MIN)
    in_must = gin[0] >= U20_VINH_MAX
    if vcci_can and vdd_can and in_can:
        out = ((v12 - 0.05) if (vcci_must and vdd_must and in_must) else 0.0, v12)
    elif vcci_must and vdd_must:
        out = (0.0, 0.05)                                 # enabled and driven low
    else:
        out = (0.0, min(v12, U20_OUT_LOCKED_MAX))         # locked out or unpowered: TI's "below 2.1 V"
    if "U20" in strict and vdd_can and (v12 < U20_VDD_REC_MIN or (vcci_can and v33 < U20_VCCI_REC_MIN)):
        out = (0.0, v12)                                  # stricter reading: a side that may be out of lockout
                                                          # and is under its recommended minimum does anything
    lo, hi = divider(R31, R33, U27_INP_PD, {"R31 short": "top short", "R33 open": "bottom open",
                                            "R31 open": "top open", "R33 short": "bottom short"}.get(fault))
    gl = (out[0] * lo, out[1] * hi)
    # U21 and R32, NARM (U27's own pull-up on IN- adds a little from +12V_L)
    in_band = any(a <= v5l <= b for a, b in OPTO_BANDS)
    top = v5l + max(0.0, v12 - v5l) * R32 / (R32 + U27_INM_PU)
    if fault == "R32 open":
        narm = (0.0 if armed or not in_band else min(v12, 7.0), v12) if not (armed and in_band) else (0.0, OPTO_VOL)
    elif fault == "U21 output stuck low":
        narm = (0.0, 0.1)
    elif not in_band:
        narm = (0.0, top)                                 # between the specified bands: anything
    elif armed:
        narm = (0.0, OPTO_VOL)
    elif ARM_LED_OFF_V < v33 < LVC_MIN:
        narm = (0.0, top)                                 # ARM's own gate is unspecified: the LED may be lit
    else:
        narm = (v5l - OPTO_IOH * R32, top)
    # U27
    en_can, en_must = v12 >= U27_OFF_MIN, v12 >= U27_ON_MAX
    inp_can, inp_must = gl[1] >= U27_VIL_MIN, gl[0] >= U27_VIH_MAX
    inm_can_low, inm_must_low = narm[0] < U27_VIH_MAX, narm[1] < U27_VIL_MIN
    can = en_can and inp_can and inm_can_low
    must = en_must and inp_must and inm_must_low
    if "U27" in strict and en_can and v12 < U27_REC_MIN:
        can, must = True, False                           # stricter reading: under its recommended minimum
    return can, must, {"GATE_FINAL": gf, "GATE_IN": gin, "U20 out": out, "GATE_L": gl, "NARM": narm}


def frange(a, b, step):
    n = int(round((b - a) / step))
    return [round(a + i * step, 4) for i in range(n + 1)]


V33S = frange(0, 3.6, 0.05)
V12S = frange(0, 16.0, 0.1)
V5LS = frange(0, 5.5, 0.1)


def sweep(request, armed_values=(False, True), fault=None, was_on=False, v5l_tracks=False):
    """all supply points where the gate could be high; v5l_tracks limits +5V_L to what a 78L05 can give from v12"""
    hits, n = [], 0
    worst = {"GATE_IN": 0.0, "GATE_L": 0.0}
    for v33 in V33S:
        for v12 in V12S:
            for v5l in V5LS:
                if v5l > v12:
                    continue
                if v5l_tracks and not (max(0.0, v12 - 2.5) <= v5l or v5l >= 4.75):
                    continue
                for armed in armed_values:
                    n += 1
                    can, must, nodes = gate(v33, v12, v5l, request, armed, was_on, fault)
                    if not request:
                        worst["GATE_IN"] = max(worst["GATE_IN"], nodes["GATE_IN"][1])
                        worst["GATE_L"] = max(worst["GATE_L"], nodes["GATE_L"][1])
                    if can:
                        hits.append((v33, v12, v5l, armed))
    return hits, n, worst


def box(hits):
    if not hits:
        return "nowhere"
    f = lambda i: f"{min(h[i] for h in hits):.2f} to {max(h[i] for h in hits):.2f} V"
    return f"+3V3 {f(0)}, +12V_L {f(1)}, +5V_L {f(2)}"


if __name__ != "__main__":
    raise ImportError("report part skipped on import")          # gate_compare.py catches this and keeps the model

out = []
w = out.append
w("# The laser gate at every supply voltage (round 6)\n")
w(f"Dividers from `design.py`: R12/R39 = {R12 / 1e3:g}k/{R39 / 1e3:g}k, R31/R33 = {R31 / 1e3:g}k/{R33 / 1e3:g}k. "
  f"Grid: +3V3 0 to 3.6 V in 0.05 V steps, +12V_L 0 to 16 V in 0.1 V steps, +5V_L 0 V to the lower of 5.5 V and "
  f"+12V_L in 0.1 V steps, armed and not armed.\n")

fail = False
hits, n, worst = sweep(request=False)
fail |= bool(hits)
w("## 1. No request (GATE_FINAL low, or its gate below 1.65 V and so unknown)\n")
w(f"- Supply points checked: {n}. Points where GATE_OUT could be high: **{len(hits)}** ({box(hits)}).")
w(f"- Highest GATE_IN while the logic is unknown or low: {worst['GATE_IN']:.2f} V; U20 needs at least "
  f"{U20_VINH_MIN} V to turn on, and is locked out below {U20_VCCI_OFF_MIN} V of +3V3 in any case.")
w(f"- Highest GATE_L with U20 locked out or unpowered (TI's 2.1 V bound): {worst['GATE_L']:.2f} V; U27 may read "
  f"{U27_VIL_MIN} V or more as high. Margin {U27_VIL_MIN - worst['GATE_L']:.2f} V.\n")

hits_was, n_was, _ = sweep(request=False, was_on=True)
fail |= bool(hits_was)
w(f"- The same sweep with U20's input judged against its falling threshold (0.8 V, a gate that was on a moment "
  f"before): **{len(hits_was)}** of {n_was}.\n")

w("## 2. A real request, armed: where the gate is promised, and where it may or may not come\n")
must_pts, maybe_pts = [], []
for v33 in V33S:
    for v12 in V12S:
        v5l = 5.0 if v12 >= 7.0 else None
        if v5l is None:
            continue
        can, must, _ = gate(v33, v12, v5l, True, True)
        (must_pts if must else maybe_pts if can else []).append((v33, v12, v5l, True))
w(f"- With +5V_L in regulation (+12V_L at 7 V or more): promised for {box(must_pts)}.")
w(f"- Possible but not promised (a real request may be missing or chopped, never extra): {box(maybe_pts)}.\n")

w("## 3. GATE_FINAL high but not armed (cannot happen through U13; this is the second channel's own reach)\n")
hits3 = [h for h in sweep(request=True, armed_values=(False,))[0]]
reg = [h for h in hits3 if h[2] >= 4.5]
w(f"- With +5V_L at 4.5 V or more: {len(reg)} points where U27 could pass the gate (NARM is high, U27 blocks).")
low = [h for h in hits3 if h[2] < 4.5]
w(f"- With +5V_L below 4.5 V and +12V_L present: U27 could pass it ({box(low)}). U21's output is not specified "
  f"between 3.6 and 4.5 V, and under about 2.4 V NARM is no longer a high for U27. So the arm line stops "
  f"blocking U27 whenever +5V_L is missing or low while +12V_L is still up.\n")

w("## 4. One part failed, no request: could the gate come on?\n")
w("| Fault | Gate possible with no request | Where | Shows up in normal use? |")
w("|---|---|---|---|")
SHOWS = {
    "R12 short": "no (the gate still works)",
    "R39 open": "no (the gate still works)",
    "R12 open": "yes (no gate at all)",
    "R39 short": "yes (no gate at all)",
    "R31 short": "no (the gate still works)",
    "R33 open": "no (the gate still works)",
    "R31 open": "yes (no gate at all)",
    "R33 short": "yes (no gate at all)",
    "R32 open": "no (armed, U21 still pulls NARM low; not armed, U27's own pull-up lifts it)",
    "U21 output stuck low": "no (U27 always sees armed; only U20 holds the gate off)",
}
for f in SHOWS:
    h, _, _ = sweep(request=False, fault=f)
    w(f"| {f} | {'**yes**' if h else 'no'} | {box(h)} | {SHOWS[f]} |")
w("")
w("U20's pins 7 and 8 bridged (output to +12V_L) is not a row here. It is not a level question: U20's own output "
  "stage then loads PS2, and what +12V_L settles at depends on PS2's short-circuit current and on U20's pull-down "
  "above TI's one test point (2.1 V at 200 mA). Neither is in a data sheet. If +12V_L stays under 3.45 V, U27 is "
  "locked out and the gate is off; a meter from U20 pin 7 to TP40 finds the bridge before power.\n")
w("Rows that say yes for R31 short and R33 open rest on TI's 2.1 V figure, which is measured with 200 mA pushed "
  "into the output. Nothing on this board pushes current into U20's output, so the real level is near 0 V; the "
  "divider is what makes that true on paper, and those two faults take the paper margin away without changing "
  "what a meter would read.\n")

text = "\n".join(out)
print(text)
if "--md" in sys.argv:
    pathlib.Path(sys.argv[sys.argv.index("--md") + 1]).write_text(text + "\n")
sys.exit(1 if fail else 0)
