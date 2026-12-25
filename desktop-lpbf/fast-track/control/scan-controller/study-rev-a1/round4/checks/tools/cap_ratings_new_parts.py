#!/usr/bin/env python3
"""Complete cap_ratings.py's result for capacitors the stock table does not list by designator.

    python3 cap_ratings_new_parts.py <copy of the source folder> <stock/bom_stock.csv> <cap_ratings.json>

review/layout/scripts/cap_ratings.py looks each capacitor up by its designator in the layout review's stock table,
which was read for rev A's BOM. A capacitor a later round adds is not in it. This step fills in two things and says
so in the row ("completed"):

1. The rated voltage, when the capacitor's LCSC number in design.py is a number the table has under another
   designator with the same value text: the rating belongs to the part number.
2. The voltage across a capacitor of the FIELD domain whose nets are not both rails: at most the 24 V field supply
   (reached with the input's LEDs open), not the 5 V that cap_ratings.py assumes for a signal net.

Then the lists (no rating, under twice the voltage, lowest) are worked out again. Rows it does not touch stay as
cap_ratings.py wrote them.
"""
import csv
import json
import re
import sys

src, stock, ratings = sys.argv[1:4]
sys.dont_write_bytecode = True
sys.path.insert(0, src)
import design as D  # noqa: E402

by_lcsc = {}
for row in csv.DictReader(open(stock)):
    m = re.search(r"Voltage Rating=([0-9.]+)\s*(k?)V", row.get("jlc_attributes") or "")
    volts = float(m.group(1)) * (1000 if m and m.group(2) == "k" else 1) if m else None
    first = row["designators"].replace('"', "").split(",")[0].strip()
    by_lcsc[row["lcsc"]] = {"rated_V": volts, "bom_text": row["comment"], "as": first}
parts = {p.ref: p for p in D.PARTS}
res = json.load(open(ratings))
done = []
for r in res["rows"]:
    p = parts.get(r["ref"])
    if p is None:
        continue
    notes = []
    if r["rated_V"] is None and p.lcsc in by_lcsc and by_lcsc[p.lcsc]["bom_text"] == p.value \
            and by_lcsc[p.lcsc]["rated_V"]:
        t = by_lcsc[p.lcsc]
        r.update(rated_V=t["rated_V"], lcsc=p.lcsc, bom_text=p.value)
        notes.append(f"rating taken from the stock table's line for the same part number ({p.lcsc}, there as {t['as']})")
    if getattr(p, "domain", None) == "FIELD" and r["how"].startswith("a logic signal") and (r["at_most_V"] or 0) < 24.0:
        r.update(at_most_V=24.0, how="a FIELD-domain node: at most the 24 V field supply (the input's LEDs open)")
        notes.append("voltage bound set to the 24 V field supply")
    if notes:
        r["rated_over_voltage"] = round(r["rated_V"] / r["at_most_V"], 2) if r["rated_V"] and r["at_most_V"] else None
        r["completed"] = notes
        done.append(r["ref"])
with_ratio = [r for r in res["rows"] if r["rated_over_voltage"] is not None]
lowest = min(with_ratio, key=lambda r: r["rated_over_voltage"])
res.update(no_rating_found=[r["ref"] for r in res["rows"] if r["rated_V"] is None],
           under_2x=[r["ref"] for r in with_ratio if r["rated_over_voltage"] < 2.0],
           lowest={k: lowest[k] for k in ("ref", "nets", "rated_V", "at_most_V", "rated_over_voltage")},
           completed_by_cap_ratings_new_parts=done)
json.dump(res, open(ratings, "w"), indent=1)
print(f"completed: {done}; no rating found: {res['no_rating_found']}; under 2x: {res['under_2x']}; lowest: {res['lowest']}")
