"""Parse the released copper Gerbers and Excellon drill files into shapely geometry.

Usage: python -I parse_gerbers.py <unzipped_gerber_dir> <work_dir>

Writes <work_dir>/layers.pkl with, per copper layer:
  union   : shapely (Multi)Polygon of all dark copper
  flashes : list of (x, y, dcode, shapely geometry of the flashed aperture)
  draw_widths : list of (width, x1, y1, x2, y2) of every D01 stroke (circle aperture)
  regions : count of G36/G37 regions
and the PTH / NPTH hole lists [(x, y, diameter, tool_function)].
Units: mm, Gerber frame (Y up).  All layers are checked to be LPD only.
"""
import math
import pickle
import re
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely import affinity
from shapely.ops import unary_union

from gerbonara import GerberFile
from gerbonara import graphic_objects as go
from gerbonara import graphic_primitives as gp
from gerbonara.utils import MM

QS = 24  # quad segments for circles: chord error r*(1-cos(pi/96)) < 0.06% of r


def arc_points(cx, cy, x1, y1, x2, y2, clockwise, max_seg_deg=3.0):
    a1 = math.atan2(y1 - cy, x1 - cx)
    a2 = math.atan2(y2 - cy, x2 - cx)
    r = math.hypot(x1 - cx, y1 - cy)
    if clockwise:
        sweep = a1 - a2
        while sweep <= 1e-12:
            sweep += 2 * math.pi
        sweep = -sweep
    else:
        sweep = a2 - a1
        while sweep <= 1e-12:
            sweep += 2 * math.pi
    n = max(2, int(abs(math.degrees(sweep)) / max_seg_deg) + 1)
    return [(cx + r * math.cos(a1 + sweep * i / n), cy + r * math.sin(a1 + sweep * i / n)) for i in range(n + 1)]


def arcpoly_to_shapely(ap):
    pts = []
    for (x1, y1), (x2, y2), (cw, (cx, cy)) in ap.segments:
        if cw is None:
            pts.append((x1, y1))
        else:
            ptsa = arc_points(cx, cy, x1, y1, x2, y2, cw)
            pts.extend(ptsa[:-1])
    if len(pts) < 3:
        return None
    poly = Polygon(pts)
    if not poly.is_valid:
        poly = shapely.make_valid(poly)
    return poly


def prim_to_shapely(p):
    if isinstance(p, gp.Circle):
        return Point(p.x, p.y).buffer(p.r, quad_segs=QS)
    if isinstance(p, gp.Line):
        if math.isclose(p.x1, p.x2) and math.isclose(p.y1, p.y2):
            return Point(p.x1, p.y1).buffer(p.width / 2, quad_segs=QS)
        return LineString([(p.x1, p.y1), (p.x2, p.y2)]).buffer(p.width / 2, quad_segs=QS)
    if isinstance(p, gp.Arc):
        pts = arc_points(p.cx, p.cy, p.x1, p.y1, p.x2, p.y2, p.clockwise)
        return LineString(pts).buffer(p.width / 2, quad_segs=QS)
    if isinstance(p, gp.Rectangle):
        # rotation: radians, counter-clockwise in the Gerber frame (see gerbonara VectorLine/CenterLine)
        r = box(-p.w / 2, -p.h / 2, p.w / 2, p.h / 2)
        r = affinity.rotate(r, p.rotation, origin=(0, 0), use_radians=True)
        return affinity.translate(r, p.x, p.y)
    if isinstance(p, gp.ArcPoly):
        return arcpoly_to_shapely(p)
    raise TypeError(type(p))


