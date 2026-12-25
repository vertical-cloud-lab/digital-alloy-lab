"""pKGFN review: rebuild a run's state at a given step from its result file, and score the
refined recommendation with and without the warm start that only the pKGFN arm has.

A run's models at step ``b`` are: for each group evaluated by then, the NUTS refit made at the
group's last step ``<= b`` (seed ``10^7 seed + 100 step + node``, on that node's data, in the
order the run added it); for the other groups, the cached initial fit. The data come from the
result file's records, not from the true function. If the rebuilt models are the run's, then

* C's rule on them gives the logged ``regret_recommended``, and
* ``refine_recommendation_obj`` from the grid, the complete points AND the previous step's
  logged ``x_refined`` gives the logged ``x_refined`` (pKGFN's chain, ``pkgfn_lpbf.py`` l. 585-587).

Then the same refinement WITHOUT the previous point (what ``orc/lpbf.run_eifn_noisy.record``
does for EIFN) is the like-for-like score.

NUTS draws are cached in ``pkgfn_review_rebuild_cache.json`` so that a state can be built over
several short calls (``fit`` does at most ``max_seconds`` of fitting and stops).

    OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python -W ignore -m benchmarks.partial_kgfn.audit.pkgfn_review_rebuild <seed> <step|last|budget> [max_seconds]
"""

from __future__ import annotations

import json
import os
import sys
import time

import torch
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit import pkgfn_review_common as c
from benchmarks.partial_kgfn.mcmc_compare import saas_from_draws
from benchmarks.partial_kgfn.mcmc_network import get_mcmc_samples
from benchmarks.partial_kgfn.orc.lpbf import _plugin_objective, refine_recommendation_obj
from benchmarks.partial_kgfn.pkgfn_lpbf import GROUP_NODES, GROUPS, Lineages

# NUTS draws depend on the thread count (second session: the same seed and data give different
# draws with 1 and 2 threads), and the published pKGFN (a) runs used 2. PKGFN_REBUILD_THREADS=2
# refits with 2 threads and keeps those draws in a cache of their own.
THREADS = int(os.environ.get("PKGFN_REBUILD_THREADS", "1"))
CACHE = c.HERE / ("pkgfn_review_rebuild_cache.json" if THREADS == 1 else f"pkgfn_review_rebuild_cache_t{THREADS}.json")


def rebuild(seed: int, step: int, run: dict, max_seconds: float = 100.0):
    """State of ``run`` after ``step`` steps. Returns ``None`` for the models if fits remain."""
    prob, X, Y, models, f_star = c.lpbf_state(seed)
    data = mb.NodeData(prob, X, Y)
    lin = Lineages.from_design(prob, X, Y)
    rec, h = run["records"], run["history"]
    last: dict[int, int] = {}
    n_at: dict[int, int] = {}
    for b in range(1, step + 1):
        q = rec[111 + b]
        g = GROUPS.index(q["group"])
        own = torch.tensor(h[b]["own"], dtype=torch.double)
        r = q["parent"]
        for k in GROUP_NODES[g]:
            data.add(k, lin.node_input(k, r, own), torch.tensor(q["obs"][str(k)], dtype=torch.double))
        lin.add(g, r, lin.new_prefix(g, r, own), {int(k): v for k, v in q["obs"].items()},
                {int(k): v for k, v in q["true"].items()}, batch=b)
        last[g] = b
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    t0 = time.perf_counter()
    pending = 0
    a = c.args()
    for g, b in sorted(last.items(), key=lambda t: data.tX[GROUP_NODES[t[0]][0]].shape[0]):
        for k in GROUP_NODES[g]:
            nuts_seed = 10_000_000 * seed + 100 * b + k
            key = f"{seed}/{b}/{k}/{data.tX[k].shape[0]}"
            if key not in cache:
                if time.perf_counter() - t0 > max_seconds:
                    pending += 1
                    continue
                t1 = time.perf_counter()
                torch.set_num_threads(THREADS)
                m = mb.fit_saas_node(data.tX[k], data.tY[k], warmup_steps=a.warmup, num_samples=a.samples,
                                     thinning=a.thinning, seed=nuts_seed)
                cache[key] = {kk: v.tolist() for kk, v in get_mcmc_samples(m).items()}
                CACHE.write_text(json.dumps(cache))
                print(f"  fitted node {k} (group {GROUPS[g]}, step {b}, n {data.tX[k].shape[0]}) in "
                      f"{time.perf_counter() - t1:.0f} s", flush=True)
                models[k] = m
            else:
                models[k] = saas_from_draws(data.tX[k], data.tY[k],
                                            {kk: torch.tensor(v) for kk, v in cache[key].items()})
    if pending:
        print(f"  {pending} node fits left; run again")
        return prob, lin, None, f_star
    return prob, lin, models, f_star


def score(seed: int, step: int, run: dict, max_seconds: float = 100.0) -> dict | None:
    prob, lin, models, f_star = rebuild(seed, step, run, max_seconds)
    if models is None:
        return None
    h = run["history"]
    grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    X_rec = torch.cat([grid, lin.complete_inputs()])

    def regret(x):
        with torch.no_grad():
            return f_star - float(prob.objective_true(x.unsqueeze(0)))

    def model_obj(x):
        with torch.no_grad():
            return float(_plugin_objective(models, prob, x.unsqueeze(0))[0])

    with torch.no_grad():
        x_grid = X_rec[_plugin_objective(models, prob, X_rec).argmax()]
    out = {"seed": seed, "step": step, "cost": h[step]["cost"],
           "rec_logged": h[step]["regret_recommended"], "rec_rebuilt": regret(x_grid),
           "refined_logged": h[step]["regret_refined"]}
    x_log = torch.tensor(h[step]["x_refined"], dtype=torch.double)
    out["obj_logged_x"] = model_obj(x_log)
    if step > 0:
        x_prev = torch.tensor(h[step - 1]["x_refined"], dtype=torch.double)
        x_chain = refine_recommendation_obj(models, prob, torch.cat([X_rec, x_prev.unsqueeze(0)]), n_starts=3)
        out.update(refined_chain=regret(x_chain), obj_chain=model_obj(x_chain),
                   chain_dx=float((x_chain - x_log).abs().max()))
    x_plain = refine_recommendation_obj(models, prob, X_rec, n_starts=3)
    out.update(refined_no_chain=regret(x_plain), obj_no_chain=model_obj(x_plain),
               plain_dx=float((x_plain - x_log).abs().max()))
    return out


def main() -> None:
    seed, which = int(sys.argv[1]), sys.argv[2]
    max_seconds = float(sys.argv[3]) if len(sys.argv) > 3 else 100.0
    run = c.long_runs()[seed]
    h = run["history"]
    step = {"last": len(h) - 1, "budget": max(i for i, e in enumerate(h) if e["cost"] <= run["budget"])}.get(which)
    step = int(which) if step is None else step
    out = score(seed, step, run, max_seconds)
    if out:
        print(json.dumps(out))


if __name__ == "__main__":
    main()
