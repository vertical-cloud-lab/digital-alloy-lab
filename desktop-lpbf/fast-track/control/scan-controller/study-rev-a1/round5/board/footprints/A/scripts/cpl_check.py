#!/usr/bin/env python3
"""For helper A's parts: put the JLCPCB library footprint (pads from /tmp/r5/jlc_fp.json, footprint origin,
+y down) on the board at the placement file's Mid X / Mid Y and Rotation (counterclockwise seen from the top),
and compare every numbered pad with the board's pad of the same number (/tmp/r5/board.json).
A wrong rotation or a mirrored footprint shows as a large distance. Read-only.
Usage: python3 -I cpl_check.py <cpl.csv> REF [REF...]"""
import csv, json, math, sys
cpl = {}
for row in csv.DictReader(open(sys.argv[1], newline='')):
    cpl[row['Designator']] = (float(row['Mid X'].replace('mm', '')), -float(row['Mid Y'].replace('mm', '')), float(row['Rotation']))
b = json.load(open('/tmp/r5/board.json'))['parts']
j = json.load(open('/tmp/r5/jlc_fp.json'))
for ref in sys.argv[2:]:
    p = b[ref]; c = p['fields'].get('LCSC'); e = j.get(c)
    if ref not in cpl or not e or not e.get('pads'):
        print(f"{ref}: no placement row or no JLC pads"); continue
    mx, my, rot = cpl[ref]
    th = math.radians(rot); cs, sn = math.cos(th), math.sin(th)
    board = {}
    for pad in p['pads']:
        if pad['num'] and ('F.Cu' in pad['layers'] or 'B.Cu' in pad['layers']):
            board.setdefault(pad['num'], []).append((pad['x'], pad['y']))
    worst = 0.0; worst_n = None; n = 0; missing = []
    detail = []
    for q in e['pads']:
        num = str(q['num'])
        x = mx + q['x'] * cs + q['y'] * sn
        y = my - q['x'] * sn + q['y'] * cs
        if num not in board:
            missing.append(num); continue
        d = min(math.hypot(x - bx, y - by) for bx, by in board[num])
        n += 1
        if d > worst: worst, worst_n = d, num
        if num in ('1', '2', '4', '8', '9', '16', '40', '20', '21', '13', '14', '25'):
            detail.append(f"{num}:({x:.2f},{y:.2f}) d={d:.2f}")
    print(f"{ref} {c} kicad rot {p['rot']} cpl ({mx},{my}) rot {rot}: {n} pads compared, worst distance {worst:.3f} mm at pad {worst_n}; JLC pads with no board pad of that number: {missing[:8]}")
    print("    " + "; ".join(detail[:8]))
