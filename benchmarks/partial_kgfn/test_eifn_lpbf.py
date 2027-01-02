"""Tests for EIFN on the LPBF network (``eifn_lpbf.py``).

Costs and budget accounting; that the downstream network of a powder is wired as the full
network is; that an evaluation on a powder already made keeps the powder's own CALPHAD and
powder readings and refits only downstream; that appended training rows equal the rows rebuilt
from the full table; the choice by expected improvement per dollar; that a node rebuilt from
its saved draws and state dict is the node that was saved; that a run cut off resumes from the
state of one that was not, to the same history; that the refined recommendation also starts
from the last one; and that the reuse arms' incumbent takes the measured powder values. Small
NUTS and search settings keep each run to seconds.

Run from the repo root::

    python -m pytest benchmarks/partial_kgfn/test_eifn_lpbf.py -q
"""

from __future__ import annotations

import json
import math
from types import SimpleNamespace

import torch
from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.partial_kgfn import eifn_lpbf as E
from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork, lpbf_optimum, window_objective
from benchmarks.partial_kgfn.saas_network import (
    draws_of,
    incumbent,
    initial_fit,
    median_node,
    node_data,
    node_from_draws,
    node_from_saved,
    plugin_means,
    plugin_objective,
    refine_recommendation,
    sample_nodes,
)

torch.set_default_dtype(torch.double)

SMALL = {**E.SETTINGS, "warmup": 8, "samples": 16, "thinning": 2, "n_mc": 8, "restarts": 2, "raw": 16,
         "maxiter": 3, "reuse_sobol": 4, "reuse_sab": 2, "reuse_top": 1, "rec_starts": 1}


def small(**over):
    return SimpleNamespace(**{**SMALL, **over})


def node_tensors(model):
    """Copies of what a node's posterior is computed from: its training inputs (as given and
    normalized), its standardized training targets, and its parameters and buffers (the
    transforms' statistics among them)."""
    tensors = {"train_X": model._original_train_inputs, "train_X_normalized": model.train_inputs[0],
               "train_Y_standardized": model.train_targets, **model.state_dict()}
    return {name: t.detach().clone() for name, t in tensors.items()}


def assert_same_nodes(nodes_a, nodes_b):
    """Two lists of ``node_tensors`` are equal bit for bit."""
    assert len(nodes_a) == len(nodes_b)
    for k, (a, b) in enumerate(zip(nodes_a, nodes_b)):
        assert a.keys() == b.keys()
        for name in a:
            assert torch.equal(a[name], b[name]), f"node {k}: {name}"


def test_costs():
    from benchmarks import bofn_expanded_demo as demo
    from benchmarks.partial_kgfn.pkgfn_lpbf import group_costs

    assert E.FULL == LPBFNetwork().full_cost == demo.FULL_PIPELINE_COST == 1051
    # a reuse skips CALPHAD and the powder group (atomization 200 + PSD 50 + flowability 30 + density 20)
    skipped = demo.NODE_COSTS["calphad"] + demo.ATOMIZATION_COST + sum(
        demo.NODE_COSTS[g] for g in ("powder_psd", "powder_flow", "powder_dens"))
    assert skipped == sum(group_costs()[:2])  # pKGFN's CALPHAD and powder groups
    assert E.POWDER_COST == 301
    assert E.REUSE_COST == 750 == E.FULL - E.POWDER_COST
    downstream = sum(demo.NODE_COSTS[g] for g in ("energy", "scan", "thermal", "density", "mech"))
    assert downstream == E.REUSE_COST
    assert skipped + downstream == E.FULL


def test_budget_accounting():
    budget = (E.N_INIT + E.EVALS) * E.FULL
    assert E.n_evaluations("reuse") == 33 and E.n_evaluations("new") == 24
    for arm, per, n in (("reuse", E.REUSE_COST, 33), ("new", E.FULL, 24)):
        cost, k = E.N_INIT * E.FULL, 0
        while any(E.affordable(arm, cost, budget)):
            cost += per
            k += 1
        assert k == n and cost <= budget
    # choice: new while 1051 fits, reuse once only 750 does
    assert E.affordable("choice", budget - 1051, budget) == (True, True)
    assert E.affordable("choice", budget - 1000, budget) == (False, True)
    assert E.affordable("choice", budget - 700, budget) == (False, False)
    assert E.affordable("reuse", E.N_INIT * E.FULL, budget) == (False, True)
    assert E.affordable("new", E.N_INIT * E.FULL, budget) == (True, False)


