#!/usr/bin/env python3
"""Check a KiCad board's JLCPCB assembly files against JLC's own (EasyEDA) library footprints (issue 551).

Written for JLCPCB's hold of 2026-12-21 on the scan controller (PS1 and PS2 collided with nearby parts). For each
assembled part it lays JLC's library footprint for the part's LCSC number over the KiCad pads, finds the rotation and
origin offset that land it, and checks JLC's component bodies against each other the way JLC's DFM review does.
export.py reads out/jlc_footprint_check/result.json to write the CPL.

Usage
-----
    python3 -I jlc_footprint_check.py BOARD.kicad_pcb BOM.csv OUTDIR \
        [--cpl CPL.csv] [--cache /tmp/dl/easyeda] [--sch-dir DIR] [--fetch]

* BOM.csv: JLC BOM (Comment, Designator, Footprint, LCSC Part #; Designator is a comma list).
* CPL.csv: JLC CPL (Designator, Mid X, Mid Y, Layer, Rotation).  Default: BOM path with
  "bom" replaced by "cpl" in the file name.
* --cache: one <LCSC>.json per part, as returned by
  https://easyeda.com/api/products/<LCSC>/components?version=6.4.19.5
* --sch-dir: folder with the .kicad_sch files (default: the board's folder).  Used only to
  read pin names, so polar parts (diodes, LEDs, polarized caps) are matched by pin function
  when JLC numbers their pins differently from KiCad.
* --fetch: fetch LCSC numbers missing from the cache through the SOCKS proxy at
  127.0.0.1:1080 (never starts a tunnel).  Stops at the first HTTP 403 (CloudFront rate limit).
  Add --direct to fetch straight from this machine (no proxy) and --interval S to set the pause
  between requests (default 15 s).

Writes OUTDIR/result.json, OUTDIR/SUMMARY.md and OUTDIR/bodies.png.

Conventions
-----------
* EasyEDA footprint units are 10 mil (0.254 mm), y down, origin = dataStr.head (x, y).
* KiCad board coordinates are mm, y down.
* JLC rotation R is counterclockwise-positive as seen from the top (same sense as KiCad's
  footprint orientation).  In y-down coordinates a point (x, y) rotated by R becomes
  (x cos R + y sin R, -x sin R + y cos R), so +90 maps +x to -y.
* A JLC pad at local (x, y) lands on the board at P + rot_R(x, y) + offset, where
  P = fp.GetPosition() and offset is the least-squares translation.

The EasyEDA JSON is untrusted data: it is parsed with json only, nothing in it is executed.
Footprint data source: JLCEDA/EasyEDA official library (https://easyeda.com, https://lceda.cn).
"""
import argparse
import csv
import datetime
import json
import math
import os
import re
import subprocess
import sys
import time

import pcbnew
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity

U = 0.254                    # mm per EasyEDA unit
ROTS = (0, 90, 180, 270)
COSSIN = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}
RES_TOL = 0.10               # mm, flag if best residual after offset exceeds this
OFFSET_TOL = 0.20            # mm, flag if the required offset exceeds this
TIE_TOL = 0.02               # mm, two rotations whose residuals differ by less than this tie
OVERLAP_MIN = 0.01           # mm^2, body overlap counted as a collision above this
NEAR_MISS = 0.25             # mm, bodies closer than this are reported
PAD_OVERLAP_MIN = 0.01       # mm^2, body over another part's pad counted above this
LAND_MIN = 0.5               # fraction of a JLC pad that must sit on the KiCad pad
POLAR_FP = r"(LED_SMD|LED_THT|Diode_SMD|Diode_THT):"   # KiCad libraries with pad 1 = cathode
BODY_IN_CY_MIN = 0.5         # fraction of the JLC body that should lie inside the KiCad courtyard
DEFAULT_CACHE = "/tmp/dl/easyeda"
URL = "https://easyeda.com/api/products/{}/components?version=6.4.19.5"


# ----------------------------------------------------------------------------- small helpers
def rot(x, y, r):
    c, s = COSSIN[r]
    return x * c + y * s, -x * s + y * c


def norm_rot(a):
    return int(round(float(a))) % 360


def angdist(a, b):
    d = abs(norm_rot(a) - norm_rot(b)) % 360
    return min(d, 360 - d)


def r3(v, n=3):
    return None if v is None else round(float(v), n)


def mm(v):
    return pcbnew.ToMM(v)


def polyset_to_shapely(ps):
    polys = []
    for i in range(ps.OutlineCount()):
        ol = ps.Outline(i)
        outer = [(mm(ol.CPoint(k).x), mm(ol.CPoint(k).y)) for k in range(ol.PointCount())]
        holes = []
        for j in range(ps.HoleCount(i)):
            h = ps.Hole(i, j)
            holes.append([(mm(h.CPoint(k).x), mm(h.CPoint(k).y)) for k in range(h.PointCount())])
        if len(outer) >= 3:
            p = Polygon(outer, [h for h in holes if len(h) >= 3])
            if not p.is_valid:
                p = p.buffer(0)
            polys.append(p)
    if not polys:
        return None
    u = unary_union(polys)
    return u if not u.is_empty else None


def place(geom, P, r, off):
    """Local-mm geometry (EasyEDA frame, y down) -> board geometry."""
    c, s = COSSIN[r]
    # x' = c x + s y + P.x + off.x ; y' = -s x + c y + P.y + off.y
    return affinity.affine_transform(geom, [c, s, -s, c, P[0] + off[0], P[1] + off[1]])


# ----------------------------------------------------------------------------- SVG path
_TOK = re.compile(r"[MmLlHhVvZzAaCcQqSsTt]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


def _arc_points(x1, y1, rx, ry, phi_deg, fa, fs, x2, y2, nseg=48):
    if rx == 0 or ry == 0 or (x1 == x2 and y1 == y2):
        return [(x2, y2)]
    phi = math.radians(phi_deg)
    cp, sp = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2.0, (y1 - y2) / 2.0
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy
    rx, ry = abs(rx), abs(ry)
    lam = x1p ** 2 / rx ** 2 + y1p ** 2 / ry ** 2
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2
    den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    coef = math.sqrt(max(0.0, num / den)) if den else 0.0
    if bool(fa) == bool(fs):
        coef = -coef
    cxp, cyp = coef * rx * y1p / ry, -coef * ry * x1p / rx
    cx = cp * cxp - sp * cyp + (x1 + x2) / 2.0
    cy = sp * cxp + cp * cyp + (y1 + y2) / 2.0

    def ang(ux, uy, vx, vy):
        return math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)

    th1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dth = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dth > 0:
        dth -= 2 * math.pi
    elif fs and dth < 0:
        dth += 2 * math.pi
    n = max(2, int(math.ceil(abs(dth) / (2 * math.pi) * nseg)))
    out = []
    for k in range(1, n + 1):
        t = th1 + dth * k / n
        px, py = rx * math.cos(t), ry * math.sin(t)
        out.append((cp * px - sp * py + cx, sp * px + cp * py + cy))
    return out


def svg_path_rings(d):
    """Parse an SVG path (M L H V A C Q Z, absolute or relative) into a list of point rings."""
    toks = _TOK.findall(d or "")
    rings, cur = [], []
    x = y = sx = sy = 0.0
    cmd = None
    i = 0

    def nums(k):
        nonlocal i
        vals = [float(t) for t in toks[i:i + k]]
        if len(vals) < k or any(isinstance(t, str) and t.isalpha() for t in toks[i:i + k]):
            raise ValueError("short path")
        i += k
        return vals

    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                if cur:
                    rings.append(cur)
                cur = []
                x, y = sx, sy
            continue
        if cmd is None:
            i += 1
            continue
        rel = cmd.islower()
        c = cmd.upper()
        try:
            if c == "M":
                nx, ny = nums(2)
                if rel:
                    nx, ny = nx + x, ny + y
                if cur:
                    rings.append(cur)
                cur = [(nx, ny)]
                x, y, sx, sy = nx, ny, nx, ny
                cmd = "l" if rel else "L"
            elif c == "L":
                nx, ny = nums(2)
                if rel:
                    nx, ny = nx + x, ny + y
                cur.append((nx, ny))
                x, y = nx, ny
            elif c == "H":
                (nx,) = nums(1)
                x = nx + x if rel else nx
                cur.append((x, y))
            elif c == "V":
                (ny,) = nums(1)
                y = ny + y if rel else ny
                cur.append((x, y))
            elif c == "A":
                rx, ry, ph, fa, fs, nx, ny = nums(7)
                if rel:
                    nx, ny = nx + x, ny + y
                cur.extend(_arc_points(x, y, rx, ry, ph, fa, fs, nx, ny))
                x, y = nx, ny
            elif c in "CS":
                k = 6 if c == "C" else 4
                v = nums(k)
                if rel:
                    v = [v[j] + (x if j % 2 == 0 else y) for j in range(k)]
                if c == "S":
                    v = [x, y] + v
                x1, y1, x2, y2, nx, ny = v
                for kk in range(1, 9):
                    tt = kk / 8.0
                    a, b, cc, dd = (1 - tt) ** 3, 3 * (1 - tt) ** 2 * tt, 3 * (1 - tt) * tt ** 2, tt ** 3
                    cur.append((a * x + b * x1 + cc * x2 + dd * nx, a * y + b * y1 + cc * y2 + dd * ny))
                x, y = nx, ny
            elif c in "QT":
                k = 4 if c == "Q" else 2
                v = nums(k)
                if rel:
                    v = [v[j] + (x if j % 2 == 0 else y) for j in range(k)]
                if c == "T":
                    v = [x, y] + v
                x1, y1, nx, ny = v
                for kk in range(1, 9):
                    tt = kk / 8.0
                    cur.append(((1 - tt) ** 2 * x + 2 * (1 - tt) * tt * x1 + tt ** 2 * nx,
                                (1 - tt) ** 2 * y + 2 * (1 - tt) * tt * y1 + tt ** 2 * ny))
                x, y = nx, ny
            else:
                i += 1
        except ValueError:
            break
    if cur:
        rings.append(cur)
    return rings


