"""Check the JLC CPL against the Gerbers JLC receives (issue 551, 2026-12-22).

JLC's placement preview draws its own library footprint for each part at the CPL's Mid X / Mid Y and Rotation, over
the Gerber layers. This script does the same from the files in out/gerbers/ and out/jlc/:

* Gerbers: the board outline from Edge_Cuts, every copper pad's shape from F_Cu (pad apertures only, no vias or
  tracks), the paste openings from F_Paste and the plated holes from the PTH drill file. Shapes and positions all come
  from these files; the KiCad board is used only to say which pads belong to which part (the Gerbers carry no
  component attributes).
* Every CPL point must lie inside the outline and inside its own part's pads (the convex hull of their Gerber shapes).
* With JLC's footprints cached (jlc_footprint_check.py --fetch fills /tmp/dl/easyeda): each JLC pad, placed at the CPL
  point and rotation, must land inside one of its own part's Gerber pads; JLC's pin 1 must land on KiCad's pad 1 where
  pins match by number; and every paste opening must lie under a placed pad.

    python3 -I check_cpl_gerbers.py [--cache /tmp/dl/easyeda] [--before OLD_CPL.csv [--before-label NAME]]

--before draws an earlier CPL in the figure's first panel (for example the Dec 21 one, git show f6f40ae:<path>).
Writes out/jlc_footprint_check/cpl_on_gerbers.json and cpl_on_gerbers.png.
"""
import argparse
import ast
import csv
import datetime
import json
import math
import operator
import pathlib
import re
import sys

import pcbnew
from shapely import affinity
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import jlc_footprint_check as J  # noqa: E402

OUT = HERE / "out"
GERB = OUT / "gerbers"
CPL = OUT / "jlc" / "scan-controller-cpl.csv"
BOM = OUT / "jlc" / "scan-controller-bom.csv"
PAD_FUNCTIONS = {"SMDPad", "ComponentPad", "HeatsinkPad", "ConnectorPad", "TestPad", "CastellatedPad", "WasherPad"}
TOL = 0.05  # mm: a point counts as on a pad within this distance of its copper


# ----------------------------------------------------------------------------- Gerber (RS-274X, as KiCad writes it)
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def _num(expr, params):
    """Value of an aperture-macro expression ($n, numbers, + - x /), without eval."""
    s = re.sub(r"\$(\d+)", lambda m: "(%r)" % (params[int(m.group(1)) - 1] if int(m.group(1)) <= len(params) else 0.0),
               expr.strip()).replace("x", "*").replace("X", "*")

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return float(n.value)
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            return -ev(n.operand) if isinstance(n.op, ast.USub) else ev(n.operand)
        raise ValueError("unsupported macro expression: %r" % expr)
    return ev(ast.parse(s, mode="eval"))


def _macro_geom(prims, params):
    g = None
    for p in prims:
        f = [_num(v, params) for v in p.split(",")]
        code, expo = int(f[0]), f[1]
        if code == 1:                                   # circle: exposure, diameter, x, y[, rotation]
            s = Point(f[3], f[4]).buffer(f[2] / 2, 32)
            s = affinity.rotate(s, f[5] if len(f) > 5 else 0.0, origin=(0, 0))
        elif code == 20:                                # vector line: exposure, width, x1, y1, x2, y2, rotation
            s = LineString([(f[3], f[4]), (f[5], f[6])]).buffer(f[2] / 2, cap_style="flat")
            s = affinity.rotate(s, f[7], origin=(0, 0))
        elif code == 21:                                # center line: exposure, w, h, x, y, rotation
            s = box(f[4] - f[2] / 2, f[5] - f[3] / 2, f[4] + f[2] / 2, f[5] + f[3] / 2)
            s = affinity.rotate(s, f[6], origin=(0, 0))
        elif code == 4:                                 # outline: exposure, n, x0, y0, ..., xn, yn, rotation
            n = int(f[2])
            s = Polygon([(f[3 + 2 * k], f[4 + 2 * k]) for k in range(n + 1)]).buffer(0)
            s = affinity.rotate(s, f[5 + 2 * n], origin=(0, 0))
        elif code == 5:                                 # polygon: exposure, vertices, x, y, diameter, rotation
            n = int(f[2])
            s = Polygon([(f[3] + f[5] / 2 * math.cos(2 * math.pi * k / n), f[4] + f[5] / 2 * math.sin(2 * math.pi * k / n))
                         for k in range(n)])
            s = affinity.rotate(s, f[6], origin=(0, 0))
        else:
            raise ValueError("aperture macro primitive %d not handled" % code)
        g = s if g is None else (g.union(s) if expo else g.difference(s))
    return g


