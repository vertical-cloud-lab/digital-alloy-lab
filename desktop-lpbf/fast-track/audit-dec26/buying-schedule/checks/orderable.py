"""Audit 8: can the office place each line of the Jan 4 list as it is written?

The office orders from a vendor, a part number, a quantity and a price. This script sorts every line to buy into
the first reason that stops that, or into "can be placed as written". It uses the list itself and this audit's
line check (out/line-check.csv); the classes are judged from the vendor cell, the part cell, the note and the
Dec 28 reads.

    python3 orderable.py <shop/out/jan4.csv> out/line-check.csv > out/orderable.md

Standard library only.
"""
import csv
import sys
from collections import OrderedDict

jan4 = {i: r for i, r in enumerate(csv.DictReader(open(sys.argv[1], newline="")), start=2)}
lc = {int(r["list_line"]): r for r in csv.DictReader(open(sys.argv[2], newline=""))}

UPLOAD = ("sendcutsend", "osh cut", "xometry", "117 eb")
# Named vendors that are a maker or a class of seller rather than a shop with a cart, or that need an account or a
# quote before they will sell (from the vendors' own pages, Dec 28; see out/vendor-notes-*.md).
ACCOUNT = {
    "swagelok": "no price on its pages; sold through the local distributor on a quote",
    "brennan industries": "'add to quote' only; an account and a $25 minimum to order",
    "harris products": "a maker; sold through welding distributors",
    "parker hannifin": "a maker; sold through distributors",
    "local gas supplier": "the supplier is not named; cylinders need an account",
    "simpson strong-tie (distributor)": "the distributor is not named",
    "unistrut (distributor)": "the distributor is not named",
    "pexco": "a maker; its catalog gives no price",
    "newark (hammond": "three vendors on one line",
    "digilent": "no longer sells direct",
    "conrad": "delivers within Europe only",
    "lj device": "its web address does not resolve",
    "idec": "its store shows stock only after a login; distributors have none",
    "boss laser": "freight is quoted at checkout; the version must be confirmed in writing first",
    "phoenix contact": "a maker; no part number on the line",
}
HOLD_V = ("hold", "decide", "drop")

classes = OrderedDict((k, []) for k in (
    "held, to be decided or dropped by a note or decision in the repo (B5, B6, B14, B16)",
    "no vendor on the line (B10)",
    "a cut or made piece: needs a file uploaded and a quote accepted",
    "the vendor named cannot be ordered from as written (a maker, an unnamed distributor, an account or a quote)",
    "no part number on the line",
    "not in stock, backordered or made to order on Dec 28 (B2, B19, section 3.3)",
    "the page is a different part or a pack many times the need (B12)",
    "another change this audit asks for before ordering (a PR's replacement, a wrong number, a new seller)",
    "can be placed as written; price moved by 10 % and $5 or more",
    "can be placed as written",
))
K = list(classes)
for i, v in lc.items():
    r = jan4[i]
    if r["priority"][:1] not in "1234":
        continue
    vend = r["vendor"].strip().lower()
    ext = float(v["list_ext_usd"] or 0)
    why = ""
    if v["verdict"] in HOLD_V:
        k = K[0]
    elif "vendor to choose" in vend or not vend:
        k = K[1]
    elif any(vend.startswith(u) for u in UPLOAD):
        k = K[2]
    elif any(vend.startswith(a) for a in ACCOUNT):
        k, why = K[3], next(t for a, t in ACCOUNT.items() if vend.startswith(a))
    elif not r["part_number"].strip():
        k = K[4]
    elif v["check"] == "no stock":
        k = K[5]
    elif v["check"] == "wrong part":
        k = K[6]
    elif v["verdict"] == "change":
        k = K[7]
    elif v["check"] == "price":
        k = K[8]
    else:
        k = K[9]
    classes[k].append((i, r, ext, why))

tot_n = sum(len(v) for v in classes.values())
tot = sum(e for v in classes.values() for _, _, e, _ in v)
print("## Can the office place each line as written?\n")
print(f"{tot_n} lines to buy, ${tot:,.2f}. Each line is counted once, under the first reason that applies.\n")
print("| | lines | list value | share of the value |")
print("|---|---|---|---|")
for k, v in classes.items():
    e = sum(x[2] for x in v)
    print(f"| {k} | {len(v)} | ${e:,.2f} | {e / tot:.0%} |")
ok = classes[K[8]] + classes[K[9]]
print(f"| **can be placed as written (last two rows)** | **{len(ok)}** | **${sum(x[2] for x in ok):,.2f}** | "
      f"**{sum(x[2] for x in ok) / tot:.0%}** |")
print(f"| **needs something first (the rows above them)** | **{tot_n - len(ok)}** | **${tot - sum(x[2] for x in ok):,.2f}** | "
      f"**{1 - sum(x[2] for x in ok) / tot:.0%}** |")
for k in K[:8]:
    v = classes[k]
    print(f"\n### {k}: {len(v)} lines\n")
    by = OrderedDict()
    for i, r, e, why in v:
        by.setdefault((r["vendor"][:44], why), []).append((i, e))
    print("| vendor | lines | list value | list lines | why |")
    print("|---|---|---|---|---|")
    for (vend, why), ls in sorted(by.items(), key=lambda x: -sum(e for _, e in x[1])):
        nums = ", ".join(str(i) for i, _ in ls[:14]) + (" ..." if len(ls) > 14 else "")
        print(f"| {vend} | {len(ls)} | ${sum(e for _, e in ls):,.2f} | {nums} | {why} |")
