#!/usr/bin/env python3
"""Fetch LCSC product detail and JLC parts-API records for every LCSC number in the released BOM.
Output: <outdir>/lcsc/<C>.json and <outdir>/jlc/<C>.json (raw, untrusted). Through the lab SOCKS proxy."""
import csv, sys, time
from pathlib import Path
import requests

BOM = Path(sys.argv[1]); OUT = Path(sys.argv[2])
PROX = {'https': 'socks5h://127.0.0.1:1080', 'http': 'socks5h://127.0.0.1:1080'}
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
API = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
rows = list(csv.DictReader(open(BOM, newline='')))
codes = sorted({r['LCSC Part #'] for r in rows})
for c in codes:
    for kind in ('lcsc', 'jlc'):
        p = OUT / kind / f'{c}.json'
        if p.exists() and p.stat().st_size > 500:
            continue
        for k in range(3):
            try:
                if kind == 'lcsc':
                    r = requests.get(f'https://wmsc.lcsc.com/ftps/wm/product/detail?productCode={c}', proxies=PROX,
                                     timeout=30, headers={'User-Agent': UA})
                else:
                    r = requests.post(API, json={"keyword": c, "currentPage": 1, "pageSize": 10}, proxies=PROX,
                                      timeout=30, headers={'User-Agent': UA})
                if r.status_code == 200 and len(r.content) > 500:
                    p.write_bytes(r.content); break
                print(c, kind, 'HTTP', r.status_code, len(r.content), r.text[:120].replace('\n', ' '), flush=True)
            except Exception as e:
                print(c, kind, 'ERR', type(e).__name__, str(e)[:100], flush=True)
            time.sleep(2 * (k + 1))
        time.sleep(0.3)
    print(c, 'done', flush=True)
