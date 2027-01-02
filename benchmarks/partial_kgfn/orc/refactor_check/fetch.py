"""Bring PR 468's old-against-new check from ORC into this folder, over the open ``orc`` connection.

Every file under the run folder's ``out/`` (JSON results, steps files, logs) is copied, its sha256 checked
against ORC's, logs scrubbed of the account's name, home folder and user ID, and results gzipped. Writes
``MANIFEST.csv`` (every file: size and sha256 on ORC, the committed copy and its sha256) and
``PROVENANCE.json`` (every job: side, code commit, command, node CPU, start, end, exit code, wall time and
peak memory, read from its log and ``jobs.txt``).

    python benchmarks/partial_kgfn/orc/refactor_check/fetch.py [RUN]   # RUN: dal_hpc/runs/468-53239380944
"""

import csv
import gzip
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = sys.argv[1] if len(sys.argv) > 1 else "dal_hpc/runs/468-53239380944"
OUT = HERE / "out"


def ssh(cmd):
    return subprocess.run(["ssh", "orc", cmd], capture_output=True, text=True, check=True).stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


home, user, uid = ssh("echo $HOME").strip(), ssh("id -un").strip(), ssh("id -u").strip()


def scrub(text):
    text = text.replace(home, "~")
    text = re.sub(rf"\b{re.escape(user)}\b", "<user>", text)
    return re.sub(rf"/run/user/{uid}\b", "/run/user/<uid>", text)


listing = ssh(f"cd ~/{RUN} && find out jobs.txt pip_freeze.txt -type f ! -path '*/slurm/*' "
              f"! -path '*/failed_missing_demo/*' ! -path '*/init/*' ! -name optimum.json -exec sha256sum {{}} +")
files = [line.split(None, 1) for line in listing.splitlines() if line.strip()]
rows = []
with tempfile.TemporaryDirectory() as tmp:
    for digest, rel in files:
        local = Path(tmp) / "f"
        subprocess.run(["scp", "-q", f"orc:{RUN}/{rel}", str(local)], check=True)
        data = local.read_bytes()
        if sha(data) != digest:
            raise SystemExit(f"sha256 mismatch for {rel}")
        if rel.endswith((".log", ".txt")):
            data = scrub(data.decode()).encode()
            dest = OUT / rel.removeprefix("out/")
        else:
            data = gzip.compress(data, compresslevel=9, mtime=0)
            dest = OUT / (rel.removeprefix("out/") + ".gz")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        rows.append({"file": rel, "bytes_on_orc": local.stat().st_size, "sha256_on_orc": digest,
                     "committed": str(dest.relative_to(HERE)), "committed_sha256": sha(data)})
for text in (p.read_text() for p in OUT.rglob("*.log")):
    if home in text or re.search(rf"\b{re.escape(user)}\b", text):
        raise SystemExit("a log still holds the account's name or home folder")

with open(HERE / "MANIFEST.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(sorted(rows, key=lambda r: r["file"]))

jobs = {}
for line in (OUT / "jobs.txt").read_text().splitlines():
    t, job, *what = line.split()
    jobs[job] = {"submitted": t, "what": " ".join(what)}
prov = []
for log in sorted(OUT.rglob("logs/*.log")):
    text = log.read_text()
    for part in re.split(r"(?m)^(?=== \S+ job )", text):
        m = re.match(r"== (\S+) job (\d+) node-cpu\s+(.*?) \S+ (\w+)\n== (.*)\n", part)
        if not m:
            continue
        end = re.search(r"== (\S+) exit (\d+)", part)
        wall = re.search(r"Elapsed \(wall clock\) time \(h:mm:ss or m:ss\): (\S+)", part)
        rss = re.search(r"Maximum resident set size \(kbytes\): (\d+)", part)
        prov.append({"job": m.group(2), **jobs.get(m.group(2), {}), "log": str(log.relative_to(HERE)),
                     "commit": m.group(4), "node_cpu": m.group(3).strip(), "command": m.group(5),
                     "start": m.group(1), "end": end.group(1) if end else None,
                     "exit": int(end.group(2)) if end else None, "wall": wall.group(1) if wall else None,
                     "peak_rss_mb": round(int(rss.group(1)) / 1024) if rss else None})
(HERE / "PROVENANCE.json").write_text(json.dumps(prov, indent=1))
print(f"{len(rows)} files, {len(prov)} jobs")
