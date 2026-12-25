"""Audit check: pKGFN against EIFN at equal cost on Manu, from PR 381's committed runs.

PR 381 reports its pKGFN and EIFN runs on Manu in separate tables and never side by side. Both
start from the same 8 full evaluations per seed and stop at cost 2240 (24 more full evaluations'
worth). Manu is noiseless, so EIFN's score, the best evaluated point, is something the
experimenter has. pKGFN gets its published score (the refined posterior-mean maximizer of
``orc/pkgfn_rec.py``) or, if better, the best final-node value it observed.

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.manu_pkgfn_vs_eifn
Writes ``manu_pkgfn_vs_eifn_output.md`` next to this file.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from botorch.utils.sampling import draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn import mcmc_batch as mb  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "orc" / "results" / "step3"
FLOOR = 1e-6


def lg(a):
    return np.log10(np.maximum(np.asarray(a, float), FLOOR))


def main() -> None:
    prob = mb.problem()
    f_star = json.loads((RES / "optimum.json").read_text())["f"]
    rows = []
    for s in range(48):
        run = json.loads((RES / f"pkgfn/q1/pending_seed{s}.json").read_text())
        X0 = draw_sobol_samples(bounds=prob.bounds, n=8, q=1, seed=s).squeeze(-2)
        best, n3 = float(mb.true_final(prob, X0).max()), 0
        for h in run["history"][1:]:
            if h["cost"] > 2240:
                break
            for c in h["chosen"]:
                if c["node"] == 3:  # a final-node evaluation at observed parent values
                    best = max(best, float(prob.evaluate(torch.tensor(c["u"]).reshape(1, -1), idx=[3])))
                    n3 += 1
        rec = [c["regret"] for c in json.loads((RES / f"pkgfn_rec/q1/pending_seed{s}.json").read_text())["checkpoints"]
               if c["cost_target"] == 2240][0]
        e = {t: json.loads((RES / f"eifn/q1/pending{t}_seed{s}.json").read_text())["history"][-1]
             for t in ("", "_local")}
        assert all(v["cost"] == 2240 for v in e.values())
        rows.append((f_star - best, rec, e[""]["regret_best_observed"], e["_local"]["regret_best_observed"], n3))
    a = np.array(rows)
    geo = lambda x: 10 ** lg(x).mean()  # noqa: E731
    rng = np.random.default_rng(20261225)
    L = ["# pKGFN against EIFN at equal cost on Manu (PR 381's committed runs, 48 seeds, cost 2240)", "",
         "Written by `audit/manu_pkgfn_vs_eifn.py`. Geometric-mean final regret:", "",
         f"- pKGFN (a), q = 1: refined recommendation {geo(a[:, 1]):.2e} (its published score); best final-node value it "
         f"observed {geo(a[:, 0]):.2e} (a median of {np.median(a[:, 4]):.0f} final-node evaluations a run)",
         f"- EIFN (a), q = 1, best evaluated point: default starts {geo(a[:, 2]):.2e}, local starts {geo(a[:, 3]):.2e}", "",
         "d = log10 regret (pKGFN, the better of its two scores per seed) - log10 regret (EIFN), paired by seed:", "",
         "| against | d [95% bootstrap interval] | pKGFN better on | EIFN's regret is lower by |", "|---|---|---|---|"]
    pk = np.minimum(a[:, 0], a[:, 1])
    for name, col in (("EIFN, default starts", a[:, 2]), ("EIFN, local starts", a[:, 3])):
        d = lg(pk) - lg(col)
        bs = [d[rng.integers(0, 48, 48)].mean() for _ in range(20000)]
        L.append(f"| {name} | {d.mean():+.2f} [{np.percentile(bs, 2.5):+.2f}, {np.percentile(bs, 97.5):+.2f}] | "
                 f"{int((d < 0).sum())} of 48 | {10 ** d.mean():.1f}x |")
    (HERE / "manu_pkgfn_vs_eifn_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