def _std_aperture(t, p):
    if t == "C":
        return Point(0, 0).buffer(p[0] / 2, 32)
    if t == "R":
        return box(-p[0] / 2, -p[1] / 2, p[0] / 2, p[1] / 2)
    if t == "O":
        w, h = p[0], p[1]
        if abs(w - h) < 1e-9:
            return Point(0, 0).buffer(w / 2, 32)
        seg = [(-(w - h) / 2, 0), ((w - h) / 2, 0)] if w > h else [(0, -(h - w) / 2), (0, (h - w) / 2)]
        return LineString(seg).buffer(min(w, h) / 2, 32)
    if t == "P":
        n, rot = int(p[1]), (p[2] if len(p) > 2 else 0.0)
        return affinity.rotate(Polygon([(p[0] / 2 * math.cos(2 * math.pi * k / n), p[0] / 2 * math.sin(2 * math.pi * k / n))
                                        for k in range(n)]), rot, origin=(0, 0))
    raise ValueError("aperture %s not handled" % t)


def _arc(x0, y0, x1, y1, i, j, cw, step_deg=2.0):
    cx, cy = x0 + i, y0 + j
    r = math.hypot(x0 - cx, y0 - cy)
    a0, a1 = math.atan2(y0 - cy, x0 - cx), math.atan2(y1 - cy, x1 - cx)
    if cw:
        while a1 >= a0 - 1e-12:
            a1 -= 2 * math.pi
    else:
        while a1 <= a0 + 1e-12:
            a1 += 2 * math.pi
    n = max(2, int(abs(a1 - a0) / math.radians(step_deg)) + 1)
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def read_gerber(path):
    """Flashes (x, y, aperture code), aperture shapes and functions, and drawn paths (for the profile)."""
    text = pathlib.Path(path).read_text()
    dec, macros, ap_shape, ap_fn = 6, {}, {}, {}
    flashes, paths, regions = [], [], []
    cur_fn, d, x, y, mode, in_region, contour = None, None, 0.0, 0.0, 1, False, []
    pos, n = 0, len(text)
    while pos < n:
        if text[pos] in " \r\n\t":
            pos += 1
            continue
        if text[pos] == "%":
            end = text.index("%", pos + 1)
            ext, pos = text[pos + 1:end].strip(), end + 1
            if ext.startswith("FS"):
                dec = int(re.match(r"FSLAX(\d)(\d)Y\d\d", ext).group(2))
            elif ext.startswith("MO") and not ext.startswith("MOMM"):
                raise ValueError("%s: units are not mm" % path)
            elif ext.startswith("AM"):
                blocks = [b.strip() for b in ext[2:].split("*")]
                macros[blocks[0]] = [b for b in blocks[1:] if b and not b.startswith("0 ") and b != "0" and "=" not in b]
            elif ext.startswith("ADD"):
                m = re.match(r"ADD(\d+)([^,*]+)(?:,([^*]*))?", ext)
                code, tmpl = int(m.group(1)), m.group(2)
                params = [float(v) for v in m.group(3).split("X")] if m.group(3) else []
                ap_shape[code] = _macro_geom(macros[tmpl], params) if tmpl in macros else _std_aperture(tmpl, params)
                ap_fn[code] = cur_fn
            elif ext.startswith("LPC"):
                raise ValueError("%s: clear polarity not handled" % path)
            continue
        end = text.index("*", pos)
        w, pos = text[pos:end].strip(), end + 1
        if w.startswith("G04"):
            m = re.search(r"TA\.AperFunction,([A-Za-z]+)", w)
            if m:
                cur_fn = m.group(1)
            elif re.search(r"#@! TD", w):
                cur_fn = None
            continue
        m = re.match(r"G0?([123])(?!\d)", w)
        if m:
            mode, w = int(m.group(1)), w[m.end():]
        if w in ("G36", "G37"):
            if w == "G37" and len(contour) > 2:
                regions.append(Polygon(contour).buffer(0))
            in_region, contour = w == "G36", []
            continue
        if re.fullmatch(r"G7[45]|M02|", w):
            continue
        m = re.fullmatch(r"D(\d+)", w)
        if m and int(m.group(1)) >= 10:
            d = int(m.group(1))
            continue
        m = re.fullmatch(r"(?:X([+-]?\d+))?(?:Y([+-]?\d+))?(?:I([+-]?\d+))?(?:J([+-]?\d+))?(?:D0?([123]))?", w)
        if not m:
            raise ValueError("%s: cannot read %r" % (path, w))
        nx = int(m.group(1)) / 10 ** dec if m.group(1) else x
        ny = int(m.group(2)) / 10 ** dec if m.group(2) else y
        i = int(m.group(3)) / 10 ** dec if m.group(3) else 0.0
        j = int(m.group(4)) / 10 ** dec if m.group(4) else 0.0
        op = int(m.group(5)) if m.group(5) else 1
        if op == 3:
            flashes.append((nx, ny, d))
        elif op == 1:
            pts = [(x, y), (nx, ny)] if mode == 1 else _arc(x, y, nx, ny, i, j, cw=(mode == 2))
            if in_region:
                contour.extend(pts if not contour else pts[1:])
            else:
                paths.append((pts, d))
        elif op == 2 and in_region:
            if len(contour) > 2:
                regions.append(Polygon(contour).buffer(0))
            contour = [(nx, ny)]
        x, y = nx, ny
    return dict(flashes=flashes, shapes=ap_shape, functions=ap_fn, paths=paths, regions=regions)


