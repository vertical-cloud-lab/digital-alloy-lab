"""Shared setup for the eifn_review_* audit checks (issue 464). Read-only on the results.

``setup_lpbf()`` points ``mcmc_batch`` at the LPBF network exactly as ``orc/step3.py`` does
(``install_problem`` with ``--problem lpbf``), reading the cached initial NUTS draws and the
optimum from ``orc/results_followup/c_lpbf``. Nothing is written there: ``init_models``
refuses to run if the cached fit is missing (``mcmc_batch.initial_fit`` would otherwise run
NUTS and write a new cache file).
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.orc import lpbf, step3  # noqa: F401  (step3: fit_map_node)

ROOT = Path(__file__).resolve().parents[1] / "orc" / "results_followup" / "c_lpbf"
ARGS = dict(n_init=16, warmup=128, samples=64, thinning=8, n_mc=64, restarts=4, raw=128, maxiter=100, q=1)


def setup_lpbf():
    mb.OUT = ROOT
    lpbf.install_lpbf(window=True)
    return mb.problem()


def run_args(**kw) -> argparse.Namespace:
    return argparse.Namespace(**{**ARGS, **kw})


def init_models(prob, seed: int):
    """``(X, Y, saas_models)`` of the cached initial fit of ``seed`` (aligned draws, M = 8)."""
    path = ROOT / "init" / f"seed{seed}.json"
    if not path.exists():
        raise FileNotFoundError(path)
    X, Y, models, _ = mb.initial_fit(prob, seed, run_args())
    return X, Y, models


def matern52(a: torch.Tensor, b: torch.Tensor, ls: torch.Tensor) -> torch.Tensor:
    d = torch.cdist(a / ls, b / ls)
    return (1 + math.sqrt(5) * d + 5 / 3 * d ** 2) * torch.exp(-math.sqrt(5) * d)


def log_marginal(tx: torch.Tensor, ty: torch.Tensor, hp: dict) -> float:
    """Exact log marginal likelihood of standardized ``ty`` at normalized ``tx`` for one
    hyperparameter set (Matern-5/2 ARD, constant mean, homoskedastic noise)."""
    lo, hi = tx.min(0).values, tx.max(0).values
    xn = (tx - lo) / (hi - lo)
    yn = (ty[:, 0] - ty.mean()) / ty.std()
    K = hp["outputscale"] * matern52(xn, xn, hp["lengthscale"]) + hp["noise"] * torch.eye(len(tx))
    mvn = torch.distributions.MultivariateNormal(hp["mean"].expand(len(tx)), covariance_matrix=K)
    return float(mvn.log_prob(yn))
