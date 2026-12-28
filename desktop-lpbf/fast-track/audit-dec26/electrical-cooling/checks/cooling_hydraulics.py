#!/usr/bin/env python3
"""Audit check (cold pass): loop R's hydraulics, written from scratch (no import from cooling/*.py).

    python cooling_hydraulics.py <out_dir>

Loop R as the Jan 4 change list describes it (shop/jan4-changes/cooling.csv on 499a3a4):
  chiller OUT -> Y-strainer -> Procon 113A140F31BA 250 (positive displacement, 140 GPH)
     -> tee: Aquatrol 55B-50 relief, set 35 psi, back to the chiller's return
     -> tee: the head's branch (needle valve, about 1 L/min)
     -> Gems FS-380 -> flowmeter -> gauge -> laser -> gauge -> return

Questions:
  A. where does the loop run (flow and pressure at the laser's inlet) over the unknowns?
  B. what does the laser see if its line is blocked and the relief works?
  C. what does the laser see if the relief does not open (stuck, set wrong, return line shut)?
  D. how far can the 1/4 hp motor push the pump before it stalls, against the pump's own relief (250 psi)?
  E. the same from Procon's own horsepower table (read after D was run)
  F. what pressure is left at the booster's inlet, for each chiller pump a maker's sheet lists?
  G. with the booster stopped and a check valve piped around it, what does the chiller's pump alone give the laser?
  H. table A again with the flow switch and the meter in the laser's return (the order is not drawn anywhere)
  I. tables A and B again with the relief's rise taken from the maker's capacity table (read after A to C were run)

The loop's order above is my reading: the repo gives no drawing of loop R.

Labels: [sheet] a maker's document read for this audit, [repo] a value the design files give, [est] my estimate.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

BAR = 1e5
PSI = 6894.76
LPM = 1 / 60000.0                      # m3/s per L/min

RHO, MU = 997.8, 0.955e-3              # water at 22 C

# ---- the pump -----------------------------------------------------------------------------------------------------
Q_PUMP = 140 * 3.78541 / 60            # L/min: 140 GPH at 60 Hz [sheet: Procon Dwg 2033, flow code 140] = 8.83
P_INTERNAL_RELIEF = 250 * PSI / BAR    # bar: the "BA 250" in the model number: valve B (solid), spring A
#                                        151-250 psi, set 250 psi [sheet: Procon model number matrix]
SPRING_A_MIN = 151 * PSI / BAR         # bar: the lowest the fitted spring can be set [sheet]

# ---- the external relief ------------------------------------------------------------------------------------------
P_CRACK = 35 * PSI / BAR               # bar [repo: cooling.csv A39]
P_ADJ_MAX = 100 * PSI / BAR            # bar: sellers give 0-100 psi adjustable [seller listings; maker sheet not read]
RISE = [0.10, 0.25, 0.50]              # overpressure at the pump's whole flow, fraction of set [est; not published]

# ---- the laser's line ---------------------------------------------------------------------------------------------
LASER_DP35 = [0.6, 1.2, 2.0]           # bar across the laser at 3.5 L/min [est; IPG publishes no drop]
P_LASER_MIN, P_LASER_MAX, Q_LASER_MIN = 1.5, 3.5, 3.5   # [repo, from IPG's YLR-500-WC sheet; the YLR-1000-K sheet
#                                        read for this audit has the same 1.5-3.5 bar and its own flow]
D_HOSE = 0.0095                        # 3/8 in. ID [repo]
L_SUPPLY, L_RETURN = 2.5, 3.0          # m [repo estimate]
K_FIT = 6.0                            # velocity heads of barbs and bends each way [est]
SWITCH_DP = (0.20, 3.785)              # bar at L/min: FS-380 typical drop [est from Gems' chart, about 3 psi at 1 gpm]
METER_DP = (0.07, 3.785)               # bar at L/min: acrylic variable-area meter [est]
Q_HEAD_NOM = 1.0                       # L/min through the head's needle valve at the normal pressure [repo]

# ---- the motor ----------------------------------------------------------------------------------------------------
P_MOTOR_W = 0.25 * 745.7               # W shaft, service factor 1.0 [sheet: seller's nameplate table for the 4725]
BREAKDOWN = (1.76, 2.58)               # x full-load torque: NEMA MG 1 band for a 1/4 hp 4-pole split-phase motor
#                                        (21.5-31.5 oz-ft against 12.2 oz-ft full load) [standard table, from memory: est]
ETA_PUMP = (0.55, 0.75)                # hydraulic / shaft power, vane pump at these pressures [est]
W_FRICTION = 30.0                      # W lost at zero pressure [est]

# Procon's own table for the 140 GPH Series 1, 2 and 3 pump at 1725 rpm [sheet: Procon pumps catalog, "Capacities and
# Horsepower Series 1, 2 & 3"]: psi -> (GPH, brake horsepower). Read after the estimate above was written, and kept
# beside it as the second, independent way.
PROCON_140 = {50: (143, 0.17), 100: (141, 0.28), 150: (139, 0.40), 200: (137, 0.52), 250: (135, 0.63)}
P_AS_DELIVERED = 50 * PSI / BAR        # bar: Aquatrol's part number ends in the set pressure, 50 psig [sheet: maker's page]

# Read last, after the sweep above was written and run: the maker's own capacity table for this valve.
# "SERIES 51 & 55 CAPACITIES - Water Capacity in Gallons Per Minute at 25% Over Pressure": set psi -> GPM
# [sheet: Aquatrol's 2014 catalog, page 16]
AQUATROL_55 = {10: 3.3, 20: 4.6, 30: 5.7, 40: 6.5, 50: 7.3, 75: 8.9, 100: 10.3}
P_SECOND = 42 * PSI / BAR              # bar: a second relief beside the first, set a little higher (the fix proposed)

# ---- the chiller's own pump, which has to feed the booster's suction ---------------------------------------------
M_WATER = 9.80665 * RHO / BAR          # bar per meter of water
CHILLER_PUMPS = {                      # (head at no flow, m; flow at no head, L/min) [sheet, as named]
    "CW-6000, small pump (older S&A manual)": (12.0, 13.0),
    "CW-6000, next pump up (older S&A manual)": (25.0, 16.0),
    "CW-5200, 30 W pump (seller's manual)": (10.0, 10.0),
    "CW-5200, 55 W pump (seller's manual)": (15.0, 16.0),
    "CW-5200, 88 W pump (seller's manual)": (25.0, 20.0),
}
Q_BOOSTER = PROCON_140[50][0] * 3.78541 / 60   # L/min the booster takes at low pressure [sheet: 143 GPH at 50 psi]
L_SUCTION, K_SUCTION = 1.0, 3.0        # m of hose and velocity heads, chiller outlet to booster inlet [est]
STRAINER_CV = (3.0, 1.5)               # gpm at 1 psi, clean 3/8 in. Y-strainer with a 100 micron screen: best, worst
#                                        [est; the strainer's sheet was not read]
CHECK_CRACK, CHECK_CV = 0.03, 2.0      # bar and gpm at 1 psi: a 3/8 in. spring check valve around the booster [est]
PROCON_LIFT = -6 * 0.3048 * M_WATER    # bar gauge: Procon allows "up to 6 ft" of suction lift [sheet: catalog]
FS380_CLOSES = (0.5 * 3.78541 * 0.8, 0.5 * 3.78541 * 1.2)        # L/min, rising flow: 0.50 gpm +/-20 % [sheet: Gems G-8]
FS380_OPENS_LOW = 0.5 * 3.78541 * 0.8 * 0.8                      # L/min, falling flow, lowest: 20 % differential [sheet]


def hose_dp(q_lpm: float, d: float, length: float, k: float) -> float:
    """bar across a hose: Darcy-Weisbach with Haaland's friction factor (smooth) plus k velocity heads."""
    if q_lpm <= 0:
        return 0.0
    v = q_lpm * LPM / (math.pi * d * d / 4)
    re = RHO * v * d / MU
    f = 64 / re if re < 2300 else (-1.8 * math.log10(6.9 / re)) ** -2
    return (f * length / d + k) * RHO * v * v / 2 / BAR


