"""How much copper do the two linear regulators have to cool into? Measured on round4/scan-controller.kicad_pcb.

U22 (78L05, SOT-89) drops +12V_L to +5V_L and U30 (AMS1117, SOT-223) drops +5V_H to +3V3_H. Their data sheets give
a power limit but the junction temperature depends on the copper their tabs sit on. This reads the board file with
its own parser and reports, for each regulator's tab pad: the filled zone polygons that contain it (layer, net,
area), the tracks and vias on its net within a few millimeters, and a junction temperature estimate.

The thermal resistances are estimates from the makers' sibling data (ST L78L: SOT-89 55 K/W on 6 cm2 of copper,
15 K/W junction to case; a SOT-89 on its pads alone is commonly quoted near 200 K/W), not from UMW's sheet, which
gives only the 400 mW limit.

Run: python regulator_copper.py     (writes out/regulator_copper.json)
"""
from __future__ import annotations

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.normpath(os.path.join(HERE, "..", "..", "..", "round4", "scan-controller.kicad_pcb"))
OUT = os.path.join(HERE, "out")


def sexp(text):
    """A minimal s-expression reader: nested lists of strings."""
    out, stack, i, n = [], [], 0, len(text)
    cur = out
    while i < n:
        ch = text[i]
        if ch == "(":
            new = []
            cur.append(new)
            stack.append(cur)
            cur = new
            i += 1
        elif ch == ")":
            cur = stack.pop()
            i += 1
        elif ch == '"':
            j = i + 1
            buf = []
            while text[j] != '"':
                if text[j] == "\\":
                    j += 1
                buf.append(text[j])
                j += 1
            cur.append("".join(buf))
            i = j + 1
        elif ch.isspace():
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()":
                j += 1
            cur.append(text[i:j])
            i = j
    return out[0]


