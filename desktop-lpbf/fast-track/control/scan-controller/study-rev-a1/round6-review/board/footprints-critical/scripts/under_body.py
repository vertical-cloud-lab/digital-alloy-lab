#!/usr/bin/env python3
"""Copper under the isolating parts: is there any copper between the two pad rows of a part that bridges a barrier?

Usage (KiCad 9's Python):
    /usr/bin/python3 -I under_body.py <board.kicad_pcb> <out.json> REF [REF ...]

For each REF: the rectangle between the inner edges of its two pad rows (the gap the part bridges), shrunk by 0.05 mm,
and on every copper layer what lies inside it: track segments, vias, pads of other parts, and filled zone copper
(sampled on a 0.05 mm grid), each with its extent along the axis that separates the two rows, so that the copper-free band
under the body can be read off. Also the smallest copper-to-copper distance between pads of the two rows.
Reads only.
"""
import json
import sys

import pcbnew

MM = 1e6


def seg_hits_rect(x0, y0, x1, y1, half, r):
    """Segment (with half width) against rectangle r = (xa, ya, xb, yb), by clipping (Liang-Barsky) on the grown box."""
    xa, ya, xb, yb = r[0] - half, r[1] - half, r[2] + half, r[3] + half
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x0 - xa), (dx, xb - x0), (-dy, y0 - ya), (dy, yb - y0)):
        if p == 0:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                if t > t1:
                    return False
                t0 = max(t0, t)
            else:
                if t < t0:
                    return False
                t1 = min(t1, t)
    return (t0, t1)


def no_pour(z):
    for name in ("GetDoNotAllowZoneFills", "GetDoNotAllowCopperPour"):     # the name differs between KiCad versions
        if hasattr(z, name):
            return getattr(z, name)()
    return None


