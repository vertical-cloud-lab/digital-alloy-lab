#!/usr/bin/env python3
"""Heat-side second checks for the Dec 26 audit (issue 663). Nothing is imported from the repo.

Inputs read off PR 294 499a3a4: cad/ft_model.py (T3 sizes), analysis/out/fea/thermal_t3.md (the FE's steady loads,
used here only as the two loss conductances), parts.csv H1 (cartridges), control/io-list.csv T-05, T-06.
"""
import math

RHO, CP, ALPHA = 2700.0, 896.0, 23.6e-6          # 6061

# ------------------------------------------------------------------------------------------------ heat capacities
plate = (112.0 * 51.0 * 30.0 - 4 * math.pi * 3.05 ** 2 * 21.0) * 1e-9 * RHO * CP      # platen 24 + substrate 6
block = (136.0 * 91.0 * 40.0 - 112.2 * 51.2 * 40.0 - 5.0 * 57.0 * 40.0) * 1e-9 * RHO * CP
print(f"plate stack {plate:.0f} J/K (repo 404), block {block:.0f} J/K (repo 616)")

# ------------------------------------------------------------------------------------------------ 1. runaways
G_PB = 2.0                    # W/K plate to block (FE; my ideal 0.1 mm argon gap over the plate's sides gives 2.4)
T_AIR = 39.0
G_PA = 31.3 / (200.0 - T_AIR)                 # plate's loss at 200 C, as drawn
G_BA = 77.2 / (200.0 - T_AIR)                 # block's loss at 200 C, as drawn


def run(p_plate, p_block, trip_on, trip_C=240.0, t_end=4 * 3600.0, dt=0.5):
    """Start at 200/200 C; p_* are fixed heater powers (a shorted SSR = 200 W, a healthy loop above set point = 0).
    trip_on: 'plate', 'block' or None. Returns (time of trip, plate, block at the trip, peak block after it)."""
    tp = tb = 200.0
    t = 0.0
    tripped = None
    peak = (tp, tb)
    while t < t_end:
        qpb = G_PB * (tp - tb)
        pp, pb = (0.0, 0.0) if tripped else (p_plate, p_block)
        tp += (pp - qpb - G_PA * (tp - T_AIR)) * dt / plate
        tb += (pb + qpb - G_BA * (tb - T_AIR)) * dt / block
        t += dt
        peak = (max(peak[0], tp), max(peak[1], tb))
        if not tripped and trip_on and (tp if trip_on == "plate" else tb) >= trip_C:
            tripped = (t, tp, tb)
    return tripped, peak


print("\n1. What the one hardware limit (CN708 at 240 C, its thermocouple TC-L in the plate) catches")
for label, pp, pb in (("plate SSR shorted (200 W), block loop healthy", 200.0, 0.0),
                      ("block SSR shorted (200 W), plate loop healthy", 0.0, 200.0),
                      ("both shorted (400 W)", 200.0, 200.0)):
    trip, peak = run(pp, pb, "plate")
    print(f"  {label}: trips after {trip[0] / 60:.1f} min with the plate at {trip[1]:.0f} and the block at {trip[2]:.0f} C; "
          f"peaks {peak[0]:.0f} / {peak[1]:.0f} C")
trip, peak = run(200.0, 0.0, None)
print(f"  the plate's PID thermocouple reads low (pulled out) and the limit's thermocouple shares its hole and comes out "
      f"with it: no trip; the bed settles at plate {peak[0]:.0f} C, block {peak[1]:.0f} C")
print("  (software still has the block's own thermocouple, 225 C, if the Pi is alive.)")
print("  So the limit does its job only while its thermocouple stays in the plate, apart from the PID's.")

# ------------------------------------------------------------------------------------------------ 2. cartridges
d_c, l_c, p_c, hole = 6.0e-3, 20e-3, 50.0, 6.1e-3
area = math.pi * d_c * l_c
k_ar = 0.026                  # argon at ~300 C
gap = (hole - d_c) / 2
print(f"\n2. Cartridge Ø6 x 20, 50 W in a Ø6.1 hole: {p_c / area / 1e4:.1f} W/cm2; across a concentric {gap * 1e6:.0f} um argon gap "
      f"{p_c / area * gap / k_ar:.0f} K at full power (less where it touches), "
      f"{0.39 * p_c / area * gap / k_ar:.0f} K at the block's 39 % holding duty")

# ------------------------------------------------------------------------------------------------ 3. box temperature
print("\n3. Box wall and gas temperature on the T3 bed with the laser's light counted (room 25 C)")
A_BOX = 2 * (0.406 * 0.305 + 0.406 * 0.203 + 0.305 * 0.203)
E_LAYER = 8321.0              # J delivered a layer (255 W hatch, 33 s)
BASE = 56.9                   # W into the box air from the heaters alone, as drawn (FE)
print(f"   outside area {A_BOX:.3f} m2; the repo's lumped box uses h = 20 W/m2K with the fan (hA 10.7) and 6 in still air (3.2)")
print(f"   {'layer time':<34}{'laser avg W':>12}{'load W':>12}" + "".join(f"{f'h={h}':>10}" for h in (20, 12, 6)))
for label, period in (("46.0 s, no dwell, bought stage", 46.0), ("54 s, +10 K rule", 54.1), ("108 s, +10 K rule", 108.3)):
    avg = E_LAYER / period
    for a in (0.3, 0.6):
        load = BASE + (1 - a) * avg             # the absorbed part displaces heater power; the reflected part is extra
        cells = "".join(f"{25 + load / (h * A_BOX):>9.0f}C" for h in (20, 12, 6))
        print(f"   {label + f', A {a}':<34}{avg:>12.0f}{load:>12.0f}{cells}")
print("   the stage is rated 0-50 C (Zaber) and ftctl holds layers above 45 C box air: with the fan as the repo assumes")
print("   (h 20 on every face) a no-dwell build stays under it; at h 12 it does not. One thermocouple settles it.")

# ------------------------------------------------------------------------------------------------ 4. growth at the blade
print("\n4. Growth between cold setting and 200 C")
print(f"   block top rises {40.0 * ALPHA * 175 * 1000:.0f} um (40 mm of 6061, +175 K): the lips' 1.0 mm gap and a cord set "
      "tangent cold both close by that")
print(f"   plate in its bore: the 0.2 mm of clearance along 112 mm closes when the plate is {0.2 / (112.0 * ALPHA):.0f} K hotter "
      f"than the block; at +59 K (no dwell, A 0.6, the FE) {(0.2 - 112.0 * ALPHA * 59) / 2 * 1000:.0f} um a side is left")

# ------------------------------------------------------------------------------------------------ 5. the cord's squeeze
print("\n5. A Ø3 silicone cord squeezed by the block's growth (Lindley's O-ring compression: F' = 1.25 D E (x/D)^1.5)")
D_CORD, SQUEEZE, LENGTH = 3.0, 0.165, 57.0
for shore, e_mpa in (("50A", 2.5), ("70A", 5.5)):
    f_mm = 1.25 * D_CORD * e_mpa * (SQUEEZE / D_CORD) ** 1.5
    n = f_mm * LENGTH
    print(f"   {shore} (E about {e_mpa} MPa): {f_mm:.2f} N/mm, {n:.0f} N over the T3's 57 mm; drag {0.3 * n:.0f}-{1.0 * n:.0f} N "
          "at friction 0.3-1.0")
print("   against a stage thrust capped near 10 N (PR 500's install note) or 0.6 of the run current (PR 510's config)")
