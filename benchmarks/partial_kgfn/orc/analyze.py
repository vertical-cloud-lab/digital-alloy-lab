"""Tables and figures for the ORC part of issue 343 (step 3 batches and the extensions).

Reads the result files brought back from ORC into ``results/`` next to this script and
writes ``figures/*.png`` and ``results/tables.md``. Run from the repo root::

    python benchmarks/partial_kgfn/orc/analyze.py all

Statistics. Every method of a seed shares its initial design and initial NUTS fit, so
methods are compared seed by seed: intervals are percentile bootstraps over seeds
(2000 resamples), resampling the same seeds for every curve, and differences are
bootstrapped as paired per-seed differences. Regret is the simple regret ``f* - f``
(EIFN: best observed final output; pKGFN: the true value at its recommended point,
since a partial evaluation yields no final output). Curves average ``log10(regret)``
(floored at 1e-6), i.e. a geometric mean, because regret spans several decades.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
FIG = HERE / "figures"
FLOOR = 1e-6
B = 2000
RNG = np.random.default_rng(343)
QS = [1, 2, 4, 8]
FULL = 70.0  # cost of one full evaluation (5 + 10 + 10 + 45)
INIT_COST = 8 * FULL

# palette: the validated reference categorical slots (dataviz skill), fixed order
BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
GRAY = "#8c8c8c"
Q_RAMP = {1: "#84b9f3", 2: "#338ced", 4: "#1b64be", 8: "#0e3d7e"}  # ordinal blue, light to dark
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"


def style(ax):
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbbbbb")
    ax.tick_params(colors=TEXT2, labelsize=8)
    ax.xaxis.label.set_color(TEXT2)
    ax.yaxis.label.set_color(TEXT2)


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------


def load_step3(root: Path) -> dict:
    """``runs[(family, q, method, nodes)][seed] = record``."""
    runs: dict = defaultdict(dict)
    for p in sorted(root.glob("*/q*/*_seed*.json")):
        r = json.loads(p.read_text())
        runs[(r["family"], r["q"], r["method"], r.get("nodes", "saas"))][r["seed"]] = r
    return runs


def regret_key(family: str) -> str:
    return "regret_best_observed" if family == "eifn" else "regret_recommended"


def step_at(xs: np.ndarray, ys: np.ndarray, grid: np.ndarray, hold: bool) -> np.ndarray:
    """Value of the last point with ``x <= grid``; NaN past the last point unless ``hold``."""
    idx = np.searchsorted(xs, grid, side="right") - 1
    out = np.where(idx >= 0, ys[np.clip(idx, 0, None)], np.nan)
    if not hold:
        out = np.where(grid > xs[-1] + 1e-9, np.nan, out)
    return out


def curve(rec: dict, family: str, grid: np.ndarray, axis: str, key: str | None = None) -> np.ndarray:
    h = rec["history"]
    key = key or regret_key(family)
    y = np.log10(np.maximum([e[key] for e in h], FLOOR))
    if axis == "cost":
        x = np.array([e["cost"] for e in h], dtype=float)
        # a run that stopped early (time cap) has no value past its last cost; a run that
        # spent its whole budget keeps its final regret
        hold = not rec.get("truncated", False)
        return step_at(x, y, grid, hold=hold)
    x = np.array([e["wall"] for e in h], dtype=float)
    x = x - x[0]  # wall-clock after the shared initial fit
    return step_at(x, y, grid, hold=True)


def boot_mean(M: np.ndarray, idx: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Mean over seeds (rows) and its percentile bootstrap interval; ``idx`` is B x n."""
    mean = np.nanmean(M, axis=0)
    bs = np.nanmean(M[idx], axis=1)  # B x grid
    lo, hi = np.nanpercentile(bs, [2.5, 97.5], axis=0)
    return mean, lo, hi


def seeds_common(runs: dict, keys: list) -> list[int]:
    s = None
    for k in keys:
        ks = set(runs.get(k, {}).keys())
        s = ks if s is None else s & ks
    return sorted(s or [])


# ---------------------------------------------------------------------------
# Step 3
# ---------------------------------------------------------------------------


