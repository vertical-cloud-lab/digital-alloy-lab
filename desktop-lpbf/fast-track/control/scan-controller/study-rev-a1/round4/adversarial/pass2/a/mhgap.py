import pickle
from shapely.geometry import Point
from shapely.ops import nearest_points
MH = {'MH1': (5, 5), 'MH2': (5, 93), 'MH3': (161, 93), 'MH4': (106, 5)}
for layer in ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu']:
    isl = pickle.load(open(f'/tmp/pass2/a/isl_{layer}.pkl', 'rb'))
    for m, c in MH.items():
        pad = Point(c).buffer(3.2, 64)
        own = [i for i, a in enumerate(isl) if a.intersects(Point(c).buffer(3.0))]
        oth = sorted((pad.distance(a), i) for i, a in enumerate(isl) if i not in own)[:1]
        d, j = oth[0]; p1, p2 = nearest_points(pad, isl[j])
        # also nearest other-island to the MH island (incl. its tracks)
        o2 = sorted((isl[own[0]].distance(a), i) for i, a in enumerate(isl) if i not in own)[:1]
        q1, q2 = nearest_points(isl[own[0]], isl[o2[0][1]])
        print(layer, m, 'pad(6.4mm)->other copper %.3f at %s' % (d, [round(v,2) for v in p2.coords[0]]), '| MH island->other %.3f at %s/%s' % (o2[0][0], [round(v,2) for v in q1.coords[0]], [round(v,2) for v in q2.coords[0]]))
