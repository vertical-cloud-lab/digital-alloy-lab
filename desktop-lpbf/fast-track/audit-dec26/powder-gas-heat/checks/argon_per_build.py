#!/usr/bin/env python3
"""Argon per build, counted from first principles, against FT-1's one cylinder.

Written for the Dec 26 audit (issue 663). It imports nothing from the repo. Inputs are dimensions read off
the design (PR 294 499a3a4 cad/ft_model.py; PR 562 85ab455 build-modules/README.md for the tall module's
blanks), a maker's number (Zaber's X-LSM150A page: 26 mm/s), or assumptions stated here.

What the repo's counts leave out, and this one adds:
  - the heat-up, which the supervisor runs at the main flow (PR 510 bda5bdc supervisor.py startup():
    ARGON stays on from the purge through HEAT);
  - a cylinder's usable contents (the regulator needs inlet pressure in hand), not its nameplate;
  - the supervisor's default, which keeps the main flow on through every recoat
    (config.py argon_low_between_scans = False).
"""
import math

# ---------------------------------------------------------------- gas and cylinder
P_ROOM_KPA = 85.6            # Provo, 1,387 m, ICAO standard atmosphere
P_STD, T_STD = 101.325, 294.26          # 1 atm, 70 F: what cylinder contents are quoted in
T_BOX_K = 298.15
Q_LOW = 5.0                  # L/min in the box, ftctl Gas.idle_flow_Lpm (the repo's counts use 2)


def std_factor(p_box_mbar):
    return (P_ROOM_KPA + p_box_mbar / 10.0) / P_STD * T_STD / T_BOX_K


# a size-300 cylinder: 336 scf (9.51 std m3) at 2,640 psig. Usable down to about 200 psig at the regulator inlet;
# argon's compressibility is about 0.95 at 183 bar and 1.0 at 15 bar.
CYL_NAMEPLATE = 336 * 0.0283168
RESIDUAL = (200 + 12.4) / ((2640 + 12.4) / 0.95)
CYL_USABLE = CYL_NAMEPLATE * (1 - RESIDUAL)
SOP_MARGIN = 1.30            # PR 505 59cf1d8 06a-operating-sop.md step 6: the build's need "plus 30 %"

PURGE_STD_M3 = (0.25, 0.75)  # 20 L/min to 1000 ppm: 5.3 volume changes of 23.6 L, times 2-5 for dead space
HEAT_MIN = (15.0, 30.0)      # to 199 C (15 min by the repo's FE), then the 60 s soak, homing hot and arming by hand
COOL_H = 0.8                 # to 60 C on the low flow


def stroke_s(dist, vmax, acc=1000.0):
    d_acc = vmax ** 2 / acc
    return 2 * (dist / acc) ** 0.5 if d_acc >= dist else dist / vmax + vmax / acc


def scan_s(n, length, width, hatch=0.10, v_hatch=1250.0, v_contour=800.0, overhead=None):
    """Laser-on seconds a layer for n rectangles, plus jumps and delays (4 % of the laser time, 0.3 s at least)."""
    t = n * length * width / hatch / v_hatch + n * 2 * (length + width) / v_contour
    return t, t + (overhead if overhead is not None else max(0.3, 0.04 * t))


# name, bed flow L/min, box mbar, layers, scan (laser, total), recoat stroke mm
T3_STROKE, D40_STROKE = 140.5, 99.0     # between the parks (README FT-1T3; the Ø40's from PR 562's 7.6 s at 26 mm/s)
BUILDS = [
    ("shallow Ø40, coupons, 15 mm (500 layers)", 27.0, 8.0, 500, (1.0, 1.0), D40_STROKE * 0.8),
    ("tall Ø40, three vertical bars, 107 mm", 27.0, 8.0, 3567, scan_s(3, 13.0, 8.0), D40_STROKE),
    ("T3, one flat bar, 11 mm", 86.0, 15.0, 367, scan_s(1, 104.0, 13.0), T3_STROKE),
    ("T3, three flat bars, 11 mm", 86.0, 15.0, 367, scan_s(3, 104.0, 13.0), T3_STROKE),
]
V_RECOAT = 26.0              # mm/s, the bought X-LSM150A, both ways
PISTON_S = 0.5

