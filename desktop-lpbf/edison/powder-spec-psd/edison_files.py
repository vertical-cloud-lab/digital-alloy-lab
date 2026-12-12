"""Fetch the files an Edison task wrote (skipping pickled document stores) and scrub e-mail addresses and phone
numbers from every text artifact of the task folder, as PR 175's runner did. The API key is read from
EDISON_PLATFORM_API_KEY and never printed.

    python -I edison_files.py <task folder>
"""
import json
import os
import re
import sys
from pathlib import Path

from edison_client import EdisonClient

PATTERNS = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[email redacted]"),
    (re.compile(r"(?i)\b(?:tel|phone|fax)\b\.?:?\s*[\d\s().+-]{7,}\d"), "[phone redacted]"),
    (re.compile(r"\+\d[\d\s().-]{8,}\d"), "[phone redacted]"),
]
TEXT = {".md", ".txt", ".json", ".jsonl", ".csv", ".bib", ".py", ".ipynb"}


def scrub_text(text):
    for pat, rep in PATTERNS:
        text = pat.sub(rep, text)
    return text


def main(folder):
    folder = Path(folder)
    task_id = json.loads((folder / "_task_id.json").read_text())["task_id"]
    c = EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])
    try:
        files = c.list_files(trajectory_id=task_id)
    except Exception as exc:  # literature jobs may have no output files
        print("list_files:", type(exc).__name__, str(exc)[:200])
        files = {"data": []}
    for entry in files.get("data", []):
        (entry.get("data_storage") or {}).pop("user_id", None)
    (folder / "files.json").write_text(json.dumps(files, indent=1, default=str) + "\n")
    print("files listed:", len(files.get("data", [])))
    seen = set()
    for entry in files.get("data", []):
        ds = entry.get("data_storage") or {}
        rel = (ds.get("file_path") or ds.get("name") or ds["id"]).removeprefix("/workspace/").lstrip("/")
        if rel in seen or ds.get("is_collection"):
            continue
        seen.add(rel)
        dest = folder / "files" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        size = (ds.get("metadata") or {}).get("size")
        if rel.endswith(".pkl"):
            dest.with_name(dest.name + ".SKIPPED.txt").write_text(
                f"Pickled PaperQA document store {ds.get('name')} ({size} bytes), data_storage_id {ds['id']}: "
                "not committed (opaque, and over GitHub's file size limit).\n")
            print("skipped", rel, size)
            continue
        got = c.fetch_data_from_storage(data_storage_id=ds["id"])
        if isinstance(got, list):
            got = got[0] if got else None
        if isinstance(got, Path) and got.is_dir():
            dest.with_name(dest.name + ".SKIPPED.txt").write_text("Unpacked bundle; not committed.\n")
            print("skipped bundle", rel)
            continue
        if isinstance(got, Path):
            data = got.read_bytes()
        elif got is not None and getattr(got, "content", None) is not None:
            data = got.content if isinstance(got.content, bytes) else str(got.content).encode()
        else:
            print("could not fetch", rel, type(got).__name__)
            continue
        if dest.suffix in TEXT:
            data = scrub_text(data.decode("utf-8", errors="replace")).encode()
        dest.write_bytes(data)
        print("saved", rel, len(data))
    for path in sorted(folder.glob("*")):
        if path.is_file() and path.suffix in TEXT and path.name != "_task_id.json":
            before = path.read_text()
            after = scrub_text(before)
            if after != before:
                path.write_text(after)
                print("scrubbed", path.name, sum(len(p.findall(before)) for p, _ in PATTERNS), "matches")


if __name__ == "__main__":
    main(sys.argv[1])
