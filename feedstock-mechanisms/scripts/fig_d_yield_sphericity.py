#!/usr/bin/env python3
"""Figure D: yield, shape and size of the lab's powders, made without a parameter study, against
published ultrasonic (UA) and gas-atomized (GA) powders.

D1 MEASURED (run table, PR 286) and LITERATURE: yield, grouped by how each source defines it.
D2 MEASURED (SEM, this folder's segmentation) and LITERATURE: share of particles with aspect ratio
   b/l >= 0.9, and mean eccentricity.
D3 MEASURED and LITERATURE: D10-D50-D90 against a typical LPBF cut.
Literature values come from Edison's review in ../edison/literature_high_yield_sphericity.md.

    python fig_d_yield_sphericity.py   # figures/fig_d_yield_sphericity.png, data/fig_d_shape_by_lot.csv
"""

from __future__ import annotations

import json
import textwrap

import numpy as np
import pandas as pd

from common import C_4047, C_6063, C_NAB, C_OTHER, DATA, INK, INK2, LABELED_LOTS, LIT, counted, particles, plt, save, style, wilson

W, H = 12.0, 10.9
MAIN = [("k7m2q9", "NAB k7m2q9", C_NAB), ("c3k0n5", "4047 c3k0n5", C_4047), ("4yghtr", "6063 4yghtr", C_6063)]
GRAY = [("abc57t", "Al abc57t"), ("9fxeqt", "Al 9fxeqt"), ("09pol5", "Al 09pol5†"), ("by02uy", "Al by02uy†"), ("lo7ty1", "Al lo7ty1†")]
NAB_VOL = (45.8, 103.7, 208.5)  # PR 226 results/summary.md, volume-weighted


def box(x, top, w, h):
    return [x / W, 1 - (top + h) / H, w / W, h / H]


def rows_axis(ax, labels, fontsize=6.6):
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=fontsize)
    ax.set_ylim(len(labels) - 0.5, -0.6)
    ax.grid(axis="y", visible=False)


def lit_marker(ax, x, y, kind, size=7):
    ax.plot([x], [y], "o" if kind == "UA" else "s", mfc="white", mec=LIT, mew=1.3, ms=size, zorder=3)


