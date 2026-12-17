"""Geometry checks on the routed scan controller board (issue 551), from extract_board.py's dump:

1. the isolation barriers: copper inside each barrier band, nets whose copper reaches into a second domain, and the
   minimum copper gap between every pair of ground domains (same layer, and projected across layers);
2. reference planes: how much of each signal track runs over its own domain's ground copper on the adjacent layer;
3. the RS-422 pairs as routed: legs, layers, lengths, the P-N spacing where they run together, the skew;
4. coupled lengths between every pair of nets: same-layer runs closer than 1 mm edge to edge, and broadside runs
   (In2.Cu over B.Cu, 0.21 mm apart) overlapping within 1 mm, for crosstalk.py.

    /tmp/venv312/bin/python routed_geometry.py      # needs shapely; writes out/routed_geometry.json

Everything here is measured from the routed board (labeled "measured"); nothing is simulated.
"""
from __future__ import annotations

import collections
import json
import math
import os
import pathlib
import sys

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union
from shapely.strtree import STRtree

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[1]
sys.path.insert(0, str(SC / "kicad"))
import design as D  # noqa: E402

SCRATCH = pathlib.Path(os.environ.get("SCX_SI_SCRATCH", "/tmp/scx_si"))
OUT = HERE / "out"
LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
GROUNDS = {"LOGIC": "GND", "HEAD": "GND_H", "LASER": "GND_L", "FIELD": "0V_F"}
CHASSIS_NETS = {"CHASSIS", "CHASSIS_E"}
ADJ = {"F.Cu": ["In1.Cu"], "In2.Cu": ["B.Cu", "In1.Cu"], "B.Cu": ["In2.Cu", "In1.Cu"], "In1.Cu": ["F.Cu", "In2.Cu"]}


def poly_of(p):
    try:
        g = Polygon(p["outline"], [h for h in p["holes"] if len(h) >= 3])
        if not g.is_valid:
            g = g.buffer(0)
        return g
    except Exception:  # noqa: BLE001
        return Polygon()


def load():
    g = json.load(open(SCRATCH / "board_geom.json"))
    cu = collections.defaultdict(lambda: collections.defaultdict(list))   # net -> layer -> [geoms]
    segs = []                                                               # (net, layer, LineString, w)
    for t in g["tracks"]:
        ls = LineString([(t["x1"], t["y1"]), (t["x2"], t["y2"])])
        if ls.length < 1e-6:
            continue
        cu[t["net"]][t["layer"]].append(ls.buffer(t["w"] / 2, quad_segs=4))
        segs.append((t["net"], t["layer"], ls, t["w"]))
    for v in g["vias"]:
        i0, i1 = LAYERS.index(v["top"]), LAYERS.index(v["bottom"])
        for lay in LAYERS[min(i0, i1):max(i0, i1) + 1]:
            cu[v["net"]][lay].append(Point(v["x"], v["y"]).buffer(v["d"] / 2, quad_segs=6))
    pads = []
    for p in g["pads"]:
        for lay, polys in p["poly"].items():
            for q in polys:
                gq = poly_of(q)
                if not gq.is_empty:
                    cu[p["net"]][lay].append(gq)
                    pads.append((p["ref"], p["num"], p["net"], lay, gq))
    for z in g["zones"]:
        for q in z["polys"]:
            gq = poly_of(q)
            if not gq.is_empty:
                cu[z["net"]][z["layer"]].append(gq)
    netgeom = {n: {lay: unary_union(v) for lay, v in d.items()} for n, d in cu.items()}
    return g, netgeom, segs, pads


def regions():
    dom = {k: unary_union([box(*r) for r in rects]) for k, (_, rects) in D.DOMAINS.items()}
    hw = D.BAR_HW
    bands = {"H (y = %.1f)" % D.BAR_H: box(0, D.BAR_H - hw, D.BAR_X["B3"] + hw, D.BAR_H + hw)}
    for k, x in D.BAR_X.items():
        bands[f"{k} (x = {x})"] = box(x - hw, D.BAR_H - hw, x + hw, D.BOARD_H)
    return dom, bands


