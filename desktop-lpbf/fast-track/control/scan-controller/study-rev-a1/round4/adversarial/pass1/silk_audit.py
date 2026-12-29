#!/usr/bin/python3
"""Silkscreen audit of one board, from the board file only. Usage: silk_audit.py board.kicad_pcb tag"""
import json
import math
import sys

import pcbnew

MM = 1e6
path, tag = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(path)
FS, BS = pcbnew.F_SilkS, pcbnew.B_SilkS


def ink(t):
    ps = pcbnew.SHAPE_POLY_SET()
    t.TransformTextToPolySet(ps, 0, 2000, pcbnew.ERROR_INSIDE)
    ps.Simplify()
    return ps


def bbox_of(ps):
    bb = ps.BBox()
    return (bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM)


def rect_poly(x0, y0, x1, y1):
    ps = pcbnew.SHAPE_POLY_SET()
    ps.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        ps.Append(int(x * MM), int(y * MM))
    return ps


def circle_poly(cx, cy, r, n=48):
    ps = pcbnew.SHAPE_POLY_SET()
    ps.NewOutline()
    for i in range(n):
        a = 2 * math.pi * i / n
        ps.Append(int((cx + r * math.cos(a)) * MM), int((cy + r * math.sin(a)) * MM))
    return ps


def inter_area(a, c):
    x = pcbnew.SHAPE_POLY_SET(a)
    x.BooleanIntersection(c)
    return x.Area() / MM / MM


def poly_dist(a, c):
    """min distance between two poly sets (mm); 0 if they touch"""
    if inter_area(a, c) > 0:
        return 0.0
    best = 1e9
    for i in range(a.OutlineCount()):
        ol = a.Outline(i)
        for j in range(ol.PointCount()):
            p = ol.CPoint(j)
            for k in range(c.OutlineCount()):
                oc = c.Outline(k)
                n = oc.PointCount()
                for m in range(n):
                    d = pcbnew.SEG(oc.CPoint(m), oc.CPoint((m + 1) % n)).Distance(p)
                    best = min(best, d)
    for k in range(c.OutlineCount()):
        oc = c.Outline(k)
        for m in range(oc.PointCount()):
            p = oc.CPoint(m)
            for i in range(a.OutlineCount()):
                ol = a.Outline(i)
                n = ol.PointCount()
                for j in range(n):
                    d = pcbnew.SEG(ol.CPoint(j), ol.CPoint((j + 1) % n)).Distance(p)
                    best = min(best, d)
    return best / MM


# ---- pads, holes, bodies
pads = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        on_f = p.IsOnLayer(pcbnew.F_Mask) or p.IsOnLayer(pcbnew.F_Cu)
        ps = pcbnew.SHAPE_POLY_SET()
        lay = pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
        p.TransformShapeToPolygon(ps, lay, 0, 2000, pcbnew.ERROR_INSIDE)
        ds = p.GetDrillSize()
        pads.append(dict(ref=fp.GetReference(), num=p.GetNumber(), net=p.GetNetname(),
                         x=p.GetPosition().x / MM, y=p.GetPosition().y / MM, poly=ps,
                         front=p.IsOnLayer(pcbnew.F_Cu), back=p.IsOnLayer(pcbnew.B_Cu),
                         fmask=p.IsOnLayer(pcbnew.F_Mask), drill=max(ds.x, ds.y) / MM, bb=bbox_of(ps)))
vias = [(t.GetPosition().x / MM, t.GetPosition().y / MM, t.GetDrillValue() / MM, t.GetWidth(pcbnew.F_Cu) / MM)
        for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]

bodies = {}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    xs, ys = [], []
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.F_Fab and g.GetClass() == "PCB_SHAPE":
            bb = g.GetBoundingBox()
            xs += [bb.GetLeft() / MM, bb.GetRight() / MM]
            ys += [bb.GetTop() / MM, bb.GetBottom() / MM]
    fitted = not fp.IsDNP() and not ref.startswith(("TP", "MH"))
    if xs:
        bodies[ref] = dict(bb=(min(xs), min(ys), max(xs), max(ys)), fitted=fitted, dnp=fp.IsDNP(), layer=fp.GetLayer())

edge = b.GetBoardEdgesBoundingBox()
outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline)

# ---- texts: board-level + footprint reference/other silk texts
texts = []
for g in b.GetDrawings():
    if g.GetClass() == "PCB_TEXT" and g.GetLayer() in (FS, BS):
        texts.append(("board", "", g))
