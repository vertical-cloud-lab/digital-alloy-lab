"""PROVENANCE.json for one ORC job (CLAUDE.md, "ORC provenance and archiving").

Records the Slurm job, the node type (partition and CPU model, never the hostname), UTC
start and end, the commit, the commands, the environment lock's sha256, and every input
and output with its size and sha256. Paths are written relative to the run folder, so no
home path or username ends up in the record.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def cpu_model() -> str:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor()


def describe(paths: list[Path], run: Path) -> list[dict]:
    out = []
    for p in sorted(set(paths)):
        if p.is_file():
            out.append({"path": str(p.relative_to(run)), "bytes": p.stat().st_size, "sha256": sha256(p)})
    return out


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--run", required=True)
    a.add_argument("--code", required=True, help="the code snapshot; its COMMIT file names the commit")
    a.add_argument("--out", required=True)
    a.add_argument("--start", required=True)
    a.add_argument("--end", required=True)
    a.add_argument("--codes", default="")
    a.add_argument("--inputs", nargs="*", default=[])
    a.add_argument("--outputs", nargs="*", default=[], help="folders searched with --glob")
    a.add_argument("--glob", nargs="+", default=["*"], help="patterns relative to each --outputs folder")
    a.add_argument("--logs", nargs="*", default=[])
    a.add_argument("--log-glob", nargs="+", default=["*"])
    a.add_argument("--commands", nargs="*", default=[])
    args = a.parse_args()
    run = Path(args.run).resolve()

    outputs: list[Path] = []
    for d in args.outputs:
        for g in args.glob:
            outputs += list(Path(d).resolve().glob(g))
    logs: list[Path] = []
    for d in args.logs:
        for g in args.log_glob:
            logs += list(Path(d).resolve().glob(g))
    commit = (Path(args.code) / "COMMIT").read_text().strip()
    env_dir = run / "env"
    env = {p.name: {"sha256": sha256(p), "bytes": p.stat().st_size}
           for p in sorted(env_dir.glob("*")) if p.is_file()} if env_dir.exists() else {}
    slurm = {k: os.environ.get(k) for k in (
        "SLURM_JOB_ID", "SLURM_ARRAY_JOB_ID", "SLURM_ARRAY_TASK_ID", "SLURM_JOB_PARTITION",
        "SLURM_CPUS_PER_TASK", "SLURM_MEM_PER_NODE", "SLURM_JOB_QOS", "SLURM_JOB_NAME")}
    rec = {
        "slurm": slurm,
        "node_type": {"partition": slurm["SLURM_JOB_PARTITION"], "cpu_model": cpu_model(),
                      "cpus_on_node": os.cpu_count()},
        "utc_start": args.start,
        "utc_end": args.end,
        "commit": commit,
        "code_snapshot": str(Path(args.code).resolve().relative_to(run)),
        "repository": "https://github.com/vertical-cloud-lab/digital-alloy-lab",
        "commands": [c.replace(str(run), "<run>") for c in args.commands],
        "exit_codes": [int(c) for c in args.codes.split()] if args.codes.strip() else [],
        "environment_lock": env,
        "python": platform.python_version(),
        "inputs": describe([Path(p).resolve() for p in args.inputs], run),
        "outputs": describe(outputs, run),
        "logs": describe(logs, run),
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
