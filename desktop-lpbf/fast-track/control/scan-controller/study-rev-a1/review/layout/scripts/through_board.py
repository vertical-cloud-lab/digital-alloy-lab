#!/usr/bin/env python3
"""Isolation through the board's thickness: does copper of one domain lie over copper of another on a different layer?

    python3 through_board.py name=<dump.json> [name=<dump.json> ...] <design.py dir> <out.json>

The per-layer gaps (copper_checks.py) would miss one domain's copper on one layer reaching over another domain's
copper on the next layer, where only the laminate (0.2 mm between the outer and inner layers) would separate them.
This takes each domain's copper on all four layers together (tracks, vias, pads and pour fills from
dump_board.py's JSON; a net's domain as in creepage.py), and for every pair of domains gives the overlap seen from
above and the smallest gap seen from above, with where it is. Pads of the parts that bridge a barrier are listed
apart, since those are the intended crossings.

A pair's smallest gap hides every other close spot of the same pair (LOGIC and HEAD meet at PS1, at 0.94 mm), so
the script also lists every track, via and pour piece of one domain that comes within 3.49 mm of another domain's
tracks, vias or pours, on any two layers, and every track, via or pour piece that lies inside a barrier band.
"""
import collections
import json
import sys

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union

*pairs, ddir, outpath = sys.argv[1:]
sys.path.insert(0, ddir)
import design as D

CU = ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu")


def domains_of(board):
    regions = {name: [box(*r) for r in rects] for name, (gnd, rects) in D.DOMAINS.items()}
    votes = collections.defaultdict(collections.Counter)
    for f in board["footprints"]:
        for p in f["pads"]:
            if not p["net"] or p["net"].startswith("unconnected"):
                continue
            pt = Point(*p["pos"])
            for name, rects in regions.items():
                if any(r.contains(pt) for r in rects):
                    votes[p["net"]][name] += 1
    dom = {n: ("CHASSIS" if n.startswith("CHASSIS") else c.most_common(1)[0][0]) for n, c in votes.items()}
    for name, (gnd, _) in D.DOMAINS.items():
        dom[gnd] = name
    return dom


