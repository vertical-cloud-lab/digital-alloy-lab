"""The synthesis's front as two panels that share the weeks axis: function score, and all-in price.

    python synthesis_plot.py      # after run_front.py and requirements_check.py: writes synthesis_front.png

Front points are colored and shaped by laser (three groups: L1, L1c, and the used 120 V units, L1v2's YLR-300-AC
and L1v3's 200 W YLR-200-AC), so the 120 V default's place on the front reads at a glance. The other designs that pass the strict gate are the
gray cloud. The picks are marked: the knee once the requirements are applied (star), the fastest real part
(diamond) and the optimizer's own knee (ring). The full table, with every number's source, is in ../README.md.
"""
from __future__ import annotations

import csv
import gzip
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

PRICE = "price_ex_facility_expected_usd"   # R-ALLIN with R-FACILITY-APART: circuits, cooling work, exhaust run, field evaluation apart
HERE = pathlib.Path(__file__).resolve().parent
INK, INK2, GRID, CLOUD = "#191919", "#666666", "#e6e6e6", "#c9c9c9"
BOX = dict(facecolor="white", edgecolor="none", pad=2.0, alpha=1.0)
# the reference palette's first three categorical slots (validated all-pairs, light surface); identity also by shape
GROUPS = [("L1", "L1: used YLR-400, water-cooled, 208 V (30-day guarantee)", "#257de0", "o"),
          ("L1c", "L1c: used, air-cooled, 208 V (video, no returns)", "#f47230", "s"),
          ("120V", "L1v2 / L1v3: used YLR-300-AC / 200 W YLR-200-AC, 120 V (as-is / unverified)", "#00b894", "^")]


def usd500(x):
    """A price to the nearest $500, as the request asks for every price."""
    return f"${int(round(float(x) / 500.0)) * 500:,}"


def group(laser):
    return "120V" if laser in ("L1v1", "L1v2", "L1v3") else laser


