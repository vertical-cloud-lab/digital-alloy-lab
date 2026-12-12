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


def slides():
    S = []
    d40, t3 = "FT-1-d40", "FT-1T3"

    # ---- 1 build time: the plate, not the laser
    nd = [num(figs_process.T[(lid, "AlSi10Mg")]["t3_three_bars_no_dwell_h"]) for lid in ("L1b", "L1v1", "L1", "L1c")]
    wd = [F("t3h10.L1b"), F("t3h10.L1v1"), F("t3h10.L1"), F("t3h10.L1c")]
    d_lo, d_hi = g(t3, "thermal_plate_drift_no_dwell_A0.3_K"), g(d40, "thermal_plate_drift_no_dwell_A0.6_K")
    t_lo, t_hi = g(t3, "thermal_build_time_plus10K_A0.3_h"), g(t3, "thermal_build_time_plus10K_A0.6_h")
    c_lo, c_hi = g(d40, "thermal_build_time_plus10K_A0.3_h"), g(d40, "thermal_build_time_plus10K_A0.6_h")
    S.append(dict(
        id="sims-build", chapter="sims",
        title=f"Holding the plate within 10 K, three tensile bars take about {max(wd):.1f} hours with any laser, "
              "the 200 W included",
        kind="chart",
        spec=dict(fn="grouped_bars", args=dict(
            groups=["200 W", "300 W", "400 W", "500 W"],
            series=["scanning and recoating only", "with the dwell that holds the plate within 10 K"],
            values=[nd, wd], ylabel="Hours for three tensile bars, AlSi10Mg", fmt="{:.1f}", ylim=(0, 7.4),
            bottom=0.24,
            note=f"Heat-flow model of the bed; the plate absorbs 30 % of the laser's energy. At 60 %: {t_hi:.1f} h.\n"
                 f"Ø40 bed, first coupons: {c_lo:.1f} to {c_hi:.1f} h. A block held 20 K cooler about halves the dwell.")),
        narration=
            "Four findings of the finished simulation run bear on the decision. First, the plate, not the "
            f"laser, sets the build time. With no pause between layers, the plate ends {d_lo:.0f} to {d_hi:.0f} "
            "kelvin over its set point. Holding it within 10, three tensile bars take about five and a half hours "
            f"with any laser, and up to {t_hi:.0f} if the plate absorbs more of the beam."))

    # ---- 2 the frame
    rows = [
        dict(label="As drawn, machined head mount", value=F("f1.machined")),
        dict(label="As drawn, flat-stacked head mount", value=F("f1.flat")),
        dict(label="As drawn, with the full head", value=F("f1.full")),
        dict(label="Two more diagonals, full head", value=F("f1.stiffer_full")),
        dict(label="The same, with its feet held rigid", value=F("f1.stiffer_full_rigid_feet"), emph=True),
    ]
    for r in rows:
        r["text"] = f"{r['value']:.1f} Hz"
    jl, jh = F("f1.joints")
    S.append(dict(
        id="sims-frame", chapter="sims",
        title=f"The frame is under its {F1_MIN:.0f} Hz minimum: with the full head, two more diagonals clear it only "
              "on rigid feet",
        kind="chart",
        spec=dict(fn="bars", args=dict(
            rows=rows, xlim=(0, 84), marks=[(F1_MIN, f"{F1_MIN:.0f} Hz minimum")], left=0.42, bottom=0.25, top=0.90,
            label_min_x=F1_MIN,
            note=f"First natural frequency, bolted joints at mid stiffness; {jl:.1f} to {jh:.1f} Hz as drawn over the "
                 f"joint range.\nFull head: 10.4 kg. Two more diagonals: on thick foot plates "
                 f"({F('f1.stiffer'):.1f} Hz with the scan head and lens alone).")),
        narration=[
            f"Second, the frame. The flat-stacked head mount is as stiff as the machined one: "
            f"{F('f1.flat'):.1f} against {F('f1.machined'):.1f} hertz. So the flat parts cost no stiffness.",
            f"But the frame is under its {F1_MIN:.0f} hertz minimum, and with everything the head really carries "
            f"it drops to {F('f1.full'):.0f}. Two more diagonals bring it to {F('f1.stiffer_full'):.0f} on thick "
            f"foot plates. It clears {F1_MIN:.0f} only with its feet held rigid, as on a rigid bench."]))

    # ---- 3 gas: spatter, then the shear that is not settled
    still = [g(d40, "gas_spatter_alsi10mg_back_on_build_still_pct"), g(t3, "gas_spatter_alsi10mg_back_on_build_still_pct")]
    on = [g(d40, "gas_spatter_alsi10mg_back_on_build_pct"), g(t3, "gas_spatter_alsi10mg_back_on_build_pct")]
    S.append(dict(
        id="sims-spatter", chapter="sims",
        title=f"The argon sheet cuts the spatter that falls back on the part from over half to "
              f"{on[0]:.0f} to {on[1]:.0f} %",
        kind="chart",
        spec=dict(fn="grouped_bars", args=dict(
            groups=["Ø40 bed", "Three-bar bed"], series=["still argon", "with the argon sheet"],
            values=[still, on], ylabel="Spatter back on the build area (%)", fmt="{:.0f} %", ylim=(0, 72),
            bottom=0.24,
            note="AlSi10Mg droplets of 10 to 150 µm, tracked through the simulated flow.\n"
                 "Fume caught at the collector on the first pass: 90 to 100 %.")),
        narration=
            "Third, the gas. In still argon, over half of the spatter falls back on the part. With the argon "
            f"sheet, {on[0]:.0f} percent does on the 40 millimeter bed, and {on[1]:.0f} percent on the three-bar "
            "bed."))

    rows = []
    for cid, label in BEDS:
        lo, hi = shear_range(cid)
        rows.append(dict(label=label, low=lo, high=hi, emph=(cid == t3), text=f"{lo:.3f} to {hi:.3f} Pa"))
    lo3, hi3 = shear_range(t3)
    lo4 = min(shear_range(d40)[0], shear_range("FT-1V")[0])
    hi4 = max(shear_range(d40)[1], shear_range("FT-1V")[1])
    s3 = SHEAR[t3]
    S.append(dict(
        id="sims-gas", chapter="sims",
        title=f"The three-bar bed's gas shear is not settled: {lo3:.3f} to {hi3:.3f} Pa, at and over the top of the "
              "range where powder can lift",
        kind="chart",
        spec=dict(fn="range_bars", args=dict(
            rows=rows, xlim=(0, 0.215), ticks=[0, 0.05, 0.10, 0.15], tick_labels=["0", "0.05", "0.10", "0.15"],
            xlabel="Peak shear at the powder (Pa), over the meshes run", left=0.31, bottom=0.30, top=0.86,
            bands=[(LIFT[0], LIFT[1], f"loose powder can start to lift: {LIFT[0]} to {LIFT[1]} Pa", "#fdecc4")],
            note=f"Flow simulation, three or four meshes a case. Ø40 bed: good to about 10 %. Three-bar bed: "
                 f"{s3['coarse']:.3f}, {s3['medium']:.3f} and\n{s3['fine']:.3f} Pa on today's CAD, coarse to fine "
                 f"mesh ({s3['repo fine']:.3f} Pa on the earlier CAD): no error estimate.")),
        narration=
            "The open point is the shear at the powder. On the 40 millimeter bed, its peak is "
            f"{100 * lo4 / LIFT[1]:.0f} to {100 * hi4 / LIFT[1]:.0f} percent of the top of the range where loose "
            f"powder can start to lift. On the three-bar bed it is {5 * round(20 * lo3 / LIFT[1]):.0f} to "
            f"{5 * round(20 * hi3 / LIFT[1]):.0f} percent, depending on the mesh: it has not settled, and the "
            "finest mesh puts it over the top. So that bed needs a finer run, or a test with powder, before it is "
            "built."))

    # ---- 4 powder dose
    S.append(dict(
        id="sims-powder", chapter="sims",
        title=f"The Ø40 hopper cannot run a build as drawn: it drops {g(d40, 'dose_factor_pulsed'):.0f} layers' "
              "worth of powder a stroke",
        kind="table",
        spec=dict(cols=["Hopper slot", "Powder a stroke", "A fill lasts"], label_w=470, row_h=150, px=38, rows=[
            dict(label="Ø40 bed", cells=[
                "3.0 mm", (f"{g(d40, 'dose_factor_pulsed'):.0f} × a layer", "bad"),
                (f"{g(d40, 'strokes_per_full_hopper_pulsed'):.0f} of {g(d40, 'layers_needed_30um'):.0f} layers",
                 "bad")]),
            dict(label="Three-bar bed", cells=[
                "1.5 mm", (f"{g(t3, 'dose_factor_pulsed'):.1f} × a layer", "good"),
                (f"{g(t3, 'strokes_per_full_hopper_pulsed'):.0f} of {g(t3, 'layers_needed_30um'):.0f} layers",
                 "warn")])],
            foot="Particle simulation of the hopper (PR 355), vibrator pulsed for 0.15 s; no new run. Not simulated: "
                 "the Ø40 hopper with a 1.5 mm slot or a shutter, and 316L."),
        narration=
            "Fourth, the powder. In the particle simulation, the three-bar hopper drops two layers' worth of "
            "powder a stroke, as it should. The 40 millimeter bed's hopper keeps flowing after the vibrator "
            f"stops, and drops {g(d40, 'dose_factor_pulsed'):.0f} layers' worth. It needs a narrower slot or a "
            "shutter before its first build, and that fix is not simulated yet."))
    return S


