"""Reproduce one of the authors' own examples: GPs-1 (Buathong et al. 2024, Appendix D.7) with their code.

Runs `partial_kgfn.run_one_trial` exactly as their `experiments/GPs1_runner.py` does (costs 1 and 49,
2d+1 initial designs, metrics obs_val and pos_mean), with one change: `impose_assump=True`. The runner
hard-codes `impose_assump=False`, and in that mode their pKGFN optimizer needs `parent_bounds`, which
`GPs1` sets to None, so pKGFN crashes as shipped (TypeError in discrete_kgfn_optim.py, line 162). The
upstream-downstream restriction is also the mode the alloy network needs.

    cd /tmp/upstream/partial_kgfn && /tmp/pkgfn-venv/bin/python <this file> --algos pKGFN EIFN Random --trials 0-2 --budget 200
"""
import argparse
import logging
import sys
import warnings

import torch

sys.path.insert(0, ".")
warnings.filterwarnings("ignore")
torch.set_default_dtype(torch.float64)
from botorch.acquisition.objective import GenericMCObjective  # noqa: E402
from partial_kgfn.run_one_trial import run_one_trial  # noqa: E402
from partial_kgfn.test_functions.GPs1 import GPs1  # noqa: E402

logging.getLogger("botorch").setLevel(logging.INFO)

ap = argparse.ArgumentParser()
ap.add_argument("--algos", nargs="+", default=["pKGFN", "EIFN", "Random"])
ap.add_argument("--trials", default="0-2")
ap.add_argument("--budget", type=int, default=200)
a = ap.parse_args()
lo, _, hi = a.trials.partition("-")
torch.set_num_threads(1)
for trial in range(int(lo), int(hi or lo) + 1):
    for algo in a.algos:
        problem = GPs1(node_costs=[1, 49])
        run_one_trial(problem_name="GPs1", problem=problem, algo=algo, trial=trial, metrics=["obs_val", "pos_mean"],
                      n_init_evals=2 * problem.dim + 1, budget=a.budget, objective=GenericMCObjective(lambda Y: Y[..., -1]),
                      noisy=False, impose_assump=True)
        print("finished", algo, trial, flush=True)
