#!/usr/bin/env python3
"""Round 5 board review, item 3: isolation distances, measured on the order Gerbers.

Copper islands and their nets come from rebuild_from_order_files.py's method (Gerber copper joined
through the plated holes; nets named by the schematic pin that JLCPCB's pad of each placed part lands on).
Nets are grouped into isolation domains by walking the schematic: two nets are in one domain when a part
other than a barrier part (isolators, optocouplers, isolated DC-DC modules, the chassis parts) joins them.

Reports, for every pair of domains: the smallest copper-to-copper gap on each layer, and the smallest
plan-view gap between adjacent layers (where only the prepreg or the core is between them).

usage: barriers.py <zipdir> <rebuild.json> <sch.xml> <board.json or -> <out.json> [extra barrier refs, comma separated]

Pass J2 as an extra barrier part to split CHASSIS from HEAD: J2's shell pads are on CHASSIS and its contacts on
HEAD nets, so without it the two come out as one domain.
"""
import collections, itertools, json, os, sys
import xml.etree.ElementTree as ET
from shapely import STRtree
from shapely.geometry import Point
from shapely.ops import unary_union, nearest_points
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerber
from rebuild_from_order_files import UF, LAYERS, load_copper

BARRIER = {'U20', 'U21', 'U23', 'U31', 'U32', 'U41', 'U42', 'U43', 'U44', 'PS1', 'PS2', 'C32', 'C51', 'R23', 'R37'}
GROUNDS = {'GND': 'LOGIC', 'GND_H': 'HEAD', 'GND_L': 'LASER', '0V_F': 'FIELD', 'CHASSIS': 'CHASSIS', 'CHASSIS_E': 'CHASSIS_E'}

def domains(xml_path):
    root = ET.parse(xml_path).getroot()
    part_nets = collections.defaultdict(set)
    net_parts = collections.defaultdict(set)
    for n in root.iter('net'):
        for nd in n.findall('node'):
            part_nets[nd.get('ref')].add(n.get('name')); net_parts[n.get('name')].add(nd.get('ref'))
    uf = UF()
    for ref, nets in part_nets.items():
        if ref in BARRIER:
            continue
        nets = sorted(nets)
        for a in nets[1:]:
            uf.union(nets[0], a)
    comp = collections.defaultdict(set)
    for n in net_parts:
        comp[uf.find(n)].add(n)
    dom = {}
    for root_, nets in comp.items():
        g = [GROUNDS[n] for n in nets if n in GROUNDS]
        name = '+'.join(sorted(set(g))) if g else None
        for n in nets:
            dom[n] = name
    # nets of barrier parts only (e.g. an unconnected pin of an isolator) or single-pin nets: take the domain of the part's side later
    return dom, net_parts

