#!/usr/bin/env python3
"""Adversarial pass 1 (round 6): clearances of the changed copper, pad pairs that could bridge, via-to-pad distances.

Usage: python3 proximity.py ROUND4.kicad_pcb ROUND6.kicad_pcb OUT.json

A. For every track and via that is on one board only: its smallest gap to copper of another net on its layer
   (tracks, vias, pads; zone fills too), and for vias the distance from the hole and from the ring to every SMD pad.
B. Pad pairs of different parts and different nets closer than 1.0 mm, in a window around U20 and around U27,
   for both boards.
C. Narrow necks in the pours near the changes: pour area lost by opening with 0.125 mm (features under 0.25 mm).
"""
import json
import sys

import pcbnew
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

MM = 1e-6
LAYERS = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]


def polys(sps):
    out = []
    for i in range(sps.OutlineCount()):
        o = sps.Outline(i)
        ext = [(o.CPoint(j).x * MM, o.CPoint(j).y * MM) for j in range(o.PointCount())]
        holes = [[(sps.Hole(i, h).CPoint(j).x * MM, sps.Hole(i, h).CPoint(j).y * MM)
                  for j in range(sps.Hole(i, h).PointCount())] for h in range(sps.HoleCount(i))]
        if len(ext) >= 3:
            out.append(Polygon(ext, holes))
    return out


def load(path):
    b = pcbnew.LoadBoard(path)
    items = {l: [] for l in LAYERS}       # geom, net, label, kind
    key = {}
    pads = []
    for t in b.GetTracks():
        n = t.GetNetname()
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            k = ("via", round(p.x * MM, 4), round(p.y * MM, 4), n)
            for l in LAYERS:
                g = Point(p.x * MM, p.y * MM).buffer(t.GetWidth(l) * MM / 2, 48)
                items[l].append((g, n, f"via {n} ({p.x*MM:.3f},{p.y*MM:.3f})", k))
            key[k] = {"pos": (p.x * MM, p.y * MM), "drill": t.GetDrillValue() * MM, "dia": t.GetWidth(pcbnew.F_Cu) * MM}
        else:
            s, e = t.GetStart(), t.GetEnd()
            l = t.GetLayer()
            k = ("seg", b.GetLayerName(l), round(s.x * MM, 4), round(s.y * MM, 4), round(e.x * MM, 4),
                 round(e.y * MM, 4), round(t.GetWidth() * MM, 4), n)
            g = LineString([(s.x * MM, s.y * MM), (e.x * MM, e.y * MM)]).buffer(t.GetWidth() * MM / 2, 24)
            items[l].append((g, n, f"track {n} {b.GetLayerName(l)} ({s.x*MM:.3f},{s.y*MM:.3f})-({e.x*MM:.3f},{e.y*MM:.3f}) "
                                   f"w{t.GetWidth()*MM:.2f}", k))
            key[k] = {}
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            n = pad.GetNetname()
            pos = pad.GetPosition()
            for l in LAYERS:
                if not pad.IsOnLayer(l):
                    continue
                sps = pcbnew.SHAPE_POLY_SET()
                pad.TransformShapeToPolygon(sps, l, 0, 1000, pcbnew.ERROR_INSIDE)
                for g in polys(sps):
                    lab = f"pad {fp.GetReference()}.{pad.GetNumber()} {n} ({pos.x*MM:.3f},{pos.y*MM:.3f})"
                    items[l].append((g, n, lab, ("pad", fp.GetReference(), pad.GetNumber())))
                    if l == pcbnew.F_Cu:
                        pads.append((g, n, fp.GetReference(), pad.GetNumber(), pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD,
                                     fp.GetValue()))
    zones = {l: [] for l in LAYERS}
    for z in b.Zones():
        if z.GetIsRuleArea():
            continue
        for l in z.GetLayerSet().Seq():
            if l in zones:
                for g in polys(z.GetFilledPolysList(l)):
                    zones[l].append((g, z.GetNetname(), f"zone {z.GetNetname()} {b.GetLayerName(l)}"))
    return b, items, key, pads, zones


