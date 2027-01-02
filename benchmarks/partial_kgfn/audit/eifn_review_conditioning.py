"""Audit check (issue 464): fantasy conditioning against a direct computation.

``condition_noiseless``, ``fantasize_network`` (exact and fitted-noise), and
``mixture_fantasy_condition`` are compared with a by-hand GP: same hyperparameters (one
draw), the training data plus the new points, per-point noise (the draw's fitted noise for
the training points; 1e-6 or the fitted noise for the new ones), with the training
Normalize bounds and Standardize statistics (NOT recomputed with the new points).

Run from the repo root:
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_conditioning
"""

from __future__ import annotations

import math

import torch
from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel

from benchmarks.partial_kgfn.dag import DAG
from benchmarks.partial_kgfn.mcmc_network import (
    FANTASY_NOISE,
    condition_noiseless,
    config_batch_shape,
    draw_base_samples,
    fantasize_network,
    get_mcmc_samples,
    mixture_fantasy_condition,
    propagate,
    synthetic_saas_model,
)

torch.set_default_dtype(torch.double)


def matern52(a, b, ls):
    d = torch.cdist(a / ls, b / ls)
    return (1 + math.sqrt(5) * d + 5 / 3 * d ** 2) * torch.exp(-math.sqrt(5) * d)


def hand_posterior(tx, ty, hp, xq, x_new=None, y_new=None, new_noise=None):
    """Latent posterior at ``xq`` (original units) given the data and, optionally, new points
    with their own noise variance (standardized units). Transform statistics: training data."""
    lo, hi = tx.min(0).values, tx.max(0).values
    mu, sd = ty.mean(), ty.std()
    xa, ya = tx, ty[:, 0]
    noise = torch.full((len(tx),), float(hp["noise"]))
    if x_new is not None:
        xa, ya = torch.cat([tx, x_new]), torch.cat([ty[:, 0], y_new])
        noise = torch.cat([noise, torch.full((len(x_new),), float(new_noise))])
    xn, xqn, yn = (xa - lo) / (hi - lo), (xq - lo) / (hi - lo), (ya - mu) / sd
    K = hp["outputscale"] * matern52(xn, xn, hp["lengthscale"]) + torch.diag(noise)
    Ks = hp["outputscale"] * matern52(xn, xqn, hp["lengthscale"])
    Kss = hp["outputscale"] * matern52(xqn, xqn, hp["lengthscale"])
    sol = torch.linalg.solve(K, Ks)
    return mu + sd * (hp["mean"] + sol.T @ (yn - hp["mean"])), sd ** 2 * (Kss - Ks.T @ sol)


