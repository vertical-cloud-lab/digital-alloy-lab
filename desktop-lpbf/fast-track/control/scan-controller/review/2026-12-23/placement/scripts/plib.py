"""Independent parsers for the placement review (issue 551, 2026-12-23).

Written from scratch for this review; does not import or reuse export.py, jlc_footprint_check.py,
check_cpl_gerbers.py or check_cpl_landing.py.

- KiCad board: footprint ref, position, rotation and pad positions (KiCad frame, y down).
- Gerbers: pad flashes on F_Cu / F_Mask, as shapely polygons (Gerber frame, y up, mm).
- EasyEDA (JLC library) footprint: PAD records (10 mil units, y down) and symbol pin records.
"""
import json
import math
import re

from shapely.geometry import Point, Polygon, box, LineString
from shapely.ops import unary_union
from shapely import affinity

REPO_SC = "/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/control/scan-controller"
OUT = REPO_SC + "/review/2026-12-23/placement"
GERB = "/tmp/review/placement/gerb"
EASYEDA = "/tmp/review/easyeda"
MIL10 = 0.254  # one EasyEDA unit = 10 mil = 0.254 mm


# ----------------------------------------------------------------------------- S-expressions
_tok = re.compile(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()"]+')


def sexp_parse(text):
    stack = [[]]
    for m in _tok.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append([])
        elif t == ")":
            done = stack.pop()
            stack[-1].append(done)
        elif t.startswith('"'):
            stack[-1].append(t[1:-1].replace('\\"', '"'))
        else:
            stack[-1].append(t)
    return stack[0][0]


def _find(node, key):
    for ch in node:
        if isinstance(ch, list) and ch and ch[0] == key:
            return ch
    return None


def _findall(node, key):
    return [ch for ch in node if isinstance(ch, list) and ch and ch[0] == key]


def kicad_rot(dx, dy, deg):
    """KiCad: footprint angle is CCW as seen on screen, with y down."""
    a = math.radians(deg)
    return dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)


def kicad_footprints(path=REPO_SC + "/kicad/scan-controller.kicad_pcb"):
    root = sexp_parse(open(path).read())
    fps = []
    for fp in _findall(root, "footprint"):
        at = _find(fp, "at")
        x, y = float(at[1]), float(at[2])
        rot = float(at[3]) if len(at) > 3 else 0.0
        layer = _find(fp, "layer")[1]
        ref = None
        for p in _findall(fp, "property"):
            if p[1] == "Reference":
                ref = p[2]
        attr = _find(fp, "attr")
        pads = []
        for pd in _findall(fp, "pad"):
            num, ptype, shape = pd[1], pd[2], pd[3]
            pat = _find(pd, "at")
            px, py = float(pat[1]), float(pat[2])
            prot = float(pat[3]) if len(pat) > 3 else 0.0
            size = _find(pd, "size")
            w, h = float(size[1]), float(size[2])
            layers = _find(pd, "layers")[1:]
            dx, dy = kicad_rot(px, py, rot)
            # pad shape offset (drill (offset ox oy)) is in the pad's own frame; the pad angle in the
            # file is absolute (footprint angle included)
            drill = _find(pd, "drill")
            off = _find(drill, "offset") if drill else None
            if off:
                ox, oy = kicad_rot(float(off[1]), float(off[2]), prot)
                dx, dy = dx + ox, dy + oy
            net = _find(pd, "net")
            pads.append(dict(num=num, type=ptype, shape=shape, x=x + dx, y=y + dy, rel=(px, py),
                             rot=prot, w=w, h=h, layers=layers,
                             pcb_net=(net[2] if net and len(net) > 2 else (net[1] if net else None))))
        # silkscreen / fab graphics are not needed here
        fps.append(dict(ref=ref, lib=fp[1], x=x, y=y, rot=rot, layer=layer,
                        attr=(attr[1:] if attr else []), pads=pads))
    return fps


def kicad_to_gerber(x, y):
    """Verified in check_transform: X = x, Y = -y (KiCad origin = board's top-left)."""
    return x, -y


# ----------------------------------------------------------------------------- Gerbers
def gerber_flashes(path, functions=None):
    """Return list of dict(x, y, poly, func, aperture) for every flash in a Gerber file.

    functions: optional set of TA.AperFunction first fields to keep (e.g. {'SMDPad', 'ComponentPad'}).
    Aperture function is read from the raw file (gerbonara keeps the D-code number)."""
    from gerbonara import GerberFile
    from gerbonara.utils import MM
    from gerbonara import graphic_primitives as gp

    # map D-code -> aperture function from the raw text
    func_of = {}
    cur = None
    for line in open(path):
        m = re.match(r"G04 #@! TA\.AperFunction,([^*]*)\*", line)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r"%ADD(\d+)", line)
        if m:
            func_of[int(m.group(1))] = cur
            continue
        if line.startswith("G04 #@! TD"):
            cur = None
    g = GerberFile.open(path)
    out = []
    for o in g.objects:
        if type(o).__name__ != "Flash":
            continue
        num = getattr(o.aperture, "original_number", None)
        f = func_of.get(num)
        if functions is not None and (f is None or f.split(",")[0] not in functions):
            continue
        geoms = []
        for prim in o.to_primitives(unit=MM):
            geoms.append(prim_to_shapely(prim, gp))
        poly = unary_union([gg for gg in geoms if gg is not None and not gg.is_empty])
        out.append(dict(x=o.x, y=o.y, poly=poly, func=f, dcode=num, dark=o.polarity_dark))
    return out


