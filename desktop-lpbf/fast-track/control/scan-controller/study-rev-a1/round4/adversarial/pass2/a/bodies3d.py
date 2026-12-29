import sys, csv, json, math, pcbnew
from shapely.geometry import Polygon, MultiPolygon
from shapely.strtree import STRtree
pcbf, bomf, cplf, bodf = sys.argv[1:5]
b = pcbnew.LoadBoard(pcbf)
bodies = json.load(open(bodf))['parts']
lcsc = {}
for row in csv.DictReader(open(bomf)):
    for d in row['Designator'].split(','): lcsc[d.strip()] = row['LCSC Part #']
cpl = {r['Designator']: r for r in csv.DictReader(open(cplf))}
def xf(x, y, X, Y, rot):
    yu = -y; c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return X + x*c - yu*s, -(Y + x*s + yu*c)
mm = pcbnew.ToMM
geo = {}
for ref, r in cpl.items():
    X = float(r['Mid X'][:-2]); Y = float(r['Mid Y'][:-2]); rot = float(r['Rotation'])
    jb = bodies.get(lcsc[ref])
    polys = []
    for pl in (jb.get('outline3d') or jb['body']['polys']):
        P = Polygon([xf(x, y, X, Y, rot) for x, y in pl])
        if not P.is_valid: P = P.buffer(0)
        polys.append(P)
    geo[ref] = MultiPolygon([p for p in polys]) if len(polys) > 1 else polys[0]
# body-body
refs = list(geo)
hits = []
for i, a in enumerate(refs):
    for c in refs[i+1:]:
        if geo[a].intersects(geo[c]):
            ar = geo[a].intersection(geo[c]).area
            if ar > 1e-4: hits.append((a, c, round(ar, 4)))
print('body-body overlaps (area mm2 > 1e-4):', hits)
# body over other footprints' pads (incl. DNP parts) and over holes
padhits = []
for fp in b.GetFootprints():
    ref = fp.GetReference()
    for p in fp.Pads():
        ps = pcbnew.SHAPE_POLY_SET()
        lay = pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else None
        if lay is None: continue
        p.TransformShapeToPolygon(ps, pcbnew.F_Cu, 0, pcbnew.ERROR_INSIDE)
        o = ps.Outline(0)
        P = Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())])
        for r2, g in geo.items():
            if r2 == ref: continue
            if g.intersects(P) and g.intersection(P).area > 1e-4:
                padhits.append((r2, 'body over pad', ref, p.GetNumber(), round(g.intersection(P).area, 4)))
print('bodies over other parts pads:', padhits)
# min gap between bodies for listed refs
for ref in sys.argv[5].split(',') if len(sys.argv) > 5 else []:
    if ref in geo:
        ds = sorted((geo[ref].distance(geo[o]), o) for o in geo if o != ref)[:3]
        print(ref, 'nearest bodies', [(o, round(d, 3)) for d, o in ds])
