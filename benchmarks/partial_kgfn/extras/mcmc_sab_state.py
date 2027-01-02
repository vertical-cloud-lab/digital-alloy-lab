"""Same-state check: do ``sample_around_best``'s starts find batches as good as the local starts'?

Issue 343. At the late state of ``orc/batch_check.py`` and ``orc/grad_check.py`` (after 16
full evaluations of a seed's first MC-pending run at that q,
``orc/results/step3/eifn/q*/pending_seed*.json``), this rebuilds the run's node models with
the run's NUTS seeds, then builds the next batch with MC pending points four ways, with the
run's settings (64 MC samples, 4 restarts, 128 raw samples) and seed:

- ``default``: BoTorch's sequential greedy with its default starts (the corrected qLogEI);
- ``local``: ``greedy_batch_local_starts`` (``--local-starts``);
- ``sab_s001`` and ``sab_s025``: BoTorch's sequential greedy with ``sample_around_best`` at
  sigma 1e-3 and 0.025 (``--sample-around-best``).

Each batch is scored by what they all maximize, its qEI on the SAAS network (aligned draws)
with ``batch_check.py``'s 4096 QMC samples for that state, and by the true value of its best
point. The run's own batch at that state (``old_pending``) is scored the same way, so the
rebuilt state can be compared with ORC's ``batch_check`` record of it, and so is its first batch
at the first state (``early``: the committed initial fit, no refit), which checks the scoring
across machines. ``--early-only`` adds that check to a record written without it.

Run from the repo root (reads the initial fits copied by ``mcmc_sab_hosted.sh``)::

    python -m benchmarks.partial_kgfn.extras.mcmc_sab_state --seed 0 --q 4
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

HERE = Path(__file__).resolve().parents[1]  # benchmarks/partial_kgfn, one up from extras/
ORC = HERE / "orc" / "results"
ROOT = HERE / "results" / "mcmc_batch" / "sample_around_best"
EVALS_LATE = 16
METHODS = {
    "default": {},
    "local": {"local_starts": True, "local_first": False},
    "sab_s001": {"sample_around_best": True, "sab_sigma": 1e-3},
    "sab_s025": {"sample_around_best": True, "sab_sigma": 0.025},
}


def min_distance(X: torch.Tensor) -> float:
    d = torch.cdist(X, X)
    return float(d[torch.triu(torch.ones_like(d, dtype=torch.bool), 1)].min())


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--q", type=int, required=True)
    p.add_argument("--n-score", type=int, default=4096)
    p.add_argument("--methods", nargs="+", default=list(METHODS))
    p.add_argument("--early-only", action="store_true", help="add the first-state check to an existing record")
    a = p.parse_args()
    dest = ROOT / "state" / f"q{a.q}_seed{a.seed}.json"
    if dest.exists() and not a.early_only:
        print(f"skip {dest} (exists)")
        return
    mb.OUT = ROOT  # the copied initial fits and optimum.json
    run = json.loads((ORC / "step3" / "eifn" / f"q{a.q}" / f"pending_seed{a.seed}.json").read_text())
    args = Namespace(**run["settings"])
    prob = mb.problem()
    f_star = mb.optimum(prob)["f"]
    K, seed, q = prob.n_nodes, a.seed, a.q
    X0, Y0, init_models, _ = mb.initial_fit(prob, seed, args)
    hist = run["history"]
    bc = ORC / "batch_check" / f"q{q}_seed{seed}.json"
    bc_states = json.loads(bc.read_text())["states"] if bc.exists() else []

    def orc_qei(batch: int):
        st = [s for s in bc_states if s["batch"] == batch]
        return st[0]["old_pending"]["qei"] if st else None

    # the first state: the committed initial fit (no refit), the run's first batch, batch_check's samples
    net0 = FullyBayesianNetwork(init_models, prob.dag, prob.active_input_indices, mode="aligned")
    with torch.no_grad():
        early = {"qei": float(network_qei_value(net0, torch.tensor(hist[1]["X"], dtype=torch.double).unsqueeze(0),
                                                float(Y0[:, -1].max()), draw_base_samples(a.n_score, q, K, seed=100 * seed + 1))),
                 "orc_qei": orc_qei(1)}
    if a.early_only:
        res = json.loads(dest.read_text())
        res["early"] = early
        dest.write_text(json.dumps(res))
        print(f"early check added to {dest.name}: qEI {early['qei']:.9e} here, {early['orc_qei']} on ORC", flush=True)
        return
    b = EVALS_LATE // q + 1
    X = torch.cat([X0] + [torch.tensor(hist[j]["X"], dtype=torch.double) for j in range(1, b)])
    Y = prob.evaluate(X)
    data = mb.NodeData(prob, X, Y)
    models = [None] * K
    t0 = time.perf_counter()
    mb.fit_nodes(data, range(K), models, args, seed, batch=b - 1)  # as run_eifn after batch b - 1
    fit_s = time.perf_counter() - t0
    best_f = float(Y[:, -1].max())
    net = FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
    z = draw_base_samples(a.n_score, q, K, seed=100 * seed + b)  # batch_check.py's samples

    def score(Xb: torch.Tensor, dt: float) -> dict:
        with torch.no_grad():
            v = float(network_qei_value(net, Xb.unsqueeze(0), best_f, z))
            y = prob.evaluate(Xb)[:, -1]
        return {"qei": v, "seconds": dt, "X": Xb.tolist(), "min_distance": min_distance(Xb),
                "regret_best_in_batch": f_star - float(y.max())}

    rows = {"old_pending": score(torch.tensor(hist[b]["X"], dtype=torch.double), 0.0)}
    for name in a.methods:
        aa = copy.copy(args)
        aa.local_starts, aa.local_first, aa.sample_around_best, aa.sab_sigma = False, False, False, 1e-3
        for k, v in METHODS[name].items():
            setattr(aa, k, v)
        t1 = time.perf_counter()
        Xb = mb.eifn_batch(models, prob, best_f, "pending", aa, seed=1000 * seed + b, diag=None, X_obs=X, Y_obs=Y)
        rows[name] = score(Xb, time.perf_counter() - t1)
        print(f"seed {seed} q {q}: {name} qEI {rows[name]['qei']:.3e} in {rows[name]['seconds']:.1f} s", flush=True)
    orc_old = orc_qei(b)
    res = {"seed": seed, "q": q, "batch": b, "n_evals": X.shape[0], "best_f": best_f, "f_star": f_star,
           "fit_seconds": fit_s, "n_score": a.n_score, "orc_old_pending_qei": orc_old, "early": early, **rows,
           "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
           "threads": torch.get_num_threads()}
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(json.dumps(res))
    tmp.replace(dest)
    print(f"wrote {dest.relative_to(HERE)} (old pending qEI {rows['old_pending']['qei']:.6e} here, "
          f"{orc_old if orc_old is None else f'{orc_old:.6e}'} on ORC)", flush=True)


if __name__ == "__main__":
    main()
