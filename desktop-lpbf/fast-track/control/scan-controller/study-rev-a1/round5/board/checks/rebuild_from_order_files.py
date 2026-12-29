#!/usr/bin/env python3
"""Round 5 board review, item 2: rebuild the board from the three order files alone.

Inputs: the unzipped Gerber/drill zip, the BOM, the placement file (CPL), JLCPCB's own library
footprints for the BOM's LCSC numbers (fetch_jlc_footprints.py), and a fresh schematic netlist.
The KiCad board file is NOT read here.

1. Copper islands on the four copper layers, joined through the plated holes -> electrical nets.
2. Every BOM part placed as the assembler will place it: JLCPCB's library footprint at the
   CPL row's position and rotation (counterclockwise, about the footprint's origin).
3. Each JLCPCB pad -> the copper island under it -> a net.  Compared with the schematic net
   on the pin of the same number: opens, shorts, pads that miss copper, pins that are missing.

usage: rebuild_from_order_files.py <zipdir> <bom.csv> <cpl.csv> <jlc_fp.json> <sch.xml> <out.json>
"""
import collections
import csv
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

from shapely import STRtree, affinity
from shapely.geometry import Point, box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerber  # noqa: E402

LAYERS = ['F_Cu.gtl', 'In1_Cu.g1', 'In2_Cu.g2', 'B_Cu.gbl']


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
            self.p[ra] = rb


def load_copper(zipdir):
    isl, trees = [], []
    for name in LAYERS:
        g = gerber.Gerber(os.path.join(zipdir, 'scan-controller-' + name))
        cu = g.copper()
        polys = list(cu.geoms) if hasattr(cu, 'geoms') else [cu]
        isl.append(polys)
        trees.append(STRtree(polys))
    return isl, trees