def home_domains(netgeom, dom):
    home, spill = {}, {}
    for n, d in netgeom.items():
        if n in CHASSIS_NETS or n == "":
            home[n] = "CHASSIS" if n else "none"
            continue
        area = collections.Counter()
        for lay, geo in d.items():
            for k, r in dom.items():
                a = geo.intersection(r).area
                if a > 0:
                    area[k] += a
        if not area:
            home[n] = "none"
            continue
        h = area.most_common(1)[0][0]
        home[n] = h
        other = {k: round(a, 3) for k, a in area.items() if k != h and a > 0.01}
        if other:
            spill[n] = dict(home=h, other_mm2=other)
    return home, spill


def band_intrusions(netgeom, bands, home, pads):
    rows = []
    for n, d in netgeom.items():
        for lay, geo in d.items():
            for bn, b in bands.items():
                a = geo.intersection(b).area
                if a > 1e-4:
                    rows.append(dict(net=n, domain=home.get(n), layer=lay, band=bn, area_mm2=round(a, 3)))
    # which of those are pads (by design: module and isolator pins that sit in the opened band)
    padset = collections.defaultdict(list)
    for ref, num, net, lay, gq in pads:
        for bn, b in bands.items():
            if gq.intersection(b).area > 1e-4:
                padset[(net, lay, bn)].append(f"{ref}.{num}")
    for r in rows:
        r["pads_in_band"] = padset.get((r["net"], r["layer"], r["band"]), [])
    return rows


def domain_copper(netgeom, home):
    dc = {k: {} for k in list(GROUNDS) + ["CHASSIS"]}
    for k in dc:
        for lay in LAYERS:
            parts = [netgeom[n][lay] for n in netgeom if home.get(n) == k and lay in netgeom[n]]
            dc[k][lay] = unary_union(parts) if parts else Polygon()
    return dc


def min_gaps(dc):
    res = {}
    names = list(dc)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            same, cross = {}, []
            for la in LAYERS:
                ga, gb = dc[a][la], dc[b][la]
                if not ga.is_empty and not gb.is_empty:
                    dd = ga.distance(gb)
                    pa, pb = nearest_points(ga, gb)
                    same[la] = dict(gap_mm=round(dd, 3), at=[round(pa.x, 2), round(pa.y, 2)])
                for lb in LAYERS:
                    if lb == la:
                        continue
                    ga2, gb2 = dc[a][la], dc[b][lb]
                    if ga2.is_empty or gb2.is_empty:
                        continue
                    ov = ga2.intersection(gb2).area
                    cross.append(dict(a_layer=la, b_layer=lb, lateral_gap_mm=round(ga2.distance(gb2), 3),
                                      overlap_mm2=round(ov, 3)))
            if same:
                worst = min(cross, key=lambda c: (c["lateral_gap_mm"], -c["overlap_mm2"])) if cross else None
                res[f"{a}|{b}"] = dict(same_layer=same, min_same_layer_mm=min(v["gap_mm"] for v in same.values()),
                                       closest_across_layers=worst)
    return res


