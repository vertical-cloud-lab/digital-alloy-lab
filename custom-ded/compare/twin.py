#!/usr/bin/env python
"""A simulated year of alloy-discovery experiments in CB 154 (issue 469, custom-ded/compare).

Set-ups, all in the one room with the one rePOWDER atomizer and the lab's people:

  A  Cu DED alone: a CuDED-1-class machine (1 kW IR powder DED, custom-ded/design/) that mixes master powders in
     the head into 15 x 15 x 8 mm pads, one pad per composition (custom-ded/lab-fit/library_throughput.py).
     The atomizer makes only the masters it can melt (NAB, Al-50Cu, Cu-30Mn); the rest are bought.
  B  Al LPBF alone: PR 294's FT-1 (desktop-lpbf/ on branch claude/desktop-lpbf-fast-track). Every new aluminum
     composition needs its own atomizer lot and its own coupon build.
  C  Both, sharing the atomizer and one pool of people. Base: no free 208 V circuit, so the DED hangs on a panel on
     the atomizer's 30 kVA transformer and is interlocked off while the induction module is hot
     (custom-ded/design/out/power-budget.md, scenario c'). Variant C2: the DED has its own circuit (a new 208 V
     40 A circuit or the 45 kVA transformer), so no interlock.

Plus sensitivities (both machines with PR 294's reliability changes; the DED interlocked even when alone; the LPBF
on a blended bought feed or with every aluminum run at the high-yield case; half the characterization hours; both
machines on 40 h a week of people; the atomizer at up to 5 runs a week) and a calendar mode that starts each machine
on its sampled first-part date and counts the first 250 working days (about a year) from the order, alone or one
machine after the other.

It is a day-step Monte Carlo over 250 working days (the working year of PR 294's availability model). Machine
downtime is PR 294's FT-1 cause model (desktop-lpbf/reliability/out/summary.md) re-sampled cause by cause; the DED's
causes are FT-1's with the multipliers in DED_CHANGES, each with its basis (an estimate: nobody has run this
DED). Every other input is in the dict P with its source path or the word "estimate". Seeds are fixed: run i of
every scenario uses the same random streams (common random numbers), so differences between scenarios are not noise.

Run:  /tmp/venv312/bin/python custom-ded/compare/twin.py        (30-50 s, about 160 MB; TWIN_RUNS=20 for a quick check)
Writes out/twin_summary.csv, out/twin_summary.md, out/reliability_check.md, out/twin_daily_median.csv and
img/twin.png.
"""
from __future__ import annotations

import math
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
IMG = HERE / "img"
SEED = 469
N_RUNS = int(__import__("os").environ.get("TWIN_RUNS", "400"))
DAYS = 250  # working days a year, as in PR 294's availability model

# ----------------------------------------------------------------------------------------------------------------
# Machine downtime: PR 294's FT-1 causes (desktop-lpbf/reliability/out/summary.md on claude/desktop-lpbf-fast-track,
# "FT-1 as designed" and "FT-1 with the changes" tables): cause, events a year, total working days down a year.
# ----------------------------------------------------------------------------------------------------------------
FT1 = [  # id, name, events (as designed), days (as designed), events (with changes), days (with changes)
    ("X4", "First-year design faults (home-built only)", 3.5, 15.3, 5.0, 14.1),
    ("O1", "Window and cover-slide fouling", 18.0, 7.4, 13.1, 1.0),
    ("X1", "No trained operator free", 1.3, 7.2, 0.7, 2.8),
    ("L1", "Laser source failure", 0.2, 7.1, 0.3, 1.9),
    ("O3", "Galvo scanner and scan card", 0.5, 6.8, 0.7, 1.5),
    ("X3", "Planned maintenance and calibration", 12.0, 5.7, 14.0, 3.8),
    ("G4", "Leaks, seals and failed purges", 4.7, 5.7, 2.7, 1.1),
    ("G3", "O2 sensor drift or failure", 1.5, 5.6, 1.3, 0.8),
    ("S1", "Controls, software and sensors", 13.5, 5.2, 9.7, 1.9),
    ("G1", "Filter loading and changes", 3.6, 4.0, 3.9, 0.8),
    ("G5", "Argon runs out", 3.2, 3.9, 0.6, 0.3),
    ("X2", "Safety lockout after an incident", 0.1, 3.7, 0.1, 1.4),
    ("O2", "Window or f-theta lens damage", 0.5, 3.6, 0.5, 0.5),
    ("L2", "Back reflection, fiber and collimator damage", 0.1, 3.3, 0.1, 0.5),
    ("P1", "Piston or platform jam", 2.7, 3.2, 1.9, 0.8),
    ("C1", "Chiller and cooling water", 0.9, 2.9, 0.8, 0.9),
    ("L3", "Interlock trips and faults", 4.8, 2.7, 3.9, 0.8),
    ("H1", "Powder handling: sieving, drying, loading", 2.7, 2.7, 2.3, 1.2),
    ("H2", "Short feeds and dosing", 8.0, 2.0, 5.8, 0.8),
    ("P2", "Plate heater or thermocouple", 1.3, 1.6, 1.3, 0.3),
    ("R1", "Blade wear", 9.2, 1.5, 9.8, 0.7),
    ("R2", "Recoater crash (blade only)", 3.7, 0.9, 3.3, 0.3),
    ("R3", "Crash damages the drive", 0.2, 0.7, 0.1, 0.3),
    ("F2", "Room temperature, humidity, compressed air", 0.3, 0.3, 0.5, 0.4),
    ("S2", "Licenses, IT and network", 0.3, 0.3, 0.2, 0.1),
    ("G2", "Blower or box fan", 0.2, 0.2, 0.2, 0.05),  # absent from the with-changes table (rounds to 0)
    ("F1", "Power interruptions", 0.9, 0.1, 1.3, 0.1),
]
# PR 294's results for the same tables, to check the re-sampling against (same file).
FT1_REPORTED = {"designed": (0.59, 0.49, 0.68, 103), "changes": (0.84, 0.77, 0.91, 39)}
# Share of down days that are hands-on work by the lab (same file: 26 of 103 as designed, 18 of 39 with changes).
HANDS_ON_SHARE = {"designed": 26 / 103, "changes": 18 / 39}

