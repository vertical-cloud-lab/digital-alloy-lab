#!/usr/bin/env python3
"""A small RS-274X and Excellon reader for KiCad's output, written for this review (no code shared with the Dec 23 one).

parse_gerber(path) -> list of primitives, each a dict:
    kind   'flash' | 'draw' | 'region'
    geom   shapely geometry, mm, Gerber frame (y up)
    func   the aperture function KiCad wrote as a comment (SMDPad, ViaPad, ComponentPad, Conductor, ...), or ''
    pos    flash center, or the draw's two ends
    width  draw width (mm)
    dark   False inside %LPC% (clear polarity)
parse_drill(path) -> list of dicts: x, y, dia, func (ViaDrill, ComponentDrill), slot_to (x, y) or None
"""
import math
import re

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.validation import make_valid

QS = 16  # segments per quarter circle


def _polys(g):
    """Polygonal parts of any geometry, made valid."""
    if g.is_empty:
        return []
    if not g.is_valid:
        g = make_valid(g)
    if g.geom_type == "Polygon":
        return [g] if g.area > 0 else []
    if hasattr(g, "geoms"):
        out = []
        for x in g.geoms:
            out += _polys(x)
        return out
    return []


def _expr(s, params):
    s = s.strip()
    s = re.sub(r"\$(\d+)", lambda m: repr(float(params.get(int(m.group(1)), 0.0))), s)
    s = s.replace("x", "*").replace("X", "*")
    if not re.fullmatch(r"[0-9eE+\-*/(). ]+", s):
        raise ValueError("bad macro expression %r" % s)
    return float(eval(s, {"__builtins__": {}}, {}))


def _macro_shape(body, params):
    """Evaluate an aperture macro body (list of primitive strings) to a shapely geometry centered at 0,0."""
    add, sub = [], []
    for prim in body:
        prim = prim.strip()
        if not prim or prim.startswith("0 ") or prim == "0":
            continue
        if re.match(r"^\$\d+\s*=", prim):
            k, v = prim.split("=", 1)
            params[int(k.strip()[1:])] = _expr(v, params)
            continue
        f = [x for x in prim.split(",")]
        code = int(_expr(f[0], params))
        v = [_expr(x, params) for x in f[1:]]
        g = None
        if code == 1:  # circle: exposure, diameter, x, y[, rot]
            g = Point(v[2], v[3]).buffer(v[1] / 2, quad_segs=QS)
            if len(v) > 4 and v[4]:
                g = affinity.rotate(g, v[4], origin=(0, 0))
        elif code == 4:  # outline: exposure, n, x0, y0, ..., rot
            n = int(v[1])
            pts = [(v[2 + 2 * i], v[3 + 2 * i]) for i in range(n + 1)]
            g = unary_union(_polys(Polygon(pts)))
            rot = v[2 + 2 * (n + 1)] if len(v) > 2 + 2 * (n + 1) else 0
            if rot:
                g = affinity.rotate(g, rot, origin=(0, 0))
        elif code == 5:  # polygon: exposure, n, x, y, dia, rot
            n = int(v[1])
            pts = [(v[2] + v[4] / 2 * math.cos(2 * math.pi * i / n), v[3] + v[4] / 2 * math.sin(2 * math.pi * i / n))
                   for i in range(n)]
            g = affinity.rotate(Polygon(pts), v[5], origin=(0, 0))
        elif code == 20:  # vector line: exposure, width, x1, y1, x2, y2, rot
            g = LineString([(v[2], v[3]), (v[4], v[5])]).buffer(v[1] / 2, cap_style="flat")
            if v[6]:
                g = affinity.rotate(g, v[6], origin=(0, 0))
        elif code == 21:  # center line: exposure, w, h, cx, cy, rot
            w, h, cx, cy = v[1], v[2], v[3], v[4]
            g = Polygon([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)])
            if v[5]:
                g = affinity.rotate(g, v[5], origin=(0, 0))
        else:
            raise ValueError("macro primitive %d not handled" % code)
        (add if v[0] else sub).append(g)
    g = unary_union(add)
    if sub:
        g = g.difference(unary_union(sub))
    return g


