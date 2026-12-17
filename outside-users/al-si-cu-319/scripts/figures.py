#!/usr/bin/env python3
"""Figures for the 319-type bar data package (issue 480).

    python figures.py      # writes ../figures/*.png (run analysis.py first: it writes ../data/summary.json)

Sources, all already in this repo:
- SEM images: PR 288's branch at 9ae2c34 (preliminary-data/sem-eds-atomized-powders/), read with git show.
  Al lots: 3072 x 2188 px PNG exports with the Apreo data bar (bottom 140 px); pixel size = HFW / 3072.
  NAB: data bar already removed, 1.150 um/px (200x) and 0.0531 um/px (2548x), per PR 288's README.
- Particles: feedstock-mechanisms/data/particles_all_lots.csv (PR 226's pipeline, issue 456).
- Yield estimates and rod-fit numbers: ../data/summary.json from analysis.py.
"""
from __future__ import annotations

import io
import json
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Circle, Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIG = HERE.parent / "figures"
FIG.mkdir(exist_ok=True)
SUMMARY = json.loads((HERE.parent / "data" / "summary.json").read_text())
PARTICLES = ROOT / "feedstock-mechanisms" / "data" / "particles_all_lots.csv"

SEM_REF = "9ae2c3486b67460fde43d0ec637b87d66ae1f26e"  # PR 288's head
SEM_DIR = "preliminary-data/sem-eds-atomized-powders"

# Reference palette (dataviz skill), categorical slots 1-3 in fixed order; validated all-pairs, light mode.
C = {"nab": "#257de0", "al4047": "#f47230", "al6063": "#00b894"}
INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"
RAMP = ["#84b9f3", "#257de0", "#0f4a96"]  # ordinal blue ramp: low, mid, high (validated --ordinal)
LABEL = {"nab": "NAB (C63000), Oct 27", "al4047": "Al 4047, Oct 22", "al6063": "Al 6063, Oct 6"}
LOT = {"nab": "k7m2q9", "al4047": "c3k0n5", "al6063": "4yghtr"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.linewidth": 0.6,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "savefig.dpi": 300, "figure.dpi": 100,
})


def git_image(path: str) -> Image.Image:
    blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{SEM_REF}:{SEM_DIR}/{path}"],
                          check=True, capture_output=True).stdout
    return Image.open(io.BytesIO(blob)).convert("L")


def scalebar(ax, img_w_px: int, img_h_px: int, um_per_px: float, length_um: float) -> None:
    L = length_um / um_per_px
    pad = 0.05 * img_w_px
    y = img_h_px - pad
    ax.add_patch(Rectangle((pad - 0.02 * img_w_px, y - 0.085 * img_h_px), L + 0.04 * img_w_px, 0.11 * img_h_px,
                           color="black", alpha=0.55, lw=0))
    ax.add_patch(Rectangle((pad, y - 0.012 * img_h_px), L, 0.018 * img_h_px, color="white", lw=0))
    lab = f"{length_um:g} µm"
    ax.text(pad + L / 2, y - 0.03 * img_h_px, lab, color="white", ha="center", va="bottom", fontsize=7.5,
            fontweight="bold")


def fig_sem() -> None:
    """2 x 3: low-magnification field (same 1.38 mm width for all three) and a close-up, per lot."""
    panels = [
        # key, field file, field um/px, field crop box, close-up file, close-up um/px, crop, bar (field, close)
        ("nab", "nab-c63000-k7m2q9/sem_200x.png", 1.150, (300, 0, 1500, 1200),
         "nab-c63000-k7m2q9/sem_2548x_particle.png", 0.0531, (0, 0, 1700, 1700), 500, 20),
        ("al4047", "al-lots-issue-157/c3k0n5/sem-1.png", 3030 / 3072, (836, 324, 2236, 1724),
         "al-lots-issue-157/c3k0n5/sem-3.png", 414 / 3072, (376, 0, 2424, 2048), 500, 50),
        ("al6063", "al-lots-issue-157/4yghtr/sem-1.png", 3020 / 3072, (836, 324, 2236, 1724),
         "al-lots-issue-157/4yghtr/sem-4.png", 567 / 3072, (320, 0, 2368, 2048), 500, 100),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(7.2, 5.05), gridspec_kw={"hspace": 0.16, "wspace": 0.04})
    for j, (key, ff, fpx, fbox, cf, cpx, cbox, fbar, cbar) in enumerate(panels):
        for i, (fn, px, box, bar) in enumerate([(ff, fpx, fbox, fbar), (cf, cpx, cbox, cbar)]):
            im = git_image(fn).crop(box)
            w, h = im.size
            ax = axes[i, j]
            ax.imshow(np.asarray(im), cmap="gray", vmin=0, vmax=255, interpolation="lanczos")
            ax.set_xticks([])
            ax.set_yticks([])
            for s in ax.spines.values():
                s.set_visible(False)
            scalebar(ax, w, h, px, bar)
            if i == 0:
                ax.set_title(f"{LABEL[key]}\nlot {LOT[key]}", fontsize=8.5, color=INK, pad=4)
                ax.add_patch(Rectangle((0, 0), w * 0.07, h * 0.07, color=C[key], lw=0))
    fig.text(0.5, 0.03,
             "MEASUREMENT. SEM (secondary electrons, 5 kV, BYU Apreo, Oct 26–28, 2026). Top: the same 1.38 mm field "
             "width for all three lots.\nBottom: close-ups, each at its own scale. The colored corner is each lot's "
             "color in the plots that follow.",
             ha="center", fontsize=6.8, color=INK2)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.09)
    fig.savefig(FIG / "fig1_sem.png")
    plt.close(fig)


