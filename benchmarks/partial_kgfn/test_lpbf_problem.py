"""Tests for the LPBF network problem (item C of issue 343's third ORC session).

Run from the repo root: ``python -m pytest benchmarks/partial_kgfn/test_lpbf_problem.py``.
"""

from __future__ import annotations

import torch
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.partial_kgfn import lpbf_problem as L
from benchmarks.partial_kgfn.batch.mcmc_compare import saas_from_draws
from benchmarks.partial_kgfn.utils import construct_obs_set

torch.set_default_dtype(torch.double)


def _X(n=512, seed=3):
    prob = L.LPBFNetwork()
    return prob, draw_sobol_samples(bounds=prob.bounds, n=n, q=1, seed=seed).squeeze(-2)


def test_chain_matches_the_demo():
    prob, X = _X()
    assert torch.allclose(prob.evaluate_true(X)[:, -1], L.demo_chain(X), atol=1e-12)
    full = prob.evaluate_all(X)
    assert set(full) >= set(L.NAMES) | {"csc", "flowability", "elongation"}


def test_node_inputs_follow_construct_obs_set():
    """Each node function, fed the training inputs ``construct_obs_set`` builds from
    noiseless data, reproduces that node's values: the parents and active inputs are in the
    order the GP network uses."""
    prob, X = _X(64)
    Y = prob.evaluate_true(X)
    tX, tY = construct_obs_set(X, Y, prob.parent_nodes, prob.active_input_indices)
    for k in range(prob.n_nodes):
        assert tX[k].shape[-1] == prob.node_dims[k]
        assert torch.allclose(L.NODE_FNS[k](tX[k]), tY[k], atol=1e-12), k
        assert torch.allclose(prob.node_input(k, X, Y), tX[k])


def test_noise_is_fixed_per_point_and_at_its_level():
    prob, X = _X(4096)
    e1, e2 = prob.evaluate(X) - prob.evaluate_true(X), prob.evaluate(X) - prob.evaluate_true(X)
    assert torch.equal(e1, e2)  # a fixed function of the point
    assert not torch.equal(e1[0], e1[1])
    sd = e1.std(dim=0) / prob.noise_sd
    assert ((sd > 0.93) & (sd < 1.07)).all(), sd
    assert abs(float(torch.corrcoef(e1.T)[0, 4])) < 0.06  # independent across nodes


def test_noise_levels_are_three_percent_of_the_ranges():
    lv = L.noise_levels(0.03)
    assert max(abs(a - b) for a, b in zip(lv, L.NOISE_SD)) < 1e-6


def test_window_objective():
    prob = L.LPBFNetwork()
    corner = torch.tensor([[0.7, 0.2, 0.1, 0.0, 1.0, 1.0, 0.0, 1.0, 0.0, 1.0, 1.0, 1.0, 1.0]])
    Y = prob.evaluate_true(corner)
    assert float(Y[0, 5] / Y[0, 4]) > 0.8  # the unconstrained corner keyholes
    assert float(prob.objective_true(corner)) < float(Y[0, 9])
    opt = L.lpbf_optimum(n_log2=12, n_starts=8)
    x = torch.tensor(opt["x"]).unsqueeze(0)
    assert opt["violation_at_optimum"] < 1e-6
    assert abs(float(prob.objective_true(x)) - opt["f"]) < 1e-12
    assert L.LPBFNetwork(window=False).objective_true(x).item() == prob.evaluate_true(x)[0, 9].item()


def _fake_models(prob, X, Y, M=3, seed=0):
    g = torch.Generator().manual_seed(seed)
    tX, tY = construct_obs_set(X, Y, prob.parent_nodes, prob.active_input_indices)
    models = []
    for k in range(prob.n_nodes):
        d = tX[k].shape[-1]
        draws = {"mean": torch.randn(M, generator=g) * 0.1, "lengthscale": 0.5 + torch.rand(M, d, generator=g),
                 "noise": 1e-3 + 1e-2 * torch.rand(M, generator=g), "outputscale": 0.5 + torch.rand(M, generator=g)}
        models.append(saas_from_draws(tX[k], tY[k], draws))
    return models


def test_window_network_appends_the_objective():
    from benchmarks.partial_kgfn.batch.mcmc_network import draw_base_samples
    from benchmarks.partial_kgfn.orc import lpbf as LO

    prob, X = _X(12, seed=1)
    models = _fake_models(prob, X, prob.evaluate(X))
    net = LO.WindowNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
    Xc = draw_sobol_samples(bounds=prob.bounds, n=5, q=2, seed=9)  # batch 5, q 2
    z = draw_base_samples(4, 2, prob.n_nodes, seed=2)
    s = net.samples(Xc, z)  # n x batch x C x q x (K + 1)
    assert s.shape == (4, 5, 3, 2, prob.n_nodes + 1)
    for b in range(5):
        for j in range(2):
            ref = L.window_objective(s[:, b, :, j, 9], s[:, b, :, j, 4], s[:, b, :, j, 5], Xc[b, j, 8])
            assert torch.allclose(s[:, b, :, j, -1], ref)
