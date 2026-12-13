#!/usr/bin/env python3
"""Start the participants of a coupled preCICE case together and wait for all of them.

usage: run_coupled.py CASE_DIR PARTICIPANT_DIR[:ARG] [PARTICIPANT_DIR[:ARG] ...] [--timeout SECONDS]
(e.g. fluid-openfoam:-parallel passes -parallel to that participant's run.sh)
Each participant directory must hold a run.sh; its output goes to driver.log there.
If one participant fails, the others are killed. Exit code = worst participant exit code.
Writes CASE_DIR/run_coupled.json (exit codes, wall time), which post_case.py reads when given wall time 0.
"""
import json, os, subprocess, sys, time

args = sys.argv[1:]
timeout = 3000.0
if "--timeout" in args:
    i = args.index("--timeout"); timeout = float(args[i + 1]); del args[i:i + 2]
case, parts = args[0], args[1:]
procs = {}
t0 = time.time()
for spec in parts:
    p, *extra = spec.split(":")
    d = os.path.join(case, p)
    log = open(os.path.join(d, "driver.log"), "w")
    procs[p] = subprocess.Popen(["bash", "./run.sh", *extra], cwd=d, stdout=log, stderr=subprocess.STDOUT)
rc = {}
while len(rc) < len(procs):
    for p, pr in procs.items():
        if p not in rc and pr.poll() is not None:
            rc[p] = pr.returncode
            print(f"[{time.time()-t0:7.1f}s] {p} exited with {pr.returncode}", flush=True)
            if pr.returncode != 0:
                for q, qr in procs.items():
                    if q not in rc and qr.poll() is None:
                        qr.kill()
    if time.time() - t0 > timeout:
        print("timeout, killing participants", flush=True)
        for q, qr in procs.items():
            if qr.poll() is None:
                qr.kill()
    time.sleep(1.0)
wall = time.time() - t0
print("exit codes:", rc, f"wall {wall:.1f}s", flush=True)
json.dump({"exit_codes": rc, "wall_s": round(wall, 1)}, open(os.path.join(case, "run_coupled.json"), "w"), indent=1)
sys.exit(max(abs(v) for v in rc.values()))