def run(path):
    board = json.load(open(path))
    dom = domains_of(board)
    shapes = collections.defaultdict(list)       # domain -> copper without the parts' pads
    pads = collections.defaultdict(list)          # domain -> (ref, pad, shape)
    for t in board["tracks"]:
        if t["net"] in dom:
            shapes[dom[t["net"]]].append(LineString([t["start"], t["end"]]).buffer(t["width"] / 2, 8))
    for v in board["vias"]:
        if v["net"] in dom:
            shapes[dom[v["net"]]].append(Point(*v["pos"]).buffer(v["dia"] / 2, 16))
    for z in board["zones"]:
        if z["net"] in dom:
            for layer in CU:
                for poly in z["filled"].get(layer, []):
                    shapes[dom[z["net"]]].append(Polygon(poly["outer"], poly.get("holes", [])).buffer(0))
    for f in board["footprints"]:
        for p in f["pads"]:
            if p["net"] in dom:
                pads[dom[p["net"]]].append((f["ref"], p["num"], box(*p["bbox"])))
    union = {d: unary_union(g) for d, g in shapes.items()}
    names = sorted(union)

    # every close spot, not only each pair's closest: labeled pieces of two domains under 3.49 mm, any two layers
    labeled = collections.defaultdict(list)
    for t in board["tracks"]:
        if t["net"] in dom:
            labeled[dom[t["net"]]].append((t["layer"], "track", t["net"],
                                           LineString([t["start"], t["end"]]).buffer(t["width"] / 2, 8)))
    for v in board["vias"]:
        if v["net"] in dom:
            labeled[dom[v["net"]]].append(("all layers", "via", v["net"], Point(*v["pos"]).buffer(v["dia"] / 2, 16)))
    for z in board["zones"]:
        if z["net"] in dom:
            for layer in CU:
                for poly in z["filled"].get(layer, []):
                    labeled[dom[z["net"]]].append((layer, "pour", z["net"],
                                                   Polygon(poly["outer"], poly.get("holes", [])).buffer(0)))
    close = collections.defaultdict(lambda: None)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if "CHASSIS" in (a, b):
                continue
            for la, ka, na, sa in labeled[a]:
                if sa.distance(union[b]) >= 3.49:
                    continue
                for lb, kb, nb, sb in labeled[b]:
                    dd = sa.distance(sb)
                    if dd < 3.49:
                        pa, pb = nearest_points(sa, sb)
                        key = (a, b, na, ka, la, round(pa.x, 1), round(pa.y, 1))
                        row = {"domains": f"{a} | {b}", "gap_mm": round(dd, 3), "one": f"{na} {ka} on {la}",
                               "other": f"{nb} {kb} on {lb}", "at": [round(pa.x, 2), round(pa.y, 2)],
                               "other_at": [round(pb.x, 2), round(pb.y, 2)]}
                        if close[key] is None or dd < close[key]["gap_mm"]:
                            close[key] = row
    close_rows = sorted(close.values(), key=lambda r: r["gap_mm"])

    # tracks, vias and pour pieces inside a barrier band (pads are the bridging parts' own and are left out)
    hw = 1.75
    bands = {"LOGIC | HEAD, LASER, FIELD (y = 50.0)": box(0, 48.25, 144.0, 51.75)}
    for name, x in (("HEAD | LASER (x = 73.0)", 73.0), ("LASER | FIELD (x = 114.75)", 114.75),
                    ("FIELD | LOGIC (x = 142.25)", 142.25)):
        bands[name] = box(x - hw, 48.25, x + hw, 100.0)
    allpads = unary_union([s for d in pads.values() for _, _, s in d])
    in_band = []
    for d, items in labeled.items():
        for layer, kind, net, shp in items:
            for bn, bb in bands.items():
                part = shp.intersection(bb)
                if part.area > 1e-4:
                    outside_pads = part.difference(allpads).area
                    x0, y0, x1, y1 = part.bounds
                    in_band.append({"band": bn, "net": net, "domain": d, "what": f"{kind} on {layer}",
                                    "area_in_band_mm2": round(part.area, 3),
                                    "of_it_outside_any_pad_mm2": round(outside_pads, 3),
                                    "reaches_into_band_mm": round(max(y1 - 48.25 if d == "LOGIC" and "y = 50" in bn else 0,
                                                                      51.75 - y0 if d != "LOGIC" and "y = 50" in bn else 0), 3),
                                    "box": [round(c, 2) for c in (x0, y0, x1, y1)]})
    in_band.sort(key=lambda r: -r["of_it_outside_any_pad_mm2"])
    rows = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if "CHASSIS" in (a, b):
                continue
            ga, gb = union[a], union[b]
            gap = ga.distance(gb)
            over = ga.intersection(gb).area
            # nearest pad pair of the two domains, seen from above
            best = None
            for ra, na, sa in pads[a]:
                for rb, nb, sb in pads[b]:
                    if abs(sa.centroid.x - sb.centroid.x) > 12 or abs(sa.centroid.y - sb.centroid.y) > 12:
                        continue
                    dd = sa.distance(sb)
                    if best is None or dd < best[0]:
                        best = (dd, f"{ra}.{na}", f"{rb}.{nb}")
            # copper (not pads) of one domain against pads of the other
            pad_cu = None
            for (da, db) in ((a, b), (b, a)):
                for r, n, s in pads[da]:
                    dd = s.distance(union[db])
                    if pad_cu is None or dd < pad_cu[0]:
                        pad_cu = (dd, f"{r}.{n}", db)
            rows.append({"pair": f"{a} | {b}", "tracks_vias_pours_overlap_seen_from_above_mm2": round(over, 4),
                         "tracks_vias_pours_gap_seen_from_above_mm": round(gap, 3),
                         "nearest_pad_to_pad_mm": None if best is None else round(best[0], 3),
                         "nearest_pads": None if best is None else best[1:],
                         "nearest_pad_to_other_domain_copper_mm": None if pad_cu is None else round(pad_cu[0], 3),
                         "that_pad": None if pad_cu is None else pad_cu[1]})
    return {"board": board.get("file"), "nets_with_a_domain": len(dom), "pairs": rows,
            "every_close_spot_under_3.49_mm_without_pads": close_rows,
            "tracks_vias_pours_inside_a_barrier_band": in_band}


out = {}
for item in pairs:
    name, path = item.split("=", 1)
    out[name] = run(path)
    print(name)
    for r in out[name]["pairs"]:
        print("  ", r["pair"], "| overlap", r["tracks_vias_pours_overlap_seen_from_above_mm2"], "mm2 | gap",
              r["tracks_vias_pours_gap_seen_from_above_mm"], "mm | pads", r["nearest_pad_to_pad_mm"], r["nearest_pads"],
              "| pad to copper", r["nearest_pad_to_other_domain_copper_mm"], r["that_pad"])
    print("   close spots without pads:", len(out[name]["every_close_spot_under_3.49_mm_without_pads"]))
    for r in out[name]["every_close_spot_under_3.49_mm_without_pads"]:
        print("     ", r["gap_mm"], r["domains"], "|", r["one"], r["at"], "|", r["other"], r["other_at"])
    print("   in a band:", len(out[name]["tracks_vias_pours_inside_a_barrier_band"]))
    for r in out[name]["tracks_vias_pours_inside_a_barrier_band"]:
        print("     ", r)
json.dump(out, open(outpath, "w"), indent=1)
