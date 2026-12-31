#!/usr/bin/env python3
"""Parse the fetched LCSC/JLC records (untrusted JSON) into one table per LCSC number.
Usage: parse_parts.py <bom.csv> <dl dir> <out json>"""
import csv, json, sys
from pathlib import Path
bom = list(csv.DictReader(open(sys.argv[1], newline='')))
dl = Path(sys.argv[2])
out = {}
for r in bom:
    c = r['LCSC Part #']
    e = out.setdefault(c, {'rows': []})
    e['rows'].append([r['Comment'], r['Designator'], r['Footprint']])
for c, e in out.items():
    p = dl / 'lcsc' / f'{c}.json'
    if p.exists():
        d = json.load(open(p)).get('result') or {}
        e['lcsc'] = {k: d.get(k) for k in ('productModel', 'brandNameEn', 'encapStandard', 'productNameEn',
                                           'productDescEn', 'stockNumber', 'productCycle', 'isEnvironment',
                                           'catalogName', 'pdfUrl', 'smtLabel', 'minPacketNumber')}
        e['lcsc']['params'] = {x['paramNameEn']: x['paramValueEn'] for x in (d.get('paramVOList') or [])}
    else:
        e['lcsc'] = None
    p = dl / 'jlc' / f'{c}.json'
    if p.exists():
        lst = ((json.load(open(p)).get('data') or {}).get('componentPageInfo') or {}).get('list') or []
        m = [x for x in lst if x.get('componentCode') == c]
        if m:
            x = m[0]
            e['jlc'] = {k: x.get(k) for k in ('componentLibraryType', 'preferredComponentFlag', 'stockCount',
                                              'componentModelEn', 'componentBrandEn', 'componentSpecificationEn',
                                              'describe', 'erpComponentName', 'leastPatchNumber', 'lossNumber',
                                              'urlSuffix', 'dataManualUrl', 'canPresaleNumber', 'isBuyComponent',
                                              'noBuyReason', 'componentAlternativesCode', 'mergedComponentCode')}
            e['jlc']['attrs'] = {a['attribute_name_en']: a['attribute_value_name'] for a in (x.get('attributes') or [])}
        else:
            e['jlc'] = {'not_found_in': [x.get('componentCode') for x in lst]}
json.dump(out, open(sys.argv[3], 'w'), indent=1, ensure_ascii=False)
for c, e in sorted(out.items(), key=lambda kv: kv[1]['rows'][0][1]):
    L = e.get('lcsc') or {}; J = e.get('jlc') or {}
    print(f"{c:9s} | {e['rows'][0][1].split(',')[0]:4s} | {'; '.join(x[0] for x in e['rows'])}")
    print(f"    LCSC: {L.get('productModel')} | {L.get('brandNameEn')} | {L.get('encapStandard')} | cycle={L.get('productCycle')} stock={L.get('stockNumber')} | {L.get('productDescEn')}")
    print(f"    LCSC params: {L.get('params')}")
    print(f"    JLC: {J.get('componentLibraryType')} pref={J.get('preferredComponentFlag')} stock={J.get('stockCount')} | {J.get('componentModelEn')} | {J.get('componentSpecificationEn')} | {J.get('describe')} | {J.get('attrs')} | alt={J.get('componentAlternativesCode')} noBuy={J.get('noBuyReason')}")
