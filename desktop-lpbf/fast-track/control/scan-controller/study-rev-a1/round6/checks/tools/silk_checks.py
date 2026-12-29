#!/usr/bin/env python3
"""Silkscreen: text sizes against the fabricator's minimum, texts that collide, and silkscreen that a solder-mask
opening will clip. Counts are exact (KiCad's DRC report stops at 199 per kind).

    python3 silk_checks.py <board.kicad_pcb> <out.json> [min height mm, 1.0] [min stroke mm, 0.15] [pad clearance mm, 0.15]

Read with pcbnew from the board file. A "text" is every visible text on a silkscreen layer: footprint reference and
value fields, other footprint texts, and board texts. A "stroke" is every other silkscreen drawing: the lines, arcs,
circles, rectangles and polygons of footprint outlines and of the board. Each text is turned into the outline of its
drawn strokes with KiCad's own TransformTextToPolySet, each drawing with TransformShapeToPolygon, and each solder-mask
opening is the pad's own shape grown by its mask expansion (plus any drawing on a mask layer).

  sizes      texts lower than the minimum height, and texts drawn with a thinner line than the minimum
  boxes      texts whose bounding box overlaps another text's box by more than 0.05 mm2 (same side)
  touching   texts whose drawn strokes touch another text's strokes; texts whose strokes cross a silkscreen drawing
  clipped    texts and strokes that lie partly in a mask opening: the plot (--subtract-soldermask) cuts that part
             away. Also those within the pad clearance of an opening, which JLCPCB removes as well
Second ways, in the same results folder: KiCad's own tests (drc.json: silk_over_copper, which is "silkscreen clipped
by solder mask"; silk_overlap_kicad.json; silk_text_drc.json) and review/layout/scripts/test_repair.py.
"""
import collections
import json
import sys

import pcbnew
from shapely import STRtree
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

MIN_H = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
MIN_W = float(sys.argv[4]) if len(sys.argv) > 4 else 0.15
PAD_CLR = float(sys.argv[5]) if len(sys.argv) > 5 else 0.15
EPS = 1e-6
mm = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
SIDES = {pcbnew.F_SilkS: ("front", pcbnew.F_Mask, pcbnew.F_Cu), pcbnew.B_SilkS: ("back", pcbnew.B_Mask, pcbnew.B_Cu)}
MAXERR = 2000  # nm


def polys(ps):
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
            g = g if g.is_valid else g.buffer(0)
            if not g.is_empty:
                out.append(g)
    return unary_union(out) if out else None


def bbox(item):
    r = item.GetBoundingBox()
    return box(mm(r.GetLeft()), mm(r.GetTop()), mm(r.GetRight()), mm(r.GetBottom()))


texts, strokes = [], []


def add_text(t, owner, kind):
    if t.GetLayer() not in SIDES or not t.IsVisible() or not t.GetText().strip():
        return
    ps = pcbnew.SHAPE_POLY_SET()
    t.TransformTextToPolySet(ps, 0, MAXERR, pcbnew.ERROR_INSIDE)
    g = polys(ps)
    if g is None:
        return
    texts.append({"text": t.GetShownText(True) if hasattr(t, "GetShownText") else t.GetText(), "of": owner, "kind": kind,
                  "side": SIDES[t.GetLayer()][0], "h": round(mm(t.GetTextHeight()), 4), "w": round(mm(t.GetTextWidth()), 4),
                  "stroke": round(mm(t.GetTextThickness()), 4), "at": [round(mm(t.GetPosition().x), 2), round(mm(t.GetPosition().y), 2)],
                  "geom": g, "box": bbox(t)})


def add_shape(s, owner):
    if s.GetLayer() not in SIDES:
        return
    ps = pcbnew.SHAPE_POLY_SET()
    s.TransformShapeToPolygon(ps, s.GetLayer(), 0, MAXERR, pcbnew.ERROR_INSIDE)
    g = polys(ps)
    if g is None:
        return
    strokes.append({"of": owner, "side": SIDES[s.GetLayer()][0], "width": round(mm(s.GetWidth()), 4), "geom": g,
                    "at": [round(g.centroid.x, 2), round(g.centroid.y, 2)]})


