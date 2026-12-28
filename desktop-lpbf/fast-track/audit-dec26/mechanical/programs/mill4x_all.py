#!/usr/bin/env python3
"""Fork B: run mill4x_parse.py over rotary/, ports/, fixtures/, box/ and tabulate tools, speeds, feeds, issues."""
import csv, glob, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mill4x_parse import parse, extents
B = '/tmp/pr504/desktop-lpbf/fast-track/shop/programs'
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
PITCH = {'M2': 0.4, 'M3': 0.5, 'M4': 0.7, 'M5': 0.8, 'M6': 1.0}
def header_tools(path):
    txt = open(path).read().upper()
    hdr = txt.split('G00 G17 G21')[0]
    hdr = re.sub(r'\)\n\(  ', ' ', hdr)
    tools = {}
    for m in re.finditer(r'\(T(\d+) = ([^)]*)\)', hdr):
        d = re.search(r' D(\d+\.\d+)', m.group(2)); fl = re.search(r'(\d+)[- ]FLUTE', m.group(2)); te = re.search(r'(\d+) TEETH', m.group(2))
        ins = re.search(r'(\d+) INSERTS', m.group(2)); so = re.search(r'STICK-OUT (\d+)', m.group(2)); fll = re.search(r'FLUTES (\d+\.?\d*)', m.group(2))
        tools[int(m.group(1))] = dict(desc=m.group(2).strip(), d=float(d.group(1)) if d else None,
                                      z=int(fl.group(1)) if fl else (int(te.group(1)) if te else (int(ins.group(1)) if ins else None)),
                                      stick=float(so.group(1)) if so else None, flute_len=float(fll.group(1)) if fll else None)
    return tools
rows, iss = [], []
for path in sorted(glob.glob(B + '/rotary/*.nc') + glob.glob(B + '/ports/*.nc') + glob.glob(B + '/fixtures/*.nc') + glob.glob(B + '/box/*.nc')):
    P = parse(path); ht = header_tools(path); ex = extents(P)
    name = os.path.basename(path)
    ss = P['safe_start']
    if not ss['ok']: iss.append((name, ss['line'], 'safe start line incomplete: ' + ss['text']))
    for k, v in P['ended'].items():
        if not v: iss.append((name, 0, 'program end lacks ' + k))
    for t in P['tools']:
        if t not in ht: iss.append((name, P['tools'][t]['line'], 'T%d used but not in the header tool list' % t))
    for t in ht:
        if t not in P['tools']: iss.append((name, 0, 'T%d in the header but never called' % t))
    for ln, msg in P['issues']:
        if 'tool change with spindle' in msg: continue
        iss.append((name, ln, msg))
    for h in P['holes']:
        if h['cyc'] == 84:
            desc = ht[h['T']]['desc']; m = re.search(r'M(\d+(?:\.\d+)?) X (\d+\.\d+)', desc)
            pitch = float(m.group(2)) if m else None
            if pitch is None or abs(h['F'] - h['S'] * pitch) > 0.01:
                iss.append((name, h['line'], 'G84 F%g != S%g x pitch %s' % (h['F'], h['S'], pitch)))
        if h['R'] is not None and h['Z'] >= h['R']:
            iss.append((name, h['line'], 'cycle Z above R'))
    for t, v in P['tools'].items():
        d = ht.get(t, {}).get('d'); z = ht.get(t, {}).get('z')
        for S in v['S']:
            if S > 8100: iss.append((name, v['line'], 'T%d S%g over the VF-4 8,100 rpm' % (t, S)))
        S = max(v['S']) if v['S'] else None
        Fmax = max(v['F']) if v['F'] else None; Fmin = min(v['F']) if v['F'] else None
        vc = math.pi * d * S / 1000 if d and S else None
        rows.append(dict(program=name, T=t, H=v['H'], tool=ht.get(t, {}).get('desc', '?')[:80], d=d, teeth=z, stick_out=ht.get(t, {}).get('stick'),
                         flute_len=ht.get(t, {}).get('flute_len'), S=S, vc_m_min=round(vc, 1) if vc else '', F_min=Fmin, F_max=Fmax,
                         fz_max_mm=round(Fmax / S / z, 4) if (z and S and Fmax) else '', mm_rev_max=round(Fmax / S, 4) if S and Fmax else '',
                         z_min=round(v['zmin'], 3), z_max=round(v['zmax'], 3), n_feed=v['n_g1'] + v['n_arc'], n_rapid=v['n_g0'], n_cycles=v['n_cyc'],
                         x_ext=ex['x'], y_ext=ex['y']))
with open(OUT + '/boxrot-tools.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
with open(OUT + '/boxrot-parser-issues.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['program', 'line', 'issue']); w.writerows(iss)
for r in rows:
    if not r['program'].startswith('O5100'):
        print('%-28s T%-2s H%-2s d%-6s z%-3s S%-6s vc%-6s F%s-%s fz%-7s zmin %-8s zmax %-7s %s' % (r['program'][:28], r['T'], r['H'], r['d'], r['teeth'], r['S'], r['vc_m_min'], r['F_min'], r['F_max'], r['fz_max_mm'], r['z_min'], r['z_max'], r['tool'][:50]))
print(len(iss), 'issues'); [print(i) for i in iss[:60]]
