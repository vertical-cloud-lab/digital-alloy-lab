"""Audit check (issue 464): ``mcmc_network.propagate`` against a by-hand computation.

A 3-node DAG (0 -> 1 -> 2, 0 -> 2; node 2 has no active input), M = 3 distinct
hyperparameter draws per node, Normalize + Standardize on every node. For every
(MC sample, t-batch, configuration) the network sample is recomputed with plain torch:
normalize with the training min/max, standardize with the training mean/sd, Matern-5/2
ARD kernel, GP conditioning with that draw's noise, Cholesky of the q x q posterior
covariance, parents' samples as the child's inputs. No observation noise is added.

Run from the repo root:
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_propagate
"""

from __future__ import annotations

import math

import torch

from benchmarks.partial_kgfn.dag import DAG
from benchmarks.partial_kgfn.mcmc_network import (
    FullyBayesianNetwork,
    draw_base_samples,
    get_mcmc_samples,
    mean_propagate,
    propagate_mean,
    synthetic_saas_model,
)

torch.set_default_dtype(torch.double)


def matern52(a: torch.Tensor, b: torch.Tensor, ls: torch.Tensor) -> torch.Tensor:
    d = torch.cdist(a / ls, b / ls)
    return (1 + math.sqrt(5) * d + 5 / 3 * d ** 2) * torch.exp(-math.sqrt(5) * d)


def hand_posterior(tx, ty, hp, xq):
    """Mean (q) and covariance (q x q) of the latent f at ``xq`` in original units."""
    lo, hi = tx.min(0).values, tx.max(0).values
    xn, xqn = (tx - lo) / (hi - lo), (xq - lo) / (hi - lo)
    mu, sd = ty.mean(), ty.std()  # torch's unbiased sd, as Standardize
    yn = (ty[:, 0] - mu) / sd
    K = hp["outputscale"] * matern52(xn, xn, hp["lengthscale"]) + hp["noise"] * torch.eye(len(tx))
    Ks = hp["outputscale"] * matern52(xn, xqn, hp["lengthscale"])
    Kss = hp["outputscale"] * matern52(xqn, xqn, hp["lengthscale"])
    sol = torch.linalg.solve(K, Ks)
    mean = hp["mean"] + sol.T @ (yn - hp["mean"])
    cov = Kss - Ks.T @ sol
    return mu + sd * mean, sd ** 2 * cov


