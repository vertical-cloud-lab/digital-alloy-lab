#!/usr/bin/env python3
"""Clearances and manufacturability measured on the Gerbers and drill file alone (round 6 order-file review,
tasks 1, 3 and 5): outline, copper gaps between different copper nets, track widths, annular rings, hole spacing,
hole to foreign copper, copper to edge, solder mask webs and expansion, via tenting, vias at pads and paste,
silkscreen against mask openings and stroke widths.

    python3 clearances.py --gerbers DIR --out clearances.json

Net membership comes from the copper connectivity itself (orderlib.build_nets); no names are needed.
"""
from __future__ import annotations

import os
import site
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if not site.ENABLE_USER_SITE:
    site.addsitedir(site.getusersitepackages())

import argparse
import json
import math
from collections import Counter, defaultdict

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points, polygonize, unary_union
from shapely.strtree import STRtree

import gerberlib as G
import orderlib as O


def r3(v):
    return round(float(v), 4)


def near_pt(a, b):
    p, q = nearest_points(a, b)
    return [r3((p.x + q.x) / 2), r3((p.y + q.y) / 2)]


def outline_info(gf):
    segs = []
    for o in gf.objs:
        pts = list(o.pts)
        segs.append(LineString(pts))
    ends = Counter()
    for o in gf.objs:
        for p in (o.pts[0], o.pts[-1]):
            ends[(round(p[0], 4), round(p[1], 4))] += 1
    merged = unary_union(segs)
    polys = list(polygonize(merged))
    # endpoints snapped to 0.1 um: a closed contour has every end used exactly twice
    open_ends = [k for k, v in ends.items() if v != 2]
    raw_gap = 0.0
    pts_all = [(o.pts[0], o.pts[-1]) for o in gf.objs]
    flat = [p for pair in pts_all for p in pair]
    for p in flat:
        d = sorted(math.hypot(p[0] - q[0], p[1] - q[1]) for q in flat)
        raw_gap = max(raw_gap, d[1])           # distance to the nearest other end (0 when it coincides exactly)
    info = dict(objects=len(gf.objs), arcs=sum(1 for o in gf.objs if o.kind == "arc"),
                apertures=sorted({gf.apertures[o.ap].params[0] for o in gf.objs}),
                ends_not_shared_by_two=len(open_ends), largest_end_mismatch_um=r3(raw_gap * 1000),
                contours_from_exact_segments=len(polys))
    if not polys:      # close sub-micrometer gaps by snapping
        snapped = [LineString([(round(x, 4), round(y, 4)) for x, y in s.coords]) for s in segs]
        polys = list(polygonize(unary_union(snapped)))
        info["contours_after_0p1um_snap"] = len(polys)
    poly = max(polys, key=lambda p: p.area) if polys else None
    if poly is not None:
        x0, y0, x1, y1 = poly.bounds
        info.update(bbox=[r3(x0), r3(y0), r3(x1), r3(y1)], width=r3(x1 - x0), height=r3(y1 - y0), area_mm2=r3(poly.area),
                    interior_rings=len(poly.interiors), vertices=len(poly.exterior.coords),
                    bbox_area_minus_area=r3((x1 - x0) * (y1 - y0) - poly.area))
        for o in gf.objs:
            if o.kind == "arc":
                (xa, ya), (xb, yb) = o.pts[0], o.pts[-1]
                xm, ym = o.pts[len(o.pts) // 2]
                # circle through three points
                ax, ay, bx, by, cx, cy = xa, ya, xm, ym, xb, yb
                dd = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
                ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / dd
                uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / dd
                info.setdefault("arc_features", []).append(dict(start=[r3(xa), r3(ya)], end=[r3(xb), r3(yb)],
                                                                 center=[r3(ux), r3(uy)], radius=r3(math.hypot(ax - ux, ay - uy)),
                                                                 deepest=[r3(xm), r3(ym)]))
    return info, poly


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gerbers", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--reach", type=float, default=0.35, help="look for neighbors within this distance, mm")
    args = ap.parse_args()
    b = O.load_board(args.gerbers, want=("L1", "L2", "L3", "L4", "all"))
    O.build_nets(b)
    res = {}
    oinfo, outline = outline_info(b.layers["outline"])
    res["outline"] = oinfo
    root = {L: np.array([O.net_of(b, L, i) for i in range(len(b.layers[L].objs))]) for L in O.CU_ORDER}
    hit_root = [b.uf.find(b.n_obj + k) for k in range(len(b.pth))]

    # ---------------- copper to copper, per layer
    res["copper_gap"] = {}
    for L in O.CU_ORDER:
        objs = b.layers[L].objs
        geoms = b.layer_index[L]
        tree = b.trees[L]
        a, c = tree.query(geoms, predicate="dwithin", distance=args.reach)
        m = (a < c) & (root[L][a] != root[L][c])
        a, c = a[m], c[m]
        d = shapely.distance(geoms[a], geoms[c]) if len(a) else np.array([])
        order = np.argsort(d)[:8]
        worst = []
        for k in order.tolist():
            i, j = int(a[k]), int(c[k])
            worst.append(dict(gap=r3(d[k]), at=near_pt(geoms[i], geoms[j]),
                              between=[f"{objs[i].kind}:{objs[i].func}", f"{objs[j].kind}:{objs[j].func}"]))
        hist = Counter()
        for v in d.tolist():
            hist[f"{math.floor(v / 0.025) * 0.025:.3f}"] += 1
        res["copper_gap"][L] = dict(pairs_within_reach=int(len(d)), min=r3(d.min()) if len(d) else None, smallest=worst,
                                    below_0p09=int((d < 0.09).sum()), below_0p127=int((d < 0.127).sum()),
                                    below_0p15=int((d < 0.15 - 1e-9).sum()), below_0p2=int((d < 0.2 - 1e-9).sum()))
    # ---------------- track widths
    res["track_width"] = {}
    for L in O.CU_ORDER:
        gf = b.layers[L]
        w = Counter()
        for o in gf.objs:
            if o.kind in ("draw", "arc"):
                w[gf.apertures[o.ap].params[0]] += 1
        res["track_width"][L] = dict(min=min(w) if w else None, widths={str(k): v for k, v in sorted(w.items())})
    # ---------------- annular rings and holes
    rings = defaultdict(list)
    rings_u = defaultdict(list)
    max_off = [0.0]
    for k, h in enumerate(b.pth):
        c = Point(h.x, h.y)
        for L in O.CU_ORDER:
            objs = b.layers[L].objs
            # the drill file has 1 um resolution, the Gerbers 1 nm: a hit can sit up to 0.7 um off its pad center
            fl = [i for i in b.hit_layers[k][L] if objs[i].kind == "flash" and abs(objs[i].x - h.x) < 1.5e-3 and abs(objs[i].y - h.y) < 1.5e-3]
            if not fl:
                rings[(L, "no pad flash at the hole")].append((None, h.x, h.y, h.d))
                continue
            off = max(math.hypot(objs[i].x - h.x, objs[i].y - h.y) for i in fl)
            max_off[0] = max(max_off[0], off)
            # ring of the pad itself, and of all same-net copper around the hole (pad in a larger pad or a fill)
            ring = max(objs[i].geom.exterior.distance(c) for i in fl) - h.d / 2
            rings[(L, "via" if "Via" in h.func else "component")].append((ring, h.x, h.y, h.d))
            u = unary_union([objs[i].geom for i in b.hit_layers[k][L]])
            ring_u = (u.boundary.distance(c) - h.d / 2) if u.contains(c) else -1.0
            rings_u[(L, "via" if "Via" in h.func else "component")].append((ring_u, h.x, h.y, h.d))
    res["annular_ring"] = {}
    for (L, kind), v in sorted(rings.items()):
        vals = [x for x in v if x[0] is not None]
        if not vals:
            res["annular_ring"][f"{L} {kind}"] = dict(count=len(v))
            continue
        mn = min(vals)
        dist = Counter(f"{x[3]:.2f} hole: ring {x[0]:.3f}" for x in vals)
        res["annular_ring"][f"{L} {kind}"] = dict(count=len(v), min=r3(mn[0]), at=[r3(mn[1]), r3(mn[2])], hole=mn[3],
                                                 by_hole=dict(sorted(dist.items())))
    res["annular_ring_with_surrounding_same_net_copper"] = {
        f"{L} {kind}": dict(min=r3(min(v)[0]), at=[r3(min(v)[1]), r3(min(v)[2])], hole=min(v)[3],
                            below_0p15=sum(1 for x in v if x[0] < 0.15 - 2e-3), below_0p2=sum(1 for x in v if x[0] < 0.2 - 2e-3))
        for (L, kind), v in sorted(rings_u.items())}
    res["largest_hit_to_pad_center_offset_um"] = r3(max_off[0] * 1000)
    # hole to hole
    P = np.array([(h.x, h.y) for h in b.pth])
    D = np.array([h.d for h in b.pth])
    hh = []
    from scipy.spatial import cKDTree
    kd = cKDTree(P)
    for i, j in kd.query_pairs(8.0):
        gap = math.hypot(*(P[i] - P[j])) - (D[i] + D[j]) / 2
        if gap < 1.0:
            hh.append((gap, i, j))
    hh.sort()
    def hdesc(i):
        h = b.pth[i]
        return dict(at=[r3(h.x), r3(h.y)], d=h.d, kind="via" if "Via" in h.func else "component")
    res["hole_to_hole"] = dict(
        min_all=r3(hh[0][0]) if hh else None,
        smallest=[dict(gap=r3(g), a=hdesc(i), b=hdesc(j), same_net=bool(hit_root[i] == hit_root[j])) for g, i, j in hh[:6]],
        min_different_nets=r3(min((g for g, i, j in hh if hit_root[i] != hit_root[j]), default=float("nan"))),
        min_via_to_via=r3(min((g for g, i, j in hh if "Via" in b.pth[i].func and "Via" in b.pth[j].func), default=float("nan"))),
        min_via_to_component=r3(min((g for g, i, j in hh if ("Via" in b.pth[i].func) != ("Via" in b.pth[j].func)), default=float("nan"))),
        min_component_to_component=r3(min((g for g, i, j in hh if "Via" not in b.pth[i].func and "Via" not in b.pth[j].func), default=float("nan"))),
        min_component_to_component_different_nets=r3(min((g for g, i, j in hh if "Via" not in b.pth[i].func and "Via" not in b.pth[j].func and hit_root[i] != hit_root[j]), default=float("nan"))),
        note="pairs further apart than 1.0 mm edge to edge are not listed (NaN = none closer than that)",
        overlapping=[dict(a=hdesc(i), b=hdesc(j)) for g, i, j in hh if g < 0])
    # hole to copper of another net
    res["hole_to_foreign_copper"] = {}
    for L in O.CU_ORDER:
        objs = b.layers[L].objs
        geoms = b.layer_index[L]
        best = []
        for k, h in enumerate(b.pth):
            c = Point(h.x, h.y)
            idx = b.trees[L].query(c, predicate="dwithin", distance=h.d / 2 + 0.6)
            for i in idx.tolist():
                if root[L][i] == hit_root[k]:
                    continue
                best.append((geoms[i].distance(c) - h.d / 2, h.x, h.y, h.d, f"{objs[i].kind}:{objs[i].func}",
                             "via" if "Via" in h.func else "component"))
        best.sort()
        comp = [v for v in best if v[5] == "component"]
        best = [v[:5] for v in best]
        res["hole_to_foreign_copper"][L] = dict(min=r3(best[0][0]) if best else None,
                                                smallest=[dict(gap=r3(g), hole_at=[r3(x), r3(y)], d=d, copper=f) for g, x, y, d, f in best[:5]],
                                                min_component_hole=r3(comp[0][0]) if comp else None,
                                                component_hole_at=[r3(comp[0][1]), r3(comp[0][2])] if comp else None,
                                                component_holes_below_0p3=sum(1 for v in comp if v[0] < 0.3 - 1e-9),
                                                below_0p2=sum(1 for v in best if v[0] < 0.2 - 1e-9),
                                                below_0p25=sum(1 for v in best if v[0] < 0.25 - 1e-9))
    # ---------------- edge
    res["to_edge"] = {}
    edge = outline.exterior
    inner = outline.buffer(-1.5)
    for name, gf in sorted(b.layers.items()):
        if name in ("outline", "drillmap"):
            continue
        objs = [o for o in gf.objs if o.dark and o.geom is not None and not o.geom.is_empty]
        if not objs:
            res["to_edge"][name] = dict(objects=0)
            continue
        geoms = np.array([o.geom for o in objs], dtype=object)
        nearb = ~shapely.contains(inner, geoms)
        outside = [i for i in np.nonzero(nearb)[0].tolist() if not outline.contains(geoms[i])]
        d = shapely.distance(geoms[nearb], edge)
        ent = dict(objects=len(objs), within_1p5mm_of_edge=int(nearb.sum()), min=r3(d.min()) if len(d) else None,
                   crossing_or_outside_outline=len(outside))
        if len(d):
            i = np.nonzero(nearb)[0][int(np.argmin(d))]
            ent["at"] = near_pt(geoms[i], edge)
            ent["object"] = f"{objs[i].kind}:{objs[i].func}"
            ent["below_0p3"] = int((d < 0.3 - 1e-9).sum())
            ent["below_0p2"] = int((d < 0.2 - 1e-9).sum())
        if outside:
            ent["outside_examples"] = [dict(kind=objs[i].kind, at=[r3(objs[i].x), r3(objs[i].y)],
                                            mm2_outside=r3(geoms[i].difference(outline).area)) for i in outside[:6]]
            ent["mm2_outside_total"] = r3(sum(geoms[i].difference(outline).area for i in outside))
        res["to_edge"][name] = ent
    hd = [(edge.distance(Point(h.x, h.y)) - h.d / 2, h.x, h.y, h.d) for h in b.pth]
    hd.sort()
    res["to_edge"]["plated_holes"] = dict(min=r3(hd[0][0]), at=[r3(hd[0][1]), r3(hd[0][2])], d=hd[0][3],
                                          outside=sum(1 for h in b.pth if not outline.contains(Point(h.x, h.y))))
    # ---------------- solder mask
    res["mask"] = {}
    for side, cuL in (("top", "L1"), ("bot", "L4")):
        mk = b.layers.get("mask_" + side)
        if mk is None:
            continue
        mobjs = [o for o in mk.objs if o.dark]
        mgeoms = np.array([o.geom for o in mobjs], dtype=object)
        mtree = STRtree(mgeoms)
        a, c = mtree.query(mgeoms, predicate="dwithin", distance=0.4)
        m = a < c
        a, c = a[m], c[m]
        d = shapely.distance(mgeoms[a], mgeoms[c])
        pos = d > 1e-9
        webs = sorted(zip(d[pos].tolist(), a[pos].tolist(), c[pos].tolist()))
        ent = dict(openings=len(mobjs), overlapping_pairs=int((~pos).sum()),
                   min_web=r3(webs[0][0]) if webs else None,
                   webs_below_0p1=sum(1 for w in webs if w[0] < 0.1 - 1e-9),
                   webs_below_0p08=sum(1 for w in webs if w[0] < 0.08 - 1e-9),
                   webs_below_0p2=sum(1 for w in webs if w[0] < 0.2 - 1e-9),
                   smallest=[dict(web=r3(w), at=near_pt(mgeoms[i], mgeoms[j])) for w, i, j in webs[:6]])
        hist = Counter(f"{w[0]:.3f}" for w in webs if w[0] < 0.2)
        ent["web_histogram_below_0p2"] = dict(sorted(hist.items()))
        # opening against pad
        cu = b.layers[cuL].objs
        pads = [(i, o) for i, o in enumerate(cu) if o.kind == "flash" and o.func.split(",")[0] in O.PAD_FUNCS]
        vias = [(i, o) for i, o in enumerate(cu) if o.kind == "flash" and o.func == "ViaPad"]
        exp = Counter()
        nomask = []
        partial = []
        for i, o in pads:
            idx = mtree.query(o.geom, predicate="intersects").tolist()
            if not idx:
                nomask.append([r3(o.x), r3(o.y)])
                continue
            u = unary_union([mgeoms[k] for k in idx])
            if not u.buffer(1e-6).contains(o.geom):
                partial.append(dict(at=[r3(o.x), r3(o.y)], pad_mm2_under_mask=r3(o.geom.difference(u).area)))
            same = [k for k in idx if abs(mobjs[k].x - o.x) < 1e-4 and abs(mobjs[k].y - o.y) < 1e-4]
            if same:
                mb = mgeoms[same[0]].bounds
                pb = o.geom.bounds
                e = ((mb[2] - mb[0]) - (pb[2] - pb[0])) / 2, ((mb[3] - mb[1]) - (pb[3] - pb[1])) / 2
                exp[f"{e[0]:.3f} x {e[1]:.3f}"] += 1
            else:
                exp["no opening centered on the pad"] += 1
        ent["pads"] = len(pads)
        ent["pads_without_opening"] = nomask
        ent["pads_partly_under_mask"] = partial[:10]
        ent["pads_partly_under_mask_count"] = len(partial)
        ent["expansion_per_side_mm"] = dict(exp)
        # other-net copper showing in an opening
        cgeoms = b.layer_index[cuL]
        ctree = b.trees[cuL]
        exposed = []
        for k, mg in enumerate(mgeoms):
            idx = ctree.query(mg, predicate="intersects").tolist()
            roots = defaultdict(float)
            for i in idx:
                roots[int(root[cuL][i])] += cgeoms[i].intersection(mg).area
            big = [r for r, a_ in roots.items() if a_ > 1e-5]
            if len(big) > 1:
                exposed.append(dict(opening_at=[r3(mobjs[k].x), r3(mobjs[k].y)], nets=len(big),
                                    mm2=sorted((r3(v) for v in roots.values()), reverse=True)[:4]))
        ent["openings_showing_copper_of_two_nets"] = exposed[:10]
        ent["openings_showing_copper_of_two_nets_count"] = len(exposed)
        # holes under an opening
        tent = Counter()
        for h in b.pth:
            covered = len(mtree.query(h.geom, predicate="intersects")) > 0
            tent[("via" if "Via" in h.func else "component") + (" open" if covered else " covered by mask")] += 1
        ent["holes"] = dict(tent)
        res["mask"][side] = ent
    # ---------------- vias at SMD pads and paste
    cu = b.layers["L1"].objs
    smd = [(i, o) for i, o in enumerate(cu) if o.kind == "flash" and o.func.split(",")[0] in ("SMDPad", "HeatsinkPad")]
    sgeoms = np.array([o.geom for _, o in smd], dtype=object)
    stree = STRtree(sgeoms)
    paste = [o for o in b.layers["paste_top"].objs if o.dark]
    pgeoms = np.array([o.geom for o in paste], dtype=object)
    ptree = STRtree(pgeoms)
    vip = []
    near_pad = []
    near_paste = []
    for k, h in enumerate(b.pth):
        if "Via" not in h.func:
            continue
        c = Point(h.x, h.y)
        for j in stree.query(c, predicate="dwithin", distance=h.d / 2 + 0.5).tolist():
            g = sgeoms[j].distance(c) - h.d / 2
            same = root["L1"][smd[j][0]] == hit_root[k]
            near_pad.append((g, h.x, h.y, h.d, bool(same), smd[j][1].x, smd[j][1].y))
        for j in ptree.query(c, predicate="dwithin", distance=h.d / 2 + 0.5).tolist():
            g = pgeoms[j].distance(c) - h.d / 2
            near_paste.append((g, h.x, h.y, h.d))
    near_pad.sort()
    near_paste.sort()
    res["vias_at_pads"] = dict(
        via_holes_touching_an_smd_pad=sum(1 for v in near_pad if v[0] < 0),
        via_hole_to_smd_pad_min=r3(near_pad[0][0]) if near_pad else None,
        smallest=[dict(gap=r3(g), via_at=[r3(x), r3(y)], d=d, same_net=s, pad_at=[r3(px), r3(py)]) for g, x, y, d, s, px, py in near_pad[:8]],
        below_0p15=sum(1 for v in near_pad if v[0] < 0.15 - 1e-9), below_0p2=sum(1 for v in near_pad if v[0] < 0.2 - 1e-9),
        via_holes_touching_paste=sum(1 for v in near_paste if v[0] < 0),
        via_hole_to_paste_min=r3(near_paste[0][0]) if near_paste else None,
        paste_smallest=[dict(gap=r3(g), via_at=[r3(x), r3(y)], d=d) for g, x, y, d in near_paste[:5]])
    # paste over any plated hole (through-hole pads, mounting holes)
    hgeoms = np.array([h.geom for h in b.pth], dtype=object)
    htree = STRtree(hgeoms)
    over = []
    for o in paste:
        for j in htree.query(o.geom, predicate="intersects").tolist():
            h = b.pth[j]
            over.append(dict(paste_at=[r3(o.x), r3(o.y)], hole_at=[r3(h.x), r3(h.y)], d=h.d,
                             kind="via" if "Via" in h.func else "component"))
    res["paste"] = dict(openings_top=len(paste), openings_bottom=len(b.layers["paste_bot"].objs) if "paste_bot" in b.layers else None,
                        openings_over_plated_holes=over,
                        smallest_opening_mm=sorted({(r3(min(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]))) for g in pgeoms})[:3])
    pp = []
    a, c = ptree.query(pgeoms, predicate="dwithin", distance=0.3)
    m = a < c
    dd = shapely.distance(pgeoms[a[m]], pgeoms[c[m]])
    res["paste"]["min_gap_between_openings"] = r3(dd[dd > 1e-9].min()) if (dd > 1e-9).any() else None
    res["paste"]["overlapping_opening_pairs"] = int((dd <= 1e-9).sum())
    # ---------------- silkscreen
    res["silk"] = {}
    for side in ("top", "bot"):
        sk = b.layers.get("silk_" + side)
        mk = b.layers.get("mask_" + side)
        if sk is None:
            continue
        dark = [o for o in sk.objs if o.dark]
        clear = [o for o in sk.objs if not o.dark]
        ent = dict(dark_objects=len(dark), clear_objects=len(clear),
                   kinds=dict(Counter(o.kind for o in dark)))
        if dark:
            order_ok = max(i for i, o in enumerate(sk.objs) if o.dark) < min([i for i, o in enumerate(sk.objs) if not o.dark] or [10**9])
            ent["all_clear_objects_come_after_all_dark_ones"] = bool(order_ok)
            w = Counter()
            for o in dark:
                if o.kind in ("draw", "arc"):
                    w[sk.apertures[o.ap].params[0]] += 1
            ent["stroke_widths"] = {str(k): v for k, v in sorted(w.items())}
            ent["min_stroke_width"] = min(w) if w else None
            dg = np.array([o.geom for o in dark], dtype=object)
            dtree = STRtree(dg)
            mgeoms = np.array([o.geom for o in mk.objs if o.dark], dtype=object)
            hit_a, hit_c = dtree.query(mgeoms, predicate="intersects")
            ent["dark_objects_touching_a_mask_opening_before_clipping"] = int(len(set(hit_c.tolist())))
            cgeo = unary_union([o.geom for o in clear]) if clear else Polygon()
            mu = unary_union(list(mgeoms))
            left = 0.0
            n_left = 0
            for j in sorted(set(hit_c.tolist())):
                rest = dg[j].difference(cgeo)
                a_ = rest.intersection(mu).area
                if a_ > 1e-6:
                    left += a_
                    n_left += 1
            ent["silk_left_on_mask_openings_after_the_files_own_clipping_mm2"] = r3(left)
            ent["objects_still_on_openings"] = n_left
            ent["clear_objects_equal_mask_openings"] = bool(len(clear) == len(mgeoms) and abs(cgeo.area - mu.area) < 1e-6 * max(mu.area, 1))
            # slivers left by the clipping: pieces of a clipped stroke narrower than 0.1 mm or shorter than 0.3 mm
            sliver = 0
            for j in sorted(set(hit_c.tolist())):
                rest = dg[j].difference(cgeo)
                for piece in getattr(rest, "geoms", [rest]):
                    if piece.is_empty:
                        continue
                    if piece.area < 0.02:
                        sliver += 1
            ent["clipped_pieces_under_0p02_mm2"] = sliver
            # glyph heights per stroke width: connected groups of draws
            a_, c_ = dtree.query(dg, predicate="intersects")
            uf = G.UnionFind(len(dark))
            for i, j in zip(a_.tolist(), c_.tolist()):
                if i < j:
                    uf.union(i, j)
            groups = defaultdict(list)
            for i in range(len(dark)):
                groups[uf.find(i)].append(i)
            hts = defaultdict(list)
            for g in groups.values():
                if any(dark[i].kind == "region" for i in g):
                    continue
                ws = {sk.apertures[dark[i].ap].params[0] for i in g if dark[i].kind in ("draw", "arc")}
                if len(ws) != 1:
                    continue
                bx = unary_union([dg[i] for i in g]).bounds
                hts[ws.pop()].append((round(bx[3] - bx[1], 2), round(bx[2] - bx[0], 2)))
            ent["connected_stroke_groups_by_width"] = {
                str(wd): dict(groups=len(v), smallest_larger_dimension=min(max(a2, b2) for a2, b2 in v),
                              common_heights=Counter(a2 for a2, b2 in v).most_common(5))
                for wd, v in sorted(hts.items())}
        res["silk"][side] = ent
    js = json.dumps(res, indent=1)
    if args.out:
        open(args.out, "w").write(js)
    print(js[:20000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