def test_powder_network_wiring():
    """The downstream network's samples, with no MC noise, are the node GPs' means chained along
    the full network's edges from the measured D50 and apparent density."""
    prob = LPBFNetwork()
    X0, Y0, m, _ = initial_fit(prob, 0, E.C_LPBF)
    i = 3
    xs = torch.cat([Y0[i, 2:4], X0[i, 5:]]).reshape(1, 1, -1)
    net = E.powder_network(m)
    z = torch.zeros(1, 1, 1, net.n_nodes)
    s = sample_nodes(net.models, net.parents, net.active, xs, z)[0, 0, :, 0]  # C x 6
    obj = net.objective_samples(xs, z)[0, 0, :, 0]  # C
    x, C = X0[i], s.shape[0]

    def mean(k, inp):  # inp: d (shared) or C x d (one row per configuration); configuration c on row c
        inp = inp.expand(C, -1) if inp.dim() == 1 else inp
        return BatchedMultiOutputGPyTorchModel.posterior(m[k], inp.unsqueeze(-2)).mean.reshape(-1)

    w = mean(4, torch.cat([x[5:8], Y0[i, 2:4]]))
    d = mean(5, torch.cat([x[5:8], Y0[i, 2:4]]))
    lq = mean(6, torch.cat([x[8:11].expand(C, 3), w[:, None], d[:, None]], dim=-1))
    st = mean(7, torch.cat([x[11:13].expand(C, 2), lq[:, None], d[:, None]], dim=-1))
    pd = mean(8, torch.stack([d, lq, st], dim=-1))
    ys = mean(9, pd[:, None])
    assert torch.allclose(s[:, 0], w) and torch.allclose(s[:, 1], d)
    assert torch.allclose(s[:, 2], lq) and torch.allclose(s[:, 3], st)
    assert torch.allclose(s[:, 4], pd) and torch.allclose(s[:, 5], ys)
    assert torch.allclose(obj, window_objective(ys, w, d, x[8]))


def test_reuse_step_keeps_the_powder_readings(tmp_path):
    prob = LPBFNetwork()
    X0, Y0, _, _ = initial_fit(prob, 0, E.C_LPBF)
    res = E.run("reuse", 0, small(), steps_path=tmp_path / "s.jsonl", max_evals=1)
    st = res["steps"][0]
    j = st["powder"]
    assert st["kind"] == "reuse" and 0 <= j < E.N_INIT
    assert res["history"][-1]["cost"] == E.N_INIT * E.FULL + E.REUSE_COST
    x, y = torch.tensor(st["x"]), torch.tensor(st["y"])
    assert torch.equal(x[:5], X0[j, :5])  # printed on design powder j
    assert torch.equal(y[:4], Y0[j, :4])  # its CALPHAD and powder readings, not new ones
    assert st["refit"] == list(E.DOWNSTREAM)  # no upstream row, no upstream refit
    line = json.loads((tmp_path / "s.jsonl").read_text().splitlines()[1])
    assert sorted(line["draws"], key=int) == [str(k) for k in E.DOWNSTREAM]
    # the melt-pool rows take the powder's measured D50 and apparent density
    assert torch.equal(prob.node_input(4, x, y), torch.cat([x[5:8], Y0[j, 2:4]]))
    assert torch.equal(prob.node_input(5, x, y), torch.cat([x[5:8], Y0[j, 2:4]]))
    # the downstream readings are the problem's noisy observation of the 13-input point
    assert torch.equal(y[4:], prob.evaluate(x.unsqueeze(0))[0][4:])
    assert len(res["powders"]) == E.N_INIT and len(res["powder_readings"]) == E.N_INIT  # no new powder
    h = res["history"][-1]
    assert abs(h["log_ei_reuse"] - h["log_ei_reuse_check"]) < 1e-6
    assert h["n_powders"] == E.N_INIT and len(h["per_powder"]) == E.N_INIT


def test_new_step_makes_a_powder_and_appended_rows_match_rebuilt_data():
    prob = LPBFNetwork()
    X0, Y0, _, _ = initial_fit(prob, 0, E.C_LPBF)
    res = E.run("new", 0, small(), max_evals=1)
    st = res["steps"][0]
    assert st["kind"] == "new" and st["powder"] == E.N_INIT
    assert res["history"][-1]["cost"] == (E.N_INIT + 1) * E.FULL
    x, y = torch.tensor(st["x"]), torch.tensor(st["y"])
    assert len(res["powders"]) == E.N_INIT + 1 and torch.equal(torch.tensor(res["powder_readings"][-1]), y[:4])
    assert st["refit"] == list(range(10))
    assert torch.equal(y, prob.evaluate(x.unsqueeze(0))[0])
    # the rows the reuse arms append equal the rows rebuilt from every evaluated point
    tX, tY = node_data(prob, torch.cat([X0, x.unsqueeze(0)]), torch.cat([Y0, y.unsqueeze(0)]))
    for k in range(10):
        assert torch.equal(tX[k][-1], prob.node_input(k, x, y)) and tY[k][-1, 0] == y[k]


