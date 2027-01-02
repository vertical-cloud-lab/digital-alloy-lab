"""Step 3 of issue 343: q > 1 batches with SAAS node GPs, for EIFN and pKGFN.

Both acquisition families build a batch by sequential greedy selection (Wilson, Hutter
and Deisenroth 2018) and differ only in how the points already picked in the batch are
handled:

``pending``: Monte Carlo pending points (BoTorch's approach, Balandat et al. 2020,
    Appendix F.2). EIFN: ``NetworkQLogEI`` with ``X_pending`` through
    ``optimize_acqf(sequential=True)``, so the pending points are sampled jointly with
    each candidate. pKGFN, a knowledge-gradient method that needs fantasies anyway: the
    pending evaluations are fantasized jointly with the candidate in one fantasy batch,
    which is what ``qKnowledgeGradient`` does with ``X_pending``
    (``acquisition/knowledge_gradient.py:182-189``).
``fantasy``: fantasy models. The network is conditioned on fantasized outcomes at the
    points already picked, and the q = 1 acquisition is averaged over the fantasy
    networks. EIFN: ``fantasize_network`` + ``FantasyNetworkLogEI`` (each fantasy network
    gets its own incumbent). pKGFN: the pending evaluations get ``F_p`` fantasy models
    and the candidate's knowledge gradient is computed on each of them (nested
    fantasies).

The MCMC dimension of the SAAS node GPs is carried with option (a) of
``mcmc_network.py``: aligned draws, so every model has one configuration dimension
``C = M``. pKGFN uses mixture fantasies (``mixture_fantasy_condition``): each fantasy
is drawn from one configuration and every configuration is conditioned on it, so its
inner value is the maximum of the mixture posterior mean.

Benchmark: ``ManufacturingGPNetwork`` (the Manu problem of Buathong et al. 2024; node
costs 5, 10, 10, 45). Every method and seed starts from the same ``n_init`` Sobol full
evaluations and the same initial NUTS fit. Results go to ``results/mcmc_batch/`` as one
JSON file per (family, method, seed), written when the run ends. Run from the repo root::

    python -m benchmarks.partial_kgfn.batch.mcmc_batch run --seeds 0 1 2 --families eifn pkgfn
"""

from __future__ import annotations

import argparse
import json
import math
import os
import resource
import sys
import time
import warnings
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
warnings.filterwarnings("ignore")
torch.set_default_dtype(torch.double)
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "2")))

from botorch.optim import optimize_acqf  # noqa: E402
from botorch.utils.sampling import draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn.batch.manufacturing_problem import ManufacturingGPNetwork  # noqa: E402
from benchmarks.partial_kgfn.batch.mcmc_compare import saas_from_draws  # noqa: E402
from benchmarks.partial_kgfn.batch.mcmc_network import (  # noqa: E402
    FANTASY_NOISE,
    FantasyNetworkLogEI,
    FullyBayesianNetwork,
    NetworkQLogEI,
    draw_base_samples,
    fantasize_network,
    fit_saas_node,
    get_mcmc_samples,
    greedy_batch_local_starts,
    grid_value,
    mixture_fantasy_condition,
    network_qei_value,
    propagate_mean,
)
from benchmarks.partial_kgfn.utils import construct_obs_set  # noqa: E402

HERE = Path(__file__).resolve().parents[1]  # benchmarks/partial_kgfn, one up from batch/
OUT = HERE / "results" / "mcmc_batch"
NODE_COSTS = [5, 10, 10, 45]
FULL_COST = sum(NODE_COSTS)


def problem() -> ManufacturingGPNetwork:
    return ManufacturingGPNetwork(node_costs=NODE_COSTS, seed=0)


def true_final(prob: ManufacturingGPNetwork, X: torch.Tensor) -> torch.Tensor:
    with torch.no_grad():
        return prob.evaluate(X)[..., -1]


def optimum(prob: ManufacturingGPNetwork) -> dict:
    """Global maximum of the final node: a 2^15 Sobol scan, then L-BFGS-B polishing."""
    path = OUT / "optimum.json"
    if path.exists():
        return json.loads(path.read_text())
    from scipy.optimize import minimize

    X = draw_sobol_samples(bounds=prob.bounds, n=2 ** 15, q=1, seed=0).squeeze(-2)
    y = torch.cat([true_final(prob, X[i:i + 4096]) for i in range(0, X.shape[0], 4096)])
    best_x, best_y = X[y.argmax()], float(y.max())

    def f(x):
        xt = torch.tensor(x).unsqueeze(0).requires_grad_(True)
        y0 = prob.function0(xt[..., [0, 1]])
        y1 = prob.function1(y0)
        y2 = prob.function2(xt[..., [2, 3]])
        y3 = prob.function3(torch.cat([y1, y2], -1)).sum()
        (g,) = torch.autograd.grad(y3, xt)
        return -float(y3), -g[0].numpy()

    for i in y.topk(16).indices:
        try:
            r = minimize(f, X[i].numpy(), jac=True, bounds=[(-1, 1)] * 4, method="L-BFGS-B")
            yy = float(true_final(prob, torch.tensor(r.x).unsqueeze(0)))
            if yy > best_y:
                best_x, best_y = torch.tensor(r.x), yy
        except RuntimeError:  # the path model may not be differentiable; keep the scan
            pass
    res = {"x": best_x.tolist(), "f": best_y, "scan_max": float(y.max())}
    OUT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(res))
    return res


# ---------------------------------------------------------------------------
# Data, fits and recommendations
# ---------------------------------------------------------------------------


class NodeData:
    """Per-node training data, as in pKGFN (nodes can be evaluated on their own)."""

    def __init__(self, prob: ManufacturingGPNetwork, X: torch.Tensor, Y: torch.Tensor):
        self.prob = prob
        tX, tY = construct_obs_set(X, Y, prob.parent_nodes, prob.active_input_indices)
        self.tX, self.tY = list(tX), list(tY)

    def add(self, k: int, x: torch.Tensor, y: torch.Tensor) -> None:
        self.tX[k] = torch.cat([self.tX[k], x.reshape(1, -1)])
        self.tY[k] = torch.cat([self.tY[k], y.reshape(1, 1)])

    def n(self) -> list[int]:
        return [t.shape[0] for t in self.tX]


