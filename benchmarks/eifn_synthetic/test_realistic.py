"""Tests for the campaign layer of the synthetic test (``realistic.py``;
#265, asked for on #275 after the Dec 4 meeting).

Run from the repository root:

    python -m pytest benchmarks/eifn_synthetic -q
"""

from __future__ import annotations

import math
import warnings
from collections import Counter

import pytest
import torch

from benchmarks.eifn_synthetic.realistic import (
    CAP_WT,
    ELEMENTS,
    FAMILIES,
    ConstraintSpec,
    FailureSpec,
    NoiseSpec,
    RealisticCampaign,
    RealLikeConstraints,
    energy_density_J_mm3,
    family_x,
    liquidus_C,
    process_values,
)
from benchmarks.eifn_synthetic.training_data import node_training_data

warnings.filterwarnings("ignore")


@pytest.fixture(scope="module")
def camp():
    return RealisticCampaign(seed=0, n_reference=2**12)


@pytest.fixture(scope="module")
def cons():
    return RealLikeConstraints()


# ------------------------------------------------------------- constraints


def test_default_ruggedness_is_the_calibrated_one(camp):
    assert camp.ruggedness == 0.1
    assert camp.problem.ruggedness == 0.1


def test_sampler_is_feasible_and_sparse(cons):
    X = cons.sample(1000, seed=3)
    assert X.shape == (1000, 20)
    assert bool(cons.is_feasible(X).all())
    used = X[:, :10] > 0
    counts = Counter(int(k) for k in used.sum(-1))
    assert set(counts) == {1, 2, 3, 4}
    assert min(counts.values()) > 150  # roughly even over 1..4 additions
    assert bool((X[:, :10][used] >= cons.floors.expand(1000, 10)[used] - 1e-12).all())
    wt = X[:, :10] * torch.tensor(CAP_WT, dtype=X.dtype)
    assert float(wt.sum(-1).max()) <= 15.0 + 1e-9
    ved = energy_density_J_mm3(X)
    assert float(ved.min()) >= 40.0 - 1e-6 and float(ved.max()) <= 120.0 + 1e-6
    p = process_values(X)
    assert float((p[:, 9] - p[:, 8]).min()) >= 15.0 - 1e-6
    assert float((p[:, 0] - liquidus_C(X)).min()) >= 50.0 - 1e-6


def test_each_rule_rejects_what_it_should(cons):
    x = cons.sample(1, seed=5)[0]
    assert bool(cons.is_feasible(x))
    five = x.clone()
    five[:10] = 0.0
    five[[2, 3, 4, 5, 8]] = 0.2  # Mg, Si, Mn, Cr, Zn
    five[10] = 5.0  # hot melt, so only the count is wrong
    assert not bool(cons.is_feasible(five))
    under = five.clone()
    under[[4, 5]] = 0.0
    under[2] = 0.5 * float(cons.floors[2])  # Mg below its minimum dose
    assert not bool(cons.is_feasible(under))
    cold = x.clone()
    cold[1] = 1.0  # 1 wt% Zr: liquidus ~895 C
    cold[10] = -5.0  # melt at 700 C
    assert not bool(cons.is_feasible(cold))
    assert float(cons.superheat_margin(cold)) < 0


def test_normalized_constraints_match(cons):
    X = cons.sample(200, seed=7)
    Z = (X + 5.0) / 10.0  # the normalized form is for the full [-5, 5] box
    raw = cons.get_inequality_constraints()
    nrm = cons.get_inequality_constraints(normalized=True)
    for (i, c, r), (i2, c2, r2) in zip(raw, nrm):
        assert torch.equal(i, i2)
        s_raw = (X[:, i] * c).sum(-1) - r
        s_nrm = (Z[:, i2] * c2).sum(-1) - r2
        assert torch.allclose(s_raw, s_nrm, atol=1e-9)


