#!/usr/bin/env python3
"""Measure a board against each row of JLCPCB's published capability table that geometry can answer.

    python3 jlc_table.py name=<dump.json> [name=<dump.json> ...] <out.json>

The dump is the one dump_board.py writes from a .kicad_pcb. The limits are the ones on
https://jlcpcb.com/capabilities/pcb-capabilities for a multilayer board with 1 oz copper, read on 2026-12-25; they
are typed in below so that a later reader can see which number each row was held to. For each row the script finds
the smallest value on the board and where it is.

This is a second way of doing what `kicad-cli pcb drc` does with scripts/jlc_limits.kicad_dru (run by jlc_drc.py): the same limits, but
measured here with shapely on the dumped shapes rather than by KiCad's rule engine. Silkscreen rows are left to KiCad
and to the Gerber stroke count, since the dump holds no text sizes.
"""
import json
import math
import sys

from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon, box

COPPER = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
INNER = ["In1.Cu", "In2.Cu"]

# label, limit (mm), recommended (mm or None), what the page says
ROWS = {
    "track_width": (0.09, None, "Min. track width, multilayer 1 oz"),
    "track_spacing": (0.09, None, "Min. spacing, multilayer 1 oz"),
    "pad_to_track": (0.10, None, "Pad to track clearance (1 oz): min 0.1 mm, stay well above if possible"),
    "smd_pad_to_pad": (0.15, None, "SMD pad to pad clearance, different nets"),
    "via_hole_to_hole": (0.20, None, "Via hole-to-hole spacing"),
    "pad_hole_to_hole": (0.45, None, "Pad hole-to-hole spacing"),
    "via_hole_to_track": (0.20, None, "Via hole to track"),
    "pth_to_track": (0.28, 0.35, "PTH to track: 0.35 mm is recommended, minimum 0.28 mm"),
    "npth_to_track": (0.20, None, "NPTH to track"),
    "inner_via_hole_to_copper": (0.20, None, "Inner layer via hole to copper clearance"),
    "inner_pth_hole_to_copper": (0.30, None, "Inner layer PTH pad hole to copper clearance"),
    "pth_annular_ring": (0.15, 0.20, "PTH annular ring, multilayer 1 oz: recommended 0.20 mm or above, absolute minimum 0.15 mm"),
    "via_diameter_minus_hole": (0.10, 0.15, "Via diameter should be 0.1 mm (0.15 mm preferred) larger than the via hole"),
    "via_hole": (0.15, 0.20, "Min. via hole 0.15 mm, preferred 0.2 mm; 0.3 mm and up carries no surcharge"),
    "copper_to_edge": (0.20, None, "Copper clearance from routed board edges"),
    "mask_bridge": (0.10, None, "Solder mask bridge, 1 oz, green: min pad spacing 0.10 mm"),
    "mask_opening_to_track": (0.09, None, "Keep at least 0.09 mm between solder mask openings and neighboring traces"),
}


