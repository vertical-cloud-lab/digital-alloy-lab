#!/usr/bin/env python3
"""Nearest other-net copper to each pad of the connectors whose pads round 2 enlarged (J1, J3, J4), layer by layer.

    python3 conn_clearance.py r2.json revA.json out_dir [refs...]

Works on the board dumps written by ../../scripts/dump_board.py (pads, tracks, vias and filled zones). Each pad is
rebuilt in its real shape (round rectangle or oval), each track as a line with its width, each via as a circle, and
each zone from its filled outline. The same measurement on rev A shows how much each gap changed. Distances are
copper to copper in mm, in the plane of one layer.
"""
import csv
import json
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely import affinity

LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]


def pad_shape(p):
    w, h = p["size"]
    x, y = p["pos"]
    if p["shape"] == 0:
        g = Point(x, y).buffer(w / 2, 64)
    elif p["shape"] == 2:
        if abs(w - h) < 1e-6:
            g = Point(x, y).buffer(w / 2, 64)
        elif w > h:
            g = LineString([(x - (w - h) / 2, y), (x + (w - h) / 2, y)]).buffer(h / 2, 64)
        else:
            g = LineString([(x, y - (h - w) / 2), (x, y + (h - w) / 2)]).buffer(w / 2, 64)
    elif p["shape"] == 4:
        r = (p.get("rratio") or 0) * min(w, h)
        g = box(x - w / 2 + r, y - h / 2 + r, x + w / 2 - r, y + h / 2 - r).buffer(r, 64) if r > 0 else box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    elif p["shape"] == 1:
        g = box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    else:
        b = p["bbox"]
        return box(b[0], b[1], b[2], b[3])
    return affinity.rotate(g, -p["rot"], origin=(x, y)) if p["rot"] % 180 else g


def on_layer(p, layer):
    return layer in p["layers"] or "*.Cu" in p["layers"]


def items(board, layer):
    out = []
    for f in board["footprints"]:
        for p in f["pads"]:
            if on_layer(p, layer) and (p["size"][0] > 0):
                out.append((p["net"], f"pad {f['ref']}:{p['num']}", pad_shape(p)))
    for t in board["tracks"]:
        if t["layer"] == layer:
            a, b = t["start"], t["end"]
            g = Point(a).buffer(t["width"] / 2, 32) if a == b else LineString([a, b]).buffer(t["width"] / 2, 32)
            out.append((t["net"], "track", g))
    for v in board["vias"]:
        out.append((v["net"], "via", Point(v["pos"]).buffer(v["dia"] / 2, 32)))
    for z in board["zones"]:
        if z.get("is_rule_area"):
            continue
        for poly in (z["filled"] or {}).get(layer, []):
            try:
                g = Polygon(poly["outer"], poly.get("holes") or [])
                if not g.is_valid:
                    g = g.buffer(0)
            except Exception:
                continue
            out.append((z["net"], f"zone {z['name']}".strip(), g))
    return out


def nearest(board, refs):
    fps = {f["ref"]: f for f in board["footprints"]}
    rows = {}
    for layer in LAYERS:
        its = items(board, layer)
        for ref in refs:
            for p in fps[ref]["pads"]:
                if not on_layer(p, layer):
                    continue
                me = pad_shape(p)
                best = (99.0, "", "")
                for net, what, g in its:
                    if net == p["net"] or (what == f"pad {ref}:{p['num']}"):
                        continue
                    if abs(g.bounds[0] - me.bounds[2]) > 12 and abs(g.bounds[2] - me.bounds[0]) > 12 and not g.bounds[0] < me.bounds[0] < g.bounds[2]:
                        continue
                    d = me.distance(g)
                    if d < best[0]:
                        best = (d, what, net)
                rows[(ref, p["num"], layer)] = {"net": p["net"], "gap_mm": round(best[0], 3), "to": best[1], "to_net": best[2],
                                                "size": p["size"], "hole": p["drill"][0]}
    return rows


def nets_within(board, refs, radius):
    """Every other net with copper within `radius` mm of a connector's pads, with its smallest gap, over all layers."""
    fps = {f["ref"]: f for f in board["footprints"]}
    out = {ref: {} for ref in refs}
    for layer in LAYERS:
        its = items(board, layer)
        for ref in refs:
            mine = {p["net"] for p in fps[ref]["pads"]}
            for p in fps[ref]["pads"]:
                if not on_layer(p, layer):
                    continue
                me = pad_shape(p)
                near = me.buffer(radius)
                for net, what, g in its:
                    if net in mine or not net or not near.intersects(g):
                        continue
                    d = round(me.distance(g), 3)
                    if net not in out[ref] or d < out[ref][net][0]:
                        out[ref][net] = (d, what, layer, p["num"])
    return out


def main():
    r2, ra, out = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), Path(sys.argv[3])
    refs = sys.argv[4:] or ["J1", "J3", "J4"]
    out.mkdir(parents=True, exist_ok=True)
    n2, na = nearest(r2, refs), nearest(ra, refs)
    fields = ["ref", "pad", "net", "layer", "round2_hole_mm", "round2_pad_mm", "round2_ring_mm", "round2_gap_mm", "round2_nearest",
              "round2_nearest_net", "revA_hole_mm", "revA_pad_mm", "revA_gap_mm", "revA_nearest", "revA_nearest_net"]
    with open(out / "conn_clearance.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for k in sorted(n2, key=lambda k: (k[0], int(k[1]) if k[1].isdigit() else 0, LAYERS.index(k[2]))):
            a, b = n2[k], na.get(k, {})
            w.writerow({"ref": k[0], "pad": k[1], "net": a["net"], "layer": k[2], "round2_hole_mm": a["hole"],
                        "round2_pad_mm": f"{a['size'][0]} x {a['size'][1]}", "round2_ring_mm": round((min(a["size"]) - a["hole"]) / 2, 3),
                        "round2_gap_mm": a["gap_mm"], "round2_nearest": a["to"], "round2_nearest_net": a["to_net"],
                        "revA_hole_mm": b.get("hole", ""), "revA_pad_mm": (f"{b['size'][0]} x {b['size'][1]}" if b else ""),
                        "revA_gap_mm": b.get("gap_mm", ""), "revA_nearest": b.get("to", ""), "revA_nearest_net": b.get("to_net", "")})
    worst = {}
    for k, a in n2.items():
        if k[0] not in worst or a["gap_mm"] < worst[k[0]][1]["gap_mm"]:
            worst[k[0]] = (k, a)
    for ref, (k, a) in sorted(worst.items()):
        b = na.get(k, {})
        print(f"{ref}: smallest gap {a['gap_mm']} mm, pad {k[1]} ({a['net']}) to {a['to']} ({a['to_net']}) on {k[2]}; rev A there: {b.get('gap_mm')}")
    with open(out / "conn_neighbors.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["ref", "other_net_within_5mm", "smallest_gap_mm", "item", "layer", "to_pad"])
        for ref, nets in nets_within(r2, refs, 5.0).items():
            print(f"{ref}: nets not on the connector with copper within 5 mm of its pads:")
            for net, (d, what, layer, num) in sorted(nets.items(), key=lambda kv: kv[1][0]):
                w.writerow([ref, net, d, what, layer, num])
                print(f"    {net:12s} {d:6.3f} mm  {what} on {layer}, to pad {num}")


if __name__ == "__main__":
    main()
