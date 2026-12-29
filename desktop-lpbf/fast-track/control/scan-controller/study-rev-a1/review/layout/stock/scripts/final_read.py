#!/usr/bin/env python3
"""Add one more live read to stock_reread.csv.

    python3 -I final_read.py <outdir of fetch_live.py> <stock_reread.csv> <label, e.g. final>

For each part number in the table, takes JLC's and LCSC's stock from the raw records fetch_live.py wrote under
<outdir> (kept outside the repository) and adds three columns: jlc_stock_<label>_read, <label>_read_utc and
lcsc_stock_<label>_read. Prints every line whose JLC stock is under 20 times what five boards need, or that moved
by more than 20 % since the first read.
"""
import csv
import json
import sys
from pathlib import Path

out, table, label = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
rows = list(csv.DictReader(open(table, newline="")))
cj, ct, cl = f"jlc_stock_{label}_read", f"{label}_read_utc", f"lcsc_stock_{label}_read"
for r in rows:
    c = r["lcsc"]
    pj, pl = out / "jlc" / f"{c}.json", out / "lcsc" / f"{c}.json"
    j = json.load(open(pj)) if pj.exists() else {}
    k = json.load(open(pl)) if pl.exists() else {}
    r[cj] = (j.get("record") or {}).get("stockCount", "") if j.get("found") else ""
    r[ct] = j.get("read_utc", "")
    r[cl] = (k.get("record") or {}).get("stockNumber", "") if k.get("found") else ""
    try:
        need = 5 * int(r["parts_per_board"])
        first, last = int(r["jlc_stock_first_read"]), int(r[cj])
        moved = (last - first) / first * 100 if first else (100.0 if last else 0.0)
        if last < 20 * need or abs(moved) > 20:
            print(f"{c:11s} {r['designators'][:28]:28s} first {first:>9d}  {label} {last:>9d}  ({moved:+.0f} %)  need for 5 boards {need}")
    except (ValueError, KeyError):
        print(f"{c:11s} {r['designators'][:28]:28s} no figure in the {label} read")
fields = list(rows[0].keys())
with open(table, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print(len(rows), "lines;", sum(1 for r in rows if r[cj] != ""), "with a figure")
