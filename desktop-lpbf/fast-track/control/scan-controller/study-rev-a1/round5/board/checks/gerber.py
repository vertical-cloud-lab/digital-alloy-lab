#!/usr/bin/env python3
"""Round 5 board review: a small RS-274X (Gerber) and Excellon reader, written for this review.

It reads what KiCad 9 writes: FS/MO, standard apertures (C, R, O, P), aperture macros (primitives
1, 4, 5, 20, 21 with $n expressions), D01/D02/D03, G01/G02/G03 with G75 arcs, G36/G37 regions,
LPD/LPC.  Everything becomes shapely geometry in millimeters, in the Gerber's own frame (+Y up).

Nothing here comes from the repository's earlier check scripts.
"""
import math
import re

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ARC_STEP = math.radians(6)


def _expr(s, params):
    """Evaluate a macro expression such as '$1+$1' or '$2x0.5'."""
    s = s.strip()

    def sub(m):
        i = int(m.group(1))
        return repr(params[i - 1]) if i - 1 < len(params) else '0'
    s = re.sub(r'\$(\d+)', sub, s)
    s = s.replace('x', '*').replace('X', '*')
    if not re.fullmatch(r'[0-9eE+\-*/(). ]+', s):
        raise ValueError('macro expression: ' + s)
    return float(eval(s, {'__builtins__': {}}, {}))


def _rot(g, deg):
    return affinity.rotate(g, deg, origin=(0, 0)) if deg else g


def _macro_shape(prims, params):
    dark, clear = [], []
    params = list(params)
    for p in prims:
        p = p.strip()
        if not p or p.startswith('0'):
            continue
        m = re.fullmatch(r'\$(\d+)=(.*)', p)
        if m:                                   # variable definition
            i = int(m.group(1))
            while len(params) < i:
                params.append(0.0)
            params[i - 1] = _expr(m.group(2), params)
            continue
        f = p.split(',')
        code = int(f[0])
        v = [_expr(x, params) for x in f[1:]]
        if code == 1:                           # circle: exposure, diameter, cx, cy [, rot]
            g = Point(v[2], v[3]).buffer(v[1] / 2, quad_segs=16)
            g = _rot(g, v[4] if len(v) > 4 else 0)
        elif code == 4:                         # outline: exposure, n, x0, y0, ... xn, yn, rot
            n = int(v[1])
            pts = [(v[2 + 2 * i], v[3 + 2 * i]) for i in range(n + 1)]
            g = _rot(Polygon(pts).buffer(0), v[2 + 2 * (n + 1)] if len(v) > 2 + 2 * (n + 1) else 0)
        elif code == 5:                         # polygon: exposure, nverts, cx, cy, diameter, rot
            n = int(v[1])
            pts = [(v[2] + v[4] / 2 * math.cos(2 * math.pi * i / n), v[3] + v[4] / 2 * math.sin(2 * math.pi * i / n)) for i in range(n)]
            g = _rot(Polygon(pts), v[5] if len(v) > 5 else 0)
        elif code == 20:                        # vector line: exposure, width, x1, y1, x2, y2, rot
            g = LineString([(v[2], v[3]), (v[4], v[5])]).buffer(v[1] / 2, cap_style='flat')
            g = _rot(g, v[6] if len(v) > 6 else 0)
        elif code == 21:                        # center line: exposure, w, h, cx, cy, rot
            g = box(v[3] - v[1] / 2, v[4] - v[2] / 2, v[3] + v[1] / 2, v[4] + v[2] / 2)
            g = _rot(g, v[5] if len(v) > 5 else 0)
        else:
            raise ValueError('macro primitive %d not handled' % code)
        (dark if v[0] >= 0.5 else clear).append(g)
    g = unary_union(dark)
    if clear:
        g = g.difference(unary_union(clear))
    return g


