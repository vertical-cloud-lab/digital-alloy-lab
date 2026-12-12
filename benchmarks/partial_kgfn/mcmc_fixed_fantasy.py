"""The fixed fantasy conditioning, checked (issue 343).

``fantasize_network`` used to condition noise-free fantasies with each node's fitted noise;
it now conditions them without noise (``mcmc_network.condition_noiseless``). This script
reports what that changes:

- the tower property next to a pending point (``mcmc_batch.py tower-check``);
- EIFN batches with local starts at q = 2 and 4: MC pending points and fantasy models with
  the fitted noise, both from the ORC run (``orc/results/step3/``), against fantasy models
  with the fix, rerun from the same initial fits (``results/mcmc_batch/fixed_fantasy/``);
- the time one batch takes before and after the fix (``mcmc_batch.py fantasy-timing``).

Statistics follow ``orc/analyze.py``: log10 regret averaged over seeds (a geometric mean),
95% percentile bootstrap intervals that resample the same seeds for every method, paired
differences per seed. Run from the repo root::

    python -m benchmarks.partial_kgfn.mcmc_fixed_fantasy

Writes ``results/fixed_fantasy_tables.md``, ``figures/mcmc_fixed_fantasy.png`` and
``figures/mcmc_tower_check.png``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from benchmarks.partial_kgfn.orc import analyze as A  # noqa: E402

HERE = Path(__file__).resolve().parent
ORC = HERE / "orc" / "results" / "step3"
FIXED = HERE / "results" / "mcmc_batch" / "fixed_fantasy"
TOWER = HERE / "results" / "mcmc_batch" / "tower_check.jsonl"
TIMING = HERE / "results" / "mcmc_batch" / "fantasy_timing.jsonl"
FIG = HERE / "figures"
QS = (2, 4)
# validated with the dataviz validator (light surface): lightness, chroma, CVD and
# normal-vision separation pass; contrast is below 3:1 for orange and aqua, so every curve
# is also named in the legend and its numbers are in the tables
COL = {"pending": A.BLUE, "fitted": A.ORANGE, "fixed": A.AQUA}


def P(q):
    return ("eifn", q, "pending", "saas_local")


def F_old(q):
    return ("eifn", q, "fantasy", "saas_local")


def F_new(q):
    return ("eifn", q, "fantasy", "saas_local_fixed")


LABELS = {}
for _q in (1, 2, 4, 8):
    LABELS[P(_q)] = "MC pending points (ORC)"
    LABELS[F_old(_q)] = "fantasy models, fitted noise (ORC)"
    LABELS[F_new(_q)] = "fantasy models, fixed (rerun)"


def load() -> dict:
    runs = A.load_step3(ORC)
    for p in sorted((FIXED / "eifn").glob("q*/*_seed*.json")):
        if p.stat().st_size == 0:  # a run that hasn't finished
            continue
        r = json.loads(p.read_text())
        variant = r.get("nodes", "saas") + r.get("settings", {}).get("tag", "") + "_fixed"
        runs[(r["family"], r["q"], r["method"], variant)][r["seed"]] = r
    return runs


def regret_at(r: dict, cost: float) -> float:
    return float(A.curve(r, "eifn", np.array([cost]), "cost")[0])


def close_pairs(r: dict, tol: float = 0.05) -> tuple[int, int, list[float]]:
    """Batches with two points closer than ``tol`` (inputs in [-1, 1]^4), the number of
    batches, and each batch's smallest distance between two of its points."""
    n_close, dmins = 0, []
    for h in A.hist(r)[1:]:
        X = np.array(h["X"])
        d = np.linalg.norm(X[:, None] - X[None], axis=-1)[np.triu_indices(len(X), 1)]
        dmins.append(float(d.min()))
        n_close += int(d.min() < tol)
    return n_close, len(dmins), dmins