def pad_shape(p):
    """Pad copper as a polygon (KiCad shape numbers: 0 circle, 1 rectangle, 2 oval, 4 rounded rectangle, 6 custom)."""
    w, h = p["size"]
    x, y = p["pos"]
    if int(round(p.get("rot", 0) or 0)) % 180 == 90:
        w, h = h, w
    shape = p.get("shape", 1)
    if shape == 6:
        return box(*p["bbox"])
    if shape == 0 or (shape == 2 and abs(w - h) < 1e-6):
        return Point(x, y).buffer(w / 2, 32)
    if shape == 2:
        r = min(w, h) / 2
        return box(x - w / 2 + r, y - h / 2 + r, x + w / 2 - r, y + h / 2 - r).buffer(r, 16)
    if shape == 4:
        r = min(w, h) * (p.get("rratio") or 0.25)
        return box(x - w / 2 + r, y - h / 2 + r, x + w / 2 - r, y + h / 2 - r).buffer(r, 8)
    return box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def outline(B):
    """The board outline as lines: Edge.Cuts segments, and arcs through their three points (shape 2 in the dump)."""
    from shapely.geometry import MultiLineString
    lines = []
    for x in B["drawings"]:
        if x.get("layer") != "Edge.Cuts":
            continue
        if x.get("shape") == 2 and "mid" in x:
            (ax, ay), (bx, by), (cx, cy) = x["start"], x["mid"], x["end"]
            dd = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
            ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / dd
            uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / dd
            r = math.hypot(ax - ux, ay - uy)
            a0, a1, a2 = (math.atan2(py - uy, px - ux) for px, py in ((ax, ay), (bx, by), (cx, cy)))
            # go from a0 to a2 the way that passes a1
            def sweep(direction):
                d1 = (a1 - a0) * direction % (2 * math.pi)
                d2 = (a2 - a0) * direction % (2 * math.pi)
                return d2 if d1 <= d2 else None
            span, direction = (sweep(1), 1) if sweep(1) is not None else (sweep(-1), -1)
            pts = [(ux + r * math.cos(a0 + direction * span * i / 96), uy + r * math.sin(a0 + direction * span * i / 96)) for i in range(97)]
            lines.append(pts)
        elif "start" in x and "end" in x:
            lines.append([x["start"], x["end"]])
    return MultiLineString(lines)


def closest(items_a, items_b, reach, ok):
    """Smallest distance between a shape of items_a and one of items_b, over the pairs ok(a, b) lets through."""
    if not items_a or not items_b:
        return None
    tree = STRtree([b["g"] for b in items_b])
    best = None
    for a in items_a:
        for j in tree.query(a["g"], predicate="dwithin", distance=reach):
            b = items_b[int(j)]
            if a is b or not ok(a, b):
                continue
            d = a["g"].distance(b["g"])
            if best is None or d < best[0]:
                best = (d, a, b)
    return best


