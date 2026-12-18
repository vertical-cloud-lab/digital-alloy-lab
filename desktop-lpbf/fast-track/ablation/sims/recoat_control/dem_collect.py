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


def late(o, key):
    L = o["layers"]
    sel = [x for x in L if x["layer"] >= max(2, len(L) - 3)] or L[-1:]
    v = [x[key] for x in sel if x.get(key) is not None]
    return st.mean(v), [x["layer"] for x in sel]


base = data.get("cal_cord_sheet")
for name, (var, aid) in VAR.items():
    o = data.get(name)
    if not o or name == "cal_cord_sheet":
        continue
    for metric, key, div, unit in METRICS:
        v, ls = late(o, key)
        b = late(base, key)[0] / div if base else ""
        rows.append(dict(ablation_id=aid, variant=var, metric=metric + "_calibrated", value=round(v / div, 3), unit=unit,
                         baseline_value=round(b, 3) if b != "" else "", delta=round(v / div - b, 3) if b != "" else "",
                         label="simulated", source=SRC, job_id="16498053 (cord two-sided, steel, doser), 16499771 (cord baseline)",
                         notes=f"{SETT}; mean of layers {ls} of {len(o['layers'])} finished (6 planned); single seed"))
if base:
    for metric, key, div, unit in METRICS:
        v, ls = late(base, key)
        rows.append(dict(ablation_id="R2", variant="baseline", metric=metric + "_calibrated", value=round(v / div, 3), unit=unit,
                         baseline_value=round(v / div, 3), delta=0.0, label="simulated", source=SRC, job_id="16499771",
                         notes=f"{SETT}; cord, one-sided, hopper sheet feed; mean of layers {ls} of {len(base['layers'])} finished"))
json.dump(rows, open(RAW / "rows.json", "w"), indent=1)
print(len(rows), "rows")
