"""Audit, second session: an attempt to disprove finding 2's reading of pKGFN's lead.

Finding 2 says pKGFN's lead over EIFN on the LPBF network is a tighter fix on the keyholing
limit, bought with 4.3 times as many melt-pool (width and depth) measurements, and offers as
evidence that the scatter of the recommendations around the limit falls with the square root of
the number of those measurements. If that is the whole story, three things should hold, and each
could fail:

1. *Matched counts.* Compare pKGFN at the state where it has made n single tracks since the
   design with EIFN after n full evaluations (each of which measures the melt pool once). If the
   count alone set the regret, the two would be level.
2. *One curve.* sd(g) x sqrt(count) should be the same number for both arms and all budgets,
   with g the true keyholing constraint at the refined recommendation.
3. *Dose and response within pKGFN.* Across the 48 seeds at the full budget, runs with more
   single tracks should sit closer to the limit.

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.count_matched
Writes ``count_matched_output.md`` next to this file.
"""

from __future__ import annotations

import numpy as np
import torch
from scipy import stats

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from benchmarks.partial_kgfn.audit import s2_common as c  # noqa: E402
from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork, demo  # noqa: E402

ENERGY = c.GROUPS.index("energy")


def main() -> None:
    prob = LPBFNetwork(window=True)

    def g_true(x) -> float:
        X = torch.tensor(x).unsqueeze(0)
        with torch.no_grad():
            Y = prob.evaluate_true(X)
            return float(demo.keyhole_constraint(torch.stack([Y[:, 4], Y[:, 5]], dim=-1)))

    pk = {s: c.pkgfn_a(s)["history"] for s in c.SEEDS}
    ei = {s: c.eifn_sab(s)["history"] for s in c.SEEDS}
    L = ["# Is pKGFN's lead its count of melt-pool measurements? (written by `audit/count_matched.py`)", "",
         "pKGFN (a), 48 h runs, against EIFN with `sample_around_best`, 48 seeds, refined recommendation unless",
         "said otherwise. d is a paired difference in log10 regret, pKGFN minus EIFN: mean [95% bootstrap",
         "interval], sign-flip p, seeds on which pKGFN is lower.", "",
         "## 1. At matched numbers of melt-pool measurements", "",
         "pKGFN at the first state with n single tracks since the design, against EIFN after n full",
         "evaluations (n melt-pool measurements since the design for both).", "",
         "| n | pKGFN's spend by then, in full evaluations (median, range) | pKGFN regret x 1e-3 (geometric mean) | "
         "EIFN regret x 1e-3 | d, refined | d, C's rule |", "|---|---|---|---|---|---|"]
    for n in (4, 8, 12, 16, 20, 24):
        rp, re_, rp_rule, re_rule, spend = [], [], [], [], []
        for s in c.SEEDS:
            hp = next(h for h in pk[s] if h["n_eval"][ENERGY] >= n)
            he = next(h for h in ei[s] if h["batch"] == n)
            rp.append(hp["regret_refined"]); re_.append(he["regret_refined"])
            rp_rule.append(hp["regret_recommended"]); re_rule.append(he["regret_recommended"])
            spend.append((hp["cost"] - c.N_INIT * c.FULL) / c.FULL)
        d = c.paired(c.lg(rp) - c.lg(re_))
        dr = c.paired(c.lg(rp_rule) - c.lg(re_rule))
        L.append(f"| {n} | {np.median(spend):.2f} ({min(spend):.2f} to {max(spend):.2f}) | "
                 f"{10 ** c.lg(rp).mean() * 1e3:.2f} | {10 ** c.lg(re_).mean() * 1e3:.2f} | {c.fmt(d)} | {c.fmt(dr)} |")
    L += ["", "And the other way round: how many single tracks pKGFN has made when its geometric-mean refined regret",
          "first matches EIFN's at 24 evaluations is not a per-seed quantity, so the table above is the test.", ""]

    L += ["## 2. Scatter around the limit against the count", "",
          "g is the true keyholing constraint (depth / width - 0.8) at the refined recommendation; n counts the",
          "melt-pool measurements, the 16 of the design included (the mean over seeds for pKGFN).", "",
          "| budget | arm | n | sd of g | sd x sqrt(n) | mean g (s.e.) |", "|---|---|---|---|---|---|"]
    per_seed = {}
    for b in (2, 4, 8, 12, 16, 20, 24):
        for arm, H in (("pKGFN (a)", pk), ("EIFN", ei)):
            gs, ns = [], []
            for s in c.SEEDS:
                h = c.at_budget(H[s], b)
                gs.append(g_true(h["x_refined"]))
                ns.append(c.N_INIT + (h["n_eval"][ENERGY] if arm.startswith("pKGFN") else h["batch"]))
            gs, ns = np.array(gs), np.array(ns)
            per_seed[(b, arm)] = (gs, ns)
            L.append(f"| {b} | {arm} | {ns.mean():.0f} | {gs.std(ddof=1):.4f} | {gs.std(ddof=1) * np.sqrt(ns.mean()):.3f} | "
                     f"{gs.mean():+.4f} ({gs.std(ddof=1) / np.sqrt(gs.size):.4f}) |")
    L += ["", "A ratio of two standard deviations from 48 seeds each has a standard error of about 15% of itself",
          "(more with heavy tails), so agreement of a scatter ratio with the square root of a count ratio to within",
          "a quarter is what chance allows. Bootstrap intervals of EIFN's sd over pKGFN's:", ""]
    rng = np.random.default_rng(1)
    for b in (8, 16, 24):
        gp, npk = per_seed[(b, "pKGFN (a)")]
        ge, ne = per_seed[(b, "EIFN")]
        idx = rng.integers(0, 48, (20000, 48))
        ratio = ge[idx].std(axis=1, ddof=1) / gp[idx].std(axis=1, ddof=1)
        L.append(f"- budget {b}: sd ratio {ge.std(ddof=1) / gp.std(ddof=1):.2f} "
                 f"[{np.percentile(ratio, 2.5):.2f}, {np.percentile(ratio, 97.5):.2f}]; square root of the count ratio "
                 f"{np.sqrt(npk.mean() / ne.mean()):.2f}")

    L += ["", "## 3. Dose and response within pKGFN at the full budget", ""]
    gp, npk = per_seed[(24, "pKGFN (a)")]
    reg = np.array([c.at_budget(pk[s], 24)["regret_refined"] for s in c.SEEDS])
    r1 = stats.spearmanr(npk, np.abs(gp))
    r2 = stats.spearmanr(npk, reg)
    L += [f"Single tracks per run at the full budget, the design's 16 included: median {np.median(npk):.0f}, range "
          f"{npk.min():.0f} to {npk.max():.0f}.",
          f"Spearman correlation of that count with |g|: {r1.statistic:+.2f} (p = {r1.pvalue:.2f}); with the refined "
          f"regret: {r2.statistic:+.2f} (p = {r2.pvalue:.2f}). A count effect predicts a negative correlation.", ""]
    lo, hi = npk <= np.median(npk), npk > np.median(npk)
    L.append(f"Runs at or under the median count: mean |g| {np.abs(gp[lo]).mean():.4f}, geometric-mean regret "
             f"{10 ** c.lg(reg[lo]).mean() * 1e3:.2f}e-3 ({lo.sum()} runs); over it: {np.abs(gp[hi]).mean():.4f}, "
             f"{10 ** c.lg(reg[hi]).mean() * 1e3:.2f}e-3 ({hi.sum()} runs).")
    out = "\n".join(L) + "\n"
    (c.HERE / "count_matched_output.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
