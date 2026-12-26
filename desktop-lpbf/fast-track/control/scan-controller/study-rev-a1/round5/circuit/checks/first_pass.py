#!/usr/bin/env python3
"""Round 5 circuit review: first-pass arithmetic on round 4's circuit, written before reading any earlier review.

Every number is CALCULATED from the values in round4/design.py, PR 506's wiring list and data-sheet figures that are
named beside each constant. Nothing here is measured. Run: python3 first_pass.py  (prints a table, writes
out/first_pass.json).
"""
import json
import math
import pathlib

out = {}


def row(key, value, unit, how):
    out[key] = {"value": round(value, 4) if isinstance(value, float) else value, "unit": unit, "how": how}
    v = f"{value:.4g}" if isinstance(value, float) else str(value)
    print(f"{key:44s} {v:>10s} {unit:6s} {how}")


# ---------------------------------------------------------------- 1. a reversed J1 in the machine (finding K1)
AWG20_OHM_PER_M = 0.0333          # copper, 20 AWG (0.52 mm2), 20 C
FEED_M = 1.41                     # PR 506 out/field-cables.csv: scan_24v, 5 x 20 AWG, need 1411 mm (stock 2 m;
                                  # the 8.1 in that table is the cable's outer diameter in mm, not a length)
R_FEED = AWG20_OHM_PER_M * FEED_M
R_R37 = 0.05                      # an 0805 0 ohm jumper's maximum resistance (typical data-sheet limit)
R_PE = 0.02                       # box stud -> PE bar -> X1:9 -> X2:8: assumed, short 14-18 AWG
SUPPLY_A = 10.0                   # G1 = Mean Well SDR-240-24: 10 A rated; it can give about 150 % for seconds
row("feed resistance, one core (1.41 m, 20 AWG)", R_FEED, "ohm", "33.3 mohm/m x 1.41 m")
i_prosp = 24.0 / (R_FEED + R_R37 + R_PE)
row("reversed J1: prospective current via R37", i_prosp, "A", "24 V / (feed + R37 + PE); no fuse in this loop")
i_fault = min(i_prosp, 1.5 * SUPPLY_A)
row("reversed J1: current the supply can give", i_fault, "A", "limited by the SDR-240-24 (10 A, about 150 % peak)")
row("reversed J1: power in R37 (0805 jumper)", i_fault ** 2 * R_R37, "W", "I^2 x 50 mohm; an 0805 is rated 0.125 W")
R_USB_GND = 0.25                  # 1 m of 28 AWG ground (0.21 ohm/m) plus two micro-USB / USB-A contacts
row("then via the USB ground to the Pi: current", min(24.0 / (R_FEED + R_USB_GND), 1.5 * SUPPLY_A), "A",
    "24 V / (feed + USB ground); micro-USB contacts are rated 1.8 A")
row("ground shift across the USB cable", min(24.0 / (R_FEED + R_USB_GND), 1.5 * SUPPLY_A) * R_USB_GND, "V",
    "I x USB ground resistance: D+/D- see this as a negative voltage")
row("short at the J1 plug: prospective current", 24.0 / (2 * R_FEED), "A", "24 V / two cores; only the 10 A supply limits it")

# ---------------------------------------------------------------- 2. the Pico on the permit inputs (finding K2)
R_PULL = 10e3                     # R51, R52, R54
VOL_PICO = 0.1                    # RP2350 pad low at 0.33 mA (far under its 0.5 V at 4 mA)
row("IN1/IN2 with the Pico pin driven low", VOL_PICO, "V", "pad output low against a 10 k pull-up: reads as 'opto lit'")
row("current the Pico must sink to do it", 3.3 / R_PULL * 1e3, "mA", "3.3 V / 10 k; the pad's weakest setting is 2 mA")
row("with 10 k in series (an earlier proposal)", 3.3 * 10e3 / (10e3 + R_PULL), "V", "divider 10 k / 10 k: neither high nor low")
row("with 100 k in series", 3.3 * 100e3 / (100e3 + R_PULL), "V", "divider 100 k / 10 k: stays high (VIH 2.0 V)")

# ---------------------------------------------------------------- 3. STATUS fail-safe bias (U38, R20-R22)
def bias(v, r_term, r_bias):
    return v * r_term / (2 * r_bias + r_term)
row("fail-safe bias, nominal", bias(3.3, 120, 680) * 1e3, "mV", "3.3 x 120 / 1480")
row("fail-safe bias, worst case", bias(3.3 * 0.98, 120 * 0.99, 680 * 1.01) * 1e3, "mV",
    "AMS1117 -2 %, resistors 1 %; the receiver needs +200 mV")

