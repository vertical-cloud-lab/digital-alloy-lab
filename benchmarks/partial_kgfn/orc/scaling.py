"""Runtime and memory of options (a)-(e) as MCMC draws and DAG depth grow (issue 343, ORC).

Extends the hosted run's scaling stage (``mcmc_compare.py scaling``) to M = 8..256 draws
and K = 2..6 chain nodes, with ORC-sized memory caps. Each cell is one forward and
backward pass of the network qLogEI (``mcmc_compare.scaling_cell``: 32 candidates, 128
base samples, synthetic SAAS draws on a chain DAG), timed as the median of three repeats
after a warm-up, in its own process with one thread and an address-space cap
(``RLIMIT_AS``), so a cell that runs out of memory is recorded as failed and the driver
carries on. Run from the code root::

    python -m benchmarks.partial_kgfn.orc.scaling --out out/scaling --draws 64 --nodes 2 3 4 5 6
"""

from __future__ import annotations

import argparse
import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

MODES = ["aligned", "per_sample", "moment", "point", "outer"]


def run_cell(mode: str, K: int, M: int, args) -> dict:
    cmd = [sys.executable, "-m", "benchmarks.partial_kgfn.batch.mcmc_compare", "scaling-cell", "--mode", mode,
           "--K", str(K), "--M", str(M), "--b", str(args.b), "--n-mc", str(args.n_mc), "--reps", str(args.reps)]
    cap = int(args.cell_mem_gb * 2**30)

    def limit():  # runs in the child before exec
        resource.setrlimit(resource.RLIMIT_AS, (cap, cap))

    env = dict(os.environ, OMP_NUM_THREADS=str(args.threads), MKL_NUM_THREADS=str(args.threads))
    t0 = time.perf_counter()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=args.cell_timeout,
                           preexec_fn=limit, env=env)
        line = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
        if line:
            r = json.loads(line[-1])
        else:
            err = (p.stderr or "").strip().splitlines()
            r = {"mode": mode, "K": K, "M": M, "failed": f"exit {p.returncode}: " + (err[-1][-200:] if err else ""),
                 "memory_cap_gb": args.cell_mem_gb}
    except subprocess.TimeoutExpired:
        r = {"mode": mode, "K": K, "M": M, "failed": f"timeout {args.cell_timeout} s"}
    r.update({"threads": args.threads, "cell_wall_seconds": time.perf_counter() - t0})
    return r


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--out", required=True)
    a.add_argument("--draws", type=int, nargs="+", default=[8, 16, 32, 64, 128, 256])
    a.add_argument("--nodes", type=int, nargs="+", default=[2, 3, 4, 5, 6])
    a.add_argument("--modes", nargs="+", default=MODES)
    a.add_argument("--b", type=int, default=32)
    a.add_argument("--n-mc", type=int, default=128)
    a.add_argument("--reps", type=int, default=3)
    a.add_argument("--threads", type=int, default=1)
    a.add_argument("--max-outer", type=int, default=2**15, help="skip (e) beyond this many configurations")
    a.add_argument("--cell-mem-gb", type=float, default=100.0)
    a.add_argument("--cell-timeout", type=int, default=1800)
    args = a.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for M in args.draws:
        path = out / f"scaling_M{M}.jsonl"
        done = set()
        if path.exists():
            for ln in path.read_text().splitlines():
                r = json.loads(ln)
                done.add((r["mode"], r["K"], r["M"]))
        for K in args.nodes:
            for mode in args.modes:
                if (mode, K, M) in done:
                    continue
                if mode == "outer" and M ** K > args.max_outer:
                    r = {"mode": mode, "K": K, "M": M, "configs": M ** K, "skipped": f"M**K > {args.max_outer}"}
                else:
                    r = run_cell(mode, K, M, args)
                with path.open("a") as fh:
                    fh.write(json.dumps(r) + "\n")
                print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()