class Gerber:
    def __init__(self, path):
        self.path = path
        self.macros = {}
        self.ap = {}            # code -> dict(kind, params, shape)
        self.objs = []          # (dark: bool, kind: 'flash'|'draw'|'region', geom, aperture code, (x, y))
        self.attrs = {}
        self._parse(open(path).read())

    # ---- apertures
    def _define(self, code, name, params):
        v = [float(x) for x in params.split('X')] if params else []
        if name == 'C':
            shape = Point(0, 0).buffer(v[0] / 2, quad_segs=16)
        elif name == 'R':
            shape = box(-v[0] / 2, -v[1] / 2, v[0] / 2, v[1] / 2)
        elif name == 'O':
            w, h = v[0], v[1]
            if abs(w - h) < 1e-9:
                shape = Point(0, 0).buffer(w / 2, quad_segs=16)
            elif w > h:
                shape = LineString([(-(w - h) / 2, 0), ((w - h) / 2, 0)]).buffer(h / 2, quad_segs=16)
            else:
                shape = LineString([(0, -(h - w) / 2), (0, (h - w) / 2)]).buffer(w / 2, quad_segs=16)
        elif name == 'P':
            n = int(v[1])
            rot = math.radians(v[2]) if len(v) > 2 else 0
            shape = Polygon([(v[0] / 2 * math.cos(rot + 2 * math.pi * i / n), v[0] / 2 * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)])
        else:
            shape = _macro_shape(self.macros[name], v)
        self.ap[code] = dict(kind=name, params=v, shape=shape)

    # ---- parser
    def _parse(self, txt):
        scale = 1e-6
        x = y = 0.0
        interp = 1          # 1 linear, 2 cw, 3 ccw
        cur = None
        dark = True
        in_region = False
        contour = []
        region_polys = []

        def close_contour():
            nonlocal contour
            if len(contour) >= 3:
                region_polys.append(Polygon(contour))
            contour = []

        def arc_pts(x0, y0, x1, y1, i, j, cw):
            cx, cy = x0 + i, y0 + j
            r = math.hypot(i, j)
            a0 = math.atan2(y0 - cy, x0 - cx)
            a1 = math.atan2(y1 - cy, x1 - cx)
            if cw:
                if a1 >= a0 - 1e-12:
                    a1 -= 2 * math.pi
            else:
                if a1 <= a0 + 1e-12:
                    a1 += 2 * math.pi
            n = max(2, int(abs(a1 - a0) / ARC_STEP) + 1)
            return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(1, n)] + [(x1, y1)]

        for m in re.finditer(r'%(.*?)%|([^%*]+)\*', txt, flags=re.S):
            ext, cmd = m.group(1), m.group(2)
            if ext is not None:
                parts = [p.strip() for p in ext.split('*') if p.strip()]
                if not parts:
                    continue
                h = parts[0]
                if h.startswith('FS'):
                    mm = re.match(r'FSLAX(\d)(\d)Y(\d)(\d)', h)
                    scale = 10.0 ** (-int(mm.group(2)))
                elif h.startswith('MO'):
                    assert h == 'MOMM', h
                elif h.startswith('LP'):
                    dark = (h == 'LPD')
                elif h.startswith('AM'):
                    self.macros[h[2:]] = [p.replace('\n', '') for p in parts[1:]]
                elif h.startswith('AD'):
                    for p in parts:
                        mm = re.match(r'ADD(\d+)([A-Za-z_][A-Za-z0-9_.]*)(?:,(.*))?$', p.replace('\n', ''))
                        self._define(int(mm.group(1)), mm.group(2), mm.group(3))
                elif h[:2] in ('TF', 'TA', 'TO', 'TD', 'IN', 'IP', 'OF', 'SR', 'LN', 'AS', 'MI', 'SF', 'IR'):
                    if h[:2] in ('SR', 'MI', 'SF', 'IR', 'AS') and h not in ('SRX1Y1I0J0', 'IPPOS'):
                        raise ValueError('not handled: ' + h)
                else:
                    raise ValueError('extended command not handled: ' + h)
                continue
            c = cmd.strip().replace('\n', '')
            if not c:
                continue
            if c.startswith('G04'):
                mm = re.match(r'G04 #@! (TF|TA|TO)\.([^,]*),?(.*)', c)
                if mm and mm.group(1) == 'TF':
                    self.attrs[mm.group(2)] = mm.group(3)
                continue
            if c in ('M02', 'M00'):
                break
            # leading G codes
            while True:
                mm = re.match(r'G0?(\d{1,2})(.*)', c)
                if not mm:
                    break
                g = int(mm.group(1))
                c = mm.group(2)
                if g in (1, 2, 3):
                    interp = g
                elif g == 36:
                    in_region = True
                    contour = []
                    region_polys.clear()
                elif g == 37:
                    close_contour()
                    if region_polys:
                        # KiCad writes one contour per region; holes are separate cut-in contours
                        geom = region_polys[0] if len(region_polys) == 1 else unary_union([p.buffer(0) for p in region_polys])
                        self.objs.append((dark, 'region', geom.buffer(0), None, None))
                    in_region = False
                elif g in (74, 75, 70, 71, 90, 91, 54, 55):
                    if g == 74:
                        raise ValueError('G74 single-quadrant arcs not handled')
                else:
                    raise ValueError('G%d not handled' % g)
            if not c:
                continue
            mm = re.fullmatch(r'D(\d+)', c)
            if mm and int(mm.group(1)) >= 10:
                cur = int(mm.group(1))
                continue
            mm = re.fullmatch(r'(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?(?:D0?([123]))?', c)
            if not mm:
                raise ValueError('command not handled: ' + c[:40])
            nx = int(mm.group(1)) * scale if mm.group(1) is not None else x
            ny = int(mm.group(2)) * scale if mm.group(2) is not None else y
            i = int(mm.group(3)) * scale if mm.group(3) is not None else 0.0
            j = int(mm.group(4)) * scale if mm.group(4) is not None else 0.0
            d = int(mm.group(5)) if mm.group(5) else 1
            if d == 2:
                if in_region:
                    close_contour()
                    contour = [(nx, ny)]
            elif d == 1:
                pts = [(nx, ny)] if interp == 1 else arc_pts(x, y, nx, ny, i, j, interp == 2)
                if in_region:
                    if not contour:
                        contour = [(x, y)]
                    contour.extend(pts)
                else:
                    a = self.ap[cur]
                    assert a['kind'] == 'C', 'draw with non-circular aperture D%d' % cur
                    w = a['params'][0]
                    line = [(x, y)] + pts
                    if w <= 0:
                        geom = LineString(line)
                    elif len(line) == 2 and line[0] == line[1]:
                        geom = Point(line[0]).buffer(w / 2, quad_segs=12)
                    else:
                        geom = LineString(line).buffer(w / 2, quad_segs=12)
                    self.objs.append((dark, 'draw', geom, cur, (x, y, nx, ny)))
            elif d == 3:
                a = self.ap[cur]
                self.objs.append((dark, 'flash', affinity.translate(a['shape'], nx, ny), cur, (nx, ny)))
            x, y = nx, ny

    # ---- results
    def copper(self):
        """Union of everything, honoring polarity in order."""
        acc = None
        batch, batch_dark = [], True
        def flush():
            nonlocal acc, batch
            if not batch:
                return
            u = unary_union([g for g in batch if not g.is_empty and g.area > 0])
            if batch_dark:
                acc = u if acc is None else acc.union(u)
            elif acc is not None:
                acc = acc.difference(u)
            batch = []
        for dk, kind, geom, code, pos in self.objs:
            if dk != batch_dark:
                flush()
                batch_dark = dk
            batch.append(geom)
        flush()
        return acc

    def flashes(self):
        return [(pos[0], pos[1], code, self.ap[code]) for dk, kind, geom, code, pos in self.objs if kind == 'flash' and dk]


