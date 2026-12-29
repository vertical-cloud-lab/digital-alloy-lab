#!/usr/bin/env python3
"""Heater-bus ground fault: what the two 18 AWG wires in the loop do before F1 opens.

Run:  python elec_heater_fault.py <out.json>

The loop (PR 506 wire list, 2837a3a): G5 +V -> F1 (20 A, B curve) -> K1 -> K2 -> SSR -> a heater's + lead ->
its sheath (insulation failure) -> block -> box -> the box's earth wire -> building earth / circuit B's PE ->
X1:9 -> wire 201-2 (18 AWG) -> X2:8 ... X2:7 -> wire 406-3 (18 AWG) -> G5 -V.

Two independent estimates of what happens to an 18 AWG PVC wire:
  A. a two-node thermal transient (conductor, insulation) with temperature-dependent copper resistance;
  B. the adiabatic k^2 S^2 rule of IEC 60364-5-54 (k = 115 for PVC on copper, 70 -> 160 C), which ignores heat loss
     and so is only a lower bound on the time.
Against them: when a 20 A UL 489 / IEC 60898 breaker must open.
"""
import json, math, sys

OUT = sys.argv[1]
RHO20, ALPHA = 1.724e-8, 0.00393          # copper, ohm m and 1/K
C_CU = 3.45e6                              # J/m3K
C_PVC = 1.4e3 * 1.05e3                     # kg/m3 * J/kgK = 1.47e6 J/m3K
K_PVC = 0.17                               # W/mK

def wire(awg):
    d = {20: 0.812e-3, 18: 1.024e-3, 14: 1.628e-3, 12: 2.053e-3, 10: 2.588e-3}[awg]     # bare diameter, m
    wall = 0.4e-3 if awg == 20 else 0.79e-3     # UL 1015 / MTW 30 mil wall; a control cable's core is about 0.4 mm
    return d, d + 2 * wall

def transient(awg, amps, t_amb, h, t_end=3600.0):
    d, D = wire(awg)
    a_cu = math.pi * d * d / 4
    a_ins = math.pi * (D * D - d * d) / 4
    c_cu, c_ins = C_CU * a_cu, C_PVC * a_ins                # J/mK per meter
    r_ins = math.log(D / d) / (2 * math.pi * K_PVC)         # K m / W, conductor to insulation surface
    r_air = 1.0 / (h * math.pi * D)                         # K m / W, surface to air
    tc = ts = t_amb
    dt, t = 0.02, 0.0
    marks = {}
    while t < t_end:
        r = RHO20 * (1 + ALPHA * (tc - 20.0)) / a_cu
        q = amps * amps * r
        q_cs = (tc - ts) / (r_ins / 2)                      # to the insulation's mid-node
        q_sa = (ts - t_amb) / (r_ins / 2 + r_air)
        tc += dt * (q - q_cs) / c_cu
        ts += dt * (q_cs - q_sa) / c_ins
        t += dt
        for lim in (105, 160, 250):
            if lim not in marks and tc >= lim: marks[lim] = round(t, 1)
        if tc > 1083: marks["melts"] = round(t, 1); break
    return dict(awg=awg, amps=amps, ambient_C=t_amb, h_W_m2K=h, conductor_C_at_end=round(tc, 0),
                t_to_105C_s=marks.get(105), t_to_160C_s=marks.get(160), t_to_250C_s=marks.get(250),
                copper_melts_s=marks.get("melts"))

def adiabatic(awg, amps, k=115.0):
    d, _ = wire(awg)
    s_mm2 = math.pi * (d * 1e3) ** 2 / 4
    return dict(awg=awg, amps=amps, S_mm2=round(s_mm2, 3), k=k, t_to_160C_s=round((k * s_mm2 / amps) ** 2, 1))

# F1: 20 A. What the standards require of the breaker (bounds, not Eaton's curve):
#   UL 489: carry 100 %; trip at 135 % within 1 h and at 200 % within 2 min (<= 30 A frame)
#   IEC 60898-1: no trip at 1.13 In within 1 h; trip at 1.45 In within 1 h; at 2.55 In in 1 to 60 s
IN = 20.0
cases = {
    "22.6 A (1.13 In: F1 need never open)": 22.6,
    "28.4 A (the HRP-600-24's lowest limit, 1.42 In: F1 has up to 1 h)": 28.4,
    "36.5 A (its highest limit, 1.83 In: F1 has minutes; 2 min is required only at 2.0 In)": 36.5,
}
res = {"F1_rating_A": IN, "cases": {}}
for name, amps in cases.items():
    res["cases"][name] = {
        "18 AWG in a duct (h 8)": transient(18, amps, 45.0, 8.0),
        "18 AWG alone in free air (h 15)": transient(18, amps, 45.0, 15.0),
        "18 AWG adiabatic (lower bound)": adiabatic(18, amps),
        "14 AWG in a duct (h 8)": transient(14, amps, 45.0, 8.0),
        "12 AWG in a duct (h 8)": transient(12, amps, 45.0, 8.0),
        "10 AWG in a duct (h 8)": transient(10, amps, 45.0, 8.0),
    }
# the 24 V control supply's own fault through 201-2 alone: 11 A continuous, 15 A for 3 s at a time
res["control_fault_201-2"] = {"11 A, 18 AWG in a duct": transient(18, 11.0, 45.0, 8.0),
                              "15 A, 18 AWG in a duct": transient(18, 15.0, 45.0, 8.0)}
# The earth leg outside the cabinet. The only drawn earth conductor from the frame to the cabinet's PE is the green/
# yellow core of the 18-core 20 AWG trunk (core-maps.csv: j1_trunk G/Y, "J1's PE terminal -> the gantry's frame").
# Its share of the fault current is not known (the static-bonding wires and the building's earth are in parallel), so
# three shares are run. The core is treated as alone in still air (h 10), which is kinder than inside a jacket.
res["earth_core_20AWG"] = {}
for share in (1.0, 0.7, 0.4):
    for amps in (28.4, 36.5):
        res["earth_core_20AWG"]["%.0f %% of %.1f A" % (share * 100, amps)] = dict(
            transient=transient(20, amps * share, 25.0, 10.0), adiabatic=adiabatic(20, amps * share))
json.dump(res, open(OUT, "w"), indent=1)
print("20 AWG green/yellow core of the trunk cable (the frame's only drawn earth), by its share of the fault current")
for k, v in res["earth_core_20AWG"].items():
    t = v["transient"]
    print("   %-18s 105 C after %s s, 160 C after %s s, after 1 h: %s C%s; adiabatic 160 C after %s s" % (
        k, t["t_to_105C_s"], t["t_to_160C_s"], t["conductor_C_at_end"],
        (", copper melts at %s s" % t["copper_melts_s"]) if t["copper_melts_s"] else "", v["adiabatic"]["t_to_160C_s"]))
for name, c in res["cases"].items():
    print(name)
    for k, v in c.items():
        if "adiabatic" in k: print("   %-34s 160 C after %s s" % (k, v["t_to_160C_s"]))
        else: print("   %-34s 105 C after %s s, 160 C after %s s, 250 C after %s s, after 1 h: %s C%s" % (
            k, v["t_to_105C_s"], v["t_to_160C_s"], v["t_to_250C_s"], v["conductor_C_at_end"],
            (", copper melts at %s s" % v["copper_melts_s"]) if v["copper_melts_s"] else ""))
for k, v in res["control_fault_201-2"].items():
    print(k, "-> after 1 h:", v["conductor_C_at_end"], "C; 105 C after", v["t_to_105C_s"], "s")
