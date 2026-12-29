"""Dump a KiCad 9 board file to JSON with this review's own reader (sexp.py): footprints, pads (absolute positions),
tracks, vias, zones (outline and filled polygons), board-edge graphics and texts.

    python3 board_dump.py BOARD.kicad_pcb OUT.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sexp import parse, kid, kids  # noqa: E402


def f(x):
    return float(x)


def rot(x, y, deg):
    """KiCad's convention: positive angles turn counter-clockwise on screen, with y pointing down."""
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def pts(node):
    out = []
    p = kid(node, "pts")
    if p is None:
        return out
    for c in p[1:]:
        if isinstance(c, list) and c[0] == "xy":
            out.append([f(c[1]), f(c[2])])
        elif isinstance(c, list) and c[0] == "arc":
            s, m, e = kid(c, "start"), kid(c, "mid"), kid(c, "end")
            out.append({"arc": [[f(s[1]), f(s[2])], [f(m[1]), f(m[2])], [f(e[1]), f(e[2])]]})
    return out


def graphic(g, fx=0.0, fy=0.0, frot=0.0, local=False):
    kind = g[0]
    d = {"kind": kind, "layer": (kid(g, "layer") or [None, None])[1]}
    st = kid(g, "stroke")
    if st is not None:
        w = kid(st, "width")
        d["width"] = f(w[1]) if w else 0.0
    fill = kid(g, "fill")
    if fill is not None:
        d["fill"] = fill[1] if len(fill) > 1 and not isinstance(fill[1], list) else (kid(fill, "type") or [0, "none"])[1]

    def tr(p):
        if not local:
            return [f(p[1]), f(p[2])]
        x, y = rot(f(p[1]), f(p[2]), frot)
        return [fx + x, fy + y]
    for key in ("start", "mid", "end", "center"):
        k = kid(g, key)
        if k is not None:
            d[key] = tr(k)
    if kid(g, "pts") is not None:
        pl = []
        for c in kid(g, "pts")[1:]:
            if isinstance(c, list) and c[0] == "xy":
                pl.append(tr(c))
            elif isinstance(c, list) and c[0] == "arc":
                pl.append({"arc": [tr(kid(c, "start")), tr(kid(c, "mid")), tr(kid(c, "end"))]})
        d["pts"] = pl
    return d


