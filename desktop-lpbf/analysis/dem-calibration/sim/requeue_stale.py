#!/usr/bin/env python3
"""Re-queue tasks whose lane died without recording an end (issue 501).

A claim with a start record and no end record belongs to a running lane, unless that lane's Slurm job is no longer
running, or was requeued and restarted after the claim (standby preemption, node failure, scancel). Such a task is
appended to tasks.txt again (same config and output folder) and the claim gets a "stale" record, so this never
re-queues it twice. Also re-queues tasks that ended with a signal exit code (-15, -9) and were not re-queued by
their lane.
Usage (from the work folder): python code/requeue_stale.py [--dry]
"""
import argparse, glob, json, os, subprocess, time
from datetime import datetime, timezone

ap = argparse.ArgumentParser()
ap.add_argument("--claims", default="claims")
ap.add_argument("--tasks", default="tasks.txt")
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()


def job_state(job):
    env = dict(os.environ, TZ="UTC")
    out = subprocess.run(["sacct", "-n", "-X", "-P", "-j", job, "-o", "State,Start"], capture_output=True, text=True,
                         env=env).stdout.strip().splitlines()
    if not out:
        return None, None
    st, start = out[-1].split("|")[:2]
    try:
        t = datetime.strptime(start, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
    except ValueError:
        t = None
    return st, t


utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
new = []
for f in sorted(glob.glob(os.path.join(a.claims, "[0-9]*"))):
    try:
        recs = [json.loads(l) for l in open(f) if l.strip()]
    except Exception:
        continue
    if not recs or recs[0].get("deferred") or any(r.get("stale") for r in recs) or "job" not in recs[0]:
        continue
    end = [r for r in recs if "rc" in r]
    r0 = recs[0]
    if end:
        e = end[-1]
        if e.get("preempted") or e["rc"] not in (-15, -9, 143, 137):
            continue
        why = f"signal exit {e['rc']}"
    else:
        st, t = job_state(r0["job"])
        cs = datetime.strptime(r0["start_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
        if st and st.startswith("RUNNING") and t is not None and t <= cs + 5:
            continue
        if st is None:
            continue   # sacct does not know the job (yet): leave it
        why = f"job {r0['job']} {st}"
    new.append((f, r0, why))
if a.dry:
    for f, r0, why in new:
        print(os.path.basename(f), r0["out"], why)
    raise SystemExit
with open(a.tasks, "a") as t:
    for f, r0, why in new:
        t.write(f"{r0['cfg']} {r0['out']}\n")
for f, r0, why in new:
    with open(f, "a") as g:
        g.write(json.dumps({"stale": True, "utc": utc, "why": why}) + "\n")
print(f"re-queued {len(new)}: " + ", ".join(f"{r0['out']} ({why})" for f, r0, why in new))
