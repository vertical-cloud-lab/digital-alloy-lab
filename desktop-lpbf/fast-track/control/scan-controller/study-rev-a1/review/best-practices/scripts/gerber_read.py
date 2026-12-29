"""Read facts straight from the fabrication files (Gerber and Excellon), without KiCad, as a second way to check
what the board-file scripts report.

Usage: python3 -I gerber_read.py <folder with the unzipped Gerbers> <out.json>

Reports: silkscreen stroke length by line width; pad openings in the paste and mask layers by size; and, for every
drilled hole of via size, whether the top or bottom solder mask has an opening over it.
Only the Gerber features KiCad writes are handled: circle, rectangle, obround, RoundRect and FreePoly (outline
macro) apertures, and linear draws. An aperture is kept as (kind, X extent, Y extent, X offset, Y offset, outline):
the extents and offsets describe its bounding box as plotted, and the outline is set for FreePoly shapes only.
"""
import collections
import glob
import json
import math
import os
import re
import sys

folder, out_path = sys.argv[1], sys.argv[2]


def read_gerber(path):
    txt = open(path, encoding="latin-1").read()
    fs = re.search(r"%FSLAX(\d)(\d)Y(\d)(\d)\*%", txt)
    scale = 10 ** int(fs.group(2))
    # outline macros (primitive 4): "4,exposure,n,x0,y0,...,xn,yn,rotation"
    macros = {}
    for m in re.finditer(r"%AM([A-Za-z_0-9]+)\*([^%]*)%", txt):
        for prim in m.group(2).replace("\n", "").split("*"):
            f = prim.split(",")
            if f[0].strip() == "4" and not any("$" in v for v in f[1:-1]):      # literal outlines only (RoundRect is sized by its arguments)
                n = int(f[2])
                macros[m.group(1)] = [(float(f[3 + 2 * i]), float(f[4 + 2 * i])) for i in range(n + 1)]
    aps = {}
    for m in re.finditer(r"%ADD(\d+)([A-Za-z_0-9]+),?([^*]*)\*%", txt):
        code, kind, par = int(m.group(1)), m.group(2), [float(x) for x in m.group(3).split("X") if x]
        if kind == "C":
            aps[code] = ("C", par[0], par[0], 0.0, 0.0, None)
        elif kind in ("R", "O"):
            aps[code] = (kind, par[0], par[1], 0.0, 0.0, None)
        elif kind == "RoundRect":
            r, xs, ys = par[0], par[1:9:2], par[2:9:2]
            aps[code] = ("RR", max(xs) - min(xs) + 2 * r, max(ys) - min(ys) + 2 * r, 0.0, 0.0, None)
        elif kind in macros:
            t = math.radians(par[0] if par else 0.0)        # the macro's one argument is its rotation, counterclockwise
            pts = [(px * math.cos(t) - py * math.sin(t), px * math.sin(t) + py * math.cos(t)) for px, py in macros[kind]]
            xs, ys = [q[0] for q in pts], [q[1] for q in pts]
            aps[code] = ("Poly", max(xs) - min(xs), max(ys) - min(ys), (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, pts)
        else:
            aps[code] = (kind, None, None, 0.0, 0.0, None)
    body = re.sub(r"%[^%]*%", "", txt)
    cur, x, y, region = None, 0.0, 0.0, False
    draws, flashes = collections.defaultdict(float), []
    for cmd in body.split("*"):
        cmd = cmd.strip()
        if not cmd:
            continue
        if cmd == "G36":
            region = True
            continue
        if cmd == "G37":
            region = False
            continue
        m = re.fullmatch(r"(?:G54)?D(\d+)", cmd)
        if m and int(m.group(1)) >= 10:
            cur = int(m.group(1))
            continue
        m = re.fullmatch(r"(?:G0?[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+)?(?:J-?\d+)?D0?([123])", cmd)
        if not m:
            continue
        nx = int(m.group(1)) / scale if m.group(1) else x
        ny = int(m.group(2)) / scale if m.group(2) else y
        op = m.group(3)
        if op == "1" and not region and cur in aps:
            draws[cur] += math.hypot(nx - x, ny - y)
        elif op == "3" and cur in aps:
            flashes.append((cur, nx, ny))
        x, y = nx, ny
    return aps, draws, flashes


def find(pattern):
    hits = glob.glob(os.path.join(folder, pattern))
    return hits[0] if hits else None


R = {}
# ---- silkscreen: stroke length per line width
for side, pat in (("top", "*F_Silkscreen*"), ("bottom", "*B_Silkscreen*")):
    p = find(pat)
    if not p:
        continue
    aps, draws, flashes = read_gerber(p)
    by_w = collections.defaultdict(float)
    for code, length in draws.items():
        by_w[round(aps[code][1], 3)] += length
    R[f"silkscreen_{side}_stroke_mm_by_width"] = {str(k): round(v, 1) for k, v in sorted(by_w.items())}

# ---- paste and mask: openings by size
for name, pat in (("paste_top", "*F_Paste*"), ("mask_top", "*F_Mask*"), ("mask_bottom", "*B_Mask*")):
    p = find(pat)
    aps, draws, flashes = read_gerber(p)
    c = collections.Counter()
    for code, x, y in flashes:
        k, a, b = aps[code][:3]
        c[(k, round(min(a, b), 3), round(max(a, b), 3)) if a is not None else (k, None, None)] += 1
    R[f"{name}_openings_by_size"] = [dict(shape=k[0], w=k[1], l=k[2], n=n) for k, n in sorted(c.items(), key=lambda kv: (kv[0][1] or 0, kv[0][2] or 0))]
    R[f"{name}_flash_count"] = len(flashes)
    R[f"{name}_openings_of_a_shape_not_read"] = sum(1 for code, x, y in flashes if aps[code][1] is None)
    R[f"_{name}"] = (aps, flashes)

# ---- drilled holes, and mask openings over the via-size ones
holes, tool, tools = [], None, {}
for p in glob.glob(os.path.join(folder, "*PTH.drl")):
    plated = "NPTH" not in os.path.basename(p)
    for line in open(p, encoding="latin-1"):
        line = line.strip()
        m = re.fullmatch(r"T(\d+)C([\d.]+)", line)
        if m:
            tools[(p, int(m.group(1)))] = float(m.group(2))
            continue
        m = re.fullmatch(r"T(\d+)", line)
        if m:
            tool = (p, int(m.group(1)))
            continue
        m = re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line)
        if m and tool in tools:
            holes.append((tools[tool], float(m.group(1)), float(m.group(2)), plated))