def test_mg_si_cap_excludes_alsi10mg():
    x = torch.zeros(20, dtype=torch.double)
    x[:10] = family_x("AlSi10Mg-like")
    x[10] = 0.0
    assert bool(RealLikeConstraints().linear_slack(x).min() >= -1e-9)
    tight = RealLikeConstraints(ConstraintSpec(mg_si_cap_wt=6.0))
    assert float(tight.linear_slack(x).min()) < 0


def test_optimize_acqf_inside_an_element_set(camp, cons):
    """The linear and nonlinear constraints, ``fixed_features_for`` and
    ``bounds_for`` work in BoTorch's ``optimize_acqf`` and give a feasible point."""
    from botorch.acquisition import PosteriorMean
    from botorch.models import SingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    from botorch.optim import optimize_acqf

    X = cons.sample(30, seed=1)
    y = camp.problem.evaluate(X)[:, 7:8]
    model = SingleTaskGP(
        X, -y, input_transform=Normalize(d=20, bounds=camp.problem.feasible_bounds), outcome_transform=Standardize(m=1)
    )
    x0 = X[0]
    cand, _ = optimize_acqf(
        PosteriorMean(model),
        bounds=cons.bounds_for(x0),
        q=1,
        num_restarts=1,
        batch_initial_conditions=x0.view(1, 1, 20),
        inequality_constraints=cons.get_inequality_constraints(),
        nonlinear_inequality_constraints=cons.nonlinear_inequality_constraints,
        fixed_features=cons.fixed_features_for(x0),
        options={"batch_limit": 1, "maxiter": 50},
    )
    assert bool(cons.is_feasible(cand[0], tol=1e-6))
    assert torch.equal(cand[0, :10] > 0, x0[:10] > 0)


def test_feedstock_schedule():
    c = RealLikeConstraints(ConstraintSpec.with_feedstock_delays(zr=3, fe=9))
    assert not bool(c.available_mask(0)[ELEMENTS.index("Zr")])
    assert bool(c.available_mask(3)[ELEMENTS.index("Zr")])
    assert not bool(c.available_mask(8)[ELEMENTS.index("Fe")])
    assert bool(c.available_mask(None).all())
    X = c.sample(300, seed=2, run_index=0)
    assert float(X[:, ELEMENTS.index("Zr")].abs().max()) == 0.0
    assert float(X[:, ELEMENTS.index("Fe")].abs().max()) == 0.0


# ----------------------------------------------------- noise and failures


def test_noise_free_run_is_the_function():
    c = RealisticCampaign(seed=0, n_reference=2**12, noise=NoiseSpec.none(), failures=FailureSpec.none())
    X = c.constraints.sample(50, seed=4)
    rec = c.run(X)
    assert rec.status == ["COMPLETED"] * 50
    assert torch.equal(rec.X_realized, X) and torch.equal(rec.X_measured, X)
    assert torch.allclose(rec.Y, c.problem.evaluate(X), atol=1e-12)
    assert torch.allclose(rec.Y_actual, rec.Y)


def test_runs_are_reproducible():
    X = RealLikeConstraints().sample(20, seed=8)
    a = RealisticCampaign(seed=3, n_reference=2**12).run(X)
    b = RealisticCampaign(seed=3, n_reference=2**12).run(X)
    assert a.status == b.status
    assert torch.equal(torch.nan_to_num(a.Y, nan=-99.0), torch.nan_to_num(b.Y, nan=-99.0))


def test_noise_and_composition_losses(camp):
    X = camp.constraints.sample(400, seed=9)
    c = RealisticCampaign(seed=1, n_reference=2**12, failures=FailureSpec.none())
    rec = c.run(X)
    # Mg and Zn are lost to evaporation on average; Sc mostly recovered
    for e, lo, hi in (("Mg", 0.80, 0.95), ("Zn", 0.70, 0.90), ("Sc", 0.93, 1.0)):
        k = ELEMENTS.index(e)
        used = X[:, k] > 0
        ratio = (rec.X_realized[used, k] / X[used, k]).mean()
        assert lo < float(ratio) < hi, e
    # objective 2: replicate-level scatter is a few percent of the improvement room
    resid = rec.Y[:, 7] - rec.Y_actual[:, 7]
    assert 0.02 * c.improvement_room < float(resid.std()) < 0.5 * c.improvement_room
    # the reported burden is the measured Sc, not the charged one
    assert torch.equal(rec.Y[:, 6], rec.X_measured[:, 0])


