"""Tests for the ruggedness knob on the 5-node network (#265; Dec 4 follow-up on #275).

Run from the repository root:

    python -m pytest benchmarks/eifn_synthetic -q
"""

from __future__ import annotations

import warnings

import pytest
import torch
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.eifn_synthetic.five_node_mo_network import FiveNodeMOFunctionNetwork
from benchmarks.eifn_synthetic.tunable_network import TunableFiveNodeNetwork

warnings.filterwarnings("ignore")

#: domain of each intermediate output, for the node it feeds
DOMAINS = [(0.0, 1.0), (-5.12, 5.12), (-5.12, 5.12), (-5.0, 5.0), (0.0, 1.0), (-5.0, 5.0)]


def _feasible_points(problem, n=2048):
    X = draw_sobol_samples(problem.feasible_bounds, n=n, q=1, seed=0).squeeze(-2)
    lo, hi = problem.feasible_bounds
    corners = torch.stack([lo, hi])
    return torch.cat([X, corners])


def test_ruggedness_one_is_the_original():
    base = FiveNodeMOFunctionNetwork()
    tun = TunableFiveNodeNetwork(ruggedness=1.0)
    X = _feasible_points(base)
    assert torch.allclose(tun.evaluate(X), base.evaluate(X), atol=1e-9, rtol=0)
    assert tun.output_scaling.keys() == base.output_scaling.keys()
    for k, (src, dst) in base.output_scaling.items():
        assert tun.output_scaling[k][0] == pytest.approx(src, rel=1e-12)
        assert tun.output_scaling[k][1] == pytest.approx(dst)
    assert tun.node_names == base.node_names


@pytest.mark.parametrize("a", [1.0, 0.3, 0.1, 0.05, 0.0])
def test_outputs_stay_in_the_next_nodes_domain(a):
    p = TunableFiveNodeNetwork(ruggedness=a)
    Y = p.evaluate(_feasible_points(p))
    for c, (lo, hi) in enumerate(DOMAINS):
        assert float(Y[:, c].min()) >= lo - 1e-9, (a, c)
        assert float(Y[:, c].max()) <= hi + 1e-9, (a, c)


@pytest.mark.parametrize("a", [1.0, 0.3, 0.1, 0.05, 0.0])
def test_pareto_set_is_on_the_known_front(a):
    p = TunableFiveNodeNetwork(ruggedness=a)
    X = p.gen_pareto_set(25)
    lo, hi = p.feasible_bounds
    assert bool(((X >= lo - 1e-12) & (X <= hi + 1e-12)).all())
    Y = p.evaluate(X)
    f1, f2 = Y[:, 6], Y[:, 7]
    assert torch.allclose(f1, X[:, 0])
    assert torch.allclose(f2, 1 - f1.sqrt(), atol=1e-6)


def test_smoother_network_moves_less_per_step():
    """Objective 2 changes far less for a small input step at low ruggedness
    (the point of the knob)."""
    torch.manual_seed(0)
    p1, p01 = TunableFiveNodeNetwork(1.0), TunableFiveNodeNetwork(0.1)
    X = _feasible_points(p1, 512)
    lo, hi = p1.feasible_bounds
    step = 0.01 * (hi - lo) * torch.randn_like(X)
    X2 = torch.maximum(torch.minimum(X + step, hi), lo)

    def med(p):
        return float((p.evaluate(X2)[:, 7] - p.evaluate(X)[:, 7]).abs().median())

    assert med(p01) < 0.2 * med(p1)


def test_negative_ruggedness_is_rejected():
    with pytest.raises(ValueError):
        TunableFiveNodeNetwork(ruggedness=-0.1)
