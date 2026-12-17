"""What-if: budget-35k's $35,000 cap check with this folder's rows added (issue 552).

    python cap_check.py

Copies budget-35k, bom-full and shop into a temporary folder, runs budget.py there as merged (the baseline), then adds
out/budget-adds.csv to adds.csv, drops the rows those adds replace (A11, the Teensy 4.1) and runs it again. Writes both
summaries to out/cap-check.txt. Nothing in the repo outside this folder changes. To make the rows real, copy them into
budget-35k/adds.csv (renumbered if 551's board has taken those ids) and run budget.py there.
"""
from __future__ import annotations

import csv
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent.parent
DROP = {"A11": "the Teensy 4.1: the board's Pico 2 runs the piston"}


def run(ft):
    r = subprocess.run([sys.executable, "budget.py"], cwd=ft / "budget-35k", capture_output=True, text=True, check=True)
    return r.stdout.strip().splitlines()[0]


def main():
    with tempfile.TemporaryDirectory() as d:
        ft = pathlib.Path(d) / "fast-track"
        for sub in ("budget-35k", "bom-full", "shop"):
            shutil.copytree(FT / sub, ft / sub)
        base = run(ft)
        adds = ft / "budget-35k" / "adds.csv"
        with open(adds, newline="") as fh:
            rows = [r for r in csv.DictReader(fh) if r["add_id"] not in DROP]
        with open(HERE / "out" / "budget-adds.csv", newline="") as fh:
            new = list(csv.DictReader(fh))
        with open(adds, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
            w.writeheader()
            w.writerows(rows + new)
        after = run(ft)
    lines = ["budget-35k as merged (PR 547):", "  " + base, "",
             "with out/budget-adds.csv added (" + ", ".join(f"{r['add_id']} ${float(r['ext_usd']):,.2f}" for r in new) + ")"
             + " and " + ", ".join(f"{k} dropped ({v})" for k, v in DROP.items()) + ":", "  " + after, ""]
    (HERE / "out" / "cap-check.txt").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
