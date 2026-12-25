"""Audit check (issue 464): replay the first EIFN step of the published LPBF q = 1 runs.

From the cached initial NUTS draws, rebuild each arm's node models as ``orc/step3.py`` does
((a) the draws, (d) ``point_estimate_model``, MAP ``fit_map_node``), compute the incumbent and
run ``mcmc_batch.eifn_batch`` with the published settings. The chosen point and ``best_f`` must
match ``history[1]`` of the result file. Then, for the chosen point: the acquisition value, the
plain MC EI from the same samples and the share of samples above the incumbent.

Run from the repo root (one seed, three arms, under a minute):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_replay 0
"""

from __future__ import annotations

import json
import sys
import time

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_common import ROOT, init_models, run_args, setup_lpbf
from benchmarks.partial_kgfn.mcmc_network import point_estimate_model
from benchmarks.partial_kgfn.orc import lpbf
from benchmarks.partial_kgfn.orc.step3 import fit_map_node

FILES = {"saas": "pending", "point": "pending_point", "map": "pending_map"}


def arm_models(arm: str, saas, data, seed: int):
    if arm == "saas":
        return list(saas)
    if arm == "point":
        return [point_estimate_model(m) for m in saas]
    return [fit_map_node(data.tX[k], data.tY[k], seed=100000 * seed - 100 + k) for k in range(len(saas))]


def main(seeds: list[int], arms: list[str]) -> None:
    prob = setup_lpbf()
    args = run_args()
    for seed in seeds:
        X, Y, saas = init_models(prob, seed)
        data = mb.NodeData(prob, X, Y)
        Y_obj = torch.cat([Y, prob.objective(Y, X).unsqueeze(-1)], dim=-1)
        for arm in arms:
            rec = json.loads((ROOT / "eifn" / "q1" / f"{FILES[arm]}_seed{seed}.json").read_text())["history"][1]
            models = arm_models(arm, saas, data, seed)
            best_f = lpbf.incumbent(models, prob, X)
            t0 = time.perf_counter()
            Xb = mb.eifn_batch(models, prob, best_f, "pending", args, seed=1000 * seed + 1, diag=None,
                               X_obs=X, Y_obs=Y_obj)
            dt = time.perf_counter() - t0
            dx = float((Xb - torch.tensor(rec["X"])).abs().max())
            net = mb.FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
            acq = mb.NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=1000 * seed + 1)
            with torch.no_grad():
                v = float(acq(Xb.unsqueeze(0)))
                f = net.samples(Xb.unsqueeze(0), acq.base_samples(1))[..., 0, -1]  # n x 1 x C
                hard = float((f - best_f).clamp_min(0).mean())
                share = float((f > best_f).double().mean())
            print(f"seed {seed} {arm:5s}: best_f {best_f:.6f} (file {rec['best_f']:.6f}), max |X - file| {dx:.2e}, "
                  f"{dt:.0f} s; at the chosen point logEI {v:.2f} (EI {torch.tensor(v).exp():.2e}), hard MC EI {hard:.2e}, "
                  f"share of {f.numel()} samples above best_f {share:.3f}, sample mean {float(f.mean()):.4f} sd {float(f.std()):.4f}",
                  flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    arms = [x for x in a if x in FILES] or list(FILES)
    main([int(x) for x in a if x.isdigit()] or [0], arms)
