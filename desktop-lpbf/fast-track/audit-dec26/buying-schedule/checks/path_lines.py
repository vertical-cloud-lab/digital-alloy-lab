"""Audit 8: the line check laid along the path. For each step the Jan 4 list says a line is needed for, how many of
its lines to buy were read on Dec 28 and came back clean, and which did not.

    python3 path_lines.py <shop/out/jan4.csv> out/line-check.csv > out/path-lines.md

Reads the list's own `need_for` column and this audit's line check; nothing else.
"""
import csv
import sys

jan4 = list(csv.DictReader(open(sys.argv[1], newline="")))
lc = {int(r["list_line"]): r for r in csv.DictReader(open(sys.argv[2], newline=""))}
ORDER = ["S1a", "S1r", "S1w", "S1b", "S1c", "SHOP", "STOCK", "FLAT", "COOL", "S2a", "S2b", "F0g", "F0a", "F0b", "F0c", "FT1"]


def key(nf):
    tag = nf[nf.rfind("(") + 1:nf.rfind(")")] if "(" in nf else nf
    tag = tag.split(":")[0]
    return ORDER.index(tag) if tag in ORDER else 99


groups = {}
for i, r in enumerate(jan4, start=2):
    if r["priority"][:1] not in "1234":
        continue
    groups.setdefault(r["need_for"], []).append((i, r))
BAD = ("no stock", "wrong part", "price", "unclear")
print("## The line check along the path (lines to buy, by the step the list says needs them)\n")
print("| needed for | lines | amount | read and clean | no stock | wrong part | price moved | unclear | not read | "
      "lines to fix before ordering (verdict: change, hold, drop or decide) |")
print("|---|---|---|---|---|---|---|---|---|---|")
tot = dict(n=0, amt=0.0, ok=0)
for nf in sorted(groups, key=lambda x: (key(x), x)):
    rows = groups[nf]
    amt = sum(float(r["qty"] or 0) * float(r["price_each_usd"] or 0) for _, r in rows)
    c = {}
    fix = []
    for i, r in rows:
        ch = lc[i]["check"]
        c[ch] = c.get(ch, 0) + 1
        if lc[i]["verdict"].split(" ")[0] in ("change", "hold", "drop", "decide"):
            fix.append(str(i))
    nr = c.get("not read", 0) + c.get("no price shown", 0)
    tot["n"] += len(rows)
    tot["amt"] += amt
    tot["ok"] += c.get("ok", 0)
    print(f"| {nf} | {len(rows)} | ${amt:,.0f} | {c.get('ok', 0)} | {c.get('no stock', 0)} | {c.get('wrong part', 0)} | "
          f"{c.get('price', 0)} | {c.get('unclear', 0)} | {nr} | {', '.join(fix) if fix else '-'} |")
print(f"| **all** | **{tot['n']}** | **${tot['amt']:,.0f}** | **{tot['ok']}** | | | | | | |")
