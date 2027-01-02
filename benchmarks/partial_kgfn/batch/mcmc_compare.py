"""Step 2 of issue 343: five ways to carry SAAS MCMC draws through a GP network.

Compares options (a) aligned, (b) per_sample, (c) moment and (d) point from
``mcmc_network.py`` against (e) the full outer product of draws, with node GPs fitted
by NUTS on the synthetic BOFN benchmark (``ManufacturingGPNetwork``: the four-node
"Manu" problem of Buathong et al. 2024, nodes 0 -> 1 -> 3 <- 2). Run from the repo root,
one stage at a time (each writes its results to disk as it goes)::

    python -m benchmarks.partial_kgfn.batch.mcmc_compare fit       # NUTS fits -> results/mcmc_compare/fits/*.json
    python -m benchmarks.partial_kgfn.batch.mcmc_compare compare   # metrics   -> results/mcmc_compare/compare/*.json
    python -m benchmarks.partial_kgfn.batch.mcmc_compare scaling   # runtime and memory (synthetic draws)

The fits store the hyperparameter draws and the training data, so the later stages
rebuild the exact models without running NUTS again.
"""

from __future__ import annotations

import argparse
import json
import os
import resource
import shutil
import subprocess
import sys
import time
import warnings
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
warnings.filterwarnings("ignore")
torch.set_default_dtype(torch.double)
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "2")))

from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP  # noqa: E402
from botorch.models.transforms.input import Normalize  # noqa: E402
from botorch.models.transforms.outcome import Standardize  # noqa: E402
from botorch.utils.sampling import draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn.batch.manufacturing_problem import ManufacturingGPNetwork  # noqa: E402
from benchmarks.partial_kgfn.batch.mcmc_network import (  # noqa: E402
    FullyBayesianNetwork,
    draw_base_samples,
    fit_saas_node,
    get_mcmc_samples,
    synthetic_saas_model,
)
from benchmarks.partial_kgfn.dag import DAG  # noqa: E402
from benchmarks.partial_kgfn.utils import construct_obs_set  # noqa: E402

HERE = Path(__file__).resolve().parents[1]  # benchmarks/partial_kgfn, one up from batch/
OUT = HERE / "results" / "mcmc_compare"
NODE_COSTS = [5, 10, 10, 45]
PROBLEM_SEED = 0


def problem() -> ManufacturingGPNetwork:
    return ManufacturingGPNetwork(node_costs=NODE_COSTS, seed=PROBLEM_SEED)


def initial_data(prob: ManufacturingGPNetwork, n_init: int, seed: int):
    X = draw_sobol_samples(bounds=prob.bounds, n=n_init, q=1, seed=seed).squeeze(-2)
    Y = prob.evaluate(X)
    return X, Y


def saas_from_draws(train_X: torch.Tensor, train_Y: torch.Tensor,
                    draws: dict[str, torch.Tensor]) -> SaasFullyBayesianSingleTaskGP:
    """Rebuild a fitted SAAS model from its training data and saved draws."""
    model = SaasFullyBayesianSingleTaskGP(
        train_X=train_X,
        train_Y=train_Y,
        input_transform=Normalize(d=train_X.shape[-1]),
        outcome_transform=Standardize(m=1),
    )
    model.load_mcmc_samples(draws)
    model.eval()
    return model


def models_from_fit(rec: dict) -> list[SaasFullyBayesianSingleTaskGP]:
    models = []
    for node in rec["nodes"]:
        tx = torch.tensor(node["train_X"])
        ty = torch.tensor(node["train_Y"])
        draws = {k: torch.tensor(v) for k, v in node["draws"].items()}
        models.append(saas_from_draws(tx, ty, draws))
    return models


# ---------------------------------------------------------------------------
# Stage 1: NUTS fits
# ---------------------------------------------------------------------------


