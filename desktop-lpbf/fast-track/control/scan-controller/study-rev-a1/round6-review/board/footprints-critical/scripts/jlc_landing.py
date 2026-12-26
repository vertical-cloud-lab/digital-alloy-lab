#!/usr/bin/env python3
"""Place JLCPCB's library footprint for each BOM line on the board with its CPL row and see where its pads land.

Usage (run with -I, the library JSON files are downloaded data):
    python3 -I jlc_landing.py <board_pads.json from board_pads.py> <bom.csv> <cpl.csv> <dir with Cxxxx.easyeda.json> <out.json>

Conventions used (and tested by this script on every two-pad and SOT part of the board, see the summary it prints):
  * Library footprint units are 10 mil (0.254 mm); x to the right, y DOWN, as on EasyEDA's canvas.
  * The library footprint's own origin is the canvas origin in its head (head.x, head.y).
  * JLCPCB puts that origin at (Mid X, -Mid Y) in board mm (the CPL's Y is negated: board y points down).
  * Rotation is counter-clockwise in degrees, seen from the top of the board, applied to the library footprint as drawn.
  A second candidate origin, the center of the bounding box of the library pads, is evaluated too; the summary
  says for which parts the two differ and which one lands the pads.

For each part: library pad N -> the board pad numbered N (distance between centers), and the board pad nearest to
library pad N whatever its number (shows a turned or mirrored placement). Also pin names from the library symbol.
"""
import csv
import json
import math
import os
import sys

U = 0.254  # mm per EasyEDA unit


def parse_fp(pkg):
    ds = pkg["dataStr"]
    ox, oy = float(ds["head"]["x"]), float(ds["head"]["y"])
    pads, holes, body, silk, marks = [], [], [], [], []
    for s in ds["shape"]:
        f = s.split("~")
        k = f[0]
        if k == "PAD":
            try:
                cx, cy, w, h = float(f[2]), float(f[3]), float(f[4]), float(f[5])
            except ValueError:
                continue
            rot = float(f[11]) if len(f) > 11 and f[11] not in ("", None) else 0.0
            hole_r = float(f[9]) if f[9] else 0.0
            hole_len = float(f[13]) if len(f) > 13 and f[13] else 0.0
            pts = [float(v) for v in f[10].split()] if f[10] else []
            ext = None
            if pts:
                xs, ys = pts[0::2], pts[1::2]
                ext = [(min(xs) - ox) * U, (min(ys) - oy) * U, (max(xs) - ox) * U, (max(ys) - oy) * U]
            pads.append(dict(num=f[8], shape=f[1], lx=(cx - ox) * U, ly=(cy - oy) * U, w=w * U, h=h * U, rot=rot,
                             layer=f[6], hole_d=2 * hole_r * U, hole_len=hole_len * U,
                             plated=(f[15] if len(f) > 15 else ""), ext=ext))
        elif k == "HOLE":
            holes.append(dict(lx=(float(f[1]) - ox) * U, ly=(float(f[2]) - oy) * U, d=2 * float(f[3]) * U))
        elif k == "SOLIDREGION" and f[1] in ("99", "100", "101"):
            nums = []
            for tok in f[3].replace("M", " ").replace("L", " ").replace("Z", " ").replace(",", " ").split():
                try:
                    nums.append(float(tok))
                except ValueError:
                    pass
            if len(nums) >= 4 and f[4] == "solid":
                xs, ys = nums[0::2], nums[1::2]
                rec = dict(layer=f[1], bbox=[(min(xs) - ox) * U, (min(ys) - oy) * U, (max(xs) - ox) * U, (max(ys) - oy) * U])
                (body if f[1] == "99" else marks).append(rec)
        elif k == "TRACK" and f[2] in ("3", "13", "15", "12"):
            nums = [float(v) for v in f[4].split()]
            xs, ys = nums[0::2], nums[1::2]
            silk.append(dict(layer=f[2], pts=[[(x - ox) * U, (y - oy) * U] for x, y in zip(xs, ys)]))
        elif k == "CIRCLE":
            try:
                marks.append(dict(layer=f[5], circle=[(float(f[1]) - ox) * U, (float(f[2]) - oy) * U, float(f[3]) * U]))
            except (ValueError, IndexError):
                pass
    return dict(origin=[ox, oy], pads=pads, holes=holes, body=body, silk=silk, marks=marks)


