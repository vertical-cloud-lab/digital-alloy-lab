"""Copper geometry of a board_dump.py JSON as shapely shapes, per layer and net (this review's own code).

copper(dump) -> {layer: {net_name: [shapely geometry, ...]}} for pads, tracks, vias and zone fills.
"""
from __future__ import annotations

import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

CU = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]


def rot(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def pad_shape(p):
    """Pad copper as a shapely polygon in board coordinates."""
    w, h = p["w"], p["h"]
    s = p["shape"]
    if s == "circle":
        g = Point(0, 0).buffer(w / 2, 32)
    elif s == "oval":
        r = min(w, h) / 2
        if w >= h:
            g = LineString([(-(w / 2 - r), 0), (w / 2 - r, 0)]).buffer(r, 16)
        else:
            g = LineString([(0, -(h / 2 - r)), (0, h / 2 - r)]).buffer(r, 16)
    elif s == "roundrect":
        r = min(w, h) * p.get("roundrect_rratio", 0.25)
        g = box(-w / 2 + r, -h / 2 + r, w / 2 - r, h / 2 - r).buffer(r, 8) if r > 0 else box(-w / 2, -h / 2, w / 2, h / 2)
    elif s == "custom":
        parts = [box(-w / 2, -h / 2, w / 2, h / 2)] if p.get("options", {}).get("anchor") == "rect" else [Point(0, 0).buffer(w / 2, 32)]
        for prim in p.get("primitives", []):
            if prim["kind"] == "gr_poly":
                pts = [q for q in prim["pts"] if isinstance(q, list)]
                poly = Polygon(pts)
                if prim.get("width", 0) > 0:
                    poly = poly.buffer(prim["width"] / 2)
                parts.append(poly if poly.is_valid else poly.buffer(0))
            elif prim["kind"] == "gr_rect":
                parts.append(box(*prim["start"], *prim["end"]))
            elif prim["kind"] == "gr_circle":
                c, e = prim["center"], prim["end"]
                parts.append(Point(c).buffer(math.dist(c, e) + prim.get("width", 0) / 2, 32))
            elif prim["kind"] == "gr_line":
                parts.append(LineString([prim["start"], prim["end"]]).buffer(max(prim.get("width", 0), 0.01) / 2))
        g = unary_union(parts)
    else:  # rect, trapezoid treated as rect
        g = box(-w / 2, -h / 2, w / 2, h / 2)
    # pad rotation in the file is absolute; KiCad's positive angle is counter-clockwise on screen (y down)
    g = affinity.rotate(g, -p["rot"], origin=(0, 0))
    return affinity.translate(g, p["x"], p["y"])


def pad_layers(p):
    out = []
    for L in p["layers"]:
        if L == "*.Cu":
            out += CU
        elif L == "F&B.Cu":
            out += ["F.Cu", "B.Cu"]
        elif L in CU:
            out.append(L)
    return out


def copper(d, zones=True):
    out = {L: {} for L in CU}
    nets = {int(k): v for k, v in d["nets"].items()}

    def add(layer, net, g, kind, ref=None):
        out[layer].setdefault(net, []).append((g, kind, ref))
    for f in d["footprints"]:
        for p in f["pads"]:
            layers = pad_layers(p)
            if not layers:
                continue
            g = pad_shape(p)
            for L in layers:
                add(L, p["net"], g, "pad", f"{f['ref']}.{p['num']}")
    for s in d["segments"]:
        g = LineString([(s["x1"], s["y1"]), (s["x2"], s["y2"])]).buffer(s["w"] / 2, 8)
        add(s["layer"], nets[s["net"]], g, "track")
    for v in d["vias"]:
        g = Point(v["x"], v["y"]).buffer(v["size"] / 2, 16)
        for L in CU:
            add(L, nets[v["net"]], g, "via")
    if zones:
        for z in d["zones"]:
            if z.get("keepout"):
                continue
            for fl in z["fills"]:
                pts = [q for q in fl["pts"] if isinstance(q, list)]
                if len(pts) >= 3:
                    g = Polygon(pts)
                    add(fl["layer"], z["net_name"], g if g.is_valid else g.buffer(0), "zone", z["name"])
    return out


def drills(d):
    """[(x, y, diameter or (w, h), plated, what)]"""
    out = []
    for f in d["footprints"]:
        for p in f["pads"]:
            if "drill" in p:
                out.append((p["x"], p["y"], p["drill"], p["type"] == "thru_hole", f"{f['ref']}.{p['num']}"))
    for v in d["vias"]:
        out.append((v["x"], v["y"], [v["drill"], v["drill"]], True, "via"))
    return out
