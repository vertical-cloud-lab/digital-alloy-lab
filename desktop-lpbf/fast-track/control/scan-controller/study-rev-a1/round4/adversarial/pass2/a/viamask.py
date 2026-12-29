import sys, pcbnew
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
ds = b.GetDesignSettings()
print('mask margin', mm(ds.m_SolderMaskExpansion), 'mask min web', mm(ds.m_SolderMaskMinWidth), 'mask-to-copper', mm(ds.m_SolderMaskToCopperClearance) if hasattr(ds,'m_SolderMaskToCopperClearance') else '?')
res = {}
for L, ML in ((pcbnew.F_Cu, pcbnew.F_Mask), (pcbnew.B_Cu, pcbnew.B_Mask)):
    ops = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if not p.IsOnLayer(ML): continue
            ps = pcbnew.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(ps, ML, 0, pcbnew.ERROR_OUTSIDE)
            for i in range(ps.OutlineCount()):
                o = ps.Outline(i); ops.append((fp.GetReference()+'.'+p.GetNumber(), Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())])))
    exp = []
    for t in b.GetTracks():
        if t.GetClass() != 'PCB_VIA': continue
        c = Point(mm(t.GetPosition().x), mm(t.GetPosition().y))
        ring = c.buffer(mm(t.GetWidth(L)) / 2, 32); hole = c.buffer(mm(t.GetDrillValue()) / 2, 32)
        for name, P in ops:
            if P.intersects(ring):
                exp.append((name, round(c.x, 3), round(c.y, 3), 'hole' if P.intersects(hole) else 'ring', round(P.distance(hole), 3)))
    print(b.GetLayerName(ML), 'mask openings', len(ops), 'vias with ring/hole inside a pad mask opening:', len(exp))
    for e in exp: print('   ', e)
# distribution of via-hole to nearest pad-opening distance (F and B)
from shapely.strtree import STRtree
for L, ML in ((pcbnew.F_Cu, pcbnew.F_Mask), (pcbnew.B_Cu, pcbnew.B_Mask)):
    ops = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if not p.IsOnLayer(ML): continue
            ps = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, ML, 0, pcbnew.ERROR_OUTSIDE)
            for i in range(ps.OutlineCount()):
                o = ps.Outline(i); ops.append(Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]))
    U = unary_union(ops); ds_ = []
    for t in b.GetTracks():
        if t.GetClass() != 'PCB_VIA': continue
        c = Point(mm(t.GetPosition().x), mm(t.GetPosition().y))
        ds_.append((round(U.distance(c.buffer(mm(t.GetDrillValue())/2, 32)), 3), round(U.distance(c.buffer(mm(t.GetWidth(L))/2, 32)),3), round(c.x,2), round(c.y,2)))
    ds_.sort()
    print(b.GetLayerName(ML), 'hole->opening smallest', ds_[:8], 'count ring<0.05:', sum(1 for d in ds_ if d[1] < 0.05 and d[0] > 0), 'hole<0.15:', sum(1 for d in ds_ if 0 < d[0] < 0.15))
