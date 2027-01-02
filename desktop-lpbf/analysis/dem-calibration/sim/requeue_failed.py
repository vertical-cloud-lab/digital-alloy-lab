#!/usr/bin/env python3
"""Re-queue diverged simulations at half the time step (issue 501).

Scans claims/*: every finished task with rc != 0 that ran for at least --min-wall seconds (a divergence, not a broken
setup) gets a retry config next to it, <name>_r<n>.json, with dt_scale halved, appended to tasks.txt. retries.json
records what was re-queued, so running this again never duplicates a retry. A task is retried at most --max times.
Usage (from the work folder): python code/requeue_failed.py [--min-wall 120] [--max 2]
"""
import argparse, glob, json, os, time

ap = argparse.ArgumentParser()
ap.add_argument("--claims", default="claims")
ap.add_argument("--tasks", default="tasks.txt")
ap.add_argument("--ledger", default="retries.json")
ap.add_argument("--min-wall", type=float, default=120)
ap.add_argument("--max", type=int, default=2)
a = ap.parse_args()
led = json.load(open(a.ledger)) if os.path.exists(a.ledger) else {}
new = []
for f in sorted(glob.glob(os.path.join(a.claims, "[0-9]*"))):
    recs = [json.loads(l) for l in open(f) if l.strip()]
    end = [r for r in recs if "rc" in r]
    if not end:
        continue
    r = end[-1]
    if r["rc"] == 0 or r["wall_s"] < a.min_wall or r["out"] in led:
        continue
    if r.get("preempted") or r["rc"] in (-15, -9, 143, 137):
        continue   # killed by a signal (preemption, cancel): requeue_stale.py's job, not a divergence
    base = r["out"].split("_r")[0] if "_r" in os.path.basename(r["out"]) else r["out"]
    n = (int(r["out"].rsplit("_r", 1)[1]) + 1) if "_r" in os.path.basename(r["out"]) else 1
    led[r["out"]] = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rc": r["rc"], "retry": n}
    if n > a.max:
        led[r["out"]]["gave_up"] = True
        continue
    cfg = json.load(open(r["cfg"]))
    cfg["dt_scale"] = cfg.get("dt_scale", 1.0) * 0.5
    cfg["retry_of"] = r["out"]
    cfn = f"{base}_r{n}.json"
    json.dump(cfg, open(cfn, "w"), indent=1)
    new.append(f"{cfn} {cfn[:-5]}")
    led[r["out"]]["requeued_as"] = cfn[:-5]
with open(a.tasks, "a") as t:
    for l in new:
        t.write(l + "\n")
json.dump(led, open(a.ledger, "w"), indent=1)
print(f"re-queued {len(new)}: " + ", ".join(l.split()[1] for l in new))
