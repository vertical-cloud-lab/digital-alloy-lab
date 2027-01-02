"""Repeat the steps of a logged pKGFN run, then carry on (``step3.py run --replay-log``).

Issue 464's long (a) array lost 23 tasks to ORC's home file quota after about 20 h, and a run
writes its chosen inputs only at its end. Every step is a deterministic function of the run's
seed and the steps before it: the candidates' generator is seeded per step, the fantasies,
window draws and inner set by fixed seeds, each NUTS refit by its own seed, and the noise by the
inputs. So ``run_replay`` runs ``pkgfn_lpbf.run_pkgfn_lpbf`` with the log's steps repeated
first, and the run then carries on to the budget.

A repeated step (``logged_step``) computes the knowledge gradient of the logged group only,
about a quarter of a step's acquisition time. It draws every group's candidates, as
``pkgfn_step`` does, so the generator is in the same state when it reaches the logged group.

Each repeated step must give the logged group and cost, the logged knowledge gradient per unit
cost to within 1%, and both regrets to within 1.5e-4 of the four decimals logged. Otherwise the
run stops: at once for the knowledge gradient, at the end for the rest (the regrets are known
only after the refit). Repeated steps are flagged ``replayed`` in the history, with the logged
run's times (``acq_seconds_log``, ``fit_seconds_log``), which ``wall`` adds up in place of the
replay's own. Their ``by_group`` holds only the logged group, and any earlier group with no
candidates. The result's ``replay`` gives the log's sha256, how many steps were repeated, and how
many matched every logged figure exactly. A log whose last step passed the budget (a finished
run before 2027-01-02) is repeated up to that step, where the strict budget now stops the run.

The 23 resumed runs used this through ``pkgfn_lpbf.py`` until PR 468 moved it here
(2027-01-02); the two give the same results (``refactor_check2/``).
"""

from __future__ import annotations

import hashlib
import math
import re
from pathlib import Path

import torch

from benchmarks.partial_kgfn import pkgfn_lpbf as pl

REPLAY_STEP = re.compile(r"lpbf pkgfn seed (\d+) step (\d+): (\w+) \(kg/cost ([^)]*)\), cost (\S+), "
                         r"regret rec (\S+) refined (\S+), acq ([0-9.]+) s, fit ([0-9.]+) s$")


def read_replay_log(path, seed):
    """A logged run's steps in order, as its log prints them (strings): ``group``, ``kg`` (per
    unit cost), ``cost``, the regrets ``rec`` and ``refined``, and the ``acq`` and ``fit``
    seconds. A last line cut short is left out; a number the log scrub replaced is not checked."""
    steps = []
    for line in Path(path).read_text(errors="replace").splitlines():
        m = REPLAY_STEP.search(line)
        if not m or int(m.group(1)) != seed:
            continue
        if int(m.group(2)) != len(steps) + 1:
            raise SystemExit(f"replay log {path}: step {m.group(2)} follows step {len(steps)}")
        steps.append(dict(zip(("group", "kg", "cost", "rec", "refined", "acq", "fit"), m.groups()[2:])))
    return steps


def replay_check(rp, got, kg):
    """Whether a repeated step matches its logged line ``rp``: within the tolerances (group and
    cost exactly, the knowledge gradient per unit cost to 1%, each regret to 1.5e-4), and
    exactly as printed. ``got`` holds the step's figures formatted as the log prints them."""
    known = [k for k in got if "<" not in rp[k]]
    exact = all(got[k] == rp[k] for k in known)
    close = (got["group"] == rp["group"] and ("cost" not in known or got["cost"] == rp["cost"])
             and ("kg" not in known or math.isclose(kg, float(rp["kg"]), rel_tol=0.01, abs_tol=1e-15))
             and all(abs(float(got[k]) - float(rp[k])) < 1.5e-4 for k in ("rec", "refined") if k in known))
    return close, exact


