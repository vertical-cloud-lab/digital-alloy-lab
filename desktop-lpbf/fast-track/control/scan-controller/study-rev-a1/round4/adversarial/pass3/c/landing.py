import json, csv, math, sys
SA = sys.argv[1]
parts = json.load(open(SA+'/round4/jlc_bodies.json'))['parts']
fps = {f['ref']: f for f in json.load(open('/tmp/pass3/c/fp.json'))}
cpl = {r['Designator']: r for r in csv.DictReader(open(SA+'/round4/order/jlc/scan-controller-cpl.csv'))}
bom = {}
for r in csv.DictReader(open(SA+'/round4/order/jlc/scan-controller-bom.csv')):
    for d in r['Designator'].split(','): bom[d.strip()] = r['LCSC Part #']
def place(x, y, cx, cy, rot):
    t = math.radians(rot)
    return cx + x*math.cos(t) + y*math.sin(t), cy - x*math.sin(t) + y*math.cos(t)
bad = []
for ref, r in cpl.items():
    cx = float(r['Mid X'][:-2]); cy = -float(r['Mid Y'][:-2]); rot = float(r['Rotation'])
    d = parts.get(bom[ref])
    if not d: print('no jlc data', ref); continue
    kp = {}
    for p in fps[ref]['pads']:
        if p['num'] and (p['fcu'] or p['drill']): kp.setdefault(p['num'], []).append((p['x'], p['y']))
    worst = 0; mism = []
    for jp in d['pads']:
        n = str(jp['num'])
        bx, by = place(jp['x'], jp['y'], cx, cy, rot)
        if n not in kp: mism.append((n, 'no kicad pad')); continue
        dist = min(math.hypot(bx-x, by-y) for x, y in kp[n])
        worst = max(worst, dist)
        if dist > 0.35: mism.append((n, round(dist,2)))
    if mism: bad.append((ref, bom[ref], d.get('title'), round(worst,2), mism[:6], d.get('pin_names')))
for b in bad: print(b)
print('rows checked', len(cpl), 'with mismatches', len(bad))
