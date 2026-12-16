"""Put back numbers that a job's log scrub took for the ORC user id (issue 464).

Runs ON ORC, in a session folder, before ``fetch_pkgfn.sh`` packs it; the fetch pipes this file
to the session's Python over ssh, so nothing is left on ORC:

    ssh orc "cd ~/dal_hpc/runs/<folder> && venv/bin/python -" < benchmarks/partial_kgfn/orc/unscrub_logs.py

``step3.sbatch`` scrubs each task's logs when the task ends, replacing whole-word matches of the
ORC username, home path and numeric user id. A pKGFN log prints numbers that can equal that id:
the cumulative cost after each step, and the run's total seconds. Scrubbed, such a number would
corrupt the log, and next to the run's JSON (which Python wrote unscrubbed) it would mark which
number the id is. This restores those numbers from the run's JSON result, in the log on ORC,
and updates the log's size and sha256 in the task's provenance record, so that ORC's copies and
the repository's stay the same files. Any other match stays scrubbed. It prints counts only,
never the value.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

STEP = re.compile(r"(lpbf pkgfn seed \d+ step (\d+): [^\n]*?, cost )<uid>(,)")
WROTE = re.compile(r"(wrote \S+ in )<uid>( s )")
LOG = re.compile(r"([a-z]+)_q(\d+)_([a-z]+)(.*)_seed(\d+)\.log")


def result_for(log: Path) -> Path | None:
    """``out/<campaign>/logs/<family>/<method>_q<q>_<nodes><runtag>_seed<S>.log`` ->
    ``out/<campaign>/<family>/q<q>/<method>[_<nodes>]<runtag>_seed<S>.json`` (step3.sbatch's names)."""
    m = LOG.fullmatch(log.name)
    if not m:
        return None
    method, q, nodes, rt, seed = m.groups()
    tag = "" if nodes == "saas" else f"_{nodes}"
    return log.parents[2] / log.parent.name / f"q{q}" / f"{method}{tag}{rt}_seed{seed}.json"


def restore(text: str, res: dict) -> tuple[str, int]:
    hist, n = res["history"], 0

    def step(m: re.Match) -> str:
        nonlocal n
        n += 1
        return f"{m.group(1)}{hist[int(m.group(2))]['cost']:.0f}{m.group(3)}"

    def wrote(m: re.Match) -> str:
        nonlocal n
        n += 1
        return f"{m.group(1)}{res['total_seconds']:.0f}{m.group(2)}"

    text = STEP.sub(step, text)
    return WROTE.sub(wrote, text), n


def main(root: Path = Path(".")) -> None:
    fixed: dict[str, tuple[int, str]] = {}
    numbers = left = waiting = 0
    for log in sorted(root.glob("out/*/logs/*/*.log")):
        text = log.read_text()
        if "<uid>" not in text:
            continue
        res_path = result_for(log)
        if res_path is None or not res_path.exists():
            waiting += 1  # no JSON yet: the task is still running, and its log is not scrubbed yet
            continue
        new, n = restore(text, json.loads(res_path.read_text()))
        left += new.count("<uid>")
        if n:
            tmp = log.with_suffix(".log.tmp")
            tmp.write_text(new)
            tmp.replace(log)
            data = log.read_bytes()
            fixed[str(log.relative_to(root))] = (len(data), hashlib.sha256(data).hexdigest())
            numbers += n
    records = 0
    for prov in sorted(root.glob("out/*/provenance/*.json")):
        rec = json.loads(prov.read_text())
        hit = False
        for entry in rec.get("logs", []):
            if entry.get("path") in fixed:
                entry["bytes"], entry["sha256"] = fixed[entry["path"]]
                hit = True
        if hit:
            tmp = prov.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(rec, indent=1))  # provenance.py's format
            tmp.replace(prov)
            records += 1
    print(f"unscrub: {numbers} numbers restored in {len(fixed)} logs, {records} provenance records updated, "
          f"{left} other scrub marks kept, {waiting} logs of running tasks skipped")


if __name__ == "__main__":
    main()
