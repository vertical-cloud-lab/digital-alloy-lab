"""Manufacturing quick stats from the released copper Gerbers and the PTH drill file.

Usage: python -I mfg.py <work_dir> <out_dir>
Needs layers.pkl (parse_gerbers.py), conn.pkl (connectivity.py), pads.json (parse_pcb.py).
"""
import json
import pickle
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from shapely import STRtree
from shapely.geometry import Point
from shapely.ops import nearest_points, unary_union

LAYERS = ['F_Cu', 'In1_Cu', 'In2_Cu', 'B_Cu']


def main():
    work = Path(sys.argv[1])
    out = Path(sys.argv[2])
    L = pickle.load(open(work / 'layers.pkl', 'rb'))
    C = pickle.load(open(work / 'conn.pkl', 'rb'))
    pcb = json.load(open(work / 'pads.json'))
    islands = C['islands']
    holes = L['pth']
    outline = L['outline']
    res = {}

    # 1. trace widths (D01 strokes) per layer
    tw = {}
    for ln in LAYERS:
        ws = [round(d[0], 4) for d in L['layers'][ln]['draws'] if d[0] is not None]
        tw[ln] = dict(n=len(ws), min=min(ws) if ws else None, widths=dict(sorted(Counter(ws).items())))
    res['trace_widths_mm'] = tw

    # 2. copper-to-copper spacing between different islands, per layer
    parent = C['uf_parent']

    def root(a):
        while parent[a] != a:
            a = parent[a]
        return a

    sp = {}
    for ln in LAYERS:
        polys = islands[ln]
        tree = STRtree(polys)
        best = {'different_net': (1e9, None, None), 'same_net': (1e9, None, None)}
        below = {'different_net': Counter(), 'same_net': Counter()}
        for i, a in enumerate(polys):
            for j in tree.query(a, predicate='dwithin', distance=0.5):
                if j <= i:
                    continue
                ri, rj = root((ln, i)), root((ln, j))
                kind = 'same_net' if ri == rj else 'different_net'
                d = a.distance(polys[j])
                for thr in (0.09, 0.1, 0.127, 0.15, 0.2, 0.25):
                    if d < thr - 1e-6:
                        below[kind][thr] += 1
                if d < best[kind][0]:
                    pa, pb = nearest_points(a, polys[j])
                    nets = sorted(set(C['root_nets'].get(ri, [])) | set(C['root_nets'].get(rj, [])))
                    best[kind] = (d, (round(pa.x, 3), round(pa.y, 3), round(pb.x, 3), round(pb.y, 3)), nets)
        sp[ln] = {k: dict(min_mm=round(v[0], 4), at=v[1], nets=v[2],
                          pairs_below={str(t): n for t, n in sorted(below[k].items())}) for k, v in best.items()}
    res['island_spacing'] = sp

    # 3. hole edge to copper it does not connect to, per layer; 4. hole-to-hole; 5. rings
    hole_xy = np.array([(h[0], h[1]) for h in holes])
    kinds = ['via' if 'Via' in h[3] else 'component' for h in holes]
    hc = {}
    for ln in LAYERS:
        polys = islands[ln]
        tree = STRtree(polys)
        best = {'via': (1e9, None), 'component': (1e9, None)}
        for hi, (x, y, d, fn) in enumerate(holes):
            disk = Point(x, y).buffer(d / 2, quad_segs=24)
            mine = set(C['hole_hits'][hi][ln])
            for j in tree.query(disk, predicate='dwithin', distance=1.0):
                if j in mine:
                    continue
                dd = polys[j].distance(Point(x, y)) - d / 2
                if dd < best[kinds[hi]][0]:
                    best[kinds[hi]] = (dd, (x, y, d))
        hc[ln] = {k: dict(min_mm=round(v[0], 4), hole=v[1]) for k, v in best.items()}
    res['hole_edge_to_unconnected_copper'] = hc
    t = cKDTree(hole_xy)
    pairs = t.query_pairs(3.0)
    hh = {'via-via': (1e9, None), 'pad-pad': (1e9, None), 'via-pad': (1e9, None)}
    for i, j in pairs:
        gap = np.hypot(*(hole_xy[i] - hole_xy[j])) - holes[i][2] / 2 - holes[j][2] / 2
        k = '-'.join(sorted([('via' if kinds[i] == 'via' else 'pad'), ('via' if kinds[j] == 'via' else 'pad')], reverse=True))
        k = {'via-via': 'via-via', 'pad-pad': 'pad-pad', 'via-pad': 'via-pad', 'pad-via': 'via-pad'}[k]
        if gap < hh[k][0]:
            hh[k] = (gap, (holes[i][:3], holes[j][:3]))
    res['hole_to_hole_edge_gap'] = {k: dict(min_mm=round(v[0], 4), holes=v[1]) for k, v in hh.items()}
    rings = defaultdict(lambda: (1e9, None))
    for ring, ln, x, y, d, fn in C['rings']:
        k = ('via' if 'Via' in fn else 'component') + f' d={d}' + (' outer' if ln in ('F_Cu', 'B_Cu') else ' inner')
        if ring < rings[k][0]:
            rings[k] = (ring, (ln, x, y))
    res['annular_ring_min_mm'] = {k: dict(min_mm=round(v[0], 4), at=v[1]) for k, v in sorted(rings.items())}
    res['drill_tools'] = {str(k): v for k, v in L['ptools'].items()}
    res['drill_counts'] = dict(Counter((h[2], 'via' if 'Via' in h[3] else 'component') for h in holes).items()) and \
        {f'{d} {k}': n for (d, k), n in sorted(Counter((h[2], 'via' if 'Via' in h[3] else 'component') for h in holes).items())}
    # via pad diameters on outer layers
    vp = Counter()
    for ln in ('F_Cu', 'B_Cu'):
        fx = np.array([(f[0], f[1]) for f in L['layers'][ln]['flashes']])
        ft = cKDTree(fx)
        for hi, (x, y, d, fn) in enumerate(holes):
            if 'Via' not in fn:
                continue
            for c in ft.query_ball_point((x, y), 0.002):
                f = L['layers'][ln]['flashes'][c]
                if 'circle' in f[2]:
                    vp[(ln, d, f[2])] += 1
    res['via_pads'] = {f'{k[0]} drill {k[1]}: {k[2]}': v for k, v in sorted(vp.items())}

    # 6. copper to board edge
    edge = outline.exterior
    ce = {}
    for ln in LAYERS:
        u = unary_union(islands[ln])
        d = u.distance(edge)
        pa, pb = nearest_points(u, edge)
        outside = u.difference(outline).area
        ce[ln] = dict(min_mm=round(d, 4), at=(round(pa.x, 3), round(pa.y, 3)), copper_outside_outline_mm2=round(outside, 6))
    res['copper_to_board_edge'] = ce

    # 7. narrow copper (morphological opening): pieces of copper thinner than 2r
    narrow = {}
    for ln in LAYERS:
        out_ln = {}
        for r in (0.045, 0.075):
            cnt = 0
            worst = []
            for poly in islands[ln]:
                op = poly.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)
                diff = poly.difference(op)
                if diff.is_empty:
                    continue
                parts = list(diff.geoms) if hasattr(diff, 'geoms') else [diff]
                for p in parts:
                    # ignore corner slivers: require a piece that is long (>4r) and not tiny
                    if p.area > 0.002 and p.length > 8 * r:
                        mrr = p.minimum_rotated_rectangle
                        cnt += 1
                        c = p.representative_point()
                        worst.append((round(p.area, 4), (round(c.x, 2), round(c.y, 2))))
            worst.sort(reverse=True)
            out_ln[f'thinner_than_{2 * r:.2f}mm'] = dict(count=cnt, largest=worst[:5])
        narrow[ln] = out_ln
    res['narrow_copper'] = narrow

    # 8. vias inside SMD pads (via-in-pad)
    vip = []
    smd_flash = [f for f in L['layers']['F_Cu']['flashes'] if 'circle aperture d=0.6' not in f[2]]
    ftree = STRtree([f[3] for f in smd_flash])
    for hi, (x, y, d, fn) in enumerate(holes):
        if 'Via' not in fn:
            continue
        disk = Point(x, y).buffer(d / 2)
        hits = [smd_flash[j] for j in ftree.query(disk, predicate='intersects')]
        hits = [h for h in hits if not (abs(h[0] - x) < 1e-3 and abs(h[1] - y) < 1e-3 and 'circle' in h[2])]
        if hits:
            vip.append((x, y, d))
    # name the pads
    pads = [p for p in pcb['pads'] if p['type'] == 'smd' and any(l.endswith('.Cu') for l in p['layers'])]
    pxy = np.array([(p['x'], -p['y']) for p in pads])
    pt = cKDTree(pxy)
    named = []
    for (x, y, d) in vip:
        dd, i = pt.query((x, y))
        named.append(dict(x=x, y=y, drill=d, nearest_pad=f"{pads[i]['ref']}:{pads[i]['pad']}", offset_mm=round(dd, 3)))
    res['via_in_smd_pad'] = dict(count=len(vip), list=named)

    json.dump(res, open(out / 'mfg.json', 'w'), indent=1, default=str)
    for k, v in res.items():
        if k == 'via_in_smd_pad':
            print(k, v['count'], [f"{n['nearest_pad']}" for n in v['list']])
        else:
            print(k, json.dumps(v, default=str)[:1500])


if __name__ == '__main__':
    main()