def _std_aperture(kind, p):
    if kind == "C":
        g = Point(0, 0).buffer(p[0] / 2, quad_segs=QS)
        hole = p[1] if len(p) > 1 else 0
    elif kind == "R":
        g = Polygon([(-p[0] / 2, -p[1] / 2), (p[0] / 2, -p[1] / 2), (p[0] / 2, p[1] / 2), (-p[0] / 2, p[1] / 2)])
        hole = p[2] if len(p) > 2 else 0
    elif kind == "O":
        w, h = p[0], p[1]
        if w >= h:
            g = LineString([(-(w - h) / 2, 0), ((w - h) / 2, 0)]).buffer(h / 2, quad_segs=QS) if w > h else Point(0, 0).buffer(h / 2, quad_segs=QS)
        else:
            g = LineString([(0, -(h - w) / 2), (0, (h - w) / 2)]).buffer(w / 2, quad_segs=QS)
        hole = p[2] if len(p) > 2 else 0
    elif kind == "P":
        n = int(p[1])
        rot = p[2] if len(p) > 2 else 0
        g = Polygon([(p[0] / 2 * math.cos(2 * math.pi * i / n + math.radians(rot)),
                      p[0] / 2 * math.sin(2 * math.pi * i / n + math.radians(rot))) for i in range(n)])
        hole = p[3] if len(p) > 3 else 0
    else:
        raise ValueError(kind)
    if hole:
        g = g.difference(Point(0, 0).buffer(hole / 2, quad_segs=QS))
    return g


def parse_gerber(path):
    txt = open(path, newline="").read().replace("\r", "")
    # split into extended (%...%) blocks and plain commands
    tokens = []
    i = 0
    n = len(txt)
    while i < n:
        c = txt[i]
        if c == "%":
            j = txt.index("%", i + 1)
            tokens.append(("X", txt[i + 1:j].replace("\n", "")))
            i = j + 1
        elif c in "\n ":
            i += 1
        else:
            j = txt.index("*", i)
            tokens.append(("C", txt[i:j].replace("\n", "")))
            i = j + 1
    macros, apers, afunc = {}, {}, {}
    cur_func = ""
    fmt_dec = 6
    unit = 1.0
    prims = []
    x = y = 0.0
    aper = None
    interp = 1
    region = False
    contours, contour = [], []
    dark = True
    coord_re = re.compile(r"([XYIJ])([+-]?\d+)")

    def close_region():
        nonlocal contours, contour
        if contour:
            contours.append(contour)
        contour = []
        for c in contours:
            if len(c) >= 3:
                for pg in _polys(Polygon(c)):
                    prims.append({"kind": "region", "geom": pg, "func": cur_region_func, "pos": None, "width": 0, "dark": dark, "aper": None})
        contours = []

    cur_region_func = ""
    for kind, t in tokens:
        if kind == "X":
            for part in [p for p in t.split("*") if p][:1] if t.startswith("AM") else [p for p in t.split("*") if p]:
                if part.startswith("FS"):
                    m = re.match(r"FSLAX(\d)(\d)Y(\d)(\d)", part)
                    fmt_dec = int(m.group(2))
                elif part.startswith("MO"):
                    unit = 1.0 if part[2:4] == "MM" else 25.4
                elif part.startswith("AM"):
                    body = [p for p in t.split("*") if p]
                    macros[body[0][2:]] = body[1:]
                elif part.startswith("AD"):
                    m = re.match(r"ADD(\d+)([A-Za-z_][A-Za-z0-9_.]*)(?:,(.*))?$", part)
                    code, name, par = int(m.group(1)), m.group(2), m.group(3)
                    p = [float(v) for v in par.split("X")] if par else []
                    if name in ("C", "R", "O", "P"):
                        apers[code] = {"shape": _std_aperture(name, p), "type": name, "params": p}
                    else:
                        apers[code] = {"shape": _macro_shape(macros[name], {i + 1: v for i, v in enumerate(p)}), "type": name, "params": p}
                    afunc[code] = cur_func
                elif part.startswith("LP"):
                    dark = part[2] == "D"
                elif part.startswith("TA.AperFunction"):
                    cur_func = part.split(",", 1)[1]
                elif part.startswith("TD"):
                    cur_func = ""
            continue
        if t.startswith("G04"):
            m = re.match(r"G04 #@! TA\.AperFunction,(.*)", t)
            if m:
                cur_func = m.group(1)
            elif t.startswith("G04 #@! TD"):
                cur_func = ""
            continue
        m = re.match(r"^(G\d+)(.*)$", t)
        if m and m.group(1) in ("G01", "G02", "G03", "G1", "G2", "G3", "G36", "G37", "G74", "G75", "G54", "G70", "G71", "G90", "G91"):
            g = m.group(1)
            if g in ("G01", "G1"):
                interp = 1
            elif g in ("G02", "G2"):
                interp = 2
            elif g in ("G03", "G3"):
                interp = 3
            elif g == "G36":
                region = True
                contours, contour = [], []
                cur_region_func = cur_func
            elif g == "G37":
                close_region()
                region = False
            t = m.group(2)
            if not t:
                continue
        m = re.fullmatch(r"D(\d+)", t)
        if m and int(m.group(1)) >= 10:
            aper = int(m.group(1))
            continue
        if t.startswith("M02") or t.startswith("M00"):
            break
        m = re.search(r"D0?([123])$", t)
        op = int(m.group(1)) if m else None
        body = t[:m.start()] if m else t
        nx, ny, ci, cj = x, y, 0.0, 0.0
        for k, v in coord_re.findall(body):
            val = int(v) / (10 ** fmt_dec) * unit
            if k == "X":
                nx = val
            elif k == "Y":
                ny = val
            elif k == "I":
                ci = val
            else:
                cj = val
        if op is None:
            if body:
                op = 1  # modal D01 (deprecated but legal)
            else:
                continue
        if op == 2:
            if region:
                if contour:
                    contours.append(contour)
                contour = [(nx, ny)]
        elif op == 1:
            pts = [(x, y), (nx, ny)]
            if interp in (2, 3):
                cx, cy = x + ci, y + cj
                r = math.hypot(ci, cj)
                a0 = math.atan2(y - cy, x - cx)
                a1 = math.atan2(ny - cy, nx - cx)
                if interp == 2:
                    if a1 >= a0:
                        a1 -= 2 * math.pi
                else:
                    if a1 <= a0:
                        a1 += 2 * math.pi
                steps = max(2, int(abs(a1 - a0) / math.radians(3)))
                pts = [(cx + r * math.cos(a0 + (a1 - a0) * k / steps), cy + r * math.sin(a0 + (a1 - a0) * k / steps)) for k in range(steps + 1)]
                pts[0], pts[-1] = (x, y), (nx, ny)
            if region:
                if not contour:
                    contour = [(x, y)]
                contour += pts[1:]
            else:
                a = apers[aper]
                w = a["params"][0] if a["type"] == "C" else max(a["shape"].bounds[2] - a["shape"].bounds[0], 1e-6)
                if (x, y) == (nx, ny):
                    g = Point(x, y).buffer(w / 2, quad_segs=QS)
                else:
                    g = LineString(pts).buffer(w / 2, quad_segs=QS)
                prims.append({"kind": "draw", "geom": g, "func": afunc.get(aper, ""), "pos": [(x, y), (nx, ny)], "width": w, "dark": dark, "aper": aper})
        elif op == 3:
            a = apers[aper]
            g = affinity.translate(a["shape"], nx, ny)
            prims.append({"kind": "flash", "geom": g, "func": afunc.get(aper, ""), "pos": (nx, ny), "width": 0, "dark": dark, "aper": aper,
                          "atype": a["type"], "aparams": a["params"]})
        x, y = nx, ny
    return prims


