"""Fetch the answers and artifacts of the tasks in edison-tasks.json.

Writes, next to this file:
  <key>.md                         the answer with its references
  artifacts/<key>__<name>.md       each table Edison attached to the trajectory
  artifacts/manifest.json          every artifact, including those not stored here

The `pqa:docs:*` artifact of each task is PaperQA's pickled document store
(50-150 MB, parsed full text of the papers it read). It is listed in the manifest
with its storage ID and size but is not written to the repository: it holds
publisher text, which this public repository does not redistribute, and two of
the four exceed GitHub's 100 MB file limit.

Usage: EDISON_PLATFORM_API_KEY=... python fetch.py [--wait]
`--wait` blocks until every task has finished (one foreground call; see CLAUDE.md).
"""
import json
import os
import pathlib
import re
import sys
import time

from edison_client import EdisonClient

from queries import QUERIES

HERE = pathlib.Path(__file__).resolve().parent
DONE = {"success", "fail", "failed", "cancelled", "error"}


def slug(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-").lower()[:70]


def main() -> None:
    client = EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])
    tasks = json.loads((HERE / "edison-tasks.json").read_text())
    if "--wait" in sys.argv:
        while True:
            status = {k: str(client.get_task(task_id=t).status) for k, t in tasks.items()}
            print(status, flush=True)
            if all(s in DONE for s in status.values()):
                break
            time.sleep(240)

    art_dir = HERE / "artifacts"
    art_dir.mkdir(exist_ok=True)
    manifest = {}
    for key, task_id in tasks.items():
        task = client.get_task(task_id=task_id)
        status = str(task.status)
        job = QUERIES[key][0]
        body = getattr(task, "formatted_answer", None) or getattr(task, "answer", None) or ""
        (HERE / f"{key}.md").write_text(
            f"# Edison {job}: {key}\n\n"
            f"- Task ID: `{task_id}`\n- Status: {status}\n- Submitted: {task.created_at:%Y-%m-%d %H:%M} UTC\n"
            f"- Fetched for issue 307 (atomate2, DataBridge, MatClaw, AtomisticSkills)\n\n"
            f"## Query\n\n{QUERIES[key][1]}\n\n## Answer\n\n{body}\n",
            encoding="utf-8",
        )
        print(f"{key}: {status}, answer {len(body)} chars")

        manifest[key] = []
        listing = client.list_files(trajectory_id=str(task_id))
        for item in listing.get("data", []) if isinstance(listing, dict) else listing:
            ds = item["data_storage"]
            entry = {
                "name": ds.get("name"),
                "data_storage_id": ds["id"],
                "description": ds.get("description"),
            }
            if str(ds.get("name", "")).startswith("pqa:docs:"):
                entry["stored"] = False
                entry["why"] = "PaperQA pickled document store (publisher full text); fetch with client.fetch_data_from_storage"
                meta = ds.get("metadata") or {}
                entry["bytes"] = meta.get("size") or meta.get("file_size")
            else:
                got = client.fetch_data_from_storage(data_storage_id=ds["id"])
                content = getattr(got, "content", None)
                if isinstance(content, str):
                    path = art_dir / f"{key}__{slug(ds['name'])}.md"
                    path.write_text(
                        f"# {ds['name']}\n\n{ds.get('description') or ''}\n\n"
                        f"Edison artifact of task `{task_id}` ({key}).\n\n{content}\n",
                        encoding="utf-8",
                    )
                    entry["stored"] = True
                    entry["file"] = path.name
                else:
                    entry["stored"] = False
                    entry["why"] = f"unexpected artifact type {type(got).__name__}"
            manifest[key].append(entry)
            print(f"   artifact: {entry['name']} -> {entry.get('file', 'not stored')}")
    (art_dir / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
