"""Audit check (issue 464): where a replayed (a) step differs from the file, compare the two points.

Run from the repo root:
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_replay_detail 0
"""

from __future__ import annotations

import json
import sys

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_common import ROOT, init_models, run_args, setup_lpbf
from benchmarks.partial_kgfn.orc import lpbf


def main(seed: int) -> None:
    prob = setup_lpbf()
    args = run_args()
    X, Y, saas = init_models(prob, seed)
    rec = json.loads((ROOT / "eifn" / "q1" / f"pending_seed{seed}.json").read_text())["history"][1]
    best_f = lpbf.incumbent(saas, prob, X)
    Y_obj = torch.cat([Y, prob.objective(Y, X).unsqueeze(-1)], dim=-1)
    Xb = mb.eifn_batch(saas, prob, best_f, "pending", args, seed=1000 * seed + 1, diag=None, X_obs=X, Y_obs=Y_obj)
    Xf = torch.tensor(rec["X"])
    net = mb.FullyBayesianNetwork(saas, prob.dag, prob.active_input_indices, mode="aligned")
    acq = mb.NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=1000 * seed + 1)
    ref = mb.NetworkQLogEI(net, best_f=best_f, n_mc=2048, seed=987654)
    for name, x in (("replayed", Xb), ("file", Xf)):
        xg = x.clone().requires_grad_(True)
        v = acq(xg.unsqueeze(0))
        (g,) = torch.autograd.grad(v.sum(), xg)
        interior = (x > 1e-6) & (x < 1 - 1e-6)
        with torch.no_grad():
            vr = float(ref(x.unsqueeze(0)))
        print(f"{name:9s} x = {[round(float(t), 3) for t in x[0]]}")
        print(f"          acquisition (run's 64 base samples) {float(v):.6f}, reference (2048 samples, other seed) {vr:.6f}, "
              f"max |gradient| on interior coordinates {float(g[interior].abs().max()) if interior.any() else 0.0:.2e}, "
              f"true objective {float(prob.objective_true(x)):.5f}")
    print("largest coordinate differences:", sorted(((round(float(d), 3), prob.input_names[i]) for i, d in
                                                     enumerate((Xb - Xf).abs()[0])), reverse=True)[:4])


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
