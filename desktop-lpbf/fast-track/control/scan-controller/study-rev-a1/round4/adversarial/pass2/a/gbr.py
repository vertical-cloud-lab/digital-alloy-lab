# gbr.py : a small Gerber reader for KiCad's plots (RS-274X, mm, 4.6): flashes, draws, regions -> shapely shapes
import re, math
from shapely.geometry import Point, Polygon, LineString, box
from shapely import affinity
def arc_pts(x0, y0, x1, y1, cx, cy, cw, n=48):
    a0 = math.atan2(y0 - cy, x0 - cx); a1 = math.atan2(y1 - cy, x1 - cx); r = math.hypot(x0 - cx, y0 - cy)
    if cw:
        if a1 >= a0: a1 -= 2 * math.pi
    else:
        if a1 <= a0: a1 += 2 * math.pi
    k = max(2, int(abs(a1 - a0) / (2 * math.pi) * n) + 1)
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / k), cy + r * math.sin(a0 + (a1 - a0) * i / k)) for i in range(1, k + 1)]
def read(path):
    """-> list of dicts {kind: flash|draw|region, geom: shapely, ap: aperture name/params, w: draw width, pos}; y is flipped to KiCad's (down)"""
    txt = open(path).read()
    aps = {}; macros = {}
    for m in re.finditer(r"%AM([^*]+)\*(.*?)%", txt, re.S): macros[m.group(1)] = m.group(2)
    for m in re.finditer(r"%ADD(\d+)([A-Za-z0-9_]+),?([^*]*)\*%", txt):
        aps[int(m.group(1))] = (m.group(2), [float(v) for v in m.group(3).split("X") if v != ""])
    def ap_shape(d, x, y):
        kind, p = aps[d]
        if kind == "C": return Point(x, y).buffer(p[0] / 2, 24)
        if kind == "R": return box(x - p[0] / 2, y - p[1] / 2, x + p[0] / 2, y + p[1] / 2)
        if kind == "O":
            w, h = p[0], p[1]
            if w >= h: return LineString([(x - (w - h) / 2, y), (x + (w - h) / 2, y)]).buffer(h / 2, 16) if w > h else Point(x, y).buffer(h / 2, 24)
            return LineString([(x, y - (h - w) / 2), (x, y + (h - w) / 2)]).buffer(w / 2, 16)
        if kind == "RoundRect":
            r = p[0]; pts = [(x + p[1 + 2 * i], y - p[2 + 2 * i]) for i in range(4)]
            return Polygon(pts).buffer(r, 12)
        if kind.startswith("FreePoly"):
            body = macros[kind]; nums = None
            for line in body.split("*"):
                line = line.strip()
                if line.startswith("4,1,"):
                    f = line.split(","); n = int(f[2]); vals = [float(v) for v in f[3:3 + 2 * (n + 1)]]; rot = float(f[3 + 2 * (n + 1)].replace("$1", str(p[0] if p else 0)))
                    poly = Polygon([(vals[2 * i], vals[2 * i + 1]) for i in range(n + 1)]); poly = affinity.rotate(poly, rot, origin=(0, 0))
                    poly = affinity.scale(poly, 1, -1, origin=(0, 0)); return affinity.translate(poly, x, y)
        return Point(x, y).buffer(0.05)
    out = []; x = y = 0.0; cur = None; interp = 1; region = None; pol = "D"
    body = re.sub(r"%AM.*?%", "", txt, flags=re.S)
    for cmd in body.replace("\n", "").split("*"):
        cmd = cmd.strip().strip("%")
        if not cmd or cmd.startswith("G04"): continue
        if cmd.startswith("LP"): pol = cmd[2]; continue
        if cmd == "G36": region = []; continue
        if cmd == "G37":
            if region and len(region) >= 3: out.append({"kind": "region", "geom": Polygon(region).buffer(0), "pol": pol})
            region = None; continue
        m = re.match(r"^(G0?[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?(D0?[123])?$", cmd)
        if cmd in ("G01", "G1"): interp = 1; continue
        if cmd in ("G02", "G2"): interp = 2; continue
        if cmd in ("G03", "G3"): interp = 3; continue
        if re.match(r"^D(\d+)$", cmd) and int(cmd[1:]) >= 10: cur = int(cmd[1:]); continue
        if not m or cmd in ("G75", "G74", "M02", "G90", "G71"): continue
        if m.group(1): interp = int(m.group(1)[-1])
        nx = int(m.group(2)) / 1e6 if m.group(2) is not None else x
        ny = -int(m.group(3)) / 1e6 if m.group(3) is not None else y
        op = m.group(6)
        if op in ("D01", "D1") or (op is None and (m.group(2) or m.group(3))):
            if interp == 1: pts = [(x, y), (nx, ny)]
            else:
                ci = int(m.group(4) or 0) / 1e6; cj = -int(m.group(5) or 0) / 1e6
                # y is flipped, so the sense of rotation flips too
                pts = [(x, y)] + arc_pts(x, y, nx, ny, x + ci, y + cj, cw=(interp == 3))
            if region is not None:
                if not region: region.append(pts[0])
                region.extend(pts[1:])
            else:
                w = aps[cur][1][0] if aps[cur][0] == "C" else min(aps[cur][1][:2])
                out.append({"kind": "draw", "geom": LineString(pts).buffer(w / 2, 8) if pts[0] != pts[-1] or len(pts) > 2 else Point(pts[0]).buffer(w / 2, 8), "w": w, "pts": pts, "pol": pol, "ap": cur})
        elif op in ("D02", "D2"):
            if region is not None and region and len(region) >= 3:
                out.append({"kind": "region", "geom": Polygon(region).buffer(0), "pol": pol}); region = []
            elif region is not None: region = []
        elif op in ("D03", "D3"):
            out.append({"kind": "flash", "geom": ap_shape(cur, nx, ny), "pos": (nx, ny), "ap": aps[cur], "pol": pol})
        x, y = nx, ny
    return out
def drills(path):
    tools = {}; hits = []; t = None; x = y = None
    for line in open(path):
        line = line.strip()
        m = re.match(r"^T(\d+)C([\d.]+)", line)
        if m: tools[int(m.group(1))] = float(m.group(2)); continue
        m = re.match(r"^T(\d+)$", line)
        if m: t = int(m.group(1)); continue
        m = re.match(r"^X(-?[\d.]+)Y(-?[\d.]+)(?:G85X(-?[\d.]+)Y(-?[\d.]+))?$", line)
        if m and t:
            hits.append({"x": float(m.group(1)), "y": -float(m.group(2)), "d": tools[t], "slot": (float(m.group(3)), -float(m.group(4))) if m.group(3) else None})
    return tools, hits
