"""Merge the research rows (one JSON object per product, from the manual-search passes) into catalog_source.jsonl.

    python _research/merge_rows.py rows1.jsonl rows2.jsonl ...

Later files win on a repeated slug. The `recon` block (reconstruction hints: dimensions with sources, lattice
parameters) goes to _research/recon_hints.jsonl; everything else is the catalog row.
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
rows, hints = {}, {}
src = HERE / "catalog_source.jsonl"
if src.exists():
    for l in src.read_text().splitlines():
        if l.strip():
            r = json.loads(l)
            rows[r["slug"]] = r
hp = HERE / "_research" / "recon_hints.jsonl"
if hp.exists():
    for l in hp.read_text().splitlines():
        if l.strip():
            h = json.loads(l)
            hints[h["slug"]] = h
for f in sys.argv[1:]:
    for l in Path(f).read_text().splitlines():
        if not l.strip():
            continue
        r = json.loads(l)
        rec = r.pop("recon", None)
        r["field"] = "medical-implants"
        r.setdefault("_from", Path(f).parent.name)
        rows[r["slug"]] = {**rows.get(r["slug"], {}), **r}
        if rec:
            hints[r["slug"]] = {"slug": r["slug"], **rec}
# write to a temporary file and rename, so a build reading the catalog never sees a half-written file
for path, recs in ((src, rows), (hp, hints)):
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs.values()))
    os.replace(tmp, path)
print(len(rows), "catalog rows;", len(hints), "recon hints")
