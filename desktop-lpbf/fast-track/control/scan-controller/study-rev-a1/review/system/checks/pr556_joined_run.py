"""PR 556's own joined test of hold, resume and take-up (its answer to S13), run from the review's side.

    python pr556_joined_run.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

PR 556 at 9ebcd61a added tests/pr510_join.py, which merges PR 510's `ftctl/` (pinned at bda5bdc4) with its own in a
temporary folder, and tests/pr510_scenarios.py, which runs eleven cases on the result with the fake controller and
with the firmware's C core. This script calls those two files as they are and prints a short table of what each
case did, so the result can be read without their test's asserts: which layers were held and redone, how the
controller's own report ended each list, which prompts the operator saw, and how the host beat fared.

It needs PR 510's commit in the same clone (`git fetch origin claude/ft1-ftctl-features-20261217`). Nothing in
either checkout is written: the join goes to a temporary folder.

No hardware is involved. What this shows is what the joined code does on a simulated machine, with the board's
latch as logic. The join and the cases are PR 556's work, not this review's; `hold_resume.py` is the review's own,
cruder join that found the problem.
"""
import json
import pathlib
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
control = pathlib.Path(sys.argv[1]).resolve()
tests = control / "tests"
sys.path.insert(0, str(tests))

import pr510_join  # noqa: E402

out = {"pr510_commit": pr510_join.PR510[:8], "why_not": pr510_join.missing()}
if out["why_not"] is None:
    work = pathlib.Path(tempfile.mkdtemp(prefix="joined_"))
    done = pr510_join.join(work / "control")
    out["join"] = dict(conflicts=done["conflicts"], extra=done["extra"],
                       files=dict(only_pr556=done["ours_only"], only_pr510=done["theirs_only"],
                                  same=len(done["same"]), merged=len(done["merged"])))
    r = subprocess.run([sys.executable, "-B", str(tests / "pr510_scenarios.py"), str(work / "control"),
                        str(work / "cases.json")], capture_output=True, text=True, timeout=1500)
    out["scenarios_exit_code"] = r.returncode
    cases = json.loads((work / "cases.json").read_text()) if r.returncode == 0 else {}
    for kind, by_name in cases.items():
        if by_name is None:
            out[kind] = "no C compiler"
            continue
        table = out[kind] = {}
        for name, c in by_name.items():
            if "error" in c:
                table[name] = dict(error=c["error"][:300])
                continue
            runs = [("first_run", c["first_run"]), ("take_up", c["take_up"])] if "first_run" in c else [("run", c)]
            row = table[name] = {}
            for label, x in runs:
                if x is None:
                    row[label] = None
                    continue
                row[label] = dict(
                    result=x["result"], fault=x["fault"], layers_done=x["layers_done"],
                    holds=[[h["layer"], h["code"], h["next_layer"]] for h in x["holds"]],
                    # one row a layer attempt: layer, complete, held, redo, the controller's report said END
                    layer_rows=x["rows"],
                    list_reports=x["reports"], lists_run=x["lists_run"], prompts=x["prompts"],
                    board_reset_presses=len(x["reset_presses"]), controller_fault_left=x["controller_fault"],
                    controller_armed_left=x["controller_armed"], latch_left=x["latch"], emission_left=x["emission"],
                    controller_ready=x["controller_ready"])
                if "beat" in x:
                    row[label]["host_beat"] = x["beat"]
            if "state_file" in c:
                row["state_file"] = c["state_file"]
    # the review's own reading of the result, case by case
    def clean(x):
        return (x["result"] == "complete" and x["fault"] is None and not x["controller_fault_left"]
                and not x["controller_armed_left"] and not x["emission_left"]
                and all(r[4] == 1 for r in x["layer_rows"] if r[1]))
    summary = out["summary"] = {}
    for kind in ("fake", "core"):
        if not isinstance(out.get(kind), dict):
            continue
        t = out[kind]
        last = {n: (c.get("take_up") or c.get("run")) for n, c in t.items() if "error" not in c}
        summary[kind] = dict(
            cases=len(t), errors=sum("error" in c for c in t.values()),
            end_complete_and_left_clean=sum(1 for x in last.values() if x and clean(x)),
            a_cut_layer_logged_complete=sum(1 for x in last.values() if x for r in x["layer_rows"]
                                            if r[1] and r[4] != 1),
            most_board_reset_presses_in_one_run=max(x["board_reset_presses"] for x in last.values() if x))

text = json.dumps(out, indent=1)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
