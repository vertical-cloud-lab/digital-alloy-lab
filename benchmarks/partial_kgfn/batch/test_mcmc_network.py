"""Tests for ``mcmc_network.py`` (issue 343). Run: ``python -m pytest benchmarks/partial_kgfn``.

The models use synthetic hyperparameter draws (no NUTS), so the tests take seconds.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.dag import DAG  # noqa: E402
from benchmarks.partial_kgfn.batch.mcmc_network import (  # noqa: E402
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


def _noisy_root(models, noise=(0.3, 0.1, 0.05, 0.2)):
    """Give the root node the large fitted noise of Manu's root nodes (standardized units)."""
    from benchmarks.partial_kgfn.batch.mcmc_network import get_mcmc_samples, model_from_mcmc_samples

    s = get_mcmc_samples(models[0])
    s["noise"] = torch.tensor(noise[: s["noise"].shape[0]])
    return [model_from_mcmc_samples(models[0], s)] + list(models[1:])


def _exact_mean(model, draw, x_new, y_new, new_noise, x_eval):
    """Posterior mean of one draw at ``x_eval`` after observing ``y_new`` at ``x_new``
    with noise ``new_noise`` (the training data keep the draw's fitted noise), from the GP
    formulas (Matern-5/2 ARD, constant mean). Raw input and output units."""
    from benchmarks.partial_kgfn.batch.mcmc_network import get_mcmc_samples

    s = {k: v[draw] for k, v in get_mcmc_samples(model).items()}
    tf, of = model.transform_inputs, model.outcome_transform
    X = model._original_train_inputs
    Y = of.untransform(model.train_targets.reshape(-1, X.shape[0])[0].unsqueeze(-1))[0]
    yt = (torch.cat([Y, y_new]) - of.means[0]) / of.stdvs[0]

    def k(a, b):
        r = ((a[:, None, :] - b[None, :, :]) / s["lengthscale"]).pow(2).sum(-1).sqrt()
        return s["outputscale"] * (1 + 5**0.5 * r + 5 / 3 * r**2) * torch.exp(-(5**0.5) * r)

    XX = tf(torch.cat([X, x_new]))
    noise = torch.cat([torch.full((X.shape[0],), float(s["noise"])), torch.full((x_new.shape[0],), new_noise)])
    alpha = torch.linalg.solve(k(XX, XX) + torch.diag(noise), yt[:, 0] - s["mean"])
    return float((s["mean"] + k(tf(x_eval), XX) @ alpha) * of.stdvs[0, 0] + of.means[0, 0])


def test_condition_noiseless_passes_through_the_observations():
    """``condition_noiseless`` gives the new points their own noise. The fitted-noise
    conditioning it replaces, and GPyTorch's ``noise`` argument, do not (see its docstring)."""
    from benchmarks.partial_kgfn.batch.mcmc_network import condition_noiseless
    from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel

    dag, aii, models = _chain(K=2, M=4)
    root = _noisy_root(models)[0]
    x_new, x_other = torch.tensor([[0.37]]), torch.tensor([[0.8]])
    y_new = torch.tensor([[2.5]])  # far from the posterior mean (the data lie in [-1, 1])
    Xc, Yc = x_new.expand(4, 1, 1), y_new.expand(4, 1, 1)

    def mean(m, x):
        return BatchedMultiOutputGPyTorchModel.posterior(m, x.expand(4, 1, 1)).mean[..., 0, 0].detach()

    def exact(new_noise, x_eval):
        noises = new_noise if isinstance(new_noise, list) else [new_noise] * 4
        return torch.tensor([_exact_mean(root, c, x_new, y_new, noises[c], x_eval) for c in range(4)])

    fixed = condition_noiseless(root, Xc, Yc, noise=1e-6)
    assert (mean(fixed, x_new) - y_new).abs().max() < 1e-3  # noise 1e-6 leaves ~1e-4 here
    for x in (x_new, x_other):
        assert torch.allclose(mean(fixed, x), exact(1e-6, x), atol=1e-8)
    # the conditioning it replaces: the fitted noise at the new point, so it misses
    fitted = [float(v) for v in root.likelihood.noise.reshape(-1)]
    plain = root.condition_on_observations(X=Xc, Y=Yc)
    assert torch.allclose(mean(plain, x_new), exact(fitted, x_new), atol=1e-8)
    assert (mean(plain, x_new) - y_new).abs().min() > 0.05
    # GPyTorch 1.15.2: a ``noise`` argument shrinks the variance but leaves the mean, whose
    # updated cache is stored under a key that predictions never read
    tiny = root.condition_on_observations(X=Xc, Y=Yc, noise=torch.full_like(Yc, 1e-8))
    assert BatchedMultiOutputGPyTorchModel.posterior(tiny, Xc).variance.max() < 1e-6
    keys = {key[:2] for key in tiny.prediction_strategy._memoize_cache}
    if keys >= {("mean_cache", ()), ("mean_cache", ("ignore",))}:
        assert torch.allclose(mean(tiny, x_new), exact(fitted, x_new), atol=1e-8)


