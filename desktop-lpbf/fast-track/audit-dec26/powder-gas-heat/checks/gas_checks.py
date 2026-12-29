#!/usr/bin/env python3
"""Gas-side second checks for the Dec 26 audit (issue 663): hand arithmetic written out, nothing imported from the repo.

Each section says what it confirms and where its inputs were read. "Maker" means read on the maker's own sheet today.
"""
import math

P_ROOM = 85.6e3                 # Pa, Provo (ICAO standard atmosphere at 1,387 m)
T_ROOM = 298.15
R = 8.314
M_AR, M_AIR = 0.039948, 0.028964


def rho(m, p=P_ROOM, t=T_ROOM):
    return p * m / (R * t)


def head(title):
    print("\n" + "=" * 100 + "\n" + title + "\n" + "=" * 100)


# ---------------------------------------------------------------------------------------------------------------------
head("1. Where the argon goes: the powder enclosure's oxygen if the exhaust stays in the room")
# PR 294 499a3a4 day0/cb154-facility.md:25: "a 120 V dehumidifier supplies 337-391 CFM through a MERV 13 filter, about
# 15-18.5 air changes per hour. That implies an enclosure of about 1,300 ft3." Whether that air is fresh is not stated.
# PR 505 59cf1d8 08a-hepa-change.md:51-55: "with no duct to the building exhaust drawn ... open to the room".
V_ROOM = 1300 * 0.0283168       # m3
STD = (P_ROOM + 1500) / 101325 * 294.26 / T_ROOM       # box L/min -> std L/min
for name, q_box in (("Ø40 bed, 27 L/min", 27.0), ("T3 bed, 86 L/min", 86.0)):
    q_room = q_box * (P_ROOM + 1500) / P_ROOM            # L/min at room pressure
    t195 = V_ROOM * 1000 / q_room * math.log(20.9 / 19.5)
    t18 = V_ROOM * 1000 / q_room * math.log(20.9 / 18.0)
    fresh = q_room * 19.5 / (20.9 - 19.5)                # L/min of fresh air that holds 19.5 %
    print(f"{name}: no fresh air -> 19.5 % O2 in {t195:.0f} min, 18 % in {t18:.0f} min; "
          f"fresh air to hold 19.5 %: {fresh:.0f} L/min = {fresh / 28.3168:.0f} CFM")
    for cfm in (50, 337):
        qf = cfm * 28.3168
        print(f"    with {cfm} CFM of fresh air: {20.9 * qf / (qf + q_room):.2f} % O2 at steady state")
print(f"a 4.7 h T3 build with no fresh air would end at {20.9 * math.exp(-86 * 4.7 * 60 / (V_ROOM * 1000)):.1f} % "
      "(the room monitor shuts the argon at 19.5 % long before: it is the one barrier)")
# A whole run's argon, in the same enclosure with no fresh air at all (well mixed, the same volume of room air leaving).
# The amounts are from argon_per_build.py (std m3, main flow throughout, then low flow between scans) and, for the
# first-tracks run, from supervisor_as_bought.py (PR 510's own simulated 3-layer run on the Ø40: 689.6 L in 82.9 min;
# the simulator does not say whether those are liters in the box or standard liters, so both are taken).
TO_ROOM = 101325 / P_ROOM * T_ROOM / 294.26              # std m3 -> m3 at room conditions
print(f"\nwhat a whole run's argon does to the same enclosure with no fresh air (1 std m3 = {TO_ROOM:.3f} m3 here):")
for name, lo, hi in (("first tracks, 3 layers on the Ø40 (the simulated run)", 0.69 / TO_ROOM, 0.69),
                     ("Ø40 coupon build, 15 mm, main flow throughout", 2.2, 3.1),
                     ("Ø40 coupon build, 15 mm, low flow between scans", 1.3, 2.2),
                     ("T3, one bar, main flow throughout", 11.8, 13.4),
                     ("T3, three bars, main flow throughout", 22.1, 23.7)):
    e = [20.9 * math.exp(-v * TO_ROOM / V_ROOM) for v in (lo, hi)]
    rng = f"{e[0]:.1f} %" if lo == hi else f"{e[1]:.1f}-{e[0]:.1f} %"
    print(f"    {name:55s} {lo:5.2f}-{hi:5.2f} std m3 -> ends at {rng}")