R["drill_count_by_size"] = {f"{d:.2f}{'' if pl else ' non-plated'}": n for (d, pl), n in sorted(collections.Counter((h[0], h[3]) for h in holes).items())}


def inside(pts, x, y):
    """Point in polygon (even-odd rule)."""
    hit = False
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


def opened(side, x, y):
    aps, flashes = R[f"_mask_{side}"]
    for code, fx, fy in flashes:
        k, a, b, dx, dy, pts = aps[code]
        if a is None:
            continue
        if abs(fx + dx - x) <= a / 2 + 1e-6 and abs(fy + dy - y) <= b / 2 + 1e-6:      # a, b are the opening's X and Y extents as plotted
            if pts is None or inside(pts, x - fx, y - fy):
                return (k, round(a, 3), round(b, 3))
    return None


small = [h for h in holes if h[0] <= 0.45]
top = [(h, opened("top", h[1], h[2])) for h in small]
bot = [(h, opened("bottom", h[1], h[2])) for h in small]
R["via_size_holes"] = len(small)
R["via_size_holes_under_a_top_mask_opening"] = [dict(x=round(h[1], 3), y=round(-h[2], 3), drill=h[0], opening=o) for h, o in top if o]
R["via_size_holes_under_a_bottom_mask_opening"] = [dict(x=round(h[1], 3), y=round(-h[2], 3), drill=h[0], opening=o) for h, o in bot if o]
# ---- every paste opening has a mask opening over it; every component hole is open in the mask on both sides
paste_aps, paste_flashes = R["_paste_top"]


