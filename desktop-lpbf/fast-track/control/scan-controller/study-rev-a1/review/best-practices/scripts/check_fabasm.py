"""Fabrication, assembly, mechanical and test facts of a KiCad board for the best-practices checklist (read-only).

Usage: python3 check_fabasm.py <board.kicad_pcb> <out.json>
Needs KiCad's pcbnew and shapely.  Nothing is written to the board.
"""
import collections
import json
import math
import sys

import pcbnew
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

from geom import CU, Board, mm, poly_set

path, out_path = sys.argv[1], sys.argv[2]
B = Board(path)
b = B.b
R = {}
ds = b.GetDesignSettings()
R["rules_mm"] = dict(clearance=mm(ds.m_MinClearance), track=mm(ds.m_TrackMinWidth), via_pad=mm(ds.m_ViasMinSize), hole=mm(ds.m_MinThroughDrill),
                     annular=mm(ds.m_ViasMinAnnularWidth), hole_to_copper=mm(ds.m_HoleClearance), hole_to_hole=mm(ds.m_HoleToHoleMin),
                     copper_to_edge=mm(ds.m_CopperEdgeClearance), silk_clear=mm(ds.m_SilkClearance),
                     silk_text_h=mm(ds.m_MinSilkTextHeight), silk_text_w=mm(ds.m_MinSilkTextThickness),
                     mask_expansion=mm(ds.m_SolderMaskExpansion), mask_min_web=mm(ds.m_SolderMaskMinWidth))

# ---- tracks
w = collections.Counter(round(t["w"], 3) for t in B.tracks)
R["track_widths_mm"] = {str(k): v for k, v in sorted(w.items())}
R["track_len_by_layer_mm"] = {}
for t in B.tracks:
    R["track_len_by_layer_mm"][t["layer"]] = round(R["track_len_by_layer_mm"].get(t["layer"], 0) + t["len"], 1)

# ---- plated and non-plated holes
holes = []
for p in B.pads:
    if not (p["tht"] or p["npth"]):
        continue
    dx, dy = p["drill"]
    ring = None
    if p["tht"] and "F.Cu" in p["shapes"]:
        hole = Point(p["x"], p["y"]).buffer(max(dx, dy) / 2, 32) if abs(dx - dy) < 1e-6 else None
        if hole is not None:
            ring = round(p["shapes"]["F.Cu"].exterior.distance(Point(p["x"], p["y"])) - dx / 2, 3)
    holes.append(dict(ref=p["ref"], num=p["num"], net=p["net"], x=round(p["x"], 3), y=round(p["y"], 3), drill=[round(dx, 3), round(dy, 3)],
                      pad=[round(p["sx"], 3), round(p["sy"], 3)], plated=p["tht"], slot=abs(dx - dy) > 1e-6, ring=ring, dnp=p["dnp"]))
summ = collections.defaultdict(lambda: dict(n=0, drills=set(), min_ring=9, plated=set(), slot=False))
for h in holes:
    s = summ[h["ref"]]
    s["n"] += 1
    s["drills"].add(tuple(h["drill"]))
    s["plated"].add(h["plated"])
    s["slot"] |= h["slot"]
    if h["ring"] is not None:
        s["min_ring"] = min(s["min_ring"], h["ring"])
R["holes_by_footprint"] = {r: dict(n=s["n"], drills=sorted(s["drills"]), min_ring=(None if s["min_ring"] == 9 else s["min_ring"]), plated=sorted(s["plated"]),
                                   slot=s["slot"], fpid=str(B.fp[r].GetFPID().GetLibItemName()), dnp=B.fp[r].IsDNP(),
                                   side=b.GetLayerName(B.fp[r].GetLayer())) for r, s in sorted(summ.items())}
R["min_component_hole_ring_mm"] = min((h["ring"], h["ref"], h["num"]) for h in holes if h["ring"] is not None and not h["ref"].startswith("MH"))
vr = collections.Counter((v["drill"], v["d"]) for v in B.vias)
R["via_sizes"] = {f"{k[0]}/{k[1]}": n for k, n in vr.items()}

