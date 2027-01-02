"""Saved states of a stored EIFN run, rebuilt exactly from its steps file.

``states(steps_path, arm, seed)`` yields the state after each evaluation ``b`` of the run
(``b = 0``: the initial design): the node models, the data, the powders made and their readings,
and the history entry the run wrote. The refitted nodes come from their saved NUTS draws and
parameters, as ``eifn_lpbf.run`` rebuilds them when it resumes, so the models are the run's own,
to the last bit, on any machine.

The steps files used here are those of the refactor check's EIFN runs (``../refactor_check/out/
new/reuse/reuse/q1/``): the full budget of each arm, seeds 0, 21 and 47, run on ORC at 814eb801.
"""

from __future__ import annotations

import gzip
import json
from types import SimpleNamespace

import torch

from benchmarks.partial_kgfn import eifn_lpbf as E
from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork
from benchmarks.partial_kgfn.saas_network import initial_fit, node_data, node_from_draws

torch.set_default_dtype(torch.double)


def read_lines(path):
    with (gzip.open(path, "rt") if str(path).endswith(".gz") else open(path)) as f:
        return [json.loads(ln) for ln in f]


def states(steps_path, arm, seed):
    lines = read_lines(steps_path)
    prob = LPBFNetwork()
    X, Y, models, _ = initial_fit(prob, seed, E.C_LPBF, E.N_INIT)
    models = list(models)
    tX, tY = node_data(prob, X, Y)
    powders, readings = X[:, :E.N_POWDER_INPUTS].clone(), Y[:, list(E.UPSTREAM)].clone()

    def state(ln):
        return SimpleNamespace(b=ln["b"], prob=prob, models=list(models), X=X, Y=Y, powders=powders,
                               readings=readings, record=ln["record"], cost=ln["record"]["cost"])

    yield state(lines[0])
    for ln in lines[1:]:  # as eifn_lpbf.run's resume branch
        kind = ln["kind"]
        x, y = torch.tensor(ln["x"], dtype=torch.double), torch.tensor(ln["y"], dtype=torch.double)
        X, Y = torch.cat([X, x.unsqueeze(0)]), torch.cat([Y, y.unsqueeze(0)])
        nodes = list(range(prob.n_nodes)) if kind == "new" else list(E.DOWNSTREAM)
        if arm == "new":
            tX, tY = node_data(prob, X, Y)
        else:
            for k in nodes:
                tX[k] = torch.cat([tX[k], prob.node_input(k, x, y).reshape(1, -1)])
                tY[k] = torch.cat([tY[k], y[k].reshape(1, 1)])
        if kind == "new":
            powders = torch.cat([powders, x[:E.N_POWDER_INPUTS].unsqueeze(0)])
            readings = torch.cat([readings, y[list(E.UPSTREAM)].unsqueeze(0)])
        for k in nodes:
            models[k] = node_from_draws(tX[k], tY[k], {n: torch.tensor(v, dtype=torch.double)
                                                       for n, v in ln["draws"][str(k)].items()})
            models[k].load_state_dict({n: torch.tensor(v) for n, v in ln["state"][str(k)].items()})
            models[k].eval()
        yield state(ln)
