"""Copper connectivity of the released Gerbers versus the schematic netlist.

Usage: python -I connectivity.py <work_dir> <schematic.json> <out_dir>
Needs <work_dir>/layers.pkl (parse_gerbers.py) and <work_dir>/pads.json (parse_pcb.py).

Steps
 1. islands = polygons of the union of all dark copper on each layer
 2. every PTH hole joins the islands it overlaps on each layer (disk of the finished-hole
    diameter tested against the copper, so inner-layer clearances are respected)
 3. every board pad is located in the Gerber frame (X = x, Y = -y, verified here against the
    flashes and drill hits) and attached to its island (SMD) or hole (THT)
 4. schematic nets are compared with the joined copper components: opens, shorts, missing
"""
import json
import math
import pickle
import sys
from collections import defaultdict, Counter
from pathlib import Path

import numpy as np
import shapely
from shapely import STRtree
from shapely.geometry import Point, box, LineString
from shapely import affinity
from scipy.spatial import cKDTree

LAYERS = ['F_Cu', 'In1_Cu', 'In2_Cu', 'B_Cu']


class UF:
    def __init__(self):
        self.p = {}

    def find(self, a):
        self.p.setdefault(a, a)
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


def to_gerber(x, y):
    """KiCad board frame (y down) -> Gerber frame. Verified below against flashes and drill hits."""
    return x, -y


def expected_pad_shape(p):
    X, Y = to_gerber(p['x'], p['y'])
    w, h = p['w'], p['h']
    sh = p['shape']
    if sh == 'circle':
        g = Point(0, 0).buffer(w / 2, quad_segs=24)
    elif sh == 'rect':
        g = box(-w / 2, -h / 2, w / 2, h / 2)
    elif sh == 'roundrect':
        r = (p['rratio'] or 0.25) * min(w, h)
        g = box(-w / 2 + r, -h / 2 + r, w / 2 - r, h / 2 - r).buffer(r, quad_segs=24) if r > 0 else box(-w / 2, -h / 2, w / 2, h / 2)
    elif sh == 'oval':
        if abs(w - h) < 1e-9:
            g = Point(0, 0).buffer(w / 2, quad_segs=24)
        elif w > h:
            g = LineString([(-(w - h) / 2, 0), ((w - h) / 2, 0)]).buffer(h / 2, quad_segs=24)
        else:
            g = LineString([(0, -(h - w) / 2), (0, (h - w) / 2)]).buffer(w / 2, quad_segs=24)
    else:
        return None
    dr = p.get('drill')
    if isinstance(dr, list) and dr and dr[0] == 'offset':  # pad shape offset, pad-local frame (y down)
        g = affinity.translate(g, dr[2], -dr[3])
    g = affinity.rotate(g, p['rot'], origin=(0, 0))  # KiCad angle is CCW as seen; Gerber Y-up keeps the view
    return affinity.translate(g, X, Y)