openings = {"front": [], "back": []}
for f in b.GetFootprints():
    ref = f.GetReference()
    for fld in f.GetFields():
        add_text(fld, ref, "reference" if fld.GetName() == "Reference" else "value" if fld.GetName() == "Value" else "field")
    for g in f.GraphicalItems():
        if g.GetClass() == "PCB_TEXT":
            add_text(g, ref, "footprint text")
        elif g.GetClass() == "PCB_SHAPE":
            add_shape(g, ref)
            for side, mask, cu in SIDES.values():
                if g.GetLayer() == mask:
                    ps = pcbnew.SHAPE_POLY_SET()
                    g.TransformShapeToPolygon(ps, mask, 0, MAXERR, pcbnew.ERROR_OUTSIDE)
                    q = polys(ps)
                    if q is not None:
                        openings[side].append((q, "%s mask drawing" % ref))
    for p in f.Pads():
        for side, mask, cu in SIDES.values():
            if not p.IsOnLayer(mask):
                continue
            ps = pcbnew.SHAPE_POLY_SET()
            try:
                exp = p.GetSolderMaskExpansion(cu)
            except TypeError:
                exp = p.GetSolderMaskExpansion()
            p.TransformShapeToPolygon(ps, cu, exp, MAXERR, pcbnew.ERROR_OUTSIDE)
            q = polys(ps)
            if q is not None:
                openings[side].append((q, "%s.%s" % (ref, p.GetNumber())))
for g in b.GetDrawings():
    if g.GetClass() == "PCB_TEXT":
        add_text(g, "board", "board text")
    elif g.GetClass() == "PCB_SHAPE":
        add_shape(g, "board")
        for side, mask, cu in SIDES.values():
            if g.GetLayer() == mask:
                ps = pcbnew.SHAPE_POLY_SET()
                g.TransformShapeToPolygon(ps, mask, 0, MAXERR, pcbnew.ERROR_OUTSIDE)
                q = polys(ps)
                if q is not None:
                    openings[side].append((q, "board mask drawing"))
for t in b.GetTracks():                      # a via that is not tented is a mask opening too
    if t.GetClass() == "PCB_VIA":
        for side, mask, cu in SIDES.values():
            if t.IsOnLayer(mask):
                ps = pcbnew.SHAPE_POLY_SET()
                t.TransformShapeToPolygon(ps, cu, 0, MAXERR, pcbnew.ERROR_OUTSIDE)
                q = polys(ps)
                if q is not None:
                    openings[side].append((q, "via"))

otree = {s: (STRtree([o[0] for o in v]) if v else None) for s, v in openings.items()}


def against_openings(g, side):
    """(area inside an opening, area within PAD_CLR of one, names of the openings touched)."""
    tree = otree[side]
    if tree is None:
        return 0.0, 0.0, []
    idx = tree.query(g.buffer(PAD_CLR), predicate="intersects").tolist()
    if not idx:
        return 0.0, 0.0, []
    near = unary_union([openings[side][i][0] for i in idx])
    inside = g.intersection(near).area
    within = g.intersection(near.buffer(PAD_CLR)).area
    return inside, within, sorted({openings[side][i][1] for i in idx if openings[side][i][0].distance(g) < PAD_CLR})


def label(t):
    return {"text": t["text"], "of": t["of"], "kind": t["kind"], "side": t["side"], "at": t["at"]}


out = {"limits": {"min_text_height_mm": MIN_H, "min_text_stroke_mm": MIN_W, "pad_clearance_mm": PAD_CLR},
       "texts": len(texts), "texts_by_kind": dict(collections.Counter(t["kind"] for t in texts)),
       "texts_by_side": dict(collections.Counter(t["side"] for t in texts)),
       "strokes": len(strokes), "mask_openings": {s: len(v) for s, v in openings.items()}}

# ---- sizes
low = [t for t in texts if t["h"] < MIN_H - EPS]
thin = [t for t in texts if t["stroke"] < MIN_W - EPS]
out["sizes"] = {"texts_under_min_height": len(low), "texts_under_min_stroke": len(thin),
                "smallest_height_mm": min((t["h"] for t in texts), default=None),
                "smallest_stroke_mm": min((t["stroke"] for t in texts), default=None),
                "by_height_and_stroke": {"%g mm high, %g mm stroke" % k: n for k, n in
                                         sorted(collections.Counter((t["h"], t["stroke"]) for t in texts).items())},
                "under_min_height": [dict(label(t), h=t["h"]) for t in low][:400],
                "under_min_stroke": [dict(label(t), stroke=t["stroke"]) for t in thin][:400]}

