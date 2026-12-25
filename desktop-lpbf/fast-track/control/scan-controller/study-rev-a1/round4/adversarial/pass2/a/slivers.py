import pickle, sys
from shapely.ops import unary_union
for layer in ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu']:
    isl = pickle.load(open(f'/tmp/pass2/a/isl_{layer}.pkl', 'rb'))
    res = []
    for a in isl:
        thin = a.difference(a.buffer(-0.06, 8).buffer(0.06, 8))   # parts narrower than 0.12 mm
        for p in getattr(thin, 'geoms', [thin]):
            if p.area > 0.003: res.append((round(p.area, 4), [round(v, 2) for v in p.bounds]))
    res.sort(reverse=True)
    print(layer, 'copper features narrower than 0.12 mm (area>0.003 mm2):', len(res), res[:8])
