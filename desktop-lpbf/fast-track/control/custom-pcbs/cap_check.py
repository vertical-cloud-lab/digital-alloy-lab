"""What-if: budget-35k's $35,000 cap check with this folder's rows added (issue 552).

    python cap_check.py

Copies budget-35k, bom-full and shop into a temporary folder and runs budget-35k's own budget.py there three times:
  1. as merged (the baseline);
  2. with the piston and hopper board: A23 from out/budget-adds.csv (5 PCBs, 2 assembled, at the upper end of the
     latest live estimate), A11 (the Teensy 4.1) dropped, and the VIBRATOR relay and its MOS module trimmed
     (out/budget-decisions.csv);
  3. as 2, plus the 24 V branch fuses (A24).
Writes the summaries to out/cap-check.txt and the cost lines in README.md. Nothing outside this folder changes. To
make the rows real, copy them into budget-35k's adds.csv and decisions.csv (numbered after issue 551's rows) and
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
DECS = HERE / "out" / "budget-decisions.csv"
BOARD, FUSES = "A23", "A24"
DROP = {"A11": "the Teensy 4.1"}


def read(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def write(path, rows, fields):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def run(ft):
    r = subprocess.run([sys.executable, "budget.py"], cwd=ft / "budget-35k", capture_output=True, text=True, check=True)
    line = r.stdout.strip().splitlines()[0]
    m = re.search(r"= \$([\d,.]+) against .*?\((PASS|FAIL), headroom \$(-?[\d,.]+)\)", line)
    return dict(line=line, total=float(m.group(1).replace(",", "")), result=m.group(2),
                headroom=float(m.group(3).replace(",", "")))


def scenario(adds_keep, decs):
    """Runs budget.py in a fresh copy with the given extra adds and decisions."""
    with tempfile.TemporaryDirectory() as d:
        ft = pathlib.Path(d) / "fast-track"
        for sub in ("budget-35k", "bom-full", "shop"):
            shutil.copytree(FT / sub, ft / sub)
        b = ft / "budget-35k"
        if adds_keep is not None:
            base = read(b / "adds.csv")
            fields = list(base[0].keys())
            write(b / "adds.csv", [r for r in base if r["add_id"] not in DROP] + adds_keep, fields)
            dbase = read(b / "decisions.csv")
            write(b / "decisions.csv", dbase + decs, list(dbase[0].keys()))
        return run(ft)


def board_price():
    sys.path.insert(0, str(HERE))
    import phb_parts
    rows = read(phb_parts.LIVE)
    lean = phb_parts.estimate(rows, phb_parts.LEAN)
    full = phb_parts.estimate(rows)
    t = max(r.get("jlc_read_utc", "") for r in rows)
    return lean["total"], full["total"], t


def replace_block(txt, name, body):
    a, b = f"<!-- BEGIN {name} -->", f"<!-- END {name} -->"
    if a not in txt or b not in txt:
        return txt
    pre, rest = txt.split(a, 1)
    return f"{pre}{a}\n{body}\n{b}{rest.split(b, 1)[1]}"


def main():
    (lo, hi), (flo, fhi), t = board_price()
    when = f"{t[11:16]} UTC on {t[:10]}" if len(t) >= 16 else t
    adds = read(ADDS)
    for r in adds:
        if r["add_id"] == BOARD:
            r["unit_usd"] = r["ext_usd"] = f"{round(hi):.2f}"
            r["price_basis"] = (f"control/custom-pcbs/out/jlc-estimate.md: ${lo:,.0f}-{hi:,.0f} for 5 PCBs with 2 assembled "
                                f"(upper end here); part prices live {when}, JLC's fees and the duty estimates")
            r["read_utc"] = t
    write(ADDS, adds, list(adds[0].keys()))
    decs = read(DECS)
    by = {r["add_id"]: r for r in adds}
    s0 = scenario(None, [])
    s1 = scenario([by[BOARD]], decs)
    s2 = scenario([by[BOARD], by[FUSES]], decs)
    lines = ["budget-35k as merged:", "  " + s0["line"], "",
             f"with the piston and hopper board ({BOARD} ${float(by[BOARD]['ext_usd']):,.2f}; A11 dropped; "
             f"B0397 and B0398 trimmed by one each):", "  " + s1["line"], "",
             f"and the 24 V branch fuses ({FUSES} ${float(by[FUSES]['ext_usd']):,.2f}):", "  " + s2["line"], ""]
    (HERE / "out" / "cap-check.txt").write_text("\n".join(lines))
    print("\n".join(lines))

    trims = s0["total"] - s1["total"] + float(by[BOARD]["ext_usd"])  # what A11 and the trims take out
    answer = "\n".join([
        f"- **Cost, and the cap is now tight.** PR 557 (merged into the fast-track branch this morning) put the T3 bed "
        f"in the\n  `now` list: budget-35k's `budget.py` now gives **${s0['total']:,.0f}, ${s0['headroom']:,.0f} under the cap**. "
        f"So the board goes\n  in lean: 5 PCBs with 2 assembled (one for FT-1, one spare), **${lo:,.0f}-{hi:,.0f}** "
        f"(all 5 assembled would be ${flo:,.0f}-{fhi:,.0f}).",
        f"  - The board alone, less what it replaces (the Teensy 4.1, the VIBRATOR relay and its MOS module): "
        f"**${s1['total']:,.0f}, {s1['result']}**\n    ({'$' + format(s1['headroom'], ',.0f') + ' under' if s1['headroom'] >= 0 else '$' + format(-s1['headroom'], ',.0f') + ' over'}).",
        f"  - With the 24 V branch fuses as well: **${s2['total']:,.0f}, {s2['result']}** "
        f"({'$' + format(s2['headroom'], ',.0f') + ' under' if s2['headroom'] >= 0 else '$' + format(-s2['headroom'], ',.0f') + ' over'}).",
        "  - Room has to come from somewhere for 551's board in any case (see [below](#cost-under-the-35000-cap)): "
        "issue 549's\n    PR 556 moves the Windows PC to `later`, which frees about $345 by its own run."])
    table = "\n".join([
        "| | `now` total | Against the cap |", "|---|---:|---|",
        f"| budget-35k as merged (with PR 557's T3 bed) | ${s0['total']:,.0f} | {s0['result']}, ${s0['headroom']:,.0f} under |",
        f"| + {BOARD}, the piston and hopper board: 5 PCBs, 2 assembled, with 2 Pico 2s, plugs, duty and half the DHL "
        f"shipment (upper end of ${lo:,.0f}-{hi:,.0f}, parts live {when}); less A11, the Teensy 4.1 ($31.50), and one "
        f"PLC-RSC relay and one MOS module (B0397, B0398 trimmed by one each) | ${s1['total']:,.0f} | {s1['result']}, "
        f"${abs(s1['headroom']):,.0f} {'under' if s1['headroom'] >= 0 else 'over'} |",
        f"| + {FUSES}, six 24 V branch fuse terminals with fuses and an end cover (${float(by[FUSES]['ext_usd']):,.2f}, live) "
        f"| ${s2['total']:,.0f} | {s2['result']}, ${abs(s2['headroom']):,.0f} {'under' if s2['headroom'] >= 0 else 'over'} |"])
    readme = HERE / "README.md"
    txt = replace_block(readme.read_text(), "cap-answer", answer)
    txt = replace_block(txt, "cap-table", table)
    readme.write_text(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