print("    so a few layers of first tracks leave the room at 20.4-20.5 %, and one full Ø40 coupon build ends at the "
      "alarm level or under it")

# ---------------------------------------------------------------------------------------------------------------------
head("2. The end-of-build vent: what pushes air into the box?")
# PR 517 4395741 cad/vendor/gas-vacuum/PID.md:20 and bom-full/lines/gas-water.csv:32: G-03's inlet is a sintered bronze
# breather open to the room. PR 510 bda5bdc supervisor.py:1642-1646: argon off, VENT on, wait for o2_pct >= 19.5 %.
# No pump, no shop-air line. The exhaust check valve needs +6.9 mbar forward and blocks backward.
d, L = 7.75e-3, 1.5             # 3/8 in. x 0.035 feed tube, panel to box (m)
drho = rho(M_AR) - rho(M_AIR)
dp = drho * 9.81 * 0.20         # the most a 0.2 m height difference between two openings can give
mu = 2.1e-5
q = math.pi * d ** 4 * dp / (128 * mu * L)
print(f"argon {rho(M_AR):.3f}, air {rho(M_AIR):.3f} kg/m3 at Provo: a 0.2 m column gives {dp:.2f} Pa")
print(f"that drives at most {q * 6e4:.2f} L/min through the feed tube alone (no valve seat, breather or nozzle screens "
      f"counted), and only with the door-top vent open as a second opening: {23.6 / (q * 6e4) / 60:.1f} h a volume change")
D = 0.2e-4                      # O2 in argon, m2/s
j = D * (math.pi * d ** 2 / 4) * 0.209 / L
print(f"with the door-top vent shut (as the procedure has it), diffusion up the feed tube: {j * 6e7:.3f} cm3/min of O2")
print("the design's 10 L/min (config.py vent_flow_Lpm; io-list G-03) has no source: the vent never reaches 19.5 %")

# ---------------------------------------------------------------------------------------------------------------------
head("3. The trace analyzer's 4-20 mA against the supervisor's fixed 0-10,000 ppm scale")
# Maker: Alpha Omega Series 3000 manual rev 4.0619, 1.2 (range codes), 5.2.6 ("Without use of the TTL signals, the
# interface device cannot distinguish which range is in use"), 5.2.6.1 (factory default [Auto]).
# PR 510 bda5bdc control/ftctl/hw/pinode.py: MA_CHANNELS = {"o2_ppm": (0, 0.0, 10_000.0), ...}
CODES = {"Z (0-10,000)": (10000,), "Y (0-100/1,000/10,000)": (100, 1000, 10000),
         "F (0-50/500/5,000)": (50, 500, 5000), "G (0-10/100/1,000)": (10, 100, 1000)}
print(f"{'range code':<26}" + "".join(f"{f'true {t} ppm':>16}" for t in (5000, 1500, 900, 400, 90, 20)))
for code, ranges in CODES.items():
    cells = []
    for true in (5000, 1500, 900, 400, 90, 20):
        active = next((r for r in ranges if true <= r), None)
        if active is None:
            cells.append("OL (over)")
        else:
            ma = 4 + 16 * true / active
            cells.append(f"{(ma - 4) / 16 * 10000:,.0f}")
    print(f"{code:<26}" + "".join(f"{c:>16}" for c in cells) + "   <- what ftctl reads, ppm, on Auto")
print("start is < 1,000 ppm and the trip > 1,500 ppm: on Auto a three-range unit reads 9,000 at a true 900 (code Y),")
print("so the purge never ends or the build trips; codes F and G cannot show the purge's first minutes at all.")

# ---------------------------------------------------------------------------------------------------------------------
head("4. Sample flow to the analyzer, stage by stage (no pump: G8 is `later`)")
# Maker: sample 0.5-1.0 L/min at 0.1-1.5 psig (6.9-103 mbar); 5.2.7 "never to exceed 2.0 liters per minute".
# Assumed: flow in proportion to inlet pressure, 0.5 L/min at 6.9 mbar (the bottom of the maker's band).
K = 0.5 / 6.9
dead_L = (math.pi * 10.9e-3 ** 2 / 4 * 1.2 + math.pi * 15.7e-3 ** 2 / 4 * 0.3) * 1000 + 0.05 + math.pi * 3.96e-3 ** 2 / 4 * 2.0 * 1000
print(f"dead volume from the collector to the cell (two 1/2 in. lines, the 3/4 in. stub, the valve body, 2 m of PTFE): {dead_L:.2f} L")
for stage, p in (("purge, door-top vent open (box 1.2-1.9 mbar; CB75 shut: the tap is a dead leg)", (1.2, 1.9)),
                 ("dwell or idle at 5 L/min (box at the CB75's crack)", (6.9, 6.9)),
                 ("lasing, Ø40 at 27 L/min", (7.3, 8.5)),
                 ("lasing, T3 at 86 L/min", (14.9, 21.3))):
    f = [K * x for x in p]
    lag = [dead_L / x * 60 for x in f]
    print(f"  {stage}: {f[0]:.2f}-{f[1]:.2f} L/min; the line's own lag {lag[1]:.0f}-{lag[0]:.0f} s")
