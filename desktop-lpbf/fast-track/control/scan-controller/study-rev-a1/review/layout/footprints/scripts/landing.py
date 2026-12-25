#!/usr/bin/env python3
"""Place JLC's library footprint for each CPL row the way JLC does, and see where its pads land on the board's pads.

    python3 landing.py r2.json scan-controller-bom.csv scan-controller-cpl.csv <dir with EasyEDA JSON> out_dir

JLC's convention: the CPL's Mid X / Mid Y is where the library footprint's origin goes, in the Gerbers' frame (x right,
y up), and Rotation turns the library footprint counterclockwise, seen from the top, from the orientation drawn in
JLC's (EasyEDA's) library. EasyEDA footprint coordinates are in units of 10 mil with y down.

For every library pad the script finds our pad with the same number and reports
- the offset between pad centers (a land-pattern difference shows up here even when the part sits right),
- how much of the library pad's rectangle our pad covers (what matters for the joint),
- for through-hole pads, the hole-center offset and both hole sizes.
It then tries the other three rotations to say whether a row is turned, and repeats the test ignoring pad numbers
(two-pad parts whose library numbers run the other way). Pin functions are compared separately (pin_tables.py).
"""
import collections
import csv
import json
import math
import sys
from pathlib import Path

U = 0.254  # mm per EasyEDA unit (10 mil)


def lib_part(path):
    d = json.load(open(path))["result"]
    pk = d["packageDetail"]["dataStr"]
    ox, oy = float(pk["head"]["x"]), float(pk["head"]["y"])
    pads = []
    for s in pk["shape"]:
        f = s.split("~")
        if f[0] != "PAD":
            continue
        p = {"shape": f[1], "x": (float(f[2]) - ox) * U, "y": -(float(f[3]) - oy) * U, "w": float(f[4]) * U,
             "h": float(f[5]) * U, "layer": f[6], "num": f[8], "hole_d": 2 * float(f[9] or 0) * U,
             "rot": float(f[11] or 0), "slot": float(f[13] or 0) * U if len(f) > 13 and f[13] else 0.0}
        if f[1] == "POLYGON" and f[10].strip():
            v = [float(t) for t in f[10].split()]
            xs, ys = [(a - ox) * U for a in v[0::2]], [-(a - oy) * U for a in v[1::2]]
            p["box"] = (min(xs), min(ys), max(xs), max(ys))
        pads.append(p)
    sym = {}
    for s in d["dataStr"]["shape"]:
        if not s.startswith("P~"):
            continue
        seg = s.split("^^")
        try:
            sym[seg[4].split("~")[4]] = seg[3].split("~")[4]
        except IndexError:
            pass
    cp = d["dataStr"]["head"].get("c_para", {})
    return {"pads": pads, "sym": sym, "package": d["packageDetail"]["title"], "mfr": cp.get("Manufacturer", ""),
            "mpn": cp.get("Manufacturer Part", ""), "title": d.get("title", "")}


