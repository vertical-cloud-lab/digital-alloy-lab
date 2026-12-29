#!/usr/bin/env python3
"""Which fitted capacitors does the stock table still describe? (A note beside cap_ratings.py's result.)

    python3 cap_ratings_parts.py <copy of the source folder> <stock/bom_stock.csv> <cap_ratings.json> <out.json>

review/layout/scripts/cap_ratings.py takes each capacitor's rated voltage from the layout review's stock table, which
was read from JLC for rev A's BOM. A board whose design.py gives a capacitor another value or part number is not
covered by that table: this lists them, so that a "none under twice its voltage" is not read as covering them.
"""
import csv
import json
import sys

src, stock, ratings, outp = sys.argv[1:5]
sys.dont_write_bytecode = True
sys.path.insert(0, src)
import design as D  # noqa: E402

table = {}
for row in csv.DictReader(open(stock)):
    for ref in row["designators"].replace('"', "").split(","):
        table[ref.strip()] = (row["comment"], row["lcsc"])
parts = {p.ref: p for p in D.PARTS}
rated = {r["ref"]: r for r in json.load(open(ratings))["rows"]}
changed, not_in_table, not_in_design, by_number = [], [], [], []
for ref in sorted(rated, key=lambda r: int(r[1:])):
    p = parts.get(ref)
    if p is None:
        not_in_design.append(ref)
    elif ref not in table:
        row = {"ref": ref, "value": p.value, "lcsc": p.lcsc}
        if rated[ref].get("completed"):         # cap_ratings_new_parts.py found its part number in the table
            by_number.append(row)
        else:
            not_in_table.append(row)
    elif p.value != table[ref][0] or (p.lcsc and p.lcsc != table[ref][1]):
        changed.append({"ref": ref, "design": [p.value, p.lcsc], "stock_table": list(table[ref])})
out = {"fitted_capacitors_on_the_board": len(rated), "value_or_part_number_differs_from_the_stock_table": changed,
       "not_in_the_stock_table": not_in_table, "in_the_stock_table_by_part_number_only": by_number,
       "on_the_board_but_not_in_design_py": not_in_design}
json.dump(out, open(outp, "w"), indent=1)
print({k: (v if isinstance(v, int) else len(v)) for k, v in out.items()})