def main(zipdir, bom_path, cpl_path, fp_path, xml_path, out_path):
    isl, trees = load_copper(zipdir)
    uf = UF()
    for li in range(4):
        for k in range(len(isl[li])):
            uf.find((li, k))
    hits, _ = gerber.read_excellon(os.path.join(zipdir, 'scan-controller-PTH.drl'))
    nhits, _ = gerber.read_excellon(os.path.join(zipdir, 'scan-controller-NPTH.drl'))
    hole_islands = []
    for (x, y, d, x2, y2) in hits:
        disc = Point(x, y).buffer(d / 2 + 0.02)
        touched = []
        for li in range(4):
            for k in trees[li].query(disc, predicate='intersects'):
                touched.append((li, int(k)))
        for t in touched[1:]:
            uf.union(touched[0], t)
        hole_islands.append((x, y, d, touched))

    # ---- parts from the BOM and the CPL
    bom = {}
    for row in csv.DictReader(open(bom_path)):
        for ref in row['Designator'].split(','):
            bom[ref.strip()] = dict(lcsc=row['LCSC Part #'], comment=row['Comment'], footprint=row['Footprint'])
    cpl = {}
    for row in csv.DictReader(open(cpl_path)):
        cpl[row['Designator']] = dict(x=float(row['Mid X'].replace('mm', '')), y=float(row['Mid Y'].replace('mm', '')),
                                      layer=row['Layer'], rot=float(row['Rotation']))
    fps = json.load(open(fp_path))

    # ---- schematic
    root = ET.parse(xml_path).getroot()
    sch_pin = {}
    sch_parts = {}
    for c in root.iter('comp'):
        fields = {f.get('name'): (f.text or '') for f in c.iter('field')}
        props = {p.get('name'): p.get('value') for p in c.findall('property')}
        sch_parts[c.get('ref')] = dict(value=c.findtext('value') or '', lcsc=fields.get('LCSC', ''), dnp='dnp' in props, props=props)
    for n in root.iter('net'):
        for nd in n.findall('node'):
            sch_pin[(nd.get('ref'), nd.get('pin'))] = n.get('name')

    res = dict(parts={}, problems=[], counts={})
    group_names = collections.defaultdict(set)     # copper group -> schematic net names
    name_groups = collections.defaultdict(set)     # schematic net name -> copper groups
    pin_group = {}
    off_copper, placed_pads = [], 0
    for ref, row in sorted(cpl.items()):
        b = bom.get(ref)
        if not b:
            res['problems'].append(f'{ref}: in the CPL but not in the BOM')
            continue
        fp = fps.get(b['lcsc'])
        if not fp or not fp.get('pads'):
            res['problems'].append(f'{ref}: no JLCPCB footprint for {b["lcsc"]}')
            continue
        th = math.radians(row['rot'])
        pads_out = []
        for p in fp['pads']:
            # EasyEDA canvas: +y down.  CPL rotation: counterclockwise as seen from the top.
            xr = p['x'] * math.cos(th) + p['y'] * math.sin(th)
            yr = -p['x'] * math.sin(th) + p['y'] * math.cos(th)
            gx, gy = row['x'] + xr, row['y'] - yr
            probe = Point(gx, gy).buffer(p['hole'] / 2 + 0.06) if p['hole'] > 0 else Point(gx, gy).buffer(0.04)
            ks = [int(k) for k in trees[0].query(probe, predicate='intersects')]
            placed_pads += 1
            if not ks:
                off_copper.append((ref, p['num'], round(gx, 3), round(gy, 3)))
                pads_out.append(dict(num=p['num'], x=round(gx, 4), y=round(gy, 4), group=None))
                continue
            if len(ks) > 1:
                res['problems'].append(f'{ref} pad {p["num"]}: JLCPCB pad center touches {len(ks)} copper islands')
            grp = uf.find((0, ks[0]))
            # coverage: share of the JLCPCB pad's rectangle that is over this island
            rect = affinity.rotate(box(-p['w'] / 2, -p['h'] / 2, p['w'] / 2, p['h'] / 2), -(p.get('rot') or 0), origin=(0, 0))
            rect = affinity.rotate(rect, row['rot'], origin=(0, 0))        # shapely: +y up, CCW positive
            rect = affinity.translate(affinity.scale(rect, 1, 1), gx, gy)
            cov = rect.intersection(isl[0][ks[0]]).area / rect.area if rect.area else 0
            pads_out.append(dict(num=p['num'], x=round(gx, 4), y=round(gy, 4), group='%d:%d' % grp, island=ks[0], cover=round(cov, 3), hole=p['hole']))
            pin_group[(ref, p['num'])] = grp
            name = sch_pin.get((ref, p['num']))
            if name is None:
                res['problems'].append(f'{ref} pad {p["num"]}: JLCPCB footprint has this pad, the schematic symbol has no pin of that number')
            else:
                group_names[grp].add(name)
                name_groups[name].add(grp)
        res['parts'][ref] = dict(lcsc=b['lcsc'], x=row['x'], y=row['y'], rot=row['rot'], pads=pads_out)

    # schematic pins of placed parts that no JLCPCB pad carries
    missing = []
    for (ref, num), name in sch_pin.items():
        if ref in cpl and (ref, num) not in pin_group:
            missing.append((ref, num, name))
    shorts = {('%d:%d' % g): sorted(n) for g, n in group_names.items() if len(n) > 1}
    opens = {n: sorted('%d:%d' % g for g in gs) for n, gs in name_groups.items() if len(gs) > 1}

    # ---- parts lists
    sch_fitted = {r for r, v in sch_parts.items() if not v['dnp'] and v['lcsc']}
    res['partlist'] = dict(
        bom_refs=len(bom), cpl_refs=len(cpl), sch_refs=len(sch_parts), sch_with_lcsc_not_dnp=len(sch_fitted),
        in_bom_not_cpl=sorted(set(bom) - set(cpl)), in_cpl_not_bom=sorted(set(cpl) - set(bom)),
        in_bom_not_sch=sorted(set(bom) - set(sch_parts)), sch_fitted_not_in_bom=sorted(sch_fitted - set(bom)),
        bom_but_sch_dnp=sorted(r for r in bom if r in sch_parts and sch_parts[r]['dnp']),
        lcsc_differs=sorted((r, bom[r]['lcsc'], sch_parts[r]['lcsc']) for r in bom if r in sch_parts and bom[r]['lcsc'] != sch_parts[r]['lcsc']),
        value_differs=sorted((r, bom[r]['comment'], sch_parts[r]['value']) for r in bom if r in sch_parts and bom[r]['comment'] != sch_parts[r]['value']),
        sch_not_in_bom=sorted((r, v['value'], 'DNP' if v['dnp'] else '', v['lcsc']) for r, v in sch_parts.items() if r not in bom))
    res['counts'] = dict(islands=[len(x) for x in isl], pth_hits=len(hits), npth_hits=len(nhits), placed_parts=len(res['parts']),
                         placed_pads=placed_pads, pads_off_copper=len(off_copper), copper_groups=len({uf.find(k) for k in uf.p}),
                         groups_with_pins=len(group_names), sch_nets_seen=len(name_groups), shorts=len(shorts), opens=len(opens),
                         sch_pins_without_jlc_pad=len(missing))
    res['off_copper'] = off_copper
    res['shorts'] = shorts
    res['opens'] = opens
    res['sch_pins_without_jlc_pad'] = missing
    res['holes_touching_nothing'] = [(x, y, d) for x, y, d, t in hole_islands if not t]
    json.dump(res, open(out_path, 'w'), indent=1)
    print(json.dumps(res['counts'], indent=1))
    print('partlist:', json.dumps({k: v for k, v in res['partlist'].items() if not isinstance(v, list) or len(v) < 40}, indent=1))
    for k in ('off_copper', 'shorts', 'opens', 'sch_pins_without_jlc_pad', 'problems', 'holes_touching_nothing'):
        v = res[k]
        print(f'\n{k}: {len(v)}')
        items = list(v.items()) if isinstance(v, dict) else v
        for it in items[:60]:
            print('  ', it)


if __name__ == '__main__':
    main(*sys.argv[1:7])
