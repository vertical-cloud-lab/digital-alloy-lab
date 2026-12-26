# Copper from the committed Gerbers vs copper from the board; then gaps between copper islands, per layer, and cross-domain gaps
import sys, math, pickle, pcbnew
sys.path.insert(0, '/tmp/pass2/a/scripts')
import gbr
from shapely.ops import unary_union
from shapely.geometry import Polygon, MultiPolygon, Point, box
from shapely.strtree import STRtree
zipd, pcbf, layer = sys.argv[1], sys.argv[2], sys.argv[3]
fn = {'F.Cu': 'F_Cu.gtl', 'In1.Cu': 'In1_Cu.g1', 'In2.Cu': 'In2_Cu.g2', 'B.Cu': 'B_Cu.gbl'}[layer]
items = gbr.read(f'{zipd}/scan-controller-{fn}')
assert all(i['pol'] == 'D' for i in items)
G = unary_union([i['geom'] for i in items]).buffer(0)
# board copper on that layer
b = pcbnew.LoadBoard(pcbf); mm = pcbnew.ToMM; L = b.GetLayerID(layer)
ps = pcbnew.SHAPE_POLY_SET()
b.ConvertBrdLayerToPolygonalContours(L, ps) if False else None
shapes = []
def addps(ps):
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i); sh = [(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]
        holes = [[(mm(ps.Hole(i, h).CPoint(k).x), mm(ps.Hole(i, h).CPoint(k).y)) for k in range(ps.Hole(i, h).PointCount())] for h in range(ps.HoleCount(i))]
        shapes.append(Polygon(sh, holes).buffer(0))
for t in b.GetTracks():
    if t.IsOnLayer(L):
        q = pcbnew.SHAPE_POLY_SET(); t.TransformShapeToPolygon(q, L, 0, pcbnew.FromMM(0.003), pcbnew.ERROR_INSIDE); addps(q)
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.IsOnLayer(L) and p.FlashLayer(L):
            q = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(q, L, 0, pcbnew.FromMM(0.003), pcbnew.ERROR_INSIDE); addps(q)
    for g in fp.GraphicalItems():
        if g.IsOnLayer(L):
            q = pcbnew.SHAPE_POLY_SET(); g.TransformShapeToPolygon(q, L, 0, pcbnew.FromMM(0.003), pcbnew.ERROR_INSIDE); addps(q)
for g in b.GetDrawings():
    if g.IsOnLayer(L):
        q = pcbnew.SHAPE_POLY_SET(); g.TransformShapeToPolygon(q, L, 0, pcbnew.FromMM(0.003), pcbnew.ERROR_INSIDE); addps(q)
for z in b.Zones():
    if z.IsOnLayer(L) and not z.GetIsRuleArea(): addps(z.GetFilledPolysList(L))
B = unary_union(shapes).buffer(0)
x1 = G.difference(B); x2 = B.difference(G)
big1 = [p for p in getattr(x1, 'geoms', [x1]) if p.area > 0.002]; big2 = [p for p in getattr(x2, 'geoms', [x2]) if p.area > 0.002]
print(layer, 'gerber area %.2f board area %.2f; gerber-not-board %.4f mm2 (%d pieces >0.002), board-not-gerber %.4f mm2 (%d pieces >0.002)' % (G.area, B.area, x1.area, len(big1), x2.area, len(big2)))
for p in (big1 + big2)[:8]: print('   diff piece at', [round(v, 2) for v in p.bounds], round(p.area, 4))
isl = list(getattr(G, 'geoms', [G]))
print(layer, 'islands', len(isl))
pickle.dump(isl, open(f'/tmp/pass2/a/isl_{layer}.pkl', 'wb'))
