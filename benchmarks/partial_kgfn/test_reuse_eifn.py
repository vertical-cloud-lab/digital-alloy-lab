"""Tests for EIFN with powder reuse on the LPBF network (``orc/reuse_eifn.py``, PR 468).

Costs and budget accounting; that an evaluation on a powder already made keeps the powder's own
CALPHAD and powder readings (never drawn or charged again) and adds training rows only downstream;
that the downstream network is wired as the full network is; that the incremental training data
equals the stored arm's rebuilt data; and that a run cut off resumes to the same history as one that
was not. The run tests use small NUTS and search settings so that they take seconds.

Run from the repo root::

    python -m pytest benchmarks/partial_kgfn/test_reuse_eifn.py -q
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from types import SimpleNamespace

import pytest
import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.orc import reuse_eifn as R

torch.set_default_dtype(torch.double)

SMALL = {**R.SETTINGS, "warmup": 8, "samples": 16, "thinning": 2, "n_mc": 8, "restarts": 2, "raw": 16,
         "maxiter": 3, "reuse_sobol": 4, "reuse_sab": 2, "reuse_top": 1, "rec_starts": 1}


@pytest.fixture(scope="module", autouse=True)
def lpbf():
    R.setup()
    yield


def test_costs():
    from benchmarks import bofn_expanded_demo as demo
    from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork

    assert R.FULL == LPBFNetwork().full_cost == demo.FULL_PIPELINE_COST == 1051
    # a reuse skips CALPHAD and the powder group (atomization 200 + PSD 50 + flowability 30 + density 20)
    from benchmarks.partial_kgfn.pkgfn_lpbf import group_costs

    skipped = demo.NODE_COSTS["calphad"] + demo.ATOMIZATION_COST + sum(
        demo.NODE_COSTS[g] for g in ("powder_psd", "powder_flow", "powder_dens"))
    assert skipped == sum(group_costs()[:2])  # pKGFN's CALPHAD and powder groups
    assert R.POWDER_COST == 301
    assert R.REUSE_COST == 750 == R.FULL - R.POWDER_COST
    downstream = sum(demo.NODE_COSTS[g] for g in ("energy", "scan", "thermal", "density", "mech"))
    assert downstream == R.REUSE_COST
    assert skipped + downstream == R.FULL


def test_budget_accounting():
    budget = (R.N_INIT + R.EVALS) * R.FULL
    assert R.n_evaluations("reuse") == 33 and R.n_evaluations("new") == 24
    for arm, per, n in (("reuse", R.REUSE_COST, 33), ("new", R.FULL, 24)):
        cost, k = R.N_INIT * R.FULL, 0
        while any(R.affordable(arm, cost, budget)):
            cost += per
            k += 1
        assert k == n and cost <= budget
    # choice: new while 1051 fits, reuse once only 750 does
    assert R.affordable("choice", budget - 1051, budget) == (True, True)
    assert R.affordable("choice", budget - 1000, budget) == (False, True)
    assert R.affordable("choice", budget - 700, budget) == (False, False)
    assert R.affordable("reuse", R.N_INIT * R.FULL, budget) == (False, True)
    assert R.affordable("new", R.N_INIT * R.FULL, budget) == (True, False)


def _run(arm, seed=0, path=None, **over):
    return R.Run(arm, seed, SimpleNamespace(**{**SMALL, **over}), path)


def test_powder_network_wiring():
    """The downstream network's samples, with no MC noise, are the node GPs' means chained along
    the full network's edges from the measured D50 and apparent density."""
    from benchmarks.partial_kgfn.mcmc_network import batched_mean_chol
    from benchmarks.partial_kgfn.lpbf_problem import window_objective

    run = _run("reuse")
    m, Y0, X0 = run.models, run.Y, run.X
    i = 3
    xs = torch.cat([Y0[i, 2:4], X0[i, 5:]]).reshape(1, 1, -1)
    net = R.powder_network(m)
    z = torch.zeros(1, 1, 1, net.n_nodes)
    s = net.samples(xs, z)[0, 0, :, 0]  # C x 7
    x = X0[i]

    C = s.shape[0]

    def mean(k, inp):  # inp: d (shared) or C x d (one row per configuration); config c on row c
        inp = inp.expand(C, -1) if inp.dim() == 1 else inp
        mu, _ = batched_mean_chol(m[k], inp.unsqueeze(-2))  # C x 1
        return mu.reshape(-1)

    w = mean(4, torch.cat([x[5:8], Y0[i, 2:4]]))
    d = mean(5, torch.cat([x[5:8], Y0[i, 2:4]]))
    lq = mean(6, torch.cat([x[8:11].expand(C, 3), w[:, None], d[:, None]], dim=-1))
    st = mean(7, torch.cat([x[11:13].expand(C, 2), lq[:, None], d[:, None]], dim=-1))
    pd = mean(8, torch.stack([d, lq, st], dim=-1))
    ys = mean(9, pd[:, None])
    assert torch.allclose(s[:, 0], w) and torch.allclose(s[:, 1], d)
    assert torch.allclose(s[:, 2], lq) and torch.allclose(s[:, 3], st)
    assert torch.allclose(s[:, 4], pd) and torch.allclose(s[:, 5], ys)
    assert torch.allclose(s[:, 6], window_objective(ys, w, d, x[8]))


