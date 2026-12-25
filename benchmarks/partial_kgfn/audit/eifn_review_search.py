"""Audit check (issue 464): does the published acquisition search find the acquisition's maximum?

At a rebuilt state of a published LPBF q = 1 run, the acquisition function is fixed (the run's
model, incumbent and 64 base samples, seed ``1000 * seed + step``). This runs the published
search on it (``mcmc_batch._opt``: 4 restarts from 128 raw samples, 100 L-BFGS-B iterations)
with several seeds for the raw samples, the run's own seed first, and reports the value each
search reaches on that same function, a 2048-sample reference value at each pick, and the true
objective there. A search that finds the maximum reaches the same value whatever its seed.

States: ``map SEED STEP`` (rebuilt from the file, deterministic fits), ``point SEED STEP`` (needs
the state cache of ``eifn_review_state.py``), and ``saas_on SEED STEP``: arm (a)'s model (all 8
draws) on the cached state of the (d) run, i.e. the same data and draws as ``point``.

Run from the repo root (about 2 minutes for a single-configuration model with 6 seeds):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_search map 0 9 --seeds 6
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_search point 0 4 --seeds 6
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_search saas_on 0 4 --seeds 2
"""

from __future__ import annotations

import json
import sys
import time

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_common import ROOT, init_models, run_args, setup_lpbf
from benchmarks.partial_kgfn.audit.eifn_review_state import load_state
from benchmarks.partial_kgfn.orc import lpbf
from benchmarks.partial_kgfn.orc.step3 import fit_map_node


def build(prob, kind: str, seed: int, b: int):
    if kind == "map":
        X0, _, _ = init_models(prob, seed)
        hist = json.loads((ROOT / "eifn" / "q1" / f"pending_map_seed{seed}.json").read_text())["history"]
        X = torch.cat([X0] + [torch.tensor(h["X"]) for h in hist[1:b]])
        data = mb.NodeData(prob, X, prob.evaluate(X))
        base = 100000 * seed - 100 if b == 1 else 100000 * seed + 100 * (b - 1)
        return X, [fit_map_node(data.tX[k], data.tY[k], seed=base + k) for k in range(prob.n_nodes)], hist
    X, _, saas, models, hist = load_state(prob, "point", seed, b)
    return X, (models if kind == "point" else list(saas)), hist


def main(kind: str, seed: int, b: int, n_seeds: int, first: int) -> None:
    prob = setup_lpbf()
    args = run_args()
    X, models, hist = build(prob, kind, seed, b)
    best_f = lpbf.incumbent(models, prob, X)
    net = mb.FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
    acq = mb.NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=1000 * seed + b)
    ref = mb.NetworkQLogEI(net, best_f=best_f, n_mc=2048, seed=555)
    x_file = torch.tensor(hist[b]["X"])
    note = f"file {hist[b]['best_f']:.5f}" if kind != "saas_on" else "the (d) run's file has another incumbent"
    print(f"{kind} seed {seed}, the state before step {b} ({X.shape[0]} points): best_f {best_f:.5f} ({note}); "
          f"best true evaluated {float(lpbf.true_final(prob, X).max()):.5f}")
    with torch.no_grad():
        print(f"  the published run's pick: acquisition {float(acq(x_file.unsqueeze(0))):8.3f}, reference "
              f"{float(ref(x_file.unsqueeze(0))):8.3f}, truth {float(lpbf.true_final(prob, x_file)):.4f}")
    vals, refs = [], []
    opt_seeds = ([1000 * seed + b] + list(range(1, 64)))[first:first + n_seeds]
    for s in opt_seeds:
        t0 = time.perf_counter()
        x = mb._opt(acq, prob, 1, args, s, sequential=True)
        with torch.no_grad():
            v, r = float(acq(x.unsqueeze(0))), float(ref(x.unsqueeze(0)))
        vals.append(v)
        refs.append(r)
        tag = " (the run's seed)" if s == 1000 * seed + b else ""
        print(f"  search seed {s:5d}{tag}: acquisition {v:8.3f}, reference {r:8.3f}, truth "
              f"{float(lpbf.true_final(prob, x)):.4f}, max |x - file| {float((x[0] - x_file[0]).abs().max()):.3f} "
              f"({time.perf_counter() - t0:.0f} s)", flush=True)
    v, r = torch.tensor(vals), torch.tensor(refs)
    print(f"  over {len(vals)} search seeds: acquisition value reached, max {float(v.max()):.3f}, min {float(v.min()):.3f}, "
          f"range {float(v.max() - v.min()):.2f} (a factor {float((v.max() - v.min()).exp()):.1f} in EI); reference at the "
          f"picks, range {float(r.max() - r.min()):.2f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    n = int(a[a.index("--seeds") + 1]) if "--seeds" in a else 6
    first = int(a[a.index("--first") + 1]) if "--first" in a else 0
    main(a[0], int(a[1]), int(a[2]), n, first)
