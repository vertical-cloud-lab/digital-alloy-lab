#!/usr/bin/env python3
"""Figures for issue 501 (matplotlib, static PNG for the README).

cal      the calibration design's simulated responses against w, with the targets' bands
post     prior and posterior marginals of each contact parameter
sens     total-order Sobol indices (responses x parameters), one panel per powder
ladder   bulk responses against the solids' stiffness E for the four ladder sets
Colors: the reference categorical palette (slots 1-3 for powders); sequential blue for magnitude.
"""
import argparse, json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})
LABEL = {"w": "w (J/m²)", "mu_pp": "μ particle-particle", "mu_pw": "μ particle-wall", "mur": "μ_r (rolling)",
         "e": "restitution e", "w_pp": "w p-p", "w_pw": "w p-wall", "mur_pp": "μ_r p-p", "mur_pw": "μ_r p-wall",
         "e_pp": "e p-p", "e_pw": "e p-wall"}
RLABEL = {"pack:phi_poured": "poured packing φ", "pack:phi_tapped": "tapped packing φ",
          "heap:heap_angle_deg": "heap flank angle (°)", "heap:heap_angle_hr_deg": "heap angle, atan(h/r) (°)", "pack:hausner": "Hausner ratio"}


def fig_cal(rows, fit, out, title):
    keys = list(fit["targets"])
    fig, axs = plt.subplots(1, len(keys), figsize=(3.4 * len(keys), 3.0), constrained_layout=True)
    for ax, k in zip(np.atleast_1d(axs), keys):
        test, key = k.split(":")
        rr = [r for r in rows if r["test"] == test and key in r and r[key] is not None and np.isfinite(r[key])]
        w = np.array([r["p"]["w"] for r in rr])
        y = np.array([r[key] for r in rr])
        mur = np.array([r["p"]["mur"] for r in rr])
        sc = ax.scatter(w, y, c=np.log10(mur), cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", SEQ),
                        s=16, edgecolors="white", linewidths=0.6, zorder=3)
        t = fit["targets"][k]
        tot = math.sqrt(t["sd"] ** 2 + t.get("disc", 0) ** 2)
        ax.axhspan(t["value"] - 2 * tot, t["value"] + 2 * tot, color=CAT[1], alpha=0.12, lw=0, zorder=1)
        ax.axhline(t["value"], color=CAT[1], lw=1.2, zorder=2)
        ax.set_xscale("log")
        ax.set_xlabel(LABEL["w"])
        ax.set_ylabel(RLABEL.get(k, k) + " (simulated)")
        ax.set_title(f"target {t['value']:g} ± {2 * tot:.2g} (2σ, literature)", fontsize=8.5, color=INK, loc="left")
    cb = fig.colorbar(sc, ax=axs, shrink=0.85)
    cb.set_label("log10 μ_r")
    fig.suptitle(title, fontsize=10, color=INK)
    fig.savefig(out, dpi=160)
    plt.close(fig)


def fig_post(fit, design_bounds, prior_box_unit, out, title):
    names = ["w", "mu_pp", "mu_pw", "mur", "e"]
    S = fit["samples"]
    fig, axs = plt.subplots(1, 5, figsize=(13, 2.5), constrained_layout=True)
    for j, (ax, k) in enumerate(zip(axs, names)):
        lo, hi, kind = design_bounds[k]
        v = np.array([s[k] for s in S])
        if kind == "log":
            bins = np.logspace(math.log10(lo), math.log10(hi), 30)
            ax.set_xscale("log")
        else:
            bins = np.linspace(lo, hi, 30)
        ax.hist(v, bins=bins, color=CAT[0], alpha=0.85, density=False, label="posterior", zorder=3)
        a, b = prior_box_unit[0][j], prior_box_unit[1][j]
        pa = lo * (hi / lo) ** a if kind == "log" else lo + (hi - lo) * a
        pb = lo * (hi / lo) ** b if kind == "log" else lo + (hi - lo) * b
        ax.axvspan(pa, pb, color=INK2, alpha=0.10, lw=0, label="prior (v0) range", zorder=1)
        q = fit["quantiles_5_25_50_75_95"][k]
        ax.axvline(q[2], color=INK, lw=1)
        ax.set_xlabel(LABEL[k])
        ax.set_yticks([])
        ax.set_title(f"median {q[2]:.3g} [{q[0]:.2g}, {q[4]:.2g}]", fontsize=8, color=INK)
    axs[0].legend(loc="upper left", fontsize=7)
    fig.suptitle(title, fontsize=10, color=INK)
    fig.savefig(out, dpi=160)
    plt.close(fig)


