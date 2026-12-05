"""Tests for the per-node EIFN training data of the 5-node network (issue #265).

Run from the repository root:

    python -m pytest benchmarks/eifn_synthetic/test_training_data.py -q
"""

from __future__ import annotations

import warnings

import pytest
import torch
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.eifn_synthetic.five_node_mo_network import FiveNodeMOFunctionNetwork
from benchmarks.eifn_synthetic.training_data import node_training_data
from benchmarks.partial_kgfn.utils import construct_obs_set

warnings.filterwarnings("ignore")


@pytest.fixture(scope="module", params=[False, True], ids=["minimize", "negate"])
def problem(request):
    return FiveNodeMOFunctionNetwork(negate=request.param)


@pytest.fixture(scope="module")
def X(problem):
    return draw_sobol_samples(problem.feasible_bounds, n=42, q=1, seed=0).squeeze(-2)


def test_shapes(problem, X):
    train_X, train_Y = node_training_data(X, problem.evaluate(X))
    assert len(train_X) == len(train_Y) == len(problem.node_groups) == 5
    assert [t.shape for t in train_X] == [torch.Size([42, d]) for d in (20, 11, 22, 21, 2)]
    assert [t.shape for t in train_Y] == [torch.Size([42, m]) for m in (1, 2, 1, 2, 2)]
    for g, group in enumerate(problem.node_groups):
        assert train_X[g].shape[-1] == problem.node_dims[group[0]]
        assert train_Y[g].shape[-1] == len(group)


def test_each_node_input_gives_its_output(problem, X):
    """Evaluating node k on its own at train_X[k] returns train_Y[k], so every
    column is where the node expects it (x columns first, then parents)."""
    train_X, train_Y = node_training_data(X, problem.evaluate(X))
    for g, group in enumerate(problem.node_groups):
        torch.testing.assert_close(problem.evaluate(train_X[g], idx=group), train_Y[g])


def test_matches_the_problem_attributes_and_construct_obs_set(problem, X):
    Y = problem.evaluate(X)
    train_X, train_Y = node_training_data(X, Y)
    # the same lists, built from the problem's per-scalar-node attributes
    for g, group in enumerate(problem.node_groups):
        k = group[0]
        x_cols = X[..., problem.active_input_indices[k]]
        parent_cols = Y[..., problem.parent_nodes[k]]
        assert torch.equal(train_X[g], torch.cat((x_cols, parent_cols), dim=-1))
        assert torch.equal(train_Y[g], Y[..., group])
    # construct_obs_set's 8 per-scalar-node lists (the script's `else` branch)
    # repeat a node's train_X for each of its outputs and split its train_Y
    scalar_X, scalar_Y = construct_obs_set(X, Y, problem.parent_nodes, problem.active_input_indices)
    for g, group in enumerate(problem.node_groups):
        for j, k in enumerate(group):
            assert torch.equal(scalar_X[k], train_X[g])
            assert torch.equal(scalar_Y[k], train_Y[g][..., [j]])


def test_noisy_outputs_reach_the_children(problem, X):
    """With noise added to the outputs, as in the campaign script, each node's
    parent columns are its parent's noisy train_Y and the x columns are exact."""
    Y = problem.evaluate(X)
    gen = torch.Generator().manual_seed(0)
    noisy = Y + torch.randn(Y.shape, generator=gen, dtype=Y.dtype)
    train_X, train_Y = node_training_data(X, noisy)
    n_x = [20, 10, 20, 20, 0]  # x columns of nodes 1..5
    for g in range(5):
        assert torch.equal(train_X[g][..., : n_x[g]], X[..., : n_x[g]])
        if g > 0:
            assert torch.equal(train_X[g][..., n_x[g] :], train_Y[g - 1])
    assert torch.equal(torch.cat(train_Y, dim=-1), noisy)


def test_batch_shapes_and_wrong_widths(problem, X):
    Xb = X[:24].reshape(4, 6, 20)
    train_X, train_Y = node_training_data(Xb, problem.evaluate(Xb))
    assert all(t.shape[:-1] == (4, 6) for t in train_X + train_Y)
    with pytest.raises(ValueError, match="got 20 and 2"):
        node_training_data(X, problem(X))  # the 2 objectives, not all 8 outputs
    with pytest.raises(ValueError, match="got 19 and 8"):
        node_training_data(X[..., :19], problem.evaluate(X))


def test_a_gp_fits_on_each_node(problem, X):
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    from gpytorch.mlls import ExactMarginalLogLikelihood

    train_X, train_Y = node_training_data(X, problem.evaluate(X))
    for tx, ty in zip(train_X, train_Y):
        gp = SingleTaskGP(
            tx,
            ty,
            input_transform=Normalize(d=tx.shape[-1]),
            outcome_transform=Standardize(m=ty.shape[-1]),
        )
        fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
        mean = gp.posterior(tx[:5]).mean
        assert mean.shape == (5, ty.shape[-1]) and torch.isfinite(mean).all()
