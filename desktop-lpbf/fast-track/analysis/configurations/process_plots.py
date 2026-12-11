"""Plots of the process window per laser (configuration comparison, PR 294): 1920 x 1080 px, one message each.

Reads the tables process_window.py committed (out/configurations/process/process_by_laser.csv and
process_stop_points.csv); nothing is recomputed here.

    /tmp/venv/bin/python process_plots.py     # writes out/configurations/plots/process-*.png
"""
from __future__ import annotations

import csv

import cfgstyle as st
from matplotlib.lines import Line2D

PR = st.OUT / "process"
SUB = "Eagar-Tsai model (process/meltpool.py), plate at 200 °C; AlSi10Mg fitted to 15 published tracks, 316L an estimate"


def rows(name):
    with open(PR / name) as f:
        return list(csv.DictReader(f))


def build_rate():
    """Build rate against rated power, every candidate: the plateau above 300 W at the design's spot."""
    R = rows("process_by_laser.csv")
    fig, ax = st.fig()
    for alloy, col in (("AlSi10Mg", st.C["blue"]), ("316L", st.C["orange"])):
        A = [r for r in R if r["alloy"] == alloy]
        cls = lambda r: "small" if float(r["spot_um"]) < 75 else ("design" if float(r["spot_um"]) <= 80 else "large")  # noqa: E731
        for name, kw in (("design", dict(marker="o", color=col, edgecolors="white", linewidths=2, zorder=4)),
                         ("large", dict(marker="o", facecolors="white", edgecolors=col, linewidths=4, zorder=3)),
                         ("small", dict(marker="v", facecolors="white", edgecolors=col, linewidths=4, zorder=3))):
            G = [r for r in A if cls(r) == name]
            ax.scatter([float(r["power_W"]) for r in G], [float(r["build_rate_cm3_h"]) for r in G], s=420, **kw)
    ax.set_xlabel("Laser's rated power (W)")
    ax.set_ylabel("Build rate while the beam is on (cm³/h)")
    ax.set_xlim(150, 550)
    ax.set_ylim(0, 26)
    ax.set_xticks([200, 300, 350, 400, 500])
    fig.suptitle("At the design's 76 µm spot, power above 300 W adds no build rate.\nOnly a larger spot does.",
                 fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
    ax.text(205, 11.6, "AlSi10Mg", color=st.C["blue"], fontsize=st.LABEL, fontweight="bold", ha="left")
    ax.text(205, 4.6, "316L", color=st.C["orange"], fontsize=st.LABEL, fontweight="bold", ha="left")
    ax.legend(handles=[
        Line2D([], [], marker="o", ls="", ms=20, color="#555555", label="the design's spot, 76–77 µm"),
        Line2D([], [], marker="o", ls="", ms=20, mfc="white", mec="#555555", mew=4, label="larger spot, 89–105 µm"),
        Line2D([], [], marker="v", ls="", ms=20, mfc="white", mec="#555555", mew=4, label="smaller spot, 62–73 µm"),
    ], loc="upper left")
    return st.save(fig, "process-build-rate-by-laser-power.png", sub=SUB)


def stop_points():
    """Widest hatch the rule allows at full scan speed, by laser power and layer thickness: where 200 and 300 W stop."""
    S = rows("process_stop_points.csv")
    fig, axes = st.fig(1, 2, sharey=True)
    layers = [("30", st.C["blue"]), ("40", st.C["green"]), ("50", st.C["red"])]
    for ax, alloy in zip(axes, ("AlSi10Mg", "316L")):
        A = [r for r in S if r["alloy"] == alloy]
        x = [float(r["laser_W"]) for r in A]
        for lay, col in layers:
            y = [float(r[f"max_hatch_um_{lay}um_layer_rule"]) for r in A]
            ax.plot(x, y, marker="o", color=col, label=f"{lay} µm layers", zorder=3)
        ax.axhspan(0, 50, color="#BBBBBB", alpha=0.45, zorder=1)
        ax.text(505, 25, "hatch under 50 µm:\ntoo fine to use", ha="right", va="center", fontsize=st.NOTE, color="#444444")
        ax.set_title(alloy, fontsize=st.LABEL + 4)
        ax.set_xlabel("Laser power available (W)")
        ax.set_xticks([150, 200, 250, 300, 400, 500])
        ax.set_xlim(140, 510)
        ax.set_ylim(0, 120)
    axes[0].set_ylabel("Widest hatch at 1.25 m/s (µm)")
    axes[1].legend(loc="upper left")
    fig.suptitle("200 W prints AlSi10Mg at 30 and 40 µm layers at full speed.\n316L needs about 250 W, and only at 30 µm.",
                 fontsize=st.TITLE, fontweight="bold")
    return st.save(fig, "process-where-200-and-300-W-stop.png", sub=SUB + "; spot 76 µm")


def bars_time():
    """Three-bar build time with no cooling dwell, per laser class (AlSi10Mg and 316L)."""
    R = rows("process_by_laser.csv")
    pick = [("L1b", "200 W\n(backup)"), ("L1v1", "300 W\n(120 V, air-cooled)"), ("L1", "400 W\n(planned)"),
            ("L1c", "500 W\n(used, 76 µm spot)"), ("L1p3", "500 W\n(103 µm spot)")]
    fig, ax = st.fig()
    w = 0.38
    for k, (alloy, col) in enumerate((("AlSi10Mg", st.C["blue"]), ("316L", st.C["orange"]))):
        vals = []
        for lid, _ in pick:
            r = next(r for r in R if r["laser_id"] == lid and r["alloy"] == alloy)
            vals.append(float(r["t3_three_bars_no_dwell_h"]))
        xs = [i + (k - 0.5) * w for i in range(len(pick))]
        ax.bar(xs, vals, width=w, color=col, label=alloy, zorder=3)
        for xi, v in zip(xs, vals):
            ax.text(xi, v + 0.08, f"{v:.1f} h", ha="center", va="bottom", fontsize=st.TICK)
    ax.set_xticks(range(len(pick)))
    ax.set_xticklabels([lab for _, lab in pick], fontsize=st.TICK)
    ax.set_ylabel("Three tensile bars, scanning and recoating (h)")
    ax.set_ylim(0, 9)
    ax.grid(axis="x", visible=False)
    fig.suptitle("A 200 W laser adds about an hour to a three-bar build in AlSi10Mg,\nand over two hours in 316L",
                 fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
    ax.legend(loc="upper right")
    return st.save(fig, "process-three-bar-build-time-by-laser.png", sub=SUB + "; no cooling dwell")


if __name__ == "__main__":
    for f in (build_rate, stop_points, bars_time):
        print(f())