def panel_yield(ax):
    pooled = 1938.307  # g, Oct 27 + Oct 28 charges (runs.csv)
    sieve = {"<63": 187.973, "64-250": 827.063}
    oct27 = 1079.886
    frac_fine = sieve["<63"] / (sieve["<63"] + sieve["64-250"])
    R = []  # (label, kind, values, bound, note)
    R.append(("TOTAL POWDER / CHARGE", "head", None, None, None))
    R.append(("NAB k7m2q9, Oct 27: <250 µm", "ours", [91.2], 94.0, "weighed after sieving"))
    R.append(("CuAl9.5Fe, UA rePOWDER (Müller 2023)", "UA", [77.0], None, None))
    R.append(("AlSi9Cu3, GA (Stella 2026)", "GA", [94.3], None, None))
    R.append(("SIZE CUT / CHARGE", "head", None, None, None))
    R.append(("NAB k7m2q9: 64–250 µm", "ours", [91.2 * (1 - frac_fine)], 100 * sieve["64-250"] / oct27, None))
    R.append(("NAB k7m2q9: <63 µm", "ours", [91.2 * frac_fine], 100 * sieve["<63"] / oct27, None))
    R.append(("316L, UA: <53 µm (Bashmakova 2026)", "UA", [47.0, 63.0], None, "range of 4 settings"))
    R.append(("AlSi9Cu3, GA: 25–63 µm (Stella 2026)", "GA", [48.4], None, None))
    R.append(("SHARE OF THE POWDER IN A CUT", "head", None, None, None))
    R.append(("NAB k7m2q9: <63 µm of <250 µm", "ours", [100 * frac_fine], None, None))
    R.append(("AlSi12, UA: <63 µm (Yankin 2025)", "UA", [75.0], None, None))
    R.append(("AlSi10Mg, UA, 2 vendors: <100 µm (Medapati 2026)", "UA", [51.2, 84.4], None, None))
    R.append(("AlSi10Mg, GA: 25–63 µm (Stella 2026)", "GA", [56.4], None, None))
    R.append(("THIS LAB'S OTHER RUNS", "head", None, None, None))
    R.append(("NAB Nov 10, 834try", "est", [75.0], None, "~75 %, operator estimate"))
    R.append(("NAB Oct 28", "est", [3.0], None, "~3 %, operator estimate"))
    R.append(("NAB Nov 13", "gap", None, None, "barely any powder; O₂ sensor read 352–1000 ppm"))
    R.append(("NAB Nov 5, n05oun", "gap", None, None, "not weighed (generator tripped)"))
    R.append(("Al, 5 runs, Oct 2–22", "gap", None, None, "none weighed: 'little powder' to 'below target'"))
    labels = []
    for i, (lab, kind, vals, bound, note) in enumerate(R):
        labels.append(lab)
        if kind == "head":
            continue
        if kind == "ours":
            if bound:
                ax.plot([vals[0], bound], [i, i], color=C_NAB, lw=1.4)
                ax.plot([bound], [i], "|", color=C_NAB, ms=7, mew=1.4)
            ax.plot(vals, [i] * len(vals), "o", color=C_NAB, ms=7, zorder=3)
            ax.text(vals[0], i - 0.42, f"{vals[0]:.0f} %" + (f" (≤{bound:.0f})" if bound else ""), fontsize=6.0, ha="center", color=INK)
        elif kind in ("UA", "GA"):
            if len(vals) == 2:
                ax.plot(vals, [i, i], color=LIT, lw=1.0, ls=":")
            for v in vals:
                lit_marker(ax, v, i, kind)
        elif kind == "est":
            ax.plot(vals, [i], "o", color=C_NAB, alpha=0.4, ms=7)
            ax.text(vals[0] + 3, i, note, fontsize=6.0, va="center", color=INK2)
        else:
            ax.text(1, i, note, fontsize=6.0, va="center", color=INK2, style="italic")
    rows_axis(ax, labels)
    for t, (lab, kind, *_r) in zip(ax.get_yticklabels(), R):
        if kind == "head":
            t.set_fontweight("bold")
            t.set_color(INK)
    ax.set_xlim(0, 100)
    ax.set_xlabel("yield (% by mass)")
    ax.plot([], [], "o", color=C_NAB, ms=6, label="this lab, weighed (MEASURED)")
    ax.plot([], [], "o", color=C_NAB, alpha=0.4, ms=6, label="this lab, operator estimate")
    ax.plot([], [], "o", mfc="white", mec=LIT, mew=1.3, ms=6, label="LITERATURE, ultrasonic")
    ax.plot([], [], "s", mfc="white", mec=LIT, mew=1.3, ms=6, label="LITERATURE, gas atomized")
    ax.legend(loc="upper left", fontsize=6.2)
    ax.set_title("D1. Yield: the first NAB run put 91 % of its charge below\n250 µm, but only ~17 % below 63 µm", loc="left")


def shape_table() -> pd.DataFrame:
    df = counted(particles())
    df = df[df["shape_ok"].astype(bool)]
    out = []
    for lot, lab, col in MAIN + [(l, lab, C_OTHER) for l, lab in GRAY]:
        cut = 45.0 if lot in LABELED_LOTS else 32.0
        g = df[(df["lot"] == lot) & (df["ecd_um"] >= cut) & (df["ecd_um"] < 250)]
        w = g["weight"].fillna(1.0).to_numpy()
        er = g["ellipse_ratio"].clip(upper=1.0).to_numpy()
        k = int((er >= 0.9).sum())
        lo, hi = wilson(k, len(er))
        out.append(dict(lot=lot, label=lab, color=col, size_cut_um=cut, n=len(er),
                        share_ge_0p9=float(np.average(er >= 0.9, weights=w)), share_lo=lo, share_hi=hi,
                        share_ge_0p9_volume=float(np.average(er >= 0.9, weights=w * g["ecd_um"].to_numpy() ** 3)),
                        mean_b_l=float(np.average(er, weights=w)), mean_eccentricity=float(np.average(np.sqrt(1 - er ** 2), weights=w))))
    return pd.DataFrame(out)