def read_drill(path):
    hits, tools, fn, tool, metric = [], {}, None, None, False
    for line in pathlib.Path(path).read_text().splitlines():
        line = line.strip()
        m = re.search(r"TA\.AperFunction,([^,]+),([^,]+),(\w+)", line)
        if m:
            fn = m.group(3)
            continue
        if line == "METRIC" or line.startswith("METRIC,"):
            metric = True
        m = re.fullmatch(r"T(\d+)C([\d.]+)", line)
        if m:
            tools[int(m.group(1))] = (float(m.group(2)), fn)
            continue
        m = re.fullmatch(r"T(\d+)", line)
        if m:
            tool = int(m.group(1))
            continue
        m = re.match(r"X([+-]?[\d.]+)Y([+-]?[\d.]+)", line)
        if m and tool in tools:
            hits.append((float(m.group(1)), float(m.group(2)), tools[tool][0], tools[tool][1]))
    if not metric:
        raise ValueError("%s: not metric" % path)
    return hits


def board_outline(profile):
    lines = []
    for pts, _ in profile["paths"]:
        p = [(round(a, 3), round(b, 3)) for a, b in pts]
        lines.extend(LineString([p[k], p[k + 1]]) for k in range(len(p) - 1) if p[k] != p[k + 1])
    polys = list(polygonize(unary_union(lines)))
    if not polys:
        raise ValueError("Edge_Cuts does not close")
    return max(polys, key=lambda g: g.area)


