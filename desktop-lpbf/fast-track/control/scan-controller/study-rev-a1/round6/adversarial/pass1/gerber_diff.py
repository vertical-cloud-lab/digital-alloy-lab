#!/usr/bin/env python3
"""Adversarial pass 1 (round 6): where do round 6's order Gerbers differ from round 4's?

Usage: python3 gerber_diff.py ROUND4_GERBER_DIR ROUND6_GERBER_DIR WORK_DIR OUT.json

Each layer is drawn with gerbv at 1000 dpi together with the board outline (so both pictures have the same frame),
the two pictures are compared pixel by pixel, and the differing pixels are grouped into boxes given in board mm
(origin at the board's top-left corner, y down). Also compares the drill files hole by hole.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
r4, r6, work, out = sys.argv[1:5]
DPI = 1000
PXMM = DPI / 25.4
os.makedirs(work, exist_ok=True)
LAYERS = ["F_Cu.gtl", "In1_Cu.g1", "In2_Cu.g2", "B_Cu.gbl", "F_Paste.gtp", "B_Paste.gbp", "F_Silkscreen.gto",
          "B_Silkscreen.gbo", "F_Mask.gts", "B_Mask.gbs", "Edge_Cuts.gm1"]


def draw(d, layer, tag):
    png = os.path.join(work, f"{tag}_{layer}.png")
    # a frame drawn from the outline file keeps the two pictures registered
    subprocess.run(["gerbv", "-x", "png", "-D", str(DPI), "-a", "-b", "#ffffff", "-f", "#000000ff", "-f", "#000000ff",
                    "-o", png, os.path.join(d, "scan-controller-" + layer),
                    os.path.join(d, "scan-controller-Edge_Cuts.gm1")], check=True, capture_output=True)
    return np.array(Image.open(png).convert("L")) < 128


def boxes(mask, pad=12):
    """Group differing pixels into boxes: coarse grid cells, then merge touching cells."""
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return []
    cell = 24                                  # about 0.6 mm
    cells = {}
    for x, y in zip(xs // cell, ys // cell):
        cells[(x, y)] = cells.get((x, y), 0) + 1
    seen, groups = set(), []
    for c in cells:
        if c in seen:
            continue
        stack, grp = [c], []
        seen.add(c)
        while stack:
            a = stack.pop()
            grp.append(a)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (a[0] + dx, a[1] + dy)
                    if n in cells and n not in seen:
                        seen.add(n)
                        stack.append(n)
        gx = [g[0] for g in grp]
        gy = [g[1] for g in grp]
        groups.append((min(gx) * cell, min(gy) * cell, (max(gx) + 1) * cell, (max(gy) + 1) * cell, sum(cells[g] for g in grp)))
    return groups


res = {"layers": {}, "drill": {}}
for layer in LAYERS:
    a = draw(r4, layer, "r4")
    b = draw(r6, layer, "r6")
    if a.shape != b.shape:
        res["layers"][layer] = {"error": f"picture sizes differ {a.shape} {b.shape}"}
        continue
    d = a ^ b
    h, w = d.shape
    # the frame: the outline is 166 x 100 mm; find its extent from the outline-only picture
    e = draw(r6, "Edge_Cuts.gm1", "edge")
    ys, xs = np.nonzero(e)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
    sx = 166.0 / (x1 - x0)
    # the bottom of the outline has the notch, so use x scale for both
    bx = []
    for (px0, py0, px1, py1, n) in boxes(d):
        bx.append({"x0": round((px0 - x0) * sx, 2), "y0": round((py0 - y0) * sx, 2), "x1": round((px1 - x0) * sx, 2),
                   "y1": round((py1 - y0) * sx, 2), "pixels": int(n), "mm2": round(n * sx * sx, 4)})
    bx.sort(key=lambda r: (r["y0"], r["x0"]))
    res["layers"][layer] = {"differing_pixels": int(d.sum()), "differing_mm2": round(float(d.sum()) * sx * sx, 3),
                            "round4_minus_round6_mm2": round(float((a & ~b).sum()) * sx * sx, 3),
                            "round6_minus_round4_mm2": round(float((b & ~a).sum()) * sx * sx, 3), "boxes": bx}


def holes(path):
    tools, cur, out = {}, None, []
    for line in open(path):
        line = line.strip()
        m = re.match(r"^T(\d+)C([\d.]+)", line)
        if m:
            tools[m.group(1)] = float(m.group(2))
            continue
        m = re.match(r"^T(\d+)$", line)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r"^X(-?[\d.]+)Y(-?[\d.]+)", line)
        if m and cur:
            out.append((round(float(m.group(1)), 3), round(float(m.group(2)), 3), tools[cur]))
    return out


for f in ("PTH.drl", "NPTH.drl"):
    h4 = holes(os.path.join(r4, "scan-controller-" + f))
    h6 = holes(os.path.join(r6, "scan-controller-" + f))
    s4, s6 = set(h4), set(h6)
    res["drill"][f] = {"round4": len(h4), "round6": len(h6), "only_round4": sorted(s4 - s6), "only_round6": sorted(s6 - s4)}
json.dump(res, open(out, "w"), indent=1)
for layer, r in res["layers"].items():
    print(layer, {k: v for k, v in r.items() if k != "boxes"})
    for b in r.get("boxes", []):
        print("    ", b)
print(json.dumps(res["drill"], indent=1))
