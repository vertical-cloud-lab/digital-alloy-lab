#!/usr/bin/env python3
"""Append the Dec 30 re-check's proposed rows to shop/jan4-final/ops.csv, in a fixed order, leaving out the rows two
re-checks both proposed (one copy kept) and the rows a later, fuller row replaces. Run once; it refuses to run twice.

    python3 audit-dec26/recheck/merge_ops.py && python3 shop/jan4_final.py && python3 shop/jan4_cap.py

Order: audits 1-2, 3-4, 5-6, 7-8, the fit check, then the two part-naming files (picks-a, picks-b). Later rows win on
any cell they fill. The SKIP list says, for each row left out, which row carries it instead.
"""
import csv
import pathlib
import sys

FT = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).resolve().parent
OPS = FT / "shop/jan4-final/ops.csv"
FILES = ["ops-audits-1-2.csv", "ops-audits-3-4.csv", "ops-audits-5-6.csv", "ops-audits-7-8.csv", "ops-fit.csv",
         "ops-picks-a.csv", "ops-picks-b.csv", "ops-lead.csv"]
SKIP = {   # (file, target): why it is left out
    ("ops-audits-1-2.csv", "L374"): "same change as audits 7-8's row, which also names the variation to pick",
    ("ops-audits-1-2.csv", "A8-A43-PR-562"): "audits 7-8 carry PR 562's A43 as three named bars (PR562-A43a to c)",
    ("ops-audits-7-8.csv", "L375"): "audits 1-2's row (class H from a rail maker, decision 3) replaces this text-only one",
    ("ops-audits-3-4.csv", "W-29608"): "same line as audits 7-8's, which carries the read; the Jan 4 date is kept there",
    ("ops-audits-3-4.csv", "MON6-TC"): "audits 7-8 split MON6-TC into named parts; its Jan 4 date is set in ops-lead",
    ("ops-audits-3-4.csv", "L303"): "same text change as audits 5-6's row",
    ("ops-audits-7-8.csv", "L025"): "same change as audits 5-6's row (40 ft)",
    ("ops-audits-7-8.csv", "L195"): "audits 5-6's 3 packs stand once the fit check's 4-8 mm glands (R-FIT-GLAND16S) "
                                    "take the seven small cables: 18 holes less 7 is 11 (ops-lead)",
    ("ops-audits-5-6.csv", "L184"): "same text change as audits 7-8's row",
    ("ops-audits-7-8.csv", "L185"): "audits 5-6's row also asks for the plug's grip on the 10.9 mm jacket",
    ("ops-fit.csv", "L254"): "same text change as audits 7-8's row",
    ("ops-audits-5-6.csv", "G-VENT"): "merged with audits 3-4's G-VENT into one row in ops-lead",
    ("ops-audits-3-4.csv", "G-VENT"): "merged with audits 5-6's G-VENT into one row in ops-lead",
    ("ops-audits-5-6.csv", "R6-RESET-STN"): "the same station reset as audits 7-8's C05-STATION-RESET; merged in ops-lead",
    ("ops-picks-a.csv", "MON6-TC"): "audits 7-8 split MON6-TC into five named lines; picks-a's extension cable is the new MON6-EXT (ops-lead)",
    ("ops-picks-a.csv", "H2-STAGE-TC"): "audits 7-8 drop it: the stage channel is MON6-TC's third patch",
    ("ops-picks-a.csv", "C18-HOST-BITS"): "audits 7-8 drop it for four named lines; picks-a's parts are put on them in ops-lead",
}
existing = list(csv.DictReader(open(OPS, newline="", encoding="utf-8")))
if any("Dec 30 re-check" in r["source"] or "Dec 30 fit check" in r["source"] for r in existing):
    sys.exit("ops.csv already has the Dec 30 re-check's rows")
fields = list(existing[0].keys())
n = max(int(r["op"]) for r in existing if r["op"].strip().isdigit())
added, skipped = [], []
for f in FILES:
    p = HERE / f
    if not p.exists():
        print("missing", f)
        continue
    for r in csv.DictReader(open(p, newline="", encoding="utf-8")):
        if (f, r["target"]) in SKIP:
            skipped.append((f, r["target"], SKIP[(f, r["target"])]))
            continue
        n += 1
        r = {k: (r.get(k) or "") for k in fields}
        r["op"] = "%03d" % n
        added.append(r)
with open(OPS, "a", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
    for r in added:
        w.writerow(r)
print("added", len(added), "rows; left out", len(skipped))
for s in skipped:
    print("  left out", *s)
