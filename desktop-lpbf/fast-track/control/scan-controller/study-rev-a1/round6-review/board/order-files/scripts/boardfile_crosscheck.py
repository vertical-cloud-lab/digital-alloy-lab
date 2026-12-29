#!/usr/bin/env python3
"""SEPARATE CROSS-CHECK, run last: the pad names this review derived (placement file + library footprints fitted
to the copper) against the pad names in KiCad's board file. The board file is read for footprint references, pad
numbers and pad positions only; no net is read from it, and nothing from it feeds the netlist comparison.

    python3 boardfile_crosscheck.py --gerbers DIR --netlist schematic.net --cpl cpl.csv --bom bom.csv --lib ... \
        --board-file X.kicad_pcb --out crosscheck.json
"""
from __future__ import annotations

import os
import site
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if not site.ENABLE_USER_SITE:
    site.addsitedir(site.getusersitepackages())

import json
import math

import netlist_check as N
import orderlib as O


def main():
    args = N.parser().parse_args()
    out, ctx = N.run(args)
    fl = ctx["fl"]
    mine = {}
    for (ref, pin), fis in ctx["pin_flash"].items():
        for fi in fis:
            mine[O._key(fl[fi]["x"], fl[fi]["y"])] = (ref, pin)
    root = O.sx_parse(open(args.board_file, encoding="utf-8").read())
    n_fp = n_pad = 0
    diff = []
    no_flash = []
    seen = set()
    rot_diff = []
    for fp in O.sx_find(root, "footprint"):
        ref = None
        for p in O.sx_find(fp, "property"):
            if p[1] == "Reference":
                ref = p[2]
        at = O.sx_get(fp, "at")
        fx, fy = float(at[1]), float(at[2])
        th = float(at[3]) if len(at) > 3 else 0.0
        n_fp += 1
        if ref in ctx["chosen"]:
            pose = ctx["chosen"][ref][0]
            if abs(pose["ox"] - fx) > 2e-3 or abs(pose["oy"] + fy) > 2e-3 or (pose["rot"] - th) % 360 != 0:
                rot_diff.append(dict(ref=ref, fitted=[round(pose["ox"], 3), round(pose["oy"], 3), pose["rot"]],
                                     board_file=[fx, -fy, th]))
        a = math.radians(th)
        for pad in O.sx_find(fp, "pad"):
            layers = O.sx_get(pad, "layers")[1:]
            if not any(l in ("F.Cu", "*.Cu", "F&B.Cu") for l in layers):
                continue
            pa = O.sx_get(pad, "at")
            px, py = float(pa[1]), float(pa[2])
            dr = O.sx_get(pad, "drill")
            off = O.sx_get(dr, "offset") if dr else None
            if off:                      # shape offset, in the pad's own frame (its angle in a board file is absolute)
                pr = math.radians((float(pa[3]) if len(pa) > 3 else 0.0) - th)
                ox, oy = float(off[1]), float(off[2])
                px += ox * math.cos(pr) + oy * math.sin(pr)
                py += -ox * math.sin(pr) + oy * math.cos(pr)
            X = fx + px * math.cos(a) + py * math.sin(a)
            Y = fy - px * math.sin(a) + py * math.cos(a)
            n_pad += 1
            key = O._key(X, -Y)
            got = None
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    got = got or mine.get((key[0] + dx, key[1] + dy))
            if got is None:
                no_flash.append(dict(ref=ref, pad=pad[1], at=[round(X, 3), round(-Y, 3)]))
            else:
                seen.add(got + (key,))
                if got != (ref, pad[1]):
                    diff.append(dict(at=[round(X, 3), round(-Y, 3)], board_file=f"{ref}.{pad[1]}", review=f"{got[0]}.{got[1]}"))
    res = dict(board_file_footprints=n_fp, board_file_top_copper_pads=n_pad, pads_named_by_review=len(mine),
               same_name=n_pad - len(diff) - len(no_flash), different_name=diff,
               board_file_pads_with_no_named_flash=no_flash, pose_differences=rot_diff)
    print(json.dumps(res, indent=1)[:4000])
    if args.out:
        json.dump(res, open(args.out, "w"), indent=1)
    return 0 if not diff and not no_flash else 1


if __name__ == "__main__":
    sys.exit(main())