def main() -> None:
    g = torch.Generator().manual_seed(0)
    n, M = 7, 3
    X = torch.rand(n, 3, generator=g)
    Y = torch.empty(n, 3)
    Y[:, 0] = torch.sin(3 * X[:, 0]) + X[:, 1]
    Y[:, 1] = 5.0 + 2.0 * torch.cos(2 * Y[:, 0]) * X[:, 2]
    Y[:, 2] = -3.0 + Y[:, 0] * Y[:, 1]
    parents, aii = [[], [0], [0, 1]], [[0, 1], [2], []]
    dag = DAG(parents)
    tX = [X[:, [0, 1]], torch.cat([X[:, [2]], Y[:, [0]]], -1), Y[:, [0, 1]]]
    tY = [Y[:, [k]] for k in range(3)]
    models = [synthetic_saas_model(tX[k], tY[k], M, seed=10 + k, spread=0.8) for k in range(3)]
    for m in models:  # fitted noise large enough to matter: 0.05, 0.2, 0.01 (standardized)
        m.likelihood.noise = m.likelihood.noise * 0 + torch.tensor([0.05, 0.2, 0.01]).reshape(M, 1)
        m.prediction_strategy = None
    draws = [get_mcmc_samples(m) for m in models]
    Xt = torch.rand(4, 2, generator=g)  # test points for node 0

    # --- condition_noiseless on node 0, two new points, per configuration its own Y
    x_new = torch.rand(2, 2, generator=g)
    y_new = torch.randn(M, 2, 1, generator=g) * 0.5 + 1.0
    fm = condition_noiseless(models[0], x_new.expand(M, 2, 2), y_new)
    post = BatchedMultiOutputGPyTorchModel.posterior(fm, Xt.expand(M, 4, 2))
    worst_m = worst_c = pass_through = 0.0
    for c in range(M):
        hp = {k: v[c] for k, v in draws[0].items()}
        mean, cov = hand_posterior(tX[0], tY[0], hp, Xt, x_new, y_new[c, :, 0], FANTASY_NOISE)
        worst_m = max(worst_m, float((post.mean[c, :, 0] - mean).abs().max()))
        worst_c = max(worst_c, float((post.distribution.covariance_matrix[c] - cov).abs().max()))
    at_new = BatchedMultiOutputGPyTorchModel.posterior(fm, x_new.expand(M, 2, 2)).mean
    pass_through = float((at_new - y_new).abs().max())
    print(f"condition_noiseless: max |mean - by hand| {worst_m:.2e}, |cov - by hand| {worst_c:.2e}; "
          f"|mean at the new points - Y| {pass_through:.2e}")
    # the plain BoTorch call for comparison (the GPyTorch cache-key bug the repo documents)
    BatchedMultiOutputGPyTorchModel.posterior(models[0], x_new[:1])
    raw = models[0].condition_on_observations(X=x_new.expand(M, 2, 2), Y=y_new,
                                              noise=torch.full_like(y_new, FANTASY_NOISE))
    at_new_raw = BatchedMultiOutputGPyTorchModel.posterior(raw, x_new.expand(M, 2, 2)).mean
    print(f"   plain condition_on_observations(noise=1e-6): |mean at the new points - Y| "
          f"{float((at_new_raw - y_new).abs().max()):.2e} (the known bug, for reference)")

    # --- fantasize_network, exact and fitted noise, against by hand per (fantasy, configuration)
    Xp = torch.rand(2, 3, generator=g)  # two pending points
    Fn = 3
    Xq = torch.rand(3, 3, generator=g)  # test points (network inputs)
    for label, noise in (("exact (1e-6)", FANTASY_NOISE), ("fitted noise", None)):
        fms, s = fantasize_network(models, dag, aii, Xp, num_fantasies=Fn, seed=5, noise=noise)
        # the fantasies themselves: by-hand joint samples at the pending points
        z = draw_base_samples(Fn, 2, 3, seed=5)
        worst_s = worst_mean = worst_cov = 0.0
        for f in range(Fn):
            for c in range(M):
                out = {}
                for k in range(3):
                    hp = {kk: v[c] for kk, v in draws[k].items()}
                    xin = torch.cat([Xp[:, aii[k]]] + [out[j].unsqueeze(-1) for j in parents[k]], -1)
                    mean, cov = hand_posterior(tX[k], tY[k], hp, xin)
                    out[k] = mean + torch.linalg.cholesky(cov) @ z[f, 0, :, k]
                    worst_s = max(worst_s, float((out[k] - s[f, c, :, k]).abs().max()))
                # the conditioned node models: posterior of each node at its own test inputs
                for k in range(3):
                    hp = {kk: v[c] for kk, v in draws[k].items()}
                    x_new_k = torch.cat([Xp[:, aii[k]]] + [out[j].unsqueeze(-1) for j in parents[k]], -1)
                    xt_k = torch.cat([Xq[:, aii[k]]] + [Xq[:, [j]] for j in parents[k]], -1)  # any test inputs
                    nn = FANTASY_NOISE if noise is not None else float(hp["noise"])
                    mean, cov = hand_posterior(tX[k], tY[k], hp, xt_k, x_new_k, out[k], nn)
                    pk = BatchedMultiOutputGPyTorchModel.posterior(fms[k], xt_k.expand(Fn, M, 3, xt_k.shape[-1]))
                    worst_mean = max(worst_mean, float((pk.mean[f, c, :, 0] - mean).abs().max()))
                    worst_cov = max(worst_cov, float((pk.distribution.covariance_matrix[f, c] - cov).abs().max()))
        print(f"fantasize_network, {label}: fantasies vs by hand {worst_s:.2e}; conditioned mean "
              f"{worst_mean:.2e}, covariance {worst_cov:.2e}; batch shapes "
              f"{[tuple(config_batch_shape(m)) for m in fms]}")
        # samples of the fantasy network at the pending points return the fantasies (exact only)
        zf = draw_base_samples(4, 2, 3, seed=9).reshape(4, 1, 1, 1, 2, 3)
        sf = propagate(fms, dag, aii, Xp.unsqueeze(0), zf, model_batch_ndim=2)[:, 0]  # n x F x C x p x K
        print(f"   fantasy network sampled at the pending points minus its fantasy: max "
              f"{float((sf - s).abs().max()):.2e} (final-node sd before conditioning "
              f"{float(s[..., -1].std()):.2f})")

    # --- mixture_fantasy_condition on node 0: every configuration conditioned on the same y
    P = torch.rand(2, 2, generator=g)
    zz = torch.randn(4, 2, generator=g)
    cf = torch.tensor([0, 1, 2, 0])
    fm, ll = mixture_fantasy_condition(models[0], P, zz, cf, return_loglik=True)
    post = BatchedMultiOutputGPyTorchModel.posterior(fm, Xt.expand(4, M, 4, 2))
    worst_m = worst_c = worst_ll = 0.0
    for f in range(4):
        hp_f = {k: v[cf[f]] for k, v in draws[0].items()}
        mean_f, cov_f = hand_posterior(tX[0], tY[0], hp_f, P)
        sd0 = tY[0].std()
        y = mean_f + torch.linalg.cholesky(cov_f + sd0 ** 2 * hp_f["noise"] * torch.eye(2)) @ zz[f]
        for c in range(M):
            hp = {k: v[c] for k, v in draws[0].items()}
            mean, cov = hand_posterior(tX[0], tY[0], hp, Xt, P, y, float(hp["noise"]))
            worst_m = max(worst_m, float((post.mean[f, c, :, 0] - mean).abs().max()))
            worst_c = max(worst_c, float((post.distribution.covariance_matrix[f, c] - cov).abs().max()))
            mc, cc = hand_posterior(tX[0], tY[0], hp, P)
            ref = torch.distributions.MultivariateNormal(mc, cc + sd0 ** 2 * hp["noise"] * torch.eye(2)).log_prob(y)
            worst_ll = max(worst_ll, float((ll[f, c] - ref).abs()))
    print(f"mixture_fantasy_condition: max |mean - by hand| {worst_m:.2e}, |cov - by hand| {worst_c:.2e}, "
          f"|log-likelihood - by hand| {worst_ll:.2e}")


if __name__ == "__main__":
    main()
