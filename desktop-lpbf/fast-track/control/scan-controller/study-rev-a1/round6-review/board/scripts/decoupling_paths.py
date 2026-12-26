"""Copper path from every IC pad on a supply rail to the nearest capacitor on that rail (this review's own code).

    python3 decoupling_paths.py DUMP.json

My first decoupling table (layout_checks.py, section C) gave one line per IC and rail: the pin nearest a capacitor,
by straight line. That hides a second pin of the same rail on the far side of a package. Here every pad is listed,
with the shortest path along the rail's own tracks and vias (the rails have no pours; only the grounds do), next to
the straight-line distance. A via counts as 0 mm. Two pieces of copper are joined wherever they overlap, not only
where a track ends on a center point.
"""
import heapq
import json
import math
import sys
from collections import defaultdict

from shapely.affinity import rotate
from shapely.geometry import LineString, Point, box

d = json.load(open(sys.argv[1]))
nets = {int(k): v for k, v in d["nets"].items()}
GROUNDS = {"GND", "GND_H", "GND_L", "0V_F", "CHASSIS", "CHASSIS_E"}
LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
fitted = {fp["ref"]: (not fp["dnp"]) for fp in d["footprints"]}
vals = {fp["ref"]: fp["value"] for fp in d["footprints"]}


def on_layer(p, L):
    return L in p["layers"] or "*.Cu" in p["layers"]


def rails():
    out = set()
    for fp in d["footprints"]:
        for p in fp["pads"]:
            n = p.get("net") or ""
            if n.startswith("+") or n in ("VSYS", "VBUS"):
                out.add(n)
    return sorted(out)


def closest(seg, x, y):
    x1, y1, x2, y2 = seg["x1"], seg["y1"], seg["x2"], seg["y2"]
    ln2 = (x2 - x1) ** 2 + (y2 - y1) ** 2
    t = 0.0 if ln2 < 1e-12 else max(0.0, min(1.0, ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / ln2))
    return x1 + t * (x2 - x1), y1 + t * (y2 - y1)


def build(net):
    segs = [s for s in d["segments"] if nets[s["net"]] == net]
    vias = [v for v in d["vias"] if nets[v["net"]] == net]
    pads = [(fp["ref"], p) for fp in d["footprints"] for p in fp["pads"] if (p.get("net") or "") == net]
    pts = defaultdict(set)     # layer -> points that split the tracks lying on them
    extra = []                 # (node a, node b, length): joins between overlapping copper

    def k(L, x, y):
        return (L, round(x, 3), round(y, 3))

    for s in segs:
        pts[s["layer"]].add((round(s["x1"], 3), round(s["y1"], 3)))
        pts[s["layer"]].add((round(s["x2"], 3), round(s["y2"], 3)))
    # track ends that land on another track's copper
    for s in segs:
        for (ex, ey) in ((s["x1"], s["y1"]), (s["x2"], s["y2"])):
            for t in segs:
                if t is s or t["layer"] != s["layer"]:
                    continue
                qx, qy = closest(t, ex, ey)
                dist = math.hypot(qx - ex, qy - ey)
                if dist <= (s["w"] + t["w"]) / 2 - 0.01:
                    pts[t["layer"]].add((round(qx, 3), round(qy, 3)))
                    if dist > 1e-4:
                        extra.append((k(s["layer"], ex, ey), k(t["layer"], qx, qy), dist))
    # vias: every track whose copper overlaps the via's pad on any layer
    for v in vias:
        vn = ("via", round(v["x"], 3), round(v["y"], 3))
        for t in segs:
            qx, qy = closest(t, v["x"], v["y"])
            dist = math.hypot(qx - v["x"], qy - v["y"])
            if dist <= v["size"] / 2 + t["w"] / 2 - 0.01:
                pts[t["layer"]].add((round(qx, 3), round(qy, 3)))
                extra.append((vn, k(t["layer"], qx, qy), dist))
    # pads: every track whose copper overlaps the pad (taken as its rectangle, turned by its angle)
    padnode = {}
    for ref, p in pads:
        node = ("pad", ref, p["num"], round(p["x"], 3), round(p["y"], 3))
        padnode[(ref, p["num"], round(p["x"], 3), round(p["y"], 3))] = node
        rect = rotate(box(p["x"] - p["w"] / 2, p["y"] - p["h"] / 2, p["x"] + p["w"] / 2, p["y"] + p["h"] / 2), -p.get("rot", 0.0), origin=(p["x"], p["y"]))
        c = Point(p["x"], p["y"])
        for t in segs:
            if not on_layer(p, t["layer"]):
                continue
            line = LineString([(t["x1"], t["y1"]), (t["x2"], t["y2"])]) if (t["x1"], t["y1"]) != (t["x2"], t["y2"]) else Point(t["x1"], t["y1"])
            part = line.intersection(rect.buffer(max(t["w"] / 2 - 0.01, 0.001)))
            if part.is_empty:
                continue
            q = part.interpolate(part.project(c)) if part.geom_type == "LineString" else Point(*closest(t, p["x"], p["y"]))
            pts[t["layer"]].add((round(q.x, 3), round(q.y, 3)))
            extra.append((node, k(t["layer"], q.x, q.y), q.distance(c)))
        for v in vias:   # a via standing in the pad
            if Point(v["x"], v["y"]).distance(rect) <= v["size"] / 2 - 0.01:
                extra.append((node, ("via", round(v["x"], 3), round(v["y"], 3)), math.hypot(v["x"] - p["x"], v["y"] - p["y"])))
    # pads of two parts that overlap do not occur; pads of one part on one net (U1's pad and pin) join through tracks
    g = defaultdict(list)

    def edge(a, b, w):
        g[a].append((b, w))
        g[b].append((a, w))

    for s in segs:
        L = s["layer"]
        x1, y1, x2, y2 = s["x1"], s["y1"], s["x2"], s["y2"]
        ln = math.hypot(x2 - x1, y2 - y1)
        on = []
        for (px, py) in pts[L]:
            qx, qy = closest(s, px, py)
            if math.hypot(qx - px, qy - py) < 0.005:
                t = 0.0 if ln < 1e-9 else math.hypot(qx - x1, qy - y1) / ln
                on.append((t, (px, py)))
        on.sort()
        for (t1, p1), (t2, p2) in zip(on, on[1:]):
            edge(k(L, *p1), k(L, *p2), (t2 - t1) * ln)
    for a, b, w in extra:
        edge(a, b, w)
    return g, pads, padnode


