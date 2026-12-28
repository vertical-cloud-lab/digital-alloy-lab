#!/usr/bin/env python3
"""bom_full.py numbers the BOM's rows by sort order, so a PR that adds a line shifts every later bom_id.
This compares PR 294's committed bom-full.csv with the one bom_full.py writes on the merged tree, and lists what
each bom_id that another ledger points at (bought.csv `covers`, decisions.csv rows matched by bom id, adds.csv
`replaces`, the Jan 4 list's row names) would mean after the merge.

    python3 bom_id_shift.py <294 fast-track dir> <merged fast-track dir with bom-full.csv regenerated>
Writes out/bom-id-shift.csv. Standard library only."""
import csv, os, re, sys
a, b = sys.argv[1], sys.argv[2]
def bom(d):
    return {r["bom_id"]: r for r in csv.DictReader(open(os.path.join(d, "bom-full/bom-full.csv"), newline=""))}
A, B = bom(a), bom(b)
def red(t): return re.sub(r"\b\d{12}\b", "[listing no.]", re.sub(r"\bQ\d\d-\d{4}-\d{4}\b", "[quote no.]", t))
def sig(r): return (red(r["vendor"].strip()), red(r["part_number"].strip()), red(r["description"].strip()[:70]))
refs = {}
for r in csv.DictReader(open(os.path.join(a, "budget-35k/bought.csv"))):
    for t in re.findall(r"B\d{4}", r["covers"]):
        refs.setdefault(t, []).append(f"bought.csv {r['row']}")
for r in csv.DictReader(open(os.path.join(a, "budget-35k/decisions.csv"))):
    if r["match"] == "bom":
        for t in re.findall(r"B\d{4}", r["key"]):
            refs.setdefault(t, []).append(f"decisions.csv {r['action']}")
for r in csv.DictReader(open(os.path.join(a, "budget-35k/adds.csv"))):
    for t in re.findall(r"B\d{4}", r["replaces"]):
        refs.setdefault(t, []).append(f"adds.csv {r['add_id']}")
for r in csv.DictReader(open(os.path.join(a, "shop/out/jan4.csv"))):
    for t in re.findall(r"B\d{4}", r["row"]):
        refs.setdefault(t, []).append("jan4.csv")
bysig = {sig(r): k for k, r in B.items()}
out = []; moved = 0; gone = 0
for t in sorted(refs):
    ra = A.get(t)
    if ra is None:
        out.append([t, ";".join(sorted(set(refs[t]))), "(not in PR 294's bom-full.csv)", "", "", ""]); continue
    rb = B.get(t)
    same = rb is not None and sig(rb) == sig(ra)
    new_id = bysig.get(sig(ra), "")
    if not same:
        moved += 1
        if not new_id: gone += 1
    out.append([t, ";".join(sorted(set(refs[t]))), " | ".join(sig(ra)), "same" if same else "DIFFERENT ROW",
                " | ".join(sig(rb)) if rb else "(no such id)", new_id])
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
with open(os.path.join(d, "bom-id-shift.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["bom_id", "referenced_by", "row_on_294", "after_merge", "row_with_that_id_after_merge", "id_of_the_294_row_after_merge"]); w.writerows(out)
print(f"PR 294: {len(A)} BOM rows; merged: {len(B)} rows")
print(f"bom ids referenced by other ledgers: {len(refs)}; pointing at a different row after the merge: {moved}; of those, the row itself is gone or reworded: {gone}")
for o in out:
    if o[3] == "DIFFERENT ROW" and "bought.csv" in o[1]:
        print(" ", o[0], "|", o[1][:60], "|", o[2][:70], "->", o[4][:70], "| now", o[5])