def prim_to_shapely(prim, gp):
    t = type(prim).__name__
    if t == "Circle":
        return Point(prim.x, prim.y).buffer(prim.r, 32)
    if t == "Rectangle":
        r = box(prim.x - prim.w / 2, prim.y - prim.h / 2, prim.x + prim.w / 2, prim.y + prim.h / 2)
        if prim.rotation:
            r = affinity.rotate(r, prim.rotation, origin=(prim.x, prim.y), use_radians=True)
        return r
    if t == "ArcPoly":
        pts = list(prim.outline)
        if len(pts) >= 3:
            p = Polygon(pts)
            return p if p.is_valid else p.buffer(0)
        return None
    if t == "Line":
        return LineString([(prim.x1, prim.y1), (prim.x2, prim.y2)]).buffer(prim.width / 2, 16)
    if t == "Arc":
        cx, cy = prim.cx, prim.cy  # gerbonara graphic primitive: absolute center
        r = math.hypot(prim.x1 - cx, prim.y1 - cy)
        a1 = math.atan2(prim.y1 - cy, prim.x1 - cx)
        a2 = math.atan2(prim.y2 - cy, prim.x2 - cx)
        if prim.clockwise:
            while a2 >= a1:
                a2 -= 2 * math.pi
        else:
            while a2 <= a1:
                a2 += 2 * math.pi
        if abs(prim.x1 - prim.x2) < 1e-9 and abs(prim.y1 - prim.y2) < 1e-9:
            a2 = a1 + (-2 * math.pi if prim.clockwise else 2 * math.pi)
        n = max(8, int(abs(a2 - a1) / (math.pi / 32)))
        pts = [(cx + r * math.cos(a1 + (a2 - a1) * i / n), cy + r * math.sin(a1 + (a2 - a1) * i / n)) for i in range(n + 1)]
        return LineString(pts).buffer(prim.width / 2, 8)
    raise ValueError(t)


def gerber_ink(path):
    """All dark geometry of a Gerber layer (lines, arcs, flashes, regions) as one shapely geometry."""
    from gerbonara import GerberFile
    from gerbonara.utils import MM
    from gerbonara import graphic_primitives as gp
    g = GerberFile.open(path)
    geoms = []
    for o in g.objects:
        if not o.polarity_dark:
            continue
        try:
            for prim in o.to_primitives(unit=MM):
                gg = prim_to_shapely(prim, gp)
                if gg is not None and not gg.is_empty:
                    geoms.append(gg)
        except Exception as e:  # noqa: BLE001
            print("skip", type(o).__name__, e)
    return geoms


# ----------------------------------------------------------------------------- EasyEDA / JLC library
def load_easyeda(lcsc):
    return json.load(open(f"{EASYEDA}/{lcsc}.json"))["result"]