def main() -> None:
    g = torch.Generator().manual_seed(0)
    n, M = 7, 3
    X = torch.rand(n, 3, generator=g)
    Y = torch.empty(n, 3)
    Y[:, 0] = torch.sin(3 * X[:, 0]) + X[:, 1]
    Y[:, 1] = 5.0 + 2.0 * torch.cos(2 * Y[:, 0]) * X[:, 2]
    Y[:, 2] = -3.0 + Y[:, 0] * Y[:, 1]
    parents = [[], [0], [0, 1]]
    aii = [[0, 1], [2], []]
    dag = DAG(parents)
    tX = [X[:, [0, 1]], torch.cat([X[:, [2]], Y[:, [0]]], -1), Y[:, [0, 1]]]
    tY = [Y[:, [k]] for k in range(3)]
    models = [synthetic_saas_model(tX[k], tY[k], M, seed=10 + k, spread=0.8) for k in range(3)]
    # make the noise large enough that adding it by mistake would show
    for m in models:
        m.likelihood.noise = m.likelihood.noise * 0 + torch.tensor([0.05, 0.2, 0.01]).reshape(M, 1)
        m.prediction_strategy = None
    draws = [get_mcmc_samples(m) for m in models]
    print("noise per draw, node 0:", draws[0]["noise"].tolist())

    n_mc, b, q = 5, 2, 3
    Xq = torch.rand(b, q, 3, generator=g)
    z = draw_base_samples(n_mc, q, 3, seed=4)  # n x 1 x q x K
    net = FullyBayesianNetwork(models, dag, aii, mode="aligned")
    s = net.samples(Xq, z)  # n x b x C x q x K
    print("samples shape", tuple(s.shape))

    worst = 0.0
    hand = torch.empty_like(s)
    for i in range(n_mc):
        for t in range(b):
            for c in range(M):
                out = {}
                for k in range(3):
                    hp = {kk: v[c] for kk, v in draws[k].items()}
                    parts = [Xq[t][:, aii[k]]] + [out[j].unsqueeze(-1) for j in parents[k]]
                    xin = torch.cat(parts, -1)
                    mean, cov = hand_posterior(tX[k], tY[k], hp, xin)
                    L = torch.linalg.cholesky(cov + 0 * torch.eye(q))
                    out[k] = mean + L @ z[i, 0, :, k]
                    hand[i, t, c, :, k] = out[k]
    worst = float((hand - s).abs().max())
    print(f"aligned: max |propagate - by hand| = {worst:.2e} (sample sd {float(s.std()):.3f})")

    # a wrong pairing must show: node 1 with draw (c + 1) % M
    out_shift = torch.empty(n_mc, b, M, q)
    for i in range(n_mc):
        for t in range(b):
            for c in range(M):
                hp0 = {kk: v[c] for kk, v in draws[0].items()}
                m0, c0 = hand_posterior(tX[0], tY[0], hp0, Xq[t][:, aii[0]])
                y0 = m0 + torch.linalg.cholesky(c0) @ z[i, 0, :, 0]
                hp1 = {kk: v[(c + 1) % M] for kk, v in draws[1].items()}
                m1, c1 = hand_posterior(tX[1], tY[1], hp1, torch.cat([Xq[t][:, aii[1]], y0.unsqueeze(-1)], -1))
                out_shift[i, t, c] = m1 + torch.linalg.cholesky(c1) @ z[i, 0, :, 1]
    print(f"control (node 1 uses draw c+1): max diff {float((out_shift - s[..., 1]).abs().max()):.2e} (must be large)")

    # the point estimate: element-wise torch.median (the lower of the two middle values for even M)
    netp = FullyBayesianNetwork(models, dag, aii, mode="point")
    sp = netp.samples(Xq, z)
    handp = torch.empty_like(sp)
    for i in range(n_mc):
        for t in range(b):
            out = {}
            for k in range(3):
                hp = {kk: v.median(0).values for kk, v in draws[k].items()}
                parts = [Xq[t][:, aii[k]]] + [out[j].unsqueeze(-1) for j in parents[k]]
                mean, cov = hand_posterior(tX[k], tY[k], hp, torch.cat(parts, -1))
                out[k] = mean + torch.linalg.cholesky(cov) @ z[i, 0, :, k]
                handp[i, t, 0, :, k] = out[k]
    print(f"point: max |propagate - by hand| = {float((handp - sp).abs().max()):.2e}")

    # plug-in means: propagate_mean (joint and marginal) and mean_propagate against by hand
    G = Xq.reshape(-1, 3)
    pm = propagate_mean(models, dag, aii, G, batch_ndim=1)  # C x G x K
    pmm = propagate_mean(models, dag, aii, G, batch_ndim=1, marginal=True)
    mp = mean_propagate(models, dag, aii, G.unsqueeze(0), model_batch_ndim=1)[0]  # C x G x K
    handm = torch.empty_like(pm)
    for c in range(M):
        out = {}
        for k in range(3):
            hp = {kk: v[c] for kk, v in draws[k].items()}
            parts = [G[:, aii[k]]] + [out[j].unsqueeze(-1) for j in parents[k]]
            out[k], _ = hand_posterior(tX[k], tY[k], hp, torch.cat(parts, -1))
            handm[c, :, k] = out[k]
    print(f"propagate_mean: max diff joint {float((pm - handm).abs().max()):.2e}, marginal "
          f"{float((pmm - handm).abs().max()):.2e}, mean_propagate {float((mp - handm).abs().max()):.2e}")

    # gradient of a sample w.r.t. X flows through the parents (finite differences)
    Xg = Xq.clone().requires_grad_(True)
    val = net.samples(Xg, z)[..., -1].sum()
    (grad,) = torch.autograd.grad(val, Xg)
    fd = torch.zeros_like(Xq)
    eps = 1e-6
    with torch.no_grad():
        for idx in [(0, 0, 0), (1, 2, 1), (0, 1, 2)]:
            e = torch.zeros_like(Xq)
            e[idx] = eps
            fd[idx] = (net.samples(Xq + e, z)[..., -1].sum() - net.samples(Xq - e, z)[..., -1].sum()) / (2 * eps)
            print(f"  d sum(final)/dX{idx}: autograd {float(grad[idx]):+.6f}, finite difference {float(fd[idx]):+.6f}")


if __name__ == "__main__":
    main()
