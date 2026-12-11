"""Assemble analysis/out/configurations/configurations.csv from each area's results.json (PR 294, 2026-12-11).

Each area (process, thermal, gas, struct, powder, power, machines) writes
    analysis/out/configurations/<area>/results.json = {"records": [{config, metric, value, unit, status, source, note, ...}]}
This script writes three files next to them:
    configurations_long.csv   every record of every area, one line each (the full data, with status and source per value)
    configurations.csv        one row per configuration (machine, made-parts variant, laser), one column per headline
                              metric; the unit is in the column name
    metrics.csv               one line per column of configurations.csv: unit, status, source script, what it means

The headline columns are listed in COLUMNS below. A column takes its value from a record (area, metric, filters), or,
for laser rows, from a machine-level result read at that laser's power or head load (the rule is in the column's note).
A cell is empty when no area has produced that number for that configuration.

Run: python build_table.py
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lasers as L  # noqa: E402

OUT = HERE.parents[0] / "out" / "configurations"
AREAS = ["machines", "process", "thermal", "gas", "struct", "powder", "power"]

MACHINES = [
    ("FT-0", "FT-0: single-track bench, layers spread by hand"),
    ("FT-1-d40", "FT-1 with the Ø40 bed (purge box)"),
    ("FT-1T3", "FT-1T3: FT-1 with the 112 x 51 mm three-bar bed"),
    ("FT-1V", "FT-1V: the Ø40 bed in a 12 in. vacuum cube"),
    ("PR266", "PR 266's full machine (reference)"),
]
MADE = [
    ("FT-1-machined", "FT-1's made parts, machined in the BYU shop (fab/)"),
    ("FT-1-flat", "FT-1's made parts, laser-cut flat redesign (flat/)"),
]


def load():
    recs = []
    for a in AREAS:
        p = OUT / a / "results.json"
        if not p.exists():
            continue
        try:
            d = json.loads(p.read_text())
        except Exception as e:  # a worker may be mid-write
            print(f"  {a}: unreadable ({e})")
            continue
        for r in d.get("records", []):
            r = dict(r)
            r["area"] = a
            recs.append(r)
        print(f"  {a}: {len(d.get('records', []))} records")
    return recs


def find(recs, area, config, metric, **flt):
    """First record matching area, config, metric and the extra fields in flt (e.g. alloy='316L', laser_W=400)."""
    for r in recs:
        if r.get("area") != area or r.get("config") != config or r.get("metric") != metric:
            continue
        if all(str(r.get(k)) == str(v) for k, v in flt.items()):
            return r
    return None


def write_long(recs):
    keys = ["area", "config", "metric", "value", "unit", "status", "source", "note"]
    extra = sorted({k for r in recs for k in r} - set(keys))
    with open(OUT / "configurations_long.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys[:2] + extra + keys[2:], extrasaction="ignore")
        w.writeheader()
        for r in recs:
            w.writerow({k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()})


def main():
    recs = load()
    write_long(recs)
    import columns  # the headline columns (kept in their own file so the mapping is easy to read)
    rows, meta = columns.build(recs, L.lasers(), MACHINES, MADE, find)
    names = [m["column"] for m in meta]
    with open(OUT / "configurations.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=names, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    with open(OUT / "metrics.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["column", "unit", "applies_to", "status", "source", "meaning", "filled", "rows"])
        w.writeheader()
        for m in meta:
            filled = sum(1 for r in rows if r.get(m["column"]) not in ("", None))
            applies = [r for r in rows if r["kind"] in m["applies_to"].split("|")] if m.get("applies_to") else rows
            w.writerow(dict(m, filled=filled, rows=len(applies)))
    n = {k: sum(1 for r in rows if r["kind"] == k) for k in ("machine", "made parts", "laser")}
    print(f"configurations.csv: {len(rows)} rows ({n}), {len(names)} columns; long: {len(recs)} records")


if __name__ == "__main__":
    main()
