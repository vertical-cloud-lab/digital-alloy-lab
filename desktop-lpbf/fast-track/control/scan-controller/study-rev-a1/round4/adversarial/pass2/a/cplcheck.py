# Own check: place JLC's library footprint (jlc_bodies.json) at each CPL row with JLC's convention
# (CCW rotation about footprint origin, library frame y-down as drawn), compare pad-by-pad with board pads.
import sys, csv, json, math, pcbnew
from shapely.geometry import Polygon, Point
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
pcbf, bomf, cplf, bodf = sys.argv[1:5]
only = sys.argv[5].split(',') if len(sys.argv) > 5 else None
b = pcbnew.LoadBoard(pcbf)
bodies = json.load(open(bodf))['parts']
lcsc = {}
for row in csv.DictReader(open(bomf)):
    for d in row['Designator'].split(','):
        lcsc[d.strip()] = row['LCSC Part #']
cpl = {r['Designator']: r for r in csv.DictReader(open(cplf))}
fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
def mm(v): return pcbnew.ToMM(v)
def xf(x, y, X, Y, rot):
    # library y-down -> y-up, rotate CCW, translate (CPL y-up), back to board y-down
    yu = -y
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    xr, yr = x*c - yu*s, x*s + yu*c
    return X + xr, -(Y + yr)
def padpoly(p):
    sh = p.GetEffectivePolygon(pcbnew.F_Cu) if hasattr(p,'GetEffectivePolygon') else None
    poly = pcbnew.SHAPE_POLY_SET()
    p.TransformShapeToPolygon(poly, pcbnew.F_Cu, 0, pcbnew.ERROR_INSIDE)
    o = poly.Outline(0)
    pts = [(mm(o.CPoint(i).x), mm(o.CPoint(i).y)) for i in range(o.PointCount())]
    return Polygon(pts)
bad = 0
out = {}
for ref, r in cpl.items():
    if only and ref not in only: continue
    X = float(r['Mid X'].replace('mm','')); Y = float(r['Mid Y'].replace('mm','')); rot = float(r['Rotation'])
    part = lcsc.get(ref); jb = bodies.get(part)
    fp = fps[ref]
    if not jb:
        print(ref, part, 'NO JLC BODY'); continue
    bp = {}
    for p in fp.Pads():
        if p.GetNumber():
            bp.setdefault(p.GetNumber(), []).append(p)
    worst = 0; msgs = []
    for jp in jb['pads']:
        n = jp['num']; x, y = xf(jp['x'], jp['y'], X, Y, rot)
        if n not in bp:
            msgs.append(f"jlc pad {n} has no board pad"); worst = 99; continue
        dmin = min(math.hypot(x - mm(p.GetPosition().x), y - mm(p.GetPosition().y)) for p in bp[n])
        inside = any(padpoly(p).buffer(1e-3).contains(Point(x, y)) for p in bp[n])
        worst = max(worst, dmin)
        if not inside: msgs.append(f"jlc pad {n} center {x:.3f},{y:.3f} NOT inside board pad {n} (d={dmin:.3f})")
    flag = 'OK ' if not msgs else 'BAD'
    if msgs: bad += 1
    out[ref] = worst
    if msgs or only:
        print(flag, ref, part, jb.get('package'), f"rot={rot} worst_center_offset={worst:.3f}mm", '; '.join(msgs[:6]))
print('rows', len(cpl), 'bad', bad)
