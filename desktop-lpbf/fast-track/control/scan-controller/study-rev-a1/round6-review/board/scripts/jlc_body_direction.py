"""Which way JLCPCB's library body points for the parts that fit their holes both ways round (this review's own code).

    python3 -I jlc_body_direction.py DUMP.json CPL.csv BOM.csv EASYEDA_DIR

For each through-hole or tall part: the outline JLCPCB's library draws for the body (its silkscreen and document
lines, and the box of its 3D model), turned and placed by the placement row, against the KiCad footprint's F.Fab
outline on the board. A connector mounted backwards would show its body on the wrong side of its pins.
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

dump, cpl_f, bom_f, edir = sys.argv[1:5]
d = json.load(open(dump))
fp = {f["ref"]: f for f in d["footprints"]}
U = 0.254
bom = {}
for r in csv.DictReader(open(bom_f)):
    for ref in r["Designator"].replace(" ", "").split(","):
        bom[ref] = r["LCSC Part #"]
cpl = {r["Designator"]: (float(r["Mid X"].replace("mm", "")), -float(r["Mid Y"].replace("mm", "")), float(r["Rotation"])) for r in csv.DictReader(open(cpl_f))}


def rot(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def fab_box(f):
    pts = []
    for g in f["graphics"]:
        if g["layer"] == "F.Fab":
            for k in ("start", "end", "mid", "center"):
                if k in g:
                    pts.append(g[k])
            pts += [q for q in g.get("pts", []) if isinstance(q, list)]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)) if pts else None


for ref in sys.argv[5:] or ["J1", "J2", "J3", "J4", "J9", "JP1", "JP2", "PS1", "PS2", "C1", "L1", "SW2", "A1", "U21", "U20"]:
    j = json.load(open(Path(edir) / f"{bom[ref]}.easyeda.json"))["result"]
    ds = j["packageDetail"]["dataStr"]
    ox, oy = float(ds["head"]["x"]), float(ds["head"]["y"])
    pts, model = [], None
    pads = []
    for s in ds["shape"]:
        t = s.split("~")
        if t[0] == "PAD":
            pads.append(((float(t[2]) - ox) * U, (float(t[3]) - oy) * U))
        elif t[0] == "TRACK" and t[2] in ("3", "13", "12", "15", "99", "100", "101"):
            nums = [float(v) for v in t[4].split(" ") if v]
            pts += [((nums[i] - ox) * U, (nums[i + 1] - oy) * U) for i in range(0, len(nums) - 1, 2)]
        elif t[0] == "SVGNODE":
            a = json.loads(s.split("~", 1)[1])["attrs"]
            c = [float(v) for v in a["c_origin"].split(",")]
            model = ((c[0] - ox) * U, (c[1] - oy) * U, float(a["c_width"]) * U, float(a["c_height"]) * U, a.get("c_rotation"), a.get("z"), a.get("title"))
    x, y, r = cpl[ref]
    # the library is placed with the center of its pad centers on the placement point
    cx = (min(p[0] for p in pads) + max(p[0] for p in pads)) / 2
    cy = (min(p[1] for p in pads) + max(p[1] for p in pads)) / 2
    tp = [(x + rot(px - cx, py - cy, r)[0], y + rot(px - cx, py - cy, r)[1]) for px, py in pts]
    lib = (min(p[0] for p in tp), min(p[1] for p in tp), max(p[0] for p in tp), max(p[1] for p in tp)) if tp else None
    f = fp[ref]
    fb = fab_box(f)
    pp = [(p["x"], p["y"]) for p in f["pads"] if p["num"]]
    pc = (sum(p[0] for p in pp) / len(pp), sum(p[1] for p in pp) / len(pp))
    line = f"{ref:4} {bom[ref]:10} rot {r:5.0f}  board pads center ({pc[0]:.2f}, {pc[1]:.2f})  KiCad fab box " + (f"x {fb[0]:.2f}..{fb[2]:.2f} y {fb[1]:.2f}..{fb[3]:.2f}" if fb else "none")
    line += "  | JLCPCB outline " + (f"x {lib[0]:.2f}..{lib[2]:.2f} y {lib[1]:.2f}..{lib[3]:.2f}" if lib else "none")
    if model:
        mx, my = rot(model[0] - cx, model[1] - cy, r)
        w, h = (model[2], model[3]) if int(round(r / 90)) % 2 == 0 else (model[3], model[2])
        line += f"  | 3D model box center ({x + mx:.2f}, {y + my:.2f}) size {w:.2f} x {h:.2f} -> x {x + mx - w / 2:.2f}..{x + mx + w / 2:.2f} y {y + my - h / 2:.2f}..{y + my + h / 2:.2f} ({model[6]}, z {model[5]}, model rotation {model[4]})"
    print(line)
