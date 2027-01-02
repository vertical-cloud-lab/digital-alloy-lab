"""Figures and tables for ``MCMC_DIMENSION.md`` (issue 343).

Reads the JSON results written by ``mcmc_compare.py`` and ``mcmc_batch.py`` and writes
PNG figures to ``figures/`` and markdown tables to ``results/tables.md``. Run from the repo
root: ``python -m benchmarks.partial_kgfn.extras.mcmc_plots``.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

HERE = Path(__file__).resolve().parents[1]  # benchmarks/partial_kgfn, one up from extras/
RES = HERE / "results"
FIG = HERE / "figures"

# Categorical slots in fixed order (validated light palette); color follows the option.
COLORS = {
    "aligned": "#257de0",
    "per_sample": "#f47230",
    "per_sample_eq": "#f47230",
    "moment": "#00b894",
    "point": "#f2a600",
    "outer": "#ee7fac",
    "pending": "#257de0",
    "fantasy": "#f47230",
    "pending_log": "#00b894",
}
LABELS = {
    "aligned": "(a) aligned draws",
    "per_sample": "(b) one draw per MC sample",
    "per_sample_eq": "(b) at the cost of (a)",
    "moment": "(c) moment-matched mixture",
    "point": "(d) median point estimate",
    "outer": "(e) full outer product",
    "pending": "MC pending points",
    "fantasy": "fantasy models",
    "pending_log": "MC pending points, fixed qLogEI",
}
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
OPTIONS = ["aligned", "per_sample", "moment", "point"]

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 9,
    "axes.edgecolor": AXIS,
    "axes.labelcolor": INK2,
    "axes.titlesize": 10,
    "axes.titlecolor": INK,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.frameon": False,
    "figure.dpi": 150,
    "savefig.bbox": "tight",
})


def _load(pattern: str) -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted(RES.glob(pattern))]


def _mean(x):
    return float(np.mean(x))


# ---------------------------------------------------------------------------
# Step 2: distribution and acquisition agreement
# ---------------------------------------------------------------------------


def compare_tables(rows: list[dict]) -> str:
    lines = ["### Options (a)-(d) against (e), the outer product of 8^4 = 4096 configurations", "",
             "Mean over 64 test points, 4 repeats (base-sample seeds and random re-pairings) and 3 "
             "initial designs per n_init. Distribution columns use ~8192 samples per point "
             "(large-N bias check); EI columns use 128 base samples (a typical acquisition budget) "
             "at 256 candidates.", "",
             "| n_init | option | W1 / sd | KS | sd ratio | 5% quantile err / sd | 95% quantile err / sd "
             "| EI mean rel. err (EI > 1% of max) | EI Spearman | argmax regret | same argmax |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n_init in sorted({r["n_init"] for r in rows}):
        rs = [r for r in rows if r["n_init"] == n_init]
        floor_w1 = _mean([np.mean(r["floor_big_n"]["w1_over_sd"]) for r in rs])
        floor_ks = _mean([np.mean(r["floor_big_n"]["ks"]) for r in rs])
        lines.append(f"| {n_init} | noise floor (8192 i.i.d. draws from (e)) | {floor_w1:.3f} | "
                     f"{floor_ks:.3f} | | | | | | | |")
        for opt in ["aligned", "per_sample", "per_sample_eq", "moment", "point"]:
            big = [b for r in rs for b in r["options"][opt]["big"]]
            typ = [t for r in rs for t in r["options"][opt]["typical"]]
            w1 = _mean([np.mean(b["w1_over_sd"]) for b in big])
            ks = _mean([np.mean(b["ks"]) for b in big])
            sdr = _mean([np.mean(b["sd_ratio"]) for b in big])
            q05 = _mean([np.mean(np.abs(np.array(b["quantile_err_over_sd"])[:, 0])) for b in big])
            q95 = _mean([np.mean(np.abs(np.array(b["quantile_err_over_sd"])[:, 4])) for b in big])
            rel = _mean([t["mean_rel_err_sig"] for t in typ])
            sp = _mean([t["spearman"] for t in typ])
            reg = _mean([t["argmax_regret"] for t in typ])
            same = _mean([t["same_argmax"] for t in typ])
            name = LABELS[opt] + (" (1024 base samples)" if opt == "per_sample_eq" else "")
            dist = (f"{w1:.3f} | {ks:.3f} | {sdr:.3f} | {q05:.3f} | {q95:.3f}" if opt != "per_sample_eq"
                    else "same as (b) | | | |")
            lines.append(f"| {n_init} | {name} | {dist} | {rel:.3f} | {sp:.3f} | {reg:.4f} | {same:.2f} |")
    lines += ["", "Autograd, determinism and `optimize_acqf` (LogEI, q = 1, 4 restarts, 64 raw samples), "
              "mean over the 6 fits. `EI_e(x*) / best` is the outer-product EI at each option's "
              "optimizer, divided by the best value any option found on that fit.", "",
              "| option | configurations | max \\|grad - finite diff\\| / scale | deterministic | "
              "optimize_acqf seconds | EI_e(x*) / best |", "|---|---|---|---|---|---|"]
    for opt in ["aligned", "per_sample", "moment", "point", "outer"]:
        a = [r["autograd"][opt] for r in rows]
        best = [max(r["autograd"][o]["ei_ref_at_x_opt"] for o in r["autograd"]) for r in rows]
        ratio = _mean([x["ei_ref_at_x_opt"] / b for x, b in zip(a, best)])
        lines.append(f"| {LABELS[opt]} | {a[0]['configs']} | {max(x['grad_fd_max_abs_err_over_scale'] for x in a):.1e} | "
                     f"{all(x['deterministic'] for x in a)} | {_mean([x['optimize_seconds'] for x in a]):.1f} | "
                     f"{ratio:.4f} |")
    return "\n".join(lines) + "\n"


def fig_distribution(rows: list[dict]) -> None:
    """W1/sd and KS per option, one panel per n_init, with the noise floor."""
    n_inits = sorted({r["n_init"] for r in rows})
    fig, axes = plt.subplots(1, len(n_inits), figsize=(4.2 * len(n_inits), 2.9), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, n_init in zip(axes, n_inits):
        rs = [r for r in rows if r["n_init"] == n_init]
        floor = _mean([np.mean(r["floor_big_n"]["w1_over_sd"]) for r in rs])
        vals, errs = [], []
        for opt in OPTIONS:
            per_fit = [np.mean([np.mean(b["w1_over_sd"]) for b in r["options"][opt]["big"]]) for r in rs]
            vals.append(np.mean(per_fit))
            errs.append(np.std(per_fit) / math.sqrt(len(per_fit)))
        x = np.arange(len(OPTIONS))
        ax.bar(x, vals, width=0.6, color=[COLORS[o] for o in OPTIONS], edgecolor="white", linewidth=2,
               yerr=errs, error_kw={"ecolor": INK2, "elinewidth": 1, "capsize": 3})
        for xi, v in zip(x, vals):
            ax.text(xi, v + 0.012, f"{v:.3f}", ha="center", va="bottom", color=INK, fontsize=8)
        ax.axhline(floor, color=INK2, lw=1, ls="--")
        ax.text(len(OPTIONS) - 0.42, floor, "noise\nfloor", ha="left", va="center", color=INK2, fontsize=7.5,
                clip_on=False)
        ax.set_xticks(x, ["(a)\naligned", "(b)\nper sample", "(c)\nmoment", "(d)\npoint"])
        ax.set_title(f"n_init = {n_init} (3 designs)")
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("W1 distance to (e) / sd of (e)")
    fig.suptitle("Final-output distribution vs. the 4096-configuration outer product", color=INK, fontsize=10,
                 y=1.04)
    fig.savefig(FIG / "mcmc_distribution_error.png")
    plt.close(fig)


def fig_quantile_errors(rows: list[dict]) -> None:
    """Quantile function error vs. (e) at the three test points where (d) is worst."""
    r = ([x for x in rows if x["n_init"] == 8 and x["rep"] == 0] or rows)[0]
    q = r["quantiles_first8"]
    u = np.array(q["levels"])
    ref = np.array(q["outer"])
    sd = np.array(r["reference"]["sd"][:8])
    worst = np.argsort(-np.abs((np.array(q["point"]) - ref) / sd[:, None]).mean(1))[:3]
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 2.9), sharey=True)
    for ax, i in zip(axes, worst):
        for opt in OPTIONS:
            ax.plot(u, (np.array(q[opt][i]) - ref[i]) / sd[i], color=COLORS[opt], lw=2, label=LABELS[opt])
        ax.axhline(0, color=AXIS, lw=1)
        ax.set_title(f"test point {i}\nsd {sd[i]:.3f}, skew {r['reference']['skew'][i]:.2f}", fontsize=8.5)
        ax.set_xlabel("quantile level")
    axes[0].set_ylabel("(quantile - outer-product quantile) / sd")
    axes[-1].legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=8)
    fig.suptitle(f"Where the options miss: quantile errors of the final output (n_init = {r['n_init']}, "
                 f"design {r['rep']})", color=INK, fontsize=10, y=1.06)
    fig.savefig(FIG / "mcmc_quantile_errors.png")
    plt.close(fig)


def fig_ei_agreement(rows: list[dict]) -> None:
    opts = ["aligned", "per_sample", "per_sample_eq", "moment", "point"]
    fig, axes = plt.subplots(1, len(opts), figsize=(2.3 * len(opts), 2.6), sharex=True, sharey=True)
    for ax, opt in zip(axes, opts):
        for r in rows:
            ref = np.array(r["reference"]["ei"])
            est = np.array(r["options"][opt]["typical"][0]["ei"])
            top = ref.max()
            ax.scatter(ref / top, est / top, s=8, color=COLORS[opt], alpha=0.5, linewidths=0)
        ax.plot([0, 1.3], [0, 1.3], color=INK2, lw=1)
        title = "(b) one draw per MC sample,\n1024 base samples (cost of (a))" if opt == "per_sample_eq" else LABELS[opt]
        ax.set_title(title, fontsize=8)
        ax.set_xlabel("EI, outer product (/ max)")
        ax.set_xlim(0, 1.3)
        ax.set_ylim(0, 1.3)
    axes[0].set_ylabel("EI, option (/ max of outer)")
    fig.suptitle(f"Expected improvement at 256 candidates, 128 base samples ({len(rows)} fits pooled)",
                 color=INK, fontsize=10, y=1.08)
    fig.savefig(FIG / "mcmc_ei_agreement.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Scaling
# ---------------------------------------------------------------------------


def fig_scaling(cells: list[dict]) -> str:
    ok = [c for c in cells if "seconds" in c]
    fig, axes = plt.subplots(2, 2, figsize=(8.6, 5.6))
    Ms = sorted({c["M"] for c in ok})
    Ks = sorted({c["K"] for c in ok})
    M_fix = 8 if 8 in Ms else Ms[len(Ms) // 2]
    K_fix = 4 if 4 in Ks else Ks[len(Ks) // 2]
    modes = ["aligned", "per_sample", "moment", "point", "outer"]
    for col, (key, fixed_key, fixed) in enumerate([("K", "M", M_fix), ("M", "K", K_fix)]):
        for row, metric in enumerate(["seconds", "peak_rss_increase_mb"]):
            ax = axes[row, col]
            for mode in modes:
                pts = sorted((c[key], c[metric]) for c in ok if c["mode"] == mode and c[fixed_key] == fixed)
                if not pts:
                    continue
                xs, ys = zip(*pts)
                ys = [max(y, 1e-3) for y in ys]
                ax.plot(xs, ys, color=COLORS[mode], lw=2, marker="o", ms=4, label=LABELS[mode])
            ax.set_yscale("log")
            if key == "M":
                ax.set_xscale("log", base=2)
            ax.set_xlabel("number of nodes K (chain)" if key == "K" else "MCMC draws per node M")
            ax.set_ylabel("forward + backward seconds" if metric == "seconds" else "peak RSS increase (MB)")
            ax.set_title(f"{'M' if key == 'K' else 'K'} = {fixed}", fontsize=9)
    handles = {}
    for ax in axes.flat:
        for h, lab in zip(*ax.get_legend_handles_labels()):
            handles.setdefault(lab, h)
    order = [LABELS[m] for m in modes if LABELS[m] in handles]
    axes[0, 1].legend([handles[k] for k in order], order, loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=8)
    # where (e) stopped: the first K at M_fix whose cell ran out of memory or was skipped
    stop = sorted(c["K"] for c in cells if c["mode"] == "outer" and c["M"] == M_fix and "seconds" not in c)
    if stop:
        axes[1, 0].annotate(f"(e) out of memory from K = {stop[0]}\n({M_fix}^{stop[0]} configurations, 6 GB cap)",
                            xy=(0.98, 0.04), xycoords="axes fraction", ha="right", va="bottom",
                            fontsize=7.5, color=INK2)
    fig.suptitle("Cost of one network qLogEI evaluation (32 candidates, 128 base samples)", color=INK, fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "mcmc_scaling.png")
    plt.close(fig)
    skipped = sorted({(c["K"], c["M"]) for c in cells if c.get("skipped") or c.get("failed")})
    lines = ["### Runtime and memory (synthetic draws, chain DAG, 32 candidates, 128 base samples)", "",
             "| M | K | " + " | ".join(LABELS[m] for m in modes) + " |", "|---|---|" + "---|" * len(modes)]
    for M in Ms:
        for K in Ks:
            row = []
            for mode in modes:
                c = [x for x in cells if x["mode"] == mode and x["M"] == M and x["K"] == K]
                if not c:
                    row.append("")
                elif "seconds" in c[0]:
                    row.append(f"{c[0]['seconds']:.3f} s, {c[0]['peak_rss_increase_mb']:.0f} MB")
                elif "failed" in c[0]:
                    why = "out of memory" if "memory" in c[0]["failed"] else c[0]["failed"]
                    n = c[0].get("configs")
                    row.append(f"{why} ({n} configs)" if n else why)
                else:
                    row.append(f"not run ({c[0].get('configs')} configs)")
            lines.append(f"| {M} | {K} | " + " | ".join(row) + " |")
    if skipped:
        caps = sorted({c["failed"].split("memory cap ")[1].split(")")[0]
                       for c in cells if "memory cap" in c.get("failed", "")})
        lines += ["", f"Out of memory: the cell's own process was killed at its memory cap ({', '.join(caps)}). "
                  "Not run: (e) cells with more than 4096 configurations."]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Step 3: batches
# ---------------------------------------------------------------------------


def _step_curve(hist: list[dict], xkey: str, ykey: str, grid: np.ndarray) -> np.ndarray:
    xs = np.array([h[xkey] for h in hist])
    ys = np.array([h[ykey] for h in hist])
    out = np.full(grid.shape, np.nan)
    for i, g in enumerate(grid):
        idx = np.where(xs <= g)[0]
        if len(idx):
            out[i] = ys[idx[-1]]
    return out


def batch_tables_and_figs(runs: list[dict]) -> str:
    fams = [f for f in ["eifn", "pkgfn"] if any(r["family"] == f for r in runs)]
    metric = {"eifn": "regret_best_observed", "pkgfn": "regret_recommended"}
    fig, axes = plt.subplots(2, len(fams), figsize=(4.4 * len(fams), 6.0), squeeze=False)
    lines = ["### Batches (q = 3), MC pending points vs. fantasy models", "",
             "| family | method | seeds | final cost | final regret (mean +- SE) | regret at the "
             "common final cost | acquisition s per batch | NUTS fit s per batch | wall-clock s after the initial fit |",
             "|---|---|---|---|---|---|---|---|---|"]
    for col, fam in enumerate(fams):
        rs = [r for r in runs if r["family"] == fam]
        ykey = metric[fam]
        cmax = min(max(h["cost"] for h in r["history"]) for r in rs)
        cmin = min(r["history"][0]["cost"] for r in rs)
        for method in ["pending", "fantasy", "pending_log"]:
            mr = [r for r in rs if r["method"] == method]
            if not mr:
                continue
            # wall-clock after the initial NUTS fit, which every method of a seed shares;
            # each method's curves run to the end of its shortest run
            for r in mr:
                for h in r["history"]:
                    h["wall_after_init"] = h["wall"] - r["history"][0]["wall"]
            c_end = min(r["history"][-1]["cost"] for r in mr)
            w_end = min(r["history"][-1]["wall_after_init"] for r in mr)
            # 3% past the end, so the last batch's level shows as a step, not an edge
            grids = [("cost", np.linspace(cmin, c_end + 0.03 * (c_end - cmin), 300)),
                     ("wall_after_init", np.linspace(0, 1.03 * w_end, 300))]
            for row, (xkey, grid) in enumerate(grids):
                curves = np.array([_step_curve(r["history"], xkey, ykey, grid) for r in mr])
                m = np.nanmean(curves, 0)
                se = np.nanstd(curves, 0) / math.sqrt(len(mr))
                ax = axes[row, col]
                ax.plot(grid, m, color=COLORS[method], lw=2,
                        label=f"{LABELS[method]} ({len(mr)} seed{'s' if len(mr) > 1 else ''})")
                lo = np.maximum(m - se, 0.5 * m) if fam == "eifn" else m - se  # log axis for EIFN
                ax.fill_between(grid, lo, m + se, color=COLORS[method], alpha=0.18, linewidth=0)
                if fam == "eifn":
                    ax.set_yscale("log")
            final = [r["history"][-1][ykey] for r in mr]
            at_c = [_step_curve(r["history"], "cost", ykey, np.array([cmax]))[0] for r in mr]
            acq = _mean([h["acq_seconds"] for r in mr for h in r["history"][1:]])
            fit = _mean([h["fit_seconds"] for r in mr for h in r["history"][1:]])
            wall = _mean([r["history"][-1]["wall_after_init"] for r in mr])
            lines.append(f"| {fam.upper() if fam == 'eifn' else 'pKGFN'} | {LABELS[method]} | {len(mr)} | "
                         f"{_mean([r['history'][-1]['cost'] for r in mr]):.0f} | {np.mean(final):.4f} +- "
                         f"{np.std(final) / math.sqrt(len(final)):.4f} | {np.mean(at_c):.4f} | {acq:.1f} | "
                         f"{fit:.1f} | {wall:.0f} |")
        name = "EIFN (best observed)" if fam == "eifn" else "pKGFN (recommended point)"
        axes[0, col].set_title(name)
        axes[0, col].set_xlabel("cumulative cost (full evaluation = 70)")
        axes[1, col].set_xlabel("wall-clock seconds after the initial fit (NUTS + acquisition)")
        for row in range(2):
            axes[row, col].set_ylabel("simple regret")
        axes[0, col].legend(fontsize=8)
    fig.suptitle("Manu benchmark, SAAS nodes with aligned draws (C = 8), mean +- 1 SE", color=INK, fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "mcmc_batch_regret.png")
    plt.close(fig)
    # paired difference per seed
    lines += ["", "Paired differences per seed at the common final cost:", ""]
    for fam in fams:
        rs = [r for r in runs if r["family"] == fam]
        cmax = min(max(h["cost"] for h in r["history"]) for r in rs)
        by_seed = {}
        for r in rs:
            by_seed.setdefault(r["seed"], {})[r["method"]] = _step_curve(
                r["history"], "cost", metric[fam], np.array([cmax]))[0]
        d = [v["fantasy"] - v["pending"] for v in by_seed.values() if "fantasy" in v and "pending" in v]
        if d:
            lines.append(f"- {fam.upper() if fam == 'eifn' else 'pKGFN'}: mean {np.mean(d):+.4f}, SE "
                         f"{np.std(d) / math.sqrt(len(d)):.4f}, fantasy better in "
                         f"{sum(x < 0 for x in d)} of {len(d)} seeds, tied in {sum(x == 0 for x in d)}")
        d = [v["pending_log"] - v["pending"] for v in by_seed.values() if "pending_log" in v and "pending" in v]
        if d:
            lines.append(f"- {fam.upper()}, rerun with the qLogEI fix minus the recorded MC pending runs: mean "
                         f"{np.mean(d):+.4f}, SE {np.std(d) / math.sqrt(len(d)):.4f}, rerun better in "
                         f"{sum(x < 0 for x in d)} of {len(d)} seeds, tied in {sum(x == 0 for x in d)}")
    # Wilson et al. greedy check and the tower-property check
    wil = [w for r in runs if r["family"] == "eifn" and r["method"] == "pending" for w in r.get("wilson", [])]
    if wil:
        ratios = np.array([w["ratio"] for w in wil if w["ratio"] is not None])
        fig, ax = plt.subplots(figsize=(4.6, 2.8))
        ax.hist(ratios, bins=np.linspace(min(0.6, ratios.min()), max(1.05, ratios.max()), 30),
                color=COLORS["aligned"], edgecolor="white", linewidth=1)
        ax.axvline(1 - 1 / math.e, color=INK2, ls="--", lw=1)
        ax.text(1 - 1 / math.e, ax.get_ylim()[1] * 0.9, " 1 - 1/e", color=INK2, fontsize=8)
        ax.set_xlabel("qEI(greedy batch) / qEI(best joint batch)")
        ax.set_ylabel("EIFN batches")
        ax.set_title(f"Sequential greedy vs. joint optimization (q = 3, {len(ratios)} batches)", fontsize=9)
        fig.savefig(FIG / "mcmc_wilson_ratio.png")
        plt.close(fig)
        lines += ["", f"Wilson et al. check (EIFN, q = 3, {len(ratios)} batches): greedy / best joint qEI "
                  f"median {np.median(ratios):.3f}, min {ratios.min():.3f}, max {ratios.max():.3f}; "
                  f"below 1 - 1/e = 0.632 in {int((ratios < 1 - 1 / math.e).sum())} batches; greedy beat "
                  f"the joint optimizer from random starts in "
                  f"{sum(w['qei_greedy'] > w['qei_joint_random_starts'] for w in wil)} of {len(wil)} batches."]
        low = [w for w in wil if w["ratio"] is not None and w["ratio"] < 1 - 1 / math.e]
        if low:
            q = len(next(r for r in runs if r["family"] == "eifn")["history"][1]["X"])
            missed = sum(w["qei_joint"] > q * w["ei_first"] for w in low)
            lines.append(f"In {missed} of the {len(low)} batches below 1 - 1/e, qEI(best joint batch) > q * EI(first "
                         f"greedy point); since qEI(batch) <= sum of the points' EI, the joint batch has a point with "
                         f"higher EI than the first greedy pick, so the greedy step's optimizer missed the maximizer.")
    eq = [e for r in runs if r["family"] == "eifn" and r["method"] == "fantasy" for e in r.get("equivalence", [])]
    if eq:
        lines += ["", f"Tower-property check (EIFN, first fantasy step, {len(eq)} seeds, 128 random x): "
                  f"corr(joint qEI, fantasy EI) median {np.median([e['equiv_corr'] for e in eq]):.3f}; "
                  f"mean(joint - fantasy) / EI(x_p) median "
                  f"{np.median([e['equiv_diff_mean'] / e['equiv_ei_pending'] for e in eq]):.3f}; "
                  f"sd(joint - fantasy) / sd(joint) median "
                  f"{np.median([e['equiv_diff_sd'] / max(e['equiv_joint_sd'], 1e-12) for e in eq]):.3f}."]
    return "\n".join(lines) + "\n"


def kg_check_table_and_fig(recs: list[dict]) -> str:
    """pKGFN: knowledge gradient with joint fantasies (MC pending) vs. nested fantasy models."""
    keys = [k for k in recs[0] if k.startswith("F")]
    fig, axes = plt.subplots(1, len(keys), figsize=(4.2 * len(keys), 3.6), squeeze=False)
    lines = ["### pKGFN: joint fantasies (MC pending) vs. nested fantasy models", "",
             f"Knowledge gradient of every node-0 and node-2 candidate on each seed's initial fit, "
             f"with the best node-0 evaluation pending ({len(recs)} seeds).", "",
             "| fantasies (candidate, pending) | corr (median) | mean \\|diff\\| / mean \\|KG\\| (median) | "
             "same argmax | seconds per seed, MC pending | seconds per seed, fantasy models |",
             "|---|---|---|---|---|---|"]
    node_colors = {0: "#00b894", 2: "#f2a600"}
    for col, key in enumerate(keys):
        F, Fp = key[1:].split("_Fp")
        ax = axes[0, col]
        lo, hi = np.inf, -np.inf
        for node, marker in [(0, "o"), (2, "^")]:
            a = np.concatenate([r[key][f"pending_node{node}"]["kg"] for r in recs])
            b = np.concatenate([r[key][f"fantasy_node{node}"]["kg"] for r in recs])
            lo, hi = min(lo, a.min(), b.min()), max(hi, a.max(), b.max())
            ax.scatter(a, b, s=24, marker=marker, color=node_colors[node], edgecolor="white", linewidth=0.5,
                       label=f"node {node} candidates", zorder=3)
        ax.plot([lo, hi], [lo, hi], color=INK2, ls="--", lw=1, zorder=2)
        ax.xaxis.set_major_locator(plt.MaxNLocator(5))
        ax.yaxis.set_major_locator(plt.MaxNLocator(6))
        ax.set_xlabel("KG, MC pending (joint fantasies)")
        ax.set_ylabel("KG, fantasy models (nested)")
        ax.set_title(f"{F} fantasies per candidate, {Fp} per pending point", fontsize=9)
        ax.legend(fontsize=8, loc="upper left")
        sec = lambda m: _mean([r[key][f"{m}_node0"]["seconds"] + r[key][f"{m}_node2"]["seconds"] for r in recs])
        lines.append(f"| {F}, {Fp} | {np.median([r[key]['corr'] for r in recs]):.3f} | "
                     f"{np.median([r[key]['mean_abs_diff_over_mean_abs'] for r in recs]):.3f} | "
                     f"{sum(r[key]['same_argmax'] for r in recs)} of {len(recs)} | {sec('pending'):.1f} | "
                     f"{sec('fantasy'):.1f} |")
    fig.tight_layout()
    fig.savefig(FIG / "mcmc_kg_check.png")
    plt.close(fig)
    return "\n".join(lines) + "\n"


def pkgfn_final_table(recs: list[dict]) -> str:
    """pKGFN final recommendations, rebuilt and refined (``mcmc_batch.py pkgfn-final``)."""
    by = {}
    for r in recs:
        by.setdefault(r["method"], {})[r["seed"]] = r
    lines = ["### pKGFN final recommendation, refined with L-BFGS-B", "",
             "| method | seeds | final cost | regret, 1024-point grid (as recorded) | regret, refined | rebuilt models reproduce the recorded regret |",
             "|---|---|---|---|---|---|"]
    for m in ["pending", "fantasy"]:
        rs = list(by.get(m, {}).values())
        if not rs:
            continue
        g = np.array([r["recorded_regret"] for r in rs])
        f = np.array([r["refined_regret"] for r in rs])
        same = sum(abs(r["grid_regret"] - r["recorded_regret"]) < 1e-9 for r in rs)
        lines.append(f"| {LABELS[m]} | {len(rs)} | {_mean([r['cost'] for r in rs]):.0f} | {g.mean():.4f} +- "
                     f"{g.std() / math.sqrt(len(g)):.4f} | {f.mean():.4f} +- {f.std() / math.sqrt(len(f)):.4f} | "
                     f"{same} of {len(rs)} |")
    common = sorted(set(by.get("pending", {})) & set(by.get("fantasy", {})))
    if common:
        d = np.array([by["fantasy"][s]["refined_regret"] - by["pending"][s]["refined_regret"] for s in common])
        lines += ["", f"Paired difference of the refined regret (fantasy minus pending), {len(common)} seeds: mean "
                  f"{d.mean():+.4f}, SE {d.std() / math.sqrt(len(d)):.4f}, fantasy better in {int((d < 0).sum())}, "
                  f"pending better in {int((d > 0).sum())}."]
    return "\n".join(lines) + "\n"


def main() -> None:
    FIG.mkdir(exist_ok=True)
    out = []
    rows = _load("mcmc_compare/compare/compare_*_M8.json")
    if rows:
        fig_distribution(rows)
        fig_quantile_errors(rows)
        fig_ei_agreement(rows)
        out.append(compare_tables(rows))
    sc = RES / "mcmc_compare" / "scaling" / "scaling.jsonl"
    if sc.exists():
        cells = [json.loads(line) for line in sc.read_text().splitlines()]
        out.append(fig_scaling(cells))
    runs = _load("mcmc_batch/*/*_seed*.json")
    # EIFN with MC pending points rerun after the qLogEI smoothing fix (log space)
    for r in _load("mcmc_batch/logspace_qlogei/*/*_seed*.json"):
        r["method"] = "pending_log"
        runs.append(r)
    if runs:
        out.append(batch_tables_and_figs(runs))
    pf = RES / "mcmc_batch" / "pkgfn_final.jsonl"
    if pf.exists():
        out.append(pkgfn_final_table([json.loads(line) for line in pf.read_text().splitlines()]))
    kc = RES / "mcmc_batch" / "kg_check.jsonl"
    if kc.exists():
        out.append(kg_check_table_and_fig([json.loads(line) for line in kc.read_text().splitlines()]))
    (RES / "tables.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