def logged_step(models, lin, x_rec, costs, args, seed, g):
    """``pkgfn_step`` with only group ``g``'s knowledge gradient computed. Without candidates
    in ``g``, the result has no ``group``."""
    z, cf, xi, X_inner, cands = pl.step_setup(models, lin, x_rec, args, seed)
    by_group = {pl.GROUPS[h]: {"n": 0} for h in range(g + 1) if not cands[h]}
    if not cands[g]:
        return {"by_group": by_group}
    inputs = {k: torch.stack([lin.node_input(k, r, u) for r, u, _ in cands[g]]) for k in pl.GROUP_NODES[g]}
    v = pl.lpbf_group_kg(models, lin.prob, pl.GROUP_NODES[g], inputs, X_inner, z, cf, args.chunk, xi) / costs[g]
    j = int(v.argmax())
    r, u, kind = cands[g][j]
    by_group[pl.GROUPS[g]] = {"n": len(cands[g]), "kg_per_cost": float(v[j]), "kind": kind}
    return {"value": float(v[j]), "group": g, "parent": r, "own": u, "kind": kind,
            "inputs": {k: inputs[k][j] for k in pl.GROUP_NODES[g]}, "by_group": by_group,
            "n_inner": X_inner.shape[0]}


def run_replay(seed, args, f_star, init_dir, log_path):
    """``run_pkgfn_lpbf`` with the steps of the log at ``log_path`` (``{seed}`` is filled in)
    repeated first and checked against it."""
    run_seed, path = seed, log_path.format(seed=seed)
    logged = read_replay_log(path, seed)
    n_chosen = 0

    def choose_step(models, lin, x_rec, costs, args, seed):  # ``seed``: the step's seed
        nonlocal n_chosen
        n_chosen += 1
        if n_chosen > len(logged):
            return pl.pkgfn_step(models, lin, x_rec, costs, args, seed)
        rp = logged[n_chosen - 1]
        step = logged_step(models, lin, x_rec, costs, args, seed, pl.GROUPS.index(rp["group"]))
        if "group" not in step:
            raise SystemExit(f"replay of seed {run_seed} step {n_chosen}: no {rp['group']} candidates")
        if "<" not in rp["kg"] and not math.isclose(step["value"], float(rp["kg"]), rel_tol=0.01, abs_tol=1e-15):
            raise SystemExit(f"replay of seed {run_seed} step {n_chosen} differs from its log: "
                             f"kg/cost {step['value']:.3g} against {rp}")
        return step

    print(f"  repeating the {len(logged)} logged steps of {path}", flush=True)
    res = pl.run_pkgfn_lpbf(seed, args, f_star, init_dir, choose_step=choose_step)
    wall, n_exact = res["history"][0]["wall"], 0
    for b, h in enumerate(res["history"][1:], 1):
        if b > len(logged):
            wall += h["acq_seconds"] + h["fit_seconds"]
            h["wall"] = wall
            continue
        rp = logged[b - 1]
        got = {"group": h["group"], "kg": f"{h['kg_per_cost']:.3g}", "cost": f"{h['cost']:.0f}",
               "rec": f"{h['regret_recommended']:.4f}", "refined": f"{h['regret_refined']:.4f}"}
        close, exact = replay_check(rp, got, h["kg_per_cost"])
        if not close:
            raise SystemExit(f"replay of seed {seed} step {b} differs from its log: {got} against {rp}")
        n_exact += exact
        wall += float(rp["acq"]) + float(rp["fit"])
        h["wall"] = wall
        h.update({"replayed": True, "acq_seconds_log": float(rp["acq"]), "fit_seconds_log": float(rp["fit"])})
    replayed = min(len(res["history"]) - 1, len(logged))
    print(f"  replayed {replayed} logged steps ({n_exact} exactly as logged)", flush=True)
    res["replay"] = {"log": path, "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                     "steps": len(logged), "replayed": replayed, "exact": n_exact}
    return res