def reference_check(segs, netgeom, home):
    """Length of each signal track over its own domain's ground copper on the adjacent layers."""
    gnd = {k: {lay: netgeom.get(gn, {}).get(lay, Polygon()) for lay in LAYERS} for k, gn in GROUNDS.items()}
    per_net = collections.defaultdict(lambda: dict(length_mm=0.0, over_own_ground_mm=0.0, no_reference_mm=0.0,
                                                   layers=collections.Counter()))
    gaps = []
    for net, lay, ls, w in segs:
        k = home.get(net)
        if k not in gnd or net in GROUNDS.values():
            continue
        refs = [gnd[k][a] for a in ADJ[lay]]
        near = refs[0]                                   # the nearest plane layer
        anyref = unary_union(refs)
        L = ls.length
        on_near = ls.intersection(near).length
        on_any = ls.intersection(anyref).length
        r = per_net[net]
        r["length_mm"] += L
        r["over_own_ground_mm"] += on_near
        r["no_reference_mm"] += L - on_any
        r["layers"][lay] += L
        if L - on_near > 0.5:
            c = ls.difference(near)
            gaps.append(dict(net=net, layer=lay, domain=k, off_nearest_plane_mm=round(L - on_near, 2),
                             no_plane_on_either_side_mm=round(L - on_any, 2),
                             near=[round(c.centroid.x, 1), round(c.centroid.y, 1)] if not c.is_empty else None))
    for r in per_net.values():
        r["layers"] = {k: round(v, 1) for k, v in r["layers"].items()}
        r["frac_over_own_ground"] = round(r["over_own_ground_mm"] / r["length_mm"], 3) if r["length_mm"] else None
        for k in ("length_mm", "over_own_ground_mm", "no_reference_mm"):
            r[k] = round(r[k], 2)
    return dict(per_net), gaps


def parallel_runs(segs, max_gap=1.0, max_angle_deg=12.0):
    """Coupled length between nets: same layer (edge gap <= max_gap) and broadside In2/B.Cu (lateral offset <=
    max_gap). Returns {(a, b): [dict(layer, length, gap, ...)]}."""
    geoms = [s[2] for s in segs]
    tree = STRtree([g.buffer(max_gap + 0.3) for g in geoms])
    out = collections.defaultdict(list)
    for i, (na, la, ga, wa) in enumerate(segs):
        for j in tree.query(ga):
            j = int(j)
            if j <= i:
                continue
            nb, lb, gb, wb = segs[j]
            if nb == na or na == "" or nb == "":
                continue
            broadside = {la, lb} == {"In2.Cu", "B.Cu"}
            if la != lb and not broadside:
                continue
            (ax1, ay1), (ax2, ay2) = ga.coords
            (bx1, by1), (bx2, by2) = gb.coords
            ua = np.array([ax2 - ax1, ay2 - ay1]) / ga.length
            ub = np.array([bx2 - bx1, by2 - by1]) / gb.length
            if abs(float(ua @ ub)) < math.cos(math.radians(max_angle_deg)):
                continue
            # overlap of b's projection on a's axis
            pa = np.array([ax1, ay1])
            t1 = float((np.array([bx1, by1]) - pa) @ ua)
            t2 = float((np.array([bx2, by2]) - pa) @ ua)
            lo, hi = max(0.0, min(t1, t2)), min(ga.length, max(t1, t2))
            if hi - lo < 0.2:
                continue
            nrm = np.array([-ua[1], ua[0]])
            mid_b = np.array([0.5 * (bx1 + bx2), 0.5 * (by1 + by2)])
            cc = abs(float((mid_b - pa) @ nrm))                  # center-to-center offset
            gap = cc - 0.5 * (wa + wb) if not broadside else cc
            if gap > max_gap or (not broadside and gap < -0.01):
                continue
            key = tuple(sorted((na, nb)))
            out[key].append(dict(layer=la if not broadside else "In2.Cu/B.Cu", length_mm=round(hi - lo, 2),
                                 gap_mm=round(max(gap, 0.0), 3), cc_mm=round(cc, 3), w=[wa, wb],
                                 at=[round(float(pa[0] + ua[0] * (lo + hi) / 2), 1),
                                     round(float(pa[1] + ua[1] * (lo + hi) / 2), 1)]))
    return out


