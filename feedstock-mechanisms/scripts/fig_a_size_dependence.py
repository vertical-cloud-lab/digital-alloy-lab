#!/usr/bin/env python3
"""Figure A: how particle shape and attached satellites change with particle size, NAB against Al alloys.

MEASURED: per-particle size and shape from SEM of one NAB lot (PR 226, 5,937 particles) and the Al lots
(al_lots_psd.py). Shares are counted per size class of equivalent circle diameter (ECD), with Wilson 95 %
intervals; the odds ratio per doubling of size is a logistic fit over 32-250 um with a particle bootstrap.
Satellite-bearing: solidity / (solidity of an ideal digitized disc) < 0.96, so the outline has a concave
neck (satellite, doublet or attached fragment). Elongated: moment-ellipse minor/major < 0.85 with a
convex outline (teardrop, ligament). Both thresholds are PR 226's classifier flags.

    python fig_a_size_dependence.py   # figures/fig_a_size_dependence.png, data/fig_a_size_classes.csv
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from common import (C_OTHER, DATA, INK2, LABELED_LOTS, LOTS, counted, note, particles, plt, save, style,
                    wilson)

BINS = [20, 32, 45, 63, 90, 125, 180, 250]
MAIN = ["k7m2q9", "4yghtr", "c3k0n5"]
GRAY = ["9fxeqt", "abc57t"]


def logit_or(x, y, n_boot=300, seed=0):
    def fit(xx, yy):
        X = np.column_stack([np.ones_like(xx), xx])

        def nll(b):
            z = X @ b
            return np.sum(np.logaddexp(0, z) - yy * z)
        return minimize(nll, np.zeros(2), method="BFGS").x
    b = fit(x, y)
    rng = np.random.default_rng(seed)
    bs = [fit(x[i], y[i])[1] for i in (rng.integers(0, len(x), len(x)) for _ in range(n_boot))]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return float(np.exp(b[1])), float(np.exp(lo)), float(np.exp(hi))


def main():
    style()
    df = counted(particles())
    df = df[df["shape_ok"].astype(bool)].copy()
    df["satellite"] = df["solidity_norm"] < 0.96
    df["elongated"] = (df["ellipse_ratio"] < 0.85) & ~df["satellite"]
    df["cls"] = pd.cut(df["ecd_um"], BINS, right=False)
    rows, ors = [], {}
    for lot in MAIN + GRAY + sorted(LABELED_LOTS):
        d = df[df["lot"] == lot]
        for c, g in d.groupby("cls", observed=False):
            for metric in ("satellite", "elongated"):
                k, n = int(g[metric].sum()), len(g)
                lo, hi = wilson(k, n)
                rows.append(dict(lot=lot, label=LOTS[lot][0], size_class_um=f"{int(c.left)}-{int(c.right)}",
                                 d_mid_um=float(np.sqrt(c.left * c.right)), metric=metric, n=n, k=k,
                                 share=k / n if n else np.nan, ci_lo=lo, ci_hi=hi,
                                 used_in_figure=lot not in LABELED_LOTS))
        sel = d[(d["ecd_um"] >= 32) & (d["ecd_um"] < 250)]
        x = np.log2(sel["ecd_um"].to_numpy() / 63.0)
        for metric in ("satellite", "elongated"):
            ors[(lot, metric)] = logit_or(x, sel[metric].to_numpy().astype(float)) + (len(sel),)
    tab = pd.DataFrame(rows)
    tab.to_csv(DATA / "fig_a_size_classes.csv", index=False, float_format="%.4g")
    pd.DataFrame([dict(lot=l, label=LOTS[l][0], metric=m, odds_ratio_per_doubling=v[0], ci_lo=v[1], ci_hi=v[2],
                       n_32_250um=v[3]) for (l, m), v in ors.items()]).to_csv(
        DATA / "fig_a_odds_ratios.csv", index=False, float_format="%.4g")

    fig, axs = plt.subplots(2, 2, figsize=(11.0, 8.0), gridspec_kw=dict(hspace=0.55, wspace=0.28))
    fig.subplots_adjust(top=0.91)
    ax = axs[0, 0]
    for lot in GRAY + MAIN:
        d = df[df["lot"] == lot].sort_values("ecd_um")
        lab, _, col, _, run = LOTS[lot]
        w = d["weight"].to_numpy()
        q0 = np.cumsum(w) / w.sum()
        ax.plot(d["ecd_um"], 100 * q0, color=col, lw=1.2 if lot in GRAY else 2.0,
                label=f"{lab.split(',')[0]} ({lot}), n = {len(d):,}" if lot in MAIN else None,
                zorder=3 if lot in MAIN else 2)
    ax.plot([], [], color=C_OTHER, lw=1.2, label="Al, alloy not recorded (2 lots)")
    ax.set_xscale("log")
    ax.set_xlim(15, 700)
    ax.set_ylim(0, 100)
    ax.set_xticks([20, 32, 45, 63, 90, 125, 180, 250])
    ax.set_xticklabels(["20", "32", "45", "63", "90", "125", "180", "250"])
    ax.minorticks_off()
    ax.set_xlabel("equivalent circle diameter (µm), log scale")
    ax.set_ylabel("cumulative share by number (%)")
    ax.set_title("A1. Measured size distributions (SEM, by number)")
    ax.legend(loc="lower right", fontsize=7)

    for ax, metric, title in ((axs[0, 1], "satellite", "A2. Satellite-bearing share rises with size in NAB and 6063, not 4047"),
                              (axs[1, 0], "elongated", "A3. Elongated (teardrop, ligament) share")):
        for lot in GRAY + MAIN:
            t = tab[(tab["lot"] == lot) & (tab["metric"] == metric) & (tab["n"] >= 15)]
            lab, _, col, mk, run = LOTS[lot]
            o = ors[(lot, metric)]
            label = (f"{lab.split(',')[0]}: ×{o[0]:.1f} per doubling (95 % CI {o[1]:.1f}–{o[2]:.1f})"
                     if lot in MAIN else None)
            ax.errorbar(t["d_mid_um"], 100 * t["share"], yerr=[100 * (t["share"] - t["ci_lo"]), 100 * (t["ci_hi"] - t["share"])],
                        color=col, marker=mk, ms=6 if lot in MAIN else 3.5, lw=2.0 if lot in MAIN else 0.9,
                        elinewidth=1.0 if lot in MAIN else 0.6, capsize=0, label=label, zorder=3 if lot in MAIN else 2,
                        alpha=1.0 if lot in MAIN else 0.55,
                        markeredgecolor="white", markeredgewidth=0.8)
        ax.set_xscale("log")
        ax.set_xlim(18, 280)
        ax.set_xticks([20, 32, 45, 63, 90, 125, 180, 250])
        ax.set_xticklabels(["20", "32", "45", "63", "90", "125", "180", "250"])
        ax.minorticks_off()
        ax.set_ylim(0, 60)
        ax.set_xlabel("size class, equivalent circle diameter (µm)")
        ax.set_ylabel(f"{'satellite-bearing' if metric == 'satellite' else 'elongated'} particles in class (%)")
        ax.set_title(title, fontsize=9)
        ax.legend(loc="upper left", title="odds per doubling of size, 32–250 µm", title_fontsize=7)

    ax = axs[1, 1]
    ax.set_axis_off()
    ax.set_title("A4. Not measured yet: composition and porosity by size class", fontsize=9)
    gap = (
        "Composition (EDS) by sieve class: no data.\n"
        "  • NAB k7m2q9: one standards-free EDS area scan per voltage on unsieved\n"
        "    powder (caliber PR 28): Al 9.2 ± 2.4, Ni 5.3, Fe 3.4, Mn 0.1 wt % at 20 kV.\n"
        "  • Al lots: EDS screenshots only (C, O, Mg, Al, Si peaks), no numbers.\n\n"
        "Internal porosity or hollow particles: no data.\n"
        "  • No powder cross-section, CT or pycnometry of any lot.\n\n"
        "Next (1 day of sieving, about 3 days of SEM at BYU):\n"
        "  • sieve NAB into 20–45 / 45–63 / 63–90 / 90–125 / 125–180 / 180–250 µm;\n"
        "  • per class: image ≥ 1,000 particles and take 5 EDS area scans (20 kV);\n"
        "  • then mount and polish each class: BSE + standards-based EDS\n"
        "    (DTSA-II, as in PR 288), and porosity on ≥ 300 sectioned particles.")
    ax.text(0.0, 0.98, gap, transform=ax.transAxes, va="top", ha="left", fontsize=7.6, color="#191919",
            family="DejaVu Sans", bbox=dict(boxstyle="round,pad=0.6", fc="#f6f6f6", ec="#cccccc"))

    fig.suptitle("A. What changes with droplet size, measured on the lab's own powders (one run per alloy)",
                 x=0.06, ha="left", y=0.975, fontsize=11, fontweight="bold")
    note(axs[1, 0], "MEASURED. SEM (SE, 5 kV) of unsieved powder on carbon tape: NAB 9 fields (PR 226); Al 2 fields per lot "
         "(issue 157 images), pixel size from each data bar. Size classes are image-based (ECD), not sieved. "
         "Al lots imaged on Oct 28 (09pol5, by02uy, lo7ty1) carry burned-in labels and are left out of A2–A3. "
         "Caveats: one run and one stub per alloy, so alloy and run settings (plate, booster, melt temperature, "
         "charge) are confounded; 2D projections of particles at rest.", y=-0.2, size=6.6)
    save(fig, "fig_a_size_dependence")


if __name__ == "__main__":
    main()