def test_fantasize_network_conditions_every_node_on_its_fantasy():
    from benchmarks.partial_kgfn.batch.mcmc_network import config_batch_shape, fantasize_network
    from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel

    dag, aii, models = _chain(K=3, M=4)
    models = _noisy_root(models)
    Xp = torch.rand(2, 3)
    for noise, tol in [(1e-6, 1e-3), (None, None)]:
        fm, s = fantasize_network(models, dag, aii, Xp, num_fantasies=6, seed=0, noise=noise)
        assert s.shape == (6, 4, 2, 3)
        assert all(config_batch_shape(m) == torch.Size([6, 4]) for m in fm)
        miss = []
        for k in range(3):  # node k of fantasy f, configuration c, at its own fantasized inputs
            x = Xp[:, [k]].expand(6, 4, 2, 1)
            if k:
                x = torch.cat([x, s[..., [k - 1]]], dim=-1)
            mean = BatchedMultiOutputGPyTorchModel.posterior(fm[k], x).mean[..., 0]
            miss.append(float((mean - s[..., k]).abs().max() / s[..., k].std()))
        if noise is None:
            assert miss[0] > 0.05  # fitted noise at the root: the fantasy network misses
        else:
            assert max(miss) < tol


def test_pending_points_and_fantasy_models_differ_by_a_constant():
    """Tower property for EI: qEI([x, x_p]) - E_fantasies[EI(x)] = EI(x_p) for every x,
    including x next to x_p, where conditioning with the fitted noise breaks it."""
    from benchmarks.partial_kgfn.batch.mcmc_network import (
        fantasize_network,
        network_qei_value,
        propagate,
    )

    dag, aii, models = _chain(K=2, M=3)
    models = _noisy_root(models)
    net = FullyBayesianNetwork(models, dag, aii, mode="aligned")
    Xp = torch.rand(1, 2, generator=torch.Generator().manual_seed(2))
    with torch.no_grad():
        f = net.samples(Xp.unsqueeze(0), draw_base_samples(1024, 1, 2, seed=1))[..., -1]
    best_f = float(f.mean())  # EI(x_p) is a sizable part of qEI near x_p
    g = torch.Generator().manual_seed(3)
    near = (Xp + 0.01 * torch.randn(8, 2, generator=g)).clamp(0, 1)
    X = torch.cat([near, torch.rand(24, 2, generator=g)]).unsqueeze(-2)
    with torch.no_grad():
        joint = network_qei_value(net, torch.cat([X, Xp.expand(32, 1, 2)], -2), best_f,
                                  draw_base_samples(4096, 2, 2, seed=2))
        ei_p = network_qei_value(net, Xp.unsqueeze(0), best_f, draw_base_samples(4096, 1, 2, seed=4))
        z = draw_base_samples(256, 1, 2, seed=3).reshape(256, 1, 1, 1, 1, 2)
        gaps = {}
        for noise in (1e-6, None):
            fm, s = fantasize_network(models, dag, aii, Xp, num_fantasies=256, seed=1, noise=noise)
            inc = torch.maximum(torch.tensor(best_f), s[..., -1].max(-1).values)
            # equal chunks of MC samples, so the mean is the same but memory stays < 1 GB
            fant = torch.stack([
                (propagate(fm, dag, aii, X, zc, model_batch_ndim=2)[..., 0, -1] - inc)
                .clamp_min(0).mean(dim=(0, 2, 3))
                for zc in z.split(32)
            ]).mean(0)
            gaps[noise] = (joint - fant - ei_p) / ei_p
    assert gaps[1e-6].abs().max() < 0.03  # near and far
    assert gaps[None][:8].mean() < -0.05  # fitted noise: spurious improvement next to x_p


