"""Second look at the barriers: the smallest distance between two isolated domains when the pads of the parts that
bridge the barrier are left out (what tracks, vias and pours keep), and the pad gap of each bridging part.

    python3 isolation_detail.py DUMP.json DESIGN_DIR
"""
import itertools
import json
import sys
from pathlib import Path

from shapely.ops import nearest_points, unary_union

sys.path.insert(0, str(Path(__file__).parent))
from copper import CU, copper, pad_shape  # noqa: E402

d = json.load(open(sys.argv[1]))
sys.path.insert(0, sys.argv[2])
import design  # noqa: E402

GROUNDS = {"GND": "LOGIC", "GND_H": "HEAD", "GND_L": "LASER", "0V_F": "FIELD"}
parent = {}


def find(a):
    parent.setdefault(a, a)
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


bridging = set()
for p in design.PARTS:
    nets = [n for n in p.pins.values() if n]
    if len({n for n in nets if n in ("GND", "GND_H", "GND_L", "0V_F", "CHASSIS", "CHASSIS_E")}) > 1:
        bridging.add(p.ref)
        continue
    if p.ref.startswith(("J", "MH", "TP")):
        continue
    for a, b in zip(nets, nets[1:]):
        parent[find(a)] = find(b)
dom = {find(n): g for n, g in GROUNDS.items()}
net_dom = {n: dom.get(find(n)) for n in list(parent)}
cu = copper(d)
print("bridging parts:", sorted(bridging))
print("\nsmallest distance between domains, pads of bridging parts left out:")
for L in CU:
    by = {}
    for net, items in cu[L].items():
        g = [x for x, kind, ref in items if not (kind == "pad" and ref.split(".")[0] in bridging)]
        if net_dom.get(net) and g:
            by.setdefault(net_dom[net], []).extend(g)
    by = {k: unary_union(v) for k, v in by.items()}
    for a, b in itertools.combinations(["LOGIC", "HEAD", "LASER", "FIELD"], 2):
        if a in by and b in by:
            dist = by[a].distance(by[b])
            if dist < 20:
                pa, pb = nearest_points(by[a], by[b])
                print(f"  {L:7s} {a:6s} {b:6s} {dist:6.3f} mm at ({pa.x:.2f}, {pa.y:.2f}) - ({pb.x:.2f}, {pb.y:.2f})")
print("\nbridging parts: smallest gap between pads of different domains on the part, and from each pad to other-domain copper that is not its own part's:")
fps = {f["ref"]: f for f in d["footprints"]}
allcu = {L: {} for L in CU}
for L in CU:
    for net, items in cu[L].items():
        if net_dom.get(net):
            for g, kind, ref in items:
                allcu[L].setdefault(net_dom[net], []).append((g, kind, ref))
for ref in sorted(bridging):
    f = fps[ref]
    pads = [(p, pad_shape(p), net_dom.get(p["net"])) for p in f["pads"] if p["net"] and net_dom.get(p["net"])]
    best = None
    for (p1, g1, d1), (p2, g2, d2) in itertools.combinations(pads, 2):
        if d1 != d2:
            dist = g1.distance(g2)
            if best is None or dist < best[0]:
                best = (dist, p1["num"], p2["num"], d1, d2)
    other = None
    for p, g, dm in pads:
        layers = CU if p["type"] == "thru_hole" else ["F.Cu"]
        for L in layers:
            for dm2, items in allcu[L].items():
                if dm2 == dm:
                    continue
                for g2, kind, r2 in items:
                    if kind == "pad" and r2.split(".")[0] == ref:
                        continue
                    dist = g.distance(g2)
                    if other is None or dist < other[0]:
                        other = (dist, p["num"], dm, kind, r2, dm2, L)
    print(f"  {ref:5s} pad to pad: {best[0]:.3f} mm (pads {best[1]} {best[3]} / {best[2]} {best[4]});"
          f" pad to other-domain copper: {other[0]:.3f} mm (pad {other[1]} {other[2]} to {other[3]} {other[4] or ''} {other[5]} on {other[6]})" if best and other else f"  {ref}: n/a")
