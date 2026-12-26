#!/usr/bin/env python3
"""Vias that sit in the gap between the two pads of a two-pad surface-mount part.

    vias_between_pads.py <board dump json> [<board dump json> ...] <out json>

The gap is the rectangle between the facing edges of the two pads, as wide as the pads. A via counts when at least
half of its ring's area is inside that rectangle. For each one the output gives the distance from the ring's edge to
the pad on the other net (the pad it could be bridged to by a solder ball or a mask flaw).
"""
import json
import sys

from shapely.geometry import Point, box


def gaps(board):
    for fp in board["footprints"]:
        pads = [p for p in fp["pads"] if p["num"] and p["attrib"] == 1 and any(l.endswith(".Cu") for l in p["layers"])]
        if len(pads) != 2 or len({p["num"] for p in pads}) != 2:
            continue
        a, b = (p["bbox"] for p in pads)
        if a[2] <= b[0] or b[2] <= a[0]:                      # side by side along x
            lo, hi = (a, b) if a[2] <= b[0] else (b, a)
            g = box(lo[2], min(a[1], b[1]), hi[0], max(a[3], b[3]))
        elif a[3] <= b[1] or b[3] <= a[1]:                    # along y
            lo, hi = (a, b) if a[3] <= b[1] else (b, a)
            g = box(min(a[0], b[0]), lo[3], max(a[2], b[2]), hi[1])
        else:
            continue
        yield fp, pads, g


def scan(board):
    rows = []
    vias = [(Point(*v["pos"]).buffer(v["dia"] / 2, 32), v) for v in board["vias"]]
    for fp, pads, g in gaps(board):
        for ring, v in vias:
            if not ring.intersects(g):
                continue
            share = ring.intersection(g).area / ring.area
            if share < 0.5:
                continue
            others = [box(*p["bbox"]) for p in pads if p["net"] != v["net"]]
            rows.append({"ref": fp["ref"], "value": fp["value"], "fp": fp["fpid"].split(":")[-1],
                         "fitted": not fp["dnp"], "nets": [p["net"] for p in pads], "via_net": v["net"],
                         "via": v["pos"], "share_of_ring_in_gap": round(share, 2),
                         "ring_to_other_pad": round(min((ring.distance(o) for o in others), default=-1.0), 3)})
    return sorted(rows, key=lambda r: (r["ring_to_other_pad"], r["ref"]))


if __name__ == "__main__":
    out = {}
    for path in sys.argv[1:-1]:
        rows = scan(json.load(open(path)))
        out[path] = rows
        near = [r for r in rows if 0 <= r["ring_to_other_pad"] < 0.3]
        print(f"{path}: {len(rows)} vias between a two-pad part's pads; {len(near)} within 0.3 mm of the other pad:",
              ", ".join(f"{r['ref']} {r['ring_to_other_pad']}" for r in near))
    json.dump(out, open(sys.argv[-1], "w"), indent=1)
