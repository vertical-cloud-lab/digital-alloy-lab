"""The lid interlock switch and its key, as FT-1's model places them, against the Wiegmann's clamps, hasp and door.

    python -I lid_switch_vs_clamps.py <PR 294 checkout>/desktop-lpbf/fast-track <SSN4161208.step> <out.json>

The repo's Dec 12 fit check (desktop-lpbf/pareto/chamber/sim/fit_checks.py) leaves out every part whose name starts
"Lid interlock", so it never tested the switch against the Wiegmann's clamps. This does: it builds the switch and
key with the repo's own ef_parts.box_interlock() at the place cad/ft_model.py and PR 504's box_holes.py use
(x = deck center + 160, the front wall's outer face, the door's outer face), puts the maker's STEP where the
Saginaw is (outside of the back at z = -64.605, footprint centered at (-28.0, 45.0), clamp side to the front), and
intersects them solid by solid.
"""
import json
import pathlib
import sys

ft, step, out_path = sys.argv[1:4]
for d in ("cad", "cad/vendor/enclosure-frame", "cad/vendor/laser-optics", "cad/vendor/motion-powder", "cad/vendor/monitoring",
          "cad/vendor/gas", "cad/vendor/safety", "fab"):
    p = pathlib.Path(ft) / d
    if p.is_dir():
        sys.path.insert(0, str(p))
import cadquery as cq  # noqa: E402
import ft_model as M  # noqa: E402
import ef_parts as EFP  # noqa: E402

V = cq.Vector
XC, YC, Z0 = -28.0, 45.0, -64.605
roof_out = 165.725                                     # the Saginaw door's outer face in the model (L["roof_out"]; "door_out"
                                                       # in PR 504's shop/programs/out/box-holes.json)
y_front = YC - 152.4                                   # the body's front wall, outer face (both boxes are 304.8 wide)
parts = EFP.box_interlock(M.P["deck_c"][0] + 160.0, y_front, roof_out)

S = cq.importers.importStep(step).solids().vals()
# STEP (x, y, z) -> model (XC + y, YC - x, z + Z0): a quarter turn about z, clamp side (+x) to the front (-y)
moved = [s.rotate(V(0, 0, 0), V(0, 0, 1), -90).translate(V(XC, YC, Z0)) for s in S]
by_vol = sorted(range(len(S)), key=lambda i: -S[i].Volume())
names = {by_vol[0]: "body", by_vol[1]: "door pan"}
res = dict(roof_out_saginaw=roof_out, switch_at=[M.P["deck_c"][0] + 160.0, y_front], parts=[])
for name, shape, *_ in parts:
    b = shape.BoundingBox()
    row = dict(part=name[:60], bbox=dict(x=[round(b.xmin, 2), round(b.xmax, 2)], y=[round(b.ymin, 2), round(b.ymax, 2)],
                                         z=[round(b.zmin, 2), round(b.zmax, 2)]), hits=[], nearest=[])
    for i, w in enumerate(moved):
        wb = w.BoundingBox()
        if wb.xmax < b.xmin - 30 or wb.xmin > b.xmax + 30 or wb.ymax < b.ymin - 30 or wb.ymin > b.ymax + 30 or wb.zmax < b.zmin - 30 or wb.zmin > b.zmax + 30:
            continue
        try:
            v = shape.intersect(w).Volume()
        except Exception:                                # noqa: BLE001
            v = float("nan")
        label = names.get(i, "solid %d (%.1f cm3), x %.0f..%.0f z %.0f..%.0f" % (i, S[i].Volume() / 1000, wb.xmin, wb.xmax, wb.zmin, wb.zmax))
        if v == v and v > 0.05:
            row["hits"].append(dict(wiegmann=label, volume_mm3=round(v, 1)))
        else:
            gap = max(wb.xmin - b.xmax, b.xmin - wb.xmax, wb.ymin - b.ymax, b.ymin - wb.ymax, wb.zmin - b.zmax, b.zmin - wb.zmax)
            row["nearest"].append((round(gap, 2), label))
    row["nearest"] = [dict(box_gap_mm=g, wiegmann=l) for g, l in sorted(row["nearest"])[:3]]
    res["parts"].append(row)
    print(row["part"], "| bbox", row["bbox"], "| hits", row["hits"], "| nearest", row["nearest"][:2], flush=True)
db = moved[by_vol[1]].BoundingBox()
res["wiegmann_door_front_edge_y"] = round(db.ymin, 2)
res["wiegmann_door_outer_face_z"] = round(db.zmax, 2)
json.dump(res, open(out_path, "w"), indent=1)
print("door front edge y", res["wiegmann_door_front_edge_y"], "outer face z", res["wiegmann_door_outer_face_z"], "| Saginaw roof_out", roof_out)
