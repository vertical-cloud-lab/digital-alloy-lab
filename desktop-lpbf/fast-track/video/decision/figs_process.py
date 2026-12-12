"""Process-window, build-rate and performance slides, from the final simulation run (PR 294, PR 377).

Source: desktop-lpbf/fast-track/analysis/out/configurations/process/process_by_laser.csv (commit f27181c4): the
Eagar-Tsai model in process/meltpool.py with King's keyhole criterion and Tang's lack-of-fusion criterion, at the
lens's spot for each laser, 30 µm layers, a 200 °C plate and the scan head's 1.25 m/s. AlSi10Mg is calibrated on 15
published tracks (status: simulated); 316L is an estimate throughout, as the run's README says.
"""
from __future__ import annotations

import csv

import facts as FA
from facts import F, num

SRC = "analysis/out/configurations/process/process_by_laser.csv"


def table():
    p = FA.SIMS / "process" / "process_by_laser.csv"
    if not p.exists():
        raise ImportError("the simulation run's process table is not merged yet")
    out = {}
    with open(p, newline="") as f:
        for r in csv.DictReader(f):
            out[(r["laser_id"], r["alloy"])] = r
    return out


T = table()
AL, SS = "AlSi10Mg", "316L"


def rate(lid, alloy):
    return num(T[(lid, alloy)]["build_rate_cm3_h"])


def facts_in():
    """Put the process numbers the narration states into facts.F, with their status."""
    for lid in ("L1", "L1b", "L1v1", "L1c", "L1p1", "L1p3"):
        for alloy in (AL, SS):
            r = T[(lid, alloy)]
            F.put(f"rate.{lid}.{alloy}", num(r["build_rate_cm3_h"]), r["status"],
                  f"{SRC} row {lid}, {alloy}: build_rate_cm3_h")
    r = T[("L1", AL)]
    F.put("window.al", (num(r["window_P_lo_W_at_1.25_m_s"]), num(r["window_P_hi_W_at_1.25_m_s"]),
                        num(r["P_keyhole_bound_W_at_1.25_m_s"])), r["status"],
          f"{SRC} row L1, AlSi10Mg: window at 1.25 m/s and the keyhole bound")
    r = T[("L1", SS)]
    F.put("window.ss", (num(r["window_P_lo_W_at_1.25_m_s"]), num(r["window_P_hi_W_at_1.25_m_s"]),
                        num(r["P_keyhole_bound_W_at_1.25_m_s"])), r["status"],
          f"{SRC} row L1, 316L: window at 1.25 m/s and the keyhole bound")
    for lid in ("L1", "L1b"):
        r = T[(lid, AL)]
        F.put(f"t3h.{lid}", num(r["t3_three_bars_no_dwell_h"]), r["status"],
              f"{SRC} row {lid}, AlSi10Mg: t3_three_bars_no_dwell_h")
        F.put(f"d40h.{lid}", num(r["ft1_first_build_no_dwell_h"]), r["status"],
              f"{SRC} row {lid}, AlSi10Mg: ft1_first_build_no_dwell_h")


facts_in()


