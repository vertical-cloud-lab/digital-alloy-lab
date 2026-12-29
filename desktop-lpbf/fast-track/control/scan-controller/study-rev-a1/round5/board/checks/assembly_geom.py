#!/usr/bin/env python3
"""Round 5 board review, item 4: assembly checks measured on the order Gerbers, the drill file, the CPL
and JLCPCB's library footprints.  The KiCad board file is not read.

a. paste: every surface-mount pad of a placed part has a paste opening; paste with no placed pad under it
b. solder mask: the web between neighboring openings; openings that expose copper of a second net
c. vias: every via hole against the mask openings on both sides (tented or exposed, in a pad or not)
d. through-hole pads: how each one is tied to the copper around it on each layer (solid, spokes, none)
e. holes: hole-to-hole webs, holes and copper against the board edge
usage: assembly_geom.py <zipdir> <rebuild.json> <jlc_fp.json> <out.json>
"""
import collections, json, math, os, sys
from shapely import STRtree, affinity
from shapely.geometry import Point, box
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerber
from rebuild_from_order_files import UF, LAYERS, load_copper

def flashes(path):
    g = gerber.Gerber(path)
    return [geom for dk, kind, geom, code, pos in g.objs if dk]

def main(zipdir, rebuild_path, fp_path, out_path):
    Z = lambda n: os.path.join(zipdir, 'scan-controller-' + n)
    isl, trees = load_copper(zipdir)
    hits, _ = gerber.read_excellon(Z('PTH.drl'))
    uf = UF()
    for li in range(4):
        for k in range(len(isl[li])):
            uf.find((li, k))
    for (x, y, d, _, _) in hits:
        disc = Point(x, y).buffer(d / 2 + 0.02)
        t = [(li, int(k)) for li in range(4) for k in trees[li].query(disc, predicate='intersects')]
        for a in t[1:]:
            uf.union(t[0], a)
    reb = json.load(open(rebuild_path))
    fps = json.load(open(fp_path))
    out = {}

    # placed pads as rectangles in the Gerber frame
    placed = []
    for ref, p in reb['parts'].items():
        fp = fps[p['lcsc']]
        for jp, rp in zip(fp['pads'], p['pads']):
            rect = affinity.rotate(box(-jp['w'] / 2, -jp['h'] / 2, jp['w'] / 2, jp['h'] / 2), -(jp.get('rot') or 0), origin=(0, 0))
            rect = affinity.translate(affinity.rotate(rect, p['rot'], origin=(0, 0)), rp['x'], rp['y'])
            placed.append(dict(ref=ref, num=jp['num'], hole=jp['hole'], geom=rect, group=rp['group']))

    # ---- a. paste
    paste = flashes(Z('F_Paste.gtp'))
    ptree = STRtree(paste)
    used = set()
    no_paste, low_paste = [], []
    for pd in placed:
        if pd['hole'] > 0:
            continue
        ks = [int(k) for k in ptree.query(pd['geom'], predicate='intersects')]
        used.update(ks)
        a = sum(paste[k].intersection(pd['geom']).area for k in ks)
        if not ks:
            no_paste.append((pd['ref'], pd['num']))
        elif a / pd['geom'].area < 0.5:
            low_paste.append((pd['ref'], pd['num'], round(a / pd['geom'].area, 2)))
    orphan = [(round(paste[k].centroid.x, 2), round(-paste[k].centroid.y, 2), round(paste[k].area, 2)) for k in range(len(paste)) if k not in used]
    tht_with_paste = [(pd['ref'], pd['num']) for pd in placed if pd['hole'] > 0 and len(ptree.query(pd['geom'], predicate='intersects'))]
    out['paste'] = dict(openings=len(paste), smd_pads_placed=sum(1 for p in placed if p['hole'] == 0), no_paste=no_paste, low_paste=low_paste,
                        paste_without_placed_pad=orphan, tht_with_paste=tht_with_paste, bottom_paste=len(flashes(Z('B_Paste.gbp'))))

    # ---- b. mask
    res_mask = {}
    for side, mname, li in (('top', 'F_Mask.gts', 0), ('bottom', 'B_Mask.gbs', 3)):
        mk = flashes(Z(mname))
        mt = STRtree(mk)
        webs = []
        for i, a in enumerate(mk):
            for j in mt.query(a.buffer(0.25), predicate='intersects'):
                j = int(j)
                if j <= i:
                    continue
                d = a.distance(mk[j])
                if d < 0.2:
                    webs.append((round(d, 3), round(a.centroid.x, 2), round(-a.centroid.y, 2), round(mk[j].centroid.x, 2), round(-mk[j].centroid.y, 2)))
        webs.sort()
        hist = collections.Counter()
        for w in webs:
            hist['overlap or touching' if w[0] <= 0.001 else '<0.08' if w[0] < 0.08 else '0.08 to 0.10' if w[0] < 0.10 else '0.10 to 0.15' if w[0] < 0.15 else '0.15 to 0.20'] += 1
        # openings exposing copper of more than one net
        multi = []
        for a in mk:
            grp = collections.defaultdict(float)
            for k in trees[li].query(a, predicate='intersects'):
                ar = isl[li][int(k)].intersection(a).area
                if ar > 1e-4:
                    grp[uf.find((li, int(k)))] += ar
            if len(grp) > 1:
                multi.append((round(a.centroid.x, 2), round(-a.centroid.y, 2), sorted(round(v, 4) for v in grp.values())))
        res_mask[side] = dict(openings=len(mk), webs_under_0p2=dict(hist), smallest=webs[:12], openings_exposing_two_nets=multi)
    out['mask'] = res_mask

    # ---- c. vias
    top = unary_union(flashes(Z('F_Mask.gts')))
    bot = unary_union(flashes(Z('B_Mask.gbs')))
    vias = [(x, y, d) for x, y, d, _, _ in hits if d <= 0.45]
    vt = collections.Counter()
    exposed = []
    for x, y, d in vias:
        hole = Point(x, y).buffer(d / 2)
        t, b_ = hole.intersects(top), hole.intersects(bot)
        dt, db = hole.distance(top), hole.distance(bot)
        key = ('exposed on top' if t else 'tented on top') + ', ' + ('exposed on bottom' if b_ else 'tented on bottom')
        vt[key] += 1
        if t or b_:
            exposed.append((round(x, 2), round(-y, 2), d, 'top' if t else '', 'bottom' if b_ else ''))
    near = collections.Counter()
    for x, y, d in vias:
        hole = Point(x, y).buffer(d / 2)
        dt = hole.distance(top)
        near['in opening' if dt == 0 else '<0.10' if dt < 0.10 else '0.10 to 0.20' if dt < 0.20 else '0.20 to 0.35' if dt < 0.35 else '>=0.35'] += 1
    out['vias'] = dict(count=len(vias), tenting=dict(vt), exposed=exposed, hole_edge_to_nearest_top_mask_opening=dict(near))

    # ---- d. through-hole pads
    tht = []
    for x, y, d, _, _ in hits:
        if d < 0.9:
            continue
        row = dict(x=round(x, 2), y=round(-y, 2), d=d, layers={})
        for li in range(4):
            ks = [int(k) for k in trees[li].query(Point(x, y).buffer(d / 2 + 0.02), predicate='intersects')]
            if not ks:
                row['layers'][LAYERS[li]] = 'no copper'
                continue
            poly = isl[li][ks[0]]
            # pad extent: largest disc around the hole fully inside the island, up to 2.2 mm
            r_pad = d / 2 + 0.1
            ring_cov = []
            for r in (d / 2 + 0.9, d / 2 + 1.3, d / 2 + 1.8):
                ring = Point(x, y).buffer(r + 0.1).difference(Point(x, y).buffer(r - 0.1))
                ring_cov.append(round(poly.intersection(ring).area / ring.area, 2))
            row['layers'][LAYERS[li]] = dict(island_area=round(poly.area, 1), ring_cover=ring_cov)
        tht.append(row)
    out['tht'] = tht

    # ---- e. holes and edge
    edge_g = gerber.Gerber(Z('Edge_Cuts.gm1'))
    outline = unary_union([g for dk, kind, g, code, pos in edge_g.objs])
    pts = [(x, y, d) for x, y, d, _, _ in hits]
    webs = []
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            dd = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]) - (pts[i][2] + pts[j][2]) / 2
            if dd < 0.5:
                webs.append((round(dd, 3), pts[i], pts[j]))
    webs.sort()
    hole_edge = sorted((round(Point(x, y).distance(outline) - d / 2, 3), round(x, 2), round(-y, 2), d) for x, y, d in pts)[:8]
    cu_edge = []
    for li in range(4):
        cu = unary_union(isl[li])
        cu_edge.append((LAYERS[li], round(cu.distance(outline), 3)))
    out['holes'] = dict(webs_under_0p5=[(w[0], [round(w[1][0], 2), round(-w[1][1], 2), w[1][2]], [round(w[2][0], 2), round(-w[2][1], 2), w[2][2]]) for w in webs[:15]],
                        hole_to_edge_smallest=hole_edge, copper_to_outline_centerline=cu_edge)
    json.dump(out, open(out_path, 'w'), indent=1)
    print('PASTE:', {k: (v if not isinstance(v, list) or len(v) < 30 else f'{len(v)} items') for k, v in out['paste'].items()})
    for side in ('top', 'bottom'):
        m = out['mask'][side]
        print(f'\nMASK {side}: openings {m["openings"]}; webs under 0.2 mm: {m["webs_under_0p2"]}')
        print('   smallest webs (mm, opening A x,y, opening B x,y in KiCad coordinates):')
        for w in m['smallest']:
            print('     ', w)
        print(f'   openings that expose copper of two nets: {len(m["openings_exposing_two_nets"])}')
        for w in m['openings_exposing_two_nets'][:20]:
            print('     ', w)
    print('\nVIAS:', out['vias']['count'], out['vias']['tenting'], '\n   exposed:', out['vias']['exposed'], '\n   hole edge to nearest top mask opening:', out['vias']['hole_edge_to_nearest_top_mask_opening'])
    print('\nTHT pads (copper share of rings at 0.9 / 1.3 / 1.8 mm beyond the hole wall; 1.0 = solid copper all round):')
    for r in tht:
        print(f"   ({r['x']:7.2f},{r['y']:6.2f}) d{r['d']:.1f}  " + '  '.join(f"{k.split('_')[0]}:{v if isinstance(v, str) else v['ring_cover']}" for k, v in r['layers'].items()))
    print('\nHOLES:', json.dumps(out['holes'], indent=1))

if __name__ == '__main__':
    main(*sys.argv[1:5])
