"""Model parts that more than one ordering line counts: possible double counts across or within areas.

    python overlap.py      # writes out/overlap.csv

A model part claimed by two lines is fine when the lines order different things (a screw and its
washer from one bundled part). It is suspect when two lines of the same category count it, or when
lines from two areas both count it.
"""
from __future__ import annotations

import csv
from collections import defaultdict

import lines as L
import model


def main() -> None:
    ctx = L.Context()
    rows = [r for r in L.read_lines() if not r["_file"].endswith("-holes.csv")]
    by = defaultdict(list)
    for r in rows:
        if r.get("count_from") != "model":
            continue
        _, _, hit = L.evaluate(r, ctx)
        names = set()
        for c in model.CONFIGS:
            names |= set(hit.get(c, []))
        for n in names:
            by[n].append(r)
    out = []
    for n, rs in by.items():
        if len(rs) < 2:
            continue
        cats = defaultdict(list)
        for r in rs:
            cats[r.get("category")].append(r)
        areas = {r.get("area") for r in rs}
        same = [c for c, v in cats.items() if len(v) > 1]
        if same or len(areas) > 1:
            out.append({"part": n, "areas": " ".join(sorted(areas)), "same_category": " ".join(same),
                        "lines": " || ".join(f"{r['_file']}:{r['_row']} {r.get('category')} {r.get('part_number') or r.get('description', '')[:40]} per={r.get('per')}" for r in rs)[:900]})
    with open(model.OUT / "overlap.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["part", "areas", "same_category", "lines"])
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} model parts counted by more than one line of one category, or by two areas")
    for o in out[:60]:
        print(f"- {o['part'][:80]} | areas {o['areas']} | same category: {o['same_category']}\n    {o['lines'][:400]}")


if __name__ == "__main__":
    main()
