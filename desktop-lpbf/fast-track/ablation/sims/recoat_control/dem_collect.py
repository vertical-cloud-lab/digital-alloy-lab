#!/usr/bin/env python
"""Turns the post.json files of the calibrated-powder DEM cases (issue 502's post.py, run on ORC) into result rows.
    python dem_collect.py     # reads results/recoat_control/raw/dem_cal/*_post.json, writes raw/dem_cal/rows.json
Late layers = the last three finished layers (a case that is still running or was cut short by the clock has fewer)."""
import glob
import json
import pathlib
import statistics as st

HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE.parents[1] / "results" / "recoat_control" / "raw" / "dem_cal"
SRC = "s3d.py (issue 502's spreading DEM) with issue 501 posterior_v1 medians"
SETT = ("12 mm x 0.5 mm section, ref501 PSD (D50v 42 um, 15-75 um), 30 um layers, 40 mm/s, 2x dose, E_sim 1 MPa, w 0.57 mJ/m2, "
        "mu_pp 0.38, mu_pw 0.39, mu_r 0.085, e 0.47 (via damping x1.23: model)")
VAR = {"cal_cord_sheet": ("baseline", None), "cal_steel_sheet": ("steel_blade", "R2"),
       "cal_cord_two-sided": ("two_sided_recoat", "R3"), "cal_cord_doser": ("doser_line", "R4")}
METRICS = (("solid_per_step", "solid_um", 30.0, "solid laid / 30 um step"), ("coverage_pct", "coverage", 0.01, "% area"),
           ("holes_pct", "holes_D50", 0.01, "% area wider than D50"), ("Sa_um", "Sa_um", 1.0, "um"))
data = {}
for f in sorted(glob.glob(str(RAW / "*_post.json"))):
    o = json.load(open(f))
    data[o["config"]["name"]] = o
rows = []
base = data["cal_cord_sheet"]


def at(o, k):
    return next((x for x in o["layers"] if x["layer"] == k), None)


for name, (var, aid) in VAR.items():
    o = data.get(name)
    if not o or len(o["layers"]) < 3:          # the cancelled doser run finished one layer only
        continue
    for k, lab in ((0, "layer1"), (2, "layer3")):
        a, b = at(o, k), at(base, k)
        for metric, key, div, unit in METRICS:
            v = a[key] / div
            bv = b[key] / div
            rows.append(dict(ablation_id=aid or "R2", variant=var, metric=f"{metric}_{lab}_calibrated", value=round(v, 3), unit=unit,
                             baseline_value=round(bv, 3), delta=round(v - bv, 3), label="simulated", source=SRC,
                             job_id="16498053 (two-sided, steel), 16499771 (cord baseline)",
                             notes=f"{SETT}; layer {k + 1} of 6 planned (the runs were cut short by the clock: {len(o['layers'])} layers "
                                   f"finished, {len(base['layers'])} for the baseline); single seed; the bed is still building up, "
                                   f"so these are not steady-state values"))
o = data["cal_steel_sheet"]
for metric, key, div, unit in METRICS:
    rows.append(dict(ablation_id="R2", variant="steel_blade", metric=f"{metric}_layer5_calibrated", value=round(at(o, 4)[key] / div, 3),
                     unit=unit, baseline_value="", delta="", label="simulated", source=SRC, job_id="16498053",
                     notes=SETT + "; steel's 5th layer (the cord cases had not reached it): the coverage and holes were still improving each layer"))
json.dump(rows, open(RAW / "rows.json", "w"), indent=1)
print(len(rows), "rows")