def kids(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def kid(node, key):
    k = kids(node, key)
    return k[0] if k else None


def area(pts):
    s = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def inside(pt, pts):
    x, y = pt
    c = False
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


board = sexp(open(PCB).read())
nets = {n[1]: n[2] for n in kids(board, "net")}

# footprints: reference -> (x, y, rotation, pads)
fps = {}
for fp in kids(board, "footprint"):
    ref = None
    for p in kids(fp, "property"):
        if p[1] == "Reference":
            ref = p[2]
    at = kid(fp, "at")
    fx, fy = float(at[1]), float(at[2])
    rot = float(at[3]) if len(at) > 3 else 0.0
    pads = []
    for pad in kids(fp, "pad"):
        pa = kid(pad, "at")
        px, py = float(pa[1]), float(pa[2])
        a = math.radians(rot)
        # KiCad rotates footprints counter-clockwise on screen, with y down
        gx = fx + px * math.cos(a) + py * math.sin(a)
        gy = fy - px * math.sin(a) + py * math.cos(a)
        size = kid(pad, "size")
        net = kid(pad, "net")
        layers = kid(pad, "layers")
        # a custom pad (the SOT-89's tab) carries its extra copper as polygons: add their area
        extra = 0.0
        prim = kid(pad, "primitives")
        if prim:
            for g in kids(prim, "gr_poly"):
                extra += area([(float(q[1]), float(q[2])) for q in kids(kid(g, "pts"), "xy")])
        zc = kid(pad, "zone_connect")
        pads.append(dict(num=pad[1], kind=pad[2], x=gx, y=gy, w=float(size[1]), h=float(size[2]), extra=extra,
                         zone_connect=(zc[1] if zc else "board default"),
                         net=net[2] if net else "", layers=layers[1:] if layers else []))
    fps[ref] = dict(x=fx, y=fy, rot=rot, pads=pads, layer=kid(fp, "layer")[1])

zones = []
for z in kids(board, "zone"):
    name = kid(z, "net_name")[1]
    for fpoly in kids(z, "filled_polygon"):
        layer = kid(fpoly, "layer")[1]
        pts = [(float(p[1]), float(p[2])) for p in kids(kid(fpoly, "pts"), "xy")]
        zones.append(dict(net=name, layer=layer, pts=pts, area=area(pts)))

vias = [dict(x=float(kid(v, "at")[1]), y=float(kid(v, "at")[2]), net=nets.get(kid(v, "net")[1], "")) for v in kids(board, "via")]
segs = []
for s in kids(board, "segment"):
    a, b = kid(s, "start"), kid(s, "end")
    segs.append(dict(x1=float(a[1]), y1=float(a[2]), x2=float(b[1]), y2=float(b[2]), w=float(kid(s, "width")[1]),
                     layer=kid(s, "layer")[1], net=nets.get(kid(s, "net")[1], "")))


def report(ref, padnum, p_typ, p_max, t_air=45.0):
    fp = fps[ref]
    tabs = [p for p in fp["pads"] if p["num"] == padnum]
    net = tabs[0]["net"]
    res = dict(ref=ref, pad=padnum, net=net, pads=[(round(p["x"], 2), round(p["y"], 2), p["w"], p["h"]) for p in tabs])
    pad_area = sum(max(p["w"] * p["h"], p["extra"]) for p in tabs)
    res["zone_connect"] = [p["zone_connect"] for p in tabs]
    hit = []
    for z in zones:
        if z["net"] == net and any(inside((p["x"], p["y"]), z["pts"]) for p in tabs):
            hit.append(dict(layer=z["layer"], area_mm2=round(z["area"], 1)))
    cx = sum(p["x"] for p in tabs) / len(tabs)
    cy = sum(p["y"] for p in tabs) / len(tabs)
    near_vias = [v for v in vias if v["net"] == net and math.hypot(v["x"] - cx, v["y"] - cy) <= 4.0]
    near_tracks = [s for s in segs if s["net"] == net and min(math.hypot(s["x1"] - cx, s["y1"] - cy), math.hypot(s["x2"] - cx, s["y2"] - cy)) <= 3.0]
    res.update(tab_pad_area_mm2=round(pad_area, 2), zones_containing_tab=hit, vias_within_4mm=len(near_vias),
               tracks_within_3mm=[dict(layer=s["layer"], width=s["w"]) for s in near_tracks][:12])
    same_layer = [h for h in hit if h["layer"] == fp["layer"]]
    res["same_layer_zone_mm2"] = sum(h["area_mm2"] for h in same_layer)
    res["other_layer_zone_mm2"] = sum(h["area_mm2"] for h in hit if h["layer"] != fp["layer"])
    # junction temperature for three thermal resistances (estimates): pads only, a few cm2 of copper, a plane with vias
    res["tj"] = {f"{th} K/W": dict(typ=round(t_air + p_typ * th), worst=round(t_air + p_max * th)) for th in (200, 100, 60)}
    res["p_typ_W"], res["p_max_W"], res["air_C"] = p_typ, p_max, t_air
    return res


lim = json.load(open(os.path.join(OUT, "limits_and_timing.json")))
p78 = [r["stress"] for r in lim["limits"] if r["part"].startswith("U22") and "dissipation" in r["what"]]
p1117 = [r["stress"] for r in lim["limits"] if r["part"].startswith("U30") and "dissipation" in r["what"]]
out = dict(
    U22=report("U22", "2", p78[0], p78[1]),
    U30=report("U30", "2", p1117[0], p1117[0] * 1.6),
)
json.dump(out, open(os.path.join(OUT, "regulator_copper.json"), "w"), indent=1)
for k, r in out.items():
    print(k, "tab pad", r["pad"], "net", r["net"], "pads", r["pads"], "pad copper %.1f mm2" % r["tab_pad_area_mm2"])
    print("   zones containing the tab:", r["zones_containing_tab"], "; zone connection (2 = solid):", r["zone_connect"])
    print("   vias on that net within 4 mm:", r["vias_within_4mm"], "; tracks within 3 mm:", r["tracks_within_3mm"][:6])
    print("   P typ %.3f W, worst %.3f W; junction at %g C air:" % (r["p_typ_W"], r["p_max_W"], r["air_C"]), r["tj"])
print("zones on the board:", sorted({(z["net"], z["layer"]) for z in zones}))
