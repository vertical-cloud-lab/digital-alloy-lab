"""Fetch both Edison trajectories for the issue-323 field tests and save every artifact:
task_verbose.json (full trajectory), answer.md (formatted answer with references), and any
environment files or artifacts attached to the task (artifact-NN.*)."""
import json
import os
import pathlib

from edison_client import EdisonClient

OUT = pathlib.Path(__file__).resolve().parents[1]
client = EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def dump(obj):
    if hasattr(obj, "model_dump"):
        return obj.model_dump(mode="json")
    if hasattr(obj, "dict"):
        return obj.dict()
    return obj


for sub in ["edison-sim-theory", "edison-datasets-ml"]:
    d = OUT / sub
    tid = json.loads((d / "_task_id.json").read_text())["task_id"]
    task = client.get_task(task_id=tid, verbose=True)
    data = dump(task)
    (d / "task_verbose.json").write_text(json.dumps(data, indent=2, default=str) + "\n")
    env = data.get("environment_frame") or {}
    state = (env.get("state") or {}).get("state") or {}
    resp = state.get("response") or {}
    answer = (resp.get("answer") or {})
    text = answer.get("formatted_answer") or answer.get("answer") or data.get("formatted_answer") or data.get("answer")
    if text is None:
        # look for any long string field named like an answer
        def walk(o, path=""):
            if isinstance(o, dict):
                for k, v in o.items():
                    yield from walk(v, f"{path}/{k}")
            elif isinstance(o, list):
                for i, v in enumerate(o):
                    yield from walk(v, f"{path}[{i}]")
            elif isinstance(o, str) and len(o) > 2000:
                yield path, o
        cands = sorted(walk(data), key=lambda x: -len(x[1]))
        print(sub, "answer candidates:", [p for p, _ in cands[:5]])
        text = cands[0][1] if cands else ""
    (d / "answer.md").write_text(text + ("\n" if not text.endswith("\n") else ""))
    print(sub, "status", data.get("status"), "answer chars", len(text))
    # artifacts / files, if the job attached any
    n = 0
    for key in ["artifacts", "files", "outputs"]:
        for a in (data.get(key) or []):
            n += 1
            (d / f"artifact-{n:02d}.json").write_text(json.dumps(a, indent=2, default=str) + "\n")
    print(sub, "artifacts:", n, "top-level keys:", list(data.keys())[:20])
