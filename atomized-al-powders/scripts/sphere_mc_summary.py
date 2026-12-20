#!/usr/bin/env python3
"""Issue 159, Dec 20 (second update): can the particles' round shape make Mg read high?

Reads the DTSA-II Monte Carlo results of dtsa2_sphere_mc.py (../data/dtsa2/sphere_mc.csv) and turns each case's
emitted Mg Ka, Al Ka and Si Ka into the composition a quantification would report, normalized to Mg + Al + Si as in
Ronnie's reports. To first order a quantification against flat standards returns, for each element,
    C_apparent ∝ C_true × I(case) / I(flat surface of the same alloy),
since its ZAF factors are those of the flat alloy. The apparent values are then normalized to Mg + Al + Si.

Writes ../data/sphere_mc_summary.csv, ../data/sphere_mc_skin_fit.csv and ../figures/sphere_mc_mg.png, and prints
the tables used in the README (section 0000).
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

# Bulk compositions in dtsa2_sphere_mc.py, wt % (only Mg, Al and Si enter the normalization)
BULK = {"6063": {"Mg": 0.68, "Al": 98.74, "Si": 0.40}, "4047": {"Mg": 0.10, "Al": 87.90, "Si": 12.00}}
SPEC_MG = {"6063": (0.45, 0.90), "4047": (0.0, 0.10)}  # Aluminum Association limits, wt %
LOTS = {"6063": ["4yghtr"], "4047": ["9fxeqt", "c3k0n5"]}  # lots logged as each alloy
EL = ("Mg", "Al", "Si")

BLUE, ORANGE = "#257de0", "#f47230"  # categorical slots 1-2; validated with dataviz validate_palette.js
INK, INK2, BAND = "#191919", "#666666", "#d9d9d9"


def summarize(mc: pd.DataFrame) -> pd.DataFrame:
    em = mc.pivot_table(index=["case", "alloy", "geometry", "skin_nm", "e0_keV"], columns="line",
                        values="emitted").reset_index()
    rows = []
    for _, r in em.iterrows():
        flat = em[(em["case"] == f"flat:{r['alloy']}") & (em["e0_keV"] == r["e0_keV"])].iloc[0]
        ratio = {el: r[el] / flat[el] for el in EL}
        b = BULK[r["alloy"]]
        w = {el: b[el] * ratio[el] for el in EL}
        s, s_true = sum(w.values()), sum(b.values())
        rows.append(dict(case=r["case"], alloy=r["alloy"], geometry=r["geometry"], skin_nm=r["skin_nm"],
                         e0_keV=r["e0_keV"], I_Mg_rel=ratio["Mg"], I_Al_rel=ratio["Al"], I_Si_rel=ratio["Si"],
                         MgAl_rel=ratio["Mg"] / ratio["Al"], SiAl_rel=ratio["Si"] / ratio["Al"],
                         Mg_true=100 * b["Mg"] / s_true, Mg_apparent=100 * w["Mg"] / s,
                         Si_true=100 * b["Si"] / s_true, Si_apparent=100 * w["Si"] / s))
    return pd.DataFrame(rows)


def skin_fit(sm: pd.DataFrame) -> pd.DataFrame:
    """Straight line, apparent Mg against MgO thickness, for each alloy and energy (spheres only)."""
    out = []
    for (alloy, e0), g in sm[sm["geometry"] == "sphere"].groupby(["alloy", "e0_keV"]):
        g = g.sort_values("skin_nm")
        slope, icpt = np.polyfit(g["skin_nm"], g["Mg_apparent"], 1)
        out.append(dict(alloy=alloy, e0_keV=e0, n_points=len(g), Mg_at_0nm=icpt, Mg_per_nm=slope))
    return pd.DataFrame(out)


def measured() -> pd.DataFrame:
    q = pd.read_csv(DATA / "dtsa2" / "measured_standards_quant.csv")
    q = q[q["set"] == "dec17_5kV_vs_5kV_standards"].copy()
    q["lot"] = q["spectrum"].str.split("_").str[0]
    q["area"] = q["spectrum"].str.split("_").str[1]
    q["Mg_pct"] = 100 * q["Mg_norm"]
    q["Si_pct"] = 100 * q["Si_norm"]
    return q[["lot", "area", "Mg_pct", "Si_pct"]]


def figure(sm: pd.DataFrame, meas: pd.DataFrame, out: Path) -> None:
    from matplotlib.lines import Line2D
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.9), gridspec_kw=dict(width_ratios=[1.0, 1.1]))
    # A: shape alone
    xs = (0.0, 0.55, 1.1, 1.75)
    for i, alloy in enumerate(("6063", "4047")):
        x0 = 2.6 * i
        lo, hi = SPEC_MG[alloy]
        ax1.add_patch(plt.Rectangle((x0 - 0.3, lo), 1.7, hi - lo, color=BAND, lw=0, zorder=0))
        ax1.text(x0 - 0.27, hi + 0.1, f"{alloy} limits", fontsize=8, color=INK2, va="bottom")
        flat = sm[(sm["case"] == f"flat:{alloy}") & (sm["e0_keV"] == 5)].iloc[0]
        ax1.plot([x0 + xs[0]], [flat["Mg_true"]], "o", ms=8, mfc="white", mec=INK, mew=1.5, zorder=3)
        for dx, e0, col in ((xs[1], 5, BLUE), (xs[2], 15, ORANGE)):
            s = sm[(sm["case"] == f"sphere:{alloy}") & (sm["e0_keV"] == e0)].iloc[0]
            ax1.plot([x0 + dx], [s["Mg_apparent"]], "o", ms=8, color=col, mec="white", mew=2, zorder=3)
        m = meas[meas["lot"].isin(LOTS[alloy])]
        ax1.plot(np.full(len(m), x0 + xs[3]) + np.linspace(-0.08, 0.08, len(m)), m["Mg_pct"], "D", ms=7,
                 color=INK, mec="white", mew=1.5, zorder=3)
        ax1.text(x0 + xs[3], m["Mg_pct"].max() + 0.1, ",\n".join(LOTS[alloy]), fontsize=8, color=INK,
                 ha="center", va="bottom")
    ax1.set_xticks([x0 + dx for x0 in (0.0, 2.6) for dx in xs])
    ax1.set_xticklabels(["flat", "sphere,\n5 kV", "sphere,\n15 kV", "measured,\n5 kV"] * 2, fontsize=8, color=INK2)
    ax1.set_xlim(-0.4, 4.6)
    ax1.set_ylim(0, 3.9)
    ax1.set_ylabel("Mg, wt % (normalized to Mg + Al + Si)", color=INK)
    ax1.set_title("A. Shape alone: a 60 µm sphere reads 3 % less Mg\nthan a flat surface, not more", fontsize=10,
                  color=INK, loc="left")
    # B: a MgO skin on the spheres
    for lots, label in ((["4yghtr"], "4yghtr (6063),\nmeasured at 5 kV"),
                        (["9fxeqt", "c3k0n5"], "9fxeqt, c3k0n5\n(logged as 4047),\nmeasured at 5 kV")):
        lo, hi = meas[meas["lot"].isin(lots)]["Mg_pct"].agg(["min", "max"])
        ax2.axhspan(lo, hi, color=BAND, lw=0, zorder=0)
        ax2.text(6.0, (lo + hi) / 2, label, fontsize=8, color=INK2, va="center")
    for e0, col in ((5, BLUE), (15, ORANGE)):
        for alloy, ls in (("6063", "-"), ("4047", "--")):
            g = sm[(sm["alloy"] == alloy) & (sm["geometry"] == "sphere") & (sm["e0_keV"] == e0)
                   & (sm["skin_nm"] <= 5)].sort_values("skin_nm")  # 10 nm (6063) is in the table, off this scale
            ax2.plot(g["skin_nm"], g["Mg_apparent"], ls, color=col, lw=2, zorder=2, clip_on=True)
            ax2.plot(g["skin_nm"], g["Mg_apparent"], "o", ms=7, color=col, mec="white", mew=1.5, zorder=3, clip_on=True)
            y5 = g.loc[g["skin_nm"] == 5, "Mg_apparent"].iloc[0]
            ax2.text(5.2, y5, alloy, fontsize=8.5, color=INK, va="center")
        f = sm[(sm["case"] == "flat:6063:MgO:5") & (sm["e0_keV"] == e0)]
        ax2.plot([5], f["Mg_apparent"], "s", ms=7, mfc="white", mec=col, mew=1.5, zorder=3)
    ax2.set_xlim(-0.2, 7.6)
    ax2.set_ylim(0, 4.8)
    ax2.set_xticks([0, 1, 2, 3, 4, 5])
    ax2.set_xlabel("MgO skin thickness (nm)", color=INK)
    ax2.set_ylabel("Mg, wt % (normalized to Mg + Al + Si)", color=INK)
    ax2.set_title("B. A Mg-rich skin 1–4 nm thick does it, and fades at 15 kV\n(squares: the 6063 skin on a flat surface)",
                  fontsize=10, color=INK, loc="left")
    for ax in (ax1, ax2):
        ax.spines[["top", "right"]].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color(INK2)
        ax.tick_params(colors=INK2)
        ax.grid(axis="y", color="#eeeeee", lw=0.8, zorder=0)
    handles = [Line2D([], [], marker="o", ls="", ms=8, mfc="white", mec=INK, mew=1.5, label="flat (the input composition)"),
               Line2D([], [], marker="o", ls="-", ms=8, color=BLUE, label="simulated sphere, 5 kV"),
               Line2D([], [], marker="o", ls="-", ms=8, color=ORANGE, label="simulated sphere, 15 kV"),
               Line2D([], [], marker="D", ls="", ms=7, color=INK, label="Ronnie's 5 kV quant (measured standards)")]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 0.035))
    fig.text(0.01, 0.008, "DTSA-II Monte Carlo (NISTMonte Gen3): beam rastered evenly over a 60 µm sphere on carbon, "
             "35° take-off, characteristic X-rays only; quantified against a flat surface of the same alloy. "
             "In B, solid lines are 6063 and dashed lines 4047.", fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.savefig(out, dpi=160)


def main() -> None:
    mc = pd.read_csv(DATA / "dtsa2" / "sphere_mc.csv", dtype={"alloy": str})
    sm = summarize(mc)
    fit = skin_fit(sm)
    meas = measured()
    sm.round(5).to_csv(DATA / "sphere_mc_summary.csv", index=False)
    fit.round(5).to_csv(DATA / "sphere_mc_skin_fit.csv", index=False)
    pd.set_option("display.width", 200)
    print(sm[["case", "e0_keV", "I_Mg_rel", "I_Al_rel", "I_Si_rel", "MgAl_rel", "SiAl_rel", "Mg_true",
              "Mg_apparent", "Si_true", "Si_apparent"]].round(3).to_string(index=False))
    print(fit.round(4).to_string(index=False))
    # MgO thickness that would bring each lot's 5 kV Mg up from the alloy's bulk value, and what 15 kV would read
    rows = []
    for alloy, lots in LOTS.items():
        f5 = fit[(fit["alloy"] == alloy) & (fit["e0_keV"] == 5)].iloc[0]
        f15 = fit[(fit["alloy"] == alloy) & (fit["e0_keV"] == 15)].iloc[0]
        for _, m in meas[meas["lot"].isin(lots)].iterrows():
            t = (m["Mg_pct"] - f5["Mg_at_0nm"]) / f5["Mg_per_nm"]
            rows.append(dict(alloy=alloy, lot=m["lot"], area=m["area"], Mg_5kV_measured=m["Mg_pct"],
                             MgO_nm_needed=t, Mg_15kV_predicted=f15["Mg_at_0nm"] + f15["Mg_per_nm"] * t))
    need = pd.DataFrame(rows)
    need.round(3).to_csv(DATA / "sphere_mc_skin_needed.csv", index=False)
    print(need.round(2).to_string(index=False))
    figure(sm, meas, FIG / "sphere_mc_mg.png")


if __name__ == "__main__":
    main()
