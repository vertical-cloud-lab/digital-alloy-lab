"""Distances between the board's isolated domains, from the copper in the board file (this review's own code).

    python3 isolation.py DUMP.json DESIGN_DIR [OUT.json]

Domains come from the schematic source: nets are joined through every part that is not an isolating part.
Reports, per layer and per pair of domains, the smallest copper-to-copper distance and where it is; and, between
layers, how much copper of one domain lies over copper of another.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

from shapely.ops import nearest_points, unary_union

sys.path.insert(0, str(Path(__file__).parent))
from copper import CU, copper  # noqa: E402

d = json.load(open(sys.argv[1]))
sys.path.insert(0, sys.argv[2])
import design  # noqa: E402  (the schematic source: part list and pin nets)

GROUNDS = {"GND": "LOGIC", "GND_H": "HEAD", "GND_L": "LASER", "0V_F": "FIELD", "CHASSIS": "CHASSIS", "CHASSIS_E": "CHASSIS_E"}
parent = {}


def find(a):
    parent.setdefault(a, a)
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


def union(a, b):
    parent[find(a)] = find(b)


bridging = []
for p in design.PARTS:
    nets = [n for n in p.pins.values() if n]
    gs = {n for n in nets if n in GROUNDS}
    if len(gs) > 1:
        bridging.append(p.ref)        # a part with two grounds on its pins is an isolating part: do not join through it
        continue
    if p.ref.startswith(("J", "MH", "TP")):
        for n in nets:                # a connector joins nothing (its shell is on CHASSIS, its pins are signals)
            find(n)
        continue
    for a, b in zip(nets, nets[1:]):
        union(a, b)
# parts with pins in two domains but only one (or no) ground pin on them: optocouplers and the like
dom_of = {}
changed = True
for n, g in GROUNDS.items():
    dom_of[find(n)] = g
net_dom = {n: dom_of.get(find(n)) for n in list(parent)}
# a non-bridging part whose nets end up in two domains would be a modelling error or a real bridge: report it
suspect = []
for p in design.PARTS:
    if p.ref in bridging:
        continue
    ds = {net_dom.get(n) for n in p.pins.values() if n}
    if len(ds - {None}) > 1:
        suspect.append((p.ref, sorted(x for x in ds if x)))
undef = sorted(n for n, v in net_dom.items() if v is None)
print("isolating parts (two grounds on their pins):", ", ".join(bridging))
print("parts joining two domains without two ground pins:", suspect)
print("nets with no ground reference found through non-isolating parts:", undef)

cu = copper(d)
layers = {}
for L in CU:
    by_dom = {}
    for net, items in cu[L].items():
        dom = net_dom.get(net)
        if dom is None:
            dom = "NONE:" + (net or "no-net")
        by_dom.setdefault(dom, []).extend(g for g, kind, ref in items)
    layers[L] = {k: unary_union(v) for k, v in by_dom.items()}
res = {"same_layer": [], "between_layers": []}
print("\nsame layer, smallest distance between domains (mm):")
doms = ["LOGIC", "HEAD", "LASER", "FIELD", "CHASSIS", "CHASSIS_E"]
for a, b in itertools.combinations(doms, 2):
    for L in CU:
        A, B = layers[L].get(a), layers[L].get(b)
        if A is None or B is None or A.is_empty or B.is_empty:
            continue
        dist = A.distance(B)
        pa, pb = nearest_points(A, B)
        res["same_layer"].append({"a": a, "b": b, "layer": L, "mm": round(dist, 4), "at": [round(pa.x, 3), round(pa.y, 3), round(pb.x, 3), round(pb.y, 3)]})
        if dist < 6:
            print(f"  {a:9s} {b:9s} {L:7s} {dist:7.3f}  at ({pa.x:.2f}, {pa.y:.2f}) - ({pb.x:.2f}, {pb.y:.2f})")
print("\ncopper of one domain over copper of another, any two layers (mm^2), and the smallest horizontal offset:")
for (L1, L2) in itertools.combinations(CU, 2):
    for a, b in itertools.permutations(doms, 2):
        A, B = layers[L1].get(a), layers[L2].get(b)
        if A is None or B is None or A.is_empty or B.is_empty:
            continue
        ov = A.intersection(B).area
        dist = A.distance(B)
        if ov > 1e-6 or dist < 3.5:
            pa, pb = nearest_points(A, B)
            res["between_layers"].append({"a": a, "layer_a": L1, "b": b, "layer_b": L2, "overlap_mm2": round(ov, 4), "offset_mm": round(dist, 4),
                                          "at": [round(pa.x, 3), round(pa.y, 3)]})
            print(f"  {a:9s} on {L1:7s} over {b:9s} on {L2:7s}: overlap {ov:8.3f} mm^2, horizontal offset {dist:.3f} at ({pa.x:.2f}, {pa.y:.2f})")
# copper with no domain: unconnected pads (their own nets) and net-less pads. Distance from each to a domain other than its neighbors' is
# not judged here; they are counted so nothing is silently dropped.
nd = sorted({k for L in CU for k in layers[L] if k.startswith("NONE:")})
print(f"\ncopper with no domain (unconnected or net-less pads): {len(nd)} nets")
res["no_domain_nets"] = nd
if len(sys.argv) > 3:
    res["bridging_parts"] = bridging
    json.dump(res, open(sys.argv[3], "w"), indent=1)
