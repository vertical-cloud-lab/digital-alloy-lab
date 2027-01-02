"""Tests for the CALPHAD-features problem (``lpbf_calphad.py``) and its powders (``calphad_powders.py``).

Run from the repo root: ``python -m pytest benchmarks/partial_kgfn/composition/test_lpbf_calphad.py -q``.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import torch
from botorch.utils.sampling import draw_sobol_samples
from scipy.optimize import minimize

from benchmarks.partial_kgfn import lpbf_problem as LP
from benchmarks.partial_kgfn.composition import calphad_powders as CP
from benchmarks.partial_kgfn.composition import lpbf_calphad as L

torch.set_default_dtype(torch.double)
OUT = Path(__file__).resolve().parent / "out"
LEVELS = list(L.ACCURACY)


def _X(n=256, seed=3):
    return draw_sobol_samples(bounds=L.CalphadLPBFNetwork().bounds, n=n, q=1, seed=seed).squeeze(-2)


@pytest.mark.parametrize("level", LEVELS)
def test_noise_is_three_percent_of_each_range(level):
    prob = L.CalphadLPBFNetwork(level)
    assert L.noise_levels(prob) == pytest.approx(L.NOISE_SD[level], abs=2e-6)


def test_calphad_is_exact_at_none_and_wrong_elsewhere():
    c = LP.composition(_X(512)[:, :3])
    fr_c, ss_c = L.calphad(c)
    fr, ss = L.CalphadLPBFNetwork("none").truth(c)
    assert torch.equal(fr, fr_c.clamp(0.3, 1.0)) and torch.equal(ss, ss_c.clamp(0.0, 1.0))
    for level in ("small", "medium", "large"):
        fr, ss = L.CalphadLPBFNetwork(level).truth(c)
        assert (fr - fr_c).abs().max() > 0.01 and (ss - ss_c).abs().max() > 0.01


def test_error_is_small_where_alloys_are_well_studied():
    c = LP.composition(_X(2048)[:, :3])
    s = L.error_scale(c)
    assert s.min() >= L.ERROR_MIN - 1e-12 and s.max() <= 1.0 + 1e-12
    assert torch.allclose(L.error_scale(torch.tensor([[0.7, 0.3, 0.0]])), torch.tensor([L.ERROR_MIN]))
    assert torch.allclose(L.error_scale(torch.tensor([[0.3, 0.2, 0.5]])), torch.tensor([1.0]))
    amp = L.ACCURACY["large"]
    fr_c, ss_c = L.calphad(c)
    fr, ss = L.CalphadLPBFNetwork("large").truth(c)
    # the error never exceeds the amplitude times the error map (the field and the bias are at most 1)
    assert ((fr - fr_c).abs() <= amp * s + 1e-12).all() and ((ss - ss_c).abs() <= amp * s + 1e-12).all()
    low = c[:, 2] < 0.05
    assert (fr - fr_c)[low].abs().max() < 0.6 * (fr - fr_c)[c[:, 2] > 0.4].abs().max()


def test_calphad_overestimates_the_freezing_range_in_the_exotic_region():
    c = LP.composition(_X(4096)[:, :3])
    fr_c, _ = L.calphad(c)
    fr, _ = L.CalphadLPBFNetwork("medium").truth(c)
    exotic = c[:, 2] > 0.4
    assert float((fr - fr_c)[exotic].mean()) < -0.05


@pytest.mark.parametrize("level", LEVELS)
def test_node_functions_of_gp_inputs_match_the_forward_pass(level):
    prob = L.CalphadLPBFNetwork(level)
    X = _X(64)
    Y = prob.evaluate_true(X)
    Z = L.augment(X)
    for k in range(prob.n_nodes):
        assert torch.allclose(prob.node_fn(k, prob.node_input(k, Z, Y)), Y[:, [k]], atol=1e-12), k
    assert prob.node_dims == [7, 7, 5, 5, 5, 4, 8, 6]


def test_objective_is_lpbf_problems_window():
    prob = L.CalphadLPBFNetwork()
    X = _X(128)
    Y = prob.evaluate_true(X)
    want = LP.window_objective(Y[:, 7], Y[:, 2], Y[:, 3], X[:, 8])
    assert torch.equal(prob.objective(Y, X), want)
    assert torch.equal(prob.objective(Y, L.augment(X)), want)  # the hatch is column 8 of both


def test_direct_effects_need_printing_and_testing():
    """Cracking lowers part density and strengthening raises yield strength, at fixed parents."""
    prob = L.CalphadLPBFNetwork("medium")
    c_good, c_crack = torch.tensor([[0.7, 0.2, 0.1]]), torch.tensor([[0.2, 0.6, 0.2]])
    feats = lambda c: torch.cat([c, torch.stack(L.calphad(c), -1)], -1)  # noqa: E731
    parents6 = torch.tensor([[0.6, 0.9, 0.55]])  # depth, layer quality, stress
    pd_good = prob.node_fn(6, torch.cat([feats(c_good), parents6], -1))
    pd_crack = prob.node_fn(6, torch.cat([feats(c_crack), parents6], -1))
    assert float(pd_good - pd_crack) > 0.05
    ys_lo = prob.node_fn(7, torch.cat([feats(torch.tensor([[0.95, 0.04, 0.01]])), torch.tensor([[0.8]])], -1))
    ys_hi = prob.node_fn(7, torch.cat([feats(torch.tensor([[0.3, 0.5, 0.2]])), torch.tensor([[0.8]])], -1))
    assert float(ys_hi - ys_lo) > 0.05


def test_noise_is_a_fixed_function_of_the_point():
    prob = L.CalphadLPBFNetwork()
    X = _X(32)
    assert torch.equal(prob.evaluate(X), prob.evaluate(X))
    assert not torch.equal(prob.evaluate(X), prob.evaluate_true(X))
    x = {k: prob.node_input(k, L.augment(X[:1]), prob.evaluate_true(X[:1]))[0] for k in range(8)}
    assert prob.evaluate_nodes([2, 3], x, b"a") == prob.evaluate_nodes([2, 3], x, b"a")
    assert prob.evaluate_nodes([2], x, b"a") != prob.evaluate_nodes([2], x, b"b")


def test_augment_is_differentiable_in_the_weights():
    X = _X(4).requires_grad_(True)
    L.CalphadLPBFNetwork().objective_true(X).sum().backward()
    assert X.grad[:, :3].abs().sum() > 0


def test_best_process_is_power_speed_spot_search():
    """For a powder, the 3-input search with hatch 0 and the rest 1 matches a full 8-input search."""
    prob = L.CalphadLPBFNetwork("medium")
    for c, a in [((0.6, 0.25, 0.15), (0.3, 0.7)), ((0.5, 0.3, 0.2), (0.8, 0.2)), ((0.3, 0.4, 0.3), (0.5, 0.5))]:
        v3, x3 = L.process_value(prob, torch.tensor(c), torch.tensor(a))
        assert float(prob.objective_true(x3.unsqueeze(0))) == pytest.approx(v3, abs=1e-9)
        best = v3
        for start in (x3[5:].numpy(), np.full(8, 0.5)):
            def f(u):
                x = torch.cat([x3[:5], torch.tensor(np.clip(u, 0, 1))])
                return -float(prob.objective_true(x.unsqueeze(0)))
            r = minimize(f, start, method="Powell", bounds=[(0, 1)] * 8, options={"xtol": 1e-8, "ftol": 1e-12})
            best = max(best, -r.fun)
        assert best <= v3 + 2e-5


@pytest.mark.parametrize("level", LEVELS)
def test_optimum_file_is_consistent_and_beats_a_scan(level):
    path = OUT / f"calphad_optimum_{level}.json"
    if not path.exists():
        pytest.skip("run calphad_analysis.py first")
    opt = json.loads(path.read_text())
    prob = L.CalphadLPBFNetwork(level)
    x = torch.tensor(opt["x"])
    assert float(prob.objective_true(x.unsqueeze(0))) == pytest.approx(opt["f"], abs=1e-10)
    X = _X(2 ** 14, seed=11)
    with torch.no_grad():
        assert float(prob.objective_true(X).max()) <= opt["f"]


def test_ledger_prices_at_25_g_a_run():
    led = CP.Ledger()
    assert led.new_lot_price() == pytest.approx(2800.0)
    led.make("p")
    led.full_pass("p")
    assert led.spent == pytest.approx(2800.0)
    assert led.stock["p"] == pytest.approx(140.0)
    assert led.full_pass_price("p") == pytest.approx(1250.0)
    led.buy("b")
    assert led.full_pass_price("b") == pytest.approx(750.0)
    assert "calphad" not in [what for what, _, _ in led.log]


def test_baseline_starting_set():
    ps = CP.starting_set("baseline", 0)
    kinds = [p.kind for p in ps]
    assert len(ps) == 16 and {k: kinds.count(k) for k in CP.KINDS} == {
        "oem_bought": 4, "oem_inhouse": 4, "literature": 4, "ai": 2, "explore": 2}
    assert all(np.allclose(p.composition.sum(), 1.0) for p in ps)
    assert [p.key for p in CP.starting_set("baseline", 0)] == [p.key for p in ps]
    oem = [p for p in ps if p.kind.startswith("oem")]
    assert all(np.allclose(p.composition, CP.OEM[p.key.rsplit("_", 1)[0]]) for p in oem)
    for p in ps:
        fr, _ = L.calphad(torch.tensor(p.composition))
        if p.kind == "literature":
            assert float(fr) <= CP.LIT_MAX_FR
        assert (p.atomization is None) == (p.kind == "oem_bought")
    D = CP.powder_plan.design(0)
    assert all(np.allclose(p.process, D[i, 5:]) for i, p in enumerate(ps))


def test_vendor_powder_is_the_best_the_lab_could_make():
    prob = L.CalphadLPBFNetwork("medium")
    c = CP.OEM["oem_1"]
    a_v = np.array(CP.vendor_atomization("medium", tuple(c)))
    v_vendor, _ = L.process_value(prob, c, a_v)
    for a in ([0.2, 0.2], [0.5, 0.9], [0.9, 0.1]):
        assert L.process_value(prob, c, np.array(a))[0] <= v_vendor + 1e-6
