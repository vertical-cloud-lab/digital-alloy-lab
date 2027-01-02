#!/usr/bin/env python3
"""Move the last N lines of tasks.txt ahead of every unclaimed task (issue 501).

Lanes claim the lowest unclaimed line. To run new lines next, every unclaimed line before them is marked deferred
(a claim file saying so) and re-appended after them, in its old order. Nothing is lost: a deferred line's task
reappears as a new line with the same config and output folder.
Usage (from the work folder): python code/promote.py --last 1
"""
import argparse, json, os, time

ap = argparse.ArgumentParser()
ap.add_argument("--last", type=int, required=True)
ap.add_argument("--tasks", default="tasks.txt")
ap.add_argument("--claims", default="claims")
a = ap.parse_args()
lines = open(a.tasks).read().splitlines()
n = len(lines)
head, tail = range(0, n - a.last), range(n - a.last, n)
moved = []
utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
for i in head:
    cl = os.path.join(a.claims, f"{i:05d}")
    if not lines[i].strip() or lines[i].startswith("#"):
        continue
    try:
        fd = os.open(cl, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        continue
    os.write(fd, (json.dumps({"task": i, "deferred": True, "utc": utc, "reason": "promote.py"}) + "\n").encode())
    os.close(fd)
    moved.append(lines[i])
with open(a.tasks, "a") as f:
    for l in moved:
        f.write(l + "\n")
print(f"promoted {a.last} line(s); re-appended {len(moved)} unclaimed line(s) after them")
