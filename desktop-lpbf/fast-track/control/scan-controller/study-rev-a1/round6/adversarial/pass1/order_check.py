#!/usr/bin/env python3
"""Adversarial pass 1 (round 6): the BOM and placement file against design.py and against the board.

Usage: python3 order_check.py ROUND_DIR BOARD.kicad_pcb OUT.json
BOM: every fitted design part with a part number is on exactly one line, with design.py's value, footprint and LCSC
number; nothing else is on a line. CPL: the same designators as the BOM; each row's point is the footprint's origin
(or says how far off), its side is the board's, and its rotation minus the board's is printed per footprint kind.
Also: via counts by drill, parts left off, and whether a left-off part's pads have paste.
"""
import csv
import importlib.util
import json
import sys
from collections import Counter, defaultdict

import pcbnew

MM = 1e-6
rd, board_path, out = sys.argv[1:4]
spec = importlib.util.spec_from_file_location("design", rd + "/design.py")
design = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
sys.modules["design"] = design
spec.loader.exec_module(design)
b = pcbnew.LoadBoard(board_path)
fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
res = {"errors": []}
E = res["errors"]

bom = list(csv.DictReader(open(rd + "/order/jlc/scan-controller-bom.csv", encoding="utf-8-sig")))
cpl = list(csv.DictReader(open(rd + "/order/jlc/scan-controller-cpl.csv", encoding="utf-8-sig")))
res["bom_rows"] = len(bom)
res["cpl_rows"] = len(cpl)
by_ref = {}
for row in bom:
    for r in row["Designator"].split(","):
        r = r.strip()
        if r in by_ref:
            E.append(f"{r} on two BOM lines")
        by_ref[r] = row
lc = Counter(row["LCSC Part #"] for row in bom)
res["bom_part_numbers"] = len(lc)
res["bom_rows_sharing_a_part_number"] = sum(v for v in lc.values() if v > 1)
res["bom_part_numbers_shared"] = sum(1 for v in lc.values() if v > 1)
res["bom_designators"] = len(by_ref)
want = {p.ref: p for p in design.PARTS}
fitted = {r for r, p in want.items() if p.lcsc and not p.dnp}
res["design_parts"] = len(want)
res["design_fitted_with_part_number"] = len(fitted)
res["design_dnp"] = sorted(r for r, p in want.items() if p.dnp)
res["design_no_part_number_not_dnp"] = sorted(r for r, p in want.items() if not p.lcsc and not p.dnp)
for r in sorted(fitted - set(by_ref)):
    E.append(f"{r} ({want[r].value}, {want[r].lcsc}) fitted in design.py, not in the BOM")
for r in sorted(set(by_ref) - fitted):
    E.append(f"{r} in the BOM, not a fitted part with a part number in design.py")
for r in sorted(fitted & set(by_ref)):
    p, row = want[r], by_ref[r]
    if row["LCSC Part #"] != p.lcsc:
        E.append(f"{r}: BOM {row['LCSC Part #']} != design.py {p.lcsc}")
    if row["Comment"] != p.value:
        E.append(f"{r}: BOM comment {row['Comment']!r} != design.py value {p.value!r}")
    if row["Footprint"] != p.footprint.split(":")[-1]:
        E.append(f"{r}: BOM footprint {row['Footprint']!r} != design.py {p.footprint!r}")
    if r in fps:
        f = fps[r]
        bl = f.GetFieldText("LCSC") if f.HasField("LCSC") else ""
        if bl != p.lcsc:
            E.append(f"{r}: board LCSC field {bl!r} != design.py {p.lcsc!r}")
cref = {}
for row in cpl:
    r = row["Designator"]
    if r in cref:
        E.append(f"{r} twice in the CPL")
    cref[r] = row
for r in sorted(set(by_ref) - set(cref)):
    E.append(f"{r} in the BOM, not in the CPL")
for r in sorted(set(cref) - set(by_ref)):
    E.append(f"{r} in the CPL, not in the BOM")
rot = defaultdict(Counter)
off = []
for r, row in cref.items():
    f = fps.get(r)
    if f is None:
        E.append(f"{r} in the CPL, not on the board")
        continue
    x = float(row["Mid X"].replace("mm", ""))
    y = -float(row["Mid Y"].replace("mm", ""))
    px, py = f.GetPosition().x * MM, f.GetPosition().y * MM
    d = ((x - px) ** 2 + (y - py) ** 2) ** 0.5
    if d > 0.001:
        # the pads' own middle is the other honest reference
        pads = [p for p in f.Pads()]
        bx = [p.GetPosition().x * MM for p in pads]
        by = [p.GetPosition().y * MM for p in pads]
        cx, cy = (min(bx) + max(bx)) / 2, (min(by) + max(by)) / 2
        off.append({"ref": r, "cpl": (x, y), "footprint_origin": (round(px, 3), round(py, 3)), "off_origin_mm": round(d, 3),
                    "off_pad_box_middle_mm": round(((x - cx) ** 2 + (y - cy) ** 2) ** 0.5, 3)})
    side = "Top" if f.GetLayer() == pcbnew.F_Cu else "Bottom"
    if row["Layer"] != side:
        E.append(f"{r}: CPL side {row['Layer']} != board {side}")
    k = (float(row["Rotation"]) - f.GetOrientationDegrees()) % 360
    rot[str(f.GetFPID().GetUniStringLibId())][k] += 1
    if f.IsDNP() or (f.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_POS_FILES):
        E.append(f"{r} is in the CPL but marked not fitted / left out of position files on the board")
res["cpl_point_off_footprint_origin"] = off
res["cpl_rotation_minus_board_by_footprint"] = {k: dict(v) for k, v in sorted(rot.items())}
left = []
for r, f in sorted(fps.items()):
    if r in cref:
        continue
    smd = [p for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
    paste = [p.GetNumber() for p in f.Pads() if p.IsOnLayer(pcbnew.F_Paste) or p.IsOnLayer(pcbnew.B_Paste)]
    left.append({"ref": r, "value": f.GetValue(), "dnp_flag": f.IsDNP(), "smd_pads": len(smd), "pads_with_paste": len(paste),
                 "in_design_dnp": bool(want.get(r) and want[r].dnp), "design_lcsc": want[r].lcsc if r in want else None})
res["on_board_not_in_cpl"] = left
vd = Counter(round(t.GetDrillValue() * MM, 3) for t in b.GetTracks() if t.GetClass() == "PCB_VIA")
res["vias_by_drill"] = dict(vd)
json.dump(res, open(out, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("on_board_not_in_cpl",)}, indent=1))
print("on board, not in CPL:")
for l in left:
    if not l["ref"].startswith(("TP", "MH")):
        print("  ", l)
print("TP/MH not in CPL:", sum(1 for l in left if l["ref"].startswith(("TP", "MH"))), "with paste:", [l["ref"] for l in left if l["ref"].startswith(("TP", "MH")) and l["pads_with_paste"]])
