#!/usr/bin/env python3
"""How long the laser side spends where the gate optocouplers are unspecified, in the machine's own power cycles.

Fresh review 2 of 2 (issue 551). This is my own bound on the earlier reviews' open question B1 (ROUNDS.md No. 13):
Lite-On specifies the 6N137S-TA1-L at 2.7 to 3.6 V and at 4.5 to 5.5 V only, and U27 (on +12V_L) is out of its
lockout while U20 and U21 (on +5V_L) pass through the rest. It does NOT say what the optocoupler does there; nothing
on paper can. It says how long the question is open in each power-up and power-down, which bounds the pulse a
conducting dark output could make.

A time-stepped model, *simulated*, with these parts:
  +5V          the buck's soft start (LM5164: 1.75 / 3 / 4.75 ms, data sheet), or its fall when the 24 V goes
  PS2          an unregulated module: +12V_L follows +5V times its ratio, through an output resistance (estimate)
  U22          78L05: +5V_L = +12V_L - dropout (1.7 V UMW typical, 2.0 V ST typical) until it regulates at 5 V
  capacitors   read from design.py (the rails' totals)
  loads        limits_and_timing.py's figures
  U27          lockout rising 3.7 / 4.2 / 4.65 V, falling 3.45 / 3.9 / 4.35 V (data sheet)

Run:  python3 laser_side_gaps.py      (writes out/laser_side_gaps.md and .json)
"""
import itertools
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
src = (HERE.parents[2] / "round4" / "design.py").read_text()
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def caps_on(net):
    """Sum of the fitted capacitors between `net` and GND_L in design.py, in farads."""
    total, names = 0.0, []
    for m in re.finditer(r'C\("(C\d+)",\s*"([^"]+)",\s*"([^"]+)",\s*"([^"]+)"([^\n]*)', src):
        ref, val, a, b, rest = m.groups()
        if "dnp=True" in rest or {a, b} != {net, "GND_L"}:
            continue
        t = val.split()[0]
        for suf, mult in (("pF", 1e-12), ("nF", 1e-9), ("uF", 1e-6)):
            if t.endswith(suf):
                total += float(t[: -len(suf)]) * mult
                names.append(ref)
    return total, names


C12, n12 = caps_on("+12V_L")
C5, n5 = caps_on("+5V_L")
assert 10e-6 < C12 < 20e-6 and 10e-6 < C5 < 20e-6, (C12, C5)

GAP_LOW_TOP, GAP_UP = 2.7, (3.6, 4.5)
ARM_RATIO = 0.958                      # ARM_L / +5V_L when armed (u27_race.py)
DT = 1e-6


def run(direction, t_ss, vdo, von, voff, i12, i5, vinh, vinl):
    """Return seconds spent in each band while U27 is out of lockout, for one ramp."""
    v12_final = 12.22
    v12 = 0.0 if direction == "up" else v12_final
    v5 = 0.0 if direction == "up" else 5.0
    alive = direction == "down"
    in_high = direction == "down"       # IN+ already reads high when armed and settled
    t = 0.0
    t_low = t_low_eff = t_up = 0.0
    while t < 0.05:
        if direction == "up":
            v12 = min(v12_final, v12_final * t / t_ss)          # PS2 follows the buck's soft start
            v5_target = min(5.0, max(0.0, v12 - vdo))
            v5 = max(v5, v5_target) if v5_target > v5 else v5   # the regulator only sources
        else:
            v12 = max(0.0, v12 - i12 / C12 * DT) if t > 0 else v12
            v5_own = max(0.0, v5 - i5 / C5 * DT)               # its own capacitors into its own load
            v5 = min(v5_own, 5.0) if v5_own > v12 - vdo else max(0.0, min(5.0, v12 - vdo))
        if not alive and v12 >= von:
            alive = True
        if alive and direction == "down" and v12 < voff:
            alive = False
        arm_l = ARM_RATIO * v5
        if not in_high and arm_l >= vinh:
            in_high = True
        if in_high and arm_l < vinl:
            in_high = False
        if alive:
            if v5 < GAP_LOW_TOP:
                t_low += DT
                if in_high:
                    t_low_eff += DT
            elif GAP_UP[0] < v5 < GAP_UP[1]:
                t_up += DT
        t += DT
        if direction == "up" and v5 >= 5.0:
            break
        if direction == "down" and not alive:
            break
    return t_low, t_low_eff, t_up


