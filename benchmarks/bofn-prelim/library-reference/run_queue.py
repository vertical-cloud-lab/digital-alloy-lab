"""Run (planner, kappa, seed) cells as separate processes, each under a hard memory cap.

    python run_queue.py queue.txt --slots 4 --total-gb 11

`queue.txt` holds one cell per line, `kind kappa seed`, in priority order. It is re-read
whenever a slot frees up, so the order can be changed while the queue runs. A cell whose
result JSON exists is skipped, and every planner resumes from its own checkpoint, so the
queue can be stopped and restarted at any time.

Each cell runs as `sudo systemd-run --scope -p MemoryMax=<cap> -p MemorySwapMax=0`, so a
cell that outgrows its cap is killed by the kernel inside its own cgroup and the runner keeps
going (the first attempt at issue 655 lost the whole runner to two processes at once). Caps
come from measured peaks (README.md); their sum over running cells stays under --total-gb.
Every process uses one thread (OMP/MKL/torch).
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIBREF = os.environ.get("LIBREF_PY", "/tmp/libref-venv/bin/python")
PKGFN = os.environ.get("PKGFN_PY", "/tmp/pkgfn-venv/bin/python")
# kind -> (python, memory cap in GB); caps are about 1.5-2x the measured peak RSS
KINDS = {
    "ax_ei": (LIBREF, 1.0),
    "tiered_lib": (LIBREF, 1.0),
    "bofn_reuse_lib": (LIBREF, 2.0),
    "random_stored": (LIBREF, 1.0),
    "pkgfn_ref": (PKGFN, 3.5),
}


def read_queue(path):
    cells = []
    for line in Path(path).read_text().splitlines():
        line = line.split("#")[0].strip()
        if line:
            k, kap, s = line.split()
            cells.append((k, float(kap), int(s)))
    return cells


def running_elsewhere(cell):
    """True if a process for this cell already runs (started by another queue runner)."""
    k, kap, s = cell
    want = ["common.py", k, f"{kap:g}", str(s)]
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            args = (d / "cmdline").read_bytes().decode(errors="ignore").split("\0")
        except OSError:
            continue
        if "python" in " ".join(args[:1]) and any(args[i:i + 4] == want for i in range(len(args))):
            return True
    return False


def limits(path, slots, total_gb):
    """`<queue>.slots` may hold "<slots> <total GB>" to change the limits while the queue runs."""
    f = Path(str(path) + ".slots")
    if f.exists():
        try:
            a, b = f.read_text().split()[:2]
            return int(a), float(b)
        except ValueError:
            pass
    return slots, total_gb


def done(cell):
    k, kap, s = cell
    return (HERE / "results" / f"k{kap:g}" / f"{k}_s{s}.json").exists()


def launch(cell, logdir):
    k, kap, s = cell
    py, gb = KINDS[k]
    out = open(logdir / f"{k}_k{kap:g}_s{s}.proc.log", "a")
    cmd = [
        "sudo", "systemd-run", "--quiet", "--scope", "-p", f"MemoryMax={int(gb * 1024)}M", "-p", "MemorySwapMax=0",
        f"--uid={os.getuid()}", f"--gid={os.getgid()}", f"--working-directory={HERE}",
        "-E", f"HOME={os.environ.get('HOME', '/tmp')}", "-E", "OMP_NUM_THREADS=1", "-E", "MKL_NUM_THREADS=1",
        "-E", "OPENBLAS_NUM_THREADS=1", "-E", "PYTHONWARNINGS=ignore",
    ]
    for key, val in os.environ.items():  # pass the pKGFN effort settings through to the cell
        if key.startswith("PKGFN_"):
            cmd += ["-E", f"{key}={val}"]
    cmd += ["/usr/bin/time", "-v", py, "common.py", k, f"{kap:g}", str(s)]
    return subprocess.Popen(cmd, stdout=out, stderr=subprocess.STDOUT), gb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("queue")
    ap.add_argument("--slots", type=int, default=4)
    ap.add_argument("--total-gb", type=float, default=11.0)
    ap.add_argument("--max-fail", type=int, default=1, help="attempts per cell before giving up")
    a = ap.parse_args()
    logdir = HERE / "logs"
    logdir.mkdir(exist_ok=True)
    running, fails = {}, {}
    while True:
        for cell, (p, gb, t0) in list(running.items()):
            rc = p.poll()
            if rc is None:
                continue
            del running[cell]
            ok = done(cell)
            print(f"{time.strftime('%H:%M:%S')} {'done' if ok else f'FAILED rc={rc}'} {cell} {time.time() - t0:.0f}s", flush=True)
            if not ok:
                fails[cell] = fails.get(cell, 0) + 1
        todo = [c for c in read_queue(a.queue) if not done(c) and c not in running and fails.get(c, 0) < a.max_fail]
        used = sum(gb for _, gb, _ in running.values())
        slots, total_gb = limits(a.queue, a.slots, a.total_gb)
        for cell in todo:
            if len(running) >= slots:
                break
            gb = KINDS[cell[0]][1]
            if used + gb > total_gb or running_elsewhere(cell):
                continue
            p, gb = launch(cell, logdir)
            running[cell] = (p, gb, time.time())
            used += gb
            print(f"{time.strftime('%H:%M:%S')} start {cell} cap {gb} GB", flush=True)
        if not running and not todo:
            print(f"{time.strftime('%H:%M:%S')} queue empty", flush=True)
            return
        time.sleep(5)


if __name__ == "__main__":
    sys.exit(main())