# ---- text against text
box_pairs, touch_pairs = [], []
for side in ("front", "back"):
    ts = [t for t in texts if t["side"] == side]
    if not ts:
        continue
    tree = STRtree([t["box"] for t in ts])
    a, c = tree.query([t["box"] for t in ts], predicate="intersects")
    for i, j in zip(a.tolist(), c.tolist()):
        if i >= j:
            continue
        if ts[i]["box"].intersection(ts[j]["box"]).area > 0.05:
            box_pairs.append((ts[i], ts[j]))
            if ts[i]["geom"].intersects(ts[j]["geom"]):
                touch_pairs.append((ts[i], ts[j]))
        elif ts[i]["geom"].intersects(ts[j]["geom"]):
            touch_pairs.append((ts[i], ts[j]))
ids = lambda pairs: {id(t) for p in pairs for t in p}
refs_only = lambda pairs: [p for p in pairs if p[0]["kind"] == "reference" and p[1]["kind"] == "reference"]
out["text_against_text"] = {
    "texts_whose_box_overlaps_another_texts_box": len(ids(box_pairs)), "box_pairs": len(box_pairs),
    "texts_whose_strokes_touch_another_texts_strokes": len(ids(touch_pairs)), "stroke_pairs": len(touch_pairs),
    "reference_texts_whose_box_overlaps_another_reference_texts": len(ids(refs_only(box_pairs))),
    "reference_texts_whose_strokes_touch_another_reference_texts": len(ids(refs_only(touch_pairs))),
    "reference_stroke_pairs": len(refs_only(touch_pairs)),
    "box_pair_list": [[label(p)["text"] + " (" + p["of"] + ")", label(q)["text"] + " (" + q["of"] + ")"] for p, q in box_pairs][:300],
    "stroke_pair_list": [[label(p)["text"] + " (" + p["of"] + ")", label(q)["text"] + " (" + q["of"] + ")"] for p, q in touch_pairs][:300]}

# ---- text against the silkscreen drawings (outlines), any footprint's
cross = []
for side in ("front", "back"):
    ss = [s for s in strokes if s["side"] == side]
    if not ss:
        continue
    tree = STRtree([s["geom"] for s in ss])
    for t in texts:
        if t["side"] != side:
            continue
        hit = [ss[i] for i in tree.query(t["geom"], predicate="intersects").tolist()]
        if hit:
            cross.append(dict(label(t), crosses_drawings_of=sorted({h["of"] for h in hit}), drawings=len(hit)))
out["text_against_drawings"] = {"texts_whose_strokes_cross_a_silkscreen_drawing": len(cross),
                                "text_and_drawing_pairs": sum(c["drawings"] for c in cross),
                                "of_them_only_their_own_footprints": sum(1 for c in cross if c["crosses_drawings_of"] == [c["of"]]),
                                "list": cross[:400]}

# ---- silkscreen in or beside a mask opening
# "clipped" is KiCad's own test (silk_over_copper, "silkscreen clipped by solder mask"): any part of the item lies in an
# opening. CLIP_MIN only keeps rounding noise out; summarize.py checks the clipped items against KiCad's list by name.
CLIP_MIN = 1e-5        # mm2
t_rows, s_rows = [], []
for t in texts:
    inside, within, names = against_openings(t["geom"], t["side"])
    if within > 1e-4 or inside > CLIP_MIN:
        t_rows.append(dict(label(t), area_in_an_opening_mm2=round(inside, 6), share_in_an_opening=round(inside / t["geom"].area, 3),
                           share_within_clearance=round(within / t["geom"].area, 3), openings=names[:6]))
