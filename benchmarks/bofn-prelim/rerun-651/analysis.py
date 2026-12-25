"""Old (stored, list search) vs new (optimized search) results, with random in every table.

    python rerun-651/analysis.py 1.0 [0.5 0.0]      # markdown tables to stdout

Speed-ups use the README's definition (analyze.speedup): the spend the baseline's
mean curve needs to first reach its own $100k mean level, divided by the spend
the method's mean curve needs to reach that level; 90% intervals from 2,000
bootstrap resamples of seeds (both arms resampled). A method that never reaches
the level within $100k gets an infinite ratio, reported as ">X" from the finite
part of the bootstrap.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import analyze as A  # noqa: E402

GRID = A.GRID
ROOTS = {"old": HERE.parent / "results", "new": HERE / "results-opt"}
KINDS = ["pkgfn", "pkgfn_free", "eifn_reuse", "eifn", "ei", "tiered", "tiered_naive", "random"]
NAMES = {
    "pkgfn": "pKGFN (picks the stage)",
    "pkgfn_free": "pKGFN, any alloy",
    "eifn_reuse": "BOFN + powder reuse",
    "eifn": "BOFN, full pipeline",
    "ei": "Standard BO",
    "tiered": "Tiered screening",
    "tiered_naive": "Tiered, no powder reuse",
    "random": "Random",
}


def load(which, kappa, kinds=KINDS, seeds=None):
    out = {}
    root = ROOTS[which] / f"k{kappa:g}"
    for k in kinds:
        runs = []
        for p in sorted(root.glob(f"{k}_s*.json")):
            r = json.loads(p.read_text())
            if r["kind"] != k or (seeds is not None and r["seed"] not in seeds):
                continue
            runs.append(r)
        if runs:
            out[k] = sorted(runs, key=lambda r: r["seed"])
    return out


def curves(runs, kappa, metric="best_validated"):
    return np.stack([A.curve(r["rows"], metric) for r in runs]) / A.optimum(kappa)


def at(c, spend):
    v = c[:, int(np.searchsorted(GRID, spend))]
    return np.nanmean(v), np.nanstd(v) / np.sqrt(len(v))


def first_cost(mean_curve, target):
    hit = mean_curve >= target - 1e-12
    return GRID[hit.argmax()] if hit.any() else np.inf


def speedup(Cm, Cb, n=2000, seed=0, level=None):
    """Spend the baseline needs to reach its own final mean level (or `level`),
    over the spend the method needs to reach it (mean curves)."""
    rng = np.random.default_rng(seed)

    def one(cm, cb):
        tgt = np.nanmean(cb[:, -1]) if level is None else level
        return first_cost(np.nanmean(cb, 0), tgt) / max(first_cost(np.nanmean(cm, 0), tgt), GRID[1])

    est = one(Cm, Cb)
    bs = np.array([one(Cm[rng.integers(0, len(Cm), len(Cm))], Cb[rng.integers(0, len(Cb), len(Cb))]) for _ in range(n)])
    return est, np.percentile(bs, 5), np.percentile(bs, 95), float(np.mean(bs >= 3))


def crossing(Cm, Cb):
    """(spend method needs to reach the baseline's final mean, spend the baseline needs)."""
    tgt = np.nanmean(Cb[:, -1])
    return first_cost(np.nanmean(Cm, 0), tgt), first_cost(np.nanmean(Cb, 0), tgt), tgt


def fmt_ratio(est, lo, hi):
    f = lambda v: "∞" if not np.isfinite(v) else f"{v:.1f}"
    return f"{f(est)}× ({f(lo)}–{f(hi)})"


def table(kappa, which_list=("old", "new"), seeds=None):
    rows = ["| Planner | search | n | $25k | $50k | $100k | spend to tiered's $100k level | vs tiered (90% CI) | spend to random's $100k level | vs random (90% CI) |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    data = {w: load(w, kappa, seeds=seeds) for w in which_list}
    C = {w: {k: curves(v, kappa) for k, v in data[w].items()} for w in which_list}
    for k in KINDS:
        for w in which_list:
            if k not in C[w]:
                continue
            c = C[w][k]
            cells = [f"{100 * at(c, s)[0]:.0f}% ± {100 * at(c, s)[1]:.0f}" for s in (25_000, 50_000, 100_000)]
            for base in ("tiered", "random"):
                cb = C[w].get(base)
                if cb is None:
                    cells += ["", ""]
                    continue
                m, b, tgt = crossing(c, cb)
                cells.append(f"${m / 1e3:.1f}k (level {100 * tgt:.0f}%; base ${b / 1e3:.1f}k)" if np.isfinite(m) else f">$100k (level {100 * tgt:.0f}%)")
                cells.append("—" if k == base else fmt_ratio(*speedup(c, cb)[:3]))
            rows.append(f"| {NAMES[k]} | {w} | {len(c)} | " + " | ".join(cells) + " |")
    return "\n".join(rows), C


def fallback_counts(kappa):
    """Fraction of pKGFN purchases chosen by the EI-per-dollar fallback: old from the
    replays (check/replay/), new from the run logs."""
    out = {}
    for k in ("pkgfn", "pkgfn_free"):
        old = [json.loads(p.read_text()) for p in sorted((HERE / "check" / "replay" / f"k{kappa:g}").glob(f"{k}_s*.json"))]
        new = load("new", kappa, kinds=[k]).get(k, [])
        o = (sum(r["n_fallback"] for r in old), sum(r["n_iters"] for r in old), len(old))
        n = (sum(sum(1 for i in r["iters"] if i.get("fallback")) for r in new), sum(len(r["iters"]) for r in new), len(new))
        out[k] = {"old": o, "new": n}
    return out


def purchases(kappa, which):
    data = load(which, kappa)
    return {k: {g: np.mean([r["counts"][g] for r in v]) for g in ("C", "A", "L", "T")} for k, v in data.items()}


if __name__ == "__main__":
    for kap in [float(v) for v in sys.argv[1:]] or [1.0]:
        t, C = table(kap)
        print(f"\n### kappa = {kap:g} (optimum {A.optimum(kap):.4f})\n")
        print(t)