def main():
    work = Path(sys.argv[1])
    sch = json.load(open(sys.argv[2]))
    out = Path(sys.argv[3])
    L = pickle.load(open(work / 'layers.pkl', 'rb'))
    pcb = json.load(open(work / 'pads.json'))
    pads = pcb['pads']
    report = {}

    islands = {}
    trees = {}
    for ln in LAYERS:
        u = L['layers'][ln]['union']
        polys = list(u.geoms) if u.geom_type == 'MultiPolygon' else [u]
        islands[ln] = polys
        trees[ln] = STRtree(polys)
    report['islands_per_layer'] = {ln: len(islands[ln]) for ln in LAYERS}

    # ---- holes join islands -------------------------------------------------------------
    uf = UF()
    for ln in LAYERS:
        for i in range(len(islands[ln])):
            uf.find((ln, i))
    holes = L['pth']
    hole_hits = []  # per hole: {layer: [island idx]}
    hole_issues = []
    rings = []  # (ring, layer, x, y, d)
    for hi, (x, y, d, fn) in enumerate(holes):
        disk = Point(x, y).buffer(d / 2, quad_segs=24)
        c = Point(x, y)
        hits = {}
        for ln in LAYERS:
            idx = list(trees[ln].query(disk, predicate='intersects'))
            hits[ln] = idx
            if len(idx) > 1:
                hole_issues.append(dict(kind='hole touches >1 island', hole=hi, x=x, y=y, d=d, layer=ln, islands=idx))
            for i in idx:
                poly = islands[ln][i]
                if poly.contains(disk):
                    ring = poly.boundary.distance(c) - d / 2
                    rings.append((ring, ln, x, y, d, fn))
                else:
                    hole_issues.append(dict(kind='hole breaks out of copper', hole=hi, x=x, y=y, d=d, layer=ln,
                                            uncovered_area=round(disk.difference(poly).area, 5)))
            if not idx:
                hole_issues.append(dict(kind='no copper at hole', hole=hi, x=x, y=y, d=d, layer=ln))
        nodes = [(ln, i) for ln in LAYERS for i in hits[ln]]
        for n in nodes[1:]:
            uf.union(nodes[0], n)
        hole_hits.append(hits)
    for (x, y, d, fn) in L['npth']:
        disk = Point(x, y).buffer(d / 2)
        for ln in LAYERS:
            if list(trees[ln].query(disk, predicate='intersects')):
                hole_issues.append(dict(kind='NPTH cuts copper', x=x, y=y, d=d, layer=ln))
    report['hole_issues'] = hole_issues
    report['holes'] = len(holes)
    report['npth'] = len(L['npth'])

    # ---- locate pads, verify the transform ---------------------------------------------------
    flash_xy = {ln: np.array([(f[0], f[1]) for f in L['layers'][ln]['flashes']]) for ln in LAYERS}
    flash_tree = {ln: cKDTree(flash_xy[ln]) for ln in LAYERS}
    hole_xy = np.array([(h[0], h[1]) for h in holes])
    hole_tree = cKDTree(hole_xy)
    pad_node = {}
    pad_checks = []
    smd_off = []
    tht_off = []
    shape_dev = []
    for p in pads:
        cu = [l for l in p['layers'] if l.endswith('.Cu')]
        if not cu:
            continue  # paste-only window, not copper
        X, Y = to_gerber(p['x'], p['y'])
        key = (p['ref'], p['pad'], round(X, 4), round(Y, 4))
        if p['type'] == 'smd':
            ln = {'F.Cu': 'F_Cu', 'B.Cu': 'B_Cu'}[cu[0]]
            exp = expected_pad_shape(p)
            ex, ey = (exp.centroid.x, exp.centroid.y) if exp is not None else (X, Y)  # includes any shape offset
            dist, fi = flash_tree[ln].query((ex, ey))
            smd_off.append(dist)
            dev = None
            if exp is not None:
                # several flashes can share a center (a via in the pad); take the best-matching one
                cands = flash_tree[ln].query_ball_point((ex, ey), 0.002)
                devs = [L['layers'][ln]['flashes'][c][3].symmetric_difference(exp).area / exp.area for c in cands]
                dev = min(devs) if devs else 1.0
                shape_dev.append((dev, p['ref'], p['pad'], p['shape']))
            idx = [i for i in trees[ln].query(Point(X, Y), predicate='intersects')]
            if len(idx) != 1:
                pad_checks.append(dict(kind='SMD pad center not on exactly one island', ref=p['ref'], pad=p['pad'], X=X, Y=Y, n=len(idx)))
                continue
            if dist > 0.002:
                pad_checks.append(dict(kind='SMD pad without flash', ref=p['ref'], pad=p['pad'], X=X, Y=Y, dist=dist))
            if dev is not None and dev > 0.03:
                pad_checks.append(dict(kind='flash shape differs from pad', ref=p['ref'], pad=p['pad'], X=X, Y=Y, rel_sym_diff=round(dev, 4)))
            pad_node[key] = uf.find((ln, idx[0]))
        else:
            dist, hi = hole_tree.query((X, Y))
            tht_off.append(dist)
            hd = holes[hi][2]
            dr = p['drill']
            if dist > 0.002:
                pad_checks.append(dict(kind='THT pad without drill hit', ref=p['ref'], pad=p['pad'], X=X, Y=Y, dist=dist))
                continue
            if not isinstance(dr, float) or abs(dr - hd) > 0.001:
                pad_checks.append(dict(kind='drill size differs', ref=p['ref'], pad=p['pad'], X=X, Y=Y, pcb=dr, gerber=hd))
            # pad copper on both outer layers
            for ln in ('F_Cu', 'B_Cu'):
                fd, fi = flash_tree[ln].query((X, Y))
                if fd > 0.002:
                    pad_checks.append(dict(kind='THT pad without flash', ref=p['ref'], pad=p['pad'], layer=ln))
                else:
                    exp = expected_pad_shape(p)
                    if exp is not None:
                        cands = flash_tree[ln].query_ball_point((X, Y), 0.002)
                        dev = min(L['layers'][ln]['flashes'][c][3].symmetric_difference(exp).area / exp.area for c in cands)
                        shape_dev.append((dev, p['ref'], p['pad'] + '@' + ln, p['shape']))
                        if dev > 0.03:
                            pad_checks.append(dict(kind='THT flash shape differs from pad', ref=p['ref'], pad=p['pad'], layer=ln, rel_sym_diff=round(dev, 4)))
            nodes = [(ln, i) for ln in LAYERS for i in hole_hits[hi][ln]]
            if not nodes:
                pad_checks.append(dict(kind='THT hole without copper', ref=p['ref'], pad=p['pad']))
                continue
            pad_node[key] = uf.find(nodes[0])
    report['pad_checks'] = pad_checks
    report['transform'] = dict(
        rule='X_gerber = x_kicad, Y_gerber = -y_kicad (mm), no offset, no rotation',
        smd_pads=len(smd_off), smd_max_offset_mm=float(max(smd_off)),
        tht_pads=len(tht_off), tht_max_offset_mm=float(max(tht_off)),
        shape_checked=len(shape_dev), shape_max_rel_symdiff=float(max(s[0] for s in shape_dev)),
        worst_shapes=[(round(a, 4), b, c, d) for a, b, c, d in sorted(shape_dev, reverse=True)[:5]])

    # vias in the board file also coincide with drill hits (informational)
    vxy = np.array([to_gerber(v['x'], v['y']) for v in pcb['vias']])
    vd, _ = hole_tree.query(vxy)
    report['transform']['vias'] = len(vxy)
    report['transform']['via_max_offset_mm'] = float(vd.max())
    allxy = np.vstack([vxy] + [np.array([to_gerber(p['x'], p['y'])]) for p in pads if p['type'] == 'thru_hole'])
    hd2, hidx = cKDTree(allxy).query(hole_xy)
    report['transform']['holes_matched_to_pad_or_via'] = int((hd2 < 0.002).sum())

    # ---- schematic comparison ------------------------------------------------------------
    comp = sch['components']
    sch_pins = {(r, pn): pin['net'] for r, c in comp.items() for pn, pin in c['pins'].items()}
    board_pad_keys = defaultdict(list)
    for k in pad_node:
        board_pad_keys[(k[0], k[1])].append(k)
    missing_on_board = sorted([f'{r}:{pn}' for (r, pn) in sch_pins if (r, pn) not in board_pad_keys])
    no_sch_pin = sorted({f'{k[0]}:{k[1]}' for k in pad_node if (k[0], k[1]) not in sch_pins})
    report['schematic_pins'] = len(sch_pins)
    report['board_copper_pads'] = len(pad_node)
    report['missing_on_board'] = missing_on_board
    report['board_pads_without_schematic_pin'] = no_sch_pin

    net_roots = defaultdict(set)
    root_nets = defaultdict(set)
    root_pads = defaultdict(list)
    for k, root in pad_node.items():
        net = sch_pins.get((k[0], k[1]))
        root_pads[root].append(k)
        if net is None:
            continue
        net_roots[net].add(root)
        root_nets[root].add(net)
    opens = {}
    for net, roots in net_roots.items():
        if len(roots) > 1:
            groups = []
            for r in roots:
                groups.append(sorted(f'{k[0]}:{k[1]}' for k in root_pads[r] if sch_pins.get((k[0], k[1])) == net))
            opens[net] = groups
    shorts = {}
    for root, nets in root_nets.items():
        if len(nets) > 1:
            shorts[str(root)] = {n: sorted(f'{k[0]}:{k[1]}' for k in root_pads[root] if sch_pins.get((k[0], k[1])) == n) for n in nets}
    # pads with no schematic pin: what else is on their copper?
    orphan_company = {}
    for k, root in pad_node.items():
        if (k[0], k[1]) not in sch_pins:
            others = sorted(root_nets.get(root, []))
            orphan_company[f'{k[0]}:{k[1]}@({k[2]},{k[3]})'] = others
    report['nets_checked'] = len(net_roots)
    report['opens'] = opens
    report['shorts'] = shorts
    report['orphan_pads_connected_nets'] = orphan_company
    single = {n: sorted(net_roots[n]) for n in net_roots if len(sch['nets'][n]) == 1}
    report['single_pad_nets'] = len(single)
    report['single_pad_nets_sharing_copper'] = {n: sorted(root_nets[list(r)[0]]) for n, r in single.items() if len(root_nets[list(r)[0]]) > 1}

    # ---- components without pads (floating copper) ----------------------------------------
    comp_area = defaultdict(float)
    comp_layers = defaultdict(set)
    for ln in LAYERS:
        for i, poly in enumerate(islands[ln]):
            r = uf.find((ln, i))
            comp_area[r] += poly.area
            comp_layers[r].add(ln)
    floating = [(round(a, 3), str(r), sorted(comp_layers[r])) for r, a in comp_area.items() if r not in root_pads]
    floating.sort(reverse=True)
    report['copper_components'] = len(comp_area)
    report['components_with_pads'] = len(root_pads)
    report['floating_components'] = len(floating)
    report['floating_largest'] = floating[:15]
    report['floating_total_area_mm2'] = round(sum(f[0] for f in floating), 3)
    # floating = islands without pads: which have a hole (via-only) vs none
    report['annular_ring_min'] = sorted(rings)[:10]

    pickle.dump(dict(islands=islands, uf_parent=uf.p, pad_node=pad_node, root_nets=dict(root_nets),
                     root_pads=dict(root_pads), hole_hits=hole_hits, rings=rings, floating=floating,
                     sch_pins=sch_pins), open(work / 'conn.pkl', 'wb'))
    json.dump(report, open(out / 'connectivity.json', 'w'), indent=1, default=str)
    # concise print
    for k in ['islands_per_layer', 'holes', 'npth', 'transform', 'schematic_pins', 'board_copper_pads', 'nets_checked',
              'single_pad_nets', 'copper_components', 'components_with_pads', 'floating_components', 'floating_total_area_mm2']:
        print(k, '=', report[k])
    print('hole issues:', Counter(h['kind'] for h in hole_issues))
    print('pad checks:', Counter(c['kind'] for c in pad_checks), pad_checks[:10])
    print('missing_on_board:', missing_on_board)
    print('board pads without schematic pin:', no_sch_pin)
    print('orphan pads company:', {k: v for k, v in orphan_company.items() if v})
    print('OPENS:', json.dumps(opens, indent=0))
    print('SHORTS:', json.dumps(shorts, indent=0))
    print('single-pad nets sharing copper:', report['single_pad_nets_sharing_copper'])
    print('floating largest:', floating[:8])
    print('annular ring min:', report['annular_ring_min'][:5])


if __name__ == '__main__':
    main()
