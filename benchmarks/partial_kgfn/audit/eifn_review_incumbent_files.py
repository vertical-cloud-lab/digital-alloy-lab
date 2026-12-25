"""Audit check (issue 464): the EI incumbent ``best_f`` of the published LPBF q = 1 runs, by arm.

Reads orc/results_followup/c_lpbf/eifn/q1/{pending,pending_point,pending_map}_seed{0..47}.json
only (no model is fitted). For arms (a), (d) and MAP: ``best_f`` against the true optimum f* and
against the best true evaluated value at each step; what the picks did at steps where ``best_f``
was above f*; and the published paired gaps split by whether the other arm's ``best_f`` was ever
above f*.

    python -m benchmarks.partial_kgfn.audit.eifn_review_incumbent_files
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "orc" / "results_followup" / "c_lpbf" / "eifn" / "q1"
ARMS = {"a": "pending", "d": "pending_point", "map": "pending_map"}


def main() -> None:
    H = {k: [json.loads((ROOT / f"{v}_seed{s}.json").read_text()) for s in range(48)] for k, v in ARMS.items()}
    fs = H["a"][0]["f_star"]
    reg = {k: np.array([[e["regret_best_observed"] for e in r["history"]] for r in H[k]]) for k in ARMS}  # 48 x 25
    bf = {k: np.array([[e["best_f"] for e in r["history"][1:]] for r in H[k]]) for k in ARMS}  # steps 1..24
    yt = {k: np.array([[e["y_final_true"][0] for e in r["history"][1:]] for r in H[k]]) for k in ARMS}
    lg = {k: np.log10(reg[k]) for k in ARMS}
    rng = np.random.default_rng(0)

    def ci(d):
        b = rng.choice(d, (4000, len(d))).mean(1)
        return f"{d.mean():+.2f} [{np.quantile(b, .025):+.2f}, {np.quantile(b, .975):+.2f}] (n={len(d)})"

    print(f"f* = {fs:.5f}; 48 seeds, 24 steps")
    print("\n1. best_f minus the best true evaluated value before the step (x 1e3), and the share of steps with best_f above f*")
    for k in ARMS:
        infl = bf[k] - (fs - reg[k][:, :24])
        above = bf[k] > fs
        steps = "; ".join(f"step {s}: {1e3 * infl[:, s - 1].mean():+.1f} ({above[:, s - 1].mean():.2f})" for s in (1, 2, 3, 4, 8, 16, 24))
        print(f"  {k:3s}: all steps {1e3 * infl.mean():+.1f} ({above.mean():.2f}); last 8 steps ({above[:, 16:].mean():.2f}); {steps}")
    print("\n2. steps 2-24: share of picks that beat the best true evaluated value, and the pick's mean true objective")
    for k in ARMS:
        best_before = fs - reg[k][:, 1:24]
        improved, above = yt[k][:, 1:] > best_before, bf[k][:, 1:] > fs
        print(f"  {k:3s}: best_f above f*: {improved[above].mean():.3f}, truth {yt[k][:, 1:][above].mean():.4f} (n={above.sum()}); "
              f"not above: {improved[~above].mean():.3f}, truth {yt[k][:, 1:][~above].mean():.4f} (n={(~above).sum()})")
    print("\n3. (a) minus the other arm, log10 regret of the best evaluated point at step 24, by whether the other arm's best_f "
          "was above f* at any of steps 2-24")
    for o in ("d", "map"):
        cnt = (bf[o][:, 1:] > fs).sum(1)
        d = lg["a"][:, 24] - lg[o][:, 24]
        print(f"  ({o}): all {ci(d)}; never above {ci(d[cnt == 0])}; at least once {ci(d[cnt > 0])}; correlation with the "
              f"share of steps above {np.corrcoef((bf[o][:, 1:] > fs).mean(1), d)[0, 1]:+.2f}")
    print("\n4. paired log10 regret (best evaluated) by step, (a) minus (d) and (a) minus MAP")
    for s in (1, 2, 4, 8, 12, 16, 20, 24):
        print(f"  step {s:2d}: geo-mean a {10 ** lg['a'][:, s].mean():.5f} d {10 ** lg['d'][:, s].mean():.5f} map "
              f"{10 ** lg['map'][:, s].mean():.5f}; a-d {ci(lg['a'][:, s] - lg['d'][:, s])}; a-map {ci(lg['a'][:, s] - lg['map'][:, s])}")


if __name__ == "__main__":
    main()