def particles() -> pd.DataFrame:
    d = pd.read_csv(PARTICLES)
    return d[d.included == True].copy()  # noqa: E712


def cum_mass(x: np.ndarray, w: np.ndarray, grid: np.ndarray) -> np.ndarray:
    m = w * x ** 3
    return np.array([m[x < g].sum() for g in grid]) / m.sum() * 100


def fig_psd() -> None:
    d = particles()
    lots = pd.DataFrame(SUMMARY["lots"]).set_index("lot")
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={"width_ratios": [1.35, 1], "wspace": 0.42})
    grid = np.logspace(np.log10(8), np.log10(400), 300)
    a.axvspan(15, 63, color="#f2f2f2", lw=0, zorder=0)
    a.text(31, 96, "15–63 µm", ha="center", va="top", fontsize=7.5, color=INK2)
    ends = {}
    for key in ("nab", "al6063", "al4047"):
        g = d[d.lot == LOT[key]]
        y = cum_mass(g.ecd_um.to_numpy(), g.weight.to_numpy(), grid)
        a.plot(grid, y, color=C[key], lw=1.6, solid_capstyle="round")
        ends[key] = y
    a.set_xscale("log")
    a.set_xlim(8, 400)
    a.set_ylim(0, 100)
    a.set_xticks([10, 15, 20, 45, 63, 100, 150, 250, 400])
    a.set_xticklabels(["10", "15", "20", "45", "63", "100", "150", "250", "400"])
    a.set_xlabel("Particle size, equivalent circle diameter (µm)")
    a.set_ylabel("Mass finer than size (% of powder)")
    a.grid(True, color=GRID, lw=0.5)
    a.set_axisbelow(True)
    from matplotlib.lines import Line2D
    a.legend(handles=[Line2D([], [], color=C[k], lw=1.6, label=LABEL[k]) for k in ("nab", "al4047", "al6063")],
             loc="upper left", bbox_to_anchor=(0.0, 0.86), fontsize=7, frameon=False)
    a.set_title("A. Cumulative size distribution by mass", fontsize=8.5, loc="left", color=INK)

    order = ["k7m2q9", "4yghtr", "abc57t", "c3k0n5", "09pol5", "9fxeqt", "by02uy", "lo7ty1"]
    names = {"k7m2q9": "NAB k7m2q9", "4yghtr": "6063 4yghtr", "c3k0n5": "4047 c3k0n5", "abc57t": "Al abc57t*",
             "9fxeqt": "Al 9fxeqt*", "09pol5": "Al 09pol5*", "by02uy": "Al by02uy*", "lo7ty1": "Al lo7ty1*"}
    colors = {"k7m2q9": C["nab"], "4yghtr": C["al6063"], "c3k0n5": C["al4047"]}
    ys = np.arange(len(order))[::-1]
    for y, lot in zip(ys, order):
        r = lots.loc[lot]
        v = r.mass_pct_15_63
        ci = r.mass_pct_15_63_ci_fields if "-" in str(r.mass_pct_15_63_ci_fields) else r.mass_pct_15_63_ci_particles
        lo, hi = (float(t) for t in str(ci).split("-"))
        col = colors.get(lot, "#b4b4b4")
        b.barh(y, v, height=0.62, color=col, lw=0)
        b.plot([lo, hi], [y, y], color=INK, lw=0.8)
        b.text(max(hi, v) + 1.0, y, f"{v:.1f}", va="center", fontsize=7.5, color=INK)
    # NAB sieve value on the same basis (share of powder below 250 um that is below 63 um)
    sv = SUMMARY["nab_sieve"]["lt63_pct_of_lt250_powder"]
    b.plot([sv], [ys[0]], marker="D", ms=6, color="white", mec=INK, mew=1.0, zorder=5)
    b.text(sv, ys[0] + 0.62, f"◇ sieve: {sv:.1f} %", ha="center", va="center", fontsize=6.8, color=INK)
    b.set_ylim(-0.6, ys[0] + 1.0)
    b.set_yticks(ys)
    b.set_yticklabels([names[o] for o in order], fontsize=7.5)
    b.set_xlim(0, 60)
    b.set_xlabel("15–63 µm (% of powder mass, SEM)")
    b.grid(True, axis="x", color=GRID, lw=0.5)
    b.set_axisbelow(True)
    b.set_title("B. Share in 15–63 µm, by lot", fontsize=8.5, loc="left", color=INK)
    fig.text(0.01, 0.005,
             "MEASUREMENT. SEM particle counts (PR 226 pipeline, edge-corrected); mass taken as diameter cubed. Each value is "
             "a share of that lot's\ncollected powder, not of the charge. Whiskers: 95 % field bootstrap (particle "
             "bootstrap for lo7ty1, one field). * Run not recorded.\nDiamond: the NAB sieve result (Oct 27 + 28 pooled) "
             "as a share of the powder below 250 µm; on that basis SEM gives 33 %.",
             fontsize=6.6, color=INK2, va="bottom")
    fig.subplots_adjust(left=0.08, right=0.98, top=0.9, bottom=0.31)
    fig.savefig(FIG / "fig2_psd.png")
    plt.close(fig)