def main():
    front = list(csv.DictReader(open(HERE / "front.csv")))
    picks = json.loads((HERE / "requirements_summary.json").read_text())["picks"]["picks"]
    knee = json.loads((HERE / "summary.json").read_text())["knee"]
    cloud_w, cloud_f, cloud_p = [], [], []
    with gzip.open(HERE / "pareto.csv.gz", "rt") as fh:
        for r in csv.DictReader(fh):
            if r["safety_pass"] == "yes" and r["dominated"] == "yes":
                cloud_w.append(float(r["weeks_expected"]))
                cloud_f.append(float(r["function_score"]))
                cloud_p.append(float(r["price_ex_facility_expected_usd"]))
    plt.rcParams.update({"font.size": 18, "font.family": "DejaVu Sans", "axes.titlesize": 22, "axes.labelsize": 20})
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(19.2, 10.8), dpi=100, sharex=True)
    fig.subplots_adjust(left=0.06, right=0.985, top=0.80, bottom=0.17, wspace=0.18)
    for ax, ys, cy in ((a1, "function_score", cloud_f), (a2, PRICE, cloud_p)):
        ax.scatter(cloud_w, cy, s=6, color=CLOUD, alpha=0.25, lw=0, rasterized=True, zorder=1)
        for key, label, color, mk in GROUPS:
            pts = [r for r in front if group(r["laser"]) == key]
            if not pts:
                continue
            ax.scatter([float(r["weeks_expected"]) for r in pts], [float(r[ys]) for r in pts], s=150, marker=mk,
                       color=color, edgecolors="white", linewidths=2, zorder=3, label=label)
        for wk, txt, ha, dx in ((3.0, "3-week goal", "right", -0.12), (6.0, "6-week threshold", "left", 0.12)):
            ax.axvline(wk, color=INK2, lw=2, ls=(0, (6, 4)), zorder=2)
            ax.text(wk + dx, 1.01, txt, color=INK2, fontsize=16, va="bottom", ha=ha,
                    transform=ax.get_xaxis_transform())
        byid = {r["id"]: r for r in front}
        for pid, mk, size, name in ((picks.get("knee, requirements applied"), "*", 900, "pick"),
                                     (picks.get("fastest real part"), "D", 420, "fast"), (knee, "o", 700, "knee")):
            if pid in byid:
                r = byid[pid]
                ax.scatter([float(r["weeks_expected"])], [float(r[ys])], s=size, marker=mk, facecolors="none",
                           edgecolors=INK, linewidths=2.2, zorder=4)
        ax.grid(True, color=GRID, lw=1)
        ax.set_axisbelow(True)
        for sp in ax.spines.values():
            sp.set_color("#bdbdbd")
        ax.tick_params(colors=INK2)
        ax.set_xlim(1.5, 12.5)
        ax.set_xlabel("Weeks to first print, expected", color=INK)
    a1.set_ylim(0, 1.0)
    a1.set_ylabel("Function score (0-1)", color=INK)
    a1.set_title("Function", color=INK, loc="left", pad=34)
    a2.set_ylim(30000, 125000)
    a2.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"${v / 1000:.0f}k"))
    a2.set_ylabel("All-in price, expected (facility work apart)", color=INK)
    a2.set_title("Price", color=INK, loc="left", pad=34)
    a2.axhline(35000, color=INK, lw=2, zorder=2)
    a2.text(1.7, 36500, "$35,000 threshold: nothing that passes the gate is under it", color=INK, fontsize=16,
            va="bottom", bbox=BOX)
    a1.text(1.7, 0.98, "Nothing that passes\nthe gate reaches\nfirst print in under\n6 weeks (expected)", color=INK2,
            fontsize=15, va="top", bbox=BOX)
    byid = {r["id"]: r for r in front}
    pk, pf = picks.get("knee, requirements applied"), picks.get("fastest real part")
    if pk in byid:
        r = byid[pk]
        a1.annotate(f"the pick:\nL1, Ø40 then T3 (E8 bars),\n110 L/min gas recipe\n"
                    f"{float(r['weeks_expected']):.1f} wk, {usd500(r[PRICE])}, "
                    f"F = {float(r['function_score']):.2f}", (float(r["weeks_expected"]), float(r["function_score"])),
                    xytext=(1.7, 0.50), fontsize=15, color=INK, bbox=BOX, arrowprops=dict(arrowstyle="-", color=INK2, lw=1.5))
        a2.annotate("the pick", (float(r["weeks_expected"]), float(r[PRICE])), xytext=(3.2, 108000),
                    fontsize=15, color=INK, bbox=BOX, arrowprops=dict(arrowstyle="-", color=INK2, lw=1.5))
    if pf in byid:
        r = byid[pf]
        a1.annotate(f"fastest real part:\nL1, Ø40 bed,\n47 L/min gas recipe\n{float(r['weeks_expected']):.1f} wk, "
                    f"{usd500(r[PRICE])}, F = {float(r['function_score']):.2f}",
                    (float(r["weeks_expected"]), float(r["function_score"])), xytext=(1.7, 0.18), fontsize=15,
                    color=INK, bbox=BOX, arrowprops=dict(arrowstyle="-", color=INK2, lw=1.5))
        a2.annotate("fastest real part", (float(r["weeks_expected"]), float(r[PRICE])),
                    xytext=(2.0, 70000), fontsize=15, color=INK, bbox=BOX, arrowprops=dict(arrowstyle="-", color=INK2, lw=1.5))
    a2.text(12.4, 31500, "designs with a new laser (15-23 weeks) are off the right edge", color=INK2, fontsize=13,
            ha="right", va="bottom")
    h, lab = a1.get_legend_handles_labels()
    from matplotlib.lines import Line2D
    h += [Line2D([], [], marker="*", ls="", ms=22, mfc="none", mec=INK, mew=2),
          Line2D([], [], marker="D", ls="", ms=14, mfc="none", mec=INK, mew=2),
          Line2D([], [], marker="o", ls="", ms=18, mfc="none", mec=INK, mew=2),
          Line2D([], [], marker="o", ls="", ms=6, mfc=CLOUD, mec=CLOUD)]
    lab += ["the knee once the requirements are applied", "the fastest real part",
            "the optimizer's knee (gas case not mesh-converged)", "other designs that pass the gate (dominated)"]
    fig.legend(h, lab, loc="upper left", bbox_to_anchor=(0.06, 0.995), ncol=2, fontsize=15, frameon=False)
    n = len(front)
    fig.text(0.06, 0.045, f"{n} front points where BYU only assembles; all pass the strict safety gate, with the "
             "safety kit (#412) in every bill. Weeks: working weeks from a Monday Dec 14 order, holidays out.",
             fontsize=14, color=INK2)
    fig.text(0.06, 0.015, "Price: all-in, CB 154 facility work apart (circuits, cooling work, exhaust run, field "
             "evaluation). Sources: front/front.csv, pareto.csv.gz, front/bom/; made by synthesis_plot.py.",
             fontsize=14, color=INK2)
    fig.savefig(HERE / "synthesis_front.png", dpi=100)
    print("synthesis_front.png")


if __name__ == "__main__":
    main()