def panel_shape(ax_s, ax_e, tab):
    lit = [("CuAl9.5Fe, UA rePOWDER (Müller 2023)", "UA", 82.0, None), ("CuAl9.5Fe, GA (Müller 2023)", "GA", 43.0, None),
           ("AlSi10Mg, UA vendor 1 (Medapati 2026)", "UA", None, 0.37), ("AlSi10Mg, UA vendor 2 (Medapati 2026)", "UA", None, 0.35),
           ("AlSi10Mg, GA (Medapati 2026)", "GA", None, 0.53)]
    labels = [f"{r.label} (n = {r.n:,})" for r in tab.itertuples()] + [l[0] for l in lit]
    for i, r in enumerate(tab.itertuples()):
        ax_s.plot([100 * r.share_lo, 100 * r.share_hi], [i, i], color=r.color, lw=1.4)
        ax_s.plot([100 * r.share_ge_0p9], [i], "o", color=r.color, ms=7, zorder=3)
        ax_s.plot([100 * r.share_ge_0p9_volume], [i], "|", color=r.color, ms=9, mew=2.0, zorder=3)
        ax_e.plot([r.mean_eccentricity], [i], "o", color=r.color, ms=7, zorder=3)
    n0 = len(tab)
    for j, (lab, kind, share, ecc) in enumerate(lit):
        if share is not None:
            lit_marker(ax_s, share, n0 + j, kind)
        else:
            ax_s.text(2, n0 + j, "not reported", fontsize=5.8, va="center", color=INK2, style="italic")
        if ecc is not None:
            lit_marker(ax_e, ecc, n0 + j, kind)
        else:
            ax_e.text(0.205, n0 + j, "not reported", fontsize=5.8, va="center", color=INK2, style="italic")
    for ax in (ax_s, ax_e):
        rows_axis(ax, labels, fontsize=6.4)
        ax.axhline(n0 - 0.5, color=INK2, lw=0.6)
    ax_e.tick_params(labelleft=False)
    ax_s.set_xlim(0, 100)
    ax_s.set_xticks([0, 25, 50, 75])
    ax_e.set_xlim(0.2, 0.6)
    ax_e.set_xticks([0.3, 0.4, 0.5])
    ax_s.set_xlabel("b/l ≥ 0.9\n(% of particles)")
    ax_e.set_xlabel("mean eccentricity\n(lower = rounder)")
    ax_s.set_title("D2. Shape: as round as published UA powder,\nrounder than GA (different instruments)", loc="left")
    ax_s.plot([], [], "o", color=INK2, ms=6, label="number (95 % CI)")
    ax_s.plot([], [], "|", color=INK2, ms=8, mew=2, label="volume-weighted")
    ax_s.legend(loc="lower right", fontsize=6.0)