def test_fantasy_network_logei_is_differentiable():
    from benchmarks.partial_kgfn.batch.mcmc_network import FantasyNetworkLogEI, fantasize_network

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
    from benchmarks.partial_kgfn.batch.mcmc_network import (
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

    from benchmarks.partial_kgfn.batch.mcmc_batch import fantasy_normals

    z = fantasy_normals(64, 3, 4, seed=0)
    first = torch.stack([z[k][:, 0] for k in range(4)])
    corr = torch.corrcoef(first)
    assert corr.sub(torch.eye(4)).abs().max() < 0.3
    a = draw_sobol_normal_samples(d=3, n=64, seed=0)[:, 0]
    b = draw_sobol_normal_samples(d=3, n=64, seed=62)[:, 0]
    assert torch.corrcoef(torch.stack([a, b]))[0, 1].abs() > 0.5  # the pitfall itself


# ---------------------------------------------------------------------------
# Local starts for the later greedy steps of a batch
# ---------------------------------------------------------------------------


def test_local_raw_samples_layout():
    from benchmarks.partial_kgfn.batch.mcmc_network import local_raw_samples
    from botorch.utils.sampling import draw_sobol_samples

    bounds = torch.tensor([[-1.0, -1.0, -1.0], [1.0, 1.0, 1.0]])
    centers = torch.tensor([[0.2, -0.3, 0.99], [0.0, 0.5, -0.5]])
    g = torch.Generator().manual_seed(0)
    raw = local_raw_samples(bounds, centers, n_sobol=32, n_local=500, sd=0.025, sobol_seed=7, generator=g)
    assert raw.shape == (32 + 2 * 500, 1, 3)
    assert torch.equal(raw[:32, 0], draw_sobol_samples(bounds=bounds, n=32, q=1, seed=7).squeeze(-2))
    loc = raw[32:, 0].reshape(2, 500, 3)
    assert (loc >= -1).all() and (loc <= 1).all()  # clamped to the box
    # sd 0.025 of the width (2) is 0.05, centered on each center (unclamped coordinates)
    assert torch.allclose(loc[1].mean(0), centers[1], atol=0.01)
    assert torch.allclose(loc[1].std(0), torch.full((3,), 0.05), rtol=0.15)


def test_greedy_batch_local_starts_matches_the_orc_runs():
    """The helper draws the same raw samples, in the same order, as the ORC runs'
    ``pending_local`` (``orc/grad_check.py``), so it picks the same batch."""
    from types import SimpleNamespace

    from benchmarks.partial_kgfn.batch.mcmc_network import greedy_batch_local_starts
    from benchmarks.partial_kgfn.orc.grad_check import pending_local

    dag, aii, models = _chain(K=2, M=3)
    net = FullyBayesianNetwork(models, dag, aii, mode="aligned")
    # Manu's box, [-1, 1]^d: the ORC code's sd of 0.05 is 0.025 of the width
    prob = SimpleNamespace(bounds=torch.tensor([[-1.0, -1.0], [1.0, 1.0]]))
    args = SimpleNamespace(n_mc=16, raw=16, restarts=2, maxiter=20)
    X_best, x1 = torch.rand(4, 2), torch.rand(1, 2)

    def acq_for(Xp):
        acq = NetworkQLogEI(net, best_f=0.5, n_mc=args.n_mc, seed=11)
        if Xp is not None:
            acq.set_X_pending(Xp)
        return acq

    ref = pending_local(net, prob, 0.5, x1, X_best, 3, args, 11)
    new = greedy_batch_local_starts(acq_for, prob.bounds, 3, X_best, first=x1, num_restarts=2,
                                    raw_samples=16, seed=11, maxiter=20)
    assert torch.equal(ref, new)


def test_local_starts_find_a_narrow_peak_next_to_a_center():
    """A narrow bump of acquisition value next to a center, with zero gradient elsewhere:
    128 Sobol raw samples miss it, and the local raw samples land on it."""
    from botorch.acquisition import AcquisitionFunction
    from botorch.optim import optimize_acqf
    from botorch.utils.transforms import t_batch_mode_transform

    from benchmarks.partial_kgfn.batch.mcmc_network import greedy_batch_local_starts

    peak = torch.tensor([0.61, 0.27, 0.43, 0.88])

    class Bump(AcquisitionFunction):
        def __init__(self):
            super().__init__(model=None)  # type: ignore[arg-type]

        @t_batch_mode_transform(expected_q=1)
        def forward(self, X):
            return torch.exp(-((X[..., 0, :] - peak) ** 2).sum(-1) / (2 * 0.02**2))

    bounds = torch.stack([torch.zeros(4), torch.ones(4)])
    torch.manual_seed(0)
    x_sobol, _ = optimize_acqf(Bump(), bounds=bounds, q=1, num_restarts=4, raw_samples=128)
    assert float(Bump()(x_sobol.unsqueeze(0))) < 0.5
    X_best = peak.unsqueeze(0) + 0.03  # an observed point near the bump
    batch = greedy_batch_local_starts(lambda Xp: Bump(), bounds, 2, X_best, first=x_sobol, seed=0)
    assert float(Bump()(batch[1:].unsqueeze(0))) > 0.99


# ---------------------------------------------------------------------------
# BoTorch's sample_around_best on a network acquisition
# ---------------------------------------------------------------------------


def _chain_data(K: int = 3, n: int = 12, seed: int = 0) -> tuple[torch.Tensor, torch.Tensor]:
    """The design points (``n x K``) and node outputs (``n x K``) ``_chain`` fits its nodes on."""
    X = torch.rand(n, K, generator=torch.Generator().manual_seed(seed))
    Y = torch.empty(n, K)
    for k in range(K):
        Y[:, k] = torch.sin(3 * X[:, k] + (Y[:, k - 1] if k else 0.0)) + 0.1 * k
    return X, Y


@pytest.mark.parametrize("mode", MODES)
def test_network_posterior_is_the_mc_mixture_mean_per_point(mode):
    from botorch.posteriors.ensemble import EnsemblePosterior

    dag, aii, models = _chain(K=3, M=4)
    net = FullyBayesianNetwork(models, dag, aii, mode=mode, n_mc=16)
    X = torch.rand(2, 5, 3)
    post = net.posterior(X, n_mc=16, seed=4)
    assert isinstance(post, EnsemblePosterior)
    assert post.mean.shape == (2, 5, 1)
    # the same base samples, one t-batch per point: the mean of the final node's samples
    z = draw_base_samples(16, 1, 3, seed=4)
    ref = net.posterior_mean(X.reshape(10, 1, 3), z).reshape(2, 5, 1)
    assert torch.allclose(post.mean, ref, atol=1e-12)
    assert net.posterior(X[0], n_mc=16, seed=4).mean.shape == (5, 1)


def test_sample_around_best_perturbs_the_best_observed_point():
    """Without ``X_baseline``, BoTorch's ``sample_points_around_best`` warns that it found no
    observed points and returns nothing, and ``optimize_acqf(..., sample_around_best=True)``
    evaluates only the Sobol raw samples (``gen_batch_initial_conditions`` records and drops
    the warning, so nothing reaches the caller). With it, there is no warning, and the raw
    samples include ``raw_samples`` points next to the best observed point."""
    import warnings

    from botorch.exceptions.warnings import BotorchWarning
    from botorch.optim import optimize_acqf
    from botorch.optim.initializers import sample_points_around_best

    K, raw, sigma = 3, 32, 1e-3
    dag, aii, models = _chain(K=K, M=4)
    X_obs, Y_obs = _chain_data(K=K)
    net = FullyBayesianNetwork(models, dag, aii, mode="aligned")
    bounds = torch.stack([torch.zeros(K), torch.ones(K)])
    # BoTorch ranks the observed points by the network's posterior mean (default n_mc and
    # seed, as it calls it); the nodes are near noise-free, so that is the observed output
    m = net.posterior(X_obs).mean.squeeze(-1).detach()
    assert torch.allclose(m, Y_obs[:, -1], atol=0.01)
    best = X_obs[m.argmax()]
    assert Y_obs[m.argmax(), -1] >= Y_obs[:, -1].max() - 0.01  # a best observed point

    def acq_with(X_baseline):
        acq = NetworkQLogEI(net, best_f=0.5, n_mc=16, seed=0, X_baseline=X_baseline)
        acq.set_X_pending(X_obs[:1])  # as in a later greedy step; the pending point is not perturbed
        return acq

    def around_best(acq):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            X = sample_points_around_best(acq, n_discrete_points=raw, sigma=sigma, bounds=bounds)
        return X, [str(x.message) for x in w if issubclass(x.category, BotorchWarning)]

    def raw_samples(acq):
        seen = []
        acq.register_forward_pre_hook(lambda mod, inp: seen.append(inp[0].detach().clone()))
        torch.manual_seed(0)
        optimize_acqf(acq, bounds=bounds, q=1, num_restarts=2, raw_samples=raw,
                      options={"sample_around_best": True, "sample_around_best_sigma": sigma,
                               "maxiter": 5})
        return seen[0][:, 0]  # the first evaluation is the raw samples, N x d

    X, msgs = around_best(acq_with(None))
    assert X is None and any("Failed to extract X_baseline" in msg for msg in msgs)
    assert raw_samples(acq_with(None)).shape == (raw, K)

    X, msgs = around_best(acq_with(X_obs))
    assert not msgs, msgs
    assert X.shape == (raw, K)
    assert ((X - best).abs() <= 5 * sigma).all()  # sigma is in units of the box width (1 here)
    X_raw = raw_samples(acq_with(X_obs))
    assert X_raw.shape == (2 * raw, K)
    near = ((X_raw - best).abs() <= 5 * sigma).all(dim=-1)
    assert near[raw:].all() and not near[:raw].any()  # appended after the Sobol points
