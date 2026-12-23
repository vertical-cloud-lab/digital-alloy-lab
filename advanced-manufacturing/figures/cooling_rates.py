"""Cooling rate by process, for issue 320.

Reads cooling_rates.csv (one row per process, with its source) and draws one
range bar per process on a single log axis. Single reported values are drawn
as dots. Colors: three categorical slots that pass the dataviz palette
validator for all pairs on a white surface; every row is also labelled by name.

    python cooling_rates.py   # writes cooling_rates.png next to this file
"""

import csv
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent

FAMILIES = {  # fixed order: categorical slots 1-3
    "Production casting": "#257de0",
    "Lab tools that bridge scales": "#00b894",
    "AM and atomization": "#f47230",
}
INK = "#191919"
INK_2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"


def load():
    with open(HERE / "cooling_rates.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["lo"] = float(r["low_K_per_s"])
        r["hi"] = float(r["high_K_per_s"])
        r["mid"] = math.sqrt(r["lo"] * r["hi"])
    return sorted(rows, key=lambda r: r["mid"])


def main():
    rows = load()
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, ax = plt.subplots(figsize=(9.6, 0.42 * len(rows) + 1.9), dpi=200)
    fig.patch.set_facecolor("white")

    for i, r in enumerate(rows):
        color = FAMILIES[r["family"]]
        if r["hi"] > r["lo"]:
            ax.plot([r["lo"], r["hi"]], [i, i], color=color, lw=6,
                    solid_capstyle="round", zorder=3)
        else:
            ax.plot([r["lo"]], [i], "o", ms=9, color=color, mec="white",
                    mew=2, zorder=4)

    # Fastest bulk castings in the table: semi-solid die casting tops out at 130 K/s.
    ax.axvline(130, color=INK_2, lw=0.8, zorder=2)
    ax.text(150, len(rows) - 0.35, "fastest bulk casting\nin this table, 130 K/s",
            color=INK_2, fontsize=8.5, va="top", ha="left")

    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{r['process']} ({r['alloy']})" if r["alloy"] else r["process"]
                        for r in rows], color=INK)
    ax.set_xscale("log")
    ax.set_xlim(0.05, 3e7)
    ax.set_ylim(-0.7, len(rows) - 0.3)
    ax.set_xlabel("Cooling rate during solidification (K/s, log scale)", color=INK_2)
    ax.grid(axis="x", which="major", color=GRID, lw=0.6, zorder=0)
    ax.tick_params(axis="x", colors=INK_2)
    ax.tick_params(axis="y", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)

    handles = [plt.Line2D([], [], color=c, lw=6, solid_capstyle="round", label=f)
               for f, c in FAMILIES.items()]
    ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=9,
              labelcolor=INK)
    fig.suptitle("Solidification cooling rate by process, aluminum alloys",
                 x=0.02, ha="left", fontsize=12, color=INK, y=0.985)
    fig.text(0.02, 0.945,
             "Bars are reported ranges; dots are single reported values. "
             "Sources per row in cooling_rates.csv.",
             ha="left", fontsize=8.5, color=INK_2)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(HERE / "cooling_rates.png", facecolor="white")


if __name__ == "__main__":
    main()
