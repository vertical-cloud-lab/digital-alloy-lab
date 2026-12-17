"""FT-1's power checks (issue 494): F1 and the 24 V heater bus, the mains branch (circuit B), inrush coordination,
earth leakage and the available fault current, as far as the repo's data goes.

Every input carries its basis: 'source' (a datasheet or code table, named), 'model' (another repo calculation, named)
or 'estimate'. What only Facilities can give (the panel's available fault current, the branch's length and gauge,
whether the receptacle is GFCI-protected) is swept over a range and marked 'Facilities'.

Run:  python desktop-lpbf/fast-track/install/power_calc.py        # writes install/out/power.json, prints the tables
"""
from __future__ import annotations

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"

# ---------------------------------------------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------------------------------------------
V_BUS = 24.0
HEATERS = dict(n=8, w=50.0, zones=2, basis="source: parts.csv H1 (24 V 50 W cartridges), README FT-1T3: 4 in the platen, "
                                         "4 in the block, one SOLO + D1D20 per zone (H2b, H5)")
PSU = dict(name="Mean Well HRP-600-24", rated_a=27.0, limit=(1.05, 1.35), inrush_115=35.0, leak_240=1.2,
           basis="source: Mean Well HRP-600-SPEC (read 2026-12-17): 27 A; overload 105-135 % of rated power, "
                 "constant current limiting; inrush 35 A typ. at 115 VAC cold; leakage < 1.2 mA at 240 VAC")
K_POLE_DC1 = (18.0, "source: control/io-list.csv T-02 (WEG CWBS12, 18 A DC-1 a pole)")
SSR_A = (20.0, "source: parts.csv H2 (Crydom D1D20, 20 A DC)")
# NEC 240.4(D): the largest overcurrent device allowed on small copper conductors (A)
NEC_2404D = {18: 7, 16: 10, 14: 15, 12: 20, 10: 30}
# NEC Chapter 9 Table 8, stranded uncoated copper, ohm per 1000 ft at 75 C; at 20 C by (234.5 + 20) / (234.5 + 75)
R75 = {18: 8.08, 16: 5.08, 14: 3.14, 12: 1.98, 10: 1.24, 8: 0.778}
R20 = {k: v * (234.5 + 20.0) / (234.5 + 75.0) for k, v in R75.items()}
FT_PER_M = 3.28084
DERATE = dict(fuse_load=0.75, cabinet_40c=0.9, basis="estimate: fuses run at <= 75 % of rating at 25 C (makers' usual "
              "application rule), and about 0.9 more at the cabinet's 40-45 C (it runs +20.4 K over the room with every "
              "heater on: cad/out/electrical.md, FT-1)")

# The mains loads on circuit B (cad/out/electrical.md, FT-1, at 115 VAC): warm-up peak and held
MAINS = dict(peak=14.0, held=10.8, basis="model: cad/out/electrical.md (ft_electrical.py check), FT-1 at 115 VAC: "
             "every heater on 14.0 A, held 10.8 A; with the PC (3.0 A max input) and the Zaber supply (2.5 A)")
BUDGET = dict(peak=15.2, rated_sum=24.6, basis="estimate: control/power-budget.csv circuit B (peak load 15.2 A; the "
              "supplies' rated inputs sum to 24.6 A with the PC and monitor)")

# Inrush on switch-on at 115 VAC: datasheet peaks (typ., cold start) and the cabinet breaker each sits behind
INRUSH = [  # (unit, n, peak A, behind, basis)
    ("HRP-600-24 (heater supply)", 1, 35.0, "Q4", "source: Mean Well HRP-600-SPEC"),
    ("SDR-240-24 (24 V control)", 1, 33.0, "Q3", "source: Mean Well SDR-240-SPEC"),
    ("HDR-60-5 (the Pi's 5 V)", 1, 30.0, "Q3", "source: Mean Well HDR-60-SPEC"),
    ("HDR-150-15 (+-15 V for the head)", 2, 35.0, "Q2", "source: Mean Well HDR-150-SPEC"),
]
BREAKERS = {  # name: (In, curve, what, basis)
    "Q1": (20.0, "C", "main, 2-pole", "source: cad/ft_electrical.py (Eaton FAZ-C20-2-NA)"),
    "Q2": (6.0, "C", "+-15 V supplies", "source: cad/ft_electrical.py (FAZ-C6-1-NA)"),
    "Q3": (6.0, "C", "24 V control supply", "source: cad/ft_electrical.py (FAZ-C6-1-NA)"),
    "Q4": (10.0, "C", "heater supply", "source: cad/ft_electrical.py (FAZ-C10-1-NA)"),
}
CURVE = {"B": (3, 5), "C": (5, 10), "D": (10, 20)}   # instantaneous release, multiples of In (IEC 60898-1)
# A capacitive inrush pulse: the bulk capacitor charging through the NTC, about a millisecond (estimate). A magnetic
# release needs about its threshold current for about a half-cycle (8.3 ms at 60 Hz) to act (estimate).
TAU_S, HALF_CYCLE_S = 1.0e-3, 1.0 / 120.0

