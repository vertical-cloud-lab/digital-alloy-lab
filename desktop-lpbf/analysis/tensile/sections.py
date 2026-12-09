"""Side sections (x-z) of option B on both machines (issue #338): the plate and its two bar blanks at the end of the build,
the openings in the lid or window stack as drawn and as option B needs them, and the scanned beam's envelope to the bars'
far ends at the two ends of the k range. A sketch, not CAD: the numbers are optics_reach.py's.

Run: /tmp/venv/bin/python desktop-lpbf/analysis/tensile/sections.py  ->  analysis/out/tensile/sections.png
"""
from __future__ import annotations

import math
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import optics_reach as O  # noqa: E402

OUT = HERE.parents[0] / "out" / "tensile"
DRAWN, NEEDED, BEAM = "#257de0", "#f47230", "#00b894"      # categorical slots 1-3 (dataviz reference palette)
INK, INK2, STEEL, LIGHT = "#191919", "#666666", "#8a8a8a", "#d9d9d9"


def spread_labels(ax, items, x0=95.0, x1=100.0, gap=8.5):
    """items: (z, text). Place the texts at x1, at least `gap` mm apart in z, with a leader from (x0, z)."""
    items = sorted(items)
    placed = []
    for z, t in items:
        zl = z if not placed else max(z, placed[-1] + gap)
        placed.append(zl)
        ax.plot([x0, x1 - 1], [z, zl], color=INK2, lw=0.5)
        ax.text(x1, zl, t, fontsize=6.5, color=INK, va="center")


def full_panel(ax):
    m = O.FULL
    fp = O.full_footprints(O.FULL_LAYOUTS["B: two 104 x 13 blanks on 112 x 34"])
    # floor (z -20..0) with B's port; today's Ø96 port edge dashed
    for sgn in (1, -1):
        ax.add_patch(Rectangle((sgn * 62, -20), sgn * 78, 20, fc=LIGHT, ec=STEEL, lw=0.6))
        ax.plot([sgn * 48, sgn * 48], [-20, 0], color=DRAWN, ls="--", lw=1.0)
        ax.add_patch(Rectangle((sgn * 56, -75), sgn * 3, 75, fc=STEEL, ec="none"))           # B's body walls, x +/-56..59
    ax.add_patch(Rectangle((-56, -21), 112, 10, fc=LIGHT, ec=STEEL, lw=0.6))                 # plate at the end of the build
    ax.add_patch(Rectangle((-52, -11), 104, 11, fc=INK2, ec="none"))                         # blank 8 + base 3
    ax.text(0, -16, "plate 112 × 34, top at z −11", ha="center", va="center", fontsize=7, color=INK)
    ax.text(0, -5.5, "two blanks, 104 × 13", ha="center", va="center", fontsize=7, color="white")
    ax.text(-138, -10, "floor", fontsize=7, color=INK2, va="center")
    ax.text(-45, -45, "today's\nport Ø96", fontsize=6.5, color=DRAWN, ha="left")
    ax.text(-54, -70, "B's body\n(20 mm stroke)", fontsize=6.5, color=INK2, ha="left")
    # openings: drawn (blue material from the drawn edge outward) and B's need (orange edge)
    labels = []
    for name, z0, z1, dia in m["aps"]:
        need = fp[name]["worst_x_by_y"][0] / 2
        for sgn in (1, -1):
            ax.add_patch(Rectangle((sgn * dia / 2, z0), sgn * (95 - dia / 2), z1 - z0, fc=DRAWN, alpha=0.28, ec=DRAWN, lw=0.5))
            ax.plot([sgn * need, sgn * need], [z0, z1], color=NEEDED, lw=2.6, solid_capstyle="butt")
        labels.append(((z0 + z1) / 2, f"{name.split(' (')[0]}: Ø{dia:g} drawn, {2 * need:.0f} needed"))
    spread_labels(ax, labels)
    # beam envelope to the blanks' far corner (52, 14), k 0.33 and 0.62
    r = math.hypot(52.0, 14.0)
    for k, ls, zt in ((0.33, "-", 80), (0.62, "--", 45)):
        zs = [i * 1.0 for i in range(0, 166)]
        xs = [52.0 * O.chief_r(r, k, z, m["f"]) / r + 1.55 * O.beam_w(m["D"], m["f"], z) for z in zs]
        for sgn in (1, -1):
            ax.plot([sgn * x for x in xs], zs, color=BEAM, ls=ls, lw=1.4)
        ax.annotate(f"beam, k {k:.2f}", (xs[zt], zt), (xs[zt] + 22, zt), fontsize=6.5, color=INK, va="center",
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.5))
    ax.set_xlim(-140, 225)
    ax.set_ylim(-80, 200)
    ax.set_title("Full machine, option B: x–z section at y = 0 (gas crosses along y)", fontsize=9, color=INK, loc="left")


