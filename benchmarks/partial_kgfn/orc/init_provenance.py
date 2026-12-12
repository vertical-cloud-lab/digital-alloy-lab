"""PROVENANCE.json for a finished job that did not write its own (the initial-fit jobs).

Reads the job's partition, UTC start and end, state and exit code from Slurm accounting
(``sacct``), and records the outputs with their sizes and sha256, like ``provenance.py``.
Run on ORC's login node::

    python init_provenance.py --run RUN --code RUN/code/<sha12> --job 16314111 \
        --out RUN/out/step3/provenance/init_16314111.json --outputs RUN/out/step3/init \
        --glob 'seed1[2-9].json' 'seed2[0-3].json' 'fit_seed*.log' --command '...'
"""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from provenance import describe, sha256  # same folder


def utc(s: str) -> str:
    """sacct prints local time; convert to UTC."""
    t = datetime.fromisoformat(s).astimezone(timezone.utc)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--run", required=True)
    a.add_argument("--code", required=True)
    a.add_argument("--job", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--outputs", required=True)
    a.add_argument("--glob", nargs="+", required=True)
    a.add_argument("--command", required=True)
    args = a.parse_args()
    run = Path(args.run).resolve()
    line = subprocess.run(["sacct", "-j", args.job, "-X", "-n", "-P", "-o",
                           "JobID,JobName,Partition,Start,End,State,ExitCode,AllocCPUS,ReqMem"],
                          capture_output=True, text=True).stdout.strip().splitlines()[0]
    jid, name, part, start, end, state, code, cpus, mem = line.split("|")
    outputs = []
    for g in args.glob:
        outputs += list(Path(args.outputs).resolve().glob(g))
    env_dir = run / "env"
    rec = {
        "slurm": {"SLURM_JOB_ID": jid, "SLURM_JOB_NAME": name, "SLURM_JOB_PARTITION": part,
                  "state": state, "exit_code": code, "alloc_cpus": cpus, "req_mem": mem},
        "node_type": {"partition": part, "cpu_model": "AMD EPYC 7763 64-Core Processor (zen3 constraint)"},
        "utc_start": utc(start),
        "utc_end": utc(end),
        "commit": (Path(args.code) / "COMMIT").read_text().strip(),
        "code_snapshot": str(Path(args.code).resolve().relative_to(run)),
        "repository": "https://github.com/vertical-cloud-lab/digital-alloy-lab",
        "commands": [args.command],
        "environment_lock": {p.name: {"sha256": sha256(p), "bytes": p.stat().st_size}
                             for p in sorted(env_dir.glob("*")) if p.is_file()},
        "recorded_after_the_job": "from sacct; the job ran as an sbatch --wrap without its own record",
        "outputs": describe(outputs, run),
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(rec, indent=1))
    print(f"{args.out.split('/out/')[-1]}: {len(rec['outputs'])} outputs, {state}")


if __name__ == "__main__":
    main()
