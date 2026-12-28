"""Audit 8: the Jan 4 list against the BOM it was built from, the ledger of what is bought, and itself.

Four checks, all measured on the files at PR 294's head (nothing read from a vendor):
  1. price labels: list lines whose price is labeled "vendor" although the BOM line it names says the price is an
     estimate or was not read;
  2. quantities and prices: list lines whose quantity or unit price differs from the BOM line it names;
  3. bought already: list lines to buy whose BOM or add id, or part number, is in the ledger (budget-35k/bought.csv)
     as bought;
  4. duplicates: the same vendor and part number on more than one line to buy; and vendors whose whole order is small.

    python3 list_vs_bom.py <fast-track folder> > out/list-vs-bom.md

Standard library only.
"""
import csv
import re
import sys
from collections import defaultdict

FT = sys.argv[1].rstrip("/")
jan4 = list(csv.DictReader(open(f"{FT}/shop/out/jan4.csv", newline="")))
bom = {r["bom_id"]: r for r in csv.DictReader(open(f"{FT}/bom-full/bom-full.csv", newline=""))}
bought = list(csv.DictReader(open(f"{FT}/budget-35k/bought.csv", newline="")))


def f(x):
    try:
        return float(str(x).replace("$", "").replace(",", ""))
    except (TypeError, ValueError):
        return None


buy = [(i, r) for i, r in enumerate(jan4, start=2) if r["priority"][:1] in "1234"]
bid = lambda r: (re.search(r"B\d{4}", r["row"]) or [None])[0] if re.search(r"B\d{4}", r["row"]) else None

print("## The Jan 4 list against the BOM, the ledger and itself\n")
print(f"{len(buy)} lines to buy; {sum(1 for _, r in buy if bid(r))} name a BOM line (B-number); "
      f"{sum(1 for _, r in buy if bid(r) and bid(r) in bom)} of those are in bom-full.csv.\n")

# 1. price labels
print("### 1. Prices labeled \"vendor\" on the list that the BOM calls an estimate or not read\n")
print("| line | vendor | part | list price | the BOM's price source |")
print("|---|---|---|---|---|")
n1, v1 = 0, 0.0
for i, r in buy:
    b = bom.get(bid(r) or "")
    if not b or not r["price_label"].startswith("vendor"):
        continue
    src = (b.get("price_source") or "") + " " + (b.get("price_status") or "")
    if re.search(r"estimate|not read|not found|no price", src, re.I):
        n1 += 1
        v1 += (f(r["price_each_usd"]) or 0) * (f(r["qty"]) or 0)
        print(f"| {i} | {r['vendor'][:28]} | {r['part_number'][:26]} | ${r['price_each_usd']} x {r['qty']} | "
              f"{(b.get('price_source') or '')[:150].replace('|', '/')} |")
print(f"\n{n1} lines, ${v1:,.2f}. The list's builder (shop/jan4_list.py) calls a price an estimate only when the plan "
      f"row's `price_status` or an add's `price_basis` says so; the BOM keeps 'estimate: not read' in `price_source`, "
      f"which the builder does not read. The list itself labels {sum(1 for _, r in buy if r['price_label'].startswith('estimate'))} "
      f"lines as estimates (${sum((f(r['price_each_usd']) or 0) * (f(r['qty']) or 0) for _, r in buy if r['price_label'].startswith('estimate')):,.2f}).\n")

# 2. quantity and price against the BOM
orows = {r["bom_id"]: r for r in csv.DictReader(open(f"{FT}/bom-full/order-rows.csv", newline="")) if r.get("bom_id")}
print("### 2. Quantity or unit price differs from the BOM line (catalog parts; the cut pieces bought outside are "
      "priced from their own quotes and are left out)\n")
