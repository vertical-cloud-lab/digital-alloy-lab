"""Audit check (issue 464): how much of the acquisition value at a chosen point is MC noise.

The acquisition optimizer maximizes a 64-base-sample estimate of log EI, so the estimate at its
maximizer is biased upward (the optimizer's curse). For the first step of every published LPBF
q = 1 run (the state is the cached initial fit, so no NUTS is needed) this evaluates, at the point
the run chose (from the result file): log EI with the run's own base samples (seed
``1000 * seed + 1``) and with a 2048-base-sample reference (another seed), for arm (a) (8
configurations per base sample), (d) (the median model) and the MAP arm. No optimization is run.

Run from the repo root (about a minute for 48 seeds):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_mc_optimism 0 47
"""

from __future__ import annotations

import json
import sys

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_common import ROOT, init_models, run_args, setup_lpbf
from benchmarks.partial_kgfn.audit.eifn_review_replay import FILES, arm_models


def main(lo: int, hi: int) -> None:
    prob = setup_lpbf()
    args = run_args()
    rows = {arm: [] for arm in FILES}
    for seed in range(lo, hi + 1):
        X, Y, saas = init_models(prob, seed)
        data = mb.NodeData(prob, X, Y)
        for arm in FILES:
            rec = json.loads((ROOT / "eifn" / "q1" / f"{FILES[arm]}_seed{seed}.json").read_text())["history"][1]
            models = arm_models(arm, saas, data, seed)
            net = mb.FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
            xb = torch.tensor(rec["X"]).unsqueeze(0)
            run = mb.NetworkQLogEI(net, best_f=rec["best_f"], n_mc=args.n_mc, seed=1000 * seed + 1)
            ref = mb.NetworkQLogEI(net, best_f=rec["best_f"], n_mc=2048, seed=555)
            other = [mb.NetworkQLogEI(net, best_f=rec["best_f"], n_mc=args.n_mc, seed=9000 + j) for j in range(8)]
            with torch.no_grad():
                f = net.samples(xb, run.base_samples(1))[..., 0, -1]
                o = torch.stack([a(xb) for a in other])
                rows[arm].append({"run": float(run(xb)), "ref": float(ref(xb)), "share": float((f > rec["best_f"]).double().mean()),
                                  "sd_other": float(o.std()), "mean_other": float(o.mean())})
    print(f"step 1 of seeds {lo}-{hi}: log EI at the point the run chose")
    for arm, rr in rows.items():
        t = lambda k: torch.tensor([r[k] for r in rr])  # noqa: E731
        d = t("run") - t("ref")
        print(f"  {arm:5s}: run's {args.n_mc} base samples minus the 2048-sample reference: mean {float(d.mean()):+.3f}, median "
              f"{float(d.median()):+.3f}, positive at {int((d > 0).sum())} of {len(rr)}, max {float(d.max()):+.2f}; "
              f"8 other draws of {args.n_mc} base samples at the same point: mean minus reference "
              f"{float((t('mean_other') - t('ref')).mean()):+.3f}, sd {float(t('sd_other').mean()):.3f}; "
              f"share of the run's samples above best_f {float(t('share').mean()):.2f}")


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
