#!/usr/bin/env python3
"""Fetch the public JLCPCB / LCSC / EasyEDA records for a list of LCSC numbers into a cache folder.

Usage: python3 -I fetch_parts.py <cache_dir> [--only=lcsc,easyeda,jlc] [--pace=seconds] C123 C456 ...

For each number it saves (only if not already cached):
  lcsc_<C>.json     https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C>
  easyeda_<C>.json  https://easyeda.com/api/products/<C>/components?version=6.4.19.5
  jlc_<C>.html      https://jlcpcb.com/partdetail/<C>
Requests are paced at least 1.1 s apart. No sign-in, no cookies.
"""
import os
import sys
import time
import urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
URLS = {
    "lcsc_{c}.json": "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode={c}",
    "easyeda_{c}.json": "https://easyeda.com/api/products/{c}/components?version=6.4.19.5",
    "jlc_{c}.html": "https://jlcpcb.com/partdetail/{c}",
}


def fetch(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            data = r.read()
        tmp = dest + ".part"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, dest)
        return len(data)
    except Exception as e:  # noqa: BLE001
        return "ERR %s" % e


def main():
    cache = sys.argv[1]
    kinds = None
    pace = 1.1
    args = sys.argv[2:]
    while args and args[0].startswith("--"):
        if args[0].startswith("--only="):
            kinds = args[0].split("=", 1)[1].split(",")
        elif args[0].startswith("--pace="):
            pace = float(args[0].split("=", 1)[1])
        args = args[1:]
    for c in args:
        for name, url in URLS.items():
            if kinds and not any(name.startswith(k) for k in kinds):
                continue
            dest = os.path.join(cache, name.format(c=c))
            if os.path.exists(dest) and os.path.getsize(dest) > 0:
                continue
            res = fetch(url.format(c=c), dest)
            print(c, name.format(c=c), res, flush=True)
            time.sleep(pace)


if __name__ == "__main__":
    main()
