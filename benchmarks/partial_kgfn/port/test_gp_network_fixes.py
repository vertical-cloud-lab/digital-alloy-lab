"""Regression tests for two bugs found by ``mcmc_shapes_probe.py`` (issues 104 and 343).

Run: ``python -m pytest benchmarks/partial_kgfn``. Uses MLE-fitted ``SingleTaskGP`` nodes on
a few Manu-problem points, so it takes seconds.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from botorch.utils.sampling import draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn.port.gp_network import GaussianProcessNetwork, fit_gp_network  # noqa: E402
from benchmarks.partial_kgfn.batch.manufacturing_problem import ManufacturingGPNetwork  # noqa: E402
from benchmarks.partial_kgfn.port.partial_kgfn import PartialKnowledgeGradientFN  # noqa: E402
from benchmarks.partial_kgfn.utils import construct_obs_set  # noqa: E402

torch.set_default_dtype(torch.double)


def _network(n: int = 10, seed: int = 0):
    prob = ManufacturingGPNetwork(node_costs=[5, 10, 10, 45], seed=0)
    X = draw_sobol_samples(bounds=prob.bounds, n=n, q=1, seed=seed).squeeze(-2)
    Y = prob.evaluate(X)
    tX, tY = construct_obs_set(X, Y, prob.parent_nodes, prob.active_input_indices)
    torch.manual_seed(seed)
    model = GaussianProcessNetwork(tX, tY, prob.dag, prob.active_input_indices)
    fit_gp_network(model)
    return prob, model


def test_condition_on_observations_uses_raw_inputs():
    """The new observation is stored at x_new (transformed once), not at T(T(x_new)).

    With the old double input transform the observation landed at the wrong place, so
    the conditioned mean at x_new moved less toward y_new (the probe measured 1.554
    instead of 1.987 for y_new = 2)."""
    _, model = _network()
    gp = model.node_GPs[0]
    x_new = torch.tensor([[0.3, -0.4]])
    y_new = torch.tensor([[2.0]])
    cond = model.condition_on_observations(X=[x_new, None, None, None], Y=[y_new, None, None, None])
    stored = cond.node_GPs[0].train_inputs[0][..., -1, :]
    assert torch.allclose(stored, gp.transform_inputs(x_new)[0])
    wrong = gp.condition_on_observations(X=gp.transform_inputs(x_new), Y=y_new,
                                         noise=torch.full((1, 1), 1e-6))
    before = float(gp.posterior(x_new).mean)
    after = float(cond.node_GPs[0].posterior(x_new).mean)
    old = float(wrong.posterior(x_new).mean)
    assert abs(after - 2.0) < abs(old - 2.0) and abs(after - 2.0) < abs(before - 2.0)


def test_pkgfn_fantasies_add_no_batch_dimension(monkeypatch):
    """Issue 104: the fantasy model used inside p-KGFN must keep the node's batch shape."""
    prob, model = _network()
    shapes = []
    original = GaussianProcessNetwork.condition_on_observations

    def spy(self, X, Y, Yvar=None, **kwargs):
        out = original(self, X, Y, Yvar, **kwargs)
        shapes.extend(out.node_GPs[k].batch_shape for k in range(self.n_nodes) if Y[k] is not None)
        return out

    monkeypatch.setattr(GaussianProcessNetwork, "condition_on_observations", spy)
    mask = torch.tensor([1, 0, 0, 0])
    acq = PartialKnowledgeGradientFN(
        model=model, d=4, q=1, node_dim=2, problem_bounds=prob.bounds,
        X_fantasies_candidates=draw_sobol_samples(bounds=prob.bounds, n=16, q=1, seed=1).squeeze(-2),
        X_evaluation_mask=mask, num_fantasies=2, current_value=torch.tensor(0.0),
    )
    with torch.no_grad():
        values = acq(torch.rand(3, 1, 2) * 2 - 1)
    assert torch.isfinite(values).all()
    assert shapes and all(s == torch.Size([]) for s in shapes)


@pytest.mark.parametrize("num_fantasies", [1, 3])
def test_network_fantasize_keeps_fantasy_dim_first(num_fantasies):
    """``GaussianProcessNetwork.fantasize`` with a sampler gives batch ``F`` per node."""
    from botorch.sampling import SobolQMCNormalSampler

    prob, model = _network()
    X0 = torch.rand(2, 2) * 2 - 1
    sampler = SobolQMCNormalSampler(sample_shape=torch.Size([num_fantasies]), seed=0)
    fm = model.fantasize(X=[X0], samplers=[sampler], evaluation_mask=torch.tensor([1, 0, 0, 0]))
    assert fm.node_GPs[0].batch_shape == torch.Size([num_fantasies])
    assert fm.node_GPs[0].posterior(X0).mean.shape == (num_fantasies, 2, 1)
