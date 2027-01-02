"""Why did fantasy models beat MC pending points late in the first EIFN runs? A same-state check (issue 343).

In theory, sequential greedy with MC pending points and with fantasy models maximize the
same function at every step (the tower property; the step 3 runs check it numerically on
each first batch). Yet late in the first step 3 runs, fantasy batches led to lower regret.
Those runs used a ``NetworkQLogEI`` that smoothed the max over the q points in output units,
which adds up to ``tau_max log q`` to the improvement and so rewards a candidate close to a
pending point; PR 381 now smooths it in log space, as BoTorch's qLogEI does.

This script holds the state fixed and compares the batches themselves. For one seed and q,
at two states of that seed's first MC-pending run (before its first batch, and after 16 full
evaluations, cost 1680), it rebuilds the run's node models (the cached initial fit, or a
refit with the run's NUTS seeds, which gives the same draws), then compares four batches:

- ``old_pending``: the batch the run chose there (MC pending points, max smoothed in output
  units);
- ``pending``: MC pending points with the corrected acquisition, the run's settings and seed;
- ``fantasy``: fantasy models, the same settings and seed (not affected by the change);
- ``pending_r16``: corrected MC pending points with 4x the restarts and raw samples (16, 512).

Every batch is scored by what all of them try to maximize: the batch's qEI on the SAAS
network (aligned draws) with the same 4096 QMC samples, and by the true value of its best
point.

Run from the repo root::

    python -m benchmarks.partial_kgfn.orc.batch_check --root out/step3 --out out/batch_check --seed 0 --q 4
"""

from __future__ import annotations

import argparse
import copy
import json
import resource
import sys
import time
from argparse import Namespace
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.batch import mcmc_batch as mb  # noqa: E402  (sets dtype and threads)
from benchmarks.partial_kgfn.batch.mcmc_network import (  # noqa: E402
    FullyBayesianNetwork,
    draw_base_samples,
    network_qei_value,
)

EVALS_LATE = 16  # the late state: after 16 full evaluations (cost 560 + 1120 = 1680)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", required=True, help="the step 3 out folder (init fits, optimum, eifn runs)")
    p.add_argument("--out", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--q", type=int, required=True)
    p.add_argument("--n-score", type=int, default=4096)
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
    f_star = mb.optimum(prob)["f"]
    K, seed, q = prob.n_nodes, a.seed, a.q
    X0, Y0, init_models, _ = mb.initial_fit(prob, seed, args)
    hist = run["history"]
    states = []
    for b in (1, EVALS_LATE // q + 1):
        Xs = [X0] + [torch.tensor(hist[j]["X"], dtype=torch.double) for j in range(1, b)]
        X = torch.cat(Xs)
        Y = prob.evaluate(X)
        data = mb.NodeData(prob, X, Y)
        t0 = time.perf_counter()
        if b == 1:
            models = list(init_models)
        else:  # run_eifn refits every node after each batch, with batch = the batch just evaluated
            models = [None] * K
            mb.fit_nodes(data, range(K), models, args, seed, batch=b - 1)
        fit_s = time.perf_counter() - t0
        best_f = float(Y[:, -1].max())
        net = FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
        z = draw_base_samples(a.n_score, q, K, seed=100 * seed + b)
        rows = {}
        for name, method, restarts, raw in (("old_pending", None, None, None),
                                            ("pending", "pending", args.restarts, args.raw),
                                            ("fantasy", "fantasy", args.restarts, args.raw),
                                            ("pending_r16", "pending", 16, 512)):
            t1 = time.perf_counter()
            if method is None:  # the run's own batch at this state
                Xb = torch.tensor(hist[b]["X"], dtype=torch.double)
            else:
                aa = copy.copy(args)
                aa.restarts, aa.raw = restarts, raw
                Xb = mb.eifn_batch(models, prob, best_f, method, aa, seed=1000 * seed + b, diag=None)
            dt = time.perf_counter() - t1
            with torch.no_grad():
                v = float(network_qei_value(net, Xb.unsqueeze(0), best_f, z))
                y = prob.evaluate(Xb)[:, -1]
            rows[name] = {"qei": v, "seconds": dt, "X": Xb.tolist(),
                          "regret_best_in_batch": f_star - float(y.max()),
                          "regret_after": f_star - max(best_f, float(y.max()))}
        states.append({"batch": b, "n_evals": X.shape[0], "best_f": best_f, "fit_seconds": fit_s, **rows})
        print(f"seed {seed} q {q} state b={b}: qEI old pending {rows['old_pending']['qei']:.3e}, pending "
              f"{rows['pending']['qei']:.3e}, fantasy {rows['fantasy']['qei']:.3e}, pending r16 "
              f"{rows['pending_r16']['qei']:.3e}", flush=True)
    res = {"seed": seed, "q": q, "f_star": f_star, "n_score": a.n_score, "states": states,
           "settings": {k: v for k, v in vars(args).items() if k != "out"},
           "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024}
    out.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(json.dumps(res))
    tmp.replace(dest)
    print(f"wrote {dest}", flush=True)


if __name__ == "__main__":
    main()
