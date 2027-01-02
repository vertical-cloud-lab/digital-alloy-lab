"""Tests for pKGFN's full candidate search and the random-search arms on the LPBF network
(``orc/pkgfn_search.py``, ``orc/random_lpbf.py``; PR 468).

Run from the repo root: ``python -m pytest benchmarks/partial_kgfn/orc/test_pkgfn_search.py``.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest
import torch
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.partial_kgfn import pkgfn_lpbf as pl
from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork
from benchmarks.partial_kgfn.batch.mcmc_network import synthetic_saas_model
from benchmarks.partial_kgfn.orc import pkgfn_search as ps
from benchmarks.partial_kgfn.orc import random_lpbf as rl
from benchmarks.partial_kgfn.utils import construct_obs_set

torch.set_default_dtype(torch.double)


def _args(**kw):
    return SimpleNamespace(**{**pl.SETTINGS, "fantasies": 4, "window_draws": 4, "grid": 16, "inner_local": 8,
                              "n_cand": 6, "chunk": 2, **kw})


def _state(seed=0, n=6, M=4):
    prob = LPBFNetwork()
    X = draw_sobol_samples(bounds=prob.bounds, n=n, q=1, seed=seed).squeeze(-2)
    Y = prob.evaluate(X)
    tX, tY = construct_obs_set(X, Y, prob.parent_nodes, prob.active_input_indices)
    models = [synthetic_saas_model(tX[k], tY[k], num_draws=M, seed=seed + k) for k in range(prob.n_nodes)]
    lin = pl.Lineages.from_design(prob, X, Y)
    # one more record in each of the first groups, so a group has parents of its own making
    r = -1
    for g in range(3):
        u = torch.full((len(pl.GROUP_INPUTS[g]),), 0.3 + 0.1 * g)
        obs, true = lin.evaluate(g, r, u)
        r = lin.add(g, r, lin.new_prefix(g, r, u), obs, true, batch=1)
    x_rec = X[0].clone()
    args = _args()
    st = ps.StepState(models, lin, x_rec, pl.group_costs(), args, seed=7)
    return prob, models, lin, x_rec, args, st


def test_group_kg_is_lpbf_group_kg():
    prob, models, lin, x_rec, args, st = _state()
    c16 = ps.candidates16(st)
    for g in range(len(pl.GROUPS)):
        if not c16[g]:
            continue
        gkg = ps.GroupKG(st, g)
        par = [r for r, _, _ in c16[g]]
        U = torch.stack([u for _, u, _ in c16[g]])
        inputs = {k: torch.stack([lin.node_input(k, r, u) for r, u, _ in c16[g]]) for k in pl.GROUP_NODES[g]}
        ref = pl.lpbf_group_kg(models, prob, pl.GROUP_NODES[g], inputs, st.X_inner, st.z, st.cf, args.chunk, st.xi)
        assert torch.allclose(gkg(par, U), ref / pl.group_costs()[g], rtol=0, atol=1e-15)


def test_sixteen_candidate_search_is_pkgfn_step():
    prob, models, lin, x_rec, args, st = _state()
    ref = pl.pkgfn_step(models, lin, x_rec, pl.group_costs(), args, seed=7)
    step = ps.full_step(models, lin, x_rec, pl.group_costs(), args, seed=7, parts=("s16",), choose="s16")
    assert step["group"] == ref["group"] and step["parent"] == ref["parent"]
    assert torch.equal(step["own"], ref["own"]) and step["value"] == pytest.approx(ref["value"], rel=1e-12)
    for name, bg in ref["by_group"].items():
        assert step["by_group"][name]["n"] == bg["n"]
        if bg["n"]:
            assert step["by_group"][name]["kg_per_cost"] == pytest.approx(bg["kg_per_cost"], rel=1e-12, abs=1e-18)


def test_rank_one_update_gives_the_fantasy_models_values():
    prob, models, lin, x_rec, args, st = _state()
    c16 = ps.candidates16(st)
    for g in range(5):
        gkg = ps.GroupKG(st, g)
        inputs = gkg.node_inputs([r for r, _, _ in c16[g]][:4], torch.stack([u for _, u, _ in c16[g]])[:4])
        with torch.no_grad():
            assert torch.allclose(gkg.kg_diff(inputs), gkg.kg_of_inputs(inputs), rtol=1e-9, atol=1e-13)


@pytest.mark.parametrize("g", [0, 1, 2, 3, 4])
def test_kg_gradient_matches_finite_differences(g):
    prob, models, lin, x_rec, args, st = _state()
    gkg = ps.GroupKG(st, g)
    c16 = ps.candidates16(st)
    par = [r for r, _, _ in c16[g]][:3]
    U = torch.stack([u for _, u, _ in c16[g]])[:3].clamp(0.05, 0.95)  # away from the box's edges
    acq = ps.make_acquisition(gkg, scale=1e4)
    X = torch.cat([torch.tensor(par, dtype=torch.double).unsqueeze(-1), U], dim=-1).unsqueeze(-2)
    Xg = X.clone().requires_grad_(True)
    (grad,) = torch.autograd.grad(acq(Xg).sum(), Xg)
    h = 1e-6
    for i in range(len(par)):
        for j in range(1, X.shape[-1]):
            Xp, Xm = X.clone(), X.clone()
            Xp[i, 0, j] += h
            Xm[i, 0, j] -= h
            with torch.no_grad():  # finite differences of the runs' own computation
                fd = float(gkg([par[i]], Xp[i:i + 1, 0, 1:]) - gkg([par[i]], Xm[i:i + 1, 0, 1:])) * 1e4 / (2 * h)
            assert float(grad[i, 0, j]) == pytest.approx(fd, rel=1e-3, abs=1e-6)
        assert float(grad[i, 0, 0]) == 0.0  # the parent column carries no gradient


def test_refine_keeps_the_parent_and_never_lowers_a_start():
    prob, models, lin, x_rec, args, st = _state()
    gkg = ps.GroupKG(st, 2)
    par = lin.records(1)[:3]
    U0 = torch.full((3, 3), 0.5)
    v0 = gkg(par, U0)
    U, v = ps.refine(gkg, par, U0, maxiter=5, v0=v0)
    assert U.shape == U0.shape and ((U >= 0) & (U <= 1)).all()
    assert (v >= v0 - 1e-15).all()
    assert torch.allclose(v, gkg(par, U))  # the values are the runs' own computation


def test_full_search_is_never_below_the_sixteen_candidates():
    prob, models, lin, x_rec, args, st = _state()
    step = ps.full_step(models, lin, x_rec, pl.group_costs(), args, seed=7, maxiter=3, n_raw=2, n_raw_calphad=8,
                        calphad_starts=2)
    for name, res in step["searches"].items():
        if not res["s16"].get("n"):
            continue
        for part in ("s16_grad", "all", "full"):
            assert res[part]["kg_per_cost"] >= res["s16"]["kg_per_cost"] - 1e-15, (name, part)
        assert res["full"]["kg_per_cost"] >= max(res["s16_grad"]["kg_per_cost"], res["all"]["kg_per_cost"]) - 1e-15
        if pl.GROUP_INPUTS[pl.GROUPS.index(name)] and name != "calphad":
            assert res["n_eligible"] == len(lin.records(pl.GROUPS.index(name) - 1))  # every parent scored
    assert step["value"] == max(r["full"]["kg_per_cost"] for r in step["searches"].values() if r["full"].get("n"))


def test_fresh_values_at_the_steps_own_seed_are_the_in_sample_values():
    prob, models, lin, x_rec, args, st = _state()
    step = ps.full_step(models, lin, x_rec, pl.group_costs(), args, seed=7, maxiter=3, n_raw=2, n_raw_calphad=8,
                        calphad_starts=2)
    same = ps.fresh_values(models, lin, x_rec, pl.group_costs(), args, step["searches"], [7])
    other = ps.fresh_values(models, lin, x_rec, pl.group_costs(), args, step["searches"], [8, 9])
    n = 0
    for name, res in step["searches"].items():
        for part, c in res.items():
            if isinstance(c, dict) and c.get("n"):
                assert same[name][part]["mean"] == pytest.approx(c["kg_per_cost"], rel=1e-9, abs=1e-15)
                assert len(other[name][part]["values"]) == 2
                n += 1
    assert n >= 20
    # fresh draws give other estimates: the in-sample maximum is not reproduced by chance
    assert any(abs(other[nm][p]["mean"] - same[nm][p]["mean"]) > 1e-12 for nm in other for p in other[nm])


def test_density_and_tensile_groups_score_every_eligible_record():
    prob, models, lin, x_rec, args, st = _state(n=10)
    # thermal records with no density child yet: more of them than the 6 candidates
    r = lin.records(3)[0]
    for i in range(8):
        u = torch.tensor([0.1 + 0.1 * i, 0.5])
        obs, true = lin.evaluate(4, r, u)
        lin.add(4, r, lin.new_prefix(4, r, u), obs, true, batch=2)
    st = ps.StepState(models, lin, x_rec, pl.group_costs(), args, seed=7)
    res = ps.search_group(st, 5, ps.candidates16(st)[5], 3, 2, 8, 2)
    assert res["s16"]["n"] == args.n_cand and res["all"]["n"] == res["n_eligible"] == 8
    assert res["all"]["kg_per_cost"] >= res["s16"]["kg_per_cost"]


def test_random_steps_follow_the_lineage_rules_and_the_budget():
    prob = LPBFNetwork()
    X = draw_sobol_samples(bounds=prob.bounds, n=4, q=1, seed=0).squeeze(-2)
    lin = pl.Lineages.from_design(prob, X, prob.evaluate(X))
    costs = pl.group_costs()
    n0 = len(lin)
    steps = rl.random_steps(prob, lin, costs, budget=4 * 1051 + 3000, cost0=4 * 1051,
                            gen=torch.Generator().manual_seed(1))
    assert steps[-1]["cost"] >= 4 * 1051 + 3000 > steps[-2]["cost"]  # stops once the budget is reached
    seen_child = set()
    for i, s in enumerate(steps):
        g = pl.GROUPS.index(s["group"])
        r = n0 + i
        assert lin.group[r] == g and lin.parent[r] == s["parent"]
        if g > 0:
            assert lin.group[s["parent"]] == g - 1
        if not pl.GROUP_INPUTS[g]:  # density and tensile: one child per parent record
            assert (g, s["parent"]) not in seen_child
            seen_child.add((g, s["parent"]))
    assert sum(costs[pl.GROUPS.index(s["group"])] for s in steps) == steps[-1]["cost"] - 4 * 1051
