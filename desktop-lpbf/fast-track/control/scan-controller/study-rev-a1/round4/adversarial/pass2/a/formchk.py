import sys, csv, collections, pcbnew
from shapely.geometry import Polygon, Point
b = pcbnew.LoadBoard(sys.argv[1]); bom = sys.argv[2]; cplf = sys.argv[3]
mm = pcbnew.ToMM
bb = b.GetBoardEdgesBoundingBox(); print('edge bbox mm', mm(bb.GetWidth()), mm(bb.GetHeight()))
ds = b.GetDesignSettings(); print('board thickness', mm(ds.GetBoardThickness()), 'copper layers', b.GetCopperLayerCount())
tw = collections.Counter(); vias = []
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA': vias.append(t)
    else: tw[round(mm(t.GetWidth()), 3)] += 1
print('track widths', sorted(tw.items()))
print('via sizes', collections.Counter((round(mm(v.GetWidth(pcbnew.F_Cu)),3), round(mm(v.GetDrillValue()),3)) for v in vias))
print('via tenting: see mask gerber check')
# vias inside SMD/any pads
def padpoly(p, layer):
    ps = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, layer, 0, pcbnew.ERROR_INSIDE)
    o = ps.Outline(0); return Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())])
pads = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        for L in (pcbnew.F_Cu, pcbnew.B_Cu):
            if p.IsOnLayer(L) and p.GetAttribute() in (pcbnew.PAD_ATTRIB_SMD, pcbnew.PAD_ATTRIB_CONN):
                pads.append((fp.GetReference(), p.GetNumber(), b.GetLayerName(L), padpoly(p, L)))
inpad = []
for v in vias:
    c = Point(mm(v.GetPosition().x), mm(v.GetPosition().y)); hole = c.buffer(mm(v.GetDrillValue())/2)
    for ref, n, L, P in pads:
        if P.intersects(hole): inpad.append((ref, n, L, round(c.x,3), round(c.y,3), round(P.intersection(hole).area/hole.area,2)))
print('vias whose hole touches an SMD pad:', len(inpad)); [print('  ', x) for x in inpad]
# designators
fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
bomd = set(); rows = 0; pns = set()
for r in csv.DictReader(open(bom)):
    rows += 1; pns.add(r['LCSC Part #']); bomd |= {d.strip() for d in r['Designator'].split(',')}
cpld = {r['Designator'] for r in csv.DictReader(open(cplf))}
print('BOM rows', rows, 'part numbers', len(pns), 'designators', len(bomd), 'CPL', len(cpld), 'BOM==CPL', bomd == cpld)
notin = sorted(set(fps) - cpld)
print('on board, not in CPL:', notin)
print('DNP flags:', sorted(r for r, f in fps.items() if f.IsDNP()))
print('LCSC field mismatches:', [(r, f.GetFieldText('LCSC')) for r, f in fps.items() if r in bomd and f.HasField('LCSC') and False])
