#!/usr/bin/env python3
"""Purge time to the oxygen targets, for the Dec 26 audit (issue 663). Nothing is imported from the repo.

The design's own numbers (PR 294 499a3a4 `analysis/out/cfd/results.md:44-46, 586-588, 612-628`; README `:895-907`):
perfect mixing 6.2-6.4 min to 1,000 ppm at 20 L/min; the CFD's low diffuser with a high vent 2.6-3.1 min; an early
allowance of 13-31 min "for dead space and porous powder". As bought the purge is none of the CFD's cases: 12 L/min
enters through the diffuser and 8 through the nozzle (PR 506 2837a3a `wiring/GAS.md:189-192`).

This script asks four things the report leans on:
  1. the two ends, displacement and perfect mixing, for the box's gas volume;
  2. how much a slow pocket can add at most (two volumes, exact solution, worst exchange rate found by a sweep);
  3. when the analyzer can say so, given the sample line's lag at the purge's pressure, and the argon it costs;
  4. the vent after a build, which is the purge run backwards: how fast oxygen comes back at the filter.
"""
import math

C0 = 209_000.0                       # ppm O2 in room air
Q = 20.0                             # L/min of argon at box conditions (PR 294 README :895)
V_MESHED = 23.19                     # L of gas in the design's CFD mesh (results.md:586)
# Wiegmann SSN4161208: 16 x 12 x 8 in. outside, 14 gauge (1.9 mm) by its maker's sheet; the shell with nothing in it.
V_SHELL = (406.4 - 3.8) * (304.8 - 3.8) * (203.2 - 3.8) / 1e6
TARGETS = (("1.5 % (PR 510 opens the trace cell)", 15_000.0), ("1 % (heaters allowed)", 10_000.0),
           ("1,000 ppm (laser may start)", 1_000.0), ("100 ppm", 100.0))
STD = (85_600 + 150) / 101_325 * 294.26 / 298.15      # box L at +1.5 mbar and 25 C -> std L (70 F, 1 atm)
CYL = 8.79                           # usable std m3 in one cylinder (checks/argon_per_build.py)


def head(title):
    print("\n" + "=" * 100 + "\n" + title + "\n" + "=" * 100)


def t_mixed(v, c):
    return v / Q * math.log(C0 / c)


head("1. The two ends: displacement and perfect mixing")
print(f"gas volume: {V_MESHED:.2f} L meshed by the design; the Wiegmann's empty shell is {V_SHELL:.2f} L, so its gas volume")
print("is the same to within a liter once the block, hopper, stage and nozzle are in it.")
print(f"displacement with no mixing at all: one volume, {V_MESHED / Q:.2f}-{V_SHELL / Q:.2f} min")
for name, c in TARGETS:
    a, b = t_mixed(V_MESHED, c), t_mixed(V_SHELL, c)
    print(f"  perfect mixing to {name:38s}: {math.log(C0 / c):4.2f} volumes, {a:4.1f}-{b:4.1f} min")
print("the design's CFD (2.6-3.1 min to 1,000 ppm) sits between the two ends, as it should. Its nearest case to the")
print("purge as bought, 15 L/min through a low diffuser and 5 through the nozzle with a high vent, came out at the")
print("well-mixed time (results.md:622-624), so as bought expect about 6-7 min to 1,000 ppm, not 3.")


def t_two_zone(v_d, q, c, v_tot=V_MESHED):
    """Main volume swept by Q, with a pocket v_d that trades q L/min with it. Exact; returns minutes to c ppm."""
    v_m = v_tot - v_d
    tr = -(Q + q) / v_m - q / v_d
    det = Q * q / (v_m * v_d)
    disc = math.sqrt(tr * tr - 4 * det)
    l1, l2 = (tr + disc) / 2, (tr - disc) / 2          # l1 is the slow one
    a1 = C0 * (-Q / v_m - l2) / (l1 - l2)
    a2 = C0 - a1
    f = lambda t: a1 * math.exp(l1 * t) + a2 * math.exp(l2 * t)
    lo, hi = 0.0, 1e5
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > c else (lo, mid)
    return hi


head("2. The most a slow pocket can add to the time to 1,000 ppm (exact two-volume model, worst exchange rate)")
base = t_mixed(V_MESHED, 1000.0)
print(f"no pocket: {base:.1f} min. For each pocket the exchange rate is swept from 0.0001 to 20 L/min and the worst is kept.")
for label, v_d in (("the pocket above the cover slide, 23.5 cm3 (the design's own, results.md:629)", 0.0235),
                   ("0.25 L", 0.25), ("0.5 L", 0.5),
                   ("1.2 L (what the Saginaw's dished door held above a wall vent, results.md:45)", 1.2),
                   ("2.0 L", 2.0)):
    worst = max(((t_two_zone(v_d, 10 ** (e / 50.0), 1000.0), 10 ** (e / 50.0)) for e in range(-200, 66)))
    print(f"  {label:82s}: at most {worst[0]:5.1f} min (+{worst[0] - base:4.1f}), at {worst[1]:.2f} L/min of exchange")


def worst_time(v_d):
    return max(t_two_zone(v_d, 10 ** (e / 50.0), 1000.0) for e in range(-200, 66))


def pocket_for(minutes):
    lo, hi = 0.01, 15.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if worst_time(mid) < minutes else (lo, mid)
    return hi


need = [pocket_for(m) for m in (13.0, 31.0)]
print("so a pocket matters only if it trades about 1 % of the purge flow with the box: a tighter one holds its air")
print("but leaks too little to show, and a looser one is swept with the rest. Half a liter adds at most half a")
print(f"minute. The early 13-31 min allowance would need {need[0]:.1f}-{need[1]:.1f} L of such volume, and this box has no")
print("candidate that large: the block stands on 12.7 mm standoffs, so the bore under the platen is open to the box")
print("(PR 294 499a3a4 cad/ft_model.py:86), and the door's vent is at its top.")

