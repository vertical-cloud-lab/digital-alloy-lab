"""Post-hoc recommendations for the pKGFN runs of step 3 (issue 343).

``mcmc_batch.run_pkgfn`` scores each state by the true regret of its recommendation, the
maximizer of the final node's posterior mean over a fixed set of 1024 Sobol points (plus
the initial design). On Manu the best of those 1024 points has regret 0.0601, so every
run, whatever its method, ends at that floor and the metric cannot tell the methods
apart. pKGFN itself (Buathong et al. 2024) recommends the maximizer of the posterior mean
over the whole input space.

This script recomputes that recommendation at fixed costs (every 280, four full
evaluations, from the 560 of the initial design to the 2240 budget) for one finished run:

1. it replays the run: the same initial design, then every ``(node, u)`` the run chose,
   evaluated on the same deterministic network, so the data at every state is exact;
2. it rebuilds the node models the run had at that state: each node's model is the fit
   from the last batch that gave the node new data, so refitting it on the same data with
   the same NUTS seed (``100000 seed + 100 batch + node``, as in ``mcmc_batch.fit_nodes``)
   gives the same draws. The initial models come from the cached initial fit. The grid
   recommendation of the replayed models is checked against the one the run recorded;
3. it maximizes the plug-in posterior mean of the final node (the quantity
   ``mcmc_batch.recommend`` scores, averaged over the draws) with L-BFGS-B from the best 8
   grid points, and keeps the best of those and the grid point by the model's own mean.

Run from the repo root::

    python -m benchmarks.partial_kgfn.orc.pkgfn_rec --run OUT/pkgfn/q4/pending_seed0.json
    python -m benchmarks.partial_kgfn.orc.pkgfn_rec --seed 0 --root OUT --workers 8

Results go to ``OUT/pkgfn_rec/`` with the run's own file name.
"""

from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import resource
import sys
import time
from argparse import Namespace
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.batch import mcmc_batch as mb  # noqa: E402  (sets dtype and threads)
from benchmarks.partial_kgfn.orc import step3  # noqa: E402

CHECK_COSTS = list(range(560, 2241, 280))


def model_mean(models, prob, X: torch.Tensor) -> torch.Tensor:
    m = mb.propagate_mean(models, prob.dag, prob.active_input_indices, X, batch_ndim=1)
    return m[..., -1].mean(dim=-2)


def refine(models, prob, x0: torch.Tensor) -> torch.Tensor:
    from scipy.optimize import minimize

    lo, hi = prob.bounds[0].numpy(), prob.bounds[1].numpy()

    def f(x):
        xt = torch.tensor(x, dtype=torch.double).reshape(1, -1).requires_grad_(True)
        v = model_mean(models, prob, xt).sum()
        (g,) = torch.autograd.grad(v, xt)
        return -float(v), -g.reshape(-1).numpy().astype(np.float64)

    r = minimize(f, x0.numpy().astype(np.float64), jac=True, bounds=list(zip(lo, hi)),
                 method="L-BFGS-B", options={"maxiter": 200})
    return torch.tensor(r.x, dtype=torch.double).clamp(prob.bounds[0], prob.bounds[1])


def recommend_cont(models, prob, X_rec: torch.Tensor, starts: int = 8) -> dict:
    with torch.no_grad():
        m = model_mean(models, prob, X_rec)
    x_grid = X_rec[m.argmax()]
    cands = [x_grid]
    for i in m.topk(min(starts, m.numel())).indices:
        try:
            cands.append(refine(models, prob, X_rec[i]))
        except (RuntimeError, ValueError):  # keep the grid point if a start fails
            pass
    C = torch.stack(cands)
    with torch.no_grad():
        mc = model_mean(models, prob, C)
    x = C[mc.argmax()]
    return {"x_grid": x_grid, "x": x, "mean_grid": float(m.max()), "mean": float(mc.max())}


