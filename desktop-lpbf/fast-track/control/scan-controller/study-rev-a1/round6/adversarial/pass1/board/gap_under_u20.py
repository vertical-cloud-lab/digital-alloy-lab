#!/usr/bin/env python3
"""Board pass (round 6): LOGIC-to-LASER copper gap in the strip under U20 (x 98.7..105.1), per layer.

Every track, via, pad and zone fill whose net is a LOGIC net or a LASER net (domain from design.py's DOMAINS, by where
the net's pads sit) is clipped to the strip; prints the lowest edge of LASER copper, the highest edge of LOGIC copper,
their gap and the shortest straight-line gap between the two sets, per layer.

Usage: /usr/bin/python3 gap_under_u20.py BOARD.kicad_pcb DESIGN_DIR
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
def reg(x, y):
    for k, g in REG.items():
        if g.buffer(1e-6).contains(Point(x, y)): return k
    return "BAND"
dom = {}
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname():
            c = p.GetPosition(); dom.setdefault(p.GetNetname(), set()).add(reg(c.x * MM, c.y * MM))
def d1(n):
    s = dom.get(n, set()) - {"BAND"}
    return next(iter(s)) if len(s) == 1 else None
def sp(s):
    ps = []
    for i in range(s.OutlineCount()):
        o = s.Outline(i); ps.append(Polygon([(o.CPoint(j).x * MM, o.CPoint(j).y * MM) for j in range(o.PointCount())]).buffer(0))
    return unary_union(ps)
strip = box(98.7, 40, 105.1, 60)
L = {pcbnew.F_Cu: "F.Cu", pcbnew.In1_Cu: "In1.Cu", pcbnew.In2_Cu: "In2.Cu", pcbnew.B_Cu: "B.Cu"}
for lid, ln in L.items():
    g = {"LOGIC": [], "LASER": []}
    def add(n, geom):
        d = d1(n)
        if d in g:
            c = geom.intersection(strip)
            if not c.is_empty: g[d].append(c)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.IsOnLayer(lid):
                s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, lid, 0, 5000, pcbnew.ERROR_INSIDE); add(p.GetNetname(), sp(s))
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            q = t.GetPosition(); add(t.GetNetname(), Point(q.x * MM, q.y * MM).buffer(t.GetWidth(pcbnew.F_Cu) * MM / 2))
        elif t.GetLayer() == lid:
            s, e = t.GetStart(), t.GetEnd(); add(t.GetNetname(), LineString([(s.x * MM, s.y * MM), (e.x * MM, e.y * MM)]).buffer(t.GetWidth() * MM / 2))
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(lid) and z.HasFilledPolysForLayer(lid):
            add(z.GetNetname(), sp(z.GetFilledPolysList(lid)))
    lo, la = unary_union(g["LOGIC"]), unary_union(g["LASER"])
    print("%-7s LOGIC lowest edge y=%.3f  LASER highest edge y=%.3f  vertical gap %.3f  shortest gap %.3f" % (
        ln, lo.bounds[3], la.bounds[1], la.bounds[1] - lo.bounds[3], lo.distance(la)))