# ----------------------------------------------------------------------------- CPL, BOM, board
def read_cpl(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows.append(dict(ref=r["Designator"].strip(), x=float(r["Mid X"].replace("mm", "")),
                             y=float(r["Mid Y"].replace("mm", "")), rot=int(float(r["Rotation"])) % 360,
                             layer=r["Layer"].strip()))
    return rows


def read_bom(path):
    lcsc = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            for ref in r["Designator"].split(","):
                lcsc[ref.strip()] = r["LCSC Part #"].strip()
    return lcsc


def kicad_pads(board):
    """{ref: [(pad number, Gerber-frame x, y)]}: each pad's shape center, with KiCad's y flipped (Gerber y = -y)."""
    out = {}
    for fp in board.GetFootprints():
        lst = []
        for p in fp.Pads():
            if not p.IsOnLayer(pcbnew.F_Cu):
                continue
            c = p.ShapePos(pcbnew.F_Cu) if hasattr(p, "ShapePos") else p.GetPosition()
            lst.append((p.GetNumber(), pcbnew.ToMM(c.x), -pcbnew.ToMM(c.y)))
        out[fp.GetReference()] = lst
    return out


def to_gerber(geom, mx, my, r):
    """JLC local geometry (EasyEDA frame, mm, y down) placed at CPL (Mid X, Mid Y, Rotation) in the Gerber frame (y up)."""
    c, s = J.COSSIN[r]
    return affinity.affine_transform(geom, [c, s, s, -c, mx, my])


# ----------------------------------------------------------------------------- the check
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=J.DEFAULT_CACHE)
    ap.add_argument("--before", default=None, help="an earlier CPL to draw in the first panel")
    ap.add_argument("--before-label", default=None, help="how to name it in the JSON (default: its path)")
    args = ap.parse_args()
    cache = pathlib.Path(args.cache)

    prof = read_gerber(GERB / "scan-controller-Edge_Cuts.gm1")
    outline = board_outline(prof)
    cu = read_gerber(GERB / "scan-controller-F_Cu.gtl")
    paste = read_gerber(GERB / "scan-controller-F_Paste.gtp")
    pth = read_drill(GERB / "scan-controller-PTH.drl")
    pads = [dict(x=x, y=y, geom=affinity.translate(cu["shapes"][d], x, y), fn=cu["functions"][d])
            for x, y, d in cu["flashes"] if cu["functions"].get(d) in PAD_FUNCTIONS]
    pastes = [affinity.translate(paste["shapes"][d], x, y) for x, y, d in paste["flashes"]]
    tree = STRtree([p["geom"] for p in pads])

    def pads_at(x, y, tol=TOL):
        q = Point(x, y)
        return [int(k) for k in tree.query(q.buffer(tol)) if pads[int(k)]["geom"].distance(q) <= tol]

    board = pcbnew.LoadBoard(str(HERE / "scan-controller.kicad_pcb"))
    kp = kicad_pads(board)
    owner = {}                       # Gerber pad index -> (ref, KiCad pad number)
    unmatched_kicad = []
    for ref, lst in kp.items():
        for num, x, y in lst:
            hit = [k for k in pads_at(x, y, 0.01) if math.hypot(pads[k]["x"] - x, pads[k]["y"] - y) <= 0.01] or pads_at(x, y, 0.0)
            if not hit:
                unmatched_kicad.append((ref, num, round(x, 3), round(y, 3)))
                continue
            owner.setdefault(hit[0], (ref, num))
    own = {}
    for k, (ref, num) in owner.items():
        own.setdefault(ref, []).append(k)

    cpl = read_cpl(CPL)
    lcsc = read_bom(BOM)
    fit = {}
    rj = OUT / "jlc_footprint_check" / "result.json"
    if rj.exists():
        fit = json.loads(rj.read_text()).get("parts", {})

    parts, claimed, placed_geoms = {}, {}, []
    n_inside = n_on_own = n_jlc_parts = n_jlc_pads = n_jlc_ok = 0
    misses, wrong, pin1_bad, uncached = [], [], [], []
    for row in cpl:
        ref, mx, my, r = row["ref"], row["x"], row["y"], row["rot"]
        e = dict(cpl=[mx, my, r], layer=row["layer"], lcsc=lcsc.get(ref))
        inside = outline.contains(Point(mx, my))
        n_inside += inside
        mine = own.get(ref, [])
        e["gerber_pads"] = len(mine)
        if mine:
            hull = unary_union([pads[k]["geom"] for k in mine]).convex_hull
            on = hull.buffer(TOL).contains(Point(mx, my))
            cx, cy = MultiPoint([(pads[k]["x"], pads[k]["y"]) for k in mine]).envelope.centroid.coords[0]
            e.update(inside_outline=inside, inside_own_pads=on, from_pad_center_mm=round(math.hypot(mx - cx, my - cy), 3))
            n_on_own += on
        else:
            e.update(inside_outline=inside, inside_own_pads=False, note="no Gerber pads matched to this part")
        f = cache / ("%s.json" % lcsc.get(ref, ""))
        if lcsc.get(ref) and f.exists():
            jfp = J.parse_easyeda(f)
            n_jlc_parts += 1
            mapping = (fit.get(ref) or {}).get("pin_mapping") or ""
            res = []
            for jp in jfp["pads"]:
                px, py = to_gerber(Point(jp["x"], jp["y"]), mx, my, r).coords[0]
                hit = pads_at(px, py)
                n_jlc_pads += 1
                ok_own = [k for k in hit if k in mine]
                if jp.get("geom") is not None:
                    placed_geoms.append((ref, to_gerber(jp["geom"], mx, my, r)))
                if ok_own:
                    n_jlc_ok += 1
                    k = ok_own[0]
                    claimed.setdefault(k, set()).add(ref)
                    res.append((jp["num"], owner[k][1], 0.0))
                elif hit:
                    wrong.append((ref, jp["num"], [owner.get(k) for k in hit]))
                    res.append((jp["num"], None, None))
                else:
                    d = min((pads[k]["geom"].distance(Point(px, py)) for k in mine), default=None)
                    misses.append((ref, jp["num"], round(px, 3), round(py, 3), None if d is None else round(d, 3)))
                    res.append((jp["num"], None, d))
            p1 = [kn for jn, kn, _ in res if jn == "1"]
            by_number = "by pin number" in mapping
            e.update(jlc_pads=len(res), jlc_pads_on_own_gerber_pads=sum(1 for _, kn, _ in res if kn is not None),
                     jlc_pin1_on_kicad_pad=p1[0] if p1 else None, pin_mapping=mapping)
            if by_number and p1 and p1[0] != "1":
                pin1_bad.append((ref, p1[0]))
        else:
            uncached.append(ref)
        parts[ref] = e

    shared = {k: sorted(v) for k, v in claimed.items() if len(v) > 1}
    cpl_refs = {r["ref"] for r in cpl}
    unused_cu = {}
    for k in range(len(pads)):
        o = owner.get(k, ("?", "?"))
        if o[0] not in cpl_refs:
            unused_cu.setdefault(o[0], 0)
            unused_cu[o[0]] += 1
    # paste openings: under a placed JLC pad, else under a Gerber pad of a CPL part (parts without cached footprints)
    pg_tree = STRtree([g for _, g in placed_geoms]) if placed_geoms else None
    no_part = []
    for g in pastes:
        c = g.representative_point()
        under = pg_tree is not None and any(placed_geoms[int(k)][1].buffer(TOL).contains(c) for k in pg_tree.query(c))
        if not under:
            ks = pads_at(c.x, c.y)
            refs = {owner.get(k, ("?",))[0] for k in ks}
            if not (refs & set(uncached)):
                no_part.append(dict(at=[round(c.x, 3), round(c.y, 3)], copper_owner=sorted(refs)))

    before = None
    if args.before:
        old = read_cpl(args.before)
        before = dict(file=args.before_label or args.before, rows=len(old), inside_outline=sum(outline.contains(Point(o["x"], o["y"])) for o in old),
                      mid_y_range=[min(o["y"] for o in old), max(o["y"] for o in old)])

    minx, miny, maxx, maxy = outline.bounds
    summary = dict(
        generated_utc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        how="Shapes and positions from out/gerbers (Edge_Cuts, F_Cu pad apertures, F_Paste, PTH drill); pads tied to "
            "parts by the KiCad board's pad list; JLC footprints from the EasyEDA library (jlc_footprint_check.py's "
            "cache), placed at each CPL row's Mid X / Mid Y and Rotation. Tolerance %.2f mm." % TOL,
        gerbers=dict(outline_bounds_mm=[round(v, 3) for v in (minx, miny, maxx, maxy)], copper_pads=len(pads),
                     paste_openings=len(pastes), pth_hits=len(pth), kicad_pads_without_a_gerber_pad=unmatched_kicad),
        cpl=dict(file=str(CPL.relative_to(HERE)), rows=len(cpl), inside_outline=n_inside, inside_own_pads=n_on_own,
                 mid_x_range=[min(r["x"] for r in cpl), max(r["x"] for r in cpl)],
                 mid_y_range=[min(r["y"] for r in cpl), max(r["y"] for r in cpl)]),
        jlc_overlay=dict(parts=n_jlc_parts, pads=n_jlc_pads, pads_on_own_gerber_pad=n_jlc_ok, misses=misses,
                         on_another_parts_pad=wrong, pin1_not_on_kicad_pad1=pin1_bad,
                         gerber_pads_claimed_by_two_parts=shared, parts_without_cached_footprint=uncached),
        paste_openings_with_no_part=no_part,
        copper_pads_of_parts_not_in_cpl=dict(sorted(unused_cu.items())),
        before=before,
        parts=parts,
    )
    dst = OUT / "jlc_footprint_check"
    dst.mkdir(parents=True, exist_ok=True)
    (dst / "cpl_on_gerbers.json").write_text(json.dumps(summary, indent=1) + "\n")
    print("outline", summary["gerbers"]["outline_bounds_mm"], "| copper pads", len(pads), "| paste", len(pastes),
          "| KiCad pads with no Gerber pad", len(unmatched_kicad))
    print("CPL rows %d: inside outline %d, inside own pads %d; Mid Y %.3f..%.3f" %
          (len(cpl), n_inside, n_on_own, summary["cpl"]["mid_y_range"][0], summary["cpl"]["mid_y_range"][1]))
    print("JLC overlay: %d parts, %d pads, %d on their own Gerber pad; misses %d, on another part's pad %d, "
          "pin 1 off %s, shared pads %d, uncached %d" % (n_jlc_parts, n_jlc_pads, n_jlc_ok, len(misses), len(wrong),
                                                         pin1_bad, len(shared), len(uncached)))
    print("paste openings with no part:", no_part)
    print("copper pads of parts not in the CPL:", dict(sorted(unused_cu.items())))
    if before:
        print("before:", before)
    plot(dst / "cpl_on_gerbers.png", outline, pads, pastes, cpl, placed_geoms, own, args.before and read_cpl(args.before),
         summary)