def easyeda_footprint(lcsc):
    """Pads in mm relative to the footprint origin (head.x, head.y), converted to a y-UP frame
    (so they can be rotated/translated straight into Gerber coordinates).

    Returns dict(title, origin=(hx, hy) in EasyEDA units, pads=[dict(num, shape, layer, cx, cy, poly, hole)],
    bbox_center=(cx, cy) of the pads in the same y-up mm frame, silk=[...])."""
    r = load_easyeda(lcsc)
    pk = r["packageDetail"]
    ds = pk["dataStr"]
    hx, hy = float(ds["head"]["x"]), float(ds["head"]["y"])

    def conv(px, py):
        return (px - hx) * MIL10, -(py - hy) * MIL10

    pads = []
    silk = []
    for s in ds["shape"]:
        t = s.split("~")
        if t[0] == "PAD":
            shape, x, y, w, h, layer, net, num = t[1], float(t[2]), float(t[3]), float(t[4]), float(t[5]), t[6], t[7], t[8]
            holer = float(t[9] or 0)
            pts = t[10]
            rot = float(t[11] or 0)
            cx, cy = conv(x, y)
            if shape == "ELLIPSE":
                poly = Point(cx, cy).buffer(w * MIL10 / 2, 32)
            elif shape in ("RECT", "POLYGON") and pts.strip():
                v = [float(q) for q in pts.split()]
                poly = Polygon([conv(v[i], v[i + 1]) for i in range(0, len(v), 2)])
                if not poly.is_valid:
                    poly = poly.buffer(0)
            elif shape == "OVAL":
                # stadium of w x h, rotated by rot (EasyEDA rotation is clockwise on its y-down canvas,
                # i.e. counter-clockwise in our y-up frame)
                ww, hh = w * MIL10, h * MIL10
                if ww >= hh:
                    core = LineString([(cx - (ww - hh) / 2, cy), (cx + (ww - hh) / 2, cy)]).buffer(hh / 2, 16)
                else:
                    core = LineString([(cx, cy - (hh - ww) / 2), (cx, cy + (hh - ww) / 2)]).buffer(ww / 2, 16)
                poly = affinity.rotate(core, -rot, origin=(cx, cy)) if rot else core
                if pts.strip():
                    # EasyEDA also stores the OVAL outline as points on some parts; prefer it
                    v = [float(q) for q in pts.split()]
                    if len(v) >= 6:
                        pp = Polygon([conv(v[i], v[i + 1]) for i in range(0, len(v), 2)])
                        if pp.is_valid and pp.area > 0:
                            poly = pp
            else:
                ww, hh = w * MIL10, h * MIL10
                poly = box(cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2)
                if rot:
                    poly = affinity.rotate(poly, -rot, origin=(cx, cy))
            pads.append(dict(num=num, shape=shape, layer=layer, cx=cx, cy=cy, poly=poly,
                             hole=holer * MIL10 * 2, rot=rot, net=net))
        elif t[0] == "TRACK" and t[2] in ("3",):  # top silkscreen
            v = [float(q) for q in t[4].split()]
            silk.append(("line", [conv(v[i], v[i + 1]) for i in range(0, len(v), 2)], float(t[1]) * MIL10))
        elif t[0] == "CIRCLE" and t[5] in ("3",):
            cx, cy = conv(float(t[1]), float(t[2]))
            silk.append(("circle", (cx, cy), float(t[3]) * MIL10))
        elif t[0] == "SOLIDREGION" and t[1] in ("3",):
            silk.append(("region", _svgpath_points(t[3], conv), 0))
        elif t[0] == "ARC" and t[2] in ("3",):
            silk.append(("arc", t[4], float(t[1]) * MIL10))
    if pads:
        allp = unary_union([p["poly"] for p in pads])
        minx, miny, maxx, maxy = allp.bounds
        bbc = ((minx + maxx) / 2, (miny + maxy) / 2)
    else:
        bbc = (0, 0)
    return dict(title=pk["title"], origin=(hx, hy), pads=pads, bbox_center=bbc, silk=silk, raw=ds)


def _svgpath_points(d, conv):
    nums = re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", d)
    v = [float(q) for q in nums]
    return [conv(v[i], v[i + 1]) for i in range(0, len(v) - 1, 2)]


def easyeda_symbol_pins(lcsc):
    """[(number, name)] from the symbol's P~ records (all sub-parts)."""
    r = load_easyeda(lcsc)
    out = []
    shapes = list(r["dataStr"].get("shape", []))
    # multi-part symbols keep sub-parts elsewhere
    for sp in r["dataStr"].get("subparts", []) or []:
        shapes += sp.get("dataStr", {}).get("shape", [])
    for s in shapes:
        if not s.startswith("P~"):
            continue
        seg = s.split("^^")
        head = seg[0].split("~")
        number = head[3]
        name = seg[3].split("~")[4] if len(seg) > 3 else ""
        out.append((number, name))
    return out


def place(ex, ey, mx, my, rot_deg, sign=+1):
    """Place an EasyEDA-local point (y-up mm) at CPL (mx, my) with rotation rot_deg.
    sign=+1: CPL rotation is counter-clockwise seen from the top (y-up frame)."""
    a = math.radians(sign * rot_deg)
    return mx + ex * math.cos(a) - ey * math.sin(a), my + ex * math.sin(a) + ey * math.cos(a)


def place_poly(poly, mx, my, rot_deg, sign=+1):
    p = affinity.rotate(poly, sign * rot_deg, origin=(0, 0))
    return affinity.translate(p, mx, my)


def read_cpl(path=REPO_SC + "/kicad/out/jlc/scan-controller-cpl.csv"):
    import csv
    rows = []
    with open(path, newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            rows.append(dict(ref=r["Designator"], x=float(r["Mid X"].replace("mm", "")),
                             y=float(r["Mid Y"].replace("mm", "")), layer=r["Layer"],
                             rot=float(r["Rotation"]), row=i + 2))  # row = line number in the file
    return rows


def read_bom(path=REPO_SC + "/kicad/out/jlc/scan-controller-bom.csv"):
    import csv
    m = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            for d in r["Designator"].split(","):
                m[d.strip()] = dict(comment=r["Comment"], footprint=r["Footprint"], lcsc=r["LCSC Part #"])
    return m