def read_excellon(path):
    """Return a list of (x, y, diameter, x2, y2) hits in mm; x2/y2 are set for routed slots."""
    tools, cur, hits = {}, None, []
    header = True
    for line in open(path):
        s = line.strip()
        if not s or s.startswith(';'):
            continue
        m = re.fullmatch(r'T(\d+)C([\d.]+)', s)
        if m:
            tools[int(m.group(1))] = float(m.group(2))
            continue
        if s == '%':
            header = False
            continue
        m = re.fullmatch(r'T(\d+)', s)
        if m:
            cur = int(m.group(1))
            continue
        m = re.fullmatch(r'X(-?[\d.]+)Y(-?[\d.]+)(?:G85X(-?[\d.]+)Y(-?[\d.]+))?', s)
        if m:
            hits.append((float(m.group(1)), float(m.group(2)), tools[cur],
                         float(m.group(3)) if m.group(3) else None, float(m.group(4)) if m.group(4) else None))
            continue
        if s in ('M48', 'METRIC', 'FMAT,2', 'G90', 'G05', 'M30', 'INCH') or s.startswith(('G00', 'M15', 'M16', 'G01')):
            if s.startswith(('G00', 'M15', 'M16', 'G01')):
                raise ValueError('routed path in drill file not handled: ' + s)
            continue
        raise ValueError('drill line not handled: ' + s)
    return hits, tools
