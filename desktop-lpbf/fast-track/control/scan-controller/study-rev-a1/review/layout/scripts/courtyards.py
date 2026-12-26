#!/usr/bin/env python3
"""Courtyards: which footprints have none, and which pairs overlap.

    courtyards.py <board.kicad_pcb> <out.json>

A second way for KiCad's own courtyard test: each footprint's front courtyard is read with pcbnew and every pair is
intersected with shapely. A footprint with no courtyard is tested by the envelope of its pads instead.
Run with the system python3 (pcbnew).
"""
import sys, json
import pcbnew
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
b = pcbnew.LoadBoard(sys.argv[1])
IU = 1e6
res = {"no_courtyard": [], "overlaps": []}
polys = {}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    fp.BuildCourtyardCaches()
    c = fp.GetCourtyard(pcbnew.F_CrtYd)
    parts = []
    for i in range(c.OutlineCount()):
        o = c.Outline(i)
        pts = [(o.CPoint(j).x / IU, o.CPoint(j).y / IU) for j in range(o.PointCount())]
        if len(pts) >= 3:
            parts.append(Polygon(pts).buffer(0))
    padbox = None
    for p in fp.Pads():
        bb = p.GetBoundingBox()
        pb = box(bb.GetLeft() / IU, bb.GetTop() / IU, bb.GetRight() / IU, bb.GetBottom() / IU)
        padbox = pb if padbox is None else padbox.union(pb)
    if not parts:
        res["no_courtyard"].append(ref)
        polys[ref] = (None, padbox)
    else:
        polys[ref] = (unary_union(parts), padbox)
refs = sorted(polys)
for i, a in enumerate(refs):
    ca, pa = polys[a]
    for bref in refs[i + 1:]:
        cb, pb = polys[bref]
        if ca is not None and cb is not None:
            inter = ca.intersection(cb).area
            if inter > 1e-6:
                res["overlaps"].append({"a": a, "b": bref, "area_mm2": round(inter, 4), "kind": "courtyards"})
        else:
            # one has no courtyard: use its pads' envelope (the body is at least that large)
            ga = ca if ca is not None else (pa.envelope if pa is not None else None)
            gb = cb if cb is not None else (pb.envelope if pb is not None else None)
            if ga is None or gb is None:
                continue
            inter = ga.intersection(gb).area
            if inter > 1e-6:
                res["overlaps"].append({"a": a, "b": bref, "area_mm2": round(inter, 4), "kind": "pad envelope of the one without a courtyard"})
res["footprints"] = len(refs)
json.dump(res, open(sys.argv[2], "w"), indent=1)
print(len(refs), "footprints; no courtyard:", res["no_courtyard"])
print("overlaps:", len(res["overlaps"]))
for o in res["overlaps"][:40]:
    print(o)