def fit_nodes(data: NodeData, nodes, models: list, args, seed: int, batch: int) -> float:
    t0 = time.perf_counter()
    for k in nodes:
        models[k] = fit_saas_node(data.tX[k], data.tY[k], warmup_steps=args.warmup,
                                  num_samples=args.samples, thinning=args.thinning,
                                  seed=100000 * seed + 100 * batch + k)
    return time.perf_counter() - t0


def initial_fit(prob, seed: int, args) -> tuple[torch.Tensor, torch.Tensor, list, float]:
    """Initial design and NUTS fit, shared by every method for this seed (cached)."""
    X = draw_sobol_samples(bounds=prob.bounds, n=args.n_init, q=1, seed=seed).squeeze(-2)
    Y = prob.evaluate(X)
    data = NodeData(prob, X, Y)
    path = OUT / "init" / f"seed{seed}.json"
    if path.exists():
        rec = json.loads(path.read_text())
        models = [saas_from_draws(data.tX[k], data.tY[k],
                                  {kk: torch.tensor(v) for kk, v in rec["draws"][k].items()})
                  for k in range(prob.n_nodes)]
        return X, Y, models, rec["fit_seconds"]
    models = [None] * prob.n_nodes
    dt = fit_nodes(data, range(prob.n_nodes), models, args, seed, batch=-1)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"fit_seconds": dt, "draws": [
        {kk: v.tolist() for kk, v in get_mcmc_samples(m).items()} for m in models]}))
    return X, Y, models, dt


def recommend(models, prob, X_rec: torch.Tensor) -> torch.Tensor:
    """Maximizer over ``X_rec`` of the mixture posterior mean of the final node."""
    with torch.no_grad():
        m = propagate_mean(models, prob.dag, prob.active_input_indices, X_rec, batch_ndim=1)
        return X_rec[m[..., -1].mean(dim=-2).argmax()]


# ---------------------------------------------------------------------------
# EIFN batches
# ---------------------------------------------------------------------------


def _opt(acq, prob, q, args, seed, sequential=False, options: dict | None = None):
    torch.manual_seed(seed)
    X, _ = optimize_acqf(acq, bounds=prob.bounds, q=q, num_restarts=args.restarts,
                         raw_samples=args.raw, sequential=sequential,
                         options={"maxiter": args.maxiter, **(options or {})})
    return X.detach()


def sample_around_best_options(args) -> dict:
    """``optimize_acqf`` options for ``--sample-around-best``: BoTorch's own search plus
    ``raw_samples`` perturbations of the best observed point(s) (by the network's posterior
    mean; the best 5%, at least one) with standard deviation ``--sab-sigma`` in units of the
    box width, at every greedy step including the first. It needs ``X_baseline`` on
    ``NetworkQLogEI`` (``mcmc_network.py``); without it BoTorch adds nothing, silently."""
    return {"sample_around_best": True, "sample_around_best_sigma": args.sab_sigma}


def fantasy_noise(args) -> float | None:
    """``--fantasy-noise``: the noise given to EIFN's fantasies (``None``: the fitted noise,
    as in the runs recorded before the fix; settings without the field get the fix)."""
    v = getattr(args, "fantasy_noise", FANTASY_NOISE)
    return None if v in (None, "fitted") else float(v)


def eifn_acq_for(net, models, prob, best_f: float, method: str, args, seed: int):
    """``acq_for(X_pending)`` for one EIFN batch: the q = 1 acquisition for the next point
    given the points picked so far (``None`` for the first point)."""
    dag, aii = prob.dag, prob.active_input_indices

    def acq_for(Xp):
        if Xp is None or method == "pending":
            acq = NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=seed)
            if Xp is not None:
                acq.set_X_pending(Xp)
            return acq
        fm, s = fantasize_network(models, dag, aii, Xp, num_fantasies=args.fantasies,
                                  seed=seed + 7 * Xp.shape[0], noise=fantasy_noise(args))
        inc = torch.maximum(torch.tensor(best_f), s[..., -1].max(dim=-1).values)
        return FantasyNetworkLogEI(fm, dag, aii, best_f=inc, n_mc=args.n_mc, seed=seed)

    return acq_for


def eifn_batch(models, prob, best_f: float, method: str, args, seed: int, diag: dict | None,
               X_obs: torch.Tensor | None = None, Y_obs: torch.Tensor | None = None):
    dag, aii = prob.dag, prob.active_input_indices
    net = FullyBayesianNetwork(models, dag, aii, mode="aligned")
    acq_for = eifn_acq_for(net, models, prob, best_f, method, args, seed)
    if getattr(args, "sample_around_best", False):
        # BoTorch's sequential greedy (as ``pending`` with default starts) with its
        # sample_around_best option at every step; X_baseline lets it find the observed points
        if method != "pending" or getattr(args, "local_starts", False) or X_obs is None:
            raise ValueError("--sample-around-best is for MC pending points, without --local-starts, "
                             "and needs the observed data")
        acq = NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=seed, X_baseline=X_obs)
        return _opt(acq, prob, args.q, args, seed, sequential=True,
                    options=sample_around_best_options(args))
    if getattr(args, "local_starts", False):
        # greedy_batch_local_starts: the first point from BoTorch's default search (unless
        # --local-first), every later one with raw samples near the best observed and the
        # picked points; the same raw samples for both methods at a step with the same picks
        if X_obs is None:
            raise ValueError("local starts need the observed data (X_obs, Y_obs)")
        X_best = X_obs[Y_obs[:, -1].topk(min(4, X_obs.shape[0])).indices]
        first = None if getattr(args, "local_first", False) else _opt(acq_for(None), prob, 1, args, seed)
        return greedy_batch_local_starts(
            acq_for, prob.bounds, args.q, X_best, first=first,
            local_first=getattr(args, "local_first", False), num_restarts=args.restarts,
            raw_samples=args.raw, seed=seed, maxiter=args.maxiter)
    if method == "pending":
        return _opt(acq_for(None), prob, args.q, args, seed, sequential=True)
    picked = []
    for i in range(args.q):
        acq = acq_for(torch.cat(picked) if picked else None)
        if diag is not None and i == 1:  # a diagnostic, timed apart from the method
            t0 = time.perf_counter()
            diag.update(eifn_equivalence(net, acq.node_models, acq.best_f, torch.cat(picked), prob,
                                         best_f, args, seed))
            diag["diag_seconds"] = time.perf_counter() - t0
        picked.append(_opt(acq, prob, 1, args, seed + i))
    return torch.cat(picked)


