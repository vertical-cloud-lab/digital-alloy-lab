"""The simulation chapter's slides, from the final simulation run (PR 294: `SIMS FINAL READY` and its updates).

Source: desktop-lpbf/fast-track/analysis/out/configurations/ as merged from PR 377 (commit f27181c4): the table
configurations.csv, and the area files gas/convergence.csv (every mesh of each flow case) and struct/results.json
(the frame cases the table has no column for). What each number is:

    build time   the thermal finite-element model of each bed (simulated), scaled to each laser (hand calculation)
    frame        CalculiX, first natural frequency with bolted joints (simulated)
    gas          OpenFOAM, k-omega SST, three or four meshes a case (simulated); the lift range is one published
                 correlation for 63 µm powder
    spatter      droplets tracked through those flow fields (simulated)
    powder       PR 355's hopper DEM (from the repo; no new run)

Nothing here has been built or measured. The charts are drawn with this video's own chart functions, from the
numbers, so their text keeps the video's 24 pt floor; the run's own plots are in analysis/out/configurations/plots/.
"""
from __future__ import annotations

import csv
import json
import re

import facts as FA
import methods as MT
import figs_process  # noqa: F401  (puts the process numbers into facts.F)
from facts import F, num

SRC = "analysis/out/configurations/configurations.csv"
GAS = "analysis/out/configurations/gas/convergence.csv"
STRUCT = "analysis/out/configurations/struct/README.md"
BEDS = [("FT-1-d40", "Ø40 bed, purge box"), ("FT-1V", "Ø40 bed, vacuum cube"), ("FT-1T3", "Three-bar bed, purge box")]
LIFT = (0.053, 0.118)            # Pa: the range where loose 63 µm powder can start to lift (gas/README.md)
F1_MIN = 60.0                    # Hz: the frame's minimum first natural frequency (desktop-lpbf/fast-track README)

if not FA.SC or "FT-1-d40" not in FA.SC or "struct_f1_full_head_g4b_Hz" not in FA.SC["FT-1-d40"]:
    raise ImportError("the final simulation run's configurations.csv is not merged yet")


def g(cid, col):
    return num(FA.SC[cid][col])


