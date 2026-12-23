"""Vias inside SMD pads: is the via drill under a paste aperture, and is it open on either mask?

Usage: python -I via_in_pad.py <gerber_dir> <work_dir> <out_dir>
"""
import json
import pickle
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from shapely import STRtree
from shapely.geometry import Point
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).parent))
from parse_gerbers import parse_copper  # noqa: E402  (same converter, applied to paste and mask layers)


def main():
    g = Path(sys.argv[1]); work = Path(sys.argv[2]); out = Path(sys.argv[3])
    L = pickle.load(open(work / 'layers.pkl', 'rb'))
    pcb = json.load(open(work / 'pads.json'))
    paste = parse_copper(g / 'scan-controller-F_Paste.gtp')['union']
    fmask = parse_copper(g / 'scan-controller-F_Mask.gts')['union']
    bmask = parse_copper(g / 'scan-controller-B_Mask.gbs')['union']
    pads = [p for p in pcb['pads'] if p['type'] == 'smd' and 'F.Cu' in p['layers']]
    holes = [h for h in L['pth'] if 'Via' in h[3]]
    fl = [f for f in L['layers']['F_Cu']['flashes']]
    pad_flash = []
    fxy = cKDTree(np.array([(f[0], f[1]) for f in fl]))
    for p in pads:
        X, Y = p['x'], -p['y']
        # the pad's own flash: any flash within 2 um that is not the 0.6 mm via circle
        cands = [fl[c] for c in fxy.query_ball_point((X, Y), 1.0)]
        best = None
        for f in cands:
            if f[3].contains(Point(X, Y)) and 'circle aperture d=0.6 ' not in f[2]:
                best = f
                break
        if best is not None:
            pad_flash.append((p, best[3]))
    tree = STRtree([pf[1] for pf in pad_flash])
    rows = []
    for (x, y, d, fn) in holes:
        disk = Point(x, y).buffer(d / 2, quad_segs=24)
        for j in tree.query(disk, predicate='intersects'):
            p, geo = pad_flash[j]
            rows.append(dict(ref=p['ref'], pad=p['pad'], x=x, y=y, drill=d,
                             hole_fraction_inside_pad=round(disk.intersection(geo).area / disk.area, 3),
                             under_paste=bool(paste.intersects(disk)),
                             paste_area_fraction_over_hole=round(paste.intersection(disk).area / disk.area, 3),
                             top_mask_open=bool(fmask.intersects(disk)), bottom_mask_open=bool(bmask.intersects(disk)),
                             pad_area_mm2=round(geo.area, 3), in_paste_layers='F.Paste' in p['layers']))
    refs = Counter(r['ref'] for r in rows)
    summ = dict(vias=len(holes), vias_in_smd_pads=len({(r['x'], r['y']) for r in rows}), pads_with_via=len(rows),
                under_paste=sum(r['under_paste'] for r in rows), top_mask_open=sum(r['top_mask_open'] for r in rows),
                bottom_mask_open=sum(r['bottom_mask_open'] for r in rows),
                parts=len(refs), by_part=dict(sorted(refs.items())))
    json.dump(dict(summary=summ, rows=rows), open(out / 'via_in_pad.json', 'w'), indent=1)
    print(json.dumps(summ))
    ics = sorted({r['ref'] for r in rows if r['ref'][0] in 'UAQ'})
    print('ICs/modules/transistors with via-in-pad:', ics)


if __name__ == '__main__':
    main()