# Protective-conductor (earth-leakage) current at 120 V: datasheet maxima are given at 240 V; a Y capacitor's current
# scales with the voltage across it, so halve them (estimate). Class II units (HDR) have no PE and add nothing.
LEAK_120 = [  # (unit, n, mA at 120 V, basis)
    ("HRP-600-24", 1, 1.2 / 2, "source: < 1.2 mA at 240 V (Mean Well); halved for 120 V (estimate)"),
    ("SDR-240-24", 1, 1.0 / 2, "source: < 1 mA at 240 V (Mean Well); halved for 120 V (estimate)"),
    ("HDR-150-15, HDR-60-5", 3, 0.0, "source: Class II DIN supplies, no FG terminal (Mean Well)"),
    ("PC with the RTC4 (ATX supply)", 1, 0.75, "estimate: a desktop ATX supply, typically 0.3-0.75 mA at 120 V"),
    ("Zaber PS14S-48V37 (C14 inlet)", 1, 0.25, "estimate: an external Class I adapter"),
    ("PC monitor", 1, 0.25, "estimate"),
]
GFCI_TRIP = (4.0, 6.0, "source: UL 943 Class A GFCI trips between 4 and 6 mA")
TOUCH_LIMIT_MA = (3.5, "source: IEC/UL 61010-1 6.3.2, single-fault touch current 3.5 mA a.c. (PE open)")

# Available fault current: the panel's (Facilities), the branch (Facilities), the machine's cord (repo)
PANEL_AFC_KA = [2.0, 5.0, 10.0, 22.0]              # Facilities: the panel's available fault current (swept)
BRANCH_FT = [10.0, 25.0, 50.0, 100.0]             # Facilities: one-way length panel to receptacle (swept)
CORD_M = (1.0, "source: cad/out/electrical.md: 0.86 m needed, 3 m stock; 1 m used here")


def f1_design():
    I = HEATERS["n"] * HEATERS["w"] / V_BUS
    Iz = I / HEATERS["zones"]
    lim = (PSU["rated_a"] * PSU["limit"][0], PSU["rated_a"] * PSU["limit"][1])
    eff = DERATE["fuse_load"] * DERATE["cabinet_40c"]
    rows = []
    for rating in (15.0, 20.0, 25.0, 30.0):
        rows.append(dict(fuse_a=rating, load_a=round(I, 2), ratio=round(I / rating, 3),
                         derated_ok=I <= rating * eff + 1e-9, min_awg=max(k for k, v in NEC_2404D.items() if v >= rating)
                         if rating <= 30 else None))
    zone_fuse = 13.0          # FAZ-C13-1-NA: the 13 A size protects 14 AWG (15 A) and carries 8.33 A at 64 %
    # voltage drop: 1 m of 10 AWG bus each way, 1.5 m of 14 AWG per zone each way, at 75 C
    dv_bus = I * 2 * 1.0 * FT_PER_M * R75[10] / 1000
    dv_zone = Iz * 2 * 1.5 * FT_PER_M * R75[14] / 1000
    return dict(load_a=round(I, 2), zone_a=round(Iz, 2), psu_limit_a=[round(x, 1) for x in lim], table=rows,
                chosen=dict(F1=25.0, F1_part="Eaton FAZ-C25-1-NA", F1_awg=10, F1a_F1b=zone_fuse,
                            F1a_F1b_part="2 x Eaton FAZ-C13-1-NA", dc_rating="48 VDC a pole, 10 kAIC at 48 VDC "
                            "(source: AutomationDirect's FAZ-NA spec sheet, eatonfazna.pdf, read 2026-12-17)", zone_awg=14,
                            k_pole_use=round(Iz / K_POLE_DC1[0], 2), k_pole_use_if_one_pole=round(I / K_POLE_DC1[0], 2),
                            ssr_use=round(Iz / SSR_A[0], 2), bus_10awg_ampacity_90c_a=40,
                            dv_bus_v=round(dv_bus, 3), dv_zone_v=round(dv_zone, 3),
                            heater_power_loss_pct=round(100 * (1 - ((V_BUS - dv_bus - dv_zone) / V_BUS) ** 2), 2)),
                basis=[HEATERS["basis"], PSU["basis"], K_POLE_DC1[1], SSR_A[1], "source: NEC 240.4(D)",
                       "source: NEC Ch. 9 Table 8", DERATE["basis"],
                       "source: NEC Table 310.16, 10 AWG copper 90 C column 40 A (the bus must carry the supply's "
                       "current limit, 36.5 A at most, while F1 takes its time)"])