def eifn_equivalence(net, fm, inc, Xp, prob, best_f, args, seed) -> dict:
    """Empirical check of the tower property: qEI([x, x_p]) - EI on the fantasy
    networks at x should be the constant EI(x_p) (exact for noiseless fantasies)."""
    K = prob.n_nodes
    Xr = draw_sobol_samples(bounds=prob.bounds, n=128, q=1, seed=seed + 99)
    with torch.no_grad():
        z = draw_base_samples(512, 2, K, seed=seed + 5)
        joint = network_qei_value(net, torch.cat([Xr, Xp.expand(128, 1, -1)], dim=-2), best_f, z)
        zf = draw_base_samples(512, 1, K, seed=seed + 6).reshape(512, 1, 1, 1, 1, K)
        from benchmarks.partial_kgfn.batch.mcmc_network import propagate

        s = propagate(fm, prob.dag, prob.active_input_indices, Xr, zf, model_batch_ndim=2)
        fant = (s[..., 0, -1] - inc).clamp_min(0).mean(dim=(0, 2, 3))
        ei_p = network_qei_value(net, Xp.unsqueeze(0), best_f, draw_base_samples(4096, 1, K, seed=1))
    diff = joint - fant
    c = torch.corrcoef(torch.stack([joint, fant]))[0, 1]
    return {"equiv_corr": float(c), "equiv_diff_mean": float(diff.mean()),
            "equiv_diff_sd": float(diff.std()), "equiv_ei_pending": float(ei_p),
            "equiv_joint_sd": float(joint.std())}


def wilson_check(models, prob, best_f, X_greedy, args, seed) -> dict:
    """qEI of the greedy batch vs. a jointly optimized batch (same base samples)."""
    net = FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
    acq = NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=seed)
    t0 = time.perf_counter()
    X_joint = _opt(acq, prob, args.q, args, seed + 11, sequential=False)
    dt = time.perf_counter() - t0
    # a second joint run started from the greedy batch, so "joint" is at least a local
    # optimum of the full q-point problem near the greedy answer
    X_polish, _ = optimize_acqf(acq, bounds=prob.bounds, q=args.q, num_restarts=1,
                                batch_initial_conditions=X_greedy.unsqueeze(0),
                                options={"maxiter": args.maxiter})
    z = draw_base_samples(1024, args.q, prob.n_nodes, seed=seed + 3)
    z1 = draw_base_samples(1024, 1, prob.n_nodes, seed=seed + 3)
    with torch.no_grad():
        vg = float(network_qei_value(net, X_greedy.unsqueeze(0), best_f, z))
        vj = float(network_qei_value(net, X_joint.unsqueeze(0), best_f, z))
        vp = float(network_qei_value(net, X_polish.detach().unsqueeze(0), best_f, z))
        v1 = float(network_qei_value(net, X_greedy[:1].unsqueeze(0), best_f, z1))
    vbest = max(vj, vp)
    return {"qei_greedy": vg, "qei_joint_random_starts": vj, "qei_joint_from_greedy": vp,
            "qei_joint": vbest, "ei_first": v1, "joint_seconds": dt,
            "ratio": vg / vbest if vbest > 0 else None}


def run_eifn(seed: int, method: str, args, opt: dict) -> dict:
    prob = problem()
    X, Y, models, fit0 = initial_fit(prob, seed, args)
    X_rec_grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    data = NodeData(prob, X, Y)
    cost, wall = args.n_init * FULL_COST, fit0
    f_star = opt["f"]
    x_rec = recommend(models, prob, torch.cat([X_rec_grid, X]))
    hist = [{"batch": 0, "cost": cost, "wall": wall, "fit_seconds": fit0, "acq_seconds": 0.0,
             "regret_best_observed": f_star - float(Y[:, -1].max()),
             "regret_recommended": f_star - float(true_final(prob, x_rec.unsqueeze(0)))}]
    wilson, diags = [], []
    for b in range(1, args.batches + 1):
        best_f = float(Y[:, -1].max())
        diag = {} if (method == "fantasy" and b == 1 and not getattr(args, "local_starts", False)) else None
        t0 = time.perf_counter()
        Xb = eifn_batch(models, prob, best_f, method, args, seed=1000 * seed + b, diag=diag,
                        X_obs=X, Y_obs=Y)
        acq_s = time.perf_counter() - t0 - (diag or {}).get("diag_seconds", 0.0)
        if diag:
            diags.append(diag)
        if method == "pending" and args.wilson:
            wilson.append(wilson_check(models, prob, best_f, Xb, args, seed=1000 * seed + b))
        Yb = prob.evaluate(Xb)
        X, Y = torch.cat([X, Xb]), torch.cat([Y, Yb])
        data = NodeData(prob, X, Y)
        cost += args.q * FULL_COST
        fit_s = fit_nodes(data, range(prob.n_nodes), models, args, seed, batch=b)
        wall += acq_s + fit_s
        x_rec = recommend(models, prob, torch.cat([X_rec_grid, X]))
        hist.append({"batch": b, "cost": cost, "wall": wall, "fit_seconds": fit_s,
                     "acq_seconds": acq_s, "X": Xb.tolist(), "y_final": Yb[:, -1].tolist(),
                     "regret_best_observed": f_star - float(Y[:, -1].max()),
                     "regret_recommended": f_star - float(true_final(prob, x_rec.unsqueeze(0)))})
        print(f"  eifn/{method} seed {seed} batch {b}: regret {hist[-1]['regret_best_observed']:.4f} "
              f"(rec {hist[-1]['regret_recommended']:.4f}), acq {acq_s:.1f} s, fit {fit_s:.1f} s",
              flush=True)
    return {"history": hist, "wilson": wilson, "equivalence": diags}


