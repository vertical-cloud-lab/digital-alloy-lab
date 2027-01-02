"""EIFN on the LPBF network: the network's expected improvement, one evaluation at a time.

Three arms, which differ only in the powder an evaluation prints on and what it costs:

- ``new``: every evaluation makes a new composition and powder and goes through every step,
  for a full pass (1051). This is issue 464's EIFN baseline.
- ``reuse``: every evaluation prints on one of the 16 design powders and skips CALPHAD,
  atomization and the powder measurements (750).
- ``choice``: every evaluation either prints on a powder made so far (750) or makes a new
  one (1051), whichever has the larger expected improvement per dollar (log EI minus log
  cost). Once less than 1051 is left, it reuses.

Every arm starts from the shared 16-point Sobol design and initial NUTS fit, and spends a budget
of 24 full passes after the design: 24 evaluations for ``new``, 33 for ``reuse``. After each
evaluation, the nodes that got a training row are refitted with NUTS.

A new powder is searched over all 13 inputs with BoTorch's ``optimize_acqf``. A powder
already made is searched over the 8 process inputs, with its measured D50 and apparent
density as inputs of the six downstream nodes (``powder_network``), so the search uses what
was measured on the powder instead of drawing it again from the upstream GPs. In the ``reuse``
and ``choice`` arms, the expected improvement's incumbent scores the observed points the same
way (``measured_incumbent``); the ``new`` arm keeps the full network's plug-in (``incumbent``).

Each evaluation appends a line to a steps file, with the NUTS draws and parameters of every
refitted node. A run that stopped resumes from it and ends as a run that never stopped would.
"""

from __future__ import annotations

import json
import math
import os
import time
from pathlib import Path
from types import SimpleNamespace

import torch
from botorch.acquisition.fixed_feature import FixedFeatureAcquisitionFunction
from botorch.optim import optimize_acqf
from botorch.optim.initializers import sample_points_around_best
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork, lpbf_optimum, window_objective
from benchmarks.partial_kgfn.saas_network import (
    Network,
    NetworkLogEI,
    draws_of,
    fit_node,
    incumbent,
    initial_fit,
    node_data,
    node_from_draws,
    plugin_means,
    recommend,
    refine_recommendation,
)

C_LPBF = Path(__file__).resolve().parent / "orc" / "results_followup" / "c_lpbf"  # initial fits, optimum
N_INIT, EVALS = 16, 24
FULL = 1051.0  # a full pass: CALPHAD 1, atomization and powder measurements 300, the rest 750
POWDER_COST = 301.0
REUSE_COST = FULL - POWDER_COST
N_POWDER_INPUTS = 5  # composition (3), atomization (2)
UPSTREAM = (0, 1, 2, 3)  # phase fraction, solidification range, D50, apparent density
DOWNSTREAM = (4, 5, 6, 7, 8, 9)
ARMS = ("new", "reuse", "choice")
SETTINGS = {
    "evals": EVALS,
    "warmup": 128, "samples": 64, "thinning": 8,  # NUTS: 8 draws per node
    "n_mc": 64,  # Sobol normals of the expected improvement
    "restarts": 4, "raw": 128, "maxiter": 100, "sab_sigma": 0.025,  # optimize_acqf (new powder)
    "reuse_sobol": 32, "reuse_sab": 16, "reuse_top": 4, "chunk": 256,  # search over made powders
    "rec_starts": 3,  # L-BFGS-B starts of the refined recommendation
}

# The six nodes downstream of a powder as a network of their own. Its inputs are [D50, apparent
# density, power, speed, spot size, hatch, rotation, contour, preheat, dwell]; its node j is node
# 4 + j of LPBFNetwork, with the same GP input order (own inputs, then parents).
SUB_PARENTS = [[], [], [0, 1], [2, 1], [1, 2, 3], [4]]
SUB_ACTIVE = [[2, 3, 4, 0, 1], [2, 3, 4, 0, 1], [5, 6, 7], [8, 9], [], []]
SUB_HATCH = 5  # input 8 of the full network


