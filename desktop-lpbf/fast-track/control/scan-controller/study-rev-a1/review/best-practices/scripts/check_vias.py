"""Vias against SMD pads: how far is each via's hole and ring from the nearest SMD pad, same net and other nets.

    python3 check_vias.py board.kicad_pcb out.json
"""
import collections
import json
import sys

from shapely.strtree import STRtree

from geom import Board

B = Board(sys.argv[1])
smd = [p for p in B.pads if p["smd"] and "F.Cu" in p["shapes"]]
shapes = [p["shapes"]["F.Cu"] for p in smd]
tree = STRtree(shapes)
rows = []
for v in B.vias:
    near = tree.query(v["ring"].buffer(1.5))
    best = dict(same_hole=9.0, same_ring=9.0, other_hole=9.0, other_ring=9.0)
    who = {}
    for i in near:
        p = smd[i]
        dh, dr = v["hole"].distance(shapes[i]), v["ring"].distance(shapes[i])
        k = "same" if p["net"] == v["net"] and p["net"] else "other"
        if dh < best[k + "_hole"]:
            best[k + "_hole"], best[k + "_ring"], who[k] = dh, dr, f"{p['ref']}:{p['num']}"
    rows.append(dict(x=v["x"], y=v["y"], net=v["net"], locked=v["locked"], d=v["d"], drill=v["drill"], **{k: round(x, 4) for k, x in best.items()}, **{f"near_{k}": w for k, w in who.items()}))


def hist(key, edges=(0.0, 0.05, 0.10, 0.127, 0.15, 0.20, 0.30, 0.50, 1.0, 9.0)):
    c = collections.Counter()
    for r in rows:
        for lo, hi in zip((-1,) + edges, edges):
            if lo < r[key] <= hi or (lo == -1 and r[key] <= 0):
                c[f"<= {hi}" if lo >= 0 else "0 (touching or inside)"] += 1
                break
    return dict(c)


out = dict(vias=len(rows), hole_to_same_net_pad=hist("same_hole"), ring_to_same_net_pad=hist("same_ring"),
           hole_to_other_net_pad=hist("other_hole"), ring_to_other_net_pad=hist("other_ring"),
           min_hole_same=min(rows, key=lambda r: r["same_hole"]), min_hole_other=min(rows, key=lambda r: r["other_hole"]),
           ring_touches_same_net_pad=sum(r["same_ring"] <= 0 for r in rows), hole_within_0p10=sum(min(r["same_hole"], r["other_hole"]) < 0.10 for r in rows),
           hole_within_0p15=sum(min(r["same_hole"], r["other_hole"]) < 0.15 for r in rows), hole_within_0p20=sum(min(r["same_hole"], r["other_hole"]) < 0.20 for r in rows),
           ring_within_0p10_other=sum(r["other_ring"] < 0.10 for r in rows))
json.dump(dict(summary=out, rows=rows), open(sys.argv[2], "w"), indent=0)
for k, v in out.items():
    print(k, v)