def fig_sens(sens, out, resp_order, title):
    groups = sens["groups"]
    names = sens["names"]
    keys = [g for g in groups if groups[g]]
    fig, axs = plt.subplots(1, len(keys), figsize=(4.2 * len(keys), 0.42 * len(resp_order) + 1.6),
                            constrained_layout=True, squeeze=False)
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#ffffff"] + SEQ)
    for ax, g in zip(axs[0], keys):
        resp = [r for r in resp_order if r in groups[g]]
        M = np.array([[groups[g][r]["ST"][n] for n in names] for r in resp])
        im = ax.imshow(np.clip(M, 0, 1), cmap=cmap, vmin=0, vmax=1, aspect="auto")
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                if M[i, j] >= 0.1:
                    ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", fontsize=7,
                            color="white" if M[i, j] > 0.55 else INK)
        ax.set_xticks(range(len(names)))
        ax.set_xticklabels([LABEL.get(n, n) for n in names], rotation=45, ha="right")
        ax.set_yticks(range(len(resp)))
        ax.set_yticklabels([f"{r} (R² {groups[g][r]['loo_r2']:.2f})" for r in resp], fontsize=8)
        ax.grid(False)
        ax.set_title(g.split("|")[0], fontsize=9, color=INK)
    fig.colorbar(im, ax=axs[0].tolist(), shrink=0.8, label="total Sobol index S_T (simulated)")
    fig.suptitle(title, fontsize=10, color=INK)
    fig.savefig(out, dpi=160)
    plt.close(fig)


def fig_ladder(rows, out, title):
    lad = [r for r in rows if r.get("ladder")]
    if not lad:
        return
    keys = [("pack", "phi_poured"), ("pack", "phi_tapped"), ("heap", "heap_angle_deg")]
    names = ["v0 AlSi10Mg point (w 0.2 mJ/m²)", "v0 lab-lot point (w 1 mJ/m²)", "near-cohesionless (w 0.01 mJ/m²)",
             "high cohesion (w 3 mJ/m²)"]
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.0), constrained_layout=True)
    for ax, (test, key) in zip(axs, keys):
        for k in range(4):
            pts = sorted((r["E"], r[key]) for r in lad if r["test"] == test and r["set"] == k and key in r
                         and r[key] is not None and np.isfinite(r[key]))
            if pts:
                E, y = zip(*pts)
                ax.plot(E, y, "-o", color=CAT[k], lw=2, ms=5, label=names[k])
        ax.set_xscale("log")
        ax.set_xlabel("solids' Young's modulus E in the DEM (Pa); real Al ≈ 7e10")
        ax.set_ylabel(RLABEL.get(f"{test}:{key}", key) + " (simulated)")
    axs[0].legend(fontsize=7, loc="best")
    fig.suptitle(title, fontsize=10, color=INK)
    fig.savefig(out, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["cal", "post", "sens", "ladder"])
    ap.add_argument("--rows")
    ap.add_argument("--fit")
    ap.add_argument("--sens")
    ap.add_argument("--powder", default="alsi10mg_ref")
    ap.add_argument("--E", type=float, default=1e6)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    if a.what in ("cal", "ladder"):
        rows = json.load(open(a.rows))
        if a.what == "cal":
            rows = [r for r in rows if r["powder"] == a.powder and abs(r["E"] - a.E) < 1e-6 * a.E and not r["ladder"] and not r.get("check")]
            fig_cal(rows, json.load(open(a.fit)), a.out, a.title)
        else:
            fig_ladder([r for r in rows if r["powder"] == a.powder], a.out, a.title)
    elif a.what == "post":
        from calibrate import BOUNDS
        fit = json.load(open(a.fit))
        fig_post(fit, BOUNDS, fit["prior_unit_box"], a.out, a.title)
    else:
        order = ["phi_layer", "phi_layer_eff", "coverage", "Sa_um", "void_frac_big", "void_max_eqd_um",
                 "seg_ratio_d43", "fines_ratio", "islands_per_mm2", "island_largest_frac", "mean_height_um"]
        fig_sens(json.load(open(a.sens)), a.out, order, a.title)
