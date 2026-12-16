"""Check one or more line files: each line's quantity per configuration, its errors, and which of
the area's model parts no line claims yet.

    python check.py lines/frame.csv [--area frame] [--quiet]
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import lines as L
import model


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--area", help="area whose coverage to report (default: the files' area column)")
    ap.add_argument("--quiet", action="store_true", help="only errors and coverage")
    a = ap.parse_args()
    ctx = L.Context()
    rows = L.read_lines([Path(f) for f in a.files])
    nerr = 0
    claimed = set()
    for r in rows:
        q, errs, hit = L.evaluate(r, ctx)
        for cfg in model.CONFIGS:
            claimed |= set(hit.get(cfg, []))
        if errs:
            nerr += 1
        if errs or not a.quiet:
            qs = " ".join(f"{c}={q[c]:g}" for c in model.CONFIGS)
            print(f"{r['_file']}:{r['_row']} [{r.get('count_from')}] {r.get('part_number') or '-'} | "
                  f"{r.get('description', '')[:60]} | {qs} {r.get('unit', '')}")
            for e in errs:
                print(f"    ERROR {e}")
    areas = {a.area} if a.area else {r.get("area") for r in rows if r.get("area")}
    inv = [r for r in csv.DictReader(open(model.OUT / "inventory.csv")) if r["area"] in areas]
    left = [r for r in inv if r["name"] not in claimed]
    print(f"\n{len(rows)} lines, {nerr} with errors. Model parts in {sorted(areas)}: {len(inv)}, "
          f"claimed {len(inv) - len(left)}, unclaimed {len(left)}")
    for r in left:
        print(f"    UNCLAIMED {r['pid']} | {r['name'][:110]} | solids FT-1 {r['solids_FT-1']} | {r['solids_sizes'][:80]}")
    return 1 if nerr else 0


if __name__ == "__main__":
    raise SystemExit(main())
