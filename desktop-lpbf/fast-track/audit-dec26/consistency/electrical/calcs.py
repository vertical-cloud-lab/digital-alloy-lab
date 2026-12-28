#!/usr/bin/env python3
"""Audit check B3: the small calculations the electrical findings cite. Writes out/calcs.txt.

Every input is a number a repo file or a maker's sheet states; the place is in the comment beside it.
"""
import os

out = []

# E-01: energy on a stationary spot before the beam stops
P = 400.0                                   # W, day0/lso-numbers.md
for t, lab in ((0.020, "the LSO sheet's row"),
               (0.515, "relay 15 ms + laser 500 ms: install/safety-pl.md, PR 500"),
               (1.015, "one loop failed: 15 ms + 1,000 ms: io-list L-02")):
    out.append(f"stop time {t * 1000:.0f} ms ({lab}): {P * t:.0f} J at {P:.0f} W")

# E-03: the head's +-15 V over three 20 AWG cores a rail
R20 = 33.31e-3                              # ohm/m, 20 AWG copper at 20 C
L = 2.53                                    # m, wiring/out/field-cables.csv pm15 need (PR 506)
I = 6.0                                     # A a rail, SCANLAB hurrySCAN 20/25/30
r_rail = R20 * L / 3
out.append(f"+-15 V cable, 3 x 20 AWG a rail, {L} m: {r_rail * 1000:.0f} mohm a rail one way; at {I:.0f} A out and "
           f"back {2 * r_rail * I:.2f} V drop; {I / 3:.1f} A a core")
out.append(f"HDR-150-15 headroom over the head's {I:.0f} A peak: {(9.5 - I) / 9.5 * 100:.0f} % at 9.5 A, "
           f"{(8.55 - I) / 8.55 * 100:.0f} % at 8.55 A (115 VAC)")

# E-04: the supply's trim range against the head's limit
out.append(f"HDR-150-15 at the top of its 13.5-18 V trim: {18 - 16.5:.1f} V over the head's 16.5 V a rail "
           f"({2 * 18:.0f} V rail to rail against {2 * 16.5:.0f} V)")

# E-08: heartbeat edges inside the board's shortest window, and 24 V on the 5 V-max input
WIN = 162.0                                 # ms, control/xy2-100/host-beat/main.py (PR 556)
for hz in (10, 20, 50):
    per = 1000.0 / hz
    fit = int((WIN - 1e-9) // per)          # whole periods inside the window
    out.append(f"heartbeat {hz} Hz: an edge every {per:.0f} ms; missed edges in a row the {WIN:.0f} ms window "
               f"survives: {max(fit - 1, 0)}")
V, VF, R = 24.0, 1.2, 470.0                 # R44 470 ohm 1206 into the EL357N's LED (round 6 design.py)
i = (V - VF) / R
out.append(f"J4 IN4 with 24 V on it: {i * 1000:.0f} mA and {i * i * R:.2f} W in a 1206 resistor (0.25 W class); "
           f"at 3.3 V {(3.3 - VF) / R * 1000:.1f} mA; at 5 V {(5 - VF) / R * 1000:.1f} mA")

# E-02: the laser's branch
out.append(f"laser branch: 125 % of the label's 10 A = {10 * 1.25:.1f} A, so a 15 A two-pole breaker carries it")

# E-09: the heater bus
out.append(f"T3 bed: 8 x 50 W at 24 V = {8 * 50 / 24:.1f} A; one zone {4 * 50 / 24:.1f} A; HRP-600-24 limit "
           f"105-135 % of 27 A = {27 * 1.05:.1f}-{27 * 1.35:.1f} A")

# consistent item: the 48 V supply with the as-bought stages (PR 510 io-list M-20)
out.append(f"48 V supply (3.75 A): CL42T under 2.5 A + X-LSM150A 0.35 A = {2.5 + 0.35:.2f} A, "
           f"{100 * (2.5 + 0.35) / 3.75:.0f} % of the supply")

# E-14: the chiller and its booster pump on circuit C (120 V, 20 A; 16 A continuous)
BOOSTER_A = 5.0                               # Marathon 4725, 1/4 hp 115 V (shop/jan4-changes/cooling.csv A37)
for name, amps in (("CW-6000DH or DI, 10.1 A (TEYU's page, read 2026-12-28)", 10.1),
                   ("CW-5300DH, 10.2 A (cooling/series.md)", 10.2),
                   ("CW-6000DN, 16.3 A (budget-35k/README.md)", 16.3),
                   ("CW-6000DN, 17.4 A (TEYU's page; control/power-budget.csv)", 17.4)):
    tot = amps + BOOSTER_A
    out.append(f"circuit C with the booster: {name} + {BOOSTER_A:.1f} A = {tot:.1f} A; "
               f"{'under' if tot <= 16 else 'over'} 16 A continuous, {'under' if tot <= 20 else 'over'} the 20 A breaker")
out.append(f"circuit B without the PC row: 15.2 - 3.3 = {15.2 - 3.3:.1f} A of 16 A; spare {16 - (15.2 - 3.3):.1f} A")

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, "out"), exist_ok=True)
with open(os.path.join(here, "out", "calcs.txt"), "w") as fh:
    fh.write("\n".join(out) + "\n")
print("\n".join(out))
