#!/usr/bin/env python3
"""Provenance for the coupled chamber model's ORC jobs (CLAUDE.md, "ORC provenance and data retention"). Standard
library only; runs on a login node, a compute node or the runner. Modeled on autonomous-cnt-growth's
simulation/mlip/orc/provenance.py, cut down to what these jobs need.

    provenance.py begin RUN --job NAME --lock FILE --script FILE [--input FILE ...] --command CMD ...   open the record
    provenance.py end   RUN --exit CODE [--dropped "WHAT: WHY" ...]                     close it: hash every file in RUN
    provenance.py manifest CAMPAIGN                                                     CAMPAIGN/MANIFEST.csv from every
                                                                                        RUN/PROVENANCE.json under it
    provenance.py scrub FILE ...      in place: home paths, the username, numeric uid forms, full hostnames
    provenance.py scan PATH ...       report any of those left; exit 1 if any

RUN/PROVENANCE.json: job id and array task, partition, node type (CPU model), UTC start and end, exit code, the
commit, the Slurm script (copied in), the command, the environment lock's sha256 (the lock is copied in as
env_lock-<12 hex>.txt), every input and every output with size and sha256, and what was dropped and why.
"""
from __future__ import annotations

import argparse
import csv
import getpass
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

NAME = "PROVENANCE.json"
SEG = ".prov_open.json"


def utc(ts=None):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts if ts is not None else time.time()))


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


class Scrubber:
    def __init__(self):
        home = os.path.expanduser("~")
        user = getpass.getuser()
        uid = str(os.getuid())
        host = socket.getfqdn()
        self.subs = [(re.escape(home), "~"), (r"/home/" + re.escape(user), "~"), (r"/run/user/" + uid, "/run/user/<uid>"),
                     (r"\buid=" + uid + r"\b", "uid=<uid>"), (r"\(" + uid + r"\)", "(<uid>)")]
        if "." in host:
            self.subs.append((re.escape(host), host.split(".")[0]))
        if len(user) >= 3:
            self.subs.append((r"\b" + re.escape(user) + r"\b", "<user>"))
        self.rx = [(re.compile(a), b) for a, b in self.subs]

    def text(self, s: str) -> str:
        for rx, b in self.rx:
            s = rx.sub(b, s)
        return s


def is_text(p: Path) -> bool:
    with open(p, "rb") as fh:
        return b"\0" not in fh.read(8192)


def scrub_file(p: Path, sc: Scrubber) -> bool:
    if not p.is_file() or not is_text(p):
        return False
    s = p.read_text(errors="surrogateescape")
    t = sc.text(s)
    if t != s:
        p.write_text(t, errors="surrogateescape")
        return True
    return False


def walk(paths):
    out = []
    for q in map(Path, paths):
        out += [x for x in q.rglob("*") if x.is_file()] if q.is_dir() else [q]
    return out


def entry(p: Path, run: Path) -> dict:
    try:
        rel = "run:" + p.resolve().relative_to(run.resolve()).as_posix()
    except ValueError:
        rel = Scrubber().text(str(p))
    return dict(path=rel, bytes=p.stat().st_size, sha256=sha256(p))


def git_commit():
    repo = os.environ.get("REPO", ".")
    try:
        c = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "-C", repo, "status", "--porcelain", "--untracked-files=no"],
                                    capture_output=True, text=True).stdout.strip())
        return dict(commit=c, dirty=dirty)
    except Exception as e:  # noqa: BLE001
        return dict(commit=None, error=type(e).__name__)


def node():
    cpu = "?"
    try:
        for ln in open("/proc/cpuinfo"):
            if ln.startswith("model name"):
                cpu = ln.split(":", 1)[1].strip()
                break
    except OSError:
        pass
    e = os.environ
    return dict(job_id=e.get("SLURM_JOB_ID"), array_job=e.get("SLURM_ARRAY_JOB_ID"), array_task=e.get("SLURM_ARRAY_TASK_ID"),
                partition=e.get("SLURM_JOB_PARTITION"), cpus=e.get("SLURM_CPUS_ON_NODE"), cpu_model=cpu,
                constraint=e.get("SLURM_JOB_CONSTRAINT") or e.get("CONSTRAINT"))


