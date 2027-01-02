"""Tests for the LPBF network with a composition effect (``lpbf_composition.py``).

Run from the repo root: ``python -m pytest benchmarks/partial_kgfn/composition -q`` (about a minute).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import torch
from botorch.utils.sampling import draw_sobol_samples
from scipy.optimize import minimize

from benchmarks.partial_kgfn import lpbf_problem as L
from benchmarks.partial_kgfn.composition import lpbf_composition as C
from benchmarks.partial_kgfn.utils import construct_obs_set

torch.set_default_dtype(torch.double)
OUT = Path(__file__).resolve().parent / "out"
LEVELS = ["weak", "medium", "strong"]


def _X(n=256, seed=3):
    return draw_sobol_samples(bounds=L.LPBFNetwork().bounds, n=n, q=1, seed=seed).squeeze(-2)


def test_none_is_lpbf_network():
    X = _X()
    new, old = C.CompositionLPBFNetwork("none"), L.LPBFNetwork()
    assert torch.equal(new.evaluate_true(X), old.evaluate_true(X))
    assert torch.equal(new.evaluate(X), old.evaluate(X))  # the same noise, too
    assert torch.equal(new.noise_sd, old.noise_sd)


@pytest.mark.parametrize("level", LEVELS)
def test_graph_window_and_noise_model_are_unchanged(level):
    new, old = C.CompositionLPBFNetwork(level), L.LPBFNetwork()
    assert new.parent_nodes == old.parent_nodes and new.active_input_indices == old.active_input_indices
    assert torch.equal(new.bounds, old.bounds) and new.noise_salt == old.noise_salt
    X = _X(64)
    Y = new.evaluate_true(X)
    assert torch.equal(new.objective(Y, X), old.objective(Y, X))  # the same window and penalty
    same = [0, 1, 2, 6, 7, 8, 9]  # nodes whose functions did not change
    tX, _ = construct_obs_set(X, Y, new.parent_nodes, new.active_input_indices)
    for k in same:
        assert torch.equal(new.node_fns[k](tX[k]), L.NODE_FNS[k](tX[k])), k


@pytest.mark.parametrize("level", LEVELS)
def test_node_inputs_follow_construct_obs_set(level):
    prob = C.CompositionLPBFNetwork(level)
    X = _X(64)
    Y = prob.evaluate_true(X)
    tX, tY = construct_obs_set(X, Y, prob.parent_nodes, prob.active_input_indices)
    for k in range(prob.n_nodes):
        assert torch.allclose(prob.node_fns[k](tX[k]), tY[k], atol=1e-12), k


@pytest.mark.parametrize("level", LEVELS)
def test_noise_levels_are_three_percent_of_the_ranges(level):
    prob = C.CompositionLPBFNetwork(level)
    assert max(abs(a - b) for a, b in zip(C.noise_levels(prob), C.NOISE_SD[level])) < 1e-6
    e = prob.evaluate(_X(2048)) - prob.evaluate_true(_X(2048))
    sd = e.std(dim=0) / prob.noise_sd
    assert ((sd > 0.9) & (sd < 1.1)).all(), sd


def test_trends():
    """The directions the docstring claims: packing rises toward the eutectic-like center; the
    bed's coupling is at most 0; width and depth rise with coupling at fixed settings."""
    pf = torch.linspace(0, 1, 11).unsqueeze(-1)
    atom = torch.full((11, 2), 0.5)
    for packing in (0.1, 0.3, 0.5):
        ad = C.apparent_density(pf, atom, packing)
        assert (ad.diff(dim=0) > 0).all()
        gain = ad - C.apparent_density(pf, atom, 0.0)
        assert float(gain[-1]) == pytest.approx(packing) and float(gain[7]) < 0.06 * packing  # pf 0.7
    prob = C.CompositionLPBFNetwork("strong")
    gen = torch.Generator().manual_seed(0)
    _, d50, ad = prob.powder(torch.rand(2000, 5, generator=gen))
    assert float(C.bed_coupling(d50, ad, prob.packing).max()) <= 0.0
    d50s = torch.tensor([[0.60], [0.70], [0.78]])
    ads = torch.tensor([[0.9], [0.8], [0.7]])  # coupling falls down the rows
    p, v, s = torch.full((3, 1), 0.7), torch.ones(3, 1), torch.ones(3, 1)
    mp = C.melt_pool(d50s, ads, p, v, s, prob.packing, prob.coupling)
    assert (mp.diff(dim=0) < 0).all()  # narrower and shallower as the bed gets worse
    same = C.melt_pool(d50s, ads, p, v, s, prob.packing, 0.0)
    assert torch.equal(same, demo_melt_pool(d50s, ads, p, v, s))


