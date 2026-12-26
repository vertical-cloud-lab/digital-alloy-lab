"""Numbers stated in ROUNDS.md and round 6's passes, measured again from the board file with this review's own code.

    python3 earlier_claims.py DUMP.json

Each block names the earlier statement, then prints this review's measurement.
"""
import json
import math
import sys

from shapely.geometry import LineString, Point
from shapely.ops import unary_union

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from copper import copper, pad_shape  # noqa: E402

d = json.load(open(sys.argv[1]))
nets = {int(k): v for k, v in d["nets"].items()}


def netname(v):
    return v if isinstance(v, str) else nets.get(v, str(v))


fps = {f["ref"]: f for f in d["footprints"]}
pads = [(f["ref"], p) for f in d["footprints"] for p in f["pads"] if "F.Cu" in p["layers"] or "*.Cu" in p["layers"] or "B.Cu" in p["layers"]]

print("1. ROUNDS.md: 'Via holes in or touching a pad / under 0.20 mm from a pad (U1's 4 thermal vias apart): 0 / 0'")
smd = [(r, p, pad_shape(p)) for r, p in pads if p["type"] == "smd"]
in_pad, near = [], []
for v in d["vias"]:
    hole = Point(v["x"], v["y"]).buffer(v["drill"] / 2, 32)
    best = (9, None)
    for r, p, g in smd:
        if abs(p["x"] - v["x"]) > 6 or abs(p["y"] - v["y"]) > 6:
            continue
        dist = g.distance(hole)
        if dist < best[0]:
            best = (dist, (r, p["num"]))
    if best[0] == 0:
        in_pad.append((round(v["x"], 3), round(v["y"], 3), best[1]))
    elif best[0] < 0.20:
        near.append((round(v["x"], 3), round(v["y"], 3), best[1], round(best[0], 3)))
print(f"   via holes in or touching a surface-mount pad: {len(in_pad)}: {in_pad}")
print(f"   via holes under 0.20 mm from a surface-mount pad (hole edge to pad copper): {len(near)} {near[:6]}")
allnear = sorted((g.distance(Point(v['x'], v['y']).buffer(v['drill'] / 2, 32)), r, p["num"]) for v in d["vias"] for r, p, g in smd
                 if abs(p["x"] - v["x"]) < 3 and abs(p["y"] - v["y"]) < 3)
print("   smallest hole-edge-to-pad distances that are not zero:", [(round(a, 3), b, c) for a, b, c in allnear if a > 0][:5])

print("\n2. ROUNDS.md: 'Mounting pads: tracks and pours closer than 0.5 mm: 0 (track 0.596 mm, pour 0.5 mm)'")
cu = copper(d, zones=True)
cu_nz = copper(d, zones=False)
for ref in ("MH1", "MH2", "MH3", "MH4"):
    f = fps[ref]
    big = max(f["pads"], key=lambda p: p["w"])
    ring = pad_shape(big)
    mynets = {netname(p.get("net")) for p in f["pads"]}
    best_t, best_z = (9, None, None), (9, None, None)
    for layer in cu:
        for net, geoms in cu_nz[layer].items():
            if net in mynets or net in ("", None):
                continue
            for g, kind, _ in geoms:
                dist = g.distance(ring)
                if dist < best_t[0]:
                    best_t = (dist, net, layer)
        for net, geoms in cu[layer].items():
            if net in mynets or net in ("", None):
                continue
            for g, kind, _ in geoms:
                dist = g.distance(ring)
                if dist < best_z[0]:
                    best_z = (dist, net, layer)
    print(f"   {ref} pad {big['w']} mm, nets {sorted(mynets)}: nearest track, via or pad of another net {best_t[0]:.3f} mm ({best_t[1]}, {best_t[2]}); nearest copper of any kind incl. pours {best_z[0]:.3f} mm ({best_z[1]}, {best_z[2]})")

print("\n3. Round 6 pass 1, L6: 'A NARM via is 0.15 mm from TP40'")
for tp in ("TP40",):
    f = fps[tp]
    g = pad_shape(f["pads"][0])
    c = sorted((g.distance(Point(v["x"], v["y"]).buffer(v["size"] / 2, 32)), netname(v["net"]), round(v["x"], 3), round(v["y"], 3)) for v in d["vias"]
               if netname(v["net"]) != netname(f["pads"][0].get("net")))[:3]
    print(f"   {tp} ({netname(f['pads'][0].get('net'))}) at ({f['pads'][0]['x']:.2f}, {f['pads'][0]['y']:.2f}): nearest vias of other nets, pad edge to via ring:", [(round(a, 3), b, x, y) for a, b, x, y in c])