def full_network(models, prob):
    return Network(models, prob.parent_nodes, prob.active_input_indices,
                   lambda s, X: prob.objective(s, X.unsqueeze(-3)))


def powder_network(models):
    return Network(models[4:], SUB_PARENTS, SUB_ACTIVE,
                   lambda s, X: window_objective(s[..., 5], s[..., 0], s[..., 1], X[..., SUB_HATCH].unsqueeze(-2)))


def measured_incumbent(models, X, Y):
    """EI's incumbent in the ``reuse`` and ``choice`` arms: the largest plug-in objective at the
    observed points ``X``, each with its powder's measured D50 and apparent density
    (``Y[:, 2:4]``) in place of the upstream nodes' means, as ``search_reuse`` scores a powder
    already made."""
    Z = torch.cat([Y[:, 2:4], X[:, N_POWDER_INPUTS:]], dim=-1)  # powder_network's inputs
    wiring = SimpleNamespace(active_input_indices=SUB_ACTIVE, parent_nodes=SUB_PARENTS)
    with torch.no_grad():
        m = plugin_means(models[4:], wiring, Z)  # C x n x 6: nodes 4 to 9
        return float(window_objective(m[..., 5], m[..., 0], m[..., 1], Z[:, SUB_HATCH]).mean(dim=-2).max())


def affordable(arm, cost, budget):
    """Whether (a new powder, a powder already made) can still be paid for at ``cost``."""
    can_new = arm in ("new", "choice") and cost + FULL <= budget + 1e-9
    can_reuse = arm in ("reuse", "choice") and cost + REUSE_COST <= budget + 1e-9
    return can_new, can_reuse


def n_evaluations(arm, budget_full=EVALS):
    """How many evaluations the budget buys when every one is new (``new``) or a reuse."""
    per = REUSE_COST if arm == "reuse" else FULL
    return int(math.floor(budget_full * FULL / per + 1e-9))


# ---------------------------------------------------------------------------
# The two searches
# ---------------------------------------------------------------------------


def search_new(models, prob, best_f, X, seed, args):
    """The next evaluation on a new powder: BoTorch's ``optimize_acqf`` over all 13 inputs,
    with ``sample_around_best`` raw samples near the best observed points. Returns the point
    and its log EI."""
    acq = NetworkLogEI(full_network(models, prob), best_f, n_mc=args.n_mc, seed=seed, X_baseline=X)
    torch.manual_seed(seed)
    x, _ = optimize_acqf(acq, bounds=prob.bounds, q=1, num_restarts=args.restarts,
                         raw_samples=args.raw,
                         options={"maxiter": args.maxiter, "sample_around_best": True,
                                  "sample_around_best_sigma": args.sab_sigma})
    x = x.detach()
    with torch.no_grad():
        return x[0], float(acq(x.unsqueeze(0)))


