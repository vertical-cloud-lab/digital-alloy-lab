#!/usr/bin/env python3
"""Fetch, for every LCSC number in the BOM: the EasyEDA/JLC library component (symbol + footprint), JLC's parts-API
record and LCSC's product record. Raw responses go to a scratch folder (untrusted data, never committed).

    python3 fetch_lib.py scan-controller-bom.csv /tmp/parts
"""
import concurrent.futures as cf
import csv
import json
import sys
import time
from pathlib import Path

import requests

BOM, OUT = Path(sys.argv[1]), Path(sys.argv[2])
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
JLC = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
codes = sorted({r["LCSC Part #"] for r in csv.DictReader(open(BOM, newline=""))} | set(sys.argv[3:]))


def get(c):
    res = {}
    for kind in ("easyeda", "jlc", "lcsc"):
        p = OUT / kind / f"{c}.json"
        if p.exists() and p.stat().st_size > 500:
            res[kind] = "cached"
            continue
        last = None
        for k in range(4):
            try:
                if kind == "easyeda":
                    r = requests.get(f"https://easyeda.com/api/products/{c}/components?version=6.4.19.5", timeout=40,
                                     headers={"User-Agent": "curl/8.5.0", "Accept": "*/*"})
                elif kind == "jlc":
                    r = requests.post(JLC, json={"keyword": c, "currentPage": 1, "pageSize": 10}, timeout=30,
                                      headers={"User-Agent": UA})
                else:
                    r = requests.get(f"https://wmsc.lcsc.com/ftps/wm/product/detail?productCode={c}", timeout=30,
                                     headers={"User-Agent": UA})
                if r.status_code == 200 and len(r.content) > 500:
                    p.write_bytes(r.content)
                    last = "ok"
                    break
                last = f"http {r.status_code} len {len(r.content)}"
            except Exception as e:  # noqa: BLE001
                last = repr(e)[:80]
            time.sleep(2 * (k + 1))
        res[kind] = last
    return c, res


with cf.ThreadPoolExecutor(6) as ex:
    bad = 0
    for c, res in ex.map(get, codes):
        if any(v not in ("ok", "cached") for v in res.values()):
            bad += 1
            print(c, res, flush=True)
print(len(codes), "LCSC numbers;", bad, "with a failed fetch")
