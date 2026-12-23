"""Finch + ExaCA microstructure cases (issue 503): heat transfer on a GPU (Finch, explicit finite differences with a
moving Gaussian volumetric source) feeding a cellular-automaton grain model (ExaCA), for a 5-track patch built 10
layers high.

Finch is conduction only, so the pool shape is set by its source: the absorbed share A and the source's depth
two_sigma_z are calibrated to laserbeamFoam's powder-resolved pool for the same alloy and parameters (`--absorption`,
`--depth`; the README records which melt-pool case each came from). The growth law of each alloy is irf.py's fit
(out/<alloy>.json). Properties are the repo's effective constants (fast-track/process/meltpool.py and
200w-induction/models/alloys.py), as the Eagar-Tsai windows use.

    python make_exaca.py --alloy 6061 --T0 473.15 --power 261 --speed 1.25 --spot 110e-6 --absorption 0.3 \
        --depth 40e-6 --exaca-src <ExaCA source> --out cases/6061-T200
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil

HERE = pathlib.Path(__file__).resolve().parent
# rho, cp, k_eff, T_sol C, T_liq C, L: fast-track/process/meltpool.py (AlSi10Mg, 6061, 7075) and
# 200w-induction/models/alloys.py (2024, 5083) -- repo values
PROPS = {
    "AlSi10Mg": (2670.0, 915.0, 110.0, 563.0, 576.0, 3.96e5),
    "6061": (2700.0, 1000.0, 150.0, 582.0, 652.0, 3.96e5),
    "7075": (2810.0, 1000.0, 120.0, 477.0, 635.0, 3.76e5),
    "2024": (2780.0, 1000.0, 115.0, 502.0, 638.0, 3.9e5),
    "AlMg5083": (2660.0, 1000.0, 110.0, 574.0, 638.0, 3.9e5),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--alloy", required=True, choices=tuple(PROPS))
    ap.add_argument("--T0", type=float, default=473.15)
    ap.add_argument("--power", type=float, default=261.0, help="W at the bed")
    ap.add_argument("--speed", type=float, default=1.25)
    ap.add_argument("--spot", type=float, default=110e-6, help="1/e2 diameter, m")
    ap.add_argument("--absorption", type=float, required=True)
    ap.add_argument("--depth", type=float, default=40e-6, help="source two_sigma in z, m")
    ap.add_argument("--hatch", type=float, default=100e-6)
    ap.add_argument("--tracks", type=int, default=5)
    ap.add_argument("--length", type=float, default=1.0e-3)
    ap.add_argument("--dwell", type=float, default=100e-6, help="beam off between tracks (jump + skywriting), s (est)")
    ap.add_argument("--dx", type=float, default=2.5e-6)
    ap.add_argument("--layers", type=int, default=10)
    ap.add_argument("--layer", type=float, default=30e-6)
    ap.add_argument("--nuc-density", type=float, default=100.0, help="ExaCA units of 1e12 /m3 (est: ExaCA's example)")
    ap.add_argument("--nuc-undercooling", type=float, default=5.0)
    ap.add_argument("--exaca-src", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rho, cp, k, ts, tl, L = PROPS[a.alloy]
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    w = a.spot / 2
    ys = [(i - (a.tracks - 1) / 2) * a.hatch for i in range(a.tracks)]
    # scan path: Mode X Y Z Power Parameter (mode 0: line to the point at speed; mode 1: hold at the point for time)
    lines = ["Mode\tX\tY\tZ\tPower\tParameter", f"1\t0.0\t{ys[0]:.6e}\t0.0\t0.0\t1e-6"]
    t = 1e-6
    for i, y in enumerate(ys):
        x_end = a.length if i % 2 == 0 else 0.0
        lines.append(f"0\t{x_end:.6e}\t{y:.6e}\t0.0\t{a.power:g}\t{a.speed:g}")
        t += a.length / a.speed
        if i + 1 < len(ys):
            lines.append(f"1\t{x_end:.6e}\t{ys[i + 1]:.6e}\t0.0\t0.0\t{a.dwell:g}")
            t += a.dwell
    (out / "scan.txt").write_text("\n".join(lines) + "\n")
    t_end = t + 300e-6
    pad = 0.25e-3
    finch = {
        "time": {"Co": 0.125, "start_time": 0.0, "end_time": t_end, "total_output_steps": 2, "total_monitor_steps": 20},
        "space": {"initial_temperature": a.T0, "cell_size": a.dx,
                  "global_low_corner": [-pad, ys[0] - pad - w, -0.25e-3],
                  "global_high_corner": [a.length + pad, ys[-1] + pad + w, 0.0], "ranks_per_dim": [1, 1, 1]},
        "properties": {"density": rho, "specific_heat": cp, "thermal_conductivity": k, "latent_heat": L,
                       "solidus": ts + 273.15, "liquidus": tl + 273.15},
        "source": {"absorption": a.absorption, "two_sigma": [w, w, a.depth], "scan_path_file": "scan.txt"},
        "sampling": {"type": "solidification_data", "format": "exaca", "directory_name": "sol"},
    }
    (out / "finch.json").write_text(json.dumps(finch, indent=2) + "\n")
    shutil.copy(HERE / "out" / f"{a.alloy}.json", out / "material.json")
    src = pathlib.Path(a.exaca_src)
    exaca = {
        "SimulationType": "FromFile",
        "MaterialFileName": str((out / "material.json").resolve()),
        "GrainOrientationFile": str(src / "examples/Substrate/GrainOrientationVectors.csv"),
        "RandomSeed": 0,
        "Domain": {"CellSize": a.dx * 1e6, "TimeStep": 0.1, "NumberOfLayers": a.layers,
                   "LayerOffset": round(a.layer / a.dx)},
        "Nucleation": {"Density": a.nuc_density, "MeanUndercooling": a.nuc_undercooling, "StDev": 0.5},
        "TemperatureData": {"LayerwiseTempRead": False, "TemperatureFiles": ["sol/data_0.csv"]},
        "Substrate": {"MeanBaseplateGrainSize": 50, "MeanPowderGrainSize": 5},
        "Printing": {"PathToOutput": "./", "OutputFile": "micro", "PrintBinary": True, "PrintExaConstitSize": 0,
                     "Interlayer": {"Fields": ["GrainID", "LayerID", "GrainMisorientation",
                                               "UndercoolingSolidificationStart"]}},
    }
    (out / "exaca.json").write_text(json.dumps(exaca, indent=2) + "\n")
    meta = dict(alloy=a.alloy, T0_K=a.T0, power_W=a.power, speed_m_s=a.speed, spot_m=a.spot, absorption=a.absorption,
                source_depth_m=a.depth, hatch_m=a.hatch, tracks=a.tracks, length_m=a.length, dwell_s=a.dwell,
                dx_m=a.dx, layers=a.layers, layer_m=a.layer, finch_end_s=t_end,
                finch_cells=[round((finch["space"]["global_high_corner"][i] - finch["space"]["global_low_corner"][i]) / a.dx) for i in range(3)],
                props=dict(rho=rho, cp=cp, k=k, T_sol_C=ts, T_liq_C=tl, L=L), nucleation=dict(density_1e12_m3=a.nuc_density,
                mean_undercooling_K=a.nuc_undercooling), issue=503)
    (out / "case_meta.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(f"{out.name}: {a.alloy} T0 {a.T0:.0f} K, A {a.absorption}, depth {a.depth * 1e6:.0f} um, Finch {meta['finch_cells']} cells, {t_end * 1e3:.2f} ms")


if __name__ == "__main__":
    main()
