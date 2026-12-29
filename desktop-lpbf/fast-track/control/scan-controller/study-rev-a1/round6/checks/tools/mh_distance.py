#!/usr/bin/env python3
"""Mounting holes: the smallest distance from each mounting pad to tracks, vias, pours and pads of other nets, per layer.

    python3 mh_distance.py <board.kicad_pcb> <out.json> [limit mm, default 0.5]

For every footprint whose reference starts with MH, the mounting pad is its largest pad (6.4 mm here), taken as a
true circle on every copper layer. For each copper layer and each kind of copper (track, via, pour, pad of another
footprint) the script gives the smallest gap to copper that is not on the pad's own net, the net and where it is,
and lists every item closer than the limit. Read with pcbnew straight from the board file: tracks as their center
line and width, vias as circles of their size on that layer, pours as their filled polygons (holes included), other
footprints' pads as KiCad's own pad outlines.

review/layout/scripts/mounting_holes.py gives one number per layer (the nearest copper of any kind) from the board
dump with pads as boxes; this one keeps the kinds apart, so that "the pour is 0.30 mm away" and "a track is 0.33 mm
away" are two rows. Run with the system python3 (pcbnew, shapely).
"""
import json
import sys

import pcbnew
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points

LIMIT = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
mm = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
CU = [l for l in b.GetEnabledLayers().Seq() if pcbnew.IsCopperLayer(l)]
CU.sort(key=lambda l: (l == pcbnew.B_Cu, l != pcbnew.F_Cu, l))      # front, inner layers in order, back
name = b.GetLayerName


def poly_of(ps):
    """shapely polygons of a SHAPE_POLY_SET."""
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        pts = [(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]
        holes = []
        for h in range(ps.HoleCount(i)):
            ho = ps.Hole(i, h)
            holes.append([(mm(ho.CPoint(k).x), mm(ho.CPoint(k).y)) for k in range(ho.PointCount())])
        if len(pts) >= 3:
            g = Polygon(pts, holes)
            out.append(g if g.is_valid else g.buffer(0))
    return out


# copper per layer: (kind, net, geometry, extra radius to subtract, label)
cop = {l: [] for l in CU}
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        c = Point(mm(t.GetPosition().x), mm(t.GetPosition().y))
        for l in CU:
            if t.IsOnLayer(l):
                cop[l].append(("via", t.GetNetname(), c, mm(t.GetWidth(l)) / 2, "via"))
    elif t.GetClass() == "PCB_ARC":
        ps = pcbnew.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(ps, t.GetLayer(), 0, 2000, pcbnew.ERROR_INSIDE)
        for g in poly_of(ps):
            cop[t.GetLayer()].append(("track", t.GetNetname(), g, 0.0, "arc"))
    else:
        g = LineString([(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))])
        cop[t.GetLayer()].append(("track", t.GetNetname(), g, mm(t.GetWidth()) / 2, "track %.2f mm" % mm(t.GetWidth())))
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    for l in z.GetLayerSet().Seq():
        if l in cop and z.HasFilledPolysForLayer(l):
            for g in poly_of(z.GetFilledPolysList(l)):
                cop[l].append(("pour", z.GetNetname(), g, 0.0, "pour"))
for f in b.GetFootprints():
    if f.GetReference().startswith("MH"):
        continue
    for p in f.Pads():
        for l in CU:
            if p.IsOnLayer(l):
                ps = pcbnew.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(ps, l, 0, 2000, pcbnew.ERROR_INSIDE)
                for g in poly_of(ps):
                    cop[l].append(("pad", p.GetNetname(), g, 0.0, "pad %s.%s" % (f.GetReference(), p.GetNumber())))

holes = []
for f in sorted(b.GetFootprints(), key=lambda q: q.GetReference()):
    if not f.GetReference().startswith("MH"):
        continue
    big = max(f.Pads(), key=lambda p: p.GetSize().x)
    c = Point(mm(big.GetPosition().x), mm(big.GetPosition().y))
    r = mm(big.GetSize().x) / 2
    net = big.GetNetname()
    row = {"ref": f.GetReference(), "at": [round(c.x, 3), round(c.y, 3)], "net": "" if net.startswith("unconnected-") else net,
           "pad_diameter_mm": round(2 * r, 3), "hole_mm": round(mm(big.GetDrillSize().x), 3), "layers": {}, "closer_than_limit": []}
    for l in CU:
        best = {}
        for kind, n, g, extra, label in cop[l]:
            if n == net:
                continue
            d = c.distance(g) - extra - r
            if d > 3.0:
                continue
            if kind not in best or d < best[kind][0]:
                best[kind] = (d, n, g, label)
            if round(d, 3) < LIMIT:          # the same rounding as the gap that is reported, so count and number agree
                row["closer_than_limit"].append({"layer": name(l), "kind": kind, "what": label, "net": n, "gap_mm": round(d, 3)})
        row["layers"][name(l)] = {}
        for kind in ("track", "via", "pour", "pad"):
            if kind in best:
                d, n, g, label = best[kind]
                p0 = nearest_points(g, c)[0]
                row["layers"][name(l)][kind] = {"gap_mm": round(d, 3), "net": n, "what": label, "at": [round(p0.x, 2), round(p0.y, 2)]}
            else:
                row["layers"][name(l)][kind] = {"gap_mm": None, "note": "none within 3 mm"}
    row["closer_than_limit"].sort(key=lambda q: q["gap_mm"])
    holes.append(row)


def smallest(kind):
    vals = [(v[kind]["gap_mm"], h["ref"], l, v[kind].get("net")) for h in holes for l, v in h["layers"].items() if v[kind]["gap_mm"] is not None]
    if not vals:
        return None
    d, ref, l, n = min(vals)
    return {"gap_mm": d, "hole": ref, "layer": l, "net": n}


out = {"limit_mm": LIMIT, "holes": holes,
       "smallest": {k: smallest(k) for k in ("track", "via", "pour", "pad")},
       "items_closer_than_limit": {k: sum(1 for h in holes for q in h["closer_than_limit"] if q["kind"] == k) for k in ("track", "via", "pour", "pad")}}
json.dump(out, open(sys.argv[2], "w"), indent=1)
for h in holes:
    print(h["ref"], h["at"], h["net"] or "(no net)")
    for l, v in h["layers"].items():
        print("   %-7s" % l, " | ".join("%s %s%s" % (k, v[k]["gap_mm"], " " + v[k]["net"] if v[k].get("net") else "") for k in ("track", "via", "pour", "pad")))
print("smallest:", out["smallest"])
print("closer than", LIMIT, "mm:", out["items_closer_than_limit"])
