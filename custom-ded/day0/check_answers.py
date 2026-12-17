"""Sets Facilities' three plan-picking answers every way and checks the generators handle each (issue 512).

Questions A2 (is 1PA-3,5 live?), A7 (is the twist-lock free?) and A9 (is 1PA-12 free?) pick the plan. Their answers go
into `power_budget.py`'s `FACILITY` table as True or False (`circuit_1pa35_live`, `twistlock_free`,
`circuit_1pa12_free`). Until Facilities answers, all three are None, so the code that runs once an answer arrives is
never exercised. This sets each of the three to None, True or False (27 combinations) in a scratch copy, reruns
power_budget.py, routes.py and circuits.py there, and checks:

1. every generator exits 0;
2. the allocation table in facilities-request.md has a row for each plan the answers still allow, and no other: plan I
   when A2 and A7 are both yes, II when only A2 is, III when only A7 is, IV when neither, all four while both are open;
3. its cost column follows A9: 1PA-12's cost with the new circuit's in brackets while A9 is open, one cost once it's
   answered, and the note under the table says which;
4. circuits.py names one plan, with where the rest of FT-1 goes, once all three are answered.

It also reruns check_day0.py's prose checks in each scratch copy and lists the hand-typed numbers an answer would make
wrong (information, not a failure: check_day0.py on the real files catches them once an answer is entered).

Writes nothing in the repo. Exit 0 if 1-4 hold for all 27 combinations, 1 if not.

    python custom-ded/day0/check_answers.py          # about 30 s
    python custom-ded/day0/check_answers.py --quick  # the 8 fully answered combinations only
"""
from __future__ import annotations

import importlib.util
import itertools
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DED = HERE.parent
GENERATORS = ["design/power_budget.py", "day0/routes.py", "day0/circuits.py"]
COPY = ["day0", "design", "safety"]
KEYS = [("circuit_1pa35_live", "A2"), ("twistlock_free", "A7"), ("circuit_1pa12_free", "A9")]
WORD = {None: "open", True: "yes", False: "no"}


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


CI = _load("circuits_for_answers", HERE / "circuits.py")
WHEN = {p["when"]: p["key"] for p in CI.PLANS}
PLAN_ANSWERS = CI.PLAN_ANSWERS


def set_answers(budget: Path, answers: dict[str, bool | None]) -> None:
    """Writes the answers into a scratch copy's FACILITY table, as a person would after Facilities replies."""
    text = budget.read_text()
    for key, value in answers.items():
        pat = re.compile(rf'("{key}": dict\(value=)None, status="unknown"')
        if len(pat.findall(text)) != 1:
            raise SystemExit(f"power_budget.py: FACILITY['{key}'] isn't 'value=None, status=\"unknown\"' any more; "
                             "update check_answers.py")
        if value is not None:
            text = pat.sub(lambda m: f'{m.group(1)}{value}, status="confirmed"', text)
    budget.write_text(text)


def expected_plans(a2, a7) -> list[str]:
    return [p for p, (x2, x7) in PLAN_ANSWERS.items() if (a2 is None or a2 == x2) and (a7 is None or a7 == x7)]


def table_rows(request: Path) -> tuple[list[list[str]], str]:
    text = request.read_text()
    m = re.search(r"<!-- allocation-table:start -->\n(.*?)<!-- allocation-table:end -->", text, re.S)
    if not m:
        return [], ""
    lines = m.group(1).strip().splitlines()
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in lines[2:] if ln.startswith("|")]
    note = next((ln for ln in lines if ln and not ln.startswith("|")), "")
    return rows, note


def one_combination(a2, a7, a9) -> dict:
    answers = dict(zip([k for k, _ in KEYS], (a2, a7, a9)))
    problems, prose_bad = [], []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "custom-ded"
        for d in COPY:
            shutil.copytree(DED / d, root / d, ignore=shutil.ignore_patterns("__pycache__"))
        set_answers(root / "design" / "power_budget.py", answers)
        stdout = {}
        for g in GENERATORS:
            r = subprocess.run([sys.executable, str(root / g)], cwd=root.parent, capture_output=True, text=True)
            stdout[g] = r.stdout
            if r.returncode:
                problems.append(f"{g} failed: {(r.stderr or r.stdout).strip()[-200:]}")
        if not problems:
            rows, note = table_rows(root / "day0" / "facilities-request.md")
            got = [WHEN.get(r[0], f"? {r[0]}") for r in rows]
            want = expected_plans(a2, a7)
            if got != want:
                problems.append(f"the request's table shows plans {got or 'none'}, expected {want}")
            bracketed = [";" in r[-1] for r in rows]
            if a9 is None and not all(bracketed):
                problems.append("A9 is open but a row has no bracketed new-circuit cost")
            if a9 is not None and any(bracketed):
                problems.append("A9 is answered but a row still brackets two costs")
            want_note = {None: "In brackets: with the rest of FT-1 on a new 120 V circuit",
                         True: "With the rest of FT-1 on 1PA-12 (A9).",
                         False: "With the rest of FT-1 on a new 120 V circuit, since 1PA-12 isn't free (A9)."}[a9]
            if want_note not in note:
                problems.append(f"the note under the table doesn't say '{want_note}'")
            applies = re.search(r"applies now: (.*)", stdout["day0/circuits.py"])
            applies = applies.group(1).strip() if applies else ""
            if None not in (a2, a7, a9):
                where = "1PA-12" if a9 else "a new circuit"
                plan = want[0]
                if applies != f"plan {plan}, with the rest of FT-1 on {where}":
                    problems.append(f"circuits.py says '{applies}', expected plan {plan} with FT-1's rest on {where}")
            # the prose numbers this answer would make wrong (information only)
            r = subprocess.run([sys.executable, str(root / "day0" / "check_day0.py")], cwd=root.parent,
                               capture_output=True, text=True)
            prose_bad = [ln.split("|")[2].strip() for ln in r.stdout.splitlines()
                         if ln.startswith("|") and ln.rstrip().endswith("| **no** |")]
    return dict(answers=(a2, a7, a9), problems=problems, prose_bad=prose_bad)


def main() -> int:
    quick = "--quick" in sys.argv
    values = (True, False) if quick else (None, True, False)
    results = [one_combination(*c) for c in itertools.product(values, repeat=3)]
    print("## Facilities' answers, every combination (A2 1PA-3,5 live, A7 twist-lock free, A9 1PA-12 free)\n")
    print("| A2 | A7 | A9 | Plans in the request | Checks | Hand-typed numbers the answers make wrong |")
    print("|---|---|---|---|---|---|")
    failed = 0
    for res in results:
        a2, a7, a9 = res["answers"]
        failed += bool(res["problems"])
        checks = "pass" if not res["problems"] else "**fail**: " + "; ".join(res["problems"])
        prose = ", ".join(res["prose_bad"]) if res["prose_bad"] else "none"
        print(f"| {WORD[a2]} | {WORD[a7]} | {WORD[a9]} | {', '.join(expected_plans(a2, a7))} | {checks} | {prose} |")
    print(f"\n{len(results) - failed} of {len(results)} combinations pass.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
