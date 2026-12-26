#!/usr/bin/env python3
"""Copper path length from one pad to every other pad of a net, along its tracks and vias (no pours).

    python3 rail_path.py <board dump json> <net> <from ref.pad> [out json]

For a rail routed as tracks, this is the trace length (and so the resistance and inductance) between its source and
each capacitor and load. Path = shortest route over the net's track segments; vias join layers at zero length.
"""
import collections
import heapq
import json
import math
import sys

B = json.load(open(sys.argv[1]))
NET, SRC = sys.argv[2], sys.argv[3]
adj = collections.defaultdict(list)


def key(l, p):
    return (l, round(p[0], 3), round(p[1], 3))


segs = [t for t in B["tracks"] if t["net"] == NET]
for t in segs:
    a, b = key(t["layer"], t["start"]), key(t["layer"], t["end"])
    L = math.hypot(t["start"][0] - t["end"][0], t["start"][1] - t["end"][1])
    adj[a].append((b, L, t["width"], t["layer"]))
    adj[b].append((a, L, t["width"], t["layer"]))
for v in B["vias"]:
    if v["net"] == NET:
        ks = [key(l, v["pos"]) for l in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu")]
        for a in ks:
            for b in ks:
                if a != b:
                    adj[a].append((b, 0.0, 0, "via"))
nodes = [n for n in adj]
for t in segs:  # T-junctions: an endpoint on another segment's interior
    a, b = t["start"], t["end"]
    L = math.hypot(a[0] - b[0], a[1] - b[1])
    if L == 0:
        continue
    for n in nodes:
        if n[0] != t["layer"]:
            continue
        u = ((n[1] - a[0]) * (b[0] - a[0]) + (n[2] - a[1]) * (b[1] - a[1])) / L ** 2
        if 0.001 < u < 0.999 and abs((n[1] - a[0]) * (b[1] - a[1]) - (n[2] - a[1]) * (b[0] - a[0])) / L < 0.02:
            for end, frac in ((key(t["layer"], a), u), (key(t["layer"], b), 1 - u)):
                adj[n].append((end, frac * L, t["width"], t["layer"]))
                adj[end].append((n, frac * L, t["width"], t["layer"]))
pads = {}
cu_nodes = [n for n in adj if len(n) == 3]
for f in B["footprints"]:
    for p in f["pads"]:
        if p["net"] != NET:
            continue
        name = f"{f['ref']}.{p['num']}"
        bb = p["bbox"]
        pk = ("PAD", name)
        hits = 0
        for n in cu_nodes:
            if (n[0] == "F.Cu" or p["drill"][0] > 0) and bb[0] - 0.01 <= n[1] <= bb[2] + 0.01 and bb[1] - 0.01 <= n[2] <= bb[3] + 0.01:
                adj[pk].append((n, 0.0, 0, "pad"))
                adj[n].append((pk, 0.0, 0, "pad"))
                hits += 1
        pads[name] = (pk, hits, f["value"], p["pos"])
src = pads[SRC][0]
dist, prev = {src: 0.0}, {}
pq, c = [(0.0, 0, src)], 1
while pq:
    d, _, u = heapq.heappop(pq)
    if d > dist.get(u, 1e18):
        continue
    for v, L, w, lay in adj[u]:
        if d + L < dist.get(v, 1e18):
            dist[v] = d + L
            prev[v] = (u, L, w, lay)
            heapq.heappush(pq, (d + L, c, v))
            c += 1
rows = []
for name, (pk, nh, val, pos) in sorted(pads.items(), key=lambda kv: dist.get(kv[1][0], 9e9)):
    lay, u, nv = collections.Counter(), pk, 0
    while u in prev:
        pu, L, w, l = prev[u]
        if l == "via":
            nv += 1
        elif l != "pad":
            lay[f"{l} {w} mm"] += L
        u = pu
    rows.append({"pad": name, "value": val, "at": pos, "path_mm": None if pk not in dist else round(dist[pk], 1), "layer_changes": nv // 1,
                 "by_layer_width_mm": {k: round(v, 1) for k, v in lay.items()}})
    print("   %-7s %-14s at (%6.1f, %5.1f): %7s mm  layer changes %d  %s" % (name, val, pos[0], pos[1], rows[-1]["path_mm"], nv, rows[-1]["by_layer_width_mm"]))
if len(sys.argv) > 4:
    json.dump({"net": NET, "from": SRC, "rows": rows}, open(sys.argv[4], "w"), indent=1)