# ---------------------------------------------------------------------------
# pKGFN batches
# ---------------------------------------------------------------------------


def node_candidates(prob, data: NodeData, n_c: int, seed: int) -> dict[int, torch.Tensor]:
    """Candidate inputs per node. Root nodes: Sobol points in their active inputs.
    Downstream nodes: observed parent outputs not yet evaluated there (pKGFN can only
    evaluate a node at parent values it has seen)."""
    g = torch.Generator().manual_seed(seed)
    c = {0: draw_sobol_samples(bounds=prob.bounds[:, [0, 1]], n=n_c, q=1, seed=seed).squeeze(-2),
         2: draw_sobol_samples(bounds=prob.bounds[:, [2, 3]], n=n_c, q=1, seed=seed + 1).squeeze(-2)}
    y0, used1 = data.tY[0][:, 0], data.tX[1][:, 0]
    new1 = y0[~(y0.unsqueeze(-1) - used1).abs().lt(1e-12).any(-1)]
    c[1] = new1[torch.randperm(new1.shape[0], generator=g)[:n_c]].unsqueeze(-1)
    pairs = torch.cartesian_prod(data.tY[1][:, 0], data.tY[2][:, 0])
    used3 = data.tX[3]
    new3 = pairs[~(pairs.unsqueeze(1) - used3.unsqueeze(0)).abs().lt(1e-12).all(-1).any(-1)]
    c[3] = new3[torch.randperm(new3.shape[0], generator=g)[:n_c]]
    return c


def fantasy_normals(n: int, q: int, n_nodes: int, seed: int) -> dict[int, torch.Tensor]:
    """``n x q`` standard normals per node, all from ONE scrambled Sobol sequence.

    Separately seeded Sobol sequences are strongly correlated in their first
    coordinates (correlation -0.65 to -0.84 between two seeds, at 8 or 64 points), so
    drawing each node's fantasies from its own sequence and pairing them by index would
    correlate the fantasies of different nodes. ``draw_base_samples`` draws one
    ``q * n_nodes``-dimensional sequence instead.
    """
    zz = draw_base_samples(n, q, n_nodes, seed=seed)[:, 0]  # n x q x K
    return {k: zz[..., k] for k in range(n_nodes)}


def _by_node(pending):
    out: dict[int, torch.Tensor] = {}
    for k, u in pending:
        out[k] = torch.cat([out[k], u.reshape(1, -1)]) if k in out else u.reshape(1, -1)
    return out


def kg_values(models, prob, pending, k, cands, X_grid, z, zp, cf, cfp, method, chunk):
    """Knowledge gradient (value minus baseline) of evaluating node ``k`` at each
    candidate, given the pending evaluations of this batch: ``group_kg_values`` for a
    group of one node, Manu's case."""
    return group_kg_values(models, prob.dag, prob.active_input_indices, pending, [k], {k: cands},
                           X_grid, z, zp, cf, cfp, method, chunk)


def group_kg_values(models, dag, aii, pending, nodes, cand_inputs, X_grid, z, zp, cf, cfp, method,
                    chunk, objective=None):
    """Knowledge gradient (value minus baseline) of one evaluation of a group of nodes at
    each of ``B`` candidates, given the pending evaluations of this batch.

    An evaluation group is one experiment that observes several nodes at once (the LPBF
    network's CALPHAD run gives phase fraction and solidification range; one single track
    gives melt-pool width and depth; ``pkgfn_lpbf.py``). ``cand_inputs[k]`` (``B x d_k``) is
    the GP input of node ``k`` of the group for each candidate. Every node of the group is
    conditioned on its own fantasy, with the same configuration ``cf[f]`` for fantasy ``f``
    at every node (one draw of the network's hyperparameters) and its own normals ``z[k]``
    (one Sobol sequence across nodes, ``fantasy_normals``), so fantasy ``f`` is a joint draw
    of the group's outputs. ``pending`` is a list of ``(node, input)`` pairs, one per node
    of each pending evaluation. ``objective(m, X_grid)`` is the inner maximum's objective
    (``grid_value``; ``None``: the final node). For a group of one node this is Manu's
    knowledge gradient, operation for operation.
    """
    by_node = _by_node(pending)
    B = cand_inputs[nodes[0]].shape[0]
    with torch.no_grad():
        if method == "pending":
            base = list(models)
            for j, Pj in by_node.items():
                base[j] = mixture_fantasy_condition(models[j], Pj, z[j][:, :Pj.shape[0]], cf)
            nd = 2 if by_node else 1
            baseline = grid_value(base, dag, aii, X_grid, batch_ndim=nd, objective=objective).mean()
            vals = []
            for i in range(0, B, chunk):
                mods = list(base)
                for k in nodes:
                    cc = cand_inputs[k][i:i + chunk]
                    pk = by_node.get(k)
                    Pk = cc.unsqueeze(-2) if pk is None else torch.cat(
                        [pk.expand(cc.shape[0], *pk.shape), cc.unsqueeze(-2)], dim=-2)
                    mods[k] = mixture_fantasy_condition(models[k], Pk, z[k][:, :Pk.shape[-2]], cf)
                vals.append(grid_value(mods, dag, aii, X_grid, batch_ndim=3, objective=objective).mean(-1))
            return torch.cat(vals) - baseline
        # fantasy models for the pending evaluations, then the candidate's KG on each
        pm = list(models)
        for j, Pj in by_node.items():
            pm[j] = mixture_fantasy_condition(models[j], Pj, zp[j][:, :Pj.shape[0]], cfp)
        nd = 2 if by_node else 1
        baseline = grid_value(pm, dag, aii, X_grid, batch_ndim=nd, objective=objective).mean()
        vals = []
        for i in range(0, B, chunk):
            mods = list(pm)
            for k in nodes:
                cc = cand_inputs[k][i:i + chunk]
                extra = 1 if (by_node and k not in by_node) else 0
                mods[k] = mixture_fantasy_condition(pm[k], cc.unsqueeze(-2), z[k][:, :1], cf,
                                                    extra_dims=extra)
            v = grid_value(mods, dag, aii, X_grid, batch_ndim=nd + 2, objective=objective)
            vals.append(v.flatten(1).mean(-1))
        return torch.cat(vals) - baseline


