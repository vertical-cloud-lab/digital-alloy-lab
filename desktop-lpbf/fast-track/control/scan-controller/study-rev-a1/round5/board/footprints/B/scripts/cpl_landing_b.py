#!/usr/bin/env python3
"""Cross-check: where would JLCPCB's library footprint for each part land if placed as the CPL says?

Usage: python3 -I cpl_landing_b.py <board.json> <cpl.csv> <cache_dir> REF [REF ...]

Source of the library footprints: JLCEDA/EasyEDA Official Library (https://lceda.cn/, https://easyeda.com), read through
https://easyeda.com/api/products/<LCSC>/components?version=6.4.19.5 and cached as easyeda_<LCSC>.json.

For each designator: take the library footprint's pads relative to the footprint's origin (head.x, head.y; units of
10 mil, +y down), turn them counter-clockwise by the CPL rotation, move them to the CPL position, and compare each
pad with the board's pad OF THE SAME NUMBER (board.json, pad centers in board coordinates). Prints the largest
distance between same-number pads and, for the pad the library calls 1, which board pad is nearest.

This assumes the assembler places the library footprint's origin at the CPL position and applies the CPL rotation
counter-clockwise to the library footprint as drawn. It is a cross-check, not a proof of how the line is programmed.
"""
import csv
import json
import math
import os
import sys

U = 0.254


def lib_pads(cache, c):
    j = json.load(open(os.path.join(cache, "easyeda_%s.json" % c)))
    pd = j["result"]["packageDetail"]
    ds = pd["dataStr"]
    ox, oy = float(ds["head"]["x"]), float(ds["head"]["y"])
    pads = []
    for s in ds["shape"]:
        if s.startswith("PAD~"):
            f = s.split("~")
            pads.append((f[8], (float(f[2]) - ox) * U, (float(f[3]) - oy) * U, float(f[4]) * U, float(f[5]) * U, f[11]))
    return pd.get("title"), pads


def main():
    board = json.load(open(sys.argv[1]))
    cpl = {r["Designator"]: r for r in csv.DictReader(open(sys.argv[2]))}
    cache = sys.argv[3]
    for ref in sys.argv[4:]:
        p = board["parts"][ref]
        c = p["fields"].get("LCSC")
        r = cpl.get(ref)
        if not r:
            print("%-4s not in the CPL" % ref)
            continue
        try:
            title, pads = lib_pads(cache, c)
        except Exception as e:  # noqa: BLE001
            print("%-4s %s: no library footprint (%s)" % (ref, c, e))
            continue
        th = math.radians(float(r["Rotation"]))
        cx = float(r["Mid X"].replace("mm", ""))
        cy = -float(r["Mid Y"].replace("mm", ""))
        bp = {}
        for pad in p["pads"]:
            if pad["num"]:
                bp.setdefault(pad["num"], []).append((pad["x"], pad["y"]))
        worst, rows = 0.0, []
        for num, ex, ey, w, h, rot in pads:
            x = cx + ex * math.cos(th) + ey * math.sin(th)
            y = cy - ex * math.sin(th) + ey * math.cos(th)
            same = min((math.hypot(x - bx, y - by) for bx, by in bp.get(num, [])), default=None)
            near = min(((math.hypot(x - bx, y - by), n) for n, lst in bp.items() for bx, by in lst))
            rows.append((num, same, near))
            if same is None or same > worst:
                worst = 99.0 if same is None else same
        flag = "OK" if worst < 0.30 else "MISMATCH"
        print("%-4s %-9s board rot %6.1f  CPL rot %5.0f  lib %-38s same-number pads within %.3f mm  %s" % (
            ref, c, p["rot"], float(r["Rotation"]), title, worst, flag))
        if flag != "OK" or "-v" in os.environ.get("LANDING_FLAGS", ""):
            for num, same, near in rows:
                print("       lib pad %-3s -> same-number board pad at %s mm; nearest board pad is %s (%.3f mm)" % (
                    num, "n/a" if same is None else "%.3f" % same, near[1], near[0]))


if __name__ == "__main__":
    main()