def pairs_report(segs, netgeom):
    res = {}
    for p, n in D.PAIRS:
        rp = {"legs": {}}
        for net in (p, n):
            L = collections.Counter()
            for nn, lay, ls, w in segs:
                if nn == net:
                    L[lay] += ls.length
            rp["legs"][net] = {k: round(v, 2) for k, v in L.items()}
            rp["legs"][net]["total"] = round(sum(L.values()), 2)
        # spacing samples along P where N runs on the same layer
        samples = collections.defaultdict(list)
        for nn, lay, ls, w in segs:
            if nn != p:
                continue
            ng = netgeom.get(n, {}).get(lay)
            if ng is None or ng.is_empty:
                continue
            for d in np.arange(0.0, ls.length + 1e-9, 0.25):
                pt = ls.interpolate(d)
                samples[lay].append(pt.distance(ng) - w / 2)   # edge-to-edge (N's copper is already its outline)
        together = {}
        for lay, v in samples.items():
            v = np.array(v)
            c = v[v < 1.0]
            together[lay] = dict(coupled_mm=round(0.25 * len(c), 2), median_gap_mm=round(float(np.median(c)), 3)
                                 if len(c) else None, min_gap_mm=round(float(v.min()), 3))
        rp["P_to_N_on_same_layer"] = together
        rp["length_mismatch_mm"] = round(abs(rp["legs"][p]["total"] - rp["legs"][n]["total"]), 2)
        rp["layer_changes"] = {net: sum(1 for k in rp["legs"][net] if k != "total") for net in (p, n)}
        res[f"{p}/{n}"] = rp
    return res


def main():
    g, netgeom, segs, pads = load()
    dom, bands = regions()
    home, spill = home_domains(netgeom, dom)
    intr = band_intrusions(netgeom, bands, home, pads)
    dc = domain_copper(netgeom, home)
    gaps = min_gaps(dc)
    ref, refgaps = reference_check(segs, netgeom, home)
    runs = parallel_runs(segs)
    pr = pairs_report(segs, netgeom)
    # per net pair: total coupled length and the closest gap
    coupled = []
    for (a, b), v in runs.items():
        Ls = sum(x["length_mm"] for x in v)
        coupled.append(dict(a=a, b=b, domain_a=home.get(a), domain_b=home.get(b), coupled_mm=round(Ls, 2),
                            min_gap_mm=min(x["gap_mm"] for x in v),
                            by_layer={k: round(sum(x["length_mm"] for x in v if x["layer"] == k), 2)
                                      for k in sorted({x["layer"] for x in v})},
                            runs=sorted(v, key=lambda x: -x["length_mm"])))
    coupled.sort(key=lambda r: -r["coupled_mm"])
    out = dict(label="measured from the routed board (pcbnew dump, shapely geometry)", board=g["board"],
               net_domains=home, nets_spilling_into_another_domain=spill, band_intrusions=intr,
               domain_min_gaps=gaps, reference=ref, reference_gaps=sorted(refgaps, key=lambda r: -r[
                   "off_nearest_plane_mm"]), rs422_pairs=pr, coupled=coupled)
    OUT.mkdir(exist_ok=True)
    (OUT / "routed_geometry.json").write_text(json.dumps(out, indent=1))
    print("nets spilling:", json.dumps(spill, indent=1))
    print("band intrusions (non-pad):", [r for r in intr if not r["pads_in_band"]])
    print("band intrusions (pads):", [(r["net"], r["layer"], r["band"], r["pads_in_band"]) for r in intr
                                      if r["pads_in_band"]])
    print("min gaps:", json.dumps({k: (v["min_same_layer_mm"], v["closest_across_layers"]) for k, v in gaps.items()},
                                  indent=1))
    print("reference gaps (top 25):")
    for r in out["reference_gaps"][:25]:
        print("  ", r)
    print("pairs:", json.dumps(pr, indent=1))
    print("top coupled:")
    for r in coupled[:40]:
        print(f"  {r['a']:12s} {r['b']:12s} {r['domain_a']:6s} {r['coupled_mm']:7.1f} mm, min gap {r['min_gap_mm']:.3f}"
              f" {r['by_layer']}")


if __name__ == "__main__":
    main()