def test_choice_picks_by_ei_per_dollar():
    res = E.run("choice", 2, small(), max_evals=1)
    h = res["history"][-1]
    per_dollar_new = h["log_ei_new"] - math.log(E.FULL)
    per_dollar_reuse = h["log_ei_reuse"] - math.log(E.REUSE_COST)
    assert h["kind"] == ("new" if per_dollar_new > per_dollar_reuse else "reuse")
    # when less than a full pass is left, only reuse
    res = E.run("choice", 2, small(evals=0.8), max_evals=1)
    assert res["history"][-1]["kind"] == "reuse" and "log_ei_new" not in res["history"][-1]


def test_rebuilt_node_is_the_saved_node():
    """``node_from_saved``, which the resume uses, rebuilds a node bit for bit from what a steps file
    saves of it (its draws and state dict, through JSON), so the rebuilt node predicts the same
    means. BoTorch's default ``load_state_dict`` would take the standardized targets back to the
    original scale and standardize them again, which changes some of the 4000 targets here. A node
    saved on another machine, whose targets' mean and standard deviation come out a bit apart here,
    keeps its targets standardized with the saved ones."""
    prob = LPBFNetwork()
    X, Y, models, _ = initial_fit(prob, 0, E.C_LPBF)

    def saved(node):  # as eifn_lpbf.run writes a refitted node to the steps file and reads it back
        return json.loads(json.dumps({"draws": {n: v.tolist() for n, v in draws_of(node).items()},
                                      "state": {n: v.tolist() for n, v in node.state_dict().items()}}))

    g = torch.Generator().manual_seed(0)
    train_X, train_Y = torch.rand(4000, 5, generator=g), torch.rand(4000, 1, generator=g)
    node = node_from_draws(train_X, train_Y, draws_of(models[4]))  # node 4's draws, on other data
    s = saved(node)
    rebuilt = node_from_saved(train_X, train_Y, s["draws"], s["state"])
    assert_same_nodes([node_tensors(rebuilt)], [node_tensors(node)])
    default = node_from_draws(train_X, train_Y, draws_of(node))
    default.load_state_dict({n: torch.tensor(v) for n, v in s["state"].items()})
    assert not torch.equal(default.train_targets, node.train_targets)

    # saved on another machine: the mean and standard deviation one bit above those computed here
    means, stdvs = (torch.tensor(s["state"][f"outcome_transform.{n}"]) for n in ("means", "stdvs"))
    means, stdvs = torch.nextafter(means, means + 1), torch.nextafter(stdvs, stdvs + 1)
    other = {**s["state"], "outcome_transform.means": means.tolist(), "outcome_transform.stdvs": stdvs.tolist(),
             "outcome_transform._stdvs_sq": stdvs.pow(2).tolist()}
    rebuilt = node_from_saved(train_X, train_Y, s["draws"], other)
    assert torch.equal(rebuilt.outcome_transform.means, means) and torch.equal(rebuilt.outcome_transform.stdvs, stdvs)
    assert torch.equal(rebuilt.train_targets, ((train_Y - means) / stdvs).squeeze(-1))
    assert not torch.equal(rebuilt.train_targets, node.train_targets)

    # the initial fit's nodes, rebuilt from their training rows, predict the same means
    tX, tY = node_data(prob, X, Y)
    x = draw_sobol_samples(bounds=prob.bounds, n=8, q=1, seed=3).squeeze(-2)
    for k, m in enumerate(models):
        s = saved(m)
        rebuilt = node_from_saved(tX[k], tY[k], s["draws"], s["state"])
        assert_same_nodes([node_tensors(rebuilt)], [node_tensors(m)])
        xk = prob.node_input(k, x, prob.evaluate_true(x)).unsqueeze(0)
        with torch.no_grad():
            means = [BatchedMultiOutputGPyTorchModel.posterior(n, xk).mean for n in (rebuilt, m)]
        assert torch.equal(*means)