def fig_shape() -> None:
    d = particles()
    fig, a = plt.subplots(figsize=(3.5, 2.7))
    handles = []
    from matplotlib.lines import Line2D
    for key in ("nab", "al4047", "al6063"):
        g = d[(d.lot == LOT[key]) & (d.ecd_um >= 32) & (d.ecd_um < 250)]
        r = np.sort(g.ellipse_ratio.to_numpy())
        y = np.arange(1, len(r) + 1) / len(r) * 100
        a.plot(r, 100 - y, color=C[key], lw=1.6)
        share = (g.ellipse_ratio >= 0.9).mean() * 100
        handles.append(Line2D([], [], color=C[key], lw=1.6,
                              label=f"{LABEL[key].split(',')[0]}: {share:.0f} % at b/l ≥ 0.9"))
    a.axvline(0.9, color=INK2, lw=0.8, ls="--")
    a.set_xlim(0.6, 1.0)
    a.set_ylim(0, 100)
    a.set_xticks([0.6, 0.7, 0.8, 0.9, 1.0])
    a.set_xlabel("Aspect ratio b/l (minor / major axis)")
    a.set_ylabel("Particles at or above (%)")
    a.grid(True, color=GRID, lw=0.5)
    a.set_axisbelow(True)
    a.legend(handles=handles, loc="lower left", fontsize=6.6, frameon=False)
    a.set_title("Roundness, particles 32–250 µm", fontsize=8.5, loc="left")
    fig.text(0.01, 0.005, "MEASUREMENT. SEM, ellipse fit (feedstock-mechanisms/).", fontsize=6.6,
             color=INK2, va="bottom")
    fig.subplots_adjust(left=0.16, right=0.95, top=0.9, bottom=0.22)
    fig.savefig(FIG / "fig3_shape.png")
    plt.close(fig)


