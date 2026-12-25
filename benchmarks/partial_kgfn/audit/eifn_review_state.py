"""Audit helper (issue 464): rebuild the state of a published (a) or (d) run before a step.

The data before step ``b`` are the initial design plus the recorded inputs of steps 1..b-1
(observations are a fixed function of the inputs), and the node models are the NUTS refits
``mcmc_batch.fit_nodes`` made after step b-1, with its seeds (100000 * seed + 100 * (b - 1) +
node). A NUTS refit with the run's seed reproduces the run's draws
(``eifn_review_nuts_repro.py``), so the rebuilt incumbent must equal the file's ``best_f``.

The draws are cached in ``eifn_review_state_<arm>_seed<S>_b<B>.json`` next to this file, a few
nodes per call, so that no call runs longer than about two minutes:

    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_state point 0 4 0 1 2 3 4
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_state point 0 4 5 6 7 8 9
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_common import ROOT, init_models, setup_lpbf
from benchmarks.partial_kgfn.mcmc_compare import saas_from_draws
from benchmarks.partial_kgfn.mcmc_network import fit_saas_node, get_mcmc_samples, point_estimate_model
from benchmarks.partial_kgfn.orc import lpbf

HERE = Path(__file__).resolve().parent
FILES = {"saas": "pending", "point": "pending_point"}


def state_path(arm: str, seed: int, b: int) -> Path:
    return HERE / f"eifn_review_state_{arm}_seed{seed}_b{b}.json"


def state_data(prob, arm: str, seed: int, b: int):
    """``(X, Y, history)``: the data before step ``b`` of the arm's published run."""
    X0, Y0, saas0 = init_models(prob, seed)
    hist = json.loads((ROOT / "eifn" / "q1" / f"{FILES[arm]}_seed{seed}.json").read_text())["history"]
    X = torch.cat([X0] + [torch.tensor(h["X"]) for h in hist[1:b]])
    Y = prob.evaluate(X)
    assert torch.equal(Y[:16], Y0)
    for i, h in enumerate(hist[1:b]):  # the recorded noisy yield strength of each step
        assert abs(float(Y[16 + i, 9]) - h["y_final"][0]) < 1e-12
    return X, Y, hist, saas0


def load_state(prob, arm: str, seed: int, b: int):
    """``(X, Y, saas_models, arm_models, history)`` of a cached state (all 10 nodes fitted)."""
    X, Y, hist, saas0 = state_data(prob, arm, seed, b)
    if b == 1:
        saas = list(saas0)
    else:
        rec = json.loads(state_path(arm, seed, b).read_text())
        data = mb.NodeData(prob, X, Y)
        saas = [saas_from_draws(data.tX[k], data.tY[k], {kk: torch.tensor(v) for kk, v in rec[str(k)].items()})
                for k in range(prob.n_nodes)]
    models = saas if arm == "saas" else [point_estimate_model(m) for m in saas]
    return X, Y, saas, models, hist


def main(arm: str, seed: int, b: int, nodes: list[int]) -> None:
    prob = setup_lpbf()
    X, Y, hist, _ = state_data(prob, arm, seed, b)
    data = mb.NodeData(prob, X, Y)
    path = state_path(arm, seed, b)
    rec = json.loads(path.read_text()) if path.exists() else {}
    for k in nodes:
        if str(k) in rec:
            continue
        t0 = time.perf_counter()
        m = fit_saas_node(data.tX[k], data.tY[k], warmup_steps=128, num_samples=64, thinning=8,
                          seed=100000 * seed + 100 * (b - 1) + k)
        rec[str(k)] = {kk: v.tolist() for kk, v in get_mcmc_samples(m).items()}
        path.write_text(json.dumps(rec))
        print(f"{arm} seed {seed} before step {b}: node {k} fitted on {data.tX[k].shape[0]} points in "
              f"{time.perf_counter() - t0:.0f} s", flush=True)
    if len(rec) == prob.n_nodes:
        _, _, _, models, _ = load_state(prob, arm, seed, b)
        best_f = lpbf.incumbent(models, prob, X)
        print(f"{arm} seed {seed} before step {b}: rebuilt best_f {best_f:.10f}, file {hist[b]['best_f']:.10f}, "
              f"difference {best_f - hist[b]['best_f']:.1e}")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), [int(v) for v in sys.argv[4:]] or list(range(10)))
