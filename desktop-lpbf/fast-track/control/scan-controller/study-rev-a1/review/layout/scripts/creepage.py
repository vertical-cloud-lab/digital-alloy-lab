#!/usr/bin/env python3
"""Creepage: the shortest path over the board's surface between copper of two isolated domains.

    python3 creepage.py name=<dump.json> [name=<dump.json> ...] <design.py dir> <out.json>

The board has no slot in it, so over open board the surface path equals the copper gap that copper_checks.py
measures (3.5 mm at every barrier). The short paths are under the parts that bridge a barrier, between their own
pads. This lists every part with pads in two domains and the smallest gap between two such pads, on the outer
layers where a surface exists. A net's domain is where most of its pads are (design.py's regions).
"""
import collections
import json
import sys

from shapely.geometry import Point, box

*pairs, ddir, outpath = sys.argv[1:]
sys.path.insert(0, ddir)
import design as D


def pad_shape(p):
    w, h = p["size"]
    x, y = p["pos"]
    if int(round(p.get("rot", 0) or 0)) % 180 == 90:
        w, h = h, w
    shape = p.get("shape", 1)
    if shape == 6:
        return box(*p["bbox"])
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
    REG = {name: [box(*r) for r in rects] for name, (gnd, rects) in D.DOMAINS.items()}
    votes = collections.defaultdict(collections.Counter)
    for f in B["footprints"]:
        for p in f["pads"]:
            if not p["net"] or p["net"].startswith("unconnected"):
                continue
            pt = Point(*p["pos"])
            for name, rects in REG.items():
                if any(r.contains(pt) for r in rects):
                    votes[p["net"]][name] += 1
    dom = {}
    for n, c in votes.items():
        dom[n] = "CHASSIS" if n.startswith("CHASSIS") else c.most_common(1)[0][0]
    for name, (gnd, _) in D.DOMAINS.items():
        dom[gnd] = name
    split = sorted(n for n, c in votes.items() if len(c) > 1 and not n.startswith("CHASSIS"))
    rows = []
    for f in B["footprints"]:
        pads = [(p, dom.get(p["net"])) for p in f["pads"] if dom.get(p["net"])]
        doms = sorted({d for _, d in pads})
        if len(doms) < 2:
            continue
        best = None
        for i, (a, da) in enumerate(pads):
            for b, db in pads[i + 1:]:
                if da == db:
                    continue
                g = pad_shape(a).distance(pad_shape(b))
                if best is None or g < best[0]:
                    best = (g, a, da, b, db)
        rows.append({"ref": f["ref"], "value": f["value"], "footprint": f["fpid"], "fitted": not f["dnp"], "domains": doms,
                     "smallest_pad_gap_mm": round(best[0], 3),
                     "between": [f"{f['ref']}.{best[1]['num']} {best[1]['net']} ({best[2]})", f"{f['ref']}.{best[3]['num']} {best[3]['net']} ({best[4]})"]})
    rows.sort(key=lambda r: r["smallest_pad_gap_mm"])
    return {"parts_bridging_two_domains": rows, "nets_with_pads_in_two_regions": split}


res = {}
for pr in pairs:
    name, path = pr.split("=", 1)
    res[name] = run(path)
    print(name, len(res[name]["parts_bridging_two_domains"]), "parts bridge two domains; nets with pads in two regions:", res[name]["nets_with_pads_in_two_regions"])
    for r in res[name]["parts_bridging_two_domains"]:
        print(f"   {r['ref']:5s} {r['value'][:22]:22s} {'/'.join(r['domains']):16s} {r['smallest_pad_gap_mm']:6.2f}  {r['between'][0]} | {r['between'][1]}" + ("" if r["fitted"] else "  (not fitted)"))
json.dump(res, open(outpath, "w"), indent=1)
