"""Shared pieces for the library-built reference planners (issue 655).

Truth, costs, starting data, budget and scoring come from the stored benchmark
(`../bofn_alloy.py`, `../policies.py`) unchanged, so every planner here starts from the
same five tested alloys and 32 CALPHAD results per seed, spends at most $100k of new money
through `bofn_alloy.Lab`, and is scored by the best alloy it has printed and tested.
"""

from __future__ import annotations

import json
import os
import sys
import time
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRELIM = HERE.parent
sys.path.insert(0, str(PRELIM))
sys.path.insert(0, str(HERE))

import torch  # noqa: E402

import policies  # noqa: E402
from bofn_alloy import AlloyTruth, COSTS  # noqa: E402

RESULTS = HERE / "results"
CKPT = HERE / "ckpt"
LOGS = HERE / "logs"


def initial(kappa, seed):
    truth = AlloyTruth(kappa)
    d, lab = policies.initial_data(truth, seed)
    return truth, d, lab


class run_record:
    """Rows in the stored runs' format (`spent`, `best_validated`, `action`, ...)."""

    def __init__(self, d):
        self.d = d
        self.rows = []

    def add(self, action, x=None, extra=None):
        best = max(v for _, v in self.d.full)
        row = {"spent": self.d.spent, "best_validated": best, "rec_printed": float("nan"), "rec": float("nan"), "action": action}
        if x is not None:
            row["x"] = [round(float(v), 6) for v in x]
        if extra:
            row.update(extra)
        self.rows.append(row)

    def result(self, kind, kappa, seed, budget):
        counts = {grp: sum(1 for g, _ in self.d.log if g == grp) for grp in COSTS}
        return {"kind": kind, "kappa": kappa, "seed": seed, "budget": budget, "rows": self.rows, "counts": counts}


def versions():
    import platform

    out = {"python": platform.python_version()}
    for mod in ("torch", "botorch", "gpytorch", "linear_operator", "ax", "numpy", "scipy", "pandas"):
        try:
            m = __import__(mod)
            out[mod] = getattr(m, "__version__", "?")
        except Exception:
            pass
    return out


def parse_seeds(s):
    out = []
    for part in s.split(","):
        lo, _, hi = part.partition("-")
        out += list(range(int(lo), int(hi or lo) + 1))
    return out


def _cell(args):
    kind, fn_module, fn_name, kappa, seed, budget = args
    warnings.filterwarnings("ignore")
    import logging

    logging.getLogger("ax").setLevel(logging.WARNING)
    torch.set_num_threads(1)
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    path = RESULTS / f"k{kappa:g}" / f"{kind}_s{seed}.json"
    if path.exists():
        return str(path), 0.0
    mod = __import__(fn_module)
    fn = getattr(mod, fn_name)
    LOGS.mkdir(parents=True, exist_ok=True)
    logf = open(LOGS / f"{kind}_k{kappa:g}_s{seed}.log", "w")

    def log(msg):
        logf.write(f"{time.strftime('%H:%M:%S')} {msg}\n")
        logf.flush()

    t0 = time.time()
    res = fn(kappa, seed, budget, ckpt_dir=CKPT / f"k{kappa:g}" / f"{kind}_s{seed}", log=log)
    res["wall_s"] = time.time() - t0
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(res))
    tmp.rename(path)
    logf.close()
    return str(path), res["wall_s"]


def run_cells(kind, fn, kappas, seeds, workers, budget=100_000.0):
    from multiprocessing import get_context

    jobs = [(kind, fn.__module__, fn.__name__, k, s, budget) for k in kappas for s in parse_seeds(seeds)]
    if workers <= 1:
        for j in jobs:
            p, w = _cell(j)
            print(f"{time.strftime('%H:%M:%S')} {p} {w:.0f}s", flush=True)
        return
    with get_context("spawn").Pool(workers, maxtasksperchild=1) as pool:
        for p, w in pool.imap_unordered(_cell, jobs):
            print(f"{time.strftime('%H:%M:%S')} {p} {w:.0f}s", flush=True)