head("3. When the analyzer can say so, and what the purge costs")
# checks/gas_checks.py section 4: with no pump the sample flow in the purge is 0.09-0.14 L/min (box at 1.2-1.9 mbar),
# and the line from the collector to the cell holds 0.25 L: a transport lag of 107-169 s. Maker: 90 % response in
# under 10 s (typical), which is small beside that.
LAG = (107 / 60, 169 / 60)
for name, t_box in (("CFD's diffuser-only purge (not as bought)", 3.1), ("perfect mixing (expected as bought)", base)):
    lo, hi = t_box + LAG[0], t_box + LAG[1]
    use = [Q * x * STD / 1000 for x in (lo, hi)]
    print(f"  {name:42s}: box at 1,000 ppm in {t_box:.1f} min; a true reading of it {lo:.1f}-{hi:.1f} min in; "
          f"{use[0]:.2f}-{use[1]:.2f} std m3, {use[0] / CYL:.1%}-{use[1] / CYL:.1%} of a cylinder")
t103 = C0 * math.exp(-Q * (103 / 60) / V_MESHED)
print(f"at 103 s, when PR 562's timer opens the cell, a well-mixed box is still at {t103 / 1e4:.1f} % O2, "
      f"{t103 / 10_000:.1f} times the cell's top range;")
t_top = t_mixed(V_MESHED, 10_000.0)
# The same line, by its parts (checks/gas_checks.py section 4): 1.2 m of 1/2 in. tube and 0.3 m of 3/4 in. stub between
# the collector and the check valve, the valve's body, then 2 m of 1/4 in. PTFE to the cell.
exhaust_leg = (math.pi * 10.9e-3 ** 2 / 4 * 1.2 + math.pi * 15.7e-3 ** 2 / 4 * 0.3) * 1000 + 0.05
ptfe = math.pi * 3.96e-3 ** 2 / 4 * 2.0 * 1000
print(f"a well-mixed box is under the cell's 10,000 ppm top range after {t_top:.1f} min. With the sample taken at the check")
print("valve's tap (PR 517 4395741 PID.md:32), though, no timer setting keeps the cell in its range: the exhaust line")
print(f"does not flow during the purge (the check valve is shut), so the first {exhaust_leg + ptfe:.2f} L the cell draws is that")
print(f"line's own content ({exhaust_leg:.2f} L of it between the collector and the valve), which is air on a machine that")
print(f"stood open: {LAG[0]:.1f}-{LAG[1]:.1f} min of it at the purge's sample flow. A port on the box, or on the vent line ahead of")
print("its valve, has no such leg; so has a cell opened only after the vent is shut and the exhaust is flowing.")
print("\nSo the purge time is not what limits FT-1: 3-7 min in the box, 5-9 min by a true reading, 1-2 % of a")
print("cylinder. What decides it on the machine is the reading (report: O-2), which this arithmetic cannot check.")

head("4. The vent after a build: how fast the oxygen comes back where the soot is (report: G-2)")
# Both supervisors take the vent's air as 10 L/min, marked "(estimate)" (PR 510 bda5bdc control/ftctl/config.py:42;
# PR 562 85ab455 config.py:55). The design's own estimate for a controlled first oxidation of condensate is air "at no
# more than about 0.3 L/min into a sealed container", or steps of 0.1, 1, 5 and 21 % O2 "pausing at each step until
# it cools" (PR 505 59cf1d8 procedures/07h-fines-waste.md:25-27). A well-mixed box, air in, the same volume out:
AIR = 20.9
print("air in, L/min | box (and so the gas at the filter) reaches 0.1 %     1 %     5 %    10 %   19.5 % O2")
for q in (10.0, 3.0, 1.0, 0.3):
    row = []
    for c in (0.1, 1.0, 5.0, 10.0, 19.5):
        t = V_MESHED / q * math.log(AIR / (AIR - c))            # min
        row.append(f"{t * 60:5.0f} s" if t < 2 else f"{t:5.1f} min")
    print(f"   {q:5.1f}      |                                         {row[0]:>9s} {row[1]:>9s} {row[2]:>9s} {row[3]:>9s} {row[4]:>9s}")
# Oxygen a fresh layer of condensate can take up: an oxide skin of 2-4 nm on particles of 20-100 nm.
print("\nwhat a fresh layer of fume can take up (my estimate): a 3 nm oxide skin on 50 nm particles is")
frac = 1 - ((50 - 6) / 50) ** 3
for m in (0.24, 0.71, 2.38):                                  # g of fume a T3 build, checks/gas_checks.py section 7
    al = m * frac
    o2_L = al / 26.98 * 0.75 * 8.314 * 298.15 / 85_600 * 1000
    print(f"   {m:4.2f} g of fume: {frac:.0%} of the metal, {al:.2f} g, {al * 31:.0f} kJ, {o2_L:.2f} L of oxygen "
          f"({o2_L / 0.209:.1f} L of air)")
print("so the air for the whole first oxidation arrives within the first minute at 10 L/min: the rate is then set by")
print("the soot, not by the supply. At 1 L/min the same oxygen takes ten times as long to arrive, and at the design's")
print("0.3 L/min the box needs about 3.5 h to reach 19.5 %. The vent's 10 L/min is an estimate with no basis given, and")
print("how far the vent passivates the filter is the dust hazard analysis's own gap (PR 505")
print("08b-dust-hazard-analysis.md:124). The uptake figures here are an estimate too: suspected, not measured.")
