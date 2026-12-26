#!/usr/bin/env python3
"""Fetch JLCPCB's and LCSC's public data for every LCSC number in the BOM. No sign-in, no key, one request at a time.

Usage:
    python3 -I fetch_jlc.py <bom.csv> <out dir for json> <out dir for part pages> [Cxxxx ...]

For each LCSC number (all of the BOM's, or only the ones named) it saves, if not already there:
    <json dir>/<C>.easyeda.json   JLCPCB/EasyEDA library symbol and footprint
                                  https://easyeda.com/api/products/<C>/components?version=6.4.19.5
    <json dir>/<C>.lcsc.json      LCSC's product record (brand, part number, package, data-sheet link, parameters)
                                  https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C>
    <page dir>/<C>.html           JLCPCB's parts-library page (stock, basic/extended, assembly mode)
                                  https://jlcpcb.com/partdetail/<C>
The files are downloaded data: keep both folders outside the repository, and run anything that reads them with -I.
The library JSON carries JLCPCB's own copyright notice in head.license; it is cited as the source, not redistributed.
A request that fails or is refused is reported and skipped (one retry after 20 s on HTTP 429), never looped on.
"""
import csv
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) pcb-order-review"
SOURCES = [
    ("{c}.easyeda.json", "https://easyeda.com/api/products/{c}/components?version=6.4.19.5", 0),
    ("{c}.lcsc.json", "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode={c}", 0),
    ("{c}.html", "https://jlcpcb.com/partdetail/{c}", 1),
]


def get(url):
    """curl, because that is the client the first fetch used (2026-12-26 08:45 UTC, 78 of 78 answered 200).
    A second fetch at 09:12 UTC got "403 Request blocked" from easyeda.com's CDN for both curl and urllib, so the
    endpoint limits repeat requests: fetch once, keep the files, and do not retry in a loop."""
    r = subprocess.run(["curl", "-sS", "-L", "--max-time", "40", "-A", UA, "-w", "\n%{http_code}", url],
                       capture_output=True)
    body, _, code = r.stdout.rpartition(b"\n")
    status = int(code or 0)
    if r.returncode != 0 or status != 200:
        raise urllib.error.HTTPError(url, status, r.stderr.decode(errors="replace")[:200], None, None)
    return status, body


def main():
    bom, jdir, pdir = sys.argv[1:4]
    only = set(sys.argv[4:])
    os.makedirs(jdir, exist_ok=True)
    os.makedirs(pdir, exist_ok=True)
    codes = []
    for r in csv.DictReader(open(bom, newline="")):
        c = r["LCSC Part #"].strip()
        if c and c not in codes and (not only or c in only):
            codes.append(c)
    n_ok = n_skip = n_fail = 0
    for c in codes:
        for name, url, which in SOURCES:
            path = os.path.join(pdir if which else jdir, name.format(c=c))
            if os.path.exists(path) and os.path.getsize(path) > 200:
                n_skip += 1
                continue
            for attempt in (1, 2):
                try:
                    status, body = get(url.format(c=c))
                    with open(path, "wb") as f:
                        f.write(body)
                    n_ok += 1
                    break
                except urllib.error.HTTPError as e:
                    if e.code == 429 and attempt == 1:
                        time.sleep(20)
                        continue
                    print("FAILED", c, url.format(c=c), "HTTP", e.code)
                    n_fail += 1
                    break
                except Exception as e:      # noqa: BLE001
                    print("FAILED", c, url.format(c=c), type(e).__name__, e)
                    n_fail += 1
                    break
            time.sleep(0.4)
    print(len(codes), "LCSC numbers |", n_ok, "files fetched |", n_skip, "already there |", n_fail, "failed")


if __name__ == "__main__":
    main()
