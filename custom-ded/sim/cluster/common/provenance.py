"""Provenance records for the custom-DED cluster jobs (issue 469; CLAUDE.md "ORC provenance and archiving").

    python provenance.py start  --job-dir DIR --command "DPMFoam -parallel" [--sif FILE ...]
    python provenance.py finish --job-dir DIR [--manifest CAMPAIGN/MANIFEST.csv] [--copy-of "ORC"]

`start` records the commit, command, Slurm job id, node type, UTC start and an environment lock (module list,
container sha256, Python packages) in DIR/.provenance_start.json and DIR/env.lock. `finish` hashes every file
in DIR (inputs and outputs), writes DIR/PROVENANCE.json and appends one row per file to the campaign
MANIFEST.csv. Paths are written relative to DIR, or with the home folder replaced by "~"; no user name,
host name or numeric user id is recorded (the repository is public).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys

HOME = os.path.expanduser("~")
SKIP_DIRS = {"processor" + str(i) for i in range(4096)}  # decomposed copies are rebuilt by reconstructPar


def scrub(text: str) -> str:
    text = text.replace(HOME, "~")
    text = re.sub(r"/run/user/\d+", "/run/user/<uid>", text)
    for var in ("USER", "LOGNAME"):
        v = os.environ.get(var)
        if v and len(v) > 2:
            text = text.replace(v, "<user>")
    return text


def sh(cmd: str) -> str:
    try:
        return subprocess.run(["bash", "-lc", cmd], capture_output=True, text=True, timeout=120).stdout
    except Exception as e:  # noqa: BLE001
        return f"<{type(e).__name__}>"


def sha256(path: str, buf: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(buf), b""):
            h.update(chunk)
    return h.hexdigest()


def node_type() -> dict:
    cpu = ""
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    except OSError:
        pass
    gpu = sh("nvidia-smi --query-gpu=name,driver_version --format=csv,noheader 2>/dev/null").strip()
    return dict(partition=os.environ.get("SLURM_JOB_PARTITION", ""),
                constraint=os.environ.get("SLURM_JOB_CONSTRAINTS", os.environ.get("CONSTRAINT", "")),
                ntasks=os.environ.get("SLURM_NTASKS", ""), cpus_on_node=os.environ.get("SLURM_CPUS_ON_NODE", ""),
                cpu_model=cpu, gpu=gpu)


def start(a):
    os.makedirs(a.job_dir, exist_ok=True)
    repo = a.repo or os.path.dirname(os.path.abspath(__file__))
    commit = sh(f"git -C '{repo}' rev-parse HEAD").strip()
    dirty = sh(f"git -C '{repo}' status --porcelain | wc -l").strip()
    lock = ["# module list", sh("module list 2>&1"), "# containers (sha256)"]
    for s in a.sif or []:
        side = s + ".sha256"
        lock.append(f"{os.path.basename(s)} {open(side).read().strip() if os.path.exists(side) else sha256(s)}")
    lock += ["# python", sys.version, sh(f"'{sys.executable}' -m pip freeze 2>/dev/null")]
    lock_txt = scrub("\n".join(lock))
    open(os.path.join(a.job_dir, "env.lock"), "w").write(lock_txt)
    rec = dict(job_id=os.environ.get("SLURM_JOB_ID", ""), array_task=os.environ.get("SLURM_ARRAY_TASK_ID", ""),
               node=node_type(), utc_start=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
               commit=commit, uncommitted_files=dirty, command=scrub(a.command or ""),
               env_lock_sha256=hashlib.sha256(lock_txt.encode()).hexdigest(), seeds=a.seed or [])
    json.dump(rec, open(os.path.join(a.job_dir, ".provenance_start.json"), "w"), indent=1)
    print(json.dumps(rec, indent=1))


def finish(a):
    d = a.job_dir
    rec = json.load(open(os.path.join(d, ".provenance_start.json")))
    rec["utc_end"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    files = []
    for root, dirs, names in os.walk(d):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        for n in sorted(names):
            if n in ("PROVENANCE.json",):
                continue
            p = os.path.join(root, n)
            rel = os.path.relpath(p, d)
            kind = "input" if rel.split(os.sep)[0] in ("system", "constant", "0", "0.orig") or n.endswith(
                (".sbatch", ".csv", ".inp", ".json")) and not rel.startswith("postProcessing") else "output"
            files.append(dict(path=rel, kind=kind, bytes=os.path.getsize(p), sha256=sha256(p)))
    rec["files"] = files
    rec["n_files"] = len(files)
    rec["total_bytes"] = sum(f["bytes"] for f in files)
    json.dump(rec, open(os.path.join(d, "PROVENANCE.json"), "w"), indent=1)
    if a.manifest:
        new = not os.path.exists(a.manifest)
        os.makedirs(os.path.dirname(os.path.abspath(a.manifest)), exist_ok=True)
        with open(a.manifest, "a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["job_id", "job_dir", "path", "kind", "bytes", "sha256", "copies"])
            for x in files:
                w.writerow([rec["job_id"], scrub(os.path.abspath(d)), x["path"], x["kind"], x["bytes"], x["sha256"],
                            a.copy_of])
    print(f"PROVENANCE.json: {len(files)} files, {rec['total_bytes'] / 1e6:.1f} MB")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["start", "finish"])
    p.add_argument("--job-dir", required=True)
    p.add_argument("--command")
    p.add_argument("--repo")
    p.add_argument("--sif", nargs="*")
    p.add_argument("--seed", nargs="*")
    p.add_argument("--manifest")
    p.add_argument("--copy-of", default="ORC")
    a = p.parse_args()
    start(a) if a.mode == "start" else finish(a)