def parse_drill(path):
    tools, hits = {}, []
    func = ""
    cur = None
    x = y = 0.0
    header = True
    scale = 1.0
    for line in open(path, newline="").read().replace("\r", "").split("\n"):
        line = line.strip()
        if not line:
            continue
        if line.startswith(";"):
            m = re.search(r"TA\.AperFunction,(.*)", line)
            if m:
                func = m.group(1)
            continue
        if line == "INCH":
            scale = 25.4
        if header:
            m = re.match(r"T(\d+)C([\d.]+)", line)
            if m:
                tools[int(m.group(1))] = {"dia": float(m.group(2)) * scale, "func": func}
                continue
            if line == "%":
                header = False
            continue
        m = re.fullmatch(r"T(\d+)", line)
        if m:
            cur = int(m.group(1))
            continue
        m = re.match(r"^(?:X(-?[\d.]+))?(?:Y(-?[\d.]+))?(?:G85(?:X(-?[\d.]+))?(?:Y(-?[\d.]+))?)?$", line)
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                x = float(m.group(1)) * scale
            if m.group(2):
                y = float(m.group(2)) * scale
            slot = None
            if "G85" in line:
                sx = float(m.group(3)) * scale if m.group(3) else x
                sy = float(m.group(4)) * scale if m.group(4) else y
                slot = (sx, sy)
            if cur:
                hits.append({"x": x, "y": y, "dia": tools[cur]["dia"], "func": tools[cur]["func"], "slot_to": slot})
    return hits
