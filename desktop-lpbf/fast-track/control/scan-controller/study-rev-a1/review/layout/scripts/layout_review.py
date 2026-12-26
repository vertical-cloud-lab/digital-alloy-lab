#!/usr/bin/env python3
"""Layout-engineering measurements on a Gerber set: capacitor-to-via distance, plane voids, tracks over voids.

    python3 layout_review.py <gerber dir> <prefix> <board dump json> <schematic .net> <design.py dir> <out json>
"""
import collections
import json
import math
import sys

from shapely import STRtree
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import copper_model

gdir, prefix, dump, netfile, ddir, outfile = sys.argv[1:7]
sys.path.insert(0, ddir)
import design as D

M = copper_model.load(gdir, prefix, dump, netfile)
prims, drills, pads, B = M["prims"], M["drills"], M["pads"], M["board"]
out = {}
GNDS = {g for g, _ in D.DOMAINS.values()}
SUPPLY = lambda n: n.startswith("+") or n in ("VSYS",)

# ---- A. two-pad capacitors between a supply and a ground: how far each pad is from a via to its plane or rail
vias = [d for d in drills if "ViaDrill" in d["func"]]
by_net = collections.defaultdict(list)
for v in vias:
    by_net[v["net"]].append(v)
caps = collections.defaultdict(dict)
for p in pads:
    if p["ref"].startswith("C") and p["smd"]:
        caps[p["ref"]][p["num"]] = p
rows = []
for ref, pp in sorted(caps.items(), key=lambda kv: (len(kv[0]), kv[0])):
    if len(pp) != 2:
        continue
    nets = [pp[k]["net"] for k in sorted(pp)]
    if not any(n in GNDS for n in nets):
        continue
    row = {"ref": ref, "value": pp["1"]["value"], "nets": nets}
    tot = 0.0
    for k in sorted(pp):
        p = pp[k]
        bb = p["bbox"]
        padbox = box(bb[0], -bb[3], bb[2], -bb[1])
        best = None
        for v in by_net.get(p["net"], []):
            dist = padbox.distance(Point(v["x"], v["y"]))
            if best is None or dist < best:
                best = dist
        # a pad that sits in a same-net pour on its own layer needs no via of its own
        row[f"pad{k}_edge_to_via_center_mm"] = None if best is None else round(best, 3)
        tot += best or 0.0
    row["sum_mm"] = round(tot, 3)
    rows.append(row)
out["capacitor_via_distance"] = rows

# ---- B. voids in the plane layer In1.Cu (clearance holes that merged into slots)
edge = box(0, -D.BOARD_H, D.BOARD_W, 0)
in1 = unary_union([p["geom"] for p in prims["In1.Cu"]])
void = edge.difference(in1)
vlist = []
for g in (void.geoms if hasattr(void, "geoms") else [void]):
    if g.area < 0.05:
        continue
    mrr = g.minimum_rotated_rectangle
    xs, ys = mrr.exterior.coords.xy
    sides = sorted([math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(2)])
    c = g.representative_point()
    vlist.append({"area_mm2": round(g.area, 3), "long_mm": round(sides[1], 2), "short_mm": round(sides[0], 2), "at": [round(c.x, 2), round(-c.y, 2)]})
vlist.sort(key=lambda v: -v["long_mm"])
out["in1_voids"] = {"count": len(vlist), "longer_than_3mm": [v for v in vlist if v["long_mm"] > 3.0],
                    "hist_long_mm": dict(collections.Counter("<1.2" if v["long_mm"] < 1.2 else "<2" if v["long_mm"] < 2 else "<3" if v["long_mm"] < 3 else ">=3" for v in vlist))}

# ---- C. signal tracks and the plane next to them: length of each net's outer-layer and In2 tracks that is not over In1 copper
in1_by_net = collections.defaultdict(list)
for p in prims["In1.Cu"]:
    in1_by_net[p["net"]].append(p["geom"])
in1_gnd = unary_union([g for n, gs in in1_by_net.items() if n in GNDS for g in gs])
in2_gnd = unary_union([p["geom"] for p in prims["In2.Cu"] if p["net"] in GNDS and p["kind"] == "region"])
off = collections.defaultdict(lambda: collections.defaultdict(float))
tot = collections.defaultdict(lambda: collections.defaultdict(float))
for t in B["tracks"]:
    l = t["layer"]
    line = LineString([(t["start"][0], -t["start"][1]), (t["end"][0], -t["end"][1])])
    if line.length == 0:
        continue
    ref = in1_gnd if l in ("F.Cu", "In2.Cu") else in2_gnd
    tot[t["net"]][l] += line.length
    off[t["net"]][l] += line.difference(ref).length
    if l == "B.Cu":
        off[t["net"]]["B.Cu no In2 pour and no In1 plane"] += line.difference(ref).difference(in1_gnd).length
res = {}
for n in sorted(tot):
    r = {}
    for l in ("F.Cu", "In2.Cu", "B.Cu"):
        if tot[n][l]:
            r[l] = [round(tot[n][l], 2), round(off[n][l], 2)]
    if tot[n]["B.Cu"]:
        r["B.Cu_over_nothing"] = round(off[n]["B.Cu no In2 pour and no In1 plane"], 2)
    res[n] = r
out["track_len_and_len_off_reference"] = res
out["totals"] = {l: [round(sum(tot[n][l] for n in tot), 1), round(sum(off[n][l] for n in tot), 1)] for l in ("F.Cu", "In2.Cu", "B.Cu")}
json.dump(out, open(outfile, "w"), indent=1)
print("caps:", len(rows), "| In1 voids:", out["in1_voids"]["count"], out["in1_voids"]["hist_long_mm"], "| totals [len, len off reference]:", out["totals"])
