"""Step 3 of issue 343 at full scale on ORC: q-batches for EIFN and pKGFN with SAAS nodes.

One call runs one (family, method, q, seed, nodes) combination of the batch benchmark in
``../batch/mcmc_batch.py`` and writes one JSON file. The Slurm array task for a seed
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
- controls for EIFN: ``--tau-max`` (the qLogEI temperature of MC pending points),
  ``--local-starts`` (starting points near the best observed and pending points, through
  ``mcmc_network.greedy_batch_local_starts``), ``--sample-around-best`` with ``--sab-sigma``
  (BoTorch's own option instead, for MC pending points: perturbations of the best observed
  point at every greedy step, through ``NetworkQLogEI``'s ``X_baseline``) and
  ``--fantasy-noise`` (``fitted`` reproduces the fantasy-model runs recorded before the
  conditioning fix).

Run from the repo root::

    python -m benchmarks.partial_kgfn.orc.step3 run --out OUT --family eifn --method pending --q 4 --seed 0
    python -m benchmarks.partial_kgfn.orc.step3 init --out OUT --seeds 12 13
"""

from __future__ import annotations

import argparse
import copy
import errno
import json
import math
import os
import resource
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.batch import mcmc_batch as mb  # noqa: E402  (sets dtype and threads)
from benchmarks.partial_kgfn.batch.mcmc_compare import saas_from_draws  # noqa: E402
from benchmarks.partial_kgfn.batch.mcmc_network import get_mcmc_samples, point_estimate_model  # noqa: E402

FULL_COST = mb.FULL_COST


# ---------------------------------------------------------------------------
# ORC's file quotas (issue 464, ``--quota-safe``)
# ---------------------------------------------------------------------------
# A VAST folder at its 2,000,000-file quota refuses every write, appends to an open log included.
# Home reached it on 2026-12-17 and /nobackup on 12-18, and each time every running task died at
# its next log line, with no traceback (that write failed too). With --quota-safe a run's output
# keeps what the quota refused and writes it at a later line, and the result file is tried again
# every 10 minutes. Neither changes anything the run computes.

QUOTA_ERRNOS = (errno.EDQUOT, errno.ENOSPC)


class QuotaSafeStream:
    """Unbuffered text output on file descriptor ``fd`` that waits out a full quota: bytes a
    write refuses with EDQUOT or ENOSPC are kept and go out ahead of the next write or flush.
    Any other error is raised as before."""

    encoding, errors, closed = "utf-8", "replace", False

    def __init__(self, fd: int, write=os.write):
        self.fd, self.pending, self.refused, self._write = fd, b"", 0, write

    def write(self, text: str) -> int:
        self.pending += text.encode(self.encoding, self.errors)
        self.flush()
        return len(text)

    def flush(self) -> None:
        while self.pending:
            try:
                n = self._write(self.fd, self.pending)
            except OSError as e:
                if e.errno not in QUOTA_ERRNOS:
                    raise
                self.refused += 1
                return
            self.pending = self.pending[n:]

    def fileno(self) -> int:
        return self.fd

    def isatty(self) -> bool:
        return False

    def writable(self) -> bool:
        return True


def install_quota_safe_output() -> None:
    """Route ``print`` and tracebacks through :class:`QuotaSafeStream` (fds 1 and 2)."""
    for name, fd in (("stdout", 1), ("stderr", 2)):
        getattr(sys, name).flush()
        setattr(sys, name, QuotaSafeStream(fd))


def write_when_possible(path: Path, text: str, wait: float = 600.0, give_up: float = 72 * 3600,
                        sleep=time.sleep) -> int:
    """Write ``text`` to ``path`` through a ``.tmp`` file; while a quota refuses it, try again
    every ``wait`` seconds (up to ``give_up``). Returns how many tries were refused."""
    refused, t0 = 0, time.monotonic()
    while True:
        tmp = path.with_suffix(".tmp")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_text(text)
            tmp.replace(path)
            return refused
        except OSError as e:
            if e.errno not in QUOTA_ERRNOS or time.monotonic() - t0 > give_up:
                raise
            refused += 1
            print(f"  {path.name}: {e.strerror}, try {refused}; trying again in {wait:.0f} s", flush=True)
            sleep(wait)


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


def install_problem(args: argparse.Namespace) -> None:
    if getattr(args, "problem", "manu") == "lpbf":
        if args.dummies:
            raise SystemExit("--dummies is for Manu")
        from benchmarks.partial_kgfn.orc.lpbf import install_lpbf

        install_lpbf(window=args.window)
        return
    if args.dummies:
        from benchmarks.partial_kgfn.orc.highdim import install_highdim

        install_highdim(args.dummies)


