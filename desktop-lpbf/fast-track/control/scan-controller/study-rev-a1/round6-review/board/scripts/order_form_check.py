"""Recount the numbers that order/ORDER-FORM.md states, from the board file and the order files (this review's own code).

    python3 order_form_check.py DUMP.json BOM.csv CPL.csv DESIGN_DIR
"""
import collections
import csv
import json
import sys
from pathlib import Path

from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.strtree import STRtree

sys.path.insert(0, str(Path(__file__).parent))
from copper import pad_shape  # noqa: E402

d = json.load(open(sys.argv[1]))
bom = list(csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")))
cpl = list(csv.DictReader(open(sys.argv[3], encoding="utf-8-sig")))
sys.path.insert(0, sys.argv[4])
import design  # noqa: E402

print("setup:", d["setup"], "thickness", d["thickness"])
print("copper layers:", [L for L in d["layers"] if L[1].endswith(".Cu")])
# outline
xs, ys = [], []
for g in d["graphics"]:
    if g["layer"] == "Edge.Cuts":
        for k in ("start", "end", "mid"):
            if k in g:
                xs.append(g[k][0]); ys.append(g[k][1])
print(f"outline bounding box: x {min(xs)}..{max(xs)}, y {min(ys)}..{max(ys)} -> {max(xs)-min(xs)} x {max(ys)-min(ys)} mm; "
      f"{collections.Counter(g['kind'] for g in d['graphics'] if g['layer']=='Edge.Cuts')}")
vias = d["vias"]
print("vias:", len(vias), dict(collections.Counter(v["drill"] for v in vias)), "tenting fields:", collections.Counter(json.dumps(v.get("tenting")) for v in vias))
print("smallest track:", min(s["w"] for s in d["segments"]), " smallest drill:", min([v["drill"] for v in vias] + [p["drill"][0] for f in d["footprints"] for p in f["pads"] if "drill" in p]))
# mask openings on each side: pads with a mask layer (pad shape + mask margin)
gm = float(d["setup"].get("pad_to_mask_clearance", 0) or 0)
openings = {"F": [], "B": []}
smd_pads = {"F": [], "B": []}
for f in d["footprints"]:
    for p in f["pads"]:
        for side in "FB":
            if f"{side}.Mask" in p["layers"] or "*.Mask" in p["layers"]:
                m = p.get("solder_mask_margin", f.get("solder_mask_margin", gm))
                g = pad_shape(p)
                openings[side].append((g.buffer(m) if m else g, f["ref"], p["num"]))
            if p["type"] == "smd" and f"{side}.Cu" in p["layers"]:
                smd_pads[side].append((pad_shape(p), f["ref"], p["num"]))
for side in "FB":
    print(f"{side} mask openings from pads: {len(openings[side])}; SMD copper pads: {len(smd_pads[side])}")
near = 0
inpad = []
close_list = []
for v in vias:
    hole = Point(v["x"], v["y"]).buffer(v["drill"] / 2, 24)
    best = 1e9
    for side in "FB":
        for g, ref, num in openings[side]:
            dist = hole.distance(g)
            if dist < best:
                best = dist
        for g, ref, num in smd_pads[side]:
            if hole.intersects(g):
                inpad.append((round(v["x"], 3), round(v["y"], 3), v["drill"], ref, num, side))
    if best < 0.35:
        near += 1
    close_list.append(best)
print(f"vias whose hole is within 0.35 mm of a mask opening: {near} of {len(vias)}; within 0.2: {sum(1 for b in close_list if b < 0.2)}; "
      f"within 0.1: {sum(1 for b in close_list if b < 0.1)}; smallest {min(close_list):.3f}")
print("via holes touching an SMD pad:", len(inpad), collections.Counter((r, n) for *_, r, n, s in inpad))
# BOM and placement counts
key = next(k for k in bom[0] if "LCSC" in k.upper())
des = [x.strip() for r in bom for x in r["Designator"].split(",")]
pn = collections.Counter(r[key] for r in bom)
shared = {k: v for k, v in pn.items() if v > 1}
print(f"BOM: {len(bom)} rows, {len(pn)} part numbers, {len(des)} designators ({len(set(des))} distinct); "
      f"{sum(shared.values())} rows share {len(shared)} part numbers: {shared}")
print(f"placement file: {len(cpl)} rows, layers {collections.Counter(r['Layer'] for r in cpl)}, "
      f"designators distinct {len({r['Designator'] for r in cpl})}; same set as BOM: {set(des) == {r['Designator'] for r in cpl}}")
fitted = {p.ref for p in design.PARTS if not p.dnp and not p.ref.startswith(("TP", "MH"))}
dnp = sorted(p.ref for p in design.PARTS if p.dnp)
print("schematic source: fitted parts", len(fitted), "| same set as BOM:", fitted == set(des), "| only in source:", sorted(fitted - set(des)), "| only in BOM:", sorted(set(des) - fitted))
print("do-not-populate in the source:", dnp)
bd = {f["ref"]: f for f in d["footprints"]}
print("board footprints flagged dnp:", sorted(r for r, f in bd.items() if f["dnp"]), "| attrs of TP/MH:", collections.Counter(tuple(f["attr"]) for r, f in bd.items() if r.startswith(("TP", "MH"))))
print("paste on do-not-populate parts' pads:", {r: sum(1 for p in bd[r]["pads"] if any(L.endswith("Paste") for L in p["layers"])) for r in dnp})
print("fitted SMD pads with copper but no paste (by part):", dict(collections.Counter(
    f["ref"] for f in d["footprints"] if f["ref"] in fitted for p in f["pads"]
    if p["type"] == "smd" and "F.Cu" in p["layers"] and "F.Paste" not in p["layers"])))
# value / part number per BOM line against the source
src = {p.ref: p for p in design.PARTS}
bad = []
for r in bom:
    for ref in [x.strip() for x in r["Designator"].split(",")]:
        p = src[ref]
        if p.value != r["Comment"] or p.lcsc != r[key] or p.footprint.split(":")[1] != r["Footprint"]:
            bad.append((ref, p.value, r["Comment"], p.lcsc, r[key], p.footprint, r["Footprint"]))
print("BOM lines that differ from the schematic source (value, LCSC number or footprint):", bad)
# board value/footprint/LCSC property against source
bad2 = []
for ref, p in src.items():
    f = bd.get(ref)
    if f is None:
        bad2.append((ref, "not on board")); continue
    if f["value"] != p.value or f["lib"] != p.footprint or (p.lcsc and f["props"].get("LCSC", "") != p.lcsc):
        bad2.append((ref, f["value"], p.value, f["lib"], p.footprint, f["props"].get("LCSC"), p.lcsc))
print("board footprints that differ from the schematic source:", bad2, "| on board but not in source:", sorted(set(bd) - set(src)))
# pad nets on the board against the source's pin nets
bad3 = []
for ref, p in src.items():
    f = bd[ref]
    for pad in f["pads"]:
        if pad["num"] in p.pins:
            want = p.pins[pad["num"]]
            got = pad["net"]
            if want != got and not (want == "" and got.startswith("unconnected-")) and not (want == "" and got == ""):
                bad3.append((ref, pad["num"], want, got))
    missing = set(p.pins) - {pad["num"] for pad in f["pads"]}
    if missing:
        bad3.append((ref, "pins with no pad", sorted(missing)))
print("pad nets on the board that differ from the schematic source:", bad3)
