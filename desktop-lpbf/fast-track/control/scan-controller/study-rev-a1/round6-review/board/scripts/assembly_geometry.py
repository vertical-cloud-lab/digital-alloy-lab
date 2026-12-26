"""Assembly geometry from the board file (this review's own code): spacing between parts, parts at the board edge,
what stands beside the tall parts, and what sits close to hand- or wave-soldered pins.

    python3 assembly_geometry.py DUMP.json [OUT.json]
"""
import itertools
import json
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree

sys.path.insert(0, str(Path(__file__).parent))
from copper import pad_shape  # noqa: E402

d = json.load(open(sys.argv[1]))
W, H = 166.0, 100.0


def outline(f, layer):
    """Area enclosed by the footprint's graphics on a layer (courtyard or fab), as a polygon; None if none."""
    lines, polys = [], []
    for g in f["graphics"]:
        if g["layer"] != layer:
            continue
        if g["kind"] == "fp_line":
            lines.append(LineString([g["start"], g["end"]]))
        elif g["kind"] == "fp_rect":
            polys.append(box(min(g["start"][0], g["end"][0]), min(g["start"][1], g["end"][1]), max(g["start"][0], g["end"][0]), max(g["start"][1], g["end"][1])))
        elif g["kind"] == "fp_poly":
            pts = [p for p in g["pts"] if isinstance(p, list)]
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


fps = [f for f in d["footprints"]]
court = {f["ref"]: outline(f, "F.CrtYd") for f in fps}
fab = {f["ref"]: outline(f, "F.Fab") for f in fps}
missing = [r for r, g in court.items() if g is None]
print("footprints with no courtyard on F.CrtYd:", missing)
fitted = {f["ref"] for f in fps if not f["dnp"] and not f["ref"].startswith(("TP", "MH"))}
res = {}

# 1. courtyard gaps
pairs = []
refs = [r for r in court if court[r] is not None]
tree = STRtree([court[r] for r in refs])
for i, r in enumerate(refs):
    for j in tree.query(court[r].buffer(1.0)):
        if j > i:
            dist = court[r].distance(court[refs[j]])
            if dist < 0.5:
                pairs.append((round(dist, 3), r, refs[j]))
pairs.sort()
print(f"\ncourtyard pairs closer than 0.5 mm: {len(pairs)}; overlapping: {sum(1 for p in pairs if p[0] == 0)}")
for p in pairs[:25]:
    print("  ", p)
res["courtyard_pairs_under_0.5"] = pairs

# 2. pad-to-pad gaps between different parts, different nets
pads = []
for f in fps:
    for p in f["pads"]:
        if "F.Cu" in p["layers"] or "*.Cu" in p["layers"]:
            pads.append((pad_shape(p), f["ref"], p["num"], p["net"], p["type"]))
tree = STRtree([g for g, *_ in pads])
close = []
for i, (g, ref, num, net, typ) in enumerate(pads):
    for j in tree.query(g.buffer(0.6)):
        if j > i:
            g2, ref2, num2, net2, typ2 = pads[j]
            if ref2 != ref and (net != net2 or not net):
                dist = g.distance(g2)
                if dist < 0.5:
                    close.append((round(dist, 3), f"{ref}.{num}", net, f"{ref2}.{num2}", net2))
close.sort()
print(f"\npads of two different parts on different nets closer than 0.5 mm: {len(close)}; under 0.3: {sum(1 for c in close if c[0] < 0.3)}; under 0.2: {sum(1 for c in close if c[0] < 0.2)}")
for c in close[:30]:
    print("  ", c)
res["pad_pairs_under_0.5"] = close

# 3. the tall parts and their neighbors (heights from the makers' data sheets, mm above the board; see REPORT)
TALL = {"C1": 10.5, "PS1": 10.2, "PS2": 10.2, "J2": 12.5, "J1": 12.0, "J3": 9.2, "J4": 9.2, "L1": 4.5, "U21": 4.0, "A1": 3.7, "J9": 8.5, "JP1": 8.5, "JP2": 8.5}
print("\nparts whose courtyard is within 1.0 mm of a tall part's courtyard (fitted parts only):")
for t, h in TALL.items():
    near = sorted((round(court[t].distance(court[r]), 2), r) for r in fitted if r != t and court.get(r) is not None and court[t].distance(court[r]) < 1.0)
    print(f"  {t} ({h} mm): {near}")
    res.setdefault("near_tall", {})[t] = near

# 4. fitted parts near the board edge (pads and courtyard)
print("\nfitted parts with a pad within 3 mm of the board edge, or a courtyard past it:")
edge = box(0, 0, W, H).exterior
rows = []
for f in fps:
    if f["ref"] not in fitted:
        continue
    pe = min((pad_shape(p).distance(edge) for p in f["pads"] if any(L.endswith(".Cu") for L in p["layers"])), default=99)
    c = court[f["ref"]]
    past = 0.0
    if c is not None:
        b = c.bounds
        past = max(0 - b[0], 0 - b[1], b[2] - W, b[3] - H, 0)
    fb = fab[f["ref"]]
    fpast = 0.0
    if fb is not None:
        b = fb.bounds
        fpast = max(0 - b[0], 0 - b[1], b[2] - W, b[3] - H, 0)
    if pe < 3.0 or past > 0:
        rows.append((round(pe, 2), f["ref"], f["value"], "courtyard past edge %.2f" % past, "fab outline past edge %.2f" % fpast))
for r in sorted(rows):
    print("  ", r)
res["near_edge"] = rows

# 5. through-hole pins: SMD pads of other parts within 1.5 mm of a through-hole pad (top side)
print("\nSMD pads of other parts within 1.0 mm of a through-hole pad's copper:")
tht = [(pad_shape(p), f["ref"], p["num"]) for f in fps if f["ref"] in fitted for p in f["pads"] if p["type"] == "thru_hole"]
smd = [(pad_shape(p), f["ref"], p["num"]) for f in fps if f["ref"] in fitted for p in f["pads"] if p["type"] == "smd" and "F.Cu" in p["layers"]]
tree = STRtree([g for g, *_ in smd])
out = []
for g, ref, num in tht:
    for j in tree.query(g.buffer(1.0)):
        g2, ref2, num2 = smd[j]
        if ref2 != ref and g.distance(g2) < 1.0:
            out.append((round(g.distance(g2), 2), f"{ref}.{num}", f"{ref2}.{num2}"))
for o in sorted(out):
    print("  ", o)
res["smd_near_tht"] = sorted(out)
print("\nthrough-hole pads (fitted parts):", len(tht), "on", sorted({r for _, r, _ in tht}))
print("parts on the bottom side:", [f["ref"] for f in fps if f["layer"] != "F.Cu"])
if len(sys.argv) > 2:
    json.dump(res, open(sys.argv[2], "w"), indent=1)