def rings_to_geom(rings, hx, hy):
    polys = []
    for ring in rings:
        pts = [((px - hx) * U, (py - hy) * U) for px, py in ring]
        if len(pts) >= 3:
            p = Polygon(pts)
            if not p.is_valid:
                p = p.buffer(0)
            if not p.is_empty and p.area > 0:
                polys.append(p)
    if not polys:
        return None
    g = unary_union(polys)
    return g if not g.is_empty else None


# ----------------------------------------------------------------------------- EasyEDA parsing
def _f(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def _pad_geom(shape, x, y, w, h, rotdeg, pts, hx, hy):
    """Pad copper polygon in local mm."""
    if len(pts) >= 6:
        v = [_f(p) for p in pts]
        ring = [((v[k] - hx) * U, (v[k + 1] - hy) * U) for k in range(0, len(v) - 1, 2)]
        if len(ring) >= 3:
            g = Polygon(ring)
            g = g if g.is_valid else g.buffer(0)
            if not g.is_empty and g.area > 0:
                return g
    cx, cy = (x - hx) * U, (y - hy) * U
    W, H = max(w * U, 1e-3), max(h * U, 1e-3)
    if shape == "ELLIPSE":
        g = affinity.scale(Point(0, 0).buffer(0.5, 32), W, H)
    elif shape == "OVAL":
        if W >= H:
            g = LineString([(-(W - H) / 2, 0), ((W - H) / 2, 0)]).buffer(H / 2, 16) if W > H else Point(0, 0).buffer(W / 2, 32)
        else:
            g = LineString([(0, -(H - W) / 2), (0, (H - W) / 2)]).buffer(W / 2, 16)
    else:
        g = box(-W / 2, -H / 2, W / 2, H / 2)
    # EasyEDA pad rotation: SVG sense (clockwise on screen with y down); only matters off 90-degree steps
    g = affinity.rotate(g, rotdeg, origin=(0, 0))
    return affinity.translate(g, cx, cy)


def parse_easyeda(path):
    with open(path, "rb") as f:
        d = json.loads(f.read().decode("utf-8"))
    if not isinstance(d, dict) or not d.get("success") or not isinstance(d.get("result"), dict):
        raise ValueError("response is not a successful component record")
    r = d["result"]
    pkg = r.get("packageDetail") or {}
    ds = pkg.get("dataStr")
    if isinstance(ds, str):
        ds = json.loads(ds)
    if not isinstance(ds, dict) or "head" not in ds or "shape" not in ds:
        raise ValueError("no footprint (packageDetail.dataStr) in record")
    head = ds["head"]
    hx, hy = _f(head.get("x")), _f(head.get("y"))
    lcsc_rec = (r.get("lcsc") or {}).get("number") if isinstance(r.get("lcsc"), dict) else None
    out = {
        "title": r.get("title"),
        "package": pkg.get("title") or (head.get("c_para") or {}).get("package"),
        "pkg_uuid": pkg.get("uuid"),
        "shared_polarity": None,
        "lcsc_in_record": lcsc_rec,
        "origin_units": [hx, hy],
        "pads": [],          # dicts: num, x, y (mm, local), layer, shape, geom
        "bottom_pads": 0,
        "body99": None,
        "o3d_poly": None,
        "o3d_box": None,
        "o3d_note": None,
        "mark101": [],
        "pin_names": {},
    }
    sr99 = []
    for s in ds.get("shape") or []:
        if not isinstance(s, str):
            continue
        f = s.split("~")
        kind = f[0]
        if kind == "PAD" and len(f) > 8:
            layer = f[6]
            if layer not in ("1", "11"):
                out["bottom_pads"] += 1
                continue
            x, y, w, h = _f(f[2]), _f(f[3]), _f(f[4]), _f(f[5])
            pts = f[10].split() if len(f) > 10 else []
            rotdeg = _f(f[11]) if len(f) > 11 else 0.0
            geom = _pad_geom(f[1], x, y, w, h, rotdeg, pts, hx, hy)
            # Compare copper centroids, not pad anchors: polygon pads (SOT-89 tab) anchor elsewhere.
            cx, cy = ((geom.centroid.x, geom.centroid.y) if geom is not None and geom.area > 0
                      else ((x - hx) * U, (y - hy) * U))
            out["pads"].append({
                "num": f[8].strip(), "x": cx, "y": cy, "layer": layer, "shape": f[1], "geom": geom,
            })
        elif kind == "SOLIDREGION" and len(f) > 4 and f[1] == "99" and f[4] in ("solid", ""):
            g = rings_to_geom(svg_path_rings(f[3]), hx, hy)
            if g is not None:
                sr99.append(g)
        elif kind == "CIRCLE" and len(f) > 5 and f[5] == "101":
            out["mark101"].append(((_f(f[1]) - hx) * U, (_f(f[2]) - hy) * U))
        elif kind == "SVGNODE" and len(f) > 1:
            try:
                j = json.loads(s[len("SVGNODE~"):])
            except ValueError:
                continue
            a = j.get("attrs") or {}
            if a.get("c_etype") != "outline3D":
                continue
            polys = []
            for c in j.get("childNodes") or []:
                pts = str((c.get("attrs") or {}).get("points", "")).split()
                v = [_f(p) for p in pts]
                ring = [((v[k] - hx) * U, (v[k + 1] - hy) * U) for k in range(0, len(v) - 1, 2)]
                if len(ring) >= 3:
                    p = Polygon(ring)
                    p = p if p.is_valid else p.buffer(0)
                    if not p.is_empty and p.area > 0:
                        polys.append(p)
            if polys:
                out["o3d_poly"] = unary_union(polys)
            try:
                ox, oy = [_f(v) for v in str(a.get("c_origin", "")).split(",")[:2]]
                w, h = _f(a.get("c_width")), _f(a.get("c_height"))
                rz = _f(str(a.get("c_rotation", "0,0,0")).split(",")[-1])
                if w > 0 and h > 0:
                    # c_width/c_height are the model's own extents, before its z rotation
                    # (checked on C32677: rz=90 swaps them against the drawn outline).
                    b = affinity.rotate(box(-w * U / 2, -h * U / 2, w * U / 2, h * U / 2), -rz, origin=(0, 0))
                    out["o3d_box"] = affinity.translate(b, (ox - hx) * U, (oy - hy) * U)
            except (ValueError, TypeError):
                pass
    if sr99:
        out["body99"] = unary_union(sr99)
    # symbol pin names (number -> name)
    sym = r.get("dataStr")
    if isinstance(sym, str):
        try:
            sym = json.loads(sym)
        except ValueError:
            sym = None
    if isinstance(sym, dict):
        for s in sym.get("shape") or []:
            if isinstance(s, str) and s.startswith("P~"):
                segs = s.split("^^")
                try:
                    num = segs[4].split("~")[4].strip()
                    name = segs[3].split("~")[4].strip()
                except IndexError:
                    continue
                if num:
                    out["pin_names"][num] = name
    # A body that does not even reach the pads is in another coordinate frame (seen on C8545,
    # whose 3D box c_origin is ~1.2 m away): discard it.
    pad_geoms = [p["geom"] for p in out["pads"] if p["geom"] is not None]
    if pad_geoms:
        near_pads = unary_union(pad_geoms).convex_hull.buffer(1.0)
        for key in ("body99", "o3d_poly", "o3d_box"):
            g = out[key]
            if g is not None and not g.intersects(near_pads):
                out[key] = None
                out["o3d_note"] = ((out["o3d_note"] + "; ") if out["o3d_note"] else "") + \
                    "%s ignored: it does not reach the pads" % {"body99": "layer-99 body", "o3d_poly": "3D outline",
                                                                 "o3d_box": "3D box"}[key]
    return out


# ----------------------------------------------------------------------------- schematic pin names
_STOK = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


def _sexp(text):
    stack = [[]]
    for m in _STOK.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append([])
        elif t == ")":
            if len(stack) > 1:
                lst = stack.pop()
                stack[-1].append(lst)
        elif t[0] == '"':
            stack[-1].append(t[1:-1].replace('\\"', '"').replace("\\\\", "\\"))
        else:
            stack[-1].append(t)
    return stack[0]


def _children(node, head):
    return [c for c in node if isinstance(c, list) and c and c[0] == head]


def _collect_pins(node, out):
    for c in node:
        if isinstance(c, list) and c:
            if c[0] == "pin":
                name = next((x[1] for x in _children(c, "name") if len(x) > 1), "")
                num = next((x[1] for x in _children(c, "number") if len(x) > 1), "")
                if num:
                    out.setdefault(num, name)
            else:
                _collect_pins(c, out)


def schematic_pins(sch_dir):
    """designator -> {"lib_id": str, "pins": {number: name}} from all .kicad_sch files in sch_dir."""
    res = {}
    if not sch_dir or not os.path.isdir(sch_dir):
        return res
    for fn in sorted(os.listdir(sch_dir)):
        if not fn.endswith(".kicad_sch"):
            continue
        try:
            with open(os.path.join(sch_dir, fn), encoding="utf-8") as f:
                tree = _sexp(f.read())
        except (OSError, UnicodeDecodeError):
            continue
        for top in tree:
            if not (isinstance(top, list) and top and top[0] == "kicad_sch"):
                continue
            libs = {}
            for ls in _children(top, "lib_symbols"):
                for sym in _children(ls, "symbol"):
                    if len(sym) > 1:
                        pins = {}
                        _collect_pins(sym, pins)
                        ext = next((x[1] for x in _children(sym, "extends") if len(x) > 1), None)
                        libs[sym[1]] = (pins, ext)
            for sym in _children(top, "symbol"):
                lib_id = next((x[1] for x in _children(sym, "lib_id") if len(x) > 1), None)
                lib_name = next((x[1] for x in _children(sym, "lib_name") if len(x) > 1), None)
                if lib_id is None:
                    continue
                refs = []
                for inst in _children(sym, "instances"):
                    for proj in _children(inst, "project"):
                        for p in _children(proj, "path"):
                            refs += [x[1] for x in _children(p, "reference") if len(x) > 1]
                if not refs:
                    refs = [x[2] for x in _children(sym, "property") if len(x) > 2 and x[1] == "Reference"]
                key = lib_name or lib_id
                pins, ext = libs.get(key, ({}, None))
                if not pins and ext:
                    base = key.split(":")[0] + ":" + ext if ":" in key else ext
                    pins = libs.get(base, ({}, None))[0] or libs.get(ext, ({}, None))[0]
                for ref in refs:
                    if ref and not ref.endswith("?"):
                        res[ref] = {"lib_id": lib_id, "pins": dict(pins)}
    return res


def norm_name(s):
    if s is None:
        return ""
    s = re.sub(r"~\{([^}]*)\}", r"\1", str(s).strip())
    s = s.replace("~", "")
    u = s.upper()
    if u in ("+", "-"):
        return u
    return re.sub(r"[\s_/#\\(){}\[\].]", "", u)


def comparable(n):
    return bool(n) and not n.isdigit()


POS_NAMES = {"A", "ANODE", "+", "POS", "PLUS"}
NEG_NAMES = {"K", "CATHODE", "KATHODE", "-", "NEG", "MINUS"}


def polarity_class(name):
    n = norm_name(name)
    if n in POS_NAMES:
        return "pos"
    if n in NEG_NAMES:
        return "neg"
    return None


def _cmpkey(n):
    n = norm_name(n)
    return n[1:] if len(n) > 1 and n.startswith("+") else n


def names_equal(a, b):
    na, nb = _cmpkey(a), _cmpkey(b)
    if na == nb:
        return True
    if len(na) >= 2 and len(nb) >= 2 and (na.startswith(nb) or nb.startswith(na)):
        return True
    pa, pb = polarity_class(a), polarity_class(b)
    return pa is not None and pa == pb


def name_check(common, kpin, jpin):
    """Compare pin names by number.  Returns (agree, differ, swaps): swaps are numbers whose
    KiCad name is the (unique) JLC name of a different pin, i.e. evidence of a renumbering."""
    agree, differ = [], []
    for n in common:
        kn, jn = kpin.get(n), jpin.get(n)
        if comparable(norm_name(kn)) and comparable(norm_name(jn)):
            (agree if names_equal(kn, jn) else differ).append(n)

    def uniq(pins):
        cnt = {}
        for v in pins.values():
            cnt[_cmpkey(v)] = cnt.get(_cmpkey(v), 0) + 1
        return {_cmpkey(v): k for k, v in pins.items() if cnt[_cmpkey(v)] == 1 and comparable(_cmpkey(v))}

    ju = uniq(jpin)
    swaps = []
    for n in differ:
        m = ju.get(_cmpkey(kpin.get(n)))
        if m is not None and m != n:
            swaps.append((n, kpin.get(n), m))
    return agree, differ, swaps


# ----------------------------------------------------------------------------- inputs
def read_bom(path):
    by_ref = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            lc = (row.get("LCSC Part #") or row.get("LCSC") or "").strip()
            for ref in (row.get("Designator") or "").split(","):
                ref = ref.strip()
                if ref:
                    by_ref[ref] = {"comment": (row.get("Comment") or "").strip(),
                                   "footprint": (row.get("Footprint") or "").strip(), "lcsc": lc}
    return by_ref


def read_cpl(path):
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            ref = (row.get("Designator") or "").strip()
            if not ref:
                continue
            out[ref] = {
                "x": float(str(row.get("Mid X", "0")).replace("mm", "").strip()),
                "y": float(str(row.get("Mid Y", "0")).replace("mm", "").strip()),
                "layer": (row.get("Layer") or "").strip(),
                "rot": float(str(row.get("Rotation", "0")).strip() or 0),
            }
    return out


def fetch_missing(lcscs, cache, proxy="127.0.0.1:1080", interval=15.0):
    """Fetch <LCSC>.json into cache one at a time, `interval` s apart.  proxy=None fetches directly
    (no SOCKS tunnel).  Stops at the first HTTP 403."""
    errors = {}
    for i, lc in enumerate(lcscs):
        if not re.fullmatch(r"C\d+", lc):
            errors[lc] = "not an LCSC number"
            continue
        dest = os.path.join(cache, lc + ".json")
        tmp = dest + ".part"
        cmd = (["curl", "-sS", "-m", "40"] + (["--socks5-hostname", proxy] if proxy else []) +
               ["-A", "Mozilla/5.0 (X11; Linux x86_64)", "-o", tmp, "-w", "%{http_code}", URL.format(lc)])
        p = subprocess.run(cmd, capture_output=True, text=True)
        code = p.stdout.strip()
        ok = False
        if p.returncode == 0:
            try:
                with open(tmp, "rb") as f:
                    d = json.loads(f.read().decode("utf-8"))
                ok = isinstance(d, dict) and bool(d.get("success")) and isinstance(d.get("result"), dict)
            except (OSError, ValueError, UnicodeDecodeError):
                ok = False
        if ok:
            os.replace(tmp, dest)
        else:
            if os.path.exists(tmp):
                os.remove(tmp)
            errors[lc] = "HTTP %s, curl exit %d" % (code, p.returncode)
            if code == "403":
                for rest in lcscs[i + 1:]:
                    errors[rest] = "not fetched: stopped after HTTP 403 (rate limit)"
                break
        time.sleep(interval)
    return errors


# ----------------------------------------------------------------------------- KiCad
def kicad_data(board):
    fps = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        pos = fp.GetPosition()
        pads = []
        for p in fp.Pads():
            onF, onB = p.IsOnLayer(pcbnew.F_Cu), p.IsOnLayer(pcbnew.B_Cu)
            if not (onF or onB):
                continue
            ps = pcbnew.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(ps, pcbnew.F_Cu if onF else pcbnew.B_Cu, 0, pcbnew.FromMM(0.005),
                                      pcbnew.ERROR_INSIDE)
            c = p.GetPosition()
            geom = polyset_to_shapely(ps)
            # copper centroid (equals the pad position except for custom/asymmetric pads)
            px, py = (geom.centroid.x, geom.centroid.y) if geom is not None and geom.area > 0 else (mm(c.x), mm(c.y))
            pads.append({"num": p.GetNumber(), "x": px, "y": py, "onF": onF, "onB": onB, "geom": geom})
        try:
            cy = polyset_to_shapely(fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd))
        except Exception:  # noqa: BLE001
            cy = None
        attrs = fp.GetAttributes()
        fps[ref] = {
            "ref": ref, "fpid": fp.GetFPIDAsString(), "x": mm(pos.x), "y": mm(pos.y),
            "orient": fp.GetOrientationDegrees(), "flipped": fp.IsFlipped(), "pads": pads, "courtyard": cy,
            "dnp": bool(attrs & getattr(pcbnew, "FP_DNP", 256)),
            "excl_pos": bool(attrs & getattr(pcbnew, "FP_EXCLUDE_FROM_POS_FILES", 4)),
        }
    outline = None
    try:
        ps = pcbnew.SHAPE_POLY_SET()
        if board.GetBoardPolygonOutlines(ps):
            outline = polyset_to_shapely(ps)
    except Exception:  # noqa: BLE001
        outline = None
    return fps, outline


