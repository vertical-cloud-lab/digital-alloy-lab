#!/usr/bin/env python3
"""Every conductor in PR 506's wire list and field cables against the most that its source can push through it.

Run:  python elec_conductor_protection.py <wire-list.csv> <field-cables.csv> [out.json]
      (the two tables are PR 506's wiring/out/wire-list.csv and field-cables.csv, 2837a3a; standard library only)

Why: E1 was found by following one fault by hand. This asks the same question of every wire: with a fault at its
far end, what is the largest current its source holds, for how long, and how hot does the wire get?

What each source does into a fault (Mean Well's sheets, read first-hand; the words in quotes are the maker's):
  G1 SDR-240-24  10 A. "Normally works within 110 ~ 150% rated output power for more than 3 seconds and then shut
                 down o/p voltage with auto-recovery"; ">150% rated power, constant current limiting with
                 auto-recovery within 2 seconds and may cause to shut down if over 2 seconds".
                 So: up to 11 A for as long as the fault lasts; 11 to 15 A for 3 s or more; more than that for 2 s.
                 The time between retries is not given.
  G4 HDR-60-5    6.5 A. "105 ~ 160% rated output power", "Constant current limiting", "Hiccup mode when output
                 voltage <50%". So: 6.8 to 10.4 A for as long as the fault lasts, if the fault leaves 2.5 V or more
                 at the supply; hiccup below that.
  G2/G3 HDR-150-15  8.55 A at 115 VAC. "105 ~ 135%", constant current, hiccup under 50 %: 9.0 to 11.5 A held.
  G5 HRP-600-24  27 A. "105 ~ 135%", "Constant current limiting, recovers automatically": 28.4 to 36.5 A held.
  G6 DDR-30G-12  2.5 A. "110 ~ 150%", constant current: 2.75 to 3.75 A held.

The thermal model is not the one in elec_heater_fault.py (a fixed film coefficient). Here the film coefficient is
worked out for each diameter: natural convection on a horizontal cylinder (Churchill and Chu, 1975) plus
radiation (emissivity 0.9), iterated with the copper's resistance at temperature. Three cooling cases:
  free   one wire alone in still air
  duct   one wire in a bundle in a slotted duct: the free-air film scaled by 0.5 (see the anchor check below)
  cable  a core inside a jacketed cable whose other cores are cold: conduction through the cable to its surface,
         then the free-air film on the cable's outside. Two cores are loaded (out and back).
The model is checked against two rows of the NEC that anyone can look up: Table 310.17 (single conductors in free
air, 30 C, 90 C insulation: 18 AWG 18 A, 14 AWG 35 A) and Table 310.16 (three loaded conductors in a raceway:
18 AWG 14 A, 14 AWG 25 A). The script prints what it makes of those four points; they should come out near 90 C.

Short bursts are checked with the adiabatic rule of IEC 60364-5-54: a PVC wire survives I^2 t up to (115 S)^2.
"""
import csv, json, math, re, sys

RHO20, ALPHA = 1.724e-8, 0.00393            # copper: ohm m at 20 C, 1/K
K_PVC = 0.17                                # W/mK
SIGMA, EPS = 5.67e-8, 0.9
G = 9.81

BARE = {10: 2.588, 12: 2.053, 14: 1.628, 16: 1.291, 18: 1.024, 20: 0.812, 22: 0.644, 24: 0.511, 26: 0.405,
        28: 0.321}                          # mm, solid-equivalent diameter
WALL = {10: 0.79, 12: 0.79, 14: 0.79, 16: 0.79, 18: 0.79, 20: 0.40, 22: 0.79, 24: 0.25, 26: 0.25, 28: 0.25}
# mm of insulation: 30 mil for MTW / UL 1015 hook-up wire, which is what the Jan 4 list names for every cabinet
# wire from 12 to 22 AWG (rows B0415 to B0422, 105 C); 16 mil for a 20 AWG cable core; about 0.25 mm for the cores
# of a data cable. With thinner UL 1007 wire (16 mil, 80 C) the 22 AWG figures are 3 to 22 K higher.


def area_mm2(awg=None, mm2=None):
    return mm2 if mm2 else math.pi * BARE[awg] ** 2 / 4


