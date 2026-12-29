#!/usr/bin/env python3
"""How each pad meets its pour, measured on the Gerber copper: spokes or solid.

    python3 thermal_relief.py <gerber dir> <prefix> <dump.json> <out.json>

For every pad of the board file whose net has a pour on a layer (the nets come from the board file, the pour copper
from the Gerber of that layer), the share of a thin ring just outside the pad (0.05 to 0.25 mm from its edge, following
the pad's own shape) that is pour copper. A pad joined by 0.4 mm spokes across a 0.3 mm gap shows a small share, a
pad flooded solid shows nearly all of it, and a pad the pour does not reach shows none. Tracks are not counted, so a
pad fed only by a track shows none.
"""
import math
import collections
import json
import sys

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
from shapely import STRtree

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import gerber_lib as G

gdir, prefix, dump, outp = sys.argv[1:5]
b = json.load(open(dump))
LAYERS = [("F.Cu", "F_Cu.gtl"), ("In1.Cu", "In1_Cu.g1"), ("In2.Cu", "In2_Cu.g2"), ("B.Cu", "B_Cu.gbl")]
pour_nets = collections.defaultdict(set)
for z in b["zones"]:
    if not z.get("is_rule_area"):
        for l in z["layers"]:
            pour_nets[l].add(z["net"])


def shape_of(p):
    """The pad's copper in Gerber coordinates (y up): circle, oval or box."""
    x, y = p["pos"][0], -p["pos"][1]
    w, h = p["size"]
    if p["shape"] == 0:
        return Point(x, y).buffer(w / 2, 32)
    if p["shape"] == 2:
        x0, y0, x1, y1 = p["bbox"]
        bw, bh = x1 - x0, y1 - y0
        r = min(bw, bh) / 2
        d = (max(bw, bh) - 2 * r) / 2
        ends = [(x - d, y), (x + d, y)] if bw >= bh else [(x, y - d), (x, y + d)]
        return LineString(ends).buffer(r, 32) if d > 1e-6 else Point(x, y).buffer(r, 32)
    x0, y0, x1, y1 = p["bbox"]
    return box(x0, -y1, x1, -y0)


rows = []
for layer, ext in LAYERS:
    prims = G.parse_gerber(f"{gdir}/{prefix}-{ext}")
    regions = [p["geom"] for p in prims if p["kind"] == "region" and p.get("dark", True)]
    regions = [g if g.is_valid else g.buffer(0) for g in regions]
    tree = STRtree(regions)
    for f in b["footprints"]:
        for p in f["pads"]:
            if not p["num"] or layer not in p["layers"] or p["net"] not in pour_nets[layer]:
                continue
            pad = shape_of(p)
            ring = pad.buffer(0.25).difference(pad.buffer(0.05))
            near = [regions[i] for i in tree.query(ring)]
            cu = unary_union([g.intersection(ring) for g in near]) if near else None
            share = (cu.area / ring.area) if cu is not None else 0.0
            rows.append(dict(ref=f["ref"], pad=p["num"], net=p["net"], layer=layer, through_hole=p["drill"][0] > 0,
                             pour_share_of_ring=round(share, 3)))
kinds = collections.Counter()
for r in rows:
    s = r["pour_share_of_ring"]
    r["how"] = "none" if s < 0.02 else ("spokes" if s < 0.6 else "solid")
    kinds[(r["layer"], r["how"])] += 1
solid = sorted({(r["ref"], r["pad"], r["net"]) for r in rows if r["how"] == "solid"})
print("pads by layer and connection:", dict(sorted(kinds.items())))
print("solid:", collections.Counter(s[0] for s in solid))
th = [r for r in rows if r["through_hole"] and r["how"] != "none"]
print("through-hole pads joined to a pour:", collections.Counter((r["how"]) for r in th),
      "| largest share among spoked ones:", max((r["pour_share_of_ring"] for r in rows if r["how"] == "spokes"), default=0))
json.dump(dict(counts={f"{k[0]} {k[1]}": v for k, v in sorted(kinds.items())}, solid=solid, rows=rows), open(outp, "w"), indent=0)