# ----------------------------------------------------------------------------- fitting
def centroids(pads, key="num"):
    acc = {}
    for p in pads:
        n = p[key]
        if not n:
            continue
        acc.setdefault(n, []).append((p["x"], p["y"]))
    return {n: (sum(a for a, _ in v) / len(v), sum(b for _, b in v) / len(v)) for n, v in acc.items()}


def pad_lists(pads):
    acc = {}
    for p in pads:
        if p["num"]:
            acc.setdefault(p["num"], []).append((p["x"], p["y"]))
    return acc


def _match_group(ks, js, P, r, off):
    """Pads sharing one number: pair them one to one, nearest first (extra pads stay unpaired,
    e.g. KiCad's SOT-223 tab numbered 2 next to JLC's tab numbered 4).  Returns board-frame
    differences KiCad - (P + rot(JLC)) for the pairs."""
    jb = [(P[0] + rot(x, y, r)[0], P[1] + rot(x, y, r)[1]) for x, y in js]
    if len(ks) == 1 and len(jb) == 1:
        return [(ks[0][0] - jb[0][0], ks[0][1] - jb[0][1])]
    cands = sorted(((math.hypot(k[0] - (b[0] + off[0]), k[1] - (b[1] + off[1])), i, j)
                    for i, k in enumerate(ks) for j, b in enumerate(jb)))
    used_k, used_j, out = set(), set(), []
    for _, i, j in cands:
        if i in used_k or j in used_j:
            continue
        used_k.add(i)
        used_j.add(j)
        out.append((ks[i][0] - jb[j][0], ks[i][1] - jb[j][1]))
    return out