def rot(x, y, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return x * c - y * s, x * s + y * c


def lib_box(p):
    """Library pad's box in the library frame (y up), for pad rotations that are multiples of 90."""
    if "box" in p:
        return p["box"]
    w, h = p["w"], p["h"]
    if round(p["rot"]) % 180 == 90:
        w, h = h, w
    return (p["x"] - w / 2, p["y"] - h / 2, p["x"] + w / 2, p["y"] + h / 2)


def place_box(box, x, y, deg):
    pts = [rot(px, py, deg) for px in (box[0], box[2]) for py in (box[1], box[3])]
    xs, ys = [x + q[0] for q in pts], [y + q[1] for q in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def inter(a, b):
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def area(a):
    return (a[2] - a[0]) * (a[3] - a[1])


def land(lib, ours, x, y, deg, by_number=True):
    """Per library pad: center offset to, and coverage by, our pad(s) of the same number."""
    res = []
    for p in lib["pads"]:
        dx, dy = rot(p["x"], p["y"], deg)
        cx, cy = x + dx, y + dy
        box = place_box(lib_box(p), x, y, deg)
        cand = [o for o in ours if (o["num"] == p["num"] or not by_number)]
        if not cand:
            res.append({"num": p["num"], "off": None, "cover": 0.0, "at": (cx, cy)})
            continue
        off = min(math.hypot(cx - o["x"], cy - o["y"]) for o in cand)
        cover = sum(inter(box, o["box"]) for o in cand) / max(area(box), 1e-9)
        near = min(cand, key=lambda o: math.hypot(cx - o["x"], cy - o["y"]))
        res.append({"num": p["num"], "off": off, "cover": min(cover, 1.0), "at": (cx, cy), "lib_hole": p["hole_d"],
                    "our_hole": near["drill"], "our_num": near["num"], "our_net": near["net"],
                    "box_off": math.hypot((box[0] + box[2]) / 2 - (near["box"][0] + near["box"][2]) / 2,
                                          (box[1] + box[3]) / 2 - (near["box"][1] + near["box"][3]) / 2)})
    return res


def main():
    board = json.load(open(sys.argv[1]))
    bom = {}
    for r in csv.DictReader(open(sys.argv[2], newline="")):
        for ref in r["Designator"].split(","):
            bom[ref.strip()] = r
    cpl = list(csv.DictReader(open(sys.argv[3], newline="")))
    lib_dir, out_dir = Path(sys.argv[4]), Path(sys.argv[5])
    fps = {f["ref"]: f for f in board["footprints"]}
    rows, detail = [], {}
    for r in cpl:
        ref = r["Designator"]
        x, y, deg = float(r["Mid X"].replace("mm", "")), float(r["Mid Y"].replace("mm", "")), float(r["Rotation"])
        b, fp = bom.get(ref), fps.get(ref)
        row = {"ref": ref, "cpl_x": x, "cpl_y": y, "cpl_rot": deg, "cpl_layer": r["Layer"]}
        if not b or not fp:
            row["verdict"] = "no BOM row" if not b else "not on board"
            rows.append(row)
            continue
        lcsc = b["LCSC Part #"]
        lib = lib_part(lib_dir / f"{lcsc}.json")
        ours = [{"num": p["num"], "x": p["pos"][0], "y": -p["pos"][1], "net": p["net"], "drill": p["drill"][0],
                 "box": (p["bbox"][0], -p["bbox"][3], p["bbox"][2], -p["bbox"][1])} for p in fp["pads"]
                if p["num"] != "" or p["drill"][0] > 0]
        lp = lib["pads"]
        row.update(lcsc=lcsc, value=b["Comment"], fpid=fp["fpid"].split(":")[-1], board_x=fp["pos"][0],
                   board_y=-fp["pos"][1], board_rot=fp["rot"] % 360, board_layer=fp["layer"],
                   lib_package=lib["package"], lib_mpn=lib["mpn"], lib_pads=len(lp),
                   our_pads=len([o for o in ours if o["num"] != ""]),
                   cpl_minus_board_xy="%.3f,%.3f" % (x - fp["pos"][0], y + fp["pos"][1]),
                   cpl_minus_board_rot=(deg - fp["rot"]) % 360)
        lib_nums = sorted({p["num"] for p in lp}, key=lambda s: (len(s), s))
        our_nums = sorted({o["num"] for o in ours if o["num"] != ""}, key=lambda s: (len(s), s))
        row["numbers_match"] = lib_nums == our_nums
        row["lib_only_numbers"] = " ".join(sorted(set(lib_nums) - set(our_nums)))
        row["our_only_numbers"] = " ".join(sorted(set(our_nums) - set(lib_nums)))
        res = land(lib, ours, x, y, deg)
        detail[ref] = res
        offs = [q["off"] for q in res if q["off"] is not None]
        row["worst_center_offset_mm"] = round(max(offs), 3) if offs else None
        row["least_cover"] = round(min(q["cover"] for q in res), 2)
        row["unmatched_lib_pads"] = " ".join(q["num"] for q in res if q["off"] is None)
        p1 = [q for q in res if q["num"] == "1"]
        row["pin1_center_offset_mm"] = round(p1[0]["off"], 3) if p1 and p1[0]["off"] is not None else None
        row["pin1_cover"] = round(p1[0]["cover"], 2) if p1 else None
        th = [q for q in res if q.get("lib_hole", 0) > 0 and q["off"] is not None]
        if th:
            row["tht_hole_center_offset_mm"] = round(max(q["off"] for q in th), 3)
            row["lib_hole_mm"] = "/".join(sorted({"%.2f" % q["lib_hole"] for q in th}))
            row["our_hole_mm"] = "/".join(sorted({"%.2f" % q["our_hole"] for q in th}))
        trial = {}
        for dr in (0, 90, 180, 270):
            t = land(lib, ours, x, y, deg + dr)
            trial[dr] = min(q["cover"] for q in t)
        row["cover_if_turned"] = " ".join(f"{k}:{v:.2f}" for k, v in trial.items())
        anyn = land(lib, ours, x, y, deg, by_number=False)
        row["least_cover_any_number"] = round(min(q["cover"] for q in anyn), 2)
        row["lib_pin_names"] = "; ".join(f"{k}:{v}" for k, v in sorted(lib["sym"].items(), key=lambda kv: (len(kv[0]), kv[0])))
        best = max(trial, key=trial.get)
        if th and row["tht_hole_center_offset_mm"] <= 0.15 and not row["unmatched_lib_pads"]:
            row["verdict"] = "lands"
        elif row["least_cover"] >= 0.5:
            row["verdict"] = "lands"
        elif best != 0 and trial[best] >= 0.5 and trial[0] < 0.2:
            row["verdict"] = f"by number, turned {best} deg"
        elif row["least_cover"] >= 0.25:
            row["verdict"] = "lands partly (cover %.2f)" % row["least_cover"]
        else:
            row["verdict"] = "does not land by number (cover %.2f)" % row["least_cover"]
        if row["verdict"] == "lands" and not row["numbers_match"]:
            row["verdict"] = "lands; numbering differs"
        rows.append(row)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "landing.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    json.dump({"rows": rows, "detail": detail}, open(out_dir / "landing.json", "w"), indent=1)
    print(len(rows), "CPL rows;", dict(collections.Counter(r["verdict"].split(" (")[0] for r in rows)))
    print("CPL rotation minus board rotation, by library package:")
    by = collections.defaultdict(set)
    for r in rows:
        if "lib_package" in r:
            by[(r["lib_package"], r["fpid"])].add(int(r["cpl_minus_board_rot"]))
    for k, v in sorted(by.items()):
        if v != {0}:
            print("   ", k, sorted(v))
    for r in rows:
        if r["verdict"] != "lands":
            print(r["ref"], r.get("lcsc"), r.get("lib_package"), "|", r["verdict"], "| center off", r.get("worst_center_offset_mm"),
                  "cover", r.get("least_cover"), "any-number cover", r.get("least_cover_any_number"), "| turned:", r.get("cover_if_turned"),
                  "| lib-only", r.get("lib_only_numbers"), "| ours-only", r.get("our_only_numbers"), "| shift", r.get("cpl_minus_board_xy"))
    print("rows whose CPL point is not the footprint origin (> 0.02 mm):")
    for r in rows:
        if "cpl_minus_board_xy" in r:
            dx, dy = map(float, r["cpl_minus_board_xy"].split(","))
            if math.hypot(dx, dy) > 0.02:
                print("   ", r["ref"], r["lib_package"], r["cpl_minus_board_xy"], "least cover", r["least_cover"], "worst center", r["worst_center_offset_mm"])
    print("least cover below 0.8 or center offset above 0.2:")
    for r in rows:
        if "least_cover" in r and (r["least_cover"] < 0.8 or (r["worst_center_offset_mm"] or 0) > 0.2):
            print("   ", r["ref"], r["lib_package"], "cover", r["least_cover"], "center", r["worst_center_offset_mm"], "pin1", r["pin1_center_offset_mm"], r["pin1_cover"], "tht", r.get("tht_hole_center_offset_mm"), r.get("lib_hole_mm"), r.get("our_hole_mm"))


if __name__ == "__main__":
    main()
