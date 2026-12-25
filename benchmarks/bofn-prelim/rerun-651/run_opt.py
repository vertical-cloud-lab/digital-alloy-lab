"""Run (planner x kappa x seed) cells of the optimized planners in parallel; one JSON per cell, resumable.

    python run_opt.py --kappas 1.0 --seeds 0-19 --kinds pkgfn eifn tiered ei random

Results go to results-opt/k<kappa>/<kind>_s<seed>.json (every purchase, spend, score,
and every iteration's acquisition values and chosen point); model checkpoints
(data + fitted GP hyperparameters) every 5 iterations to ckpt/k<kappa>/<kind>_s<seed>/.
"""

import argparse
import json
import os
import sys
import time
import warnings
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))


def cell(args):
    kind, kappa, seed, budget, out, ckpt = args
    warnings.filterwarnings("ignore")
    import torch

    torch.set_num_threads(1)
    from policies_opt import run

    path = Path(out) / f"k{kappa:g}" / f"{kind}_s{seed}.json"
    if path.exists():
        return str(path), 0.0
    t0 = time.time()
    cdir = Path(ckpt) / f"k{kappa:g}" / f"{kind}_s{seed}" if ckpt else None
    res = run(kind, kappa, seed, budget, ckpt_dir=cdir)
    res["wall_s"] = time.time() - t0
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(res))
    tmp.rename(path)
    return str(path), res["wall_s"]


def parse_seeds(s):
    out = []
    for part in s.split(","):
        lo, _, hi = part.partition("-")
        out += list(range(int(lo), int(hi or lo) + 1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kappas", nargs="+", type=float, default=[1.0])
    ap.add_argument("--seeds", default="0-19")
    ap.add_argument("--kinds", nargs="+", default=["pkgfn", "pkgfn_free", "eifn_reuse", "eifn", "ei", "tiered", "tiered_naive", "random"])
    ap.add_argument("--budget", type=float, default=100_000)
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--out", default=str(HERE / "results-opt"))
    ap.add_argument("--ckpt", default=str(HERE / "ckpt"))
    ap.add_argument("--kind-major", action="store_true", help="queue all seeds of the first kind before the next kind")
    a = ap.parse_args()
    if a.kind_major:
        jobs = [(k, kap, s, a.budget, a.out, a.ckpt) for kap in a.kappas for k in a.kinds for s in parse_seeds(a.seeds)]
    else:
        jobs = [(k, kap, s, a.budget, a.out, a.ckpt) for kap in a.kappas for s in parse_seeds(a.seeds) for k in a.kinds]
    with Pool(a.workers, maxtasksperchild=1) as pool:
        for path, wall in pool.imap_unordered(cell, jobs):
            print(f"{time.strftime('%H:%M:%S')} {path} {wall:.0f}s", flush=True)


if __name__ == "__main__":
    main()