def dijkstra(g, src):
    dist = {src: 0.0}
    hq = [(0.0, 0, src)]
    n = 0
    while hq:
        dd, _, u = heapq.heappop(hq)
        if dd > dist.get(u, 1e18):
            continue
        for v, w in g[u]:
            nd = dd + w
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                n += 1
                heapq.heappush(hq, (nd, n, v))
    return dist


rows = []
unreached = []
for net in rails():
    g, pads, padnode = build(net)
    caps = [(ref, p) for ref, p in pads if ref.startswith("C") and fitted[ref]]
    ics = [(ref, p) for ref, p in pads if (ref[0] in "UA" or ref.startswith("PS")) and fitted[ref]]
    for ref, p in ics:
        node = padnode[(ref, p["num"], round(p["x"], 3), round(p["y"], 3))]
        dist = dijkstra(g, node)
        best = None
        for cref, cp in caps:
            cn = padnode[(cref, cp["num"], round(cp["x"], 3), round(cp["y"], 3))]
            path = dist.get(cn)
            if path is None:
                unreached.append((ref, p["num"], net, cref))
                continue
            straight = math.hypot(cp["x"] - p["x"], cp["y"] - p["y"])
            if best is None or path < best[0]:
                best = (path, straight, cref)
        ns = min(((math.hypot(cp["x"] - p["x"], cp["y"] - p["y"]), cref) for cref, cp in caps), default=(None, None))
        rows.append((best[0] if best else -1.0, ref, p["num"], net, best, ns))
print(f"IC pads on supply rails: {len(rows)}; pad-to-capacitor pairs my copper graph could not join: {len(unreached)}"
      + (" (the netlist check finds no open, so each of these is a gap in this script's joins, not in the board)" if unreached else ""))
for u in unreached[:20]:
    print("   not joined:", u)
print()
print(f"{'part':5} {'value':18} {'pad':>4} {'rail':9} {'nearest capacitor by copper':>28} {'path':>6} {'straight':>9}   nearest by straight line")
for path, ref, num, net, best, ns in sorted(rows, key=lambda r: -r[0]):
    if best is None:
        print(f"{ref:5} {vals[ref][:18]:18} {num:>4} {net:9} {'(no capacitor reached)':>28}" + (f" {'':6} {'':9}   {ns[1]} {ns[0]:.2f}" if ns[1] else "   no fitted capacitor on this rail"))
        continue
    print(f"{ref:5} {vals[ref][:18]:18} {num:>4} {net:9} {best[2] + ' ' + vals[best[2]][:8]:>28} {best[0]:6.2f} {best[1]:9.2f}   {ns[1]} {ns[0]:.2f}")