# The DED's causes: FT-1's, changed as below (multiplier on events, multiplier on days per event). All estimates.
DED_CHANGES = {
    "X4": (1.2, 1.0, "more novel subsystems (feeders, head, bellows, Z through the roof): estimate"),
    "O3": (1.0, 0.3, "no galvo: CNC ball-screw axes with generic drives in stock (custom-ded/design/architecture.md "
                     "section 5); parts wait cut to 0.3x: estimate"),
    "G4": (1.5, 1.0, "0.38 m3 chamber with glove ports, a bellows and more feedthroughs than a 24 L box: estimate"),
    "G1": (2.0, 1.0, "half the powder fed misses the pool at 50 % catchment (lab-fit/alloy-discovery.md): estimate"),
    "G5": (1.5, 1.0, "one size-300 cylinder per 4 h build day (design/out/gas-budget.md) against 2.4-3.4 Ø40 "
                     "builds a cylinder (fast-track/out/summary.md): estimate"),
    "O2": (1.5, 1.0, "head optics see Cu spatter and back reflection: estimate"),
    "L2": (3.0, 1.0, "Cu reflects 0.973 at 1070 nm (safety/README.md) against 0.85-0.94 for Al; the documented "
                     "damage cases are copper (PR 294 issue 451): estimate"),
    "P1": (0.0, 1.0, "no piston"),
    "R1": (0.0, 1.0, "no recoater"),
    "R2": (0.0, 1.0, "no recoater"),
    "R3": (2.0, 1.0, "the nozzle can crash into a growing deposit: estimate"),
    "L3": (1.2, 1.0, "door, hood and glove-port switches: estimate"),
    "H1": (1.2, 1.0, "two to five master powders instead of one alloy: estimate"),
    "H2": (1.5, 1.0, "feeder clogs, pulsing and calibration drift; a lab-built two-channel feeder missed its set "
                     "rate by 2.9-28.8 % (survey/systems.md): estimate"),
}
DED_NEW = [  # id, name, events, days (as designed), events, days (with changes), basis
    ("N1", "Nozzle tip clog or damage", 8.0, 1.6, 6.0, 0.6,
     "reflected light and a hot tip melt powder into the nozzle (survey/systems.md, US 6,423,926); spare tips on "
     "the shelf (design/bom.csv H02): estimate"),
]

# Same structure as PR 294's availability_model.py (desktop-lpbf/reliability/README.md section 5): events happen
# only while the machine runs, so a heavy year pushes running days later instead of zeroing the year. The table
# gives calendar-year down days, so event rates are scaled up by 250 / (250 - table days) to per-running-day
# rates. Year-to-year spread on rates and durations (lognormal sigma) and the event-duration CV were chosen so that
# re-sampling FT-1's table gives PR 294's P10-P90 (49-68 % as designed, 77-91 % with changes); see
# out/reliability_check.md.
SIGMA_RATE = 0.15
SIGMA_DUR = 0.15
EVENT_CV = 0.7  # gamma CV of one event's duration: estimate (fitted as above)

