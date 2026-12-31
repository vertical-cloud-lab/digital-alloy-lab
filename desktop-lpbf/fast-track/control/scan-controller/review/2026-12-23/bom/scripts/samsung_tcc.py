#!/usr/bin/env python3
"""Temperature curves (TCC, no bias and with bias if present) from saved Samsung web-library pages.
Usage: samsung_tcc.py <dir> PN [PN...]"""
import json, re, sys
from pathlib import Path
d = Path(sys.argv[1])
for pn in sys.argv[2:]:
    t = (d / f'{pn}.html').read_text(encoding='utf-8', errors='replace')
    m = re.search(r'var datasheetData = (\[.*?\])\s*;', t, flags=re.S)
    for g in json.loads(m.group(1)):
        if g['graphType'] != 'TCC': continue
        for sp in g['selectPartsList']:
            for ch in sp['chartList']:
                pts = sorted((float(p['x']), float(p['y'])) for p in ch['data'])
                def at(v):
                    a = max((p for p in pts if p[0] <= v), default=None); b = min((p for p in pts if p[0] >= v), default=None)
                    if a is None or b is None: return None
                    return a[1] if a[0] == b[0] else a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0])
                print(pn, ch.get('graphSubType'), 'bias', sp.get('dsBiasVdc', 0), {T: round(at(T), 1) for T in (-40, 0, 10, 25, 40, 50, 60, 70, 85, 105, 125) if at(T) is not None})