def film(d_m, t_surf, t_amb):
    """W/m2K on a horizontal cylinder of diameter d_m in still air: Churchill-Chu plus radiation."""
    dt = max(t_surf - t_amb, 0.5)
    tf = (t_surf + t_amb) / 2 + 273.15
    nu = 1.34e-5 * (tf / 293.15) ** 1.7     # air, m2/s (15.1e-6 at 20 C at sea level; Provo's thinner air is ignored)
    k = 0.0257 * (tf / 293.15) ** 0.8
    pr = 0.71
    ra = G * (1 / tf) * dt * d_m ** 3 / (nu * nu / pr)
    nus = (0.60 + 0.387 * ra ** (1 / 6) / (1 + (0.559 / pr) ** (9 / 16)) ** (8 / 27)) ** 2
    ts, ta = t_surf + 273.15, t_amb + 273.15
    return nus * k / d_m + EPS * SIGMA * (ts * ts + ta * ta) * (ts + ta)


def steady(amps, s_mm2, wall_mm, t_amb, case, cable_od_mm=None, loaded=2):
    """Steady conductor temperature, C. Returns 999 if the copper would run away (resistance rising with heat)."""
    d = math.sqrt(4 * s_mm2 / math.pi) * 1e-3
    D = d + 2 * wall_mm * 1e-3
    r_ins = math.log(D / d) / (2 * math.pi * K_PVC)
    tc = t_amb + 10.0
    for _ in range(400):
        r = RHO20 * (1 + ALPHA * (tc - 20)) / (s_mm2 * 1e-6)
        q = amps * amps * r                                   # W/m in one conductor
        if case in ("free", "duct"):
            ts = tc - q * r_ins
            h = film(D, max(ts, t_amb + 0.5), t_amb) * (0.5 if case == "duct" else 1.0)
            new = t_amb + q * (r_ins + 1 / (h * math.pi * D))
        else:                                                 # a core in a jacketed cable, `loaded` cores carrying
            Dc = cable_od_mm * 1e-3
            d_bundle = min(D * math.sqrt(loaded) * 1.2, 0.8 * Dc)
            r_bulk = math.log(Dc / d_bundle) / (2 * math.pi * K_PVC)
            t_out = t_amb + 5.0
            for _ in range(60):
                h = film(Dc, t_out, t_amb)
                t_out = t_amb + loaded * q / (h * math.pi * Dc)
            new = t_out + loaded * q * r_bulk + q * r_ins
        if new > 1000: return 999.0
        if abs(new - tc) < 0.01: return round(new, 0)
        tc = 0.5 * tc + 0.5 * new
    return round(tc, 0)


def adiabatic_ok(amps, seconds, s_mm2, k=115.0):
    """(I^2 t, the wire's k^2 S^2, their ratio)."""
    i2t, lim = amps * amps * seconds, (k * s_mm2) ** 2
    return round(i2t), round(lim), round(i2t / lim, 2)


# ---- the anchor check ------------------------------------------------------------------------------------------
anchors = []
for awg, amps, case, table in ((18, 18, "free", "NEC 310.17"), (14, 35, "free", "NEC 310.17"),
                               (18, 14, "duct", "NEC 310.16"), (14, 25, "duct", "NEC 310.16")):
    anchors.append(dict(awg=awg, amps=amps, case=case, table=table, expected_C=90,
                        model_C=steady(amps, area_mm2(awg), WALL[awg], 30.0, case)))

# ---- the sources ------------------------------------------------------------------------------------------------
SRC = {
    "24 V (G1, SDR-240-24)": dict(held=(11.0, 11.0), burst=[(15.0, 3.0), (20.0, 2.0)], volts=24.0,
                                  note="11 A held; 15 A for 3 s; about 20 A (my guess at its limit) for 2 s"),
    "5 V (G4, HDR-60-5)": dict(held=(6.8, 10.4), burst=[], volts=5.15, hiccup_below_V=2.5,
                               note="6.8 to 10.4 A held while the fault leaves 2.5 V or more at the supply"),
    "+-15 V (G2, G3, HDR-150-15)": dict(held=(9.0, 11.5), burst=[], volts=15.9, hiccup_below_V=7.5,
                                        note="9.0 to 11.5 A held; hiccup under 7.5 V"),
    "heater bus (G5, HRP-600-24)": dict(held=(28.4, 36.5), burst=[], volts=24.0, note="28.4 to 36.5 A held"),
    "12 V (G6, DDR-30G-12)": dict(held=(2.75, 3.75), burst=[], volts=12.0, note="2.75 to 3.75 A held"),
}