def stage_run(args: argparse.Namespace) -> None:
    if args.quota_safe:
        install_quota_safe_output()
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
    if args.local_starts and args.family != "eifn":
        raise SystemExit("--local-starts is for EIFN")
    if args.sample_around_best and (args.family != "eifn" or args.method != "pending" or args.local_starts):
        raise SystemExit("--sample-around-best is for EIFN with MC pending points, without --local-starts")
    # --local-starts and --local-first reach mcmc_batch.eifn_batch through ``args``: it calls
    # mcmc_network.greedy_batch_local_starts, which draws the same raw samples as the monkeypatch
    # this replaced (commits d45e5cea and c8a7c4a8, which ran the recorded local-start runs)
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
                "truncated": cap["truncated"] or bool(res.get("truncated", False)),
                "seed": args.seed, "f_star": opt["f"],
                "settings": {k: v for k, v in vars(args).items() if k != "out"},
                "total_seconds": time.perf_counter() - t0,
                "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
                "threads": torch.get_num_threads()})
    if args.quota_safe:
        write_when_possible(path, json.dumps(res))
    else:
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
    common.add_argument("--problem", choices=["manu", "lpbf"], default="manu",
                        help="lpbf: the lab's LPBF network with noisy nodes (lpbf_problem.py, orc/lpbf.py)")
    common.add_argument("--window", action=argparse.BooleanOptionalAction, default=True,
                        help="lpbf: yield strength inside the process window (default), or plain yield strength")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="stage", required=True)
    r = sub.add_parser("run", parents=[common])
    r.add_argument("--family", choices=["eifn", "pkgfn"], required=True)
    r.add_argument("--method", choices=["pending", "fantasy"], required=True)
    r.add_argument("--q", type=int, required=True)
    r.add_argument("--seed", type=int, required=True)
    r.add_argument("--nodes", choices=["saas", "point", "map", "per_sample", "moment"], default="saas",
                   help="saas: option (a); point: (d); map: MAP GP; per_sample: (b), moment: (c) (EIFN only); "
                        "pKGFN on --problem lpbf takes saas or point")
    r.add_argument("--evals", type=int, default=24,
                   help="EIFN: full evaluations after the initial design; pKGFN on --problem lpbf: its budget, "
                        "the cost of that many full evaluations")
    r.add_argument("--budget", type=float, default=8 * FULL_COST + 24 * FULL_COST,
                   help="batch pKGFN (not --problem lpbf): stop once the cumulative cost reaches this "
                        "(default: EIFN's total)")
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
    r.add_argument("--sample-around-best", action="store_true",
                   help="EIFN, MC pending points: BoTorch's sequential greedy with its sample_around_best "
                        "option at every step, instead of --local-starts (NetworkQLogEI's X_baseline)")
    r.add_argument("--sab-sigma", type=float, default=1e-3,
                   help="with --sample-around-best: sd of the perturbations in units of the box width "
                        "(BoTorch's default 1e-3; local starts use 0.025); pKGFN on --problem lpbf: sd of "
                        "the inner set's local points and of the candidates' perturbations")
    r.add_argument("--fantasy-noise", default=str(mb.FANTASY_NOISE),
                   help="EIFN fantasy models: noise of the fantasies (standardized units), or 'fitted' "
                        "for the fitted noise (every fantasy run recorded before the fix)")
    r.add_argument("--atomization-cost", type=float, default=200.0,
                   help="lpbf: the cost of atomizing one powder (the file's 200; 20 for the one-tenth variant). "
                        "pKGFN charges it in the powder group; a full evaluation's cost follows")
    r.add_argument("--inner-local", type=int, default=128,
                   help="lpbf pKGFN: sample_around_best points (sd --sab-sigma) in the inner maximum's set, "
                        "besides --grid Sobol points and the recommendation")
    r.add_argument("--window-draws", type=int, default=16,
                   help="lpbf pKGFN: normal draws of the melt-pool width and depth that put the window into the "
                        "inner value in expectation (0: the plug-in window)")
    r.add_argument("--rec-starts", type=int, default=3,
                   help="lpbf: L-BFGS-B starts for the refined recommendation")
    r.add_argument("--refine-rec", action="store_true",
                   help="lpbf EIFN: also record the regret of the recommendation refined with L-BFGS-B "
                        "(pKGFN always does)")
    r.add_argument("--replay-log", default=None,
                   help="lpbf pKGFN: repeat the steps of this log ({seed} is replaced by the seed), checking "
                        "each against it, then carry on (issue 464: tasks that died at ORC's file quota; "
                        "orc/pkgfn_replay.py)")
    r.add_argument("--tag", default="", help="suffix for the result file name, for control runs")
    r.add_argument("--quota-safe", action="store_true",
                   help="wait out a full file quota instead of dying at the next log line (issue 464)")
    r.add_argument("--force", action="store_true")
    i = sub.add_parser("init", parents=[common])
    i.add_argument("--seeds", type=int, nargs="+", required=True)
    args = p.parse_args()
    {"run": stage_run, "init": stage_init}[args.stage](args)


if __name__ == "__main__":
    main()