def search_reuse(models, prob, best_f, powders, measured, X, seed, args):
    """The best evaluation on a powder already made: ``powders`` (``n x 5``, composition and
    atomization) with measured D50 and apparent density ``measured`` (``n x 2``).

    Raw samples for every powder: Sobol process points, and BoTorch's perturbations of the best
    observed points (by the full network's posterior mean). The best raw point of each powder,
    and the ``reuse_top`` best overall besides, start one L-BFGS-B run over the process inputs,
    each with its own powder held fixed."""
    n_p, process_bounds = powders.shape[0], prob.bounds[:, N_POWDER_INPUTS:]
    acq = NetworkLogEI(powder_network(models), best_f, n_mc=args.n_mc, seed=seed)
    U = draw_sobol_samples(bounds=process_bounds, n=n_p * args.reuse_sobol, q=1, seed=seed).squeeze(-2)
    parts = [U.reshape(n_p, args.reuse_sobol, -1)]
    if args.reuse_sab > 0:
        acq_full = NetworkLogEI(full_network(models, prob), best_f, n_mc=args.n_mc, seed=seed, X_baseline=X)
        torch.manual_seed(seed)
        V = sample_points_around_best(acq_full, n_discrete_points=n_p * args.reuse_sab,
                                      sigma=args.sab_sigma, bounds=prob.bounds)
        parts.append(V[:, N_POWDER_INPUTS:].reshape(n_p, args.reuse_sab, -1))
    proc = torch.cat(parts, dim=1)  # n_p x r x 8
    r = proc.shape[1]
    cand = torch.cat([measured.unsqueeze(1).expand(-1, r, -1), proc], dim=-1).reshape(n_p * r, 1, -1)
    with torch.no_grad():
        chunk = args.chunk
        v = torch.cat([acq(cand[i:i + chunk]) for i in range(0, cand.shape[0], chunk)]).reshape(n_p, r)

    starts = [(j, int(v[j].argmax())) for j in range(n_p)]  # (powder, raw point)
    for idx in v.reshape(-1).argsort(descending=True).tolist():
        if len(starts) >= n_p + args.reuse_top:
            break
        if divmod(idx, r) not in starts:
            starts.append(divmod(idx, r))
    pw = torch.tensor([j for j, _ in starts])
    x0 = torch.stack([proc[j, i] for j, i in starts]).unsqueeze(1)
    fixed = FixedFeatureAcquisitionFunction(acq, d=measured.shape[-1] + proc.shape[-1], columns=[0, 1],
                                            values=measured[pw].unsqueeze(1))
    xp, vals = optimize_acqf(fixed, bounds=process_bounds, q=1, num_restarts=len(starts), raw_samples=None,
                             batch_initial_conditions=x0, return_best_only=False,
                             options={"maxiter": args.maxiter, "batch_limit": len(starts)})
    xp, vals = xp.detach().reshape(len(starts), -1), vals.detach().reshape(-1)
    raw_best = [float(v[j, i]) for j, i in starts]
    i_best = int(vals.argmax())
    j_best, best_v, x_proc = int(pw[i_best]), float(vals[i_best]), xp[i_best]
    if max(raw_best) > best_v:  # L-BFGS-B ended below its start
        i_raw = max(range(len(starts)), key=lambda i: raw_best[i])
        j_best, best_v, x_proc = int(pw[i_raw]), raw_best[i_raw], x0[i_raw, 0]
    with torch.no_grad():  # the chosen point's value, computed on its own
        v_chk = float(acq(torch.cat([measured[j_best], x_proc]).reshape(1, 1, -1)))
    per_powder = [max(float(vals[i]) for i in range(len(starts)) if int(pw[i]) == j) for j in range(n_p)]
    return {"powder": j_best, "x": torch.cat([powders[j_best], x_proc]), "log_ei": best_v,
            "log_ei_check": v_chk, "per_powder": per_powder,
            "raw_best_per_powder": [float(v[j].max()) for j in range(n_p)], "n_starts": len(starts)}


# ---------------------------------------------------------------------------
# The loop
# ---------------------------------------------------------------------------


def regrets(models, prob, X, Y, grid, f_star, rec_starts, x_last=None):
    """The history entry's regrets, on the noiseless network, and the refined recommendation.
    As pKGFN's, the refinement also starts from the last refined recommendation ``x_last``."""
    X_rec = torch.cat([grid, X])
    x_rec = recommend(models, prob, X_rec)
    starts = X_rec if x_last is None else torch.cat([X_rec, x_last.unsqueeze(0)])
    x_ref = refine_recommendation(models, prob, starts, n_starts=rec_starts)
    with torch.no_grad():
        y_true = prob.objective_true(X)
        y_obj = prob.objective(Y, X)
        return {
            "regret_best_observed": f_star - float(y_true.max()),
            "regret_recommended": f_star - float(prob.objective_true(x_rec.unsqueeze(0))),
            "regret_best_noisy": f_star - float(y_true[y_obj.argmax()]),
            "best_noisy_observation": float(y_obj.max()),
            "feasible_evaluated": int((y_true == prob.evaluate_true(X)[:, 9]).sum()),
            "regret_refined": f_star - float(prob.objective_true(x_ref.unsqueeze(0))),
            "x_refined": x_ref.tolist(),
        }


