"""Step 1: copper pads from the released Gerbers, mapped to KiCad ref:pad by position, with nets
from the fresh schematic export. Verifies the KiCad -> Gerber transform on every pad.

Output: out/pads.json  (one record per F_Cu pad flash: x, y, bounds, ref, pad, net, function, mask)
"""
import json
import sys
import os
import math
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plib  # noqa: E402

from shapely.strtree import STRtree  # noqa: E402

cu = plib.gerber_flashes(plib.GERB + "/scan-controller-F_Cu.gtl")
print("F_Cu flashes by aperture function:", Counter(f["func"] for f in cu))
mask = plib.gerber_flashes(plib.GERB + "/scan-controller-F_Mask.gts")
print("F_Mask flashes:", len(mask))
paste = plib.gerber_flashes(plib.GERB + "/scan-controller-F_Paste.gtp")
print("F_Paste flashes:", len(paste))

pads_cu = [f for f in cu if f["func"] and f["func"].split(",")[0] in ("SMDPad", "ComponentPad", "HeatsinkPad", "ConnectorPad", "WasherPad", "TestPad")]
print("copper pad flashes:", len(pads_cu))

fps = plib.kicad_footprints()
sch = json.load(open("/tmp/review/schematic.json"))["components"]

# KiCad pads that have front copper
kpads = []
for fp in fps:
    for p in fp["pads"]:
        if any(l in ("F.Cu", "*.Cu") for l in p["layers"]):
            X, Y = plib.kicad_to_gerber(p["x"], p["y"])
            kpads.append(dict(ref=fp["ref"], pad=p["num"], X=X, Y=Y, w=p["w"], h=p["h"], rot=p["rot"],
                              shape=p["shape"], type=p["type"], fprot=fp["rot"]))
print("KiCad pads with front copper:", len(kpads))

# match each KiCad pad to the nearest Gerber pad flash
tree = STRtree([plib.Point(f["x"], f["y"]) for f in pads_cu])
used = Counter()
worst = 0
unmatched_k = []
match = {}
for i, k in enumerate(kpads):
    j = tree.nearest(plib.Point(k["X"], k["Y"]))
    f = pads_cu[j]
    d = math.hypot(f["x"] - k["X"], f["y"] - k["Y"])
    if d > 0.001:
        unmatched_k.append((k["ref"], k["pad"], round(d, 4)))
        continue
    # also compare size (axis-aligned bounds vs rotated KiCad size)
    minx, miny, maxx, maxy = f["poly"].bounds
    gw, gh = maxx - minx, maxy - miny
    a = math.radians(k["rot"])
    kw = abs(k["w"] * math.cos(a)) + abs(k["h"] * math.sin(a))
    kh = abs(k["w"] * math.sin(a)) + abs(k["h"] * math.cos(a))
    if abs(gw - kw) > 0.01 or abs(gh - kh) > 0.01:
        if k["shape"] not in ("custom",):
            unmatched_k.append((k["ref"], k["pad"], "size", round(gw, 3), round(gh, 3), round(kw, 3), round(kh, 3), k["shape"]))
    used[j] += 1
    match.setdefault(j, []).append(i)
    worst = max(worst, d)
print("KiCad pads not on a Gerber flash (or size mismatch):", unmatched_k[:40], len(unmatched_k))
print("worst KiCad->Gerber center distance (mm):", worst)
orphans = [j for j in range(len(pads_cu)) if j not in match]
print("Gerber pad flashes with no KiCad pad:", [(pads_cu[j]["x"], pads_cu[j]["y"], pads_cu[j]["func"]) for j in orphans])
multi = {j: [kpads[i]["ref"] + ":" + kpads[i]["pad"] for i in v] for j, v in match.items() if len(v) > 1}
print("Gerber flashes shared by >1 KiCad pad:", list(multi.items())[:20], len(multi))

# mask opening per pad
mtree = STRtree([m["poly"] for m in mask])
records = []
for j, f in enumerate(pads_cu):
    ks = [kpads[i] for i in match.get(j, [])]
    mids = mtree.query(f["poly"])
    mo = [mask[m] for m in mids if mask[m]["poly"].intersects(f["poly"].centroid.buffer(0.01))]
    mask_ok = any(m["poly"].contains(f["poly"].representative_point()) for m in mo)
    for k in ks or [dict(ref=None, pad=None)]:
        pin = sch.get(k["ref"], {}).get("pins", {}).get(k["pad"], {}) if k["ref"] else {}
        records.append(dict(gx=f["x"], gy=f["y"], bounds=list(f["poly"].bounds), func=f["func"],
                            ref=k["ref"], pad=k["pad"], net=pin.get("net"), function=pin.get("function"),
                            mask_open=bool(mask_ok), wkt=f["poly"].wkt))
json.dump(records, open(plib.OUT + "/out/pads.json", "w"), indent=0)
print("records:", len(records), "with mask opening:", sum(r["mask_open"] for r in records))
noschem = sorted({(r["ref"], r["pad"]) for r in records if r["ref"] and r["net"] is None})
print("pads with no schematic net (pad not in schematic.json):", noschem[:60], len(noschem))
