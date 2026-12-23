"""Load the RELEASED Gerbers/drills (unzipped from scan-controller-gerbers.zip into GDIR) as shapely geometry.
Frame: Gerber X = KiCad x, Gerber Y = -KiCad y (board outline (0,0)-(166,-100), checked against Edge_Cuts).
All coordinates returned here are in the GERBER frame (mm)."""
import os, pickle, math
import shapely
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union
from gerbonara import GerberFile, ExcellonFile
from gerbonara.utils import MM
from gerbonara import graphic_primitives as gp

GDIR = '/tmp/review/pinouts-critical/gerb'
CACHE = '/tmp/review/pinouts-critical/cache'
LAYERS = {'F_Cu': 'scan-controller-F_Cu.gtl', 'In1_Cu': 'scan-controller-In1_Cu.g1', 'In2_Cu': 'scan-controller-In2_Cu.g2',
          'B_Cu': 'scan-controller-B_Cu.gbl', 'F_Mask': 'scan-controller-F_Mask.gts', 'B_Mask': 'scan-controller-B_Mask.gbs',
          'F_Paste': 'scan-controller-F_Paste.gtp', 'B_Paste': 'scan-controller-B_Paste.gbp', 'F_Silk': 'scan-controller-F_Silkscreen.gto'}

def prim_geom(p):
    if isinstance(p, gp.Circle):
        return Point(p.x, p.y).buffer(p.r, 24)
    if isinstance(p, gp.Line):
        return LineString([(p.x1, p.y1), (p.x2, p.y2)]).buffer(p.width / 2, 12) if (p.x1, p.y1) != (p.x2, p.y2) else Point(p.x1, p.y1).buffer(p.width / 2, 12)
    if isinstance(p, gp.Arc):
        pts = list(gp.approximate_arc(p.cx + p.x1 - p.x1, p.cy, p.x1, p.y1, p.x2, p.y2, p.clockwise, max_error=0.005)) if False else None
        # approximate arc manually
        cx, cy = p.x1 + p.cx, p.y1 + p.cy
        r = math.hypot(p.x1 - cx, p.y1 - cy)
        a1 = math.atan2(p.y1 - cy, p.x1 - cx); a2 = math.atan2(p.y2 - cy, p.x2 - cx)
        if p.clockwise:
            while a2 >= a1: a2 -= 2 * math.pi
        else:
            while a2 <= a1: a2 += 2 * math.pi
        n = max(8, int(abs(a2 - a1) / 0.05))
        pts = [(cx + r * math.cos(a1 + (a2 - a1) * i / n), cy + r * math.sin(a1 + (a2 - a1) * i / n)) for i in range(n + 1)]
        return LineString(pts).buffer(p.width / 2, 12)
    if isinstance(p, gp.Rectangle):
        g = box(-p.w / 2, -p.h / 2, p.w / 2, p.h / 2)
        g = shapely.affinity.rotate(g, p.rotation, origin=(0, 0), use_radians=True)
        return shapely.affinity.translate(g, p.x, p.y)
    if isinstance(p, gp.ArcPoly):
        pts = []
        ol = list(p.outline)
        for i, (pt, ac) in enumerate(zip(ol, list(p.arc_centers) + [None] * len(ol))):
            pts.append(pt)
            if ac is not None and i + 1 < len(ol):
                cw, (cx, cy) = ac
                x1, y1 = pt; x2, y2 = ol[i + 1]
                r = math.hypot(x1 - cx, y1 - cy)
                a1 = math.atan2(y1 - cy, x1 - cx); a2 = math.atan2(y2 - cy, x2 - cx)
                if cw:
                    while a2 >= a1: a2 -= 2 * math.pi
                else:
                    while a2 <= a1: a2 += 2 * math.pi
                n = max(4, int(abs(a2 - a1) / 0.05))
                pts += [(cx + r * math.cos(a1 + (a2 - a1) * k / n), cy + r * math.sin(a1 + (a2 - a1) * k / n)) for k in range(1, n)]
        if len(pts) < 3: return None
        g = Polygon(pts)
        if not g.is_valid: g = g.buffer(0)
        return g
    raise TypeError(type(p))

def load(name):
    os.makedirs(CACHE, exist_ok=True)
    cp = os.path.join(CACHE, name + '.pkl')
    if os.path.exists(cp):
        return pickle.load(open(cp, 'rb'))
    g = GerberFile.open(os.path.join(GDIR, LAYERS[name]))
    acc = None; batch = []
    cur_dark = True
    def flush(acc, batch, dark):
        if not batch: return acc
        u = unary_union(batch)
        if acc is None: return u if dark else acc
        return acc.union(u) if dark else acc.difference(u)
    for o in g.objects:
        for p in o.to_primitives(unit=MM):
            gg = prim_geom(p)
            if gg is None or gg.is_empty: continue
            if p.polarity_dark != cur_dark:
                acc = flush(acc, batch, cur_dark); batch = []; cur_dark = p.polarity_dark
            batch.append(gg)
    acc = flush(acc, batch, cur_dark)
    pickle.dump(acc, open(cp, 'wb'))
    return acc

def drills():
    out = []
    for fn, plated in [('scan-controller-PTH.drl', True), ('scan-controller-NPTH.drl', False)]:
        e = ExcellonFile.open(os.path.join(GDIR, fn))
        for o in e.objects:
            d = o.tool.diameter if hasattr(o, 'tool') else None
            if hasattr(o, 'x'):
                out.append((o.x, o.y, o.tool.diameter, plated, 'hole'))
            else:  # slot
                out.append(((o.x1 + o.x2) / 2, (o.y1 + o.y2) / 2, o.tool.diameter, plated, 'slot %.3f,%.3f-%.3f,%.3f' % (o.x1, o.y1, o.x2, o.y2)))
    return out

def k2g(x, y):
    return (x, -y)