def fig_sieve() -> None:
    s = {"<63 µm": 187.973, "63–250 µm": 827.063, ">250 µm": 181.903, "skull and unatomized": 732.034,
         "unaccounted": 9.337}
    tot = sum(s.values())
    fig, a = plt.subplots(figsize=(7.2, 1.45))
    left = 0
    cols = ["#257de0", "#84b9f3", "#b6d5f8", "#cfcfcf", "#ffffff"]
    for (k, v), col in zip(s.items(), cols):
        a.barh(0, v, left=left, color=col, edgecolor="white", lw=1.5, height=0.55)
        pct = v / tot * 100
        if k == "unaccounted":
            pass
        elif pct < 12:
            a.text(left if left == 0 else left + v / 2, 0.33, f"{k}: {v:,.0f} g ({pct:.0f} %)",
                   ha="left" if left == 0 else "center", va="bottom", fontsize=6.8, color=INK)
        else:
            a.text(left + v / 2, 0, f"{k}: {v:,.0f} g ({pct:.0f} %)", ha="center", va="center", fontsize=6.8,
                   color=INK)
        left += v
    a.set_xlim(0, tot)
    a.set_ylim(-0.32, 0.62)
    a.set_yticks([])
    a.set_xticks([0, 500, 1000, 1500, tot])
    a.set_xticklabels(["0", "500", "1,000", "1,500", f"{tot:,.0f} g charged"], fontsize=7)
    a.spines["left"].set_visible(False)
    a.set_title("NAB, Oct 27 + 28 pooled: where the 1,938 g charge went", fontsize=8.2, loc="left")
    fig.text(0.01, 0.01, "MEASUREMENT. Sieve weights, Oct 29 (issue 219); 9 g unaccounted. Oct 28 failed and made "
             "almost no powder;\nfrom the lab's estimated split, Oct 27 alone put about 17 % of its charge below 63 µm (calculation).",
             fontsize=6.4, color=INK2, va="bottom")
    fig.subplots_adjust(left=0.015, right=0.93, top=0.84, bottom=0.36)
    fig.savefig(FIG / "fig4_nab_sieve.png")
    plt.close(fig)


def fig_yield() -> None:
    sc = pd.DataFrame(SUMMARY["yield_scenarios"]).set_index("estimate")
    loop = pd.read_csv(HERE.parent / "data" / "recycle_loop.csv").set_index("estimate")
    ests = ["low", "mid", "tuned", "high"]
    fig, a = plt.subplots(figsize=(3.6, 2.75))
    xs = np.arange(len(ests))
    w = 0.36
    for j, (col, lab, c) in enumerate([("one_pass_kg_from_5kg", "one pass", ROUTE_RAMP[0]),
                                       ("pellets_kg_from_5kg", "re-charging the off-size (pellets)", ROUTE_RAMP[3])]):
        for i, est in enumerate(ests):
            v = loop.loc[est, col]
            a.bar(i + (j - 0.5) * (w + 0.02), v, width=w, color=c, lw=0, label=lab if i == 0 else None)
            a.text(i + (j - 0.5) * (w + 0.02), v + 0.05, f"{v:.1f}", ha="center", va="bottom", fontsize=6.4, color=INK)
    a.axhline(3.0, color=INK, lw=0.9, ls="--")
    a.text(1.5, 3.05, "requested: 3 kg", ha="center", va="bottom", fontsize=7.0, color=INK)
    a.set_xticks(xs)
    a.set_xticklabels([f"{'tuned setup' if e == 'tuned' else e}\n{int(sc.loc[e, 'yield_15_63_pct_of_bar_charged'])} % per pass"
                       for e in ests], fontsize=6.8)
    a.set_ylim(0, 4.0)
    a.set_ylabel("15–63 µm powder from 5 kg of bar (kg)", fontsize=7.5)
    a.grid(True, axis="y", color=GRID, lw=0.5)
    a.set_axisbelow(True)
    a.legend(frameon=False, fontsize=6.6, loc="upper left", ncol=1)
    a.set_title("Expected 15–63 µm powder from 5 kg", fontsize=8.5, loc="left")
    fig.text(0.01, 0.005, "ESTIMATE (README §3, scripts/recycle.py); 2 % saw loss; 300 g runs.",
             fontsize=6.4, color=INK2, va="bottom")
    fig.subplots_adjust(left=0.15, right=0.97, top=0.9, bottom=0.2)
    fig.savefig(FIG / "fig5_yield.png")
    plt.close(fig)


