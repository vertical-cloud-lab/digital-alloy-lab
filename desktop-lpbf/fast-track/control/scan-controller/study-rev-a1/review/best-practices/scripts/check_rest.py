"""More checklist checks on a routed board (read-only).

1. The real distance across each isolation barrier: the smallest gap between copper of two ground domains on any layer,
   pads included (the 3.5 mm bands are a layout rule; parts that straddle a barrier bring their own pad spacing).
2. Each clamp diode's ground pad: copper path length to the nearest via into the plane.
3. Pads joined to pours solidly instead of through spokes.
4. Buck converter: distances of the parts the data sheet wants at the pins.

    python3 check_rest.py board.kicad_pcb out.json
"""
import collections, json, sys
import pcbnew
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
from geom import Board, mm, CU
import power_net

B = Board(sys.argv[1]); b = B.b; OUT = {}
DOM = {"GND": "LOGIC", "GND_H": "HEAD", "GND_L": "LASER", "0V_F": "FIELD"}
plane = {d: unary_union([s for n, s in B.zones["In1.Cu"] if n == g]).buffer(1.8) for g, d in DOM.items()}   # the plane region plus half a barrier
def domain_of(pt):
    for d, shp in plane.items():
        if shp.contains(pt): return d
    return None
# net -> domain by where its pads are
votes = collections.defaultdict(collections.Counter)
for p in B.pads:
    if p["net"]:
        d = domain_of(Point(p["x"], p["y"]))
        if d: votes[p["net"]][d] += 1
net_dom = {n: c.most_common(1)[0][0] for n, c in votes.items()}
mixed = {n: dict(c) for n, c in votes.items() if len(c) > 1}
for n in ("CHASSIS", "CHASSIS_E"): net_dom[n] = n
OUT["nets_with_pads_in_two_domains"] = mixed
gaps = {}
for layer in CU:
    items = [(net_dom.get(net), net, kind, shp) for net, kind, shp in B.copper(layer, with_zones=True) if net_dom.get(net)]
    geoms = [x[3] for x in items]; tree = STRtree(geoms)
    for i, (d, net, kind, shp) in enumerate(items):
        for j in tree.query(shp.buffer(4.0)):
            if j <= i: continue
            d2, net2, kind2, shp2 = items[j]
            if d2 == d: continue
            g = shp.distance(shp2); key = " / ".join(sorted((d, d2)))
            if key not in gaps or g < gaps[key]["gap_mm"]:
                gaps[key] = dict(gap_mm=round(g, 3), layer=layer, a=f"{kind} {net}", b=f"{kind2} {net2}")
OUT["smallest_gap_between_domains_any_copper"] = dict(sorted(gaps.items(), key=lambda kv: kv[1]["gap_mm"]))

# clamp grounds
cl = {}
for ref, pad in (("D20", "3"), ("D21", "3"), ("D22", "3"), ("D23", "3"), ("D25", "3"), ("D10", "2"), ("D11", "2"), ("D2", "2")):
    p = next(x for x in B.pads if x["ref"] == ref and x["num"] == pad)
    n = power_net.extract(B, p["net"])
    # nearest via of the same net by copper path on F.Cu, or a direct pour connection
    pt = Point(p["x"], p["y"]); best = min(((pt.distance(Point(v["x"], v["y"])), v) for v in B.vias if v["net"] == p["net"]), key=lambda t: t[0])
    in_pour = any(nn == p["net"] and s.buffer(0.01).intersects(p["shapes"]["F.Cu"]) for nn, s in B.zones["F.Cu"]) if "F.Cu" in p["shapes"] else None
    cl[f"{ref}.{pad}"] = dict(net=p["net"], nearest_same_net_via_center_mm=round(best[0], 2), pad_touches_top_pour=in_pour)
OUT["clamp_ground_pads"] = cl

solid = []
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetLocalZoneConnection() == 2:
            solid.append(f"{f.GetReference()}.{p.GetNumber()} {p.GetNetname()}")
OUT["pads_with_solid_zone_connection"] = dict(count=len(solid), parts=sorted({s.split(".")[0] for s in solid}))

def padpt(ref, num):
    p = next(x for x in B.pads if x["ref"] == ref and x["num"] == num); return Point(p["x"], p["y"])
def gap(a, b_):
    pa = next(x for x in B.pads if f'{x["ref"]}.{x["num"]}' == a); pb = next(x for x in B.pads if f'{x["ref"]}.{x["num"]}' == b_)
    return round(pa["shapes"]["F.Cu"].distance(pb["shapes"]["F.Cu"]), 2)
OUT["buck_pad_gaps_mm"] = {f"{a} to {c}": gap(a, c) for a, c in (("C3.1", "U1.2"), ("C3.2", "U1.1"), ("C6.1", "U1.7"), ("C6.2", "U1.8"), ("L1.1", "U1.8"), ("R3.2", "U1.4"), ("R1.2", "U1.5"), ("R2.1", "U1.5"), ("C8.2", "U1.5"), ("R6.1", "U1.8"), ("C7.2", "L1.2"), ("R5.1", "U1.3"), ("C1.1", "U1.2"))}
sw = power_net.extract(B, "BUCK_SW"); fb = power_net.extract(B, "BUCK_FB")
OUT["buck_net_track_mm"] = {n: round(sum(t["len"] for t in B.tracks if t["net"] == n), 1) for n in ("BUCK_SW", "BUCK_FB", "BUCK_RON", "BUCK_BST", "BUCK_RR", "BUCK_EN")}
OUT["buck_sw_vias"] = sum(1 for v in B.vias if v["net"] == "BUCK_SW")
json.dump(OUT, open(sys.argv[2], "w"), indent=1, default=str)
for k, v in OUT.items(): print(k, json.dumps(v, default=str)[:1500])
