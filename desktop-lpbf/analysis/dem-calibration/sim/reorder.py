#!/usr/bin/env python3
"""Reorder the unclaimed part of tasks.txt by output-path prefix (issue 501).

Lanes claim the lowest unclaimed line. Every unclaimed line is marked deferred (a claim file saying so) and
re-appended, sorted by the first --order prefix its output folder matches; lines matching no prefix keep their
old order after the rest. Nothing is lost: a deferred line's task reappears as a new line with the same config
and output folder. A line a lane claims in the meantime is left to that lane.
Usage (from the work folder):
  python code/reorder.py --order sims/cal/alsi10mg_ref/heap_E1M/ sims/cal/alsi10mg_ref/pack_E1M_dtchk/
"""
import argparse, json, os, time

ap = argparse.ArgumentParser()
ap.add_argument("--order", nargs="+", required=True)
ap.add_argument("--tasks", default="tasks.txt")
ap.add_argument("--claims", default="claims")
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()
lines = open(a.tasks).read().splitlines()
utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def rank(line):
    out = line.split()[1] if len(line.split()) > 1 else line
    for j, pre in enumerate(a.order):
        if out.startswith(pre):
            return j
    return len(a.order)


un = [i for i, l in enumerate(lines) if l.strip() and not l.startswith("#")
      and not os.path.exists(os.path.join(a.claims, f"{i:05d}"))]
new = sorted(un, key=lambda i: (rank(lines[i]), i))
if a.dry:
    for i in new[:40]:
        print(i, lines[i].split()[1])
    raise SystemExit
moved = []
for i in new:
    try:
        fd = os.open(os.path.join(a.claims, f"{i:05d}"), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        continue
    os.write(fd, (json.dumps({"task": i, "deferred": True, "utc": utc, "reason": "reorder.py"}) + "\n").encode())
    os.close(fd)
    moved.append(lines[i])
with open(a.tasks, "a") as f:
    for l in moved:
        f.write(l + "\n")
print(f"re-appended {len(moved)} unclaimed line(s) in the new order")