def open_table():
    """What the simulations leave open, by machine (the risk chapter's first slide)."""
    lo3, hi3 = shear_range("FT-1T3")
    return dict(cols=["What the simulations show", "Before it builds"], label_w=440, row_h=150, px=35, rows=[
        dict(label="Every machine: the frame",
             cells=[(f"{F('f1.full'):.0f} to {F('f1.stiffer_full'):.0f} Hz with the full head", "warn"),
                    "two diagonals; feet on a rigid bench"]),
        dict(label="Ø40 bed: the hopper",
             cells=[(f"{g('FT-1-d40', 'dose_factor_pulsed'):.0f} layers' worth a stroke", "bad"),
                    "a 1.5 mm slot or a shutter"]),
        dict(label="Three-bar bed: the gas",
             cells=[(f"shear {lo3:.2f} to {hi3:.2f} Pa: not settled", "warn"), "a finer run or a powder test"]),
        dict(label="Vacuum cube: the window",
             cells=[("focus shifts 3.3 × as far", "warn"), "a clean window; a 4th circuit"]),
    ], foot="Model results and hand calculations: nothing has been built or measured. 316L is an estimate "
            "throughout.")


def open_narration():
    return ("So four things are open. The frame needs two more diagonals, and feet bolted to a rigid bench. The "
            "40 millimeter bed needs its hopper fix. The three-bar bed needs its gas flow checked. And in the "
            "vacuum cube the window sits higher, so heating moves the focus three times as far, and the pump "
            "needs a fourth circuit.")
