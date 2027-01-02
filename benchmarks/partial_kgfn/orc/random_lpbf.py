"""Random search on the lab's LPBF network, scored like issue 464's pKGFN and EIFN arms (PR 468).

Issue 464 compared pKGFN with EIFN but had no random-search arm. This adds two, from the same
seeds, C's 16-point initial design and initial NUTS fit (``results_followup/c_lpbf/init/``), the
same costs and budget (24 full evaluations after the design) and the same recommendation rules:

- ``full``: **whole passes, to match EIFN.** 24 full evaluations at points drawn uniformly in the
  13-input box (``torch.rand`` with a generator seeded ``SEED_BASE + seed``), observed with the
  problem's noise (a fixed function of the inputs, as for EIFN). Scored by EIFN's rule
  (``lpbf.run_eifn_noisy``): C's rule is the best plug-in objective over the fixed 1024-point
  Sobol set and every evaluated point, and the refined recommendation is that refined with
  L-BFGS-B from its 3 best points. NUTS refits use EIFN's seeds, ``10^5 seed + 100 n + node``
  after ``n`` passes.
- ``steps``: **single steps, to match pKGFN.** Each step picks an evaluation group uniformly among
  those that can run (CALPHAD always; a group with new inputs once the previous group has a record;
  density and tensile tests once the previous group has a record with no child there yet), a parent
  record uniformly among the eligible ones, and the group's new inputs uniformly in their box, and
  pays the group's cost (``pkgfn_lpbf.group_costs``), until the cost reaches the budget, as pKGFN's
  loop does. Records, lineages and noise are pKGFN's (``pkgfn_lpbf.Lineages``). Scored by pKGFN's
  rule: C's rule over the Sobol set and the completed lineages, and the refinement from those and
  the previous recommendation. Refits use pKGFN's seeds, ``10^7 seed + 100 step + node``.

Neither arm needs a model to choose, so the nodes are fitted only at the budgets the analysis reads
(0, 2, 4, 8, 12, 16, 20 and 24 full evaluations), with C's NUTS settings: for ``full`` on every
point so far; for ``steps`` on the data at the last step whose cost is within that budget (a node
whose data didn't change since the last fit keeps that fit). The single-step arm's refinement takes
the previous *checkpoint's* recommendation as its extra start, where pKGFN takes the previous
step's. A history entry is written per budget, so ``pkgfn_analyze.value_at`` reads each one exactly.

Run from the repo root, one process per seed::

    OMP_NUM_THREADS=1 python -m benchmarks.partial_kgfn.orc.random_lpbf --arm full --seed 0 \
        --out benchmarks/partial_kgfn/orc/results_random
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.batch import mcmc_batch as mb  # noqa: E402  (sets dtype and threads)

HERE = Path(__file__).resolve().parent
C_LPBF = HERE / "results_followup" / "c_lpbf"  # C's initial fits and optimum.json
N_INIT, EVALS = 16, 24
CHECKPOINTS = [2, 4, 8, 12, 16, 20, 24]
SEED_BASE = 464_000  # the random draws' generator: SEED_BASE + seed
SETTINGS = {"n_init": N_INIT, "warmup": 128, "samples": 64, "thinning": 8, "rec_starts": 3}


def _setup():
    mb.OUT = C_LPBF
    from benchmarks.partial_kgfn.orc.lpbf import install_lpbf

    install_lpbf(window=True)


def _score(models, prob, X_rec: torch.Tensor, f_star: float, extra_start: torch.Tensor | None):
    """Regret of C's rule (the best plug-in objective over ``X_rec``) and of its L-BFGS-B
    refinement (from ``X_rec``'s 3 best points, plus ``extra_start`` if given)."""
    from benchmarks.partial_kgfn.saas_network import recommend, refine_recommendation

    x_grid = recommend(models, prob, X_rec)
    starts = X_rec if extra_start is None else torch.cat([X_rec, extra_start.unsqueeze(0)])
    x_ref = refine_recommendation(models, prob, starts, n_starts=SETTINGS["rec_starts"])
    with torch.no_grad():
        r_rec = f_star - float(prob.objective_true(x_grid.unsqueeze(0)))
        r_ref = f_star - float(prob.objective_true(x_ref.unsqueeze(0)))
    return r_rec, r_ref, x_ref


def run_full(seed: int) -> dict:
    """24 uniform full evaluations after C's design; regret at each budget by EIFN's rule."""
    from botorch.utils.sampling import draw_sobol_samples

    args = SimpleNamespace(**SETTINGS)
    prob = mb.problem()
    f_star = mb.optimum(prob)["f"]
    X0, Y0, models0, fit0 = mb.initial_fit(prob, seed, args)
    gen = torch.Generator().manual_seed(SEED_BASE + seed)
    lo, hi = prob.bounds
    Xr = lo + (hi - lo) * torch.rand(EVALS, prob.dim, generator=gen, dtype=torch.double)
    Yr = prob.evaluate(Xr)
    X_rec_grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    full = prob.full_cost
    hist = []
    for n in [0] + CHECKPOINTS:
        X, Y = torch.cat([X0, Xr[:n]]), torch.cat([Y0, Yr[:n]])
        t0 = time.perf_counter()
        if n == 0:
            models, fit_s = models0, fit0
        else:
            models = [None] * prob.n_nodes
            fit_s = mb.fit_nodes(mb.NodeData(prob, X, Y), range(prob.n_nodes), models, args, seed, batch=n)
        t1 = time.perf_counter()
        r_rec, r_ref, x_ref = _score(models, prob, torch.cat([X_rec_grid, X]), f_star, None)
        with torch.no_grad():
            best_obs = f_star - float(prob.objective_true(X).max())
        hist.append({"batch": n, "cost": (N_INIT + n) * full, "regret_recommended": r_rec,
                     "regret_refined": r_ref, "regret_best_observed": best_obs,
                     "fit_seconds": fit_s, "rec_seconds": time.perf_counter() - t1, "x_refined": x_ref.tolist()})
        print(f"  lpbf random/full seed {seed} after {n}: regret rec {r_rec:.4f} refined {r_ref:.4f}, "
              f"fit {fit_s:.1f} s, rec {time.perf_counter() - t1:.1f} s", flush=True)
    return {"history": hist, "arm": "full", "X": Xr.tolist(), "full_cost": full, "truncated": False}


def eligible(lin, g: int) -> list[int]:
    """Parent records group ``g`` can start from (``[-1]`` for CALPHAD)."""
    from benchmarks.partial_kgfn.pkgfn_lpbf import GROUP_INPUTS

    if g == 0:
        return [-1]
    if GROUP_INPUTS[g]:
        return lin.records(g - 1)
    return [r for r in lin.records(g - 1) if not lin.children[r]]


def random_steps(prob, lin, costs: list[float], budget: float, cost0: float, gen: torch.Generator) -> list[dict]:
    """The single-step arm's choices (they need no model): records are added to ``lin``."""
    from benchmarks.partial_kgfn.pkgfn_lpbf import GROUP_INPUTS, GROUPS

    steps, cost, b = [], cost0, 0
    while cost < budget:
        b += 1
        groups = [g for g in range(len(GROUPS)) if eligible(lin, g)]
        g = groups[int(torch.randint(len(groups), (1,), generator=gen))]
        par = eligible(lin, g)
        r = par[int(torch.randint(len(par), (1,), generator=gen))]
        ins = GROUP_INPUTS[g]
        lo, hi = prob.bounds[0, ins], prob.bounds[1, ins]
        u = lo + (hi - lo) * torch.rand(len(ins), generator=gen, dtype=torch.double)
        obs, true = lin.evaluate(g, r, u)
        lin.add(g, r, lin.new_prefix(g, r, u), obs, true, batch=b)
        cost += costs[g]
        steps.append({"batch": b, "group": GROUPS[g], "parent": r, "own": u.tolist(), "cost": cost})
    return steps


def run_steps(seed: int) -> dict:
    """Uniformly random single steps; regret at each budget by pKGFN's rule."""
    from botorch.utils.sampling import draw_sobol_samples

    from benchmarks.partial_kgfn.pkgfn_lpbf import GROUP_NODES, GROUPS, Lineages, group_costs

    args = SimpleNamespace(**SETTINGS)
    prob = mb.problem()
    f_star = mb.optimum(prob)["f"]
    X0, Y0, models0, fit0 = mb.initial_fit(prob, seed, args)
    costs = group_costs(200.0)
    full = sum(costs)
    lin = Lineages.from_design(prob, X0, Y0)
    gen = torch.Generator().manual_seed(SEED_BASE + seed)
    steps = random_steps(prob, lin, costs, (N_INIT + EVALS) * full, N_INIT * full, gen)
    X_rec_grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    n0 = N_INIT * len(GROUPS)  # the design's records
    models, fitted_at = list(models0), [0] * prob.n_nodes  # the step each node was last fitted at
    hist, x_prev = [], None
    for n in [0] + CHECKPOINTS:
        t = max([s["batch"] for s in steps if s["cost"] <= (N_INIT + n) * full + 1e-9], default=0)
        keep = [i for i in range(len(lin)) if i < n0 or lin.batch[i] <= t]
        sub = Lineages(prob)  # the records made by step t, in order (indices kept: parents precede)
        idx = {}
        for i in keep:
            idx[i] = sub.add(lin.group[i], idx.get(lin.parent[i], -1), lin.prefix[i], lin.obs[i], lin.true[i],
                             lin.batch[i])
        t0 = time.perf_counter()
        fit_s = 0.0
        if t > 0:
            data = mb.NodeData(prob, X0, Y0)
            for i in range(n0, len(sub)):
                g = sub.group[i]
                own = sub.prefix[i][sub.prefix[sub.parent[i]].shape[-1]:] if sub.parent[i] >= 0 else sub.prefix[i]
                for k in GROUP_NODES[g]:
                    data.add(k, sub.node_input(k, sub.parent[i], own), torch.tensor(sub.obs[i][k], dtype=torch.double))
            last = {k: max([sub.batch[i] for i in range(n0, len(sub)) if k in GROUP_NODES[sub.group[i]]], default=0)
                    for k in range(prob.n_nodes)}
            for k in range(prob.n_nodes):
                if last[k] > fitted_at[k]:
                    models[k] = mb.fit_saas_node(data.tX[k], data.tY[k], warmup_steps=args.warmup,
                                                 num_samples=args.samples, thinning=args.thinning,
                                                 seed=10_000_000 * seed + 100 * t + k)
                    fitted_at[k] = last[k]
            fit_s = time.perf_counter() - t0
        t1 = time.perf_counter()
        Xc = sub.complete_inputs()
        r_rec, r_ref, x_ref = _score(models, prob, torch.cat([X_rec_grid, Xc]), f_star, x_prev)
        x_prev = x_ref
        cost = steps[t - 1]["cost"] if t > 0 else N_INIT * full
        n_eval = [sum(1 for s in steps[:t] if s["group"] == g) for g in GROUPS]
        hist.append({"batch": t, "budget": n, "cost": cost, "regret_recommended": r_rec, "regret_refined": r_ref,
                     "regret_best_completed": f_star - float(prob.objective_true(Xc).max()),
                     "n_complete": int(Xc.shape[0]), "n_eval": n_eval, "fit_seconds": fit_s,
                     "rec_seconds": time.perf_counter() - t1, "x_refined": x_ref.tolist()})
        print(f"  lpbf random/steps seed {seed} after {n} (step {t}): regret rec {r_rec:.4f} refined {r_ref:.4f}, "
              f"complete {Xc.shape[0]}, fit {fit_s:.1f} s", flush=True)
    n_eval = [sum(1 for s in steps if s["group"] == g) for g in GROUPS]
    return {"history": hist, "arm": "steps", "steps": steps, "records": lin.to_json(), "full_cost": full,
            "group_costs": costs, "n_eval": n_eval, "spend": [n * c for n, c in zip(n_eval, costs)],
            "truncated": False}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--arm", choices=["full", "steps"], required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--out", default=str(HERE / "results_random"))
    p.add_argument("--force", action="store_true")
    a = p.parse_args()
    path = Path(a.out) / "random" / "q1" / f"{a.arm}_seed{a.seed}.json"
    if path.exists() and not a.force:
        print(f"skip {path} (exists)")
        return
    _setup()
    t0 = time.perf_counter()
    res = (run_full if a.arm == "full" else run_steps)(a.seed)
    res.update({"seed": a.seed, "family": "random", "settings": {**SETTINGS, "seed_base": SEED_BASE},
                "total_seconds": time.perf_counter() - t0, "threads": torch.get_num_threads(),
                "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024})
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(res))
    tmp.replace(path)
    print(f"wrote {path.name} in {res['total_seconds']:.0f} s", flush=True)


if __name__ == "__main__":
    main()
