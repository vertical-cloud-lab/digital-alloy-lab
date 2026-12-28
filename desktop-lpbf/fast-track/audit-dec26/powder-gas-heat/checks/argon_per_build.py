#!/usr/bin/env python3
"""Argon a three-bar (T3) build takes, counted from first principles, against the cylinders on hand.

Written for the Dec 26 audit (issue 663). It imports nothing from the repo. Every input is either a
dimension read off the design (PR 294, 499a3a4: cad/ft_model.py T3 and README section FT-1T3), a
maker's number (Zaber's X-LSM150A page: 26 mm/s), or stated here as an assumption.

Run: python argon_per_build.py   (writes argon_per_build.out next to it when redirected)
"""

# ---------------------------------------------------------------- the build
BAR = (104.0, 13.0)          # mm, one blank (ft_model.py T3["blanks"])
N_BARS = 3
HEIGHT_MM = 11.0             # T3["blank_h"]
LAYER_MM = 0.030
HATCH_MM = 0.10              # process starting set: 255 W, 1.25 m/s, 0.10 mm hatch
V_HATCH = 1250.0             # mm/s
V_CONTOUR = 800.0            # mm/s
JUMP_OVERHEAD_S = 1.3        # jumps and delays per layer (the repo's scan list is 34.3 s for 33.0 s of laser)
STROKE_MM = 140.5            # between the T3 parks (README FT-1T3: x -64 to 76.5)
PISTON_STEP_S = 0.5          # assumption

layers = round(HEIGHT_MM / LAYER_MM)
area = N_BARS * BAR[0] * BAR[1]
t_hatch = area / HATCH_MM / V_HATCH
t_contour = N_BARS * 2 * (BAR[0] + BAR[1]) / V_CONTOUR
t_laser = t_hatch + t_contour
t_scan = t_laser + JUMP_OVERHEAD_S


def stroke_s(dist, vmax, acc=1000.0):
    """Trapezoid move time."""
    d_acc = vmax ** 2 / acc
    if d_acc >= dist:
        return 2 * (dist / acc) ** 0.5
    return dist / vmax + vmax / acc


recoat = {
    "X-LSM150B-E03 as drawn (return 104 mm/s, spread 40 mm/s)": stroke_s(STROKE_MM, 104.0) + stroke_s(STROKE_MM, 40.0),
    "used X-LSM150A as bought (26 mm/s both ways)": 2 * stroke_s(STROKE_MM, 26.0),
}

# ---------------------------------------------------------------- the gas
Q_MAIN = 86.0                # L/min in the box (the CFD's flow for 2.5 m/s over the plate)
Q_LOW = 5.0                  # L/min, ftctl Gas.idle_flow_Lpm (fast_track.py counts 2)
P_ROOM_KPA = 85.6            # Provo, 1,387 m, ICAO standard atmosphere
P_BOX_KPA = P_ROOM_KPA + 1.5 # the box sits about +15 mbar while lasing
T_BOX_K = 298.15
P_STD, T_STD = 101.325, 294.26          # 1 atm, 70 F: what cylinder contents are quoted in
STD = P_BOX_KPA / P_STD * T_STD / T_BOX_K

PURGE_STD_M3 = (0.25, 0.75)  # 20 L/min to 1000 ppm: 5.3 volume changes of 23.6 L, times 2-5 for dead space
HEAT_MIN = (15.0, 30.0)      # block TC at 199 C after 15.1 min (the repo's FE), plus soak, homing hot, arming
COOL_H = 0.8                 # to 60 C on the low flow

# a size-300 cylinder: 336 scf (9.51 std m3) at 2,640 psig. Usable down to about 200 psig at the regulator
# inlet (an 86 L/min draw needs inlet pressure in hand); argon's Z is about 0.95 at 183 bar and 1.0 at 15 bar.
CYL_NAMEPLATE = 336 * 0.0283168
RESIDUAL = (200 + 12.4) / 1.0 / ((2640 + 12.4) / 0.95)
CYL_USABLE = CYL_NAMEPLATE * (1 - RESIDUAL)


