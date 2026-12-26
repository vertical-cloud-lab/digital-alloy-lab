#!/usr/bin/env python3
"""Vias that sit next to a pad or via of ANOTHER net, on rev A and on round 2.

    python3 via_other_net.py <dump A> <dump B> <out JSON> [limit mm, default 0.30]

Moving a via off its own pad puts it between pads, so it can end up close to a neighbor's pad. The copper clearance
rule (0.15 mm) still holds, and the via is under solder mask, so nothing is wrong electrically. What changes is which
two nets a solder bridge or a mask flaw could join. This lists every via whose ring comes within the limit of a
surface-mount pad of another net (same side as the pad), and every pair of other-net vias whose rings are that close,
so the pairs can be read against the solder-fault study.
"""
import json
import sys

from shapely.geometry import Point, box
from shapely.strtree import STRtree

fa, fb, out = sys.argv[1:4]
LIM = float(sys.argv[4]) if len(sys.argv) > 4 else 0.30


def pad_shape(p):
    """Pad copper as a polygon. The dump gives KiCad's shape number (0 circle, 1 rectangle, 2 oval, 4 rounded
    rectangle, 6 custom), the size in the pad's own frame and its rotation; every pad here sits at a multiple of 90."""
    w, h = p["size"]
    x, y = p["pos"]
    if int(round(p.get("rot", 0) or 0)) % 180 == 90:
        w, h = h, w
    shape = p.get("shape", 1)
    if shape == 6:
        x0, y0, x1, y1 = p["bbox"]
        return box(x0, y0, x1, y1)
    if shape == 0 or (shape == 2 and abs(w - h) < 1e-6):
        return Point(x, y).buffer(w / 2, 32)
    if shape == 2:
        r = min(w, h) / 2
        return box(x - w / 2 + r, y - h / 2 + r, x + w / 2 - r, y + h / 2 - r).buffer(r, 16)
    if shape == 4:
        r = min(w, h) * (p.get("rratio") or 0.25)
        return box(x - w / 2 + r, y - h / 2 + r, x + w / 2 - r, y + h / 2 - r).buffer(r, 8)
    return box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def run(path):
    B = json.load(open(path))
    pads = []
    for f in B["footprints"]:
        for p in f["pads"]:
            if p.get("attrib") != 1 or not p["net"]:          # surface-mount pads with a net
                continue
            side = "F" if "F.Cu" in p["layers"] else "B" if "B.Cu" in p["layers"] else None
            if side is None:
                continue
            pads.append({"ref": f["ref"], "num": p["num"], "net": p["net"], "side": side, "g": pad_shape(p), "fitted": not f["dnp"], "value": f["value"]})
    tree = STRtree([p["g"] for p in pads])
    rows = []
    vias = B["vias"]
    for v in vias:
        ring = Point(*v["pos"]).buffer(v["dia"] / 2, 32)
        hole = Point(*v["pos"]).buffer(v["drill"] / 2, 32)
        for i in tree.query(ring.buffer(LIM)):
            p = pads[int(i)]
            if p["net"] == v["net"]:
                continue
            d = ring.distance(p["g"])
            if d <= LIM:
                rows.append({"via": [round(v["pos"][0], 3), round(v["pos"][1], 3)], "via_net": v["net"], "pad": f"{p['ref']}.{p['num']}", "pad_net": p["net"],
                             "part": p["value"], "side": p["side"], "ring_to_pad_mm": round(d, 3), "hole_to_pad_mm": round(hole.distance(p["g"]), 3)})
    vv = []
    for i, a in enumerate(vias):
        for b in vias[i + 1:]:
            if a["net"] == b["net"]:
                continue
            d = ((a["pos"][0] - b["pos"][0]) ** 2 + (a["pos"][1] - b["pos"][1]) ** 2) ** 0.5 - a["dia"] / 2 - b["dia"] / 2
            if d <= LIM:
                vv.append({"a": [round(a["pos"][0], 3), round(a["pos"][1], 3)], "a_net": a["net"], "b": [round(b["pos"][0], 3), round(b["pos"][1], 3)], "b_net": b["net"], "ring_to_ring_mm": round(d, 3)})
    rows.sort(key=lambda r: r["ring_to_pad_mm"])
    vv.sort(key=lambda r: r["ring_to_ring_mm"])
    return rows, vv


res = {"limit_mm": LIM}
for tag, path in (("a", fa), ("b", fb)):
    rows, vv = run(path)
    hist = {}
    for r in rows:
        k = "%.2f-%.2f" % (int(r["ring_to_pad_mm"] / 0.05) * 0.05, int(r["ring_to_pad_mm"] / 0.05) * 0.05 + 0.05)
        hist[k] = hist.get(k, 0) + 1
    res[tag] = {"board": path.split("/")[-1], "via_pad_pairs": len(rows), "by_distance": dict(sorted(hist.items())), "via_via_pairs": len(vv), "pairs": rows, "via_via": vv}
    print(tag, path.split("/")[-1], "via next to an other-net pad:", len(rows), dict(sorted(hist.items())), "| other-net via pairs:", len(vv))
json.dump(res, open(out, "w"), indent=1)