# hole to hole (edge to edge), all holes incl. vias
allh = [(h["x"], h["y"], max(h["drill"]) / 2, f"{h['ref']}:{h['num']}", "pad") for h in holes] + [(v["x"], v["y"], v["drill"] / 2, v["net"], "via") for v in B.vias]
best = {"via-via": (9, None), "via-pad": (9, None), "pad-pad": (9, None)}
for i in range(len(allh)):
    xi, yi, ri, ni, ki = allh[i]
    for j in range(i + 1, len(allh)):
        xj, yj, rj, nj, kj = allh[j]
        if abs(xi - xj) > 6 or abs(yi - yj) > 6:
            continue
        d = math.hypot(xi - xj, yi - yj) - ri - rj
        key = "via-via" if ki == kj == "via" else ("pad-pad" if ki == kj == "pad" else "via-pad")
        if d < best[key][0]:
            best[key] = (round(d, 3), [ni, nj, round(xi, 2), round(yi, 2)])
R["min_hole_to_hole_mm"] = best

# ---- outline
edge = []
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        sh = d.SHAPE_T_asString() if hasattr(d, "SHAPE_T_asString") else d.GetShape()
        rec = dict(shape=str(sh))
        if hasattr(d, "GetRadius") and "Arc" in str(sh):
            rec["radius"] = round(mm(d.GetRadius()), 3)
        if hasattr(d, "GetStart"):
            rec["start"] = [round(mm(d.GetStart().x), 3), round(mm(d.GetStart().y), 3)]
            rec["end"] = [round(mm(d.GetEnd().x), 3), round(mm(d.GetEnd().y), 3)]
        edge.append(rec)
R["edge_cuts"] = edge
ol = B.outline
R["outline"] = dict(bounds=[round(v, 3) for v in ol.bounds], area_mm2=round(ol.area, 1), pieces=(len(ol.geoms) if hasattr(ol, "geoms") else 1),
                    holes=len(ol.interiors) if hasattr(ol, "interiors") else None)
ring = ol.exterior if hasattr(ol, "exterior") else unary_union([g.exterior for g in ol.geoms])

# ---- copper to edge, per layer
c2e = {}
for layer in CU:
    best_d = (9, None)
    for net, kind, shp in B.copper(layer):
        if kind == "via":
            continue
        d = shp.distance(ring)
        if d < best_d[0]:
            best_d = (round(d, 3), kind, net)
    c2e[layer] = best_d
bv = min(((v["ring"].distance(ring), v["net"], round(v["x"], 2), round(v["y"], 2)) for v in B.vias), default=None)
R["min_copper_to_edge_mm"] = c2e
R["min_via_to_edge_mm"] = [round(bv[0], 3), bv[1], bv[2], bv[3]]
R["holes_within_1mm_of_edge"] = [[h["ref"], h["num"], round(Point(h["x"], h["y"]).distance(ring) - max(h["drill"]) / 2, 3)] for h in holes
                                 if Point(h["x"], h["y"]).distance(ring) - max(h["drill"]) / 2 < 1.0]

# ---- copper coverage per layer
cov = {}
for layer in CU:
    u = unary_union([s for _, _, s in B.copper(layer)])
    cov[layer] = round(100 * u.intersection(ol).area / ol.area, 1)
R["copper_coverage_pct"] = cov

# ---- footprints near the edge, sides, through-hole parts
near, tht_parts, bottom = [], [], []
for ref, f in sorted(B.fp.items()):
    side = b.GetLayerName(f.GetLayer())
    if side != "F.Cu":
        bottom.append(ref)
    pads = [p for p in B.pads if p["ref"] == ref]
    if not pads:
        continue
    is_tht = any(p["tht"] for p in pads)
    cu = unary_union([s for p in pads for s in p["shapes"].values()])
    d = cu.distance(ring)
    inside = ol.contains(cu.centroid)
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    cyp = unary_union(poly_set(cy)) if cy.OutlineCount() else None
    dc = cyp.distance(ring) if cyp is not None else None
    over = (cyp is not None and not ol.contains(cyp))
    if is_tht and not ref.startswith("MH"):
        tht_parts.append(dict(ref=ref, value=f.GetValue(), fpid=str(f.GetFPID().GetLibItemName()), side=side, dnp=f.IsDNP(),
                              excl_pos=bool(f.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_POS_FILES), pad_to_edge=round(d, 2), courtyard_past_edge=over))
    elif d < 2.5 or over:
        near.append(dict(ref=ref, value=f.GetValue(), pad_to_edge=round(d, 2), courtyard_to_edge=(round(dc, 2) if dc is not None else None), courtyard_past_edge=over,
                         dnp=f.IsDNP()))
