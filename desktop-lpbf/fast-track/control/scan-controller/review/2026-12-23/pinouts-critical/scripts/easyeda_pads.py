"""Print pads (number, x, y in mm relative to pad 1, size, hole) of an EasyEDA/JLC footprint from the fetched JSON
(/tmp/review/easyeda/<LCSC>.json; untrusted data, only parsed). EasyEDA units: 10 mil = 1 unit, y grows down."""
import json, sys
U = 0.254
for lc in sys.argv[1:]:
    d = json.load(open('/tmp/review/easyeda/%s.json' % lc))
    res = d['result']
    pk = res['packageDetail']
    shapes = pk['dataStr']['shape']
    head = pk['dataStr']['head']
    ox, oy = float(head.get('x', 0)), float(head.get('y', 0))
    pads = []
    others = []
    for s in shapes:
        f = s.split('~')
        if f[0] == 'PAD':
            # PAD~shape~x~y~w~h~layer~net~number~holeR~points~rotation~id~holeLength~holePoints~plated
            shp, x, y, w, h, layer, net, num, holeR = f[1], float(f[2]), float(f[3]), float(f[4]), float(f[5]), f[6], f[7], f[8], float(f[9] or 0)
            rot = f[11]; holelen = f[13] if len(f) > 13 else ''
            pads.append((num, (x - ox) * U, (y - oy) * U, w * U, h * U, 2 * holeR * U, shp, layer, rot, holelen))
        elif f[0] in ('HOLE',):
            others.append(('HOLE', (float(f[1]) - ox) * U, (float(f[2]) - oy) * U, 2 * float(f[3]) * U))
    print('=====', lc, pk.get('title'), 'origin', ox, oy)
    for p in sorted(pads, key=lambda q: (len(q[0]), q[0])):
        print('  pad %-4s x=%8.3f y=%8.3f size=%.3fx%.3f hole=%.3f shape=%s layer=%s rot=%s holelen=%s' % p)
    for o in others:
        print('  %s x=%.3f y=%.3f d=%.3f' % o)
