#!/usr/bin/env python3
"""The README's figure (issue 514): the largest fiber-end load by scan direction at a 10° tilt (realistic beads),
and on a flat polished Cu plate by tilt, for the three heads. Reads out/bead*.json and out/flat*.json.

    python plot_summary.py        # 2 s; writes out/fig_direction_tilt.png
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
HEADS = [  # (key, label, color: categorical slots 1-3 of the dataviz reference palette, marker)
    ("B", "Head B (baseline)", "#257de0", "o"),
    ("C", "Head C (CAD child's)", "#f47230", "s"),
    ("A", "Head A (first pass)", "#00b894", "^"),
]
REAL = {"A": "planoconvex", "B": "biconvex", "C": "biconvex"}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"


def fiber_end(r):
    return r["core"] + r["cladding"] + r.get("fiber_unguided", 0.0) + r["ferrule"] + r["qbh_face"]


def suffix(k):
    return "" if k == "B" else f"_head{k}"


def by_direction(k, tilt=10):
    rows = json.loads((HERE / "out" / f"bead{suffix(k)}.json").read_text())["rows"]
    out = {}
    for r in rows:
        if r["tilt"] != tilt:
            continue
        rel = (r["azim"] - 270 + 180) % 360 - 180          # 0 = push (the beam points along the travel)
        out[rel] = max(out.get(rel, 0.0), fiber_end(r))
    xs = sorted(out)
    xs = [-180] + [x for x in xs if x != -180] + [180]      # close the circle: -180 and +180 are both drag
    return xs, [out[-180 if x in (-180, 180) else x] for x in xs]


def by_tilt(k):
    rows = json.loads((HERE / "out" / f"flat{suffix(k)}.json").read_text())["rows"]
    sub = [r for r in rows if r["alloy"] == "Cu" and r["finish"] == "polished" and r["lens"] == REAL[k]
           and r["defocus"] == 19.0]
    sub.sort(key=lambda r: r["tilt"])
    return [r["tilt"] for r in sub], [fiber_end(r) for r in sub]


def style(ax):
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelcolor=INK, labelsize=9)


def main():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.0, 4.2), dpi=150, gridspec_kw=dict(wspace=0.32))
    # left: direction at 10°
    a1.axvspan(-45, 45, color="#f0f0f0", zorder=0)
    a1.text(0, 640, "push sector (±45°)", ha="center", va="bottom", fontsize=8.5, color=INK2)
    for k, lab, c, mk in HEADS:
        xs, ys = by_direction(k)
        a1.plot(xs, ys, color=c, lw=2, marker=mk, ms=6, mec="white", mew=1.2, label=lab, zorder=3)
    a1.set_xlim(-185, 185)
    a1.set_ylim(0, 700)
    names = {-180: "drag", -90: "across", 0: "push", 90: "across", 180: "drag"}
    a1.set_xticks(range(-180, 181, 45))
    a1.set_xticklabels([f"{x}\n{names[x]}" if x in names else f"{x}" for x in range(-180, 181, 45)])
    a1.set_xlabel("scan direction from the push direction (°)", color=INK, fontsize=9.5)
    a1.set_ylabel("largest fiber-end load (W)", color=INK, fontsize=9.5)
    a1.set_title("Realistic beads, 10° head tilt, 1 kW", loc="left", fontsize=10.5, color=INK)
    style(a1)
    # right: flat polished Cu by tilt
    a2.axhline(250, color=INK2, lw=1, ls=(0, (4, 3)), zorder=1)
    a2.text(15.3, 262, "limit used, 250 W", ha="right", va="bottom", fontsize=8.5, color=INK2)
    for k, lab, c, mk in HEADS:
        xs, ys = by_tilt(k)
        a2.plot(xs, ys, color=c, lw=2, marker=mk, ms=6, mec="white", mew=1.2, label=lab, zorder=3)
    a2.set_xlim(-0.5, 15.5)
    a2.set_ylim(0, 1000)
    a2.set_xticks([0, 3, 6, 10, 15])
    a2.set_xlabel("head tilt (°)", color=INK, fontsize=9.5)
    a2.set_ylabel("fiber-end load (W)", color=INK, fontsize=9.5)
    a2.set_title("Flat polished Cu plate, 1 kW", loc="left", fontsize=10.5, color=INK)
    style(a2)
    # direct labels at the right panel's 3° point would collide; one legend for both panels, above them
    h, lab = a1.get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=3, frameon=False, fontsize=9, bbox_to_anchor=(0.5, 1.02),
               labelcolor=INK)
    out = HERE / "out" / "fig_direction_tilt.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