def quad(q: float, ref: tuple[float, float]) -> float:
    return ref[0] * (q / ref[1]) ** 2


IN_RETURN = False                      # where the flow switch and the meter sit: before the laser, or in its return


def line_dp(q: float, dp35: float) -> tuple[float, float]:
    """(bar from the booster's outlet tee to the return, bar at the laser's inlet gauge) at laser flow q L/min."""
    sw = quad(q, SWITCH_DP) + quad(q, METER_DP)
    upstream = hose_dp(q, D_HOSE, L_SUPPLY, K_FIT) + (0.0 if IN_RETURN else sw)
    inlet = dp35 * (q / 3.5) ** 2 + hose_dp(q, D_HOSE, L_RETURN, K_FIT) + (sw if IN_RETURN else 0.0)
    return upstream + inlet, inlet


def q_laser_at(p_node: float, dp35: float) -> float:
    lo, hi = 0.0, 40.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if line_dp(mid, dp35)[0] < p_node else (lo, mid)
    return lo


def q_relief(p_node: float, p_set: float, rise: float) -> float:
    """L/min through the relief: shut below the set pressure, linear above it, the pump's whole flow at set*(1+rise)."""
    return 0.0 if p_node <= p_set else Q_PUMP * (p_node - p_set) / (p_set * rise)


