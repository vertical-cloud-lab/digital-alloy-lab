import json, sys
d = json.load(open(sys.argv[1]))
res = d['result']
pk = res['packageDetail']['dataStr']
shapes = pk['shape']
head = pk.get('head', {})
print('origin', head.get('x'), head.get('y'), 'title', res['packageDetail'].get('title'))
pads = []
other = {}
for s in shapes:
    t = s.split('~')
    if t[0] == 'PAD':
        # PAD~shape~x~y~w~h~layer~net~number~holeR~points~rotation~id~holeLength~holePoints~plated
        pads.append((t[8], float(t[2]), float(t[3]), t[1], t[4], t[5], t[9]))
    else:
        other[t[0]] = other.get(t[0], 0) + 1
print('other shapes', other)
def key(p):
    try: return (0, int(p[0]))
    except: return (1, p[0])
for p in sorted(pads, key=key):
    # easyeda units are 10 mil; y grows down
    print('pad %-4s x=%8.2f y=%8.2f  (mm rel: %7.2f %7.2f) %s w=%s h=%s holeR=%s' % (p[0], p[1], p[2], (p[1]-float(head.get('x',0)))*0.254, (p[2]-float(head.get('y',0)))*0.254, p[3], p[4], p[5], p[6]))
