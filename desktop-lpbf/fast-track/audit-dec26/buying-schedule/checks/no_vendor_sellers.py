"""Audit 8: the sellers proposed for the list's no-vendor lines, recounted against the list.

    python3 no_vendor_sellers.py <shop/out/jan4.csv> out/no-vendor-sellers.csv > out/no-vendor-sellers.md

out/no-vendor-sellers.csv is a helper agent's table (read Dec 29, 2026, 00:02 to 00:24 UTC; notes in
out/vendor-notes-d.md). This script does not trust its totals: it takes each line's quantity and estimate from the
list itself, classes each row by what was actually read, and adds the money up again. Standard library only.
"""
import csv
import sys

JAN4, SELLERS = sys.argv[1:3]
jan4 = {i: r for i, r in enumerate(csv.DictReader(open(JAN4, newline="")), start=2)}
rows = list(csv.DictReader(open(SELLERS, newline="")))


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def sd(x):
    return f"{'+' if x >= 0 else '-'}${abs(x):,.2f}"


def klass(r):
    how, stock = r["how_read"].lower(), r["stock_text"].lower()
    if not r["proposed_vendor"].strip():
        return "no seller found"
    if "one item" in r["proposed_vendor"].lower():
        return "one item of a kit only"
    read = how.startswith(("digi-key api", "mouser api", "page fetch"))
    in_stock = read and ("in stock" in stock or "available" in stock) and "not shown" not in stock
    if in_stock and f(r["ext_usd"]) is None:
        return "in stock, price not shown"
    if in_stock:
        return "in stock, price read"
    return "seller named, stock not read"


ORDER = ["in stock, price read", "in stock, price not shown", "seller named, stock not read",
         "one item of a kit only", "no seller found"]
out = []
for r in rows:
    ln = int(r["list_line"])
    j = jan4[ln]
    assert "vendor to choose" in j["vendor"], ln
    est = float(j["qty"]) * float(j["price_each_usd"])
    out.append(dict(line=ln, prio=j["priority"], need=j["need_by"], item=j["item"], est=est, k=klass(r), r=r,
                    ext=f(r["ext_usd"]), market="marketplace" in (r["proposed_vendor"] + r["lead_text"]).lower()))

print("# The no-vendor lines: a seller for each, recounted\n")
print("The list has 39 lines at priorities 1 to 4 with \"(vendor to choose)\" in the vendor cell "
      f"(${sum(o['est'] for o in out if o['prio'] in '134'):,.2f} of estimates), and the conditional line 9. "
      "A helper looked for one in-stock part at a named US seller for each (Dec 29, 00:02 to 00:24 UTC; Digi-Key and "
      "Mouser through their APIs, the rest from pages). The audit re-read 13 of the API rows itself and all matched; it "
      "corrected line 290 from its own Dec 28 read of the same probe (out/vendor-notes-d.md).\n")
print("| what was read | lines | the list's estimate | at the seller | list lines |")
print("|---|---:|---:|---:|---|")
for k in ORDER:
    g = [o for o in out if o["k"] == k]
    ext = sum(o["ext"] for o in g if o["ext"] is not None)
    shown = f"${ext:,.2f}" if k in ("in stock, price read", "seller named, stock not read") else (
        f"${ext:,.2f} (the one item)" if k == "one item of a kit only" else "-")
    print(f"| {k} | {len(g)} | ${sum(o['est'] for o in g):,.2f} | {shown} | {', '.join(str(o['line']) for o in g)} |")
print(f"| **all** | **{len(out)}** | **${sum(o['est'] for o in out):,.2f}** | | |")

whole = [o for o in out if o["k"] in ("in stock, price read", "seller named, stock not read")]
e, x = sum(o["est"] for o in whole), sum(o["ext"] for o in whole)
print(f"\nThe {len(whole)} lines priced as whole lines come to **${x:,.2f} against ${e:,.2f}** on the list "
      f"({x / e:.2f} times; {sd(x - e)}). "
      f"{sum(1 for o in out if o['market'])} of the sellers are Digi-Key Marketplace items, which ship from the seller: "
      "the ship time was not read.\n")

print("## Largest differences from the list's estimate\n")
print("| line | item | list | at the seller | difference | why |")
print("|---:|---|---:|---:|---:|---|")
for o in sorted(whole, key=lambda o: o["est"] - o["ext"])[:10]:
    print(f"| {o['line']} | {o['item'][:60]} | ${o['est']:,.2f} | ${o['ext']:,.2f} | {sd(o['ext'] - o['est'])} | "
          f"{o['r']['pack_or_unit']}; {o['r']['proposed_vendor']} |")

print("\n## Every line\n")
print("| line | priority | need by | item | seller | part | qty | each | line total | list estimate | stock as read | "
      "meets the line |")
print("|---:|---|---|---|---|---|---:|---:|---:|---:|---|---|")
for o in out:
    r = o["r"]
    part = (r["vendor_part_number"] or r["maker_part_number"] or "-")[:44]
    print(f"| {o['line']} | {o['prio']} | {o['need'][5:] or '-'} | {o['item'][:58]} | {r['proposed_vendor'][:34] or '-'} | "
          f"{part} | {r['qty_to_order']} | {('$' + r['price_each_usd']) if r['price_each_usd'] else '-'} | "
          f"{('$' + r['ext_usd']) if r['ext_usd'] else '-'} | ${o['est']:,.2f} | {r['stock_text'][:40] or '-'} | "
          f"{r['meets_line'] or '-'} |")