def fit_pairs(pairs, kc, jc, P, r):
    """kc/jc: number -> list of pad centers (KiCad board frame / JLC local frame)."""
    off = (0.0, 0.0)
    for _ in range(3):
        d = []
        for kn, jn in pairs:
            d += _match_group(kc[kn], jc[jn], P, r, off)
        off = (sum(a for a, _ in d) / len(d), sum(b for _, b in d) / len(d))
    n = len(d)
    ox = sum(a for a, _ in d) / n
    oy = sum(b for _, b in d) / n
    res0 = math.sqrt(sum(a * a + b * b for a, b in d) / n)
    devs = [math.hypot(a - ox, b - oy) for a, b in d]
    res = math.sqrt(sum(v * v for v in devs) / n)
    return {"res": res, "res_no_offset": res0, "offset": (ox, oy), "maxdev": max(devs)}


def _uniq(pts, tol=1e-3):
    out = []
    for p in pts:
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > tol for q in out):
            out.append(p)
    return out


def fit_geometric(kpts, jpts, P, r, off0):
    """Number-agnostic fit: ICP on pad centers (nearest neighbours both ways)."""
    kpts, jpts = _uniq(kpts), _uniq(jpts)
    if not kpts or not jpts:
        return None
    jb = [(P[0] + rot(x, y, r)[0], P[1] + rot(x, y, r)[1]) for x, y in jpts]
    ox, oy = off0

    def nn(src, dst):
        out = []
        for a in src:
            b = min(dst, key=lambda q: (q[0] - a[0]) ** 2 + (q[1] - a[1]) ** 2)
            out.append((b[0] - a[0], b[1] - a[1]))
        return out

    for _ in range(8):
        sh = [(x + ox, y + oy) for x, y in jb]
        d1 = nn(sh, kpts)
        d2 = [(-a, -b) for a, b in nn(kpts, sh)]
        dd = d1 + d2
        mx = sum(a for a, _ in dd) / len(dd)
        my = sum(b for _, b in dd) / len(dd)
        ox, oy = ox + mx, oy + my
        if math.hypot(mx, my) < 1e-6:
            break
    sh = [(x + ox, y + oy) for x, y in jb]
    dd = nn(sh, kpts) + nn(kpts, sh)
    res = math.sqrt(sum(a * a + b * b for a, b in dd) / len(dd))
    # pairing from JLC pad index to nearest KiCad pad index
    return {"res": res, "offset": (ox, oy)}