print("in the purge the sample is 0.09-0.14 L/min drawn from the collector at the floor, where the argon arrives first,")
print("so the reading leads the box average and the door's dish; a tee on the room side of the vent's ball valve")
print("(PR 506 GAS.md section 4) is at room pressure and open to room air once the valve shuts.")

# ---------------------------------------------------------------------------------------------------------------------
head("5. The T3 exhaust as listed for purchase, at 86 L/min, against the 18.5 mbar relief")
# PR 517 4395741 bom-full/lines/gas-water.csv:44-57 (the parts), PR 294 499a3a4 cad/vendor/gas-vacuum/FLOW.md (lengths).
q = 86e-3 / 60                  # m3/s in the box
r_ex = rho(M_AR, P_ROOM + 1500, 335.0)       # exhaust gas at about 60 C


def dyn(q_, d_):
    v = q_ / (math.pi * d_ ** 2 / 4)
    return 0.5 * r_ex * v * v, v


rows = []
hd, v = dyn(q, math.sqrt(4 * 25 * math.pi * 1.5e-3 ** 2 / math.pi))      # 25 holes Ø3 as one bore
rows.append(("collector baffle, 25 holes Ø3 (zeta 2.6 on the hole velocity)", 2.6 * hd))
hd, v = dyn(q / 2, 7.1e-3)
rows.append(("SS-810-6-6 reducing union, Ø7.1 bore, each line (K 1.5)", 1.5 * hd))
hd, v = dyn(q / 2, 7.75e-3)
rows.append(("3/8 in. stub in and out, each line (K 0.9)", 0.9 * hd))
hd, v = dyn(q / 2, 10.9e-3)
rows.append(("1/2 in. x 0.035 line, 0.3-0.9 m, bends, bulkhead, reducer (K 4.5)", 4.5 * hd))
hd, v = dyn(q, 15.7e-3)
rows.append(("tee and 3/4 in. stub (K 2.2)", 2.2 * hd))
kv = 0.865 * 5.0                # CB75: Cv 5 assumed by the repo, not published
qn = 73.0 * 60 / 1000 * 273.15 / 294.26
check_flow = (qn / (514 * kv)) ** 2 * 1.784 * 335.0 / 0.871 * 1000        # mbar
rows.append(("CB75 check valve: 6.9 mbar crack (a reseller's figure) + flow drop at Cv 5", (6.9 + check_flow) * 100))
hd, v = dyn(q, 12.7e-3)
rows.append(("HEPA housing 5169K72, two 1/2 in. ports on a 3/4 x 1/2 nipple (K 3.0)", 3.0 * hd))
rows_lo = sum(r[1] for r in rows) + 90.0
rows_hi = sum(r[1] for r in rows) + 230.0
for name, pa in rows:
    print(f"  {name:<72}{pa / 100:>6.1f} mbar")
print(f"  {'HEPA element, clean (0.9-2.3 mbar, the repo estimate; not published)':<72}{'0.9-2.3':>6} mbar")
print(f"  box while lasing, clean filter: {rows_lo / 100:.1f}-{rows_hi / 100:.1f} mbar "
      "(the repo's line-by-line on the same parts: 21.3; its 'bigger bores' case: 14.9)")
print("  relief set at 18.5 mbar, lasing limit 16.5 (PR 506 GAS.md section 3): no room for the filter to load, or none at all")
hd27 = (27.0 / 86.0) ** 2
print(f"  the same at 27 L/min (Ø40): about {6.9 + (sum(r[1] for r in rows) / 100 - 6.9) * hd27 + 0.4:.1f} mbar: fine")

