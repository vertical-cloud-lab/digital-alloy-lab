#!/usr/bin/env python3
"""Round 5 board review, item 4: do the parts JLCPCB will place collide?

For each BOM line, the body is the "component shape" (layer 99) that JLCPCB's own library footprint carries
(source: JLCEDA/EasyEDA Official Library, https://easyeda.com, https://lceda.cn/), read from the cached answer of
EasyEDA's public API.  Each body is put at its placement-file row (counterclockwise about the footprint's origin)
and compared with every other body and with every other part's pads.  The KiCad board file is not read.
usage: jlc_bodies.py <cache dir> <bom.csv> <cpl.csv> <out.json>
"""
import csv, json, math, os, re, sys
from shapely import affinity
from shapely.geometry import Polygon, box, MultiPoint
from shapely.ops import unary_union
U = 0.254

def body_of(cache, lcsc):
    j = json.load(open(os.path.join(cache, f'easyeda_{lcsc}.json')))
    ds = j['result']['packageDetail']['dataStr']
    ox, oy = float(ds['head']['x']), float(ds['head']['y'])
    polys, pads, src = [], [], 'layer 99'
    for s in ds['shape']:
        f = s.split('~')
        if f[0] == 'SOLIDREGION' and f[1] == '99':
            nums = [float(v) for v in re.findall(r'-?\d+\.?\d*', f[3])]
            pts = [((nums[k] - ox) * U, (nums[k + 1] - oy) * U) for k in range(0, len(nums) - 1, 2)]
            if len(pts) >= 3:
                polys.append(MultiPoint(pts).convex_hull if 'A' in f[3] or 'C' in f[3] else Polygon(pts).buffer(0))
        if f[0] == 'PAD':
            x, y, w, h = (float(f[2]) - ox) * U, (float(f[3]) - oy) * U, float(f[4]) * U, float(f[5]) * U
            rot = float(f[11] or 0)
            pads.append(affinity.translate(affinity.rotate(box(-w / 2, -h / 2, w / 2, h / 2), rot, origin=(0, 0)), x, y))
    if not polys:
        src = 'pads only (no layer 99 shape)'
        polys = [unary_union(pads).envelope] if pads else []
    return (unary_union(polys) if polys else None), pads, src

def place(g, x, y, rot):
    # EasyEDA +y is down; mirror to +y up, then rotate counterclockwise and move to the Gerber frame
    g = affinity.scale(g, 1, -1, origin=(0, 0))
    return affinity.translate(affinity.rotate(g, rot, origin=(0, 0)), x, y)

def main(cache, bom_path, cpl_path, out_path):
    lcsc = {}
    for row in csv.DictReader(open(bom_path)):
        for d in row['Designator'].split(','):
            lcsc[d.strip()] = [v for k, v in row.items() if 'LCSC' in k or 'JLCPCB' in k][0].strip()
    parts = {}
    for row in csv.DictReader(open(cpl_path)):
        ref = row['Designator']
        b, pads, src = body_of(cache, lcsc[ref])
        x, y, rot = float(row['Mid X'].replace('mm', '')), float(row['Mid Y'].replace('mm', '')), float(row['Rotation'])
        parts[ref] = dict(body=place(b, x, y, rot), pads=[place(p, x, y, rot) for p in pads], src=src, lcsc=lcsc[ref])
    refs = sorted(parts)
    hits, close, on_pads = [], [], []
    for i, a in enumerate(refs):
        for c in refs[i + 1:]:
            A, C = parts[a]['body'], parts[c]['body']
            if A.distance(C) > 1.0:
                continue
            ov = A.intersection(C).area
            if ov > 1e-4:
                hits.append((a, c, round(ov, 3)))
            elif A.distance(C) < 0.3:
                close.append((round(A.distance(C), 3), a, c))
            for p, q in ((a, c), (c, a)):
                for pad in parts[q]['pads']:
                    o = parts[p]['body'].intersection(pad).area
                    if o > 1e-3:
                        on_pads.append((p, q, round(o, 3)))
                        break
    nosrc = sorted(r for r in refs if parts[r]['src'] != 'layer 99')
    print('parts placed:', len(refs), '; bodies taken from pads only:', nosrc)
    print('BODY OVER BODY:', hits)
    print('BODY OVER ANOTHER PART\'S PAD:', on_pads)
    print('BODIES UNDER 0.3 mm APART:', sorted(close))
    for r in ('PS1', 'PS2', 'C1', 'J2', 'A1', 'L1'):
        print(r, parts[r]['lcsc'], 'body bounds (Gerber frame, mm):', [round(v, 2) for v in parts[r]['body'].bounds])
    json.dump(dict(hits=hits, on_pads=on_pads, close=sorted(close), pads_only=nosrc,
                   bodies={r: [round(v, 3) for v in parts[r]['body'].bounds] for r in refs}), open(out_path, 'w'), indent=1)

if __name__ == '__main__':
    main(*sys.argv[1:5])
