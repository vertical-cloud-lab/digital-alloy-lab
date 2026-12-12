#!/usr/bin/env python3
"""One BOM: check that bom.csv, the lists that roll up into it, and the notes that quote its total all agree (issue #260).

    python analysis/audit/bom_reconcile.py            # writes analysis/out/audit/bom-reconcile.md; exit 1 on any disagreement

bom.csv is the one total. Four lists roll up into lines of it, and each is checked against its line here:

  fasteners.csv        (cad/fastener_bom.py)                 -> FX
  monitoring-bom.csv   (analysis/monitoring/fab/build_bom.py) -> T4 (steps 0-6) and T5 (steps 7-8, qty 0: an option)
  electrical-bom.csv   (analysis/electrical/bom_build.py)     -> the rows in analysis/out/electrical/bom_proposed_rows.csv
  optics-bom.csv       (analysis/optics/optics_bom.py)        -> the lines named in OPTICS below

Run those four generators first if the model or a list changed. The other CSVs beside bom.csv (mcmaster-parts.csv,
analysis/audit/audit-prices.csv, seal-parts.csv, safety-parts.csv, vendor-parts.csv, options-*.csv) are records of prices
as fetched, with alternatives and superseded rows left in; they do not sum to a BOM line and are not checked here.

The last section looks for the BOM total in every note that quotes it (QUOTES below) and says which agree.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent          # desktop-lpbf/
OUT = ROOT / "analysis" / "out" / "audit"
TOL = 0.005

# optics-bom.csv: how the sum of a line's rows (qty > 0) relates to the bom.csv line.
#   equal        the line is the list's sum
#   equal+extra  the line is the list's sum plus a named amount the optics list does not carry
#   low / high   the list is the line's low or high end (the line's other end is an alternative named in bom.csv)
#   part         the list is part of the line (the rest is priced elsewhere): the sum must not exceed the line
OPTICS = {
    "L4": ("equal", None, "shutter O3 + commissioning dump O4"),
    "L5": ("high", None, "SCANLAB basiCube 20; the low end is the Thorlabs QS20XY-Y1 with its supply (since D8; it was a Sino-Galvo head)"),
    "L6": ("low", None, "Thorlabs FTH160-1064 and two windows; the high end is an industrial fused-silica lens"),
    "L7": ("equal", None, "chamber window O11"),
    "M6": ("equal", None, "camera, filter and wedge (the in-chamber LED bar and its $20-60 left this line 2026-12-09, decisions.md item 7)"),
    "S5": ("high", None, "Thorlabs LW1P1/M; the low end is the Laser Safety Industries acrylic"),
    "S6": ("equal", None, "two pairs of LG1 eyewear"),
    "T1": ("equal", None, "power head O14 with its stand and readout"),
    "T2": ("equal", None, "coaxial photodiode and its optics"),
    "T3": ("equal", None, "calibration kit O24-O26"),
    "A2": ("part", None, "cover slides; liners and the vacuum are priced in options-mcmaster.csv and safety-parts.csv"),
    "F5": ("part", None, "shims and field-stop inserts; the bridge stock is in audit-prices.csv"),
}

# Notes that quote the BOM total: (file, regex with two groups, what it is). Every match must equal the total, rounded to $1.
MONEY = r"\$?([0-9]{2,3},[0-9]{3})"
QUOTES = [
    ("README.md", r"\*\*Total: " + MONEY + r" [–-] " + MONEY + r"\*\*", "§6's total line"),
    ("completeness-audit.md", r"BOM total now " + MONEY + r" - " + MONEY, "the generated part's first line"),
    ("completeness-audit.md", r"before, " + MONEY + r" [–-] " + MONEY + r" now", "the generated part's total"),
    ("completeness-audit.md", r"\*\*Today's total \(\d{4}-\d\d-\d\d\): " + MONEY + r" [–-] " + MONEY + r"\*\*", "the head's dated total"),
    ("cost-scenarios.md", r"\*\*BOM total today \(\d{4}-\d\d-\d\d\): " + MONEY + r" [–-] " + MONEY + r"\*\*", "the cost scenarios' base"),
    ("decisions.md", r"\*\*BOM total: " + MONEY + r" [–-] " + MONEY + r"\*\*", "the decisions list's base"),
]


def num(x):
    try:
        return float(str(x).replace(",", "").replace("$", ""))
    except (TypeError, ValueError):
        return None


def read(path):
    with open(ROOT / path, newline="") as f:
        return list(csv.DictReader(f))


def main():
    bom = {r["id"]: r for r in read("bom.csv")}
    ext = {k: (float(r["qty"]) * float(r["unit_low_usd"]), float(r["qty"]) * float(r["unit_high_usd"])) for k, r in bom.items()}
    unit = {k: (float(r["unit_low_usd"]), float(r["unit_high_usd"])) for k, r in bom.items()}
    lo, hi = sum(v[0] for v in ext.values()), sum(v[1] for v in ext.values())
    options = [k for k, r in bom.items() if float(r["qty"]) == 0]
    rows, bad = [], 0

    def check(lst, line, rule, want, have, note=""):
        nonlocal bad
        ok = all(abs(a - b) <= TOL for a, b in zip(want, have)) if rule != "part" else want[1] <= have[1] + TOL
        if rule == "low":
            ok = abs(want[0] - have[0]) <= TOL
        if rule == "high":
            ok = abs(want[1] - have[1]) <= TOL
        bad += 0 if ok else 1
        rows.append((lst, line, rule, want, have, "agree" if ok else "**DISAGREE**", note))

    # fasteners.csv -> FX
    fx = sum(num(r["line_usd"]) or 0.0 for r in read("fasteners.csv"))
    pieces = sum(int(float(r["qty_per_machine"])) for r in read("fasteners.csv"))
    check("fasteners.csv", "FX", "equal", (fx, fx), ext["FX"], f"{len(read('fasteners.csv'))} part numbers, {pieces} pieces")
    m = re.search(r"(\d+) part numbers, (\d+) pieces", bom["FX"]["candidate"])
    if not m or (int(m.group(1)), int(m.group(2))) != (len(read("fasteners.csv")), pieces):
        bad += 1
        rows.append(("fasteners.csv", "FX", "count", (len(read("fasteners.csv")), pieces), tuple(int(x) for x in m.groups()) if m else (0, 0),
                     "**DISAGREE**", "part numbers and pieces named in the line's candidate"))

    # monitoring-bom.csv -> T4, T5 (step totals from the list's own generator; single rows from the list)
    mon = {r["id"]: r for r in read("monitoring-bom.csv")}
    tot = json.loads((ROOT / "analysis/out/monitoring/fab/bom_totals.json").read_text())["steps"]
    moved = sum(num(mon[i]["ext_low_usd"]) for i in ("M0-17", "M5-01"))       # counted in T2 as optics-bom O5d and O17
    s06 = [sum(tot[str(s)][k] for s in range(7)) for k in ("new_low", "new_high")]
    check("monitoring-bom.csv", "T4", "equal", (s06[0] - moved, s06[1] - moved), unit["T4"],
          f"steps 0-6 new (${s06[0]:,.2f}-{s06[1]:,.2f}) less M0-17 and M5-01 (${moved:,.2f}), which T2 counts")
    route_b = sum(num(r["ext_high_usd"]) or 0.0 for r in mon.values() if "route B" in r["action"])
    t5 = (tot["7"]["with_used"] + tot["8"]["new_low"], tot["7"]["new_high"] + route_b)
    check("monitoring-bom.csv", "T5", "equal", t5, unit["T5"],
          f"low: step 7 with the used camera + route A; high: step 7 new + route B (${route_b:,.2f}); qty {bom['T5']['qty']}, so not in the total")
    if float(bom["T5"]["qty"]) != 0 or float(bom["T4"]["qty"]) != 1:
        bad += 1
        rows.append(("monitoring-bom.csv", "T4/T5", "qty", (1, 0), (float(bom["T4"]["qty"]), float(bom["T5"]["qty"])), "**DISAGREE**", "T4 is counted once, T5 is an option"))

    # electrical-bom.csv -> the generator's rows for bom.csv
    for r in read("analysis/out/electrical/bom_proposed_rows.csv"):
        k = r["id"]
        want = (float(r["qty"]) * float(r["unit_low_usd"]), float(r["qty"]) * float(r["unit_high_usd"]))
        if k not in bom:
            bad += 1
            rows.append(("electrical-bom.csv", k, "equal", want, (0, 0), "**DISAGREE**", "no such bom.csv line"))
            continue
        check("electrical-bom.csv", k, "equal", want, ext[k])

    # optics-bom.csv -> OPTICS
    osum = {}
    for r in read("optics-bom.csv"):
        q, a, b = num(r["qty"]) or 0.0, num(r["unit_low_usd"]), num(r["unit_high_usd"])
        if not q or (a is None and b is None):
            continue
        a = a if a is not None else b
        b = b if b is not None else a
        k = r["bom_line"].split(" ")[0]
        osum.setdefault(k, [0.0, 0.0])
        osum[k][0] += q * a
        osum[k][1] += q * b
    for k, (rule, extra, what) in OPTICS.items():
        s = osum.get(k, [0.0, 0.0])
        want = (s[0] + (extra[0] if extra else 0.0), s[1] + (extra[1] if extra else 0.0))
        check("optics-bom.csv", k, rule, want, ext[k], what)
    for k in sorted(set(osum) - set(OPTICS)):
        bad += 1
        rows.append(("optics-bom.csv", k, "?", tuple(osum[k]), ext.get(k, (0, 0)), "**DISAGREE**", "a priced optics row names this line, and OPTICS has no rule for it"))

    # the total, wherever a note quotes it
    want = (f"{round(lo):,}", f"{round(hi):,}")
    quotes = []
    for path, rx, what in QUOTES:
        p = ROOT / path
        found = re.findall(rx, p.read_text()) if p.exists() else []
        if not found:
            quotes.append((path, what, "not found", "**MISSING**"))
            bad += 1
            continue
        for a, b in found:
            ok = (a, b) == want
            bad += 0 if ok else 1
            quotes.append((path, what, f"${a} – ${b}", "agree" if ok else "**DISAGREE**"))

    L = ["# One BOM: `bom.csv` against the lists that roll up into it (`analysis/audit/bom_reconcile.py`)", "",
         f"`bom.csv` has {len(bom)} lines and totals **${lo:,.2f} – ${hi:,.2f}** (${want[0]} – ${want[1]}). "
         f"{len(options)} line{'s are' if len(options) != 1 else ' is'} an option at qty 0 and not in the total: {', '.join(options) or 'none'}.", "",
         f"**{'Everything agrees.' if not bad else str(bad) + ' disagreement' + ('s' if bad != 1 else '') + '.'}**", "",
         "## Each roll-up list against its line", "",
         "| List | Line | Rule | List says (USD) | bom.csv says (USD) | Result | What |", "|---|---|---|---|---|---|---|"]
    for lst, line, rule, w, h, res, note in rows:
        fmt = (lambda v: f"{v[0]:,.2f} – {v[1]:,.2f}") if rule != "count" and rule != "qty" else (lambda v: f"{v[0]:g} / {v[1]:g}")
        L.append(f"| {lst} | {line} | {rule} | {fmt(w)} | {fmt(h)} | {res} | {note} |")
    L += ["", "Rules: *equal*, the line is the list's sum; *equal+extra*, the list's sum plus an amount the list does not carry (named under What); "
          "*low* or *high*, the list is that end of the line and the other end is an alternative named in `bom.csv`; "
          "*part*, the list is part of the line and must not exceed it.", "",
          "## The total, wherever a note quotes it", "", "| File | Where | It says | Result |", "|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in quotes]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "bom-reconcile.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