def pkgfn_batch(models, prob, data: NodeData, method: str, args, seed: int):
    K = prob.n_nodes
    C = args.samples // args.thinning
    cands = node_candidates(prob, data, args.n_cand, seed)
    X_grid = draw_sobol_samples(bounds=prob.bounds, n=args.grid, q=1, seed=seed + 17).squeeze(-2)
    F, Fp = args.fantasies, args.pending_fantasies
    z = fantasy_normals(F, args.q, K, seed=seed + 31)
    zp = fantasy_normals(Fp, args.q, K, seed=seed + 37)
    cf, cfp = torch.arange(F) % C, torch.arange(Fp) % C
    pending, chosen = [], []
    for i in range(args.q):
        best = (-float("inf"), None, None)
        for k in range(K):
            ck = cands[k]
            used = [u for kk, u in pending if kk == k]
            if used:
                keep = ~torch.stack([(ck - u).abs().lt(1e-12).all(-1) for u in used]).any(0)
                ck = ck[keep]
            if ck.shape[0] == 0:
                continue
            v = kg_values(models, prob, pending, k, ck, X_grid, z, zp, cf, cfp, method,
                          args.chunk) / NODE_COSTS[k]
            j = int(v.argmax())
            if float(v[j]) > best[0]:
                best = (float(v[j]), k, ck[j])
        if best[1] is None:
            break
        pending.append((best[1], best[2]))
        chosen.append({"node": best[1], "u": best[2].tolist(), "kg_per_cost": best[0]})
    return pending, chosen


def run_pkgfn(seed: int, method: str, args, opt: dict) -> dict:
    prob = problem()
    X, Y, models, fit0 = initial_fit(prob, seed, args)
    X_rec_grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    X_rec = torch.cat([X_rec_grid, X])
    data = NodeData(prob, X, Y)
    cost, wall = args.n_init * FULL_COST, fit0
    f_star = opt["f"]
    x_rec = recommend(models, prob, X_rec)
    hist = [{"batch": 0, "cost": cost, "wall": wall, "fit_seconds": fit0, "acq_seconds": 0.0,
             "regret_recommended": f_star - float(true_final(prob, x_rec.unsqueeze(0)))}]
    for b in range(1, args.batches + 1):
        if cost >= args.budget:
            break
        t0 = time.perf_counter()
        pending, chosen = pkgfn_batch(models, prob, data, method, args, seed=1000 * seed + b)
        acq_s = time.perf_counter() - t0
        changed = sorted({k for k, _ in pending})
        for k, u in pending:
            y = prob.evaluate(u.reshape(1, -1), idx=[k])
            data.add(k, u, y)
            cost += NODE_COSTS[k]
        fit_s = fit_nodes(data, changed, models, args, seed, batch=b)
        wall += acq_s + fit_s
        x_rec = recommend(models, prob, X_rec)
        hist.append({"batch": b, "cost": cost, "wall": wall, "fit_seconds": fit_s,
                     "acq_seconds": acq_s, "chosen": chosen, "n_per_node": data.n(),
                     "regret_recommended": f_star - float(true_final(prob, x_rec.unsqueeze(0)))})
        print(f"  pkgfn/{method} seed {seed} batch {b}: nodes {[c['node'] for c in chosen]} "
              f"cost {cost}, regret (rec) {hist[-1]['regret_recommended']:.4f}, acq {acq_s:.1f} s, "
              f"fit {fit_s:.1f} s", flush=True)
    return {"history": hist}