def bus_of(node):
    n = node.strip()
    if n in ("205", "206", "528", "529"): return "5 V (G4, HDR-60-5)"
    if n in ("900", "901", "902"): return "+-15 V (G2, G3, HDR-150-15)"
    if n in ("400", "401", "402", "403", "404", "405", "406"): return "heater bus (G5, HRP-600-24)"
    if n in ("525", "526", "527"): return "12 V (G6, DDR-30G-12)"
    if n in ("200", "201", "212", "230", "310", "320", "345", "521", "522", "523", "524", "530") or \
            (n.isdigit() and 602 <= int(n) <= 610):
        return "24 V (G1, SDR-240-24)"
    return None                                # mains, PE, signals and limited outputs: not in this table


wl = list(csv.DictReader(open(sys.argv[1], newline="")))
fc = list(csv.DictReader(open(sys.argv[2], newline="")))
out_path = sys.argv[3] if len(sys.argv) > 3 else None

T_CAB = 45.0          # C inside the cabinet (the audit's own heat sum gives 41 C held, 53 C at warm-up)
T_ROOM = 25.0

by_bus = {}
for r in wl:
    b = bus_of(r["node"])
    m = re.search(r"(\d+) AWG", r["size"])
    if not b or not m: continue
    by_bus.setdefault(b, {}).setdefault(int(m.group(1)), []).append(r["wire"])

res = {"anchors": anchors, "cabinet_wires": {}, "field_cables": {}, "led_trigger_fault": {}, "s1_fault": {}}

print("Anchor check (30 C ambient; each should be near 90 C):")
for a in anchors:
    print("   %s: %d AWG at %d A, %s -> %s C" % (a["table"], a["awg"], a["amps"], a["case"], a["model_C"]))

print("\nSingle wires inside the cabinet (%.0f C), at the least and most that each source holds into a fault:" % T_CAB)
print("   %-30s %-7s %-5s %-22s %-22s %s" % ("source", "size", "wires", "alone in still air, C", "bundled in a duct, C",
                                             "bursts: I2t / k2S2"))
for b, sizes in by_bus.items():
    lo, hi = SRC[b]["held"]
    for awg in sorted(sizes, reverse=True):
        s = area_mm2(awg)
        free = (steady(lo, s, WALL[awg], T_CAB, "free"), steady(hi, s, WALL[awg], T_CAB, "free"))
        duct = (steady(lo, s, WALL[awg], T_CAB, "duct"), steady(hi, s, WALL[awg], T_CAB, "duct"))
        bursts = [adiabatic_ok(i, t, s) for i, t in SRC[b]["burst"]]
        res["cabinet_wires"]["%s | %d AWG" % (b, awg)] = dict(
            wires=sizes[awg], held_A=[lo, hi], free_air_C=free, duct_C=duct,
            bursts=[dict(A=i, s=t, I2t=x[0], k2S2=x[1], ratio=x[2]) for (i, t), x in zip(SRC[b]["burst"], bursts)])
        fmt = lambda p: ("%s" % ("over 1000" if p[0] >= 999 else int(p[0]))) + " to " + \
                        ("%s" % ("over 1000" if p[1] >= 999 else int(p[1])))
        print("   %-30s %-7s %-5d %-22s %-22s %s" % (b, "%d AWG" % awg, len(sizes[awg]), fmt(free), fmt(duct),
                                                     "; ".join("%.2f" % x[2] for x in bursts) or "-"))

