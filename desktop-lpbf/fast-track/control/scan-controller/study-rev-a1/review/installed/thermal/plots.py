#!/usr/bin/env python3
"""Figure for THERMAL.md: the air temperature at which the first part reaches its rating, by setup and load.
Reads out/installed_thermal.json (written by installed_thermal.py). Run:  python plots.py
"""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SERIES = [("typical", "typical load, 2.2 W", "#257de0"),
          ("max_noeth", "worst-case load, 3.1 W", "#f47230"),
          ("max", "worst-case load with W5500, 4.0 W", "#00b894")]
ROWS = [("clear, bare box", "lid clear, no sun, bare box"),
        ("clear, bare box at emissivity 0.3", "same, bare box aged or matte"),
        ("clear, white paint outside", "same, painted white"),
        ("clear, bare box, convection x0.7", "same, convection 30 % weaker"),
        ("lid covered, bare box", "lid covered"),
        ("300 W/m2 of sun on the lid, bare box", "300 W/m² of sun on the lid"),
        ("600 W/m2 of sun on the lid, bare box", "600 W/m² of sun on the lid"),
        ("600 W/m2 of sun on the lid, white paint", "600 W/m², painted white"),
        ("600 W/m2 of sun on the lid, black paint", "600 W/m², painted black")]


def main():
    d = json.loads((HERE / "out" / "installed_thermal.json").read_text())
    lim = {(r["name"], r["case"]): r["T_air_limit_C"] for r in d["air_limit"] + d["air_limit_convection_x0p7"]}
    fig, ax = plt.subplots(figsize=(10.5, 5.6), dpi=140)
    fig.patch.set_facecolor("white")
    ys = list(range(len(ROWS)))[::-1]
    for y, (key, label) in zip(ys, ROWS):
        vals = [lim[(key, c)] for c, _, _ in SERIES if (key, c) in lim]
        ax.plot([min(vals), max(vals)], [y, y], color=AXIS, lw=2, zorder=1, solid_capstyle="round")
        for c, _, col in SERIES:
            if (key, c) in lim:
                ax.scatter([lim[(key, c)]], [y], s=90, color=col, edgecolor="white", linewidth=2, zorder=3)
        # one value label per row: the default build's worst case (no W5500)
        v = lim[(key, "max_noeth")]
        ax.text(v, y + 0.30, f"{v:.0f}", ha="center", va="bottom", fontsize=9.5, color=INK)
    ax.axvline(35, color="#dc3c3d", lw=1.5, ls="--", zorder=0)
    ax.text(35.3, len(ROWS) - 0.42, "limit given: 35 °C", color=INK, fontsize=10, va="center")
    ax.set_yticks(ys)
    ax.set_yticklabels([r[1] for r in ROWS], fontsize=10.5, color=INK)
    ax.set_ylim(-2.3, len(ROWS) - 0.1)
    ax.set_xlim(24, 64)
    ax.set_xlabel("air temperature around the box at which the first part reaches its rating, °C",
                  fontsize=11, color=INK)
    ax.set_title("Direct sun on the lid costs up to 13 K of air-temperature limit; white paint wins it back",
                 fontsize=12, color=INK, loc="left")
    ax.grid(True, axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(axis="x", colors=INK2, labelsize=10)
    ax.tick_params(axis="y", length=0)
    handles = [plt.Line2D([], [], marker="o", ls="", ms=9, color=col, markeredgecolor="white", label=lab)
               for _, lab, col in SERIES]
    ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=10, labelcolor=INK)
    fig.text(0.01, 0.012, "Simulated (the Dec 17 board model with a wider box-to-room model). The first part to reach its "
             "rating is PS2 (85 °C) in every row.\nNumbers shown: worst-case load without W5500. Box flat on the bench, "
             "floor insulated.", fontsize=8.5, color=INK2, linespacing=1.4)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    (HERE / "img").mkdir(exist_ok=True)
    fig.savefig(HERE / "img" / "air_limit.png")
    print("wrote img/air_limit.png")


if __name__ == "__main__":
    main()