def solve(dp35: float, p_set: float | None, rise: float, p_head_nom: float, blocked: bool = False):
    """Node pressure where the pump's flow is shared by the relief, the laser's line and the head's branch."""
    def surplus(p):
        ql = 0.0 if blocked else q_laser_at(p, dp35)
        qh = Q_HEAD_NOM * math.sqrt(max(p, 0) / p_head_nom)
        qr = 0.0 if p_set is None else q_relief(p, p_set, rise)
        return ql + qh + qr - Q_PUMP, ql, qh, qr
    lo, hi = 0.0, 60.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if surplus(mid)[0] < 0 else (lo, mid)
    s, ql, qh, qr = surplus(lo)
    return dict(node_bar=lo, laser_lpm=ql, head_lpm=qh, relief_lpm=qr,
                laser_inlet_bar=0.0 if blocked else line_dp(ql, dp35)[1])


def motor_limits():
    out = {}
    for eta in ETA_PUMP:
        cont = (P_MOTOR_W - W_FRICTION) * eta / (Q_PUMP * LPM) / BAR
        stall = [(P_MOTOR_W * b * 0.85 - W_FRICTION) * eta / (Q_PUMP * LPM) / BAR for b in BREAKDOWN]
        out[f"eta {eta:g}"] = dict(continuous_bar=round(cont, 1), stall_bar_low=round(stall[0], 1),
                                   stall_bar_high=round(stall[1], 1))
    return out


def bhp_at(psi: float) -> float:
    """Procon's brake horsepower at a pressure, straight lines between (and beyond) the table's points."""
    xs = sorted(PROCON_140)
    for a, b in zip(xs, xs[1:]):
        if psi <= b or b == xs[-1]:
            return PROCON_140[a][1] + (PROCON_140[b][1] - PROCON_140[a][1]) * (psi - a) / (b - a)
    return PROCON_140[xs[-1]][1]


def psi_at(bhp: float) -> float:
    lo, hi = 0.0, 400.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if bhp_at(mid) < bhp else (lo, mid)
    return lo


def maker_table():
    rated = psi_at(0.25)
    stall = [psi_at(0.25 * b * 0.85) for b in BREAKDOWN]
    return dict(bhp_at_35psi=round(bhp_at(35), 3), W_into_water_at_35psi=round(bhp_at(35) * 745.7),
                psi_at_rated_quarter_hp=round(rated), bar_at_rated_quarter_hp=round(rated * PSI / BAR, 1),
                psi_at_stall=[round(x) for x in stall], bar_at_stall=[round(x * PSI / BAR, 1) for x in stall],
                bhp_at_250psi=PROCON_140[250][1], times_motor_rating_at_250psi=round(PROCON_140[250][1] / 0.25, 1),
                lpm_at_50psi=round(PROCON_140[50][0] * 3.78541 / 60, 2))


def maker_rise(set_psi: float) -> float:
    """Fraction over the set pressure at which the Series 55 passes the booster's whole flow: the maker's capacity at
    25 % over, scaled in a straight line (a valve passes more than that at small lifts, so this is the high side)."""
    xs = sorted(AQUATROL_55)
    for a, b in zip(xs, xs[1:]):
        if set_psi <= b or b == xs[-1]:
            cap = AQUATROL_55[a] + (AQUATROL_55[b] - AQUATROL_55[a]) * (set_psi - a) / (b - a)
            break
    return 0.25 * (Q_PUMP / 3.78541) / cap