def inrush():
    out = []
    per = {}
    for nm, n, pk, q, b in INRUSH:
        per.setdefault(q, []).append((nm, n, pk))
    for q, units in sorted(per.items()):
        In, cv, what, _ = BREAKERS[q]
        lo, hi = CURVE[cv]
        peak = sum(n * pk for _, n, pk in units)
        i2t_in = sum(n * pk ** 2 * TAU_S / 2 for _, n, pk in units)        # exponential decay: I^2 tau / 2
        i2t_trip = (lo * In) ** 2 * HALF_CYCLE_S                            # the release's threshold over a half-cycle
        out.append(dict(breaker=q, In=In, curve=cv, what=what, units=[f"{n} x {nm}" for nm, n, _ in units],
                        peak_sum_a=peak, release_a=[lo * In, hi * In], peak_over_release_low=round(peak / (lo * In), 2),
                        i2t_inrush=round(i2t_in, 2), i2t_release=round(i2t_trip, 1),
                        margin_i2t=round(i2t_trip / i2t_in, 1)))
    In, cv, _, _ = BREAKERS["Q1"]
    lo, hi = CURVE[cv]
    peak = sum(n * pk for _, n, pk, _, _ in INRUSH)
    i2t_in = sum(n * pk ** 2 * TAU_S / 2 for _, n, pk, _, _ in INRUSH)
    out.append(dict(breaker="Q1", In=In, curve=cv, what="main, every supply at once", units=["all of the above"],
                    peak_sum_a=peak, release_a=[lo * In, hi * In], peak_over_release_low=round(peak / (lo * In), 2),
                    i2t_inrush=round(i2t_in, 2), i2t_release=round((lo * In) ** 2 * HALF_CYCLE_S, 1),
                    margin_i2t=round((lo * In) ** 2 * HALF_CYCLE_S / i2t_in, 1)))
    # the branch breaker in the panel (15 or 20 A, thermal-magnetic; instantaneous typically 10-20 x: estimate)
    for br in (15.0, 20.0):
        out.append(dict(breaker=f"panel {br:.0f} A (Facilities)", In=br, curve="thermal-magnetic, est. 10-20 x",
                        what="circuit B's branch", units=["the cabinet (Q1 closed, Q2-Q4 closed)"], peak_sum_a=peak,
                        release_a=[10 * br, 20 * br], peak_over_release_low=round(peak / (10 * br), 2),
                        i2t_inrush=round(i2t_in, 2), i2t_release=round((10 * br) ** 2 * HALF_CYCLE_S, 1),
                        margin_i2t=round((10 * br) ** 2 * HALF_CYCLE_S / i2t_in, 1)))
    return out


def leakage():
    tot = sum(n * ma for _, n, ma, _ in LEAK_120)
    return dict(rows=[dict(unit=u, n=n, ma_each=round(ma, 3), basis=b) for u, n, ma, b in LEAK_120],
                total_ma=round(tot, 2), gfci=GFCI_TRIP, touch_limit=TOUCH_LIMIT_MA,
                margin_to_gfci_low_ma=round(GFCI_TRIP[0] - tot, 2),
                share_of_gfci_low=round(tot / GFCI_TRIP[0], 2))