def test_statuses_and_missing_data(camp):
    X = camp.constraints.sample(600, seed=11)
    c = RealisticCampaign(seed=2, n_reference=2**12)
    rec = c.run(X)
    counts = Counter(rec.status)
    n = len(rec.status)
    assert 0.40 < counts["COMPLETED"] / n < 0.75
    assert 0.05 < counts["FAILED@atomize"] / n < 0.16
    assert counts["ABANDONED@atomize"] > 0 and counts["ABANDONED@print"] > 0
    # first missing column for each status: what was measured before the stop
    first_missing = {
        "COMPLETED": 8,
        "FAILED@atomize": 1,
        "ABANDONED@atomize": 3,
        "FAILED@print": 3,
        "ABANDONED@print": 4,
        "FAILED@test": 4,
    }
    for r, s in enumerate(rec.status):
        k = first_missing[s]
        assert not bool(torch.isnan(rec.Y[r, :k]).any()), s
        assert bool(torch.isnan(rec.Y[r, k:]).all()), s
    failed_at_atomize = torch.tensor([s == "FAILED@atomize" for s in rec.status])
    assert bool((rec.cost[failed_at_atomize] == 1510.0).all())
    assert float(rec.cost.max()) == 4210.0


def test_run_checks_constraints(camp):
    x = camp.constraints.sample(1, seed=12)
    x[0, :10] = 0.3  # ten additions
    with pytest.raises(ValueError):
        camp.run(x)


def test_negate_flips_only_the_objectives():
    X = RealLikeConstraints().sample(10, seed=13)
    kw = dict(seed=4, n_reference=2**12, noise=NoiseSpec.none(), failures=FailureSpec.none())
    a = RealisticCampaign(**kw).run(X).Y
    b = RealisticCampaign(negate=True, **kw).run(X).Y
    assert torch.allclose(a[:, :6], b[:, :6]) and torch.allclose(a[:, 6:], -b[:, 6:])


# -------------------------------------------------- literature and seeds


def test_literature_data(camp):
    lit = camp.literature_data()
    X, Y, fam = lit["X"], lit["Y"], lit["family"]
    assert X.shape == (40, 20) and Y.shape == (40, 8) and len(fam) == 40
    assert set(fam) <= set(FAMILIES)
    assert bool(camp.constraints.is_feasible(X).all())
    assert not bool(torch.isnan(Y[:, 0]).any())  # node 1 is computed
    base = [i for i, f in enumerate(fam) if f in ("AlSi10Mg-like", "Scalmalloy-like")]
    assert len(base) >= 6
    assert not bool(torch.isnan(Y[base, 6:]).any())
    # most papers don't report the powder
    assert float(torch.isnan(Y[:, 1]).float().mean()) > 0.6


def test_literature_is_optimistic_on_strength(camp):
    X = camp.constraints.sample(2000, seed=14)
    d = camp.discrepancy(X)[:, 7]
    assert float(d.mean()) < -0.1 * camp.improvement_room


def test_initial_design_roles_and_feasibility(camp):
    recipe = {"baseline": 2, "literature": 3, "space_filling": 3, "sobol": 2}
    X0, roles = camp.initial_design(recipe)
    assert X0.shape == (10, 20)
    assert Counter(roles) == Counter({"baseline": 2, "literature": 3, "space_filling": 3, "sobol": 2})
    assert torch.equal(X0[0], camp.baselines[0]) and torch.equal(X0[1], camp.baselines[1])
    assert bool(camp.constraints.is_feasible(X0).all())
    rec = camp.run(X0)
    assert len(rec.status) == 10


