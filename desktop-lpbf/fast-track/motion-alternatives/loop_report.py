"""Tables and the chart for loop_sim.py's results (issue 483, question 3).

Reads out/loop_sim.csv and writes out/loop_sim.md (the tables) and out/loop_sim.png (RMS and 99th-percentile layer
error per sensor, for three piston set-ups, 30 um layers). Every number is simulated: see loop_sim.py for what each
input is (published, model or estimate).

Run: python loop_report.py
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import loop_sim as L  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

# chart roles (dataviz reference palette, light mode)
SURFACE, INK, INK2, GRID, AXIS = "#ffffff", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
C_RMS, C_P99 = "#257de0", "#f47230"            # categorical slots 1 and 2 (validated: CVD dE 26.6)

SENSOR_LABEL = {
    "open": "Open loop",
    "encoder": "Motor encoder only",
    "dro_5um": "DRO glass scale, 5 µm",
    "dro_1um_poor": "DRO glass scale, 1 µm, poor interpolation",
    "dro_1um": "DRO glass scale, 1 µm",
    "indicator_igaging": "Indicator, iGaging 1.27 µm",
    "indicator_1um": "Indicator, Mitutoyo 1 µm",
    "indicator_01um": "Indicator, Sylvac 0.1 µm",
    "length_gauge": "Length gauge, Heidenhain ST 3078",
    "lvdt": "LVDT probe, Mahr P2004",
    "magnetic_as5311": "Magnetic encoder, AS5311",
    "camera_x025": "Pi HQ camera, 0.25X",
    "camera_x1": "Pi HQ camera, 1X, grating",
}
ORDER = list(SENSOR_LABEL)
PANELS = [
    ("ball_direct", "d40_one10", "BYU-built ball screw, closed-loop motor, one O-ring at 10 %: net force near zero"),
    ("ball_cl_preload", "d40_one10", "The same stage with a 40 N spring pulling the plate down"),
    ("thorlabs_mts50", "d40_one15", "Thorlabs MTS50 bridge, one O-ring in the drawn 15 % groove"),
    ("thorlabs_counter", "d40_one15", "The Thorlabs bridge with an 8 N spring lifting the rod-end block"),
]
STAGE_NAME = {s.key: s.name for s in L.STAGES}
LOAD_NAME = {x.key: x.name for x in L.LOADS}


def load_rows():
    rows = list(csv.DictReader(open(OUT / "loop_sim.csv")))
    for r in rows:
        for k in ("layer_um", "rms_um", "p99_um", "max_um", "cum_mean_um", "cum_max_um"):
            r[k] = float(r[k])
    return rows


def pick(rows, stage, load, t):
    return {r["sensor"]: r for r in rows if r["stage"] == stage and r["load"] == load and r["layer_um"] == t}


def chart(rows):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": AXIS,
                         "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK})
    fig, axes = plt.subplots(len(PANELS), 1, figsize=(9.0, 15.0), sharex=True, facecolor=SURFACE)
    for ax, (stage, load, title) in zip(axes, PANELS):
        d = pick(rows, stage, load, 30.0)
        keys = [k for k in ORDER if k in d]
        ys = list(range(len(keys)))[::-1]
        ax.set_facecolor(SURFACE)
        ax.axvline(3.0, color=INK2, lw=1.5, ls=(0, (6, 4)), zorder=1)
        for y, k in zip(ys, keys):
            r = d[k]
            ax.plot([r["rms_um"], r["p99_um"]], [y, y], color=AXIS, lw=2, solid_capstyle="round", zorder=2)
            ax.plot(r["p99_um"], y, "D", ms=7, color=C_P99, mec=SURFACE, mew=2, zorder=3)
            ax.plot(r["rms_um"], y, "o", ms=8, color=C_RMS, mec=SURFACE, mew=2, zorder=4)
            if r["rms_um"] > r["p99_um"]:     # a few huge layers (lost steps) lift the RMS above the 99th percentile
                ax.text(max(r["rms_um"], r["p99_um"]) * 1.25, y,
                        f"lost steps: worst layer {r['max_um']:.0f} µm",
                        color=INK2, fontsize=8, va="center")
        ax.set_yticks(ys)
        ax.set_yticklabels([SENSOR_LABEL[k] for k in keys])
        ax.set_xscale("log")
        ax.set_xlim(0.05, 60)
        ax.set_xticks([0.1, 0.3, 1, 3, 10, 30])
        ax.set_xticklabels(["0.1", "0.3", "1", "3", "10", "30"])
        ax.grid(axis="x", color=GRID, lw=1)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.set_title(title, loc="left", fontsize=10, color=INK, pad=6)
    axes[0].text(3.3, 0.0, "3 µm: a tenth of a 30 µm layer", color=INK2, fontsize=8, va="center")
    axes[-1].set_xlabel("Layer-thickness error, µm (log scale)")
    handles = [Line2D([], [], marker="o", ls="", ms=8, color=C_RMS, mec=SURFACE, mew=2, label="RMS over the build"),
               Line2D([], [], marker="D", ls="", ms=7, color=C_P99, mec=SURFACE, mew=2,
                      label="99th percentile of |error|")]
    fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.98, 0.975), frameon=False, fontsize=9,
               labelcolor=INK)
    fig.suptitle("Simulated layer-to-layer error over a 20 mm build, 30 µm layers", x=0.02, y=0.99, ha="left",
                 fontsize=12, color=INK)
    fig.text(0.02, 0.972, f"Simulated: loop_sim.py, {L.SEEDS} seeds a case; inputs labeled published, model or "
                          "estimate in the script", fontsize=8.5, color=INK2, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(OUT / "loop_sim.png", dpi=110, facecolor=SURFACE)


def tables(rows):
    md = ["# Loop simulation: layer-to-layer error over a 20 mm build (generated by `loop_report.py`)", "",
          f"Simulated, {L.SEEDS} seeds a case. The error is each layer's thickness minus its target (30 or 15 µm). "
          "RMS is over the whole build, p99 is the 99th percentile of |error|, max is the worst layer (mean over "
          "seeds), and cum is the build's total height error (mean of |error| over seeds). Inputs and their sources "
          "are in `loop_sim.py` (published, model or estimate).", ""]
    md += ["![Simulated layer error by sensor](loop_sim.png)", ""]
    for t in (30.0, 15.0):
        md += [f"## {int(t)} µm layers", ""]
        cases = sorted({(r["stage"], r["load"]) for r in rows if r["layer_um"] == t},
                       key=lambda c: ([s.key for s in L.STAGES].index(c[0]), [x.key for x in L.LOADS].index(c[1])))
        for stage, load in cases:
            d = pick(rows, stage, load, t)
            md += [f"### {STAGE_NAME[stage]}; {LOAD_NAME[load]}", "",
                   "| Sensor | RMS (µm) | p99 (µm) | max (µm) | total height error (µm) |", "|---|---:|---:|---:|---:|"]
            for k in ORDER:
                if k in d:
                    r = d[k]
                    md.append(f"| {SENSOR_LABEL[k]} | {r['rms_um']:.2f} | {r['p99_um']:.2f} | {r['max_um']:.2f} | "
                              f"{r['cum_mean_um']:.1f} |")
            md.append("")
    (OUT / "loop_sim.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    rows = load_rows()
    chart(rows)
    tables(rows)
    print("wrote out/loop_sim.png and out/loop_sim.md")
