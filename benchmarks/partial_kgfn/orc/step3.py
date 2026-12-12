"""Step 3 of issue 343 at full scale on ORC: q-batches for EIFN and pKGFN with SAAS nodes.

One call runs one (family, method, q, seed, nodes) combination of the batch benchmark in
``../mcmc_batch.py`` and writes one JSON file. The Slurm array task for a seed
(``step3.sbatch``) starts one call per combination, each on its own core.

What it adds to ``mcmc_batch.py``:

- an output folder of its own (``--out``), so ORC results never touch the hosted run's
  ``results/mcmc_batch/``;
- a common budget for every q: EIFN takes ``--evals`` full evaluations after the initial
  design, in ``ceil(evals / q)`` batches; pKGFN runs until its cumulative cost reaches
  ``--budget`` (the same total cost as EIFN by default);
- ``q = 1``, the sequential reference, where MC pending points and fantasy models are the
  same method (it is run once, as ``pending``);
- ``--nodes``, how the node GPs carry their hyperparameters, for the SAASBO extension:
  ``saas`` (option (a) of ``mcmc_network.py``: aligned NUTS draws, the default),
  ``point`` (option (d): the element-wise median of the same NUTS draws, one GP per
  node), ``map`` (no NUTS: a MAP fit of the same Matern-5/2 ARD kernel, packed as a
  one-draw SAAS model so the rest of the code is unchanged), and, for EIFN only,
  ``per_sample`` and ``moment`` (options (b) and (c) in the acquisition, on the same
  NUTS fits as ``saas``);
- controls for EIFN: ``--tau-max`` (the qLogEI temperature of MC pending points) and
  ``--local-starts`` (starting points near the best observed and pending points).

Run from the repo root::

    python -m benchmarks.partial_kgfn.orc.step3 run --out OUT --family eifn --method pending --q 4 --seed 0
    python -m benchmarks.partial_kgfn.orc.step3 init --out OUT --seeds 12 13
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import os
import resource
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn import mcmc_batch as mb  # noqa: E402  (sets dtype and threads)
from benchmarks.partial_kgfn.mcmc_compare import saas_from_draws  # noqa: E402
from benchmarks.partial_kgfn.mcmc_network import get_mcmc_samples, point_estimate_model  # noqa: E402

FULL_COST = mb.FULL_COST


# ---------------------------------------------------------------------------
# Node models for the SAASBO extension
# ---------------------------------------------------------------------------


def fit_map_node(train_X: torch.Tensor, train_Y: torch.Tensor, seed: int | None = None):
    """MAP GP with the SAAS model's kernel (Matern-5/2 ARD, scaled, constant mean),
    as a one-draw ``SaasFullyBayesianSingleTaskGP`` with the same transforms."""
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from botorch.models.transforms.input import Normalize
    from botorch.models.transforms.outcome import Standardize
    from gpytorch.kernels import MaternKernel, ScaleKernel
    from gpytorch.likelihoods import GaussianLikelihood
    from gpytorch.mlls import ExactMarginalLogLikelihood
    from gpytorch.priors import GammaPrior

    if seed is not None:
        torch.manual_seed(seed)
    d = train_X.shape[-1]
    # BoTorch's priors before 0.12 (the ones the original p-KGFN code was written with)
    covar = ScaleKernel(MaternKernel(nu=2.5, ard_num_dims=d, lengthscale_prior=GammaPrior(3.0, 6.0)),
                        outputscale_prior=GammaPrior(2.0, 0.15))
    lik = GaussianLikelihood(noise_prior=GammaPrior(1.1, 0.05))
    gp = SingleTaskGP(train_X, train_Y, covar_module=covar, likelihood=lik,
                      input_transform=Normalize(d=d), outcome_transform=Standardize(m=1))
    fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
    draws = {
        "mean": gp.mean_module.constant.detach().reshape(1),
        "lengthscale": covar.base_kernel.lengthscale.detach().reshape(1, d),
        "noise": gp.likelihood.noise.detach().reshape(1),
        "outputscale": covar.outputscale.detach().reshape(1),
    }
    return saas_from_draws(train_X, train_Y, draws)


def install_network_mode(mode: str, n_mc: int) -> None:
    """EIFN with option (b) or (c) instead of (a): every acquisition's network uses ``mode``.

    ``per_sample`` (b) draws a fresh balanced configuration per MC sample at every batch
    (``NetworkQLogEI`` then uses one base sample per configuration); ``moment`` (c) collapses
    each node's mixture to one Gaussian. The NUTS fits and the recommendation are unchanged.
    """
    orig = mb.FullyBayesianNetwork
    counter = {"n": 0}

    def network(models, dag, aii, mode_ignored="aligned", **kw):
        counter["n"] += 1
        kw.pop("mode", None)
        return orig(models, dag, aii, mode=mode, n_mc=n_mc, seed=counter["n"], **kw)

    mb.FullyBayesianNetwork = network


def install_node_variant(nodes: str, n_mc: int = 64) -> None:
    """Patch ``mcmc_batch`` so every fit (initial and refits) yields the chosen variant."""
    if nodes in ("per_sample", "moment"):
        install_network_mode(nodes, n_mc)
        return
    if nodes == "saas":
        return
    orig_fit, orig_init, orig_batch = mb.fit_saas_node, mb.initial_fit, mb.pkgfn_batch

    def fit(train_X, train_Y, warmup_steps=64, num_samples=64, thinning=4, seed=None):
        if nodes == "map":
            return fit_map_node(train_X, train_Y, seed=seed)
        return point_estimate_model(orig_fit(train_X, train_Y, warmup_steps=warmup_steps,
                                             num_samples=num_samples, thinning=thinning, seed=seed))

    def initial_fit(prob, seed, args):
        X, Y, models, dt = orig_init(prob, seed, args)  # the shared cached NUTS fit
        if nodes == "point":
            return X, Y, [point_estimate_model(m) for m in models], dt
        data = mb.NodeData(prob, X, Y)
        t0 = time.perf_counter()
        models = [fit_map_node(data.tX[k], data.tY[k], seed=100000 * seed - 100 + k)
                  for k in range(prob.n_nodes)]
        return X, Y, models, time.perf_counter() - t0

    def pkgfn_batch(models, prob, data, method, args, seed):
        a = copy.copy(args)
        a.thinning = a.samples  # one configuration: pkgfn_batch reads C = samples // thinning
        return orig_batch(models, prob, data, method, a, seed)

    mb.fit_saas_node, mb.initial_fit, mb.pkgfn_batch = fit, initial_fit, pkgfn_batch


def install_time_cap(max_seconds: float) -> dict:
    """Stop a pKGFN run cleanly after ``max_seconds``: once the time is up, the next
    batch sets the budget to the current cost, so ``run_pkgfn`` ends its loop and the
    run is written (flagged ``truncated``) instead of being killed at the Slurm limit."""
    state = {"t0": time.perf_counter(), "truncated": False}
    orig = mb.pkgfn_batch

    def pkgfn_batch(models, prob, data, method, args, seed):
        out = orig(models, prob, data, method, args, seed)
        if time.perf_counter() - state["t0"] > max_seconds:
            args.budget = 0.0  # run_pkgfn checks ``cost >= args.budget`` before each batch
            state["truncated"] = True
        return out

    mb.pkgfn_batch = pkgfn_batch
    return state


# ---------------------------------------------------------------------------
# Stages
# ---------------------------------------------------------------------------


def result_path(out: Path, args) -> Path:
    tag = "" if args.nodes == "saas" else f"_{args.nodes}"
    return out / args.family / f"q{args.q}" / f"{args.method}{tag}{args.tag}_seed{args.seed}.json"


def install_tau_max(tau_max: float) -> None:
    """Use ``tau_max`` for the smoothed max over the q points in ``NetworkQLogEI``.

    The default, 1e-2 as in BoTorch's ``qLogExpectedImprovement``, is a temperature in the
    units of the objective. Late in a run, candidates near the optimum differ by far less
    than that, so ``fatmax`` over ``[x, X_pending]`` is close to ``max + 0.01 log 2`` when
    ``f(x)`` is near ``f(x_pending)``, which rewards candidates that duplicate a pending
    point. A q = 1 evaluation is not smoothed at all, so only MC pending points are affected.
    """
    import functools

    mb.NetworkQLogEI = functools.partial(mb.NetworkQLogEI, tau_max=tau_max)


def install_local_starts(first: bool = False) -> None:
    """EIFN batches with local starts: ``grad_check.py``'s ``pending_local`` in the BO loop.

    The first point of each batch is found as before, by BoTorch's ``optimize_acqf``. Each
    later greedy step adds to its 128 Sobol raw samples 16 Gaussian perturbations (sd 0.05)
    of each of the 4 best observed points and of each point picked so far, and starts
    L-BFGS-B from the best ``--restarts`` raw samples. MC pending points and fantasy models
    get the same raw samples at a step that has the same points picked so far. The
    acquisitions, their MC samples and the restarts are unchanged. With ``first``
    (``--local-first``; used for the q = 1 reference, which has no later step), the first
    point is searched the same way, around the 4 best observed points.
    """
    from botorch.generation.gen import gen_candidates_scipy
    from botorch.utils.sampling import draw_sobol_samples

    from benchmarks.partial_kgfn.orc.grad_check import pending_local

    seen: dict = {}
    orig_data, orig_batch = mb.NodeData, mb.eifn_batch

    def node_data(prob, X, Y):  # run_eifn rebuilds NodeData from the current X, Y before each batch
        seen["X"], seen["Y"] = X, Y
        return orig_data(prob, X, Y)

    def local_opt(acq, prob, centers, args, s, i, g):
        """One greedy step of ``pending_local``: the same raw samples for the same centers."""
        d = prob.bounds.shape[-1]
        sob = draw_sobol_samples(bounds=prob.bounds, n=args.raw, q=1, seed=s + 100 + i).squeeze(-2)
        loc = centers.repeat_interleave(16, 0) + 0.05 * torch.randn(centers.shape[0] * 16, d, generator=g,
                                                                     dtype=centers.dtype)
        raw = torch.cat([sob, loc.clamp(prob.bounds[0], prob.bounds[1])]).unsqueeze(-2)
        with torch.no_grad():
            v = acq(raw)
        starts = raw[v.topk(args.restarts).indices]
        Xc, val = gen_candidates_scipy(starts, acq, lower_bounds=prob.bounds[0], upper_bounds=prob.bounds[1],
                                       options={"maxiter": args.maxiter})
        return Xc[val.argmax()].reshape(1, -1).detach()

    def eifn_batch(models, prob, best_f, method, args, seed, diag):
        if args.q == 1 and not first:
            return orig_batch(models, prob, best_f, method, args, seed, diag)
        X, Y = seen["X"], seen["Y"]
        X_best = X[Y[:, -1].topk(4).indices]
        dag, aii = prob.dag, prob.active_input_indices
        net = mb.FullyBayesianNetwork(models, dag, aii, mode="aligned")
        acq1 = mb.NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=seed)
        g = torch.Generator().manual_seed(seed + 5)
        x1 = local_opt(acq1, prob, X_best, args, seed, 0, g) if first else mb._opt(acq1, prob, 1, args, seed)
        if args.q == 1:
            return x1
        if method == "pending" and not first:
            return pending_local(net, prob, best_f, x1, X_best, args.q, args, seed)
        picked = [x1]
        for i in range(1, args.q):
            Xp = torch.cat(picked)
            if method == "pending":
                acq = mb.NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=seed)
                acq.set_X_pending(Xp)
            else:  # eifn_batch's fantasy step
                fm, smp = mb.fantasize_network(models, dag, aii, Xp, num_fantasies=args.fantasies, seed=seed + 7 * i)
                inc = torch.maximum(torch.tensor(best_f), smp[..., -1].max(dim=-1).values)
                acq = mb.FantasyNetworkLogEI(fm, dag, aii, best_f=inc, n_mc=args.n_mc, seed=seed)
            picked.append(local_opt(acq, prob, torch.cat([X_best, Xp]), args, seed, i, g))
        return torch.cat(picked)

    mb.NodeData, mb.eifn_batch = node_data, eifn_batch


def install_problem(args: argparse.Namespace) -> None:
    if args.dummies:
        from benchmarks.partial_kgfn.orc.highdim import install_highdim

        install_highdim(args.dummies)


def stage_run(args: argparse.Namespace) -> None:
    out = Path(args.out)
    mb.OUT = out  # initial fits (init/seedN.json) and optimum.json are read from here
    install_problem(args)
    path = result_path(out, args)
    if path.exists() and not args.force:
        print(f"skip {path} (exists)")
        return
    if args.nodes in ("per_sample", "moment") and args.family != "eifn":
        raise SystemExit("options (b) and (c) are run for EIFN only (pKGFN's fantasies need configurations)")
    install_node_variant(args.nodes, args.n_mc)
    if args.tau_max is not None:
        install_tau_max(args.tau_max)
    if args.local_starts:
        if args.family != "eifn":
            raise SystemExit("--local-starts is for EIFN")
        install_local_starts(first=args.local_first)
    cap = install_time_cap(args.max_seconds)
    prob = mb.problem()
    opt = mb.optimum(prob)
    if args.family == "eifn":
        args.batches = math.ceil(args.evals / args.q)
        args.wilson = args.wilson and args.method == "pending" and args.q > 1 and args.nodes == "saas"
    else:
        args.batches = args.max_batches
    t0 = time.perf_counter()
    run = mb.run_eifn if args.family == "eifn" else mb.run_pkgfn
    res = run(args.seed, args.method, args, opt)
    res.update({"family": args.family, "method": args.method, "q": args.q, "nodes": args.nodes,
                "truncated": cap["truncated"],
                "seed": args.seed, "f_star": opt["f"],
                "settings": {k: v for k, v in vars(args).items() if k != "out"},
                "total_seconds": time.perf_counter() - t0,
                "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
                "threads": torch.get_num_threads()})
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(res))
    tmp.replace(path)
    print(f"wrote {path.relative_to(out)} in {res['total_seconds']:.0f} s "
          f"(peak RSS {res['peak_rss_mb']:.0f} MB)", flush=True)


def stage_init(args: argparse.Namespace) -> None:
    """Initial design and NUTS fit for each seed, cached as ``init/seedN.json``."""
    out = Path(args.out)
    mb.OUT = out
    install_problem(args)
    prob = mb.problem()
    for seed in args.seeds:
        t0 = time.perf_counter()
        mb.initial_fit(prob, seed, args)
        print(f"init seed {seed}: {time.perf_counter() - t0:.1f} s", flush=True)


def main() -> None:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--out", required=True)
    common.add_argument("--n-init", type=int, default=8)
    common.add_argument("--warmup", type=int, default=128)
    common.add_argument("--samples", type=int, default=64)
    common.add_argument("--thinning", type=int, default=8)
    common.add_argument("--dummies", type=int, default=0,
                        help="irrelevant inputs added to each root node (highdim.ManuHD); 0 is Manu")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="stage", required=True)
    r = sub.add_parser("run", parents=[common])
    r.add_argument("--family", choices=["eifn", "pkgfn"], required=True)
    r.add_argument("--method", choices=["pending", "fantasy"], required=True)
    r.add_argument("--q", type=int, required=True)
    r.add_argument("--seed", type=int, required=True)
    r.add_argument("--nodes", choices=["saas", "point", "map", "per_sample", "moment"], default="saas",
                   help="saas: option (a); point: (d); map: MAP GP; per_sample: (b), moment: (c) (EIFN only)")
    r.add_argument("--evals", type=int, default=24, help="EIFN: full evaluations after the initial design")
    r.add_argument("--budget", type=float, default=8 * FULL_COST + 24 * FULL_COST,
                   help="pKGFN: stop once the cumulative cost reaches this (default: EIFN's total)")
    r.add_argument("--max-batches", type=int, default=1000)
    r.add_argument("--max-seconds", type=float, default=3.5 * 3600,
                   help="pKGFN: finish the current batch and stop after this long")
    r.add_argument("--n-mc", type=int, default=64)
    r.add_argument("--fantasies", type=int, default=8)
    r.add_argument("--pending-fantasies", type=int, default=4)
    r.add_argument("--restarts", type=int, default=4)
    r.add_argument("--raw", type=int, default=128)
    r.add_argument("--maxiter", type=int, default=100)
    r.add_argument("--n-cand", type=int, default=16)
    r.add_argument("--grid", type=int, default=64)
    r.add_argument("--chunk", type=int, default=8)
    r.add_argument("--wilson", action=argparse.BooleanOptionalAction, default=True)
    r.add_argument("--tau-max", type=float, default=None,
                   help="temperature of the smoothed max over q in NetworkQLogEI (default: its 1e-2)")
    r.add_argument("--local-starts", action="store_true",
                   help="EIFN: raw samples near the best observed and pending points for each later greedy step")
    r.add_argument("--local-first", action="store_true",
                   help="with --local-starts: the first point of each batch too (the q = 1 reference)")
    r.add_argument("--tag", default="", help="suffix for the result file name, for control runs")
    r.add_argument("--force", action="store_true")
    i = sub.add_parser("init", parents=[common])
    i.add_argument("--seeds", type=int, nargs="+", required=True)
    args = p.parse_args()
    {"run": stage_run, "init": stage_init}[args.stage](args)


if __name__ == "__main__":
    main()
