#!/usr/bin/env python3
"""Composition and rule-of-mixtures test on Ronnie's Dec 18, 2026 requant at 5 kV (issue 159).

Ronnie re-ran DTSA-II on copies of the eight Dec 17 spectra whose header says 5 kV instead of 15 kV, against
MgO, Al and Si standards he measured at 5 kV ("5kV edited Al Atomized samples Dec 17 2026.pdf",
github.com/user-attachments/files/36576965). This script takes the numbers in that report and:

1. compares them with the two 5 keV routes of the first analysis (DTSA-II against standards it simulates,
   and peak ratios scaled to simulated alloys; ../data/edx_summary.csv), spectrum by spectrum;
2. compares the composition of the four lots;
3. tests the rule of mixtures for u23y78, the Oct 2 charge of 4047 powder packed in a 6063 cup with a 6063
   plug. The charge design (byu-vcl PR 232, atomizer-charge/composition_spread.py) puts a full as-made cup at
   18.6 wt% powder; it was not weighed. For each element, the 4047 fraction the mixture implies,
   f = (x_mix - x_6063) / (x_4047 - x_6063), is set against that design value, and the mixture's measured
   value against the value a straight line between the end members predicts at 18.6 %.

    python edx_5kv.py   # writes ../data/edx_5kv_summary.csv, ../data/mixing_5kv.csv, ../figures/edx_5kv_mixing.png
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FIG = ROOT / "figures"

# Ronnie's Dec 18 report, pages 2-9: normalized mass fractions (Mg, Al, Si) with their 1-sigma, the
# un-normalized sum, DTSA-II's Duane-Hunt limit (keV) and the live time (s). Probe current 3.320 nA throughout.
R5 = {
    "9fxeqt_cluster": (0.0205, 0.9583, 0.0212, 0.0004, 0.0009, 0.0008, 0.4693, 5.068, 98.0),
    "9fxeqt_broad": (0.0235, 0.9498, 0.0267, 0.0007, 0.0018, 0.0017, 0.2433, 5.016, 137.0),
    "c3k0n5_cluster": (0.0321, 0.9413, 0.0266, 0.0006, 0.0013, 0.0011, 0.3843, 5.036, 99.0),
    "c3k0n5_broad": (0.0286, 0.9454, 0.0261, 0.0007, 0.0016, 0.0015, 0.2685, 5.075, 131.0),
    "u23y78_cluster": (0.0139, 0.9709, 0.0151, 0.0004, 0.0009, 0.0008, 0.3437, 5.092, 127.0),
    "u23y78_broad": (0.0172, 0.9678, 0.0150, 0.0006, 0.0011, 0.0010, 0.2520, 5.038, 137.0),
    "4yghtr_cluster": (0.0151, 0.9680, 0.0169, 0.0004, 0.0010, 0.0009, 0.3530, 5.049, 105.0),
    "4yghtr_broad": (0.0140, 0.9694, 0.0165, 0.0005, 0.0013, 0.0012, 0.2263, 5.027, 164.0),
}
# The 5 kV standards in the same report: probe current (nA), live time (s), Duane-Hunt limit (keV)
STANDARDS_5KV = {"MgO": (3.300, 40.6, 5.107), "Al": (3.290, 45.8, 5.055), "Si": (3.300, 54.8, 5.076)}

# u23y78's charge, from the design (byu-vcl atomizer-charge/composition_spread.json, "as_made" cup):
# 38.7 +/- 0.7 g of 6063 (cup + plug), 8.8 +/- 0.4 g of 4047 powder when full at 1.60 g/cm3 tapped.
F_DESIGN = 0.186  # 8.8 / (38.7 + 8.8) from unrounded masses; "full_powder_wt_pct": 18.6 in the design file
F_RANGE = (0.16, 0.20)  # also covers a hand-tapped density of ~1.35-1.65 g/cm3
NOMINAL_BULK_AT_DESIGN = {"Si": (2.2, 2.55, 2.9), "Mg": (0.37, 0.56, 0.75)}  # wt %, spec limits at both ends

LOT_4047 = ("9fxeqt", "c3k0n5")
COL = {"4047": "#257de0", "mix": "#f47230", "6063": "#00b894"}  # validated: dataviz validate_palette.js, all pairs
INK, INK2 = "#191919", "#666666"


def table() -> pd.DataFrame:
    old = pd.read_csv(DATA / "edx_summary.csv").set_index("spectrum")
    rows = []
    for name, (mg, al, si, dmg, dal, dsi, tot, dh, lt) in R5.items():
        lot, area = name.split("_")
        o = old.loc[name]
        rows.append(dict(
            spectrum=name, lot=lot, area=area, live_s=lt,
            Mg_pct=100 * mg, Si_pct=100 * si, Al_pct=100 * al, dMg_pct=100 * dmg, dSi_pct=100 * dsi,
            sum=tot, dh_dtsa2_keV=dh, dh_linear_fit_keV=o["duane_hunt_keV"],
            sim5_Mg_pct=o["dtsa2_sim_5keV_Mg_norm_pct"], sim5_Si_pct=o["dtsa2_sim_5keV_Si_norm_pct"],
            sim5_sum=o["dtsa2_sim_5keV_sum"],
            ratio5_Mg_pct=o["Mg_wt_pct_ratio5keV"], ratio5_Si_pct=o["Si_wt_pct_ratio5keV"],
            at15_Mg_pct=o["ronnie_Mg_norm_pct"], at15_Si_pct=o["ronnie_Si_norm_pct"], at15_sum=o["ronnie_sum"]))
    df = pd.DataFrame(rows)
    df["sim5_over_measured_sum"] = df["sim5_sum"] / df["sum"]
    df["sim5_minus_5kV_Si"] = df["sim5_Si_pct"] - df["Si_pct"]
    df["sim5_minus_5kV_Mg"] = df["sim5_Mg_pct"] - df["Mg_pct"]
    return df


def group(df, lots, col):
    v = df[df["lot"].isin(lots)][col].to_numpy()
    # two areas per lot: half the range as a rough 1-sigma, never below 0.05 wt % (as in edx_analysis.py)
    return v.mean(), max(np.ptp(v) / 2, 0.05), v


def mixing(df) -> pd.DataFrame:
    rows = []
    routes = (("Ronnie, measured standards at 5 kV", "{}_pct"),
              ("DTSA-II, simulated standards at 5 keV (first analysis)", "sim5_{}_pct"),
              ("peak ratios vs simulated alloys, 5 keV (first analysis)", "ratio5_{}_pct"),
              ("Ronnie, measured standards at 15 kV (Dec 17)", "at15_{}_pct"))
    for route, pat in routes:
        for end, lots in (("both", LOT_4047), ("9fxeqt", ("9fxeqt",)), ("c3k0n5", ("c3k0n5",))):
            for el in ("Si", "Mg"):
                col = pat.format(el)
                xa, sa, _ = group(df, lots, col)
                xb, sb, _ = group(df, ("4yghtr",), col)
                xm, sm, _ = group(df, ("u23y78",), col)
                d = xa - xb
                f = (xm - xb) / d
                sf = np.sqrt((sm / d) ** 2 + (sb * (xm - xa) / d ** 2) ** 2 + (sa * (xm - xb) / d ** 2) ** 2)
                pred = xb + F_DESIGN * d
                spred = np.sqrt(((1 - F_DESIGN) * sb) ** 2 + (F_DESIGN * sa) ** 2 + (d * 0.02) ** 2)
                rows.append(dict(route=route, end_member_4047=end, element=el, x_4047=round(xa, 3),
                                 x_6063=round(xb, 3), x_mix=round(xm, 3), f_implied=round(f, 3), f_se=round(sf, 3),
                                 f_design=round(F_DESIGN, 3), x_mix_predicted=round(pred, 3),
                                 x_mix_predicted_se=round(spred, 3), residual=round(xm - pred, 3),
                                 residual_z=round((xm - pred) / np.hypot(spred, sm), 1)))
    return pd.DataFrame(rows)


def figure(df, mix):
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.0))
    xpos = {"4yghtr": 0.0, "u23y78": 100 * F_DESIGN, "9fxeqt": 96.0, "c3k0n5": 104.0}  # 4047 lots side by side at 100
    lotcol = {"4yghtr": COL["6063"], "u23y78": COL["mix"], "9fxeqt": COL["4047"], "c3k0n5": COL["4047"]}
    titles = {"Si": "A. Si: the mix reads below the line, at or under the 6063 lot",
              "Mg": "B. Mg: the mix is on the line, but the 4047 lots scatter widely"}
    for ax, el in zip(axs, ("Si", "Mg")):
        col = f"{el}_pct"
        xa, _, _ = group(df, LOT_4047, col)
        xb, _, _ = group(df, ("4yghtr",), col)
        xm, _, _ = group(df, ("u23y78",), col)
        fd = 100 * F_DESIGN
        pred = xb + F_DESIGN * (xa - xb)
        ax.axvspan(100 * F_RANGE[0], 100 * F_RANGE[1], color="0.92", lw=0, zorder=0)
        ax.plot([0, 100], [xb, xa], color=INK2, lw=1.2, ls=(0, (5, 3)), zorder=1)
        ax.plot([fd], [pred], marker="D", ms=9, mfc="white", mec=INK, mew=1.6, ls="none", zorder=4)
        for lot, x in xpos.items():
            c = lotcol[lot]
            for area, filled in (("cluster", True), ("broad", False)):
                r = df[(df["lot"] == lot) & (df["area"] == area)].iloc[0]
                ax.errorbar([x], [r[col]], yerr=[r[f"d{el}_pct"]], fmt="o", ms=8, color=c,
                            mfc=c if filled else "white", mec=c, mew=1.8, elinewidth=1.2, capsize=0, zorder=5)
        lo, hi = ax.get_ylim()
        rng = hi - lo
        v6 = df[df["lot"] == "4yghtr"]
        top6 = (v6[col] + v6[f"d{el}_pct"]).max()
        ax.text(0.0, top6 + 0.03 * rng, "4yghtr\n(6063)", fontsize=8, color=INK, ha="center", va="bottom")
        ax.text(fd + 3.0, xm, "u23y78 (mix), measured", fontsize=8, color=INK, va="center")
        for lot, ha, dx in (("9fxeqt", "right", -3.0), ("c3k0n5", "left", 3.0)):
            r = df[(df["lot"] == lot) & (df["area"] == "cluster")].iloc[0]
            ax.text(xpos[lot] + dx, r[col], lot, fontsize=8, color=INK, ha=ha, va="center")
        ax.text(100 * F_RANGE[1] + 0.8, hi, "design charge,\nnot weighed", fontsize=7.5, color=INK2, va="top")
        m = mix[(mix["route"].str.startswith("Ronnie, measured standards at 5")) & (mix["end_member_4047"] == "both")
                & (mix["element"] == el)].iloc[0]
        ax.text(0.97, 0.16, f"mix: {m['x_mix']:.2f} measured, {m['x_mix_predicted']:.2f} on the line at "
                f"{fd:.1f} wt % 4047\n4047 fraction this implies: {m['f_implied']:+.2f} ± {m['f_se']:.2f} "
                f"(design {F_DESIGN:.2f})", transform=ax.transAxes, ha="right", va="bottom", fontsize=8.3, color=INK)
        ax.set_xlim(-8, 118)
        ax.set_xticks([0, 20, 40, 60, 80, 100])
        ax.set_xlabel("4047 in the charge (wt %)", color=INK)
        ax.set_ylabel(f"{el} (wt %, normalized to Mg + Al + Si)", color=INK)
        ax.set_title(titles[el], fontsize=10, loc="left", color=INK)
        ax.grid(axis="y", color="0.9", lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("0.6")
        ax.tick_params(colors=INK2)
    h = [plt.Line2D([], [], marker="o", ls="none", ms=8, color=INK2, mfc=INK2, label="dense cluster"),
         plt.Line2D([], [], marker="o", ls="none", ms=8, color=INK2, mfc="white", mew=1.8, label="broad area"),
         plt.Line2D([], [], color=INK2, ls=(0, (5, 3)), lw=1.2, label="straight line between the lot means"),
         plt.Line2D([], [], marker="D", ls="none", ms=8, color=INK, mfc="white", mew=1.6,
                    label="on the line at the design fraction")]
    fig.legend(handles=h, fontsize=8, loc="lower center", ncol=4, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(FIG / "edx_5kv_mixing.png", dpi=150)
    plt.close(fig)


def main():
    df = table()
    df.to_csv(DATA / "edx_5kv_summary.csv", index=False, float_format="%.5g")
    mix = mixing(df)
    mix.to_csv(DATA / "mixing_5kv.csv", index=False)
    pd.set_option("display.width", 250)
    print(df[["spectrum", "Mg_pct", "Si_pct", "sum", "dh_dtsa2_keV", "dh_linear_fit_keV", "sim5_Mg_pct",
              "sim5_Si_pct", "sim5_over_measured_sum", "ratio5_Mg_pct", "ratio5_Si_pct"]].to_string())
    print("sum ratio simulated/measured: mean %.4f, sd %.4f" % (df["sim5_over_measured_sum"].mean(),
                                                               df["sim5_over_measured_sum"].std()))
    print("Si: simulated-standard route minus 5 kV measured: mean %.3f, max |%.3f|" % (
        df["sim5_minus_5kV_Si"].mean(), df["sim5_minus_5kV_Si"].abs().max()))
    print("Mg: mean %.3f, max |%.3f|; relative mean %.3f" % (
        df["sim5_minus_5kV_Mg"].mean(), df["sim5_minus_5kV_Mg"].abs().max(),
        (df["sim5_Mg_pct"] / df["Mg_pct"]).mean()))
    print("DH: standards", {k: v[2] for k, v in STANDARDS_5KV.items()}, "powders %.3f-%.3f (mean %.3f)" % (
        df["dh_dtsa2_keV"].min(), df["dh_dtsa2_keV"].max(), df["dh_dtsa2_keV"].mean()))
    print("f_design %.3f" % F_DESIGN)
    print(mix.to_string())
    figure(df, mix)


if __name__ == "__main__":
    main()
