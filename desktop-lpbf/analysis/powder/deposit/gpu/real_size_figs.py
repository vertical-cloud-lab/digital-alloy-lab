"""Figures for the real-size GPU runs (ORC, December 2026): DEME's results against LAMMPS's.

    python real_size_figs.py strips     # 0.4 mm strips, DEME (GPU) and LAMMPS (CPU), both at real size
    python real_size_figs.py plate      # the 112 mm plate as 8 strips: coverage and laid solid across the plate
    python real_size_figs.py hopper     # real-size hopper slices against the coarse-grained LAMMPS runs

Reads the JSONs in out/powder/deposit/ (spread_<case>.json from LAMMPS, spread_deme_<case>.json and
hopper_deme_<tag>.json from DEME) and writes PNGs next to them.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "out", "powder", "deposit"))
DEME, LAMMPS = "#257de0", "#f47230"          # categorical slots 1 and 2 of the reference palette
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def load(name):
    p = os.path.join(OUT, name)
    return json.load(open(p)) if os.path.exists(p) else None


def strips():
    cases = [("cord_g30", "cord 30 µm"), ("cord_g40", "cord 40 µm"), ("cord_g50", "cord 50 µm"),
             ("cord_g40_E5", "cord 40, 5 MPa"), ("hss_g40", "HSS 40 µm")]
    rows = [(lab, load(f"spread_{c}.json"), load(f"spread_deme_{c}.json")) for c, lab in cases]
    rows = [r for r in rows if r[1] and r[2]]
    panels = [("coverage", "covered (%)", 100), ("empty_D50", "holes wider than D50 (%)", 100),
              ("packing_in_gap", "packing in the gap", 1), ("solid_equiv_um", "solid laid (µm)", 1)]
    fig, axs = plt.subplots(1, 4, figsize=(11, 3.0), constrained_layout=True)
    x = np.arange(len(rows))
    for ax, (key, lab, f) in zip(axs, panels):
        style(ax)
        lv = [r[1][key] * f for r in rows]
        dv = [r[2][key] * f for r in rows]
        for i in x:
            ax.plot([i, i], [lv[i], dv[i]], color=GRID, lw=2, zorder=1)
        ax.scatter(x, lv, s=46, color=LAMMPS, edgecolor="white", linewidth=1.5, zorder=3, label="LAMMPS (CPU)")
        ax.scatter(x, dv, s=46, color=DEME, edgecolor="white", linewidth=1.5, zorder=3, marker="D",
                   label="DEME (GPU)")
        ax.set_xticks(x, [r[0] for r in rows], rotation=20, ha="right", fontsize=8, color=INK2)
        ax.set_title(lab, fontsize=9, color=INK, loc="left")
        lo = min(lv + dv)
        ax.set_ylim(0, max(lv + dv) * 1.18)
    axs[0].legend(frameon=False, fontsize=8, loc="lower left", labelcolor=INK)
    fig.suptitle("Still tool, 0.4 mm strip, real particle size: DEME on a P100 against LAMMPS, same contact law",
                 fontsize=10, color=INK, x=0.01, ha="left")
    p = os.path.join(OUT, "spread_deme_vs_lammps.png")
    fig.savefig(p, dpi=150)
    print("wrote", p)


def plate():
    r = load("spread_deme_cord_g40_w112.json")
    if r is None:
        print("no spread_deme_cord_g40_w112.json yet")
        return
    strip = load("spread_deme_cord_g40.json")
    lam = load("spread_cord_g40.json")
    cov = np.load(os.path.join(OUT, "spread_deme_cord_g40_w112_cover_mm.npy"))
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.0), constrained_layout=True, gridspec_kw=dict(width_ratios=[3, 2]))
    ax = axs[0]
    style(ax)
    y = np.arange(len(cov)) + 0.5
    ax.plot(y, cov * 100, color=DEME, lw=2, label="DEME, per mm of the plate")
    ax.axhline(r["coverage"] * 100, color=INK2, lw=1, ls="--", label=f"DEME, plate mean {r['coverage'] * 100:.0f} %")
    if lam:
        ax.axhline(lam["coverage"] * 100, color=LAMMPS, lw=1.5, ls=":",
                   label=f"LAMMPS, 0.4 mm strip {lam['coverage'] * 100:.0f} %")
    ax.set_xlim(0, len(cov))
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=8, labelcolor=INK, loc="upper right", ncol=3)
    ax.set_xlabel("across the plate, y (mm)", fontsize=8, color=INK2)
    ax.set_title("covered, per mm across the plate (%)", fontsize=9, color=INK, loc="left")
    ax = axs[1]
    style(ax)
    s = np.array(r["strip_solid_um"])
    ax.bar(np.arange(len(s)) * 14 + 7, s, width=12, color=DEME, edgecolor="white", linewidth=2)
    if strip:
        ax.axhline(strip["solid_equiv_um"], color=INK2, lw=1, ls="--",
                   label=f"DEME, 0.4 mm strip {strip['solid_equiv_um']:.1f} µm")
        ax.legend(frameon=False, fontsize=8, labelcolor=INK, loc="upper center")
    ax.set_ylim(0, 18)
    ax.set_xlabel("strip centre, y (mm)", fontsize=8, color=INK2)
    ax.set_title("solid laid per 14 mm strip (µm)", fontsize=9, color=INK, loc="left")
    fig.suptitle("Still cord at 40 µm across the whole 112 mm plate (8 strips of 14 mm, real size, DEME)",
                 fontsize=10, color=INK, x=0.01, ha="left")
    p = os.path.join(OUT, "spread_deme_plate.png")
    fig.savefig(p, dpi=150)
    print("wrote", p)


def hopper():
    """Discharge out of the slit against time: real size (DEME) beside the coarse-grained LAMMPS runs."""
    panels = [("motor on, 12 V", [("hopper_t3_12V_l4_t_end0.4_z_top0.007.json", "LAMMPS l = 4", ":"),
                                  ("hopper_t3_12V_l6_t_end0.8_z_top0.007.json", "LAMMPS l = 6", "--")],
               "hopper_deme_t3_12V_W0.00025_t_end0.3.json"),
              ("motor off", [("hopper_t3_off_l6_t_end0.4_z_top0.007.json", "LAMMPS l = 6", "--")],
               "hopper_deme_t3_off_W0.00025_t_end0.2.json"),
              ("12 V, braked at 0.15 s", [("hopper_t3_12V_l6_t_end0.5_z_top0.007_t_off0.15.json", "LAMMPS l = 6", "--")],
               "hopper_deme_t3_12V_W0.00025_t_off0.15_t_end0.3.json")]
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.1), constrained_layout=True, sharey=True)
    for ax, (title, lams, dname) in zip(axs, panels):
        style(ax)
        for f, lab, ls in lams:
            r = load(f)
            if r:
                ax.plot(r["series"]["tf"], r["series"]["discharged_mg_per_mm"], color=LAMMPS, lw=2, ls=ls, label=lab)
        r = load(dname)
        if r:
            ax.plot(r["series"]["tf"], r["series"]["discharged_mg_per_mm"], color=DEME, lw=2,
                    label="DEME, real size")
        ax.set_xlim(0, 0.8)
        ax.set_xlabel("time from switching the motor on (s)", fontsize=8, color=INK2)
        ax.set_title(title, fontsize=9, color=INK, loc="left")
        ax.legend(frameon=False, fontsize=8, labelcolor=INK, loc="upper left")
    axs[0].set_ylabel("out of the slit (mg per mm of slit)", fontsize=8, color=INK2)
    fig.suptitle("T3 hopper, 1.5 mm slit: what leaves the slit, real-size slices (DEME) against coarse grains (LAMMPS)",
                 fontsize=10, color=INK, x=0.01, ha="left")
    p = os.path.join(OUT, "hopper_deme_vs_lammps.png")
    fig.savefig(p, dpi=150)
    print("wrote", p)


if __name__ == "__main__":
    {"strips": strips, "plate": plate, "hopper": hopper}[sys.argv[1]]()
