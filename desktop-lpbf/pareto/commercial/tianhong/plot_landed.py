#!/usr/bin/env python3
"""img/landed.png: what each option's expected all-in is made of, the Mastrex machines against the same machines bought
from the maker. Reads out/landed.csv (run landed.py first). Run: python3 tianhong/plot_landed.py (from commercial/).

A static image for the README; README.md's tables carry every value it shows (the table view)."""
import csv
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "out" / "landed.csv")))
V = {(r["case"], r["line"]): float(r["exp"]) for r in rows}

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
# categorical slots 1-6 of the reference palette, in fixed order (validated: adjacent CVD dE >= 11.8)
GROUPS = [
    ("Machine (price-basis factor applied)", ["machine"], "#257de0"),
    ("Duty, MPF, broker", ["imp"], "#f47230"),
    ("Freight and rigging", ["freight", "rigging"], "#00b894"),
    ("CB 154: electrical, install, argon, lab safety, labor",
     ["electrical", "install", "gas_hookup", "lab_safety", "labor", "software"], "#f2a600"),
    ("Consumables, sales tax, contingency", ["consumables", "tax", "contingency"], "#ee7fac"),
    ("Direct-import items (this study's estimates)", ["extras"], "#008a17"),
]
CASES = [
    ("N-MX100", "Mastrex MX100, bought in the US"),
    ("N-TH-M100DL-air", "LM-M100D Lite from the maker, by air"),
    ("N-TH-M100DL-ocean", "LM-M100D Lite from the maker, by ocean"),
    ("N-MX120", "Mastrex MX120, bought in the US"),
    ("N-TH-M100D-air", "LM-M100D from the maker, by air"),
]


def value(case, line):
    if line == "extras":
        if (case, "total_with_extras") not in V:
            return 0.0
        return V[(case, "total_with_extras")] - V[(case, "total")]
    return V[(case, line)]


plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.edgecolor": AXIS,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
fig, ax = plt.subplots(figsize=(16, 7.4), dpi=100)
ax.set_xlim(0, 95000)
ax.set_ylim(len(CASES) - 0.5, -0.9)
fig.canvas.draw()
px = (ax.transData.inverted().transform((2, 0))[0] - ax.transData.inverted().transform((0, 0))[0])  # $ per 2 px
H = 0.30   # bar height in rows (about 24 px at this size)
for i, (case, label) in enumerate(CASES):
    left = 0.0
    segs = [(g, sum(value(case, k) for k in keys), col) for g, keys, col in GROUPS]
    segs = [s for s in segs if s[1] > 0]
    for j, (g, w, col) in enumerate(segs):
        last = j == len(segs) - 1
        x0 = left + (px / 2 if j else 0)       # a 2 px surface gap between touching segments
        ww = w - (px / 2 if j else 0) - (0 if last else px / 2)
        ax.add_patch(plt.Rectangle((x0, i - H / 2), ww, H, facecolor=col, edgecolor="none", zorder=2))
        left += w
    total = V[(case, "total_with_extras")] if (case, "total_with_extras") in V else V[(case, "total")]
    ax.text(left + 700, i, f"${round(total / 500) * 500:,.0f}", va="center", ha="left", fontsize=13, color=INK)
    wk = V[(case, "first_print_weeks")]
    ax.text(-1500, i, f"{label}\n{wk:.1f} weeks to a first print", va="center", ha="right", fontsize=12.5,
            color=INK, linespacing=1.35)
ax.set_yticks([])
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"${v / 1000:,.0f}k"))
ax.set_xlabel("Expected all-in cost in CB 154, USD (commercial.py's basis; the maker's rows add this study's "
              "direct-import items)", fontsize=12.5)
ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
ax.set_axisbelow(True)
for sp in ("top", "right", "left"):
    ax.spines[sp].set_visible(False)
mx, th = V[("N-MX100", "total")], V[("N-TH-M100DL-air", "total_with_extras")]
dwk = V[("N-TH-M100DL-air", "first_print_weeks")] - V[("N-MX100", "first_print_weeks")]
fig.text(0.012, 0.955, f"Bought from its maker, the machine Mastrex sells as the MX100 costs about "
         f"${round((mx - th) / 500) * 500:,.0f} less all-in, and prints {dwk:.0f} weeks later",
         fontsize=17, color=INK, ha="left", va="top")
fig.legend(handles=[Patch(facecolor=c, label=g) for g, _, c in GROUPS], loc="upper left", bbox_to_anchor=(0.008, 0.905),
           ncol=3, frameon=False, fontsize=12, labelcolor=INK, handlelength=1.2, columnspacing=1.8)
fig.text(0.012, 0.025, "Expected values; out/landed.csv has low and high. The maker's rows assume it has an FDA laser "
         "product report for the machine; without one, it can't be imported as bought (README section 4).",
         fontsize=11, color=INK2, ha="left")
fig.subplots_adjust(left=0.235, right=0.975, top=0.80, bottom=0.15)
(HERE / "img").mkdir(exist_ok=True)
fig.savefig(HERE / "img" / "landed.png", facecolor="#ffffff")
print("wrote", HERE / "img" / "landed.png")