# ----------------------------------------------------------------------------------------------------------------
# Everything else. (value, source)
# ----------------------------------------------------------------------------------------------------------------
P = dict(
    # people
    staff_h_week_one=(40.0, "two students at 20 h a week, as in PR 294's $35k study "
                            "(desktop-lpbf/pareto/byu-built/README.md): estimate for this campaign"),
    staff_h_week_both=(60.0, "a third student for the second machine (the $35k study: a third saves 3-4 weeks): "
                             "estimate"),
    repair_h_per_down_day=(4.0, "hands-on hours a fully down day costs the lab, times the hands-on share: estimate"),
    char_h=((1.5, 2.25, 3.5), "hands-on hours to characterize one composition: section, polish, density, hardness, "
                              "XRF, eddy-current conductivity (Cu) or microstructure (Al): estimate "
                              "(lab-fit/alloy-discovery.md: 'thirty pads a day is more than one person can ...')"),
    char_fail_waste_h=(1.0, "hours spent before a failed pad or coupon is found out: estimate"),
    # atomizer (shared)
    atom_runs_week_max=(3, "the lab made five C63000 runs between Oct 27 and Nov 13 (lab-fit/feedstock.md section 4): "
                           "estimate of a sustained pace"),
    atom_h_run=(6.0, "setup, charge, run, clean, sieve and log one run: estimate"),
    atom_fault_events=(6.0, "generator trip, plate that won't wet, damaged collection cup (lab-fit/feedstock.md section "
                            "4): estimate"),
    atom_fault_days=(10.0, "working days per atomizer fault, waiting for parts; no run since the Nov 13 cup damage "
                           "(200w-induction/README.md section 2.2): estimate"),
    atom_hot_h=(2.5, "hours the induction module is hot in a run, when an interlocked DED must stop: estimate"),
    p_run_cu=((0.40, 0.60, 0.85), "chance a Cu-alloy run makes powder through a whole pour: 2 of the lab's 5 C63000 "
                                  "runs (lab-fit/feedstock.md section 4) at the low end; published rePOWDER Cu runs "
                                  "worked (same file): estimate"),
    p_run_al=((0.10, 0.35, 0.70), "chance an Al run makes usable powder: none of the lab's five post-training Al runs "
                                  "made a weighed amount (desktop-lpbf/200w-induction/README.md section 2.2): estimate"),
    cu_charge_kg=(1.0, "the lab charged 0.82-1.08 kg of C63000 (lab-fit/feedstock.md section 4)"),
    cu_ded_g_per_kg=((519.0, 632.0), "45-150 um powder per kg charged at the Nov 10 and Oct 27 yields "
                                     "(lab-fit/feedstock.md section 3, model)"),
    al_charge_kg=(0.3, "one Al run takes 250-300 g in the 225 cm3 crucible (200w-induction/README.md section 1)"),
    al_lpbf_g_low=((4.0, 47.0), "15-63 um grams from a 300 g Al charge if the lab's runs behave like the JHU alloys "
                                "(200w-induction/README.md section 1, model)"),
    al_lpbf_g_high=((90.0, 210.0), "the same if they behave like Priyadarshi 2024's slow pour of pure Al (same)"),
    p_al_low_regime=(0.6, "weight on the JHU-like case: the one size distribution measured on the lab's machine "
                          "points to it (same file): estimate"),
    al_repeat_runs_max=(3, "runs of one composition before it is dropped: estimate"),
    atom_argon_m3=((3.0, 6.0), "argon per run: purge up to 100 L/min, 15 L/min average (desktop-lpbf/fast-track/day0/"
                               "cb154-facility.md): estimate"),
    atom_consumables_usd=((50.0, 150.0), "crucible, plate coating and sealing rod share per run: estimate (the "
                                         "maker's prices are not public and not quoted)"),
    cu_charge_usd_kg=((10.0, 25.0), "Cu-alloy charge metal: estimate"),
    al_charge_usd_kg=((5.0, 20.0), "Al-alloy charge metal: estimate"),
    argon_usd_m3=((10.0, 17.0, 30.2), "University of Utah's Airgas contract range, issue 426 "
                                      "(desktop-lpbf/fast-track/out/summary.md); mode = $160 per 9.5 std m3 cylinder "
                                      "(custom-ded/design/bom.csv P01, estimate)"),
    # LPBF (FT-1, Ø40/Ø25 coupons, one composition a build)
    lpbf_builds_day=(2, "build, powder change and clean-out between alloys (lab-fit/library_throughput.py): estimate"),
    lpbf_h_build=(2.5, "glovebox load, plate and slide, purge and arm, attend, clean-out, sieve: estimate"),
    lpbf_g_d40=(30.0, "a 10 mm build on Ø40 takes about 30 g of AlSi10Mg at a 1.8x dose "
                      "(desktop-lpbf/fast-track/README.md section 3.3)"),
    lpbf_g_d25=(15.0, "the Ø25 sleeve takes 15 g loads (desktop-lpbf/fast-track/README.md, FT-1T3)"),
    lpbf_argon_build_m3=((2.83, 3.88), "a 10 mm Ø40 build at 27 L/min (desktop-lpbf/fast-track/out/summary.md)"),
    lpbf_argon_purge_m3=((0.25, 0.63), "purge of the 23.5 L box to 1000 ppm (same file)"),
    p_fail_lpbf=((0.10, 0.20), "builds that fail in R&D (Caroli 2025 via desktop-lpbf/reliability/README.md): estimate"),
    p_machine_loss_lpbf={"designed": (60.9 / 500, "61 builds lost to machine causes per 250 days of running "
                                                  "(reliability/out/summary.md) over 2 builds a day"),
                         "changes": (23.8 / 500, "24 per 250 days of running with the changes (same)")},
    lpbf_substrate_usd=((8.0, 20.0), "Ø40 6061 disc: estimate"),
    lpbf_slide_usd_build=(8.0, "fresh cover slide every build (reliability change), scrapped one in five at $40: "
                               "estimate"),
    lpbf_backlog_max=(10, "coupons waiting for characterization before printing pauses: estimate"),
    blend_al_usd_kg=((40.0, 80.0, 150.0), "sensitivity only: a blended (in-situ alloyed) Al feed, bought gas-atomized "
                                          "base plus elemental or master-alloy powders in small lots: estimate"),
    p_fail_blend_extra=(0.05, "sensitivity only: extra failed or inhomogeneous builds from a blended feed: estimate"),
    # DED (CuDED-1 class, pads)
    ded_pad_g=(16.1, "15 x 15 x 8 mm pad of CuNi as deposited (lab-fit/library_throughput_out.md)"),
    ded_feed_g_min=(6.0, "total feed (lab-fit/library_throughput.py; range 2-15): estimate"),
    ded_ce=((0.30, 0.70), "catchment efficiency (lab-fit/library_throughput.py, 50 % expected): estimate"),
    ded_duty=(0.6, "beam on 60 % of the time on pads (same file): estimate"),
    ded_purge_min_pad=(1.0, "purge to a catch cup per composition change (same file): estimate"),
    ded_purge_g_pad=(6.0, "powder in that purge (same file): estimate"),
    ded_heel_g_pad=(3.0, "hopper heel per composition over a 40-composition campaign on 4 feeders (same file)"),
    ded_productive_h=(6.5, "productive hours in an 8 h day (same file)"),
    ded_plate_change_h=(0.75, "open, cool, swap plate, re-purge (same file)"),
    ded_pads_plate=(20, "pads a plate (same file)"),
    ded_day_staff_h=(0.75, "morning purge, warm-up and shutdown, people's share: estimate"),
    ded_attend_share=(0.25, "share of beam time a person attends: estimate"),
    f_atom=((0.15, 0.50), "share of the DED feed from atomizer-made masters (Al-50Cu, Cu-30Mn, NAB); Cu, Monel 400 "
                          "and Fe are bought (lab-fit/alloy-discovery.md section 4 mix fractions): estimate"),
    ded_restock_kg=(1.0, "atomizer-made master stock below which the DED asks for a Cu run: estimate"),
    bought_powder_usd_kg=((45.0, 80.0, 150.0), "gas-atomized Cu-alloy powder (custom-ded/design/bom.csv P02, $45-120/kg "
                                               "estimate; wider top for Monel 400)"),
    p_fail_ded=((0.10, 0.25), "pads that fail (porosity, cracking, composition off target) in the first year: estimate"),
    p_machine_loss_ded=(0.02, "a fault scraps only the pad in progress: ~86 unplanned stops a year "
                              "(reliability/out/summary.md, FT-1 as designed) over several thousand pads: estimate"),
    ded_purge_m3=((2.4, 4.0), "purge of the 0.38 m3 chamber to 100 ppm at 100 L/min: 2.4 std m3 in the design's gas "
                              "budget (custom-ded/design/out/gas-budget.md) to 3-4 in the purge model "
                              "(custom-ded/sim/stream-gas/README.md, read 2026-12-16 23:01 UTC)"),
    ded_flow_m3_h=(1.5, "25 std L/min while depositing (same file)"),
    ded_substrate_usd_plate=(135.04 / 4, "316 plate 1/4 x 12 x 12 in. cut in four (custom-ded/design/bom.csv P05, "
                                         "Speedy Metals listing)"),
    ded_slide_usd_day=(15.0, "one protective window a printing day, $300 for 20 (custom-ded/design/bom.csv L04, "
                             "estimate)"),
    ded_tip_usd=(150.0, "spare nozzle tip (custom-ded/design/bom.csv H02, estimate), one per N1 event"),
    ded_backlog_max=(40, "pads waiting for characterization before printing pauses (two plates): estimate"),
    ded_calib_every=(40, "single-master calibration walls at the start of each 40-composition campaign "
                         "(lab-fit/alloy-discovery.md sections 5 and 8)"),
    ded_calib_g=(250.0, "powder for one set of calibration walls: estimate"),
    hepa_usd=(150.0, "HEPA element per filter event (G1): estimate"),
    char_consumables_usd=(11.0, "mount and polish $5, plus ICP on one in ten at $60: estimate"),
    # calendar mode: first part, working weeks from the order
    weeks_lpbf=((4.7, 6.7, 15.1), "PR 294's Pareto pick, first E8 bars (desktop-lpbf/pareto/README.md)"),
    weeks_ded=((13.8, 21.3, 38.0), "the DED fast track's final powder-gradient pick (goal 3, 800 W), one student at "
                                   "20 h a week (custom-ded/fast-track/out/summary.json, read 2026-12-17 00:04 UTC)"),
)


def v(key):
    return P[key][0]


def tri(rng, t):
    lo, mode, hi = t
    return float(rng.triangular(lo, mode, hi))


def unif(rng, t):
    return float(rng.uniform(t[0], t[1]))


# ----------------------------------------------------------------------------------------------------------------
# Downtime
# ----------------------------------------------------------------------------------------------------------------
def cause_table(machine: str, level: str):
    """[(events a year, days a year)] for 'lpbf' or 'ded', 'designed' or 'changes'."""
    rows = []
    for cid, _name, e_d, d_d, e_c, d_c in FT1:
        ev, dd = (e_d, d_d) if level == "designed" else (e_c, d_c)
        if machine == "ded" and cid in DED_CHANGES:
            me, mdur, _ = DED_CHANGES[cid]
            ev, dd = ev * me, dd * me * mdur
        rows.append((cid, ev, dd))
    if machine == "ded":
        for cid, _name, e_d, d_d, e_c, d_c, _basis in DED_NEW:
            rows.append((cid, e_d, d_d) if level == "designed" else (cid, e_c, d_c))
    return rows


