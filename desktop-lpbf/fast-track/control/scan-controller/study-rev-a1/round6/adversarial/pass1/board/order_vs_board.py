#!/usr/bin/env python3
"""Board pass (round 6): the order's BOM and placement file against each other, the board and design.py.

Usage: /usr/bin/python3 order_vs_board.py ROUND6_DIR OUT.json
"""
import csv, importlib.util, json, sys, collections
import pcbnew
MM = 1e-6
d = sys.argv[1]
spec = importlib.util.spec_from_file_location("design", d + "/design.py")
design = importlib.util.module_from_spec(spec); sys.dont_write_bytecode = True; sys.modules["design"] = design
spec.loader.exec_module(design)
bom = list(csv.DictReader(open(d + "/order/jlc/scan-controller-bom.csv")))
cpl = list(csv.DictReader(open(d + "/order/jlc/scan-controller-cpl.csv")))
stock = list(csv.DictReader(open(d + "/order/stock.csv")))
out = {"bom_rows": len(bom), "cpl_rows": len(cpl), "stock_rows": len(stock)}
bom_refs = collections.Counter()
bom_lcsc = {}
for r in bom:
    for ref in r["Designator"].split(","):
        bom_refs[ref.strip()] += 1
        bom_lcsc[ref.strip()] = r["LCSC Part #"].strip()
cpl_refs = collections.Counter(r["Designator"] for r in cpl)
out["bom_designators"] = sum(bom_refs.values())
out["bom_dups"] = [k for k, v in bom_refs.items() if v > 1]
out["cpl_dups"] = [k for k, v in cpl_refs.items() if v > 1]
out["in_bom_not_cpl"] = sorted(set(bom_refs) - set(cpl_refs))
out["in_cpl_not_bom"] = sorted(set(cpl_refs) - set(bom_refs))
out["part_numbers"] = len(set(r["LCSC Part #"] for r in bom))
for ref in ["U20", "C81", "C82", "R39", "R12", "R31", "R33", "Q2", "U21", "U27"]:
    out.setdefault("rows", {})[ref] = {"bom": bom_lcsc.get(ref), "cpl": [r for r in cpl if r["Designator"] == ref]}
# design.py LCSC vs BOM
parts = {p.ref: p for p in design.PARTS}
mism = []
for ref, l in bom_lcsc.items():
    p = parts.get(ref)
    if p is None:
        mism.append([ref, "not in design.py"]); continue
    if p.lcsc and p.lcsc != l:
        mism.append([ref, "design %s bom %s" % (p.lcsc, l)])
    if p.dnp:
        mism.append([ref, "dnp in design but in BOM"])
out["design_vs_bom_lcsc_mismatch"] = mism
out["design_parts_not_in_bom"] = sorted(r for r, p in parts.items() if r not in bom_refs and not p.dnp)
out["design_lcsc_empty_in_bom"] = sorted(r for r, p in parts.items() if r in bom_refs and not p.lcsc)
# board vs CPL
b = pcbnew.LoadBoard(d + "/scan-controller.kicad_pcb")
fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
pos_diff = []
board_fitted = set()
for ref, fp in fps.items():
    if fp.IsDNP() or fp.IsExcludedFromPosFiles() or fp.IsExcludedFromBOM():
        continue
    board_fitted.add(ref)
for r in cpl:
    fp = fps.get(r["Designator"])
    if fp is None:
        pos_diff.append([r["Designator"], "not on board"]); continue
    x = float(r["Mid X"].replace("mm", "")); y = -float(r["Mid Y"].replace("mm", ""))
    p = fp.GetPosition()
    dx, dy = x - p.x * MM, y - p.y * MM
    if abs(dx) > 0.001 or abs(dy) > 0.001:
        pos_diff.append([r["Designator"], round(dx, 3), round(dy, 3)])
    if r["Layer"] != ("Bottom" if fp.IsFlipped() else "Top"):
        pos_diff.append([r["Designator"], "layer", r["Layer"]])
out["cpl_vs_board_position_diffs"] = pos_diff
out["board_fitted_not_in_cpl"] = sorted(board_fitted - set(cpl_refs))
out["cpl_not_board_fitted"] = sorted(set(cpl_refs) - board_fitted)
# rotation: CPL - board, per footprint, for the changed parts and the same footprint elsewhere
rot = collections.defaultdict(set)
for r in cpl:
    fp = fps[r["Designator"]]
    delta = (float(r["Rotation"]) - fp.GetOrientationDegrees()) % 360
    rot[fp.GetFPID().GetLibItemName().wx_str() if hasattr(fp.GetFPID().GetLibItemName(), 'wx_str') else str(fp.GetFPID().GetLibItemName())].add(round(delta, 1))
out["cpl_minus_board_rotation_by_footprint"] = {k: sorted(v) for k, v in rot.items()}
# stock covers every BOM line
sk = set()
hdr = list(stock[0].keys()) if stock else []
out["stock_header"] = hdr
lc_col = [h for h in hdr if "lcsc" in h.lower() or "part" in h.lower()]
for s in stock:
    for h in hdr:
        v = (s[h] or "").strip()
        if v.startswith("C") and v[1:].isdigit():
            sk.add(v)
out["bom_lcsc_not_in_stock"] = sorted(set(r["LCSC Part #"] for r in bom) - sk)
out["vias"] = collections.Counter(round(t.GetDrillValue() * MM, 2) for t in b.GetTracks() if t.GetClass() == "PCB_VIA")
json.dump(out, open(sys.argv[2], "w"), indent=1, default=str)
for k, v in out.items():
    if k not in ("rows", "cpl_minus_board_rotation_by_footprint"):
        print(k, v)
print("rows", json.dumps(out["rows"]))
print("rot", {k: v for k, v in out["cpl_minus_board_rotation_by_footprint"].items() if "SOIC" in k or "SO-" in k or "DIP" in k or "0603" in k})