R["smd_parts_within_2p5mm_of_edge"] = near
R["tht_parts"] = tht_parts
R["footprints_on_bottom"] = bottom

# ---- thermal-pad vias (vias inside an SMD pad of their own net)
tp = collections.defaultdict(list)
for v in B.vias:
    for p in B.pads:
        if p["smd"] and "F.Cu" in p["shapes"] and abs(p["x"] - v["x"]) < 6 and abs(p["y"] - v["y"]) < 6 and p["shapes"]["F.Cu"].contains(Point(v["x"], v["y"])):
            tp[f"{p['ref']}:{p['num']}"].append(dict(drill=v["drill"], d=v["d"], net=v["net"], locked=v["locked"], pad_net=p["net"], paste=p["paste"]))
R["vias_inside_smd_pads"] = {k: dict(n=len(v), drill=sorted({x["drill"] for x in v}), locked=all(x["locked"] for x in v), same_net=all(x["net"] == x["pad_net"] for x in v),
                                     pad_has_paste=v[0]["paste"]) for k, v in tp.items()}

# ---- test points, LEDs, jumpers, links
tps, leds, links = [], [], []
for ref, f in sorted(B.fp.items()):
    pads = [p for p in B.pads if p["ref"] == ref]
    if ref.startswith("TP"):
        tps.append(dict(ref=ref, net=pads[0]["net"] if pads else None, value=f.GetValue(), side=b.GetLayerName(f.GetLayer()), fpid=str(f.GetFPID().GetLibItemName())))
    elif "LED" in f.GetValue().upper() or str(f.GetFPID().GetLibItemName()).startswith("LED"):
        leds.append(dict(ref=ref, value=f.GetValue(), nets=sorted({p["net"] for p in pads})))
    elif ref.startswith("JP") or f.GetValue().strip() in ("0", "0R", "0Ω", "0 Ω", "0R0"):
        links.append(dict(ref=ref, value=f.GetValue(), nets=sorted({p["net"] for p in pads}), dnp=f.IsDNP()))
R["test_points"] = tps
R["leds"] = leds
R["links_and_jumpers"] = links

