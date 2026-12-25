"""Where the MRS slide's "3.8x less spend than tiered screening; the two tie when the screen is right" comes from.

Reads (read-only) the stored bofn-prelim runs `benchmarks/bofn-prelim/results/k{1,0.5,0}/*.json` through
bofn-prelim's own `analyze.py` (the functions that made the README's numbers), on this branch. Needs torch (for
`analyze.optimum`, about a second), numpy and scipy:

    /tmp/bofn-venv/bin/python benchmarks/bofn-prelim/rerun-651/mrs-audit/prelim_check.py

Prints: (1) the 3.8x exactly as `analyze.speedup` computes it, with its 90% bootstrap interval, for every policy
against tiered screening at kappa = 1, and against random search; (2) how the ratio moves when the target is
screening's level at an earlier budget, or the point where screening comes within 0.5 or 1 point of its final
level instead of the last grid step where its mean still creeps up; (3) the kappa = 0 "tie": each policy's best
alloy at $100k against tiered screening on matched seeds, with n, wins and Wilcoxon p, and the spend ratio.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

PRELIM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PRELIM))

import analyze as A  # noqa: E402  (bofn-prelim/analyze.py)
from scipy.stats import wilcoxon  # noqa: E402

KINDS = ("pkgfn", "eifn_reuse", "eifn", "ei", "pkgfn_free", "pkgfn_la", "random", "tiered_naive")


def curves(kappa):
    ys = A.optimum(kappa)
    return {k: A.curves(v, "best_validated", ys) for k, v in A.load(kappa).items()}, ys


def ratio_at(Cp, Cb, target):
    """Spend for the baseline's mean curve to reach `target`, over the policy's (analyze.first_cost rule)."""
    return A.first_cost(np.nanmean(Cb, 0), target) / max(A.first_cost(np.nanmean(Cp, 0), target), A.GRID[1])


def main():
    C, ys = curves(1.0)
    tb = C["tiered"]
    final = np.nanmean(tb[:, -1])
    print(f"(1) kappa = 1 (y* = {ys:.4f}): tiered screening's mean at $100k = {final:.1%}; its mean curve first "
          f"reaches that at ${A.first_cost(np.nanmean(tb, 0), final) / 1e3:.2f}k")
    print("    analyze.speedup (spend for the baseline to reach its own $100k mean, over the policy's; seeds\n"
          "    bootstrapped independently in each arm, 2,000 draws, 90% percentile interval):")
    for k in KINDS:
        if k in C:
            est, lo, med, hi, p3 = A.speedup(C[k], tb)
            print(f"      {k:12s} n={len(C[k]):2d}: {est:4.2f}x (90% CI {lo:.1f}-{hi:.1f}); P(>=3x) = {p3:.2f}")
    est, lo, med, hi, _ = A.speedup(C["random"], tb)
    fr = np.nanmean(C["random"][:, -1])
    print(f"    random search alone reaches screening's $100k level at "
          f"${A.first_cost(np.nanmean(C['random'], 0), final) / 1e3:.2f}k: {est:.2f}x (90% CI {lo:.1f}-{hi:.1f}); "
          f"random's own $100k mean is {fr:.1%}")
    for k in ("pkgfn", "eifn_reuse"):
        e2, l2, _, h2, _ = A.speedup(C[k], C["random"])
        print(f"    {k} against random (random's $100k level, {fr:.1%}): {e2:.2f}x (90% CI {l2:.1f}-{h2:.1f})")
    print()

    print("(2) The same ratio for other targets (pKGFN / BOFN + reuse):")
    m = np.nanmean(tb, 0)
    for B in (50_000, 75_000, 90_000, 95_000, 100_000):
        t = m[int(np.searchsorted(A.GRID, B))]
        print(f"    screening's level at ${B / 1e3:.0f}k ({t:.1%}): "
              f"{ratio_at(C['pkgfn'], tb, t):.2f}x / {ratio_at(C['eifn_reuse'], tb, t):.2f}x")
    for tol in (0.005, 0.01):
        t = final - tol
        sb = A.first_cost(m, t)
        print(f"    screening within {tol * 100:.1f} point of its final level ({t:.1%}, reached at ${sb / 1e3:.2f}k): "
              f"{ratio_at(C['pkgfn'], tb, t):.2f}x / {ratio_at(C['eifn_reuse'], tb, t):.2f}x")
    for t in (0.55, 0.60, 0.625):
        print(f"    fixed target {t:.1%}: {ratio_at(C['pkgfn'], tb, t):.2f}x / {ratio_at(C['eifn_reuse'], tb, t):.2f}x")
    print()

    C0, _ = curves(0.0)
    print("(3) kappa = 0 (the screen is right): best alloy at $100k, % of optimum, against tiered screening")
    i = int(np.searchsorted(A.GRID, 100_000))
    D = {k: {r["seed"]: A.curve(r["rows"], "best_validated") / A.optimum(0.0) for r in v}
         for k, v in A.load(0.0).items()}
    for k in ("pkgfn", "pkgfn_free", "eifn_reuse", "eifn", "ei"):
        seeds = sorted(set(D[k]) & set(D["tiered"]))
        a = np.array([D[k][s][i] for s in seeds])
        b = np.array([D["tiered"][s][i] for s in seeds])
        d = a - b
        p = wilcoxon(d).pvalue if np.any(d != 0) else 1.0
        est, lo, _, hi, _ = A.speedup(C0[k], C0["tiered"])
        sp = f"{est:.2f}x (90% CI {lo:.1f}-{hi:.1f})" if est > 0 else "never reaches screening's level"
        print(f"    {k:11s} n={len(seeds):2d}: {a.mean():.1%} vs {b.mean():.1%} (diff {d.mean():+.1%}; ahead on "
              f"{int((d > 0).sum())}, behind on {int((d < 0).sum())}; Wilcoxon p = {p:.3g}); spend ratio {sp}")
    print(f"    random search was not run at kappa = 0 or 0.5 (policies stored: {sorted(C0)})")


if __name__ == "__main__":
    main()