print("\n4. Round 6 pass 1, L2: 'GATE_L passes 0.26 mm from a +5V_L track under mask'")
best = (9, None)
for layer in cu_nz:
    a = cu_nz[layer].get("GATE_L", [])
    b = cu_nz[layer].get("+5V_L", [])
    if a and b:
        dist = unary_union([g for g, _, _ in a]).distance(unary_union([g for g, _, _ in b]))
        if dist < best[0]:
            best = (dist, layer)
print(f"   smallest GATE_L to +5V_L copper distance (tracks, vias, pads): {best[0]:.3f} mm on {best[1]}")

print("\n5. Round 6 pass 1, L1: 'U20's pins 1-2 and 7-8 are 0.67 mm apart'; ROUNDS.md: 'U20's own pad gap across the barrier 8.85 mm'")
u = {p["num"]: pad_shape(p) for p in fps["U20"]["pads"]}
print(f"   pads 1-2 {u['1'].distance(u['2']):.3f} mm, 7-8 {u['7'].distance(u['8']):.3f} mm; across the body, pad 1 to pad 8 {u['1'].distance(u['8']):.3f} mm, 4 to 5 {u['4'].distance(u['5']):.3f} mm")

print("\n6. ROUNDS.md, round 4 item 4: 'every part's reference is within 1.0 mm of its own part'; round 6 pass 1, L4: 'D5's reference sits nearer R15 than D5'")
from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import polygonize  # noqa: E402


def outline(f, layer):
    lines, polys = [], []
    for g in f["graphics"]:
        if g["layer"] != layer:
            continue
        if g["kind"] == "fp_line":
            lines.append(LineString([g["start"], g["end"]]))
        elif g["kind"] == "fp_rect":
            polys.append(box(min(g["start"][0], g["end"][0]), min(g["start"][1], g["end"][1]), max(g["start"][0], g["end"][0]), max(g["start"][1], g["end"][1])))
        elif g["kind"] == "fp_poly":
            pts = [q for q in g["pts"] if isinstance(q, list)]
            if len(pts) >= 3:
                polys.append(Polygon(pts))
        elif g["kind"] == "fp_circle":
            polys.append(Point(g["center"]).buffer(math.dist(g["center"], g["end"]), 32))
        elif g["kind"] == "fp_arc":
            lines.append(LineString([g["start"], g["mid"], g["end"]]))
    if lines:
        merged = unary_union(lines)
        polys += list(polygonize(merged))
        if not polys:
            polys.append(merged.convex_hull)
    if not polys:
        return None
    u = unary_union(polys)
    return u if u.is_valid else u.buffer(0)


def part_area(f):
    c = outline(f, "F.CrtYd")
    if c is not None and not c.is_empty:
        return c
    gs = [pad_shape(q) for q in f["pads"]]
    return unary_union(gs).convex_hull


def text_box(t):
    # KiCad's stroke font: a character advances about 0.82 of the text width setting; the box is the height setting tall
    n = max(len(line) for line in t["text"].split("\n"))
    w, h = 0.82 * t["w"] * n, t["h"] * len(t["text"].split("\n"))
    g = box(-w / 2, -h / 2, w / 2, h / 2)
    return affinity.translate(affinity.rotate(g, -t["rot"], origin=(0, 0)), t["x"], t["y"])


areas = {r: part_area(f) for r, f in fps.items()}
own_far, nearer_other = [], []
for r, f in fps.items():
    t = [t for t in f["texts"] if t.get("prop") == "Reference" and t["layer"] == "F.SilkS" and not t.get("hidden")]
    if not t:
        continue
    tb = text_box(t[0])
    own = areas[r].distance(tb)
    nearest = min(((areas[o].distance(tb), o) for o in areas if o != r), key=lambda x: x[0])
    if own > 1.0:
        own_far.append((r, round(own, 2)))
    if nearest[0] + 0.05 < own:
        nearer_other.append((r, round(own, 2), nearest[1], round(nearest[0], 2)))
print(f"   printed references: {sum(1 for f in fps.values() if any(t.get('prop') == 'Reference' and t['layer'] == 'F.SilkS' and not t.get('hidden') for t in f['texts']))}")
print(f"   reference text boxes more than 1.0 mm from their own part's courtyard ({len(own_far)}): {own_far}")
print(f"   reference text boxes nearer another part's courtyard than their own ({len(nearer_other)}): (reference, own distance, the other part, its distance) {nearer_other}")
