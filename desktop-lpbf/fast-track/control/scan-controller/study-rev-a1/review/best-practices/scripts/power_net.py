"""Turn one routed net into a resistor-inductor network: nodes at pads, vias and track ends, one branch per track piece.

    python3 power_net.py board.kicad_pcb NET out.json

Each branch gets R = rho * length / (width * copper thickness) and L = l_per_mm * length. Used to find the copper
between a regulator and its capacitors and loads, and the IR drop under load. Read-only.
"""
import collections
import json
import math
import sys

from shapely.geometry import Point

from geom import Board

RHO = 1.72e-8 * 1.08                    # copper at about 45 C, ohm m
THICK = {"F.Cu": 35e-6, "B.Cu": 35e-6, "In1.Cu": 17.5e-6, "In2.Cu": 17.5e-6}   # 1 oz outer, 0.5 oz inner
L_PER_MM = {"F.Cu": 0.33e-9, "B.Cu": 0.33e-9, "In1.Cu": 0.5e-9, "In2.Cu": 0.5e-9}   # H per mm over a pour 0.21 mm away (estimate)
VIA_R, VIA_L = 1.5e-3, 1.0e-9           # one 0.3 mm plated via through 1.6 mm (estimate)


def extract(board, net):
    tr = [t for t in board.tracks if t["net"] == net]
    vias = [v for v in board.vias if v["net"] == net]
    pads = [p for p in board.pads if p["net"] == net]
    # cut every track where another track ends on it, where a via sits on it, and where it crosses a pad's center
    cuts = collections.defaultdict(list)
    for t in tr:
        for c in t["line"].coords:
            cuts[t["layer"]].append(c)
    for v in vias:
        for layer in THICK:
            cuts[layer].append((v["x"], v["y"]))
    for p in pads:
        for layer in p["shapes"]:
            cuts[layer].append((p["x"], p["y"]))
    pieces = []
    for t in tr:
        cut = [0.0, t["len"]]
        for (x, y) in cuts[t["layer"]]:
            q = Point(x, y)
            if t["line"].distance(q) < max(0.03, t["w"] / 2):
                s_ = t["line"].project(q)
                if 0.03 < s_ < t["len"] - 0.03:
                    cut.append(s_)
        cut = sorted(set(round(c, 3) for c in cut))
        for a, b in zip(cut, cut[1:]):
            pa, pb = t["line"].interpolate(a), t["line"].interpolate(b)
            pieces.append(dict(layer=t["layer"], w=t["w"], a=(pa.x, pa.y), b=(pb.x, pb.y), len=b - a))
    parent = {}

    def find(k):
        parent.setdefault(k, k)
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def union(a, b):
        parent[find(a)] = find(b)

    # track ends that touch on a layer are one node
    endk = []
    for i, pc in enumerate(pieces):
        for e in ("a", "b"):
            endk.append(((i, e), pc["layer"], pc[e], pc["w"]))
            find((i, e))
    grid = collections.defaultdict(list)
    for k, layer, (x, y), w in endk:
        grid[(layer, int(x * 4), int(y * 4))].append((k, x, y, w))
    for k, layer, (x, y), w in endk:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for k2, x2, y2, w2 in grid[(layer, int(x * 4) + dx, int(y * 4) + dy)]:
                    if k2 != k and math.hypot(x - x2, y - y2) < max(0.03, min(w, w2) / 2):
                        union(k, k2)
    names = {}
    for p in pads:
        pk = ("pad", p["ref"], p["num"])
        find(pk)
        names[pk] = f"{p['ref']}.{p['num']}"
        for layer, shp in p["shapes"].items():
            big = shp.buffer(0.03)
            for k, l2, xy, w in endk:
                if l2 == layer and big.contains(Point(xy)):
                    union(k, pk)
    for i, v in enumerate(vias):
        vk = ("via", i)
        find(vk)
        for k, layer, (x, y), w in endk:
            if math.hypot(x - v["x"], y - v["y"]) < v["d"] / 2:
                union(k, vk)
        for p in pads:
            if any(shp.buffer(0.02).intersects(v["hole"]) for shp in p["shapes"].values()):
                union(("pad", p["ref"], p["num"]), vk)
    ids = {}

    def nid(k):
        r = find(k)
        if r not in ids:
            ids[r] = f"n{len(ids)}"
        return ids[r]

    branches = []
    for i, pc in enumerate(pieces):
        a, b = nid((i, "a")), nid((i, "b"))
        if a == b:
            continue
        r = RHO * (pc["len"] * 1e-3) / (pc["w"] * 1e-3 * THICK[pc["layer"]])
        branches.append(dict(a=a, b=b, R=r, L=L_PER_MM[pc["layer"]] * pc["len"], layer=pc["layer"], w=pc["w"], len=round(pc["len"], 3),
                             mid=[round((pc["a"][0] + pc["b"][0]) / 2, 2), round((pc["a"][1] + pc["b"][1]) / 2, 2)]))
    padnode = {names[k]: nid(k) for k in names}
    return dict(net=net, pads=padnode, branches=branches, vias=len(vias))


def path(netw, a, b):
    """Lowest-resistance path between two pads: (ohm, henry, mm, [branches])."""
    import heapq
    adj = collections.defaultdict(list)
    for i, br in enumerate(netw["branches"]):
        adj[br["a"]].append((br["b"], i))
        adj[br["b"]].append((br["a"], i))
    src, dst = netw["pads"][a], netw["pads"][b]
    best = {src: (0.0, None, None)}
    pq = [(0.0, src)]
    while pq:
        d, n = heapq.heappop(pq)
        if n == dst:
            break
        if d > best[n][0]:
            continue
        for m, i in adj[n]:
            nd = d + netw["branches"][i]["R"]
            if m not in best or nd < best[m][0]:
                best[m] = (nd, n, i)
                heapq.heappush(pq, (nd, m))
    if dst not in best:
        return None
    used, n = [], dst
    while best[n][1] is not None:
        used.append(best[n][2])
        n = best[n][1]
    brs = [netw["branches"][i] for i in reversed(used)]
    return dict(ohm=round(sum(b["R"] for b in brs), 4), nH=round(sum(b["L"] for b in brs) * 1e9, 1), mm=round(sum(b["len"] for b in brs), 1),
                by_layer={k: round(sum(b["len"] for b in brs if b["layer"] == k), 1) for k in sorted({b["layer"] for b in brs})})


if __name__ == "__main__":
    B = Board(sys.argv[1])
    n = extract(B, sys.argv[2])
    print(len(n["pads"]), "pads,", len(n["branches"]), "branches,", len({b["a"] for b in n["branches"]} | {b["b"] for b in n["branches"]}), "nodes")
    src = sys.argv[4] if len(sys.argv) > 4 else None
    if src:
        for p in sorted(n["pads"]):
            if p != src:
                print(f"  {src} -> {p:10s}", path(n, src, p))
    json.dump(n, open(sys.argv[3], "w"), indent=0)