def touches(side, x, y, w, h):
    """True if a w x h box at (x, y) overlaps any mask opening on that side (boxes; paste may be offset from its pad on purpose)."""
    aps, flashes = R[f"_mask_{side}"]
    for code, fx, fy in flashes:
        k, a, b, dx, dy, pts = aps[code]
        if a is not None and abs(fx + dx - x) < (a + w) / 2 and abs(fy + dy - y) < (b + h) / 2:
            return True
    return False


def box(ap, x, y):
    """Center and size of an aperture's bounding box when flashed at (x, y)."""
    return x + ap[3], y + ap[4], ap[1], ap[2]


R["paste_openings_with_center_off_the_mask_opening"] = [dict(x=round(bx, 3), y=round(-by, 3), size=[round(w, 3), round(h, 3)])
                                                        for bx, by, w, h in (box(paste_aps[code], x, y) for code, x, y in paste_flashes if paste_aps[code][1] is not None)
                                                        if not opened("top", bx, by)]
R["paste_openings_touching_no_top_mask_opening"] = [dict(x=round(bx, 3), y=round(-by, 3), size=[round(w, 3), round(h, 3)])
                                                    for bx, by, w, h in (box(paste_aps[code], x, y) for code, x, y in paste_flashes if paste_aps[code][1] is not None)
                                                    if not touches("top", bx, by, w, h)]
comp = [h for h in holes if h[0] > 0.45]
R["component_holes"] = len(comp)
R["component_holes_not_open_in_top_mask"] = [dict(x=round(h[1], 3), y=round(-h[2], 3), drill=h[0]) for h in comp if not opened("top", h[1], h[2])]
R["component_holes_not_open_in_bottom_mask"] = [dict(x=round(h[1], 3), y=round(-h[2], 3), drill=h[0]) for h in comp if not opened("bottom", h[1], h[2])]
# ---- registration between files: every mask opening sits on a copper pad of the same layer side, and every drilled
#      hole sits inside a copper pad on both outer layers (flash coordinates compared, to 1 um)
for side, pat in (("top", "*F_Cu*"), ("bottom", "*B_Cu*")):
    cu_aps, cu_draws, cu_flashes = read_gerber(find(pat))
    at = collections.defaultdict(list)
    for code, x, y in cu_flashes:
        at[(round(x, 3), round(y, 3))].append(code)
    m_aps, m_flashes = R[f"_mask_{side}"]
    R[f"mask_{side}_openings_with_no_copper_pad_at_the_same_point"] = [dict(x=round(x, 3), y=round(-y, 3)) for code, x, y in m_flashes if (round(x, 3), round(y, 3)) not in at]
    off = []
    for d, x, y, plated in holes:
        ok = False
        for code, fx, fy in cu_flashes:
            k, a, b, dx, dy, pts = cu_aps[code]
            if a is not None and abs(fx + dx - x) <= a / 2 - d / 2 + 1e-6 and abs(fy + dy - y) <= b / 2 - d / 2 + 1e-6:
                ok = True
                break
        if not ok:
            off.append(dict(x=round(x, 3), y=round(-y, 3), drill=d))
    R[f"holes_not_inside_a_{side}_copper_pad"] = off
R["files"] = sorted(os.path.basename(f) for f in glob.glob(os.path.join(folder, "*")) if os.path.isfile(f))
for k in [k for k in R if k.startswith("_")]:
    del R[k]
json.dump(R, open(out_path, "w"), indent=1)
print(json.dumps({k: v for k, v in R.items() if "openings_by_size" not in k})[:2500])
print("paste openings narrower than 0.45 mm:", [o for o in R["paste_top_openings_by_size"] if o["w"] and o["w"] < 0.45])