def measure(path):
    B = json.load(open(path))
    tracks = {L: [] for L in COPPER}
    arcs = 0
    for t in B["tracks"]:
        if t.get("cls") == "PCB_ARC":
            arcs += 1
        if t["layer"] in tracks:
            g = LineString([t["start"], t["end"]]).buffer(t["width"] / 2, 16)
            tracks[t["layer"]].append({"g": g, "net": t["net"], "what": f"track {t['net']} on {t['layer']}",
                                       "at": [round((t["start"][0] + t["end"][0]) / 2, 3), round((t["start"][1] + t["end"][1]) / 2, 3)],
                                       "w": t["width"]})
    vias = []
    for v in B["vias"]:
        vias.append({"g": Point(*v["pos"]).buffer(v["dia"] / 2, 32), "hole": Point(*v["pos"]).buffer(v["drill"] / 2, 32),
                     "net": v["net"], "what": f"via {v['net']}", "at": v["pos"], "dia": v["dia"], "drill": v["drill"]})
    smd, pth, npth, openings = [], [], [], []
    for f in B["footprints"]:
        for p in f["pads"]:
            g = pad_shape(p)
            drill = max(p.get("drill") or [0, 0])
            row = {"g": g, "net": p["net"], "ref": f["ref"], "num": p["num"], "what": f"{f['ref']}.{p['num']} ({p['net'] or 'no net'})",
                   "at": p["pos"], "drill": drill, "size": p["size"]}
            if drill > 0:
                row["hole"] = Point(*p["pos"]).buffer(drill / 2, 32)
                if p.get("attrib") == 3 or "F.Cu" not in p["layers"]:
                    npth.append(row)
                else:
                    pth.append(row)
            elif "F.Cu" in p["layers"] or "B.Cu" in p["layers"]:
                row["layer"] = "F.Cu" if "F.Cu" in p["layers"] else "B.Cu"
                smd.append(row)
            if any(L in p["layers"] for L in ("F.Mask", "B.Mask")):
                for side in ("F", "B"):
                    if side + ".Mask" in p["layers"]:
                        openings.append(dict(row, side=side))
    fills = {L: [] for L in COPPER}
    for z in B["zones"]:
        if z.get("is_rule_area"):
            continue
        for L, polys in (z.get("filled") or {}).items():
            for pg in polys:
                g = Polygon(pg["outer"], pg.get("holes") or [])
                if not g.is_valid:
                    g = g.buffer(0)
                fills[L].append({"g": g, "net": z["net"], "what": f"pour {z['net']} on {L}", "at": [round(c, 2) for c in g.representative_point().coords[0]]})

    other = lambda a, b: a["net"] != b["net"]
    out = {}

    def put(key, value, where, note=""):
        lim, rec, text = ROWS[key]
        out[key] = {"jlc": text, "limit_mm": lim, "recommended_mm": rec, "measured_mm": None if value is None else round(value, 4),
                    "where": where, "meets_limit": None if value is None else bool(value >= lim - 1e-6),
                    "meets_recommended": None if (value is None or rec is None) else bool(value >= rec - 1e-6), "note": note}

    def where(best):
        return None if best is None else [best[1]["what"], best[1]["at"], best[2]["what"], best[2]["at"]]

    w = min(t["w"] for L in COPPER for t in tracks[L])
    put("track_width", w, f"{sum(1 for L in COPPER for t in tracks[L] if abs(t['w'] - w) < 1e-6)} tracks of this width")

    best = None
    for L in COPPER:
        b = closest(tracks[L], tracks[L], 0.6, other)
        if b and (best is None or b[0] < best[0]):
            best = b
    put("track_spacing", best and best[0], where(best))

    best = None
    for L in COPPER:
        pads_here = [p for p in smd if p["layer"] == L] + pth
        b = closest(pads_here, tracks[L], 0.6, other)
        if b and (best is None or b[0] < best[0]):
            best = b
    put("pad_to_track", best and best[0], where(best))
    put("mask_opening_to_track", best and best[0], where(best), "mask openings are the pads themselves (expansion 0), so this is the pad to track gap")

    best = closest(smd, smd, 0.6, lambda a, b: a["layer"] == b["layer"] and a["net"] != b["net"])
    put("smd_pad_to_pad", best and best[0], where(best))

    H = lambda rows: [dict(r, g=r["hole"]) for r in rows]
    best = closest(H(vias), H(vias), 1.0, lambda a, b: a["at"] != b["at"])
    put("via_hole_to_hole", best and best[0], where(best))
    best = closest(H(pth), H(pth), 2.0, lambda a, b: a["at"] != b["at"])
    put("pad_hole_to_hole", best and best[0], where(best))

    def holes_to_tracks(holes, layers):
        best = None
        for L in layers:
            b = closest(H(holes), tracks[L], 1.0, other)
            if b and (best is None or b[0] < best[0]):
                best = b
        return best

    best = holes_to_tracks(vias, COPPER)
    put("via_hole_to_track", best and best[0], where(best))
    best = holes_to_tracks(pth, COPPER)
    put("pth_to_track", best and best[0], where(best))
    best = holes_to_tracks(npth, COPPER)
    put("npth_to_track", best and best[0], where(best), f"{len(npth)} unplated holes on the board")

    def holes_to_inner(holes):
        best = None
        for L in INNER:
            for other_items in (tracks[L], fills[L], [dict(p) for p in pth], [dict(v) for v in vias]):
                b = closest(H(holes), other_items, 1.0, lambda a, c: a["net"] != c["net"] and a["at"] != c["at"])
                if b and (best is None or b[0] < best[0]):
                    best = b
        return best

    best = holes_to_inner(vias)
    put("inner_via_hole_to_copper", best and best[0], where(best))
    best = holes_to_inner(pth)
    put("inner_pth_hole_to_copper", best and best[0], where(best))

    rings = []
    for p in pth:
        ring = (min(p["size"]) - p["drill"]) / 2
        rings.append((ring, p))
    rings.sort(key=lambda t: t[0])
    small = [r for r in rings if r[0] < 0.20 - 1e-6]
    refs = sorted({p["ref"] for _, p in small})
    put("pth_annular_ring", rings[0][0], [rings[0][1]["what"], rings[0][1]["at"]],
        f"{len(small)} plated pad holes under the recommended 0.20 mm, in {', '.join(refs) or 'no part'}; "
        f"smallest ring outside those parts {min((r for r, p in rings if p['ref'] not in refs), default=float('nan')):.3f} mm")

    d = min(v["dia"] - v["drill"] for v in vias)
    put("via_diameter_minus_hole", d, f"{len(vias)} vias; sizes {sorted({(v['dia'], v['drill']) for v in vias})}")
    put("via_hole", min(v["drill"] for v in vias), f"smallest of {len(vias)}")

    edge = outline(B)
    best = None
    everything = [t for L in COPPER for t in tracks[L]] + vias + smd + pth + [f for L in COPPER for f in fills[L]]
    for it in everything:
        dd = it["g"].distance(edge)
        if best is None or dd < best[0]:
            best = (dd, it)
    put("copper_to_edge", best[0], [best[1]["what"], best[1]["at"]],
        f"outline from the board's Edge.Cuts shapes ({len(edge.geoms)} pieces, arcs included), measured to the middle of the 0.1 mm outline stroke")

    best = None
    for side in ("F", "B"):
        ops = [o for o in openings if o["side"] == side]
        b = closest(ops, ops, 0.6, lambda a, c: not (a["ref"] == c["ref"] and a["num"] == c["num"]) and a["g"].distance(c["g"]) > 1e-6)
        if b and (best is None or b[0] < best[0]):
            best = b
    put("mask_bridge", best and best[0], where(best), "between any two pad openings that do not touch, same net or not")

    # Not a limit of the default order: what "Plugged" vias would run into. The page asks 0.35 mm from a plugged via to
    # another mask opening.
    near = 0
    tree = STRtree([o["g"] for o in openings if o["side"] == "F"])
    for v in vias:
        if len(tree.query(v["g"], predicate="dwithin", distance=0.35)):
            near += 1
    out["plugged_vias_note"] = {"jlc": "Plugged vias should have 0.35 mm or more clearance from other solder mask openings (only if 'Plugged' is chosen)",
                                "vias_closer_than_0.35_mm_to_a_front_pad_opening": near, "of": len(vias)}
    out["_counts"] = {"tracks": sum(len(tracks[L]) for L in COPPER), "arcs": arcs, "vias": len(vias), "smd_pads": len(smd),
                      "plated_pad_holes": len(pth), "unplated_holes": len(npth), "pour_pieces": sum(len(fills[L]) for L in COPPER)}
    return out