print("| line | part | list qty | BOM packs (FT-1) | list price | BOM pack price | the list's or the order rows' reason |")
print("|---|---|---|---|---|---|---|")
n2 = 0
for i, r in buy:
    b = bom.get(bid(r) or "")
    if not b or r["part_number"].startswith("MK-"):
        continue
    lq, bq = f(r["qty"]), f(b.get("packs_FT-1"))
    lp, bp = f(r["price_each_usd"]), f(b.get("pack_usd")) or f(b.get("unit_usd"))
    dq = lq is not None and bq is not None and abs(lq - bq) > 1e-6
    dp = lp is not None and bp is not None and abs(lp - bp) > max(0.01, 0.005 * bp)
    if dq or dp:
        n2 += 1
        changed = "CHANGE" in r["note"] or "ADD" in r["note"] or "review" in r["note"].lower()
        why = "a reviewer's change file" if changed else ""
        o = orows.get(bid(r) or "")
        if o and not why:
            last = [v for v in o.values() if v and len(v) > 40]
            why = (last[-1][:110] if last and ("not the BOM" in last[-1] or "sheet" in last[-1]) else "")
        print(f"| {i} | {r['part_number'][:26]} | {r['qty']} | {b.get('packs_FT-1')} | ${r['price_each_usd']} | "
              f"${b.get('pack_usd') or b.get('unit_usd')} | {why or '-'} |")
print(f"\n{n2} lines.\n")

# 3. bought already
print("### 3. Lines to buy that the ledger has as bought\n")
done = [b for b in bought if b["status"].lower().startswith("bought")]
ids = defaultdict(list)
for b in done:
    for tok in re.findall(r"[A-Z]\d{1,2}[a-z]?\b|B\d{4}|A\d{2}\b", b["row"] + " " + b["covers"]):
        ids[tok].append(b)
print("| line | list row | part | amount | the ledger's row | the ledger's item |")
print("|---|---|---|---|---|---|")
n3 = 0
for i, r in buy:
    toks = set(re.findall(r"B\d{4}|A\d{2}\b", r["row"]))
    head = r["row"].split(" ")[0]
    hits = [b for t in toks for b in ids.get(t, [])]
    part = r["part_number"].strip().lower()
    for b in done:
        if len(part) >= 6 and part in (b["item"] + " " + b["notes"]).lower() and b not in hits:
            hits.append(b)
    if hits:
        n3 += 1
        b = hits[0]
        print(f"| {i} | {r['row'][:22]} | {r['part_number'][:24]} | ${(f(r['price_each_usd']) or 0) * (f(r['qty']) or 0):,.2f} | "
              f"{b['row'][:20]} ({b['status'][:22]}) | {b['item'][:90].replace('|', '/')} |")
print(f"\n{n3} lines.\n")

# 4. duplicates and small vendors
print("### 4. The same vendor and part number on more than one line to buy\n")
seen = defaultdict(list)
for i, r in buy:
    if r["part_number"].strip():
        seen[(r["vendor"].strip().lower(), r["part_number"].strip().lower())].append((i, r))
print("| vendor | part | lines | quantities |")
print("|---|---|---|---|")
n4 = 0
for (v, p), ls in sorted(seen.items()):
    if len(ls) > 1:
        n4 += 1
        print(f"| {ls[0][1]['vendor'][:28]} | {ls[0][1]['part_number'][:28]} | {', '.join(str(i) for i, _ in ls)} | "
              f"{', '.join(r['qty'] for _, r in ls)} |")
print(f"\n{n4} parts.\n")

print("### 5. Vendors by the size of their whole order\n")
tot, cnt = defaultdict(float), defaultdict(int)
for i, r in buy:
    v = r["vendor"].strip()
    tot[v] += (f(r["price_each_usd"]) or 0) * (f(r["qty"]) or 0)
    cnt[v] += 1
named = {v: t for v, t in tot.items() if "vendor to choose" not in v.lower()}
bands = [(0, 25), (25, 50), (50, 100), (100, 500), (500, 1e9)]
print("| a vendor's whole order | vendors | lines | amount |")
print("|---|---|---|---|")
for lo, hi in bands:
    vs = [v for v, t in named.items() if lo <= t < hi]
    print(f"| ${lo:,.0f} to {'$' + format(hi, ',.0f') if hi < 1e9 else 'up'} | {len(vs)} | {sum(cnt[v] for v in vs)} | "
          f"${sum(tot[v] for v in vs):,.2f} |")
small = sorted((t, v) for v, t in named.items() if t < 50)
print(f"\nVendors whose whole order is under $50 ({len(small)}): " +
      "; ".join(f"{v} ${t:,.2f} ({cnt[v]} line{'s' if cnt[v] > 1 else ''})" for t, v in small) + ".")
one = [v for v in named if cnt[v] == 1]
print(f"\n{len(named)} named vendors; {len(one)} of them have a single line.")