def step3(runs: dict, lines: list[str]) -> None:
    import matplotlib.pyplot as plt

    cost_grid = np.arange(INIT_COST, INIT_COST + 24 * FULL + 1, 10.0)
    fams = ["eifn", "pkgfn"]
    names = {"eifn": "EIFN", "pkgfn": "pKGFN"}
    lines.append("## Step 3: q-batches, MC pending points vs. fantasy models\n")
    for fam in fams:
        keys = [(fam, 1, "pending", "saas")] + [(fam, q, m, "saas") for q in QS[1:] for m in ("pending", "fantasy")]
        seeds = seeds_common(runs, keys)
        lines.append(f"**{names[fam]}**: {len(seeds)} seeds with every run finished.\n")
        if not seeds:
            continue
        idx = RNG.integers(0, len(seeds), size=(B, len(seeds)))
        # table: final regret, wall-clock, acquisition and NUTS time per batch
        lines.append("| q | method | final regret, geometric mean [95% CI] | median | mean regret | wall-clock to spend the budget, s | acquisition s per batch | NUTS s per batch | batches | truncated |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|")
        for k in keys:
            rs = [runs[k][s] for s in seeds]
            fin = np.array([curve(r, fam, cost_grid[-1:], "cost")[0] for r in rs])
            raw = 10 ** fin
            bs = fin[idx].mean(1)
            lo, hi = np.percentile(bs, [2.5, 97.5])
            wall = np.array([r["history"][-1]["wall"] - r["history"][0]["wall"] for r in rs])
            acq = np.mean([np.mean([e["acq_seconds"] for e in r["history"][1:]]) for r in rs])
            fit = np.mean([np.mean([e["fit_seconds"] for e in r["history"][1:]]) for r in rs])
            nb = np.mean([len(r["history"]) - 1 for r in rs])
            tr = sum(bool(r.get("truncated")) for r in rs)
            lines.append(f"| {k[1]} | {k[2] if k[1] > 1 else 'sequential'} | {10 ** fin.mean():.2e} [{10 ** lo:.2e}, {10 ** hi:.2e}] | "
                         f"{np.median(raw):.2e} | {raw.mean():.4f} | {wall.mean():.0f} | {acq:.1f} | {fit:.1f} | {nb:.1f} | {tr} |")
        lines.append("")
        # paired differences pending - fantasy
        lines.append(f"Paired difference, MC pending points minus fantasy models, in log10 regret (negative: pending is better), {names[fam]}:\n")
        lines.append("| q | at cost 1260 (10 evaluations' worth after the design) | at the full budget (2240) | seeds where pending is better at 2240 | wall-clock ratio pending / fantasy |")
        lines.append("|---|---|---|---|---|")
        for q in QS[1:]:
            a = [runs[(fam, q, "pending", "saas")][s] for s in seeds]
            f = [runs[(fam, q, "fantasy", "saas")][s] for s in seeds]
            cells = []
            for c in (INIT_COST + 10 * FULL, cost_grid[-1]):
                d = np.array([curve(x, fam, np.array([c]), "cost")[0] - curve(y, fam, np.array([c]), "cost")[0]
                              for x, y in zip(a, f)])
                ok = ~np.isnan(d)
                bs = np.array([np.nanmean(d[i]) for i in idx])
                lo, hi = np.nanpercentile(bs, [2.5, 97.5])
                cells.append(f"{np.nanmean(d):+.3f} [{lo:+.3f}, {hi:+.3f}] (n={ok.sum()})")
            dfin = np.array([curve(x, fam, cost_grid[-1:], "cost")[0] - curve(y, fam, cost_grid[-1:], "cost")[0]
                             for x, y in zip(a, f)])
            better = int((dfin < -1e-12).sum())
            ties = int((np.abs(dfin) <= 1e-12).sum())
            wr = np.array([(x["history"][-1]["wall"] - x["history"][0]["wall"]) /
                           max(1e-9, y["history"][-1]["wall"] - y["history"][0]["wall"]) for x, y in zip(a, f)])
            lines.append(f"| {q} | {cells[0]} | {cells[1]} | {better} of {len(seeds)} ({ties} ties) | {np.exp(np.log(wr).mean()):.2f} |")
        lines.append("")

    # Figure 1: regret vs cost, pending vs fantasy, per q (rows: family)
    for axis, fname, xlabel in (("cost", "orc_step3_regret_cost.png", "cumulative cost"),
                                ("wall", "orc_step3_regret_wall.png", "wall-clock after the initial fit (s, one core per run)")):
        fig, axes = plt.subplots(2, 3, figsize=(11, 6.2), sharey="row")
        for i, fam in enumerate(fams):
            keys = [(fam, 1, "pending", "saas")] + [(fam, q, m, "saas") for q in QS[1:] for m in ("pending", "fantasy")]
            seeds = seeds_common(runs, keys)
            if not seeds:
                continue
            idx = RNG.integers(0, len(seeds), size=(B, len(seeds)))
            if axis == "cost":
                grid = cost_grid
            else:
                tmax = max(runs[k][s]["history"][-1]["wall"] - runs[k][s]["history"][0]["wall"] for k in keys for s in seeds)
                grid = np.geomspace(10, tmax, 300)
            ref = np.array([curve(runs[(fam, 1, "pending", "saas")][s], fam, grid, axis) for s in seeds])
            for j, q in enumerate(QS[1:]):
                ax = axes[i, j]
                style(ax)
                m, lo, hi = boot_mean(ref, idx)
                ax.plot(grid, m, color=GRAY, lw=1.2, label="q = 1 (sequential)")
                for meth, col, ls in (("pending", BLUE, "-"), ("fantasy", ORANGE, "--")):
                    M = np.array([curve(runs[(fam, q, meth, "saas")][s], fam, grid, axis) for s in seeds])
                    m, lo, hi = boot_mean(M, idx)
                    ax.fill_between(grid, lo, hi, color=col, alpha=0.15, lw=0)
                    ax.plot(grid, m, color=col, lw=2, ls=ls,
                            label="MC pending points" if meth == "pending" else "fantasy models")
                if axis == "wall":
                    ax.set_xscale("log")
                ax.set_title(f"{names[fam]}, q = {q}", fontsize=9, color=TEXT, loc="left")
                if j == 0:
                    ax.set_ylabel("log10 simple regret\n(mean over seeds, 95% CI)", fontsize=8)
                if i == 1:
                    ax.set_xlabel(xlabel, fontsize=8)
        axes[0, 0].legend(fontsize=7, frameon=False, loc="lower left")
        fig.tight_layout()
        FIG.mkdir(exist_ok=True)
        fig.savefig(FIG / fname, dpi=150)
        plt.close(fig)

    # Figure 2: effect of q (pending), cost and wall-clock
    fig, axes = plt.subplots(2, 2, figsize=(9, 6.2), sharey="row")
    for i, fam in enumerate(fams):
        keys = [(fam, q, "pending", "saas") for q in QS]
        seeds = seeds_common(runs, keys)
        if not seeds:
            continue
        idx = RNG.integers(0, len(seeds), size=(B, len(seeds)))
        tmax = max(runs[k][s]["history"][-1]["wall"] - runs[k][s]["history"][0]["wall"] for k in keys for s in seeds)
        for j, (axis, grid) in enumerate((("cost", cost_grid), ("wall", np.geomspace(10, tmax, 300)))):
            ax = axes[i, j]
            style(ax)
            for q in QS:
                M = np.array([curve(runs[(fam, q, "pending", "saas")][s], fam, grid, axis) for s in seeds])
                m, lo, hi = boot_mean(M, idx)
                ax.fill_between(grid, lo, hi, color=Q_RAMP[q], alpha=0.12, lw=0)
                ax.plot(grid, m, color=Q_RAMP[q], lw=2, label=f"q = {q}")
            if axis == "wall":
                ax.set_xscale("log")
            ax.set_title(f"{names[fam]}, MC pending points, by q", fontsize=9, color=TEXT, loc="left")
            if j == 0:
                ax.set_ylabel("log10 simple regret\n(mean over seeds, 95% CI)", fontsize=8)
            if i == 1:
                ax.set_xlabel("cumulative cost" if axis == "cost" else "wall-clock after the initial fit (s)", fontsize=8)
    axes[0, 0].legend(fontsize=7, frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(FIG / "orc_step3_by_q.png", dpi=150)
    plt.close(fig)


def saasbo(runs: dict, lines: list[str]) -> None:
    import matplotlib.pyplot as plt

    cost_grid = np.arange(INIT_COST, INIT_COST + 24 * FULL + 1, 10.0)
    names = {"eifn": "EIFN", "pkgfn": "pKGFN"}
    variants = [("saas", "SAAS draws, (a) aligned", BLUE, "-"), ("point", "median point estimate (d)", AQUA, "-."),
                ("map", "MAP GP, same kernel", ORANGE, "--")]
    lines.append("## SAASBO extension: fully Bayesian nodes vs. point estimates (q = 1)\n")
    lines.append("| family | node GPs | seeds | final regret, geometric mean [95% CI] | paired difference vs. SAAS draws, log10 [95% CI] | seeds better than SAAS draws | wall-clock, s |")
    lines.append("|---|---|---|---|---|---|---|")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for i, fam in enumerate(["eifn", "pkgfn"]):
        keys = [(fam, 1, "pending", v[0]) for v in variants]
        seeds = seeds_common(runs, keys)
        ax = axes[i]
        style(ax)
        if not seeds:
            continue
        idx = RNG.integers(0, len(seeds), size=(B, len(seeds)))
        base = np.array([curve(runs[keys[0]][s], fam, cost_grid[-1:], "cost")[0] for s in seeds])
        for (v, label, col, ls), k in zip(variants, keys):
            M = np.array([curve(runs[k][s], fam, cost_grid, "cost") for s in seeds])
            m, lo, hi = boot_mean(M, idx)
            ax.fill_between(cost_grid, lo, hi, color=col, alpha=0.15, lw=0)
            ax.plot(cost_grid, m, color=col, lw=2, ls=ls, label=label)
            fin = M[:, -1]
            bs = fin[idx].mean(1)
            flo, fhi = np.percentile(bs, [2.5, 97.5])
            d = fin - base
            dbs = d[idx].mean(1)
            dlo, dhi = np.percentile(dbs, [2.5, 97.5])
            wall = np.mean([runs[k][s]["history"][-1]["wall"] - runs[k][s]["history"][0]["wall"] for s in seeds])
            dcell = "" if v == "saas" else f"{d.mean():+.3f} [{dlo:+.3f}, {dhi:+.3f}]"
            bcell = "" if v == "saas" else f"{int((d < -1e-12).sum())} of {len(seeds)}"
            lines.append(f"| {names[fam]} | {label} | {len(seeds)} | {10 ** fin.mean():.2e} [{10 ** flo:.2e}, {10 ** fhi:.2e}] | {dcell} | {bcell} | {wall:.0f} |")
        ax.set_title(f"{names[fam]}, q = 1", fontsize=9, color=TEXT, loc="left")
        ax.set_xlabel("cumulative cost", fontsize=8)
        if i == 0:
            ax.set_ylabel("log10 simple regret\n(mean over seeds, 95% CI)", fontsize=8)
    axes[0].legend(fontsize=7, frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(FIG / "orc_saasbo_variants.png", dpi=150)
    plt.close(fig)
    lines.append("")


# ---------------------------------------------------------------------------
# Scaling
# ---------------------------------------------------------------------------


def scaling(lines: list[str]) -> None:
    import matplotlib.pyplot as plt

    rows = []
    for p in sorted((RES / "scaling").glob("scaling_M*.jsonl")):
        rows += [json.loads(ln) for ln in p.read_text().splitlines() if ln.strip()]
    if not rows:
        return
    modes = [("aligned", "(a) aligned", BLUE), ("per_sample", "(b) per MC sample", ORANGE),
             ("moment", "(c) moment-matched", AQUA), ("point", "(d) point estimate", YELLOW),
             ("outer", "(e) outer product", MAGENTA)]
    Ms = sorted({r["M"] for r in rows})
    Ks = sorted({r["K"] for r in rows})
    get = {(r["mode"], r["K"], r["M"]): r for r in rows}
    lines.append("## Scaling: one network qLogEI forward + backward (32 candidates, 128 base samples, one thread)\n")
    lines.append("Seconds and peak memory increase (GB) per cell; `oom` = failed under the cap, `skip` = more than 2^15 configurations.\n")
    lines.append("| M | K | " + " | ".join(m[1] for m in modes) + " |")
    lines.append("|---|---|" + "---|" * len(modes))
    for M in Ms:
        for K in Ks:
            cells = []
            for mode, _, _ in modes:
                r = get.get((mode, K, M))
                if r is None:
                    cells.append("")
                elif "seconds" in r:
                    cells.append(f"{r['seconds']:.3g} s, {r['peak_rss_increase_mb'] / 1024:.2g} GB")
                elif "skipped" in r:
                    cells.append(f"skip ({r['configs']:.0e})")
                else:
                    cells.append("oom" if ("exit" in r.get("failed", "") or "memory" in r.get("failed", "").lower()) else r.get("failed", "")[:20])
            lines.append(f"| {M} | {K} | " + " | ".join(cells) + " |")
    lines.append("")
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    for col, K in enumerate([4, 6] if 6 in Ks else Ks[-2:]):
        for row, (field, ylabel) in enumerate((("seconds", "seconds per forward + backward"),
                                               ("peak_rss_increase_mb", "peak memory increase (GB)"))):
            ax = axes[row, col]
            style(ax)
            for mode, label, color in modes:
                pts = [(M, get[(mode, K, M)][field]) for M in Ms
                       if (mode, K, M) in get and field in get[(mode, K, M)]]
                if not pts:
                    continue
                x, y = zip(*pts)
                y = np.array(y) / (1024 if field != "seconds" else 1)
                ax.plot(x, y, color=color, lw=2, marker="o", ms=4, label=label)
            ax.set_xscale("log", base=2)
            ax.set_yscale("log")
            ax.set_title(f"chain of K = {K} nodes", fontsize=9, color=TEXT, loc="left")
            ax.set_ylabel(ylabel, fontsize=8)
            if row == 1:
                ax.set_xlabel("MCMC draws per node, M", fontsize=8)
    axes[0, 0].legend(fontsize=7, frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "orc_scaling.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Wilson et al. check
# ---------------------------------------------------------------------------


def wilson(lines: list[str]) -> None:
    import matplotlib.pyplot as plt

    disc = [json.loads(p.read_text()) for p in sorted((RES / "wilson").glob("discrete_seed*.json"))]
    cont = [json.loads(p.read_text()) for p in sorted((RES / "wilson").glob("continuous_seed*.json"))]
    if not disc and not cont:
        return
    bound = 1 - 1 / math.e
    lines.append("## Greedy vs. joint batches (Wilson, Hutter and Deisenroth 2018)\n")
    D = defaultdict(list)
    for d in disc:
        for r in d["records"]:
            if r["ratio"] is not None:
                D[r["q"]].append(r)
    if D:
        lines.append(f"Discrete and exact: {len(disc)} seeds, joint network samples at a fixed candidate set "
                     "(512 paths x 8 configurations), greedy computed exactly and the best batch by enumerating every subset.\n")
        lines.append("| q | candidates | seeds | greedy / best batch: min, median | greedy found the best batch | below 1 - 1/e |")
        lines.append("|---|---|---|---|---|---|")
        for q in sorted(D):
            r = np.array([x["ratio"] for x in D[q]])
            same = sum(x["same_set"] or abs(x["ratio"] - 1) < 1e-12 for x in D[q])
            lines.append(f"| {q} | {D[q][0]['n_cand']} | {len(r)} | {r.min():.4f}, {np.median(r):.4f} | {same} of {len(r)} | {(r < bound).sum()} |")
        lines.append("")
    C = defaultdict(lambda: defaultdict(list))
    Rs = []
    for c in cont:
        Rs = c["settings"]["restarts"]
        for r in c["records"]:
            for R in Rs:
                C[r["q"]][R].append(r[f"R{R}"])
    if C:
        lines.append(f"Continuous, with BoTorch's optimizer: {len(cont)} seeds. Ratio of the greedy batch's qEI to the best batch "
                     "any run found for that seed and q (greedy or joint, any number of restarts), scored with 4096 fresh QMC samples.\n")
        lines.append("| q | restarts | greedy / best: min, median | greedy below 1 - 1/e | joint (same restarts) / best: median | greedy beats joint | greedy s | joint s |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for q in sorted(C):
            for R in Rs:
                xs = C[q][R]
                g = np.array([x["ratio_to_best_any"] for x in xs if x["ratio_to_best_any"] is not None])
                best = np.array([x["greedy"] / x["ratio_to_best_any"] for x in xs if x["ratio_to_best_any"]])
                j = np.array([max(x["joint"], 0.0) for x in xs if x["ratio_to_best_any"]]) / best
                beats = sum(x["greedy"] > x["joint"] for x in xs)
                lines.append(f"| {q} | {R} | {g.min():.3f}, {np.median(g):.3f} | {(g < bound).sum()} of {len(g)} | {np.median(j):.3f} | "
                             f"{beats} of {len(xs)} | {np.mean([x['greedy_seconds'] for x in xs]):.1f} | {np.mean([x['joint_seconds'] for x in xs]):.1f} |")
        lines.append("")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={"width_ratios": [1, 2]})
    ax = axes[0]
    style(ax)
    for i, q in enumerate(sorted(D)):
        r = np.array([x["ratio"] for x in D[q]])
        jitter = (RNG.random(len(r)) - 0.5) * 0.25
        ax.scatter(i + jitter, r, s=14, color=BLUE, edgecolor="white", lw=0.5, zorder=3)
    ax.axhline(bound, color=TEXT2, lw=1, ls=":")
    ax.text(-0.4, bound + 0.01, "1 - 1/e", fontsize=7, color=TEXT2)
    ax.set_xticks(range(len(D)), [f"q = {q}" for q in sorted(D)])
    ax.set_ylim(min(0.55, bound - 0.05), 1.02)
    ax.set_title("discrete, exact: greedy / best batch", fontsize=9, color=TEXT, loc="left")
    ax = axes[1]
    style(ax)
    cols = {R: c for R, c in zip(Rs, [ORANGE, AQUA, BLUE])}
    for i, q in enumerate(sorted(C)):
        for j, R in enumerate(Rs):
            g = np.array([x["ratio_to_best_any"] for x in C[q][R] if x["ratio_to_best_any"] is not None])
            pos = i * (len(Rs) + 1) + j
            jitter = (RNG.random(len(g)) - 0.5) * 0.5
            ax.scatter(pos + jitter, g, s=14, color=cols[R], edgecolor="white", lw=0.5, zorder=3,
                       label=f"{R} restarts" if i == 0 else None)
    ax.axhline(bound, color=TEXT2, lw=1, ls=":")
    ax.set_xticks([i * (len(Rs) + 1) + (len(Rs) - 1) / 2 for i in range(len(C))], [f"q = {q}" for q in sorted(C)])
    ax.set_ylim(min(0.55, bound - 0.05), 1.02)
    ax.set_title("BoTorch greedy (MC pending points) / best batch found", fontsize=9, color=TEXT, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG / "orc_wilson.png", dpi=150)
    plt.close(fig)


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("part", choices=["all", "step3", "scaling", "wilson"], nargs="?", default="all")
    args = a.parse_args()
    FIG.mkdir(exist_ok=True)
    lines = ["# ORC results tables (issue 343)\n", "Generated by `analyze.py` from the files in `results/`.\n"]
    if args.part in ("all", "step3"):
        runs = load_step3(RES / "step3")
        step3(runs, lines)
        saasbo(runs, lines)
    if args.part in ("all", "scaling"):
        scaling(lines)
    if args.part in ("all", "wilson"):
        wilson(lines)
    (RES / "tables.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
