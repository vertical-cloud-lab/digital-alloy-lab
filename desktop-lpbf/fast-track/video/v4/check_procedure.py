"""The render gate for version 4 (#363): re-run the procedure check on procedure.yaml and exit 1 if it fails.

    python check_procedure.py            # prints the counts; writes out/gate.json and the gate's verdict atop out/check.md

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


SOFT = {"refit": "a part taken off and put back so a tool can reach a screw (the take-off and refit steps are in the "
                  "procedure)",
        "floats": "nothing within 1 mm in the model: flagged on screen as an open item (what holds it up isn't drawn)",
        "access": "a hex key's axis blocked by a part already in place: each accepted with its reason in "
                  "out/access_known.md, to be checked on the real parts"}


def report(ok, hard):
    """The gate's verdict atop out/check.md (the full check, written by procedure4.py, also lists the soft findings,
    which don't stop the render), and out/gate.json."""
    chk = json.load(open(HERE / "out" / "check.json"))
    F = chk["findings"]
    known = set(json.load(open(HERE / "out" / "access_known.json"))) if (HERE / "out" / "access_known.json").exists() else set()
    counts = {k: len(v) for k, v in hard.items()}
    soft = {k: len(F.get(k, [])) for k in SOFT}
    json.dump(dict(gate="PASS" if ok else "FAIL", hard=counts, soft=soft, accepted_access=len(known)),
              open(HERE / "out" / "gate.json", "w"), indent=1)
    md = (HERE / "out" / "check.md").read_text().split("\n")
    if md and md[0].startswith("# Procedure check"):
        md = md[1:]
    while md and md[0].startswith(("**Render gate", "The full check", "- **")) or (md and not md[0].strip()):
        md = md[1:]
    head = ["# Procedure check", "",
            f"**Render gate ([`check_procedure.py`](../check_procedure.py), run before every chapter is drawn): "
            f"{'PASS' if ok else 'FAIL'}.** Steps before a prerequisite: {counts['order']}; units placed twice: "
            f"{counts['twice']}; never placed: {counts['never']}; cables and hoses before either end: "
            f"{counts['line_ends']}; blocked hex keys not accepted: {counts['access']}.", "",
            "The full check below also lists the soft findings, which are open items rather than render failures:"]
    head += [f"- **{k}: {soft[k]}**: {SOFT[k]}" for k in SOFT] + [""]
    (HERE / "out" / "check.md").write_text("\n".join(head + md))


if __name__ == "__main__":
    ok, hard = gate()
    report(ok, hard)
    sys.exit(0 if ok else 1)
