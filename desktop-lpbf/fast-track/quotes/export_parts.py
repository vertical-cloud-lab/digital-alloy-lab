import json, re, sys, pathlib
import cadquery as cq
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape
from OCP.BRep import BRep_Builder
pieces = json.load(open("desktop-lpbf/fast-track/fab/out/pieces.json"))
pieces = pieces["pieces"] if isinstance(pieces, dict) and "pieces" in pieces else pieces
src = pathlib.Path("/tmp/ft-fab/pieces"); out = pathlib.Path("/tmp/ftq/parts"); stl = pathlib.Path("/tmp/ftq/stl")
rows = []
for p in pieces:
    pid = p["pid"]; st = p.get("state"); route = p.get("route", "")
    if st == "FT-1V" or route.startswith("buy") or route.startswith("hand"):
        continue
    f = src / f"{pid}.brep"
    if not f.exists():
        print("missing", pid); continue
    sh = TopoDS_Shape(); BRepTools.Read_s(sh, str(f), BRep_Builder())
    shape = cq.Shape.cast(sh)
    solids = shape.Solids() if hasattr(shape, "Solids") else [shape]
    base = re.sub(r"\(.*?\)", "", p["name"]).strip()
    slug = re.sub(r"[^A-Za-z0-9]+", "-", base).strip("-")[:40]
    fn = f"{pid}_{slug}"
    cq.exporters.export(cq.Workplane().add(shape), str(out / f"{fn}.step"))
    cq.exporters.export(cq.Workplane().add(shape), str(stl / f"{fn}.stl"), tolerance=0.02, angularTolerance=0.1)
    bb = shape.BoundingBox()
    rows.append(dict(pid=pid, file=fn, state=st, qty=p.get("qty"), route=route, material=p.get("material"),
                     n_solids=len(solids), bbox=[round(bb.xlen,1), round(bb.ylen,1), round(bb.zlen,1)],
                     vol_cm3=round(shape.Volume()/1000, 2)))
json.dump(rows, open("/tmp/ftq/parts.json", "w"), indent=1)
for r in rows: print(r["pid"], r["state"], "q", r["qty"], "solids", r["n_solids"], r["bbox"], r["material"], "|", r["route"])
print(len(rows))
