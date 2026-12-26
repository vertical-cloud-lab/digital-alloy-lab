"""Where JLCPCB's own library footprint for each part number lands on this board's pads (this review's own code).

    python3 -I jlc_library_landing.py DUMP.json CPL.csv BOM.csv EASYEDA_DIR [OUT.json]

For every placement row: take the EasyEDA/JLCPCB library footprint of the row's part number, turn it by the row's
rotation (counter-clockwise seen from the top), put the center of its pads at the row's Mid X / Mid Y, and see which
board pad each numbered library pad lands on. A part is right when every library pad lands on the board pad with the
same number (or, for a part that reads the same both ways round, on a pad of the same net).
EASYEDA_DIR holds <C number>.easyeda.json files from https://easyeda.com/api/products/<C number>/components.
"""
import csv
import json
import math
import sys
from pathlib import Path

dump, cpl_f, bom_f, edir = sys.argv[1:5]
d = json.load(open(dump))
fp = {f["ref"]: f for f in d["footprints"]}
U = 0.254  # EasyEDA unit = 10 mil


def rot(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def library(cnum):
    j = json.load(open(Path(edir) / f"{cnum}.easyeda.json"))["result"]
    pk = j["packageDetail"]
    ds = pk["dataStr"]
    pads = []
    for s in ds["shape"]:
        t = s.split("~")
        if t[0] == "PAD":
            pads.append({"num": t[8], "x": float(t[2]) * U, "y": float(t[3]) * U, "w": float(t[4]) * U, "h": float(t[5]) * U, "shape": t[1],
                         "hole": float(t[9] or 0) * U * 2, "layer": t[6]})
    pins = {}
    for s in j["dataStr"]["shape"]:
        if s.startswith("P~"):
            seg = s.split("^^")
            name = seg[3].split("~")[4] if len(seg) > 3 else ""
            num = seg[4].split("~")[4] if len(seg) > 4 else ""
            pins[num] = name
    head = ds["head"]
    return {"name": pk.get("title", ""), "pads": pads, "pins": pins, "ox": float(head["x"]) * U, "oy": float(head["y"]) * U,
            "sym": j.get("title", ""), "cpara": j["dataStr"]["head"].get("c_para", {})}


bom = {}
for r in csv.DictReader(open(bom_f)):
    for ref in r["Designator"].replace(" ", "").split(","):
        bom[ref] = r
rows = list(csv.DictReader(open(cpl_f)))
out = {}
bad = []
for r in rows:
    ref = r["Designator"]
    x, y, a = float(r["Mid X"].replace("mm", "")), -float(r["Mid Y"].replace("mm", "")), float(r["Rotation"])
    cnum = bom[ref]["LCSC Part #"]
    lib = library(cnum)
    bp = [p for p in fp[ref]["pads"] if p["num"] != "" and (p["type"] in ("smd", "thru_hole"))]
    lp = [p for p in lib["pads"] if p["num"] != ""]
    if not lp:
        out[ref] = {"lcsc": cnum, "lib": lib["name"], "error": "library footprint has no numbered pads"}
        bad.append((ref, cnum, "no numbered pads in the library footprint"))
        continue
    cx = (min(p["x"] for p in lp) + max(p["x"] for p in lp)) / 2
    cy = (min(p["y"] for p in lp) + max(p["y"] for p in lp)) / 2
    res = {}
    for turn in (0, 90, 180, 270):
        same, other_net, worst = 0, 0, 0.0
        detail = []
        for p in lp:
            dx, dy = rot(p["x"] - cx, p["y"] - cy, a + turn)
            px, py = x + dx, y + dy
            near = min(bp, key=lambda q: math.hypot(q["x"] - px, q["y"] - py))
            dist = math.hypot(near["x"] - px, near["y"] - py)
            mine = [q for q in bp if q["num"] == p["num"]]
            nets_same = bool(mine) and near["net"] == mine[0]["net"]
            if near["num"] == p["num"]:
                same += 1
            elif not nets_same:
                other_net += 1
            worst = max(worst, dist)
            detail.append((p["num"], near["num"], round(dist, 3), near["net"]))
        res[turn] = {"same_number": same, "lands_on_other_net": other_net, "worst_offset": round(worst, 3), "detail": detail}
    r0 = res[0]
    # offset of the library's own origin from its pad center, in the board frame
    ox, oy = rot(lib["ox"] - cx, lib["oy"] - cy, a)
    best = max(res, key=lambda t: (res[t]["same_number"], -res[t]["worst_offset"]))
    ok = r0["same_number"] == len(lp) and r0["worst_offset"] < 0.6 and len(lp) == len({p["num"] for p in bp}) or (r0["lands_on_other_net"] == 0 and r0["worst_offset"] < 0.6)
    out[ref] = {"lcsc": cnum, "lib": lib["name"], "lib_pads": len(lp), "board_pads": len(bp), "cpl_rotation": a, "as_placed": {k: v for k, v in r0.items() if k != "detail"},
                "best_extra_turn": best, "origin_minus_pad_center": [round(ox, 3), round(oy, 3)], "pins": lib["pins"], "ok": bool(ok)}
    if not ok or best != 0 and res[best]["same_number"] > r0["same_number"]:
        bad.append((ref, cnum, lib["name"], f"rotation {a}", {k: v for k, v in r0.items() if k != "detail"}, f"best extra turn {best}", r0["detail"][:10]))
print(f"{len(rows)} placement rows, {sum(1 for v in out.values() if v.get('ok'))} land pad for pad (same number, or same net for a part that reads the same both ways), {len(bad)} to look at:")
for b in bad:
    print("  ", b)
print("\npad count differences between the library footprint and the board footprint:")
for ref, v in out.items():
    if v.get("lib_pads") != v.get("board_pads"):
        print(f"   {ref:5} {v['lcsc']:10} {v['lib'][:44]:44} library {v.get('lib_pads')} pads, board {v.get('board_pads')}")
print("\nworst pad offsets as placed (library pad center to board pad center, over 0.25 mm):")
for ref, v in sorted(out.items(), key=lambda kv: -kv[1].get("as_placed", {}).get("worst_offset", 0)):
    if v.get("as_placed", {}).get("worst_offset", 0) > 0.25:
        print(f"   {ref:5} {v['lcsc']:10} {v['lib'][:44]:44} {v['as_placed']['worst_offset']:.2f} mm, library origin minus pad center {v['origin_minus_pad_center']}")
if len(sys.argv) > 5:
    json.dump(out, open(sys.argv[5], "w"), indent=1)
