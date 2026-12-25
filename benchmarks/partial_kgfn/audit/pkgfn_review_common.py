"""Shared helpers for the pKGFN review scripts (``pkgfn_review_*.py``, issue 464 audit).

Nothing here writes to the repo. Run the scripts from the repo root with one thread, e.g.::

    OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python -W ignore -m benchmarks.partial_kgfn.audit.pkgfn_review_<name>
"""

from __future__ import annotations

import gzip
import json
import re
from pathlib import Path
from types import SimpleNamespace

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.orc.lpbf import install_lpbf

HERE = Path(__file__).resolve().parent
ORC = HERE.parent / "orc"
C_OUT = ORC / "results_followup" / "c_lpbf"  # C's initial fits and optimum (every arm's start)
PK = ORC / "results_pkgfn"

# the long (a) arm's settings, as its result files record them
ARGS = dict(n_init=16, warmup=128, samples=64, thinning=8, q=1, evals=24, fantasies=8, n_cand=16,
            grid=128, inner_local=128, sab_sigma=0.025, window_draws=16, chunk=2, rec_starts=3,
            kg_reweight=False, atomization_cost=200.0, max_batches=1000, max_seconds=172800.0)


def args(**kw) -> SimpleNamespace:
    return SimpleNamespace(**{**ARGS, **kw})


def lpbf_state(seed: int):
    """The state every arm of ``seed`` starts from: problem, design, noisy observations, the
    cached initial NUTS models, and f*."""
    install_lpbf(window=True)
    mb.OUT = C_OUT
    prob = mb.problem()
    X, Y, models, _ = mb.initial_fit(prob, seed, args())
    f_star = json.loads((C_OUT / "optimum.json").read_text())["f"]
    return prob, X, Y, models, f_star


def load(path: Path) -> dict:
    b = Path(path).read_bytes()
    return json.loads(gzip.decompress(b) if str(path).endswith(".gz") else b)


def long_runs() -> dict[int, dict]:
    """The 48 full-budget pKGFN (a) runs the tables use: 25 finished in 16444610, 23 resumed."""
    out = {}
    for pat, root in (("pending_long_seed*.json.gz", PK / "pk_lpbf"), ("pending_long4_seed*.json.gz", PK / "resume" / "pk_lpbf")):
        for f in sorted((root / "pkgfn" / "q1").glob(pat)):
            s = int(re.search(r"seed(\d+)", f.name).group(1))
            assert s not in out
            out[s] = load(f)
    return out


def eifn_runs(which: str = "sab") -> dict[int, dict]:
    root = PK / "pk_lpbf" / "eifn" / "q1" if which == "sab" else C_OUT / "eifn" / "q1"
    name = "pending_sab_s025_seed*.json*" if which == "sab" else "pending_seed*.json*"
    return {int(re.search(r"seed(\d+)", f.name).group(1)): load(f) for f in sorted(root.glob(name))}


def gmean(v) -> float:
    t = torch.as_tensor(list(v), dtype=torch.double).clamp_min(1e-6)
    return float(10 ** t.log10().mean())
