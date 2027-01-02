#!/usr/bin/env python3
"""Copy a session's small run records (configs, result.json, log.txt, the task list and a claims table) into the
repo, scrubbed of ORC hostnames, home paths and user names (issue 501). Snapshots (*.npz) stay on ORC and go into
the bundles listed in MANIFEST.csv.
Usage: python sim/collect_run_records.py --src /tmp/res --dst runs/session3 [--user-file /tmp/.orcu]
"""
import argparse, csv, glob, hashlib, json, os, re, shutil

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
ap.add_argument("--dst", required=True)
ap.add_argument("--user-file", default="/tmp/.orcu")
a = ap.parse_args()
user = open(a.user_file).read().strip() if os.path.exists(a.user_file) else None
NODE = re.compile(r"\b(m\d+[a-z]*)-\d+-\d+\b")


def scrub(text):
    text = NODE.sub(r"\1-node", text)
    text = re.sub(r"/home/[^/\s\"']+", "~", text)
    text = re.sub(r"/run/user/\d+", "/run/user/<uid>", text)
    if user:
        text = text.replace(user, "<user>")
    return text


n = 0
for f in glob.glob(os.path.join(a.src, "sims", "**", "*"), recursive=True):
    if not os.path.isfile(f) or not (f.endswith(".json") or f.endswith("log.txt")):
        continue
    rel = os.path.relpath(f, a.src)
    out = os.path.join(a.dst, rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(scrub(open(f, errors="replace").read()))
    n += 1
shutil.copy(os.path.join(a.src, "tasks.txt"), os.path.join(a.dst, "tasks.txt"))
rows = []
for f in sorted(glob.glob(os.path.join(a.src, "claims", "*"))):
    recs = []
    for l in open(f):
        try:
            recs.append(json.loads(l))
        except ValueError:
            pass
    if not recs:
        continue
    r0, rl = recs[0], recs[-1]
    rows.append({"claim": os.path.basename(f), "task": r0.get("task"), "out": r0.get("out", ""),
                 "deferred": bool(r0.get("deferred")), "job": r0.get("job", ""), "gpu": r0.get("gpu", ""),
                 "start_utc": r0.get("start_utc", ""), "end_utc": rl.get("end_utc", ""), "rc": rl.get("rc", ""),
                 "wall_s": rl.get("wall_s", ""), "preempted": any(x.get("preempted") for x in recs),
                 "stale": any(x.get("stale") for x in recs)})
with open(os.path.join(a.dst, "claims.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
# self-check: nothing that looks like a node name, a home path or the user name
bad = []
for f in glob.glob(os.path.join(a.dst, "**", "*"), recursive=True):
    if os.path.isfile(f):
        t = open(f, errors="replace").read()
        if NODE.search(t) or "/home/" in t or (user and user in t):
            bad.append(f)
print(f"copied {n} files and {len(rows)} claims to {a.dst}; scrub check: {'FAILED ' + str(bad[:5]) if bad else 'clean'}")
