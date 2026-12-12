#!/usr/bin/env python
"""out/front.png: every bed-and-recoater combination that passes the gates, by plate, days to a ready bed against
expected cost; the Pareto front in blue. Reads out/combos.csv.gz (bed_recoater.py writes it)."""
import csv
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
SURF, INK, INK2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
FRONT, REST = "#257de0", "#c4c4c4"
PANELS = [("D25", "Ø25: 1 density cube"), ("D40", "Ø40: 4 density cubes"), ("B1", "112 x 22: 1 E8 bar"),
          ("B2", "112 x 36: 2 E8 bars"), ("T3", "112 x 51: 3 E8 bars")]


def main():
    import gzip
    rows = [r for r in csv.DictReader(gzip.open(HERE / "out" / "combos.csv.gz", "rt")) if r["function_ok"] == "True"
            and r["safety_pass"] == "yes"]
    fig, axs = plt.subplots(1, 5, figsize=(15, 3.8), sharex=True, sharey=True, facecolor=SURF)
    for ax, (pid, title) in zip(axs, PANELS):
        rs = [r for r in rows if r["plate"] == pid]
        for on, col, s, z in ((False, REST, 9, 1), (True, FRONT, 26, 3)):
            pts = [(float(r["ready_days_exp"]), float(r["cost_exp_usd"]) / 1000) for r in rs
                   if (r["on_front"] == "True") == on]
            if pts:
                ax.scatter(*zip(*pts), s=s, color=col, edgecolors=SURF if on else "none", linewidths=0.8 if on else 0,
                           zorder=z, label="on the front" if on else "passes the gates, dominated")
        for x, lab, ha, dx in ((21, "3-week goal", "left", 0.5), (42, "6-week\nthreshold", "right", -0.5)):
            ax.axvline(x, color=INK2, lw=0.8, ls=(0, (3, 3)), zorder=0)
            ax.text(x + dx, 0.97, lab, transform=ax.get_xaxis_transform(), color=INK2, fontsize=7.5, va="top", ha=ha)
        ax.set_xlim(17, 44)
        ax.set_title(title, color=INK, fontsize=10, loc="left")
        ax.grid(True, color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color(GRID)
        ax.tick_params(colors=INK2, labelsize=8)
        ax.set_xlabel("days to a ready bed (parts + BYU hours)", color=INK2, fontsize=8)
    axs[0].set_ylabel("expected cost, k$ (bed, piston, recoater)", color=INK2, fontsize=8)
    h, l = axs[-1].get_legend_handles_labels()
    fig.legend(h[::-1], l[::-1], loc="upper right", frameon=False, fontsize=8.5, labelcolor=INK, ncol=2)
    fig.suptitle("Bed, piston and recoater combinations that pass the gates (issue 388)", x=0.01, ha="left",
                 color=INK, fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(HERE / "out" / "front.png", dpi=150, facecolor=SURF)
    print("out/front.png", len(rows), "points")


if __name__ == "__main__":
    main()
