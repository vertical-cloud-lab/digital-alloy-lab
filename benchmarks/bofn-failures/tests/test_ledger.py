"""The per-stage ledger in pending/ledger.py (run: python -m pytest tests/ -q)."""

from __future__ import annotations

import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pending"))
from ledger import Attempt, Ledger, Status, viability_dag  # noqa: E402

# a 3-node chain like the aluminum network's tail: powder (0) -> print (1) -> tensile (2)
PARENTS = [[], [0], [1]]
ACTIVE = [[0, 1], [2, 3], []]


def _x(*v):
    return torch.tensor(v, dtype=torch.double)


def test_ledger_lists():
    L = Ledger(3, max_retries=1)
    # run a: complete
    L.add(Attempt("a", 0, _x(0.1, 0.2, 0.3, 0.4), _x(0.1, 0.2), Status.OK, _x(0.8)))
    L.add(Attempt("a", 1, _x(0.1, 0.2, 0.3, 0.4), _x(0.3, 0.4, 0.8), Status.OK, _x(0.9)))
    L.add(Attempt("a", 2, _x(0.1, 0.2, 0.3, 0.4), _x(0.9), Status.OK, _x(0.5)))
    # run b: powder measured, then the print crashed because of the alloy (input-caused)
    L.add(Attempt("b", 0, _x(0.7, 0.9, 0.5, 0.5), _x(0.7, 0.9), Status.OK, _x(0.2)))
    L.add(Attempt("b", 1, _x(0.7, 0.9, 0.5, 0.5), _x(0.5, 0.5, 0.2), Status.INPUT, reason="curled into the recoater"))
    # run c: the generator tripped during atomization (transient), retried once, failed again
    zc = _x(0.4, 0.4)
    assert L.retry_or_abandon("c", 0, zc, _x(0.4, 0.4, 0.1, 0.1), "generator trip") == Status.TRANSIENT
    assert L.retry_or_abandon("c", 0, zc, _x(0.4, 0.4, 0.1, 0.1), "generator trip") == Status.INPUT
    # run d: in flight at the print
    L.add(Attempt("d", 0, _x(0.2, 0.2, 0.6, 0.6), _x(0.2, 0.2), Status.OK, _x(0.7)))
    L.add(Attempt("d", 1, _x(0.2, 0.2, 0.6, 0.6), _x(0.6, 0.6, 0.7), Status.IN_FLIGHT))

    X, Y = L.training_data()
    assert [x.shape[0] for x in X] == [3, 1, 1]  # b's powder and d's powder train node 0 although neither run finished
    assert L.abandoned(1).shape == (1, 3) and L.abandoned(0).shape == (1, 2)
    Z, y = L.viability_data(1)
    assert y.tolist() == [1.0, 0.0]  # a's print is a 1, b's crash a 0; nothing from transient faults
    Z0, y0 = L.viability_data(0)
    assert sorted(y0.tolist()) == [0.0, 1.0, 1.0, 1.0]  # c's second fault became a 0 at node 0
    assert L.pending_designs().shape == (1, 4)  # only d is in flight; abandoned runs are not pending
    assert L.pending_designs(abandoned_until_labels=3).shape == (3, 4)  # d, plus b and c until a model has 3 zeros
    assert L.failing_nodes(1) == [0, 1]


def test_viability_dag():
    parents, active, viab_of = viability_dag(PARENTS, ACTIVE, failing=[1])
    assert viab_of == {1: 3}
    assert parents[3] == PARENTS[1] and active[3] == ACTIVE[1]
    assert parents[:3] == PARENTS
