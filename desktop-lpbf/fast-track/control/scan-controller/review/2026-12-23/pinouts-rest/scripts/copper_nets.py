# Multi-layer copper connectivity from the RELEASED Gerbers + PTH drill file, then compare with the KiCad pad->net
# assignment (used only for pad positions and the expected net). Reports, for nets touching the given refs:
# nets split over several copper components (opens) and components holding several nets (shorts).
import sys, json, math
from gerbonara import GerberFile, ExcellonFile
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.affinity import rotate as affrot
D = '/tmp/review/pinouts-rest/gerbers/'
layers = ['F_Cu.gtl', 'In1_Cu.g1', 'In2_Cu.g2', 'B_Cu.gbl']
import numpy as np
from shapely.ops import polygonize
def winding(px, py, xs, ys):
    # winding number of closed path (xs, ys) around point (px, py)
    x0, y0 = xs[:-1] - px, ys[:-1] - py
    x1, y1 = xs[1:] - px, ys[1:] - py
    up = (y0 <= 0) & (y1 > 0)
    dn = (y0 > 0) & (y1 <= 0)
    cross = x0 * y1 - x1 * y0
    return int(np.sum(up & (cross > 0)) - np.sum(dn & (cross < 0)))
def region_poly(pts):
    if pts[0] != pts[-1]: pts = pts + [pts[0]]
    xs = np.array([p[0] for p in pts]); ys = np.array([p[1] for p in pts])
    lines = unary_union(LineString(pts))
    keep = []
    for f in polygonize(lines):
        rp = f.representative_point()
        if winding(rp.x, rp.y, xs, ys) != 0: keep.append(f)
    return unary_union(keep) if keep else Polygon()
def prims_to_polys(o):
    out = []
    for p in o.to_primitives():
        n = type(p).__name__
        if n == 'Circle': out.append(Point(p.x, p.y).buffer(p.r, 24))
        elif n == 'Rectangle': out.append(affrot(box(p.x - p.w / 2, p.y - p.h / 2, p.x + p.w / 2, p.y + p.h / 2), p.rotation, origin=(p.x, p.y), use_radians=True))
        elif n == 'ArcPoly':
            pts = [tuple(v) for v in p.outline]
            if len(pts) >= 3:
                out.append(region_poly(pts) if type(o).__name__ == 'Region' else Polygon(pts).buffer(0))
        elif n == 'Line': out.append(LineString([(p.x1, p.y1), (p.x2, p.y2)]).buffer(p.width / 2, 12))
        else:
            (x0, y0), (x1, y1) = p.bounding_box(); out.append(box(x0, y0, x1, y1))
    return out
L = {}
for lf in layers:
    g = GerberFile.open(D + 'scan-controller-' + lf)
    acc = []
    for o in g.objects:
        try: ps = prims_to_polys(o)
        except Exception:
            (x0, y0), (x1, y1) = o.bounding_box(); ps = [box(x0, y0, x1, y1)]
        if not ps: continue
        shp = unary_union(ps)
        if getattr(o, 'polarity_dark', True): acc.append(shp)
        else:
            cur = unary_union(acc); acc = [cur.difference(shp)]
    cu = unary_union(acc)
    isl = list(cu.geoms) if hasattr(cu, 'geoms') else [cu]
    L[lf] = (isl, STRtree(isl))
    print(lf, 'islands', len(isl), file=sys.stderr)
parent = {}
def find(a):
    parent.setdefault(a, a)
    while parent[a] != a:
        parent[a] = parent[parent[a]]; a = parent[a]
    return a
def union(a, b): parent[find(a)] = find(b)
def islands_at(lf, x, y, r=0.0):
    isl, tree = L[lf]
    pt = Point(x, y)
    q = pt.buffer(r) if r > 0 else pt
    idx = tree.query(q)
    return [int(i) for i in idx if isl[int(i)].intersects(q)]
e = ExcellonFile.open(D + 'scan-controller-PTH.drl')
for o in e.objects:
    hits = []
    for lf in layers:
        for i in islands_at(lf, o.x, o.y, 0.05):  # barrel: any copper touching the hole edge region
            hits.append((lf, i))
    for h in hits[1:]: union(hits[0], h)
    for h in hits: find(h)
fps = json.load(open('/tmp/review/pinouts-rest/pcb_fps.json'))
pad_comp = {}
for ref, f in fps.items():
    for p in f['pads']:
        X, Y = p['board'][0], -p['board'][1]
        lay = 'F_Cu.gtl' if f['layer'] == 'F.Cu' else 'B_Cu.gbl'
        hit = islands_at(lay, X, Y)
        comp = find((lay, hit[0])) if hit else None
        pad_comp[(ref, p['num'], X, Y)] = (comp, p['net'])
# nets -> comps, comps -> nets
from collections import defaultdict
net_comps = defaultdict(set); comp_nets = defaultdict(set)
for k, (c, n) in pad_comp.items():
    net_comps[n].add(c); comp_nets[c].add(n)
refs = set(sys.argv[1].split(','))
mynets = {n for (r, num, X, Y), (c, n) in pad_comp.items() if r in refs}
bad = 0
for n in sorted(mynets):
    cs = net_comps[n]
    others = set()
    for c in cs: others |= (comp_nets[c] - {n})
    flag = ''
    if None in cs: flag += ' PAD-WITHOUT-COPPER'
    if len(cs) > 1 and not n.startswith('unconnected'): flag += f' SPLIT({len(cs)})'
    if others: flag += f' SHORTED-WITH {sorted(others)}'
    if flag: bad += 1
    print(f'{n:28} comps={len(cs)}{flag}')
print('nets checked', len(mynets), 'flagged', bad)
json.dump({f'{k[0]}:{k[1]}:{k[2]:.3f}:{k[3]:.3f}': [str(v[0]), v[1]] for k, v in pad_comp.items()}, open('/tmp/review/pinouts-rest/pad_components.json', 'w'), indent=0)
