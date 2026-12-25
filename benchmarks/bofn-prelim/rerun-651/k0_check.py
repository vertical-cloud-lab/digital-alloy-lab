"""kappa = 0 spot check ("the two tie when the screen is right"): the optimized planners on the
seeds where new pKGFN finished, against the stored runs on the same seeds. Random search was
never run at kappa = 0 in the stored benchmark; here it has its own row.

    python k0_check.py > RESULTS-k0-spotcheck.md     # also writes rerun651_best_vs_spend_k0_spotcheck.png
"""

import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analysis as AN  # noqa: E402

K = 0.0
SPENDS = (25_000, 50_000, 100_000)


def ceiling_per_seed(kappa):
    txt = (HERE / "check" / "tiered_ceiling.txt").read_text().splitlines()
    for i, line in enumerate(txt):
        if line.startswith(f"kappa = {kappa:g}:"):
            return [float(v) for v in re.findall(r"[0-9.]+", txt[i + 1])]
    return None


def cell(c, s):
    m, se = AN.at(c, s)
    return f"{100 * m:.1f}% ± {100 * se:.1f}"


def main():
    new_all, old_all = AN.load("new", K), AN.load("old", K)
    S = sorted(r["seed"] for r in new_all.get("pkgfn", []))
    print(f"### kappa = 0 spot check: seeds {S} (the seeds where new pKGFN finished)\n")
    if not S:
        print("No new pKGFN run finished at kappa = 0.")
        return
    ceil = ceiling_per_seed(K)
    if ceil:
        print(f"Tiered screening's ceiling on these seeds (best true objective on its own shortlist): "
              f"{np.mean([ceil[s] for s in S]):.1f}% (per seed {', '.join(f'{ceil[s]:.1f}' for s in S)}); "
              f"{np.mean(ceil):.1f}% over all 20 seeds.\n")
    print("| Planner | search | seeds | $25k | $50k | $100k |")
    print("|---|---|---|---|---|---|")
    for k in AN.KINDS:
        for w, data in (("old", old_all), ("new", new_all)):
            runs = [r for r in data.get(k, []) if r["seed"] in S]
            if runs:
                c = AN.curves(runs, K)
                print(f"| {AN.NAMES[k]} | {w} | {len(runs)} | " + " | ".join(cell(c, s) for s in SPENDS) + " |")
    print()
    print("All seeds each arm has (stored arms ran 12 seeds, 8 for BOFN + reuse and any-alloy pKGFN):\n")
    print("| Planner | search | seeds | $25k | $50k | $100k |")
    print("|---|---|---|---|---|---|")
    for k in AN.KINDS:
        for w, data in (("old", old_all), ("new", new_all)):
            runs = data.get(k, [])
            if runs:
                c = AN.curves(runs, K)
                print(f"| {AN.NAMES[k]} | {w} | {len(runs)} | " + " | ".join(cell(c, s) for s in SPENDS) + " |")
    print()
    pairs = [(("new", "pkgfn"), ("new", "tiered")), (("old", "pkgfn"), ("old", "tiered")), (("new", "pkgfn"), ("old", "pkgfn")),
             (("new", "tiered"), ("old", "tiered")), (("new", "eifn_reuse"), ("new", "tiered")), (("new", "eifn"), ("new", "tiered")),
             (("new", "ei"), ("new", "tiered")), (("new", "random"), ("new", "tiered")), (("new", "random"), ("old", "tiered")),
             (("new", "pkgfn"), ("new", "random"))]
    orig = AN.load
    AN.load = lambda which, kappa, kinds=AN.KINDS + AN.EXTRA, seeds=None: orig(which, kappa, kinds, seeds=set(S))
    try:
        print("Matched seeds only:\n")
        print(AN.paired_table(K, pairs))
        print()
        print(AN.headline_ratios(K, [p for p in pairs if p[1][1] in ("tiered", "random")]))
        import plot_opt as PO

        PO.headline(K, HERE / f"rerun651_best_vs_spend_k{K:g}_spotcheck.png", title_extra=f", seeds {S[0]}–{S[-1]} only (spot check)")
    finally:
        AN.load = orig
    print()
    print("Random search against the stored tiered screen on every seed both have (12):\n")
    print(AN.headline_ratios(K, [(("new", "random"), ("old", "tiered"))]))


if __name__ == "__main__":
    main()