def shear_by_mesh():
    """Peak shear at the powder on every mesh of each case, from gas/convergence.csv (current CAD; for the three-bar
    bed also the repo's fine mesh of the same nozzle fix on the earlier CAD, which is the table's headline value)."""
    out = {"FT-1-d40": {}, "FT-1V": {}, "FT-1T3": {}}
    with open(FA.SIMS / "gas" / "convergence.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["metric"] != "bed_shear_max (Pa)":
                continue
            cid = r["case"].split(":")[0]
            m = re.search(r"\((\w+) to (\w+)\)\s*$", r["case"])
            if cid not in out or not m:
                continue
            tag = "" if "current CAD" in r["case"] else "repo "
            out[cid][tag + m.group(1)] = float(r["coarse"])
            out[cid][tag + m.group(2)] = float(r["fine"])
    return out


SHEAR = shear_by_mesh()


def shear_range(cid):
    """The range the run's README gives: the fine and the finest mesh on the Ø40 bed (box and cube); on the three-bar
    bed the repo's fine mesh (0.106 Pa, the table's value) to the finest mesh of today's CAD."""
    s = SHEAR[cid]
    if cid == "FT-1T3":
        vals = [s["repo fine"], s["coarse"], s["medium"], s["fine"]]
    else:
        vals = [s["fine"], s["xfine"]]
    return min(vals), max(vals)


def struct_cases():
    """First natural frequencies the table has no column for, from struct/README.md's sentence on the full head."""
    t = (FA.SIMS / "struct" / "README.md").read_text()
    m = re.search(r"g4b, brace ends stiffened, feet fixed: ([\d.]+) Hz", t)
    n = re.search(r"g4b, every joint at the stiff end[^:]*: ([\d.]+) Hz", t)
    if not (m and n):
        raise ImportError("struct/README.md no longer states the full-head cases")
    return dict(rigid_feet=float(m.group(1)), stiff_joints=float(n.group(1)))


ST = struct_cases()


def facts_in():
    for cid, _ in BEDS:
        lo, hi = shear_range(cid)
        F.put(f"gas.{cid}.shear_Pa", (round(lo, 3), round(hi, 3)), "simulated",
              f"{GAS}: bed_shear_max over the meshes run ({', '.join(f'{k} {v:.3f}' for k, v in SHEAR[cid].items())})")
        for col in ("argon_flow_L_min", "gas_sheet_speed_mean_m_s", "gas_fume_caught_pct",
                    "gas_spatter_alsi10mg_back_on_build_pct", "gas_spatter_alsi10mg_back_on_build_still_pct"):
            F.put(f"gas.{cid}.{col}", g(cid, col), "simulated", f"{SRC} row {cid}: {col}")
    F.put("gas.lift_Pa", LIFT, "computed", "analysis/out/configurations/gas/README.md: the range where loose 63 µm "
                                          "powder can start to lift (one published correlation)")
    for cid in ("FT-1-d40", "FT-1T3"):
        for col in ("dose_factor_pulsed", "strokes_per_full_hopper_pulsed", "layers_needed_30um"):
            F.put(f"powder.{cid}.{col}", g(cid, col), "from repo", f"{SRC} row {cid}: {col} (PR 355's hopper DEM)")
        for col in ("thermal_plate_drift_no_dwell_A0.3_K", "thermal_plate_drift_no_dwell_A0.6_K",
                    "thermal_build_time_plus10K_A0.3_h", "thermal_build_time_plus10K_A0.6_h"):
            F.put(f"thermal.{cid}.{col}", g(cid, col), "simulated", f"{SRC} row {cid}: {col}")
    for lid in ("L1b", "L1v1", "L1", "L1c"):
        F.put(f"t3h10.{lid}", g(lid, "thermal_t3_build_time_plus10K_h"), "hand calculation",
              f"{SRC} row {lid}: thermal_t3_build_time_plus10K_h (the bed's finite-element result scaled to the laser)")
    S = "analysis/out/configurations/configurations.csv rows FT-1-machined and FT-1-flat: "
    F.put("f1.machined", g("FT-1-machined", "struct_f1_bolted_Hz"), "simulated", S + "struct_f1_bolted_Hz")
    F.put("f1.flat", g("FT-1-flat", "struct_f1_bolted_Hz"), "simulated", S + "struct_f1_bolted_Hz")
    F.put("f1.joints", (g("FT-1-machined", "struct_f1_soft_joints_Hz"), 54.7), "simulated",
          S + "struct_f1_soft_joints_Hz; the stiff end is struct/README.md's joint table")
    F.put("f1.full", g("FT-1-machined", "struct_f1_full_head_Hz"), "simulated", S + "struct_f1_full_head_Hz")
    F.put("f1.stiffer", g("FT-1-machined", "struct_f1_g4b_Hz"), "simulated", S + "struct_f1_g4b_Hz")
    F.put("f1.stiffer_full", g("FT-1-machined", "struct_f1_full_head_g4b_Hz"), "simulated",
          S + "struct_f1_full_head_g4b_Hz")
    F.put("f1.stiffer_full_rigid_feet", ST["rigid_feet"], "simulated", STRUCT + ": g4b, brace ends stiffened, feet "
                                                                       "fixed, full head")


facts_in()


def _beats(key):
    """The side panel's later states (beat 0 is the slide's own spec)."""
    return [dict(panel=MT.panel(key, k)) for k in range(1, MT.nbeats(key))]


def _chart(fn, key, **args):
    return dict(fn=fn, args=args, panel=MT.panel(key, 0), ref=MT.ref(key))


def slides():
    """v3 (PR 414): every result with its tool and setup, how to read it, its source and its estimates on screen."""
    S = []
    d40, t3 = "FT-1-d40", "FT-1T3"

    # ---- 0 what the models are
    S.append(dict(
        id="sims-intro", chapter="sims",
        title="Five models stand behind this chapter, all built from the CAD; none has been checked on hardware yet",
        kind="table",
        spec=dict(cols=["Tool", "What it rests on"], label_w=330, row_h=112, px=36, head_h=100, rows=[
            dict(label="Build time", cells=["the repo's own heat-flow code", ("the share of the beam absorbed", "warn")]),
            dict(label="Frame", cells=["CalculiX 2.21", ("joint and foot stiffness", "warn")]),
            dict(label="Gas flow", cells=["OpenFOAM v2406", ("peak shear unsettled: three bars, cube", "warn")]),
            dict(label="Spatter", cells=["droplets tracked in that flow", ("droplet sizes and speeds", "warn")]),
            dict(label="Powder", cells=["LAMMPS particles (PR 355)", ("softened grains; no new run", "warn")])],
            foot="On each chart: the tool and setup on the right, then how to read it; the source file on the bottom "
                 "line; a yellow tag on every value that is an estimate.",
            ref="analysis/out/configurations/README.md §1–8 (the final simulation run, PR 377)"),
        narration=[
            "This chapter shows what the simulations say, and now also how each one was made. Five models stand "
            "behind it. The build time comes from the repo's own heat-flow code, the frame from CalculiX, the gas "
            "flow from OpenFOAM, the spatter from droplets tracked through that flow, and the powder dose from a "
            "particle simulation in LAMMPS.",
            "Each one rests on assumed values, listed on the right. And none of them has been checked on hardware "
            "yet. On each chart, the tool and its setup come first on the right, then how to read the chart. The "
            "source file is on the bottom line, and a yellow tag marks every value that is an estimate."]))

    # ---- 1 build time: the plate, not the laser
    lids = ("L1b", "L1v1", "L1", "L1c")
    nd = [num(figs_process.T[(lid, "AlSi10Mg")]["t3_three_bars_no_dwell_h"]) for lid in lids]
    wd = [F("t3h10.L1b"), F("t3h10.L1v1"), F("t3h10.L1"), F("t3h10.L1c")]
    best = [g(lid, "alsi10mg_best_power_W") for lid in lids]
    d_lo, d_hi = g(t3, "thermal_plate_drift_no_dwell_A0.3_K"), g(d40, "thermal_plate_drift_no_dwell_A0.6_K")
    t_lo, t_hi = g(t3, "thermal_build_time_plus10K_A0.3_h"), g(t3, "thermal_build_time_plus10K_A0.6_h")
    c_lo, c_hi = g(d40, "thermal_build_time_plus10K_A0.3_h"), g(d40, "thermal_build_time_plus10K_A0.6_h")
    S.append(dict(
        id="sims-build", chapter="sims",
        title=f"FT-1T3: holding the plate within 10 K, three tensile bars take about {max(wd):.1f} hours with "
              "each of these four IPG lasers, 200 W to 500 W",
        kind="chart",
        spec=_chart("grouped_bars", "thermal",
                    groups=["200 W", "300 W\nthe plan", "400 W", "500 W"],
                    series=["scanning and recoating", "with the pause that holds 10 K"],
                    values=[nd, wd], ylabel="Hours for three tensile bars, AlSi10Mg", fmt="{:.1f}", ylim=(0, 7.4),
                    bottom=0.17),
        beats=_beats("thermal"),
        narration=[
            "First, the build time, for FT-1T3, the machine with the three-bar bed. It comes from the repo's own "
            "three-dimensional heat-flow code, not CalculiX. The bed's parts are meshed from the CAD in "
            "tetrahedra, three and a quarter millimeters on the plate; finer meshes change the result by under one "
            "percent. The laser's heat is spread evenly over the scanned area, so the melt pool itself isn't "
            "resolved.",
            "Heaters hold the plate at 200 degrees Celsius, and the argon flow and radiation carry heat away. "
            "Three inputs are assumed: the plate absorbs 30 percent of the beam's energy, the contact between the "
            "plate and its heater passes a set amount of heat, and a tenth of a millimeter gap surrounds the plate. "
            "All three are estimates.",
            "Blue is scanning and recoating alone. Orange adds the pause each layer needs to hold the plate's "
            "average within 10 kelvin of its set point, a band chosen for this study. With that pause, three "
            f"tensile bars take about {max(wd):.1f} hours with each of these lasers, and 5.5 to 6.2 across every "
            "candidate the run modeled: the plate's cooling sets the pace, not "
            f"the laser. The 300, 400 and 500 watt lasers even run at the same {best[1]:.0f} watts, the top of the "
            "process window, so the plan's 300 watt laser loses nothing here."]))

    S.append(dict(
        id="sims-build-est", chapter="sims",
        title=f"That rests on an estimate: if the plate absorbs 60 % instead of 30 %, FT-1T3's build takes "
              f"{t_hi:.0f} hours",
        kind="chart",
        spec=dict(fn="bars_above", args=dict(
            rows=[dict(label="FT-1T3, three tensile bars", sub="30 % absorbed", value=t_lo, text=f"{t_lo:.1f} h",
                       emph=True, est=True),
                  dict(label="FT-1T3, three tensile bars", sub="60 % absorbed", value=t_hi,
                       text=f"{t_hi:.1f} h", est=True),
                  dict(label="FT-1, Ø40 bed, first coupons", sub="30 % absorbed", value=c_lo, text=f"{c_lo:.1f} h",
                       emph=True, est=True),
                  dict(label="FT-1, Ø40 bed, first coupons", sub="60 % absorbed", value=c_hi,
                       text=f"{c_hi:.1f} h", est=True)],
            xlim=(0, 14), ticks=[0, 4, 8, 12], xlabel="Hours for one build, holding the plate within 10 K",
            pitch=150, top=0.92),
            panel=dict(head="How to read it", items=[
                MT.item("Bars", "hours for one build, with the pause each layer needs to hold the plate within "
                                "10 K"),
                MT.item("Blue", "the base case: the plate absorbs 30 % of the beam", est=True),
                MT.item("Gray", "the high end: 60 % absorbed", est=True),
                MT.item("Tool", "the same thermal model as the last slide: one steady sweep of laser heat, read "
                                "at each share")]),
            ref=MT.ref("thermal")),
        beats=[dict(panel=dict(head="What it rests on", items=[
            MT.item("Absorbed", "the share of the beam's energy the plate takes in: 30 % in the base case, 60 % as "
                                "the high end, not measured", est=True),
            MT.item("No pause", f"the plate would climb {d_lo:.0f} to {d_hi:.0f} K over its set point, once steady"),
            MT.item("In a layer", "the swing within each layer, 4 to 21 K, is not counted"),
            MT.item("To settle it", "a thermocouple on the plate in the first builds")]))],
        narration=[
            "That result rests on the absorbed share. If the plate takes in 60 percent of the beam instead of 30, "
            f"each layer takes twice as long: about {t_hi:.0f} hours for the three bars, and about {c_hi:.0f} "
            "hours instead of "
            f"{c_lo:.1f} for the 40 millimeter bed's first coupons.",
            f"With no pause at all, the plate would climb {d_lo:.0f} to {d_hi:.0f} kelvin over its set point once "
            "it settles, depending on the bed and the absorbed share. A thermocouple on the plate in the first "
            "builds will show which end is right."]))

    # ---- 2 the frame
    rows = [
        dict(label="Machined head mount", sub="as drawn, feet clamped", value=F("f1.machined")),
        dict(label="Flat-stacked head mount", sub="as drawn, feet clamped", value=F("f1.flat")),
        dict(label="With the full head, 10.4 kg", sub="as drawn, feet clamped", value=F("f1.full")),
        dict(label="Braced: two diagonals, stiff brace ends", sub="feet on thick plates", value=F("f1.stiffer_full")),
        dict(label="The same, feet clamped", sub="an upper bound", value=F("f1.stiffer_full_rigid_feet"),
             emph=True),
    ]
    for r in rows:
        r["text"] = f"{r['value']:.1f} Hz"
    S.append(dict(
        id="sims-frame", chapter="sims",
        title=f"The FT-1 frame is under its {F1_MIN:.0f} Hz minimum: with the full head, the braced frame clears it "
              "only on clamped feet",
        kind="chart",
        spec=_chart("bars_above", "frame", rows=rows, xlim=(0, 80), ticks=[0, 20, 40, 60, 80],
                    marks=[(F1_MIN, f"{F1_MIN:.0f} Hz minimum")], xlabel="First natural frequency (Hz)", pitch=118,
                    top=0.90, label_min_x=F1_MIN),
        beats=_beats("frame"),
        narration=[
            "Second, the stiffness of FT-1's frame, from CalculiX 2.21, a finite-element code. The frame comes "
            "from the CAD, meshed in 12 millimeter tetrahedra; meshes from 16 down to 7 millimeters agree within "
            "two tenths of a hertz. Each T-slot bar is a tube with the catalog's stiffness, and the scan head and "
            "lens are one rigid, 7 kilogram body.",
            "The bolted joints are springs, with stiffness from Huth's formula: an estimate. The braced cases add "
            "two diagonals and stiffen all 16 brace ends, with second brackets. Most cases clamp the feet in place, "
            "with the bench left out, which gives an upper bound. On thick foot plates, which are springs too, the "
            "frame as drawn falls to 41.5 hertz. The aluminum is 6061, with no damping.",
            f"Read the bars against the {F1_MIN:.0f} hertz line, a minimum carried over from pull request 266 to "
            "keep building vibration away from the scan head's mirrors. The flat-stacked head mount is as stiff as "
            f"the machined one, {F('f1.flat'):.1f} against {F('f1.machined'):.1f} hertz, so the flat parts cost no "
            f"stiffness. With everything the head really carries, the frame drops to {F('f1.full'):.0f}. Bracing "
            f"it brings it to {F('f1.stiffer_full'):.0f} on thick foot plates, and only clamped feet take it "
            f"over {F1_MIN:.0f}."]))

    # ---- 3 gas: the shear at the powder
    rows = []
    for cid, name, sub in (("FT-1-d40", "FT-1, Ø40 bed", "purge box"), ("FT-1V", "FT-1V, Ø40 bed", "vacuum cube"),
                           ("FT-1T3", "FT-1T3, three-bar bed", "purge box")):
        lo, hi = shear_range(cid)
        rows.append(dict(label=name, sub=sub, low=lo, high=hi, emph=(cid == t3), text=f"{lo:.3f} to {hi:.3f} Pa"))
    lo3, hi3 = shear_range(t3)
    S.append(dict(
        id="sims-gas", chapter="sims",
        title=f"The gas: FT-1T3's peak shear at the powder is not settled, and its range runs past the top of the "
              "lift range",
        kind="chart",
        spec=_chart("ranges_above", "gas", rows=rows, xlim=(0, 0.20), ticks=[0, 0.05, 0.10, 0.15],
                    tick_labels=["0", "0.05", "0.10", "0.15"], pitch=150, top=0.84,
                    xlabel="Peak shear at the powder (Pa), over the meshes run",
                    bands=[(LIFT[0], LIFT[1], f"powder can start to lift: {LIFT[0]} to {LIFT[1]} Pa", "#fdecc4")]),
        beats=_beats("gas"),
        narration=[
            "Third, the gas over the bed, from OpenFOAM, version twenty-four oh six: a steady simulation of argon at room "
            "temperature, with the k-omega SST turbulence model. The whole box is modeled in 3D from the CAD, and "
            "the bed is a smooth, cold wall with no powder on it. The argon flows at 27 liters a minute over the "
            "40 millimeter bed, and 86 over the three-bar bed.",
            "Each case ran on three or four meshes, from 70,000 to one and a half million cells, for a set 600 or "
            "800 iterations, 650 on the three-bar bed's finest, and its readings had stopped drifting by the end. "
            "On the 40 millimeter bed in the "
            "purge box, the peak shear is good to about 5 percent either way. In the vacuum cube and on the "
            "three-bar bed, it doesn't settle.",
            "The peak is the highest shear in any one cell over the build area. It's judged against the range "
            f"where loose 63 micron powder can start to lift, {LIFT[0]} to {LIFT[1]} pascals, from Shao and Lu's "
            "dust model, which is itself uncertain by about a factor of two.",
            "Each bar spans the meshes run: the two finest on the 40 millimeter bed, and on the three-bar bed every "
            "mesh, with an earlier study's finest. On the 40 millimeter bed, in either enclosure, the "
            "peak sits low in the lift range. On the three-bar bed it runs from near the top to past it, so that "
            "bed needs a finer run, or a test with powder, before it's built."]))

    # ---- 4 spatter
    still = [g(d40, "gas_spatter_alsi10mg_back_on_build_still_pct"), g(t3, "gas_spatter_alsi10mg_back_on_build_still_pct")]
    on = [g(d40, "gas_spatter_alsi10mg_back_on_build_pct"), g(t3, "gas_spatter_alsi10mg_back_on_build_pct")]
    S.append(dict(
        id="sims-spatter", chapter="sims",
        title=f"The argon sheet cuts the spatter that falls back on the part from over half to {on[0]:.0f} to "
              f"{on[1]:.0f} %",
        kind="chart",
        spec=_chart("grouped_bars", "spatter", groups=["FT-1, Ø40 bed", "FT-1T3, three bars"],
                    series=["still argon", "with the argon sheet"], values=[still, on],
                    ylabel="Spatter back on the part's area (%)", fmt="{:.0f} %", ylim=(0, 72), bottom=0.17),
        beats=_beats("spatter"),
        narration=[
            "The same flow carries the spatter. The run's own tracker follows 9,000 aluminum droplets, 10 to 150 "
            "microns across and thrown at 1 to 10 meters a second, through OpenFOAM's flow, with drag, gravity and "
            "buoyancy. The droplets' sizes and speeds are assumed, not measured.",
            "In still argon, over half of them fall back on the part. With the argon sheet, "
            f"{on[0]:.0f} percent do on the 40 millimeter bed, and {on[1]:.0f} percent on the three-bar bed. "
            "A tracking step half as long changes them by under a tenth of a point, and the finer meshes agree "
            "within about half a point."]))

    # ---- 5 powder dose
    S.append(dict(
        id="sims-powder", chapter="sims",
        title=f"The powder: FT-1's Ø40 hopper drops {g(d40, 'dose_factor_pulsed'):.0f} layers' worth a stroke, so it "
              "can't run a build as drawn",
        kind="table",
        spec=dict(cols=["Powder a stroke", "A full hopper lasts"], label_w=300, row_h=170, px=36, head_h=110,
                  rows=[
                      dict(label="FT-1T3", cells=[
                          (f"{g(t3, 'dose_factor_pulsed'):.1f} layers", "good"),
                          (f"{g(t3, 'strokes_per_full_hopper_pulsed'):.0f} of {g(t3, 'layers_needed_30um'):.0f}",
                           "warn")]),
                      dict(label="FT-1, Ø40", cells=[
                          (f"{g(d40, 'dose_factor_pulsed'):.0f} layers", "bad"),
                          (f"{g(d40, 'strokes_per_full_hopper_pulsed'):.0f} of "
                           f"{g(d40, 'layers_needed_30um'):.0f}", "bad")])],
                  foot="Layers of 40 µm. A fill: strokes from a full hopper, of the layers one build needs. Not "
                       "simulated: the Ø40 hopper with a narrower slot or a shutter, or 316L.",
                  panel=MT.panel("powder", 0), ref=MT.ref("powder")),
        beats=_beats("powder"),
        narration=[
            "Fourth, the powder, from pull request 355's particle simulation in LAMMPS, not run again for this "
            "study. It models a one millimeter slice across the hopper's slot, with the bed sliding under it, and "
            "grains six times the powder's real size so that it runs in hours; four times gives the same dose "
            "within 8 percent.",
            "The grains are softened, so that the time step stays near a microsecond, and their adhesion, friction "
            "and rolling resistance are assumed. The vibrator runs at about 165 hertz for 0.15 seconds, then "
            "brakes. Nothing has been tried on hardware.",
            "The three-bar hopper drops about two 40 micron layers' worth a stroke, as intended, and a full hopper "
            "lasts about four fifths of a build. The 40 millimeter bed's hopper keeps flowing after the vibrator "
            f"stops: {g(d40, 'dose_factor_pulsed'):.0f} layers' worth a stroke, the first 22 simulated and the rest "
            "extrapolated. It needs a narrower slot or a shutter, and that fix isn't simulated yet."]))
    return S


def open_table():
    """What the simulations leave open, by machine (the risk chapter's first slide)."""
    lo3, hi3 = shear_range("FT-1T3")
    return dict(cols=["What the simulations show", "Before it builds"], label_w=440, row_h=140, px=35, rows=[
        dict(label="Every FT-1: the frame",
             cells=[(f"full head: {F('f1.full'):.0f} to {F('f1.stiffer_full'):.0f} Hz, under 60", "warn"),
                    "two diagonals, stiff ends; a rigid bench"]),
        dict(label="FT-1, Ø40: the hopper",
             cells=[(f"{g('FT-1-d40', 'dose_factor_pulsed'):.0f} layers' worth a stroke", "bad"),
                    "a 1.5 mm slot or a shutter"]),
        dict(label="FT-1T3: the gas",
             cells=[(f"shear {lo3:.2f} to {hi3:.2f} Pa: not settled", "warn"), "a finer run or a powder test"]),
        dict(label="FT-1V: the window",
             cells=[("focus shifts 3.3 × as far", "warn"), "a clean window; a 4th circuit"]),
    ], foot="Model results and hand calculations: nothing has been built or measured. 316L is an estimate "
            "throughout.",
        ref="Sources: analysis/out/configurations/README.md §2–4 and §6 · desktop-lpbf/powder-deposit.md §6")


def open_narration():
    return ("So four things are open. FT-1's frame needs two more diagonals with stiffer brace ends, and feet bolted "
            "to a rigid bench; FT-1V's needs its own brace. "
            "The 40 millimeter bed's hopper needs its fix. FT-1T3's gas flow needs checking. And in FT-1V, the vacuum "
            "cube, the window sits higher, so heating moves the focus three times as far, and the pump needs a "
            "fourth circuit.")
