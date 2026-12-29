"""Every place where copper of two isolated domains is closer than the 3.5 mm barrier width (this review's own code).

    python3 isolation_spots.py DUMP.json DESIGN_DIR

Pads, tracks, vias and pour fills, each layer on its own. Domains come from the schematic source as in isolation.py:
nets are joined through every part that does not carry two grounds. CHASSIS and CHASSIS_E are left out (they are tied
to a domain on purpose). One line per pair of copper objects, nearest first.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from shapely.ops import nearest_points
from shapely.strtree import STRtree

sys.path.insert(0, str(Path(__file__).parent))
from copper import CU, copper  # noqa: E402

d = json.load(open(sys.argv[1]))
sys.path.insert(0, sys.argv[2])
import design  # noqa: E402

GROUNDS = {"GND": "LOGIC", "GND_H": "HEAD", "GND_L": "LASER", "0V_F": "FIELD", "CHASSIS": "CHASSIS", "CHASSIS_E": "CHASSIS_E"}
parent = {}


def find(a):
    parent.setdefault(a, a)
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


for p in design.PARTS:
    nets = [n for n in p.pins.values() if n]
    if len({n for n in nets if n in GROUNDS}) > 1 or p.ref.startswith(("J", "MH", "TP")):
        for n in nets:
            find(n)
        continue
    for a, b in zip(nets, nets[1:]):
        parent[find(a)] = find(b)
dom_of = {find(n): g for n, g in GROUNDS.items()}
net_dom = {n: dom_of.get(find(n)) for n in list(parent)}
ISO = ("LOGIC", "HEAD", "LASER", "FIELD")
LIMIT = 3.5
cu = copper(d)
total = 0
for L in CU:
    objs = {k: [] for k in ISO}
    for net, items in cu[L].items():
        dom = net_dom.get(net)
        if dom in ISO:
            for g, kind, ref in items:
                objs[dom].append((g, kind, ref or "", net))
    rows = []
    for i, a in enumerate(ISO):
        for b in ISO[i + 1:]:
            if not objs[a] or not objs[b]:
                continue
            tree = STRtree([o[0] for o in objs[b]])
            for ga, ka, ra, na in objs[a]:
                for j in tree.query(ga.buffer(LIMIT)):
                    gb, kb, rb, nb = objs[b][j]
                    dist = ga.distance(gb)
                    if dist < LIMIT - 1e-4:
                        pa, pb = nearest_points(ga, gb)
                        rows.append((round(dist, 3), a, f"{ka} {ra} ({na})".replace("  ", " "), b, f"{kb} {rb} ({nb})".replace("  ", " "), (round(pa.x, 2), round(pa.y, 2)), (round(pb.x, 2), round(pb.y, 2))))
    rows.sort()
    # one line per pair of descriptions (a track made of several segments repeats otherwise)
    seen, out = set(), []
    for r in rows:
        key = (r[1], r[2], r[3], r[4])
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    total += len(out)
    print(f"{L}: {len(out)} pairs of copper objects of two isolated domains closer than {LIMIT} mm")
    for r in out:
        print(f"   {r[0]:.3f} mm  {r[1]} {r[2]} at {r[5]}  to  {r[3]} {r[4]} at {r[6]}")
print(f"\ntotal {total}")