def stage_kg_check(args: argparse.Namespace) -> None:
    """Joint fantasies (MC pending) vs. nested fantasy models for the knowledge gradient.

    On each seed's initial fit, pick the best node-0 evaluation, make it pending, and
    compute the KG of every node-0 and node-2 candidate both ways, with the run's
    fantasy counts and with 8x (4x for the pending evaluation) as many.
    By the tower property the two agree in expectation; this measures how closely, and
    what each costs.
    """
    prob = problem()
    out = Path(os.environ.get("KG_CHECK_OUT", OUT / "kg_check.jsonl"))
    for seed in args.seeds:
        X, Y, models, _ = initial_fit(prob, seed, args)
        data = NodeData(prob, X, Y)
        cands = node_candidates(prob, data, args.n_cand, seed=7 + seed)
        X_grid = draw_sobol_samples(bounds=prob.bounds, n=args.grid, q=1, seed=seed + 17).squeeze(-2)
        C = int(models[0].batch_shape[0])
        rec = {"seed": seed}
        for F, Fp, chunk in [(args.fantasies, args.pending_fantasies, args.chunk),
                             (8 * args.fantasies, 4 * args.pending_fantasies, max(1, args.chunk // 8))]:
            z = fantasy_normals(F, 2, prob.n_nodes, seed=seed + 31)
            zp = fantasy_normals(Fp, 2, prob.n_nodes, seed=seed + 37)
            cf, cfp = torch.arange(F) % C, torch.arange(Fp) % C
            kg0 = kg_values(models, prob, [], 0, cands[0], X_grid, z, zp, cf, cfp, "pending", chunk)
            pending = [(0, cands[0][int(kg0.argmax())])]
            res = {}
            for k in (0, 2):
                ck = cands[k] if k else cands[0][torch.arange(cands[0].shape[0]) != int(kg0.argmax())]
                for method in ("pending", "fantasy"):
                    t0 = time.perf_counter()
                    v = kg_values(models, prob, pending, k, ck, X_grid, z, zp, cf, cfp, method, chunk)
                    res[f"{method}_node{k}"] = {"kg": v.tolist(), "seconds": time.perf_counter() - t0}
            a = torch.tensor(res["pending_node0"]["kg"] + res["pending_node2"]["kg"])
            b = torch.tensor(res["fantasy_node0"]["kg"] + res["fantasy_node2"]["kg"])
            rec[f"F{F}_Fp{Fp}"] = res | {
                "corr": float(torch.corrcoef(torch.stack([a, b]))[0, 1]),
                "mean_abs_diff_over_mean_abs": float((a - b).abs().mean() / a.abs().mean().clamp_min(1e-12)),
                "same_argmax": bool(a.argmax() == b.argmax()),
            }
            print(f"seed {seed} F={F} Fp={Fp}: corr {rec[f'F{F}_Fp{Fp}']['corr']:.3f}, "
                  f"|diff|/|kg| {rec[f'F{F}_Fp{Fp}']['mean_abs_diff_over_mean_abs']:.3f}, "
                  f"same argmax {rec[f'F{F}_Fp{Fp}']['same_argmax']}, seconds pending "
                  f"{res['pending_node0']['seconds'] + res['pending_node2']['seconds']:.1f} vs fantasy "
                  f"{res['fantasy_node0']['seconds'] + res['fantasy_node2']['seconds']:.1f}", flush=True)
        with out.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")


def stage_tower_check(args: argparse.Namespace) -> None:
    """The tower property next to a pending point, with and without the fixed conditioning.

    On each seed's initial fit, ``x_p`` is the first point of the runs' first batch (qLogEI
    maximized as in ``eifn_batch``). For ``x`` at distances 0 to 0.4 from ``x_p`` (5 random
    directions each) and 40 Sobol points, it compares ``qEI([x, x_p])`` (8192 QMC samples)
    minus the fantasy networks' EI at ``x`` (256 fantasies x 256 samples, incumbent
    ``max(best_f, fantasized output)``) with ``EI(x_p)``. They are equal at every ``x`` if
    the fantasy networks pass through their fantasies; conditioning with the fitted noise
    (the runs before the fix) leaves a spurious improvement next to ``x_p``.
    """
    from benchmarks.partial_kgfn.batch.mcmc_network import propagate

    prob = problem()
    K, dag, aii = prob.n_nodes, prob.dag, prob.active_input_indices
    out = Path(os.environ.get("TOWER_CHECK_OUT", OUT / "tower_check.jsonl"))
    for seed in args.seeds:
        X, Y, models, _ = initial_fit(prob, seed, args)
        best_f = float(Y[:, -1].max())
        net = FullyBayesianNetwork(models, dag, aii, mode="aligned")
        xp = _opt(NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=1000 * seed + 1), prob, 1, args,
                  1000 * seed + 1)
        g = torch.Generator().manual_seed(seed)
        dirs = torch.randn(40, 4, generator=g)
        dirs = dirs / dirs.norm(dim=-1, keepdim=True)
        dist = torch.tensor([0.0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.4]).repeat_interleave(5)
        Xr = draw_sobol_samples(bounds=prob.bounds, n=40, q=1, seed=seed + 99).squeeze(-2)
        Xall = torch.cat([(xp + dist.unsqueeze(-1) * dirs).clamp(-1, 1), Xr])
        dall = (Xall - xp).norm(dim=-1)
        rec = {"seed": seed, "x_pending": xp.tolist(), "best_f": best_f, "distance": dall.tolist()}
        t0 = time.perf_counter()
        with torch.no_grad():
            zj = draw_base_samples(8192, 2, K, seed=5)
            rec["joint_qei"] = torch.cat([
                network_qei_value(net, torch.cat([c.unsqueeze(-2), xp.expand(c.shape[0], 1, 4)], -2), best_f, zj)
                for c in Xall.split(10)]).tolist()
            rec["ei_pending"] = float(network_qei_value(net, xp.unsqueeze(0), best_f,
                                                        draw_base_samples(8192, 1, K, seed=1)))
            zf = draw_base_samples(256, 1, K, seed=6).reshape(256, 1, 1, 1, 1, K)
            for name, noise in (("fantasy_ei_fitted_noise", None), ("fantasy_ei_noiseless", FANTASY_NOISE)):
                fm, s = fantasize_network(models, dag, aii, xp, num_fantasies=256, seed=3, noise=noise)
                inc = torch.maximum(torch.tensor(best_f), s[..., -1].max(dim=-1).values)
                rec[name] = torch.cat([
                    (propagate(fm, dag, aii, c.unsqueeze(-2), zf, model_batch_ndim=2)[..., 0, -1] - inc)
                    .clamp_min(0).mean(dim=(0, 2, 3)) for c in Xall.split(4)]).tolist()
        rec["seconds"] = time.perf_counter() - t0
        J, e = torch.tensor(rec["joint_qei"]), rec["ei_pending"]
        for name in ("fitted_noise", "noiseless"):
            gap = (J - torch.tensor(rec[f"fantasy_ei_{name}"]) - e) / e
            print(f"seed {seed} {name}: (joint - fantasy - EI(x_p)) / EI(x_p) at x_p {gap[dall < 1e-9].mean():+.4f}, "
                  f"within 0.02 {gap[dall <= 0.02].mean():+.4f}, Sobol x {gap[40:].mean():+.4f}", flush=True)
        with out.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")


def stage_fantasy_timing(args: argparse.Namespace) -> None:
    """Seconds for one EIFN batch with local starts, same state and machine: MC pending
    points, and fantasy models conditioned with the fitted noise (before the fix) and
    without noise (after), at q = 2 and 4 on each seed's initial fit. The rerun of the
    fixed fantasy method ran on a GitHub runner and the other methods on ORC, so their
    recorded times are on different machines; this measures what the fix itself costs."""
    import copy

    prob = problem()
    out = Path(os.environ.get("FANTASY_TIMING_OUT", OUT / "fantasy_timing.jsonl"))
    for seed in args.seeds:
        X, Y, models, _ = initial_fit(prob, seed, args)
        best_f = float(Y[:, -1].max())
        rec = {"seed": seed, "threads": torch.get_num_threads()}
        for q in (2, 4):
            a = copy.copy(args)
            a.q, a.local_starts, a.local_first = q, True, False
            for name, method, noise in (("warmup", "pending", None), ("pending", "pending", None),
                                        ("fantasy_fitted_noise", "fantasy", "fitted"),
                                        ("fantasy_noiseless", "fantasy", str(FANTASY_NOISE))):
                if name == "warmup" and q > 2:
                    continue
                a.fantasy_noise = noise or str(FANTASY_NOISE)
                t0 = time.perf_counter()
                eifn_batch(models, prob, best_f, method, a, seed=1000 * seed + 1, diag=None, X_obs=X, Y_obs=Y)
                rec[f"q{q}_{name}"] = time.perf_counter() - t0
        print(json.dumps(rec), flush=True)
        with out.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")


def refine_recommendation(models, prob, X_rec: torch.Tensor, n_starts: int = 5) -> torch.Tensor:
    """Maximize the configuration-averaged plug-in mean of the final node with L-BFGS-B,
    from the ``n_starts`` best points of ``X_rec``."""
    from scipy.optimize import minimize

    dag, aii = prob.dag, prob.active_input_indices
    with torch.no_grad():
        m = propagate_mean(models, dag, aii, X_rec, batch_ndim=1)[..., -1].mean(dim=-2)
    best_x, best_v = X_rec[m.argmax()], float(m.max())

    def f(x):
        xt = torch.tensor(x).reshape(1, -1).requires_grad_(True)
        v = propagate_mean(models, dag, aii, xt, batch_ndim=1)[..., -1].mean()
        (g,) = torch.autograd.grad(v, xt)
        return -float(v), -g[0].numpy()

    lo, hi = prob.bounds[0].tolist(), prob.bounds[1].tolist()
    for i in m.topk(n_starts).indices:
        r = minimize(f, X_rec[i].numpy(), jac=True, bounds=list(zip(lo, hi)), method="L-BFGS-B")
        if -r.fun > best_v:
            best_x, best_v = torch.tensor(r.x), -float(r.fun)
    return best_x


def stage_pkgfn_final(args: argparse.Namespace) -> None:
    """Score each pKGFN run's final recommendation without the 1024-point grid.

    The run's recommendation is the best of 1024 Sobol points (and the initial design)
    under the model, so its regret cannot go below the best such point's (0.060) and moves
    in steps. This rebuilds each run's final node models from its recorded evaluations,
    with the NUTS seeds the run used (so the same draws), checks that the grid
    recommendation reproduces the recorded regret, and refines the recommendation with
    L-BFGS-B on the configuration-averaged plug-in mean.
    """
    prob = problem()
    f_star = optimum(prob)["f"]
    X_rec_grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    out = OUT / "pkgfn_final.jsonl"
    for seed in args.seeds:
        X, Y, models0, _ = initial_fit(prob, seed, args)
        X_rec = torch.cat([X_rec_grid, X])
        for method in args.methods:
            r = json.loads((OUT / "pkgfn" / f"{method}_seed{seed}.json").read_text())
            data, last = NodeData(prob, X, Y), {}
            for h in r["history"][1:]:
                for c in h["chosen"]:
                    k, u = c["node"], torch.tensor(c["u"])
                    data.add(k, u, prob.evaluate(u.reshape(1, -1), idx=[k]))
                    last[k] = h["batch"]
            t0 = time.perf_counter()
            models = list(models0)
            for k, b in last.items():
                models[k] = fit_saas_node(data.tX[k], data.tY[k], warmup_steps=args.warmup,
                                          num_samples=args.samples, thinning=args.thinning,
                                          seed=100000 * seed + 100 * b + k)
            fit_s = time.perf_counter() - t0
            x_grid = recommend(models, prob, X_rec)
            reg_grid = f_star - float(true_final(prob, x_grid.unsqueeze(0)))
            x_ref = refine_recommendation(models, prob, X_rec)
            reg_ref = f_star - float(true_final(prob, x_ref.unsqueeze(0)))
            rec = {"seed": seed, "method": method, "batches": len(r["history"]) - 1,
                   "cost": r["history"][-1]["cost"], "recorded_regret": r["history"][-1]["regret_recommended"],
                   "grid_regret": reg_grid, "refined_regret": reg_ref, "x_refined": x_ref.tolist(),
                   "fit_seconds": fit_s}
            with out.open("a") as fh:
                fh.write(json.dumps(rec) + "\n")
            print(f"pkgfn/{method} seed {seed}: recorded {rec['recorded_regret']:.4f}, rebuilt grid "
                  f"{reg_grid:.4f}, refined {reg_ref:.4f} ({fit_s:.0f} s of NUTS)", flush=True)


def stage_sobol_check(args: argparse.Namespace) -> None:
    """Index-paired draws from separately seeded scrambled Sobol sequences are correlated.

    Measures |corr| between the first coordinates of two sequences with random seeds,
    and between two default ``SobolQMCNormalSampler``s (what one sampler per node in
    ``GaussianProcessNetwork.fantasize`` gives), against one sequence's coordinates.
    """
    import numpy as np
    from botorch.models import SingleTaskGP
    from botorch.sampling.normal import SobolQMCNormalSampler
    from botorch.utils.sampling import draw_sobol_normal_samples

    g = np.random.default_rng(0)
    rec = {}
    for n in (8, 64, 256):
        sep, one = [], []
        for _ in range(200):
            s1, s2 = (int(v) for v in g.integers(0, 1_000_000, 2))
            a = draw_sobol_normal_samples(d=1, n=n, seed=s1)[:, 0]
            b = draw_sobol_normal_samples(d=1, n=n, seed=s2)[:, 0]
            sep.append(abs(float(torch.corrcoef(torch.stack([a, b]))[0, 1])))
            zz = draw_sobol_normal_samples(d=2, n=n, seed=s1)
            one.append(abs(float(torch.corrcoef(zz.T)[0, 1])))
        rec[f"n{n}"] = {"separate_seeds_median": float(np.median(sep)), "separate_seeds_p90": float(np.quantile(sep, 0.9)),
                        "one_sequence_median": float(np.median(one)), "one_sequence_p90": float(np.quantile(one, 0.9)),
                        "iid_scale": 1 / math.sqrt(n)}
    torch.manual_seed(0)
    X = torch.rand(6, 1)
    post = SingleTaskGP(X, torch.sin(6 * X)).posterior(torch.rand(1, 1))
    cs = []
    with torch.no_grad():
        for _ in range(100):
            a = SobolQMCNormalSampler(torch.Size([64]))(post).flatten()
            b = SobolQMCNormalSampler(torch.Size([64]))(post).flatten()
            cs.append(abs(float(torch.corrcoef(torch.stack([a, b]))[0, 1])))
    rec["two_default_samplers_n64"] = {"median": float(np.median(cs)), "p90": float(np.quantile(cs, 0.9))}
    (OUT / "sobol_pairing.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec, indent=1))


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def stage_run(args: argparse.Namespace) -> None:
    prob = problem()
    opt = optimum(prob)
    print(f"optimum f* = {opt['f']:.5f} at {[round(v, 4) for v in opt['x']]}", flush=True)
    for seed in args.seeds:
        for fam in args.families:
            for method in args.methods:
                # RUN_OUT redirects the per-seed results (not the cached initial fits),
                # e.g. to rerun one method after a fix without touching the recorded runs
                path = Path(os.environ.get("RUN_OUT", OUT)) / fam / f"{method}_seed{seed}.json"
                if path.exists() and not args.force:
                    print(f"skip {fam}/{path.name} (exists)")
                    continue
                t0 = time.perf_counter()
                run = run_eifn if fam == "eifn" else run_pkgfn
                res = run(seed, method, args, opt)
                res.update({"family": fam, "method": method, "seed": seed, "f_star": opt["f"],
                            "settings": dict(vars(args)), "total_seconds": time.perf_counter() - t0,
                            "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024})
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(res))
                print(f"wrote {fam}/{path.name} in {res['total_seconds']:.0f} s "
                      f"(peak RSS {res['peak_rss_mb']:.0f} MB)", flush=True)


def main() -> None:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--seeds", type=int, nargs="+", default=list(range(12)))
    common.add_argument("--families", nargs="+", default=["eifn", "pkgfn"])
    common.add_argument("--methods", nargs="+", default=["pending", "fantasy"])
    common.add_argument("--n-init", type=int, default=8)
    common.add_argument("--q", type=int, default=3)
    common.add_argument("--batches", type=int, default=4)
    common.add_argument("--budget", type=float, default=1400.0, help="pKGFN stops at this cost")
    common.add_argument("--warmup", type=int, default=128)
    common.add_argument("--samples", type=int, default=64)
    common.add_argument("--thinning", type=int, default=8)
    common.add_argument("--n-mc", type=int, default=64)
    common.add_argument("--fantasies", type=int, default=8)
    common.add_argument("--pending-fantasies", type=int, default=4)
    common.add_argument("--restarts", type=int, default=4)
    common.add_argument("--raw", type=int, default=128)
    common.add_argument("--maxiter", type=int, default=100)
    common.add_argument("--n-cand", type=int, default=16)
    common.add_argument("--grid", type=int, default=64)
    common.add_argument("--chunk", type=int, default=8)
    common.add_argument("--wilson", action=argparse.BooleanOptionalAction, default=True)
    common.add_argument("--local-starts", action="store_true",
                        help="EIFN: raw samples near the 4 best observed and the picked points for "
                             "every greedy step after the first (greedy_batch_local_starts)")
    common.add_argument("--local-first", action="store_true",
                        help="with --local-starts: search each batch's first point locally too")
    common.add_argument("--sample-around-best", action="store_true",
                        help="EIFN, MC pending points: BoTorch's sequential greedy with its "
                             "sample_around_best option at every step (instead of --local-starts)")
    common.add_argument("--sab-sigma", type=float, default=1e-3,
                        help="with --sample-around-best: sd of the perturbations, in units of the "
                             "box width (BoTorch's default 1e-3; local starts use 0.025)")
    common.add_argument("--fantasy-noise", default=str(FANTASY_NOISE),
                        help="EIFN fantasy models: noise variance of the fantasies in standardized "
                             "units, or 'fitted' for the fitted noise (the runs before the fix)")
    common.add_argument("--force", action="store_true")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="stage", required=True)
    sub.add_parser("run", parents=[common], help="the batch benchmark")
    sub.add_parser("kg-check", parents=[common], help="pKGFN: joint vs. nested fantasies")
    sub.add_parser("sobol-check", help="correlation of index-paired Sobol draws across seeds")
    sub.add_parser("pkgfn-final", parents=[common], help="pKGFN: refined final recommendations")
    sub.add_parser("tower-check", parents=[common], help="EIFN: the tower property next to a pending point")
    sub.add_parser("fantasy-timing", parents=[common], help="EIFN: batch time, fantasy models before and after the fix")
    args = p.parse_args()
    {"run": stage_run, "kg-check": stage_kg_check, "sobol-check": stage_sobol_check,
     "pkgfn-final": stage_pkgfn_final, "tower-check": stage_tower_check,
     "fantasy-timing": stage_fantasy_timing}[args.stage](args)


if __name__ == "__main__":
    main()
