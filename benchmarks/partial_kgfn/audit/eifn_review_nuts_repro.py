"""Audit check (issue 464): does a NUTS refit with the run's seed reproduce the cached draws?

Refits one node of one seed's initial design with ``mcmc_network.fit_saas_node`` and the seed
``mcmc_batch.fit_nodes`` used (100000 * seed - 100 + node), and compares the draws with
orc/results_followup/c_lpbf/init/seedN.json.

Run from the repo root:
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_nuts_repro 0 9
"""

from __future__ import annotations

import sys
import time

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_common import init_models, setup_lpbf
from benchmarks.partial_kgfn.mcmc_network import fit_saas_node, get_mcmc_samples


def main(seed: int, nodes: list[int]) -> None:
    prob = setup_lpbf()
    X, Y, saas = init_models(prob, seed)
    data = mb.NodeData(prob, X, Y)
    for k in nodes:
        t0 = time.perf_counter()
        m = fit_saas_node(data.tX[k], data.tY[k], warmup_steps=128, num_samples=64, thinning=8,
                          seed=100000 * seed - 100 + k)
        dt = time.perf_counter() - t0
        a, b = get_mcmc_samples(m), get_mcmc_samples(saas[k])
        diff = max(float((a[key] - b[key]).abs().max() / b[key].abs().max()) for key in a)
        print(f"seed {seed} node {k}: {dt:.1f} s, max relative difference from the cached draws {diff:.2e}; "
              f"noise draws refit {[round(v, 4) for v in a['noise'].tolist()]} cached {[round(v, 4) for v in b['noise'].tolist()]}",
              flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), [int(v) for v in sys.argv[2:]] or [9])