def build(recoat_s, low_between=False, period_s=None):
    """std m3 for one build. period_s: the layer period a thermal dwell asks for (None = no dwell)."""
    busy = t_scan + recoat_s + PISTON_STEP_S
    period = max(period_s or busy, busy)
    dwell = period - busy
    if low_between:      # Config.argon_low_between_scans: main flow only while scanning, +0.3 s hold, +0.5 s settle
        main_s = t_scan + 0.8
    else:                # the supervisor's default: main flow through the recoat, low flow only in a thermal dwell
        main_s = busy
    low_s = period - main_s
    box_L = layers * (main_s * Q_MAIN + low_s * Q_LOW) / 60.0
    return period, box_L / 1000 * STD


print(f"layers {layers}; laser on {t_laser:.1f} s a layer (hatch {t_hatch:.1f} + contours {t_contour:.1f}); scan {t_scan:.1f} s")
print(f"std factor {STD:.3f}: {Q_MAIN:g} L/min in the box = {Q_MAIN * STD:.1f} std L/min = {Q_MAIN * STD / 0.4719:.0f} SCFH")
print(f"size-300 cylinder: {CYL_NAMEPLATE:.2f} std m3 nameplate, {CYL_USABLE:.2f} usable; one lasts "
      f"{CYL_USABLE * 1000 / (Q_MAIN * STD):.0f} min at the main flow")
print()
fixed = [(PURGE_STD_M3[i] + HEAT_MIN[i] * Q_MAIN * STD / 1000 + COOL_H * 60 * Q_LOW * STD / 1000) for i in (0, 1)]
print(f"purge + heat-up at the main flow + cool-down: {fixed[0]:.2f}-{fixed[1]:.2f} std m3 "
      f"(heat-up alone {HEAT_MIN[0] * Q_MAIN * STD / 1000:.2f}-{HEAT_MIN[1] * Q_MAIN * STD / 1000:.2f}; the repo's count has no heat-up row)")
print()
hdr = f"{'case':<78}{'layer s':>8}{'build h':>8}{'layers std m3':>14}{'total std m3':>14}{'cyl (usable)':>14}{'changes on 1 cyl':>17}"
print(hdr)
print("-" * len(hdr))
import math
for name, rc in recoat.items():
    for label, kw in (
        ("no dwell, supervisor default (main flow through recoats)", dict()),
        ("no dwell, low flow between scans switched on", dict(low_between=True)),
        ("+10 K dwell, A 0.3 (54.1 s layers), default", dict(period_s=54.1)),
        ("+10 K dwell, A 0.45 (81.2 s layers), default", dict(period_s=81.2)),
        ("+10 K dwell, A 0.6 (108.3 s layers), default", dict(period_s=108.3)),
    ):
        period, v = build(rc, **kw)
        tot = (v + fixed[0], v + fixed[1])
        cyl = (tot[0] / CYL_USABLE, tot[1] / CYL_USABLE)
        changes = (math.ceil(cyl[0]) - 1, math.ceil(cyl[1]) - 1)
        print(f"{(name.split(' (')[0] + ': ' + label):<78}{period:>8.1f}{layers * period / 3600:>8.2f}{v:>14.1f}"
              f"{tot[0]:>8.1f}-{tot[1]:<5.1f}{cyl[0]:>8.2f}-{cyl[1]:<5.2f}{changes[0]:>9d}-{changes[1]:<d}")
    print()

print("The repo's count (fast_track.py argon_t3(), out/summary.md): 14.9-15.3 std m3, 'about 1.6 cylinders'.")
print("It takes 80 % of 4.1 h at 86 L/min and 2 L/min for the rest, no heat-up row, and 9.5 std m3 a cylinder.")
print()
# the O40 bed for comparison (first coupons): 27 L/min
q40 = 27.0
for h in (0.8, 1.8, 4.2):
    v = h * 60 * q40 * STD / 1000
    print(f"O40 bed, {h} h at {q40:g} L/min: {v:.2f} std m3 = {v / CYL_USABLE:.2f} usable cylinders")
