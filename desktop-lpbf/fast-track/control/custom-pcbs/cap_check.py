"""What-if: budget-35k's $35,000 cap check with this folder's rows added (issue 552).

    python cap_check.py

Copies budget-35k, bom-full and shop into a temporary folder and runs budget.py there as merged (the baseline). Then
it adds out/budget-adds.csv to adds.csv, drops the rows those adds replace (A11, the Teensy 4.1) and runs it again.
The board's row (A22) takes the upper end of the JLC estimate from out/phb-parts-live.csv, so it follows the latest
live read. Writes both summaries to out/cap-check.txt and the cost lines in README.md. Nothing in the repo outside
this folder changes. To make the rows real, copy them into budget-35k/adds.csv (numbered after issue 551's rows) and
run budget.py there.
"""
from __future__ import annotations

import csv
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent.parent
ADDS = HERE / "out" / "budget-adds.csv"
DROP = {"A11": ("the Teensy 4.1: the board's Pico 2 runs the piston", 31.50)}
BOARD = "A22"


def run(ft):
    r = subprocess.run([sys.executable, "budget.py"], cwd=ft / "budget-35k", capture_output=True, text=True, check=True)
    line = r.stdout.strip().splitlines()[0]
    m = re.search(r"= \$([\d,.]+) against .*?\((PASS|FAIL), headroom \$(-?[\d,.]+)\)", line)
    return line, float(m.group(1).replace(",", "")), m.group(2), float(m.group(3).replace(",", ""))


def board_price():
    sys.path.insert(0, str(HERE))
    import phb_parts
    with open(phb_parts.LIVE) as fh:
        rows = list(csv.DictReader(fh))
    e = phb_parts.estimate(rows)
    t = max(r.get("jlc_read_utc", "") for r in rows)  # e.g. 2026-12-17T08:35Z
    return e["total"], (f"{t[11:16]} UTC on {t[:10]}" if len(t) >= 16 else t)


def replace_block(txt, name, body):
    a, b = f"<!-- BEGIN {name} -->", f"<!-- END {name} -->"
    if a not in txt or b not in txt:
        return txt
    pre, rest = txt.split(a, 1)
    return f"{pre}{a}\n{body}\n{b}{rest.split(b, 1)[1]}"


def main():
    (lo, hi), when = board_price()
    with open(ADDS, newline="") as fh:
        new = list(csv.DictReader(fh))
    for r in new:
        if r["add_id"] == BOARD:
            r["unit_usd"] = r["ext_usd"] = f"{round(hi):.2f}"
            r["price_basis"] = (f"control/custom-pcbs/out/jlc-estimate.md: ${lo:,.0f}-{hi:,.0f} for 5 (upper end here); "
                                f"part prices live {when}, JLC's fees and the duty estimates")
            r["read_utc"] = max(x.get("jlc_read_utc", "") for x in csv.DictReader(open(HERE / "out" / "phb-parts-live.csv")))
    with open(ADDS, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(new[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(new)
    with tempfile.TemporaryDirectory() as d:
        ft = pathlib.Path(d) / "fast-track"
        for sub in ("budget-35k", "bom-full", "shop"):
            shutil.copytree(FT / sub, ft / sub)
        base = run(ft)
        adds = ft / "budget-35k" / "adds.csv"
        with open(adds, newline="") as fh:
            rows = [r for r in csv.DictReader(fh) if r["add_id"] not in DROP]
        with open(adds, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
            w.writeheader()
            w.writerows(rows + new)
        after = run(ft)
    lines = ["budget-35k as merged:", "  " + base[0], "",
             "with out/budget-adds.csv added (" + ", ".join(f"{r['add_id']} ${float(r['ext_usd']):,.2f}" for r in new) + ")"
             + " and " + ", ".join(f"{k} dropped ({v[0]})" for k, v in DROP.items()) + ":", "  " + after[0], ""]
    (HERE / "out" / "cap-check.txt").write_text("\n".join(lines))
    print("\n".join(lines))

    by = {r["add_id"]: r for r in new}
    answer = (f"- **Cost:** the board is **${lo:,.0f}-{hi:,.0f} for an order of 5** (${lo / 5:,.0f}-{hi / 5:,.0f} a board). "
              f"With it at the upper end, a\n  spare AS5311 board and the 24 V branch fuses added to budget-35k's list and the "
              f"Teensy 4.1 taken out,\n  budget-35k's own `budget.py` gives a `now` total of **${after[1]:,.0f}: {after[2]}, "
              f"${after[3]:,.0f} under the cap**, before\n  551's board ([below](#cost-under-the-35000-cap)).")
    table = "\n".join([
        "| | Now | Basis |", "|---|---:|---|",
        f"| budget-35k as merged (PR 547) | ${base[1]:,.0f} | `budget.py` |",
        f"| {BOARD}: the piston and hopper board, 5 from JLC with the Pico 2s, plugs, duty and half the DHL shipment "
        f"| +${float(by[BOARD]['ext_usd']):,.0f} | upper end of ${lo:,.0f}-{hi:,.0f} (parts live, {when}) |",
        f"| A23: a spare AS5311 adapter board | +${float(by['A23']['ext_usd']):,.2f} | BOM (A16's basis) |",
        f"| A24: six 24 V branch fuse terminals (Phoenix UT 4-HESI) with fuses | +${float(by['A24']['ext_usd']):,.0f} "
        f"| upper end; terminals $9.39 each, live |",
        *[f"| less {k}, {v[0].split(':')[0]} | −${v[1]:,.2f} | BOM |" for k, v in DROP.items()],
        f"| **`now` total** | **${after[1]:,.0f}** | **{after[2]}, ${after[3]:,.0f} under the cap** |"])
    readme = HERE / "README.md"
    txt = replace_block(readme.read_text(), "cap-answer", answer)
    txt = replace_block(txt, "cap-table", table)
    readme.write_text(txt)
    return 0 if after[2] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