def test_reuse_step_keeps_the_powder_readings(tmp_path):
    run = _run("reuse", path=tmp_path / "s.jsonl")
    up_before = [(run.data.tX[k].clone(), run.data.tY[k].clone()) for k in R.UPSTREAM]
    n_down = [run.data.tX[k].shape[0] for k in R.DOWNSTREAM]
    up_models = [run.models[k] for k in R.UPSTREAM]
    readings = run.Mfull.clone()
    e0 = run.record(0.0, 0.0)
    run.history.append(e0)
    run.step()
    st = run.steps[-1]
    j = st["powder"]
    assert st["kind"] == "reuse" and 0 <= j < R.N_INIT
    assert run.cost == R.N_INIT * R.FULL + R.REUSE_COST
    x, y = torch.tensor(st["x"]), torch.tensor(st["y"])
    assert torch.equal(x[:5], run.P[j])  # printed on design powder j
    assert torch.equal(y[:4], readings[j])  # its CALPHAD and powder readings, not new ones
    for k, (tx, ty) in zip(R.UPSTREAM, up_before):  # no upstream row, no upstream refit
        assert torch.equal(run.data.tX[k], tx) and torch.equal(run.data.tY[k], ty)
    assert all(run.models[k] is mm for k, mm in zip(R.UPSTREAM, up_models))
    for k, n in zip(R.DOWNSTREAM, n_down):
        assert run.data.tX[k].shape[0] == n + 1
    # the melt-pool rows take the powder's measured D50 and apparent density
    assert torch.equal(run.data.tX[4][-1], torch.cat([x[5:8], readings[j, 2:4]]))
    assert torch.equal(run.data.tX[5][-1], torch.cat([x[5:8], readings[j, 2:4]]))
    # the downstream readings are the problem's noisy observation of the 13-input point
    y_new = run.prob.evaluate(x.unsqueeze(0))[0]
    assert torch.equal(y[4:], y_new[4:])
    assert st["refit"] == list(R.DOWNSTREAM)
    assert run.P.shape[0] == R.N_INIT and run.Mfull.shape[0] == R.N_INIT  # no new powder
    h = run.history[-1]
    assert abs(h["log_ei_reuse"] - h["log_ei_reuse_check"]) < 1e-6
    assert h["n_powders"] == R.N_INIT and len(h["per_powder"]) == R.N_INIT


def test_new_step_makes_a_powder_and_matches_rebuilt_data():
    run = _run("new")
    run.history.append(run.record(0.0, 0.0))
    run.step()
    st = run.steps[-1]
    assert st["kind"] == "new" and st["powder"] == R.N_INIT
    assert run.cost == (R.N_INIT + 1) * R.FULL
    assert run.P.shape[0] == R.N_INIT + 1 and torch.equal(run.Mfull[-1], torch.tensor(st["y"])[:4])
    assert st["refit"] == list(range(10))
    # the incremental training data equals the stored arm's rebuild from every evaluated point
    data = mb.NodeData(run.prob, run.X, run.Y)
    for k in range(10):
        assert torch.equal(data.tX[k], run.data.tX[k]) and torch.equal(data.tY[k], run.data.tY[k])
    y = run.prob.evaluate(torch.tensor(st["x"]).unsqueeze(0))[0]
    assert torch.equal(torch.tensor(st["y"]), y)


def test_choice_picks_by_ei_per_dollar():
    run = _run("choice", seed=2)
    run.history.append(run.record(0.0, 0.0))
    run.step()
    h = run.history[-1]
    per_dollar_new = h["log_ei_new"] - math.log(R.FULL)
    per_dollar_reuse = h["log_ei_reuse"] - math.log(R.REUSE_COST)
    assert h["kind"] == ("new" if per_dollar_new > per_dollar_reuse else "reuse")
    # when less than a full pass is left, only reuse
    run.budget = run.cost + 800
    run.step()
    assert run.history[-1]["kind"] == "reuse" and "log_ei_new" not in run.history[-1]


def test_resume_repeats_the_run(tmp_path):
    """A run cut off after 2 evaluations and resumed ends with the history of one that ran through."""
    whole = _run("choice", seed=4, path=tmp_path / "whole.jsonl", evals=3)
    res_w = whole.run()
    cut = _run("choice", seed=4, path=tmp_path / "cut.jsonl", evals=3)
    orig = cut.step

    def two():
        if cut.b >= 2:
            raise KeyboardInterrupt
        orig()

    cut.step = two
    with pytest.raises(KeyboardInterrupt):
        cut.run()
    lines = (tmp_path / "cut.jsonl").read_text().splitlines()
    assert len(lines) == 3  # the start and 2 evaluations
    (tmp_path / "cut.jsonl").write_text("\n".join(lines) + "\n" + lines[-1][:40])  # a line cut off mid-write
    again = _run("choice", seed=4, path=tmp_path / "cut.jsonl", evals=3)
    res_a = again.run()
    assert res_a["resumed"] and not res_w["resumed"]
    skip = ("wall", "fit_seconds", "acq_seconds")
    assert len(res_a["history"]) == len(res_w["history"])
    for ea, ew in zip(res_a["history"], res_w["history"]):
        assert {k: v for k, v in ea.items() if k not in skip} == {k: v for k, v in ew.items() if k not in skip}
    assert res_a["steps"] == res_w["steps"]
    assert json.loads(Path(tmp_path / "cut.jsonl").read_text().splitlines()[-1])["b"] == len(res_w["steps"])
