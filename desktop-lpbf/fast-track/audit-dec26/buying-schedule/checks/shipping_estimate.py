"""Audit 8: a second way to size the shipping the list does not carry (section 5 uses 3 to 6 % of the goods).

Counts the vendor orders on the Jan 4 list and puts a shipping charge on each by class. The classes are judged from
what each vendor sells and from what the repo records (AutomationDirect's free delivery in break_plan.py; OSH Cut's
will-call pickup in jan4_plan.py; the chiller's freight is already line 157). The charge per class is ASSUMED: a
small parcel $9 to $15 (the one new-parts order in the ledger whose shipping can be separated, Digi-Key on Dec 18,
came to about $7 after tax on $254 of goods), a heavy or long parcel $25 to $60, a freight item $150 to $300.
It is a size check, not a quote: no vendor's checkout was opened.

    python3 shipping_estimate.py <shop/out/jan4.csv> > out/shipping-estimate.md
"""
import csv
import sys
from collections import defaultdict

FREE = ("automationdirect", "amazon", "osh cut", "sendcutsend", "117 eb", "xometry", "(vendor to choose)")
FREIGHT = ("global industrial",)                       # the bench; Boss Laser's freight is on the list (line 157)
LISTED = ("boss laser",)
HEAVY = ("80/20", "speedy metals", "mcmaster", "msc industrial", "uline", "unistrut", "alcobra", "denios",
         "local gas supplier", "sigma-aldrich", "harris products", "baker's gas", "electric motor warehouse")
RATE = {"small parcel": (9, 15), "heavy or long parcel": (25, 60), "freight": (150, 300),
        "free delivery, pickup, or no vendor yet": (0, 0), "freight already a list line": (0, 0)}

tot, n = defaultdict(float), defaultdict(int)
for r in csv.DictReader(open(sys.argv[1], newline="")):
    if r["priority"][:1] not in "1234":
        continue
    v = r["vendor"].strip()
    tot[v] += float(r["qty"] or 0) * float(r["price_each_usd"] or 0)
    n[v] += 1


def cls(v):
    low = v.lower()
    if low.startswith(FREE):
        return "free delivery, pickup, or no vendor yet"
    if low.startswith(LISTED):
        return "freight already a list line"
    if low.startswith(FREIGHT):
        return "freight"
    if low.startswith(HEAVY):
        return "heavy or long parcel"
    return "small parcel"


by = defaultdict(list)
for v in tot:
    by[cls(v)].append(v)
goods = sum(tot.values())
print("## Shipping the list does not carry: a count of vendor orders (shipping_estimate.py)\n")
print(f"{sum(n.values())} lines to buy, ${goods:,.0f} of goods, {len(tot)} vendor cells. Charges per class are "
      "assumed (see the script's header).\n")
print("| class | vendor orders | goods | assumed charge each | shipping |")
print("|---|---:|---:|---|---|")
lo_t = hi_t = 0
for k, (lo, hi) in RATE.items():
    vs = by.get(k, [])
    g = sum(tot[v] for v in vs)
    lo_t += lo * len(vs)
    hi_t += hi * len(vs)
    print(f"| {k} | {len(vs)} | ${g:,.0f} | ${lo} to ${hi} | ${lo * len(vs):,} to ${hi * len(vs):,} |")
print(f"| **all** | **{len(tot)}** | **${goods:,.0f}** | | **${lo_t:,} to ${hi_t:,}** ({lo_t / goods:.1%} to "
      f"{hi_t / goods:.1%} of the goods) |")
small = [v for v in by["small parcel"] if tot[v] < 100]
g = sum(tot[v] for v in small)
print(f"\nOf the small parcels, {len(small)} are orders under $100 that carry ${g:,.0f} of goods between them: at "
      f"$9 to $15 each their shipping is ${9 * len(small):,} to ${15 * len(small):,}, {9 * len(small) / g:.0%} to "
      f"{15 * len(small) / g:.0%} of what is in them.")
print("\nHeavy or long: " + ", ".join(sorted(by["heavy or long parcel"])) + ".")
print("\nNot in this count: tariffs (Digi-Key flags 10 of its 13 lines), hazmat fees on the powder and on any "
      "chemical line, a liftgate or inside delivery for the bench, and return shipping.")