def maker_relief_table():
    out = {}
    for label, set_psi in (("set to 35 psi", 35.0), ("as delivered, 50 psi", 50.0), ("a second valve at 42 psi, the first stuck shut", 42.0)):
        rise, p_set = maker_rise(set_psi), set_psi * PSI / BAR
        runs = [solve(dp, p_set, rise, P_CRACK) for dp in LASER_DP35]
        blocked = solve(1.2, p_set, rise, P_CRACK, blocked=True)
        out[label] = dict(rise_pct_at_whole_flow=round(100 * rise, 1),
                          laser_lpm=[round(min(r["laser_lpm"] for r in runs), 2), round(max(r["laser_lpm"] for r in runs), 2)],
                          laser_inlet_bar=[round(min(r["laser_inlet_bar"] for r in runs), 2),
                                           round(max(r["laser_inlet_bar"] for r in runs), 2)],
                          relief_lpm=[round(min(r["relief_lpm"] for r in runs), 2), round(max(r["relief_lpm"] for r in runs), 2)],
                          line_blocked_bar=round(blocked["node_bar"], 2),
                          over_ipg_max=bool(blocked["node_bar"] > P_LASER_MAX or
                                            max(r["laser_inlet_bar"] for r in runs) > P_LASER_MAX))
    return out


def chiller_pump(q: float, head_m: float, q_max: float, shape: str) -> float:
    """bar from the chiller's pump at q L/min. Its curve is not published: a straight line from the head at no flow to
    the flow at no head is the low guess, a parabola through the same two points the high one."""
    x = q / q_max
    return head_m * M_WATER * ((1 - x) if shape == "line" else (1 - x * x))


def cv_dp(q: float, cv: float) -> float:
    return (q / 3.78541 / cv) ** 2 * PSI / BAR


def suction_bar(q: float, pump: tuple[float, float], shape: str, cv: float) -> float:
    """bar gauge at the booster's inlet while q L/min is drawn through the chiller's pump, hose and strainer."""
    return chiller_pump(q, pump[0], pump[1], shape) - hose_dp(q, D_HOSE, L_SUCTION, K_SUCTION) - cv_dp(q, cv)


def bypass_point(pump: tuple[float, float], shape: str, cv: float, dp35: float):
    """Booster stopped, a check valve piped around it: what the chiller's pump alone pushes through the loop."""
    def node(q):
        return suction_bar(q, pump, shape, cv) - CHECK_CRACK - cv_dp(q, CHECK_CV)

    def taken(p):
        return (0.0, 0.0) if p <= 0 else (q_laser_at(p, dp35), Q_HEAD_NOM * math.sqrt(p / P_CRACK))
    lo, hi = 0.0, pump[1] * 1.2
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if sum(taken(node(mid))) > mid else (lo, mid)
    ql, qh = taken(node(lo))
    return node(lo), ql, qh


def suction_tables():
    rows_f, rows_g = [], []
    for name, pump in CHILLER_PUMPS.items():
        best = suction_bar(Q_BOOSTER, pump, "parabola", STRAINER_CV[0])
        worst = suction_bar(Q_BOOSTER, pump, "line", STRAINER_CV[1])
        rows_f.append(dict(pump=name, head_m=pump[0], max_lpm=pump[1], suction_bar_worst=round(worst, 2),
                           suction_bar_best=round(best, 2), under_atmospheric=bool(worst < 0),
                           past_procon_6ft_lift=bool(worst < PROCON_LIFT)))
        for dp in LASER_DP35:
            lo = bypass_point(pump, "line", STRAINER_CV[1], dp)
            hi = bypass_point(pump, "parabola", STRAINER_CV[0], dp)
            state = ("closed for sure" if lo[1] > FS380_CLOSES[1] else
                     "open for sure" if hi[1] < FS380_OPENS_LOW else "either")
            rows_g.append(dict(pump=name, laser_dp35=dp, laser_lpm_low=round(lo[1], 2), laser_lpm_high=round(hi[1], 2),
                               pct_of_ipg_min=[round(100 * lo[1] / Q_LASER_MIN), round(100 * hi[1] / Q_LASER_MIN)],
                               flow_switch=state))
    return rows_f, rows_g


