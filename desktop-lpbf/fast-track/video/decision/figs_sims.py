"""The simulation chapter's slides, from the simulation run's partial results (PR 294, `SIMS PARTIAL READY`).

Source: desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv (commit bd13fb26). The gas and
powder numbers there are collected from simulations already in the repo (the purge-box and cube CFD, k-omega SST;
PR 355's hopper and spreading DEM); the build times come from the run's own process model. The run stopped before
its structure, per-laser thermal and new CFD cases, so none of those is shown.
"""
from __future__ import annotations

import facts as FA
import figs_process  # noqa: F401  (puts the build times into facts.F)
from facts import F, num

SRC = "analysis/out/configurations/configurations.csv"
BEDS = [("FT-1-d40", "Ø40 bed in the purge box"), ("FT-1T3", "Three-bar bed in the purge box"),
        ("FT-1V", "Ø40 bed in the vacuum cube")]

if not FA.SC or "FT-1-d40" not in FA.SC:
    raise ImportError("the simulation run's configurations.csv is not merged yet")


def g(cid, col):
    return num(FA.SC[cid][col])


def facts_in():
    for cid, _ in BEDS:
        for col in ("argon_flow_L_min", "gas_sheet_speed_mean_m_s", "gas_sheet_speed_min_m_s", "gas_bed_shear_max_Pa",
                    "gas_fume_caught_pct", "gas_shear_over_pickup_pct"):
            F.put(f"gas.{cid}.{col}", g(cid, col), "simulated", f"{SRC} row {cid}: {col} (CFD in the repo)")
    for cid in ("FT-1-d40", "FT-1T3"):
        for col in ("dose_factor_pulsed", "strokes_per_full_hopper_pulsed", "layers_needed_30um"):
            F.put(f"powder.{cid}.{col}", g(cid, col), "simulated", f"{SRC} row {cid}: {col} (PR 355's hopper DEM)")
    F.put("gas.pickup_Pa", 0.118, "computed", "analysis/out/configurations/gas/from_repo.csv: the 63 µm pick-up "
                                              "band is 0.052-0.118 Pa")


facts_in()


def slides():
    S = []
    # ---- gas
    rows = []
    for cid, label in BEDS:
        rows.append(dict(label=label, cells=[
            f"{g(cid, 'argon_flow_L_min'):.0f} L/min",
            f"{g(cid, 'gas_sheet_speed_mean_m_s'):.1f} m/s (lowest {g(cid, 'gas_sheet_speed_min_m_s'):.1f})",
            (f"{g(cid, 'gas_fume_caught_pct'):.0f} %", "good"),
            (f"{g(cid, 'gas_bed_shear_max_Pa'):.2f} Pa", "good")]))
    lo = min(g(c, "gas_fume_caught_pct") for c, _ in BEDS)
    hi = max(g(c, "gas_fume_caught_pct") for c, _ in BEDS)
    S.append(dict(
        id="sims-gas", chapter="sims",
        title=f"On all three beds the argon sheet catches {lo:.0f} to {hi:.0f} % of the fume without lifting powder",
        kind="table",
        spec=dict(cols=["Argon", "Sheet speed, 3 mm up", "Fume caught", "Bed shear, highest"], label_w=520, row_h=132,
                  px=36, rows=rows,
                  foot=f"CFD already in the repo (k-ω SST). Powder of 63 µm lifts above about "
                       f"{F('gas.pickup_Pa')} Pa. The three-bar nozzle is the version with three screens and a pin."),
        narration=
            "The simulation run stopped early, so what follows is its partial table. For gas, it collected the "
            "flow simulations already in the repo. On all three beds the argon sheet moves at about two and a half "
            f"meters a second, catches {lo:.0f} to {hi:.0f} percent of the fume, and stays below the shear that "
            "lifts powder. The three-bar bed needs three times the argon, and its nozzle needs three screens "
            "and a pin to even out the sheet."))
    # ---- powder dose
    d40, t3 = "FT-1-d40", "FT-1T3"
    S.append(dict(
        id="sims-powder", chapter="sims",
        title=f"Every configuration shares one open fix: the Ø40 hopper pours "
              f"{g(d40, 'dose_factor_pulsed'):.0f} times a layer's powder each stroke",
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
            foot="Hopper simulation (DEM) already in the repo, with the vibrator pulsed for 0.15 s. Not yet "
                 "simulated: the Ø40 hopper with a 1.5 mm slot, lower lips or a shutter ($20–40)."),
        narration=
            "For powder, the particle simulations show one thing that every configuration shares. The three-bar "
            "hopper, pulsed, lays twice a layer's powder each stroke, which is what a layer needs. "
            f"The Ø40 hopper has a wider slot. It pours about {g(d40, 'dose_factor_pulsed'):.0f} times a layer, so a "
            f"fill lasts {g(d40, 'strokes_per_full_hopper_pulsed'):.0f} layers. It needs a narrower slot or a "
            "shutter before the first coupons, and that fix is not simulated yet."))
    # ---- build time
    a, b = F("d40h.L1"), F("d40h.L1b")
    c, d = F("t3h.L1"), F("t3h.L1b")
    S.append(dict(
        id="sims-build", chapter="sims",
        title=f"With 200 W, three tensile bars take {d:.1f} hours of scanning and recoating instead of {c:.1f}; "
              "the first small build barely changes",
        kind="chart",
        spec=dict(fn="grouped_bars", args=dict(
            groups=["Ø40 bed: first build", "Three-bar bed: three bars"],
            series=["300 W or more", "200 W"],
            values=[[a, c], [b, d]],
            ylabel="Hours a build, AlSi10Mg, without dwell", fmt="{:.1f} h", ylim=(0, 6.2),
            note="Simulated (process model). With the cooling dwell between layers: 0.8–1.6 h on the Ø40 bed, "
                 "4.1–6.2 h for three bars.")),
        narration=
            f"For build time, the first small build on the Ø40 bed takes {a * 60:.0f} to {b * 60:.0f} minutes of scanning "
            f"and recoating, whichever laser is used. Three tensile bars take {c:.0f} hours with 300 watts or more, and "
            f"almost {round(d):.0f} hours with 200 watts. The dwell between layers adds up to two hours more."))
    return S