# ---- paste apertures: smallest ones, with IPC-7525 ratios for two foil thicknesses
aps = []
for f in b.GetFootprints():
    if f.IsDNP():
        continue
    for p in f.Pads():
        if not p.IsOnLayer(pcbnew.F_Paste) or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
            continue
        sp = pcbnew.SHAPE_POLY_SET()
        try:
            p.TransformShapeToPolygon(sp, pcbnew.F_Paste, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
            ps = poly_set(sp)
        except Exception:
            ps = []
        if not ps:
            continue
        g = unary_union(ps)
        # paste margin: KiCad applies it at plot time; read the effective margin
        try:
            m = p.GetSolderPasteMargin(pcbnew.F_Paste)
            mx, my = mm(m.x), mm(m.y)
        except Exception:
            mx = my = 0.0
        sx, sy = mm(p.GetSize(pcbnew.F_Cu).x) + 2 * mx, mm(p.GetSize(pcbnew.F_Cu).y) + 2 * my
        a, per = sx * sy, 2 * (sx + sy)
        rec = dict(ref=f.GetReference(), num=p.GetNumber(), w=round(min(sx, sy), 3), l=round(max(sx, sy), 3), margin=[round(mx, 3), round(my, 3)])
        for foil in (0.10, 0.12, 0.15):
            rec[f"area_ratio_{foil}"] = round(a / (per * foil), 2)
            rec[f"aspect_{foil}"] = round(min(sx, sy) / foil, 2)
        aps.append(rec)
aps.sort(key=lambda r: r["area_ratio_0.12"])
seen, small = set(), []
for r in aps:
    k = (B.fp[r["ref"]].GetFPID().GetLibItemName().wx_str() if hasattr(B.fp[r["ref"]].GetFPID().GetLibItemName(), "wx_str") else str(B.fp[r["ref"]].GetFPID().GetLibItemName()), r["w"], r["l"])
    if k in seen:
        continue
    seen.add(k)
    r["fpid"] = k[0]
    small.append(r)
    if len(small) >= 12:
        break
R["smallest_paste_apertures"] = small
R["paste_aperture_count"] = len(aps)

# ---- smallest gap between pads of different footprints (top side SMD)
smd = [p for p in B.pads if p["smd"] and "F.Cu" in p["shapes"] and not p["dnp"]]
gaps = []
for i in range(len(smd)):
    pi = smd[i]
    for j in range(i + 1, len(smd)):
        pj = smd[j]
        if pi["ref"] == pj["ref"] or abs(pi["x"] - pj["x"]) > 4 or abs(pi["y"] - pj["y"]) > 4:
            continue
        d = pi["shapes"]["F.Cu"].distance(pj["shapes"]["F.Cu"])
        if d < 0.5:
            gaps.append((round(d, 3), f"{pi['ref']}:{pi['num']}", f"{pj['ref']}:{pj['num']}", pi["net"] == pj["net"]))
gaps.sort()
R["closest_pad_pairs_between_parts"] = gaps[:15]
R["pad_pairs_between_parts_under_0p2mm"] = sum(1 for g in gaps if g[0] < 0.2)

# ---- courtyard gaps between parts
cys = {}
for ref, f in B.fp.items():
    cy = f.GetCourtyard(pcbnew.F_CrtYd if f.GetLayer() == pcbnew.F_Cu else pcbnew.B_CrtYd)
    if cy.OutlineCount():
        cys[ref] = unary_union(poly_set(cy))
refs = sorted(cys)
cg = []
for i in range(len(refs)):
    a = cys[refs[i]]
    ab = a.bounds
    for j in range(i + 1, len(refs)):
        c = cys[refs[j]]
        cb = c.bounds
        if cb[0] > ab[2] + 0.3 or cb[2] < ab[0] - 0.3 or cb[1] > ab[3] + 0.3 or cb[3] < ab[1] - 0.3:
            continue
        d = a.distance(c)
        if d < 0.05:
            cg.append((round(d, 3), refs[i], refs[j], round(a.intersection(c).area, 3)))
cg.sort()
R["courtyards_touching_or_overlapping"] = cg[:40]
R["courtyard_overlap_count"] = sum(1 for g in cg if g[3] > 0.001)
R["footprints_without_courtyard"] = sorted(r for r in B.fp if r not in cys)

# ---- return vias: distance from each signal via to the nearest via on a ground net
gnd = [v for v in B.vias if v["net"].startswith("GND") or v["net"] in ("0V_F",)]
gnd_pads = [p for p in B.pads if p["tht"] and (p["net"].startswith("GND") or p["net"] == "0V_F")]
rv = collections.defaultdict(list)
for v in B.vias:
    if v in gnd or v["net"].startswith("+") or v["net"] in ("VSYS", "CHASSIS", "CHASSIS_E", ""):
        continue
    d = min([math.hypot(v["x"] - g["x"], v["y"] - g["y"]) for g in gnd] + [math.hypot(v["x"] - g["x"], v["y"] - g["y"]) for g in gnd_pads])
    rv[v["net"]].append(round(d, 2))
R["signal_via_to_nearest_ground_via_mm"] = {n: dict(n=len(d), worst=max(d), all=sorted(d)) for n, d in sorted(rv.items(), key=lambda kv: -max(kv[1]))}

# ---- inner ground layer: tracks on it, zone area by net
R["in1_tracks_mm"] = round(sum(t["len"] for t in B.tracks if t["layer"] == "In1.Cu"), 1)
R["in2_tracks_mm_by_net"] = {}
for t in B.tracks:
    if t["layer"] == "In2.Cu":
        R["in2_tracks_mm_by_net"][t["net"]] = round(R["in2_tracks_mm_by_net"].get(t["net"], 0) + t["len"], 1)
za = collections.defaultdict(dict)
for layer in CU:
    acc = collections.defaultdict(float)
    cnt = collections.Counter()
    for n, p in B.zones[layer]:
        acc[n] += p.area
        cnt[n] += 1
    for n in acc:
        za[layer][n] = dict(area_mm2=round(acc[n], 0), islands=cnt[n])
R["zone_fill_by_layer"] = za

json.dump(R, open(out_path, "w"), indent=1, default=str)
print("wrote", out_path)