def downtime(rng, table, days=DAYS, cv=EVENT_CV):
    """Per-day up fraction and the event count per cause. Events fall at uniform times in running time and are laid
    end to end on the calendar in that order, so the calendar availability is about U / (U + D), as in PR 294."""
    table_days = sum(d for _, _, d in table)
    k_run = days / max(days - table_days, 1.0)  # calendar-year rates -> rates per running day
    rate_m = math.exp(rng.normal(0, SIGMA_RATE))
    dur_m = math.exp(rng.normal(0, SIGMA_DUR))
    ids, durs = [], []
    k = 1.0 / cv ** 2
    for cid, ev, dd in table:
        if ev <= 0 or dd <= 0:
            continue
        n = rng.poisson(ev * k_run * rate_m)
        if n:
            durs.extend(rng.gamma(k, (dd / ev) * dur_m / k, size=n))
            ids.extend([cid] * n)
    order = rng.permutation(len(durs))
    durs = np.array(durs)[order] if len(durs) else np.zeros(0)
    ids = [ids[i] for i in order]
    up = np.ones(days)
    counts = {cid: 0 for cid, _, _ in table}
    starts = np.sort(rng.uniform(0, days, size=len(durs))) + np.concatenate([[0.0], np.cumsum(durs)[:-1]])
    for cid, s, d in zip(ids, starts, durs):
        if s >= days:
            break
        counts[cid] += 1  # events that start inside the year (they are priced: filters, nozzle tips)
        e = s + d
        for day in range(int(s), min(int(math.ceil(e)), days)):
            up[day] -= min(e, day + 1) - max(s, day)
    return np.clip(up, 0.0, 1.0), counts


def atomizer_up(rng, days=DAYS):
    return downtime(rng, [("A", v("atom_fault_events"), v("atom_fault_events") * v("atom_fault_days"))], days,
                    cv=0.8)[0]


