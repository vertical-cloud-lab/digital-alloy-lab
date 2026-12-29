#!/usr/bin/env python3
"""A second, independent netlist from the Gerbers: gerbv renders each copper layer to a bitmap, and connectivity is
traced through the pixels and the plated holes. Shares no geometry code with gerber_netlist.py (only the drill reader).

    python3 raster_netlist.py <gerber dir> <prefix> <board dump json> <schematic .net> <work dir> <out json> [um per pixel]
"""
import collections
import json
import re
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import gerber_lib as G

Image.MAX_IMAGE_PIXELS = None
gdir, prefix, dump, netfile, work, outfile = sys.argv[1:7]
UM = float(sys.argv[7]) if len(sys.argv) > 7 else 20.0
PX = UM / 1000.0
W_MM, H_MM = 166.0, 100.0
LAYERS = [("F.Cu", "F_Cu.gtl"), ("In1.Cu", "In1_Cu.g1"), ("In2.Cu", "In2_Cu.g2"), ("B.Cu", "B_Cu.gbl")]
dpi = 25400.0 / UM
labels, counts = {}, {}
offset = 0
for lname, ext in LAYERS:
    png = f"{work}/{lname}.png"
    subprocess.run(["gerbv", "-x", "png", "-D", f"{dpi:.4f}", "-O", f"0x{-H_MM / 25.4:.6f}", "-W", f"{W_MM / 25.4:.6f}x{H_MM / 25.4:.6f}",
                    "-B", "0", "-b", "#000000", "-f", "#FFFFFF", "-o", png, f"{gdir}/{prefix}-{ext}"], check=True, capture_output=True)
    im = np.array(Image.open(png).convert("L")) > 127
    lab, n = ndimage.label(im)          # 4-connected
    labels[lname] = (lab, offset)
    counts[lname] = {"pixels": list(im.shape), "copper_pct": round(100 * im.mean(), 1), "pieces": int(n)}
    offset += n + 1
parent = list(range(offset + 1))


def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[ra] = rb


def ids_in_disk(x, y, r_mm):
    out = set()
    for lname, _ in LAYERS:
        lab, off = labels[lname]
        cx, cy = x / PX, y / PX          # y is KiCad's (down), matching image rows
        r = max(r_mm / PX, 1.0)
        x0, x1 = int(max(cx - r - 1, 0)), int(min(cx + r + 2, lab.shape[1]))
        y0, y1 = int(max(cy - r - 1, 0)), int(min(cy + r + 2, lab.shape[0]))
        sub = lab[y0:y1, x0:x1]
        yy, xx = np.ogrid[y0:y1, x0:x1]
        m = (xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2 <= r * r
        for v in np.unique(sub[m]):
            if v:
                out.add(int(v) + off)
    return out


drills = G.parse_drill(f"{gdir}/{prefix}-PTH.drl")
drill_ids = []
for d in drills:
    ids = ids_in_disk(d["x"], -d["y"], d["dia"] / 2 + PX)   # the barrel touches the copper around the hole
    ids = list(ids)
    for a in ids[1:]:
        union(ids[0], a)
    drill_ids.append(ids[0] if ids else None)
B = json.load(open(dump))
pad_id = {}
miss = []
for fp in B["footprints"]:
    for p in fp["pads"]:
        if not any(l in ("F.Cu", "B.Cu") for l in p["layers"]):
            continue
        key = f'{fp["ref"]}.{p["num"]}'
        x, y = p["pos"]
        ids = set()
        if p["drill"][0] > 0:
            ids = ids_in_disk(x, y, p["drill"][0] / 2 + PX)
        else:
            lname = "F.Cu" if "F.Cu" in p["layers"] else "B.Cu"
            lab, off = labels[lname]
            v = lab[int(y / PX), int(x / PX)]
            if v:
                ids = {int(v) + off}
            else:                      # custom pads: look across the pad's box
                bb = p["bbox"]
                sub = lab[int(bb[1] / PX):int(bb[3] / PX) + 1, int(bb[0] / PX):int(bb[2] / PX) + 1]
                ids = {int(v) + off for v in np.unique(sub) if v}
        if not ids:
            miss.append(key)
            continue
        ids = list(ids)
        for a in ids[1:]:
            union(ids[0], a)
        pad_id.setdefault(key, []).append(ids[0])
txt = open(netfile).read()
sch = {}
part = txt[txt.index("(nets"):]
for m in re.finditer(r'\(net \(code "?(\d+)"?\) \(name "([^"]*)"\)(.*?)(?=\n\s*\(net \(code|\Z)', part, re.S):
    for n in re.finditer(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m.group(3)):
        sch[f"{n.group(1)}.{n.group(2)}"] = m.group(2)
group = collections.defaultdict(set)
for k, ids in pad_id.items():
    for i in ids:
        group[find(i)].add(k)
shorts, opens = [], []
nets = collections.defaultdict(set)
for k, v in sch.items():
    nets[v].add(k)
for net, pins in sorted(nets.items()):
    roots = {find(i) for p in pins for i in pad_id.get(p, [])}
    if len(roots) > 1:
        opens.append({"net": net, "pieces": [sorted(group[r] & pins)[:6] for r in roots]})
for r, pins in group.items():
    names = collections.defaultdict(list)
    for p in pins:
        if p in sch:
            names[sch[p]].append(p)
    if len(names) > 1:
        shorts.append({k: sorted(v)[:5] for k, v in names.items()})
missing = sorted(p for p in sch if p not in pad_id)
res = {"um_per_pixel": UM, "layers": counts, "plated_holes": len(drills), "pads_found": len(pad_id), "pads_with_no_copper_pixel": miss,
       "schematic_nets": len(nets), "schematic_pins": len(sch), "copper_groups_with_pads": len(group),
       "shorts": shorts, "opens": opens, "schematic_pins_not_found": missing}
json.dump(res, open(outfile, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("pads_with_no_copper_pixel",)}, indent=None)[:1800])
print("pads with no copper pixel:", miss[:12], len(miss))
