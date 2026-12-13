"""FT-1's argon: the option table (issue 426, step 5).

One row for each way to run FT-1T3's gas: once-through as drawn, PR 397's recipe, each cheaper once-through fix, a
liquid cylinder, an ejector, and the recirculating loop with two kinds of blower. Columns: argon a build (std m3),
cost a build at the sourced prices, capital, lead time and weeks added to the first print, O2 (and water) at the bed,
and safety. It reads, and doesn't repeat:

  - fast_track.py: the T3 build (4.1 h, laser on 80 %), the purge and cool-down, the standard-volume factor at Provo;
  - loop.py (step 2): the loop's argon, O2 and water;
  - out/argon/cfd/fixes.csv (step 3) and PR 397's own 2D base case: the flow each nozzle change needs;
  - argon_prices.csv (step 4): sourced cylinder and liquid prices, by row id;
  - parts.csv: the loop's parts (G11*, added for this issue), and the existing gas parts.

    /tmp/venv/bin/python desktop-lpbf/fast-track/analysis/argon/options.py   # -> analysis/out/argon/options.{md,csv,json}

Prices in the prose of the README are rounded to $500 (equipment) and $10 (argon a build); the tables here keep
one more digit so the rounding can be checked.
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FT = HERE.parents[1]                                          # desktop-lpbf/fast-track
sys.path.insert(0, str(FT))
sys.path.insert(0, str(HERE))
import fast_track as ft  # noqa: E402
import loop as L  # noqa: E402

OUT = FT / "analysis" / "out" / "argon"
CFD_CSV = OUT / "cfd" / "fixes.csv"
PR397 = FT.parent / "pareto" / "gas-cfd"
STD = ft.t3_std_factor()                                      # box m3 (+10 mbar, 25 C, Provo) -> std m3 (1 atm, 70 F)

# --------------------------------------------------------------------------------------------------
# 1. Prices ($ per std m3), from argon_prices.csv rows
# --------------------------------------------------------------------------------------------------
PRICES = {r["id"]: r for r in csv.DictReader(open(HERE / "argon_prices.csv", newline=""))}
M3_SIZE200, M3_SIZE300, M3_LIQ180 = 7.08, 9.51, 138.3          # std m3 a cylinder (Airgas pages, rows UT-11, UT-07, UT-10)
RENT_DAYS = 30                                                # a cylinder is on rent about a month (estimate)


def _fees(row):
    t = row["fees_or_rental"]
    rent = float(re.search(r"Rental \$([\d.]+)/day", t).group(1))
    haz = float(re.search(r"hazmat \$([\d.]+)/delivery", t).group(1))
    dlv = float(re.search(r"delivery \$([\d.]+)/delivery", t).group(1))
    return rent, haz + dlv


def cyl_price(rid, per_delivery=2, m3=M3_SIZE300):
    """$ per std m3 for a cylinder on an E&I/Airgas row: the gas, a month's rental, and the delivery and hazmat
    charges shared by the cylinders on one delivery."""
    r = PRICES[rid]
    rent, trip = _fees(r)
    return (float(r["price_usd"]) + RENT_DAYS * rent + trip / per_delivery) / m3


PRICE = {
    "low": (float(PRICES["UT-01"]["price_usd"]) / M3_SIZE200,
            "industrial, size 200, gas only: the University of Utah's Airgas price (UT-01), the only Utah price found"),
    "industrial": (cyl_price("NAT-EI-02"),
                   "industrial size 300 on E&I's Airgas contract, Tier 2 (NAT-EI-02), with a month's rental and the "
                   "delivery and hazmat charges shared by two cylinders"),
    "prepurified": (cyl_price("NAT-EI-05"), "prepurified 4.8 size 300, the same terms (NAT-EI-05)"),
    "UHP": (cyl_price("NAT-EI-04"), "UHP 5.0 size 300, the same terms (NAT-EI-04): the grade parts.csv G2 names"),
    "high": (cyl_price("NAT-EI-04", per_delivery=1), "UHP 5.0 size 300 delivered one at a time (NAT-EI-04)"),
}
TYPICAL = ("industrial", "UHP")                                # the two prices the option table shows
LIQ = dict(row="NAT-EI-08", m3=M3_LIQ180, boil_m3_day=ft.DEWAR[1] * ft.DEWAR[3] / 100)   # 180 L industrial, Tier 2
BUILDS_A_MONTH = (4, 8)                                       # one or two T3 builds a week (estimate)


def liquid_per_build(std_m3_build, builds):
    """$ a build from a rented 180 L liquid cylinder: the fills a month needs (the builds' gas plus a month of
    normal evaporation, which a liquid cylinder loses whenever nothing draws on it: Chart's 1.3 %/day), a month's
    rental, and one delivery and hazmat charge a fill."""
    r = PRICES[LIQ["row"]]
    rent, trip = _fees(r)
    gas = builds * std_m3_build + RENT_DAYS * LIQ["boil_m3_day"]
    fills = gas / LIQ["m3"]
    return (fills * (float(r["price_usd"]) + trip) + RENT_DAYS * rent) / builds


# --------------------------------------------------------------------------------------------------
# 2. The flow each nozzle change needs, from the 2D cases (step 3) against PR 397's 2D base
# --------------------------------------------------------------------------------------------------
RUN_BASE = 110.0             # L/min: PR 397's run flow for its T3 recipe; its 3D study puts the slowest point of the
                             # plate at 2.53-2.59 m/s there (out/studies/OPT_T3_110.json, README item 3)
TAU_3D_BASE = 0.094          # Pa: OPT_T3_110's plate peak on its finest (medium) mesh (README's mesh table)
TAU_LIFT = 0.118             # Pa: where 63 µm powder lifts (PR 397's limit)
V_TARGET = 2.5               # m/s over the plate (gas-flow.md; Reijonen 2020 via the Edison design review)


def cfd_rows():
    rows = list(csv.DictReader(open(CFD_CSV, newline="")))
    for r in rows:
        for k in ("argon_L_min", "sheet_mean_3mm_m_s", "sheet_min_3mm_m_s", "tau_max_plate_Pa", "slot_h_mm",
                  "slot_w_mm"):
            r[k] = float(r[k])
    return rows


def _fit_tau(cases):
    """tau = a q^n by least squares in logs (n = 1.5 if there is one case)."""
    xs = [math.log(c["argon_L_min"]) for c in cases]
    ys = [math.log(c["tau_max_plate_Pa"]) for c in cases]
    if len(cases) == 1:
        n = 1.5
    else:
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        n = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    a = math.exp(sum(y - n * x for x, y in zip(xs, ys)) / len(xs))
    return a, n


def nozzle_change(rows, pick, runs_base):
    """The run flow for a changed nozzle: PR 397's 110 L/min scaled by the base's sheet speed per L/min over the
    change's (the sheet moves one for one with the flow: PR 397's tolerance study), on the mean and on the slowest
    point; and the plate's peak shear there, 2D fitted and scaled to 3D by PR 397's own 3D/2D ratio at 110 L/min."""
    base = [r for r in rows if r["case"].startswith("tol_T3_base") or r["case"] in ("T3_h5_q80", "T3_h5_q88")]
    k_base = (sum(r["sheet_mean_3mm_m_s"] / r["argon_L_min"] for r in base) / len(base),
              sum(r["sheet_min_3mm_m_s"] / r["argon_L_min"] for r in base) / len(base))
    a_b, n_b = _fit_tau(base)
    r3d = TAU_3D_BASE / (a_b * runs_base ** n_b)
    cs = [r for r in rows if pick(r)]
    k = (sum(r["sheet_mean_3mm_m_s"] / r["argon_L_min"] for r in cs) / len(cs),
         sum(r["sheet_min_3mm_m_s"] / r["argon_L_min"] for r in cs) / len(cs))
    q = sorted(runs_base * kb / kc for kb, kc in zip(k_base, k))
    a, n = _fit_tau(cs)
    tau3d = [a * x ** n * r3d for x in q]
    return dict(q_run=q, tau_3d=tau3d, n=n, r3d=r3d, cases=[r["case"] for r in cs])


def bar_along_3d(rows):
    """One bar along the flow, from the 3D cases directly: the flow that puts the slowest point at 2.5 m/s, and
    the peak there (coarse mesh, +3-5 % to the fine mesh, PR 397's studies)."""
    out = []
    for r in rows:
        if r["case"].startswith("BAR1L3D"):
            q = r["argon_L_min"] * V_TARGET / r["sheet_min_3mm_m_s"]
            tau = r["tau_max_plate_Pa"] * (q / r["argon_L_min"]) ** 1.5
            out.append(dict(case=r["case"], slot=f"{r['slot_w_mm']:g} x {r['slot_h_mm']:g} mm", q=q,
                            q_run=r["argon_L_min"], tau=(tau * 1.03, tau * 1.05),
                            tau_at_run=(r["tau_max_plate_Pa"] * 1.03, r["tau_max_plate_Pa"] * 1.05)))
    return out


# --------------------------------------------------------------------------------------------------
# 3. Argon a build (std m3)
# --------------------------------------------------------------------------------------------------
T = ft.T3_BUILD_H
RECOAT_S = 2.6                # s a layer with the laser off: the recoat (control/README.md §7)
LAYER_S = RECOAT_S / (1 - ft.T3_LASING)    # 13 s a T3 layer if the laser is on 80 % of it
HOLD_S, SETTLE_S = 0.3, 0.5   # per-layer switching: full flow kept 0.3 s after the scan (the plume), and back on
                              # 0.5 s before the next (ftctl's scan_hold_s and layer_settle_s: waits it adds to each
                              # layer, not time taken out of the recoat; estimates)
LOW_LPM = 5.0                 # ftctl's ARGON_LOW once-through (Gas.idle_flow_Lpm), which row H switches to


def once_through(q, full_share=ft.T3_LASING, runs=1, build_h=T, low_lpm=ft.T3_DWELL_LPM):
    d = L.once_through_per_build(q, build_h=build_h, lasing=full_share, dwell_lpm=low_lpm)
    return [x * STD * runs for x in d["total"]]


def one_bar_runs(q):
    """Three bars one at a time: three runs, each with all the layers (the recoats) and a third of the scanning,
    each with its own purge and cool-down."""
    lase = T * ft.T3_LASING / 3
    h = lase + T * (1 - ft.T3_LASING)
    return once_through(q, full_share=lase / h, runs=3, build_h=h), 3 * h


LOOP_GAS_L = ft.GAS_L + sum(L.LOOP_EXTRA_L.values())
BLEED, BOOST_SHARE = 2.0, 0.05


def loop_argon(bleed=BLEED, boost_share=BOOST_SHARE):
    d = L.argon_per_build(bleed, LOOP_GAS_L, T, boost_share=boost_share)
    return [x * STD for x in d["total"]]


EJECTOR_MAKEUP_STD = {"T3": (26.0, 38.0), "D40": (11.0, 13.0)}  # std L/min: research/ejectors.md (Piab Si32-3, Anver
                                                                # MSP025 curves, argon-corrected)


# --------------------------------------------------------------------------------------------------
# 4. Capital, from parts.csv (the loop's rows are G11-G11m, added for this issue; G11k-G11m, the dryer, its
# dew-point transmitter and two pressure gauges, after Edison's review)
# --------------------------------------------------------------------------------------------------
PARTS = {r["id"]: r for r in csv.DictReader(open(FT / "parts.csv", newline=""))}
LOOP_COMMON = {"G11c": 1, "G11d": 1, "G11e": 1, "G11f": 1, "G11g": 1, "G11h": 1, "G11i": 1, "G11k": 1, "G11l": 1,
               "G11m": 1}
LOOP_BLOWER = {"gas-tight side-channel (Becker VASF)": {"G11": 1},
               "canned 24 V blower (Micronel U65HN)": {"G11a": 1, "G11b": 1, "G11e": 2}}
# (the canned blower's G11e: 2 replaces LOOP_COMMON's 1: the cooler, and the can's after-cooler; loop.md's dryer section)
EJECTOR_IDS = {"G11j": 1}


def capital(ids):
    lo = sum(float(PARTS[i]["unit_low"]) * n for i, n in ids.items() if i in PARTS)
    hi = sum(float(PARTS[i]["unit_high"]) * n for i, n in ids.items() if i in PARTS)
    missing = [i for i in ids if i not in PARTS]
    return lo, hi, missing


# --------------------------------------------------------------------------------------------------
# 5. O2 and water at the bed
# --------------------------------------------------------------------------------------------------
def o2_ppm(q_lpm, o2_in_ml_min):
    return L.AR_O2 + o2_in_ml_min / (q_lpm * 1000) * 1e6


def bed_gas():
    box, loop_joints, _ = L.o2_sources()
    tight = box["tight: sponge gasket and FKM permeation"]
    worst = box["3 µm gap along the whole seam, +5 mbar (the worst size)"]
    w_loop = L.water(BLEED, T)
    w_once = L.water(RUN_BASE, T)
    src = L.h2o_source_ml_min(T)                    # the dryer (G11k) takes the whole loop flow at a 1 ppm outlet
    return dict(
        tight_mL_min=tight, worst_mL_min=worst, loop_joints_mL_min=loop_joints,
        once_o2=(o2_ppm(ft.T3_LPM, tight), o2_ppm(ft.T3_LPM, worst)),
        loop_o2=(o2_ppm(BLEED, tight + loop_joints), o2_ppm(BLEED, worst + loop_joints)),
        loop_h2o=(min(w_loop[50]), max(w_loop[150])), once_h2o=(min(w_once[50]), max(w_once[150])),
        loop_frost=(L.frost_point_C(min(w_loop[50])), L.frost_point_C(max(w_loop[150]))),
        dried_h2o=(min(L.h2o_dried(BLEED, RUN_BASE, 1.0, s) for s in src[50]),
                   max(L.h2o_dried(BLEED, RUN_BASE, 1.0, s) for s in src[150])),
    )


# --------------------------------------------------------------------------------------------------
# 6. The table
# --------------------------------------------------------------------------------------------------
def rng(a, b, f="{:.1f}"):
    return f.format(a) if f.format(a) == f.format(b) else f"{f.format(a)}-{f.format(b)}"


def usd(x):
    return f"${x:,.0f}"


def build():
    rows = cfd_rows()
    g = bed_gas()
    p_ind, p_uhp = PRICE["industrial"][0], PRICE["UHP"][0]
    p_lo, p_hi = PRICE["low"][0], PRICE["high"][0]
    h4 = nozzle_change(rows, lambda r: r["case"].startswith("T3_h4"), RUN_BASE)
    h3 = nozzle_change(rows, lambda r: r["case"].startswith("T3_h3"), RUN_BASE)
    h2 = nozzle_change(rows, lambda r: r["case"].startswith("T3_h2"), RUN_BASE)
    bar1 = nozzle_change(rows, lambda r: r["case"].startswith("BAR1_h5"), RUN_BASE)
    along = bar_along_3d(rows)
    a29 = next(a for a in along if "w29" in a["case"])
    q20 = RUN_BASE * 2.0 / V_TARGET
    extra = (HOLD_S + SETTLE_S) / LAYER_S                 # each layer gets this much longer with the switching
    switch_share = (ft.T3_LASING + extra) / (1 + extra)   # the full flow's share of that longer build
    ej = [q / STD for q in EJECTOR_MAKEUP_STD["T3"]]
    cap_b = capital({**LOOP_COMMON, **LOOP_BLOWER["gas-tight side-channel (Becker VASF)"]})
    cap_c = capital({**LOOP_COMMON, **LOOP_BLOWER["canned 24 V blower (Micronel U65HN)"]})
    cap_e = capital({**{k: v for k, v in LOOP_COMMON.items() if k not in ("G11e", "G11k", "G11l", "G11m")},
                     **EJECTOR_IDS})
    # no cooler (the ejector takes the 36-45 C return as it is; Piab: -10 to 80 C) and no dryer (its 26-38 L/min of
    # fresh argon flushes the water as once-through does)
    once_safety = ("all of it goes to the exhaust; a supply hose off puts up to the full flow in the room "
                   "(S4 trips K4, which shuts both argon valves); nothing new to fail")
    loop_safety = ("2 L/min goes to the exhaust (50 times less); the blower stopping, a hose off, or a blocked "
                   "supply or return each end with the laser off (new: LOOP_FLOW_OK, BOX_P_OK; as now: O2_HIGH); "
                   "the O2 interlock, the relief (E6) and the room monitor (S4, K4) unchanged; K4 also stops the "
                   "blower; at most the loop's 30 L reaches the room at once. Before the first Al build: a dust "
                   "hazard analysis (NFPA 484/652), bonding across every joint, and a way to change the HEPA "
                   "without its catch meeting air (Edison's review)")
    opts = []

    def add(key, name, m3, cap, lead, weeks, o2, safety, notes="", liquid=None, hours=T):
        lo, hi = m3
        r = dict(key=key, option=name, argon_std_m3=rng(lo, hi), cylinders=rng(lo / ft.CYLINDER_M3, hi / ft.CYLINDER_M3),
                 usd_industrial=rng(lo * p_ind, hi * p_ind, "{:.0f}"), usd_uhp=rng(lo * p_uhp, hi * p_uhp, "{:.0f}"),
                 usd_range=f"{lo * p_lo:.0f}-{hi * p_hi:.0f}", capital=cap, lead=lead, weeks_added=weeks,
                 o2_at_bed=o2, safety=safety, machine_h=f"{hours:.1f}", notes=notes, m3=(lo, hi))
        if liquid:
            r["usd_industrial"] = liquid
            r["usd_uhp"] = "-"
            r["usd_range"] = "-"
        opts.append(r)

    o2_once = f"<{max(g['once_o2']) + 1:.0f} ppm O2 once purged; H2O {rng(*g['once_h2o'], '{:.0f}')} ppm"
    base110 = once_through(RUN_BASE)

    def ot(q_lo, q_hi, **kw):                     # a flow range -> (low purge at q_lo, high purge at q_hi)
        return once_through(q_lo, **kw)[0], once_through(q_hi, **kw)[1]

    w_ej = L.water(ej[1], T), L.water(ej[0], T)
    o2_ej = (f"<{o2_ppm(ej[0], g['worst_mL_min']) + 1:.0f} ppm O2; H2O "
             f"{rng(min(w_ej[0][50]), max(w_ej[1][150]), '{:.0f}')} ppm")
    add("A", f"Once-through as drawn: {ft.T3_LPM:g} L/min, 2 L/min between scans (fast_track.py's count)",
        tuple(ft.argon_t3()["std_m3"]), "$0 (in parts.csv)", "-", "0", o2_once, once_safety,
        "the issue's 15 std m3; below PR 397's 100-110 L/min for its recipe")
    add("A'", f"Once-through as ftctl runs it today: {ft.T3_LPM:g} L/min through the recoats too",
        once_through(ft.T3_LPM, full_share=1.0), "$0", "-", "0", o2_once, once_safety,
        "with argon_low_between_scans off (the default) ftctl drops to ARGON_LOW only in thermal dwells "
        "(supervisor.dwell), not between scans")
    add("B", f"PR 397's recipe, run at {RUN_BASE:g} L/min (128 x 5 mm slot)", base110, "about $300 (PR 397's stack)",
        "about 1 week (PR 397)", "0 if cut with the other parts", o2_once, once_safety,
        "what FT-1T3 will burn with PR 397's nozzle; the reference for the fixes below")
    add("C", f"B at 2.0 m/s instead of 2.5 m/s: {q20:.0f} L/min", once_through(q20), "$0",
        "two A/B test builds", "0 (test after the first print)", o2_once, once_safety,
        "allowed only by FT-1's own density test (analysis/argon/README.md, the 2.0 m/s question)")
    add("D", f"B with a 4 mm slot: {rng(*h4['q_run'], '{:.0f}')} L/min",
        ot(*h4["q_run"]), "$0 if cut 4 mm now; about $300 later", "about 1 week", "0",
        o2_once, once_safety,
        f"3D peak shear {rng(*h4['tau_3d'], '{:.3f}')} Pa against the 0.118 Pa lift threshold (estimate): a slot "
        "cut 0.5 mm narrow adds about 15 % (PR 397's tolerance study) and passes it")
    add("E", f"B with a 3 mm slot: {rng(*h3['q_run'], '{:.0f}')} L/min (rejected)",
        ot(*h3["q_run"]), "about $300", "about 1 week", "-", o2_once, once_safety,
        f"3D peak shear {rng(*h3['tau_3d'], '{:.3f}')} Pa: over the lift threshold")
    bar_m3 = (one_bar_runs(bar1["q_run"][0])[0][0], one_bar_runs(bar1["q_run"][1])[0][1])
    bar_h = one_bar_runs(bar1["q_run"][0])[1]
    add("F", f"One bar at a time, across the flow: {rng(*bar1['q_run'], '{:.0f}')} L/min, three runs (rejected)",
        bar_m3, "$0", "-", "-", o2_once, once_safety, "three purges and cool-downs eat the 6-13 % of flow saved",
        hours=bar_h)
    along_m3 = (one_bar_runs(a29["q"])[0][0], one_bar_runs(a29["q_run"])[0][1])
    along_h = one_bar_runs(a29["q"])[1]
    add("G", f"One bar at a time, along the flow: a 29 x 8 mm slot at {a29['q']:.0f}-{a29['q_run']:.0f} L/min, "
        "three runs", along_m3, "about $300 (a new stack)", "about 1 week", "0 (not for the first print)", o2_once,
        once_safety, f"3D peak {rng(*a29['tau_at_run'], '{:.3f}')} Pa: at the lift threshold; three runs, a new plate "
        "layout", hours=along_h)
    h_on = once_through(RUN_BASE, full_share=switch_share, build_h=T * (1 + extra), low_lpm=LOW_LPM)
    h_off = once_through(RUN_BASE, full_share=1.0)
    add("H", "Low flow whenever the laser is off, per layer, with real switching times (ftctl's "
        "argon_low_between_scans, added here and off by default)", h_on, "$0 (software)",
        "a bench test of the sheet's return", "0", o2_once, once_safety,
        f"at {RUN_BASE:g} L/min: {rng(*h_on)} std m3 with a 0.3 s hold after each scan and a 0.5 s settle before "
        f"the next, which make the build {extra:.0%} longer (the full flow {switch_share:.0%} of it, ARGON_LOW's "
        f"{LOW_LPM:g} L/min the rest), against {rng(*h_off)} as ftctl runs today; fast_track.py's count (B) assumes "
        f"instant switching at {ft.T3_DWELL_LPM:g} L/min", hours=T * (1 + extra))
    liq = "; ".join(f"{usd(liquid_per_build(sum(base110) / 2, n))} at {n} builds a month" for n in BUILDS_A_MONTH)
    add("I", f"B from a 180 L liquid cylinder (industrial, rented)", base110, "$0 (rented)",
        "about 1 week (supplier); EHS O2-deficiency review", "0 if ordered now", o2_once,
        "as B, plus 138 std m3 of argon in one vessel in the room, which vents about 1.8 std m3 a day while idle: "
        "needs EHS's review", f"rental, fills and evaporation: {liq}", liquid=liq)
    add("J", f"Partial recirculation with an ejector: {rng(*EJECTOR_MAKEUP_STD['T3'], '{:.0f}')} std L/min make-up",
        ot(*ej), f"{usd(cap_e[0])}-{usd(cap_e[1])}", "1-3 weeks (estimate)",
        "0 (after the first print)", o2_ej,
        "26-38 L/min to the exhaust; no moving parts; the sheet stops if the motive gas does (needs LOOP_FLOW_OK)",
        "the loop's plumbing with an ejector for the blower: research/ejectors.md")
    o2_loop = (f"{rng(*g['loop_o2'], '{:.0f}')} ppm O2 at the 2 L/min bleed (make-up adds argon above the set point); "
               f"H2O {rng(*g['dried_h2o'], '{:.0f}')} ppm with the dryer (G11k) at a 1 ppm outlet, "
               f"{rng(*g['loop_h2o'], '{:.0f}')} without it (frost {g['loop_frost'][1]:.0f} to "
               f"{g['loop_frost'][0]:.0f} C)")
    lm = loop_argon()
    add("K", "Loop with a gas-tight side-channel blower (Becker VASF 2.50/2-1.AC115, 115 V)", lm,
        f"{usd(cap_b[0])}-{usd(cap_b[1])}", "blower: quote (unknown); the rest 1-2 weeks", "0 (after the first print)",
        o2_loop, loop_safety, "helium-tested to <1e-5 mbar L/s by its maker")
    add("L", "Loop with a canned 24 V blower (Micronel U65HN in a sealed stainless can, with an after-cooler)", lm,
        f"{usd(cap_c[0])}-{usd(cap_c[1])}", "2-3 weeks with a leak test (estimate)", "0 (after the first print)",
        o2_loop, loop_safety, "tightness is the can's: leak-test it before use")
    return dict(opts=opts, gas=g, h4=h4, h3=h3, h2=h2, bar1=bar1, along=along, q20=q20, switch_share=switch_share,
                h_today=h_off,
                cap=dict(becker=cap_b, canned=cap_c, ejector=cap_e),
                d40=dict(once=once_through(47.3), loop=lm, ejector=once_through(sum(EJECTOR_MAKEUP_STD["D40"]) / 2 / STD)),
                prices={k: v[0] for k, v in PRICE.items()})


COLS = [("key", "#"), ("option", "Option (T3, three bars, 4.1 h)"), ("argon_std_m3", "Argon a build (std m³)"),
        ("usd_industrial", "$ a build, industrial ($%.0f/m³)"), ("usd_uhp", "$ a build, UHP ($%.0f/m³)"),
        ("usd_range", "$ range ($%.0f-%.0f/m³)"), ("capital", "Capital"), ("lead", "Lead time"),
        ("weeks_added", "Weeks added to the first print"), ("o2_at_bed", "O₂ and H₂O at the bed"),
        ("safety", "Safety")]


def main():
    b = build()
    OUT.mkdir(parents=True, exist_ok=True)
    p = b["prices"]
    heads = [h % ((p["industrial"],) if "industrial" in h else (p["UHP"],) if "UHP" in h else
                  (p["low"], p["high"]) if "range" in h else ()) if "%" in h else h for _, h in COLS]
    md = ["# FT-1's argon: the option table (issue 426, step 5)", "",
          "Written by `analysis/argon/options.py`. Hand calculations and estimates, nothing measured. Argon is in "
          "standard m³ (1 atm, 70 °F) at Provo: the box's m³ at +10 mbar and 25 °C times "
          f"{STD:.4f} (`fast_track.t3_std_factor`). A T3 build is fast_track.py's three bars: 4.1 h, the laser on 80 %, "
          "the purge to 100 ppm and the cool-down included.", "",
          "## 1. Price of argon", "", "| basis | $/std m³ | from |", "|---|---|---|"]
    md += [f"| {k} | {v[0]:.2f} | {v[1]} |" for k, v in PRICE.items()]
    md += ["", f"Liquid: a rented 180 L cylinder ({LIQ['row']}: ${float(PRICES[LIQ['row']]['price_usd']):,.2f} a "
           f"fill, {LIQ['m3']:g} std m³, ${_fees(PRICES[LIQ['row']])[0]:.2f}/day rental), losing "
           f"{LIQ['boil_m3_day']:.1f} std m³ a day to normal evaporation (Chart's 1.3 %/day, `fast_track.DEWAR`).",
           "BYU's own contract price isn't public; BYU Chemistry's stockroom adds $20 or 20 % to a special order "
           "(BYU-01).", ""]
    md += ["## 2. The option table", "", "| " + " | ".join(heads) + " |", "|" + "---|" * len(COLS)]
    for r in b["opts"]:
        md.append("| " + " | ".join(str(r[k]) for k, _ in COLS) + " |")
    md += ["", "Notes, by row:", ""]
    md += [f"- **{r['key']}**: {r['notes']}. Machine time {r['machine_h']} h." for r in b["opts"] if r["notes"]]
    d = b["d40"]
    md += ["", f"The Ø40 bed at PR 397's 47.3 L/min: once-through {rng(*d['once'])} std m³ a build, the ejector "
           f"{rng(*d['ejector'])}, the loop {rng(*d['loop'])} (the same purge and bleed as the T3).", ""]
    md += ["## 3. The nozzle changes, from the 2D cases", "",
           "Each change's run flow is PR 397's 110 L/min scaled by its sheet speed per L/min against PR 397's base "
           "(the low end from the mean speed, the high end from the slowest point), and its 3D peak shear is the 2D "
           f"fit (tau = a q^n) times PR 397's own 3D/2D ratio at 110 L/min ({b['h4']['r3d']:.2f}).", "",
           "| change | cases | run flow (L/min) | n | 3D peak shear at the run flow (Pa) | under 0.118 Pa |",
           "|---|---|---|---|---|---|"]
    for name, c in (("4 mm slot", b["h4"]), ("3 mm slot", b["h3"]), ("2 mm slot", b["h2"]),
                    ("one bar across the flow", b["bar1"])):
        md.append(f"| {name} | {', '.join(c['cases'])} | {rng(*c['q_run'], '{:.0f}')} | {c['n']:.2f} | "
                  f"{rng(*c['tau_3d'], '{:.3f}')} | {'yes' if max(c['tau_3d']) < TAU_LIFT else 'no'} |")
    for a in b["along"]:
        md.append(f"| one bar along the flow, {a['slot']} (3D) | {a['case']} | {a['q']:.0f}-{a['q_run']:.0f} | 1.5 | "
                  f"{rng(*a['tau'], '{:.3f}')} at {a['q']:.0f}; {rng(*a['tau_at_run'], '{:.3f}')} at {a['q_run']:.0f} "
                  f"| {'yes' if max(a['tau']) < TAU_LIFT else 'marginal'} |")
    g = b["gas"]
    md += ["", "## 4. O₂ and water at the bed", "",
           f"Leaks into the box from `o2_budget.py` (step 2): {g['tight_mL_min']:.4f} mL/min of O₂ for a tight box, "
           f"{g['worst_mL_min']:.4f} with the worst gap; the loop's own O-ring joints add {g['loop_joints_mL_min']:.1e} by permeation. "
           f"Once-through dilutes them in 86-110 L/min, so the bed sees the argon's own O₂ ({L.AR_O2:g} ppm for 5.0) "
           f"plus under 1 ppm. The loop's 2 L/min bleed holds {rng(*g['loop_o2'], '{:.0f}')} ppm; the controller "
           "opens the boost when O₂ passes its set point (100 ppm), and the trip stays at 1500 ppm. Water from the "
           f"powder sets the loop's floor: {rng(*g['loop_h2o'], '{:.0f}')} ppm without a dryer, against "
           f"{rng(*g['once_h2o'], '{:.0f}')} once-through and the {L.H2O_REF_PPM:g} ppm Al LPBF has been run at "
           "(Edison's review, desktop-lpbf/edison/ft-argon-loop-review/answer.md §2). Rows K and L include a 3A "
           f"molecular-sieve column on the whole flow (G11k), which holds {rng(*g['dried_h2o'], '{:.0f}')} ppm at a "
           "1 ppm outlet, and a dew-point transmitter to show it (G11l): loop.py §4.", ""]
    md += recommendation(b)
    (OUT / "options.md").write_text("\n".join(md) + "\n")
    with open(OUT / "options.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[k for k, _ in COLS] + ["cylinders", "machine_h", "notes"],
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(b["opts"])
    (OUT / "options.json").write_text(json.dumps(b, indent=1, default=str) + "\n")
    print("\n".join(md))
    return b


def recommendation(b):
    o = {r["key"]: r for r in b["opts"]}
    save = [(o["B"]["m3"][i] - o["K"]["m3"][i]) for i in (0, 1)]
    p_ind, p_uhp = PRICE["industrial"][0], PRICE["UHP"][0]
    s_lo, s_hi = min(save) * p_ind, max(save) * p_uhp
    cap_lo, cap_hi = b["cap"]["canned"][0], b["cap"]["becker"][1]
    h_today = b["h_today"]
    return ["## 5. Recommendation", "",
            "**First print: once-through, as drawn (rows A/B).** Nothing on this list should hold up the first "
            "print. Fit PR 397's nozzle and run it at its 110 L/min on the gas panel already bought. At that flow a "
            f"build takes {rng(*o['H']['m3'])} std m³ with low flow between scans and {rng(*h_today)} without it, "
            f"more than the {2 * M3_SIZE300:.0f} std m³ of the two size-300 cylinders on the manifold (G2b). So keep a "
            "third full cylinder by the manifold, and pick a manifold with a valve on each pigtail, so an empty one "
            "can be swapped mid-build. Buy industrial "
            "or prepurified argon through BYU Purchasing rather "
            "than UHP at retail (the University of Utah's stockroom pays Airgas about $10/std m³ for industrial, "
            "UT-01). Don't cut the 4 mm slot (row D): it saves "
            f"{rng(*sorted(o['B']['m3'][i] - o['D']['m3'][i] for i in (0, 1)), '{:.1f}')} std m³ a build, "
            f"but its peak shear ({rng(*b['h4']['tau_3d'], '{:.3f}')} Pa) leaves under 10 % to the 0.118 Pa lift "
            "threshold, and a slot cut 0.5 mm narrow (PR 397's tolerance study) crosses it. Fix the controller's "
            "count either way: today ftctl runs the full flow through every recoat (row A'), and fast_track.py's "
            "15 std m³ assumes it doesn't. ftctl now has the switch (`Config.argon_low_between_scans`, row H), off "
            "until a bench test (an anemometer at the bed while ftctl switches) shows the sheet is back within "
            "`layer_settle_s` of each scan.", "",
            f"**Steady use: the recirculating loop (rows K/L).** It cuts a T3 build from "
            f"{o['B']['argon_std_m3']} std m³ to {o['K']['argon_std_m3']}, saving about ${s_lo:,.0f}-{s_hi:,.0f} a "
            f"build at the sourced prices, so {usd(cap_lo)}-{usd(cap_hi)} of parts pay back in "
            f"{math.ceil(cap_lo / s_hi)}-{math.ceil(cap_hi / s_lo)} builds. While the layers run it vents the 2 L/min "
            "bleed instead of 110 L/min. Those parts include a dryer and a dew-point transmitter (G11k, G11l): "
            f"without them the loop holds {rng(*b['gas']['loop_h2o'], '{:.0f}')} ppm of water, "
            f"{b['gas']['loop_h2o'][0] / L.H2O_REF_PPM:.0f}-{b['gas']['loop_h2o'][1] / L.H2O_REF_PPM:.0f} times "
            f"the {L.H2O_REF_PPM:g} ppm Al LPBF has been run at, and AlSi10Mg is the alloy most prone to hydrogen "
            "porosity (Edison's review). Order the parts after the first print. Ask Becker for the gas-tight VASF "
            "first. If its price or lead time is poor, can a 24 V blower instead, proving the can with a $63 test "
            "blower before buying the Micronel. Before the first aluminum build in the loop, do a dust hazard "
            "analysis (NFPA 484/652), bond every joint, and write how the HEPA is changed without its catch meeting "
            "air. The once-through path stays as the purge, and as the fallback whenever the blower is off.",
            "", "Not recommended: the 3 mm and 2 mm slots (over the lift threshold), one bar across the flow (no "
            "saving), and a liquid cylinder (cheaper only at two or more once-through builds a week, and pointless "
            "with the loop). The ejector and one bar along the flow save half or less of what the loop does.", ""]


if __name__ == "__main__":
    main()
