"""Find the features behind each JLCDFM result (issue 551, 2026-12-25). All distances measured from the Gerbers.

Usage: python -I checks.py <work_dir> <out_dir>
Needs <work_dir>/layers.pkl (parse_layers.py) and model.pkl (build_model.py). Writes <out_dir>/checks.json.

Items: vias in SMD pads; via to pad; mask opening to trace; through-hole to SMD; silkscreen to pads and holes.
"""
import json
import pickle
import re
import sys
from collections import Counter
from pathlib import Path

from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

R = lambda v, n=4: None if v is None else round(float(v), n)  # noqa: E731


def main():
    work, out = Path(sys.argv[1]), Path(sys.argv[2])
    L = pickle.load(open(work / 'layers.pkl', 'rb'))
    M = pickle.load(open(work / 'model.pkl', 'rb'))
    pads, V = M['pads'], M['vias']
    maskfl = L['layers']['F_Mask']['flashes']
    pastefl = L['layers']['F_Paste']['flashes']
    res = {}

    # ---- 1. vias in SMD pads -------------------------------------------------------------------------------
    ptree = STRtree([p['geo'] for p in pads])
    vip = []
    for vi, v in enumerate(V):
        hole = Point(v['x'], v['y']).buffer(v['drill'] / 2, quad_segs=24)
        for j in ptree.query(v['ring'], predicate='intersects'):
            p = pads[j]
            c = p['geo'].boundary.distance(Point(v['x'], v['y']))
            inside = p['geo'].contains(Point(v['x'], v['y']))
            vip.append(dict(
                via=vi, x=v['x'], y=v['y'], drill=v['drill'], ring_d=R(v['ring_d']), via_net=v['net'],
                ref=p['ref'], pad=p['num'], pad_attr=p['attr'], pad_net=p['net'], same_net=p['net'] == v['net'],
                hole_frac_in_pad=R(hole.intersection(p['geo']).area / hole.area, 3),
                ring_frac_in_pad=R(v['ring'].intersection(p['geo']).area / v['ring'].area, 3),
                ring_margin=R((c if inside else -c) - v['ring_d'] / 2),
                hole_edge_to_pad=R(hole.distance(p['geo'])),
                hole_under_paste_frac=R(sum(pastefl[k][3].intersection(hole).area for k in p['paste']) / hole.area, 3),
                hole_in_mask_opening=any(maskfl[k][3].intersects(hole) for k in p['mask'])))
    in_pad = [r for r in vip if r['hole_frac_in_pad'] > 0]
    ring_only = [r for r in vip if r['hole_frac_in_pad'] == 0]
    defs = {
        'via hole touches an SMD pad (Dec 23 definition)': in_pad,
        'via center inside the pad': [r for r in in_pad if r['ring_margin'] > -r['ring_d'] / 2],
        'via hole entirely inside the pad': [r for r in in_pad if r['hole_frac_in_pad'] >= 0.999],
        'via ring (0.6/0.8 mm) entirely inside the pad': [r for r in in_pad if r['ring_margin'] >= -1e-6],
        'via ring inside the pad with >= 0.01 mm to spare': [r for r in in_pad if r['ring_margin'] >= 0.01],
        'via hole under a paste opening': [r for r in in_pad if r['hole_under_paste_frac'] > 0],
        'via hole entirely under a paste opening': [r for r in in_pad if r['hole_under_paste_frac'] >= 0.999],
        'via ring touches a pad but the hole does not': ring_only,
    }
    res['via_in_pad'] = dict(
        vias_total=len(V), pairs=len(vip), all_same_net=all(r['same_net'] for r in vip),
        counts={k: dict(vias=len({r['via'] for r in v}), pads=len({(r['ref'], r['pad']) for r in v}))
                for k, v in defs.items()},
        by_part_class=dict(Counter(re.match(r'[A-Z]+', r['ref']).group(0) for r in in_pad)),
        jlcdfm_count=203, reproduced=False,
        rows=vip)

    # ---- 2. via to pad (pads that do not hold the via) ----------------------------------------------------
    v2p = []
    for vi, v in enumerate(V):
        hole = Point(v['x'], v['y']).buffer(v['drill'] / 2, quad_segs=24)
        for j in ptree.query(v['ring'].buffer(0.3), predicate='intersects'):
            p = pads[j]
            if p['geo'].intersects(hole):
                continue
            v2p.append(dict(via=vi, x=v['x'], y=v['y'], via_net=v['net'], ref=p['ref'], pad=p['num'], pad_net=p['net'],
                            same_net=p['net'] == v['net'], ring_to_pad=R(v['ring'].distance(p['geo'])),
                            hole_edge_to_pad=R(hole.distance(p['geo']))))
    v2p.sort(key=lambda r: (r['ring_to_pad'], r['hole_edge_to_pad']))
    diff = [r for r in v2p if not r['same_net']]
    res['via_to_pad'] = dict(
        jlcdfm=[0.0, 0.03],
        ring_touching_pad=[r for r in v2p if r['ring_to_pad'] <= 0.002],
        partial_hole_in_pad=[dict(via=r['via'], x=r['x'], y=r['y'], ref=r['ref'], pad=r['pad'], net=r['pad_net'],
                                  hole_frac_in_pad=r['hole_frac_in_pad']) for r in in_pad if r['hole_frac_in_pad'] < 0.999],
        closest_different_net=diff[:6],
        different_net_within_0p15=[r for r in diff if r['ring_to_pad'] < 0.15])

    # ---- 3. mask opening to trace -------------------------------------------------------------------------
    owner = {}
    for p in pads:
        for k in p['mask']:
            owner.setdefault(k, []).append(p)
    T = M['tracks']
    ttree = STRtree([t['geo'] for t in T])
    cu_isl = list(L['layers']['F_Cu']['union'].geoms)
    itree = STRtree(cu_isl)
    m2t = []
    for k, m in enumerate(maskfl):
        own = owner.get(k, [])
        for j in ttree.query(m[3].buffer(0.2), predicate='intersects'):
            t = T[j]
            if any(t['geo'].intersects(p['geo']) and t['net'] == p['net'] for p in own):
                continue  # the pad's own track, entering the opening
            same_island = bool(set(itree.query(t['geo'].buffer(-1e-4), predicate='intersects').tolist()) &
                               set(itree.query(own[0]['geo'].buffer(-1e-4), predicate='intersects').tolist())) if own else None
            m2t.append(dict(pad=[(p['ref'], p['num'], p['net']) for p in own], track_net=t['net'], track_w=R(t['width'], 3),
                            track=[[R(c, 3) for c in pt] for pt in t['pts']], dist=R(m[3].distance(t['geo'])),
                            exposed_mm2=R(m[3].intersection(t['geo']).area, 5),
                            same_net=any(t['net'] == p['net'] for p in own), same_top_island=same_island))
    m2t.sort(key=lambda r: r['dist'])
    res['mask_to_trace'] = dict(
        jlcdfm=0.03, mask_expansion_mm=0.0,
        within_0p05=[r for r in m2t if r['dist'] < 0.05],
        closest_different_net=[r for r in m2t if not r['same_net']][:5],
        any_track_exposed=[r for r in m2t if r['exposed_mm2'] > 0])

    # ---- 4. through-hole to SMD ---------------------------------------------------------------------------
    smd = [p for p in pads if p['attr'] == 'smd']
    th = [p for p in pads if p['attr'] == 'pth']
    stree = STRtree([p['geo'] for p in smd])
    pairs = []
    for p in th:
        hole = Point(p['x'], p['y']).buffer(p['drill'][0] / 2, quad_segs=24)
        for j in stree.query(p['geo'].buffer(3.1), predicate='intersects'):
            s = smd[j]
            pairs.append(dict(th=p['ref'], th_pad=p['num'], th_net=p['net'], th_drill=R(p['drill'][0], 2),
                              smd=s['ref'], smd_pad=s['num'], smd_net=s['net'], same_net=p['net'] == s['net'],
                              pad_to_pad=R(p['geo'].distance(s['geo'])), hole_to_pad=R(hole.distance(s['geo'])),
                              th_xy=[R(p['x'], 3), R(p['y'], 3)], smd_xy=[R(s['x'], 3), R(s['y'], 3)]))
    pairs.sort(key=lambda r: r['pad_to_pad'])
    comp = [r for r in pairs if not r['th'].startswith('MH')]
    res['th_to_smd'] = dict(
        jlcdfm=dict(shown=19, closest=1.43),
        reproduced='pad edge to pad edge < 2.0 mm, mounting holes left out: 19 pairs, closest 1.425 mm',
        component_pairs_below_2mm=[r for r in comp if r['pad_to_pad'] < 2.0],
        counts_below={str(t): len([r for r in comp if r['pad_to_pad'] < t]) for t in (1.5, 2.0, 2.54, 3.0)},
        mounting_hole_pairs_below_2mm=[r for r in pairs if r['th'].startswith('MH') and r['pad_to_pad'] < 2.0])

    # ---- 5. silkscreen to pads and holes ------------------------------------------------------------------
    S = L['layers']['F_Silkscreen']
    mask_u = L['layers']['F_Mask']['union']
    via_holes = unary_union([Point(x, y).buffer(d / 2, quad_segs=24) for x, y, d, fn in L['pth'] if 'Via' in (fn or '')])
    comp_holes = unary_union([Point(x, y).buffer(d / 2, quad_segs=24) for x, y, d, fn in L['pth'] if 'Via' not in (fn or '')])
    items = []
    for s in M['silk_kicad']:
        polys = [Polygon(r[0], r[1:]) for r in s['poly'] if len(r[0]) >= 3]
        if not polys:
            continue
        g = unary_union(polys)
        printed = g.intersection(S['union'])
        clipped = g.intersection(S['clip']).area
        items.append(dict(ref=s['ref'], kind=s['kind'], text=s.get('text'), bounds=[R(b, 3) for b in g.bounds],
                          area=R(g.area), clipped_frac=R(clipped / g.area, 3) if g.area else 0.0,
                          printed_to_mask_opening=R(printed.distance(mask_u)) if not printed.is_empty else None,
                          to_via_hole=R(g.distance(via_holes)), over_via_hole_mm2=R(g.intersection(via_holes).area, 5),
                          to_component_hole=R(g.distance(comp_holes))))
    mark_kinds = ('Polygon', 'Circle', 'Arc')
    res['silk'] = dict(
        legend_area_mm2=R(S['raw'].area, 2), clipped_by_kicad_mm2=R(S['raw'].intersection(S['clip']).area, 3),
        clip_equals_mask_openings=S['clip'].symmetric_difference(mask_u).area < 1e-6,
        items=len(items),
        touching_mask_opening=len([i for i in items if i['printed_to_mask_opening'] is not None and i['printed_to_mask_opening'] <= 1e-4]),
        within={str(t): len([i for i in items if i['printed_to_mask_opening'] is not None and i['printed_to_mask_opening'] < t])
                for t in (0.05, 0.1, 0.15, 0.2)},
        clipped_items=[i for i in items if i['clipped_frac'] > 0],
        clipped_by_kind=dict(Counter(i['kind'] for i in items if i['clipped_frac'] > 0)),
        marks_within_0p15=[i for i in items if i['kind'] in mark_kinds and i['printed_to_mask_opening'] is not None
                           and i['printed_to_mask_opening'] < 0.15],
        marks_clipped=[i for i in items if i['kind'] in mark_kinds and i['clipped_frac'] > 0],
        over_via_holes=[i for i in items if i['over_via_hole_mm2'] > 0],
        over_component_holes=[i for i in items if i['to_component_hole'] <= 1e-4])
    json.dump(res, open(out / 'checks.json', 'w'), indent=1)
    print(json.dumps(res['via_in_pad']['counts'], indent=1))
    print('via to pad: ring touching', len(res['via_to_pad']['ring_touching_pad']), '| partial hole',
          len(res['via_to_pad']['partial_hole_in_pad']), '| diff-net < 0.15:', len(res['via_to_pad']['different_net_within_0p15']))
    print('mask to trace < 0.05:', len(res['mask_to_trace']['within_0p05']), '| exposed', len(res['mask_to_trace']['any_track_exposed']),
          '| closest diff net', res['mask_to_trace']['closest_different_net'][0]['dist'])
    print('TH to SMD:', res['th_to_smd']['counts_below'])
    print('silk: touching', res['silk']['touching_mask_opening'], res['silk']['within'], 'clipped', res['silk']['clipped_by_kind'],
          'marks clipped', len(res['silk']['marks_clipped']), 'over vias', len(res['silk']['over_via_holes']),
          'over comp holes', len(res['silk']['over_component_holes']))


if __name__ == '__main__':
    main()
