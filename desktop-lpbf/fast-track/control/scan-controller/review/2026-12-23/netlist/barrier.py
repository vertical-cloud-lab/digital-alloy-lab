"""Isolation-barrier distances between copper of different domains, from the released Gerbers.

Usage: python -I barrier.py <work_dir> <schematic.json> <out_dir>
Needs conn.pkl (connectivity.py) and pads.json (parse_pcb.py).

Domains are assigned to schematic nets by joining nets through every part except the parts that
bridge a barrier (and with CHASSIS / CHASSIS_E pulled out as their own domain), then each copper
island takes the domain of the nets on it (connectivity.py found one net per copper component).

Reports, for every domain pair:
  * same layer: minimum copper-to-copper distance, its location, and the minimum once copper
    near the bridging parts' pins is excluded (the design allows < 3.5 mm only right at those pins)
  * other layers: minimum XY distance (0 = overlap) and overlap area between an island of one
    domain on one layer and an island of another domain on another layer
"""
import json
import pickle
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from shapely import STRtree
from shapely.geometry import Point, MultiPoint
from shapely.ops import nearest_points, unary_union

LAYERS = ['F_Cu', 'In1_Cu', 'In2_Cu', 'B_Cu']
BRIDGES = ['PS1', 'PS2', 'U23', 'U31', 'U32', 'U20', 'U21', 'U41', 'U42', 'U43', 'U44', 'C32', 'R23', 'R37', 'C51']
CHASSIS_NETS = {'CHASSIS', 'CHASSIS_E'}
SEEDS = {'GND': 'LOGIC', 'GND_H': 'HEAD', 'GND_L': 'LASER', '0V_F': 'FIELD'}
LIMIT = 3.5


def net_domains(sch):
    comp = sch['components']
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for n in sch['nets']:
        find(n)
    for r, c in comp.items():
        if r in BRIDGES:
            continue
        nets = [p['net'] for p in c['pins'].values()
                if not p['net'].startswith('unconnected-') and p['net'] not in CHASSIS_NETS]
        for n in nets[1:]:
            parent[find(n)] = find(nets[0])
    dom = {}
    for n in sch['nets']:
        if n in CHASSIS_NETS:
            dom[n] = 'CHASSIS'
            continue
        if n.startswith('unconnected-'):
            continue
        root = find(n)
        ds = {SEEDS[s] for s in SEEDS if find(s) == root}
        assert len(ds) == 1, (n, ds)
        dom[n] = ds.pop()
    return dom


