import sys, csv, json, math, pcbnew
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
pcbf, bomf, cplf, bodf = sys.argv[1:5]
b = pcbnew.LoadBoard(pcbf); mm = pcbnew.ToMM
def polys(item, L):
    q = pcbnew.SHAPE_POLY_SET(); item.TransformShapeToPolygon(q, L, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
    out = []
    for i in range(q.OutlineCount()):
        o = q.Outline(i); out.append(Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]).buffer(0))
    return unary_union(out)
# mask openings (front), pads
mask = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.IsOnLayer(pcbnew.F_Mask): mask.append(polys(p, pcbnew.F_Mask))
MASK = unary_union(mask)
# JLC bodies at CPL
bodies = json.load(open(bodf))['parts']; lcsc = {}
for row in csv.DictReader(open(bomf)):
    for d in row['Designator'].split(','): lcsc[d.strip()] = row['LCSC Part #']
def xf(x, y, X, Y, rot):
    yu = -y; c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); return X + x*c - yu*s, -(Y + x*s + yu*c)
BOD = {}
for r in csv.DictReader(open(cplf)):
    X = float(r['Mid X'][:-2]); Y = float(r['Mid Y'][:-2]); rot = float(r['Rotation'])
    jb = bodies[lcsc[r['Designator']]]
    BOD[r['Designator']] = unary_union([Polygon([xf(x, y, X, Y, rot) for x, y in pl]).buffer(0) for pl in jb['body']['polys']])
texts = []
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.F_SilkS and d.GetClass() in ('PCB_TEXT', 'PCB_TEXTBOX'):
        texts.append(('board', d.GetText(), d, mm(d.GetTextHeight()), mm(d.GetTextThickness())))
for fp in b.GetFootprints():
    for f in [fp.Reference()] + [g for g in fp.GraphicalItems() if g.GetClass() in ('PCB_TEXT',)]:
        if f.GetLayer() == pcbnew.F_SilkS and f.IsVisible():
            texts.append((fp.GetReference(), f.GetText() if hasattr(f, 'GetText') else '', f, mm(f.GetTextHeight()), mm(f.GetTextThickness())))
print('silk texts', len(texts), 'board-level', sum(1 for t in texts if t[0] == 'board'))
edge = box(0, 0, 166, 100)
issues = []
geo = []
for owner, txt, it, h, w in texts:
    P = polys(it, pcbnew.F_SilkS); geo.append(P)
    cm = P.intersection(MASK).area / max(P.area, 1e-9)
    under = [(r, round(P.intersection(g).area / P.area, 2)) for r, g in BOD.items() if P.intersects(g) and P.intersection(g).area / P.area > 0.02 and r != owner]
    own_under = BOD.get(owner) is not None and P.intersection(BOD[owner]).area / P.area > 0.02
    offb = P.difference(edge.buffer(-0.0)).area / P.area
    if cm > 0.02 or under or own_under or offb > 0 or h < 1.0 or w < 0.15:
        issues.append((owner, txt, round(h, 2), round(w, 3), 'clipped_by_mask=%.2f' % cm, 'under_bodies=%s' % under, 'under_own=%s' % own_under, 'off_board=%.2f' % offb, [round(v, 1) for v in P.bounds]))
for i in issues: print(' ', i)
# text-text overlaps
ov = []
for i in range(len(geo)):
    for j in range(i + 1, len(geo)):
        if geo[i].intersects(geo[j]) and geo[i].intersection(geo[j]).area > 0.005:
            ov.append((texts[i][0], texts[i][1], texts[j][0], texts[j][1], round(geo[i].intersection(geo[j]).area, 3)))
print('text-text overlaps:', ov)