def main():
    b4, it4, k4, pads4, z4 = load(sys.argv[1])
    b6, it6, k6, pads6, z6 = load(sys.argv[2])
    res = {"new_items": [], "pad_pairs": {}, "necks": {}}
    new = set(k6) - set(k4)
    for l in LAYERS:
        ln = b6.GetLayerName(l)
        others = it6[l] + [(g, n, lab, None) for g, n, lab in z6[l]]
        tree = STRtree([o[0] for o in others])
        for g, n, lab, k in it6[l]:
            if k not in new:
                continue
            best = (1e9, None)
            for j in tree.query(g.buffer(1.5)):
                og, on, olab, ok = others[j]
                if on == n:
                    continue
                d = g.distance(og)
                if d < best[0]:
                    best = (d, olab)
            rec = {"item": lab, "layer": ln, "nearest_other_net_mm": round(best[0], 4) if best[1] else None, "to": best[1]}
            if k[0] == "via" and l == pcbnew.F_Cu:
                v = k6[k]
                hole = Point(*v["pos"]).buffer(v["drill"] / 2, 48)
                near = []
                for pg, pn, ref, num, smd, val in pads6:
                    dh = hole.distance(pg)
                    if dh < 0.6:
                        near.append({"pad": f"{ref}.{num}", "net": pn, "same_net": pn == n, "smd": smd,
                                     "hole_to_pad_mm": round(dh, 4), "ring_to_pad_mm": round(g.distance(pg), 4)})
                rec["pads_within_0.6mm_of_hole"] = near
            res["new_items"].append(rec)
    res["new_items"].sort(key=lambda r: (r["nearest_other_net_mm"] is None, r["nearest_other_net_mm"]))

    for name, win in (("U20", box(94.0, 38.0, 109.0, 62.0)), ("U27", box(79.0, 74.0, 92.0, 87.0))):
        for tag, pads in (("round4", pads4), ("round6", pads6)):
            out = []
            sel = [p for p in pads if p[0].intersects(win)]
            for i in range(len(sel)):
                for j in range(i + 1, len(sel)):
                    a, c = sel[i], sel[j]
                    if a[2] == c[2] or a[1] == c[1]:
                        continue
                    d = a[0].distance(c[0])
                    if d < 1.0:
                        out.append({"gap_mm": round(d, 3), "a": f"{a[2]}.{a[3]} {a[1]}", "b": f"{c[2]}.{c[3]} {c[1]}"})
            out.sort(key=lambda r: r["gap_mm"])
            res["pad_pairs"][f"{name} {tag}"] = out

    for name, win in (("U20", box(94.0, 38.0, 109.0, 62.0)), ("U27", box(79.0, 74.0, 92.0, 87.0)),
                      ("R31 to U27 run", box(86.0, 56.0, 102.0, 82.0))):
        for tag, zz, b in (("round4", z4, b4), ("round6", z6, b6)):
            for l in LAYERS:
                lost = 0.0
                where = []
                for g, n, lab in zz[l]:
                    w = g.intersection(win)
                    if w.is_empty:
                        continue
                    o = w.buffer(-0.125).buffer(0.125)
                    d = w.difference(o.buffer(0.001))
                    parts = list(d.geoms) if hasattr(d, "geoms") else [d]
                    for p in parts:
                        if p.area > 0.02:
                            lost += p.area
                            c = p.representative_point()
                            where.append((round(c.x, 2), round(c.y, 2), round(p.area, 3), n))
                res["necks"][f"{name} {tag} {b.GetLayerName(l)}"] = {"area_under_0.25mm_wide_mm2": round(lost, 3),
                                                                    "pieces": sorted(where)}
    json.dump(res, open(sys.argv[3], "w"), indent=1)
    for r in res["new_items"]:
        print(r["nearest_other_net_mm"], "|", r["item"], "|", r["layer"], "|", r["to"])
        for p in r.get("pads_within_0.6mm_of_hole", []):
            print("      ", p)
    for k, v in res["pad_pairs"].items():
        print("==", k, len(v))
        for r in v:
            print("   ", r)
    for k, v in res["necks"].items():
        print("neck", k, v["area_under_0.25mm_wide_mm2"], v["pieces"][:12])


if __name__ == "__main__":
    main()