def demo_melt_pool(d50, ad, p, v, s):
    return L.demo.energy_delivery_fn(d50, ad, p, v, s)


def test_weights_for_gives_the_phase_fraction():
    prob = C.CompositionLPBFNetwork("medium")
    for pf in (1.0, 0.9, 0.5, 0.1, 0.01):
        x5 = torch.tensor(np.concatenate([C.weights_for(pf), [0.5, 0.5]])).unsqueeze(0)
        assert float(prob.powder(x5)[0][0]) == pytest.approx(pf, rel=1e-6, abs=1e-9)


def test_the_process_search_over_three_inputs_is_the_full_search():
    """Hatch 0 and rotation, contour, preheat and dwell 1 are optimal for any melt pool, so the
    8-input search can't beat ``process_value``'s search over power, speed and spot size."""
    prob = C.CompositionLPBFNetwork("strong")
    gen = torch.Generator().manual_seed(1)
    X5 = torch.rand(4, 5, generator=gen)
    _, d50, ad = prob.powder(X5)
    rng = np.random.default_rng(0)
    for i in range(len(X5)):
        v3, proc = C.process_value(prob, float(d50[i]), float(ad[i]))
        x = torch.cat([X5[i], torch.tensor(proc)]).unsqueeze(0)
        assert float(prob.objective_true(x)[0]) == pytest.approx(v3, abs=1e-12)

        def f(z):
            xt = torch.cat([X5[i], torch.tensor(z)]).unsqueeze(0)
            with torch.no_grad():
                return -float(prob.objective_true(xt)[0])

        for z0 in [proc] + [rng.random(8) for _ in range(3)]:
            r = minimize(f, z0, method="Powell", bounds=[(0.0, 1.0)] * 8, options={"xtol": 1e-8, "ftol": 1e-12})
            assert -r.fun <= v3 + 1e-7


def test_composition_matters_more_at_each_level():
    """The best powder of a far composition (phase fraction 0.05) falls further behind the best
    powder of the center as the level rises; with the level none the gap is under 1e-4."""
    gaps = []
    for level in ["none"] + LEVELS:
        prob = C.CompositionLPBFNetwork(level)
        vals = []
        for pf in (1.0, 0.05):
            w = C.weights_for(pf)
            a = np.stack(np.meshgrid(np.linspace(0, 1, 11), np.linspace(0, 1, 11)), -1).reshape(-1, 2)
            vals.append(max(C.powder_value(prob, np.concatenate([w, ai])) for ai in a[::4]))
        gaps.append(vals[0] - vals[1])
    assert abs(gaps[0]) < 1e-4
    assert gaps[1] < gaps[2] < gaps[3], gaps


@pytest.mark.parametrize("level", ["none"] + LEVELS)
def test_stored_optimum(level):
    path = OUT / f"optimum_{level}.json"
    if not path.exists():
        pytest.skip("run analyze.py first")
    opt = json.loads(path.read_text())
    prob = C.CompositionLPBFNetwork(level)
    x = torch.tensor(opt["x"]).unsqueeze(0)
    with torch.no_grad():
        assert float(prob.objective_true(x)[0]) == pytest.approx(opt["f"], abs=1e-12)
    assert opt["violation_at_optimum"] < 1e-9
    assert opt["phase_fraction"] > 0.999  # the best composition is the CALPHAD center
    X5 = torch.rand(40, 5, generator=torch.Generator().manual_seed(2))
    _, d50, ad = prob.powder(X5)
    assert all(C.process_value(prob, float(d50[i]), float(ad[i]))[0] <= opt["f"] + 1e-9 for i in range(40))