# ----------------------------------------------------------------------------------------------------------------
# One simulated year
# ----------------------------------------------------------------------------------------------------------------
def simulate(run: int, scen: dict):
    """scen keys: name, ded, lpbf (bool), level ('designed'|'changes'), interlock (bool), start_ded, start_lpbf
    ('now' | 'cal' | 'cal_after_lpbf' | 'cal_after_ded'). Returns a dict of results and the daily cumulative counts."""
    streams = {k: np.random.default_rng([SEED, run, i]) for i, k in enumerate(
        ["ded_down", "lpbf_down", "atom_down", "params", "atom", "lpbf", "ded", "char", "cal"])}
    rp = streams["params"]
    # per-year draws (common to every scenario for this run)
    par = dict(
        p_cu=tri(rp, v("p_run_cu")), p_al=tri(rp, v("p_run_al")),
        al_low=rp.random() < v("p_al_low_regime"),
        ce=unif(rp, v("ded_ce")), f_atom=unif(rp, v("f_atom")),
        bought_usd=tri(rp, v("bought_powder_usd_kg")), argon_usd=tri(rp, v("argon_usd_m3")),
        p_fail_ded=unif(rp, v("p_fail_ded")), p_fail_lpbf=unif(rp, v("p_fail_lpbf")),
        blend_usd=tri(rp, v("blend_al_usd_kg")),
        ded_purge=unif(rp, v("ded_purge_m3")),
    )
    if scen.get("al_regime") == "high":
        par["al_low"] = False  # sensitivity: every Al run behaves like the slow-pour case
    level = scen["level"]
    ded_up, ded_counts = downtime(streams["ded_down"], cause_table("ded", level))
    lpbf_up, lpbf_counts = downtime(streams["lpbf_down"], cause_table("lpbf", level))
    atom_up = atomizer_up(streams["atom_down"])
    # calendar starts (working days)
    rc = streams["cal"]
    w_l, w_d = tri(rc, v("weeks_lpbf")), tri(rc, v("weeks_ded"))
    start = {"ded": 0, "lpbf": 0}
    if scen.get("calendar"):
        order = scen["calendar"]  # 'parallel' | 'lpbf_first' | 'ded_first'
        if order == "lpbf_first":
            start = {"lpbf": w_l * 5, "ded": (w_l + w_d) * 5}
        elif order == "ded_first":
            start = {"ded": w_d * 5, "lpbf": (w_d + w_l) * 5}
        else:
            start = {"ded": w_d * 5, "lpbf": w_l * 5}
    has_ded, has_lpbf = scen["ded"], scen["lpbf"]
    both = has_ded and has_lpbf

    # pad geometry and time (lab-fit/library_throughput.py)
    pad_powder_g = v("ded_pad_g") / par["ce"] + v("ded_purge_g_pad") + v("ded_heel_g_pad")
    beam_min = v("ded_pad_g") / (v("ded_feed_g_min") * par["ce"])
    pad_min = beam_min / v("ded_duty") + v("ded_purge_min_pad")
    plate_h = v("ded_pads_plate") * pad_min / 60 + v("ded_plate_change_h")
    pads_day_full = v("ded_productive_h") / plate_h * v("ded_pads_plate")

    ra, rl, rd, rch = streams["atom"], streams["lpbf"], streams["ded"], streams["char"]
    hands = HANDS_ON_SHARE[level]
    t = dict(atom_runs=0, atom_ok=0, atom_runs_cu=0, atom_runs_al=0, atom_kg_charge=0.0,
             lpbf_builds=0, lpbf_fail=0, lpbf_g_used=0.0, lpbf_abandoned=0,
             ded_pads=0, ded_fail=0, ded_kg_fed=0.0, ded_kg_bought=0.0, ded_days=0, ded_plates=0, ded_calib_days=0,
             staff_h=0.0, staff_atom=0.0, staff_print=0.0, staff_char=0.0, staff_repair=0.0,
             usd_argon=0.0, usd_powder=0.0, usd_atom=0.0, usd_cons=0.0, usd_char=0.0,
             screened_ded=0, screened_lpbf=0)
    cum_ded, cum_lpbf = np.zeros(DAYS), np.zeros(DAYS)
    day40 = None
    atom_stock_g = 0.0          # atomizer-made DED masters on hand
    lpbf_ready = deque()        # [comp_id, grams, runs]
    pool = deque()              # Al compositions short of powder: [comp_id, grams, runs]
    char_q = deque()            # [machine, hours_left, fails]
    next_comp = 0
    ded_since_calib = v("ded_calib_every")  # the first printing day is a calibration day
    week_runs, week = 0, -1

    for day in range(DAYS):
        if day // 5 != week:
            week, week_runs = day // 5, 0
        ded_on = has_ded and day >= start["ded"]
        lpbf_on = has_lpbf and day >= start["lpbf"]
        if both and scen.get("calendar"):
            second = max(start["ded"], start["lpbf"])
            staff_week = v("staff_h_week_both") if day >= second else v("staff_h_week_one")
        else:
            staff_week = scen.get("staff_both", v("staff_h_week_both")) if both else v("staff_h_week_one")
        staff = staff_week / 5.0
        used = 0.0
        # repairs: hands-on share of the day each machine is down
        rep = 0.0
        if ded_on:
            rep += (1 - ded_up[day]) * hands * v("repair_h_per_down_day")
        if lpbf_on:
            rep += (1 - lpbf_up[day]) * hands * v("repair_h_per_down_day")
        rep = min(rep, staff)
        used += rep
        t["staff_repair"] += rep

        # ---- atomizer ------------------------------------------------------------------------------------------
        atom_ran_today = False
        want_cu = ded_on and atom_stock_g < v("ded_restock_kg") * 1000
        if lpbf_on and scen.get("lpbf_blend"):
            # sensitivity: blended bought powder, no atomizer run per composition
            want_al = False
            while len(lpbf_ready) < 2:
                lpbf_ready.append([next_comp, v("lpbf_g_d40"), 0])
                next_comp += 1
                t["usd_powder"] += v("lpbf_g_d40") / 1000 * par["blend_usd"]
        else:
            want_al = lpbf_on and len(lpbf_ready) < 2
        if (want_cu or want_al) and atom_up[day] >= 0.5 and week_runs < scen.get("atom_cap", v("atom_runs_week_max")) \
                and staff - used >= v("atom_h_run"):
            # priority: a DED nearly out of masters, then an LPBF lot, then DED restock
            if want_cu and (atom_stock_g < 300 or not want_al):
                fam = "cu"
            else:
                fam = "al"
            week_runs += 1
            atom_ran_today = True
            used += v("atom_h_run")
            t["staff_atom"] += v("atom_h_run")
            t["atom_runs"] += 1
            argon = unif(ra, v("atom_argon_m3"))
            t["usd_argon"] += argon * par["argon_usd"]
            cost = unif(ra, v("atom_consumables_usd"))
            if fam == "cu":
                t["atom_runs_cu"] += 1
                t["atom_kg_charge"] += v("cu_charge_kg")
                cost += v("cu_charge_kg") * unif(ra, v("cu_charge_usd_kg"))
                if ra.random() < par["p_cu"]:
                    t["atom_ok"] += 1
                    atom_stock_g += v("cu_charge_kg") * unif(ra, v("cu_ded_g_per_kg"))
            else:
                t["atom_runs_al"] += 1
                t["atom_kg_charge"] += v("al_charge_kg")
                cost += v("al_charge_kg") * unif(ra, v("al_charge_usd_kg"))
                if pool:
                    comp = pool.popleft()
                else:
                    comp = [next_comp, 0.0, 0]
                    next_comp += 1
                comp[2] += 1
                if ra.random() < par["p_al"]:
                    t["atom_ok"] += 1
                    comp[1] += unif(ra, v("al_lpbf_g_low") if par["al_low"] else v("al_lpbf_g_high"))
                if comp[1] >= v("lpbf_g_d25"):
                    lpbf_ready.append(comp)
                elif comp[2] < v("al_repeat_runs_max"):
                    pool.appendleft(comp)
                else:
                    t["lpbf_abandoned"] += 1
            t["usd_atom"] += cost

        # ---- LPBF ----------------------------------------------------------------------------------------------
        if lpbf_on:
            n_cap = int(math.floor(v("lpbf_builds_day") * lpbf_up[day] + 1e-9))
            backlog = sum(1 for c in char_q if c[0] == "lpbf")
            p_loss = P["p_machine_loss_lpbf"][level][0]
            for _ in range(n_cap):
                if not lpbf_ready or staff - used < v("lpbf_h_build") or backlog >= v("lpbf_backlog_max"):
                    break
                comp = lpbf_ready.popleft()
                used += v("lpbf_h_build")
                t["staff_print"] += v("lpbf_h_build")
                t["lpbf_builds"] += 1
                dose = min(comp[1], v("lpbf_g_d40"))
                argon = unif(rl, v("lpbf_argon_build_m3")) + unif(rl, v("lpbf_argon_purge_m3"))
                t["usd_argon"] += argon * par["argon_usd"]
                t["usd_cons"] += unif(rl, v("lpbf_substrate_usd")) + v("lpbf_slide_usd_build")
                p_extra = v("p_fail_blend_extra") if scen.get("lpbf_blend") else 0.0
                if rl.random() < par["p_fail_lpbf"] + p_loss + p_extra:
                    t["lpbf_fail"] += 1
                    comp[1] *= 0.9  # unfused powder of the same alloy is sieved and reused (80-95 %, feedstock.md 8)
                    if comp[1] >= v("lpbf_g_d25"):
                        lpbf_ready.appendleft(comp)
                    elif comp[2] < v("al_repeat_runs_max"):
                        pool.appendleft(comp)
                    else:
                        t["lpbf_abandoned"] += 1
                    continue
                t["lpbf_g_used"] += comp[1]
                char_q.append(["lpbf", tri(rch, v("char_h")) * scen.get("char_scale", 1.0), 0])
                backlog += 1

        # ---- DED -----------------------------------------------------------------------------------------------
        if ded_on and ded_up[day] > 0.25:
            frac = ded_up[day]
            if both and scen["interlock"] and atom_ran_today:
                frac *= max(0.0, (v("ded_productive_h") - v("atom_hot_h")) / v("ded_productive_h"))
            elif (not both) and scen["interlock"] and atom_ran_today:
                frac *= max(0.0, (v("ded_productive_h") - v("atom_hot_h")) / v("ded_productive_h"))
            backlog = sum(1 for c in char_q if c[0] == "ded")
            if ded_since_calib >= v("ded_calib_every"):
                # calibration day: single-master walls, weigh fed against deposited
                need = v("ded_calib_g") * par["f_atom"]
                if atom_stock_g >= need and staff - used >= 2.0:
                    atom_stock_g -= need
                    t["ded_kg_fed"] += v("ded_calib_g") / 1000
                    t["ded_kg_bought"] += v("ded_calib_g") * (1 - par["f_atom"]) / 1000
                    t["usd_powder"] += v("ded_calib_g") * (1 - par["f_atom"]) / 1000 * par["bought_usd"]
                    t["usd_argon"] += (par["ded_purge"] + v("ded_flow_m3_h") * 4.0) * par["argon_usd"]
                    t["usd_cons"] += v("ded_slide_usd_day") + v("ded_substrate_usd_plate")
                    used += 2.0
                    t["staff_print"] += 2.0
                    t["ded_calib_days"] += 1
                    ded_since_calib = 0
            else:
                room = max(0, v("ded_backlog_max") - backlog)
                by_stock = int(atom_stock_g // max(pad_powder_g * par["f_atom"], 1e-6))
                n = int(min(pads_day_full * frac, room, by_stock))
                # print whole plates (one purge each); a part plate only when nothing is waiting
                plate = v("ded_pads_plate")
                if n >= plate:
                    n = (n // plate) * plate
                elif backlog > 0:
                    n = 0
                # people: day overhead, plate changes, attendance
                while n > 0:
                    plates = math.ceil(n / v("ded_pads_plate"))
                    beam_h = n * beam_min / 60
                    need_h = v("ded_day_staff_h") + plates * v("ded_plate_change_h") + v("ded_attend_share") * beam_h
                    if staff - used >= need_h:
                        break
                    n -= 1
                if n > 0:
                    plates = math.ceil(n / v("ded_pads_plate"))
                    beam_h = n * beam_min / 60
                    need_h = v("ded_day_staff_h") + plates * v("ded_plate_change_h") + v("ded_attend_share") * beam_h
                    used += need_h
                    t["staff_print"] += need_h
                    t["ded_days"] += 1
                    t["ded_plates"] += plates
                    t["ded_pads"] += n
                    fed = n * pad_powder_g
                    atom_stock_g -= fed * par["f_atom"]
                    t["ded_kg_fed"] += fed / 1000
                    t["ded_kg_bought"] += fed * (1 - par["f_atom"]) / 1000
                    t["usd_powder"] += fed * (1 - par["f_atom"]) / 1000 * par["bought_usd"]
                    print_h = n * pad_min / 60
                    t["usd_argon"] += (plates * par["ded_purge"] + v("ded_flow_m3_h") * print_h) * par["argon_usd"]
                    t["usd_cons"] += v("ded_slide_usd_day") + plates * v("ded_substrate_usd_plate")
                    p_bad = par["p_fail_ded"] + v("p_machine_loss_ded")
                    for _ in range(n):
                        char_q.append(["ded", tri(rch, v("char_h")) * scen.get("char_scale", 1.0),
                                       1 if rd.random() < p_bad else 0])
                    ded_since_calib += n

        # ---- characterization -----------------------------------------------------------------------------------
        while char_q and staff - used > 1e-9:
            job = char_q[0]
            h = job[1] if not job[2] else min(job[1], v("char_fail_waste_h"))
            take = min(h, staff - used)
            used += take
            t["staff_char"] += take
            job[1] -= take
            if take + 1e-9 < h:
                break
            char_q.popleft()
            if job[2]:  # failed pad: found out, reprinted later
                t["ded_fail"] += 1
                continue
            t["screened_" + job[0]] += 1
            t["usd_char"] += v("char_consumables_usd")
        t["staff_h"] += used
        cum_ded[day] = t["screened_ded"]
        cum_lpbf[day] = t["screened_lpbf"]
        if day40 is None and cum_ded[day] + cum_lpbf[day] >= 40:
            day40 = day + 1

    # filter and nozzle-tip events priced at the end
    if has_ded:
        t["usd_cons"] += ded_counts.get("G1", 0) * v("hepa_usd") + ded_counts.get("N1", 0) * v("ded_tip_usd")
    if has_lpbf:
        t["usd_cons"] += lpbf_counts.get("G1", 0) * v("hepa_usd")
    # availability over the days each machine existed
    def avail(up, s):
        s = int(math.ceil(s))
        return float(up[s:].mean()) if s < DAYS else float("nan")
    t["avail_ded"] = avail(ded_up, start["ded"]) if has_ded else float("nan")
    t["avail_lpbf"] = avail(lpbf_up, start["lpbf"]) if has_lpbf else float("nan")
    t["avail_atom"] = float(atom_up.mean())
    t["day40"] = day40 if day40 is not None else np.nan
    t["screened"] = t["screened_ded"] + t["screened_lpbf"]
    usd = t["usd_argon"] + t["usd_powder"] + t["usd_atom"] + t["usd_cons"] + t["usd_char"]
    t["usd_total"] = usd
    t["usd_per_comp"] = usd / t["screened"] if t["screened"] else np.nan
    t["argon_usd_per_comp"] = t["usd_argon"] / t["screened"] if t["screened"] else np.nan
    t["h_per_comp"] = t["staff_h"] / t["screened"] if t["screened"] else np.nan
    t["lots_week"] = t["atom_ok"] / (DAYS / 5)
    t["runs_week"] = t["atom_runs"] / (DAYS / 5)
    t["kg_powder"] = t["ded_kg_fed"] + t["lpbf_g_used"] / 1000
    t["pads_day_full"] = pads_day_full
    return t, cum_ded, cum_lpbf


SCENARIOS = [
    dict(key="A", name="A. Cu DED alone", ded=True, lpbf=False, level="designed", interlock=False),
    dict(key="B", name="B. Al LPBF alone", ded=False, lpbf=True, level="designed", interlock=False),
    dict(key="C", name="C. Both, sharing the atomizer (DED interlocked with it)", ded=True, lpbf=True,
         level="designed", interlock=True),
    dict(key="C2", name="C2. Both, DED on its own circuit (new 208 V or 45 kVA)", ded=True, lpbf=True,
         level="designed", interlock=False),
    dict(key="A+", name="A+. Cu DED alone, with the reliability changes", ded=True, lpbf=False, level="changes",
         interlock=False),
    dict(key="B+", name="B+. Al LPBF alone, with the reliability changes", ded=False, lpbf=True, level="changes",
         interlock=False),
    dict(key="Ai", name="Ai. Cu DED alone, interlocked with the atomizer", ded=True, lpbf=False, level="designed",
         interlock=True),
    dict(key="Bb", name="Bb. Al LPBF alone, fed blended bought powder (sensitivity, no atomizer)", ded=False,
         lpbf=True, level="designed", interlock=False, lpbf_blend=True),
    dict(key="Bh", name="Bh. Al LPBF alone, Al runs at the high-yield case (sensitivity)", ded=False, lpbf=True,
         level="designed", interlock=False, al_regime="high"),
    dict(key="Af", name="Af. Cu DED alone, half the characterization hours (sensitivity)", ded=True, lpbf=False,
         level="designed", interlock=False, char_scale=0.5),
    dict(key="C40", name="C40. Both, with 40 h a week of people (no third person; sensitivity)", ded=True, lpbf=True,
         level="designed", interlock=True, staff_both=40.0),
    dict(key="C5", name="C5. Both, atomizer at up to 5 runs a week (sensitivity)", ded=True, lpbf=True,
         level="designed", interlock=True, atom_cap=5),
    dict(key="Acal", name="Calendar: Cu DED alone, from the order", ded=True, lpbf=False, level="designed",
         interlock=False, calendar="parallel"),
    dict(key="Bcal", name="Calendar: Al LPBF alone, from the order", ded=False, lpbf=True, level="designed",
         interlock=False, calendar="parallel"),
    dict(key="Ccal_L", name="Calendar: both, LPBF first then DED", ded=True, lpbf=True, level="designed",
         interlock=True, calendar="lpbf_first"),
    dict(key="Ccal_D", name="Calendar: both, DED first then LPBF", ded=True, lpbf=True, level="designed",
         interlock=True, calendar="ded_first"),
]


def q(x, p):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    return float(np.percentile(x, p)) if len(x) else float("nan")


def reliability_check():
    """Re-sample PR 294's FT-1 tables and report the DED's tables built from them."""
    lines = ["# Downtime re-sampled from PR 294's cause model (`twin.py`)", "",
             f"{N_RUNS * 5} simulated years a row, seed {SEED}; lognormal year-to-year spread {SIGMA_RATE} on rates and "
             f"{SIGMA_DUR} on durations; event durations gamma with CV {EVENT_CV}; events only while running, as in PR 294. PR 294's own figures are from "
             "`desktop-lpbf/reliability/out/summary.md` (branch `claude/desktop-lpbf-fast-track`).", "",
             "| Machine | Level | Availability mean (P10-P90), this re-sampling | PR 294's model | Down days a year, mean | Expected down days from the table |",
             "|---|---|---|---|---:|---:|"]
    rows = []
    for machine in ("lpbf", "ded"):
        for level in ("designed", "changes"):
            rng = np.random.default_rng([SEED, 999, 0 if machine == "lpbf" else 1, 0 if level == "designed" else 1])
            tab = cause_table(machine, level)
            av = [downtime(rng, tab)[0].mean() for _ in range(N_RUNS * 5)]
            exp_days = sum(d for _, _, d in tab)
            rep = FT1_REPORTED[level] if machine == "lpbf" else None
            rep_s = f"{rep[0]:.0%} ({rep[1]:.0%}-{rep[2]:.0%}), {rep[3]} days" if rep else "none (estimate)"
            lines.append(f"| {'FT-1 (Al LPBF)' if machine == 'lpbf' else 'CuDED-1 (Cu DED)'} | "
                         f"{'as designed' if level == 'designed' else 'with the changes'} | "
                         f"{np.mean(av):.0%} ({q(av, 10):.0%}-{q(av, 90):.0%}) | {rep_s} | "
                         f"{DAYS * (1 - np.mean(av)):.0f} | {exp_days:.0f} |")
            rows.append(dict(machine=machine, level=level, mean=np.mean(av), p10=q(av, 10), p90=q(av, 90),
                             exp_days=exp_days))
    lines += ["", "Events fall only in running time and are laid end to end on the calendar, so the calendar availability "
              "is about U / (U + D), as in PR 294's model; the table's days are calendar-year means, so rates are scaled "
              "by 250 / (250 - table days). The DED's causes are FT-1's with the multipliers below (all estimates):", "",
              "| Cause | Events x | Days per event x | Basis |", "|---|---:|---:|---|"]
    names = {c[0]: c[1] for c in FT1}
    for cid, (me, md, basis) in DED_CHANGES.items():
        lines.append(f"| {cid} {names[cid]} | {me:g} | {md:g} | {basis} |")
    for cid, name, e_d, d_d, e_c, d_c, basis in DED_NEW:
        lines.append(f"| {cid} {name} (new) | {e_d:g} a year ({e_c:g} with changes) | {d_d:g} days a year "
                     f"({d_c:g}) | {basis} |")
    (OUT / "reliability_check.md").write_text("\n".join(lines) + "\n")
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    IMG.mkdir(exist_ok=True)
    rel = reliability_check()
    results, curves = {}, {}
    for scen in SCENARIOS:
        rs, cd, cl = [], [], []
        for run in range(N_RUNS):
            t, a, b = simulate(run, scen)
            rs.append(t)
            cd.append(a)
            cl.append(b)
        results[scen["key"]] = pd.DataFrame(rs)
        curves[scen["key"]] = (np.array(cd), np.array(cl))
    # ---- summary table ----------------------------------------------------------------------------------------
    rows = []
    for scen in SCENARIOS:
        d = results[scen["key"]]

        def m(col, fmt="{:.0f}"):
            return fmt.format(d[col].mean())

        def band(col, fmt="{:.0f}"):
            return f"{fmt.format(q(d[col], 50))} ({fmt.format(q(d[col], 10))}-{fmt.format(q(d[col], 90))})"

        reach = (~d["day40"].isna()).mean()
        rows.append(dict(
            key=scen["key"], scenario=scen["name"],
            avail_ded=band("avail_ded", "{:.0%}") if scen["ded"] else "",
            avail_lpbf=band("avail_lpbf", "{:.0%}") if scen["lpbf"] else "",
            atomizer_runs_week=f"{d['runs_week'].mean():.1f}",
            atomizer_lots_week=f"{d['lots_week'].mean():.2f}",
            runs_cu_al=f"{d['atom_runs_cu'].mean():.0f} / {d['atom_runs_al'].mean():.0f}",
            screened=band("screened"),
            screened_ded=band("screened_ded") if scen["ded"] else "",
            screened_lpbf=band("screened_lpbf") if scen["lpbf"] else "",
            days_to_40=(f"{q(d['day40'], 50):.0f} ({q(d['day40'], 10):.0f}-{q(d['day40'], 90):.0f})"
                        if reach >= 0.9 else f"{q(d['day40'], 50):.0f}; reached in {reach:.0%} of years"),
            kg_powder=f"{d['kg_powder'].mean():.1f}",
            kg_charge=f"{d['atom_kg_charge'].mean():.1f}",
            usd_per_comp=band("usd_per_comp"),
            argon_usd_per_comp=band("argon_usd_per_comp"),
            people_h=f"{d['staff_h'].mean():.0f}",
            h_per_comp=band("h_per_comp", "{:.1f}"),
            lpbf_abandoned=f"{d['lpbf_abandoned'].mean():.1f}" if scen["lpbf"] else "",
        ))
        # raw means for the CSV
        rows[-1].update({f"mean_{c}": float(d[c].mean()) for c in
                         ["screened", "screened_ded", "screened_lpbf", "usd_per_comp", "argon_usd_per_comp",
                          "h_per_comp", "staff_h", "kg_powder", "atom_kg_charge", "runs_week", "lots_week",
                          "avail_ded", "avail_lpbf", "avail_atom", "day40", "staff_atom", "staff_print",
                          "staff_char", "staff_repair", "ded_kg_bought", "lpbf_g_used", "atom_ok", "atom_runs"]})
    summ = pd.DataFrame(rows)
    summ.to_csv(OUT / "twin_summary.csv", index=False)
    cols = [("scenario", "Scenario"), ("avail_ded", "DED available"), ("avail_lpbf", "LPBF available"),
            ("atomizer_runs_week", "Atomizer runs a week"), ("atomizer_lots_week", "Good lots a week"),
            ("runs_cu_al", "Runs a year, Cu / Al"), ("screened", "Compositions screened a year"),
            ("screened_ded", "of them on the DED"), ("screened_lpbf", "of them on the LPBF"),
            ("days_to_40", "Working days to 40 compositions"), ("kg_powder", "Powder fed or used, kg"),
            ("kg_charge", "Atomizer charge, kg"), ("usd_per_comp", "Consumables, argon and powder, $ a composition"),
            ("argon_usd_per_comp", "of which argon, $"), ("people_h", "People-hours a year"),
            ("h_per_comp", "People-hours a composition")]
    md = ["# twin.py output", "",
          f"{N_RUNS} simulated years a scenario, seed {SEED}, {DAYS} working days. Medians with P10-P90 in brackets "
          "unless a column says mean (runs, lots, kg, people-hours a year are means). Calendar rows count the first "
          "250 working days (about a year) from the order, with each machine starting on its sampled first-part date. Dollars exclude the "
          "machines, spares and labor. Every input is in `twin.py` with its source or the label estimate.", "",
          "| " + " | ".join(c[1] for c in cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        md.append("| " + " | ".join(str(r[c[0]]) for c in cols) + " |")
    a = results["A"]
    md += ["", f"DED pads a full machine-day at the sampled catchment: {a['pads_day_full'].median():.0f} "
           f"({q(a['pads_day_full'], 10):.0f}-{q(a['pads_day_full'], 90):.0f}); the lab-fit model gives 32 at 50 %.",
           f"LPBF compositions dropped after {v('al_repeat_runs_max')} runs short of {v('lpbf_g_d25'):.0f} g "
           f"(B, mean a year): {results['B']['lpbf_abandoned'].mean():.1f}."]
    split = []
    for k in ("A", "B", "C"):
        d = results[k]
        tot = d["staff_h"].mean()
        split.append(f"{k}: atomizer {d['staff_atom'].mean() / tot:.0%}, printing {d['staff_print'].mean() / tot:.0%}, "
                     f"characterization {d['staff_char'].mean() / tot:.0%}, repairs {d['staff_repair'].mean() / tot:.0%}")
    md += ["", "Where the people-hours go (mean): " + "; ".join(split) + "."]
    # compact table, as in the README
    short = {"A": "A. Cu DED alone", "B": "B. Al LPBF alone",
             "C": "C. Both, sharing the atomizer, DED interlocked with it", "C2": "C2. Both, DED on its own circuit",
             "A+": "A+. Cu DED with PR 294's reliability changes", "B+": "B+. Al LPBF with the reliability changes",
             "Bb": "Bb. LPBF on blended bought powder (sensitivity)",
             "Bh": "Bh. LPBF, every Al run at the high-yield case (sensitivity)",
             "Af": "Af. Cu DED alone, half the characterization hours (sensitivity)",
             "C40": "C40. Both, 40 h a week of people (sensitivity)",
             "C5": "C5. Both, atomizer up to 5 runs a week (sensitivity)",
             "Acal": "First year from the order: DED alone", "Bcal": "First year from the order: LPBF alone",
             "Ccal_L": "First year from the order: LPBF, then DED",
             "Ccal_D": "First year from the order: DED, then LPBF"}

    def bnd(d, col, fmt="{:,.0f}"):
        return f"{fmt.format(q(d[col], 50))} ({fmt.format(q(d[col], 10))}-{fmt.format(q(d[col], 90))})"

    md += ["", "## Compact table (as in the README)", "",
           "| Scenario | Compositions a year | on the DED | on the LPBF | Good atomizer lots a week | Powder used, kg | "
           "$ a composition | of which argon | People-hours a composition |", "|---|---|---|---|---|---|---|---|---|"]
    for scen in SCENARIOS:
        k = scen["key"]
        if k not in short:
            continue
        d = results[k]
        md.append("| " + " | ".join([
            short[k], bnd(d, "screened"), f"{q(d['screened_ded'], 50):,.0f}" if scen["ded"] else "",
            bnd(d, "screened_lpbf") if scen["lpbf"] else "", f"{d['lots_week'].mean():.2f}",
            f"{d['kg_powder'].mean():.1f}", bnd(d, "usd_per_comp"), f"{q(d['argon_usd_per_comp'], 50):,.0f}",
            bnd(d, "h_per_comp", "{:.1f}")]) + " |")
    (OUT / "twin_summary.md").write_text("\n".join(md) + "\n")
    # daily medians for the figure and for anyone re-plotting
    daily = {"day": np.arange(1, DAYS + 1)}
    for k in ("A", "B", "C", "C2"):
        cd, cl = curves[k]
        tot = cd + cl
        daily[f"{k}_p10"], daily[f"{k}_p50"], daily[f"{k}_p90"] = (np.percentile(tot, p, axis=0) for p in (10, 50, 90))
    pd.DataFrame(daily).to_csv(OUT / "twin_daily_median.csv", index=False)
    plot(results, curves)
    print((OUT / "twin_summary.md").read_text())
    print((OUT / "reliability_check.md").read_text())


def plot(results, curves):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"A": "#257de0", "B": "#f47230", "C": "#00b894"}  # dataviz reference slots 1-3 (validated)
    labels = {"A": "Cu DED alone", "B": "Al LPBF alone", "C": "Both, sharing the atomizer"}
    short = {"A": "Cu DED alone", "B": "Al LPBF alone", "C": "Both, sharing\nthe atomizer"}
    plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})
    fig = plt.figure(figsize=(14, 5.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.55, 1, 1], wspace=0.5)
    ax = fig.add_subplot(gs[0])
    x = np.arange(1, DAYS + 1)
    p50s = {}
    for k in ("A", "C", "B"):
        cd, cl = curves[k]
        tot = cd + cl
        p10, p50, p90 = (np.percentile(tot, p, axis=0) for p in (10, 50, 90))
        ax.fill_between(x, p10, p90, color=colors[k], alpha=0.15, linewidth=0)
        ax.plot(x, p50, color=colors[k], linewidth=2)
        p50s[k] = p50
    ymax = max(np.percentile(curves[k][0] + curves[k][1], 90, axis=0)[-1] for k in ("A", "B", "C"))
    # direct labels inside the plot, right-aligned near the end of each median line
    for k, dy, va in (("C", 0.05, "bottom"), ("A", -0.07, "top"), ("B", 0.05, "bottom")):
        y = p50s[k][-1]
        ax.text(DAYS - 2, y + dy * ymax, f"{labels[k]}: {y:.0f} a year", ha="right", va=va, fontsize=11,
                color="#191919", bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    ax.set_xlim(0, DAYS)
    ax.set_ylim(0, ymax * 1.12)
    ax.set_xlabel("Working days after commissioning")
    ax.set_ylabel("Compositions screened (cumulative)")
    ax.set_title("A year of alloy screening in CB 154 (simulated)", loc="left", fontsize=13)
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.text(0.02, 0.80, f"Line: median of {N_RUNS} simulated years\nBand: 10th-90th percentile",
            transform=ax.transAxes, va="top", fontsize=10, color="#666666")
    for i, (col, title, fmt) in enumerate([("usd_per_comp", "Consumables, argon and\npowder per composition",
                                            "${:,.0f}"),
                                           ("h_per_comp", "People-hours per\ncomposition", "{:.1f} h")]):
        axb = fig.add_subplot(gs[i + 1])
        keys = ["A", "B", "C"]
        med = np.array([q(results[k][col], 50) for k in keys])
        lo = np.array([q(results[k][col], 10) for k in keys])
        hi = np.array([q(results[k][col], 90) for k in keys])
        ypos = np.arange(len(keys))[::-1]
        axb.set_axisbelow(True)
        axb.grid(axis="x", color="#e5e5e5", linewidth=0.8)
        axb.barh(ypos, med, color=[colors[k] for k in keys], height=0.5)
        axb.errorbar(med, ypos, xerr=[med - lo, hi - med], fmt="none", ecolor="#666666", elinewidth=1.2, capsize=3)
        xmax = hi.max() * 1.45
        for yv, mv, hv in zip(ypos, med, hi):
            axb.text(hv + 0.03 * xmax, yv, fmt.format(mv), va="center", fontsize=11, color="#191919")
        axb.set_yticks(ypos)
        axb.set_yticklabels([short[k] for k in keys])
        axb.set_xlim(0, xmax)
        axb.set_title(title, loc="left", fontsize=12)
        axb.tick_params(axis="y", length=0)
    fig.text(0.01, 0.005, "Simulated with custom-ded/compare/twin.py (Monte Carlo; inputs from PR 294 and this study, "
             "many of them estimates). Bars: median; whiskers: 10th-90th percentile. Machines and labor not costed.",
             fontsize=9, color="#666666")
    fig.savefig(IMG / "twin.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
