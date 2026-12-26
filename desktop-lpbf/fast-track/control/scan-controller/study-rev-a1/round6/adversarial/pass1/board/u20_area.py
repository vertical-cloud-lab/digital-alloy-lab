#!/usr/bin/env python3
"""Board pass (round 6): U20 and the new or changed parts around it, read from the board file.

Usage: /usr/bin/python3 u20_area.py BOARD.kicad_pcb OUT.json

For U20, C81, C82, R39, R12, R31, R33, U27: footprint id, position, rotation, side, every pad (net, center, size,
shape, mask margin, paste). For every pad of those parts: the nearest copper of another net on the same layer
(pads, tracks, vias, zone fills) with the edge-to-edge gap, and the nearest exposed copper of another net (pads only,
both with mask openings: the solder-bridge risk). Also the copper of every net within 6 mm of U20, by layer.
"""
import json
import sys

import pcbnew
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

MM = 1e-6
ARC_DEF = 5000  # 5 um max error
board = pcbnew.LoadBoard(sys.argv[1])
out = {"board": sys.argv[1]}
REFS = ["U20", "C81", "C82", "R39", "R12", "R31", "R33", "U27", "C47", "D5"]


def poly_of_shape(sps):
    polys = []
    for i in range(sps.OutlineCount()):
        o = sps.Outline(i)
        pts = [(o.CPoint(j).x * MM, o.CPoint(j).y * MM) for j in range(o.PointCount())]
        if len(pts) >= 3:
            p = Polygon(pts)
            for h in range(sps.HoleCount(i)):
                pass
            polys.append(p.buffer(0))
    return unary_union(polys) if polys else None


def pad_poly(pad, layer):
    sps = pcbnew.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(sps, layer, 0, ARC_DEF, pcbnew.ERROR_INSIDE)
    return poly_of_shape(sps)


items = {}  # layer -> list of (desc, net, geom, exposed)
layers = {pcbnew.F_Cu: "F.Cu", pcbnew.In1_Cu: "In1.Cu", pcbnew.In2_Cu: "In2.Cu", pcbnew.B_Cu: "B.Cu"}
for lid, lname in layers.items():
    items[lname] = []
for fp in board.GetFootprints():
    for pad in fp.Pads():
        for lid, lname in layers.items():
            if pad.IsOnLayer(lid):
                g = pad_poly(pad, lid)
                if g is None:
                    continue
                exposed = (lid == pcbnew.F_Cu and pad.IsOnLayer(pcbnew.F_Mask)) or (lid == pcbnew.B_Cu and pad.IsOnLayer(pcbnew.B_Mask))
                items[lname].append(("pad %s.%s" % (fp.GetReference(), pad.GetNumber()), pad.GetNetname(), g, exposed))
for t in board.GetTracks():
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition()
        g = Point(p.x * MM, p.y * MM).buffer(t.GetWidth(pcbnew.F_Cu) * MM / 2)
        for lid, lname in layers.items():
            items[lname].append(("via (%.3f,%.3f)" % (p.x * MM, p.y * MM), t.GetNetname(), g, False))
    else:
        lname = layers.get(t.GetLayer())
        if lname is None:
            continue
        s, e = t.GetStart(), t.GetEnd()
        if t.GetClass() == "PCB_ARC":
            sps = pcbnew.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(sps, t.GetLayer(), 0, ARC_DEF, pcbnew.ERROR_INSIDE)
            g = poly_of_shape(sps)
        else:
            g = LineString([(s.x * MM, s.y * MM), (e.x * MM, e.y * MM)]).buffer(t.GetWidth() * MM / 2)
            if g.is_empty:
                g = Point(s.x * MM, s.y * MM).buffer(t.GetWidth() * MM / 2)
        items[lname].append(("track (%.3f,%.3f)-(%.3f,%.3f) w%.2f" % (s.x * MM, s.y * MM, e.x * MM, e.y * MM, t.GetWidth() * MM),
                             t.GetNetname(), g, False))
for z in board.Zones():
    if z.GetIsRuleArea():
        continue
    for lid, lname in layers.items():
        if z.IsOnLayer(lid) and z.HasFilledPolysForLayer(lid):
            fp_ = z.GetFilledPolysList(lid)
            polys = []
            for i in range(fp_.OutlineCount()):
                o = fp_.Outline(i)
                pts = [(o.CPoint(j).x * MM, o.CPoint(j).y * MM) for j in range(o.PointCount())]
                holes = []
                for h in range(fp_.HoleCount(i)):
                    hh = fp_.Hole(i, h)
                    holes.append([(hh.CPoint(j).x * MM, hh.CPoint(j).y * MM) for j in range(hh.PointCount())])
                polys.append(Polygon(pts, holes).buffer(0))
            g = unary_union(polys)
            items[lname].append(("zone %s '%s'" % (z.GetNetname(), z.GetZoneName()), z.GetNetname(), g, False))

