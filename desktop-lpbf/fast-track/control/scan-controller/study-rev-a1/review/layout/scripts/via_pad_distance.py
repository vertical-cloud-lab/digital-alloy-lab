#!/usr/bin/env python3
"""How far each via sits from surface-mount pads and solder mask openings, from the Gerbers and drill file.

    python3 via_pad_distance.py <gerber dir> <prefix> <board dump json> <out json>

For each via (a ViaDrill hit): the gap from the hole wall to the nearest SMD pad copper, the gap from the via's
copper ring to it, and the gap from the hole wall to the nearest solder mask opening on each side. The board dump
is used only to name the pad (reference and number).
"""
import collections
import json
import sys

from shapely import STRtree
from shapely.geometry import Point

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import gerber_lib as G

gdir, prefix, dump, outfile = sys.argv[1:5]
B = json.load(open(dump))
fcu = G.parse_gerber(f"{gdir}/{prefix}-F_Cu.gtl")
bcu = G.parse_gerber(f"{gdir}/{prefix}-B_Cu.gbl")
fmask = G.parse_gerber(f"{gdir}/{prefix}-F_Mask.gts")
bmask = G.parse_gerber(f"{gdir}/{prefix}-B_Mask.gbs")
drills = G.parse_drill(f"{gdir}/{prefix}-PTH.drl")
smd = [p for p in fcu if p["kind"] == "flash" and p["func"].startswith(("SMDPad", "HeatsinkPad"))]
smd_b = [p for p in bcu if p["kind"] == "flash" and p["func"].startswith(("SMDPad", "HeatsinkPad"))]
viapad = {(round(p["pos"][0], 4), round(p["pos"][1], 4)): p for p in fcu if p["kind"] == "flash" and p["func"] == "ViaPad"}
t_smd = STRtree([p["geom"] for p in smd])
t_fm = STRtree([p["geom"] for p in fmask])
t_bm = STRtree([p["geom"] for p in bmask]) if bmask else None

# name pads: nearest pad center in the board dump
pads = []
for fp in B["footprints"]:
    for p in fp["pads"]:
        if "F.Cu" in p["layers"] and p["drill"][0] == 0:
            pads.append((fp["ref"], p["num"], p["net"], p["pos"][0], -p["pos"][1], fp["value"]))
t_pad = STRtree([Point(p[3], p[4]) for p in pads])

rows = []
for d in drills:
    if "ViaDrill" not in d["func"]:
        continue
    c = Point(d["x"], d["y"])
    hole = c.buffer(d["dia"] / 2, quad_segs=32)
    vp = viapad.get((round(d["x"], 4), round(d["y"], 4)))
    ring = vp["geom"] if vp else c.buffer(0.3, quad_segs=32)
    i = t_smd.nearest(hole)
    g = smd[i]["geom"]
    pi = t_pad.nearest(Point(smd[i]["pos"]))
    row = {"x": round(d["x"], 4), "y": round(-d["y"], 4), "drill": d["dia"],
           "ring_dia": round(vp["aparams"][0], 3) if vp else None,
           "hole_to_pad": round(hole.distance(g), 4), "ring_to_pad": round(ring.distance(g), 4),
           "ring_overlaps_pad": ring.intersects(g), "center_in_pad": g.contains(c),
           "pad": f"{pads[pi][0]}.{pads[pi][1]}", "pad_net": pads[pi][2], "pad_value": pads[pi][5]}
    j = t_fm.nearest(hole)
    row["hole_to_front_mask_opening"] = round(hole.distance(fmask[j]["geom"]), 4)
    row["ring_to_front_mask_opening"] = round(ring.distance(fmask[j]["geom"]), 4)
    if t_bm is not None:
        j = t_bm.nearest(hole)
        row["hole_to_back_mask_opening"] = round(hole.distance(bmask[j]["geom"]), 4)
    rows.append(row)

def hist(key, edges):
    c = collections.Counter()
    for r in rows:
        v = r[key]
        for lo, hi in zip(edges, edges[1:]):
            if lo <= v < hi:
                c[f"{lo:.2f}-{hi:.2f}"] += 1
                break
        else:
            c[f">={edges[-1]:.2f}"] += 1
    return dict(sorted(c.items()))

edges = [0, 0.0001, 0.05, 0.099, 0.101, 0.15, 0.2, 0.3, 0.5, 1.0]
out = {"vias": len(rows),
       "hole_in_or_touching_pad": sum(r["hole_to_pad"] == 0 for r in rows),
       "hole_within_0.10_of_pad": sum(r["hole_to_pad"] < 0.0999 for r in rows),
       "ring_overlaps_pad": sum(r["ring_overlaps_pad"] for r in rows),
       "ring_within_0.10_of_pad_but_clear": sum((not r["ring_overlaps_pad"]) and r["ring_to_pad"] < 0.0999 for r in rows),
       "hist_hole_to_pad": hist("hole_to_pad", edges), "hist_ring_to_pad": hist("ring_to_pad", edges),
       "hist_hole_to_front_mask_opening": hist("hole_to_front_mask_opening", edges),
       "hist_ring_to_front_mask_opening": hist("ring_to_front_mask_opening", edges),
       "rows": sorted(rows, key=lambda r: r["hole_to_pad"])}
json.dump(out, open(outfile, "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))
print("closest 12:", [(r["pad"], r["hole_to_pad"], r["ring_to_pad"], r["hole_to_front_mask_opening"]) for r in out["rows"][:12]])