for s in strokes:
    inside, within, names = against_openings(s["geom"], s["side"])
    if within > 1e-4 or inside > CLIP_MIN:
        s_rows.append({"of": s["of"], "side": s["side"], "at": s["at"], "area_in_an_opening_mm2": round(inside, 6),
                       "share_in_an_opening": round(inside / s["geom"].area, 3),
                       "share_within_clearance": round(within / s["geom"].area, 3), "openings": names[:6]})
t_rows.sort(key=lambda r: -r["share_within_clearance"])
s_rows.sort(key=lambda r: -r["share_within_clearance"])
clip_t = [r for r in t_rows if r["area_in_an_opening_mm2"] > CLIP_MIN]
clip_s = [r for r in s_rows if r["area_in_an_opening_mm2"] > CLIP_MIN]
out["mask_openings_against_silkscreen"] = {
    "texts_clipped_by_an_opening": len(clip_t),
    "texts_with_more_than_15_pct_clipped": sum(1 for r in clip_t if r["share_in_an_opening"] > 0.15),
    "texts_with_more_than_half_clipped": sum(1 for r in clip_t if r["share_in_an_opening"] > 0.5),
    "texts_within_clearance_of_an_opening": len(t_rows),
    "texts_with_more_than_15_pct_within_clearance": sum(1 for r in t_rows if r["share_within_clearance"] > 0.15),
    "strokes_clipped_by_an_opening": len(clip_s),
    "strokes_within_clearance_of_an_opening": len(s_rows),
    "footprints_with_a_clipped_stroke": len({r["of"] for r in clip_s}),
    "silkscreen_area_clipped_mm2": round(sum(r["area_in_an_opening_mm2"] for r in clip_s) + sum(r["area_in_an_opening_mm2"] for r in clip_t), 3),
    "clipped_texts": sorted("%s (%s)" % (r["text"], r["of"]) for r in clip_t),
    "clipped_strokes": [{"of": r["of"], "side": r["side"], "at": r["at"], "area_in_an_opening_mm2": r["area_in_an_opening_mm2"]} for r in clip_s],
    "texts": t_rows[:400], "strokes": s_rows[:600]}
# ---- test points: is the label beside each one its own name?
# A test point is a footprint whose reference is TP and a number. Its name is its net or its value (a leading + left
# out). A label is any silkscreen text on its side that is not a reference text. Distances are from the pad's copper
# to the label's drawn strokes. "Named" needs all three: a label with its name within NAME_MAX, no other label nearer
# to the pad, and no other test point nearer to that label.
NAME_MAX = 2.0


def norm(s):
    return s.strip().lstrip("+/").replace(" ", "").upper()


tps = []
for f in b.GetFootprints():
    ref = f.GetReference()
    pads_ = list(f.Pads())
    if not (ref.startswith("TP") and ref[2:].isdigit() and pads_):
        continue
    side, cu = ("back", pcbnew.B_Cu) if f.GetLayer() == pcbnew.B_Cu else ("front", pcbnew.F_Cu)
    ps = pcbnew.SHAPE_POLY_SET()
    pads_[0].TransformShapeToPolygon(ps, cu, 0, MAXERR, pcbnew.ERROR_OUTSIDE)
    g = polys(ps)
    if g is not None:
        tps.append({"ref": ref, "net": pads_[0].GetNetname(), "value": f.GetValue(), "side": side, "geom": g,
                    "at": [round(mm(f.GetPosition().x), 2), round(mm(f.GetPosition().y), 2)]})
tps.sort(key=lambda t: int(t["ref"][2:]))
tp_rows = []
for tp in tps:
    names = {norm(tp["net"]), norm(tp["value"])} - {""}
    labs = sorted(((t["geom"].distance(tp["geom"]), i, t) for i, t in enumerate(texts) if t["kind"] != "reference" and t["side"] == tp["side"]),
                  key=lambda x: x[:2])
    own = [(d, t) for d, i, t in labs if norm(t["text"]) in names or t["of"] == tp["ref"]]
    other = [(d, t) for d, i, t in labs if not (norm(t["text"]) in names or t["of"] == tp["ref"])]
    row = {"ref": tp["ref"], "net": tp["net"], "name_in_design": tp["value"], "at": tp["at"],
           "own_name_label": None if not own else own[0][1]["text"], "own_name_label_gap_mm": None if not own else round(own[0][0], 2),
           "nearest_other_label": None if not other else other[0][1]["text"], "nearest_other_label_gap_mm": None if not other else round(other[0][0], 2)}
    if not own:
        row["state"] = "no label with its name"
    else:
        d, t = own[0]
        nearer_tp = min(tps, key=lambda q: (q["geom"].distance(t["geom"]), q is not tp))
        row["its_label_is_nearest_to"] = nearer_tp["ref"]
        if d > NAME_MAX:
            row["state"] = "its name is farther than %g mm" % NAME_MAX
        elif other and other[0][0] < d - 0.01:
            row["state"] = "another label is nearer"
        elif nearer_tp is not tp:
            row["state"] = "its label is nearer to another test point"
        else:
            row["state"] = "named"
    tp_rows.append(row)
