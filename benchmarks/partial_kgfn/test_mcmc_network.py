"""Tests for ``mcmc_network.py`` (issue 343). Run: ``python -m pytest benchmarks/partial_kgfn``.

The models use synthetic hyperparameter draws (no NUTS), so the tests take seconds.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from benchmarks.partial_kgfn.dag import DAG  # noqa: E402
from benchmarks.partial_kgfn.mcmc_network import (  # noqa: E402
    MODES,
    FullyBayesianNetwork,
    NetworkQLogEI,
    balanced_draw_indices,
    batched_mean_chol,
    configuration_indices,
    draw_base_samples,
    point_estimate_model,
    subset_draws,
    synthetic_saas_model,
)

torch.set_default_dtype(torch.double)


def _chain(K: int = 3, M: int = 4, n: int = 12, seed: int = 0):
    """K-node chain, one external input per node: x_k (+ y_{k-1}) -> y_k."""
    g = torch.Generator().manual_seed(seed)
    parents = [[]] + [[k - 1] for k in range(1, K)]
    dag = DAG(parents)
    aii = [[k] for k in range(K)]
    X = torch.rand(n, K, generator=g)
    Y = torch.empty(n, K)
    for k in range(K):
        prev = Y[:, k - 1] if k else 0.0
        Y[:, k] = torch.sin(3 * X[:, k] + prev) + 0.1 * k
    models = []
    for k in range(K):
        tx = X[:, [k]] if k == 0 else torch.cat([X[:, [k]], Y[:, [k - 1]]], -1)
        models.append(synthetic_saas_model(tx, Y[:, [k]], M, seed=seed + k))
    return dag, aii, models


@pytest.mark.parametrize("mode", MODES)
def test_shapes_and_gradients(mode):
    dag, aii, models = _chain(K=3, M=4)
    net = FullyBayesianNetwork(models, dag, aii, mode=mode, n_mc=8)
    X = torch.rand(5, 2, 3, requires_grad=True)
    z = draw_base_samples(8, 2, 3, seed=1)
    s = net.samples(X, z)
    C = {"aligned": 4, "per_sample": 8, "moment": 1, "point": 1, "outer": 4**3}[mode]
    n = 1 if mode == "per_sample" else 8
    assert s.shape == (n, 5, C, 2, 3)
    (g,) = torch.autograd.grad(s[..., -1].mean(), X)
    assert torch.isfinite(g).all() and g.abs().sum() > 0


@pytest.mark.parametrize("mode", MODES)
def test_fixed_base_samples_are_deterministic(mode):
    dag, aii, models = _chain(K=3, M=4)
    net = FullyBayesianNetwork(models, dag, aii, mode=mode, n_mc=8)
    acq = NetworkQLogEI(net, best_f=0.5, n_mc=8, seed=3)
    X1, X2 = torch.rand(4, 1, 3), torch.rand(4, 1, 3)
    a = acq(X1)
    _ = acq(X2)  # an "optimizer step" elsewhere must not change the value at X1
    assert torch.equal(a, acq(X1))


@pytest.mark.parametrize("mode", ["aligned", "per_sample", "moment", "point"])
def test_gradient_matches_finite_differences(mode):
    dag, aii, models = _chain(K=3, M=4)
    net = FullyBayesianNetwork(models, dag, aii, mode=mode, n_mc=16)
    acq = NetworkQLogEI(net, best_f=0.2, n_mc=16, seed=0)
    X = torch.rand(1, 1, 3) * 0.6 + 0.2
    X.requires_grad_(True)
    (g,) = torch.autograd.grad(acq(X).sum(), X)
    eps = 1e-6
    fd = torch.zeros_like(X)
    for j in range(3):
        e = torch.zeros_like(X)
        e[..., j] = eps
        with torch.no_grad():
            fd[..., j] = (acq(X + e) - acq(X - e)) / (2 * eps)
    assert torch.allclose(g, fd, rtol=1e-4, atol=1e-6)


def test_outer_equals_aligned_for_one_node():
    dag, aii, models = _chain(K=1, M=5)
    X = torch.rand(3, 2, 1)
    z = draw_base_samples(16, 2, 1, seed=2)
    a = FullyBayesianNetwork(models, dag, aii, mode="aligned").samples(X, z)
    o = FullyBayesianNetwork(models, dag, aii, mode="outer").samples(X, z)
    assert torch.allclose(a, o)


def test_aligned_root_matches_saas_posterior_per_draw():
    dag, aii, models = _chain(K=2, M=4)
    X = torch.rand(3, 2, 2)
    mean, _ = batched_mean_chol(models[0], X[..., [0]].unsqueeze(-3))
    ref = models[0].posterior(X[..., [0]]).mean[..., 0]  # batch x M x q (MCMC_DIM = -3)
    assert torch.allclose(mean, ref)


def test_aligned_averaged_over_cyclic_pairings_equals_outer():
    """The zip estimator averaged over the M cyclic re-pairings is the outer product.

    With independently fitted chains, any fixed pairing is as good as a uniformly
    random one, so the aligned estimator is unbiased for the outer-product value.
    """
    M = 4
    dag, aii, models = _chain(K=2, M=M)
    X = torch.rand(3, 1, 2)
    z = draw_base_samples(32, 1, 2, seed=5)
    outer = FullyBayesianNetwork(models, dag, aii, mode="outer")
    ref = outer.samples(X, z)[..., -1].clamp_min(0).mean(dim=(0, 2))
    vals = []
    for shift in range(M):
        idx = torch.stack([torch.arange(M), (torch.arange(M) + shift) % M], dim=-1)
        net = FullyBayesianNetwork(models, dag, aii, mode="aligned", config_index=idx)
        vals.append(net.samples(X, z)[..., -1].clamp_min(0).mean(dim=(0, 2)))
    assert torch.allclose(torch.stack(vals).mean(0), ref)


def test_moment_mode_matches_mixture_moments_at_root():
    dag, aii, models = _chain(K=1, M=6)
    X = torch.rand(2, 3, 1)
    post = models[0].posterior(X)
    net = FullyBayesianNetwork(models, dag, aii, mode="moment")
    z = torch.randn(200000, 1, 3, 1, generator=torch.Generator().manual_seed(0))
    s = net.samples(X, z)[..., 0, :, 0]  # n x batch x q
    assert torch.allclose(s.mean(0), post.mixture_mean[..., 0], atol=0.01)
    assert torch.allclose(s.var(0), post.mixture_variance[..., 0], rtol=0.03)


def test_single_draw_makes_all_modes_agree():
    dag, aii, models = _chain(K=3, M=1)
    X = torch.rand(2, 2, 3)
    z = draw_base_samples(8, 2, 3, seed=4)
    ref = FullyBayesianNetwork(models, dag, aii, mode="outer").samples(X, z)
    for mode in ["aligned", "moment", "point"]:
        s = FullyBayesianNetwork(models, dag, aii, mode=mode).samples(X, z)
        assert torch.allclose(s, ref, atol=1e-8), mode


def test_subset_draws_and_point_estimate():
    dag, aii, models = _chain(K=1, M=5)
    X = torch.rand(4, 2, 1)
    m_id = subset_draws(models[0], torch.arange(5))
    a = models[0].posterior(X).mean
    b = m_id.posterior(X).mean
    assert torch.allclose(a, b)
    rev = subset_draws(models[0], torch.arange(4, -1, -1))
    assert torch.allclose(rev.posterior(X).mean, a.flip(-3))
    pt = point_estimate_model(models[0])
    assert pt.batch_shape == torch.Size([1])


def test_balanced_indices_and_configuration_layout():
    g = torch.Generator().manual_seed(0)
    idx = balanced_draw_indices(64, 16, g)
    assert torch.equal(torch.bincount(idx, minlength=16), torch.full((16,), 4))
    assert configuration_indices("outer", [2, 3]).shape == (6, 2)
    assert configuration_indices("aligned", [3, 3, 3]).tolist() == [[0] * 3, [1] * 3, [2] * 3]
    with pytest.raises(ValueError):
        configuration_indices("aligned", [3, 4])


def test_pending_points_are_sampled_jointly():
    dag, aii, models = _chain(K=2, M=3)
    net = FullyBayesianNetwork(models, dag, aii, mode="aligned")
    acq = NetworkQLogEI(net, best_f=0.3, n_mc=32, seed=0)
    X = torch.rand(5, 1, 2)
    Xp = torch.rand(2, 2)
    joint = acq(torch.cat([X, Xp.expand(5, 2, 2)], dim=-2))
    acq.set_X_pending(Xp)
    assert torch.allclose(acq(X), joint)


def test_duplicating_a_pending_point_adds_nothing():
    """qLogEI smooths the max over q in log space, as BoTorch does, so a duplicate of the
    pending point gains at most a factor 2 ** tau_max, up to the Monte Carlo difference
    between the q = 1 and q = 2 base samples. Smoothing in output units (the earlier
    version) gave the duplicate a log gain of 0.37 here."""
    dag, aii, models = _chain(K=2, M=3)
    net = FullyBayesianNetwork(models, dag, aii, mode="aligned")
    Xp = torch.rand(1, 2, generator=torch.Generator().manual_seed(5))
    f = net.samples(Xp.unsqueeze(0), draw_base_samples(256, 1, 2, seed=1))[..., -1]
    best_f = float(f.mean() + f.std())  # EI at Xp is small (log EI about -6)
    acq = NetworkQLogEI(net, best_f=best_f, n_mc=64, seed=0)
    alone = acq(Xp.unsqueeze(0))
    acq.set_X_pending(Xp)
    duplicate = acq(Xp.unsqueeze(0))
    assert abs(float(duplicate - alone)) < 0.05 + acq.tau_max * math.log(2)


# ---------------------------------------------------------------------------
# Fantasy networks (step 3: batches)
# ---------------------------------------------------------------------------


def test_fantasize_network_conditions_every_node_on_its_fantasy():
    from benchmarks.partial_kgfn.mcmc_network import config_batch_shape, fantasize_network
    from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel

    dag, aii, models = _chain(K=3, M=4)
    Xp = torch.rand(2, 3)
    fm, s = fantasize_network(models, dag, aii, Xp, num_fantasies=6, seed=0)
    assert s.shape == (6, 4, 2, 3)
    assert all(config_batch_shape(m) == torch.Size([6, 4]) for m in fm)
    # node 1 of fantasy f, configuration c, predicts its own fantasy at its own inputs
    x1 = torch.cat([Xp[:, [1]].expand(6, 4, 2, 1), s[..., [0]]], dim=-1)
    mean = BatchedMultiOutputGPyTorchModel.posterior(fm[1], x1).mean[..., 0]
    assert (mean - s[..., 1]).abs().max() < 0.05


def test_pending_points_and_fantasy_models_differ_by_a_constant():
    """Tower property for EI: qEI([x, x_p]) - E_fantasies[EI(x)] = EI(x_p) for every x."""
    from benchmarks.partial_kgfn.mcmc_network import (
        fantasize_network,
        network_qei_value,
        propagate,
    )

    dag, aii, models = _chain(K=2, M=3)
    net = FullyBayesianNetwork(models, dag, aii, mode="aligned")
    Xp = torch.rand(1, 2)
    best_f = 0.6
    fm, s = fantasize_network(models, dag, aii, Xp, num_fantasies=256, seed=1)
    inc = torch.maximum(torch.tensor(best_f), s[..., -1].max(-1).values)
    X = torch.rand(32, 1, 2)
    with torch.no_grad():
        joint = network_qei_value(net, torch.cat([X, Xp.expand(32, 1, 2)], -2), best_f,
                                  draw_base_samples(4096, 2, 2, seed=2))
        z = draw_base_samples(256, 1, 2, seed=3).reshape(256, 1, 1, 1, 1, 2)
        # equal chunks of MC samples, so the mean is the same but memory stays < 1 GB
        fant = torch.stack([
            (propagate(fm, dag, aii, X, zc, model_batch_ndim=2)[..., 0, -1] - inc)
            .clamp_min(0).mean(dim=(0, 2, 3))
            for zc in z.split(32)
        ]).mean(0)
        ei_p = network_qei_value(net, Xp.unsqueeze(0), best_f, draw_base_samples(4096, 1, 2, seed=4))
    diff = joint - fant
    assert diff.std() < 0.2 * joint.std()
    assert torch.allclose(diff.mean(), ei_p, rtol=0.05, atol=2e-3)


def test_fantasy_network_logei_is_differentiable():
    from benchmarks.partial_kgfn.mcmc_network import FantasyNetworkLogEI, fantasize_network

    dag, aii, models = _chain(K=3, M=4)
    fm, s = fantasize_network(models, dag, aii, torch.rand(2, 3), num_fantasies=4, seed=0)
    inc = torch.maximum(torch.tensor(0.3), s[..., -1].max(-1).values)
    acq = FantasyNetworkLogEI(fm, dag, aii, best_f=inc, n_mc=16, seed=1)
    X = torch.rand(5, 1, 3, requires_grad=True)
    v = acq(X)
    (g,) = torch.autograd.grad(v.sum(), X)
    assert v.shape == (5,) and torch.isfinite(g).all() and g.abs().sum() > 0
    v2 = acq(X.detach())
    assert torch.equal(v2, acq(X.detach()))  # fixed base samples: deterministic
    assert torch.allclose(v.detach(), v2, rtol=1e-10, atol=1e-10)


def test_mixture_fantasies_condition_every_configuration_on_one_value():
    from benchmarks.partial_kgfn.mcmc_network import (
        config_batch_shape,
        grid_value,
        mixture_fantasy_condition,
    )
    from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel

    dag, aii, models = _chain(K=3, M=4)
    P = torch.rand(5, 1, 2)  # 5 candidates at node 1 (x_1, y_0)
    z = torch.randn(8, 1)
    cf = torch.arange(8) % 4
    m1 = mixture_fantasy_condition(models[1], P, z, cf)
    assert config_batch_shape(m1) == torch.Size([5, 8, 4])
    mean = BatchedMultiOutputGPyTorchModel.posterior(m1, P.reshape(5, 1, 1, 1, 2)).mean[..., 0, 0]
    assert mean.std(-1).max() < 0.02  # all configurations moved to the same fantasy value
    # nested: fantasy models for a pending point, then candidates on each of them
    m1p = mixture_fantasy_condition(models[1], torch.rand(1, 2), torch.randn(3, 1), torch.arange(3) % 4)
    nested = mixture_fantasy_condition(m1p, P, z, cf)
    assert config_batch_shape(nested) == torch.Size([5, 8, 3, 4])
    m0 = mixture_fantasy_condition(models[0], torch.rand(5, 1, 1), z, cf, extra_dims=1)
    assert config_batch_shape(m0) == torch.Size([5, 8, 1, 4])
    grid = torch.rand(16, 3)
    mods = [m0, nested, models[2]]
    assert grid_value(mods, dag, aii, grid, batch_ndim=4).shape == (5, 8, 3)
    assert grid_value(models, dag, aii, grid, batch_ndim=1).shape == ()


def test_fantasy_normals_are_uncorrelated_across_nodes():
    """Per-node fantasy normals come from one Sobol sequence. Separately seeded sequences
    are strongly correlated in their first coordinates, which correlated the fantasies of
    different nodes in an earlier version of the pKGFN batch code."""
    from botorch.utils.sampling import draw_sobol_normal_samples

    from benchmarks.partial_kgfn.mcmc_batch import fantasy_normals

    z = fantasy_normals(64, 3, 4, seed=0)
    first = torch.stack([z[k][:, 0] for k in range(4)])
    corr = torch.corrcoef(first)
    assert corr.sub(torch.eye(4)).abs().max() < 0.3
    a = draw_sobol_normal_samples(d=3, n=64, seed=0)[:, 0]
    b = draw_sobol_normal_samples(d=3, n=64, seed=62)[:, 0]
    assert torch.corrcoef(torch.stack([a, b]))[0, 1].abs() > 0.5  # the pitfall itself
