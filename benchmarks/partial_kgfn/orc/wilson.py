"""Greedy vs. joint q-batch EI for the SAAS function network (Wilson et al. 2018; issue 343, ORC).

Wilson, Hutter and Deisenroth (2018) show that greedy batch construction is within a
factor ``1 - 1/e`` of the best batch when the acquisition is a monotone submodular set
function and each greedy step is solved exactly. Two checks, on each seed's initial
SAAS fit (eight Sobol full evaluations, M = 8 NUTS draws per node, option (a)):

``discrete``: the exact setting of the bound. The network is sampled *jointly* at a
    fixed set of candidates (joint path samples under every configuration), so the
    sample-average qEI, ``mean over (sample, configuration) of max_{x in S} (f(x) -
    best)^+``, is a facility-location function: monotone and submodular. Greedy is
    computed exactly and the best batch by enumerating every subset, so the ratio is
    exact for this sample.
``continuous``: what BoTorch does. Greedy with MC pending points
    (``optimize_acqf(sequential=True)`` on ``NetworkQLogEI``) against joint optimization
    of all q points (``sequential=False``), each with 4, 16 and 64 restarts, plus a joint
    run started from the greedy batch. Every batch is scored with 4096 fresh QMC base
    samples. The bound assumes exact greedy steps, so the question is how often a finite
    number of restarts falls short of it.

Run from the code root::

    python -m benchmarks.partial_kgfn.orc.wilson --out out/wilson --init out/step3 --seed 0
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import time
from pathlib import Path

import torch

from benchmarks.partial_kgfn.batch import mcmc_batch as mb  # sets float64 and the thread count
from benchmarks.partial_kgfn.batch.mcmc_network import (
    FullyBayesianNetwork,
    NetworkQLogEI,
    draw_base_samples,
    network_qei_value,
    propagate,
)
from botorch.optim import optimize_acqf
from botorch.utils.sampling import draw_sobol_samples

BOUND = 1 - 1 / math.e


# ---------------------------------------------------------------------------
# Discrete, exact
# ---------------------------------------------------------------------------


def joint_improvements(net: FullyBayesianNetwork, prob, Xc: torch.Tensor, best_f: float,
                       n_samples: int, seed: int) -> torch.Tensor:
    """``(n_samples * C) x N`` improvements from joint network samples at ``Xc`` (``N x d``)."""
    K = prob.n_nodes
    g = torch.Generator().manual_seed(seed)
    z = torch.randn(n_samples, 1, 1, Xc.shape[0], K, generator=g, dtype=Xc.dtype)
    with torch.no_grad():
        s = propagate(net.node_models, prob.dag, prob.active_input_indices, Xc.unsqueeze(0), z,
                      model_batch_ndim=1)[:, 0, ..., -1]  # n x C x N
    imp = (s - best_f).clamp_min(0)
    return imp.reshape(-1, Xc.shape[0])


def set_value(I: torch.Tensor, idx) -> float:
    return float(I[:, list(idx)].max(dim=-1).values.mean())


def greedy_exact(I: torch.Tensor, q: int) -> tuple[list[int], list[float]]:
    chosen, cur = [], torch.zeros(I.shape[0], dtype=I.dtype)
    vals = []
    for _ in range(q):
        gains = torch.maximum(I, cur.unsqueeze(-1)).mean(0)
        if chosen:
            gains[chosen] = -1.0
        j = int(gains.argmax())
        chosen.append(j)
        cur = torch.maximum(cur, I[:, j])
        vals.append(float(cur.mean()))
    return chosen, vals


def best_subset(I: torch.Tensor, q: int, chunk: int = 4096) -> tuple[list[int], float, int]:
    """Exact maximum of the facility-location value over all ``q``-subsets."""
    N = I.shape[1]
    If = I.to(torch.float32)
    best, best_idx, n = -1.0, None, 0
    it = itertools.combinations(range(N), q)
    while True:
        block = list(itertools.islice(it, chunk))
        if not block:
            break
        idx = torch.tensor(block)
        v = If[:, idx].amax(dim=-1).mean(0)  # chunk
        j = int(v.argmax())
        n += len(block)
        if float(v[j]) > best:
            best, best_idx = float(v[j]), block[j]
    # re-score the winner in float64
    return list(best_idx), set_value(I, best_idx), n


def discrete_check(net, prob, best_f, seed, args) -> list[dict]:
    Xc_all = draw_sobol_samples(bounds=prob.bounds, n=args.n_cand, q=1, seed=7000 + seed).squeeze(-2)
    I_all = joint_improvements(net, prob, Xc_all, best_f, args.n_paths, seed=8000 + seed)
    ei = I_all.mean(0)
    out = []
    for q in args.q:
        n_c = args.n_cand if math.comb(args.n_cand, q) <= args.max_subsets else args.n_cand_large_q
        keep = ei.argsort(descending=True)[:n_c]  # the n_c candidates with the largest EI
        I = I_all[:, keep]
        t0 = time.perf_counter()
        g_idx, g_vals = greedy_exact(I, q)
        t_g = time.perf_counter() - t0
        t0 = time.perf_counter()
        o_idx, o_val, n_sub = best_subset(I, q)
        t_o = time.perf_counter() - t0
        g_val = g_vals[-1]
        rec = {"seed": seed, "q": q, "n_cand": n_c, "n_paths": args.n_paths, "configs": net.num_configs,
               "greedy": g_val, "greedy_steps": g_vals, "opt": o_val, "ratio": g_val / o_val if o_val > 0 else None,
               "ei_first": g_vals[0], "same_set": sorted(g_idx) == sorted(o_idx), "subsets": n_sub,
               "greedy_seconds": t_g, "opt_seconds": t_o, "nonzero_candidates": int((I.amax(0) > 0).sum())}
        out.append(rec)
        print(f"  discrete seed {seed} q {q}: greedy/opt {rec['ratio']}, same set {rec['same_set']}, "
              f"{n_sub} subsets in {t_o:.1f} s", flush=True)
    return out


# ---------------------------------------------------------------------------
# Continuous, with BoTorch's optimizer
# ---------------------------------------------------------------------------


def continuous_check(net, prob, best_f, seed, args) -> list[dict]:
    out = []
    K = prob.n_nodes
    for q in args.q:
        z_eval = draw_base_samples(args.eval_mc, q, K, seed=9000 + seed)
        z1 = draw_base_samples(args.eval_mc, 1, K, seed=9000 + seed)
        rec = {"seed": seed, "q": q, "n_mc": args.n_mc, "eval_mc": args.eval_mc}
        for R in args.restarts:
            acq = NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=seed)
            torch.manual_seed(seed)
            t0 = time.perf_counter()
            Xg, _ = optimize_acqf(acq, bounds=prob.bounds, q=q, num_restarts=R, raw_samples=32 * R,
                                  sequential=True, options={"maxiter": args.maxiter})
            tg = time.perf_counter() - t0
            acq = NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=seed)
            torch.manual_seed(seed + 1)
            t0 = time.perf_counter()
            Xj, _ = optimize_acqf(acq, bounds=prob.bounds, q=q, num_restarts=R, raw_samples=32 * R,
                                  options={"maxiter": args.maxiter})
            tj = time.perf_counter() - t0
            Xp, _ = optimize_acqf(acq, bounds=prob.bounds, q=q, num_restarts=1,
                                  batch_initial_conditions=Xg.detach().unsqueeze(0),
                                  options={"maxiter": args.maxiter})
            with torch.no_grad():
                vg = float(network_qei_value(net, Xg.detach().unsqueeze(0), best_f, z_eval))
                vj = float(network_qei_value(net, Xj.detach().unsqueeze(0), best_f, z_eval))
                vp = float(network_qei_value(net, Xp.detach().unsqueeze(0), best_f, z_eval))
                v1 = float(network_qei_value(net, Xg[:1].detach().unsqueeze(0), best_f, z1))
            rec[f"R{R}"] = {"greedy": vg, "joint": vj, "joint_from_greedy": vp, "ei_first": v1,
                            "greedy_seconds": tg, "joint_seconds": tj,
                            "X_greedy": Xg.tolist(), "X_joint": Xj.tolist()}
        best = max(max(rec[f"R{R}"]["joint"], rec[f"R{R}"]["joint_from_greedy"], rec[f"R{R}"]["greedy"])
                   for R in args.restarts)
        rec["best_any"] = best
        for R in args.restarts:
            rec[f"R{R}"]["ratio_to_best_any"] = rec[f"R{R}"]["greedy"] / best if best > 0 else None
        out.append(rec)
        print(f"  continuous seed {seed} q {q}: " + ", ".join(
            f"R{R} greedy/best {rec[f'R{R}']['ratio_to_best_any']:.3f}" for R in args.restarts), flush=True)
    return out


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--out", required=True)
    a.add_argument("--init", required=True, help="folder with init/seedN.json (the step 3 initial fits)")
    a.add_argument("--seed", type=int, required=True)
    a.add_argument("--q", type=int, nargs="+", default=[2, 3, 4])
    a.add_argument("--n-cand", type=int, default=128)
    a.add_argument("--n-cand-large-q", type=int, default=64)
    a.add_argument("--max-subsets", type=int, default=2_000_000)
    a.add_argument("--n-paths", type=int, default=512, help="joint samples per configuration")
    a.add_argument("--restarts", type=int, nargs="+", default=[4, 16, 64])
    a.add_argument("--n-mc", type=int, default=64)
    a.add_argument("--eval-mc", type=int, default=4096)
    a.add_argument("--maxiter", type=int, default=100)
    a.add_argument("--n-init", type=int, default=8)
    a.add_argument("--warmup", type=int, default=128)
    a.add_argument("--samples", type=int, default=64)
    a.add_argument("--thinning", type=int, default=8)
    a.add_argument("--parts", nargs="+", default=["discrete", "continuous"])
    args = a.parse_args()
    mb.OUT = Path(args.init)
    prob = mb.problem()
    X, Y, models, _ = mb.initial_fit(prob, args.seed, args)
    best_f = float(Y[:, -1].max())
    net = FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for part in args.parts:
        t0 = time.perf_counter()
        recs = (discrete_check if part == "discrete" else continuous_check)(net, prob, best_f, args.seed, args)
        path = out / f"{part}_seed{args.seed}.json"
        path.write_text(json.dumps({"part": part, "seed": args.seed, "best_f": best_f, "bound": BOUND,
                                    "seconds": time.perf_counter() - t0,
                                    "settings": {k: v for k, v in vars(args).items() if k not in ("out", "init")},
                                    "records": recs}))
        print(f"wrote {path.name} in {time.perf_counter() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
