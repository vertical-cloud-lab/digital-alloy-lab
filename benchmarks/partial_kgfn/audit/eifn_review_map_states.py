"""Audit check (issue 464): every step of a published MAP-arm run, rebuilt from its file.

The MAP fits are deterministic, so the state before each step (the data so far and the ten
``fit_map_node`` models, with the seeds ``mcmc_batch.fit_nodes`` used) can be rebuilt from the
recorded inputs alone. For each step this prints:

- the rebuilt incumbent against the file's ``best_f`` (they must agree);
- the incumbent's point: its plug-in objective (``best_f``), the Monte Carlo posterior mean of the
  objective there under the same model (2048 samples), its true objective, and the true best
  evaluated value;
- at the point the run chose: the acquisition value with the run's 64 base samples, a
  2048-sample reference, and the share of the 64 samples above ``best_f``.

Run from the repo root (about a minute per seed):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_map_states 0
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_common import ROOT, init_models, run_args, setup_lpbf
from benchmarks.partial_kgfn.orc import lpbf
from benchmarks.partial_kgfn.orc.step3 import fit_map_node

OUT = Path(__file__).resolve().parent


def main(seeds: list[int]) -> None:
    prob = setup_lpbf()
    args = run_args()
    f_star = mb.optimum(prob)["f"]
    for seed in seeds:
        X0, Y0, _ = init_models(prob, seed)
        hist = json.loads((ROOT / "eifn" / "q1" / f"pending_map_seed{seed}.json").read_text())["history"]
        rows = []
        X = X0
        for b in range(1, len(hist)):
            Y = prob.evaluate(X)
            data = mb.NodeData(prob, X, Y)
            base = 100000 * seed - 100 if b == 1 else 100000 * seed + 100 * (b - 1)
            models = [fit_map_node(data.tX[k], data.tY[k], seed=base + k) for k in range(prob.n_nodes)]
            plug = lpbf._plugin_objective(models, prob, X)
            best_f, i = float(plug.max()), int(plug.argmax())
            net = mb.FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
            xb = torch.tensor(hist[b]["X"])
            acq = mb.NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=1000 * seed + b)
            ref = mb.NetworkQLogEI(net, best_f=best_f, n_mc=2048, seed=555)
            with torch.no_grad():
                true = prob.objective_true(X)
                post_inc = float(net.posterior(X[i:i + 1], n_mc=2048, seed=3).mean)
                f = net.samples(xb.unsqueeze(0), acq.base_samples(1))[..., 0, -1]
                row = {"seed": seed, "step": b, "best_f": best_f, "best_f_file": hist[b]["best_f"],
                       "mc_mean_at_incumbent": post_inc, "true_at_incumbent": float(true[i]),
                       "true_best_evaluated": float(true.max()), "logei_run": float(acq(xb.unsqueeze(0))),
                       "logei_ref": float(ref(xb.unsqueeze(0))), "share_above": float((f > best_f).double().mean()),
                       "true_at_chosen": float(prob.objective_true(xb)),
                       "noise_fit": [float(m.likelihood.noise) for m in models]}
            rows.append(row)
            print(f"seed {seed} step {b:2d}: best_f {best_f:.5f} (file {row['best_f_file']:.5f}) | at the incumbent: "
                  f"MC mean {post_inc:.5f}, truth {row['true_at_incumbent']:.5f}; best true evaluated "
                  f"{row['true_best_evaluated']:.5f} | chosen point: logEI {row['logei_run']:7.2f} (reference "
                  f"{row['logei_ref']:7.2f}), {row['share_above']:.3f} of 64 samples above best_f, truth "
                  f"{row['true_at_chosen']:.4f}", flush=True)
            X = torch.cat([X, xb])
        (OUT / f"eifn_review_map_states_seed{seed}.json").write_text(json.dumps(rows))
        t = lambda k: torch.tensor([r[k] for r in rows])  # noqa: E731
        print(f"seed {seed}: max |best_f - file| {float((t('best_f') - t('best_f_file')).abs().max()):.1e}; "
              f"best_f above f* = {f_star:.5f} at {int((t('best_f') > f_star).sum())} of {len(rows)} steps; "
              f"best_f minus truth at the incumbent: mean {float((t('best_f') - t('true_at_incumbent')).mean()):+.4f}; "
              f"steps with no sample above best_f: {int((t('share_above') == 0).sum())}")


if __name__ == "__main__":
    main([int(s) for s in sys.argv[1:]] or [0])