def stage_fit(args: argparse.Namespace) -> None:
    out = OUT / "fits"
    out.mkdir(parents=True, exist_ok=True)
    prob = problem()
    for n_init in args.n_init:
        for rep in range(args.reps):
            path = out / f"fit_n{n_init}_rep{rep}_M{args.samples // args.thinning}.json"
            if path.exists() and not args.force:
                print(f"skip {path.name} (exists)")
                continue
            X, Y = initial_data(prob, n_init, seed=rep)
            tX, tY = construct_obs_set(X, Y, prob.parent_nodes, prob.active_input_indices)
            rec = {"n_init": n_init, "rep": rep, "warmup": args.warmup,
                   "num_samples": args.samples, "thinning": args.thinning,
                   "problem_seed": PROBLEM_SEED, "X": X.tolist(), "Y": Y.tolist(), "nodes": []}
            for k in range(prob.n_nodes):
                t0 = time.perf_counter()
                m = fit_saas_node(tX[k], tY[k], warmup_steps=args.warmup,
                                  num_samples=args.samples, thinning=args.thinning,
                                  seed=1000 * rep + 10 * k + n_init)
                dt = time.perf_counter() - t0
                draws = get_mcmc_samples(m)
                rec["nodes"].append({"k": k, "fit_seconds": dt, "train_X": tX[k].tolist(),
                                     "train_Y": tY[k].tolist(),
                                     "draws": {kk: v.tolist() for kk, v in draws.items()}})
                ls = draws["lengthscale"]
                peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
                print(f"n_init={n_init} rep={rep} node {k}: {dt:5.1f} s, M={ls.shape[0]}, "
                      f"lengthscale median {ls.median(0).values.tolist()}, "
                      f"spread (q90/q10) {(ls.quantile(0.9, 0) / ls.quantile(0.1, 0)).tolist()}, "
                      f"peak RSS {peak:.0f} MB", flush=True)
            path.write_text(json.dumps(rec))
            print(f"wrote {path}", flush=True)


# ---------------------------------------------------------------------------
# Stage 2: distribution and acquisition comparison against the outer product
# ---------------------------------------------------------------------------

QUANTILE_LEVELS = [0.05, 0.25, 0.5, 0.75, 0.95]


def pooled_final(net: FullyBayesianNetwork, X: torch.Tensor, base: torch.Tensor,
                 chunk: int) -> torch.Tensor:
    """Final-node samples at ``X`` (``b x d`` points, q = 1), pooled over MC samples and
    configurations: ``b x N`` with equal weights (the mixture over configurations)."""
    outs = []
    with torch.no_grad():
        for i in range(0, X.shape[0], chunk):
            s = net.samples(X[i:i + chunk].unsqueeze(-2), base)[..., 0, -1]  # n x b x C
            outs.append(s.permute(1, 0, 2).reshape(s.shape[1], -1))
    return torch.cat(outs, 0)


def pooled_final_independent(net: FullyBayesianNetwork, X: torch.Tensor, n_mc: int,
                             chunk: int, seed: int) -> torch.Tensor:
    """Like ``pooled_final``, but every configuration gets its own i.i.d. base samples.

    Used for the (e) reference: with base samples shared across the ``M ** K``
    configurations, the pooled sample has only ``n_mc`` distinct normal vectors, which
    makes a coarse reference distribution. Independent normals per configuration give
    ``n_mc * C`` i.i.d. draws from the equal-weight mixture over all configurations.
    """
    from benchmarks.partial_kgfn.batch.mcmc_network import propagate

    g = torch.Generator().manual_seed(seed)
    K = net.n_nodes
    outs = []
    with torch.no_grad():
        for i in range(0, X.shape[0], chunk):
            Xc = X[i:i + chunk].unsqueeze(-2)
            z = torch.randn(n_mc, Xc.shape[0], net.num_configs, 1, K, generator=g)
            s = propagate(net.node_models, net.dag, net.active_input_indices, Xc, z,
                          model_batch_ndim=1)[..., 0, -1]  # n x b x C
            outs.append(s.permute(1, 0, 2).reshape(s.shape[1], -1))
    return torch.cat(outs, 0)


