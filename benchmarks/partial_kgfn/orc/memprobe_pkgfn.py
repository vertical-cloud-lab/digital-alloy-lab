"""Peak resident memory of each phase of pKGFN on the LPBF network (issue 464).

The ORC runs of ``pkgfn_lpbf.py`` grew until Slurm's memory limit killed them. This runs a few
steps of one seed with each phase wrapped: before the phase, the process's peak resident size
is reset (``/proc/self/clear_refs``), and after it, the peak and current sizes are printed. On a
GitHub runner (seed 1, 12 steps, allocator settings below) the knowledge-gradient step's peak
rose from 1.06 to 1.61 GB, the NUTS refit added nothing and the refinement a steady 0.33 GB.
With ``--chunk 2`` that step's peak was 0.65-0.79 GB over the first 8 steps instead of
1.05-1.47 GB, with the same choices and regrets at every step and 7% more acquisition time.

Run from the repo root (Linux), with C's initial fit and optimum copied into ``OUT``::

    OUT=/tmp/memprobe; mkdir -p $OUT/init
    cp benchmarks/partial_kgfn/orc/results_followup/c_lpbf/init/seed1.json $OUT/init/
    cp benchmarks/partial_kgfn/orc/results_followup/c_lpbf/optimum.json $OUT/
    MALLOC_MMAP_THRESHOLD_=65536 MALLOC_TRIM_THRESHOLD_=0 OMP_NUM_THREADS=2 \\
        python -m benchmarks.partial_kgfn.orc.memprobe_pkgfn --out $OUT --seed 1 --steps 12 [--chunk 8]
"""

from __future__ import annotations

import argparse
import functools
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn import pkgfn_lpbf as PL  # noqa: E402


def status() -> dict[str, float]:
    out = {}
    for ln in open("/proc/self/status"):
        if ln.startswith(("VmRSS", "VmHWM")):
            k, v = ln.split(":")
            out[k] = int(v.split()[0]) / 1024
    return out


def wrap(name: str) -> None:
    f = getattr(PL, name)

    @functools.wraps(f)
    def g(*a, **k):
        with open("/proc/self/clear_refs", "w") as fh:
            fh.write("5")  # reset the peak resident size
        before, t = status()["VmRSS"], time.perf_counter()
        out = f(*a, **k)
        s = status()
        print(f"MEM {name:26s} before {before:7.0f} MB  peak {s['VmHWM']:7.0f} MB  after {s['VmRSS']:7.0f} MB"
              f"  {time.perf_counter() - t:6.1f} s", flush=True)
        return out

    setattr(PL, name, g)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--steps", type=int, default=12)
    ap.add_argument("--chunk", type=int, default=8)
    a = ap.parse_args()
    for n in ("fit_group", "pkgfn_step", "refine_recommendation_obj"):
        wrap(n)
    from benchmarks.partial_kgfn.orc import step3

    sys.argv = ["step3", "run", "--out", a.out, "--family", "pkgfn", "--method", "pending", "--q", "1",
                "--nodes", "saas", "--seed", str(a.seed), "--tag", "_probe", "--problem", "lpbf", "--n-init", "16",
                "--no-wilson", "--grid", "128", "--inner-local", "128", "--sab-sigma", "0.025", "--n-cand", "16",
                "--window-draws", "16", "--max-batches", str(a.steps), "--chunk", str(a.chunk)]
    step3.main()


if __name__ == "__main__":
    main()
