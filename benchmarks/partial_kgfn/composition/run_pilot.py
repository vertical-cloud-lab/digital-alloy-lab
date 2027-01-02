"""The pilot of issue 464 (2027-01-02) on a 4-core GitHub runner: find bugs and measure time and
memory. It says nothing about which method is better.

Each job is one seed of one method (``pilot.py``) on one core, ``--workers`` at a time.

- **Part A** (``OUT/tiny``): every method over the whole campaign (130 working days, the stored
  budget) at tiny model and search settings, in parallel and one at a time, seed 0: how many
  choices each makes, when the budget or the calendar runs out, and how busy the machines are.
  The settings change what is chosen, not how the calendar and the ledger work.
- **Part B** (``OUT/full``): ``--seeds`` seeds of every method at the full settings (the stored
  runs': 8 NUTS draws per node, and each method's search settings), each stopped choosing after a
  time box (``BOX``): the time and memory of a choice and of a checkpoint, and the whole campaign
  where it fits in the box.
- **Part C** (``OUT/full``, if ``--oaat``): seed 0 of pKGFN and of EIFN reuse-or-new one at a time,
  at the full settings.

    python -m benchmarks.partial_kgfn.composition.run_pilot --out OUT
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TINY = {"warmup": 16, "samples": 16, "thinning": 4, "n_mc": 16, "raw": 16, "local": 8, "restarts": 2, "maxiter": 10,
        "reuse_sobol": 4, "reuse_top": 1, "fantasies": 4, "grid": 16, "inner_local": 8, "n_cand": 4, "window_draws": 4}
METHODS = ["pkgfn", "eifn-choice", "eifn-new", "random"]
BOX = {"pkgfn": 3600, "eifn-choice": 3000, "eifn-new": 1800, "random": 1800}  # seconds of choosing, part B


def jobs(out, seeds, every, oaat_full=False):
    base = [sys.executable, "-m", "benchmarks.partial_kgfn.composition.pilot", "--threads", "1", "--every", str(every)]
    for oaat in (False, True):
        for m in METHODS:
            yield (f"tiny_{m}{'-oaat' if oaat else ''}",
                   base + ["--method", m, "--seed", "0", "--out", str(out / "tiny"), "--settings", json.dumps(TINY)]
                   + (["--one-at-a-time"] if oaat else []))
    for s in seeds:
        for m in METHODS:
            yield (f"full_{m}_seed{s}",
                   base + ["--method", m, "--seed", str(s), "--out", str(out / "full"), "--max-seconds", str(BOX[m])])
    if oaat_full:
        for m in ("pkgfn", "eifn-choice"):
            yield (f"full_{m}-oaat_seed0", base + ["--method", m, "--seed", "0", "--out", str(out / "full"),
                                                   "--max-seconds", str(BOX[m]), "--one-at-a-time"])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "out" / "pilot"))
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3])
    ap.add_argument("--every", type=float, default=5.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", choices=["tiny", "full"], default=None)
    ap.add_argument("--oaat", action="store_true", help="add part C")
    args = ap.parse_args(argv)
    out = Path(args.out)
    (out / "logs").mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs(out, args.seeds, args.every, args.oaat) if args.only is None or j[0].startswith(args.only)]

    def run(job):
        name, cmd = job
        t0 = time.time()
        with open(out / "logs" / f"{name}.log", "w") as log:
            rc = subprocess.call(cmd, stdout=log, stderr=subprocess.STDOUT)
        line = f"{time.strftime('%H:%M:%S')} {name}: exit {rc}, {time.time() - t0:.0f} s"
        print(line, flush=True)
        return line

    with ThreadPoolExecutor(args.workers) as ex:
        lines = list(ex.map(run, todo))
    (out / "logs" / "jobs.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
