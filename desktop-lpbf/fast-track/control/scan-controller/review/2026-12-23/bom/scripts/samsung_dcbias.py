#!/usr/bin/env python3
"""Fetch Samsung EM's web-library data sheet page for each part and pull the DC-bias and temperature curves
(datasheetData JSON embedded in the page). Usage: samsung_dcbias.py <outdir> PN [PN ...] (PN without packaging char)"""
import json, re, sys, time
from pathlib import Path
import requests
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
res = {}
for pn in sys.argv[2:]:
    url = f'https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber={pn}'
    p = out / f'{pn}.html'
    if not p.exists():
        r = requests.get(url, timeout=40, headers={'User-Agent': UA}); p.write_bytes(r.content); time.sleep(0.5)
    t = p.read_text(encoding='utf-8', errors='replace')
    m = None
    if not m:
        m = re.search(r'var datasheetData = (\[.*?\])\s*;', t, flags=re.S)
    if not m:
        print(pn, 'no data on page'); continue
    data = json.loads(m.group(1))
    curves = {}
    for g in data:
        for sp in g.get('selectPartsList', []):
            for ser in (sp.get('dataList') or sp.get('data') or []):
                pass
        curves[g['graphType']] = g
    res[pn] = {'url': url, 'graphs': list(curves)}
    for gt in ('DCBias', 'Temperature', 'TC'):
        if gt in curves:
            g = curves[gt]
            pts = []
            def walk(o):
                if isinstance(o, dict):
                    if 'x' in o and 'y' in o and len(o) <= 3:
                        pts.append((float(o['x']), float(o['y'])))
                    for v in o.values(): walk(v)
                elif isinstance(o, list):
                    for v in o: walk(v)
            walk(g.get('selectPartsList'))
            res[pn][gt] = sorted(set(pts))
old = json.load(open(out / 'samsung_curves.json')) if (out / 'samsung_curves.json').exists() else {}
old.update(res); json.dump(old, open(out / 'samsung_curves.json', 'w'), indent=1)
for pn, e in res.items():
    print(pn, e['graphs'])
    if 'DCBias' in e:
        pts = e['DCBias']
        def at(v):
            xs = [p for p in pts if p[0] <= v]; ys = [p for p in pts if p[0] >= v]
            if not xs or not ys: return None
            a, b = xs[-1], ys[0]
            return a[1] if a[0] == b[0] else a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0])
        print('   DC bias % change at', {v: (round(at(v), 1) if at(v) is not None else None) for v in (1, 2, 2.5, 3.3, 4.7, 5, 10, 12, 12.5, 13.5, 14, 15, 16)})
