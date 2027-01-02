"""Are MC pending points hard to optimize late in a run? A gradient check (issue 343).

``batch_check.py`` found that, late in EIFN runs, sequential greedy with MC pending points
returns batches with a fraction of the qEI of fantasy-model batches built at the same state,
although both maximize the same function, and that 4x the restarts recovers part of the gap.
A candidate explanation: qLogEI over ``[x, X_pending]`` takes the log after the max over the
batch, so wherever a pending point's improvement dominates x's in every sample, the value
hardly changes with x and its gradient vanishes; L-BFGS-B then stops where it starts. The
fantasy version takes the log of x's own expected improvement over each fantasy's raised
incumbent, so it keeps LogEI's informative gradients.

Another: the pending version estimates x's small marginal value, qEI([x, x1]) - EI(x1), from
the same 64 joint samples in which x1 mostly wins, while the fantasy version conditions on
x1's outcome (8 fantasies x 64 samples), which removes that part of the variance.

At the same late state as ``batch_check.py`` (after 16 full evaluations of the seed's first
MC-pending run), with x1 the shared first point of the batch, this compares, for the second
point: the gradients of both acquisition functions at 128 Sobol points, and what L-BFGS-B
(BoTorch's ``gen_candidates_scipy``) does from the best 4 of them: how far it moves and how
much it gains. Both second points are then scored by qEI([x1, x2]) with 4096 shared samples.

Then it builds two more full q-point batches with corrected MC pending points, scored with
``batch_check.py``'s 4096 samples for that state (so they compare with its fantasy batch):

- ``pending_mc512``: 512 MC samples instead of 64 (tests the variance explanation);
- ``pending_local``: the run's 64 samples and 4 restarts, but the raw samples add 16
  Gaussian perturbations (sd 0.05) around each of the 4 best observed points and each
  pending point, and the restarts are the best 4 raw samples (tests the starting points).

Run from the repo root::

    python -m benchmarks.partial_kgfn.orc.grad_check --root out/step3 --out out/grad_check --seed 0 --q 4
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from argparse import Namespace
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.batch import mcmc_batch as mb  # noqa: E402  (sets dtype and threads)
from botorch.generation.gen import gen_candidates_scipy  # noqa: E402
from botorch.utils.sampling import draw_sobol_samples  # noqa: E402

EVALS_LATE = 16


def grads(acq, X: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    X = X.clone().requires_grad_(True)
    v = acq(X)
    (g,) = torch.autograd.grad(v.sum(), X)
    return v.detach(), g.reshape(X.shape[0], -1).abs().max(dim=-1).values


def climb(acq, starts: torch.Tensor, prob) -> dict:
    with torch.no_grad():
        v0 = acq(starts)
    t0 = time.perf_counter()
    X, v = gen_candidates_scipy(starts, acq, lower_bounds=prob.bounds[0], upper_bounds=prob.bounds[1],
                                options={"maxiter": 100})
    dt = time.perf_counter() - t0
    moved = (X - starts).reshape(starts.shape[0], -1).norm(dim=-1)
    return {"moved": moved.tolist(), "gain": (v.detach() - v0).tolist(), "value": v.detach().tolist(),
            "seconds": dt, "best": X[v.argmax()].detach()}


def pending_local(net, prob, best_f, x1, X_best, q, args, s) -> torch.Tensor:
    """Sequential greedy with MC pending points, with raw samples that include perturbations
    of the best observed points and of the points picked so far."""
    d = prob.bounds.shape[-1]
    g = torch.Generator().manual_seed(s + 5)
    picked = [x1]
    for i in range(1, q):
        acq = mb.NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=s)
        acq.set_X_pending(torch.cat(picked))
        sob = draw_sobol_samples(bounds=prob.bounds, n=args.raw, q=1, seed=s + 100 + i).squeeze(-2)
        centers = torch.cat([X_best, torch.cat(picked)])
        loc = centers.repeat_interleave(16, 0) + 0.05 * torch.randn(centers.shape[0] * 16, d, generator=g,
                                                                     dtype=centers.dtype)
        raw = torch.cat([sob, loc.clamp(prob.bounds[0], prob.bounds[1])]).unsqueeze(-2)
        with torch.no_grad():
            v = acq(raw)
        starts = raw[v.topk(args.restarts).indices]
        Xc, val = gen_candidates_scipy(starts, acq, lower_bounds=prob.bounds[0], upper_bounds=prob.bounds[1],
                                       options={"maxiter": args.maxiter})
        picked.append(Xc[val.argmax()].reshape(1, -1).detach())
    return torch.cat(picked)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--q", type=int, required=True)
    a = p.parse_args()
    torch.set_num_threads(1)
    root, out = Path(a.root), Path(a.out)
    dest = out / f"q{a.q}_seed{a.seed}.json"
    if dest.exists():
        print(f"skip {dest} (exists)")
        return
    mb.OUT = root
    run = json.loads((root / "eifn" / f"q{a.q}" / f"pending_seed{a.seed}.json").read_text())
    args = Namespace(**run["settings"])
    prob = mb.problem()
    K, seed, q = prob.n_nodes, a.seed, a.q
    X0, _, _, _ = mb.initial_fit(prob, seed, args)
    b = EVALS_LATE // q + 1
    X = torch.cat([X0] + [torch.tensor(run["history"][j]["X"], dtype=torch.double) for j in range(1, b)])
    Y = prob.evaluate(X)
    data = mb.NodeData(prob, X, Y)
    models = [None] * K
    mb.fit_nodes(data, range(K), models, args, seed, batch=b - 1)
    best_f = float(Y[:, -1].max())
    s = 1000 * seed + b
    net = mb.FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
    acq1 = mb.NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=s)
    x1 = mb._opt(acq1, prob, 1, args, s)  # the first point, shared by both methods
    pend = mb.NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=s)
    pend.set_X_pending(x1)
    fm, smp = mb.fantasize_network(models, prob.dag, prob.active_input_indices, x1,
                                   num_fantasies=args.fantasies, seed=s + 7)
    inc = torch.maximum(torch.tensor(best_f), smp[..., -1].max(dim=-1).values)
    fant = mb.FantasyNetworkLogEI(fm, prob.dag, prob.active_input_indices, best_f=inc, n_mc=args.n_mc, seed=s)
    Xr = draw_sobol_samples(bounds=prob.bounds, n=128, q=1, seed=s + 1)
    z = mb.draw_base_samples(4096, 2, K, seed=s + 3)
    res = {"seed": seed, "q": q, "batch": b, "best_f": best_f, "x1": x1.tolist()}
    for name, acq in (("pending", pend), ("fantasy", fant)):
        v, gmax = grads(acq, Xr)
        top = v.topk(4).indices
        c = climb(acq, Xr[top], prob)
        with torch.no_grad():
            qei = float(mb.network_qei_value(net, torch.cat([x1, c["best"].reshape(1, -1)]).unsqueeze(0), best_f, z))
        res[name] = {"grad_inf_norm": gmax.tolist(), "value": v.tolist(),
                     "frac_grad_below_1e-5": float((gmax < 1e-5).double().mean()),
                     "frac_grad_below_1e-3": float((gmax < 1e-3).double().mean()),
                     "climb": {k: v2 for k, v2 in c.items() if k != "best"}, "x2": c["best"].tolist(), "qei_pair": qei}
        print(f"seed {seed} q {q} {name}: grad < 1e-5 at {res[name]['frac_grad_below_1e-5']:.2f} of raw points, "
              f"median move {torch.tensor(c['moved']).median():.3f}, qEI pair {qei:.3e}", flush=True)
    # full batches: more MC samples, and starts near the incumbent and the pending points
    zq = mb.draw_base_samples(4096, q, K, seed=100 * seed + b)  # batch_check.py's samples for this state
    aa = Namespace(**vars(args))
    aa.n_mc = 512
    t0 = time.perf_counter()
    Xm = mb.eifn_batch(models, prob, best_f, "pending", aa, seed=s, diag=None)
    tm = time.perf_counter() - t0
    t0 = time.perf_counter()
    Xl = pending_local(net, prob, best_f, x1, X[Y[:, -1].topk(4).indices], q, args, s)
    tl = time.perf_counter() - t0
    with torch.no_grad():
        for name, Xb, dt in (("pending_mc512", Xm, tm), ("pending_local", Xl, tl)):
            res[name] = {"X": Xb.tolist(), "seconds": dt,
                         "qei": float(mb.network_qei_value(net, Xb.unsqueeze(0), best_f, zq))}
    print(f"seed {seed} q {q}: batch qEI pending 512 MC {res['pending_mc512']['qei']:.3e}, pending local starts "
          f"{res['pending_local']['qei']:.3e}", flush=True)
    out.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(json.dumps(res))
    tmp.replace(dest)
    print(f"wrote {dest}", flush=True)


if __name__ == "__main__":
    main()
