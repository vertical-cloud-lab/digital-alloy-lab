"""Run a heavy command in one of two shared slots, so at most two heavy jobs run at once on the runner.

    python3 /tmp/dal-tools/heavy.py -- python3 some_sim.py --args

Waits (polling every 10 s) until a slot is free. Logs to /tmp/dal-heavy.log."""
import fcntl, os, subprocess, sys, time
cmd = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
if not cmd or cmd[0] in ("-h", "--help"):
    print(__doc__)
    sys.exit(0)
locks = [open(f"/tmp/dal-heavy-slot-{i}.lock", "w") for i in range(2)]
slot, waited = None, 0
while slot is None:
    for i, lk in enumerate(locks):
        try:
            fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
            slot = i
            break
        except BlockingIOError:
            pass
    if slot is None:
        if waited % 60 == 0:
            print(f"heavy.py: both slots busy, waiting ({waited} s)", flush=True)
        time.sleep(10)
        waited += 10
t0 = time.time()
with open("/tmp/dal-heavy.log", "a") as f:
    f.write(f"{time.strftime('%H:%M:%S')} slot {slot} start: {' '.join(cmd)[:200]}\n")
r = subprocess.run(cmd)
with open("/tmp/dal-heavy.log", "a") as f:
    f.write(f"{time.strftime('%H:%M:%S')} slot {slot} end ({time.time()-t0:.0f} s, exit {r.returncode})\n")
sys.exit(r.returncode)
