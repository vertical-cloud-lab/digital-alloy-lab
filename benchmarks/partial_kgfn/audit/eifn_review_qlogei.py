"""Audit check (issue 464): ``NetworkQLogEI`` against BoTorch's own ``qLogExpectedImprovement``.

1. A one-node "network" of a SAAS model is BoTorch's fully Bayesian qLogEI: same Sobol base
   samples (``draw_sobol_normal_samples(d=q, n, seed)``), same smoothing, same reduction over
   MC samples and draws. Compared at q = 1, q = 3 and q = 1 with two pending points.
2. On a 3-node network: log of the plain Monte Carlo EI (hard max, hard ReLU) from the same
   samples, to see what the smoothing changes, at ordinary and at very small EI.
3. ``X_pending``: acq(x) with pending points equals acq([x, pending]).

Run from the repo root:
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_qlogei
"""

from __future__ import annotations

import torch
from botorch.acquisition.logei import qLogExpectedImprovement
from botorch.sampling.normal import SobolQMCNormalSampler

from benchmarks.partial_kgfn.dag import DAG
from benchmarks.partial_kgfn.mcmc_network import (
    FullyBayesianNetwork,
    NetworkQLogEI,
    synthetic_saas_model,
)

torch.set_default_dtype(torch.double)


def main() -> None:
    g = torch.Generator().manual_seed(1)
    n, M = 8, 4
    X = torch.rand(n, 2, generator=g)
    Y = (torch.sin(4 * X[:, :1]) + X[:, 1:] ** 2) * 3.0 + 10.0
    model = synthetic_saas_model(X, Y, M, seed=3, spread=0.7)
    dag, aii = DAG([[]]), [[0, 1]]
    net = FullyBayesianNetwork([model], dag, aii, mode="aligned")
    best_f = float(Y.max())
    n_mc, seed = 64, 11
    Xp = torch.rand(2, 2, generator=g)
    for q, pending in ((1, None), (3, None), (1, Xp)):
        Xc = torch.rand(6, q, 2, generator=g)
        ours = NetworkQLogEI(net, best_f=best_f, n_mc=n_mc, seed=seed, X_pending=pending)
        ref = qLogExpectedImprovement(model, best_f=best_f, X_pending=pending,
                                      sampler=SobolQMCNormalSampler(torch.Size([n_mc]), seed=seed))
        a, b = ours(Xc), ref(Xc)
        print(f"one node, q={q}, pending={'none' if pending is None else len(pending)}: "
              f"max |NetworkQLogEI - qLogEI| = {float((a - b).abs().max()):.2e}; values {a[:3].tolist()}")
        if pending is not None:
            plain = NetworkQLogEI(net, best_f=best_f, n_mc=n_mc, seed=seed)
            joint = plain(torch.cat([Xc, pending.expand(6, 2, 2)], dim=-2))
            print(f"   acq(x | pending) vs acq([x, pending]): max diff {float((a - joint).abs().max()):.2e}")

    # 3-node network: smoothing against the hard MC estimate from the same samples
    n = 7
    X = torch.rand(n, 3, generator=g)
    Y = torch.empty(n, 3)
    Y[:, 0] = torch.sin(3 * X[:, 0]) + X[:, 1]
    Y[:, 1] = 2.0 * torch.cos(2 * Y[:, 0]) * X[:, 2]
    Y[:, 2] = Y[:, 0] * Y[:, 1]
    parents, aii = [[], [0], [0, 1]], [[0, 1], [2], []]
    dag = DAG(parents)
    tX = [X[:, [0, 1]], torch.cat([X[:, [2]], Y[:, [0]]], -1), Y[:, [0, 1]]]
    models = [synthetic_saas_model(tX[k], Y[:, [k]], M, seed=20 + k, spread=0.7) for k in range(3)]
    net = FullyBayesianNetwork(models, dag, aii, mode="aligned")
    Xc = torch.rand(5, 1, 3, generator=g)
    for label, bf in (("best_f = max observed", float(Y[:, 2].max())),
                      ("best_f = max observed + 6 (EI far below tau_relu)", float(Y[:, 2].max()) + 6.0)):
        acq = NetworkQLogEI(net, best_f=bf, n_mc=n_mc, seed=seed)
        f = net.samples(Xc, acq.base_samples(1))[..., -1]  # n x b x C x 1
        hard = (f.max(-1).values - bf).clamp_min(0).mean(dim=(0, 2))
        frac = ((f.max(-1).values - bf) > 0).double().mean(dim=(0, 2))
        print(f"3 nodes, {label}:")
        print("   exp(NetworkQLogEI) ", [f"{v:.3e}" for v in acq(Xc).exp().tolist()])
        print("   hard MC EI         ", [f"{v:.3e}" for v in hard.tolist()])
        print("   share of samples above best_f", [f"{v:.3f}" for v in frac.tolist()])
    # q = 3 with a duplicated point: the smooth max in log space adds at most tau_max * log(q)
    acq = NetworkQLogEI(net, best_f=float(Y[:, 2].max()), n_mc=n_mc, seed=seed)
    x1 = Xc[:1]
    v1 = float(acq(x1))
    acq3 = NetworkQLogEI(net, best_f=float(Y[:, 2].max()), n_mc=n_mc, seed=seed)
    f3 = net.samples(x1.expand(1, 3, 3), acq3.base_samples(3))[..., -1]
    hard3 = float((f3.max(-1).values - float(Y[:, 2].max())).clamp_min(0).mean().log())
    print(f"q = 3: NetworkQLogEI {float(acq3(x1.expand(1, 3, 3))):.5f}, log hard MC qEI from the same samples {hard3:.5f}"
          f" (q = 1 value {v1:.5f})")


if __name__ == "__main__":
    main()