def read_steps(path):
    """The lines of a steps file, without a last line cut off when the run stopped."""
    if path is None or not Path(path).exists():
        return []
    lines = []
    for raw in Path(path).read_text().splitlines():
        try:
            lines.append(json.loads(raw))
        except json.JSONDecodeError:
            break
    Path(path).write_text("".join(json.dumps(ln) + "\n" for ln in lines))
    return lines


def append_line(path, line):
    if path is not None:
        with open(path, "a") as f:
            f.write(json.dumps(line) + "\n")
            f.flush()
            os.fsync(f.fileno())


def next_evaluation(arm, models, prob, X, Y, powders, readings, cost, budget, seed, args):
    """The searches for the next evaluation and the choice between them. Returns its kind
    (``"new"`` or ``"reuse"``), the searches' figures for the history, the new-powder point, and
    the reuse search's result."""
    can_new, can_reuse = affordable(arm, cost, budget)
    best_f = incumbent(models, prob, X) if arm == "new" else measured_incumbent(models, X, Y)
    info, x_new, r = {"best_f": best_f}, None, None
    if can_new:
        x_new, info["log_ei_new"] = search_new(models, prob, best_f, X, seed, args)
    if can_reuse:
        n_e = N_INIT if arm == "reuse" else powders.shape[0]
        r = search_reuse(models, prob, best_f, powders[:n_e], readings[:n_e, 2:4], X, 500_000 + seed, args)
        info.update({"log_ei_reuse": r["log_ei"], "log_ei_reuse_check": r["log_ei_check"],
                     "per_powder": r["per_powder"], "raw_best_per_powder": r["raw_best_per_powder"],
                     "n_powders": n_e, "n_starts": r["n_starts"]})
    if can_new and can_reuse:  # expected improvement per dollar
        per_new = info["log_ei_new"] - math.log(FULL)
        kind = "new" if per_new > info["log_ei_reuse"] - math.log(REUSE_COST) else "reuse"
    else:
        kind = "new" if can_new else "reuse"
    return kind, info, x_new, r


