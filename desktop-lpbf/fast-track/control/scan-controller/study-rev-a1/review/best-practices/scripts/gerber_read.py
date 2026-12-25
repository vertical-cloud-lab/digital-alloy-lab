"""Read facts straight from the fabrication files (Gerber and Excellon), without KiCad, as a second way to check
what the board-file scripts report.

Usage: python3 -I gerber_read.py <folder with the unzipped Gerbers> <out.json>

Reports: silkscreen stroke length by line width; pad openings in the paste and mask layers by size; and, for every
drilled hole of via size, whether the top or bottom solder mask has an opening over it.
Only the Gerber features KiCad writes are handled (circle, rectangle, obround and RoundRect apertures, linear draws).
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
    aps = {}
    for m in re.finditer(r"%ADD(\d+)([A-Za-z_0-9]+),?([^*]*)\*%", txt):
        code, kind, par = int(m.group(1)), m.group(2), [float(x) for x in m.group(3).split("X") if x]
        if kind == "C":
            aps[code] = ("C", par[0], par[0])
        elif kind in ("R", "O"):
            aps[code] = (kind, par[0], par[1])
        elif kind == "RoundRect":
            r, xs, ys = par[0], par[1:9:2], par[2:9:2]
            aps[code] = ("RR", max(xs) - min(xs) + 2 * r, max(ys) - min(ys) + 2 * r)
        else:
            aps[code] = (kind, None, None)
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
        k, a, b = aps[code]
        c[(k, round(min(a, b), 3), round(max(a, b), 3)) if a is not None else (k, None, None)] += 1
    R[f"{name}_openings_by_size"] = [dict(shape=k[0], w=k[1], l=k[2], n=n) for k, n in sorted(c.items(), key=lambda kv: (kv[0][1] or 0, kv[0][2] or 0))]
    R[f"{name}_flash_count"] = len(flashes)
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


def opened(side, x, y):
    aps, flashes = R[f"_mask_{side}"]
    for code, fx, fy in flashes:
        k, a, b = aps[code]
        if a is None:
            continue
        if abs(fx - x) <= a / 2 + 1e-6 and abs(fy - y) <= b / 2 + 1e-6:      # a, b are the opening's X and Y extents as plotted
            return (k, round(a, 3), round(b, 3))
    return None


small = [h for h in holes if h[0] <= 0.45]
top = [(h, opened("top", h[1], h[2])) for h in small]
bot = [(h, opened("bottom", h[1], h[2])) for h in small]
R["via_size_holes"] = len(small)
R["via_size_holes_under_a_top_mask_opening"] = [dict(x=round(h[1], 3), y=round(-h[2], 3), drill=h[0], opening=o) for h, o in top if o]
R["via_size_holes_under_a_bottom_mask_opening"] = [dict(x=round(h[1], 3), y=round(-h[2], 3), drill=h[0], opening=o) for h, o in bot if o]
for k in [k for k in R if k.startswith("_")]:
    del R[k]
json.dump(R, open(out_path, "w"), indent=1)
print(json.dumps({k: v for k, v in R.items() if "openings_by_size" not in k})[:2500])
print("paste openings narrower than 0.45 mm:", [o for o in R["paste_top_openings_by_size"] if o["w"] and o["w"] < 0.45])
