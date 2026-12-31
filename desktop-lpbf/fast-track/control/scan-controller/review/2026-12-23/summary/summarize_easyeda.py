import json, os, sys, csv
d = sys.argv[1]
bom = list(csv.DictReader(open(sys.argv[2])))
lc2rows = {}
for r in bom:
    lc2rows.setdefault(r['LCSC Part #'], []).append(r)
out = {}
for f in sorted(os.listdir(d)):
    c = f[:-5]
    j = json.load(open(os.path.join(d, f)))['result']
    head = j['dataStr']['head']
    cp = head.get('c_para', {})
    pins = []
    for s in j['dataStr'].get('shape', []):
        if s.startswith('P~'):
            # pin: P~show~0~num~x~y~rot~id... then ^^ segments; name in segment index 3? keep raw
            segs = s.split('^^')
            f0 = segs[0].split('~')
            num = f0[3] if len(f0) > 3 else '?'
            name = ''
            if len(segs) > 3:
                nf = segs[3].split('~')
                name = nf[4] if len(nf) > 4 else ''
            pins.append((num, name))
    pk = j.get('packageDetail', {})
    lcsc = j.get('lcsc', {}) or {}
    out[c] = {'mpn': cp.get('Manufacturer Part', ''), 'mfr': cp.get('Manufacturer', ''), 'package': cp.get('package', ''),
              'value': cp.get('Value', ''), 'fp_title': pk.get('title', ''), 'datasheet': lcsc.get('url', '') or cp.get('link', ''),
              'desc': j.get('description', ''), 'title': j.get('title', ''), 'pins': pins,
              'bom': [(r['Comment'], r['Designator'], r['Footprint']) for r in lc2rows.get(c, [])]}
json.dump(out, open(sys.argv[3], 'w'), indent=1)
for c, v in out.items():
    print(f"{c:10s} {v['mfr'][:22]:22s} {v['mpn'][:24]:24s} pkg={v['package'][:22]:22s} fp={v['fp_title'][:30]:30s} | BOM: {'; '.join(b[0]+' '+b[1][:20] for b in v['bom'])[:60]}")
