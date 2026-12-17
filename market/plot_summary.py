"""Summary chart for market/README.md: units, price and annual spend per anchor part.

    python market/plot_summary.py    # reads market/part_volumes.csv, writes market/figures/part_market_summary.png

Three small multiples share the part rows (one log axis each, never two scales on one axis):
units per year, price per part (printed vs the conventional route) and annual spend. Bars run
from the low to the high estimate; the dot is the mid estimate.
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter, LogLocator  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures" / "part_market_summary.png"

# Reference palette (dataviz skill, light mode): slot 1 blue for the printed route, slot 2 orange
# for the conventional route; text in neutral inks, never in series colors.
BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def fmt_units(v, _pos=None):
    if v >= 1e3:
        return f"{v / 1e3:g}K"
    return f"{v:g}"


def fmt_usd(v, _pos=None):
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if v >= div:
            return f"${v / div:.3g}{suf}"
    return f"${v:.3g}"


def main():
    rows = [r for r in csv.DictReader((HERE / "part_volumes.csv").open()) if r["customer_type"] == "all (total)"]
    labels = [f"{r['part_id']} {r['part_short']}\ncounts {r.get('counted_short') or r['part_short']}" for r in rows]
    n = len(rows)
    ys = list(range(n))[::-1]

    fig, axes = plt.subplots(1, 3, figsize=(13, 0.62 * n + 1.9), sharey=True, facecolor=SURFACE)
    panels = [
        ("Units per year", "units", fmt_units),
        ("Price per part", "price", fmt_usd),
        ("Annual spend (units x printed price)", "annual_spend_usd", fmt_usd),
    ]
    for ax, (title, key, fmt) in zip(axes, panels):
        ax.set_facecolor(SURFACE)
        ax.set_xscale("log")
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(INK2)
        ax.tick_params(colors=INK2, labelsize=8.5, length=0)
        ax.xaxis.set_major_locator(LogLocator(base=10))
        ax.xaxis.set_major_formatter(FuncFormatter(fmt))
        ax.xaxis.set_minor_formatter(FuncFormatter(lambda *_: ""))
        ax.set_title(title, loc="left", fontsize=10, color=INK, pad=8)
        for y, r in zip(ys, rows):
            if key == "price":
                series = [("price_am_usd", BLUE, 0.13), ("price_conv_usd", ORANGE, -0.13)]
            elif key == "units":
                series = [("units", BLUE, 0)]
            else:
                series = [(key, BLUE, 0)]
            for prefix, color, dy in series:
                lo, mid, hi = (f(r.get(f"{prefix}_{lvl}")) for lvl in ("low", "mid", "high"))
                if lo and hi:
                    ax.plot([lo, hi], [y + dy, y + dy], color=color, linewidth=5, alpha=0.35,
                            solid_capstyle="round")
                if mid:
                    ax.plot([mid], [y + dy], "o", color=color, markersize=8,
                            markeredgecolor=SURFACE, markeredgewidth=2)
                    if key != "price":
                        ax.annotate(fmt(mid), (mid, y + dy), xytext=(0, 9), textcoords="offset points",
                                    ha="center", fontsize=8, color=INK)
    axes[0].set_yticks(ys)
    axes[0].set_yticklabels(labels, fontsize=8.5, color=INK)
    handles = [plt.Line2D([], [], marker="o", linestyle="", color=BLUE, markersize=8, label="printed (AM), mid; bar = low to high"),
               plt.Line2D([], [], marker="o", linestyle="", color=ORANGE, markersize=8, label="conventional route, mid; bar = low to high")]
    axes[1].legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.09), frameon=False,
                   fontsize=8, labelcolor=INK, ncol=1)
    fig.suptitle("Six anchor parts: how many a year, at what price, and the annual spend (estimates; see part_volumes.csv)",
                 x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT, dpi=160, facecolor=SURFACE)
    print("wrote", OUT.relative_to(HERE.parent))


if __name__ == "__main__":
    main()