def ft1_panel(ax):
    m = O.FT1
    pts, axis, centre = O.FT1_CASES["FT-1 B: two 104 x 13 blanks on a 112 x 34 plate (axis 30 mm in front)"]
    res = O.ft1_apertures(pts, axis, centre)
    ax.add_patch(Rectangle((-75, -40), 19, 40, fc=LIGHT, ec=STEEL, lw=0.6))
    ax.add_patch(Rectangle((56, -40), 19, 40, fc=LIGHT, ec=STEEL, lw=0.6))
    ax.add_patch(Rectangle((-56, -21), 112, 10, fc=LIGHT, ec=STEEL, lw=0.6))
    ax.add_patch(Rectangle((-52, -11), 104, 11, fc=INK2, ec="none"))
    ax.plot([-20, -20], [-40, -22], color=DRAWN, ls="--", lw=1.0)
    ax.plot([20, 20], [-40, -22], color=DRAWN, ls="--", lw=1.0)
    ax.text(-74, -30, "new well\nblock", fontsize=6.5, color=INK2)
    ax.text(-18, -33, "today's Ø40 bore", fontsize=6.5, color=DRAWN)
    ax.text(0, -5.5, "two 104 × 13 blanks", ha="center", va="center", fontsize=7, color="white")
    labels = []
    for name, z0, z1, dia, _off in m["aps"]:
        a = res["apertures"][name]
        need = a["worst_footprint"][0] / 2
        zz1 = min(z1, z0 + 30) if z1 - z0 > 30 else z1          # draw the long beam tube as its lower 30 mm
        for sgn in (1, -1):
            ax.add_patch(Rectangle((sgn * dia / 2, z0), sgn * (95 - dia / 2), max(zz1 - z0, 1.5), fc=DRAWN, alpha=0.28, ec=DRAWN,
                                   lw=0.5))
            ax.plot([sgn * need, sgn * need], [z0, max(zz1, z0 + 1.5)], color=NEEDED, lw=2.6, solid_capstyle="butt")
        labels.append(((z0 + max(zz1, z0 + 1.5)) / 2, f"{name.split(' (')[0]}: Ø{dia:g} drawn, {2 * need:.0f} needed"))
    spread_labels(ax, labels)
    for k, ls, zt in ((0.58, "-", 100), (0.86, "--", 60)):
        zs = [i * 1.0 for i in range(0, 206)]
        xs = [52.0 * (1 - z * k / m["f"]) + 2 * O.beam_w(m["D"], m["f"], z) for z in zs]
        for sgn in (1, -1):
            ax.plot([sgn * x for x in xs], zs, color=BEAM, ls=ls, lw=1.4)
        ax.annotate(f"beam, k {k:.2f}", (xs[zt], zt), (xs[zt] + 22, zt), fontsize=6.5, color=INK, va="center",
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.5))
    ax.set_xlim(-140, 225)
    ax.set_ylim(-50, 212)
    ax.set_title("FT-1T: x–z section through the window stack (y = −11; the lens axis is at y = −30)", fontsize=9, color=INK, loc="left")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fig, axs = plt.subplots(1, 2, figsize=(15, 6.6))
    full_panel(axs[0])
    ft1_panel(axs[1])
    for ax in axs:
        ax.set_aspect("equal")
        ax.set_xlabel("x (mm), recoat direction", fontsize=8, color=INK2)
        ax.set_ylabel("z above the powder (mm)", fontsize=8, color=INK2)
        ax.tick_params(labelsize=7, colors=INK2)
        for sp in ax.spines.values():
            sp.set_color(LIGHT)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    handles = [Patch(fc=DRAWN, alpha=0.28, ec=DRAWN, label="opening as drawn today (material shaded)"),
               Line2D([], [], color=NEEDED, lw=2.0, label="edge option B needs (x extent, < 0.1 % clipped full machine; 2w FT-1)"),
               Line2D([], [], color=BEAM, lw=1.4, label="beam envelope to the blanks' far ends, low k (solid) and high k (dashed)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=7.5, frameon=False)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "sections.png", dpi=130)
    print("wrote", OUT / "sections.png")


if __name__ == "__main__":
    main()