# ---------------------------------------------------------------------------------------------------------------------
head("6. A single-stage regulator set to 30 psig and locked, with a 40 psig relief after it")
# Maker/distributors: Harris 25GX-145-580 (3000540) is a single-stage regulator. Harris publishes no supply-pressure
# effect; single-stage regulators are typically about 1 psi up per 100 psi of inlet decay (0.3-1.5 over makers).
for spe in (0.2, 0.3, 0.41, 0.6, 1.0, 1.5):
    rise_end = spe * (2640 - 200) / 100
    p_relief = 2640 - (40 - 30) / spe * 100
    flow = (30 + rise_end + 12.4) / (30 + 12.4)
    note = (f"relief opens with {p_relief:,.0f} psig still in the cylinder" if p_relief > 200
            else f"outlet {30 + rise_end:.0f} psig at 200 psig")
    print(f"  {spe:.2f} psi per 100 psi: outlet +{rise_end:.0f} psi by 200 psig; {note}; "
          f"choked needle-valve flow x{min(flow, (40 + 12.4) / (30 + 12.4)):.2f} by then")
print("  the build flow is set by a needle valve after this regulator and is choked, so it rises with the absolute")
print("  outlet pressure: 86 L/min set on a full cylinder becomes up to 106 L/min before the relief opens.")

# ---------------------------------------------------------------------------------------------------------------------
head("7. Fume on the filter, per T3 build (an estimate: no measurement exists)")
melted = 3 * 104 * 13 * 11 / 1000 * 2.67
gas_m3 = 86e-3 * 60 * 4.7
for frac in (0.002, 0.006, 0.02):
    g = melted * frac
    print(f"  {frac:.1%} of the {melted:.0f} g melted: {g:.2f} g of condensate; {g * 1000 / gas_m3:.0f} mg/m3 "
          f"= {g * 1000 / gas_m3 / 35.3:.1f} mg/ft3 in the exhaust (the analyzer wants an in-line filter above 3 mg/ft3); "
          f"{g * 31.0:.0f} kJ if it all oxidized; {g * 1.245:.1f} L of hydrogen if it all met water")

# ---------------------------------------------------------------------------------------------------------------------
head("8. Air held in the hopper's powder as an oxygen source after the purge (later item L-7)")
# A full T3 hopper: about 120 cm3 of powder at 50 % packing; oxygen leaves by diffusion up through the bed.
for depth_cm in (5.0, 9.0):
    d_eff = 0.2 * 0.5 / 1.5                      # cm2/s: O2-Ar, porosity 0.5, tortuosity 1.5
    tau = 4 * depth_cm ** 2 / (math.pi ** 2 * d_eff)
    o2_cm3 = 120 * 0.5 * 0.209
    for t_min, q in ((5, 20.0), (15, 86.0)):
        rate = o2_cm3 / tau * math.exp(-t_min * 60 / tau) * 60          # cm3/min of O2
        print(f"  bed {depth_cm:.0f} cm deep: time constant {tau / 60:.1f} min; at {t_min} min it adds "
              f"{rate / (q * 1000) * 1e6:.0f} ppm to {q:.0f} L/min")

# ---------------------------------------------------------------------------------------------------------------------
head("9. The flow cap and the flowmeter's readings: PR 506's numbers by another route")
# PR 506 2837a3a wiring/GAS.md:19, 56-57 and wiring/gas_calc.py: O'Keefe No. 81 (0.081 in.), whose maker's chart gives
# 239 SCFH of air at 30 psig into the atmosphere; "96.7 std L/min" of argon at 30 psig in Provo; the RMC-104 "reads
# 184 SCFH of air" at 86 L/min and 45 at the 20 L/min purge. The repo scales the chart by gas and pressure; here the
# ideal choked flow through the bore is worked out first and the chart is used only for the discharge coefficient.
GAM_AR, GAM_AIR, T_STD, P_STD = 5.0 / 3.0, 1.4, 294.26, 101325.0
A_OR = math.pi / 4 * (0.081 * 25.4e-3) ** 2


def choked_std_lpm(p0, gam, m, t0=T_STD):
    """Ideal choked flow through the No. 81 bore, in L/min at 1 atm and 70 F."""
    rs = R / m
    flux = p0 * math.sqrt(gam / (rs * t0)) * (2 / (gam + 1)) ** ((gam + 1) / (2 * (gam - 1)))
    return flux * A_OR / (P_STD * m / (R * T_STD)) * 60000