def parse_copper(path):
    g = GerberFile.open(path)
    geoms = []
    flashes = []
    draws = []
    nreg = 0
    clear = 0
    for obj in g.objects:
        if not obj.polarity_dark:
            clear += 1
        prims = list(obj.to_primitives(MM))
        shp = []
        for p in prims:
            if not p.polarity_dark:
                clear += 1
            s = prim_to_shapely(p)
            if s is not None and not s.is_empty:
                shp.append(s)
        if not shp:
            continue
        geo = unary_union(shp) if len(shp) > 1 else shp[0]
        geoms.append(geo)
        if isinstance(obj, go.Flash):
            ap = obj.aperture
            flashes.append((obj.x, obj.y, str(ap), geo))
        elif isinstance(obj, (go.Line, go.Arc)):
            w = obj.aperture.equivalent_width(MM) if hasattr(obj.aperture, 'equivalent_width') else None
            draws.append((w, obj.x1, obj.y1, obj.x2, obj.y2, type(obj).__name__))
        elif isinstance(obj, go.Region):
            nreg += 1
    if clear:
        raise SystemExit(f'{path}: {clear} clear-polarity objects/primitives found; ordered evaluation needed')
    union = unary_union(geoms)
    return dict(union=union, flashes=flashes, draws=draws, regions=nreg, nobjects=len(g.objects))


def parse_excellon(path):
    """Minimal Excellon reader for KiCad output (METRIC, decimal, absolute; no slots expected)."""
    tools = {}
    func = {}
    holes = []
    cur = None
    last_attr = None
    slots = 0
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        m = re.match(r'; #@! TA.AperFunction,(.*)', line)
        if m:
            last_attr = m.group(1)
            continue
        if line.startswith(';') or not line:
            continue
        m = re.match(r'^T(\d+)C([\d.]+)$', line)
        if m:
            tools[int(m.group(1))] = float(m.group(2))
            func[int(m.group(1))] = last_attr
            continue
        m = re.match(r'^T(\d+)$', line)
        if m:
            cur = int(m.group(1))
            continue
        if line.startswith('G85') or line.startswith('M15') or line.startswith('G00'):
            slots += 1
        m = re.match(r'^X(-?[\d.]+)Y(-?[\d.]+)$', line)
        if m:
            holes.append((float(m.group(1)), float(m.group(2)), tools[cur], func[cur]))
            continue
        if re.match(r'^X', line):
            raise SystemExit(f'unparsed drill line {line!r}')
    if 'METRIC' not in Path(path).read_text():
        raise SystemExit('drill file not metric')
    return holes, tools, slots


def main():
    gdir = Path(sys.argv[1])
    out = Path(sys.argv[2])
    layers = {}
    names = {'F_Cu': 'scan-controller-F_Cu.gtl', 'In1_Cu': 'scan-controller-In1_Cu.g1',
             'In2_Cu': 'scan-controller-In2_Cu.g2', 'B_Cu': 'scan-controller-B_Cu.gbl'}
    for ln, fn in names.items():
        d = parse_copper(gdir / fn)
        u = d['union']
        polys = list(u.geoms) if u.geom_type == 'MultiPolygon' else [u]
        print(f'{ln}: objects={d["nobjects"]} flashes={len(d["flashes"])} draws={len(d["draws"])} '
              f'regions={d["regions"]} islands={len(polys)} copper_area={u.area:.1f} mm2 bounds={tuple(round(b,3) for b in u.bounds)}')
        layers[ln] = d
    pth, ptools, pslots = parse_excellon(gdir / 'scan-controller-PTH.drl')
    npth, ntools, nslots = parse_excellon(gdir / 'scan-controller-NPTH.drl')
    print(f'PTH holes={len(pth)} tools={ptools} slots={pslots}')
    print(f'NPTH holes={len(npth)} tools={ntools} slots={nslots}')
    # outline
    eg = GerberFile.open(gdir / 'scan-controller-Edge_Cuts.gm1')
    pts = []
    segs = []
    for obj in eg.objects:
        for p in obj.to_primitives(MM):
            if isinstance(p, gp.Line):
                segs.append([(p.x1, p.y1), (p.x2, p.y2)])
            elif isinstance(p, gp.Arc):
                segs.append(arc_points(p.cx, p.cy, p.x1, p.y1, p.x2, p.y2, p.clockwise, 1.0))
    edge_lines = unary_union([LineString(s) for s in segs])
    outline = shapely.ops.polygonize(edge_lines)
    outline = unary_union(list(outline))
    print(f'Board outline area={outline.area:.2f} mm2 bounds={outline.bounds}')
    with open(out / 'layers.pkl', 'wb') as f:
        pickle.dump(dict(layers=layers, pth=pth, npth=npth, ptools=ptools, outline=outline), f)


if __name__ == '__main__':
    main()
