"""Live 80/20 prices and stock for decision 18's parts, from 8020.net's product pages (a plain GET with a browser's
user agent answers; each page carries its own price and availability as schema.org JSON-LD, and the profile's page
its price per millimeter and cut charge). Untrusted HTML: text is parsed, nothing is run.

    python read_8020.py fetch      # pages -> /tmp/dl8020 (not committed)
    python read_8020.py parse      # -> ../jan4-final/reads/jan1-8020.csv (the list's lines) and out/8020-parts.csv
"""
import csv
import html
import json
import os
import pathlib
import re
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
CACHE = pathlib.Path(os.environ.get("DL8020", "/tmp/dl8020"))
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
LINES = {"L079": "30-3030", "L080": "30-3030 cut charge", "L081": "14014", "L084": "11-6518", "L085": "11-8525",
         "L075": "13129", "L074": "30-2565", "L077": "30-4302", "L078": "13117", "L086": "75-3595", "L087": "13049",
         "L088": None}
PARTS = ["14014", "14016", "30-2565", "30-2570", "30-2575", "30-2566", "30-2567", "30-2568", "30-2569", "30-3030",
         "30-4302", "13117", "13129", "13049", "13025", "11-6518", "11-8525", "75-3595"]


def fetch():
    CACHE.mkdir(exist_ok=True)
    for p in PARTS:
        req = urllib.request.Request(f"https://8020.net/{p}.html", headers={"User-Agent": UA})
        (CACHE / f"{p}.html").write_bytes(urllib.request.urlopen(req, timeout=60).read())
        time.sleep(2)


def read(p):
    f = CACHE / f"{p}.html"
    t = f.read_text(encoding="utf-8", errors="replace")
    utc = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime(f.stat().st_mtime))
    ld = {}
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        if '"offers"' in m.group(1):
            ld = json.loads(m.group(1))
    o = ld.get("offers", {})
    price = o.get("price") or (o.get("priceSpecification") or {}).get("price")
    avail = o.get("availability", "").rsplit("/", 1)[-1]
    rows = re.findall(r'<td class="snug">(.*?)</td>\s*<td[^>]*>(.*?)</td>', t, flags=re.S)
    spec = {html.unescape(re.sub(r"<[^>]+>", "", k)).strip(): re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", v))).strip()
            for k, v in rows}
    txt = html.unescape(re.sub(r"<[^>]+>", " ", t))
    per_mm = re.search(r"Price Per Millimeter:\s*\$\s*([\d.]+)", txt)
    cut = re.search(r"cut charge of \$\s*([\d.]+)", txt)
    return dict(part=p, utc=utc, name=ld.get("description", ""), price=price, avail=avail, spec=spec,
                per_mm=per_mm.group(1) if per_mm else None, cut=cut.group(1) if cut else None)


def parse():
    got = {p: read(p) for p in PARTS if (CACHE / f"{p}.html").exists()}
    with open(HERE / "out" / "8020-parts.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["part_number", "read_utc", "description", "price_usd", "availability", "spec_C_mm (a support's long edge)", "weight_lb"])
        for p, r in got.items():
            w.writerow([p, r["utc"], r["name"], r["per_mm"] + " per mm" if r["per_mm"] else r["price"], r["avail"],
                        r["spec"].get("C", ""), r["spec"].get("Weight", "")])
    out = []
    for lid, p in LINES.items():
        if p is None:
            continue
        key = "30-3030" if p.startswith("30-3030") else p
        r = got.get(key)
        if r is None:
            continue
        price = r["cut"] if p.endswith("cut charge") else (r["per_mm"] if key == "30-3030" else r["price"])
        out.append(dict(id=lid, part_number=p, read_utc=r["utc"], how="80/20's product page (plain GET, JSON-LD)",
                        price_each_usd=price, stock="In stock" if r["avail"] == "InStock" else r["avail"], lead="",
                        url=f"https://8020.net/{key}.html", note=r["name"][:90]))
    with open(HERE.parents[0] / "jan4-final" / "reads" / "jan1-8020.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r["id"], r["part_number"], r["price_each_usd"], r["stock"], r["read_utc"])


if __name__ == "__main__":
    if sys.argv[1:2] == ["fetch"]:
        fetch()
    parse()
