#!/usr/bin/env python3
"""RS-274X (Gerber) and Excellon readers that turn an order file into shapely geometry.

Written from the Gerber format specification for this review (round 6 order-file check); it uses no third-party
Gerber code and nothing from the repo's own check scripts. What it reads:

* format statement (FS), units (MO), polarity (LP), aperture definitions (AD: C, R, O, P and macros),
  aperture macros (AM: primitives 1, 4, 5, 20, 21, with $n variables and + - x / arithmetic),
  D01 draws (linear and G02/G03 arcs in G75 mode), D02 moves, D03 flashes, G36/G37 regions,
  attributes both as X2 commands (%TF/%TA/%TO/%TD) and as KiCad's X1 comments (G04 #@! TF...).
* Excellon drill files as KiCad writes them (decimal coordinates, METRIC/INCH, T<n>C<d>, G85 slots).

All geometry is returned in millimeters in the file's own frame (KiCad plots Y negative downward).
Every input file is treated as data only: nothing in it is evaluated as code.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import shapely

QS = 32            # segments per quarter circle for round shapes (chord error r * 3e-4)
ARC_ERR = 0.0005   # mm, largest chord error when an arc is turned into segments


def circle(x, y, d, qs=QS):
    return Point(x, y).buffer(d / 2.0, quad_segs=qs)


# ------------------------------------------------------------------------------------------------------------
# aperture macro arithmetic (no eval)
# ------------------------------------------------------------------------------------------------------------
_TOK = re.compile(r"\$\d+|\d+\.?\d*|\.\d+|[-+xX/()]")


def eval_expr(s: str, var: dict) -> float:
    toks = _TOK.findall(s.replace(" ", ""))
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else None

    def nxt():
        nonlocal pos
        t = toks[pos]
        pos += 1
        return t

    def atom():
        t = nxt()
        if t == "(":
            v = expr()
            nxt()
            return v
        if t == "-":
            return -atom()
        if t == "+":
            return atom()
        if t[0] == "$":
            return float(var.get(int(t[1:]), 0.0))
        return float(t)

    def term():
        v = atom()
        while peek() in ("x", "X", "/"):
            op = nxt()
            w = atom()
            v = v * w if op in "xX" else v / w
        return v

    def expr():
        v = term()
        while peek() in ("+", "-"):
            op = nxt()
            w = term()
            v = v + w if op == "+" else v - w
        return v

    if not toks:
        return 0.0
    return expr()


def macro_shape(prims: list[str], params: list[float]):
    """Geometry of an aperture macro at the origin."""
    var = {i + 1: p for i, p in enumerate(params)}
    shape = None
    for prim in prims:
        prim = prim.strip()
        if not prim:
            continue
        if prim[0] == "0" and (len(prim) == 1 or prim[1] in " ,"):
            continue                                     # primitive 0: comment
        if prim[0] == "$":                               # variable definition
            k, e = prim.split("=", 1)
            var[int(k[1:])] = eval_expr(e, var)
            continue
        f = [eval_expr(t, var) for t in prim.split(",")]
        code = int(round(f[0]))
        if code == 1:
            exp, d, cx, cy = f[1], f[2], f[3], f[4]
            rot = f[5] if len(f) > 5 else 0.0
            g = circle(cx, cy, d)
        elif code == 4:
            exp = f[1]
            n = int(round(f[2]))
            pts = [(f[3 + 2 * i], f[4 + 2 * i]) for i in range(n + 1)]
            rot = f[3 + 2 * (n + 1)] if len(f) > 3 + 2 * (n + 1) else 0.0
            g = Polygon(pts)
        elif code == 5:
            exp, n, cx, cy, d, rot = f[1], int(round(f[2])), f[3], f[4], f[5], f[6]
            g = Polygon([(cx + d / 2 * math.cos(2 * math.pi * i / n), cy + d / 2 * math.sin(2 * math.pi * i / n))
                         for i in range(n)])
        elif code == 20:
            exp, w, x1, y1, x2, y2, rot = f[1], f[2], f[3], f[4], f[5], f[6], f[7]
            L = math.hypot(x2 - x1, y2 - y1)
            if L < 1e-12:
                g = Polygon()
            else:
                ux, uy = (x2 - x1) / L, (y2 - y1) / L
                nx, ny = -uy * w / 2, ux * w / 2
                g = Polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)])
        elif code == 21:
            exp, w, h, cx, cy, rot = f[1], f[2], f[3], f[4], f[5], f[6]
            g = box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        else:
            raise ValueError(f"aperture macro primitive {code} not handled: {prim!r}")
        if rot:
            g = affinity.rotate(g, rot, origin=(0, 0))
        if not g.is_valid:
            g = g.buffer(0)
        if g.is_empty:
            continue
        if shape is None:
            shape = g if exp else Polygon()
        else:
            shape = shape.union(g) if exp else shape.difference(g)
    return shape if shape is not None else Polygon()


# ------------------------------------------------------------------------------------------------------------
@dataclass
class Aperture:
    code: int
    template: str                 # C, R, O, P or a macro name
    params: list
    func: str = ""                # TA.AperFunction, e.g. "SMDPad,CuDef"
    shape: object = None          # shapely geometry at the origin
    macro: bool = False

    @property
    def is_circle(self):
        return self.template == "C" and not self.macro

    @property
    def dia(self):
        return self.params[0] if self.is_circle else None


@dataclass
class Obj:
    kind: str                     # flash, draw, arc, region
    geom: object
    ap: int = 0
    func: str = ""
    dark: bool = True
    x: float = 0.0
    y: float = 0.0
    pts: tuple = ()               # draw: ((x0, y0), (x1, y1)); arc: the segment points
    line: int = 0                 # line number in the file where the object's command starts
    attrs: dict = field(default_factory=dict)   # TO.* object attributes, if the file has any


@dataclass
class GerberFile:
    path: str
    units: str = ""
    fmt: tuple = ()
    file_attrs: dict = field(default_factory=dict)
    apertures: dict = field(default_factory=dict)
    objs: list = field(default_factory=list)
    macros: dict = field(default_factory=dict)
    stats: dict = field(default_factory=dict)
    x2_commands: bool = False     # True when attributes are real X2 commands, False when G04 comments
    warnings: list = field(default_factory=list)


def _fix_region(pts, warnings, line):
    """A G36/G37 contour as a valid polygon. KiCad writes holes as cut-ins (the contour runs out to the hole and
    back along the same segment), so the ring touches itself; the shoelace area of the ring is the true area and
    is used to check the repaired polygon."""
    if len(pts) < 4:
        return Polygon()
    a = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        a += x0 * y1 - x1 * y0
    a = abs(a) / 2.0
    p = Polygon(pts)
    if p.is_valid:
        return p
    cands = []
    for fn in (lambda q: q.buffer(0), shapely.make_valid):
        try:
            g = fn(p)
            if g.geom_type == "GeometryCollection":
                g = unary_union([k for k in g.geoms if k.geom_type in ("Polygon", "MultiPolygon")])
            cands.append(g)
        except Exception:      # pragma: no cover
            pass
    best = min(cands, key=lambda g: abs(g.area - a))
    if abs(best.area - a) > max(1e-4, 1e-6 * a):
        warnings.append(f"region at line {line}: repaired area {best.area:.6f} differs from contour area {a:.6f}")
    return best


def arc_points(x0, y0, x1, y1, cx, cy, cw):
    r = math.hypot(x0 - cx, y0 - cy)
    a0 = math.atan2(y0 - cy, x0 - cx)
    a1 = math.atan2(y1 - cy, x1 - cx)
    if abs(x0 - x1) < 1e-9 and abs(y0 - y1) < 1e-9:
        sweep = -2 * math.pi if cw else 2 * math.pi
    elif cw:
        sweep = a1 - a0
        if sweep >= 0:
            sweep -= 2 * math.pi
    else:
        sweep = a1 - a0
        if sweep <= 0:
            sweep += 2 * math.pi
    if r < 1e-9:
        return [(x0, y0), (x1, y1)]
    dth = 2 * math.acos(max(-1.0, 1 - ARC_ERR / r)) if r > ARC_ERR else math.pi / 4
    n = max(2, int(math.ceil(abs(sweep) / dth)))
    pts = [(cx + r * math.cos(a0 + sweep * i / n), cy + r * math.sin(a0 + sweep * i / n)) for i in range(n + 1)]
    pts[0] = (x0, y0)
    pts[-1] = (x1, y1)
    return pts


_COORD = re.compile(r"^(G0?[123])?(?:X([+-]?\d+))?(?:Y([+-]?\d+))?(?:I([+-]?\d+))?(?:J([+-]?\d+))?(?:D0*([123]))?$")


def read_gerber(path: str, keep_geom: bool = True) -> GerberFile:
    text = open(path, "r", encoding="latin-1").read()
    gf = GerberFile(path=path)
    n = len(text)
    i = 0
    line = 1
    scale = 1e-6
    xi = yi = 0
    x = y = 0.0
    cur_ap = None
    interp = 1
    region = False
    contour: list = []
    contours: list = []
    region_line = 0
    dark = True
    ta: dict = {}
    to: dict = {}
    st = dict(flash=0, draw=0, arc=0, region=0, clear_objs=0, zero_len_draws=0)

    def set_attr(body, x2):
        # body like "TF.FileFunction,Copper,L1,Top" or "TA.AperFunction,SMDPad,CuDef" or "TD" or "TO.P,R1,1"
        if x2:
            gf.x2_commands = True
        kind = body[:2]
        rest = body[2:]
        if kind == "TD":
            name = rest.lstrip(".")
            if name:
                ta.pop(name, None)
                to.pop(name, None)
            else:
                ta.clear()
                to.clear()
            return
        name, _, val = rest.partition(",")
        if kind == "TF":
            gf.file_attrs[name] = val
        elif kind == "TA":
            ta[name] = val
        elif kind == "TO":
            to[name] = val

    def flush_contour():
        nonlocal contour
        if len(contour) >= 3:
            contours.append(contour)
        contour = []

    def emit_region():
        nonlocal contours
        flush_contour()
        for c in contours:
            if c[0] != c[-1]:
                c = c + [c[0]]
            g = _fix_region(c, gf.warnings, region_line) if keep_geom else None
            gf.objs.append(Obj("region", g, 0, ta.get(".AperFunction", ""), dark, c[0][0], c[0][1], tuple(c),
                               region_line, dict(to)))
            st["region"] += 1
            if not dark:
                st["clear_objs"] += 1
        contours = []

    while i < n:
        ch = text[i]
        if ch in "\r\n \t":
            if ch == "\n":
                line += 1
            i += 1
            continue
        if ch == "%":
            j = text.index("%", i + 1)
            block = text[i + 1:j]
            cmd_line = line
            line += block.count("\n")
            i = j + 1
            parts = [p.strip().replace("\n", "").replace("\r", "") for p in block.split("*")]
            parts = [p for p in parts if p]
            if not parts:
                continue
            head = parts[0]
            if head.startswith("FS"):
                m = re.match(r"FS([LT])([AI])X(\d)(\d)Y(\d)(\d)", head)
                gf.fmt = (m.group(1), m.group(2), int(m.group(3)), int(m.group(4)))
                scale = 10.0 ** (-int(m.group(4)))
                if m.group(1) != "L" or m.group(2) != "A":
                    gf.warnings.append(f"format {head}: only leading-zero-omitted absolute is handled")
            elif head.startswith("MO"):
                gf.units = head[2:4]
            elif head.startswith("LP"):
                dark = head[2] == "D"
            elif head.startswith("AM"):
                gf.macros[head[2:]] = parts[1:]
            elif head.startswith("AD"):
                m = re.match(r"ADD(\d+)([A-Za-z_.$][A-Za-z_.0-9$]*)(?:,(.*))?$", head)
                code = int(m.group(1))
                tmpl = m.group(2)
                params = [float(v) for v in m.group(3).split("X")] if m.group(3) else []
                ap = Aperture(code, tmpl, params, ta.get(".AperFunction", ""))
                if tmpl in gf.macros:
                    ap.macro = True
                    ap.shape = macro_shape(gf.macros[tmpl], params)
                elif tmpl == "C":
                    ap.shape = circle(0, 0, params[0]) if params[0] > 0 else Point(0, 0)
                    hole = params[1] if len(params) > 1 else 0
                elif tmpl == "R":
                    ap.shape = box(-params[0] / 2, -params[1] / 2, params[0] / 2, params[1] / 2)
                    hole = params[2] if len(params) > 2 else 0
                elif tmpl == "O":
                    w, h = params[0], params[1]
                    if w >= h:
                        ap.shape = LineString([(-(w - h) / 2, 0), ((w - h) / 2, 0)]).buffer(h / 2, quad_segs=QS)
                    else:
                        ap.shape = LineString([(0, -(h - w) / 2), (0, (h - w) / 2)]).buffer(w / 2, quad_segs=QS)
                    hole = params[2] if len(params) > 2 else 0
                elif tmpl == "P":
                    d, nv = params[0], int(params[1])
                    rot = params[2] if len(params) > 2 else 0.0
                    ap.shape = Polygon([(d / 2 * math.cos(math.radians(rot) + 2 * math.pi * k / nv),
                                         d / 2 * math.sin(math.radians(rot) + 2 * math.pi * k / nv))
                                        for k in range(nv)])
                    hole = params[3] if len(params) > 3 else 0
                else:
                    raise ValueError(f"{path}:{cmd_line}: aperture template {tmpl} not defined")
                if not ap.macro and hole:
                    ap.shape = ap.shape.difference(circle(0, 0, hole))
                    gf.warnings.append(f"aperture D{code} has a hole ({hole} mm)")
                gf.apertures[code] = ap
            elif head[:2] in ("TF", "TA", "TO", "TD"):
                set_attr(head, True)
            elif head.startswith(("IP", "OF", "SR", "LM", "LR", "LS", "AB", "IN", "LN", "AS", "MI", "SF", "IR")):
                gf.warnings.append(f"{path}:{cmd_line}: command {head[:2]} seen ({head}); not handled")
            continue
        # a function-code command up to '*'
        j = text.index("*", i)
        cmd = text[i:j].strip()
        cmd_line = line
        line += text.count("\n", i, j)
        i = j + 1
        if not cmd:
            continue
        if cmd.startswith("G04"):
            m = re.match(r"G04\s*#@!\s*(T[FAOD].*)$", cmd)
            if m:
                set_attr(m.group(1).strip(), False)
            continue
        if cmd in ("M02", "M00", "M30"):
            break
        if cmd == "G36":
            region = True
            contours = []
            contour = []
            region_line = cmd_line
            continue
        if cmd == "G37":
            emit_region()
            region = False
            continue
        if cmd in ("G74", "G75"):
            if cmd == "G74":
                gf.warnings.append(f"{path}:{cmd_line}: G74 (single-quadrant arcs) not handled")
            continue
        if cmd in ("G70", "G71", "G90", "G91", "G54", "G55"):
            if cmd in ("G70", "G91"):
                gf.warnings.append(f"{path}:{cmd_line}: {cmd} not handled")
            continue
        m = re.match(r"^(?:G54)?D(\d+)$", cmd)
        if m and int(m.group(1)) >= 10:
            cur_ap = int(m.group(1))
            continue
        m = _COORD.match(cmd)
        if not m:
            gf.warnings.append(f"{path}:{cmd_line}: command not understood: {cmd[:40]!r}")
            continue
        if m.group(1):
            interp = int(m.group(1)[-1])
        if m.group(6) is None and m.group(2) is None and m.group(3) is None:
            continue                                         # a bare G01/G02/G03
        x0, y0 = x, y
        if m.group(2) is not None:
            xi = int(m.group(2))
            x = xi * scale
        if m.group(3) is not None:
            yi = int(m.group(3))
            y = yi * scale
        io = int(m.group(4)) * scale if m.group(4) else 0.0
        jo = int(m.group(5)) * scale if m.group(5) else 0.0
        dcode = int(m.group(6)) if m.group(6) else 1   # a coordinate with no D code repeats D01 (deprecated)
        if m.group(6) is None:
            gf.warnings.append(f"{path}:{cmd_line}: coordinate without D code (taken as D01)")
        if dcode == 2:
            if region:
                flush_contour()
                contour = [(x, y)]
            continue
        if dcode == 3:
            ap = gf.apertures[cur_ap]
            g = affinity.translate(ap.shape, x, y) if keep_geom else None
            gf.objs.append(Obj("flash", g, cur_ap, ap.func, dark, x, y, (), cmd_line, dict(to)))
            st["flash"] += 1
            if not dark:
                st["clear_objs"] += 1
            continue
        # D01
        if interp == 1:
            seg = [(x0, y0), (x, y)]
        else:
            seg = arc_points(x0, y0, x, y, x0 + io, y0 + jo, interp == 2)
        if region:
            if not contour:
                contour = [(x0, y0)]
            contour.extend(seg[1:])
            continue
        ap = gf.apertures[cur_ap]
        kind = "draw" if interp == 1 else "arc"
        if keep_geom:
            if ap.is_circle:
                if math.hypot(x - x0, y - y0) < 1e-9 and interp == 1:
                    g = circle(x, y, ap.params[0])
                    st["zero_len_draws"] += 1
                else:
                    g = LineString(seg).buffer(ap.params[0] / 2, quad_segs=16)
            else:
                g = unary_union([affinity.translate(ap.shape, px, py) for px, py in seg]).convex_hull
                gf.warnings.append(f"{path}:{cmd_line}: draw with a non-round aperture D{cur_ap}")
        else:
            g = None
        gf.objs.append(Obj(kind, g, cur_ap, ap.func or ta.get(".AperFunction", ""), dark, x, y, tuple(seg),
                           cmd_line, dict(to)))
        st[kind] += 1
        if not dark:
            st["clear_objs"] += 1
    gf.stats = st
    return gf


# ------------------------------------------------------------------------------------------------------------
@dataclass
class Hit:
    x: float
    y: float
    d: float
    tool: int
    func: str = ""
    plated: bool = True
    slot_to: tuple | None = None
    line: int = 0

    @property
    def geom(self):
        if self.slot_to:
            return LineString([(self.x, self.y), self.slot_to]).buffer(self.d / 2, quad_segs=QS)
        return circle(self.x, self.y, self.d)


@dataclass
class DrillFile:
    path: str
    units: str = ""
    tools: dict = field(default_factory=dict)
    hits: list = field(default_factory=list)
    file_function: str = ""
    header: list = field(default_factory=list)
    warnings: list = field(default_factory=list)


def read_excellon(path: str, plated: bool | None = None) -> DrillFile:
    df = DrillFile(path=path)
    header = False
    scale = 1.0
    cur = None
    func = ""
    x = y = 0.0
    routing = False
    route_start = None
    for ln, raw in enumerate(open(path, "r", encoding="latin-1"), 1):
        s = raw.strip()
        if not s:
            continue
        if s.startswith(";"):
            m = re.match(r";\s*#@!\s*TA\.AperFunction,(.*)", s)
            if m:
                func = m.group(1)
            m = re.match(r";\s*#@!\s*TF\.FileFunction,(.*)", s)
            if m:
                df.file_function = m.group(1)
            df.header.append(s)
            continue
        if s == "M48":
            header = True
            continue
        if s in ("%", "M95"):
            header = False
            continue
        if s.startswith("METRIC"):
            df.units = "mm"
            scale = 1.0
            df.header.append(s)
            continue
        if s.startswith("INCH"):
            df.units = "inch"
            scale = 25.4
            df.header.append(s)
            continue
        m = re.match(r"^T(\d+)C([\d.]+)", s)
        if m:
            df.tools[int(m.group(1))] = dict(d=float(m.group(2)) * scale, func=func, hits=0)
            func = ""
            continue
        if header:
            df.header.append(s)
            continue
        m = re.match(r"^T(\d+)$", s)
        if m:
            cur = int(m.group(1))
            continue
        if s in ("G90", "G05", "M30", "G81", "M00"):
            continue
        if s.startswith("G00"):          # rout mode move
            m = re.match(r"G00X([-+\d.]+)Y([-+\d.]+)", s)
            x, y = float(m.group(1)) * scale, float(m.group(2)) * scale
            routing = True
            continue
        if s == "M15":
            route_start = (x, y)
            continue
        if s == "M16":
            route_start = None
            continue
        if s.startswith("G01") and routing:
            m = re.match(r"G01X([-+\d.]+)Y([-+\d.]+)", s)
            nx, ny = float(m.group(1)) * scale, float(m.group(2)) * scale
            t = df.tools[cur]
            is_pl = plated if plated is not None else "NonPlated" not in df.file_function
            df.hits.append(Hit(x, y, t["d"], cur, t["func"], is_pl, (nx, ny), ln))
            t["hits"] += 1
            x, y = nx, ny
            continue
        m = re.match(r"^(?:X([-+\d.]+))?(?:Y([-+\d.]+))?(?:G85(?:X([-+\d.]+))?(?:Y([-+\d.]+))?)?$", s)
        if m and (m.group(1) or m.group(2)):
            for v in (m.group(1), m.group(2)):
                if v and "." not in v:
                    df.warnings.append(f"{path}:{ln}: coordinate without a decimal point ({s}); format assumed decimal")
            if m.group(1):
                x = float(m.group(1)) * scale
            if m.group(2):
                y = float(m.group(2)) * scale
            t = df.tools[cur]
            is_pl = plated if plated is not None else "NonPlated" not in df.file_function
            slot = None
            if "G85" in s:
                sx = float(m.group(3)) * scale if m.group(3) else x
                sy = float(m.group(4)) * scale if m.group(4) else y
                slot = (sx, sy)
            df.hits.append(Hit(x, y, t["d"], cur, t["func"], is_pl, slot, ln))
            t["hits"] += 1
            continue
        df.warnings.append(f"{path}:{ln}: line not understood: {s[:40]!r}")
    return df


class UnionFind:
    def __init__(self, n=0):
        self.p = list(range(n))

    def add(self):
        self.p.append(len(self.p))
        return len(self.p) - 1

    def find(self, a):
        p = self.p
        r = a
        while p[r] != r:
            r = p[r]
        while p[a] != r:
            p[a], a = r, p[a]
        return r

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if ra < rb:
                self.p[rb] = ra
            else:
                self.p[ra] = rb
            return True
        return False