# ---- field cables: the core size, the cable's outside diameter (estimates), and which source feeds it -----------
CABLES = {
    # key: (what, core mm2, core wall mm, cable OD mm, source)
    "station": ("18 x 20 AWG", 0.52, 0.40, 11.0, "24 V (G1, SDR-240-24)"),
    "stack": ("5 x 20 AWG", 0.52, 0.40, 6.5, "24 V (G1, SDR-240-24)"),
    "laser_status": ("12 x 20 AWG, shielded", 0.52, 0.40, 9.5, "24 V (G1, SDR-240-24)"),
    "lid": ("18 x 20 AWG", 0.52, 0.40, 11.0, "24 V (G1, SDR-240-24)"),
    "o2_room": ("12 x 20 AWG, shielded", 0.52, 0.40, 9.5, "24 V (G1, SDR-240-24)"),
    "o2_exh": ("4 x 20 AWG, shielded", 0.52, 0.40, 6.5, "24 V (G1, SDR-240-24)"),
    "ao3000": ("12 x 20 AWG, shielded", 0.52, 0.40, 9.5, "24 V (G1, SDR-240-24)"),
    "water": ("4 x 20 AWG, shielded", 0.52, 0.40, 6.5, "24 V (G1, SDR-240-24)"),
    "scan_status": ("12 x 20 AWG, shielded", 0.52, 0.40, 9.5, "24 V (G1, SDR-240-24)"),
    "scan_24v": ("5 x 20 AWG", 0.52, 0.40, 6.5, "24 V (G1, SDR-240-24)"),
    "fan": ("2 x 0.5 mm2", 0.50, 0.40, 5.5, "24 V (G1, SDR-240-24)"),
    "valve_g01": ("16/3 SJOOW", 1.31, 0.80, 9.5, "24 V (G1, SDR-240-24)"),
    "led_trig": ("2 x 0.75 mm2, shielded", 0.75, 0.40, 6.5, "5 V (G4, HDR-60-5)"),
    "pm15": ("12 x 20 AWG, three cores a rail (the Jan 4 list's change)", 0.52, 0.40, 9.5, "+-15 V (G2, G3, HDR-150-15)"),
    "vibrator": ("2 x 0.14 mm2", 0.14, 0.25, 3.5, "12 V (G6, DDR-30G-12)"),
    "heater": ("4 x 1.5 mm2 heater pairs in a sleeve", 1.5, 0.60, 12.0, "heater bus (G5, HRP-600-24)"),
}
have = {r["key"] for r in fc}
print("\nField cables (room %.0f C): two cores loaded, the others cold. Core sizes are from field-cables.csv; the" % T_ROOM)
print("cables' outside diameters are my estimates and change the result little.")
print("   %-13s %-40s %-28s %-12s %s" % ("cable", "cores", "source", "held, A", "core, C"))
for key, (what, s, wall, od, b) in CABLES.items():
    if key not in have:
        print("   %-13s not in field-cables.csv" % key); continue
    lo, hi = SRC[b]["held"]
    div = 3 if key == "pm15" else 1                 # three cores share a rail's current
    loaded = 6 if key == "pm15" else 2
    t = (steady(lo / div, s, wall, T_ROOM, "cable", od, loaded), steady(hi / div, s, wall, T_ROOM, "cable", od, loaded))
    bursts = [adiabatic_ok(i, tt, s) for i, tt in SRC[b]["burst"]]
    res["field_cables"][key] = dict(cores=what, source=b, held_A=[lo, hi], core_C=t,
                                    bursts=[dict(I2t=x[0], k2S2=x[1], ratio=x[2]) for x in bursts])
    print("   %-13s %-40s %-28s %-12s %s to %s%s" % (
        key, what[:40], b, "%.1f-%.1f" % (lo, hi), "over 1000" if t[0] >= 999 else int(t[0]),
        "over 1000" if t[1] >= 999 else int(t[1]),
        ("   bursts " + "; ".join("%.2f" % x[2] for x in bursts)) if bursts else ""))