def evaluate_run(run_path: Path, out_root: Path, force: bool = False) -> str:
    run = json.loads(run_path.read_text())
    rel = run_path.relative_to(out_root / "pkgfn")
    dest = out_root / "pkgfn_rec" / rel
    if dest.exists() and not force:
        return f"skip {rel} (done)"
    s = run["settings"]
    args = Namespace(**s)
    args.dummies = s.get("dummies", 0)
    mb.OUT = out_root
    step3.install_problem(args)
    step3.install_node_variant(run["nodes"], s.get("n_mc", 64))
    prob = mb.problem()
    opt = mb.optimum(prob)
    seed, K = run["seed"], prob.n_nodes
    t0 = time.perf_counter()

    # 1. replay: the initial design and every chosen evaluation, in order
    X, Y, init_models, _ = mb.initial_fit(prob, seed, args)
    data = mb.NodeData(prob, X, Y)
    hist = run["history"]
    counts = [data.n()]
    last = [[0] * K]  # per state: the batch whose fit each node's model is
    cost = args.n_init * mb.FULL_COST
    for b, h in enumerate(hist[1:], start=1):
        lc = list(last[-1])
        for c in h["chosen"]:
            k = c["node"]
            u = torch.tensor(c["u"], dtype=torch.double)
            data.add(k, u, prob.evaluate(u.reshape(1, -1), idx=[k]))
            cost += mb.NODE_COSTS[k]
            lc[k] = b
        if cost != h["cost"] or data.n() != h["n_per_node"]:
            raise RuntimeError(f"{rel}: replay diverges at batch {b}")
        counts.append(data.n())
        last.append(lc)

    # 2-3. the models at each checkpoint, and their recommendations
    X_rec_grid = mb.draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    X_rec = torch.cat([X_rec_grid, X])
    costs = np.array([h["cost"] for h in hist])
    cache, rows = {}, []
    for c_target in CHECK_COSTS:
        b = int(np.nonzero(costs <= c_target)[0].max())
        tf = time.perf_counter()
        models = []
        for k in range(K):
            bk = last[b][k]
            if bk == 0:
                models.append(init_models[k])
                continue
            if (k, bk) not in cache:
                n = counts[bk][k]
                cache[(k, bk)] = mb.fit_saas_node(
                    data.tX[k][:n], data.tY[k][:n], warmup_steps=args.warmup, num_samples=args.samples,
                    thinning=args.thinning, seed=100000 * seed + 100 * bk + k)
            models.append(cache[(k, bk)])
        fit_s = time.perf_counter() - tf
        tr = time.perf_counter()
        r = recommend_cont(models, prob, X_rec)
        with torch.no_grad():
            reg = opt["f"] - float(mb.true_final(prob, r["x"].unsqueeze(0)))
            reg_grid = opt["f"] - float(mb.true_final(prob, r["x_grid"].unsqueeze(0)))
        rows.append({"cost_target": c_target, "batch": b, "cost": int(costs[b]), "wall": hist[b]["wall"],
                     "n_per_node": counts[b], "regret": reg, "regret_grid": reg_grid,
                     "regret_grid_in_run": hist[b]["regret_recommended"],
                     "mean": r["mean"], "mean_grid": r["mean_grid"], "x": r["x"].tolist(),
                     "fit_seconds": fit_s, "rec_seconds": time.perf_counter() - tr})
    res = {"family": "pkgfn", "method": run["method"], "q": run["q"], "nodes": run["nodes"],
           "tag": s.get("tag", ""), "dummies": args.dummies, "seed": seed, "f_star": opt["f"],
           "run_file": str(rel), "checkpoints": rows,
           "grid_match": sum(abs(r["regret_grid"] - r["regret_grid_in_run"]) < 1e-9 for r in rows),
           "total_seconds": time.perf_counter() - t0,
           "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
           "threads": torch.get_num_threads()}
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(json.dumps(res))
    tmp.replace(dest)
    return (f"wrote {dest.relative_to(out_root)}: regret {rows[-1]['regret']:.2e} (grid {rows[-1]['regret_grid']:.4f}), "
            f"grid matches the run at {res['grid_match']} of {len(rows)} checkpoints, {res['total_seconds']:.0f} s")


def _one(path: str, root: str, force: bool) -> str:
    torch.set_num_threads(1)
    try:
        return evaluate_run(Path(path), Path(root), force)
    except Exception as e:  # one bad run must not stop the others; the log says which
        return f"FAILED {path}: {type(e).__name__}: {e}"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", nargs="*", default=[], help="run files (under ROOT/pkgfn/)")
    p.add_argument("--root", help="the out folder of the runs (step3 or step3_hd8)")
    p.add_argument("--seed", type=int, help="every finished pKGFN run of this seed under ROOT")
    p.add_argument("--workers", type=int, default=int(os.environ.get("SLURM_CPUS_PER_TASK", 1)))
    p.add_argument("--force", action="store_true")
    a = p.parse_args()
    jobs = []
    for r in a.run:
        rp = Path(r).resolve()
        root = next(pp.parent for pp in rp.parents if pp.name == "pkgfn")
        jobs.append((str(rp), str(root)))
    if a.seed is not None:
        root = Path(a.root).resolve()
        jobs += [(str(f), str(root)) for f in sorted((root / "pkgfn").glob(f"q*/*_seed{a.seed}.json"))]
    # A fresh process per run: install_problem and install_node_variant patch mcmc_batch
    # module-wide, so two runs with different node variants must not share a process.
    ctx = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(max_workers=max(1, a.workers), mp_context=ctx, max_tasks_per_child=1) as ex:
        futs = [ex.submit(_one, j, r, a.force) for j, r in jobs]
        for f in as_completed(futs):
            print(f.result(), flush=True)


if __name__ == "__main__":
    main()
