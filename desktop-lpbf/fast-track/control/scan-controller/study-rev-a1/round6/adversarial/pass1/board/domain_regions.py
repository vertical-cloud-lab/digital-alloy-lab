#!/usr/bin/env python3
"""Board pass (round 6): every piece of copper lies inside its own domain's region (design.py DOMAINS).

A net's domain comes from the pads on it: each pad gets the region its center lies in. A net whose pads sit in two
regions is reported (none expected). Then every track, via, zone fill and pad of the net must lie inside that domain's
region polygons (the barrier bands are outside every region). Pieces that stick out are listed with the area outside
and how far they reach. Parts whose pads straddle a band (isolators, DC/DC modules) are fine by construction: each of
their pads is judged on its own net.

Usage: /usr/bin/python3 domain_regions.py BOARD.kicad_pcb DESIGN_DIR
"""
import importlib.util, sys
import pcbnew
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
MM = 1e-6
b = pcbnew.LoadBoard(sys.argv[1])
spec = importlib.util.spec_from_file_location("design", sys.argv[2] + "/design.py")
design = importlib.util.module_from_spec(spec); sys.dont_write_bytecode = True; sys.modules["design"] = design
spec.loader.exec_module(design)
REG = {k: unary_union([box(*r) for r in v[1]]) for k, v in design.DOMAINS.items()}
def region_of(x, y):
    for k, g in REG.items():
        if g.buffer(1e-6).contains(Point(x, y)):
            return k
    return "BAND"
def sps_poly(s):
    ps = []
    for i in range(s.OutlineCount()):
        o = s.Outline(i); ps.append(Polygon([(o.CPoint(j).x * MM, o.CPoint(j).y * MM) for j in range(o.PointCount())]).buffer(0))
    return unary_union(ps)
L = {pcbnew.F_Cu: "F.Cu", pcbnew.In1_Cu: "In1.Cu", pcbnew.In2_Cu: "In2.Cu", pcbnew.B_Cu: "B.Cu"}
netdom = {}
pads = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        n = p.GetNetname()
        if not n: continue
        c = p.GetPosition(); r = region_of(c.x * MM, c.y * MM)
        netdom.setdefault(n, set()).add(r)
        s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu, 0, 5000, pcbnew.ERROR_INSIDE)
        pads.append((n, "pad %s.%s" % (fp.GetReference(), p.GetNumber()), sps_poly(s)))
multi = {n: sorted(v) for n, v in netdom.items() if len(v - {"BAND"}) > 1 or v == {"BAND"}}
print("nets whose pads sit in two regions (or only in a band):", multi)
pieces = list(pads)
for t in b.GetTracks():
    n = t.GetNetname()
    if t.GetClass() == "PCB_VIA":
        q = t.GetPosition(); pieces.append((n, "via (%.2f,%.2f)" % (q.x * MM, q.y * MM), Point(q.x * MM, q.y * MM).buffer(t.GetWidth(pcbnew.F_Cu) * MM / 2)))
    else:
        s, e = t.GetStart(), t.GetEnd()
        pieces.append((n, "track %s (%.2f,%.2f)-(%.2f,%.2f)" % (L.get(t.GetLayer(), "?"), s.x * MM, s.y * MM, e.x * MM, e.y * MM),
                       LineString([(s.x * MM, s.y * MM), (e.x * MM, e.y * MM)]).buffer(t.GetWidth() * MM / 2)))
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for lid, ln in L.items():
        if z.IsOnLayer(lid) and z.HasFilledPolysForLayer(lid):
            pieces.append((z.GetNetname(), "zone %s %s" % (z.GetZoneName(), ln), sps_poly(z.GetFilledPolysList(lid))))
bad = []
for n, desc, g in pieces:
    doms = netdom.get(n, set()) - {"BAND"}
    if len(doms) != 1:
        continue
    d = doms.pop(); out = g.difference(REG[d])
    if out.area > 1e-4:
        reach = max(Point(xy).distance(REG[d]) for poly in getattr(out, "geoms", [out]) for xy in poly.exterior.coords)
        bad.append((round(out.area, 3), round(reach, 3), d, n, desc))
bad.sort(key=lambda r: (-r[1]))
print("pieces of copper outside their domain's region: %d" % len(bad))
for r in bad: print("  area %.3f mm2, reaches %.3f mm out of %s: %s %s" % r)
