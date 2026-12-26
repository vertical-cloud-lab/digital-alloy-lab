import sys, pickle, pcbnew
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree
layer = sys.argv[1]; x, y = float(sys.argv[2]), float(sys.argv[3])
isl = pickle.load(open(f'/tmp/pass2/a/isl_{layer}.pkl', 'rb'))
P = Point(x, y)
cand = sorted((a.distance(P), i) for i, a in enumerate(isl))[:3]
i = cand[0][1]; a = isl[i]
others = sorted((a.distance(isl[j]), j) for j in range(len(isl)) if j != i)[:2]
from shapely.ops import nearest_points
for d, j in others:
    p1, p2 = nearest_points(a, isl[j]); print('island', i, 'bounds', [round(v,2) for v in a.bounds], 'to island', j, 'bounds', [round(v,2) for v in isl[j].bounds], 'gap %.4f' % d, 'between', [round(v,3) for v in p1.coords[0]], [round(v,3) for v in p2.coords[0]])
b = pcbnew.LoadBoard('/tmp/pass2/a/r4/scan-controller.kicad_pcb'); L = b.GetLayerID(layer); mm = pcbnew.ToMM
pt = pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
for t in b.GetTracks():
    if t.IsOnLayer(L):
        q = pcbnew.SHAPE_POLY_SET(); t.TransformShapeToPolygon(q, L, 0, pcbnew.FromMM(0.003), pcbnew.ERROR_INSIDE)
        o = q.Outline(0); poly = Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())])
        if poly.distance(P) < 0.6: print(' ', t.GetClass(), t.GetNetname(), 'w', mm(t.GetWidth()) if t.GetClass()!='PCB_VIA' else mm(t.GetWidth(L)), 'start', mm(t.GetStart().x), mm(t.GetStart().y), 'end', mm(t.GetEnd().x), mm(t.GetEnd().y), 'dist %.3f' % poly.distance(P))
for z in b.Zones():
    if z.IsOnLayer(L) and not z.GetIsRuleArea():
        fp = z.GetFilledPolysList(L)
        for k in range(fp.OutlineCount()):
            o = fp.Outline(k); poly = Polygon([(mm(o.CPoint(m).x), mm(o.CPoint(m).y)) for m in range(o.PointCount())])
            if poly.distance(P) < 0.6: print('  zone', z.GetNetname(), z.GetZoneName(), 'dist %.3f' % poly.exterior.distance(P), 'contains', poly.contains(P))
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.IsOnLayer(L) and p.FlashLayer(L):
            d = mm((p.GetPosition() - pt).EuclideanNorm())
            if d < 1.5: print('  pad', fp.GetReference(), p.GetNumber(), p.GetNetname(), 'd_center %.3f' % d)
