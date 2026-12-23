#!/usr/bin/env python3
"""Cross-check each BOM row's Comment (schematic value) and Footprint against the LCSC record (value, tolerance,
voltage, dielectric, package). Usage: check_values.py <bom.csv> <parts.json>"""
import csv, json, re, sys
bom = list(csv.DictReader(open(sys.argv[1], newline='')))
parts = json.load(open(sys.argv[2]))
MUL = {'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'µ': 1e-6, 'm': 1e-3, '': 1, 'k': 1e3, 'K': 1e3, 'M': 1e6, 'R': 1}
def num(s, unit):
    s = s.replace('Ω', '').replace('μ', 'u').replace('µ', 'u')
    m = re.match(r'^\s*([\d.]+)\s*([pnumkKMR]?)\s*' + unit + r'?\b', s)
    if not m: return None
    return float(m.group(1)) * MUL[m.group(2)]
SIZE = {'0603': '0603', '0805': '0805', '1206': '1206', '1210': '1210'}
out = []
for i, r in enumerate(bom, 2):
    c = r['LCSC Part #']; p = parts[c]; L = p.get('lcsc') or {}; J = p.get('jlc') or {}
    prm = (L.get('params') or {}) or (J.get('attrs') or {})
    com = r['Comment']; fp = r['Footprint']; issues = []
    pkg = L.get('encapStandard') or J.get('componentSpecificationEn') or ''
    m = re.match(r'^(R|C|LED|Fuse)_(\d{4})_', fp)
    if m and m.group(2) not in pkg:
        issues.append(f'package {pkg} vs footprint {fp}')
    if fp.startswith('R_'):
        want = num(com.split()[0], '')
        have = num(prm.get('Resistance', ''), '')
        if want is None or have is None or abs(want - have) > 1e-9 * max(1, want):
            issues.append(f'R value {com} vs {prm.get("Resistance")}')
        tol = re.search(r'([\d.]+)%', com)
        if tol and float(tol.group(1)) < float(re.sub(r'[^\d.]', '', prm.get('Tolerance', '99')) or 99):
            issues.append(f'tolerance {com} vs {prm.get("Tolerance")}')
    if fp.startswith('C_') or fp.startswith('CP_'):
        want = num(com.split()[0], 'F')
        have = num(prm.get('Capacitance', ''), 'F')
        if want is None or have is None or abs(want - have) / want > 1e-6:
            issues.append(f'C value {com} vs {prm.get("Capacitance")}')
        v = re.search(r'([\d.]+)\s*(k?)V', com)
        if v:
            vw = float(v.group(1)) * (1000 if v.group(2) else 1)
            vh = num(prm.get('Voltage Rating', '0V').replace('kV', '000V'), 'V') or 0
            if vh < vw: issues.append(f'voltage {com} vs {prm.get("Voltage Rating")}')
        for d in ('C0G', 'X7R', 'X5R'):
            if d in com and not (prm.get('Temperature Coefficient') == d or (d == 'C0G' and prm.get('Temperature Coefficient') == 'NP0')):
                issues.append(f'dielectric {com} vs {prm.get("Temperature Coefficient")}')
    out.append((i, com, r['Designator'][:40], c, L.get('productModel') or J.get('componentModelEn'), pkg,
                {k: prm.get(k) for k in ('Resistance', 'Capacitance', 'Tolerance', 'Voltage Rating', 'Temperature Coefficient', 'Power(Watts)') if prm.get(k)},
                J.get('componentLibraryType'), L.get('stockNumber'), J.get('stockCount'), issues))
for o in out:
    print(*o[:6], o[6], o[7], 'LCSCstock', o[8], 'JLCstock', o[9], 'ISSUES:' if o[10] else 'ok', '; '.join(o[10]), sep=' | ')
print('rows with issues:', sum(1 for o in out if o[10]))