def fig_rodfit() -> None:
    bore, rod = 57.0, 12.6
    fig, axes = plt.subplots(1, 2, figsize=(3.6, 2.3))
    for ax, d, title, ok in [(axes[0], 25.4, "1-inch bar (25.4 mm)", False), (axes[1], 19.05, "3/4-inch bar (19.05 mm)", True)]:
        ax.add_patch(Circle((0, 0), bore / 2 + 6, color="#d9d9d9", lw=0))  # graphite wall
        ax.add_patch(Circle((0, 0), bore / 2, color="white", lw=0))
        ax.add_patch(Circle((0, 0), rod / 2, color="#7f7f7f", lw=0))
        cx = rod / 2 + d / 2 + (0.0 if not ok else 1.0)
        col = "#ec4647" if not ok else "#257de0"
        ax.add_patch(Circle((cx, 0), d / 2, facecolor=col, alpha=0.35, edgecolor=col, lw=1.2))
        if not ok:
            # where it overlaps the wall
            ax.annotate("hits the wall", (bore / 2, 0), (bore / 2 - 2, -bore / 2 - 4), fontsize=6.6, color=INK,
                        ha="center", arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
        ax.set_xlim(-bore / 2 - 8, bore / 2 + 8)
        ax.set_ylim(-bore / 2 - 9, bore / 2 + 8)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title + ("\nfits" if ok else "\ndoesn't fit"), fontsize=7.6, color=INK)
        ax.text(0, rod / 2 + 2.5, "rod", ha="center", fontsize=6.2, color=INK2)
    fig.text(0.5, 0.01, "Top view, to scale. The Ø57 mm bore and Ø12.6 mm rod are scaled\nfrom a drawing, "
             "not measured. The SOP limit is 20 mm across.", ha="center", fontsize=6.0, color=INK2, va="bottom")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.84, bottom=0.17, wspace=0.05)
    fig.savefig(FIG / "fig6_rod_fit.png")
    plt.close(fig)


# Recycle loop (scripts/recycle.py). Routes are ordered by how much off-size they put back, so they take an ordinal
# blue ramp (validated --ordinal, light mode); oxygen streams take categorical slots 1-5 in fixed order (validated
# adjacent pairs; contrast WARN relieved by direct labels and the CSV tables).
ROUTE_RAMP = ["#84b9f3", "#519ced", "#1b64be", "#0e3d7e"]
STREAM_C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]


def fig_recycle_loop() -> None:
    t = pd.read_csv(HERE.parent / "data" / "recycle_loop.csv").set_index("estimate")
    ests = ["low", "mid", "tuned", "high"]
    routes = [("one_pass", "One pass"), ("solid", "Re-charge skull and shot"),
              ("foil", "+ oversize in foil packets"), ("pellets", "+ oversize pressed into pellets"),
              ("pellets_tail", "pellets, then charges of revert alone (untested)")]
    fig, a = plt.subplots(figsize=(6.6, 2.9))
    w = 0.155
    for j, (key, lab) in enumerate(routes):
        xs = np.arange(len(ests)) + (j - 2) * (w + 0.01)
        vals = [t.loc[e, f"{key}_kg_from_5kg"] for e in ests]
        if key == "pellets_tail":  # same route, untested last charges: outlined and hatched
            a.bar(xs, vals, width=w, facecolor="white", edgecolor=ROUTE_RAMP[3], lw=0.8, hatch="////",
                  label=lab)
        else:
            a.bar(xs, vals, width=w, color=ROUTE_RAMP[j], lw=0, label=lab)
        if key in ("one_pass", "pellets", "pellets_tail"):
            for x, v in zip(xs, vals):
                a.text(x, v + 0.05, f"{v:.1f}", ha="center", va="bottom", fontsize=6.0, color=INK)
    a.axhline(3.0, color=INK, lw=0.9, ls="--")
    a.text(1.5, 3.04, "requested: 3 kg", ha="center", va="bottom", fontsize=7, color=INK)
    names = {"low": "low", "mid": "mid", "tuned": "tuned setup", "high": "high"}
    a.set_xticks(np.arange(len(ests)))
    a.set_xticklabels([f"{names[e]}\n{100 * t.loc[e, 'y_15_63']:.0f} % per pass" for e in ests], fontsize=7.5)
    a.set_ylabel("15–63 µm powder from 5 kg (kg)")
    a.set_ylim(0, 4.6)
    a.set_yticks([0, 1, 2, 3, 4])
    a.grid(True, axis="y", color=GRID, lw=0.5)
    a.set_axisbelow(True)
    a.legend(frameon=False, fontsize=6.6, loc="upper left", ncol=3, handlelength=1.2, columnspacing=1.0,
             bbox_to_anchor=(0.0, 1.03))
    a.set_title("Re-charging the off-size: 15–63 µm powder from 5 kg of bar", fontsize=8.5, loc="left")
    fig.text(0.01, 0.005, "ESTIMATE (scripts/recycle.py): central oxygen case, 300 g runs, 2 % saw loss; "
             "loose revert at most half of each charge, on bar or skull pieces.",
             fontsize=6.0, color=INK2, va="bottom")
    fig.subplots_adjust(left=0.08, right=0.99, top=0.9, bottom=0.19)
    fig.savefig(FIG / "fig7_recycle_loop.png")
    plt.close(fig)