out["test_points"] = {"what": "a label with the test point's own name (net or value) within %g mm of its pad, no other label nearer to the pad, "
                              "and no other test point nearer to that label" % NAME_MAX,
                      "test_points": len(tps), "by_state": dict(collections.Counter(r["state"] for r in tp_rows)), "rows": tp_rows}

# ---------------------------------------------------------------- each part's reference against its own part
# Added after the first adversarial pass: a reference printed 2 to 4 mm from its part, beside another part, passes
# every test above. Measured from the reference's drawn strokes to the part's pads and fab outline (its "body"),
# and to the nearest other part's. Test points are left out: their reference stands beside their signal name.
REF_FAR = 1.0
bodies = {}
for f in b.GetFootprints():
    gs = [bbox(p) for p in f.Pads()]
    gs += [bbox(g) for g in f.GraphicalItems() if g.GetClass() == "PCB_SHAPE" and g.GetLayerName() in ("F.Fab", "B.Fab")]
    if gs:
        bodies[f.GetReference()] = unary_union(gs)
ref_rows, not_printed = [], []
for f in b.GetFootprints():
    ref = f.GetReference()
    if ref not in bodies or (ref.startswith("TP") and ref[2:].isdigit()):
        continue
    t = f.Reference()
    if t.GetLayer() not in SIDES:
        continue
    if not t.IsVisible():
        not_printed.append(ref)
        continue
    ps = pcbnew.SHAPE_POLY_SET()
    t.TransformTextToPolySet(ps, 0, MAXERR, pcbnew.ERROR_INSIDE)
    g = polys(ps)
    if g is None:
        continue
    own = g.distance(bodies[ref])
    od, o = min(((g.distance(v), k) for k, v in bodies.items() if k != ref), key=lambda q: q[0])
    ref_rows.append({"ref": ref, "to_own_part_mm": round(own, 3), "nearest_other_part": o, "to_it_mm": round(od, 3)})
far = sorted((r for r in ref_rows if r["to_own_part_mm"] > REF_FAR), key=lambda r: -r["to_own_part_mm"])
out["references"] = {"what": "each part's printed reference (test points apart): its strokes' distance to its own part's pads and fab "
                             "outline, and to the nearest other part's",
                     "printed": len(ref_rows), "not_printed": sorted(not_printed), "limit_mm": REF_FAR,
                     "farther_than_limit": len(far),
                     "farther_than_limit_and_nearer_to_another_part": sum(r["to_it_mm"] < r["to_own_part_mm"] for r in far),
                     "largest_distance_mm": max((r["to_own_part_mm"] for r in ref_rows), default=None),
                     "farther_than_limit_rows": far}

json.dump(out, open(sys.argv[2], "w"), indent=1)
m = out["mask_openings_against_silkscreen"]
print("references:", {k: v for k, v in out["references"].items() if not isinstance(v, (list, str))})
print("test points:", out["test_points"]["test_points"], out["test_points"]["by_state"])
print("texts", out["texts"], out["texts_by_kind"], "| strokes", out["strokes"], "| openings", out["mask_openings"])
print("sizes:", {k: v for k, v in out["sizes"].items() if not isinstance(v, list)})
print("text against text:", {k: v for k, v in out["text_against_text"].items() if not isinstance(v, list)})
print("text against drawings:", {k: v for k, v in out["text_against_drawings"].items() if not isinstance(v, list)})
print("mask openings:", {k: v for k, v in m.items() if not isinstance(v, list)})
