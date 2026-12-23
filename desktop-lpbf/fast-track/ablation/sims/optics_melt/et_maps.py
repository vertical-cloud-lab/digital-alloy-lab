#!/usr/bin/env python3
"""Eagar-Tsai process-window maps for the FT-1 ablation study (issue 558, H1 and O1), with the repo's own model
(desktop-lpbf/fast-track/process/meltpool.py: pv_map, track, king_enthalpy).

  python et_maps.py --lbf-summary meltpool_summary.csv [--extra-lbf extra.csv] --out et_results.json

Maps: AlSi10Mg, 30 um layer, 0.10 mm hatch, 110 um spot (w0 = 55 um, 503's reference track), P 100-400 W in 5 W steps,
v 0.1-3.0 m/s in 0.05 steps, T0 = 25 and 200 C, absorptivity 0.14 (503's ray-traced value) and 0.199 (the repo's
calibration to 15 published tracks). Window = no lack of fusion (Tang (H/W)^2 + (t/D)^2 <= 1) and no keyholing (King
normalized enthalpy < 30); the strict window also drops balling (L/W > pi). Area in W*m/s (1 cell = 5 W x 0.05 m/s).
Slides removed (O1): bed power for the same laser power rises by T(window) / T(window + slide): 1.071 (uncoated
slide, the BOM's, 0.915 -> 0.980) or 1.005 (V-coated, 0.975 -> 0.980), from fast-track/process/out/ft1t3-optics.md.
Calibration: E-T width and depth (laserbeamFoam depth + the 30 um layer, as 503 forms Tang's sum; D_sub alone is also given) against laserbeamFoam's AlSi10Mg tracks (503's meltpool_summary.csv, 200 C) at the
absorptivity laserbeamFoam computed itself (A_sim) and at 0.14 and 0.199; depth scale = median(D_lbf / D_ET).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import pathlib
import sys

import numpy as np

PROC = os.environ.get("ET_PROC") or str(pathlib.Path(__file__).resolve().parents[3] / "process")
sys.path.insert(0, PROC)
import meltpool as mp  # noqa: E402

MAT = mp.ALSI10MG
W0 = 55e-6                      # 110 um spot (1/e2 diameter), 503's reference track
HATCH, LAYER = 0.10, 0.030      # mm
P_FT, V_FT = 255.0, 1.25
T_UNC, T_V, T_WIN = 0.915, 0.975, 0.980     # stack transmission: window + uncoated slide / V-coated slide / window alone
P_GRID = np.arange(100.0, 400.01, 5.0)
V_GRID = np.round(np.arange(0.1, 3.0001, 0.05), 3)
CELL = 5.0 * 0.05


def window(m):
    nolof = ~m["lof"]
    nokey = ~m["keyhole"]
    return dict(free_of_lof_cells=int(nolof.sum()), free_of_keyhole_cells=int(nokey.sum()),
                window_cells=int((nolof & nokey).sum()), window_area_Wms=float((nolof & nokey).sum() * CELL),
                strict_cells=int(m["ok"].sum()), strict_area_Wms=float(m["ok"].sum() * CELL),
                lof_area_Wms=float(m["lof"].sum() * CELL), keyhole_area_Wms=float(m["keyhole"].sum() * CELL),
                box_area_Wms=float(m["ok"].size * CELL))


def point(A, T0, P, v):
    t = mp.track(MAT, P, v, A, T0, W0)
    NH = float(mp.king_enthalpy(MAT, P, v, A, W0))
    tang = mp.tang_value(t["W_um"], t["D_um"], HATCH * 1e3, LAYER * 1e3) if t["D_um"] > 0 else float("inf")
    return dict(P=P, v=v, W_um=t["W_um"], D_um=t["D_um"], L_um=t["L_um"], T_peak_C=t["T_peak_C"], tang=tang, NH=NH,
                Ke=float(mp.keyhole_number(MAT, P, v, A, T0, W0)), lof=tang > 1.0, keyhole=NH > mp.KING_TH)


def power_margins(A, T0, v):
    """Lowest P with Tang <= 1 and highest P with King < 30 at speed v (1 W steps)."""
    lo = hi = None
    for P in np.arange(50.0, 600.0, 1.0):
        p = point(A, T0, float(P), v)
        if lo is None and not p["lof"]:
            lo = float(P)
        if not p["keyhole"]:
            hi = float(P)
    return dict(P_min_no_lof=lo, P_max_no_keyhole=hi)


def calibration(rows, T0_C=200.0):
    out = []
    for r in rows:
        if r.get("alloy") != "AlSi10Mg" or not r.get("width_um") or r.get("done") != "True":
            continue
        P, v, sp = float(r["P_bed_W"]), float(r["v_m_s"]), float(r["spot_um"])
        T0 = float(r.get("T0_C") or T0_C)
        w0 = sp * 0.5e-6
        e = dict(case=r["case"], P=P, v=v, spot_um=sp, T0_C=T0, dx_um=float(r["dx_um"]), A_sim=float(r["A_sim"]),
                 W_lbf=float(r["width_um"]), D_lbf=float(r["depth_below_sub_um"]))
        for tag, A in (("Asim", e["A_sim"]), ("0.14", 0.14), ("0.199", 0.199)):
            t = mp.track(MAT, P, v, A, T0, w0)
            e[f"W_ET_{tag}"], e[f"D_ET_{tag}"] = t["W_um"], t["D_um"]
        out.append(e)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lbf-summary", required=True)
    ap.add_argument("--extra-lbf", help="CSV of the 25/100 C runs, same columns plus T0_C")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = dict(w0_um=W0 * 1e6, hatch_mm=HATCH, layer_mm=LAYER, ft_point=dict(P=P_FT, v=V_FT), maps={}, point={},
               margins={}, transmission=dict(window_uncoated_slide=T_UNC, window_vcoat_slide=T_V, window_only=T_WIN,
                                             gain_uncoated=T_WIN / T_UNC, gain_vcoat=T_WIN / T_V))
    rows = list(csv.DictReader(open(a.lbf_summary)))
    res["calibration_200C"] = calibration(rows)
    if a.extra_lbf and pathlib.Path(a.extra_lbf).exists():
        res["calibration_extra"] = calibration(list(csv.DictReader(open(a.extra_lbf))))
    cal = [c for c in res["calibration_200C"] if not c["case"].startswith("ladder")]
    ratio = lambda k: [(c["D_lbf"] + LAYER * 1e3) / c[k] for c in cal if c[k] > 0]       # 503's Tang depth: D_sub + layer
    ratio_sub = lambda k: [c["D_lbf"] / c[k] for c in cal if c[k] > 0]                     # fused depth below the substrate
    res["calibration_summary"] = dict(
        n=len(cal),
        D_ratio_median={k: float(np.median(ratio(f"D_ET_{k}"))) for k in ("Asim", "0.14", "0.199")},
        D_sub_ratio_median={k: float(np.median(ratio_sub(f"D_ET_{k}"))) for k in ("Asim", "0.14", "0.199")},
        W_ratio_median={k: float(np.median([c["W_lbf"] / c[f"W_ET_{k}"] for c in cal])) for k in ("Asim", "0.14", "0.199")})
    cs = res["calibration_summary"]
    arrays = {}
    for A in (0.14, 0.199):
        for T0 in (25.0, 200.0):
            key = f"A{A}_T{T0:g}"
            m = mp.pv_map(MAT, A, T0, LAYER, HATCH, w0=W0, P_grid=P_GRID, v_grid=V_GRID)
            res["maps"][key] = window(m)
            sW, sD = cs["W_ratio_median"][f"{A:g}"], cs["D_ratio_median"][f"{A:g}"]
            with np.errstate(divide="ignore", invalid="ignore"):
                tang_c = np.where(m["D"] > 0, (HATCH * 1e3 / (sW * np.maximum(m["W"], 1e-9))) ** 2 +
                                  (LAYER * 1e3 / (sD * np.maximum(m["D"], 1e-9))) ** 2, np.inf)
            lof_c = tang_c > 1.0
            res["maps"][key]["calibrated"] = dict(
                W_scale=sW, D_scale=sD, window_area_Wms=float((~lof_c & ~m["keyhole"]).sum() * CELL),
                lof_area_Wms=float(lof_c.sum() * CELL))
            i255, j125 = int(np.argmin(abs(P_GRID - P_FT))), int(np.argmin(abs(V_GRID - V_FT)))
            res["maps"][key]["calibrated"]["tang_at_ft_point"] = float(tang_c[i255, j125])
            Pmin = [float(P) for P, t in zip(P_GRID, tang_c[:, j125]) if t <= 1.0]
            res["maps"][key]["calibrated"]["P_min_no_lof_at_1.25"] = Pmin[0] if Pmin else None
            arrays[key] = dict(lof=m["lof"].tolist(), keyhole=m["keyhole"].tolist(), balling=m["balling"].tolist())
            res["point"][key] = point(A, T0, P_FT, V_FT)
            res["margins"][key] = power_margins(A, T0, V_FT)
            for lab, gain in (("slides_removed_uncoated", T_WIN / T_UNC), ("slides_removed_vcoat", T_WIN / T_V)):
                res["point"][f"{key}_{lab}"] = point(A, T0, P_FT * gain, V_FT)
            print(key, res["maps"][key], res["point"][key], res["margins"][key], flush=True)
    res["grid"] = dict(P=P_GRID.tolist(), v=V_GRID.tolist(), arrays=arrays)
    pathlib.Path(a.out).write_text(json.dumps(res, default=float))
    print(json.dumps(res["calibration_summary"]))


if __name__ == "__main__":
    main()
