#!/usr/bin/env python3
"""Run one reference-part build.py under a global 3-slot limit and a 3 GB memory cap.

    python3 _lib/runbuild.py <part-folder> [<part-folder> ...]

- waits for one of 3 slots (flock on $REFPART_SLOTS/N.lock, default /tmp/refpart-slots), so at most 3 builds run
  at once machine-wide (everyone building must use the same slot folder);
- waits until `free -m` shows >= 3500 MB available before starting;
- runs `build.py` in its own systemd user scope with MemoryMax=3G (no swap) and a 15 min timeout,
  single-threaded BLAS/OCC, DISPLAY=:97 (shared Xvfb), and reports peak memory and wall time;
- every CadQuery/VTK process ends with the scope (stopped with systemctl --user stop afterwards).
"""
import fcntl, os, subprocess, sys, time
from pathlib import Path
PY = os.environ.get("REFPART_PYTHON", "/tmp/cqenv/bin/python")  # the CadQuery env
SLOTS = Path(os.environ.get("REFPART_SLOTS", "/tmp/refpart-slots")); SLOTS.mkdir(parents=True, exist_ok=True)
def avail_mb():
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) // 1024
    return 0
def ensure_xvfb():
    r = subprocess.run(["pgrep", "-f", "Xvfb :97"], capture_output=True)
    if r.returncode != 0:
        subprocess.Popen(["Xvfb", ":97", "-screen", "0", "1280x1024x24", "-nolisten", "tcp"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        time.sleep(2)
def acquire():
    while True:
        for i in range(3):
            fh = open(SLOTS / f"{i}.lock", "w")
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return i, fh
            except BlockingIOError:
                fh.close()
        time.sleep(3)
def run(folder):
    folder = Path(folder).resolve()
    if not (folder / "build.py").exists():
        print(f"[{folder.name}] no build.py"); return 2
    slot, fh = acquire()
    # the slot number keeps the unit name unique when two slugs share their first 40 characters and start in the
    # same second (two such builds collided on 2026-12-18 and one stopped the other)
    unit = f"refpart-{folder.name[:40]}-{int(time.time())}-s{slot}"
    try:
        while avail_mb() < 3500:
            time.sleep(5)
        ensure_xvfb()
        env = dict(os.environ, DISPLAY=":97", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
                   CASROOT="", MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1")
        cmd = ["systemd-run", "--user", "--scope", "--quiet", f"--unit={unit}", "-p", "MemoryMax=3G", "-p", "MemorySwapMax=0",
               "-p", "CPUQuota=100%", "--", "/usr/bin/time", "-f", "PEAK_RSS_KB=%M WALL_S=%e",
               "timeout", "-k", "10", "900", PY, str(folder / "build.py")]
        t0 = time.time()
        p = subprocess.run(cmd, cwd=folder, env=env, capture_output=True, text=True)
        out = (p.stdout or "") + (p.stderr or "")
        tail = "\n".join(out.strip().splitlines()[-12:])
        status = "OK" if p.returncode == 0 else f"FAILED rc={p.returncode}" + (" (killed: memory cap or timeout)" if p.returncode in (137, 124, -9) else "")
        print(f"[{folder.name}] slot {slot} {status} in {time.time()-t0:.0f} s\n{tail}\n", flush=True)
        return p.returncode
    finally:
        # stop whatever is left in this build's own scope (never pkill -f: its pattern can match the calling shell)
        subprocess.run(["systemctl", "--user", "stop", f"{unit}.scope"], capture_output=True)
        fcntl.flock(fh, fcntl.LOCK_UN); fh.close()
if __name__ == "__main__":
    rc = 0
    for f in sys.argv[1:]:
        rc |= (run(f) != 0)
    sys.exit(rc)
