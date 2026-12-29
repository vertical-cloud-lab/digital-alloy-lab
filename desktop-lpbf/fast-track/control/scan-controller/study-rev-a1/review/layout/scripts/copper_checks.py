#!/usr/bin/env python3
"""Checks on the copper as the fab will make it (from the Gerbers): isolation, spacing, rings, balance.

    python3 copper_checks.py <gerber dir> <prefix> <board dump json> <schematic .net> <design.py dir> <out json>
"""
import collections
import itertools
import json
import sys

from shapely import STRtree
from shapely.geometry import Point, box
from shapely.ops import unary_union

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import copper_model

gdir, prefix, dump, netfile, ddir, outfile = sys.argv[1:7]
sys.path.insert(0, ddir)
import design as D  # the board's own description: regions of the four isolated domains

M = copper_model.load(gdir, prefix, dump, netfile)
prims, drills = M["prims"], M["drills"]
out = {}

# ---- which isolated domain each net lives in, from where its copper is
REG = {name: [box(*r) for r in rects] for name, (gnd, rects) in D.DOMAINS.items()}
GROUND = {name: gnd for name, (gnd, rects) in D.DOMAINS.items()}
net_geoms = collections.defaultdict(lambda: collections.defaultdict(list))
for l, ps in prims.items():
    for p in ps:
        net_geoms[p["net"]][l].append(p["geom"])
net_union = {n: {l: unary_union(gs) for l, gs in d.items()} for n, d in net_geoms.items()}

def flipy(g):
    from shapely import affinity
    return affinity.scale(g, 1, -1, origin=(0, 0))

net_domain, strays = {}, []
for n, d in net_union.items():
    allg = flipy(unary_union(list(d.values())))  # to KiCad's frame (y down), as design.py's regions are
    areas = {}
    for name, rects in REG.items():
        a = sum(allg.intersection(r).area for r in rects)
        if a > 1e-6:
            areas[name] = a
    outside = allg.area - sum(areas.values())
    dom = max(areas, key=areas.get) if areas else "?"
    if n.startswith("CHASSIS") or "MH" in n:
        dom = "CHASSIS"
    net_domain[n] = dom
    if dom != "CHASSIS" and (len(areas) > 1 or outside > 1e-3):
        strays.append({"net": n, "domain": dom, "area_in": {k: round(v, 3) for k, v in areas.items()}, "area_in_barrier_band": round(outside, 4)})
out["nets_per_domain"] = dict(collections.Counter(net_domain.values()))
out["copper_in_barrier_bands_or_two_domains"] = sorted(strays, key=lambda s: -s["area_in_barrier_band"])

# ---- smallest gap between copper of different domains, per layer and over all layers seen from above
dom_union = collections.defaultdict(dict)
for n, d in net_union.items():
    for l, g in d.items():
        dom_union[net_domain[n]].setdefault(l, []).append(g)
dom_union = {k: {l: unary_union(gs) for l, gs in v.items()} for k, v in dom_union.items()}
gaps = []
from shapely.ops import nearest_points
for a, b in itertools.combinations(sorted(dom_union), 2):
    row = {"a": a, "b": b}
    best = None
    for l in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"):
        ga, gb = dom_union[a].get(l), dom_union[b].get(l)
        if ga is None or gb is None:
            continue
        dist = ga.distance(gb)
        row[l] = round(dist, 3)
        if best is None or dist < best[0]:
            pa, pb = nearest_points(ga, gb)
            best = (dist, l, [round(pa.x, 2), round(-pa.y, 2)])
    alla = unary_union(list(dom_union[a].values()))
    allb = unary_union(list(dom_union[b].values()))
    row["any_layer_to_any_layer"] = round(alla.distance(allb), 3)
    row["closest_at"] = best[2] if best else None
    row["closest_layer"] = best[1] if best else None
    gaps.append(row)
out["domain_gaps_mm"] = gaps

# what is at the closest approach of each pair (which pads)
pads = M["pads"]
ptree = STRtree([Point(p["pos"][0], -p["pos"][1]) for p in pads])
for row in gaps:
    if row["closest_at"]:
        i = ptree.nearest(Point(row["closest_at"][0], -row["closest_at"][1]))
        row["nearest_pad"] = f'{pads[i]["ref"]}.{pads[i]["num"]} ({pads[i]["net"]})'

