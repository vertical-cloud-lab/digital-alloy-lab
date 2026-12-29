import sys, pcbnew
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
src, dst = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(src)
mm = pcbnew.ToMM
def polys(zone, layer):
    ps = zone.GetFilledPolysList(layer)
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        shell = [(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]
        holes = []
        for h in range(ps.HoleCount(i)):
            hh = ps.Hole(i, h); holes.append([(mm(hh.CPoint(k).x), mm(hh.CPoint(k).y)) for k in range(hh.PointCount())])
        P = Polygon(shell, holes)
        out.append(P if P.is_valid else P.buffer(0))
    return unary_union(out) if out else Polygon()
before = {}
for z in b.Zones():
    for L in z.GetLayerSet().Seq():
        before[(z.GetZoneName() or z.GetNetname(), z.GetNetname(), b.GetLayerName(L), z.m_Uuid.AsString())] = polys(z, L)
print('zones', len(list(b.Zones())), 'zone-layers', len(before))
f = pcbnew.ZONE_FILLER(b)
f.Fill(b.Zones())
tot = 0
for z in b.Zones():
    for L in z.GetLayerSet().Seq():
        k = (z.GetZoneName() or z.GetNetname(), z.GetNetname(), b.GetLayerName(L), z.m_Uuid.AsString())
        a = polys(z, L); o = before[k]
        x = a.symmetric_difference(o).area
        tot += x
        if x > 1e-3:
            d = a.symmetric_difference(o)
            print('DIFF', k[:3], 'xor area %.4f mm2' % x, 'bounds', [round(v, 2) for v in d.bounds], 'before %.2f after %.2f' % (o.area, a.area))
print('total xor area %.5f mm2' % tot)
b.Save(dst)
