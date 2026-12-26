#!/usr/bin/env python3
"""Adversarial pass 1 (round 6): silkscreen references near the changed parts, U20's pin-1 mark, probe points.

Usage: python3 silk_probe.py BOARD.kicad_pcb OUT.json
For each reference text in the window around U20 and U27: its box, the gap from its drawn strokes to its own part
(pads and fab outline) and to the nearest other part, and anything fitted that covers it (other parts' pads, courtyards
of fitted parts). For U20: where the pin-1 mark is drawn and what is over it. For each bench node: test points and pads.
"""
import json
import sys

import pcbnew
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

MM = 1e-6
b = pcbnew.LoadBoard(sys.argv[1])
F_SILK, F_FAB, F_CRT, F_CU = pcbnew.F_SilkS, pcbnew.F_Fab, pcbnew.F_CrtYd, pcbnew.F_Cu


def polys(sps):
    out = []
    for i in range(sps.OutlineCount()):
        o = sps.Outline(i)
        ext = [(o.CPoint(j).x * MM, o.CPoint(j).y * MM) for j in range(o.PointCount())]
        if len(ext) >= 3:
            out.append(Polygon(ext))
    return out


def text_shape(t):
    sps = pcbnew.SHAPE_POLY_SET()
    t.TransformTextToPolySet(sps, 0, 2000, pcbnew.ERROR_INSIDE)
    ps = polys(sps)
    return unary_union(ps) if ps else None


def shape_geom(s):
    sps = pcbnew.SHAPE_POLY_SET()
    try:
        s.TransformShapeToPolygon(sps, s.GetLayer(), 0, 2000, pcbnew.ERROR_INSIDE)
    except Exception:
        return None
    ps = polys(sps)
    return unary_union(ps) if ps else None


parts = {}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    pads = []
    for p in fp.Pads():
        sps = pcbnew.SHAPE_POLY_SET()
        lay = F_CU if p.IsOnLayer(F_CU) else pcbnew.B_Cu
        p.TransformShapeToPolygon(sps, lay, 0, 2000, pcbnew.ERROR_INSIDE)
        pads += polys(sps)
    fab, crt, silk = [], [], []
    for g in fp.GraphicalItems():
        if g.GetClass() != "PCB_SHAPE":
            continue
        geo = shape_geom(g)
        if geo is None:
            continue
        if g.GetLayer() == F_FAB:
            fab.append(geo)
        elif g.GetLayer() == F_CRT:
            crt.append(geo)
        elif g.GetLayer() == F_SILK:
            silk.append((geo, g.GetShape(), g.IsFilled() if hasattr(g, "IsFilled") else None))
    fitted = not (fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_POS_FILES) and not fp.IsDNP()
    body = unary_union(pads + fab) if pads or fab else None
    parts[ref] = {"fp": fp, "pads": unary_union(pads) if pads else None, "fab": unary_union(fab).convex_hull if fab else None,
                  "body": body, "crt": unary_union(crt).convex_hull if crt else None, "silk": silk, "fitted": fitted}

res = {"refs": [], "u20": {}, "nodes": {}}
WINS = [box(94.0, 37.0, 110.0, 62.0), box(79.0, 74.0, 92.0, 87.0)]
for ref, p in sorted(parts.items()):
    fp = p["fp"]
    t = fp.Reference()
    pos = t.GetPosition()
    if not any(w.contains(Point(fp.GetPosition().x * MM, fp.GetPosition().y * MM)) for w in WINS):
        continue
    if t.GetLayer() != F_SILK or not t.IsVisible():
        res["refs"].append({"ref": ref, "printed": False})
        continue
    g = text_shape(t)
    own = p["body"]
    d_own = round(g.distance(own), 3) if own is not None else None
    near = sorted(((round(g.distance(q["body"]), 3), r) for r, q in parts.items() if r != ref and q["body"] is not None))[:2]
    over = [r for r, q in parts.items() if r != ref and q["fitted"] and q["fab"] is not None and g.intersects(q["fab"])]
    on_pads = [r for r, q in parts.items() if q["pads"] is not None and g.distance(q["pads"]) < 0.1]
    bb = g.bounds
    res["refs"].append({"ref": ref, "printed": True, "text_box": [round(v, 2) for v in bb],
                        "height_mm": round(t.GetTextSize().y * MM, 2), "stroke_mm": round(t.GetTextThickness() * MM, 2),
                        "gap_to_own_part_mm": d_own, "nearest_other_parts": near,
                        "nearer_to_another_part": bool(near and d_own is not None and near[0][0] < d_own),
                        "under_a_fitted_body": over, "within_0.1mm_of_pads_of": on_pads})

u = parts["U20"]
fp = u["fp"]
pad1 = [p for p in fp.Pads() if p.GetNumber() == "1"][0]
res["u20"]["pad1_at"] = (round(pad1.GetPosition().x * MM, 3), round(pad1.GetPosition().y * MM, 3))
res["u20"]["orientation_deg"] = fp.GetOrientationDegrees()
res["u20"]["fab_body_box"] = [round(v, 3) for v in u["fab"].bounds]
marks = []
for geo, shape, filled in u["silk"]:
    bb = [round(v, 3) for v in geo.bounds]
    cov = [r for r, q in parts.items() if r != "U20" and q["fitted"] and q["body"] is not None and geo.intersects(q["body"])]
    marks.append({"box": bb, "area_mm2": round(geo.area, 3), "gap_to_pad1_mm": round(geo.distance(Point(*res["u20"]["pad1_at"]).buffer(0.01)), 3),
                  "inside_u20_body_outline": bool(u["fab"].contains(geo)), "touches_fitted_parts": cov})
res["u20"]["silk_items"] = marks

NODES = ["GATE_FINAL", "GATE_IN", "GATE_ISO_OUT", "GATE_L", "NARM", "GATE_DRV_L", "GATE_OUT", "+12V_L", "+5V_L", "+3V3", "GND_L", "GND",
         "ARM", "GATE_REQ"]
for n in NODES:
    tps, pads = [], []
    for ref, p in parts.items():
        for pad in p["fp"].Pads():
            if pad.GetNetname().rsplit("/", 1)[-1] != n:
                continue
            pos = pad.GetPosition()
            rec = f"{ref}.{pad.GetNumber()} ({pos.x*MM:.2f},{pos.y*MM:.2f}) {p['fp'].GetValue()}"
            (tps if ref.startswith("TP") else pads).append(rec)
    res["nodes"][n] = {"test_points": sorted(tps), "pads": sorted(pads) if len(pads) <= 14 else sorted(pads)[:14] + [f"... {len(pads)} pads"]}
json.dump(res, open(sys.argv[2], "w"), indent=1)
for r in res["refs"]:
    print(r)
print(json.dumps(res["u20"], indent=1))
for n, v in res["nodes"].items():
    print(n, "| TP:", v["test_points"], "| pads:", v["pads"][:14])
