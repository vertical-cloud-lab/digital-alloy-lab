"""Submit, wait for and fetch the Edison tasks kept in folders under edison/
(copied from vertical-cloud-lab/aerospace-am-reference-parts@561a5fa edison/run_edison.py; scrubs with this repo's scripts/edison_redact.py).

Each folder holds a query.txt. `submit` writes _task_id.json; `fetch` writes the full trajectory
(task_verbose.json), the formatted answer (answer.md), the reference list (references.txt) and any
artifacts (artifact-NN.md).

    python edison/run_edison.py submit <folder> LITERATURE|LITERATURE_HIGH
    python edison/run_edison.py wait <folder> [<folder> ...] [--max-minutes 45]
    python edison/run_edison.py fetch <folder>

`wait` blocks in Python (time.sleep), polls every 2 min, fetches each task as it finishes and
returns when all are done or the time limit is reached. Run it as one foreground call.
The API key is read from EDISON_PLATFORM_API_KEY and never printed.
"""

import datetime as dt
import json
import os
import re
import sys
import time
from pathlib import Path

from edison_client import EdisonClient, JobNames

sys.path.insert(0, str(next(q / "scripts" for q in Path(__file__).resolve().parents
                            if (q / "scripts" / "edison_redact.py").is_file())))
from edison_redact import scrub  # noqa: E402

HERE = Path(__file__).resolve().parent
DONE = {"success", "fail", "failed", "cancelled", "error"}


def client():
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def folder(name):
    path = HERE / name
    if not (path / "query.txt").exists():
        sys.exit(f"{path}/query.txt not found")
    return path


def submit(name, job):
    path = folder(name)
    query = (path / "query.txt").read_text().strip()
    task_id = client().create_task({"name": getattr(JobNames, job), "query": query})
    record = {"task_id": task_id, "job": job, "submitted_utc": dt.datetime.now(dt.UTC).isoformat()}
    (path / "_task_id.json").write_text(json.dumps(record, indent=2) + "\n")
    print(name, job, task_id)


def status(c, task_id):
    return str(c.get_task(task_id=task_id).status)


EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def redact(path):
    """Papers quoted in a trajectory can carry authors' e-mail addresses; this repo is public."""
    for f in path.iterdir():
        if f.is_file() and f.suffix in (".json", ".md", ".txt"):
            s = f.read_text()
            t = EMAIL.sub("[email redacted]", s)
            if t != s:
                f.write_text(t)


def fetch(name, c=None):
    c = c or client()
    path = folder(name)
    task_id = json.loads((path / "_task_id.json").read_text())["task_id"]
    task = c.get_task(task_id=task_id, verbose=True)
    data = task.model_dump(mode="json") if hasattr(task, "model_dump") else dict(task)
    data = scrub(data)  # e-mail addresses and phone numbers quoted from papers (CLAUDE.md, issue 458)
    (path / "task_verbose.json").write_text(json.dumps(data, indent=1) + "\n")
    answer = (((data.get("environment_frame") or {}).get("state") or {}).get("state") or {})
    answer = ((answer.get("response") or {}).get("answer")) or {}
    (path / "answer.md").write_text(scrub(answer.get("formatted_answer") or answer.get("answer") or "") + "\n")
    (path / "references.txt").write_text(scrub(answer.get("references") or "") + "\n")
    for key, text in sorted((answer.get("artifacts") or {}).items()):
        (path / f"{key}.md").write_text(scrub(str(text)) + "\n")
    redact(path)
    print(name, "fetched:", data.get("status"), len(answer.get("formatted_answer") or ""), "chars")


def wait(names, max_minutes):
    c = client()
    ids = {n: json.loads((folder(n) / "_task_id.json").read_text())["task_id"] for n in names}
    pending = set(names)
    deadline = time.time() + 60 * max_minutes
    while pending:
        for name in sorted(pending):
            s = status(c, ids[name])
            print(dt.datetime.now(dt.UTC).strftime("%H:%M:%S"), name, s, flush=True)
            if s in DONE:
                fetch(name, c)
                pending.discard(name)
        if not pending or time.time() > deadline:
            break
        time.sleep(120)
    print("still pending:", sorted(pending) or "none", flush=True)


if __name__ == "__main__":
    cmd, *rest = sys.argv[1:]
    if cmd == "submit":
        submit(rest[0], rest[1])
    elif cmd == "fetch":
        fetch(rest[0])
    elif cmd == "wait":
        limit = 45.0
        if "--max-minutes" in rest:
            i = rest.index("--max-minutes")
            limit = float(rest[i + 1])
            rest = rest[:i] + rest[i + 2 :]
        wait(rest, limit)
    else:
        sys.exit(__doc__)