def test_resume_repeats_the_run(tmp_path, monkeypatch):
    """A run cut off after 2 evaluations and resumed ends with the history of one that ran through.
    Its first search after the resume starts from that run's state at evaluation 3: the same data
    and incumbent (``best_f``), and bit for bit the same training tensors, parameters and buffers
    in every node."""
    states = {}
    search = E.next_evaluation

    def next_evaluation(arm, models, prob, X, Y, *rest):  # keep the state each search starts from
        states.setdefault(run, []).append((X.clone(), Y.clone(), [node_tensors(m) for m in models]))
        return search(arm, models, prob, X, Y, *rest)

    monkeypatch.setattr(E, "next_evaluation", next_evaluation)
    run = "whole"
    res_w = E.run("choice", 4, small(evals=3), steps_path=tmp_path / "whole.jsonl")
    run = "cut"
    E.run("choice", 4, small(evals=3), steps_path=tmp_path / "cut.jsonl", max_evals=2)
    lines = (tmp_path / "cut.jsonl").read_text().splitlines()
    assert len(lines) == 3  # the start and 2 evaluations
    (tmp_path / "cut.jsonl").write_text("\n".join(lines) + "\n" + lines[-1][:40])  # a line cut off mid-write
    run = "resumed"
    res_a = E.run("choice", 4, small(evals=3), steps_path=tmp_path / "cut.jsonl")
    assert res_a["resumed"] and not res_w["resumed"]
    (X_w, Y_w, nodes_w), (X_a, Y_a, nodes_a) = states["whole"][2], states["resumed"][0]
    assert torch.equal(X_a, X_w) and torch.equal(Y_a, Y_w)
    assert_same_nodes(nodes_a, nodes_w)
    assert res_a["history"][3]["best_f"] == res_w["history"][3]["best_f"]
    skip = ("wall", "fit_seconds", "acq_seconds")
    assert len(res_a["history"]) == len(res_w["history"])
    for ea, ew in zip(res_a["history"], res_w["history"]):
        assert {k: v for k, v in ea.items() if k not in skip} == {k: v for k, v in ew.items() if k not in skip}
    assert res_a["steps"] == res_w["steps"]
    assert json.loads((tmp_path / "cut.jsonl").read_text().splitlines()[-1])["b"] == len(res_w["steps"])


def test_refined_recommendation_also_starts_from_the_last_one():
    """As pKGFN's: a better point found at an earlier step is not lost to a poorer set of starts."""
    prob = LPBFNetwork()
    X, Y, models, _ = initial_fit(prob, 0, E.C_LPBF)
    f_star = lpbf_optimum(E.C_LPBF / "optimum.json")["f"]
    grid = draw_sobol_samples(bounds=prob.bounds, n=4, q=1, seed=1).squeeze(-2)
    wide = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=2).squeeze(-2)
    x_last = refine_recommendation(models, prob, wide, n_starts=8)

    def value(x):
        return float(plugin_objective(models, prob, torch.as_tensor(x).reshape(1, -1)))

    without = E.regrets(models, prob, X, Y, grid, f_star, 1)["x_refined"]
    with_last = E.regrets(models, prob, X, Y, grid, f_star, 1, x_last)["x_refined"]
    assert value(with_last) >= value(x_last) > value(without)


def test_reuse_incumbent_takes_the_measured_powder_values(monkeypatch):
    """With the upstream means as the readings, the measured incumbent is the full network's; the
    reuse and choice arms use it, the new arm the full network's."""
    prob = LPBFNetwork()
    X, Y, models, _ = initial_fit(prob, 0, E.C_LPBF)
    models = [median_node(m) for m in models]  # one configuration, so the means are single values
    Y_means = Y.clone()
    Y_means[:, 2:4] = plugin_means(models, prob, X)[0, :, 2:4]
    assert math.isclose(E.measured_incumbent(models, X, Y_means), incumbent(models, prob, X), rel_tol=1e-12)
    seen = set()

    def search_new(models, prob, best_f, X, seed, args):
        seen.add(best_f)
        return X[0], 0.0

    def search_reuse(models, prob, best_f, powders, measured, X, seed, args):
        seen.add(best_f)
        return {k: 0.0 for k in ("log_ei", "log_ei_check", "per_powder", "raw_best_per_powder", "n_starts")}

    monkeypatch.setattr(E, "search_new", search_new)
    monkeypatch.setattr(E, "search_reuse", search_reuse)
    measured, predicted = E.measured_incumbent(models, X, Y), incumbent(models, prob, X)
    assert measured != predicted
    for arm in E.ARMS:
        seen.clear()
        _, info, _, _ = E.next_evaluation(arm, models, prob, X, Y, X[:, :5], Y[:, :4], E.N_INIT * E.FULL,
                                          (E.N_INIT + E.EVALS) * E.FULL, 0, small())
        assert seen == {info["best_f"]} == {predicted if arm == "new" else measured}
