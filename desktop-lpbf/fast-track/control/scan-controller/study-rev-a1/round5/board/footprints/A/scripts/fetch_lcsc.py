#!/usr/bin/env python3
"""Fetch LCSC / JLCPCB / EasyEDA public part data for a list of C-numbers, cached under /tmp/r5/cache/.
Usage: fetch_lcsc.py C123 C456 ...   (paced >= 1.2 s between requests; never refetches a cached file)"""
import json, os, sys, time, urllib.request

CACHE = "/tmp/r5/cache"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"

def get(url, path, binary=True):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return open(path, "rb").read()
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            data = r.read()
    except Exception as e:
        print("  FAIL", url, repr(e)[:200])
        time.sleep(3.2)
        return None
    tmp = path + ".tmpA"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)
    time.sleep(3.2)
    return data

for c in sys.argv[1:]:
    d = get(f"https://wmsc.lcsc.com/ftps/wm/product/detail?productCode={c}", f"{CACHE}/lcsc_{c}.json")
    e = get(f"https://easyeda.com/api/products/{c}/components?version=6.4.19.5", f"{CACHE}/easyeda_{c}.json")
    j = get(f"https://jlcpcb.com/partdetail/{c}", f"{CACHE}/jlc_{c}.html")
    try:
        r = json.loads(d)["result"]
        print(c, "|", r.get("brandNameEn"), "|", r.get("productModel"), "|", r.get("encapStandard"), "|", r.get("pdfUrl"), "|", (r.get("productIntroEn") or "")[:120])
    except Exception as ex:
        print(c, "lcsc parse fail", repr(ex)[:100], (d or b"")[:200])
    try:
        er = json.loads(e)["result"]
        print("   easyeda:", er.get("title"), "| pkg:", er["packageDetail"]["title"] if er.get("packageDetail") else None)
    except Exception as ex:
        print("   easyeda parse fail", repr(ex)[:100], (e or b"")[:200])
