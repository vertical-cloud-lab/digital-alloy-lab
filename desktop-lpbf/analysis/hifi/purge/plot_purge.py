"""Figure for the issue 503 purge LES: box-average O2 against time (simulated), from purge_timeseries.csv.

Left: the numerics check on the door-top vent at 20 L/min (meshes L1/L2/L3, Courant 0.9/2.5/5).
Right: the three configurations, with the times the repo's earlier models give to 1000 ppm.

    python plot_purge.py out/purge_timeseries.csv --out out/purge.png
"""
from __future__ import annotations

import argparse
import csv
import collections
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TEXT, TEXT2, GRID = "#191919", "#666666", "#e4e4e4"
S = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ts")
    ap.add_argument("--out", default="out/purge.png")
    a = ap.parse_args()
    d = collections.defaultdict(list)
    for r in csv.DictReader(open(a.ts)):
        if r["series"] == "box":
            d[r["case"]].append((float(r["t_s"]) / 60.0, float(r["O2_ppm"])))
    plt.rcParams.update({"font.size": 9, "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": TEXT2,
                         "ytick.color": TEXT2, "axes.edgecolor": TEXT2})
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    left = [("d40-L1-LD20", "L1, Courant 0.9", S[0], "-"), ("d40-L1-LD20-co25", "L1, Courant 2.5", S[0], "--"),
            ("d40-L1-LD20-co5", "L1, Courant 5", S[0], ":"), ("d40-L2-LD20", "L2, Courant 0.9", S[1], "-"),
            ("d40-L2-LD20-co25", "L2, Courant 2.5", S[1], "--"), ("d40-L3-LD20", "L3, Courant 0.9", S[2], "-")]
    right = [("d40-L2-LD20-co25", "door-top vent, 20 L/min (L2)", S[0]),
             ("d40-L2-LD27", "door-top vent, 27 L/min (L2)", S[1]),
             ("d40-L1-LH20-co5", "wall vent, 20 L/min (L1)", S[2])]
    for ax in axs:
        ax.set_yscale("log"); ax.set_ylim(10, 3e5); ax.set_xlim(0, 10)
        ax.grid(True, which="major", color=GRID, lw=0.6); ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for th in (1000, 100):
            ax.axhline(th, color=TEXT2, lw=0.8, ls=(0, (4, 3)))
            ax.text(9.95, th * 1.12, f"{th} ppm", ha="right", va="bottom", color=TEXT2, fontsize=8)
        ax.set_xlabel("time from the start of the purge (min)")
    for case, lab, col, ls in left:
        if d.get(case):
            t, c = zip(*d[case])
            axs[0].plot(t, c, color=col, ls=ls, lw=1.5, label=lab)
    axs[0].set_ylabel("box-average O$_2$ (ppm, simulated)")
    axs[0].set_title("Door-top vent, 20 L/min: mesh and time step", fontsize=10, color=TEXT, loc="left")
    axs[0].legend(frameon=False, fontsize=8, loc="upper right", bbox_to_anchor=(1.0, 0.93))
    for case, lab, col in right:
        if d.get(case):
            t, c = zip(*d[case])
            axs[1].plot(t, c, color=col, lw=1.5, label=lab)
    # earlier numbers for the time to 1000 ppm (model or coarse simulation)
    for x, lab in ((3.1, "3.1 min: laminar CFD R3.3 / ftctl since PR 509"),):
        axs[1].plot([x], [1000], marker="o", ms=7, mfc="white", mec=TEXT, mew=1.2, ls="none")
        axs[1].annotate(lab, (x, 1000), xytext=(4.6, 5000), fontsize=8, color=TEXT,
                        arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.6))
    axs[1].set_title("Vent and flow (LES, WALE)", fontsize=10, color=TEXT, loc="left")
    axs[1].legend(frameon=False, fontsize=8, loc="upper right", bbox_to_anchor=(1.0, 0.93))
    fig.tight_layout()
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, dpi=130)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