def quantile_fn(s_sorted: torch.Tensor, u: torch.Tensor) -> torch.Tensor:
    """Linear-interpolation quantiles of sorted samples ``b x N`` at levels ``u``."""
    N = s_sorted.shape[-1]
    pos = u * (N - 1)
    lo, hi = pos.floor().long(), pos.ceil().long()
    w = pos - lo
    return s_sorted[..., lo] * (1 - w) + s_sorted[..., hi] * w


def ks_stat(a_sorted: torch.Tensor, b_sorted: torch.Tensor) -> float:
    allv = torch.cat([a_sorted, b_sorted])
    fa = torch.searchsorted(a_sorted, allv, right=True) / a_sorted.numel()
    fb = torch.searchsorted(b_sorted, allv, right=True) / b_sorted.numel()
    return float((fa - fb).abs().max())


def distribution_metrics(s: torch.Tensor, ref_sorted: torch.Tensor) -> dict[str, list[float]]:
    """Per test point: W1 / sd_ref, KS, quantile errors / sd_ref, mean error / sd_ref, sd ratio."""
    s_sorted = s.sort(-1).values
    u = (torch.arange(2000) + 0.5) / 2000
    sd = ref_sorted.std(-1)
    w1 = (quantile_fn(s_sorted, u) - quantile_fn(ref_sorted, u)).abs().mean(-1) / sd
    qu = torch.tensor(QUANTILE_LEVELS)
    qerr = (quantile_fn(s_sorted, qu) - quantile_fn(ref_sorted, qu)) / sd.unsqueeze(-1)
    ks = [ks_stat(s_sorted[i], ref_sorted[i]) for i in range(s.shape[0])]
    return {
        "w1_over_sd": w1.tolist(),
        "ks": ks,
        "quantile_err_over_sd": qerr.tolist(),
        "mean_err_over_sd": ((s.mean(-1) - ref_sorted.mean(-1)) / sd).tolist(),
        "sd_ratio": (s.std(-1) / sd).tolist(),
    }


def build_net(mode: str, models, prob, n_mc: int, seed: int, shuffle: bool) -> FullyBayesianNetwork:
    """A network for ``mode``. ``shuffle`` re-pairs the draws of the aligned option at
    random (any pairing of independently fitted chains is equally valid)."""
    config_index = None
    if mode == "aligned" and shuffle:
        g = torch.Generator().manual_seed(seed)
        M = int(models[0].batch_shape[0])
        config_index = torch.stack([torch.randperm(M, generator=g) for _ in models], -1)
    return FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode=mode,
                                n_mc=n_mc, seed=seed, config_index=config_index)


def spearman(a: torch.Tensor, b: torch.Tensor) -> float:
    ra = a.argsort().argsort().double()
    rb = b.argsort().argsort().double()
    ra, rb = ra - ra.mean(), rb - rb.mean()
    return float((ra * rb).sum() / (ra.norm() * rb.norm()))


def acquisition_metrics(ei: torch.Tensor, ei_ref: torch.Tensor) -> dict[str, float]:
    top = ei_ref.max()
    sig = ei_ref > 0.01 * top
    return {
        "spearman": spearman(ei, ei_ref),
        "max_rel_err": float((ei.max() - top).abs() / top),
        "argmax_regret": float((top - ei_ref[ei.argmax()]) / top),
        "mean_rel_err_sig": float(((ei - ei_ref).abs() / ei_ref)[sig].mean()),
        "same_argmax": bool(ei.argmax() == ei_ref.argmax()),
    }