# ----------------------------------------------------------------------------- figure
def plot(path, outline, pads, pastes, cpl, placed, own, old, summary):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    INK, INK2, GRID = "#191919", "#666666", "#d9d9d9"
    PAD, BLUE, ORANGE = "#bdbdbd", "#257de0", "#f47230"

    def poly(ax, g, **kw):
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "Polygon" and not p.is_empty:
                ax.fill(*p.exterior.xy, **kw)

    def base(ax):
        ax.plot(*outline.exterior.xy, color=INK, lw=1.2)
        for p in pads:
            poly(ax, p["geom"], color=PAD, lw=0)
        ax.set_aspect("equal")
        ax.tick_params(colors=INK2, labelsize=9)
        for s in ax.spines.values():
            s.set_color(GRID)

    zoom_refs = ["PS1", "PS2", "C18", "C19", "C33", "D7"]
    fig = plt.figure(figsize=(15, 11.5), dpi=150)
    gs = fig.add_gridspec(2, 2, width_ratios=[0.86, 1.62], height_ratios=[1.0, 0.7], hspace=0.2, wspace=0.1)
    a0, a1, a2 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, :])

    base(a0)
    if old:
        a0.scatter([o["x"] for o in old], [o["y"] for o in old], s=10, color=ORANGE, lw=0)
        b = summary["before"]
        a0.set_title("Dec 21 CPL: %d of %d points on the board\n(Mid Y %+.1f to %+.1f mm)" %
                     (b["inside_outline"], b["rows"], b["mid_y_range"][0], b["mid_y_range"][1]), fontsize=11, color=INK)
    a0.set_xlim(-8, 174)
    a0.set_ylim(-106, 106)
    a0.axhline(0, color=GRID, lw=0.8, zorder=0)
    a0.set_xlabel("Gerber X (mm)", fontsize=9, color=INK2)
    a0.set_ylabel("Gerber Y (mm)", fontsize=9, color=INK2)

    base(a1)
    for _, g in placed:
        poly(a1, g, color=BLUE, alpha=0.75, lw=0)
    a1.scatter([r["x"] for r in cpl], [r["y"] for r in cpl], s=4, color=INK, lw=0, zorder=5)
    c, o = summary["cpl"], summary["jlc_overlay"]
    a1.set_title("New CPL: %d of %d points on the board and on their own pads\nJLC footprints at the CPL (%d parts): "
                 "%d of %d pads on their own Gerber pad" % (c["inside_own_pads"], c["rows"], o["parts"],
                                                            o["pads_on_own_gerber_pad"], o["pads"]), fontsize=11, color=INK)
    a1.set_xlim(-3, 169)
    a1.set_ylim(-103, 3)
    a1.set_xlabel("Gerber X (mm)", fontsize=9, color=INK2)

    base(a2)
    for ref, g in placed:
        if ref in zoom_refs:
            poly(a2, g, color=BLUE, alpha=0.75, lw=0)
    zk = [k for ref in zoom_refs for k in own.get(ref, [])]
    zx0, zy0, zx1, zy1 = unary_union([pads[k]["geom"] for k in zk]).bounds
    for r in cpl:
        if r["ref"] in zoom_refs:
            a2.scatter([r["x"]], [r["y"]], s=22, color=INK, lw=0, zorder=5)
            a2.annotate(r["ref"], (r["x"], r["y"]), xytext=(6, 6), textcoords="offset points", fontsize=12, color=INK,
                        fontweight="bold", bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    a2.set_xlim(zx0 - 3, zx1 + 3)
    a2.set_ylim(zy0 - 3, zy1 + 3)
    a2.set_title("Close-up: PS1, PS2 and the parts moved on Dec 21 (C18, C19, C33, D7)", fontsize=11, color=INK)
    a2.set_xlabel("Gerber X (mm)", fontsize=9, color=INK2)
    a1.add_patch(plt.Rectangle((zx0 - 3, zy0 - 3), zx1 - zx0 + 6, zy1 - zy0 + 6, fill=False, ec=INK2, lw=1, ls="--"))

    handles = [Line2D([], [], color=INK, lw=1.2, label="board outline (Edge_Cuts)"),
               Patch(color=PAD, label="copper pads (F_Cu)"),
               Line2D([], [], marker="o", ls="", color=ORANGE, label="Dec 21 CPL point"),
               Patch(color=BLUE, alpha=0.75, label="JLC footprint pads at the new CPL"),
               Line2D([], [], marker="o", ls="", color=INK, ms=4, label="new CPL point")]
    fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False, fontsize=10, labelcolor=INK)
    fig.suptitle("Scan controller CPL over the Gerbers JLC receives (measured from the files, not simulated)",
                 fontsize=13, color=INK, y=0.99)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    print("figure:", path)


if __name__ == "__main__":
    main()
