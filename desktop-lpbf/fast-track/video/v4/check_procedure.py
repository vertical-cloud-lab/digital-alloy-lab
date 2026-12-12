"""The render gate for version 4 (#363): re-run the procedure check on procedure.yaml and exit 1 if it fails.

    python check_procedure.py            # prints the counts; out/check.json and out/check.md are rewritten

render4.py calls gate() before drawing a frame. The hard failures are: a step before one of its prerequisites, a unit
placed twice or never, a line before either of its ends, and a screw whose tool axis is blocked by a part already in
place, unless that screw is listed in out/access_known.json with the reason it is left (an open item in PROCEDURE.md).
"""
import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def gate(verbose=True):
    import procedure4 as P
    import units4 as U
    doc = yaml.safe_load(open(HERE / "procedure.yaml"))
    stage_units = {st: U.load(st) for st in P.STAGES}
    ok, F = P.check(doc["steps"], stage_units)
    F.pop("_blocks", None)
    F.pop("_refit", None)
    known = set(json.load(open(HERE / "out" / "access_known.json"))) if (HERE / "out" / "access_known.json").exists() else set()
    hard = {k: [x for x in F.get(k, []) if not (k == "access" and x in known)] for k in ("order", "twice", "never", "line_ends", "access")}
    passed = not any(hard.values())
    if verbose:
        print("procedure check:", "PASS" if passed else "FAIL", {k: len(v) for k, v in hard.items()},
              f"(known access items: {len([x for x in F.get('access', []) if x in known])})")
    return passed, hard


if __name__ == "__main__":
    ok, hard = gate()
    sys.exit(0 if ok else 1)