def stage_compare(args: argparse.Namespace) -> None:
    from botorch.optim import optimize_acqf

    from benchmarks.partial_kgfn.batch.mcmc_network import NetworkQLogEI

    out = OUT / "compare"
    out.mkdir(parents=True, exist_ok=True)
    prob = problem()
    K = prob.n_nodes
    fits = sorted((OUT / "fits").glob(f"fit_*_M{args.M}.json"))
    if args.only:
        fits = [f for f in fits if any(s in f.name for s in args.only)]
    for path in fits:
        res_path = out / path.name.replace("fit_", "compare_")
        if res_path.exists() and not args.force:
            print(f"skip {res_path.name} (exists)")
            continue
        t_start = time.perf_counter()
        rec = json.loads(path.read_text())
        models = models_from_fit(rec)
        Y = torch.tensor(rec["Y"])
        best_f = float(Y[:, -1].max())
        rep = rec["rep"]
        X_test = draw_sobol_samples(bounds=prob.bounds, n=args.n_test, q=1, seed=500 + rep).squeeze(-2)
        X_cand = draw_sobol_samples(bounds=prob.bounds, n=args.n_cand, q=1, seed=900 + rep).squeeze(-2)
        result = {"fit": path.name, "n_init": rec["n_init"], "rep": rep, "M": args.M,
                  "best_f": best_f, "n_test": args.n_test, "n_cand": args.n_cand,
                  "settings": dict(vars(args))}

        # (e) reference: every combination of draws, many base samples per configuration
        t0 = time.perf_counter()
        outer = build_net("outer", models, prob, n_mc=args.ref_mc, seed=0, shuffle=False)
        ref = pooled_final_independent(outer, X_test, args.ref_mc, chunk=args.chunk, seed=12345)
        ref_sorted = ref.sort(-1).values
        ei_ref = torch.cat([
            (pooled_final_independent(outer, X_cand[i:i + 64], args.ref_mc, chunk=args.chunk,
                                      seed=23456 + i) - best_f)
            .clamp_min(0).mean(-1) for i in range(0, args.n_cand, 64)])
        z_ref = draw_base_samples(args.ref_mc, 1, K, seed=12345)
        result["reference"] = {
            "configs": outer.num_configs, "samples_per_point": ref.shape[-1],
            "seconds": time.perf_counter() - t0,
            "mean": ref.mean(-1).tolist(), "sd": ref.std(-1).tolist(),
            "skew": (((ref - ref.mean(-1, keepdim=True)) ** 3).mean(-1) / ref.std(-1) ** 3).tolist(),
            "ei": ei_ref.tolist(),
        }
        u101 = torch.linspace(0.005, 0.995, 100)
        result["quantiles_first8"] = {"levels": u101.tolist(),
                                      "outer": quantile_fn(ref_sorted[:8], u101).tolist()}
        # noise floor: a random subsample of the reference of the large-N size
        g = torch.Generator().manual_seed(7)
        sub = ref[:, torch.randperm(ref.shape[-1], generator=g)[: args.big_n]]
        result["floor_big_n"] = distribution_metrics(sub, ref_sorted)
        print(f"[{path.name}] reference: {outer.num_configs} configs x {args.ref_mc} base samples "
              f"in {result['reference']['seconds']:.1f} s", flush=True)

        # options (a)-(d): bias at a large sample size, and agreement at a typical budget
        result["options"] = {}
        for mode_name in ["aligned", "per_sample", "per_sample_eq", "moment", "point"]:
            # per_sample_eq: per_sample with M times the base samples, the cost of aligned
            mode = "per_sample" if mode_name == "per_sample_eq" else mode_name
            r: dict = {"big": [], "typical": []}
            M = args.M
            # large N (bias): N ~ big_n final samples for every option
            n_big = args.big_n // M if mode == "aligned" else args.big_n
            typical_mc = args.typical_mc * M if mode_name == "per_sample_eq" else args.typical_mc
            for rr in range(args.repeats):
                if mode_name != "per_sample_eq":  # same large-N run as per_sample
                    t0 = time.perf_counter()
                    net = build_net(mode, models, prob, n_mc=n_big, seed=rr, shuffle=rr > 0)
                    z = draw_base_samples(n_big, 1, K, seed=100 + rr)
                    s = pooled_final(net, X_test, z, chunk=args.chunk)
                    m = distribution_metrics(s, ref_sorted)
                    m["seconds"] = time.perf_counter() - t0
                    m["samples_per_point"] = s.shape[-1]
                    if rr == 0:
                        result["quantiles_first8"][mode] = quantile_fn(s[:8].sort(-1).values, u101).tolist()
                    r["big"].append(m)
                # typical acquisition budget: EI at the candidates with n_mc base samples
                t0 = time.perf_counter()
                net_t = build_net(mode, models, prob, n_mc=typical_mc, seed=rr, shuffle=rr > 0)
                z_t = draw_base_samples(typical_mc, 1, K, seed=200 + rr)
                ei = torch.cat([
                    (pooled_final(net_t, X_cand[i:i + 64], z_t, chunk=args.chunk) - best_f)
                    .clamp_min(0).mean(-1) for i in range(0, args.n_cand, 64)])
                a = acquisition_metrics(ei, ei_ref)
                a["seconds"] = time.perf_counter() - t0
                if rr == 0:
                    a["ei"] = ei.tolist()
                a["base_samples"] = typical_mc
                r["typical"].append(a)
            if mode_name == "per_sample_eq":
                r["big"] = result["options"]["per_sample"]["big"]
            w1 = torch.tensor([b["w1_over_sd"] for b in r["big"]]).mean()
            sp = torch.tensor([t["spearman"] for t in r["typical"]]).mean()
            print(f"[{path.name}] {mode_name:13s} W1/sd {w1:.4f}  KS "
                  f"{torch.tensor([b['ks'] for b in r['big']]).mean():.4f}  EI spearman {sp:.4f}  "
                  f"argmax regret {torch.tensor([t['argmax_regret'] for t in r['typical']]).mean():.4f}",
                  flush=True)
            result["options"][mode_name] = r

        # autograd, determinism and an optimize_acqf run per option (incl. the outer product)
        result["autograd"] = {}
        X_chk = draw_sobol_samples(bounds=prob.bounds, n=3, q=1, seed=77 + rep)
        for mode in ["aligned", "per_sample", "moment", "point", "outer"]:
            n_mc = {"outer": 4, "per_sample": args.typical_mc}.get(mode, args.typical_mc)
            net = build_net(mode, models, prob, n_mc=n_mc, seed=0, shuffle=False)
            acq = NetworkQLogEI(net, best_f=best_f, n_mc=n_mc, seed=0, log=True)
            Xg = X_chk.clone().requires_grad_(True)
            (grad,) = torch.autograd.grad(acq(Xg).sum(), Xg)
            eps, fd = 1e-6, torch.zeros_like(Xg)
            with torch.no_grad():
                for j in range(Xg.shape[-1]):
                    e = torch.zeros_like(Xg)
                    e[..., j] = eps
                    fd[..., j] = (acq(Xg + e) - acq(Xg - e)).reshape(fd[..., j].shape) / (2 * eps)
            scale = fd.abs().max().clamp_min(1e-12)
            v1 = acq(X_chk)
            _ = acq(draw_sobol_samples(bounds=prob.bounds, n=5, q=1, seed=3))
            v2 = acq(X_chk)
            t0 = time.perf_counter()
            torch.manual_seed(0)
            x_opt, _ = optimize_acqf(acq, bounds=prob.bounds, q=1, num_restarts=4, raw_samples=64)
            t_opt = time.perf_counter() - t0
            ei_opt = float((pooled_final(outer, x_opt, z_ref, chunk=1) - best_f).clamp_min(0).mean())
            result["autograd"][mode] = {
                "grad_fd_max_abs_err_over_scale": float((grad - fd).abs().max() / scale),
                "grad_nonzero": bool(grad.abs().sum() > 0),
                "deterministic": bool(torch.equal(v1, v2)),
                "optimize_seconds": t_opt,
                "x_opt": x_opt.tolist(),
                "ei_ref_at_x_opt": ei_opt,
                "configs": net.num_configs,
            }
            print(f"[{path.name}] {mode:10s} grad err {result['autograd'][mode]['grad_fd_max_abs_err_over_scale']:.2e} "
                  f"deterministic {result['autograd'][mode]['deterministic']} optimize {t_opt:.1f} s "
                  f"EI_ref(x_opt) {ei_opt:.4g} (best candidate {float(ei_ref.max()):.4g})", flush=True)
        result["total_seconds"] = time.perf_counter() - t_start
        result["peak_rss_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
        res_path.write_text(json.dumps(result))
        print(f"wrote {res_path} ({result['total_seconds']:.0f} s, peak RSS "
              f"{result['peak_rss_mb']:.0f} MB)", flush=True)


# ---------------------------------------------------------------------------
# Stage 3: runtime and memory scaling with synthetic draws (one subprocess per cell)
# ---------------------------------------------------------------------------


def _chain(K: int, M: int, n: int = 20, seed: int = 0):
    g = torch.Generator().manual_seed(seed)
    dag = DAG([[]] + [[k - 1] for k in range(1, K)])
    aii = [[k] for k in range(K)]
    X = torch.rand(n, K, generator=g)
    Y = torch.empty(n, K)
    for k in range(K):
        prev = Y[:, k - 1] if k else 0.0
        Y[:, k] = torch.sin(3 * X[:, k] + prev) + 0.1 * k
    models = []
    for k in range(K):
        tx = X[:, [k]] if k == 0 else torch.cat([X[:, [k]], Y[:, [k - 1]]], -1)
        models.append(synthetic_saas_model(tx, Y[:, [k]], M, seed=seed + k))
    return dag, aii, models


def scaling_cell(mode: str, K: int, M: int, b: int, n_mc: int, reps: int) -> dict:
    """Forward + backward time of the network qEI and the peak RSS increase."""
    from benchmarks.partial_kgfn.batch.mcmc_network import NetworkQLogEI

    dag, aii, models = _chain(K, M)
    X = torch.rand(b, 1, K)
    base_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    net = FullyBayesianNetwork(models, dag, aii, mode=mode, n_mc=n_mc)
    acq = NetworkQLogEI(net, best_f=0.5, n_mc=n_mc, seed=0, log=True)
    times = []
    for _ in range(reps + 1):
        Xg = X.clone().requires_grad_(True)
        t0 = time.perf_counter()
        acq(Xg).sum().backward()
        times.append(time.perf_counter() - t0)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    return {"mode": mode, "K": K, "M": M, "b": b, "n_mc": n_mc, "configs": net.num_configs,
            "seconds": sorted(times[1:])[len(times[1:]) // 2], "peak_rss_increase_mb": peak - base_rss}


def stage_scaling(args: argparse.Namespace) -> None:
    out = OUT / "scaling"
    out.mkdir(parents=True, exist_ok=True)
    res_path = out / "scaling.jsonl"
    done = set()
    if res_path.exists():
        for line in res_path.read_text().splitlines():
            r = json.loads(line)
            done.add((r["mode"], r["K"], r["M"]))
    for M in args.draws:
        for K in args.nodes:
            for mode in ["aligned", "per_sample", "moment", "point", "outer"]:
                if (mode, K, M) in done:
                    continue
                if mode == "outer" and M ** K > args.max_outer:
                    r = {"mode": mode, "K": K, "M": M, "b": args.b, "n_mc": args.n_mc,
                         "configs": M ** K, "skipped": f"M**K > {args.max_outer}"}
                else:
                    # each cell in its own memory-capped scope, so a cell that runs out of
                    # memory is recorded as failed instead of taking the driver down with it
                    prefix = (["systemd-run", "--user", "--scope", "-p", f"MemoryMax={args.cell_mem}",
                               "-p", "MemorySwapMax=0", "--quiet"]
                              if args.cell_mem and shutil.which("systemd-run") else [])
                    cmd = prefix + [sys.executable, "-m", "benchmarks.partial_kgfn.batch.mcmc_compare",
                                    "scaling-cell", "--mode", mode, "--K", str(K), "--M", str(M),
                                    "--b", str(args.b), "--n-mc", str(args.n_mc)]
                    try:
                        p = subprocess.run(cmd, capture_output=True, text=True, timeout=args.cell_timeout,
                                           cwd=HERE.parents[1])
                        line = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
                        r = json.loads(line[-1]) if line else {
                            "mode": mode, "K": K, "M": M, "configs": M ** K if mode == "outer" else None,
                            "failed": f"exit {p.returncode} (memory cap {args.cell_mem}): "
                                      + (p.stderr or "")[-200:]}
                    except subprocess.TimeoutExpired:
                        r = {"mode": mode, "K": K, "M": M, "failed": f"timeout {args.cell_timeout} s"}
                with res_path.open("a") as fh:
                    fh.write(json.dumps(r) + "\n")
                print(r, flush=True)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="stage", required=True)
    f = sub.add_parser("fit")
    f.add_argument("--n-init", type=int, nargs="+", default=[8, 16])
    f.add_argument("--reps", type=int, default=3)
    f.add_argument("--warmup", type=int, default=256)
    f.add_argument("--samples", type=int, default=128)
    f.add_argument("--thinning", type=int, default=16)
    f.add_argument("--force", action="store_true")
    c = sub.add_parser("compare")
    c.add_argument("--M", type=int, default=8, help="draws per node (selects the fit files)")
    c.add_argument("--only", nargs="*", default=None, help="substrings of fit file names")
    c.add_argument("--n-test", type=int, default=64)
    c.add_argument("--n-cand", type=int, default=256)
    c.add_argument("--ref-mc", type=int, default=32, help="base samples per configuration for (e)")
    c.add_argument("--big-n", type=int, default=8192, help="final samples per point for the bias runs")
    c.add_argument("--typical-mc", type=int, default=128, help="base samples for the EI agreement runs")
    c.add_argument("--repeats", type=int, default=4)
    c.add_argument("--chunk", type=int, default=8)
    c.add_argument("--force", action="store_true")
    s = sub.add_parser("scaling")
    s.add_argument("--draws", type=int, nargs="+", default=[4, 8, 16, 32])
    s.add_argument("--nodes", type=int, nargs="+", default=[1, 2, 3, 4, 5, 6])
    s.add_argument("--b", type=int, default=32)
    s.add_argument("--n-mc", type=int, default=128)
    s.add_argument("--max-outer", type=int, default=2 ** 16)
    s.add_argument("--cell-timeout", type=int, default=300)
    s.add_argument("--cell-mem", default="6G", help="systemd-run MemoryMax per cell ('' to skip)")
    sc = sub.add_parser("scaling-cell")
    sc.add_argument("--mode", required=True)
    sc.add_argument("--K", type=int, required=True)
    sc.add_argument("--M", type=int, required=True)
    sc.add_argument("--b", type=int, default=32)
    sc.add_argument("--n-mc", type=int, default=128)
    sc.add_argument("--reps", type=int, default=3)
    args = p.parse_args()
    if args.stage == "scaling-cell":
        print(json.dumps(scaling_cell(args.mode, args.K, args.M, args.b, args.n_mc, args.reps)))
        return
    {"fit": stage_fit, "compare": stage_compare, "scaling": stage_scaling}[args.stage](args)


if __name__ == "__main__":
    main()