print(f"size-300 cylinder: {CYL_NAMEPLATE:.2f} std m3 nameplate, {CYL_USABLE:.2f} usable "
      f"(to {RESIDUAL:.0%} left at 200 psig)")
print(f"one cylinder lasts {CYL_USABLE * 1000 / (86 * std_factor(15)):.0f} min at 86 L/min in the box "
      f"({86 * std_factor(15):.1f} std L/min) and {CYL_USABLE * 1000 / (27 * std_factor(8)) / 60:.1f} h at 27 L/min")
print()
hdr = (f"{'build':<42}{'layer s':>8}{'h':>6} | {'main flow throughout':^40} | {'low flow between scans':^40}")
print(hdr)
print(f"{'':<56} | {'std m3':>12}{'usable cyl':>13}{'fits 1 cyl +30 %':>15} | {'std m3':>12}{'usable cyl':>13}{'fits 1 cyl +30 %':>15}")
print("-" * 142)
for name, q, pbox, layers, (t_laser, t_scan), stroke in BUILDS:
    std = std_factor(pbox)
    recoat = 2 * stroke_s(stroke, V_RECOAT)
    period = t_scan + recoat + PISTON_S
    fixed = [PURGE_STD_M3[i] + HEAT_MIN[i] * q * std / 1000 + COOL_H * 60 * Q_LOW * std / 1000 for i in (0, 1)]
    cols = []
    for low_between in (False, True):
        main_s = (t_scan + 0.8) if low_between else period          # 0.3 s hold after and 0.5 s settle before a scan
        layers_m3 = layers * (main_s * q + (period - main_s) * Q_LOW) / 60000.0 * std
        tot = (layers_m3 + fixed[0], layers_m3 + fixed[1])
        cyl = (tot[0] / CYL_USABLE, tot[1] / CYL_USABLE)
        fits = "yes" if cyl[1] * SOP_MARGIN <= 1 else ("only at the low end" if cyl[0] * SOP_MARGIN <= 1 else "no")
        cols.append(f"{tot[0]:>6.1f}-{tot[1]:<5.1f}{cyl[0]:>7.2f}-{cyl[1]:<5.2f}{fits:>15}")
    print(f"{name:<42}{period:>8.1f}{layers * period / 3600:>6.1f} | {cols[0]} | {cols[1]}")
print()
print("heat-up alone, at the main flow for 15-30 min: "
      + "; ".join(f"{q:g} L/min: {15 * q * std_factor(p) / 1000:.2f}-{30 * q * std_factor(p) / 1000:.2f} std m3"
                  for q, p in ((27.0, 8.0), (86.0, 15.0))))
print()
print("The repo's own counts, for comparison:")
print("  PR 294 499a3a4 out/summary.md, README, budget-35k/t3.md; PR 517 4395741 gas-monitoring/README.md:")
print("     T3, three bars: 14.9-15.3 std m3, 'about 1.6 cylinders' (80 % of 4.1 h at 86 L/min, 2 L/min otherwise)")
print("  PR 562 85ab455 build-modules/README.md (26 mm/s recoater; no heat-up row; 9.5 std m3 a cylinder):")
print("     T3, three bars: 20.7-21.2 std m3 (2.2 cyl) main flow throughout; 15.8-16.3 (1.7) low flow between scans")
print("     T3, one bar:    10.7-11.2 (1.1-1.2);  5.8-6.3 (0.6-0.7)")
print("     tall Ø40:       14.8-14.9 (1.6);      5.9-6.0 (0.6)")