# ---------------------------------------------------------------- 4. the gate output into a short or 50 ohm (R34)
for name, rl in (("short", 0.0), ("50 ohm input", 50.0), ("6 mA input (2 k)", 2000.0)):
    i = 12.0 / (100.0 + rl)
    row(f"R34 dissipation, gate high into {name}", i * i * 100.0, "W", f"12 V source, 100 ohm 0603 (0.1 W), load {rl:g} ohm; I = {i*1e3:.0f} mA")

# ---------------------------------------------------------------- 5. the 0-10 V output
row("full scale, no load", 2.5 * (1 + 30.1 / 10.0), "V", "2.5 V x (1 + 30.1k/10k)")
for rin in (10e3, 5e3):
    row(f"gain error into {rin/1e3:g} k (R29 49.9 ohm)", -49.9 / (49.9 + rin) * 100, "%", "series resistor against the laser's input")

# ---------------------------------------------------------------- 6. field inputs
VF_GREEN, VF_OPTO = 3.0, 1.2
for v in (19.2, 24.0, 28.8):
    i = (v - VF_GREEN - VF_OPTO) / 4.7e3
    row(f"IN1-IN3 LED current at {v:g} V", i * 1e3, "mA", f"(V - 3.0 - 1.2) / 4.7 k; R dissipates {i*i*4700*1e3:.0f} mW (1206: 250 mW)")
i24 = (24.0 - 1.3) / 470.0
row("IN4 with 24 V on it: LED current", i24 * 1e3, "mA", "(24 - 1.3) / 470; the EL357N's LED is rated 50 mA")
row("IN4 with 24 V on it: R44 dissipation", i24 * i24 * 470.0, "W", "a 1206 is rated 0.25 W")
row("IN4 at 3.3 V", (3.3 - 0.2 - 1.2) / 470 * 1e3, "mA", "from a Pico pin")

# ---------------------------------------------------------------- 7. laser-side rail budget (data-sheet typ / max)
i5_typ = 2 * 9 + 2 * 5 + 4 + 0.25 + 0.9      # 6N137 ICCL x2, R31/R32 pulled low, U23 side 2, DAC+REF, D8
i5_max = 2 * 13 + 2 * 5.3 + 6 + 0.4 + 1.2
for name, i5, v12 in (("typ", i5_typ, 12.3), ("max", i5_max, 13.2)):
    p = (v12 - 5.0) * i5 * 1e-3 + v12 * (0.004 if name == "typ" else 0.006)
    row(f"U22 (78L05) dissipation, armed and gating, {name}", p, "W", f"({v12} - 5) x {i5:.0f} mA + quiescent")
row("PS2 load, armed and gating, typ", i5_typ + 4 + 1.0 + 1.2 + 2.0 + 6.0, "mA",
    "+5V_L load + 78L05 + OPA197 + R35 + D9 + the laser's 6 mA: of 83 mA")

# ---------------------------------------------------------------- 8. head-side rail budget
i33h = 4 * (2.2 / 120.0 * 1e3) + 4 * 1.0 + 8 + 2 + 3.3 / 1480 * 1e3 + 0.4
row("+3V3_H load with the head plugged in", i33h, "mA", "4 drivers into 120 ohm at 2.2 V + ICC + isolators + bias + LED")
row("U30 (AMS1117) dissipation", (5.2 - 3.3) * i33h * 1e-3, "W", "(5.2 - 3.3) x load")
row("PS1 load", i33h + 5 + 5.2, "mA", "+3V3_H + AMS1117 quiescent + R18: of 200 mA")

# ---------------------------------------------------------------- 9. buck
ron = 31.6
fsw = 5.0 * 2500 / ron
row("buck switching frequency", fsw, "kHz", "LM5164: VOUT x 2500 / RON(k)")
dil = (24 - 5) * (5 / 24) / (33e-6 * fsw * 1e3)
row("inductor ripple at 24 V", dil, "A p-p", "(VIN - VOUT) x D / (L x F)")
row("UVLO on / off", 1.5 * 113.7 / 13.7, "V", "1.5 V x (100k + 13.7k) / 13.7k; off at 1.4 V -> %.1f V" % (1.4 * 113.7 / 13.7))

pathlib.Path(__file__).with_name("out").mkdir(exist_ok=True)
pathlib.Path(__file__).with_name("out").joinpath("first_pass.json").write_text(json.dumps(out, indent=1))
