#!/usr/bin/env python3
"""Room for a probe or a soldering iron on a board, from dump_board.py's JSON.

    python3 rework_room.py <dump JSON> <out JSON>

For each fitted part: the gap from its pads to the nearest pad of another fitted part, and the distance from its
body to the nearest tall part (connectors, DC-DC modules, the electrolytic, the inductor: an iron or tweezers come in
at an angle, so a tall neighbor closer than about its own height gets in the way). For each test point: the distance
to the nearest tall body. Bodies are the boxes drawn on the fabrication layer.
"""
import json
import sys

from shapely.geometry import box

B = json.load(open(sys.argv[1]))
TALL = {"J1": 12.0, "J3": 9.0, "J4": 9.0, "J2": 12.5, "PS1": 10.0, "PS2": 10.0, "C1": 10.5, "L1": 4.5, "J6": 8.5, "J9": 8.5,
        "JP1": 8.5, "JP2": 8.5, "SW2": 4.3, "F1": 4.0}     # approximate heights in mm, from the makers' drawings


def body(f):
    """The box around the part's outline on the fabrication layer (segments, rectangles and circles; polygons carry
    no points in the dump and are skipped), or around its pads when it has no outline."""
    xs, ys = [], []
    for g in f["graphics"]:
        if g.get("layer") not in ("F.Fab", "B.Fab") or g.get("cls") != "PCB_SHAPE" or not g.get("start"):
            continue
        if g.get("shape") in (0, 1):
            for k in ("start", "end"):
                xs.append(g[k][0]); ys.append(g[k][1])
        elif g.get("shape") == 3:
            r = ((g["start"][0] - g["end"][0]) ** 2 + (g["start"][1] - g["end"][1]) ** 2) ** 0.5
            xs += [g["start"][0] - r, g["start"][0] + r]; ys += [g["start"][1] - r, g["start"][1] + r]
    if not xs:
        for p in f["pads"]:
            xs += [p["bbox"][0], p["bbox"][2]]; ys += [p["bbox"][1], p["bbox"][3]]
    return box(min(xs), min(ys), max(xs), max(ys))


parts = []
for f in B["footprints"]:
    if f["dnp"] or f["ref"].startswith(("MH", "FID")):
        continue
    pads = [box(*p["bbox"]) for p in f["pads"] if p["net"] or p.get("attrib") in (0, 1)]
    if not pads:
        continue
    parts.append({"ref": f["ref"], "value": f["value"], "fp": f["fpid"].split(":")[-1], "pads": pads, "body": body(f),
                  "tp": f["ref"].startswith("TP"), "smd": all(p.get("attrib") == 1 for p in f["pads"] if p["net"])})
rows = []
for a in parts:
    best = (9e9, None)
    for b in parts:
        if a is b:
            continue
        if a["body"].distance(b["body"]) > 6:
            continue
        d = min(pa.distance(pb) for pa in a["pads"] for pb in b["pads"])
        if d < best[0]:
            best = (d, b["ref"])
    tall = min(((a["body"].distance(b["body"]), b["ref"], TALL[b["ref"]]) for b in parts if b["ref"] in TALL and b is not a), default=(9e9, None, 0))
    rows.append({"ref": a["ref"], "value": a["value"], "footprint": a["fp"], "nearest_pad_gap_mm": round(best[0], 2), "nearest_part": best[1],
                 "nearest_tall_part": tall[1], "to_tall_body_mm": round(tall[0], 2), "tall_height_mm": tall[2]})
res = {"parts": rows,
       "smd_parts": sum(1 for a in parts if a["smd"] and not a["tp"]),
       "pad_gap_under_0.3": sorted(r["ref"] for r in rows if r["nearest_pad_gap_mm"] < 0.3),
       "pad_gap_under_0.5": len([r for r in rows if r["nearest_pad_gap_mm"] < 0.5]),
       "pad_gap_under_1.0": len([r for r in rows if r["nearest_pad_gap_mm"] < 1.0]),
       "closer_to_a_tall_part_than_half_its_height": sorted((r["ref"], r["nearest_tall_part"], r["to_tall_body_mm"]) for r in rows
                                                            if r["ref"] not in TALL and r["to_tall_body_mm"] < 0.5 * r["tall_height_mm"]),
       "test_points": [{k: r[k] for k in ("ref", "value", "nearest_pad_gap_mm", "nearest_part", "nearest_tall_part", "to_tall_body_mm")} for r in rows if r["ref"].startswith("TP")]}
json.dump(res, open(sys.argv[2], "w"), indent=1)
print("fitted SMD parts:", res["smd_parts"])
import collections
gaps = sorted(r["nearest_pad_gap_mm"] for r in rows)
print("nearest-pad gap: min %.2f, median %.2f; under 0.3 mm: %s; under 0.5: %d; under 1.0: %d of %d" % (gaps[0], gaps[len(gaps)//2], res["pad_gap_under_0.3"], res["pad_gap_under_0.5"], res["pad_gap_under_1.0"], len(rows)))
print("closer to a tall part than half its height:", res["closer_to_a_tall_part_than_half_its_height"])
print("test points near tall parts:", [(t["ref"], t["value"], t["nearest_tall_part"], t["to_tall_body_mm"]) for t in res["test_points"] if t["to_tall_body_mm"] < 6])