def main():
    *pairs, outpath = sys.argv[1:]
    res = {}
    for pr in pairs:
        name, path = pr.split("=", 1)
        res[name] = measure(path)
    json.dump({"source": "https://jlcpcb.com/capabilities/pcb-capabilities (multilayer, 1 oz), read 2026-12-25", "boards": res}, open(outpath, "w"), indent=1)
    names = list(res)
    print(f"{'row':28s} {'limit':>6s} {'rec':>5s} " + " ".join(f"{n:>9s}" for n in names))
    for key in ROWS:
        lim, rec, _ = ROWS[key]
        cells = []
        for n in names:
            r = res[n][key]
            m = r["measured_mm"]
            mark = "" if m is None else ("" if r["meets_limit"] else " FAIL") or ("" if r["meets_recommended"] in (None, True) else " <rec")
            cells.append(f"{'-' if m is None else format(m, '.3f'):>9s}{mark}")
        print(f"{key:28s} {lim:6.2f} {'' if rec is None else format(rec, '.2f'):>5s} " + " ".join(cells))
    for n in names:
        print(n, "plugged-via note:", res[n]["plugged_vias_note"]["vias_closer_than_0.35_mm_to_a_front_pad_opening"], "of", res[n]["plugged_vias_note"]["of"],
              "| ring note:", res[n]["pth_annular_ring"]["note"])
    bad = [(n, k) for n in names for k in ROWS if res[n][k]["meets_limit"] is False]
    print("rows under JLC's limit:", bad or "none")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
