"""Tests of the starting sets and the stock ledger (``powder_plan.py``).

Run from the repo root: ``python -m pytest benchmarks/partial_kgfn/composition -q``.
"""

import math

import numpy as np
import pytest
import torch

from benchmarks.partial_kgfn.composition import lpbf_composition as C
from benchmarks.partial_kgfn.composition import powder_plan as P

torch.set_default_dtype(torch.double)


def test_with_enough_powder_per_run_the_ledger_charges_the_stored_runs_prices():
    """One run that covers every load: a full pass costs 1051 and a reuse pass 750, as before."""
    assert P.full_pass_new_price(250.0) == 1051.0
    led = P.Ledger(grams_per_run=250.0)
    led.full_pass_new("a")
    assert led.full_pass_price("a") == 750.0
    _, led = P.start("sobol", 0, 250.0)
    assert led.spent == 16 * 1051.0


def test_a_new_composition_pays_for_the_runs_its_tensile_load_needs():
    # 50 g a run: 35 g are left after tracks, pads, thermal and density; 164 g needs 3 more runs
    assert P.full_pass_new_price(50.0) == 1 + 300 + 750 + 3 * 250
    assert P.full_pass_new_price(25.0) == 1 + 300 + 750 + 7 * 250
    assert P.full_pass_new_price(100.0) == 1 + 300 + 750 + 1 * 250


def test_the_quoted_price_is_what_the_ledger_books():
    rng = np.random.default_rng(0)
    led = P.Ledger()
    led.make("a")
    led.make("b")
    led.buy("oem", 80.0)
    for _ in range(300):
        key = ["a", "b", "oem"][rng.integers(3)]
        group = P.DOWNSTREAM[rng.integers(len(P.DOWNSTREAM))]
        quoted, before = led.price(key, group), led.spent
        assert led.stock[key] >= 0
        led.run(key, group)
        assert led.spent - before == quoted
        assert led.stock[key] >= 0
    restocks = [what for what, key, _ in led.log if key == "oem" and what == "container"]
    assert len(restocks) >= 1  # the bought powder was restocked by the container, at its price
    assert all(usd == 80.0 for what, key, usd in led.log if what == "container")


def test_every_experiment_has_its_load_on_hand():
    led = P.Ledger(grams_per_run=20.0)
    led.full_pass_new("a")
    stock = 20.0
    for what, key, _ in led.log:
        if what in ("first_run",):
            stock = 20.0
        elif what == "restock_run":
            stock += 20.0
        elif what in P.LOADS:
            assert stock >= P.LOADS[what][0]
            stock -= P.LOADS[what][1]
    assert stock == pytest.approx(led.stock["a"])


@pytest.mark.parametrize("plan", list(P.PLANS))
def test_starting_sets_have_the_planned_kinds(plan):
    n = P.PLANS[plan]
    for seed in (0, 1, 7):
        powders = P.starting_set(plan, seed)
        kinds = [p.kind for p in powders]
        assert len(powders) == 16
        assert kinds.count("oem_bought") == kinds.count("oem_inhouse") == n["oem"]
        assert kinds.count("literature") == n["literature"]
        assert kinds.count("ai") == n["ai"]
        assert kinds.count("explore") == n["explore"]
        assert all((p.atomization is None) == (p.kind == "oem_bought") for p in powders)
        assert len({p.key for p in powders}) == 16
        # the same process inputs (and atomization, for in-house powders) as the stored design
        D = P.design(seed)
        for i, p in enumerate(powders):
            assert np.array_equal(p.process, D[i, 5:])
            if p.atomization is not None:
                assert np.array_equal(p.atomization, D[i, 3:5])


def test_the_kinds_sit_where_the_plan_says():
    prob = C.CompositionLPBFNetwork("medium")
    oem_pf = {}
    for seed in range(6):
        for p in P.starting_set("balanced", seed):
            pf = P.powder_properties(prob, p)[0]
            if p.kind.startswith("oem"):
                oem_pf.setdefault(p.key.split("_")[1], set()).add(round(pf, 12))
            if p.kind == "literature":
                assert pf >= P.LIT_MIN_PF - 1e-6
            if p.kind == "explore":
                assert pf < 0.05  # far from everything chosen before, so far from the center
    assert all(len(v) == 1 for v in oem_pf.values())  # the same OEM alloys on every seed
    assert sorted(oem_pf) == ["1", "2", "3"]


def test_the_vendors_powder_is_the_best_the_lab_could_make_of_the_alloy():
    """As good as any lab powder of the alloy on a grid of atomization settings, and never better
    than the optimum."""
    import json
    from pathlib import Path

    prob = C.CompositionLPBFNetwork("medium")
    f_star = json.loads((Path(C.__file__).parent / "out" / "optimum_medium.json").read_text())["f"]
    for c in list(P.OEM.values())[:2]:
        w = P.weights(c)
        pf, d50, ad = P.bought_powder(prob, w)
        assert pf == pytest.approx(float(P.phase_fraction(c)), rel=1e-3)
        v_bought = C.process_value(prob, d50, ad)[0]
        assert v_bought <= f_star + 1e-9
        for a in [(u, v) for u in np.linspace(0, 1, 5) for v in np.linspace(0, 1, 5)]:
            assert C.powder_value(prob, np.concatenate([w, a])) <= v_bought + 1e-9


def test_objective_on_powder_is_the_networks_objective():
    prob = C.CompositionLPBFNetwork("strong")
    X = torch.rand(64, 13, generator=torch.Generator().manual_seed(3))
    _, d50, ad = prob.powder(X[:, :5])
    with torch.no_grad():
        full = prob.objective_true(X)
    for i in range(len(X)):
        v = float(C.objective_on_powder(prob, float(d50[i]), float(ad[i]), X[i, 5:]))
        assert v == pytest.approx(float(full[i]), abs=1e-12)
        assert math.isfinite(v)