def slides():
    lo, hi, kh = F("window.al")
    slo, shi, skh = F("window.ss")
    a400, a200 = rate("L1", AL), rate("L1b", AL)
    s400, s200 = rate("L1", SS), rate("L1b", SS)
    big_al, big_ss = rate("L1p3", AL), rate("L1p3", SS)
    drop_al = 100 * (1 - a200 / a400)
    drop_ss = 100 * (1 - s200 / s400)
    S = []
    S.append(dict(
        id="window", chapter="laser",
        title=f"At the {F('spot_um')} µm spot, the keyhole margin caps the power near {hi:.0f} W: "
              "300, 400 and 500 W lasers run at the same point",
        kind="chart",
        spec=dict(fn="power_ladder", args=dict(
            rows=[dict(label="AlSi10Mg", lo=lo, hi=hi, keyhole=kh),
                  dict(label="316L", lo=slo, hi=shi, keyhole=max(skh, shi + 0.01))],
            marks=[(200, "200 W"), (300, "300 W"), (400, "400 W"), (500, "500 W")],
            xlabel="Laser power at the bed (W), at the scan head's 1.25 m/s",
            note="Melt-pool model, 30 µm layers, 200 °C plate. AlSi10Mg: simulated. 316L: estimate.")),
        narration=[
            f"The simulations placed each laser on the process window. At this spot and the scan head's top "
            f"speed, the aluminum alloy melts fully from about {lo:.0f} watts, and above {hi:.0f} the keyhole "
            "margin is used up.",
            "So 300, 400 and 500 watt lasers all run at the same point. The 200 watt laser fits the aluminum "
            "window, but falls below the one for 316 L."]))
    S.append(dict(
        id="buildrate", chapter="laser",
        title=f"A 200 W laser builds {drop_al:.0f} % slower in AlSi10Mg and {drop_ss:.0f} % slower in 316L; "
              "300 W already gives the full rate",
        kind="chart",
        spec=dict(fn="grouped_bars", args=dict(
            groups=["200 W", "300 W", "400 W", "500 W", "500 W, 103 µm spot"],
            series=["AlSi10Mg", "316L"],
            values=[[a200, rate("L1v1", AL), a400, rate("L1c", AL), big_al],
                    [s200, rate("L1v1", SS), s400, rate("L1c", SS), big_ss]],
            ylabel="Build rate while scanning (cm³/h)", fmt="{:.1f}", ylim=(0, 24),
            note="76 µm spot except the last group. AlSi10Mg: simulated. 316L: estimate.")),
        narration=
            f"While scanning, the 200 watt laser builds about {a200:.0f} cubic centimeters an hour in the aluminum "
            f"alloy, against {a400:.0f} for the others: {drop_al:.0f} percent less, and {drop_ss:.0f} percent less "
            "in 316 L, an estimate. More power pays off only with a larger spot."))
    return S


def config_slides(cs):
    """The side-by-side performance table for the six configurations: the scan rate, the three-bar build time with
    the dwell that holds the plate within 10 K, the circuits and the chiller (the run's thermal and power tables),
    and the oxygen level."""
    SC = FA.SC

    def hours(lid):
        return num(SC[lid]["thermal_t3_build_time_plus10K_h"])

    def power(lid, chiller):
        n = int(num(SC[lid]["power_circuits_total"]))
        return f"{n}, {chiller}"

    PRC = ("L1p1", "L1p8", "L1p2")
    rows = []
    for c in cs:
        lid = c["laser"]
        if c["id"] == "E":
            ra, rs = [rate(k, AL) for k in PRC], [rate(k, SS) for k in PRC]
            hs = [hours(k) for k in PRC]
            cell_rate = f"{min(ra):.0f}–{max(ra):.0f} / {min(rs):.0f}–{max(rs):.0f}"
            cell_h = f"{min(hs):.1f}–{max(hs):.1f} h" if round(min(hs), 1) != round(max(hs), 1) else f"{hs[0]:.1f} h"
            cell_p = (power("L1p1", "chiller"), "warn")
        else:
            cell_rate = f"{rate(lid, AL):.1f} / {rate(lid, SS):.1f}"
            cell_h = f"{hours(lid):.1f} h"
            if c["cooling"] == "air":
                cell_p = (power(lid, "no chiller"), "good")
            else:
                cell_p = (power(lid, "chiller"), "warn")
        if c["id"] == "F":
            cell_h = "cubes only"
            cell_p = (f"{int(num(SC['L1']['power_circuits_total'])) + 1}, chiller", "warn")
        o2 = (c["o2"], "good") if "under" in c["o2"] else c["o2"]
        rows.append(dict(label=f"{c['id']}   {c['name']}", cells=[cell_rate, cell_h, cell_p, o2]))
    h_all = [hours(c["laser"]) for c in cs if c["id"] != "F"]
    return [dict(
        id="config-perf", chapter="decide",
        title=f"With the dwell, every laser builds three bars in about {max(h_all):.1f} h; the configurations differ "
              "in circuits, cooling and oxygen",
        kind="table",
        spec=dict(cols=["cm³/h, Al / 316L", "Three bars", "Circuits, cooling", "Oxygen"], label_w=400,
                  row_h=106, highlight_row=1, px=35, rows=rows,
                  foot="Rates: AlSi10Mg simulated, 316L an estimate. Three bars: AlSi10Mg, with the dwell that "
                       "holds the plate within 10 K. Oxygen: expected levels. F: one more circuit, for its "
                       "pump."),
        narration="Performance barely separates them. With the dwell, every laser builds three bars in about "
                  "five and a half hours. D needs only two ordinary circuits and no chiller. Only the vacuum cube "
                  "should bring oxygen under 100 parts per million, on four circuits and with the small bed "
                  "only.")]
