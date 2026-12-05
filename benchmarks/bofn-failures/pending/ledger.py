"""A per-stage ledger for BOFN with failures: what I would add to the lab's BOFN code (issue #274, Dec 4).

One row per stage attempt. Every iteration, the network's training sets, the Dec 4 abandoned lists,
the viability nodes' labels and the X_pending set are rebuilt from it. It plugs into the GP network
in `benchmarks/partial_kgfn/` (per-node `train_X[k]`, `train_Y[k]` lists and a `DAG` of parent lists),
and has no other dependencies.

Statuses (what the workflow writes when a stage ends; Ax's nearest status in brackets):

    OK          measured, including a poor result that was still measured (powder too coarse to
                print well, a weak bar): the real value goes in, never a made-up one   [COMPLETED]
    TRANSIENT   a fault unrelated to the inputs (generator trip, plate on its second use, bar broke
                outside the gauge): the workflow retries it (Dec 4 point 4); it is never a label
                and never pending                                                      [FAILED]
    INPUT       these inputs make this stage fail (won't atomize, won't spread, crashes the
                recoater): the run goes on this stage's abandoned list, the Dec 4 list  [ABANDONED]
    IN_FLIGHT   started, result not back yet: the run is pending (X_pending is for this)  [RUNNING]
    NOT_RUN     planned, never started (empty argon tank): ignored                       [STALE]

How each list is used (benchmark evidence in pending/README.md):

* `training_data()`: every OK row at every node, whatever happened downstream, so a run that
  stopped at the print still trains the CALPHAD and powder nodes.
* `abandoned(k)`: the Dec 4 list for node k. It becomes the 0-labels of node k's viability node
  (`viability_data(k)`, OK rows are the 1-labels, transient faults are left out). Keeping these runs
  pending for good is optional and, in the benchmark, did not help; `pending_designs(...,
  abandoned_until_labels=3)` keeps an abandoned run pending only until its node's viability
  model has 3 zeros (the trigger Ax's AddExecutionViability uses).
* `retry_or_abandon(...)`: point 4. A TRANSIENT fault is retried up to `max_retries` times at the
  same inputs; if it fails again it is re-labelled INPUT ("fails every time", Ax's ABANDONED).
* `viability_dag(...)`: the DAG with one viability node per failure-prone node (same parents and
  design inputs as the node it guards), for the GP network to sample alongside the outputs.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

import torch
from torch import Tensor


class Status(str, Enum):
    OK = "ok"
    TRANSIENT = "transient"
    INPUT = "input"
    IN_FLIGHT = "in_flight"
    NOT_RUN = "not_run"


@dataclass
class Attempt:
    run: str  # one design taken through the network (an Ax trial)
    node: int  # node index in the DAG
    x: Tensor  # the run's design vector
    z: Tensor | None = None  # the node's inputs as executed: its design dims, then the measured parent outputs
    status: Status = Status.OK
    y: Tensor | None = None  # the node's output (OK rows)
    reason: str = ""  # free text: what the operator or the robot's routine saw
    meta: dict = field(default_factory=dict)  # lot IDs, cost, time, thresholds crossed


class Ledger:
    def __init__(self, n_nodes: int, max_retries: int = 1):
        self.n_nodes = n_nodes
        self.max_retries = max_retries
        self.rows: list[Attempt] = []

    def add(self, a: Attempt) -> Attempt:
        if not 0 <= a.node < self.n_nodes:
            raise ValueError(f"node {a.node} outside 0..{self.n_nodes - 1}")
        if a.status == Status.OK and (a.z is None or a.y is None):
            raise ValueError("an OK row needs the node's inputs z and output y")
        if a.status == Status.INPUT and a.z is None:
            raise ValueError("an INPUT row needs the node's inputs z (they are its 0-label)")
        self.rows.append(a)
        return a

    # ---- point 4: the workflow's retry rule
    def retry_or_abandon(self, run: str, node: int, z: Tensor, x: Tensor, reason: str = "", atol: float = 1e-9) -> Status:
        """Record a transient fault; return TRANSIENT (retry it) or INPUT (it failed every time: abandon it)."""
        same = [r for r in self.rows if r.node == node and r.status == Status.TRANSIENT and r.z is not None
                and r.z.shape == z.shape and torch.allclose(r.z, z, atol=atol)]
        status = Status.INPUT if len(same) >= self.max_retries else Status.TRANSIENT
        self.add(Attempt(run, node, x, z, status, reason=reason or ("failed again on retry" if status == Status.INPUT else "")))
        return status

    # ---- what the model sees
    def training_data(self) -> tuple[list[Tensor], list[Tensor]]:
        """Per-node (train_X[k], train_Y[k]) for the GP network: every OK row, whatever happened downstream."""
        X, Y = [], []
        for k in range(self.n_nodes):
            ok = [r for r in self.rows if r.node == k and r.status == Status.OK]
            X.append(torch.stack([r.z for r in ok]) if ok else torch.empty(0))
            Y.append(torch.stack([r.y.reshape(-1) for r in ok]) if ok else torch.empty(0))
        return X, Y

    def abandoned(self, node: int) -> Tensor:
        """The Dec 4 list for one node: the inputs of every input-caused failure there."""
        z = [r.z for r in self.rows if r.node == node and r.status == Status.INPUT]
        return torch.stack(z) if z else torch.empty(0)

    def viability_data(self, node: int) -> tuple[Tensor, Tensor]:
        """0/1 labels over the node's inputs: OK rows are 1, input-caused failures 0, transient faults left out."""
        rows = [r for r in self.rows if r.node == node and r.status in (Status.OK, Status.INPUT)]
        if not rows:
            return torch.empty(0), torch.empty(0)
        return torch.stack([r.z for r in rows]), torch.tensor([1.0 if r.status == Status.OK else 0.0 for r in rows])

    def failing_nodes(self, min_zeros: int = 3) -> list[int]:
        """Nodes whose viability model should be on (at least min_zeros input-caused failures)."""
        return [k for k in range(self.n_nodes) if sum(r.node == k and r.status == Status.INPUT for r in self.rows) >= min_zeros]

    def pending_designs(self, abandoned_until_labels: int | None = None) -> Tensor:
        """X_pending: designs of runs whose latest row is IN_FLIGHT (rows are appended in time order).

        With `abandoned_until_labels = m`, also runs abandoned at a node whose viability model has fewer
        than m zeros: the Dec 4 lists, kept pending only until a model can stand in for them. None (the
        default) leaves abandoned runs out of X_pending."""
        last = {}
        for r in self.rows:
            last[r.run] = r
        runs = {run: r.x for run, r in last.items() if r.status == Status.IN_FLIGHT}
        if abandoned_until_labels is not None:
            on = set(self.failing_nodes(abandoned_until_labels))
            for r in self.rows:
                if r.status == Status.INPUT and r.node not in on:
                    runs.setdefault(r.run, r.x)
        return torch.stack(list(runs.values())) if runs else torch.empty(0)


def viability_dag(parent_nodes: list[list[int]], active_input_indices: list[list[int]], failing: list[int]):
    """The DAG with a viability node for each failing node: same parents, same design inputs.

    Returns (parent_nodes, active_input_indices, viab_of) where viab_of[k] is the index of node k's
    viability node. In EIFN, multiply each Monte Carlo sample's improvement by
    prod_k sigmoid((v_k - 0.8) / eta) over the viability samples v_k (P(viable) >= 0.8, as Ax's
    AddExecutionViability uses), and train node viab_of[k] on Ledger.viability_data(k).
    """
    parents = [list(p) for p in parent_nodes]
    active = [list(a) for a in active_input_indices]
    viab_of = {}
    for k in failing:
        viab_of[k] = len(parents)
        parents.append(list(parent_nodes[k]))
        active.append(list(active_input_indices[k]))
    return parents, active, viab_of