results = []
for direction in ("up", "down"):
    for t_ss, vdo, (von, voff), (i12, i5), (vinh, vinl) in itertools.product(
            (1.75e-3, 3e-3, 4.75e-3), (1.7, 2.0), ((3.7, 3.45), (4.2, 3.9), (4.65, 4.35)),
            ((0.0381, 0.0279), (0.0543, 0.0400)), ((1.6, 1.0), (2.2, 1.2), (2.4, 1.2))):
        if direction == "down" and t_ss != 3e-3:
            continue                                            # the soft start plays no part on the way down
        lo, lo_eff, up = run(direction, t_ss, vdo, von, voff, i12, i5, vinh, vinl)
        results.append(dict(direction=direction, soft_start_ms=t_ss * 1e3, dropout_v=vdo, uvlo_on=von, uvlo_off=voff,
                            i12_ma=i12 * 1e3, i5_ma=i5 * 1e3, vinh=vinh, vinl=vinl, lower_ms=lo * 1e3,
                            lower_effective_ms=lo_eff * 1e3, upper_ms=up * 1e3))


def span(direction, key):
    v = [r[key] for r in results if r["direction"] == direction]
    return min(v), max(v)


summary = {d: {k: span(d, k) for k in ("lower_ms", "lower_effective_ms", "upper_ms")} for d in ("up", "down")}
md = ["# Time in the optocouplers' unspecified supply bands, per power cycle (bound on B1)", "",
      "Written by `checks/laser_side_gaps.py`. *Simulated* with a time-stepped model; PS2's start-up and output "
      "resistance are *estimates*, so read these as orders of magnitude.", "",
      f"Capacitors read from `design.py`: +12V_L {C12 * 1e6:.1f} uF ({', '.join(n12)}), +5V_L {C5 * 1e6:.1f} uF "
      f"({', '.join(n5)}).", "",
      "| Direction | Band of +5V_L, with U27 out of lockout | Shortest | Longest |", "|---|---|---|---|"]
names = dict(lower_ms="below 2.7 V", lower_effective_ms="below 2.7 V and IN+ reading high (the part that can gate)",
             upper_ms="3.6 to 4.5 V")
for d in ("up", "down"):
    for k in ("lower_ms", "lower_effective_ms", "upper_ms"):
        a, b = summary[d][k]
        md.append(f"| power-{d} | {names[k]} | {a:.2f} ms | {b:.2f} ms |")
md += ["", f"{len(results)} corners: soft start 1.75 / 3 / 4.75 ms, dropout 1.7 / 2.0 V, U27's lockout at its three "
       "data sheet values, loads at typical and maximum, IN+ thresholds 1.6 / 2.2 / 2.4 V rising and 1.0 / 1.2 V "
       "falling.", "",
       "What it means: in a normal power cycle the open question lasts well under a millisecond per band on the "
       "way up and about a millisecond or less on the way down. A dark output that conducted there would make one "
       "gate pulse of that length, at 4 to 6.5 V on the way up (with the DAC at zero) and at up to +12V_L on the "
       "way down (with the last set point still on the output). A supply that stalls in a band is a different "
       "case; the earlier reviews' model covers it (up to 12.4 V for 4.8 ms with +5V_L lost alone)."]
(OUT / "laser_side_gaps.md").write_text("\n".join(md) + "\n")
(OUT / "laser_side_gaps.json").write_text(json.dumps(dict(C12_uF=C12 * 1e6, C5_uF=C5 * 1e6, summary=summary,
                                                          corners=results), indent=1))
print(f"C12 {C12 * 1e6:.1f} uF {n12}; C5 {C5 * 1e6:.1f} uF {n5}")
for d in ("up", "down"):
    for k in ("lower_ms", "lower_effective_ms", "upper_ms"):
        print(d, k, "%.3f to %.3f ms" % summary[d][k])