def run(arm, seed, args, steps_path=None, init_dir=C_LPBF, max_evals=None):
    """One seed of one arm, until the budget is spent (or after ``max_evals`` evaluations).
    ``args`` has the fields of ``SETTINGS``."""
    prob = LPBFNetwork()
    f_star = lpbf_optimum(Path(init_dir) / "optimum.json")["f"]
    X, Y, models, fit0 = initial_fit(prob, seed, init_dir, N_INIT)
    tX, tY = node_data(prob, X, Y)
    powders, readings = X[:, :N_POWDER_INPUTS].clone(), Y[:, list(UPSTREAM)].clone()  # every powder made
    row_powder = list(range(N_INIT))  # the powder of every evaluated point
    grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)  # recommendation set
    cost, wall, budget = N_INIT * FULL, fit0, (N_INIT + args.evals) * FULL
    logged = read_steps(steps_path)
    if logged:
        history = [logged[0]["record"]]
    else:
        history = [{"batch": 0, "cost": cost, "wall": wall, "fit_seconds": fit0, "acq_seconds": 0.0,
                    **regrets(models, prob, X, Y, grid, f_star, args.rec_starts)}]
        append_line(steps_path, {"b": 0, "record": history[0]})
    steps, b = [], 0
    while any(affordable(arm, cost, budget)) and b != max_evals:
        b += 1
        t0 = time.perf_counter()
        if b < len(logged):  # an evaluation the stopped run made
            ln = logged[b]
            kind, j = ln["kind"], ln["powder"]
            x, y = torch.tensor(ln["x"], dtype=torch.double), torch.tensor(ln["y"], dtype=torch.double)
        else:
            kind, info, x_new, r = next_evaluation(arm, models, prob, X, Y, powders, readings, cost, budget,
                                                   1000 * seed + b, args)
            acq_s = time.perf_counter() - t0
            if kind == "new":
                x, j = x_new, powders.shape[0]
                y = prob.evaluate(x.unsqueeze(0))[0]
            else:  # the powder keeps the readings from when it was made; only downstream is new
                x, j = r["x"], r["powder"]
                y = torch.cat([readings[j], prob.evaluate(x.unsqueeze(0))[0][len(UPSTREAM):]])

        # add the evaluation to the data
        X, Y = torch.cat([X, x.unsqueeze(0)]), torch.cat([Y, y.unsqueeze(0)])
        nodes = list(range(prob.n_nodes)) if kind == "new" else list(DOWNSTREAM)
        if arm == "new":
            # rebuilt from the full table, as the stored runs did: NUTS rounds this layout (a
            # strided view of Y) differently in the last bits from appended rows
            tX, tY = node_data(prob, X, Y)
        else:
            for k in nodes:
                tX[k] = torch.cat([tX[k], prob.node_input(k, x, y).reshape(1, -1)])
                tY[k] = torch.cat([tY[k], y[k].reshape(1, 1)])
        if kind == "new":
            powders = torch.cat([powders, x[:N_POWDER_INPUTS].unsqueeze(0)])
            readings = torch.cat([readings, y[list(UPSTREAM)].unsqueeze(0)])
        row_powder.append(j)
        cost += FULL if kind == "new" else REUSE_COST
        step = {"kind": kind, "powder": j, "x": x.tolist(), "y": y.tolist(), "refit": nodes}
        steps.append(step)

        if b < len(logged):  # rebuild the refitted nodes from their saved parameters
            for k in nodes:
                models[k] = node_from_draws(tX[k], tY[k], {n: torch.tensor(v, dtype=torch.double)
                                                           for n, v in ln["draws"][str(k)].items()})
                models[k].load_state_dict({n: torch.tensor(v) for n, v in ln["state"][str(k)].items()})
                models[k].eval()
            history.append(ln["record"])
            wall = ln["record"]["wall"]
            continue
        t0 = time.perf_counter()
        for k in nodes:
            models[k] = fit_node(tX[k], tY[k], seed=100000 * seed + 100 * b + k, warmup=args.warmup,
                                 samples=args.samples, thinning=args.thinning)
        fit_s = time.perf_counter() - t0
        wall += acq_s + fit_s
        x_last = torch.tensor(history[-1]["x_refined"], dtype=torch.double)
        e = {"batch": b, "cost": cost, "wall": wall, "fit_seconds": fit_s, "acq_seconds": acq_s,
             **regrets(models, prob, X, Y, grid, f_star, args.rec_starts, x_last), **info,
             "X": [x.tolist()], "y_final": [float(y[9])],
             "y_final_true": [float(prob.objective_true(x.unsqueeze(0))[0])],
             "kind": kind, "powder": j, "log_ei": info["log_ei_new"] if kind == "new" else r["log_ei"]}
        history.append(e)
        append_line(steps_path, {"b": b, **step,
                                 "draws": {str(k): {n: v.tolist() for n, v in draws_of(models[k]).items()}
                                           for k in nodes},
                                 "state": {str(k): {n: v.tolist() for n, v in models[k].state_dict().items()}
                                           for k in nodes},
                                 "record": e})
        print(f"  lpbf eifn-{arm} seed {seed} eval {b}: {kind} powder {j}, cost {cost:.0f}, "
              f"regret {e['regret_best_observed']:.4f} (rec {e['regret_recommended']:.4f}, "
              f"refined {e['regret_refined']:.4f}), acq {acq_s:.1f} s, fit {fit_s:.1f} s", flush=True)

    kinds = [st["kind"] for st in steps]
    return {"history": history, "steps": steps, "arm": arm, "problem": "lpbf", "window": True,
            "full_cost": FULL, "reuse_cost": REUSE_COST, "budget": budget, "powders": powders.tolist(),
            "powder_readings": readings.tolist(), "row_powder": row_powder, "n_new": kinds.count("new"),
            "n_reuse": kinds.count("reuse"), "powders_printed": sorted({st["powder"] for st in steps}),
            "noise_sd": prob.noise_sd.tolist(), "truncated": any(affordable(arm, cost, budget)),
            "resumed": bool(logged), "f_star": f_star}
