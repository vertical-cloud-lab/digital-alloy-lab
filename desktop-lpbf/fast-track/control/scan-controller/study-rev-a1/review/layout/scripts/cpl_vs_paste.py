#!/usr/bin/env python3
"""Do the placement file and the Gerbers share one coordinate frame? From the order files alone.

    python3 cpl_vs_paste.py <cpl.csv> <bom.csv> <F_Paste gerber> <out.json>

For every placement row of a two-pad part (the BOM gives the footprint), the two paste openings nearest the row's
point must lie one on each side of it, with the point at their middle. A shifted origin, a flipped Y axis, a mirrored
board or inch units would fail every row. Parts with more pads are only checked for a paste opening within 6 mm.
"""
import csv
import json
import math
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import gerber_lib as G

cpl, bom, paste, outp = sys.argv[1:5]
fp_of = {}
for r in csv.DictReader(open(bom)):
    for d in r["Designator"].split(","):
        fp_of[d.strip()] = r["Footprint"]
fl = [f["pos"] for f in G.parse_gerber(paste) if f["kind"] == "flash"]
two = ("R_0", "C_0", "C_1", "R_1", "L_0", "LED_", "D_SOD", "D_SMA", "D_SMB", "D_SMC", "CP_", "L_")
rows, worst, near_fail = [], 0.0, []
for r in csv.DictReader(open(cpl)):
    ref = r["Designator"]
    x, y = float(r["Mid X"].replace("mm", "")), float(r["Mid Y"].replace("mm", ""))
    fp = fp_of.get(ref, "")
    d = sorted((math.hypot(px - x, py - y), px, py) for px, py in fl)
    if fp.startswith(two) and len(d) >= 2:
        (d1, x1, y1), (d2, x2, y2) = d[0], d[1]
        off = math.hypot((x1 + x2) / 2 - x, (y1 + y2) / 2 - y)
        rows.append(dict(ref=ref, footprint=fp, middle_of_two_nearest_openings_off_by_mm=round(off, 4),
                         openings_at_mm=[round(d1, 3), round(d2, 3)]))
        worst = max(worst, off)
    elif not d or d[0][0] > 6.0:
        near_fail.append(ref)
bad = [r for r in rows if r["middle_of_two_nearest_openings_off_by_mm"] > 0.02]
print(f"placement rows: {len(fp_of)} in the BOM; two-pad parts checked: {len(rows)}; "
      f"off by more than 0.02 mm: {len(bad)} {[b['ref'] for b in bad][:12]}; largest {worst:.4f} mm; "
      f"other parts with no paste opening within 6 mm: {near_fail}")
json.dump(dict(two_pad_parts_checked=len(rows), off_by_more_than_0_02_mm=bad, largest_mm=round(worst, 4),
               no_paste_within_6_mm=near_fail, rows=rows), open(outp, "w"), indent=1)
