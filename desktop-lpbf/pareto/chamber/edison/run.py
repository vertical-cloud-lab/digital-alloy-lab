"""Submit, wait for and fetch this folder's Edison tasks (same pattern as desktop-lpbf/edison/run_edison.py).

    /tmp/venv/bin/python desktop-lpbf/pareto/chamber/edison/run.py submit <folder> LITERATURE
    /tmp/venv/bin/python desktop-lpbf/pareto/chamber/edison/run.py wait <folder> [--max-minutes 40]

`wait` blocks in Python (time.sleep), fetches the full trajectory (task_verbose.json), the answer (answer.md), the
references (references.txt) and any artifacts. The API key is read from EDISON_PLATFORM_API_KEY and never printed.
"""
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

from edison_client import EdisonClient, JobNames

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(next(p / "scripts" for p in HERE.parents if (p / "scripts" / "edison_redact.py").is_file())))
from edison_redact import scrub  # noqa: E402  (e-mails and phone numbers, issue 458)
DONE = {"success", "fail", "failed", "cancelled", "error"}


def client():
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def submit(name, job):
    path = HERE / name
    q = (path / "query.txt").read_text().strip()
    tid = client().create_task({"name": getattr(JobNames, job), "query": q})
    (path / "_task_id.json").write_text(json.dumps({"task_id": str(tid), "job": job, "submitted_utc": dt.datetime.now(dt.UTC).isoformat()}, indent=2) + "\n")
    print(name, job, "submitted")


def fetch(name, c):
    path = HERE / name
    tid = json.loads((path / "_task_id.json").read_text())["task_id"]
    task = c.get_task(task_id=tid, verbose=True)
    data = scrub(task.model_dump(mode="json") if hasattr(task, "model_dump") else dict(task))
    (path / "task_verbose.json").write_text(json.dumps(data, indent=1) + "\n")
    ans = (((data.get("environment_frame") or {}).get("state") or {}).get("state") or {})
    ans = ((ans.get("response") or {}).get("answer")) or {}
    (path / "answer.md").write_text((ans.get("formatted_answer") or ans.get("answer") or "") + "\n")
    (path / "references.txt").write_text((ans.get("references") or "") + "\n")
    for k, t in sorted((ans.get("artifacts") or {}).items()):
        (path / f"{k}.md").write_text(str(t) + "\n")
    print(name, "fetched:", data.get("status"), len(ans.get("formatted_answer") or ""), "chars")


def wait(name, max_minutes):
    c = client()
    tid = json.loads((HERE / name / "_task_id.json").read_text())["task_id"]
    t_end = time.time() + 60 * max_minutes
    while True:
        s = str(c.get_task(task_id=tid).status)
        print(dt.datetime.now(dt.UTC).strftime("%H:%M:%S"), name, s, flush=True)
        if s in DONE:
            fetch(name, c)
            return
        if time.time() > t_end:
            print("time limit; fetch later")
            return
        time.sleep(120)


if __name__ == "__main__":
    if sys.argv[1] == "submit":
        submit(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "wait":
        mm = float(sys.argv[sys.argv.index("--max-minutes") + 1]) if "--max-minutes" in sys.argv else 40
        wait(sys.argv[2], mm)