def cmd_begin(a):
    run = Path(a.run)
    run.mkdir(parents=True, exist_ok=True)
    lock_hash = sha256(Path(a.lock))
    shutil.copy(a.lock, run / f"env_lock-{lock_hash[:12]}.txt")
    scrub_file(run / f"env_lock-{lock_hash[:12]}.txt", Scrubber())
    if a.script:
        shutil.copy(a.script, run / ("slurm-script-" + Path(a.script).name))
    seg = dict(job=a.job, start_utc=utc(), node=node(), git=git_commit(), env_lock_sha256=lock_hash,
               command=Scrubber().text(" ".join(a.command or [])), inputs=[entry(Path(p), run) for p in (a.input or [])])
    (run / SEG).write_text(json.dumps(seg, indent=1))
    return 0


def cmd_end(a):
    run = Path(a.run)
    seg = json.loads((run / SEG).read_text())
    seg.update(end_utc=utc(), exit_code=int(a.exit), dropped=a.dropped or [])
    ins = {e["path"] for e in seg["inputs"]}
    outs = []
    for p in sorted(x for x in run.rglob("*") if x.is_file()):
        if p.name in (NAME, SEG) or p.is_symlink():
            continue
        e = entry(p, run)
        if e["path"] not in ins:
            outs.append(e)
    seg["outputs"] = outs
    rec = dict(schema="dal-coupled-provenance/1", run=run.name, segments=[seg])
    old = run / NAME
    if old.exists():
        prev = json.loads(old.read_text())
        rec["segments"] = prev.get("segments", []) + [seg]
    (run / NAME).write_text(json.dumps(rec, indent=1))
    (run / SEG).unlink()
    print(f"{run.name}: {len(outs)} outputs, {sum(o['bytes'] for o in outs) / 1e6:.1f} MB, exit {a.exit}")
    return 0


def cmd_manifest(a):
    camp = Path(a.campaign)
    rows = []
    for pj in sorted(camp.rglob(NAME)):
        rec = json.loads(pj.read_text())
        seg = rec["segments"][-1]
        for kind in ("inputs", "outputs"):
            for e in seg[kind]:
                rows.append(dict(run=rec["run"], job_id=seg["node"].get("job_id"), kind=kind[:-1], path=e["path"],
                                 bytes=e["bytes"], sha256=e["sha256"], copies="orc"))
    with open(camp / "MANIFEST.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["run", "job_id", "kind", "path", "bytes", "sha256", "copies"])
        w.writeheader()
        w.writerows(rows)
    print(f"MANIFEST.csv: {len(rows)} files, {sum(r['bytes'] for r in rows) / 1e9:.2f} GB")
    return 0


def cmd_scrub(a):
    sc = Scrubber()
    print(f"scrubbed {sum(scrub_file(p, sc) for p in walk(a.paths))} file(s)")
    return 0


def cmd_scan(a):
    sc = Scrubber()
    bad = []
    for p in walk(a.paths):
        data = p.read_bytes().decode("latin-1")
        for rx, _ in sc.rx:
            if rx.search(data):
                bad.append(f"{p}: {rx.pattern[:20]}...")
                break
    print("\n".join(bad) if bad else "clean")
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="what", required=True)
    b = sub.add_parser("begin"); b.add_argument("run"); b.add_argument("--job", required=True)
    b.add_argument("--lock", required=True); b.add_argument("--script"); b.add_argument("--input", nargs="*")
    b.add_argument("--command", nargs=argparse.REMAINDER, help="the job's command line (last; takes the rest)")
    e = sub.add_parser("end"); e.add_argument("run"); e.add_argument("--exit", required=True); e.add_argument("--dropped", nargs="*")
    m = sub.add_parser("manifest"); m.add_argument("campaign")
    s = sub.add_parser("scrub"); s.add_argument("paths", nargs="+")
    c = sub.add_parser("scan"); c.add_argument("paths", nargs="+")
    a = ap.parse_args(argv)
    return dict(begin=cmd_begin, end=cmd_end, manifest=cmd_manifest, scrub=cmd_scrub, scan=cmd_scan)[a.what](a)


if __name__ == "__main__":
    sys.exit(main())
