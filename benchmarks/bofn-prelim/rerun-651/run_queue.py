"""Claim-based work queue for the optimized planners: run several of these side by side.

    python run_queue.py --queue queue.txt --log logs/queue_w1.log

Each line of the queue file is "kind kappa seed". The runner walks the file in order
and takes the first cell that has no result and no claim (ckpt/claims/, the same claims
`policies_opt.gate` writes for run_opt.py pools), so any number of runners, plus the
run_opt.py pools, share the work without duplicating a cell. Each cell runs in a fresh
process through run_opt.py, exactly as in the other pools. ckpt/claims/deadlines.json
({kind or "*": unix time}) stops new cells of a kind from starting after that time, so
no run is cut off at the time limit; a runner exits when nothing is left it may start.
"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLAIMS = HERE / "ckpt" / "claims"


def late(kind):
    try:
        dl = json.loads((CLAIMS / "deadlines.json").read_text())
        return time.time() > float(dl.get(kind, dl.get("*", float("inf"))))
    except (OSError, ValueError):
        return False


def claim(kind, kappa, seed):
    CLAIMS.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(CLAIMS / f"k{kappa:g}_{kind}_s{seed}", os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    os.write(fd, f"queue {os.getpid()} {time.strftime('%H:%M:%S')}\n".encode())
    os.close(fd)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--out", default=str(HERE / "results-opt"))
    a = ap.parse_args()
    env = dict(os.environ, BOFN_QUEUE="1")
    while True:
        cells = [ln.split() for ln in Path(a.queue).read_text().splitlines() if ln.strip() and not ln.startswith("#")]
        todo = None
        for kind, kappa, seed in cells:
            kappa, seed = float(kappa), int(seed)
            if (Path(a.out) / f"k{kappa:g}" / f"{kind}_s{seed}.json").exists() or late(kind):
                continue
            if claim(kind, kappa, seed):
                todo = (kind, kappa, seed)
                break
        if todo is None:
            print(f"{time.strftime('%H:%M:%S')} queue empty or past deadlines; exiting", flush=True)
            return
        kind, kappa, seed = todo
        print(f"{time.strftime('%H:%M:%S')} start {kind} k{kappa:g} s{seed}", flush=True)
        with open(a.log, "a") as fh:
            subprocess.run([sys.executable, str(HERE / "run_opt.py"), "--kappas", str(kappa), "--seeds", str(seed),
                            "--kinds", kind, "--workers", "1", "--out", a.out], stdout=fh, stderr=subprocess.STDOUT, env=env, cwd=HERE)


if __name__ == "__main__":
    main()
