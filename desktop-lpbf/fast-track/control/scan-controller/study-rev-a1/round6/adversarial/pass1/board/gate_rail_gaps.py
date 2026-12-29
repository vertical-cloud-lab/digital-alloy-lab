#!/usr/bin/env python3
"""Board pass (round 6): how close the gate nets come to a supply rail, per board.

Round 6 turns the gate polarity: GATE_IN, GATE_ISO_OUT and GATE_L are high for "gate on" (round 4's NGATE was low for
on). A short from one of them to a supply rail now holds that channel on. For each gate net, the smallest copper gap to
each rail on the same layer, and whether both sides are exposed copper (pad openings; a solder bridge) or a via ring
(tented only, per the order remark, when within 0.35 mm of a pad opening).

Usage: /usr/bin/python3 gate_rail_gaps.py BOARD.kicad_pcb [GATE_NETS] [RAIL_NETS]
"""
import sys
import pcbnew
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
MM = 1e-6
b = pcbnew.LoadBoard(sys.argv[1])
G = (sys.argv[2] if len(sys.argv) > 2 else "GATE_IN,GATE_ISO_OUT,GATE_L,GATE_FINAL,NGATE,OPTO_G_A,GATE_DRV_L,GATE_OUT").split(",")
R = (sys.argv[3] if len(sys.argv) > 3 else "+3V3,+3V3_AUX,+5V,VSYS,+5V_L,+12V_L,+24V,+24V_F").split(",")
L = {pcbnew.F_Cu: "F.Cu", pcbnew.In1_Cu: "In1.Cu", pcbnew.In2_Cu: "In2.Cu", pcbnew.B_Cu: "B.Cu"}
items = []
def sps_poly(s):
    ps = []
    for i in range(s.OutlineCount()):
        o = s.Outline(i); ps.append(Polygon([(o.CPoint(j).x * MM, o.CPoint(j).y * MM) for j in range(o.PointCount())]).buffer(0))
    return unary_union(ps)
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname() not in G + R: continue
        for lid, ln in L.items():
            if p.IsOnLayer(lid):
                s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, lid, 0, 5000, pcbnew.ERROR_INSIDE)
                exp = (lid == pcbnew.F_Cu and p.IsOnLayer(pcbnew.F_Mask)) or (lid == pcbnew.B_Cu and p.IsOnLayer(pcbnew.B_Mask))
                items.append((ln, p.GetNetname(), "pad %s.%s" % (fp.GetReference(), p.GetNumber()), sps_poly(s), "pad" if exp else "inner pad"))
for t in b.GetTracks():
    n = t.GetNetname()
    if n not in G + R: continue
    if t.GetClass() == "PCB_VIA":
        q = t.GetPosition(); g = Point(q.x * MM, q.y * MM).buffer(t.GetWidth(pcbnew.F_Cu) * MM / 2)
        for ln in L.values(): items.append((ln, n, "via (%.2f,%.2f)" % (q.x * MM, q.y * MM), g, "via"))
    elif t.GetLayer() in L:
        s, e = t.GetStart(), t.GetEnd()
        g = LineString([(s.x * MM, s.y * MM), (e.x * MM, e.y * MM)]).buffer(t.GetWidth() * MM / 2)
        items.append((L[t.GetLayer()], n, "track (%.2f,%.2f)-(%.2f,%.2f)" % (s.x * MM, s.y * MM, e.x * MM, e.y * MM), g, "track"))
for z in b.Zones():
    if z.GetIsRuleArea() or z.GetNetname() not in R: continue
    for lid, ln in L.items():
        if z.IsOnLayer(lid) and z.HasFilledPolysForLayer(lid):
            items.append((ln, z.GetNetname(), "zone", sps_poly(z.GetFilledPolysList(lid)), "zone"))
best = {}
for a in items:
    if a[1] not in G: continue
    for c in items:
        if c[1] not in R or c[0] != a[0]: continue
        d = a[3].distance(c[3])
        k = (a[1], c[1])
        if d < 1.0:
            best.setdefault(k, []).append((round(d, 3), a[0], a[2], a[4], c[2], c[4]))
for k in sorted(best):
    v = sorted(set(best[k]))[:4]
    print(k[0], "->", k[1])
    for row in v: print("   ", row)
