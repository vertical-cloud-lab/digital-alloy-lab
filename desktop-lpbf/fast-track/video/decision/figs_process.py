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
    """v3 (PR 414): the melt-pool model's tool, calibration and limits beside the window, then how to read it."""
    import methods as MT
    lo, hi, kh = F("window.al")
    slo, shi, skh = F("window.ss")
    a200, a300 = rate("L1b", AL), rate("L1v1", AL)
    s200, s300 = rate("L1b", SS), rate("L1v1", SS)
    big_al, big_ss = rate("L1p3", AL), rate("L1p3", SS)
    big_spot = num(T[("L1p3", AL)]["spot_um"])
    drop_al = 100 * (1 - a200 / a300)
    drop_ss = 100 * (1 - s200 / s300)
    same = all(abs(rate(k, AL) - a300) < 0.01 for k in ("L1", "L1c"))
    if not same:
        raise ValueError("the 300, 400 and 500 W lasers no longer share one build rate: reword the build-rate slide")
    S = []
    S.append(dict(
        id="window", chapter="laser",
        title=f"At the {F('spot_um')} µm spot, the keyhole margin caps the power near {hi:.0f} W: the plan's 300 W "
              "runs at the same point as 400 and 500 W",
        kind="chart",
        spec=dict(fn="power_ladder", args=dict(
            rows=[dict(label="AlSi10Mg", lo=lo, hi=hi, keyhole=kh),
                  dict(label="316L", lo=slo, hi=shi, keyhole=max(skh, shi + 0.01))],
            marks=[(200, "200 W"), (300, "300 W"), (400, "400 W"), (500, "500 W")],
            xlabel="Laser power at the bed (W), at 1.25 m/s", left=0.23),
            panel=MT.panel("window", 0), ref=MT.ref("window")),
        beats=[dict(panel=MT.panel("window", k)) for k in range(1, MT.nbeats("window"))],
        narration=[
            "Which laser power does the process need? The simulation run answers with a melt-pool model, the "
            "Eagar–Tsai solution for a moving spot, in the repo's own Python. It has no latent heat, no flow in "
            "the pool and no powder layer, so it's a quick screen, not a full melt-pool simulation. It uses the "
            f"lens's {F('spot_um')} micron spot, 30 micron layers, a 200 degree plate, and the scan head's top "
            "speed, 1.25 meters a second.",
            "For the aluminum alloy, the model's absorptivity is fitted to 15 published single tracks. King's "
            "keyhole criterion sets the top of the window, kept at three quarters of its threshold for the "
            "aluminum alloy, and Tang's lack-of-fusion criterion sets the bottom. The keyhole threshold was "
            "measured in 316 L, and that alloy's inputs are handbook values, so its row is an estimate, with no "
            "margin kept below the threshold.",
            f"Blue is the usable window, light blue the margin kept below keyholing, and gray the two ways to fail. "
            f"The aluminum alloy fuses with margin from about {lo:.0f} watts, and above {hi:.0f} the keyhole margin "
            f"is used up; keyholing itself starts near {kh:.0f}. So, with no optics loss, the plan's 300 watt laser "
            f"runs at the same point as the 400 and the 500, at {100 * hi / 300:.0f} percent of its rating. If the "
            "powder absorbs a fifth less than fitted, it loses 6 to 7 percent of the rate, while a 400 watt laser "
            "loses nothing. The 200 watt laser fits the aluminum window, but at this speed it falls below the one "
            "for 316 L."]))
    rate_panel = [
        dict(head="How it is computed", items=[
            MT.item("Rate", "scan speed × hatch × 30 µm layer, while the beam is on: no recoating, jumps or "
                            "pauses"),
            MT.item("Setting", "each laser's best point in the window on the last slide"),
            MT.item("200 W", f"AlSi10Mg: a narrower hatch at 1.25 m/s, {100 * a200 / a300:.0f} % of the rate; "
                             f"316L: slower, {100 * s200 / s300:.0f} %"),
            MT.item("Larger spot", f"a used Raycus RFL-C500 (M² 1.3) with an assumed collimator: {big_spot:.0f} µm, "
                                   "so it can use more power", est=True),
        ]),
        dict(head="How to read it", items=[
            MT.item("Bars", "cm³ an hour while scanning"),
            MT.item("Blue", "AlSi10Mg, from the calibrated model"),
            MT.item("Orange", "316L", est=True),
            MT.item("Middle pair", "the plan's 300 W, and the 400 and 500 W: one best point, one rate, with no "
                                   f"optics loss (300 W at {100 * hi / 300:.0f} % of its rating)"),
        ])]
    S.append(dict(
        id="buildrate", chapter="laser",
        title=f"A 200 W laser builds {drop_al:.0f} % slower in AlSi10Mg and {drop_ss:.0f} % slower in 316L; the "
              "plan's 300 W already gives the full rate",
        kind="chart",
        spec=dict(fn="grouped_bars", args=dict(
            groups=["200 W", "300, 400\nor 500 W", f"500 W,\n{big_spot:.0f} µm spot"],
            series=["AlSi10Mg", "316L"],
            values=[[a200, a300, big_al], [s200, s300, big_ss]],
            ylabel="Build rate while scanning (cm³/h)", fmt="{:.1f}", ylim=(0, 24), bottom=0.19),
            panel=rate_panel[0], ref=MT.ref("buildrate")),
        beats=[dict(panel=rate_panel[1])],
        narration=[
            "The build rate follows from each laser's best point: scan speed, times hatch spacing, times layer "
            "thickness, while the beam is on, so recoating and pauses aren't in it. The 200 watt laser has to "
            "narrow its hatch to fuse fully at full speed.",
            f"So it builds about {a200:.0f} cubic centimeters an hour in the aluminum alloy, against {a300:.0f} for "
            f"the plan's 300 watt laser and the stronger ones: {drop_al:.0f} percent less, and {drop_ss:.0f} "
            "percent less in 316 L, an estimate. More power pays off only with a larger spot, like the "
            f"{big_spot:.0f} micron spot a used Raycus laser would give with an assumed collimator: an estimate."]))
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
        rows.append(dict(id=c["id"], label=c["label"], sub=c["sub"], cells=[cell_rate, cell_h, cell_p, o2]))
    h_all = [hours(c["laser"]) for c in cs if c["id"] != "F"]
    return [dict(
        id="config-perf", chapter="decide",
        title=f"Every FT-1 configuration builds three bars in about {max(h_all):.1f} h; they differ in circuits, cooling "
              "and oxygen",
        kind="table",
        spec=dict(cols=["cm³/h,\nAl / 316L", "Three bars", "Circuits,\ncooling", "Oxygen"], label_w=520,
                  row_h=100, highlight_row=[c["id"] for c in cs].index("D"), px=35, rows=rows, head_h=110,
                  foot="Rates: AlSi10Mg simulated, 316L an estimate. Three bars: AlSi10Mg, pausing to hold 10 K, "
                       "at 30 % absorbed (an estimate). Oxygen: an estimate.",
                  ref="analysis/out/configurations/configurations.csv (README.md §1, §2 and §6, by laser)"),
        narration="Performance barely separates them. With the pause, every laser builds three bars in about "
                  "5.6 hours. D, the plan, needs only two ordinary circuits and no chiller. Only F, "
                  "FT-1V in its vacuum cube, should bring oxygen under 100 parts per million, on four circuits and "
                  "with the small bed only.")]