def parse_symbol_pins(sym):
    """pin number -> pin name from the library symbol (the 'P~' shapes)."""
    out = {}
    for s in sym["dataStr"]["shape"]:
        if not s.startswith("P~"):
            continue
        seg = s.split("^^")
        head = seg[0].split("~")
        spice = head[3] if len(head) > 3 else ""
        name = seg[3].split("~")[4] if len(seg) > 3 and len(seg[3].split("~")) > 4 else ""
        num = seg[4].split("~")[4] if len(seg) > 4 and len(seg[4].split("~")) > 4 else ""
        out[num or spice] = dict(name=name, spice=spice)
    return out


def place(lx, ly, mx, my, rot_ccw):
    """library local (y down) -> board mm (y down). mx, my are the CPL's Mid X and Mid Y as written (my negative)."""
    t = math.radians(rot_ccw)
    xu, yu = lx, -ly                         # y up
    xr = xu * math.cos(t) - yu * math.sin(t)
    yr = xu * math.sin(t) + yu * math.cos(t)
    return mx + xr, (-my) - yr


def main():
    pads_json, bom_path, cpl_path, jdir, out_path = sys.argv[1:6]
    board = json.load(open(pads_json))
    ref_lcsc = {}
    for r in csv.DictReader(open(bom_path, newline="")):
        for x in r["Designator"].split(","):
            ref_lcsc[x.strip()] = r["LCSC Part #"].strip()
    cpl = {}
    for r in csv.DictReader(open(cpl_path, newline="")):
        cpl[r["Designator"].strip()] = (float(r["Mid X"].replace("mm", "")), float(r["Mid Y"].replace("mm", "")),
                                         float(r["Rotation"]), r["Layer"])
    cache = {}
    out = {}
    for ref in sorted(cpl, key=lambda s: (s.rstrip("0123456789"), int("".join(c for c in s if c.isdigit()) or 0))):
        c = ref_lcsc.get(ref)
        rec = dict(lcsc=c, cpl=list(cpl[ref]))
        if not c:
            rec["error"] = "in the CPL but not in the BOM"
            out[ref] = rec
            continue
        if ref not in board:
            rec["error"] = "in the CPL but not on the board"
            out[ref] = rec
            continue
        if c not in cache:
            p = os.path.join(jdir, c + ".easyeda.json")
            try:
                res = json.load(open(p))["result"]
                cache[c] = (parse_fp(res["packageDetail"]), parse_symbol_pins(res), res["packageDetail"].get("title"))
            except Exception as e:      # noqa: BLE001
                cache[c] = (None, None, str(e))
        fp, sym, title = cache[c]
        if fp is None:
            rec["error"] = "no library footprint: " + str(title)
            out[ref] = rec
            continue
        mx, my, rot, layer = cpl[ref]
        b = board[ref]
        # board copper pads only (skip paste-only apertures and unnumbered pads)
        bp = [p for p in b["pads"] if p["num"] != "" and any(l.endswith(".Cu") or l == "*.Cu" for l in p["layers"])]
        lp = fp["pads"]
        # candidate origins
        xs = [p["lx"] for p in lp]
        ys = [p["ly"] for p in lp]
        bbc = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2) if lp else (0, 0)
        exts = [p["ext"] for p in lp if p["ext"]]
        if exts:
            bbe = ((min(e[0] for e in exts) + max(e[2] for e in exts)) / 2,
                   (min(e[1] for e in exts) + max(e[3] for e in exts)) / 2)
        else:
            bbe = bbc
        rec.update(jlc_footprint=title, kicad_fpid=b["fpid"], kicad_pos=[b["x"], b["y"]], kicad_rot=b["rot"],
                   lib_origin_minus_pad_center_bbox=[round(-bbc[0], 4), round(-bbc[1], 4)],
                   lib_origin_minus_pad_extent_bbox=[round(-bbe[0], 4), round(-bbe[1], 4)],
                   n_lib_pads=len(lp), n_board_pads=len(bp))
        res = {}
        for cname, (ox, oy) in (("canvas_origin", (0.0, 0.0)), ("pad_bbox_center", bbe)):
            rows = []
            for p in lp:
                X, Y = place(p["lx"] - ox, p["ly"] - oy, mx, my, rot)
                same = [q for q in bp if q["num"] == p["num"]]
                d_same = min((math.hypot(q["x"] - X, q["y"] - Y) for q in same), default=None)
                near = min(bp, key=lambda q: math.hypot(q["x"] - X, q["y"] - Y)) if bp else None
                d_near = math.hypot(near["x"] - X, near["y"] - Y) if near else None
                rows.append(dict(lib_pad=p["num"], at=[round(X, 3), round(Y, 3)],
                                 d_same=None if d_same is None else round(d_same, 3),
                                 nearest=None if near is None else near["num"],
                                 d_nearest=None if d_near is None else round(d_near, 3),
                                 nearest_net=None if near is None else near["net"]))
            ds = [r["d_same"] for r in rows if r["d_same"] is not None]
            wrong = [r for r in rows if r["nearest"] != r["lib_pad"] and r["d_nearest"] is not None and r["d_nearest"] < 0.6]
            res[cname] = dict(max_d_same=max(ds) if ds else None, n_no_same=sum(1 for r in rows if r["d_same"] is None),
                              n_wrong_nearest=len(wrong), rows=rows)
        rec["landing"] = res
        rec["lib_pads"] = [dict(num=p["num"], lx=round(p["lx"], 3), ly=round(p["ly"], 3), w=round(p["w"], 3),
                                h=round(p["h"], 3), rot=p["rot"], hole_d=round(p["hole_d"], 3),
                                hole_len=round(p["hole_len"], 3), shape=p["shape"], layer=p["layer"]) for p in lp]
        rec["lib_holes"] = fp["holes"]
        rec["lib_body"] = fp["body"]
        rec["lib_marks"] = fp["marks"]
        rec["lib_silk"] = fp["silk"]
        rec["symbol_pins"] = sym
        out[ref] = rec
    json.dump(out, open(out_path, "w"), indent=1)

    # summary
    print(f"{'ref':5s} {'LCSC':10s} {'rot':>5s} {'pads lib/brd':>12s} {'max d (origin)':>14s} {'max d (bbox ctr)':>16s} "
          f"{'origin-bbox':>15s}  library footprint")
    for ref, r in out.items():
        if "error" in r:
            print(f"{ref:5s} {str(r['lcsc']):10s} ERROR {r['error']}")
            continue
        a, bb = r["landing"]["canvas_origin"], r["landing"]["pad_bbox_center"]
        off = r["lib_origin_minus_pad_extent_bbox"]
        flag = ""
        if a["max_d_same"] is None or a["max_d_same"] > 0.15 or a["n_wrong_nearest"]:
            flag = "  <--"
        print(f"{ref:5s} {r['lcsc']:10s} {r['cpl'][2]:5.0f} {r['n_lib_pads']:5d}/{r['n_board_pads']:<5d} "
              f"{str(a['max_d_same']):>14s} {str(bb['max_d_same']):>16s} {off[0]:7.3f},{off[1]:7.3f}  {r['jlc_footprint']}"
              f"{flag}{' wrong-nearest=' + str(a['n_wrong_nearest']) if a['n_wrong_nearest'] else ''}"
              f"{' unnumbered-on-board=' + str(a['n_no_same']) if a['n_no_same'] else ''}")


if __name__ == "__main__":
    main()
