#!/usr/bin/env python3
"""Download the data sheet LCSC links for each LCSC number (from the cached LCSC record) into a data sheet folder.

Usage: python3 -I fetch_ds.py <cache_dir> <ds_dir> C123 ...
Saves <ds_dir>/<C>_<mpn>.pdf and prints its sha256, size and page count. Skips files already present.
The PDFs stay outside the repository (third-party files).
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def main():
    cache, dsdir = sys.argv[1], sys.argv[2]
    for c in sys.argv[3:]:
        p = os.path.join(cache, "lcsc_%s.json" % c)
        try:
            r = json.load(open(p)).get("result") or {}
        except Exception as e:  # noqa: BLE001
            print(c, "no LCSC record:", e)
            continue
        url = r.get("pdfUrl")
        mpn = re.sub(r"[^A-Za-z0-9._-]+", "_", r.get("productModel") or "unknown")
        dest = os.path.join(dsdir, "%s_%s.pdf" % (c, mpn))
        if not url:
            print(c, mpn, "no pdfUrl")
            continue
        if not (os.path.exists(dest) and os.path.getsize(dest) > 1000):
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*", "Referer": "https://www.lcsc.com/"})
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    data = resp.read()
                with open(dest + ".part", "wb") as f:
                    f.write(data)
                os.replace(dest + ".part", dest)
            except Exception as e:  # noqa: BLE001
                print(c, mpn, "ERR", e, url)
                time.sleep(1.1)
                continue
            time.sleep(1.1)
        data = open(dest, "rb").read()
        kind = "pdf" if data[:4] == b"%PDF" else "NOT-PDF(%r)" % data[:20]
        print(c, mpn, kind, len(data), hashlib.sha256(data).hexdigest(), url)


if __name__ == "__main__":
    main()