def analyse_part(ref, kfp, jfp, cpl_rot, sch):
    """Return the per-part result dict (without collision info)."""
    flags, notes = [], []
    P = (kfp["x"], kfp["y"])
    kpads = [p for p in kfp["pads"] if p["onF"]]
    jpads = jfp["pads"]
    kc = pad_lists(kpads)
    jc = pad_lists(jpads)
    knums, jnums = set(kc), set(jc)
    common = sorted(knums & jnums, key=lambda s: (len(s), s))
    if knums != jnums:
        flags.append("pin numbers differ: KiCad-only %s, JLC-only %s" % (
            sorted(knums - jnums, key=lambda s: (len(s), s)) or "[]",
            sorted(jnums - knums, key=lambda s: (len(s), s)) or "[]"))

    # ---- pin names: KiCad (schematic) vs JLC (EasyEDA symbol)
    kpin = (sch.get(ref) or {}).get("pins", {})
    lib_id = (sch.get(ref) or {}).get("lib_id", "")
    jpin = jfp["pin_names"]
    name_rows = [[n, kpin.get(n), jpin.get(n)] for n in sorted(knums | jnums, key=lambda s: (len(s), s))]
    agree, differ, swaps = name_check(common, kpin, jpin)
    mism = ["%s: KiCad %s / JLC %s" % (n, kpin.get(n), jpin.get(n)) for n in differ]

    # ---- mapping KiCad pad number -> JLC pad number
    pairs = [(n, n) for n in common]
    mapping = "by pin number"
    two_term = len(knums) == 2 and len(jnums) == 2
    fpid = kfp["fpid"]
    kicad_conv = None
    if two_term:
        kcls = {n: polarity_class(kpin.get(n)) for n in knums}
        if not all(kcls.values()) and knums == {"1", "2"}:
            if re.match(r"Device:(C_Polarized|CP)", lib_id or "") or (not lib_id and re.search(r":CP_", fpid)):
                kcls = {"1": "pos", "2": "neg"}
                kicad_conv = "KiCad polarized-cap convention (pad 1 = +)"
            elif not lib_id and re.match(POLAR_FP, fpid):
                # no schematic pin names: KiCad's diode/LED libraries put the cathode on pad 1
                kcls = {"1": "neg", "2": "pos"}
                kicad_conv = "KiCad diode/LED footprint convention (pad 1 = K), no schematic pin names"
                notes.append("no schematic pin names: assumed KiCad's pad 1 = cathode")
        jcls = {n: polarity_class(jpin.get(n)) for n in jnums}
        known = [n for n in jnums if jcls[n]]
        if not known and jfp.get("shared_polarity"):
            src, scls = jfp["shared_polarity"]
            if set(scls) == jnums:
                jcls = dict(scls)
                known = list(jnums)
                flags.append("JLC's pin names (%s) carry no polarity; taken from %s, which uses the same JLC footprint "
                             "(%s)" % ("/".join(jpin.get(n, "?") for n in sorted(jnums)), src,
                                       ", ".join("pin %s = %s" % (n, "cathode" if c == "neg" else "anode/+")
                                                 for n, c in sorted(scls.items()))))
        if len(known) == 1:
            other = [n for n in jnums if not jcls[n]][0]
            if jcls[known[0]] == "pos" and norm_name(jpin.get(other)) == "C":
                jcls[other] = "neg"
                notes.append("JLC pin %s is named C next to an A pin: read as cathode" % other)
        if (all(kcls.values()) and sorted(kcls.values()) == ["neg", "pos"]
                and all(jcls.values()) and sorted(jcls.values()) == ["neg", "pos"]):
            inv_j = {v: k for k, v in jcls.items()}
            fpairs = sorted(((kn, inv_j[kcls[kn]]) for kn in knums), key=lambda t: t[0])
            if any(a != b for a, b in fpairs):
                pairs = fpairs
                mapping = "by pin function"
                flags.append("JLC numbers the pins differently: " + ", ".join(
                    "KiCad pad %s (%s) = JLC pin %s (%s)" % (kn, kpin.get(kn) or kcls[kn], jn, jpin.get(jn))
                    for kn, jn in pairs) + "; fitted by pin function")
            else:
                notes.append("polarity checked: pin names agree (%s)" % ", ".join(
                    "%s=%s/%s" % (kn, kpin.get(kn) or kcls[kn], jpin.get(jn)) for kn, jn in pairs))
                mism = []
        elif ((lib_id and re.match(r"(Device:(LED|D|C_Polarized|CP)|Diode:|LED:)", lib_id))
              or (not lib_id and (re.match(POLAR_FP, fpid) or re.search(r":CP_", fpid)))):
            flags.append("polar part but polarity not verifiable from pin names (KiCad %s, JLC %s); fitted by pin number" % (
                {n: kpin.get(n) for n in sorted(knums)}, {n: jpin.get(n) for n in sorted(jnums)}))
    if mapping == "by pin number" and not two_term:
        if swaps:
            flags.append("pin names suggest JLC numbers pins differently: " + "; ".join(
                "KiCad pin %s (%s) is JLC pin %s" % t for t in swaps))
        elif differ:
            notes.append("pin names differ in wording at %d of %d comparable pins (no renumbering evident): %s" % (
                len(differ), len(differ) + len(agree), "; ".join(mism[:6]) + ("; ..." if len(mism) > 6 else "")))
        elif agree:
            notes.append("pin names agree at %d comparable pins" % len(agree))

    nonpolar = bool(two_term and (
        re.match(r"Device:(R|C|L|Fuse|FerriteBead)(_|$)", lib_id or "") and not re.match(r"Device:C_Polarized", lib_id or "")
        or (not lib_id and re.match(r"(Resistor_SMD:R_|Capacitor_SMD:C_|Inductor_SMD:|Fuse:)", kfp["fpid"]))))
    header = bool(re.match(r"Connector_PinHeader", kfp["fpid"]))
    symmetric_ok = nonpolar or header

    # ---- per-rotation fits
    kall = [(p["x"], p["y"]) for p in kpads]
    jall = [(p["x"], p["y"]) for p in jpads]
    cand, geo = {}, {}
    for r in ROTS:
        if len(pairs) >= 1:
            cand[r] = fit_pairs(pairs, kc, jc, P, r)
            off0 = cand[r]["offset"]
        else:
            # centroid alignment for the geometric fit
            kx = sum(a for a, _ in kall) / len(kall) if kall else P[0]
            ky = sum(b for _, b in kall) / len(kall) if kall else P[1]
            jb = [rot(x, y, r) for x, y in jall] or [(0, 0)]
            off0 = (kx - P[0] - sum(a for a, _ in jb) / len(jb), ky - P[1] - sum(b for _, b in jb) / len(jb))
        geo[r] = fit_geometric(kall, jall, P, r, off0)

    cpl = norm_rot(cpl_rot)
    geo_ok = all(geo[r] is not None for r in ROTS)
    if len(pairs) >= 2:
        best = min(ROTS, key=lambda r: (cand[r]["res"], angdist(r, cpl)))
        basis = "numbered"
        if geo_ok:
            gbest = min(geo[r]["res"] for r in ROTS)
            nb = cand[best]["res"]
            if nb > RES_TOL and gbest < nb - max(0.1, 0.5 * nb):
                basis = "geometric"
                flags.append("pin-numbered fit fails (best %.3f mm, at %d) although the pad geometry fits (%.3f mm): "
                             "JLC numbers these pads differently, so the rotation comes from pad geometry and "
                             "pin 1/polarity needs a manual check" % (nb, best, gbest))
    elif geo_ok:
        basis = "geometric"
        flags.append("fewer than 2 matched pin numbers: rotation from pad geometry only (pin 1 not checked)")
    else:
        return {"error": "no pads to compare", "flags": ["no pads to compare"], "notes": notes}
    if basis == "numbered":
        tied = [r for r in ROTS if cand[r]["res"] <= cand[best]["res"] + TIE_TOL]
    else:
        best = min(ROTS, key=lambda r: (geo[r]["res"], angdist(r, cpl)))
        tied = [r for r in ROTS if geo[r]["res"] <= geo[best]["res"] + TIE_TOL]

    geo_equiv = []
    if symmetric_ok and basis == "numbered" and all(geo[r] is not None for r in ROTS):
        gb = min(geo[r]["res"] for r in ROTS)
        geo_equiv = [r for r in ROTS if geo[r]["res"] <= gb + TIE_TOL]
    tie_set = sorted(set(tied) | set(geo_equiv))
    chosen = best
    if len(tie_set) > 1:
        chosen = min(tie_set, key=lambda r: (angdist(r, cpl), 0 if r in tied else 1, r))
        why = ("nonpolar part, footprint is symmetric" if nonpolar else
               "pin header, physically symmetric" if header else "residuals tie")
        msg = "rotations %s fit equally (%s); kept the one closest to the CPL value" % (tie_set, why)
        if symmetric_ok and set(tie_set) - set(tied):
            notes.append(msg)
        else:
            flags.append(msg)

    # residual/offset at the chosen rotation
    if basis == "numbered" and (chosen in tied):
        fit = cand[chosen]
        res, res0, off, maxdev = fit["res"], fit["res_no_offset"], fit["offset"], fit["maxdev"]
    else:
        g = geo[chosen]
        res, off = g["res"], g["offset"]
        res0 = None
        maxdev = None
        if basis == "numbered":
            notes.append("JLC pad numbering at this rotation is swapped relative to KiCad's (no effect on a symmetric nonpolar part)")
    ranked = sorted(ROTS, key=lambda r: (cand[r]["res"] if basis == "numbered" else geo[r]["res"]))
    second = None
    for r in ranked:
        if r not in tie_set:
            second = r
            break
    margin = None
    if second is not None:
        margin = (cand[second]["res"] if basis == "numbered" else geo[second]["res"]) - res
    offset_abs = math.hypot(*off)

    if res > RES_TOL:
        flags.append("residual %.3f mm > %.2f mm" % (res, RES_TOL))
    if offset_abs > OFFSET_TOL:
        flags.append("JLC origin is %.3f mm from the KiCad origin (offset %.3f, %.3f mm in KiCad x/y)" % (
            offset_abs, off[0], off[1]))

    # ---- pad landing check (how much of each JLC pad sits on the matched KiCad pad)
    land = []
    use_pairs = pairs if (basis == "numbered" and chosen in tied) else None
    if use_pairs:
        kgeo = {}
        for p in kpads:
            if p["geom"] is not None and p["num"]:
                kgeo.setdefault(p["num"], []).append(p["geom"])
        jmap = {jn: kn for kn, jn in use_pairs}
        for p in jpads:
            kn = jmap.get(p["num"])
            if kn is None or p["geom"] is None or kn not in kgeo:
                continue
            g = place(p["geom"], P, chosen, off)
            kg = unary_union(kgeo[kn])
            frac = g.intersection(kg).area / g.area if g.area > 0 else 0.0
            land.append((p["num"], frac))
    else:
        # no trusted pin mapping: how much of each JLC pad lands on any KiCad pad of this part
        kpolys = [p["geom"] for p in kpads if p["geom"] is not None]
        for p in jpads:
            if p["geom"] is None or not kpolys:
                continue
            g = place(p["geom"], P, chosen, off)
            if g.area > 0:
                land.append((p["num"] or "?", max(g.intersection(kg).area for kg in kpolys) / g.area))
    land_min = min(land, key=lambda t: t[1]) if land else None
    if land_min is not None and land_min[1] < LAND_MIN:
        flags.append("JLC pad %s overlaps its KiCad pad by only %.0f%%" % (land_min[0], 100 * land_min[1]))

    # geometric cross-check: numbered fit bad but geometry fits elsewhere -> numbering issue
    if basis == "numbered" and res > RES_TOL:
        good_geo = [r for r in ROTS if geo[r] and geo[r]["res"] <= RES_TOL]
        if good_geo and chosen not in good_geo:
            flags.append("pad geometry fits at %s but numbered pads do not: pin numbering/mapping differs" % good_geo)

    return {
        "best_jlc_rotation": chosen,
        "rotation_basis": basis,
        "pin_mapping": mapping if basis == "numbered" else "none",
        "kicad_convention": kicad_conv,
        "residual_mm": r3(res),
        "residual_no_offset_mm": r3(res0),
        "max_pad_deviation_mm": r3(maxdev),
        "offset_mm": [r3(off[0]), r3(off[1])],
        "offset_abs_mm": r3(offset_abs),
        "margin_to_next_rotation_mm": r3(margin),
        "tied_rotations": tie_set if len(tie_set) > 1 else [],
        "candidates": {str(r): {"res": r3(cand[r]["res"]) if r in cand else None,
                                 "res_no_offset": r3(cand[r]["res_no_offset"]) if r in cand else None,
                                 "offset": [r3(v) for v in cand[r]["offset"]] if r in cand else None,
                                 "geometric_res": r3(geo[r]["res"]) if geo[r] else None} for r in ROTS},
        "pad_landing_min": [land_min[0], r3(land_min[1], 2)] if land_min else None,
        "pin_names": name_rows if (two_term or mism or mapping != "by pin number" or len(name_rows) <= 8) else None,
        "nonpolar": nonpolar,
        "flags": flags,
        "notes": notes,
    }


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("board")
    ap.add_argument("bom")
    ap.add_argument("outdir")
    ap.add_argument("--cpl", default=None)
    ap.add_argument("--cache", default=DEFAULT_CACHE)
    ap.add_argument("--sch-dir", default=None)
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--direct", action="store_true",
                    help="with --fetch: fetch directly from this machine instead of through the SOCKS proxy")
    ap.add_argument("--interval", type=float, default=15.0, help="seconds between fetches (default 15)")
    args = ap.parse_args()

    cpl_path = args.cpl
    if cpl_path is None:
        d, b = os.path.split(args.bom)
        cpl_path = os.path.join(d, b.replace("bom", "cpl").replace("BOM", "CPL"))
    if not os.path.exists(cpl_path):
        sys.exit("CPL not found: %s (pass --cpl)" % cpl_path)
    os.makedirs(args.outdir, exist_ok=True)
    sch_dir = args.sch_dir or os.path.dirname(os.path.abspath(args.board))

    bom = read_bom(args.bom)
    cpl = read_cpl(cpl_path)
    board = pcbnew.LoadBoard(args.board)
    kfps, outline = kicad_data(board)
    sch = schematic_pins(sch_dir)

    fetch_errors = {}
    lcscs = sorted({bom[r]["lcsc"] for r in cpl if r in bom and bom[r]["lcsc"]})
    missing = [lc for lc in lcscs if not os.path.exists(os.path.join(args.cache, lc + ".json"))]
    if missing and args.fetch:
        os.makedirs(args.cache, exist_ok=True)
        fetch_errors = fetch_missing(missing, args.cache, proxy=None if args.direct else "127.0.0.1:1080",
                                     interval=args.interval)
    jlib, jerr = {}, {}
    for lc in lcscs:
        pth = os.path.join(args.cache, lc + ".json")
        if not os.path.exists(pth):
            jerr[lc] = fetch_errors.get(lc, "not in cache (rerun with --fetch)")
            continue
        try:
            jlib[lc] = parse_easyeda(pth)
        except Exception as e:  # noqa: BLE001
            jerr[lc] = "unreadable: %s" % e

    # Two-pin JLC footprints whose polarity is named in some part's symbol: lend it to parts that
    # use the very same footprint (same package uuid) but whose symbol pins are just "1"/"2".
    pol_by_uuid = {}
    for lc, j in sorted(jlib.items()):
        nums = {p["num"] for p in j["pads"] if p["num"]}
        if len(nums) != 2 or not j["pkg_uuid"]:
            continue
        cls = {n: polarity_class(j["pin_names"].get(n)) for n in nums}
        if not all(cls.values()):
            names = {n: norm_name(j["pin_names"].get(n)) for n in nums}
            a = [n for n in nums if cls[n] == "pos"]
            if len(a) == 1 and [names[n] for n in nums if n not in a] == ["C"]:
                cls = {n: ("pos" if n in a else "neg") for n in nums}
        if all(cls.values()) and sorted(cls.values()) == ["neg", "pos"]:
            prev = pol_by_uuid.get(j["pkg_uuid"])
            if prev is None:
                pol_by_uuid[j["pkg_uuid"]] = (lc, cls)
            elif prev and prev[1] != cls:
                pol_by_uuid[j["pkg_uuid"]] = False   # conflicting: lend nothing
    for lc, j in jlib.items():
        src = pol_by_uuid.get(j["pkg_uuid"])
        if src and src[0] != lc:
            j["shared_polarity"] = src

    # CPL position vs board position (detect a stale CPL): Mid X = x + cx, Mid Y = cy - y
    dxs = sorted(cpl[r]["x"] - kfps[r]["x"] for r in cpl if r in kfps)
    dys = sorted(cpl[r]["y"] + kfps[r]["y"] for r in cpl if r in kfps)
    cx = dxs[len(dxs) // 2] if dxs else 0.0
    cy = dys[len(dys) // 2] if dys else 0.0

    parts = {}
    for ref in sorted(cpl, key=lambda s: (re.sub(r"\d+", "", s), int(re.sub(r"\D", "", s) or 0))):
        c = cpl[ref]
        b = bom.get(ref, {})
        lc = b.get("lcsc", "")
        k = kfps.get(ref)
        e = {"lcsc": lc or None, "comment": b.get("comment"), "jlc_package": None,
             "cpl_mid": [c["x"], c["y"]],
             "cpl_rotation": norm_rot(c["rot"]), "best_jlc_rotation": None, "residual_mm": None,
             "offset_mm": None, "flags": [], "notes": [], "body_source": None}
        parts[ref] = e
        if k is None:
            e["flags"].append("designator not on the board")
            continue
        e["kicad_footprint"] = k["fpid"]
        e["kicad_orientation"] = norm_rot(k["orient"])
        bx, by = k["x"] + cx, cy - k["y"]          # KiCad origin in CPL coordinates
        e["kicad_origin_cpl"] = [r3(bx), r3(by)]
        at_kicad = math.hypot(c["x"] - bx, c["y"] - by) <= 0.01
        e["cpl_position"] = "at KiCad origin" if at_kicad else "elsewhere"
        if not at_kicad:   # re-checked against JLC's origin once the offset is known
            e["flags"].append("CPL position (%.3f, %.3f) is not the KiCad origin (%.3f, %.3f)" % (c["x"], c["y"], bx, by))
        if k["flipped"] or c["layer"].lower().startswith("b"):
            e["flags"].append("bottom-side part: not handled by this check")
            continue
        if not lc:
            e["flags"].append("no LCSC number in BOM")
        elif lc not in jlib:
            e["flags"].append("no JLC footprint data: %s" % jerr.get(lc, "?"))
        if not lc or lc not in jlib:
            e["body_source"] = "kicad-courtyard"
            k["body_board"] = k["courtyard"]
            continue
        j = jlib[lc]
        e["jlc_package"] = j["package"]
        e["jlc_title"] = j["title"]
        if j["lcsc_in_record"] and j["lcsc_in_record"] != lc:
            e["flags"].append("cached record is for %s" % j["lcsc_in_record"])
        try:
            a = analyse_part(ref, k, j, c["rot"], sch)
        except Exception as ex:  # noqa: BLE001
            a = {"flags": ["analysis failed: %r" % ex], "notes": []}
        e["flags"] += a.pop("flags")
        e["notes"] += a.pop("notes")
        e.update(a)
        if e.get("best_jlc_rotation") is None:
            e["body_source"] = "kicad-courtyard"
            k["body_board"] = k["courtyard"]
            continue
        r, off = e["best_jlc_rotation"], tuple(e["offset_mm"])
        P = (k["x"], k["y"])
        if j["body99"] is not None:
            body, e["body_source"] = j["body99"], "layer99"
        elif j["o3d_poly"] is not None:
            body, e["body_source"] = j["o3d_poly"], "3d-outline"
        elif j["o3d_box"] is not None:
            body, e["body_source"] = j["o3d_box"], "3d-box"
        else:
            body, e["body_source"] = None, "kicad-courtyard"
            e["flags"].append("JLC footprint has no body outline: using the KiCad courtyard")
        k["body_board"] = place(body, P, r, off) if body is not None else k["courtyard"]
        if body is not None and k["courtyard"] is not None and k["body_board"].area > 0:
            e["body_in_kicad_courtyard"] = r3(k["body_board"].intersection(k["courtyard"]).area / k["body_board"].area, 2)
            if e["body_in_kicad_courtyard"] < BODY_IN_CY_MIN:
                e["flags"].append("only %.0f%% of JLC's body lies inside the KiCad courtyard (body on the wrong side, or a different part?)" % (
                    100 * e["body_in_kicad_courtyard"]))
        o3 = j["o3d_poly"] if j["o3d_poly"] is not None else j["o3d_box"]
        k["o3d_board"] = place(o3, P, r, off) if o3 is not None else None
        if j["o3d_note"]:
            e["notes"].append(j["o3d_note"])
        e["rotation_changes"] = (r != e["cpl_rotation"])
        e["cpl_mid_corrected"] = [r3(bx + off[0]), r3(by - off[1])]
        if not at_kicad:
            if math.hypot(c["x"] - (bx + off[0]), c["y"] - (by - off[1])) <= 0.02:
                e["cpl_position"] = "at JLC origin"
                e["flags"] = [f for f in e["flags"] if not f.startswith("CPL position")]
                e["notes"].append("CPL position already at JLC's origin (KiCad origin + offset)")
            else:
                e["flags"] = [f if not f.startswith("CPL position") else
                              f + " nor JLC's origin (%.3f, %.3f)" % (bx + off[0], by - off[1]) for f in e["flags"]]
        if j["bottom_pads"]:
            e["notes"].append("%d bottom-layer pad(s) in the JLC footprint ignored" % j["bottom_pads"])

    # ------------------------------------------------------------------ collisions
    assembled = [r for r in parts if r in kfps and kfps[r].get("body_board") is not None]
    collisions, near, over_pads, extra3d, off_board = [], [], [], [], []
    for i, a in enumerate(assembled):
        ga = kfps[a]["body_board"]
        for b in assembled[i + 1:]:
            gb = kfps[b]["body_board"]
            if not ga.envelope.buffer(NEAR_MISS).intersects(gb.envelope):
                continue
            inter = ga.intersection(gb).area
            if inter > OVERLAP_MIN:
                collisions.append({"a": a, "b": b, "overlap_mm2": r3(inter, 3),
                                   "bodies": [parts[a]["body_source"], parts[b]["body_source"]]})
            else:
                dist = ga.distance(gb)
                if dist < NEAR_MISS:
                    near.append({"a": a, "b": b, "distance_mm": r3(dist), "overlap_mm2": r3(inter, 4),
                                 "bodies": [parts[a]["body_source"], parts[b]["body_source"]]})
    coll_pairs = {(c["a"], c["b"]) for c in collisions}
    with3d = [r for r in assembled if kfps[r].get("o3d_board") is not None]
    for i, a in enumerate(with3d):
        oa = kfps[a]["o3d_board"]
        for b in with3d[i + 1:]:
            ob = kfps[b]["o3d_board"]
            if (a, b) in coll_pairs or not oa.envelope.intersects(ob.envelope):
                continue
            i3 = oa.intersection(ob).area
            if i3 > OVERLAP_MIN:
                extra3d.append({"a": a, "b": b, "overlap_mm2": r3(i3, 3)})
    for a in assembled:
        if parts[a]["body_source"] == "kicad-courtyard":
            continue
        ga = kfps[a]["body_board"]
        for ref, k in kfps.items():
            if ref == a:
                continue
            for p in k["pads"]:
                if not p["onF"] or p["geom"] is None:
                    continue
                if not ga.envelope.intersects(p["geom"].envelope):
                    continue
                ar = ga.intersection(p["geom"]).area
                if ar > PAD_OVERLAP_MIN:
                    over_pads.append({"body": a, "part": ref, "pad": p["num"], "overlap_mm2": r3(ar, 3),
                                      "pad_area_mm2": r3(p["geom"].area, 3),
                                      "part_assembled": ref in parts})
        if outline is not None:
            outside = ga.difference(outline).area
            if outside > OVERLAP_MIN:
                cyd = kfps[a]["courtyard"]
                off_board.append({"part": a, "outside_mm2": r3(outside, 2),
                                  "kicad_courtyard_outside_mm2": r3(cyd.difference(outline).area, 2) if cyd is not None else None})

    for e in parts.values():
        e["rotation_confidence"] = confidence(e)
    coll_refs = {c["a"] for c in collisions} | {c["b"] for c in collisions} | {c["body"] for c in over_pads}
    near_refs = {c["a"] for c in near} | {c["b"] for c in near}

    result = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "board": os.path.abspath(args.board), "bom": os.path.abspath(args.bom), "cpl": os.path.abspath(cpl_path),
        "cache": os.path.abspath(args.cache), "schematic_dir": sch_dir, "schematic_symbols_read": len(sch),
        "source_note": "JLC footprints: JLCEDA/EasyEDA official library (https://easyeda.com, https://lceda.cn)",
        "conventions": {
            "rotation": "JLC rotation, counterclockwise-positive seen from the top (same sense as KiCad orientation)",
            "offset_mm": "KiCad board frame (x right, y down): where JLC's footprint origin must sit relative to the KiCad footprint origin so its pads land on KiCad's pads",
            "cpl_mid_corrected": "CPL Mid X / Mid Y (mm) that put JLC's origin there (Mid X = KiCad x + %.3f, Mid Y = %.3f - KiCad y)" % (cx, cy),
            "cpl_position": "where the CPL row puts the part: at KiCad origin, at JLC origin (already corrected), or elsewhere (flagged)",
            "thresholds": {"residual_mm": RES_TOL, "offset_mm": OFFSET_TOL, "tie_mm": TIE_TOL,
                           "overlap_mm2": OVERLAP_MIN, "near_miss_mm": NEAR_MISS, "pad_overlap_mm2": PAD_OVERLAP_MIN},
        },
        "data_errors": jerr,
        "parts": parts,
        "collisions": collisions,
        "near_misses": near,
        "body_over_pads": over_pads,
        "collisions_3d_outline_only": extra3d,
        "bodies_off_board": off_board,
    }
    with open(os.path.join(args.outdir, "result.json"), "w") as f:
        json.dump(result, f, indent=1)

    write_summary(args, result, os.path.join(args.outdir, "SUMMARY.md"))
    plot(kfps, parts, outline, coll_refs, near_refs, collisions, near, os.path.join(args.outdir, "bodies.png"))
    print("parts checked: %d, rotation changes: %d, flagged: %d, collisions: %d, near misses: %d, body-over-pad: %d" % (
        len(parts), sum(1 for e in parts.values() if e.get("rotation_changes")),
        sum(1 for e in parts.values() if e["flags"]), len(collisions), len(near), len(over_pads)))


# ----------------------------------------------------------------------------- report
# Flags that only say JLC's land pattern or origin differs from KiCad's (rotation still clear).
BENIGN = ("residual ", "JLC origin is ")


def confidence(e):
    """Confidence in the chosen JLC rotation (not in the land pattern)."""
    if e.get("best_jlc_rotation") is None:
        return "none"
    fl = " | ".join(e["flags"])
    lm = e.get("pad_landing_min")
    res, margin = e.get("residual_mm") or 0.0, e.get("margin_to_next_rotation_mm")
    if (e.get("rotation_basis") != "numbered" or "not verifiable" in fl or "suggest JLC numbers" in fl
            or "fit equally" in fl or (lm and lm[1] < LAND_MIN) or "numbered pads do not" in fl
            or (margin is not None and margin < 3 * max(res, 0.05))):
        return "low"
    if ("fitted by pin function" in fl or "pin numbers differ" in fl or "courtyard" in fl
            or "carry no polarity" in fl):
        return "medium"
    return "high"


def _why(e):
    """Short reason column for the rotation table."""
    bits = ["residual %.3f mm, next rotation +%.2f mm" % (e["residual_mm"], e["margin_to_next_rotation_mm"] or 0)]
    if e.get("tied_rotations") and not any("fit equally" in f for f in e["flags"]):
        bits.append("%s equivalent (symmetric)" % "/".join(str(r) for r in e["tied_rotations"]))
    for f in e["flags"]:
        if not f.startswith(BENIGN):
            bits.append(f)
    for n in e["notes"]:
        if n.startswith(("polarity checked", "pin names agree", "JLC pin")):
            bits.append(n)
        elif n.startswith("pin names differ in wording"):
            bits.append("pin names worded differently, no renumbering evident")
    return "; ".join(bits)


def write_summary(args, res, path):
    parts = res["parts"]
    L = []
    L.append("# JLC footprint check: %s" % os.path.basename(res["board"]))
    L.append("")
    L.append("Generated %s by `jlc_footprint_check.py`. Board `%s`, CPL `%s`. JLC footprints: JLCEDA/EasyEDA "
             "official library (https://easyeda.com), cached in `%s`. Rotations are JLC's (counterclockwise-positive "
             "seen from the top, same sense as KiCad). Offsets are in KiCad's frame (x right, y down)." % (
                 res["generated_utc"], res["board"], res["cpl"], res["cache"]))
    L.append("")
    n_ok = sum(1 for e in parts.values() if e.get("best_jlc_rotation") is not None)
    L.append("Parts in CPL: %d; fitted against a JLC footprint: %d; schematic symbols read for pin names: %d." % (
        len(parts), n_ok, res["schematic_symbols_read"]))
    L.append("")
    if not res["schematic_symbols_read"]:
        L.append("**No schematic pin names were read** (pass `--sch-dir`): diode/LED polarity falls back to KiCad's "
                 "pad-1-is-cathode convention and other pin-name checks are skipped.")
        L.append("")
    L.append("Confidence is for the rotation only: high = pin-numbered fit, unambiguous, pin numbering consistent; "
             "medium = rotation clear but pin 1/polarity rests on JLC's pin names or partly different pin numbers; "
             "low = polarity or pin mapping could not be verified, or the fit is ambiguous.")
    L.append("")
    L.append("## Rotation changes (CPL -> JLC)")
    L.append("")
    ch = [(r, e) for r, e in parts.items() if e.get("rotation_changes")]
    if ch:
        L.append("| Part | LCSC | JLC package | CPL -> JLC | Confidence | Basis |")
        L.append("|---|---|---|---|---|---|")
        for r, e in ch:
            L.append("| %s | %s | %s | %d -> %d | %s | %s |" % (
                r, e["lcsc"], e["jlc_package"], e["cpl_rotation"], e["best_jlc_rotation"], confidence(e), _why(e)))
    else:
        L.append("None.")
    L.append("")
    L.append("## Position offsets above %.2f mm (JLC's footprint origin is not KiCad's)" % OFFSET_TOL)
    L.append("")
    offs = [(r, e) for r, e in parts.items() if e.get("offset_abs_mm") is not None and e["offset_abs_mm"] > OFFSET_TOL]
    if offs:
        L.append("| Part | Offset x, y mm (KiCad frame) | CPL Mid X, Mid Y now | Mid X, Mid Y at JLC's origin | CPL |")
        L.append("|---|---|---|---|---|")
        for r, e in offs:
            L.append("| %s | %.3f, %.3f | %.3f, %.3f | %.3f, %.3f | %s |" % (
                r, e["offset_mm"][0], e["offset_mm"][1], e["cpl_mid"][0], e["cpl_mid"][1],
                e["cpl_mid_corrected"][0], e["cpl_mid_corrected"][1],
                "already at JLC's origin" if e.get("cpl_position") == "at JLC origin" else "to change"))
    else:
        L.append("None.")
    L.append("")
    L.append("## Flagged or uncertain parts (rotation unchanged)")
    L.append("")
    fl = [(r, e) for r, e in parts.items() if not e.get("rotation_changes")
          and any(not f.startswith(BENIGN) for f in e["flags"])]
    if fl:
        for r, e in fl:
            rot_s = ("JLC %s = CPL, confidence %s" % (e["best_jlc_rotation"], confidence(e))
                     if e.get("best_jlc_rotation") is not None else "no rotation determined")
            L.append("- **%s** (%s, %s): %s. %s" % (r, e["lcsc"], e.get("jlc_package"), rot_s,
                                                  "; ".join(f for f in e["flags"] if not f.startswith(BENIGN))))
    else:
        L.append("None.")
    L.append("")
    benign = [(r, e) for r, e in parts.items() if e.get("residual_mm") is not None and e["residual_mm"] > RES_TOL]
    if benign:
        groups = {}
        for r, e in benign:
            lm = e.get("pad_landing_min")
            groups.setdefault((e["jlc_package"], e["residual_mm"]), []).append((r, lm[1] if lm else None))
        L.append("Pad-center residual above %.2f mm (JLC's land pattern differs from KiCad's; the smallest share of "
                 "a JLC pad lying on its KiCad pad is given):" % RES_TOL)
        L.append("")
        for (pkg, rr), refs in sorted(groups.items(), key=lambda t: -t[0][1]):
            lms = [v for _, v in refs if v is not None]
            L.append("- %.3f mm, %s: %s%s" % (rr, pkg, ", ".join(x for x, _ in refs),
                                            " (pads land >= %.0f%%)" % (100 * min(lms)) if lms else ""))
        L.append("")
    ties = [r for r, e in parts.items() if e.get("tied_rotations") and not any("fit equally" in f for f in e["flags"])]
    if ties:
        L.append("Symmetric nonpolar two-pin parts and pin headers fit equally at two rotations 180 degrees apart; "
                 "the one closest to the CPL value was kept (noted per part in result.json): %d parts." % len(ties))
        L.append("")
    L.append("## Collisions (JLC bodies overlapping, area > %.2f mm^2)" % OVERLAP_MIN)
    L.append("")
    if res["collisions"]:
        for c in sorted(res["collisions"], key=lambda c: -c["overlap_mm2"]):
            L.append("- %s x %s: %.3f mm^2 (%s / %s)" % (c["a"], c["b"], c["overlap_mm2"], c["bodies"][0], c["bodies"][1]))
    else:
        L.append("None.")
    L.append("")
    L.append("## Near misses (JLC bodies closer than %.2f mm, not overlapping)" % NEAR_MISS)
    L.append("")
    if res["near_misses"]:
        for c in sorted(res["near_misses"], key=lambda c: c["distance_mm"]):
            L.append("- %s x %s: %.3f mm (%s / %s)" % (c["a"], c["b"], c["distance_mm"], c["bodies"][0], c["bodies"][1]))
    else:
        L.append("None.")
    L.append("")
    L.append("## JLC bodies over another part's KiCad pads (area > %.2f mm^2)" % PAD_OVERLAP_MIN)
    L.append("")
    if res["body_over_pads"]:
        for c in sorted(res["body_over_pads"], key=lambda c: (c["body"], c["part"], c["pad"])):
            L.append("- %s body over %s pad %s: %.3f of %.3f mm^2%s" % (
                c["body"], c["part"], c["pad"], c["overlap_mm2"], c["pad_area_mm2"],
                "" if c["part_assembled"] else " (part not assembled)"))
    else:
        L.append("None.")
    L.append("")
    if res["collisions_3d_outline_only"]:
        L.append("Overlaps that appear only between JLC's 3D-model outlines (not the layer-99 bodies): " + ", ".join(
            "%s x %s (%.3f mm^2)" % (c["a"], c["b"], c["overlap_mm2"]) for c in res["collisions_3d_outline_only"]) + ".")
        L.append("")
    if res["bodies_off_board"]:
        L.append("JLC bodies extending past the board outline (KiCad courtyard outside the outline in brackets): " +
                 ", ".join("%s %.2f mm^2 (%s)" % (c["part"], c["outside_mm2"], c["kicad_courtyard_outside_mm2"])
                           for c in res["bodies_off_board"]) + ".")
        L.append("")
    if res["data_errors"]:
        L.append("## Missing JLC data")
        L.append("")
        for k, v in sorted(res["data_errors"].items()):
            L.append("- %s: %s" % (k, v))
        L.append("")
    L.append("Rerun: `python3 -I jlc_footprint_check.py %s %s %s`" % (res["board"], res["bom"], os.path.abspath(args.outdir)))
    with open(path, "w") as f:
        f.write("\n".join(L) + "\n")


# ----------------------------------------------------------------------------- plot
def _draw_geom(ax, g, **kw):
    if g is None or g.is_empty:
        return
    geoms = list(g.geoms) if hasattr(g, "geoms") else [g]
    for p in geoms:
        if isinstance(p, Polygon):
            x, y = p.exterior.xy
            ax.plot(x, y, **kw)


def _fill_geom(ax, g, **kw):
    if g is None or g.is_empty:
        return
    geoms = list(g.geoms) if hasattr(g, "geoms") else [g]
    for p in geoms:
        if isinstance(p, Polygon):
            x, y = p.exterior.xy
            ax.fill(x, y, **kw)


def plot(kfps, parts, outline, coll_refs, near_refs, collisions, near, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    TEXT, TEXT2, PAD, BODY, CRIT, SER = "#191919", "#666666", "#c8c8c8", "#257de0", "#dc3c3d", "#f18a59"
    fig, ax = plt.subplots(figsize=(16.6, 10.6), dpi=150)
    if outline is not None:
        _draw_geom(ax, outline, color=TEXT2, lw=0.8)
        minx, miny, maxx, maxy = outline.bounds
    else:
        minx, miny, maxx, maxy = 0, 0, 166, 100
    for ref, k in kfps.items():
        for p in k["pads"]:
            if p["onF"] and p["geom"] is not None:
                _fill_geom(ax, p["geom"], color=PAD, lw=0)
    for ref, e in parts.items():
        k = kfps.get(ref)
        if not k or k.get("body_board") is None:
            continue
        g = k["body_board"]
        if ref in coll_refs:
            _fill_geom(ax, g, color=CRIT, alpha=0.18, lw=0)
            _draw_geom(ax, g, color=CRIT, lw=1.4)
        elif ref in near_refs:
            _draw_geom(ax, g, color=SER, lw=1.1, ls="--")
        else:
            _draw_geom(ax, g, color=BODY, lw=0.6, ls=":" if e.get("body_source") == "kicad-courtyard" else "-")
        c = g.centroid
        important = ref in coll_refs or ref in near_refs or e.get("rotation_changes")
        ax.text(c.x, c.y, ref, fontsize=4.2 if not important else 5.5, ha="center", va="center",
                color=TEXT if important else TEXT2, fontweight="bold" if important else "normal")
    ax.set_xlim(minx - 1, maxx + 1)
    ax.set_ylim(maxy + 1, miny - 1)       # KiCad view: y down
    ax.set_aspect("equal")
    ax.set_xlabel("KiCad x (mm)", color=TEXT2)
    ax.set_ylabel("KiCad y (mm)", color=TEXT2)
    ax.tick_params(colors=TEXT2, labelsize=7)
    for s in ax.spines.values():
        s.set_visible(False)
    n_rot = sum(1 for e in parts.values() if e.get("rotation_changes"))
    ax.set_title("JLC library bodies placed at JLC rotation on the KiCad board (top view): %d collisions, "
                 "%d near misses (< %.2f mm), %d rotation changes" % (len(collisions), len(near), NEAR_MISS, n_rot),
                 color=TEXT, fontsize=10, loc="left")
    handles = [Line2D([], [], color=PAD, lw=6, label="KiCad pads (all footprints)"),
               Line2D([], [], color=BODY, lw=1, label="JLC body outline"),
               Line2D([], [], color=BODY, lw=1, ls=":", label="KiCad courtyard (no JLC body)"),
               Line2D([], [], color=CRIT, lw=1.6, label="Collision: body overlaps a body or another part's pad"),
               Line2D([], [], color=SER, lw=1.2, ls="--", label="Near miss (< %.2f mm)" % NEAR_MISS)]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0, -0.05), ncol=5, frameon=False, fontsize=7,
              labelcolor=TEXT)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


if __name__ == "__main__":
    main()
