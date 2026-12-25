#!/usr/bin/env python3
"""Test and repair access on a KiCad board: silkscreen that will not print or cannot be read, test points, tall neighbors.

    python3 test_repair.py board.kicad_pcb out.json

Silkscreen: each reference text's box against pad openings (JLCPCB removes silkscreen within 0.15 mm of a pad
opening), against other reference texts, and against other parts' bodies (courtyards), which hide it once fitted.
Test points: net, label printed beside it, and clearance to the nearest other exposed copper for a probe.
"""
import collections
import json
import sys

import pcbnew
from shapely.geometry import box, Point
from shapely import STRtree

mm = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
out = {}


def bb(item):
    r = item.GetBoundingBox()
    return box(mm(r.GetLeft()), mm(r.GetTop()), mm(r.GetRight()), mm(r.GetBottom()))


def text_box(t):
    # the text's own box (not rotated bounding box of the whole footprint)
    r = t.GetBoundingBox()
    return box(mm(r.GetLeft()), mm(r.GetTop()), mm(r.GetRight()), mm(r.GetBottom()))


fps = sorted(b.GetFootprints(), key=lambda f: f.GetReference())
pads = []
for f in fps:
    for p in f.Pads():
        if p.IsOnLayer(pcbnew.F_Mask) or p.IsOnLayer(pcbnew.F_Cu) and p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
            pads.append((f.GetReference(), p.GetNumber(), p.GetNetname(), bb(p)))
ptree = STRtree([p[3] for p in pads])
court = {}
for f in fps:
    c = f.GetCourtyard(pcbnew.F_CrtYd)
    if c.OutlineCount():
        r = c.BBox()
        court[f.GetReference()] = box(mm(r.GetLeft()), mm(r.GetTop()), mm(r.GetRight()), mm(r.GetBottom()))
refs = {}
for f in fps:
    t = f.Reference()
    if t.IsVisible() and t.GetLayer() == pcbnew.F_SilkS:
        refs[f.GetReference()] = text_box(t)
names = list(refs)
rtree = STRtree([refs[n] for n in names])
ctree_names = list(court)
ctree = STRtree([court[n] for n in ctree_names])
rows = []
for n in names:
    g = refs[n]
    lost = 0.0
    onpads = []
    for i in ptree.query(g.buffer(0.15), predicate="intersects").tolist():
        a = g.intersection(pads[i][3].buffer(0.15)).area
        if a > 0.01:
            lost += a
            onpads.append(f"{pads[i][0]}.{pads[i][1]}")
    over_text = [names[i] for i in rtree.query(g, predicate="intersects").tolist() if names[i] != n and g.intersection(refs[names[i]]).area > 0.05]
    under_body = [(ctree_names[i], round(g.intersection(court[ctree_names[i]]).area / g.area, 2)) for i in ctree.query(g, predicate="intersects").tolist()
                  if ctree_names[i] != n and g.intersection(court[ctree_names[i]]).area / g.area > 0.2]
    if lost / g.area > 0.15 or over_text or under_body:
        rows.append({"ref": n, "text_at": [round(g.centroid.x, 2), round(g.centroid.y, 2)], "share_removed_near_pads": round(min(lost / g.area, 1.0), 2),
                     "pads": sorted(set(onpads))[:6], "overlaps_text_of": over_text, "under_body_of": under_body})
out["reference_texts"] = len(names)
out["hard_to_read"] = sorted(rows, key=lambda r: -(r["share_removed_near_pads"] + (1 if r["overlaps_text_of"] else 0) + (1 if r["under_body_of"] else 0)))
out["counts"] = {"more_than_half_removed_near_pads": sum(r["share_removed_near_pads"] > 0.5 for r in rows),
                 "15_to_50_pct_removed": sum(0.15 < r["share_removed_near_pads"] <= 0.5 for r in rows),
                 "overlapping_another_reference": sum(bool(r["overlaps_text_of"]) for r in rows),
                 "under_another_parts_body": sum(bool(r["under_body_of"]) for r in rows)}

# other silkscreen text on the board and in footprints (labels a person at the bench can read)
labels = []
for g in b.GetDrawings():
    if g.GetClass() == "PCB_TEXT" and g.GetLayer() == pcbnew.F_SilkS:
        labels.append({"text": g.GetText(), "at": [round(mm(g.GetPosition().x), 1), round(mm(g.GetPosition().y), 1)], "h": round(mm(g.GetTextHeight()), 2), "w": round(mm(g.GetTextThickness()), 2)})
for f in fps:
    for g in f.GraphicalItems():
        if g.GetClass() == "PCB_TEXT" and g.GetLayer() == pcbnew.F_SilkS:
            labels.append({"text": g.GetText(), "of": f.GetReference(), "at": [round(mm(g.GetPosition().x), 1), round(mm(g.GetPosition().y), 1)], "h": round(mm(g.GetTextHeight()), 2), "w": round(mm(g.GetTextThickness()), 2)})
out["silkscreen_labels"] = labels

# test points
tps = []
for f in fps:
    if not f.GetReference().startswith("TP"):
        continue
    p = list(f.Pads())[0]
    g = bb(p)
    near = min(((g.distance(q[3]), f"{q[0]}.{q[1]} ({q[2]})") for q in pads if q[0] != f.GetReference()), default=(None, None))
    lab = [l["text"] for l in labels if abs(l["at"][0] - mm(f.GetPosition().x)) < 4 and abs(l["at"][1] - mm(f.GetPosition().y)) < 3]
    r = next((x for x in rows if x["ref"] == f.GetReference()), None)
    tps.append({"ref": f.GetReference(), "name_in_design": f.GetValue(), "net": p.GetNetname(), "at": [round(mm(f.GetPosition().x), 1), round(mm(f.GetPosition().y), 1)],
                "pad_mm": round(mm(p.GetSize().x), 2), "nearest_other_pad_mm": round(near[0], 2), "nearest_other_pad": near[1],
                "name_printed_nearby": lab, "reference_text_problem": r})
out["test_points"] = sorted(tps, key=lambda t: int(t["ref"][2:]))
nets_tp = {t["net"] for t in tps}
allnets = collections.Counter(p[2] for p in pads if p[2] and not p[2].startswith("unconnected"))
out["nets_total"] = len(allnets)
out["nets_with_test_point"] = len(nets_tp)
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps(out["counts"]), "| reference texts", len(names), "| labels", len(labels), "| test points", len(tps), "with a printed name nearby:", sum(bool(t["name_printed_nearby"]) for t in tps))
for r in out["hard_to_read"][:40]:
    print("  ", r)
print("labels:", [(l["text"], l.get("of", ""), l["h"]) for l in labels])