# ---- smallest gap between different nets on each layer
spacing = {}
for l, ps in prims.items():
    geoms = [p["geom"] for p in ps]
    tree = STRtree(geoms)
    a, b = tree.query(geoms, predicate="dwithin", distance=0.26)
    best = []
    seen = set()
    for i, j in zip(a.tolist(), b.tolist()):
        if i >= j or ps[i]["root"] == ps[j]["root"]:
            continue
        dist = geoms[i].distance(geoms[j])
        key = (ps[i]["net"], ps[j]["net"], round(dist, 3))
        if key in seen:
            continue
        seen.add(key)
        pa, pb = nearest_points(geoms[i], geoms[j])
        best.append((round(dist, 4), ps[i]["net"], ps[j]["net"], [round(pa.x, 3), round(-pa.y, 3)], ps[i]["kind"] + "/" + ps[j]["kind"]))
    best.sort()
    hist = collections.Counter()
    for dist, *_ in best:
        hist["<0.10" if dist < 0.0999 else "<0.127" if dist < 0.127 else "<0.15" if dist < 0.1499 else "<0.20" if dist < 0.1999 else "<0.26"] += 1
    spacing[l] = {"min_mm": best[0][0] if best else None, "closest": best[:8], "pairs_by_gap": dict(hist)}
out["different_net_spacing"] = spacing

# ---- plated holes: ring left on each layer, and gap from the hole wall to other nets' copper
rings = collections.defaultdict(list)
hole_cu = []
for d in drills:
    c = Point(d["x"], d["y"])
    hole = c.buffer(d["dia"] / 2, quad_segs=32)
    for l, ps in prims.items():
        own = [p for p in ps if p["kind"] == "flash" and abs(p["pos"][0] - d["x"]) < 1e-3 and abs(p["pos"][1] - d["y"]) < 1e-3]
        if own:
            g = own[0]["geom"]
            ring = g.exterior.distance(c) - d["dia"] / 2
            rings[(d["func"].split(",")[-1], d["dia"], l)].append(round(ring, 4))
tree_by_layer = {l: STRtree([p["geom"] for p in ps]) for l, ps in prims.items()}
worst_hole = []
for d in drills:
    hole = Point(d["x"], d["y"]).buffer(d["dia"] / 2, quad_segs=32)
    for l, ps in prims.items():
        for i in tree_by_layer[l].query(hole, predicate="dwithin", distance=0.35).tolist():
            if ps[i]["net"] != d["net"]:
                worst_hole.append((round(hole.distance(ps[i]["geom"]), 4), l, d["net"], ps[i]["net"], [round(d["x"], 3), round(-d["y"], 3)], d["dia"]))
worst_hole.sort()
out["annular_ring_min"] = {f"{k[0]} {k[1]} mm on {k[2]}": min(v) for k, v in sorted(rings.items())}
out["hole_wall_to_other_net_copper"] = {"min_mm": worst_hole[0][0] if worst_hole else None, "closest": worst_hole[:6]}
hh = []
dtree = STRtree([Point(d["x"], d["y"]).buffer(d["dia"] / 2, quad_segs=32) for d in drills])
gs = dtree.geometries
a, b = dtree.query(gs, predicate="dwithin", distance=0.5)
for i, j in zip(a.tolist(), b.tolist()):
    if i < j:
        hh.append((round(gs[i].distance(gs[j]), 4), [round(drills[i]["x"], 3), round(-drills[i]["y"], 3)], drills[i]["dia"], drills[j]["dia"], drills[i]["net"], drills[j]["net"]))
hh.sort()
out["hole_to_hole"] = {"min_mm": hh[0][0] if hh else None, "closest": hh[:6]}

# ---- board outline and copper to the edge
import gerber_lib as G
edge = G.parse_gerber(f"{gdir}/{prefix}-Edge_Cuts.gm1")
from shapely.geometry import LineString
edge_lines = unary_union([LineString(p["pos"]) for p in edge if p["kind"] == "draw"])
eb = edge_lines.bounds
out["outline_bbox"] = [round(v, 3) for v in eb]
edge_gap = {}
for l, ps in prims.items():
    u = unary_union([p["geom"] for p in ps if not p["net"].startswith("CHASSIS")])
    edge_gap[l] = round(u.distance(edge_lines), 3)
out["copper_to_board_edge_mm"] = edge_gap

# ---- copper share per layer, whole board and by quadrant
board_area = (eb[2] - eb[0]) * (eb[3] - eb[1])
bal = {}
cx, cy = (eb[0] + eb[2]) / 2, (eb[1] + eb[3]) / 2
quads = {"left-top": box(eb[0], cy, cx, eb[3]), "right-top": box(cx, cy, eb[2], eb[3]),
         "left-bottom": box(eb[0], eb[1], cx, cy), "right-bottom": box(cx, eb[1], eb[2], cy)}
for l, ps in prims.items():
    u = unary_union([p["geom"] for p in ps])
    bal[l] = {"copper_pct": round(100 * u.area / board_area, 1),
              **{q: round(100 * u.intersection(b).area / b.area, 1) for q, b in quads.items()}}
out["copper_share"] = bal
json.dump(out, open(outfile, "w"), indent=1)
print(json.dumps(out, indent=1)[:9000])