for fp in b.GetFootprints():
    for f in fp.GetFields():
        if f.IsVisible() and f.GetLayer() in (FS, BS) and f.GetText():
            texts.append(("field:" + f.GetName(), fp.GetReference(), f))
    for g in fp.GraphicalItems():
        if g.GetClass() == "PCB_TEXT" and g.GetLayer() in (FS, BS) and g.IsVisible():
            texts.append(("fptext", fp.GetReference(), g))

rows = []
for kind, owner, t in texts:
    ps = ink(t)
    if ps.OutlineCount() == 0:
        continue
    bb = bbox_of(ps)
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    area = ps.Area() / MM / MM
    r = dict(kind=kind, owner=owner, text=t.GetText() if kind == "board" else t.GetShownText(False),
             layer=b.GetLayerName(t.GetLayer()), pos=[t.GetPosition().x / MM, t.GetPosition().y / MM],
             h=t.GetTextHeight() / MM, w=t.GetTextWidth() / MM, th=t.GetTextThickness() / MM,
             ang=t.GetTextAngleDegrees(), mirror=bool(t.IsMirrored()), bb=[round(v, 3) for v in bb],
             c=[round(cx, 3), round(cy, 3)], area=round(area, 4), hits=[])
    front = t.GetLayer() == FS
    # pads (exposed copper on the text's side) and holes
    for p in pads:
        if not (p["front"] if front else p["back"]):
            continue
        pb = p["bb"]
        if pb[2] < bb[0] - 0.01 or pb[0] > bb[2] + 0.01 or pb[3] < bb[1] - 0.01 or pb[1] > bb[3] + 0.01:
            continue
        a = inter_area(ps, p["poly"])
        if a > 0:
            r["hits"].append(("pad", f"{p['ref']}.{p['num']}", p["net"], round(a, 4)))
        if p["drill"] > 0:
            a = inter_area(ps, circle_poly(p["x"], p["y"], p["drill"] / 2))
            if a > 0:
                r["hits"].append(("hole", f"{p['ref']}.{p['num']}", p["net"], round(a, 4)))
    for vx, vy, vd, vw in vias:
        if bb[0] - vw / 2 <= vx <= bb[2] + vw / 2 and bb[1] - vw / 2 <= vy <= bb[3] + vw / 2:
            a = inter_area(ps, circle_poly(vx, vy, vd / 2))
            if a > 0:
                r["hits"].append(("via hole", f"({vx:.2f},{vy:.2f})", "", round(a, 4)))
    # bodies of fitted parts on the same side
    for ref, bd in bodies.items():
        if not bd["fitted"] or (bd["layer"] == pcbnew.F_Cu) != front:
            continue
        q = bd["bb"]
        if q[2] < bb[0] or q[0] > bb[2] or q[3] < bb[1] or q[1] > bb[3]:
            continue
        a = inter_area(ps, rect_poly(*q))
        if a > 0:
            r["hits"].append(("body", ref, "own" if ref == owner else "", round(a / area, 3)))
    # outside the board outline
    x = pcbnew.SHAPE_POLY_SET(ps)
    x.BooleanSubtract(outline)
    if x.Area() > 0:
        r["hits"].append(("off board", "", "", round(x.Area() / MM / MM / area, 3)))
    rows.append(r)

json.dump(rows, open(f"{tag}_texts.json", "w"), indent=0)

print(f"== {tag}: {len(rows)} silk texts with ink ({sum(1 for r in rows if r['kind']=='board')} board-level, "
      f"{sum(1 for r in rows if r['kind']!='board')} footprint)")
from collections import Counter
print("layers:", Counter(r["layer"] for r in rows))
print("sizes (h, th) board-level:", Counter((r["h"], r["th"]) for r in rows if r["kind"] == "board"))
print("sizes (h, th) footprint:", Counter((r["h"], r["th"]) for r in rows if r["kind"] != "board"))
print("mirrored:", [(r["owner"], r["text"], r["layer"]) for r in rows if r["mirror"] != (r["layer"] == "B.Silkscreen")])
print("-- texts with ink on a pad, a hole, a fitted body (share of ink), or off the board")
for r in rows:
    hits = [h for h in r["hits"] if not (h[0] == "body" and h[3] < 0.05)]
    if hits:
        print(f"  {r['kind']:14s} {r['owner']:5s} {r['text']!r:32s} bb {r['bb']} h{r['h']} : {hits}")