def fig_oxygen_passes() -> None:
    o = pd.read_csv(HERE.parent / "data" / "oxygen_per_pass.csv")
    passes = [c for c in o.columns if c.startswith("pass_")]
    n = np.arange(1, len(passes) + 1)
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.25), sharey=True)
    top = 1800
    # A: every stream at 100 % of the charge, central case
    a = axes[0]
    streams = ["63-250 um oversize", ">250 um shot", "dry chips", "skull (dross cap cut off)", "<15 um fines"]
    labels = ["63–250 µm oversize", ">250 µm shot", "dry chips", "skull", "<15 µm fines"]
    for i, (st, lab) in enumerate(zip(streams, labels)):
        r = o[(o.case == "central") & (o.stream == st) & (o.share_of_charge == 1.0)].iloc[0]
        a.plot(n, [r[c] for c in passes], color=STREAM_C[i], lw=1.6, marker="o", ms=3.2, label=lab)
    a.set_title("A. Each stream re-charged as the whole charge\n(central case)", fontsize=8, loc="left")
    a.legend(frameon=False, fontsize=6.4, loc="upper left", bbox_to_anchor=(-0.02, -0.18), ncol=3,
             handlelength=1.4, columnspacing=0.9)
    # B: oversize by oxygen case
    b = axes[1]
    cases = [("optimistic", "optimistic: 3 nm film, φ 0.25, O₂ 20 ppm"), ("central", "central: 4 nm, φ 0.5, O₂ 50 ppm"),
             ("conservative", "all oxide carried: φ 1"),
             ("pessimistic", "pessimistic: 5 nm, φ 1, O₂ 240 ppm with a leak, undried")]
    for j, (cs, lab) in enumerate(cases):
        r = o[(o.case == cs) & (o.stream == "63-250 um oversize") & (o.share_of_charge == 1.0)].iloc[0]
        ys = np.array([r[c] for c in passes], dtype=float)
        shown = np.where(ys <= top, ys, np.nan)
        b.plot(n, shown, color=ROUTE_RAMP[j], lw=1.6, marker="o", ms=3.2, label=lab)
        if (ys > top).any():
            k = int(np.argmax(ys > top))
            b.text(k + 0.12, ys[k - 1], f"melt {k + 1}: {ys[k]:,.0f} ppm,\noff scale", fontsize=6.2, color=INK,
                   va="center", ha="left")
    b.set_title("B. 63–250 µm oversize as the whole charge,\nby oxygen case", fontsize=8, loc="left")
    b.legend(frameon=False, fontsize=6.4, loc="upper left", bbox_to_anchor=(-0.02, -0.18), ncol=1,
             handlelength=1.4, labelspacing=0.25)
    for ax in axes:
        ax.set_xticks(n)
        ax.set_xlabel("melt (1 = fresh bar)", fontsize=7.5)
        ax.grid(True, axis="y", color=GRID, lw=0.5)
        ax.set_axisbelow(True)
        ax.set_ylim(0, top)
        for v in (500, 1000):
            ax.axhline(v, color=INK2, lw=0.7, ls=":")
    for v, lab in ((500, "500 ppm"), (1000, "1,000 ppm")):
        b.text(1.01, v, lab, transform=b.get_yaxis_transform(), fontsize=6.4, color=INK2, va="center", ha="left")
    axes[0].set_ylabel("O in the 15–63 µm powder (ppm)")
    fig.text(0.01, 0.005, "SIMULATION (scripts/recycle.py): film + in-flight + carried oxide; no lot's O measured.\n"
             "Dotted: 500 ppm, virgin AlSi10Mg; 1,000 ppm, SAE AMS7018 limit (20–63 µm). φ: share of the charged "
             "oxide that reaches the powder.", fontsize=6.2, color=INK2, va="bottom", linespacing=1.3)
    fig.subplots_adjust(left=0.09, right=0.91, top=0.87, bottom=0.37, wspace=0.08)
    fig.savefig(FIG / "fig8_oxygen_per_pass.png")
    plt.close(fig)

def main() -> None:
    fig_sem()
    fig_psd()
    fig_shape()
    fig_sieve()
    fig_yield()
    fig_rodfit()
    fig_recycle_loop()
    fig_oxygen_passes()
    for p in sorted(FIG.glob("*.png")):
        print(p.name, Image.open(p).size)


if __name__ == "__main__":
    main()