def main(zipdir, rebuild_path, xml_path, board_path, out_path, extra=''):
    BARRIER.update(r for r in extra.split(',') if r)
    isl, trees = load_copper(zipdir)
    uf = UF()
    hits, _ = gerber.read_excellon(os.path.join(zipdir, 'scan-controller-PTH.drl'))
    for li in range(4):
        for k in range(len(isl[li])):
            uf.find((li, k))
    for (x, y, d, _, _) in hits:
        disc = Point(x, y).buffer(d / 2 + 0.02)
        t = [(li, int(k)) for li in range(4) for k in trees[li].query(disc, predicate='intersects')]
        for a in t[1:]:
            uf.union(t[0], a)
    reb = json.load(open(rebuild_path))
    root = ET.parse(xml_path).getroot()
    sch_pin = {(nd.get('ref'), nd.get('pin')): n.get('name') for n in root.iter('net') for nd in n.findall('node')}
    dom, net_parts = domains(xml_path)
    # name every copper group
    names = collections.defaultdict(collections.Counter)
    for ref, p in reb['parts'].items():
        for pad in p['pads']:
            if pad['group'] and (ref, pad['num']) in sch_pin and ref not in ('D5', 'D6', 'D9', 'SW2'):   # JLCPCB numbers these pads differently
                li, k = map(int, pad['group'].split(':'))
                names[uf.find((li, k))][sch_pin[(ref, pad['num'])]] += 1
    gname = {g: c.most_common(1)[0][0] for g, c in names.items()}
    multi = {str(g): dict(c) for g, c in names.items() if len(c) > 1}
    # groups without a placed pin: name them from the board file's pads (flagged)
    from_board = {}
    if board_path != '-':
        b = json.load(open(board_path))
        for ref, p in b['parts'].items():
            for pad in p['pads']:
                if 'F.Cu' not in pad['layers'] and 'B.Cu' not in pad['layers']:
                    continue
                li = 0 if 'F.Cu' in pad['layers'] else 3
                pt = Point(pad['x'], -pad['y']).buffer(pad['drill'][0] / 2 + 0.06 if pad['drill'][0] else 0.04)
                for k in trees[li].query(pt, predicate='intersects'):
                    g = uf.find((li, int(k)))
                    if g not in gname:
                        from_board.setdefault(g, set()).add((pad['net'] or f'(no net: {ref} pad {pad["num"]})'))
    unnamed = []
    gdom = {}
    for li in range(4):
        for k in range(len(isl[li])):
            g = uf.find((li, k))
            n = gname.get(g)
            if n is None and g in from_board:
                n = sorted(from_board[g])[0]
            d = dom.get(n) if n else None
            if d is None:
                # single-pin nets and nets of barrier parts only: domain by the part
                unnamed.append((LAYERS[li], k, n, round(isl[li][k].area, 3), [round(v, 2) for v in isl[li][k].bounds]))
            gdom[(li, k)] = (d, n)
    # per-domain copper per layer
    per = collections.defaultdict(list)
    for (li, k), (d, n) in gdom.items():
        if d:
            per[(d, li)].append(isl[li][k])
    uni = {key: unary_union(v) for key, v in per.items()}
    doms = sorted({d for d, _ in uni})
    out = dict(domains=doms, same_layer=[], adjacent_layers=[], unnamed=unnamed, groups_with_two_names=multi,
               named_from_board_file={str(g): sorted(v) for g, v in from_board.items()})
    for a, b_ in itertools.combinations(doms, 2):
        for li in range(4):
            if (a, li) in uni and (b_, li) in uni:
                A, B = uni[(a, li)], uni[(b_, li)]
                dist = A.distance(B)
                p, q = nearest_points(A, B)
                out['same_layer'].append(dict(a=a, b=b_, layer=LAYERS[li], gap=round(dist, 3), at=[round(p.x, 2), round(-p.y, 2)]))
        for la, lb in ((0, 1), (1, 2), (2, 3), (1, 0), (2, 1), (3, 2)):
            if (a, la) in uni and (b_, lb) in uni:
                A, B = uni[(a, la)], uni[(b_, lb)]
                dist = A.distance(B)
                p, q = nearest_points(A, B)
                ov = A.intersection(B).area
                out['adjacent_layers'].append(dict(a=a, la=LAYERS[la], b=b_, lb=LAYERS[lb], plan_gap=round(dist, 3), overlap_mm2=round(ov, 3), at=[round(p.x, 2), round(-p.y, 2)]))
    # every place where copper of two domains is closer than 3.5 mm on one layer (not only the smallest per pair)
    LIMIT = 3.5
    spots = {}
    for li in range(4):
        items = [(k, gdom[(li, k)]) for k in range(len(isl[li])) if gdom[(li, k)][0]]
        geoms = [isl[li][k] for k, _ in items]
        tree = STRtree(geoms)
        for i, (k, (d, n)) in enumerate(items):
            for j in tree.query(geoms[i].buffer(LIMIT), predicate='intersects'):
                j = int(j)
                d2, n2 = items[j][1]
                if j <= i or d2 == d:
                    continue
                dist = geoms[i].distance(geoms[j])
                if dist >= LIMIT - 1e-6:
                    continue
                pa, pb = nearest_points(geoms[i], geoms[j])
                key = (tuple(sorted((d, d2))), LAYERS[li], round(pa.x / 4), round(pa.y / 4))
                row = dict(a=d, net_a=n, b=d2, net_b=n2, layer=LAYERS[li], gap=round(dist, 3), at=[round(pa.x, 2), round(-pa.y, 2)], to=[round(pb.x, 2), round(-pb.y, 2)])
                if key not in spots or dist < spots[key]['gap']:
                    spots[key] = row
    out['under_3p5'] = sorted(spots.values(), key=lambda r: (r['gap'], r['layer']))
    json.dump(out, open(out_path, 'w'), indent=1)
    print('domains:', doms)
    print('copper groups with two schematic names (shorts if any):', multi)
    print('islands with no domain (single-pin nets, unconnected pads, floating copper):', len(unnamed))
    for u in unnamed: print('   ', u)
    print('\nsmallest gap between two domains on one layer (mm):')
    best = {}
    for r in out['same_layer']:
        key = (r['a'], r['b'])
        if key not in best or r['gap'] < best[key]['gap']:
            best[key] = r
    for key, r in sorted(best.items(), key=lambda kv: kv[1]['gap']):
        allL = {x['layer']: x['gap'] for x in out['same_layer'] if (x['a'], x['b']) == key}
        print(f"   {key[0]:10s} {key[1]:10s} {r['gap']:7.3f} on {r['layer']:10s} at KiCad ({r['at'][0]}, {r['at'][1]})   all layers: {allL}")
    print('\nsmallest plan-view gap between two domains on ADJACENT layers (mm; 0 with overlap means copper of two domains lies one above the other):')
    best = {}
    for r in out['adjacent_layers']:
        key = tuple(sorted((r['a'], r['b'])))
        if key not in best or r['plan_gap'] < best[key]['plan_gap'] or (r['plan_gap'] == best[key]['plan_gap'] and r['overlap_mm2'] > best[key]['overlap_mm2']):
            best[key] = r
    for key, r in sorted(best.items(), key=lambda kv: kv[1]['plan_gap']):
        print(f"   {key[0]:10s} {key[1]:10s} {r['plan_gap']:7.3f}  overlap {r['overlap_mm2']:8.3f} mm2  ({r['a']} on {r['la']} against {r['b']} on {r['lb']}) at KiCad ({r['at'][0]}, {r['at'][1]})")
    print('\nevery place under 3.5 mm between two domains on one layer (smallest per 4 mm cell):')
    seen = set()
    for r in out['under_3p5']:
        key = (r['a'], r['b'], r['at'][0] // 4, r['at'][1] // 4)
        tag = '' if key not in seen else '  (same place, another layer)'
        seen.add(key)
        print(f"   {r['gap']:6.3f} mm  {r['a']} {r['net_a']} against {r['b']} {r['net_b']} on {r['layer']} at KiCad ({r['at'][0]}, {r['at'][1]}){tag}")

if __name__ == '__main__':
    main(*sys.argv[1:7])