def main(out_dir: str) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    res = dict(inputs=dict(q_pump_lpm=round(Q_PUMP, 2), p_crack_bar=round(P_CRACK, 2),
                           p_internal_relief_bar=round(P_INTERNAL_RELIEF, 1),
                           spring_a_min_bar=round(SPRING_A_MIN, 1), aquatrol_adj_max_bar=round(P_ADJ_MAX, 1)))
    rows_a, rows_b, rows_c = [], [], []
    for dp in LASER_DP35:
        for rise in RISE:
            a = solve(dp, P_CRACK, rise, P_CRACK)
            rows_a.append(dict(laser_dp35=dp, rise=rise, **{k: round(v, 2) for k, v in a.items()},
                               ok=bool(a["laser_lpm"] >= Q_LASER_MIN and
                                       P_LASER_MIN <= a["laser_inlet_bar"] <= P_LASER_MAX)))
    for rise in RISE:
        b = solve(1.2, P_CRACK, rise, P_CRACK, blocked=True)
        rows_b.append(dict(rise=rise, node_bar=round(b["node_bar"], 2), relief_lpm=round(b["relief_lpm"], 2),
                           over_ipg_max=bool(b["node_bar"] > P_LASER_MAX)))
    for dp in LASER_DP35:
        c = solve(dp, None, 0.1, P_CRACK)                       # the relief never opens
        m = solve(dp, P_ADJ_MAX, 0.25, P_CRACK)                 # the relief screwed up to its 100 psi stop
        rows_c.append(dict(laser_dp35=dp, relief_shut_node_bar=round(c["node_bar"], 1),
                           relief_shut_laser_inlet_bar=round(c["laser_inlet_bar"], 1),
                           relief_shut_laser_lpm=round(c["laser_lpm"], 1),
                           relief_at_100psi_laser_inlet_bar=round(m["laser_inlet_bar"], 1),
                           times_ipg_max=round(c["laser_inlet_bar"] / P_LASER_MAX, 1)))
    rows_a2 = []
    for dp in LASER_DP35:
        for rise in (0.10, 0.25):
            a = solve(dp, P_AS_DELIVERED, rise, P_CRACK)
            b = solve(dp, P_AS_DELIVERED, rise, P_CRACK, blocked=True)
            rows_a2.append(dict(laser_dp35=dp, rise=rise, laser_lpm=round(a["laser_lpm"], 2),
                                laser_inlet_bar=round(a["laser_inlet_bar"], 2), blocked_bar=round(b["node_bar"], 2),
                                over_ipg_max=bool(a["laser_inlet_bar"] > P_LASER_MAX or b["node_bar"] > P_LASER_MAX)))
    rows_f, rows_g = suction_tables()
    res["I_relief_from_the_makers_capacity_table"] = maker_relief_table()
    global IN_RETURN
    IN_RETURN = True                                            # the variant: switch and meter after the laser
    rows_h = []
    for dp in LASER_DP35:
        for rise in RISE:
            a = solve(dp, P_CRACK, rise, P_CRACK)
            rows_h.append(dict(laser_dp35=dp, rise=rise, laser_lpm=round(a["laser_lpm"], 2),
                               laser_inlet_bar=round(a["laser_inlet_bar"], 2),
                               ok=bool(a["laser_lpm"] >= Q_LASER_MIN and
                                       P_LASER_MIN <= a["laser_inlet_bar"] <= P_LASER_MAX)))
    h2 = [solve(dp, P_AS_DELIVERED, rise, P_CRACK)["laser_inlet_bar"] for dp in LASER_DP35 for rise in (0.10, 0.25)]
    res["H2_relief_as_delivered_laser_inlet_bar"] = [round(min(h2), 2), round(max(h2), 2)]
    IN_RETURN = False
    res.update(A_normal=rows_a, A2_relief_as_delivered_50psi=rows_a2, B_line_blocked=rows_b,
               C_relief_not_opening=rows_c, D_motor=motor_limits(), E_maker_table=maker_table(),
               F_booster_suction=rows_f, G_booster_stopped_with_check_valve_bypass=rows_g,
               H_switch_and_meter_in_the_return=rows_h)
    res["D_note"] = ("relief shut and the line blocked: the pressure climbs until the pump's own relief opens at "
                     f"{P_INTERNAL_RELIEF:.1f} bar or the motor stalls; the fitted spring cannot be set under "
                     f"{SPRING_A_MIN:.1f} bar")
    (out / "cooling_hydraulics.json").write_text(json.dumps(res, indent=1) + "\n")

    L = ["# Loop R hydraulics, audit check (generated by cooling_hydraulics.py)", "",
         f"Pump {Q_PUMP:.2f} L/min; external relief set {P_CRACK:.2f} bar; the pump's own relief "
         f"{P_INTERNAL_RELIEF:.1f} bar (spring A, {SPRING_A_MIN:.1f} bar at its lowest); IPG's window "
         f"{P_LASER_MIN}-{P_LASER_MAX} bar and {Q_LASER_MIN} L/min.", "",
         "## A. Normal running", "",
         "| laser's drop at 3.5 L/min, bar | relief rise at full flow | laser L/min | laser inlet, bar | relief L/min | head L/min | inside IPG's window |",
         "|---:|---:|---:|---:|---:|---:|---|"]
    for r in rows_a:
        L.append(f"| {r['laser_dp35']} | {int(r['rise'] * 100)} % | {r['laser_lpm']} | {r['laser_inlet_bar']} | "
                 f"{r['relief_lpm']} | {r['head_lpm']} | {'yes' if r['ok'] else 'NO'} |")
    L += ["", "## A2. The relief as delivered (50 psi), before anyone sets it", "",
          "| laser's drop at 3.5 L/min, bar | relief rise at full flow | laser L/min | laser inlet, bar | inlet tee with the line blocked, bar | over IPG's 3.5 bar somewhere |",
          "|---:|---:|---:|---:|---:|---|"]
    for r in rows_a2:
        L.append(f"| {r['laser_dp35']} | {int(r['rise'] * 100)} % | {r['laser_lpm']} | {r['laser_inlet_bar']} | "
                 f"{r['blocked_bar']} | {'YES' if r['over_ipg_max'] else 'no'} |")
    L += ["", "## B. The laser's line blocked, the relief working", "",
          "| relief rise at full flow | pressure at the laser's inlet tee, bar | over IPG's 3.5 bar |", "|---:|---:|---|"]
    for r in rows_b:
        L.append(f"| {int(r['rise'] * 100)} % | {r['node_bar']} | {'YES' if r['over_ipg_max'] else 'no'} |")
    L += ["", "## C. The relief does not open (stuck, set wrong, or its return shut), the laser's line clear", "",
          "| laser's drop at 3.5 L/min, bar | laser inlet, bar | x IPG's 3.5 bar | laser L/min | inlet with the relief at its 100 psi stop, bar |",
          "|---:|---:|---:|---:|---:|"]
    for r in rows_c:
        L.append(f"| {r['laser_dp35']} | {r['relief_shut_laser_inlet_bar']} | {r['times_ipg_max']} | "
                 f"{r['relief_shut_laser_lpm']} | {r['relief_at_100psi_laser_inlet_bar']} |")
    L += ["", "## D. How far the 1/4 hp motor can push", "",
          "| pump efficiency | pressure at the motor's rated power, bar | pressure where it stalls, bar |", "|---|---:|---:|"]
    for k, v in res["D_motor"].items():
        L.append(f"| {k} | {v['continuous_bar']} | {v['stall_bar_low']}-{v['stall_bar_high']} |")
    L += ["", res["D_note"] + ".", ""]
    e = res["E_maker_table"]
    L += ["## E. The same question from Procon's own horsepower table (the second way)", "",
          f"- At 35 psi the 140 GPH pump takes about {e['bhp_at_35psi']} hp: about {e['W_into_water_at_35psi']} W ends in the water.",
          f"- It takes the motor's rated 0.25 hp at about {e['psi_at_rated_quarter_hp']} psi ({e['bar_at_rated_quarter_hp']} bar): the motor "
          "can hold that pressure all day without tripping.",
          f"- It reaches the motor's breakdown torque at about {e['psi_at_stall'][0]}-{e['psi_at_stall'][1]} psi "
          f"({e['bar_at_stall'][0]}-{e['bar_at_stall'][1]} bar).",
          f"- At the pump's own 250 psi relief it would take {e['bhp_at_250psi']} hp, {e['times_motor_rating_at_250psi']} times the motor's rating.",
          f"- Flow at 50 psi: {e['lpm_at_50psi']} L/min.", "",
          "## F. Pressure at the booster's inlet while it runs", "",
          f"The booster draws {Q_BOOSTER:.2f} L/min through the chiller's own pump, {L_SUCTION:g} m of hose and the "
          "strainer (clean). Worst: a straight-line pump curve and a tight strainer. Best: a parabolic curve and an "
          f"open strainer. Procon allows a lift of 6 ft ({PROCON_LIFT:.2f} bar gauge).", "",
          "| chiller pump | head, m | max flow, L/min | inlet, bar gauge, worst | best | under atmospheric | past Procon's lift |",
          "|---|---:|---:|---:|---:|---|---|"]
    for r in rows_f:
        L.append(f"| {r['pump']} | {r['head_m']:g} | {r['max_lpm']:g} | {r['suction_bar_worst']} | {r['suction_bar_best']} | "
                 f"{'possible' if r['under_atmospheric'] else 'no'} | {'possible' if r['past_procon_6ft_lift'] else 'no'} |")
    L += ["", "## G. Booster stopped, with a check valve piped around it: what the chiller's pump alone gives the laser", "",
          f"The FS-380 closes on rising flow at {FS380_CLOSES[0]:.2f}-{FS380_CLOSES[1]:.2f} L/min and opens on falling "
          f"flow no lower than {FS380_OPENS_LOW:.2f} L/min.", "",
          "| chiller pump | laser's drop at 3.5 L/min, bar | laser L/min, low-high | % of IPG's 3.5 L/min | flow switch |",
          "|---|---:|---:|---:|---|"]
    for r in rows_g:
        L.append(f"| {r['pump']} | {r['laser_dp35']} | {r['laser_lpm_low']}-{r['laser_lpm_high']} | "
                 f"{r['pct_of_ipg_min'][0]}-{r['pct_of_ipg_min'][1]} | {r['flow_switch']} |")
    L += ["", "## H. Table A again with the flow switch and the meter in the laser's return", "",
          "| laser's drop at 3.5 L/min, bar | relief rise at full flow | laser L/min | laser inlet, bar | inside IPG's window |",
          "|---:|---:|---:|---:|---|"]
    for r in rows_h:
        L.append(f"| {r['laser_dp35']} | {int(r['rise'] * 100)} % | {r['laser_lpm']} | {r['laser_inlet_bar']} | "
                 f"{'yes' if r['ok'] else 'NO'} |")
    h2 = res["H2_relief_as_delivered_laser_inlet_bar"]
    L += ["", f"With the relief as delivered (50 psi), the switch and meter in the return put {h2[0]}-{h2[1]} bar on the laser's inlet in normal "
          f"running ({'over' if h2[1] > P_LASER_MAX else 'inside'} IPG's {P_LASER_MAX} bar at the top).", ""]
    L += ["## I. The relief's rise taken from the maker's capacity table (read after tables A to C were run)", "",
          "Aquatrol gives the Series 55's water capacity at 25 % over the set pressure. Scaled in a straight line to the "
          "booster's whole flow, that is the rise used here. Switch and meter before the laser, as in table A.", "",
          "| case | rise at the booster's whole flow | laser L/min | laser inlet, bar | relief L/min | line blocked, bar | over IPG's 3.5 bar somewhere |",
          "|---|---:|---:|---:|---:|---:|---|"]
    for k, v in res["I_relief_from_the_makers_capacity_table"].items():
        L.append(f"| {k} | {v['rise_pct_at_whole_flow']} % | {v['laser_lpm'][0]}-{v['laser_lpm'][1]} | "
                 f"{v['laser_inlet_bar'][0]}-{v['laser_inlet_bar'][1]} | {v['relief_lpm'][0]}-{v['relief_lpm'][1]} | "
                 f"{v['line_blocked_bar']} | {'YES' if v['over_ipg_max'] else 'no'} |")
    L.append("")
    (out / "cooling_hydraulics.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")
