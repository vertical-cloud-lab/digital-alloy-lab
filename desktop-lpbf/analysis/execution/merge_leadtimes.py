"""Merge the lead-time reads of 2026-12-11 into one table.

The reads were made by hand (web pages, each with its URL and read time) into three CSVs with the same columns:
laser path, gas and powder, and controls. This script only concatenates them, sorts them by BOM line and writes
`analysis/out/execution/lead-times-2026-12-11.csv`. Run from desktop-lpbf/ with the three files' paths as arguments.
"""
import csv
import pathlib
import sys

COLS = ["line", "item", "vendor", "part_number", "lead_time_as_stated", "stock_status", "price_usd_seen",
        "country_of_manufacture", "new_or_used", "url", "read_utc", "basis", "notes"]
ORDER = ["L", "C", "A", "T", "S", "G", "P", "M", "B", "H", "R", "D", "E", "F", "X"]


def key(row):
    line = (row.get("line") or "").strip()
    head = line[:1].upper()
    return (ORDER.index(head) if head in ORDER else len(ORDER), line)


def main(paths):
    rows = []
    for p in paths:
        with open(p, newline="") as f:
            for r in csv.DictReader(f):
                r = {k.strip(): (v or "").strip() for k, v in r.items() if k}
                if "basis" not in r:
                    for k in list(r):
                        if k.startswith("basis"):
                            r["basis"] = r.pop(k)
                rows.append({c: r.get(c, "") for c in COLS} | {"source_file": pathlib.Path(p).name})
    rows.sort(key=key)
    out = pathlib.Path(__file__).resolve().parents[1] / "out/execution/lead-times-2026-12-11.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r[c] for c in COLS})
    print(f"{len(rows)} rows -> {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