def main():
    board_path, out_path = sys.argv[1:3]
    refs = sys.argv[3:]
    b = pcbnew.LoadBoard(board_path)
    cu_layers = [l for l in b.GetEnabledLayers().CuStack()]
    out = {}
    for ref in refs:
        fp = b.FindFootprintByReference(ref)
        if fp is None:
            out[ref] = None
            continue
        pads = [p for p in fp.Pads() if p.GetNumber() != ""]
        xs = sorted({round(p.GetPosition().x / MM, 3) for p in pads})
        ys = sorted({round(p.GetPosition().y / MM, 3) for p in pads})
        # the two rows are apart along the axis with the larger gap between neighboring distinct coordinates
        gap_x = max((b2 - a, a, b2) for a, b2 in zip(xs, xs[1:])) if len(xs) > 1 else (0, 0, 0)
        gap_y = max((b2 - a, a, b2) for a, b2 in zip(ys, ys[1:])) if len(ys) > 1 else (0, 0, 0)
        along_y = gap_y[0] >= gap_x[0]
        lo, hi = (gap_y[1], gap_y[2]) if along_y else (gap_x[1], gap_x[2])
        row_a = [p for p in pads if (p.GetPosition().y if along_y else p.GetPosition().x) / MM <= lo + 1e-6]
        row_b = [p for p in pads if (p.GetPosition().y if along_y else p.GetPosition().x) / MM >= hi - 1e-6]

        def box(p):
            bb = p.GetBoundingBox()
            return bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM
        ba = [box(p) for p in row_a]
        bb_ = [box(p) for p in row_b]
        if along_y:
            inner_a = max(q[3] for q in ba)
            inner_b = min(q[1] for q in bb_)
            x0 = min(q[0] for q in ba + bb_)
            x1 = max(q[2] for q in ba + bb_)
            rect = (x0, inner_a + 0.05, x1, inner_b - 0.05)
        else:
            inner_a = max(q[2] for q in ba)
            inner_b = min(q[0] for q in bb_)
            y0 = min(q[1] for q in ba + bb_)
            y1 = max(q[3] for q in ba + bb_)
            rect = (inner_a + 0.05, y0, inner_b - 0.05, y1)
        rec = {"rows_apart_along": "y" if along_y else "x", "pad_inner_edges_mm": [round(inner_a, 3), round(inner_b, 3)],
               "pad_to_pad_gap_mm": round(inner_b - inner_a, 3),
               "row_a_nets": sorted({p.GetNetname() for p in row_a}), "row_b_nets": sorted({p.GetNetname() for p in row_b}),
               "rect_mm": [round(v, 3) for v in rect], "inside": []}
        for t in b.GetTracks():
            is_via = t.Type() == pcbnew.PCB_VIA_T
            w = 0.0 if is_via else t.GetWidth() / MM
            s, e = t.GetStart(), t.GetEnd()
            if is_via:
                if seg_hits_rect(s.x / MM, s.y / MM, s.x / MM, s.y / MM, t.GetWidth(pcbnew.F_Cu) / MM / 2, rect):
                    rec["inside"].append({"what": "via", "net": t.GetNetname(), "at": [round(s.x / MM, 3), round(s.y / MM, 3)]})
            else:
                hit = seg_hits_rect(s.x / MM, s.y / MM, e.x / MM, e.y / MM, w / 2, rect)
                if hit:
                    c0, c1 = (s.y / MM, e.y / MM) if along_y else (s.x / MM, e.x / MM)
                    ends = sorted((c0 + (c1 - c0) * hit[0], c0 + (c1 - c0) * hit[1]))
                    rec["inside"].append({"what": "track", "net": t.GetNetname(), "layer": b.GetLayerName(t.GetLayer()),
                                          "from": [round(s.x / MM, 3), round(s.y / MM, 3)],
                                          "to": [round(e.x / MM, 3), round(e.y / MM, 3)], "width": w,
                                          "copper_extent_along": [round(ends[0] - w / 2, 3), round(ends[1] + w / 2, 3)]})
        for other in b.GetFootprints():
            if other.GetReference() == ref:
                continue
            for p in other.Pads():
                q = box(p)
                if q[0] < rect[2] and q[2] > rect[0] and q[1] < rect[3] and q[3] > rect[1]:
                    rec["inside"].append({"what": "pad", "of": other.GetReference(), "pad": p.GetNumber(),
                                          "net": p.GetNetname(), "bbox": [round(v, 3) for v in q]})
        n_zone_pts = 0
        for z in b.Zones():
            if z.GetIsRuleArea():
                continue
            for layer in cu_layers:
                if not z.IsOnLayer(layer):
                    continue
                hit = 0
                lo_c, hi_c = 1e9, -1e9
                x = rect[0]
                while x <= rect[2] + 1e-9:
                    y = rect[1]
                    while y <= rect[3] + 1e-9:
                        if z.HitTestFilledArea(layer, pcbnew.VECTOR2I(int(x * MM), int(y * MM)), 0):
                            hit += 1
                            c = y if along_y else x
                            lo_c, hi_c = min(lo_c, c), max(hi_c, c)
                        y += 0.05
                    x += 0.05
                if hit:
                    n_zone_pts += hit
                    rec["inside"].append({"what": "zone fill", "net": z.GetNetname(), "layer": b.GetLayerName(layer),
                                          "grid_points_hit": hit,
                                          "copper_extent_along": [round(lo_c, 3), round(hi_c, 3)]})
        rec["rule_areas_over_rect"] = []
        cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
        for z in b.Zones():
            if z.GetIsRuleArea() and z.Outline().Contains(pcbnew.VECTOR2I(int(cx * MM), int(cy * MM))):
                rec["rule_areas_over_rect"].append({"name": z.GetZoneName(), "no_tracks": z.GetDoNotAllowTracks(),
                                                    "no_vias": z.GetDoNotAllowVias(), "no_pads": z.GetDoNotAllowPads(),
                                                    "no_copper_pour": no_pour(z),
                                                    "layers": [b.GetLayerName(l) for l in z.GetLayerSet().Seq()][:8]})
        ext = {}
        for it in rec["inside"]:
            if "copper_extent_along" in it:
                e0, e1 = it["copper_extent_along"]
                o0, o1 = ext.get(it["net"], (1e9, -1e9))
                ext[it["net"]] = (min(o0, e0), max(o1, e1))
        rec["net_extent_along"] = {k: [round(v[0], 3), round(v[1], 3)] for k, v in ext.items()}
        mid = (rect[1] + rect[3]) / 2 if along_y else (rect[0] + rect[2]) / 2
        side_a = [v[1] for v in ext.values() if v[1] < mid]          # copper that stays on row A's side
        side_b = [v[0] for v in ext.values() if v[0] > mid]
        crossing = sorted(k for k, v in ext.items() if v[0] < mid < v[1])
        rec["nets_crossing_the_middle"] = crossing
        rec["copper_gap_under_body_mm"] = round(min(side_b) - max(side_a), 3) if side_a and side_b else None
        out[ref] = rec
        print(ref, "copper-free band under the body (0.05 mm grid):", rec["copper_gap_under_body_mm"],
              "mm | nets crossing the middle:", crossing, "| per-net extent:", rec["net_extent_along"])
        print(ref, "rows apart along", rec["rows_apart_along"], "| pad gap", rec["pad_to_pad_gap_mm"], "mm |",
              rec["row_a_nets"], "<->", rec["row_b_nets"], "| copper items inside the gap:", len(rec["inside"]),
              "| keep-out areas over it:", len(rec["rule_areas_over_rect"]))
        for it in rec["inside"][:8]:
            print("    ", it)
    json.dump(out, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main()