def dump(path):
    root = parse(Path(path).read_text())
    assert root[0] == "kicad_pcb"
    out = {"file": str(path), "version": kid(root, "version")[1], "generator_version": (kid(root, "generator_version") or [0, ""])[1]}
    gen = kid(root, "general")
    out["thickness"] = f(kid(gen, "thickness")[1]) if gen and kid(gen, "thickness") else None
    out["layers"] = [[c[0], c[1], c[2]] for c in kid(root, "layers")[1:]]
    setup = kid(root, "setup")
    out["setup"] = {}
    if setup:
        for key in ("pad_to_mask_clearance", "solder_mask_min_width", "pad_to_paste_clearance", "pad_to_paste_clearance_ratio",
                    "allow_soldermask_bridges_in_footprints"):
            k = kid(setup, key)
            if k:
                out["setup"][key] = k[1]
        su = kid(setup, "stackup")
        if su:
            layers = []
            for L in kids(su, "layer"):
                e = {"name": L[1]}
                for c in L[2:]:
                    if isinstance(c, list) and len(c) > 1 and not isinstance(c[1], list):
                        e[c[0]] = c[1]
                layers.append(e)
            out["setup"]["stackup"] = layers
            for key in ("copper_finish", "dielectric_constraints"):
                k = kid(su, key)
                if k:
                    out["setup"][key] = k[1]
    out["nets"] = {int(n[1]): n[2] for n in kids(root, "net")}
    fps = []
    for fp in kids(root, "footprint"):
        at = kid(fp, "at")
        fx, fy = f(at[1]), f(at[2])
        frot = f(at[3]) if len(at) > 3 else 0.0
        props = {p[1]: p[2] for p in kids(fp, "property")}
        attr = kid(fp, "attr") or ["attr"]
        d = {"lib": fp[1], "ref": props.get("Reference", ""), "value": props.get("Value", ""), "x": fx, "y": fy, "rot": frot,
             "layer": kid(fp, "layer")[1], "attr": [a for a in attr[1:] if not isinstance(a, list)],
             "dnp": any(a == "dnp" for a in attr[1:]), "props": {k: v for k, v in props.items()},
             "locked": kid(fp, "locked") is not None, "pads": [], "graphics": [], "texts": [], "models": []}
        for key in ("solder_mask_margin", "solder_paste_margin", "solder_paste_margin_ratio", "clearance"):
            k = kid(fp, key)
            if k:
                d[key] = f(k[1])
        for p in kids(fp, "property"):
            pa = kid(p, "at")
            eff = kid(p, "effects")
            font = kid(eff, "font") if eff else None
            size = kid(font, "size") if font else None
            th = kid(font, "thickness") if font else None
            x, y = rot(f(pa[1]), f(pa[2]), frot) if pa else (0.0, 0.0)
            hide = kid(p, "hide")
            d["texts"].append({"prop": p[1], "text": p[2], "x": fx + x, "y": fy + y, "rot": f(pa[3]) if pa and len(pa) > 3 else 0.0,
                               "layer": (kid(p, "layer") or [0, None])[1], "h": f(size[1]) if size else None,
                               "w": f(size[2]) if size else None, "thickness": f(th[1]) if th else None,
                               "hidden": bool(hide and (len(hide) == 1 or hide[1] == "yes")),
                               "unlocked": kid(p, "unlocked") is not None})
        for pad in kids(fp, "pad"):
            pa = kid(pad, "at")
            lx, ly = f(pa[1]), f(pa[2])
            prot = f(pa[3]) if len(pa) > 3 else 0.0
            x, y = rot(lx, ly, frot)
            sz = kid(pad, "size")
            dr = kid(pad, "drill")
            net = kid(pad, "net")
            e = {"num": pad[1], "type": pad[2], "shape": pad[3], "lx": lx, "ly": ly, "x": fx + x, "y": fy + y, "rot": prot,
                 "w": f(sz[1]), "h": f(sz[2]), "layers": [str(s) for s in kid(pad, "layers")[1:]],
                 "net": net[2] if net else "", "pinfunction": (kid(pad, "pinfunction") or [0, ""])[1],
                 "pintype": (kid(pad, "pintype") or [0, ""])[1]}
            if dr:
                vals = [c for c in dr[1:] if not isinstance(c, list)]
                if vals and vals[0] == "oval":
                    e["drill"] = [f(vals[1]), f(vals[2]) if len(vals) > 2 else f(vals[1])]
                    e["drill_oval"] = True
                elif vals:
                    e["drill"] = [f(vals[0]), f(vals[0])]
                off = kid(dr, "offset")
                if off:
                    e["drill_offset"] = [f(off[1]), f(off[2])]
            for key in ("roundrect_rratio", "solder_mask_margin", "solder_paste_margin", "solder_paste_margin_ratio", "clearance",
                        "thermal_bridge_width", "thermal_gap", "zone_connect", "die_length"):
                k = kid(pad, key)
                if k:
                    e[key] = f(k[1])
            ch = kid(pad, "chamfer_ratio")
            if ch:
                e["chamfer_ratio"] = f(ch[1])
                e["chamfer"] = [c for c in (kid(pad, "chamfer") or [0])[1:]]
            prim = kid(pad, "primitives")
            if prim:
                e["primitives"] = [graphic(g) for g in prim[1:] if isinstance(g, list) and g[0].startswith("gr_")]
            opt = kid(pad, "options")
            if opt:
                e["options"] = {c[0]: c[1] for c in opt[1:] if isinstance(c, list)}
            if kid(pad, "remove_unused_layers") is not None:
                e["remove_unused_layers"] = True
            d["pads"].append(e)
        for g in fp:
            if isinstance(g, list) and g and g[0] in ("fp_line", "fp_rect", "fp_circle", "fp_arc", "fp_poly"):
                d["graphics"].append(graphic(g, fx, fy, frot, local=True))
            elif isinstance(g, list) and g and g[0] == "fp_text":
                pa = kid(g, "at")
                x, y = rot(f(pa[1]), f(pa[2]), frot)
                eff = kid(g, "effects")
                font = kid(eff, "font") if eff else None
                size = kid(font, "size") if font else None
                th = kid(font, "thickness") if font else None
                d["texts"].append({"prop": "fp_text:" + g[1], "text": g[2], "x": fx + x, "y": fy + y,
                                   "rot": f(pa[3]) if len(pa) > 3 else 0.0, "layer": (kid(g, "layer") or [0, None])[1],
                                   "h": f(size[1]) if size else None, "w": f(size[2]) if size else None,
                                   "thickness": f(th[1]) if th else None, "hidden": kid(g, "hide") is not None})
            elif isinstance(g, list) and g and g[0] == "model":
                d["models"].append(g[1])
        fps.append(d)
    out["footprints"] = fps
    segs, arcs, vias = [], [], []
    for s in kids(root, "segment"):
        a, b = kid(s, "start"), kid(s, "end")
        segs.append({"x1": f(a[1]), "y1": f(a[2]), "x2": f(b[1]), "y2": f(b[2]), "w": f(kid(s, "width")[1]),
                     "layer": kid(s, "layer")[1], "net": int(kid(s, "net")[1])})
    for s in kids(root, "arc"):
        a, m, b = kid(s, "start"), kid(s, "mid"), kid(s, "end")
        arcs.append({"start": [f(a[1]), f(a[2])], "mid": [f(m[1]), f(m[2])], "end": [f(b[1]), f(b[2])],
                     "w": f(kid(s, "width")[1]), "layer": kid(s, "layer")[1], "net": int(kid(s, "net")[1])})
    for v in kids(root, "via"):
        a = kid(v, "at")
        e = {"x": f(a[1]), "y": f(a[2]), "size": f(kid(v, "size")[1]), "drill": f(kid(v, "drill")[1]),
             "layers": [str(s) for s in kid(v, "layers")[1:]], "net": int(kid(v, "net")[1]),
             "type": v[1] if len(v) > 1 and not isinstance(v[1], list) else "through",
             "locked": kid(v, "locked") is not None}
        ten = kid(v, "tenting")
        if ten:
            e["tenting"] = [c for c in ten[1:] if not isinstance(c, list)] + [[c[0], c[1]] for c in ten[1:] if isinstance(c, list)]
        for key in ("remove_unused_layers", "keep_end_layers", "free"):
            if kid(v, key) is not None:
                e[key] = True
        vias.append(e)
    out["segments"], out["arcs"], out["vias"] = segs, arcs, vias
    zones = []
    for z in kids(root, "zone"):
        e = {"net": int(kid(z, "net")[1]), "net_name": kid(z, "net_name")[1], "name": (kid(z, "name") or [0, ""])[1],
             "layers": [str(s) for s in (kid(z, "layers") or kid(z, "layer"))[1:]],
             "priority": int((kid(z, "priority") or [0, 0])[1])}
        cp = kid(z, "connect_pads")
        if cp:
            e["connect_pads"] = [c for c in cp[1:] if not isinstance(c, list)]
            cl = kid(cp, "clearance")
            if cl:
                e["clearance"] = f(cl[1])
        mt = kid(z, "min_thickness")
        if mt:
            e["min_thickness"] = f(mt[1])
        fl = kid(z, "fill")
        if fl:
            e["fill"] = {c[0]: (c[1] if len(c) > 1 else True) for c in fl[1:] if isinstance(c, list)}
            e["filled"] = "yes" in [c for c in fl[1:] if not isinstance(c, list)]
        ko = kid(z, "keepout")
        if ko:
            e["keepout"] = {c[0]: c[1] for c in ko[1:] if isinstance(c, list)}
        pl = kid(z, "polygon")
        e["outline"] = pts(pl) if pl else []
        e["fills"] = []
        for fp_ in kids(z, "filled_polygon"):
            e["fills"].append({"layer": kid(fp_, "layer")[1], "island": kid(fp_, "island") is not None, "pts": pts(fp_)})
        zones.append(e)
    out["zones"] = zones
    out["graphics"] = [graphic(g) for g in root if isinstance(g, list) and g and g[0] in
                       ("gr_line", "gr_rect", "gr_circle", "gr_arc", "gr_poly", "gr_curve")]
    texts = []
    for g in kids(root, "gr_text"):
        pa = kid(g, "at")
        eff = kid(g, "effects")
        font = kid(eff, "font") if eff else None
        size = kid(font, "size") if font else None
        th = kid(font, "thickness") if font else None
        just = kid(eff, "justify") if eff else None
        texts.append({"text": g[1], "x": f(pa[1]), "y": f(pa[2]), "rot": f(pa[3]) if len(pa) > 3 else 0.0,
                      "layer": kid(g, "layer")[1], "h": f(size[1]) if size else None, "w": f(size[2]) if size else None,
                      "thickness": f(th[1]) if th else None, "justify": just[1:] if just else []})
    out["texts"] = texts
    return out


if __name__ == "__main__":
    d = dump(sys.argv[1])
    Path(sys.argv[2]).write_text(json.dumps(d))
    print(f"{sys.argv[1]}: {len(d['footprints'])} footprints, {sum(len(x['pads']) for x in d['footprints'])} pads, "
          f"{len(d['segments'])} segments, {len(d['arcs'])} arcs, {len(d['vias'])} vias, {len(d['zones'])} zones, "
          f"{len(d['nets'])} nets, {len(d['texts'])} board texts")