def fault_current():
    V = 120.0
    rows = []
    for afc in PANEL_AFC_KA:
        z_src = V / (afc * 1e3)                                  # line-neutral source impedance at the panel (resistive est.)
        for L in BRANCH_FT:
            for awg in (14, 12):
                zb20 = 2 * L * R20[awg] / 1000
                zb75 = 2 * L * R75[awg] / 1000
                zc20 = 2 * CORD_M[0] * FT_PER_M * R20[14] / 1000
                zc75 = 2 * CORD_M[0] * FT_PER_M * R75[14] / 1000
                imax = V / (z_src + zb20 + zc20)                 # cold conductors: the most current (interrupting duty)
                imin = V / (z_src + zb75 + zc75)                 # hot conductors: the least (does Q1 trip magnetically?)
                rows.append(dict(panel_ka=afc, branch_ft=L, branch_awg=awg, at_q1_max_a=round(imax), at_q1_min_a=round(imin),
                                 q1_magnetic_sure=imin >= CURVE["C"][1] * BREAKERS["Q1"][0]))
    return dict(V=V, rows=rows, cord=CORD_M, upper_bound_a=round(max(r["at_q1_max_a"] for r in rows)),
                basis=["Facilities: the panel's available fault current and the branch's length and gauge (swept here)",
                       "source: NEC Ch. 9 Table 8 resistances", "estimate: the source impedance taken resistive and "
                       "line-to-neutral equal to V / AFC (an upper bound on current: reactance and the neutral's "
                       "share would lower it)"])


def main():
    OUT.mkdir(exist_ok=True)
    R = dict(f1=f1_design(), mains=dict(MAINS, budget=BUDGET), inrush=inrush(), leakage=leakage(),
             fault=fault_current())
    (OUT / "power.json").write_text(json.dumps(R, indent=1))
    f = R["f1"]
    print(f"Heater bus: {f['load_a']} A ({f['zone_a']} A a zone); supply limits at {f['psu_limit_a']} A")
    print("| F1 | Load / rating | Within the 0.75 x 0.9 derating | Smallest wire (NEC 240.4(D)) |")
    print("|---|---|---|---|")
    for r in f["table"]:
        print(f"| {r['fuse_a']:.0f} A | {r['ratio']:.2f} | {'yes' if r['derated_ok'] else 'no'} | {r['min_awg']} AWG |")
    print("chosen:", f["chosen"])
    print("\n| Breaker | Units | Inrush peak sum (A) | Instantaneous release (A) | Peak / release | I2t inrush / release (A2s) | Margin |")
    print("|---|---|---|---|---|---|---|")
    for r in R["inrush"]:
        print(f"| {r['breaker']} ({r['curve']}{r['In']:.0f}) | {'; '.join(r['units'])} | {r['peak_sum_a']:.0f} | "
              f"{r['release_a'][0]:.0f}-{r['release_a'][1]:.0f} | {r['peak_over_release_low']:.2f} | "
              f"{r['i2t_inrush']:.2f} / {r['i2t_release']:.0f} | {r['margin_i2t']:.0f} |")
    L = R["leakage"]
    print(f"\nLeakage at 120 V: {L['total_ma']} mA; GFCI trips 4-6 mA: {L['share_of_gfci_low']:.0%} of its low end")
    F = R["fault"]
    print("\n| Panel AFC (kA) | Branch (ft, AWG) | At Q1, cold (A) | At Q1, hot (A) | Q1 trips magnetically (>= 200 A) |")
    print("|---|---|---|---|---|")
    for r in F["rows"]:
        print(f"| {r['panel_ka']:g} | {r['branch_ft']:.0f}, {r['branch_awg']} | {r['at_q1_max_a']:,} | {r['at_q1_min_a']:,} | "
              f"{'yes' if r['q1_magnetic_sure'] else 'not sure'} |")
    print("upper bound at Q1:", F["upper_bound_a"], "A")


if __name__ == "__main__":
    main()
