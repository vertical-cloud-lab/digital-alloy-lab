import pcbnew
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
b = pcbnew.LoadBoard('/tmp/pass2/a/r4/scan-controller.kicad_pcb'); mm = pcbnew.ToMM
BAR_H = 50.0; HW = 1.75; BX = dict(B1=73.0, B2=114.75, B3=142.25)
bands = unary_union([box(0, BAR_H - HW, 166, BAR_H + HW), box(BX['B1'] - HW, BAR_H, BX['B1'] + HW, 100), box(BX['B2'] - HW, BAR_H, BX['B2'] + HW, 100), box(BX['B3'] - HW, BAR_H, BX['B3'] + HW, 100)])
hits = {}
for fp in b.GetFootprints():
    for p in fp.Pads():
        for L in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu):
            if not p.IsOnLayer(L): continue
            q = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(q, L, 0, pcbnew.FromMM(0.003), pcbnew.ERROR_INSIDE)
            o = q.Outline(0); P = Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())])
            a = P.intersection(bands).area
            if a > 1e-3: hits.setdefault(fp.GetReference(), set()).add((p.GetNumber(), p.GetNetname(), round(a, 3)))
            break
for r, s in sorted(hits.items()):
    fp = b.FindFootprintByReference(r)
    print(r, fp.GetValue(), fp.GetFPIDAsString(), sorted(s)[:6])
# pad-to-pad gaps across the horizontal barrier for those parts
for r in hits:
    fp = b.FindFootprintByReference(r)
    up = []; dn = []
    for p in fp.Pads():
        q = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(q, pcbnew.F_Cu, 0, pcbnew.FromMM(0.003), pcbnew.ERROR_INSIDE)
        o = q.Outline(0); P = Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())])
        (up if P.centroid.y < BAR_H else dn).append((p.GetNetname(), P))
    if up and dn:
        g = min((a[1].distance(c[1]), a[0], c[0]) for a in up for c in dn)
        print('  ', r, 'smallest pad gap across y=50: %.3f mm' % g[0], g[1], '<->', g[2])
