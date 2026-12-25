"""Wait for the audit's Edison Analysis job, then fetch, redact and save everything it made.

    python benchmarks/partial_kgfn/audit/edison/fetch.py wait    # foreground only; blocks until done
    python benchmarks/partial_kgfn/audit/edison/fetch.py fetch

``wait`` polls inside one blocking Python call (``time.sleep``), as CLAUDE.md asks; never run it
in the background. ``fetch`` writes, next to this file:

- ``answer.md``: the reply, under the question;
- ``task.json``: status and bookkeeping fields;
- ``trajectory.json``: the verbose task record (every step the agent took);
- ``artifacts/``: every file the trajectory stored (notebooks, scripts, tables, its memory log),
  and ``artifacts/INDEX.md`` listing them with sizes and sha256.

Everything passes through ``scripts/edison_redact.py`` (e-mail addresses and phone numbers) before
it is written. This branch is older than that helper, so it is read from ``origin/main`` when the
working tree does not have it. Account identifiers (``user_id`` and the like) are dropped: they
say nothing about the analysis.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ART = HERE / "artifacts"
TERMINAL = {"success", "fail", "failed", "cancelled", "error", "truncated"}
DROP_KEYS = {"user_id", "user", "created_by", "group_id", "organization_id", "org_id", "embedding"}
TEXT_SUFFIXES = {".py", ".md", ".txt", ".csv", ".json", ".jsonl", ".ipynb", ".tex", ".log", ".yaml", ".yml", ".html"}


def load_scrub():
    """``scrub`` from scripts/edison_redact.py: the working tree's copy, or else main's."""
    local = ROOT / "scripts" / "edison_redact.py"
    if local.is_file():
        src = local.read_text()
    else:
        src = subprocess.run(["git", "show", "origin/main:scripts/edison_redact.py"], cwd=ROOT,
                             check=True, capture_output=True, text=True).stdout
    mod = types.ModuleType("edison_redact")
    exec(compile(src, "edison_redact.py", "exec"), mod.__dict__)  # noqa: S102  (the repo's own helper)
    return mod.scrub


def drop_ids(obj):
    """Remove account identifiers from nested dicts and lists."""
    if isinstance(obj, dict):
        return {k: drop_ids(v) for k, v in obj.items() if k not in DROP_KEYS}
    if isinstance(obj, list):
        return [drop_ids(v) for v in obj]
    return obj


def client():
    from edison_client import EdisonClient

    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def task_id() -> str:
    return json.loads((HERE / "_task_id.json").read_text())["task_id"]


def wait(max_minutes: float = 50.0, poll: float = 240.0) -> str:
    c, tid, t0 = client(), task_id(), time.time()
    while True:
        status = str(c.get_task(task_id=tid, lite=True).status)
        print(time.strftime("%H:%M:%S", time.gmtime()), "status:", status, flush=True)
        if status in TERMINAL or time.time() - t0 > max_minutes * 60:
            return status
        time.sleep(poll)


def save_bytes(name: str, data: bytes, scrub) -> Path:
    """Write one artifact, redacted when it is text. Returns the path written."""
    ART.mkdir(exist_ok=True)
    path = ART / Path(name).name
    if path.suffix.lower() in TEXT_SUFFIXES:
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            path.write_bytes(data)
        else:
            if path.suffix.lower() in {".json", ".ipynb"}:
                try:
                    path.write_text(json.dumps(drop_ids(scrub(json.loads(text))), indent=1) + "\n")
                    return path
                except json.JSONDecodeError:
                    pass
            if path.suffix.lower() == ".jsonl":
                out = []
                for line in text.splitlines():
                    try:
                        out.append(json.dumps(drop_ids(scrub(json.loads(line)))))
                    except json.JSONDecodeError:
                        out.append(scrub(line))
                path.write_text("\n".join(out) + "\n")
                return path
            path.write_text(scrub(text))
    else:
        path.write_bytes(data)
    return path


def fetch() -> None:
    scrub = load_scrub()
    c, tid = client(), task_id()
    task = c.get_task(task_id=tid)
    data = task.model_dump(mode="json")
    answer = scrub(data.get("formatted_answer") or data.get("answer") or "")
    meta = {k: data.get(k) for k in ("task_id", "status", "job_name", "created_at", "has_successful_answer",
                                      "total_cost", "total_queries") if k in data}
    (HERE / "task.json").write_text(json.dumps(scrub(meta), indent=1) + "\n")
    question = (HERE / "question.md").read_text()
    (HERE / "answer.md").write_text(
        f"# Edison Analysis reply (task `{tid}`, status {meta.get('status')})\n\n"
        "An opinion to check, not evidence: `AUDIT.md` says which of these numbers the audit's own\n"
        "scripts reproduce.\n\n"
        f"<details><summary>Question</summary>\n\n```text\n{question}\n```\n\n</details>\n\n{answer}\n")
    verbose = c.get_task(task_id=tid, verbose=True).model_dump(mode="json")
    (HERE / "trajectory.json").write_text(json.dumps(drop_ids(scrub(verbose)), indent=1, default=str) + "\n")
    print("answer:", len(answer), "chars; status", meta.get("status"), flush=True)

    listing = c.list_files(tid).get("data", [])
    rows = []
    for item in listing:
        ds = item.get("data_storage") or {}
        sid = item.get("data_storage_id") or ds.get("id")
        name = ds.get("name") or str(sid)
        try:
            got = c.fetch_data_from_storage(sid)
        except Exception as exc:  # noqa: BLE001  (keep going: one bad entry must not lose the rest)
            rows.append((name, "fetch failed: " + type(exc).__name__, "", ""))
            continue
        paths = got if isinstance(got, list) else [got]
        for g in paths:
            if g is None:
                rows.append((name, "empty", "", ""))
            elif isinstance(g, Path):
                out = save_bytes(g.name if len(paths) > 1 else name, g.read_bytes(), scrub)
                rows.append((out.name, "file", out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest()))
            else:  # RawFetchResponse
                content = getattr(g, "content", None)
                raw = content.encode() if isinstance(content, str) else (content or b"")
                fname = getattr(g, "filename", None) or name
                out = save_bytes(str(fname), raw, scrub)
                rows.append((out.name, "file", out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest()))
    ART.mkdir(exist_ok=True)
    lines = ["# Files stored by the Edison trajectory", "",
             "As saved here (after redaction). `sha256` is of the saved file.", "",
             "| file | kind | bytes | sha256 |", "|---|---|---|---|"]
    lines += [f"| `{n}` | {k} | {b} | `{h}` |" for n, k, b, h in rows]
    (ART / "INDEX.md").write_text("\n".join(lines) + "\n")
    print(len(rows), "trajectory files listed", flush=True)


if __name__ == "__main__":
    {"wait": wait, "fetch": fetch}[sys.argv[1]]()