parts = {}
for ref in REFS:
    fp = board.FindFootprintByReference(ref)
    if fp is None:
        parts[ref] = None
        continue
    pos = fp.GetPosition()
    d = {"fpid": fp.GetFPIDAsString(), "value": fp.GetValue(), "pos": [round(pos.x * MM, 4), round(pos.y * MM, 4)],
         "rot": fp.GetOrientationDegrees(), "side": "B" if fp.IsFlipped() else "F",
         "attrs": {"smd": bool(fp.GetAttributes() & pcbnew.FP_SMD), "dnp": fp.IsDNP(), "exclude_bom": fp.IsExcludedFromBOM(),
                   "exclude_pos": fp.IsExcludedFromPosFiles()},
         "fields": {f.GetName(): f.GetText() for f in fp.GetFields() if f.GetName() not in ("Footprint", "Datasheet", "Description")},
         "pads": []}
    for pad in fp.Pads():
        c = pad.GetPosition()
        sz = pad.GetSize(pcbnew.F_Cu) if hasattr(pad, "GetSize") else None
        try:
            mm_ = pad.GetLocalSolderMaskMargin()
        except Exception:
            mm_ = None
        lname = "F.Cu" if pad.IsOnLayer(pcbnew.F_Cu) else "B.Cu"
        mine = pad_poly(pad, pcbnew.F_Cu if lname == "F.Cu" else pcbnew.B_Cu)
        best = None
        best_exp = None
        for desc, net, g, exposed in items[lname]:
            if net == pad.GetNetname() or desc == "pad %s.%s" % (ref, pad.GetNumber()):
                continue
            dist = mine.distance(g)
            if best is None or dist < best[0]:
                best = (dist, desc, net)
            if exposed and (best_exp is None or dist < best_exp[0]):
                best_exp = (dist, desc, net)
        d["pads"].append({"num": pad.GetNumber(), "net": pad.GetNetname(), "c": [round(c.x * MM, 4), round(c.y * MM, 4)],
                          "size": [round(sz.x * MM, 4), round(sz.y * MM, 4)] if sz else None,
                          "shape": pad.ShapeType() if hasattr(pad, 'ShapeType') else str(pad.GetShape()),
                          "mask_margin": mm_, "paste": pad.IsOnLayer(pcbnew.F_Paste) or pad.IsOnLayer(pcbnew.B_Paste),
                          "nearest_other_net_copper": [round(best[0], 4), best[1], best[2]] if best else None,
                          "nearest_other_net_exposed_pad": [round(best_exp[0], 4), best_exp[1], best_exp[2]] if best_exp else None})
    parts[ref] = d
out["parts"] = parts

# copper within 6 mm of U20's outline, per layer, by net
u20 = board.FindFootprintByReference("U20")
bb = u20.GetBoundingBox(False)
from shapely.geometry import box
win = box(bb.GetLeft() * MM - 6, bb.GetTop() * MM - 6, bb.GetRight() * MM + 6, bb.GetBottom() * MM + 6)
out["u20_bbox"] = [bb.GetLeft() * MM, bb.GetTop() * MM, bb.GetRight() * MM, bb.GetBottom() * MM]
near = {}
for lname, lst in items.items():
    nets = {}
    for desc, net, g, exposed in lst:
        if g.intersects(win):
            nets.setdefault(net, []).append(desc)
    near[lname] = {n: (v if len(v) < 12 else v[:12] + ["... %d more" % (len(v) - 12)]) for n, v in sorted(nets.items())}
out["near_u20"] = near

# the barrier band (y 48.25..51.75) under U20: what copper is in it, per layer, in U20's x span +- 6 mm
band = box(bb.GetLeft() * MM - 6, 48.25, bb.GetRight() * MM + 6, 51.75)
inband = {}
for lname, lst in items.items():
    hits = []
    for desc, net, g, exposed in lst:
        inter = g.intersection(band)
        if not inter.is_empty and inter.area > 1e-6:
            hits.append([desc, net, round(inter.area, 4), [round(v, 3) for v in inter.bounds]])
    inband[lname] = hits
out["band_under_u20"] = inband
json.dump(out, open(sys.argv[2], "w"), indent=1, default=str)
print("ok")
