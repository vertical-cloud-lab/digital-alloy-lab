"""Audit check: does pKGFN's lead over EIFN on the LPBF network depend on the scoring rule?

PR 468 scores each arm by the model's recommendation (C's rule and the refined rule). PR 381's
item C headline scores by the best evaluated point by its noiseless value. This script puts the
pKGFN (a) 48 h runs and both EIFN arms on the two scores that need no model:

- ``best completed, noiseless``: the completely evaluated point with the largest true objective
  (an oracle: no experimenter sees the noiseless value). Recorded by both runners.
- ``best measured``: the completely evaluated point with the largest measured (noisy) objective,
  scored by its true regret. EIFN records it (``regret_best_noisy``); for pKGFN it is rebuilt
  here from the stored records (each tensile record's lineage gives the ten noisy node values).

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.alt_scores_464
Writes ``alt_scores_464_output.md`` next to this file.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import torch

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "orc" / "results_pkgfn"
C_RUNS = HERE.parent / "orc" / "results_followup" / "c_lpbf" / "eifn" / "q1"
PROB = LPBFNetwork(window=True)
FULL, N_INIT, FLOOR = 1051.0, 16, 1e-6
BUDGETS = (2, 4, 8, 12, 16, 20, 24)


def load_pkgfn(seed: int) -> dict:
    p = RES / f"resume/pk_lpbf/pkgfn/q1/pending_long4_seed{seed}.json.gz"
    if not p.exists():
        p = RES / f"pk_lpbf/pkgfn/q1/pending_long_seed{seed}.json.gz"
    return json.load(gzip.open(p))


def at_budget(run: dict, b: int) -> dict:
    return [h for h in run["history"] if h["cost"] <= (N_INIT + b) * FULL + 1e-6][-1]


def pkgfn_scores(run: dict, b: int) -> tuple[float, float]:
    """(regret of the best measured complete point, regret of the best complete point by its true value)."""
    h, recs = at_budget(run, b), run["records"]
    best_noisy, true_at_best, best_true = -np.inf, None, -np.inf
    for r in recs:
        if r["group"] != "mech" or r["batch"] > h["batch"]:
            continue
        obs, q = {}, r
        while True:
            obs.update({int(k): v for k, v in q["obs"].items()})
            if q["parent"] < 0:
                break
            q = recs[q["parent"]]
        x = torch.tensor(r["inputs"]).unsqueeze(0)
        noisy = float(PROB.objective(torch.tensor([[obs[k] for k in range(10)]]), x)[0])
        true = float(PROB.objective_true(x)[0])
        if noisy > best_noisy:
            best_noisy, true_at_best = noisy, true
        best_true = max(best_true, true)
    assert abs((run["f_star"] - best_true) - h["regret_best_completed"]) < 1e-9
    return run["f_star"] - true_at_best, run["f_star"] - best_true


def paired(d: np.ndarray, rng) -> str:
    bs = np.array([d[rng.integers(0, d.size, d.size)].mean() for _ in range(20000)])
    flips = rng.choice([-1.0, 1.0], size=(200000, d.size))
    p = ((np.abs((flips * d).mean(1)) >= abs(d.mean()) - 1e-15).sum() + 1) / 200001
    return (f"{d.mean():+.2f} [{np.percentile(bs, 2.5):+.2f}, {np.percentile(bs, 97.5):+.2f}], "
            f"p {p:.3f}, {int((d < 0).sum())} of {d.size}")


def main() -> None:
    rng = np.random.default_rng(20261225)
    lg = lambda a: np.log10(np.maximum(np.asarray(a, float), FLOOR))  # noqa: E731
    geo = lambda a: 10 ** lg(a).mean()  # noqa: E731
    pk = [load_pkgfn(s) for s in range(48)]
    sab = [json.load(open(RES / f"pk_lpbf/eifn/q1/pending_sab_s025_seed{s}.json")) for s in range(48)]
    crun = [json.load(open(C_RUNS / f"pending_seed{s}.json")) for s in range(48)]
    L = ["# pKGFN (a) against EIFN on scores that need no model (48 seeds)", "",
         "Written by `audit/alt_scores_464.py`. d = log10 regret (pKGFN) - log10 regret (EIFN), paired by seed;",
         "negative favors pKGFN. Mean [95% bootstrap interval], sign-flip p, seeds on which pKGFN is better.", "",
         "| budget | score | geometric means x 1e-3: pKGFN / EIFN sample_around_best / EIFN C's runs | "
         "d against sample_around_best | d against C's runs | pKGFN complete points (median; EIFN has 16 + budget) |",
         "|---|---|---|---|---|---|"]
    for b in BUDGETS:
        sc = np.array([pkgfn_scores(r, b) for r in pk])
        ncomp = int(np.median([at_budget(r, b)["n_complete"] for r in pk]))
        for name, col, key in (("best measured", 0, "regret_best_noisy"), ("best completed, noiseless (oracle)", 1, "regret_best_observed")):
            e1 = np.array([at_budget(r, b)[key] for r in sab])
            e2 = np.array([at_budget(r, b)[key] for r in crun])
            L.append(f"| {b} | {name} | {geo(sc[:, col]) * 1e3:.2f} / {geo(e1) * 1e3:.2f} / {geo(e2) * 1e3:.2f} | "
                     f"{paired(lg(sc[:, col]) - lg(e1), rng)} | {paired(lg(sc[:, col]) - lg(e2), rng)} | {ncomp} |")
    (HERE / "alt_scores_464_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