air_ideal = choked_std_lpm(P_STD + 30 * 6894.76, GAM_AIR, M_AIR)
cd = 239 * 0.4719 / air_ideal
print(f"  air at 30 psig at sea level: ideal {air_ideal:.1f} std L/min = {air_ideal / 0.4719:.0f} SCFH; the maker's chart has 239, "
      f"so Cd = {cd:.3f}")
for psig in (30, 40):
    ideal = choked_std_lpm(P_ROOM + psig * 6894.76, GAM_AR, M_AR)
    print(f"  argon at {psig} psig in Provo: ideal {ideal:.1f}, with that Cd {ideal * cd:.1f} std L/min "
          f"= {ideal * cd / STD:.1f} L/min in the box" + ("  (PR 506: 96.7 and 114.6)" if psig == 30 else "  (PR 506: 141.6 in the box)"))
# the flowmeter: an air-scale rotameter reads Q_std x sqrt(SG x P_std / P_meter). The meter sits at the box's pressure plus
# the feed line's drop, so the drop is worked out for the design's bore (Ø7, 2.3 m, K 2.7: fast_track.py:235-237) and
# for the bore of the 3/8 in. x 0.035 in. tube that is listed (7.75 mm).
MU = 2.27e-5
for q_box in (86.0, 20.0):
    q_std = q_box * STD
    m_dot = q_std / 60000 * P_STD * M_AR / (R * T_STD)
    cells = []
    for bore in (7.0e-3, 7.75e-3):
        a = math.pi / 4 * bore ** 2
        rho_l = (P_ROOM + 5000.0) * M_AR / (R * 294.0)
        v = m_dot / (rho_l * a)
        re = m_dot / a * bore / MU
        f = 0.316 / re ** 0.25 if re > 3000 else 64 / re
        drop = (f * 2.3 / bore + 2.7) * 0.5 * rho_l * v ** 2
        p_meter = P_ROOM + 1000.0 + drop
        cells.append(f"Ø{bore * 1e3:g} bore: line drop {drop / 1000:.1f} kPa, reads {q_std / 0.4719 * math.sqrt(1.38 * P_STD / p_meter):.0f} SCFH")
    print(f"  {q_box:.0f} L/min in the box = {q_std:.1f} std L/min = {q_std / 0.4719:.0f} SCFH of argon; " + "; ".join(cells))
print("  PR 506 has 184 and 45: they reproduce on its own Ø7 bore. On the listed tube's 7.75 mm bore the meter reads 2-3 %")
print("  higher at the same flow (4-5 SCFH at the build flow), inside the meter's 2 % of full scale (8 SCFH).")

# ---------------------------------------------------------------------------------------------------------------------
head("10. A blocked exhaust, and the pallet relief (PR 506 wiring/GAS.md section 3)")
for v_l in (23.19, 23.6):
    print(f"  86 L/min into a closed {v_l} L box: {(P_ROOM + 1500) / 100 * 86 / 60 / v_l:.0f} mbar/s if the gas stays at the "
          f"walls' temperature ({GAM_AR * (P_ROOM + 1500) / 100 * 86 / 60 / v_l:.0f} with no heat exchange)  (PR 506: 52)")
print("  so the 18.5 mbar relief is reached in about a third of a second: only a passive relief on the box is fast enough")
SEAT, LAND = 32.0e-3, 1.0e-3
a_seat = math.pi / 4 * (SEAT + LAND) ** 2
print(f"  pallet on a Ø32 seat (mean Ø33): {18.5 * 100 * a_seat / 9.80665 * 1000:.0f} g lifts at 18.5 mbar; "
      f"{100 * a_seat / 9.80665 * 1000:.1f} g per mbar  (PR 506: 161 g, 8.7 g/mbar)")
rho_box = (P_ROOM + 1850) * M_AR / (R * T_ROOM)
v_c = math.sqrt(2 * 1850 / rho_box)
for q_box, label in ((114.6, "the cap"), (141.6, "40 psig")):
    lift = q_box / 60000 / (0.6 * v_c) / (math.pi * SEAT) * 1000
    print(f"  lift to pass {q_box} L/min ({label}) at 18.5 mbar through the curtain, Cd 0.6: {lift:.2f} mm"
          + ("  (PR 506: 0.62)" if q_box == 114.6 else ""))
