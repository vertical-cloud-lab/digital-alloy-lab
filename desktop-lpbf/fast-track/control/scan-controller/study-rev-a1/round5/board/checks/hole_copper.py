#!/usr/bin/env python3
"""Round 5 board review: smallest distances on the order Gerbers that JLCPCB's capability page gives limits for.

a. plated hole wall to copper of another net, per layer (JLCPCB: via hole to track 0.2 mm, PTH to track 0.28 mm)
b. copper to copper of different nets, per layer (JLCPCB 1 oz multilayer: 0.09 mm; SMD pad to pad 0.15 mm)
c. copper to the board outline (JLCPCB: 0.2 mm routed)
usage: hole_copper.py <zipdir> <out.json>
"""
import json, os, sys
from shapely import STRtree
from shapely.geometry import Point
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerber
from rebuild_from_order_files import UF, LAYERS, load_copper

def main(zipdir, out_path):
    isl, trees = load_copper(zipdir)
    hits, _ = gerber.read_excellon(os.path.join(zipdir, 'scan-controller-PTH.drl'))
    uf = UF()
    for li in range(4):
        for k in range(len(isl[li])):
            uf.find((li, k))
    hole_island = []
    for (x, y, d, _, _) in hits:
        disc = Point(x, y).buffer(d / 2 + 0.02)
        t = [(li, int(k)) for li in range(4) for k in trees[li].query(disc, predicate='intersects')]
        for a in t[1:]:
            uf.union(t[0], a)
        hole_island.append(t)
    out = {'hole_to_other_copper': [], 'copper_gap': {}}
    worst = []
    for (x, y, d, _, _), t in zip(hits, hole_island):
        if not t:
            continue
        g0 = uf.find(t[0])
        wall = Point(x, y).buffer(d / 2)
        for li in range(4):
            for k in trees[li].query(wall.buffer(0.6), predicate='intersects'):
                k = int(k)
                if uf.find((li, k)) == g0:
                    continue
                dist = wall.distance(isl[li][k])
                worst.append((round(dist, 3), LAYERS[li], round(x, 2), round(-y, 2), d))
    worst.sort()
    out['hole_to_other_copper'] = worst[:25]
    print('PLATED HOLE WALL TO COPPER OF ANOTHER NET, smallest (mm, layer, x, y, hole):')
    for w in worst[:12]:
        print('   ', w)
    print('   vias (hole <= 0.45) smallest:', next((w for w in worst if w[4] <= 0.45), None), '; larger holes smallest:', next((w for w in worst if w[4] > 0.45), None))
    for li in range(4):
        best = []
        for i, a in enumerate(isl[li]):
            gi = uf.find((li, i))
            for j in trees[li].query(a.buffer(0.25), predicate='intersects'):
                j = int(j)
                if j <= i or uf.find((li, j)) == gi:
                    continue
                dd = a.distance(isl[li][j])
                if dd < 0.25:
                    best.append(round(dd, 3))
        best.sort()
        out['copper_gap'][LAYERS[li]] = dict(smallest=best[:5], under_0p15=sum(1 for v in best if v < 0.15), under_0p2=sum(1 for v in best if v < 0.2))
        print(f'COPPER TO COPPER, different nets, {LAYERS[li]}: smallest {best[:5]}; pairs under 0.15 mm: {out["copper_gap"][LAYERS[li]]["under_0p15"]}; under 0.2 mm: {out["copper_gap"][LAYERS[li]]["under_0p2"]}')
    edge = unary_union([g for dk, kind, g, code, pos in gerber.Gerber(os.path.join(zipdir, 'scan-controller-Edge_Cuts.gm1')).objs])
    out['copper_to_outline'] = {}
    for li in range(4):
        ds = sorted(round(p.distance(edge), 3) for p in isl[li] if p.distance(edge) < 1.0)
        out['copper_to_outline'][LAYERS[li]] = ds[:5]
        print(f'COPPER TO THE OUTLINE (drawn line, 0.1 mm wide), {LAYERS[li]}: smallest {ds[:5]}')
    json.dump(out, open(out_path, 'w'), indent=1)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
