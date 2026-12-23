#!/usr/bin/env python3
"""Download LCSC datasheet PDFs (pdfUrl from the fetched LCSC JSON) for the given LCSC numbers.
Usage: get_pdfs.py <parts.json> <outdir> C1 C2 ..."""
import json, sys, time
from pathlib import Path
import requests
PROX = {'https': 'socks5h://127.0.0.1:1080', 'http': 'socks5h://127.0.0.1:1080'}
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
parts = json.load(open(sys.argv[1])); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
for c in sys.argv[3:]:
    p = out / f'{c}.pdf'
    if p.exists() and p.read_bytes()[:4] == b'%PDF':
        print(c, 'have'); continue
    url = ((parts.get(c) or {}).get('lcsc') or {}).get('pdfUrl')
    if not url:
        print(c, 'no pdfUrl'); continue
    try:
        r = requests.get(url, proxies=PROX, timeout=60, headers={'User-Agent': UA, 'Referer': 'https://www.lcsc.com/'})
        ok = r.content[:4] == b'%PDF'
        if ok: p.write_bytes(r.content)
        print(c, r.status_code, len(r.content), 'PDF' if ok else r.text[:100])
    except Exception as e:
        print(c, 'ERR', str(e)[:100])
    time.sleep(0.5)
