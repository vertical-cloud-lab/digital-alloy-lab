#!/usr/bin/env python3
"""Download data sheets named by LCSC's pdfUrl (or a given URL) to /tmp/r5/ds/<C>_<mpn>.pdf, cached, paced."""
import json, os, re, sys, time, urllib.request, hashlib
CACHE = "/tmp/r5/cache"; DS = "/tmp/r5/ds"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
def dl(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return True
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*", "Referer": "https://www.lcsc.com/"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
    except Exception as e:
        print("  FAIL", url, repr(e)[:200]); time.sleep(3.2); return False
    with open(path + ".tmpA", "wb") as f: f.write(data)
    os.replace(path + ".tmpA", path); time.sleep(3.2); return True
for c in sys.argv[1:]:
    if "=" in c:
        c, url = c.split("=", 1); mpn = "manual"
        name = url
    try:
        r = json.load(open(f"{CACHE}/lcsc_{c}.json"))["result"] or {}
    except Exception:
        r = {}
    if "url" not in dir() or not locals().get("url"):
        url = r.get("pdfUrl")
    mpn = re.sub(r"[^A-Za-z0-9._-]+", "_", r.get("productModel") or "unknown")
    path = f"{DS}/{c}_{mpn}.pdf"
    ok = url and dl(url, path)
    if ok:
        b = open(path, "rb").read()
        print(c, path, len(b), hashlib.sha256(b).hexdigest(), b[:5])
    else:
        print(c, "no data sheet", url)
    url = None
