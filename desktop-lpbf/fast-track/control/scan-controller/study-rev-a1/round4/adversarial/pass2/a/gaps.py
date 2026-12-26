import sys, pickle, itertools
from shapely.geometry import box, Point
from shapely.strtree import STRtree
from shapely.ops import unary_union
BOARD_W, BOARD_H = 166.0, 100.0
BAR_H = 50.0; HW = 1.75; BX = dict(B1=73.0, B2=114.75, B3=142.25)
DOM = {"LOGIC": [box(0, 0, BOARD_W, BAR_H - HW), box(BX["B3"] + HW, BAR_H - HW, BOARD_W, BOARD_H)],
       "HEAD": [box(0, BAR_H + HW, BX["B1"] - HW, BOARD_H)],
       "LASER": [box(BX["B1"] + HW, BAR_H + HW, BX["B2"] - HW, BOARD_H)],
       "FIELD": [box(BX["B2"] + HW, BAR_H + HW, BX["B3"] - HW, BOARD_H)]}
D = {k: unary_union(v) for k, v in DOM.items()}
bands = box(0, 0, BOARD_W, BOARD_H).difference(unary_union(list(D.values())))
MH = {'MH1': (5, 5), 'MH2': (5, 93), 'MH3': (161, 93), 'MH4': (106, 5)}
for layer in ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu']:
    isl = pickle.load(open(f'/tmp/pass2/a/isl_{layer}.pkl', 'rb'))
    tree = STRtree(isl)
    gaps = []
    for i, a in enumerate(isl):
        for j in tree.query(a.buffer(0.2)):
            if j <= i: continue
            d = a.distance(isl[j])
            gaps.append((d, i, j))
    gaps.sort()
    print(layer, 'islands', len(isl), 'smallest island-to-island gaps (mm, measured on Gerber copper):', [(round(d, 4), [round(v, 2) for v in isl[i].representative_point().coords[0]]) for d, i, j in gaps[:4]])
    # domain of each island
    dom = []
    for a in isl:
        ds = [k for k, g in D.items() if a.intersects(g)]
        inband = a.intersection(bands).area
        dom.append((ds, inband))
        if len(ds) != 1 or inband > 1e-4:
            near = [m for m, c in MH.items() if a.distance(Point(c)) < 0.01]
            print('   island spans', ds, 'band area %.3f' % inband, 'bounds', [round(v, 2) for v in a.bounds], 'MH' if near else '', near)
    # cross-domain distances
    worst = {}
    for i, a in enumerate(isl):
        if len(dom[i][0]) != 1: continue
        for j in tree.query(a.buffer(3.6)):
            if j <= i or len(dom[j][0]) != 1 or dom[j][0] == dom[i][0]: continue
            d = a.distance(isl[j]); k = tuple(sorted([dom[i][0][0], dom[j][0][0]]))
            if k not in worst or d < worst[k][0]: worst[k] = (round(d, 3), [round(v, 2) for v in a.representative_point().coords[0]], [round(v, 2) for v in isl[j].representative_point().coords[0]])
    print('   cross-domain minimum gaps:', worst)
    # mounting pads: distance from each MH island to nearest other island
    for m, c in MH.items():
        mi = [i for i, a in enumerate(isl) if a.contains(Point(c[0] + 2.0, c[1])) or a.distance(Point(c)) < 1.7]
        for i in mi:
            others = sorted((isl[i].distance(isl[j]), j) for j in tree.query(isl[i].buffer(2)) if j != i)
            print('   ', m, 'island bounds', [round(v, 2) for v in isl[i].bounds], 'nearest other copper %.3f mm' % (others[0][0] if others else 99), 'at', [round(v,2) for v in isl[others[0][1]].representative_point().coords[0]] if others else '')
