"""Tests for pKGFN on the LPBF network (``pkgfn_lpbf.py``, issue 464). Some tests compare its
group knowledge gradient with the batch code's (``batch/mcmc_batch.group_kg_values``), which
matches it with the plug-in window. The replay of a logged run is tested in
``orc/test_resume.py``.

Run from the repo root: ``python -m pytest benchmarks/partial_kgfn/test_pkgfn_lpbf.py``.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest
import torch
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.partial_kgfn.batch import mcmc_batch as mb
from benchmarks.partial_kgfn import pkgfn_lpbf as pl
from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork, demo
from benchmarks.partial_kgfn.batch.manufacturing_problem import ManufacturingGPNetwork
from benchmarks.partial_kgfn.batch.mcmc_network import (
    grid_value,
    mixture_fantasy_condition,
    synthetic_saas_model,
)
from benchmarks.partial_kgfn.utils import construct_obs_set

torch.set_default_dtype(torch.double)


def _design(prob, n=6, seed=0):
    X = draw_sobol_samples(bounds=prob.bounds, n=n, q=1, seed=seed).squeeze(-2)
    return X, prob.evaluate(X)


def _models(prob, X, Y, M=4, seed=0):
    tX, tY = construct_obs_set(X, Y, prob.parent_nodes, prob.active_input_indices)
    return [synthetic_saas_model(tX[k], tY[k], num_draws=M, seed=seed + k) for k in range(prob.n_nodes)]


# ---------------------------------------------------------------------------
# Groups and costs
# ---------------------------------------------------------------------------


def test_group_costs_sum_to_the_files_full_pipeline():
    assert sum(pl.group_costs()) == demo.FULL_PIPELINE_COST == 1051
    assert pl.group_costs()[1] == 200 + 50 + 30 + 20  # atomization shared by three measurements
    assert sum(pl.group_costs(atomization=20.0)) == 871


def test_groups_partition_the_nodes_along_one_chain():
    prob = LPBFNetwork()
    nodes = sorted(k for ks in pl.GROUP_NODES for k in ks)
    assert nodes == list(range(prob.n_nodes))
    ends = 0
    for g, ins in enumerate(pl.GROUP_INPUTS):
        assert ins == list(range(ends, ends + len(ins)))  # each group adds the next inputs
        ends += len(ins)
        assert pl.END[g] == ends
        for k in pl.GROUP_NODES[g]:
            assert set(prob.active_input_indices[k]) <= set(ins)
            for j in prob.parent_nodes[k]:
                assert pl.NODE_GROUP[j] < g  # every parent is observed upstream on the lineage
    assert ends == prob.dim


# ---------------------------------------------------------------------------
# Lineages
# ---------------------------------------------------------------------------


def test_design_lineages_give_construct_obs_sets_inputs():
    prob = LPBFNetwork()
    X, Y = _design(prob)
    tX, tY = construct_obs_set(X, Y, prob.parent_nodes, prob.active_input_indices)
    lin = pl.Lineages.from_design(prob, X, Y)
    assert len(lin) == X.shape[0] * len(pl.GROUPS)
    for g, ks in enumerate(pl.GROUP_NODES):
        recs = lin.records(g)
        for i, r in enumerate(recs):
            own = lin.prefix[r][pl.GROUP_INPUTS[g]] if pl.GROUP_INPUTS[g] else torch.zeros(0)
            for k in ks:
                assert torch.allclose(lin.node_input(k, lin.parent[r], own), tX[k][i])
                assert lin.obs[r][k] == pytest.approx(float(tY[k][i, 0]))
    assert torch.equal(lin.complete_inputs(), X)


def test_partial_evaluations_follow_the_true_network_with_fixed_noise():
    prob = LPBFNetwork()
    X, Y = _design(prob, n=2)
    lin = pl.Lineages.from_design(prob, X, Y)
    x = draw_sobol_samples(bounds=prob.bounds, n=1, q=1, seed=7).squeeze()
    true_all = prob.evaluate_true(x.unsqueeze(0))[0]
    parent, z = -1, []
    for g, ks in enumerate(pl.GROUP_NODES):
        own = x[pl.GROUP_INPUTS[g]] if pl.GROUP_INPUTS[g] else torch.zeros(0)
        obs, true = lin.evaluate(g, parent, own)
        assert lin.evaluate(g, parent, own) == (obs, true)  # a fixed function of the inputs
        for k in ks:
            assert true[k] == pytest.approx(float(true_all[k]))
            z.append((obs[k] - true[k]) / float(prob.noise_sd[k]))
        parent = lin.add(g, parent, lin.new_prefix(g, parent, own), obs, true, batch=1)
    assert torch.equal(lin.complete_inputs()[-1], x)
    assert all(abs(v) < 5 for v in z) and len(set(z)) == len(z)


def test_candidates_come_from_one_lineage_each():
    prob = LPBFNetwork()
    X, Y = _design(prob, n=5)
    lin = pl.Lineages.from_design(prob, X, Y)
    # an unfinished lineage: a new composition, atomized, with no single track yet
    w = torch.tensor([0.6, 0.3, 0.1], dtype=torch.double)
    o, t = lin.evaluate(0, -1, w)
    rc = lin.add(0, -1, w, o, t, 1)
    a = torch.tensor([0.2, 0.9], dtype=torch.double)
    o, t = lin.evaluate(1, rc, a)
    rp = lin.add(1, rc, lin.new_prefix(1, rc, a), o, t, 2)
    x_rec = X[0]
    score = torch.linspace(0, 1, len(lin))
    gen = torch.Generator().manual_seed(0)
    for g in range(len(pl.GROUPS)):
        cands = pl.group_candidates(lin, g, x_rec, score, 8, 0.025, gen, sobol_seed=g)
        # every thermal and density record already has its child: nothing to measure there
        assert bool(cands) == bool(pl.GROUP_INPUTS[g])
        for r, u, kind in cands:
            assert u.shape[-1] == len(pl.GROUP_INPUTS[g])
            assert (r == -1) == (g == 0)
            if g:
                assert lin.group[r] == g - 1
                vals = lin.lineage_obs(r)
                for k in pl.GROUP_NODES[g]:
                    gp_in = lin.node_input(k, r, u)
                    par = gp_in[len(prob.active_input_indices[k]):]
                    assert par.tolist() == [vals[j] for j in prob.parent_nodes[k]]
            if not pl.GROUP_INPUTS[g]:
                assert kind == "eligible" and not lin.children[r]
            assert not lin.has_prefix(g, lin.new_prefix(g, r, u))
    # the energy group can continue the new powder
    gen = torch.Generator().manual_seed(1)
    energy = pl.group_candidates(lin, 2, x_rec, torch.where(torch.arange(len(lin)) == rp, 9.0, 0.0),
                                 8, 0.025, gen, sobol_seed=3)
    assert any(r == rp and kind == "local" for r, _, kind in energy)


# ---------------------------------------------------------------------------
# The knowledge gradient
# ---------------------------------------------------------------------------


def _old_kg_values(models, prob, pending, k, cands, X_grid, z, zp, cf, cfp, method, chunk):
    """``mcmc_batch.kg_values`` before issue 464 (Manu's pKGFN), verbatim."""
    dag, aii = prob.dag, prob.active_input_indices
    by_node = mb._by_node(pending)
    with torch.no_grad():
        if method == "pending":
            base = list(models)
            for j, Pj in by_node.items():
                base[j] = mixture_fantasy_condition(models[j], Pj, z[j][:, :Pj.shape[0]], cf)
            nd = 2 if by_node else 1
            baseline = grid_value(base, dag, aii, X_grid, batch_ndim=nd).mean()
            vals = []
            for i in range(0, cands.shape[0], chunk):
                cc = cands[i:i + chunk]
                mods = list(base)
                pk = by_node.get(k)
                Pk = cc.unsqueeze(-2) if pk is None else torch.cat(
                    [pk.expand(cc.shape[0], *pk.shape), cc.unsqueeze(-2)], dim=-2)
                mods[k] = mixture_fantasy_condition(models[k], Pk, z[k][:, :Pk.shape[-2]], cf)
                vals.append(grid_value(mods, dag, aii, X_grid, batch_ndim=3).mean(-1))
            return torch.cat(vals) - baseline
        pm = list(models)
        for j, Pj in by_node.items():
            pm[j] = mixture_fantasy_condition(models[j], Pj, zp[j][:, :Pj.shape[0]], cfp)
        nd = 2 if by_node else 1
        baseline = grid_value(pm, dag, aii, X_grid, batch_ndim=nd).mean()
        extra = 1 if (by_node and k not in by_node) else 0
        vals = []
        for i in range(0, cands.shape[0], chunk):
            cc = cands[i:i + chunk]
            mods = list(pm)
            mods[k] = mixture_fantasy_condition(pm[k], cc.unsqueeze(-2), z[k][:, :1], cf, extra_dims=extra)
            v = grid_value(mods, dag, aii, X_grid, batch_ndim=nd + 2)
            vals.append(v.flatten(1).mean(-1))
        return torch.cat(vals) - baseline


@pytest.mark.parametrize("method", ["pending", "fantasy"])
@pytest.mark.parametrize("with_pending", [False, True])
def test_group_kg_is_manus_kg_for_one_node(method, with_pending):
    prob = ManufacturingGPNetwork(node_costs=[5, 10, 10, 45], seed=0)
    X, Y = _design(prob, n=8)
    models = _models(prob, X, Y)
    data = mb.NodeData(prob, X, Y)
    cands = mb.node_candidates(prob, data, 6, seed=3)
    X_grid = draw_sobol_samples(bounds=prob.bounds, n=32, q=1, seed=5).squeeze(-2)
    z = mb.fantasy_normals(4, 2, prob.n_nodes, seed=11)
    zp = mb.fantasy_normals(2, 2, prob.n_nodes, seed=13)
    cf, cfp = torch.arange(4) % 4, torch.arange(2) % 4
    pending = [(0, cands[0][0])] if with_pending else []
    tested = 0
    for k in range(prob.n_nodes):
        if cands[k].shape[0] < 2:  # after full evaluations, node 1 has no unevaluated parent value
            continue
        tested += 1
        old = _old_kg_values(models, prob, pending, k, cands[k][1:], X_grid, z, zp, cf, cfp, method, 2)
        new = mb.kg_values(models, prob, pending, k, cands[k][1:], X_grid, z, zp, cf, cfp, method, 2)
        assert torch.equal(old, new)
    assert tested >= 3


def test_grid_value_objective_defaults_to_the_last_node():
    prob = LPBFNetwork()
    X, Y = _design(prob)
    models = _models(prob, X, Y)
    G = draw_sobol_samples(bounds=prob.bounds, n=16, q=1, seed=1).squeeze(-2)
    a = grid_value(models, prob.dag, prob.active_input_indices, G, batch_ndim=1)
    b = grid_value(models, prob.dag, prob.active_input_indices, G, batch_ndim=1,
                   objective=lambda m, X: m[..., -1])
    w = grid_value(models, prob.dag, prob.active_input_indices, G, batch_ndim=1, objective=prob.objective)
    assert torch.equal(a, b)
    assert float(w) <= float(a)  # the window only subtracts


def test_a_group_fantasizes_all_its_nodes():
    prob = LPBFNetwork()
    X, Y = _design(prob)
    models = _models(prob, X, Y)
    lin = pl.Lineages.from_design(prob, X, Y)
    G = draw_sobol_samples(bounds=prob.bounds, n=32, q=1, seed=2).squeeze(-2)
    z = mb.fantasy_normals(4, 1, prob.n_nodes, seed=3)
    cf = torch.arange(4) % 4
    r = lin.records(1)[0]  # a powder: candidates for the energy group (width and depth)
    own = draw_sobol_samples(bounds=prob.bounds[:, [5, 6, 7]], n=3, q=1, seed=4).squeeze(-2)
    inputs = {k: torch.stack([lin.node_input(k, r, u) for u in own]) for k in (4, 5)}
    args = (prob.dag, prob.active_input_indices, [])
    both = mb.group_kg_values(models, *args, [4, 5], inputs, G, z, None, cf, None, "pending", 2,
                              objective=prob.objective)
    width = mb.group_kg_values(models, *args, [4], {4: inputs[4]}, G, z, None, cf, None, "pending", 2,
                               objective=prob.objective)
    assert both.shape == (3,) and torch.isfinite(both).all()
    assert not torch.allclose(both, width)
    # by hand: both nodes conditioned with the same configuration per fantasy
    mods = list(models)
    for k in (4, 5):
        mods[k] = mixture_fantasy_condition(models[k], inputs[k][:2].unsqueeze(-2), z[k][:, :1], cf)
    v = grid_value(mods, prob.dag, prob.active_input_indices, G, batch_ndim=3, objective=prob.objective)
    base = grid_value(models, prob.dag, prob.active_input_indices, G, batch_ndim=1, objective=prob.objective)
    assert torch.allclose(v.mean(-1) - base, both[:2])


# ---------------------------------------------------------------------------
# A short run on synthetic node models (no NUTS)
# ---------------------------------------------------------------------------


SHORT = {**pl.SETTINGS, "n_init": 6, "fantasies": 4, "chunk": 4, "grid": 16, "inner_local": 8, "n_cand": 4,
         "warmup": 0, "samples": 0, "thinning": 1, "max_batches": 3, "rec_starts": 1, "atomization_cost": 200.0}


def short_run(monkeypatch, **over):
    """A few steps on synthetic node models (no NUTS) from a 6-point design."""
    def initial_fit(prob_, seed, init_dir, n_init):
        X = draw_sobol_samples(bounds=prob_.bounds, n=n_init, q=1, seed=seed).squeeze(-2)
        Y = prob_.evaluate(X)
        return X, Y, _models(prob_, X, Y), 0.0

    def fit(train_X, train_Y, seed, warmup=0, samples=0, thinning=1):
        return synthetic_saas_model(train_X, train_Y, num_draws=4, seed=seed % 1000)

    monkeypatch.setattr(pl, "initial_fit", initial_fit)
    monkeypatch.setattr(pl, "fit_node", fit)
    return pl.run_pkgfn_lpbf(0, SimpleNamespace(**{**SHORT, **over}), 0.7282, None)


def test_short_run_charges_group_costs(monkeypatch):
    res = short_run(monkeypatch)
    h = res["history"]
    costs = pl.group_costs()
    assert len(h) == 4 and res["truncated"]  # stopped by max_batches
    assert h[0]["cost"] == 6 * 1051 and res["budget"] == 30 * 1051
    for a, b in zip(h, h[1:]):
        g = pl.GROUPS.index(b["group"])
        assert b["cost"] - a["cost"] == costs[g]
        assert b["n_eval"][g] == a["n_eval"][g] + 1
    new = [rec for rec in res["records"] if rec["batch"] > 0]
    assert len(new) == 3
    for rec in new:
        g = pl.GROUPS.index(rec["group"])
        assert (rec["parent"] < 0) == (g == 0)
        if g:
            assert res["records"][rec["parent"]]["group"] == pl.GROUPS[g - 1]
    assert all(0 <= e["regret_refined"] for e in h)
    assert sum(res["spend"]) == h[-1]["cost"] - h[0]["cost"]


def test_a_step_that_costs_more_than_is_left_ends_the_run(monkeypatch):
    """With single tracks (100) always chosen and 250 left after the design, the run takes two
    and stops with 50 unspent, rather than pass the budget or take a cheaper group."""
    def kg(models, prob, nodes, inputs, X_inner, z, cf, chunk, xi):
        return torch.full((inputs[nodes[0]].shape[0],), 100.0 if nodes == [4, 5] else 0.0)

    monkeypatch.setattr(pl, "lpbf_group_kg", kg)
    res = short_run(monkeypatch, evals=250 / 1051, max_batches=10)
    assert [e["group"] for e in res["history"][1:]] == ["energy", "energy"] and not res["truncated"]
    assert res["history"][-1]["cost"] == 6 * 1051 + 200 <= res["budget"]


# ---------------------------------------------------------------------------
# The LPBF inner value: marginal means, the expected window, the fantasies
# ---------------------------------------------------------------------------


def _lpbf_setup(n=6, seed=0):
    prob = LPBFNetwork()
    X, Y = _design(prob, n=n, seed=seed)
    return prob, X, Y, _models(prob, X, Y), pl.Lineages.from_design(prob, X, Y)


def test_marginal_means_match_the_joint_evaluation():
    from benchmarks.partial_kgfn.batch.mcmc_network import propagate_mean

    prob, X, Y, models, lin = _lpbf_setup()
    G = draw_sobol_samples(bounds=prob.bounds, n=24, q=1, seed=3).squeeze(-2)
    z = mb.fantasy_normals(4, 1, prob.n_nodes, seed=3)
    mods = list(models)
    r = lin.records(1)[0]
    own = torch.rand(3, 3, generator=torch.Generator().manual_seed(0), dtype=torch.double)
    for k in (4, 5):
        P = torch.stack([lin.node_input(k, r, u) for u in own]).unsqueeze(-2)
        mods[k] = mixture_fantasy_condition(models[k], P, z[k][:, :1], torch.arange(4) % 4)
    for ms, nd in ((models, 1), (mods, 3)):
        a = propagate_mean(ms, prob.dag, prob.active_input_indices, G, nd)
        b = propagate_mean(ms, prob.dag, prob.active_input_indices, G, nd, marginal=True)
        m, v = pl.propagate_mean_var(ms, prob, G, nd)
        assert a.shape == b.shape == m.shape
        assert torch.allclose(a, b, atol=1e-10) and torch.allclose(a, m, atol=1e-10)
        assert set(v) == {4, 5} and all((v[k] >= 0).all() for k in v)


def test_fantasy_log_density_is_each_configurations_predictive():
    prob, X, Y, models, lin = _lpbf_setup()
    k = 4
    P = torch.stack([lin.node_input(k, lin.records(1)[0], torch.tensor([0.5, 0.4, 0.3]))]).unsqueeze(-2)
    z = mb.fantasy_normals(4, 1, prob.n_nodes, seed=1)[k][:, :1]
    cf = torch.arange(4) % 4
    fm, ll = mixture_fantasy_condition(models[k], P, z, cf, return_loglik=True)
    assert ll.shape == (1, 4, 4)
    from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel

    post = BatchedMultiOutputGPyTorchModel.posterior(models[k], P.reshape(1, 1, 1, -1), observation_noise=True)
    mean, sd = post.mean[0, :, 0, 0], post.variance[0, :, 0, 0].sqrt()  # C
    y = mean[cf] + sd[cf] * z[:, 0]  # the fantasies: F
    ref = torch.distributions.Normal(mean.unsqueeze(0), sd.unsqueeze(0)).log_prob(y.unsqueeze(-1))
    assert torch.allclose(ll[0], ref, atol=1e-8)
    # and the conditioned model passes the fantasy to every configuration
    fm0 = mixture_fantasy_condition(models[k], P, z, cf)
    assert torch.equal(fm.train_targets, fm0.train_targets)
    # pKGFN's own copy gives the same fantasies, each to every configuration
    fm1 = pl.mixture_fantasy_condition(models[k], P, z, cf)
    assert torch.equal(fm1.train_targets, fm.train_targets)


def test_expected_window_reduces_to_the_plug_in_window():
    prob, X, Y, models, lin = _lpbf_setup()
    G = draw_sobol_samples(bounds=prob.bounds, n=32, q=1, seed=4).squeeze(-2)
    m, v = pl.propagate_mean_var(models, prob, G, 1)
    xi = torch.randn(16, 2, generator=torch.Generator().manual_seed(0), dtype=torch.double)
    zero = {k: torch.zeros_like(t) for k, t in v.items()}
    assert torch.allclose(pl.expected_objective(prob, m, zero, G, xi), prob.objective(m, G))
    assert torch.equal(pl.expected_objective(prob, m, v, G, None), prob.objective(m, G))
    e = pl.expected_objective(prob, m, v, G, xi)
    assert (e <= m[..., 9] + 1e-12).all()  # the window only subtracts


def test_lpbf_kg_with_the_plug_in_window_is_group_kg():
    prob, X, Y, models, lin = _lpbf_setup()
    G = draw_sobol_samples(bounds=prob.bounds, n=32, q=1, seed=2).squeeze(-2)
    z = mb.fantasy_normals(4, 1, prob.n_nodes, seed=3)
    cf = torch.arange(4) % 4
    x_rec = X[0]
    score = torch.zeros(len(lin))
    for g in (0, 2, 4):
        cands = pl.group_candidates(lin, g, x_rec, score, 4, 0.025, torch.Generator().manual_seed(g), g)
        inputs = {k: torch.stack([lin.node_input(k, r, u) for r, u, _ in cands]) for k in pl.GROUP_NODES[g]}
        a = pl.lpbf_group_kg(models, prob, pl.GROUP_NODES[g], inputs, G, z, cf, 2, None)
        b = mb.group_kg_values(models, prob.dag, prob.active_input_indices, [], pl.GROUP_NODES[g], inputs, G,
                               z, None, cf, None, "pending", 2, objective=prob.objective)
        assert torch.allclose(a, b, atol=1e-9)


def test_descendants():
    prob = LPBFNetwork()
    assert pl.descendants(prob.parent_nodes, [0, 1]) == set(range(10))
    assert pl.descendants(prob.parent_nodes, [4, 5]) == {4, 5, 6, 7, 8, 9}
    assert pl.descendants(prob.parent_nodes, [9]) == {9}