def main():
    work = Path(sys.argv[1])
    sch = json.load(open(sys.argv[2]))
    out = Path(sys.argv[3])
    C = pickle.load(open(work / 'conn.pkl', 'rb'))
    pcb = json.load(open(work / 'pads.json'))
    islands = C['islands']
    parent = C['uf_parent']

    def find(a):
        while parent[a] != a:
            a = parent[a]
        return a

    dom = net_domains(sch)
    # unconnected pins: take the domain of the nearest pad of the same part that has one
    pads = [p for p in pcb['pads'] if any(l.endswith('.Cu') for l in p['layers'])]
    sch_pins = C['sch_pins']
    pad_dom = {}
    for p in pads:
        net = sch_pins.get((p['ref'], p['pad']))
        if net in dom:
            pad_dom[(p['ref'], p['pad'], p['x'], p['y'])] = dom[net]
    for p in pads:
        k = (p['ref'], p['pad'], p['x'], p['y'])
        if k in pad_dom:
            continue
        if p['ref'] in ('MH1', 'MH4'):
            pad_dom[k] = 'CHASSIS'  # unconnected M3 pads: the screw ties them to the enclosure
            continue
        same = [(np.hypot(q['x'] - p['x'], q['y'] - p['y']), pad_dom[(q['ref'], q['pad'], q['x'], q['y'])])
                for q in pads if q['ref'] == p['ref'] and (q['ref'], q['pad'], q['x'], q['y']) in pad_dom]
        pad_dom[k] = min(same)[1] if same else 'NONE'
    # copper component -> domain
    comp_dom = defaultdict(set)
    for k, root in C['pad_node'].items():
        ref, pn, X, Y = k
        # find the pad entry (Gerber Y = -y)
        cand = [d for (r, n, x, y), d in pad_dom.items() if r == ref and n == pn and abs(x - X) < 1e-3 and abs(-y - Y) < 1e-3]
        comp_dom[root].add(cand[0])
    multi = {str(r): sorted(d) for r, d in comp_dom.items() if len(d) > 1}
    island_dom = {}
    for ln in LAYERS:
        for i in range(len(islands[ln])):
            r = find((ln, i))
            ds = comp_dom.get(r, {'NONE'})
            island_dom[(ln, i)] = sorted(ds)[0] if len(ds) == 1 else 'MIXED'

    # bridging-part exclusion zones: convex hull of the part's copper pads + 1 mm
    zones = {}
    for ref in BRIDGES:
        pts = []
        for p in pads:
            if p['ref'] == ref:
                pts.append((p['x'] - p['w'] / 2, -p['y'] - p['h'] / 2))
                pts.append((p['x'] + p['w'] / 2, -p['y'] + p['h'] / 2))
                pts.append((p['x'] - p['h'] / 2, -p['y'] - p['w'] / 2))
                pts.append((p['x'] + p['h'] / 2, -p['y'] + p['w'] / 2))
        zones[ref] = MultiPoint(pts).convex_hull.buffer(1.0)
    zone_all = unary_union(list(zones.values()))

    def where(pt):
        return [r for r, z in zones.items() if z.contains(pt)]

    res_same = {}
    close_list = []
    for ln in LAYERS:
        polys = islands[ln]
        tree = STRtree(polys)
        doms = [island_dom[(ln, i)] for i in range(len(polys))]
        for i, a in enumerate(polys):
            for j in tree.query(a, predicate='dwithin', distance=25.0):
                if j <= i or doms[i] == doms[j]:
                    continue
                pair = tuple(sorted((doms[i], doms[j])))
                d = a.distance(polys[j])
                pa, pb = nearest_points(a, polys[j])
                key = (ln,) + pair
                if key not in res_same or d < res_same[key]['min_mm']:
                    res_same[key] = dict(min_mm=round(d, 4), at=(round(pa.x, 3), round(pa.y, 3), round(pb.x, 3), round(pb.y, 3)),
                                         bridge_zone=sorted(set(where(pa)) & set(where(pb))) or where(pa) + where(pb))
                if d < LIMIT:
                    ae = a.difference(zone_all)
                    be = polys[j].difference(zone_all)
                    if ae.is_empty or be.is_empty:
                        de = None
                    else:
                        de = ae.distance(be)
                    entry = dict(layer=ln, pair=pair, d=round(d, 4), at=(round(pa.x, 3), round(pa.y, 3), round(pb.x, 3), round(pb.y, 3)),
                                 zone=sorted(set(where(pa)) | set(where(pb))),
                                 d_outside_bridge_zones=None if de is None else round(de, 4))
                    if de is not None and de < LIMIT:
                        qa, qb = nearest_points(ae, be)
                        entry['at_outside'] = (round(qa.x, 3), round(qa.y, 3), round(qb.x, 3), round(qb.y, 3))
                    close_list.append(entry)
    # min outside zones per (layer, pair)
    res_same_out = {}
    for ln in LAYERS:
        polys = islands[ln]
        doms = [island_dom[(ln, i)] for i in range(len(polys))]
        bydom = defaultdict(list)
        for i, p in enumerate(polys):
            bydom[doms[i]].append(p.difference(zone_all))
        geo = {d: unary_union(v) for d, v in bydom.items()}
        for da, db in combinations(sorted(geo), 2):
            if geo[da].is_empty or geo[db].is_empty:
                continue
            dd = geo[da].distance(geo[db])
            pa, pb = nearest_points(geo[da], geo[db])
            res_same_out[(ln, da, db)] = dict(min_mm=round(dd, 4), at=(round(pa.x, 3), round(pa.y, 3), round(pb.x, 3), round(pb.y, 3)))

    # cross-layer: XY distance / overlap between islands of different domains on different layers
    res_cross = {}
    overlaps = []
    for la, lb in combinations(LAYERS, 2):
        pa_, pb_ = islands[la], islands[lb]
        tb = STRtree(pb_)
        for i, a in enumerate(pa_):
            da = island_dom[(la, i)]
            for j in tb.query(a, predicate='dwithin', distance=25.0):
                db = island_dom[(lb, j)]
                if da == db:
                    continue
                pair = tuple(sorted((da, db)))
                d = a.distance(pb_[j])
                key = (la, lb) + pair
                ov = 0.0
                if d == 0:
                    inter = a.intersection(pb_[j])
                    ov = inter.area
                    if ov > 0:
                        c = inter.representative_point()
                        overlaps.append(dict(layers=(la, lb), pair=pair, domains_by_layer={la: da, lb: db},
                                             area_mm2=round(ov, 3), at=(round(c.x, 2), round(c.y, 2)),
                                             bbox=tuple(round(v, 2) for v in inter.bounds)))
                e = res_cross.setdefault(key, dict(min_mm=1e9, overlap_mm2=0.0))
                e['overlap_mm2'] = round(e['overlap_mm2'] + ov, 3)
                if d < e['min_mm']:
                    pa2, pb2 = nearest_points(a, pb_[j])
                    e['min_mm'] = round(d, 4)
                    e['at'] = (round(pa2.x, 3), round(pa2.y, 3), round(pb2.x, 3), round(pb2.y, 3))
                    e['domain_on_' + la] = da
    overlaps.sort(key=lambda o: -o['area_mm2'])

    # cross-layer minimum per domain pair with copper near the bridging parts' pins excluded
    dom_geo = {}
    for ln in LAYERS:
        bydom = defaultdict(list)
        for i, p in enumerate(islands[ln]):
            bydom[island_dom[(ln, i)]].append(p.difference(zone_all))
        dom_geo[ln] = {d: unary_union(v) for d, v in bydom.items()}
    res_cross_out = {}
    for la, lb in combinations(LAYERS, 2):
        for da in sorted(dom_geo[la]):
            for db in sorted(dom_geo[lb]):
                if da == db:
                    continue
                ga, gb = dom_geo[la][da], dom_geo[lb][db]
                if ga.is_empty or gb.is_empty:
                    continue
                dd = ga.distance(gb)
                pa2, pb2 = nearest_points(ga, gb)
                ov = ga.intersection(gb).area if dd == 0 else 0.0
                res_cross_out[(la, lb, da, db)] = dict(min_mm=round(dd, 4), overlap_mm2=round(ov, 3),
                                                       at=(round(pa2.x, 3), round(pa2.y, 3), round(pb2.x, 3), round(pb2.y, 3)))

    # CHASSIS copper versus every other net, per layer (what sits within 3.5 mm of chassis copper)
    parent_nets = C['root_nets']
    chassis_near = []
    for ln in LAYERS:
        polys = islands[ln]
        tree = STRtree(polys)
        for i, a in enumerate(polys):
            if island_dom[(ln, i)] != 'CHASSIS':
                continue
            for j in tree.query(a, predicate='dwithin', distance=LIMIT):
                if island_dom[(ln, j)] == 'CHASSIS':
                    continue
                d = a.distance(polys[j])
                pa3, pb3 = nearest_points(a, polys[j])
                chassis_near.append(dict(layer=ln, chassis_net=sorted(parent_nets.get(find((ln, i)), ['?'])),
                                         other_net=sorted(parent_nets.get(find((ln, j)), ['(pad without schematic pin)'])),
                                         other_domain=island_dom[(ln, j)], d=round(d, 4),
                                         at=(round(pa3.x, 3), round(pa3.y, 3))))
    chassis_near.sort(key=lambda e: e['d'])

    out_json = dict(
        domains_of_nets={d: sorted(n for n in dom if dom[n] == d) for d in sorted(set(dom.values()))},
        components_with_mixed_domains=multi,
        island_domain_counts={ln: {d: sum(1 for (l, i), dd in island_dom.items() if l == ln and dd == d)
                                   for d in sorted(set(island_dom.values()))} for ln in LAYERS},
        same_layer_min={'|'.join(k): v for k, v in sorted(res_same.items())},
        same_layer_min_outside_bridge_zones={'|'.join(k): v for k, v in sorted(res_same_out.items())},
        same_layer_pairs_below_limit=close_list,
        cross_layer={'|'.join(k): v for k, v in sorted(res_cross.items()) if v['min_mm'] < 5 or v['overlap_mm2'] > 0},
        cross_layer_overlaps=overlaps,
        cross_layer_min_outside_bridge_zones={'|'.join(k): v for k, v in sorted(res_cross_out.items())},
        chassis_within_limit=chassis_near,
        bridge_zones={r: [round(v, 2) for v in z.bounds] for r, z in zones.items()},
    )
    json.dump(out_json, open(out / 'barrier.json', 'w'), indent=1, default=str)
    pickle.dump(dict(island_dom=island_dom, zones=zones, res_same=res_same, res_same_out=res_same_out,
                     res_cross=res_cross, res_cross_out=res_cross_out, overlaps=overlaps, close_list=close_list,
                     chassis_near=chassis_near), open(work / 'barrier.pkl', 'wb'))
    print('mixed-domain copper components:', multi)
    print('island domains:', out_json['island_domain_counts'])
    print('\nSAME LAYER minimum (all copper):')
    for k, v in sorted(res_same.items()):
        print(' ', k, v)
    print('\nSAME LAYER minimum outside bridge zones (bridge part pads hull + 1 mm):')
    for k, v in sorted(res_same_out.items()):
        flag = '  <-- below 3.5' if v['min_mm'] < LIMIT else ''
        print(' ', k, v, flag)
    print('\nCROSS LAYER (min XY distance, overlap area):')
    for k, v in sorted(res_cross.items()):
        if v['min_mm'] < LIMIT or v['overlap_mm2'] > 0:
            print(' ', k, v)
    print('\nCROSS LAYER outside bridge zones (domain pairs other than CHASSIS):')
    for k, v in sorted(res_cross_out.items()):
        if 'CHASSIS' in k[2:]:
            continue
        print(' ', k, v, '  <-- below 3.5' if v['min_mm'] < LIMIT else '')
    print('\nCHASSIS copper within 3.5 mm of other nets (nets summary):')
    summ = {}
    for e in chassis_near:
        key = (e['layer'], tuple(e['chassis_net']), tuple(e['other_net']))
        if key not in summ:
            summ[key] = e
    for k, e in sorted(summ.items(), key=lambda kv: kv[1]['d']):
        print(' ', e)
    print('\nlargest cross-layer overlaps:')
    for o in overlaps[:25]:
        print(' ', o)


if __name__ == '__main__':
    main()