# ---- the one 5 V branch that leaves the cabinet: the LED drivers' trigger ----------------------------------------
L = {r["wire"]: float(r["length_mm"]) / 1000 for r in wl if r["length_mm"]}
need = {r["key"]: float(r["need_mm"]) / 1000 for r in fc if r["need_mm"]}
r18, r22, r075 = RHO20 / (area_mm2(18) * 1e-6), RHO20 / (area_mm2(22) * 1e-6), RHO20 / 0.75e-6
len18 = L["205-2"] + L["206-4"]
len22 = L["528-1"] + L["529-1"] + L["206-2"]
loop20 = len18 * r18 + len22 * r22 + 2 * need["led_trig"] * r075 + 0.04          # 40 mohm of contacts (estimate)
print("\nA short at the far end of the LED trigger cable (its BNC plug), with the LEDS relay closed:")
print("   loop: %.2f m of 18 AWG, %.2f m of 22 AWG (528-1, 529-1, 206-2), 2 x %.2f m of 0.75 mm2, 40 mohm of contacts"
      % (len18, len22, need["led_trig"]))
rows = []
for ilim in (6.8, 8.0, 9.0, 10.4):
    for label, tw in (("wires cold (20 C)", 20.0), ("wires at 150 C", 150.0)):
        k = 1 + ALPHA * (tw - 20)
        loop = (len18 * r18 + len22 * r22 * k + 2 * need["led_trig"] * r075) + 0.04
        v = ilim * loop
        prospective = SRC["5 V (G4, HDR-60-5)"]["volts"] / loop
        mode = "constant current, held" if (v >= 2.5 and prospective > ilim) else (
            "hiccup (under 2.5 V at the supply)" if prospective > ilim else "the supply is not in limit")
        rows.append(dict(limit_A=ilim, wires=label, loop_ohm=round(loop, 3), volts_at_supply=round(v, 2), mode=mode))
        print("   supply limit %.1f A, %-18s loop %.3f ohm, %.2f V at the supply: %s" % (ilim, label + ":", loop, v, mode))
t22 = {i: (steady(i, area_mm2(22), WALL[22], T_CAB, "free"), steady(i, area_mm2(22), WALL[22], T_CAB, "duct"))
       for i in (6.8, 8.0, 9.0, 10.4)}
for i, (a, b) in t22.items():
    print("   22 AWG at %.1f A: %s C alone in still air, %s C bundled in a duct" % (
        i, "over 1000" if a >= 999 else int(a), "over 1000" if b >= 999 else int(b)))
res["led_trigger_fault"] = dict(loop_ohm_cold=round(loop20, 3), rows=rows,
                                wire_22AWG_C={str(i): t22[i] for i in t22})

# ---- S1 again: with no wire from X3:39 to X2:7, a short across an oxygen instrument's supply returns through
# the 22 AWG wire 709-1, the analog board, the Pi and a USB cable's ground --------------------------------------
print("\nS1's missing wire, in a fault: a short across an oxygen instrument's 24 V at the instrument returns through")
print("wire 709-1 (22 AWG), the analog board's ground, the Pi and the USB cable to the RS-485 adapter.")
for name, s in (("22 AWG wire 709-1", area_mm2(22)), ("a USB cable's 28 AWG ground wire", area_mm2(28)),
                ("a USB cable's 24 AWG ground wire", area_mm2(24))):
    rr = []
    for i, t in SRC["24 V (G1, SDR-240-24)"]["burst"]:
        x = adiabatic_ok(i, t, s)
        rr.append(dict(A=i, s=t, I2t=x[0], k2S2=x[1], ratio=x[2]))
    res["s1_fault"][name] = rr
    print("   %-34s %s" % (name + ":", "; ".join("%d A for %g s is %.1f times what it survives" % (
        q["A"], q["s"], q["ratio"]) for q in rr)))
print("   (a cable's braid shares the current, so the wire's share is smaller; the board's traces are thinner still)")

# ---- E1's earth leg again: the 20 AWG green/yellow core of the 18-core trunk, the frame's only drawn earth -------
# elec_heater_fault.py treats it as a wire alone in still air. Inside the jacket, with the other 17 cores cold, it
# runs cooler in the steady state; both are given here. One core is loaded: the fault current comes back another way.
print("\nE1's earth leg: the 20 AWG green/yellow core of the trunk cable, by its share of the heater fault current")
res["earth_core_20AWG"] = {}
for share in (1.0, 0.7, 0.4):
    for amps in (28.4, 36.5):
        i = amps * share
        a = steady(i, 0.52, 0.40, T_ROOM, "free")
        c = steady(i, 0.52, 0.40, T_ROOM, "cable", 11.0, 1)
        res["earth_core_20AWG"]["%.0f %% of %.1f A" % (share * 100, amps)] = dict(A=round(i, 1), alone_C=a, in_cable_C=c)
        print("   %3.0f %% of %.1f A = %4.1f A: %s C alone in still air, %s C inside the cable" % (
            share * 100, amps, i, "over 1000" if a >= 999 else int(a), "over 1000" if c >= 999 else int(c)))

