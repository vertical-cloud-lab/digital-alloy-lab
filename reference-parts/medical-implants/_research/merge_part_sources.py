"""Copy sources that a reconstruction added on its own (build.py `extra=` sources, such as GUDID size records) into
its catalog row, so catalog.md lists every source a part.yaml cites.

    python _research/merge_part_sources.py          (then python build_catalog.py)

A part source joins the row when its id is new to the row. An id that the row already uses for a different URL is
reported and left alone, because build.py cites sources by id.
"""
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent.parent
SRC = HERE / "catalog_source.jsonl"


def kind_of(url):
    u = (url or "").lower()
    if "api.fda.gov/device/udi" in u or "accessgudid" in u:
        return "FDA GUDID record"
    if "accessdata.fda.gov" in u and "/pdf" in u:
        return "FDA 510(k) summary"
    if "doi.org" in u or "ncbi.nlm.nih.gov" in u:
        return "paper"
    return ""


def main():
    rows = [json.loads(line) for line in SRC.read_text().splitlines() if line.strip()]
    added, clashes = 0, []
    for r in rows:
        y = HERE / r["slug"] / "part.yaml"
        if not y.exists():
            continue
        part = yaml.safe_load(y.read_text())
        have = {s.get("id"): s for s in r.get("sources") or []}
        psrc = part.get("sources") or {}
        items = [dict(v, id=k) for k, v in psrc.items()] if isinstance(psrc, dict) else list(psrc)
        for s in items:
            sid = s.get("id")
            if not sid:
                continue
            if sid in have:
                if (have[sid].get("url") or "") != (s.get("url") or "") and s.get("url"):
                    clashes.append(f"{r['slug']} {sid}: row {have[sid].get('url')} vs part {s.get('url')}")
                continue
            new = {"id": sid, "title": s.get("title", ""), "org": s.get("org", ""), "date": str(s.get("date", "")),
                   "url": s.get("url", ""), "kind": kind_of(s.get("url")), "license": s.get("license", ""),
                   "shows": s.get("used_for", ""), "quotes": []}
            r.setdefault("sources", []).append(new)
            have[sid] = new
            added += 1
    SRC.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    print(f"{added} sources added to catalog rows; {len(clashes)} id clashes")
    for c in clashes:
        print("  clash:", c)


if __name__ == "__main__":
    main()
