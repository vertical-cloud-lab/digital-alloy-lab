"""Paste, solder mask and board-edge measurements from the board file (this review's own code).

    python3 paste_mask_edge.py DUMP.json
"""
import collections
import json
import math
import sys
from pathlib import Path

from shapely.geometry import Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

sys.path.insert(0, str(Path(__file__).parent))
from copper import copper, pad_shape  # noqa: E402

d = json.load(open(sys.argv[1]))
fp = {f["ref"]: f for f in d["footprints"]}

# 1. paste: every fitted SMD copper pad should have paste on it (its own or a paste-only aperture over it)
print("1. PASTE")
tot = collections.Counter()
for f in d["footprints"]:
    cu = [p for p in f["pads"] if p["type"] == "smd" and "F.Cu" in p["layers"]]
    paste = [pad_shape(p) for p in f["pads"] if "F.Paste" in p["layers"]]
    pu = unary_union(paste) if paste else None
    for p in cu:
        g = pad_shape(p)
        cover = pu.intersection(g).area / g.area if pu is not None else 0.0
        key = "unfitted" if f["dnp"] or f["ref"].startswith(("TP", "MH")) else "fitted"
        tot[(key, "paste" if cover > 0.01 else "no paste")] += 1
        if key == "fitted" and (cover < 0.5 or cover > 1.01):
            print(f"   {f['ref']}.{p['num']:3} {p['net']:10} pad {p['w']}x{p['h']}: paste covers {100 * cover:.0f} % of the pad")
        if key == "unfitted" and cover > 0.01 and not f["ref"].startswith("TP"):
            print(f"   unfitted {f['ref']}.{p['num']} has paste")
print("   ", dict(tot))
u1 = fp["U1"]
print("   U1 paste apertures:", [(p["num"], round(p["x"] - u1["x"], 2), round(p["y"] - u1["y"], 2), p["w"], p["h"]) for p in u1["pads"] if "F.Paste" in p["layers"] and "F.Cu" not in p["layers"]])
ep = next(p for p in u1["pads"] if p["num"] == "9" and "F.Cu" in p["layers"])
print("   U1 pad 9 layers:", ep["layers"], "; vias in it:", [(v["x"], v["y"], v["drill"]) for v in d["vias"] if pad_shape(ep).contains(Point(v["x"], v["y"]))])
pv = unary_union([pad_shape(p) for p in u1["pads"] if "F.Paste" in p["layers"] and p["num"] in ("", "9")])
for v in d["vias"]:
    if pad_shape(ep).contains(Point(v["x"], v["y"])):
        print(f"      via ({v['x']}, {v['y']}): hole edge to nearest paste aperture {Point(v['x'], v['y']).buffer(v['drill'] / 2).distance(pv):.2f} mm")

# 2. solder mask: bridges between neighboring pads of fine-pitch parts (mask opening = pad, clearance 0)
print("\n2. SOLDER MASK BRIDGES between pads of the same part (opening = pad; JLCPCB's stated minimum bridge is about 0.1 mm)")
rows = []
for f in d["footprints"]:
    ps = [(pad_shape(p), p["num"]) for p in f["pads"] if "F.Mask" in p["layers"]]
    best = None
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            if ps[i][1] != ps[j][1]:
                dd = ps[i][0].distance(ps[j][0])
                if best is None or dd < best:
                    best = dd
    if best is not None and best < 0.3:
        rows.append((round(best, 3), f["ref"], f["lib"].split(":")[-1][:40]))
for r in sorted(rows)[:14]:
    print("   ", r)

# 3. copper to the board edge, per layer
print("\n3. COPPER TO THE BOARD EDGE (166 x 100 mm rectangle; pads of edge connectors included)")
cu = copper(d)
edge = box(0, 0, 166, 100).exterior
for L, bynet in cu.items():
    best = (99, None)
    per_side = {"left x=0": 99, "right x=166": 99, "top y=0": 99, "bottom y=100": 99}
    for net, lst in bynet.items():
        for g, kind, ref in lst:
            b = g.bounds
            for k, v in (("left x=0", b[0]), ("right x=166", 166 - b[2]), ("top y=0", b[1]), ("bottom y=100", 100 - b[3])):
                if v < per_side[k]:
                    per_side[k] = v
    print(f"   {L:7}", {k: round(v, 3) for k, v in per_side.items()})

# 4. mounting holes and what is near them (washer / screw head room)
print("\n4. MOUNTING HOLES: nearest fitted part pad and nearest track of another net")
for f in d["footprints"]:
    if f["ref"].startswith("MH"):
        p = f["pads"][0]
        c = Point(f["x"], f["y"])
        near = min(((pad_shape(q).distance(c), g["ref"], q["num"]) for g in d["footprints"] if g["ref"] != f["ref"] and not g["dnp"] for q in g["pads"]), default=None)
        print(f"   {f['ref']} at ({f['x']}, {f['y']}) pad {p['w']} mm, drill {p.get('drill')}, net {p['net']}, type {p['type']}; nearest other pad: {near[1]}.{near[2]} at {near[0]:.2f} mm from the hole center")