# ---- retries: the SDR-240 shuts down and tries again; the wait is not published -----------------------------------
print("\nThe 24 V supply into a dead short: 2 s at its limit, then off, then again. Root-mean-square current for")
print("a limit of 15 to 20 A and a wait of 2 to 30 s (the maker gives neither):")
retry = {}
for ilim in (15.0, 20.0):
    for wait in (2.0, 5.0, 10.0, 30.0):
        rms = ilim * math.sqrt(2.0 / (2.0 + wait))
        retry["%g A, %g s wait" % (ilim, wait)] = round(rms, 1)
    print("   limit %g A: " % ilim + ", ".join("%g s wait %.1f A" % (w, ilim * math.sqrt(2.0 / (2.0 + w)))
                                                for w in (2.0, 5.0, 10.0, 30.0)))
res["retry_rms_A"] = retry

# ---- the AC side: every mains wire in the cabinet is 14 AWG ------------------------------------------------------
# A UL 489 breaker must carry its rating without tripping and must trip within an hour at 135 % (UL 489's
# calibration points for 50 A and under), so the most a wire can be asked to carry for a long time is 1.35 times
# the breaker ahead of it. The mains wires are grouped by the breaker ahead of them, read from the wire list's
# nodes: 102 and 103 behind Q1, 104 behind Q2, 105 behind Q3, 106 behind Q4.
ac = {}
for r in wl:
    n = r["node"].strip()
    m = re.search(r"(\d+) AWG", r["size"])
    if n in ("100", "101", "102", "103", "104", "105", "106", "PE") and m:
        ac.setdefault(n, set()).add(int(m.group(1)))
print("\nThe AC side. Wire sizes by node:", "; ".join("%s: %s AWG" % (n, "/".join(map(str, sorted(v))))
                                                       for n, v in sorted(ac.items())))
res["ac_side"] = {"sizes_by_node": {n: sorted(v) for n, v in ac.items()}, "rows": []}
for label, amps in (("Q2 or Q3 (C6)", 6.0), ("Q4 (C10)", 10.0), ("Q1 as PR 500 has it (C15)", 15.0),
                    ("Q1 as the Jan 4 list buys it (C20)", 20.0)):
    row = dict(breaker=label, rating_A=amps)
    for mult, name in ((1.0, "at_rating"), (1.35, "at_135pct")):
        i = amps * mult
        row[name] = dict(A=round(i, 1), free_C=steady(i, area_mm2(14), WALL[14], T_CAB, "free"),
                         duct_C=steady(i, area_mm2(14), WALL[14], T_CAB, "duct"))
    res["ac_side"]["rows"].append(row)
    print("   14 AWG behind %-36s %4.1f A: %3d C alone, %3d C in a duct;   %4.1f A (135 %%, up to an hour): %3d C alone, "
          "%3d C in a duct" % (label + ":", row["at_rating"]["A"], row["at_rating"]["free_C"], row["at_rating"]["duct_C"],
                               row["at_135pct"]["A"], row["at_135pct"]["free_C"], row["at_135pct"]["duct_C"]))
# the most the supplies can draw together, from Mean Well's sheets (AC current at 115 VAC and full load)
draw = {"G1 SDR-240-24": 2.6, "G2 HDR-150-15": 3.0, "G3 HDR-150-15": 3.0, "G4 HDR-60-5": 1.2, "G5 HRP-600-24": 7.6}
res["ac_side"]["supplies_full_load_A"] = draw
print("   the supplies at full rated load together: %.1f A (%s)" % (
    sum(draw.values()), ", ".join("%s %.1f" % kv for kv in draw.items())))
if out_path:
    json.dump(res, open(out_path, "w"), indent=1)
