"""Join the Gerber geometry (measurements) to the KiCad board's refs and nets (labels) -> model.pkl.

Usage: python -I build_model.py <work_dir>   (needs layers.pkl from parse_layers.py and pcb.json from dump_pcb.py)

Every F_Cu flash is assigned to a KiCad pad or a via: a pad's flash is the non-via flash that contains the pad's
center and lies nearest to it; a via's flash is the F_Cu flash centered on its drill hit. Mask and paste openings
are tied to a pad when they intersect its copper flash.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from shapely import STRtree
from shapely.geometry import Point, Polygon


def rings_to_poly(rings_list):
    from shapely.ops import unary_union
    polys = [Polygon(r[0], r[1:]) for r in rings_list if len(r[0]) >= 3]
    return unary_union(polys) if polys else None


def main():
    work = Path(sys.argv[1])
    L = pickle.load(open(work / 'layers.pkl', 'rb'))
    pcb = json.load(open(work / 'pcb.json'))
    fcu = L['layers']['F_Cu']['flashes']
    fxy = cKDTree(np.array([(f[0], f[1]) for f in fcu]))
    vias_drill = [h for h in L['pth'] if 'Via' in (h[3] or '')]
    comp_drill = [h for h in L['pth'] if 'Via' not in (h[3] or '')]
    # KiCad vias keyed by position, for nets
    kv = cKDTree(np.array([v['pos'] for v in pcb['vias']]))
    via_flash_idx = set()
    vias = []
    for (x, y, d, fn) in vias_drill:
        dist, k = kv.query((x, y))
        assert dist < 1e-3, (x, y, dist)
        kvia = pcb['vias'][k]
        # the via's own flash: centered on the hit, a disk of the via's diameter (a pad may share the center)
        cands = [i for i in fxy.query_ball_point((x, y), 1e-3)
                 if abs(fcu[i][3].area - np.pi * kvia['width'] ** 2 / 4) < 0.002 * kvia['width'] ** 2
                 and i not in via_flash_idx]
        cands = cands[:1] if len(cands) > 1 and all(fcu[c][2] == fcu[cands[0]][2] for c in cands) else cands
        assert len(cands) == 1, (x, y, cands, [fcu[c][2] for c in cands])
        via_flash_idx.add(cands[0])
        vias.append(dict(x=x, y=y, drill=d, net=kvia['net'], ring=fcu[cands[0]][3], ring_d=kvia['width'],
                         front_tent=kvia['front_tent'], back_tent=kvia['back_tent']))
    # pads
    fps = {f['ref']: f for f in pcb['footprints']}
    pads = []
    for p in pcb['pads']:
        if not any(l == 'F.Cu' for l in p['layers']):
            continue
        X, Y = p['pos']
        best = None
        for i in fxy.query_ball_point((X, Y), 3.0):
            if i in via_flash_idx:
                continue
            f = fcu[i]
            if f[3].buffer(1e-4).contains(Point(X, Y)):
                dd = np.hypot(f[0] - X, f[1] - Y)
                if best is None or dd < best[0]:
                    best = (dd, i)
        if best is None:
            continue  # paste-only or aperture pads with no F_Cu flash
        f = fcu[best[1]]
        pads.append(dict(ref=p['ref'], num=p['num'], attr=p['attr'], net=p['net'], x=X, y=Y, flash=best[1],
                         geo=f[3], aperture=f[2], drill=p['drill'], value=fps[p['ref']]['value'],
                         fpid=fps[p['ref']]['fpid'], dnp=fps[p['ref']]['dnp']))
    used = [pp['flash'] for pp in pads]
    assert len(used) == len(set(used)), 'flash shared by two pads'
    unassigned = set(range(len(fcu))) - set(used) - via_flash_idx
    print(f'vias {len(vias)} (drill) | component holes {len(comp_drill)} | F_Cu pads matched {len(pads)} '
          f'(smd {sum(p["attr"] == "smd" for p in pads)}, pth {sum(p["attr"] == "pth" for p in pads)}) | '
          f'unassigned F_Cu flashes {len(unassigned)}')
    # mask and paste openings per pad
    for name, key in (('F_Mask', 'mask'), ('F_Paste', 'paste')):
        fl = L['layers'][name]['flashes']
        tree = STRtree([f[3] for f in fl])
        for pp in pads:
            idx = tree.query(pp['geo'], predicate='intersects')
            pp[key] = [int(i) for i in idx]
        print(name, 'openings', len(fl), '| pads with one:', sum(1 for pp in pads if pp[key]))
    # tracks on F.Cu from KiCad (for nets); geometry from Gerber draws is equivalent (Dec 23 check)
    from shapely.geometry import LineString
    tracks = []
    for t in pcb['tracks']:
        if t['layer'] != 'F.Cu':
            continue
        pts = [t['start'], t['mid'], t['end']] if t['arc'] else [t['start'], t['end']]
        ls = LineString(pts) if pts[0] != pts[-1] else Point(pts[0])
        tracks.append(dict(net=t['net'], width=t['width'], geo=ls.buffer(t['width'] / 2, quad_segs=24), pts=pts))
    zones = [dict(net=z['net'], layer=z['layer'], geo=rings_to_poly(z['filled'])) for z in pcb['zones']]
    pickle.dump(dict(vias=vias, pads=pads, comp_drill=comp_drill, tracks=tracks, zones=zones,
                     fps=fps, silk_kicad=pcb['silk']), open(work / 'model.pkl', 'wb'))


if __name__ == '__main__':
    main()