def tables(runs: dict, lines: list[str]) -> dict:
    out = {}
    for q in QS:
        keys = [P(q), F_old(q), F_new(q)]
        seeds = A.seeds_common(runs, keys)
        if not seeds:
            continue
        out[q] = seeds
        idx = A.boot_idx(len(seeds))
        lines.append(f"### q = {q}, {len(seeds)} seeds (local starts for every method)\n")
        lines.append("| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | "
                     "median closest pair in a batch | acquisition s per batch | NUTS s per batch | machine |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for k in keys:
            rs = [runs[k][s] for s in seeds]
            fin = np.array([regret_at(r, 2240.0) for r in rs])
            m, lo, hi = A.boot_ci(fin, idx)
            cp = [close_pairs(r) for r in rs]
            nc, nb = sum(c[0] for c in cp), sum(c[1] for c in cp)
            dmin = np.median([d for c in cp for d in c[2]])
            acq = np.mean([np.mean([e["acq_seconds"] for e in A.hist(r)[1:]]) for r in rs])
            fit = np.mean([np.mean([e["fit_seconds"] for e in A.hist(r)[1:]]) for r in rs])
            mach = "GitHub runner, 2 threads" if k == F_new(q) else "ORC, 1 core"
            lines.append(f"| {LABELS[k]} | {10 ** m:.2e} [{10 ** lo:.2e}, {10 ** hi:.2e}] | {np.median(10 ** fin):.2e} | "
                         f"{nc} of {nb} | {dmin:.2f} | {acq:.1f} | {fit:.1f} | {mach} |")
        lines.append("")
        lines.append(f"Paired log10 regret (negative: the first method is better), q = {q}, {len(seeds)} seeds:\n")
        lines.append("| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | seeds where the first is better at 2240 (ties) |")
        lines.append("|---|---|---|---|---|")
        for a, b in ((P(q), F_new(q)), (F_new(q), F_old(q)), (P(q), F_old(q))):
            cells = []
            for c in (1260.0, 1750.0, 2240.0):
                d = np.array([regret_at(runs[a][s], c) - regret_at(runs[b][s], c) for s in seeds])
                m, lo, hi = A.boot_ci(d, idx)
                cells.append(f"{m:+.2f} [{lo:+.2f}, {hi:+.2f}]")
            d = np.array([regret_at(runs[a][s], 2240.0) - regret_at(runs[b][s], 2240.0) for s in seeds])
            lines.append(f"| {LABELS[a]} minus {LABELS[b]} | {' | '.join(cells)} | "
                         f"{int((d < -1e-12).sum())} of {len(seeds)} ({int((np.abs(d) <= 1e-12).sum())}) |")
        lines.append("")
    return out


def reproduction(lines: list[str]) -> None:
    """ORC's MC-pending run with local starts (q = 2, seed 0), rerun on the GitHub runner
    (``results/mcmc_batch/fixed_fantasy/repro/``): does a whole run reproduce across
    machines, so that the rerun pairs exactly with ORC's runs?"""
    p = FIXED / "repro" / "eifn" / "q2" / "pending_local_seed0.json"
    if not p.exists() or p.stat().st_size == 0:
        return
    a = json.loads(p.read_text())["history"]
    b = json.loads((ORC / "eifn" / "q2" / "pending_local_seed0.json").read_text())["history"]
    dx = [float(np.abs(np.array(x["X"]) - np.array(y["X"])).max()) for x, y in zip(a[1:], b[1:])]
    first = next((i + 1 for i, d in enumerate(dx) if d > 0), None)
    lines.append("### Reproduction across machines\n")
    lines.append(f"ORC's MC-pending run with local starts, q = 2, seed 0, rerun on the GitHub runner: {len(dx)} of "
                 f"{len(b) - 1} batches compared, largest difference in a picked input {max(dx):.2e}, "
                 + ("identical picks in every batch" if first is None else f"first different batch {first}")
                 + f"; final regret {a[-1]['regret_best_observed']:.3e} here, {b[-1]['regret_best_observed']:.3e} on ORC.\n")


def timing(lines: list[str]) -> None:
    if not TIMING.exists():
        return
    recs = [json.loads(x) for x in TIMING.read_text().splitlines() if x.strip()]
    lines.append(f"### One batch's acquisition time on the same state and machine ({len(recs)} seeds, initial fits)\n")
    lines.append("| q | MC pending points, s | fantasy models, fitted noise, s | fantasy models, fixed, s | fixed / fitted noise | pending / fixed |")
    lines.append("|---|---|---|---|---|---|")
    for q in QS:
        p = np.array([r[f"q{q}_pending"] for r in recs])
        fo = np.array([r[f"q{q}_fantasy_fitted_noise"] for r in recs])
        fn = np.array([r[f"q{q}_fantasy_noiseless"] for r in recs])
        lines.append(f"| {q} | {p.mean():.1f} | {fo.mean():.1f} | {fn.mean():.1f} | "
                     f"{np.exp(np.log(fn / fo).mean()):.2f} | {np.exp(np.log(p / fn).mean()):.2f} |")
    lines.append("")


def tower(lines: list[str]):
    if not TOWER.exists():
        return None
    recs = [json.loads(x) for x in TOWER.read_text().splitlines() if x.strip()]
    lines.append(f"### Tower property next to the pending point ({len(recs)} seeds)\n")
    lines.append("(qEI([x, x_p]) - fantasy EI(x) - EI(x_p)) / EI(x_p): zero if the fantasy networks pass through "
                 "their fantasies. x at distance 0 to 0.4 from x_p (5 random directions each) and 40 Sobol points.\n")
    lines.append("| seed | EI(x_p) | fitted noise: at x_p | within 0.02 | Sobol x | fixed: at x_p | within 0.02 | Sobol x |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for r in recs:
        d, J, e = np.array(r["distance"]), np.array(r["joint_qei"]), r["ei_pending"]
        cells = []
        for name in ("fitted_noise", "noiseless"):
            g = (J - np.array(r[f"fantasy_ei_{name}"]) - e) / e
            cells += [f"{g[d < 1e-9].mean():+.4f}", f"{g[d <= 0.02].mean():+.4f}", f"{g[40:].mean():+.4f}"]
        lines.append(f"| {r['seed']} | {e:.4f} | " + " | ".join(cells) + " |")
    lines.append("")
    return recs


def fig_tower(recs) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    A.style(ax)
    bins = [0.0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.4]
    for name, col, ls, lab in (("fitted_noise", COL["fitted"], "--", "fantasies conditioned with the fitted noise (before)"),
                               ("noiseless", COL["fixed"], "-", "fantasies conditioned without noise (fixed)")):
        # the first 40 points are 5 random directions at each nominal distance in ``bins``
        # (clipped to the box, so some lie closer); group them by that nominal distance
        M = np.array([((np.array(r["joint_qei"][:40]) - np.array(r[f"fantasy_ei_{name}"][:40]))
                       / r["ei_pending"]).reshape(len(bins), 5).mean(-1) for r in recs])
        x = np.array([1e-3] + bins[1:])  # distance 0 drawn at 1e-3 on the log axis
        for row in M:
            ax.plot(x, row, color=col, lw=0.8, ls=ls, alpha=0.35)
        ax.plot(x, M.mean(0), color=col, lw=2.2, ls=ls, marker="o", ms=4, label=lab)
    ax.axhline(1.0, color=A.TEXT2, lw=0.8)
    ax.text(0.42, 0.997, "tower property: exactly 1", color=A.TEXT2, fontsize=7, va="top", ha="right")
    ax.set_xscale("log")
    ax.set_xticks([1e-3, 1e-2, 1e-1, 0.4])
    ax.set_xticklabels(["0 (at x_p)", "0.01", "0.1", "0.4"])
    ax.set_xlabel("distance of x from the pending point x_p (inputs in [-1, 1]^4; 5 directions per distance)", fontsize=8)
    ax.set_ylabel("(qEI([x, x_p]) - fantasy EI(x)) / EI(x_p)", fontsize=8)
    ax.set_title(f"Tower property next to a pending point, EIFN on Manu ({len(recs)} seeds; thin: one seed)",
                 fontsize=9, color=A.TEXT, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.93))
    fig.tight_layout()
    fig.savefig(FIG / "mcmc_tower_check.png", dpi=150)
    plt.close(fig)


def fig_runs(runs: dict, seeds_by_q: dict) -> None:
    import matplotlib.pyplot as plt

    qs = [q for q in QS if q in seeds_by_q]
    fig, axes = plt.subplots(1, len(qs), figsize=(5.2 * len(qs), 3.6), sharey=True, squeeze=False)
    styles = {}
    for q in qs:
        styles[P(q)] = (COL["pending"], "-", 2.0, True)
        styles[F_old(q)] = (COL["fitted"], "--", 1.6, False)
        styles[F_new(q)] = (COL["fixed"], "-", 2.0, True)
    for ax, q in zip(axes[0], qs):
        A.style(ax)
        seeds = seeds_by_q[q]
        A.draw_curves(ax, runs, "eifn", [P(q), F_old(q), F_new(q)], styles, seeds, "cost", A.COST_GRID, labels=LABELS)
        ax.set_title(f"EIFN, q = {q}, local starts ({len(seeds)} seeds)", fontsize=9, color=A.TEXT, loc="left")
        ax.set_xlabel("cumulative cost", fontsize=8)
    axes[0, 0].set_ylabel("log10 simple regret\n(mean over seeds, 95% CI)", fontsize=8)
    axes[0, 0].legend(fontsize=7, frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(FIG / "mcmc_fixed_fantasy.png", dpi=150)
    plt.close(fig)


def main() -> None:
    lines = ["# The fixed fantasy conditioning (issue 343)\n",
             "Written by `mcmc_fixed_fantasy.py`. MC pending points and fantasy models with the fitted noise are ORC's "
             "runs with local starts (`orc/results/step3/eifn/q*/{pending,fantasy}_local_seed*.json`); fantasy models "
             "with the fix are this rerun (`results/mcmc_batch/fixed_fantasy/`), from the same initial designs and "
             "NUTS fits and the same local-start code (which reproduces ORC's picks exactly on the GitHub runner). "
             "Regret: geometric mean over seeds with 95% percentile bootstrap intervals over seeds. Times: ORC used one "
             "core per run, the rerun 2 threads on a GitHub runner, so compare times within a machine.\n"]
    runs = load()
    seeds_by_q = tables(runs, lines)
    reproduction(lines)
    timing(lines)
    recs = tower(lines)
    (HERE / "results" / "fixed_fantasy_tables.md").write_text("\n".join(lines) + "\n")
    if recs:
        fig_tower(recs)
    if seeds_by_q:
        fig_runs(runs, seeds_by_q)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