def panel_size(ax):
    ours = [("NAB k7m2q9", C_NAB, NAB_VOL)]
    for lot, lab, col in MAIN[1:]:
        s = json.load(open(DATA / "al-lots-psd" / lot / "summary.json"))["size"]["volume"]
        ours.append((lab, col, tuple(s[k]["value"] for k in ("D10", "D50", "D90"))))
    for lot, lab in GRAY:
        s = json.load(open(DATA / "al-lots-psd" / lot / "summary.json"))["size"]["volume"]
        ours.append((lab, C_OTHER, tuple(s[k]["value"] for k in ("D10", "D50", "D90"))))
    lit = [("CuAl9.5Fe, UA rePOWDER (Müller 2023)", "UA", (45, 96, 179)), ("Al-10Cu, UA rePOWDER (Ukabhai 2025)", "UA", (36, 65, 78)),
           ("AlSi10Mg, UA vendor 1 (Medapati 2026)", "UA", (35.2, 52.3, 189.8)), ("AlSi10Mg, UA vendor 2 (Medapati 2026)", "UA", (36.2, 48.7, 60.6)),
           ("316L, UA (Bashmakova 2026)", "UA", (14, 32, 49)), ("CuAl9.5Fe, GA (Müller 2023)", "GA", (63, 91, 133)),
           ("AlSi10Mg, GA as atomized (Stella 2026)", "GA", (18.4, 45.0, 115)), ("AlSi10Mg, GA (Medapati 2026)", "GA", (25.2, 44.1, 63.3)),
           ("C95800 NAB, GA (Huang 2026)", "GA", (25.9, 38.9, 58.0))]
    ax.axvspan(15, 63, color="#d9d9d9", alpha=0.5, lw=0)
    ax.text(16, -0.95, "typical LPBF cut, 15–63 µm", fontsize=6.4, color=INK, va="bottom")
    labels = []
    for i, (lab, col, (d10, d50, d90)) in enumerate(ours):
        ax.plot([d10, d90], [i, i], color=col, lw=5, solid_capstyle="butt")
        ax.plot([d50], [i], "|", color="white", ms=7, mew=2)
        labels.append(lab + " (SEM, volume)")
    n0 = len(ours)
    for j, (lab, kind, (d10, d50, d90)) in enumerate(lit):
        y = n0 + j
        ax.plot([d10, d90], [y, y], color=LIT, lw=1.0)
        lit_marker(ax, d50, y, kind, size=6)
        labels.append(lab)
    rows_axis(ax, labels, fontsize=6.3)
    ax.set_ylim(len(labels) - 0.5, -1.2)
    ax.axhline(n0 - 0.5, color=INK2, lw=0.6)
    ax.set_xscale("log")
    ax.set_xlim(10, 300)
    ax.set_xticks([10, 15, 20, 45, 63, 100, 200, 300])
    ax.set_xticklabels(["10", "15", "20", "45", "63", "100", "200", "300"])
    ax.minorticks_off()
    ax.set_xlabel("particle diameter (µm): D10 to D90, with D50 marked")
    ax.set_title("D3. Size: this lab's powders are coarse for LPBF, like the published rePOWDER CuAl9.5Fe", loc="left")
    ax.text(1.0, 0.02, textwrap.fill("† burned-in labels in these fields; shape statistics use particles ≥ 45 µm. This lab's sizes are "
                                     "volume-weighted equivalent-circle diameters from SEM projections; published sizes come from laser "
                                     "diffraction or dynamic image analysis.", 70),
            transform=ax.transAxes, fontsize=6.0, color=INK2, ha="right", va="bottom")


def main():
    style()
    tab = shape_table()
    tab.drop(columns=["color"]).round(4).to_csv(DATA / "fig_d_shape_by_lot.csv", index=False)
    fig = plt.figure(figsize=(W, H))
    fig.text(0.55 / W, 1 - 0.15 / H, "D. Yield and shape from runs without a parameter study, against published ultrasonic (UA) and gas-atomized (GA) powder",
             fontsize=11.5, fontweight="bold", ha="left", va="top")
    panel_yield(fig.add_axes(box(2.75, 0.95, 3.0, 5.0)))
    panel_shape(fig.add_axes(box(8.25, 0.95, 1.7, 5.0)), fig.add_axes(box(10.2, 0.95, 1.55, 5.0)), tab)
    panel_size(fig.add_axes(box(2.75, 6.75, 9.0, 3.3)))
    fig.text(0.55 / W, 1 - 10.55 / H, textwrap.fill(
        "Yield: runs.csv on PR 286. Oct 27 and Oct 28 were sieved together (1,938.3 g charged); the Oct 27 shares split the pooled "
        "weights by estimate, and the bound in brackets assumes every gram in the cut came from Oct 27. Shape: this folder's segmentation "
        "of the lab's SEM (PR 226 pipeline), particles 32–250 µm, b/l = minor over major axis of the fitted ellipse; Müller measured b/l by "
        "dynamic image analysis and Medapati eccentricity from SEM in ImageJ, so treat the comparison as a ranking, not a match. "
        "Literature: Müller 2023, doi:10.1088/1757-899X/1296/1/012036; Medapati 2026, doi:10.2351/7.0001913; Bashmakova 2026, "
        "doi:10.3390/jmmp10030093; Yankin 2025, doi:10.1038/s41598-025-06086-7; Ukabhai 2025, doi:10.1051/matecconf/202541703001; "
        "Huang 2026, doi:10.3390/ma19010208; Stella 2026 (thesis, via Edison).", 232),
             fontsize=6.3, color=INK2, ha="left", va="top")
    save(fig, "fig_d_yield_sphericity")


if __name__ == "__main__":
    main()
