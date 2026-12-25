#!/usr/bin/env python3
"""Keyword search of JLCPCB's parts library (the API jlcpcb.com/parts uses, no sign-in), sorted by stock.

    python3 search_jlc.py <raw dir> 74LVC1G02 NC7SZ02 "6045 33uH" ...

Writes <raw dir>/search/<keyword>.json (raw: keep outside the repository) and prints code, stock, type, maker,
maker part number, package and the first list price.
"""
import json
import sys
import time
from pathlib import Path

import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
API = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"


def search(kw, n=100):
    out = []
    for page in (1, 2, 3):
        r = None
        for _ in range(3):
            try:
                r = requests.post(API, json={"keyword": kw, "currentPage": page, "pageSize": n}, timeout=40,
                                  headers={"User-Agent": UA})
                if r.status_code == 200:
                    break
            except Exception:  # noqa: BLE001
                pass
            time.sleep(3)
        if r is None or r.status_code != 200:
            break
        info = (r.json().get("data") or {}).get("componentPageInfo") or {}
        lst = info.get("list") or []
        out += lst
        if len(out) >= (info.get("total") or 0) or not lst:
            break
        time.sleep(0.5)
    return out


raw = Path(sys.argv[1]) / "search"
raw.mkdir(parents=True, exist_ok=True)
for kw in sys.argv[2:]:
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    res = search(kw)
    json.dump({"read_utc": now, "keyword": kw, "list": res}, open(raw / (kw.replace(" ", "_") + ".json"), "w"), ensure_ascii=False)
    print("=====", kw, len(res), "results,", now)
    for x in sorted(res, key=lambda x: -(x.get("stockCount") or 0)):
        price = x["componentPrices"][0]["productPrice"] if x.get("componentPrices") else None
        print("  ", (x.get("componentCode") or "").ljust(11), str(x.get("stockCount")).rjust(9),
              {"base": "basic", "expand": "extended"}.get(x.get("componentLibraryType"), "?").ljust(8),
              (x.get("componentBrandEn") or "")[:28].ljust(28), (x.get("componentModelEn") or "")[:28].ljust(28),
              (x.get("componentSpecificationEn") or "")[:16].ljust(16), "min", x.get("leastPatchNumber"), "loss",
              x.get("lossNumber"), "$", price)
    time.sleep(0.6)
