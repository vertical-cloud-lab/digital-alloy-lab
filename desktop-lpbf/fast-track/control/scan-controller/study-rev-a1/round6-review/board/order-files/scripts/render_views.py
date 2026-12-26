#!/usr/bin/env python3
"""Two small pictures for the report, composed from gerbv renders of the order files (20 um per pixel):
the whole top side at quarter scale, and the U1 thermal pad with its four via holes under the paste openings.

    python3 render_views.py --gerbers DIR --scratch /tmp/dir --out-dir IMG_DIR
"""
from __future__ import annotations

import os
import site
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if not site.ENABLE_USER_SITE:
    site.addsitedir(site.getusersitepackages())

import argparse

import numpy as np
from PIL import Image

import raster_check as RC


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--gerbers", required=True)
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    os.makedirs(args.scratch, exist_ok=True)
    os.makedirs(args.out_dir, exist_ok=True)
    want = {"Copper,L1": "cu", "Paste,Top": "paste", "Soldermask,Top": "mask", "Profile": "edge", "Plated": "pth"}
    img = {}
    for f in sorted(os.listdir(args.gerbers)):
        p = os.path.join(args.gerbers, f)
        if f.endswith(".gbrjob"):
            continue
        head = open(p, encoding="latin-1").read(700)
        for key, name in want.items():
            if f"TF.FileFunction,{key}" in head:
                img[name] = RC.render(p, os.path.join(args.scratch, name + ".png"))
    h, w = img["cu"].shape
    x0 = RC.ORIGIN_IN[0] * 25.4
    y_top = RC.ORIGIN_IN[1] * 25.4 + h * RC.PX

    def compose(sl):
        rgb = np.zeros(img["cu"][sl].shape + (3,), dtype=np.uint8)
        rgb[:] = (20, 40, 28)                       # mask over bare board
        rgb[img["cu"][sl]] = (60, 110, 70)          # copper under mask
        rgb[img["cu"][sl] & img["mask"][sl]] = (200, 170, 80)     # exposed copper
        rgb[img["paste"][sl]] = (190, 190, 200)     # paste opening
        rgb[img["pth"][sl]] = (200, 40, 40)         # plated hole
        rgb[img["edge"][sl]] = (255, 255, 255)
        return rgb

    full = compose((slice(None), slice(None)))
    Image.fromarray(full).resize((w // 4, h // 4), Image.BOX).convert("P", palette=Image.ADAPTIVE, colors=32).save(
        os.path.join(args.out_dir, "top-copper-mask-paste-holes.png"), optimize=True)
    # U1 thermal pad: 152.0, -37.0
    cx, cy, half = 152.0, -37.0, 3.0
    r0, r1 = int((y_top - (cy + half)) / RC.PX), int((y_top - (cy - half)) / RC.PX)
    c0, c1 = int((cx - half - x0) / RC.PX), int((cx + half - x0) / RC.PX)
    crop = compose((slice(r0, r1), slice(c0, c1)))
    Image.fromarray(crop).resize((crop.shape[1] * 3, crop.shape[0] * 3), Image.NEAREST).convert(
        "P", palette=Image.ADAPTIVE, colors=16).save(os.path.join(args.out_dir, "u1-thermal-pad-vias-under-paste.png"), optimize=True)
    for f in sorted(os.listdir(args.out_dir)):
        print(f, os.path.getsize(os.path.join(args.out_dir, f)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
