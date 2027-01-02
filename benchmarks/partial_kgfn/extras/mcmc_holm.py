"""Holm adjustment of the nine paired comparisons of the second ORC session (issue 343).

The second ORC session compared three EIFN batch methods with local starts, at q = 2, 4
and 8 on 48 seeds: MC pending points and fantasy models conditioned with the fitted noise
(both from the first ORC session, ``orc/results/step3/``), and fantasy models conditioned
exactly (``orc/results_fixed_fantasy/``). Each q gives three paired comparisons of log10
final regret at the budget (cost 2240): pending minus exact, exact minus fitted noise, and
pending minus fitted noise. ``mcmc_fixed_fantasy.py`` reports their means and 95%
bootstrap intervals. This script adds a p-value to each and adjusts the nine for multiple
comparisons:

- **p-value:** a two-sided sign-flip permutation test of the mean paired difference, the
  statistic the intervals are for. It is exact under the null hypothesis that each seed's
  difference is symmetric about 0, here with 10^6 random sign vectors. The paired t-test and
  the Wilcoxon signed-rank test are reported alongside as checks.
- **Holm (1979):** sort the m = 9 p-values, multiply the i-th smallest by m - i + 1, and take
  the running maximum, capped at 1. This controls the family-wise error rate whatever the
  dependence between the comparisons (the three at each q share runs).
- **Intervals:** the published 95% percentile bootstrap (``orc/analyze.py``'s resamples, so
  the numbers match ``results/fixed_fantasy_tables.md``), and a 99.44% one (1 - 0.05/9, the
  Bonferroni level) from 20,000 resamples, which covers all nine at once.

Run from the repo root::

    python -m benchmarks.partial_kgfn.extras.mcmc_holm

Writes ``results/holm_tables.md`` and ``results/holm.json``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.extras import mcmc_fixed_fantasy as FF  # noqa: E402
from benchmarks.partial_kgfn.orc import analyze as A  # noqa: E402

HERE = Path(__file__).resolve().parents[1]  # benchmarks/partial_kgfn, one up from extras/
OUT_MD = HERE / "results" / "holm_tables.md"
OUT_JSON = HERE / "results" / "holm.json"
BUDGET = 2240.0
N_FLIPS = 10**6
N_BOOT_BONF = 20_000
ALPHA = 0.05
NAMES = {"pending": "MC pending points", "exact": "fantasy, exact", "fitted": "fantasy, fitted noise"}


def keys(q: int) -> dict:
    return {"pending": FF.P(q), "exact": FF.F_new(q), "fitted": FF.F_old(q)}


COMPARISONS = [("pending", "exact"), ("exact", "fitted"), ("pending", "fitted")]


def sign_flip_p(d: np.ndarray, n_flips: int = N_FLIPS, seed: int = 343) -> float:
    """Two-sided sign-flip permutation p-value of the mean of ``d`` (add-one estimate)."""
    rng = np.random.default_rng(seed)
    obs = abs(d.mean())
    hits, done, chunk = 0, 0, 50_000
    while done < n_flips:
        n = min(chunk, n_flips - done)
        s = rng.integers(0, 2, size=(n, d.size)) * 2 - 1
        hits += int((np.abs((s * d).mean(axis=1)) >= obs - 1e-12).sum())
        done += n
    return (1 + hits) / (1 + n_flips)


def holm(p: list[float]) -> list[float]:
    """Holm step-down adjusted p-values, in the input order."""
    m = len(p)
    order = np.argsort(p, kind="stable")
    adj, running = [0.0] * m, 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p[i]))
        adj[i] = running
    return adj


def main() -> None:
    runs = FF.load()
    rows = []
    for q in FF.QS:
        k = keys(q)
        seeds = A.seeds_common(runs, list(k.values()))
        idx = A.boot_idx(len(seeds))
        idx_bonf = np.random.default_rng(3430).integers(0, len(seeds), size=(N_BOOT_BONF, len(seeds)))
        for a, b in COMPARISONS:
            d = np.array([FF.regret_at(runs[k[a]][s], BUDGET) - FF.regret_at(runs[k[b]][s], BUDGET)
                          for s in seeds])
            m, lo, hi = A.boot_ci(d, idx)
            bs = d[idx_bonf].mean(axis=1)
            blo, bhi = np.percentile(bs, [100 * ALPHA / 18, 100 - 100 * ALPHA / 18])
            nz = d[np.abs(d) > 1e-12]
            rows.append({
                "q": q, "first": a, "second": b, "n": len(seeds),
                "mean": m, "ci95": [lo, hi], "ci_bonferroni": [float(blo), float(bhi)],
                "p_sign_flip": sign_flip_p(d),
                "p_t": float(stats.ttest_1samp(d, 0.0).pvalue),
                "p_wilcoxon": float(stats.wilcoxon(nz).pvalue) if nz.size else 1.0,
                "first_better": int((d < -1e-12).sum()), "ties": int((np.abs(d) <= 1e-12).sum()),
            })
    for key in ("p_sign_flip", "p_t", "p_wilcoxon"):
        for r, a in zip(rows, holm([r[key] for r in rows])):
            r[key + "_holm"] = a

    lines = ["# Holm adjustment of the second ORC session's nine paired comparisons\n",
             "Written by `mcmc_holm.py`. EIFN with local starts, 48 seeds, log10 final regret at the budget "
             "(cost 2240), first method minus second (negative: the first is better). The p-values are "
             f"two-sided sign-flip permutation tests of the mean paired difference ({N_FLIPS:,} sign vectors); "
             "Holm's step-down method adjusts the nine together. The 95% intervals are the published "
             "percentile bootstrap intervals; the 99.44% ones (1 - 0.05/9) cover all nine at once.\n",
             "| q | comparison | mean [95% CI] | p | Holm p | 99.44% CI | seeds where the first is better (ties) |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        star = "**" if r["p_sign_flip_holm"] < ALPHA else ""
        lines.append(
            f"| {r['q']} | {NAMES[r['first']]} minus {NAMES[r['second']]} | {r['mean']:+.2f} "
            f"[{r['ci95'][0]:+.2f}, {r['ci95'][1]:+.2f}] | {r['p_sign_flip']:.3f} | {star}{r['p_sign_flip_holm']:.3f}{star} | "
            f"[{r['ci_bonferroni'][0]:+.2f}, {r['ci_bonferroni'][1]:+.2f}] | {r['first_better']} of {r['n']} ({r['ties']}) |")
    lines += ["", "Checks with other tests (raw / Holm):\n",
              "| q | comparison | paired t-test | Wilcoxon signed-rank |", "|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['q']} | {NAMES[r['first']]} minus {NAMES[r['second']]} | "
                     f"{r['p_t']:.3f} / {r['p_t_holm']:.3f} | {r['p_wilcoxon']:.3f} / {r['p_wilcoxon_holm']:.3f} |")
    survivors = [r for r in rows if r["p_sign_flip_holm"] < ALPHA]
    lines += ["", f"Comparisons with a Holm-adjusted p below {ALPHA}: "
              + (", ".join(f"q = {r['q']} {NAMES[r['first']]} minus {NAMES[r['second']]}" for r in survivors)
                 if survivors else "none") + ".", ""]
    OUT_MD.write_text("\n".join(lines))
    OUT_JSON.write_text(json.dumps({"budget": BUDGET, "n_flips": N_FLIPS, "rows": rows}, indent=1))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
