#!/usr/bin/env python3
"""Figures for the Dec 2026 research menu for Jacob Marx (ARO 0013).

Four of these are drawn here and none of them is measured data:
  fig_idea1_cturves.png    schematic (the hypothesis), with droplet cooling rates from the lab's
                           droplet model (SIMULATION, DAL feedstock-mechanisms/data/droplet_model.csv)
  fig_idea2_fatemap.png    schematic (the hypothesis); route positions are illustrative
  fig_idea3_field.png      calculation from classical nucleation theory (assumptions on the figure)
  fig_idea4_tolerance.png  schematic (the hypothesis); the 6063 iron limit is the alloy spec

The real lab images (SEM, jars, the run composite) are cropped by make_deck.py from DAL files.

    /tmp/deckvenv/bin/python make_figures.py   # writes figs/*.png next to this script
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, Rectangle

HERE = Path(__file__).resolve().parent
OUT = HERE / "figs"
OUT.mkdir(exist_ok=True)

# Validated light palette (dataviz skill, validate_palette.js: all checks pass; orange and aqua
# are below 3:1 contrast on white, so every colored mark carries a direct text label).
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"

plt.rcParams.update({
    "font.family": "Liberation Sans",
    "font.size": 20,
    "axes.edgecolor": INK2,
    "axes.labelcolor": INK,
    "axes.linewidth": 1.0,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "xtick.labelsize": 18,
    "ytick.labelsize": 18,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.dpi": 200,
})

W, H = 7.6, 5.2  # inches, the figure box on the slide (placed at 100 %)


def note(fig, text, y=0.015):
    """Provenance line that travels with the figure."""
    fig.text(0.012, y, text, fontsize=15, color=INK2, ha="left", va="bottom")


# ---------------------------------------------------------------------------------------------
# Idea 1: one C-curve per starting state (schematic)
# ---------------------------------------------------------------------------------------------
def c_curve(t_nose, T_nose, width=0.85, T_span=170.0):
    """A schematic C-curve: log10(t) = log10(t_nose) + width * ((T - T_nose)/T_span)^2."""
    T = np.linspace(T_nose - T_span, T_nose + T_span * 0.95, 200)
    logt = np.log10(t_nose) + width * ((T - T_nose) / (T_span * 0.55)) ** 2
    return 10 ** logt, T


def fig_idea1():
    fig, ax = plt.subplots(figsize=(W, H))
    fig.subplots_adjust(left=0.15, right=0.97, top=0.97, bottom=0.26)
    curves = [
        # label, nose time (s), nose T (C), color
        ("fine cut\n~10\u2075 K/s", 3e1, 600, BLUE),
        ("coarse cut\n~10\u2074 K/s", 5e2, 540, AQUA),
        ("casting\n~10 K/s", 2e4, 480, ORANGE),
    ]
    for label, tn, Tn, col in curves:
        t, T = c_curve(tn, Tn)
        ax.plot(t, T, color=col, lw=2.5, solid_capstyle="round")
        ax.plot([tn], [Tn], "o", ms=8, color=col, mec="white", mew=2)
        ax.text(tn * 1.6, Tn, label, ha="left", va="center", fontsize=17, color=INK,
                linespacing=1.0)
    ax.set_xscale("log")
    ax.set_xlim(1, 1e7)
    ax.set_ylim(330, 720)
    ax.set_xlabel("time at the reheating temperature (s)")
    ax.set_ylabel("reheating temperature (°C)")
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.text(1.3, 345, "each curve: where decomposition starts", ha="left", va="bottom", fontsize=16,
            color=INK2)
    note(fig, "SCHEMATIC of the hypothesis, not data. Cooling rates: lab droplet\n"
              "model (simulation), bronze cuts 20-63 and 64-250 µm of run k7m2q9.", y=0.01)
    fig.savefig(OUT / "fig_idea1_ccurves.png")
    plt.close(fig)


# ---------------------------------------------------------------------------------------------
# Idea 2: fate map of the native oxide film (schematic)
# ---------------------------------------------------------------------------------------------
def fig_idea2():
    fig, ax = plt.subplots(figsize=(W, H))
    fig.subplots_adjust(left=0.17, right=0.97, top=0.97, bottom=0.27)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.03, 30)
    ax.set_ylim(0.003, 300)
    # regions (light tints; labels carry the identity, not the tint)
    ax.add_patch(Rectangle((0.03, 0.003), 1 - 0.03, 1 - 0.003, fc="#f1f1f1", ec="none", zorder=0))
    ax.add_patch(Rectangle((1, 0.003), 30 - 1, 1 - 0.003, fc="#e3effc", ec="none", zorder=0))
    ax.add_patch(Rectangle((0.03, 1), 30 - 0.03, 300 - 1, fc="#e0f6f1", ec="none", zorder=0))
    ax.axvline(1, ymax=0.5, color=INK2, lw=1.2, ls=(0, (4, 3)))
    ax.axhline(1, color=INK2, lw=1.2, ls=(0, (4, 3)))
    kw = dict(fontsize=19, color=INK, ha="center", va="center", fontweight="bold")
    ax.text(0.17, 0.012, "persists", **kw)
    ax.text(0.17, 0.0055, "weak boundaries", fontsize=16, color=INK2, ha="center", va="center")
    ax.text(5.5, 0.012, "breaks up", **kw)
    ax.text(5.5, 0.0055, "dispersoids", fontsize=16, color=INK2, ha="center", va="center")
    ax.text(1.0, 120, "dissolves or reacts", **kw)
    ax.text(1.0, 55, "thermodynamics picks which", fontsize=16, color=INK2, ha="center", va="center")
    # illustrative positions of consolidation routes (hypothesized, to be measured)
    routes = [("cold spray", 9, 0.05), ("extrusion", 3.2, 0.35), ("hot press", 0.5, 3.0),
              ("HIP", 0.12, 0.6), ("sintering in N₂", 0.07, 12)]
    for name, x, y in routes:
        ax.plot([x], [y], "o", ms=10, color=BLUE, mec="white", mew=2, zorder=3)
        right = x > 5
        ax.text(x / 1.25 if right else x * 1.25, y, name, fontsize=17, color=INK, va="center",
                ha="right" if right else "left", zorder=3)
    ax.set_xlabel("contact strain ÷ strain the film survives")
    ax.set_ylabel("time at temperature ÷\ntime to dissolve or react")
    ax.tick_params(which="minor", length=0)
    note(fig, "SCHEMATIC of the hypothesis, not data. Route positions are illustrative;\n"
              "placing them for Al, bronze and Cu powders is the measurement.", y=0.01)
    fig.savefig(OUT / "fig_idea2_fatemap.png")
    plt.close(fig)


# ---------------------------------------------------------------------------------------------
# Idea 3: field-dependent nucleation rate for a superparamagnetic Co nucleus (calculation)
# ---------------------------------------------------------------------------------------------
MU_B = 9.2740100783e-24  # J/T
K_B = 1.380649e-23  # J/K


def field_ratio(B, n_star, mu_atom=1.5, T_C=600.0):
    """J(B)/J(0) to first order (nucleation theorem): the critical nucleus of n* atoms carries one
    free moment n* mu_atom, so its orientation-averaged free energy drops by kT ln(sinh x / x)."""
    x = n_star * mu_atom * MU_B * B / (K_B * (T_C + 273.15))
    x = np.where(x == 0, 1e-12, x)
    return np.sinh(x) / x


def fig_idea3():
    fig, ax = plt.subplots(figsize=(W, H))
    fig.subplots_adjust(left=0.15, right=0.70, top=0.97, bottom=0.25)
    B = np.linspace(0, 9, 300)
    rows = []
    for n, col in [(450, BLUE), (150, AQUA), (50, ORANGE)]:
        r = field_ratio(B, n)
        rows.append((n, float(field_ratio(np.array([9.0]), n)[0])))
        ax.plot(B, r, color=col, lw=2.5)
        ax.plot([9], [r[-1]], "o", ms=8, color=col, mec="white", mew=2, clip_on=False, zorder=3)
        dy = {450: 1.0, 150: 1.07, 50: 0.95}[n]
        ax.text(9.3, r[-1] * dy, f"{n} atoms: ×{r[-1]:.3g}", fontsize=17, color=INK,
                va="center", ha="left", clip_on=False)
    ax.text(9.3, 19, "critical nucleus\nof Co atoms", fontsize=16, color=INK2, ha="left", va="top",
            clip_on=False)
    ax.axhline(1, color=INK2, lw=1.0, ls=(0, (4, 3)))
    ax.set_yscale("log")
    ax.set_ylim(0.9, 20)
    ax.set_yticks([1, 2, 5, 10, 20])
    ax.set_yticklabels(["1", "2", "5", "10", "20"])
    ax.tick_params(which="minor", length=0)
    ax.set_xlim(0, 9)
    ax.set_xticks([0, 3, 6, 9])
    ax.set_xlabel("magnetic field during aging (T)")
    ax.set_ylabel("nucleation rate ÷ rate at 0 T")
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    note(fig, "CALCULATION, not data: classical nucleation theory to first order; critical Co\n"
              "nucleus as one free moment; 1.5 µB per Co atom and 600 °C assumed.", y=0.01)
    fig.savefig(OUT / "fig_idea3_field.png")
    plt.close(fig)
    return rows


# ---------------------------------------------------------------------------------------------
# Idea 4: impurity-tolerance map (schematic)
# ---------------------------------------------------------------------------------------------
def fig_idea4():
    fig, ax = plt.subplots(figsize=(W, H))
    fig.subplots_adjust(left=0.13, right=0.97, top=0.97, bottom=0.25)
    q = np.logspace(0, 7, 300)
    # schematic boundaries: iron tolerated before brittle plates form, rising with cooling rate
    lo = 0.25 + 0.55 * np.clip((np.log10(q) - 2.5) / 4.0, 0, None) ** 1.6
    hi = lo + 0.35 + 0.25 * np.clip((np.log10(q) - 2.5) / 4.0, 0, None)
    # where each kind of sample sits on the cooling-rate axis (bars along the top)
    bars = [(1, 1e2, 2.55, "castings"), (2e3, 2.2e5, 2.55, "sieve cuts of one run"),
            (1e5, 1e7, 2.2, "laser melting")]
    for x0, x1, yb, name in bars:
        ax.plot([x0, x1], [yb, yb], color=INK2, lw=6, solid_capstyle="butt")
        ax.text(np.sqrt(x0 * x1), yb + 0.08, name, ha="center", va="bottom", fontsize=16, color=INK2)
    ax.plot(q, lo, color=ORANGE, lw=2.5)
    ax.plot(q, hi, color=BLUE, lw=2.5, ls=(0, (6, 3)))
    for curve, name in [(lo, "6063"), (hi, "6063 + Mn")]:
        i = np.searchsorted(q, 2e6)
        ax.text(8e6, curve[i] + 0.09, name, fontsize=18, color=INK, ha="right", va="bottom")
    ax.text(150, 1.6, "brittle iron-rich plates", fontsize=19, color=INK, ha="center",
            fontweight="bold")
    ax.text(1e5, 0.1, "iron stays harmless", fontsize=19, color=INK, ha="center", fontweight="bold")
    ax.axhline(0.35, color=INK2, lw=1.0, ls=(0, (2, 3)))
    ax.text(1.2, 0.38, "6063 spec limit, 0.35 wt %", fontsize=15, color=INK2, va="bottom")
    ax.set_xscale("log")
    ax.set_xlim(1, 1e7)
    ax.set_ylim(0, 2.8)
    ax.set_xlabel("cooling rate when the metal froze (K/s)")
    ax.set_ylabel("iron content (wt %)")
    ax.tick_params(which="minor", length=0)
    note(fig, "SCHEMATIC of the hypothesis, not data: where each boundary sits is\n"
              "the measurement. Mn is the known chemical fix; cooling rate, the physical one.", y=0.01)
    fig.savefig(OUT / "fig_idea4_tolerance.png")
    plt.close(fig)


if __name__ == "__main__":
    fig_idea1()
    fig_idea2()
    rows = fig_idea3()
    fig_idea4()
    for n, r in rows:
        print(f"idea 3 calculation: n* = {n} atoms -> J(9 T)/J(0) = {r:.3g}")
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))
