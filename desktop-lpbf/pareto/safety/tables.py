"""Refresh the generated blocks in README.md (between <!-- BEGIN x --> and <!-- END x --> markers).

    python desktop-lpbf/pareto/safety/tables.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gate  # noqa: E402


def as_drawn() -> str:
    r = gate.check(gate.ft1_as_drawn())
    rows = ["| Rule | Why FT-1 as drawn fails | Fix in `baseline()` (option id) |", "|---|---|---|"]
    for a in r["areas"].values():
        for f in a["failed"]:
            rows.append(f"| {f['rule']} | {f['why']} | {gate.BASELINE_FIXES.get(f['rule'], '')} |")
    b = gate.check(gate.baseline())
    rows += ["", f"`baseline()`: **{'PASS' if b['pass'] else 'FAIL'}**. Approvals it still needs (all estimates, weeks "
                 "low / expected / high):", "", "| Need | Who | Weeks | When |", "|---|---|---|---|"]
    for n in b["needs"]:
        rows.append(f"| {n['what']} | {n['who']} | {' / '.join(str(x) for x in n['weeks'])} | "
                    f"{'in parallel with ordering and assembly' if n['when'] == 'parallel' else 'after assembly (in series)'} |")
    aw = b["approval_weeks"]
    rows += ["", f"The longest approval track runs {aw['parallel'][1]} weeks (range {aw['parallel'][0]}–"
                 f"{aw['parallel'][2]}) alongside ordering and assembly; after assembly the steps add "
                 f"{aw['after_assembly'][1]} weeks (range {aw['after_assembly'][0]}–{aw['after_assembly'][2]})."]
    return "\n".join(rows)


def numbers() -> str:
    md = (HERE / "out" / "nhz-300w.md").read_text().splitlines()
    keep, out = False, []
    for line in md:
        if line.startswith("## A."):
            keep = True
        if keep:
            out.append(line.replace("## ", "### "))
    return "\n".join(out).strip()


BLOCKS = {"rules": gate.rules_markdown, "asdrawn": as_drawn, "numbers": numbers}


def main():
    p = HERE / "README.md"
    s = p.read_text()
    for name, fn in BLOCKS.items():
        pat = re.compile(rf"(<!-- BEGIN {name} -->\n).*?(<!-- END {name} -->)", re.S)
        if not pat.search(s):
            raise SystemExit(f"README.md has no {name} block")
        s = pat.sub(lambda m: m.group(1) + fn() + "\n" + m.group(2), s)
    p.write_text(s)
    print("README.md blocks refreshed:", ", ".join(BLOCKS))


if __name__ == "__main__":
    main()
