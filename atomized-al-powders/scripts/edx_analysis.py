#!/usr/bin/env python3
"""Independent checks on Ronnie's Dec 17, 2026 EDX spectra of the atomized Al powders (issue 159).

1. Duane-Hunt limit of every spectrum: the continuum's high-energy end, which is the energy the beam
   electrons had when they reached the powder. Kramers' law makes N(E)*E linear in E, falling to zero at
   E0, so a Poisson-weighted straight-line fit of N(E)*E over 3.4-4.8 keV is extrapolated to zero. The
   same fit on DTSA-II's simulated 5 and 15 keV spectra checks the method (it must return 5 and 15 keV).
2. Net Mg K, Al K and Si K counts from a least-squares fit of Gaussians (Al and Si K-beta tied to their
   K-alpha) on a quadratic background over 1.05-2.05 keV, for the measured spectra and for DTSA-II's
   simulated nominal 4047 and 6063 at the same energy. Measured Si/Al and Mg/Al ratios are converted to
   wt % by proportion to the simulated ones (at 5 keV the matrix correction for a few wt % in Al is
   within a few % relative of linear; dtsa2_requant.py gives the full XPP numbers).
3. The rule-of-mixtures test for u23y78 (4047 powder in a 6063 cup): the 4047 mass fraction implied by
   Si and by Mg separately, f = (x_mix - x_6063) / (x_4047 - x_6063).

    python edx_analysis.py   # writes ../data/edx_summary.csv, ../data/mixing.csv, ../figures/*.png
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.optimize import least_squares  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "data" / "edx-2026-12-17"
DT2 = ROOT / "data" / "dtsa2"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

LOTS = {  # lot: (label, color)
    "9fxeqt": ("9fxeqt (logged as 4047)", "#1f6fb4"),
    "c3k0n5": ("c3k0n5 (4047, Oct 22)", "#7aa6d6"),
    "u23y78": ("u23y78 (4047 powder in a 6063 cup, Oct 2)", "#b8860b"),
    "4yghtr": ("4yghtr (6063, Oct 6)", "#c0392b"),
}
AREAS = ("cluster", "broad")
# Ronnie's DTSA-II report: normalized mass fractions (Mg, Al, Si) and the un-normalized sum
RONNIE = {
    "9fxeqt_cluster": (0.0216, 0.9498, 0.0286, 0.0832), "9fxeqt_broad": (0.0251, 0.9390, 0.0359, 0.0435),
    "c3k0n5_cluster": (0.0348, 0.9300, 0.0351, 0.0695), "c3k0n5_broad": (0.0309, 0.9341, 0.0350, 0.0483),
    "u23y78_cluster": (0.0140, 0.9667, 0.0193, 0.0601), "u23y78_broad": (0.0177, 0.9637, 0.0185, 0.0443),
    "4yghtr_cluster": (0.0153, 0.9630, 0.0217, 0.0617), "4yghtr_broad": (0.0142, 0.9645, 0.0213, 0.0396),
}
NOMINAL_SIM = {"4047": (0.0010, 0.1200), "6063": (0.0068, 0.0040)}  # (Mg, Si) wt fraction in the simulation
LINES = {"Mg": 1253.6, "Al": 1486.7, "Al_b": 1557.4, "Si": 1740.0, "Si_b": 1835.9}
KB = {"Al": 0.0132, "Si": 0.0272}  # K-beta/K-alpha intensity ratios used to tie the K-beta peaks


def read_msa(path: Path):
    hdr, e, c = {}, [], []
    for line in path.read_text(encoding="latin-1").splitlines():
        if line.startswith("#"):
            k, _, v = line[1:].partition(":")
            hdr[k.strip()] = v.strip()
            continue
        parts = line.split(",")
        if len(parts) >= 2:
            e.append(float(parts[0]))
            c.append(float(parts[1]))
    return hdr, np.array(e), np.array(c)


def duane_hunt(e, c, lo=3400.0, hi=4800.0):
    m = (e >= lo) & (e <= hi) & (c > 0)
    x, y = e[m], c[m] * e[m] / 1000.0
    w = 1.0 / np.maximum(c[m], 1.0) / (e[m] / 1000.0) ** 2  # Poisson variance of N*E
    A = np.vstack([np.ones_like(x), x]).T
    W = np.diag(w)
    cov = np.linalg.inv(A.T @ W @ A)
    b = cov @ A.T @ W @ y
    e0 = -b[0] / b[1]
    # error propagation for the zero crossing
    g = np.array([-1.0 / b[1], b[0] / b[1] ** 2])
    se = float(np.sqrt(g @ cov @ g))
    return e0 / 1000.0, se / 1000.0


def model(p, e):
    """Gaussians at the Mg, Al, Si K lines plus a quadratic background. p = [aMg, aAl, aSi, fwhmAl, shift, b0, b1, b2]"""
    aMg, aAl, aSi, fw, sh, b0, b1, b2 = p
    out = b0 + b1 * (e - 1500) / 1000 + b2 * ((e - 1500) / 1000) ** 2
    for name, amp in (("Mg", aMg), ("Al", aAl), ("Si", aSi)):
        for lname, frac in ((name, 1.0), (name + "_b", KB.get(name, 0.0))):
            if lname not in LINES or frac == 0:
                continue
            e0 = LINES[lname] + sh
            fwhm = np.sqrt(max(fw ** 2 + 2.45 * (e0 - 1486.7), 1.0))
            s = fwhm / 2.3548
            out = out + amp * frac * np.exp(-0.5 * ((e - e0) / s) ** 2) / (s * np.sqrt(2 * np.pi)) * 5.0
    return out


def fit_peaks(e, c, lo=1050.0, hi=2050.0):
    m = (e >= lo) & (e <= hi)
    x, y = e[m], c[m]
    p0 = [y.max() * 0.03 * 40, y.max() * 40, y.max() * 0.02 * 40, 80.0, 0.0, np.median(y[:20]), 0.0, 0.0]
    res = least_squares(lambda p: (model(p, x) - y) / np.sqrt(np.maximum(y, 1.0)), p0,
                        bounds=([0, 0, 0, 40, -30, -1e6, -1e7, -1e7], [np.inf, np.inf, np.inf, 200, 30, 1e7, 1e7, 1e7]))
    J = res.jac
    cov = np.linalg.pinv(J.T @ J) * max(1.0, 2 * res.cost / max(len(y) - len(p0), 1))
    perr = np.sqrt(np.diag(cov))
    return dict(Mg=res.x[0], Al=res.x[1], Si=res.x[2], dMg=perr[0], dAl=perr[1], dSi=perr[2],
                fwhm_Al=res.x[3], shift=res.x[4], redchi2=2 * res.cost / (len(y) - len(p0)))


def main():
    rows = []
    spectra = {}
    for lot in LOTS:
        for area in AREAS:
            name = f"{lot}_{area}"
            hdr, e, c = read_msa(SPEC / f"{name}.msa")
            spectra[name] = (e, c)
            lt, ip = float(hdr["LIVETIME  -s"]), float(hdr["PROBECUR  -nA"])
            dh, dh_se = duane_hunt(e, c)
            above = int(c[(e >= 5500) & (e < 15000)].sum())
            pk = fit_peaks(e, c)
            rows.append(dict(spectrum=name, lot=lot, area=area, header_kV=float(hdr["BEAMKV   -kV"]),
                             probe_nA=ip, live_s=lt, total_counts=int(c.sum()),
                             counts_per_nA_s=round(c.sum() / lt / ip, 1),
                             duane_hunt_keV=round(dh, 3), duane_hunt_se_keV=round(dh_se, 3),
                             counts_5p5_to_15keV=above,
                             net_Mg=round(pk["Mg"]), net_Al=round(pk["Al"]), net_Si=round(pk["Si"]),
                             Si_over_Al=pk["Si"] / pk["Al"], Mg_over_Al=pk["Mg"] / pk["Al"],
                             d_Si_over_Al=pk["Si"] / pk["Al"] * np.hypot(pk["dSi"] / pk["Si"], pk["dAl"] / pk["Al"]),
                             d_Mg_over_Al=pk["Mg"] / pk["Al"] * np.hypot(pk["dMg"] / pk["Mg"], pk["dAl"] / pk["Al"]),
                             fwhm_AlKa_eV=round(pk["fwhm_Al"], 1), redchi2=round(pk["redchi2"], 2)))
    df = pd.DataFrame(rows)

    # Simulated references from DTSA-II (dtsa2_requant.py), fit the same way
    sims = {}
    for kev in (5, 15):
        s = pd.read_csv(DT2 / f"simulated_{kev}keV.csv")
        e = s["energy_eV"].to_numpy()
        for alloy in ("4047", "6063"):
            pk = fit_peaks(e, s[f"{alloy}_nominal"].to_numpy())
            sims[(kev, alloy)] = (pk["Si"] / pk["Al"], pk["Mg"] / pk["Al"])
        sims[(kev, "dh")] = duane_hunt(e, s["pure_Al"].to_numpy())[0] if kev == 5 else \
            duane_hunt(e, s["pure_Al"].to_numpy(), 11000.0, 14500.0)[0]
    print("Duane-Hunt check on DTSA-II simulations: 5 keV ->", round(sims[(5, "dh")], 3),
          "; 15 keV ->", round(sims[(15, "dh")], 3))

    # Convert ratios to wt % by proportion to simulated 4047 (Si) and 6063 (Mg) at 5 keV (the landing energy)
    si_per = sims[(5, "4047")][0] / (NOMINAL_SIM["4047"][1] / (1 - NOMINAL_SIM["4047"][1] - 0.014))
    mg_per = sims[(5, "6063")][1] / (NOMINAL_SIM["6063"][0] / (1 - 0.0068 - 0.0040 - 0.0018))
    al_frac = 0.96  # Al weight fraction used to turn X/Al into wt % (all measured lots are 93-97 % Al)
    df["Si_wt_pct_ratio5keV"] = 100 * df["Si_over_Al"] / si_per * al_frac
    df["Mg_wt_pct_ratio5keV"] = 100 * df["Mg_over_Al"] / mg_per * al_frac
    rq = pd.read_csv(DT2 / "requant.csv")
    for kev in (15.0, 5.0):
        sub = rq[rq["E0_keV"] == kev].set_index("spectrum")
        tag = f"{int(kev)}keV"
        df[f"dtsa2_sim_{tag}_Si_norm_pct"] = [100 * sub.loc[n, "Si_norm"] for n in df["spectrum"]]
        df[f"dtsa2_sim_{tag}_Mg_norm_pct"] = [100 * sub.loc[n, "Mg_norm"] for n in df["spectrum"]]
        df[f"dtsa2_sim_{tag}_sum"] = [sub.loc[n, "sum"] for n in df["spectrum"]]
    df["ronnie_Si_norm_pct"] = [100 * RONNIE[n][2] for n in df["spectrum"]]
    df["ronnie_Mg_norm_pct"] = [100 * RONNIE[n][0] for n in df["spectrum"]]
    df["ronnie_sum"] = [RONNIE[n][3] for n in df["spectrum"]]
    df.to_csv(ROOT / "data" / "edx_summary.csv", index=False, float_format="%.5g")
    print(df[["spectrum", "counts_per_nA_s", "duane_hunt_keV", "duane_hunt_se_keV", "counts_5p5_to_15keV",
              "Si_over_Al", "Mg_over_Al", "Si_wt_pct_ratio5keV", "Mg_wt_pct_ratio5keV",
              "dtsa2_sim_5keV_Si_norm_pct", "dtsa2_sim_5keV_Mg_norm_pct", "ronnie_Si_norm_pct"]].to_string())
    print("simulated ratios:", {k: tuple(round(v, 5) for v in val) if isinstance(val, tuple) else round(val, 3)
                                for k, val in sims.items()})

    # 3. Rule of mixtures for u23y78
    mix_rows = []
    for method, si_col, mg_col in (("peak ratios vs DTSA-II simulations, 5 keV", "Si_wt_pct_ratio5keV", "Mg_wt_pct_ratio5keV"),
                                   ("DTSA-II, simulated standards, 5 keV", "dtsa2_sim_5keV_Si_norm_pct", "dtsa2_sim_5keV_Mg_norm_pct"),
                                   ("DTSA-II, Ronnie's measured standards, 15 keV", "ronnie_Si_norm_pct", "ronnie_Mg_norm_pct")):
        g = df.groupby("lot")
        for end4047 in ("c3k0n5", "9fxeqt", "both"):
            lots4047 = ["c3k0n5", "9fxeqt"] if end4047 == "both" else [end4047]
            for el, col in (("Si", si_col), ("Mg", mg_col)):
                a = df[df["lot"].isin(lots4047)][col]
                b = g.get_group("4yghtr")[col]
                m = g.get_group("u23y78")[col]
                xa, xb, xm = a.mean(), b.mean(), m.mean()
                # spread: half the range between the two areas, as a rough 1-sigma
                sa, sb, sm = [max(np.ptp(v.to_numpy()) / 2, 0.05) for v in (a, b, m)]
                f = (xm - xb) / (xa - xb)
                df_ = np.sqrt((sm / (xa - xb)) ** 2 + (sb * (xm - xa) / (xa - xb) ** 2) ** 2 +
                              (sa * (xm - xb) / (xa - xb) ** 2) ** 2)
                mix_rows.append(dict(method=method, end_member_4047=end4047, element=el, x_4047=round(xa, 3),
                                     x_6063=round(xb, 3), x_mix=round(xm, 3), f_4047=round(f, 3), f_se=round(df_, 3)))
    mix = pd.DataFrame(mix_rows)
    mix.to_csv(ROOT / "data" / "mixing.csv", index=False)
    print(mix.to_string())

    # Figures
    fig_spectra(spectra, df)
    fig_composition(df, mix)
    json.dump({"duane_hunt_sim_5keV": sims[(5, "dh")], "duane_hunt_sim_15keV": sims[(15, "dh")],
               "si_over_al_sim_4047_5keV": sims[(5, "4047")][0], "mg_over_al_sim_6063_5keV": sims[(5, "6063")][1],
               "si_over_al_sim_4047_15keV": sims[(15, "4047")][0], "mg_over_al_sim_6063_15keV": sims[(15, "6063")][1]},
              open(ROOT / "data" / "simulation_ratios.json", "w"), indent=1)


def fig_spectra(spectra, df):
    sim5 = pd.read_csv(DT2 / "simulated_5keV.csv")
    sim15 = pd.read_csv(DT2 / "simulated_15keV.csv")
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.6), gridspec_kw=dict(width_ratios=[1.25, 1]))
    ax = axs[0]
    for lot, (lab, col) in LOTS.items():
        e, c = spectra[f"{lot}_cluster"]
        m = (e > 150) & (e < 16000)
        ax.semilogy(e[m] / 1000, np.maximum(c[m], 0.6), color=col, lw=0.7, label=lab)
    for sim, ls, lab in ((sim15, "-", "DTSA-II simulation, Al at 15 keV"), (sim5, "--", "DTSA-II simulation, Al at 5 keV")):
        e = sim["energy_eV"].to_numpy()
        c = sim["pure_Al"].to_numpy()
        k = 1.0e6 / c.sum()  # scale to about a million counts like the measured spectra
        m = (e > 150) & (e < 16000)
        ax.semilogy(e[m] / 1000, np.maximum(c[m] * k, 0.6), color="0.35", lw=1.0, ls=ls, label=lab)
    ax.axvline(15.0, color="0.5", lw=0.6, ls=":")
    ax.text(14.8, 3.0, "beam energy in\nthe file header", ha="right", fontsize=7.5, color="0.35")
    dh = df[df["area"] == "cluster"]["duane_hunt_keV"]
    ax.axvspan(dh.min(), dh.max(), color="#b8860b", alpha=0.25, lw=0)
    ax.text(5.25, 4e4, f"measured continuum ends at\n{dh.min():.2f}-{dh.max():.2f} keV (Duane-Hunt)",
            fontsize=7.5, color="#7a5a00")
    ax.set_xlim(0, 16)
    ax.set_ylim(0.6, 1e5)
    ax.set_xlabel("photon energy (keV)")
    ax.set_ylabel("counts per 5 eV channel")
    ax.set_title("A. The Dec 17 spectra were excited by ~5 keV electrons, not 15 keV", fontsize=10, loc="left")
    ax.legend(fontsize=6.8, loc="upper right", bbox_to_anchor=(1.0, 0.86), frameon=False)
    ax = axs[1]
    e5 = sim5["energy_eV"].to_numpy()
    for lot, (lab, col) in LOTS.items():
        e, c = spectra[f"{lot}_cluster"]
        m = (e > 1000) & (e < 2100)
        alpk = c[(e > 1450) & (e < 1530)].max()
        ax.semilogy(e[m] / 1000, c[m] / alpk, color=col, lw=0.9, label=lab.split(" (")[0])
    for alloy, ls in (("4047", (0, (4, 2))), ("6063", (0, (1, 1.5)))):
        c = sim5[f"{alloy}_nominal"].to_numpy()
        m = (e5 > 1000) & (e5 < 2100)
        alpk = c[(e5 > 1450) & (e5 < 1530)].max()
        ax.semilogy(e5[m] / 1000, c[m] / alpk + 0.006, color="k", lw=1.1, ls=ls,
                    label=f"nominal {alloy}, simulated at 5 keV")
    for x, t in ((1.254, "Mg Kα"), (1.487, "Al Kα"), (1.740, "Si Kα")):
        ax.text(x, 1.35, t, ha="center", fontsize=7.5)
    ax.set_ylim(4e-3, 2)
    ax.set_xlabel("photon energy (keV)")
    ax.set_ylabel("counts / Al Kα peak")
    ax.set_title("B. No lot has 4047's Si peak", fontsize=10, loc="left")
    ax.legend(fontsize=6.8, loc="center left", bbox_to_anchor=(0.0, 0.66), frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "edx_spectra.png", dpi=150)
    plt.close(fig)


def fig_composition(df, mix):
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.4))
    methods = (("ronnie", "DTSA-II as run (measured standards, 15 keV)", "o"),
               ("dtsa2_sim_5keV", "DTSA-II, simulated standards at 5 keV", "s"),
               ("ratio5keV", "peak ratios against simulated alloys, 5 keV", "^"))
    order = ["9fxeqt", "c3k0n5", "u23y78", "4yghtr"]
    for ax, el in zip(axs, ("Si", "Mg")):
        for j, (key, lab, mk) in enumerate(methods):
            col = {"ronnie": f"ronnie_{el}_norm_pct", "dtsa2_sim_5keV": f"dtsa2_sim_5keV_{el}_norm_pct",
                   "ratio5keV": f"{el}_wt_pct_ratio5keV"}[key]
            for i, lot in enumerate(order):
                v = df[df["lot"] == lot][col].to_numpy()
                xs = i + (j - 1) * 0.22
                ax.plot([xs] * len(v), v, mk, color=LOTS[lot][1], ms=6, mfc="white" if j == 0 else LOTS[lot][1],
                        alpha=0.9, label=lab if i == 0 else None)
        lo, hi = {"Si": (11.0, 13.0), "Mg": (0.0, 0.10)}[el], None
        if el == "Si":
            ax.axhspan(11.0, 13.0, color="#1f6fb4", alpha=0.12, lw=0)
            ax.text(-0.45, 12.0, "4047 specification, 11-13 wt % Si", fontsize=7.5, va="center", color="#1f6fb4")
            ax.axhspan(0.2, 0.6, color="#c0392b", alpha=0.12, lw=0)
            ax.text(-0.45, 0.75, "6063: 0.2-0.6", fontsize=7.5, color="#c0392b")
            ax.set_ylim(0, 14)
        else:
            ax.axhspan(0.45, 0.9, color="#c0392b", alpha=0.12, lw=0)
            ax.text(-0.45, 0.95, "6063: 0.45-0.9 wt % Mg", fontsize=7.5, color="#c0392b")
            ax.axhspan(0.0, 0.10, color="#1f6fb4", alpha=0.12, lw=0)
            ax.text(-0.45, 0.15, "4047: ≤ 0.10", fontsize=7.5, color="#1f6fb4")
            ax.set_ylim(0, 4.2)
        ax.set_xticks(range(len(order)))
        ax.set_xticklabels(["9fxeqt\n(logged 4047)", "c3k0n5\n(4047)", "u23y78\n(mix)", "4yghtr\n(6063)"], fontsize=8)
        ax.set_xlim(-0.5, 3.5)
        ax.set_ylabel(f"{el} (wt %, normalized to Mg + Al + Si)")
        ax.set_title(f"{'C' if el == 'Si' else 'D'}. {el}: cluster and broad area of each lot", fontsize=10, loc="left")
        if el == "Si":
            ax.legend(fontsize=7, loc="center right", frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "edx_composition.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