def test_initial_design_waits_for_feedstock():
    c = RealisticCampaign(seed=0, n_reference=2**12, constraints=ConstraintSpec.with_feedstock_delays(zr=3, fe=9))
    X0, roles = c.initial_design({"baseline": 2, "literature": 2, "space_filling": 4})
    assert len(roles) == 8
    for i in range(len(X0)):
        assert bool(c.constraints.is_feasible(X0[i], run_index=i)), (i, roles[i])
    c.run(X0, run_index=0)  # the campaign accepts the order
    with pytest.raises(ValueError):
        c.initial_design({"baseline": 2})  # Scalmalloy-like needs Zr at run 1


def test_baselines_and_target(camp):
    b = camp.baselines
    assert bool(camp.constraints.is_feasible(b).all())
    assert torch.equal(b[0, :10], family_x("AlSi10Mg-like"))
    assert torch.equal(b[1, :10], family_x("Scalmalloy-like"))
    t = camp.target
    assert t["objective 1 below"] == pytest.approx(0.66 / 0.8)
    assert camp.improvement_room > 0.5


# ----------------------------------------------------------- training data


def test_node_training_data_complete_rows_match(camp):
    c = RealisticCampaign(seed=0, n_reference=2**12, noise=NoiseSpec.none(), failures=FailureSpec.none())
    X = c.constraints.sample(25, seed=15)
    rec = c.run(X)
    tx, ty = c.node_training_data(rec.X_measured, rec.Y)
    rx, ry = node_training_data(X, c.problem.evaluate(X))
    for a, b in zip(tx + ty, rx + ry):
        assert torch.allclose(a, b)


def test_node_training_data_drops_missing_rows(camp):
    X = camp.constraints.sample(200, seed=16)
    rec = RealisticCampaign(seed=5, n_reference=2**12).run(X)
    tx, ty = camp.node_training_data(rec.X_measured, rec.Y)
    assert [t.shape[-1] for t in tx] == [20, 11, 22, 21, 2]
    n = [t.shape[0] for t in ty]
    assert n[0] == 200 and n[0] >= n[1] >= n[2] >= n[3] == n[4]
    assert n[4] == sum(s == "COMPLETED" for s in rec.status)
    for t in tx + ty:
        assert not bool(torch.isnan(t).any())


# ------------------------------------------------------------------ optima


def test_front_with_the_sc_floor(camp):
    floor = float(camp.constraints.floors[0])
    assert floor == pytest.approx(0.1 / 0.8)
    assert camp.single_objective_optimum(0.05) == 1.0
    assert camp.single_objective_optimum(0.25) == pytest.approx(0.5)
    full = camp.problem.max_hv_for_ref_point([11.0, 11.0])
    assert full == pytest.approx(120 + 2 / 3, abs=1e-6)
    assert camp.max_hv() == pytest.approx(full - (2 / 3) * floor**1.5)


def test_burden_constraint(camp):
    idx, coef, rhs = camp.burden_constraint()
    X = camp.constraints.sample(500, seed=17)
    ok = (X[:, idx] * coef).sum(-1) >= rhs
    assert torch.equal(ok, X[:, 0] <= 0.825)
    assert camp.single_objective_optimum(0.825) == pytest.approx(1 - math.sqrt(0.825))


def test_pareto_set_breaks_the_sparsity_rule(camp):
    """The base problem's Pareto set uses all ten additions, so the sparsity
    rule moves the optimum (the README's 'what changes' note)."""
    X = camp.problem.gen_pareto_set(5)
    used = (X[:, :10] > 0).sum(-1)
    assert int(used.max()) > camp.constraints.spec.max_additions
    assert math.isfinite(float(camp.problem.evaluate(X)[:, 7].max()))
