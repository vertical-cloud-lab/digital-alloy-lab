"""Flag numbers that a catalog cell attributes to a source ([S1], [S2] ...) but that the source's text doesn't contain.

Usage (from this folder, after check_quotes.py has filled its cache):  python check_numbers.py [--cache /tmp/quote-check]

It reads only cached pages: each source's live page and, where quote_archive.csv lists one, its archive copy or open
full text. Clauses marked (est.) and sources with no readable cached text are skipped. It is a heuristic: most flags
are our own unit conversions ("22,000 lb (about 10,000 kg)"), dates read from a photo caption, or numbers from a
paywalled full text the cache doesn't hold. Read each flag against the source before changing anything.
Written for issue 575 (2026-12-18).
"""
import argparse
import csv
import hashlib
import json
import os
import re

import check_quotes as cq

FIELDS = ["size", "mass", "savings", "parts_replaced", "machine", "req_temperature", "req_pressure", "req_loads",
          "req_fatigue_life", "test_history", "qual_data", "status", "post_processing", "build_orientation"]
NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![\w])")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="/tmp/quote-check")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "quote_archive.csv"), newline="") as f:
        copies = {r["url"]: r["copy"] for r in csv.DictReader(f)}
    texts = {}

    def text_for(url):
        if url not in texts:
            out = ""
            for u in [url] + ([copies[url]] if url in copies else []):
                d = os.path.join(a.cache, hashlib.md5(u.encode()).hexdigest()[:12])
                if os.path.exists(os.path.join(d, "code")):
                    code, t = cq.fetch(u, a.cache)
                    if code.startswith("2") and len(t) > 1500:
                        out += " " + t
            texts[url] = cq.norm(out) if out else None
        return texts[url]

    flags = 0
    for line in open(os.path.join(here, "catalog_source.jsonl"), encoding="utf-8"):
        r = json.loads(line)
        src = {s["id"]: (s.get("url") or "").strip() for s in r["sources"]}
        for field in FIELDS:
            v = r.get(field)
            if not isinstance(v, str):
                continue
            for m in re.finditer(r"([^\[\];]*?)((?:\[S\d+(?:[,;]\s*S\d+)*\])+)", v):
                clause, sids = m.group(1), re.findall(r"S\d+", m.group(2))
                # a clause tagged with several sources counts if any of them has the number; skip it when one
                # of them can't be read (a local Edison file, a blocked page with no copy)
                if "(est" in clause or not all(src.get(x, "").startswith("http") for x in sids):
                    continue
                parts = [text_for(src[x]) for x in sids]
                if not all(parts):
                    continue
                t, sid = " ".join(parts), "][".join(sids)
                for n in NUM.findall(clause):
                    if len(n.replace(",", "").replace(".", "")) < 2 or n in t or n.replace(",", "") in t:
                        continue
                    flags += 1
                    print(f"{r['slug'][:48]:48} {field:16} [{sid}] {n!r}: ...{clause.strip()[-100:]}")
    print(f"{flags} numbers to read against their sources")


if __name__ == "__main__":
    main()
