"""C-37: PR 506's relief and vent holes in the door's top, against the door's gasket and the opening's collar.

    python -I relief_hole_on_door.py <PR 294 checkout>/desktop-lpbf/fast-track <SSN4161208.step> <out.json>

PR 506 (wiring/make_drawings.py lines 458-468, wiring/drawings/README.md "Box door, top face") puts the relief's
36.5 mm hole at (60.0, 254.8) and the vent's 14.6 mm hole at (346.4, 254.8) from "the door's front-left corner", and
gives the map to the model: world (x, y) = (x - 231.2, y - 107.4). That corner is the box BODY's (the rectangle it
draws is 406.4 x 304.8, the body; the Saginaw's door is 393.7 x 295.3).

Both boxes are tested in their makers' STEP frame (x across the 304.8 mm width with the hinge on -x, y along the
406.4 mm length): world (X, Y) -> STEP (45 - Y, X + 28).
  - the Saginaw: the repo's own model of it, cad/vendor/enclosure-frame/ef_saginaw.py (body, door, gasket), built
    here by calling that module;
  - the Wiegmann: the maker's STEP.
For each hole: a cylinder of the hole's size from the door's outer face down 12.5 mm (the relief's spigot is 14 mm
long under a 1.5 mm gasket: PR 506's relief-body drawing), and a ring for the nut under the door's skin (the
relief's M36 x 1.5 thin nut, 46 mm across flats taken as a 46 mm circle, 6 thick; the vent union's 3/4 in. jam nut
taken as a 19 mm circle, 6 thick), intersected with every solid but the door.
"""
import json
import pathlib
import sys

ft, step, out_path = sys.argv[1:4]
sys.path.insert(0, str(pathlib.Path(ft) / "cad/vendor/enclosure-frame"))
import cadquery as cq  # noqa: E402
import ef_saginaw as SG  # noqa: E402

V = cq.Vector
HOLES = {"relief (36.5 mm hole, M36 nut)": dict(world=(60.0 - 231.2, 254.8 - 107.4), d=36.5, nut_d=46.0),
         "vent (14.6 mm hole, 3/4 in. nut)": dict(world=(346.4 - 231.2, 254.8 - 107.4), d=14.6, nut_d=19.05)}


def step_xy(world):
    return 45.0 - world[1], world[0] + 28.0


def cyl(x, y, z0, z1, r):
    return cq.Solid.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def ring(x, y, z0, z1, ri, ro):
    return cyl(x, y, z0, z1, ro).cut(cyl(x, y, z0 - 1, z1 + 1, ri))


def vol(a, b):
    try:
        v = a.intersect(b).Volume()
        return round(v, 1) if v == v and v > 0.05 else 0.0
    except Exception:                                    # noqa: BLE001
        return None


res = {"map": "world (X, Y) -> STEP (45 - Y, X + 28)", "boxes": {}}

# --- the Saginaw, from the repo's own model -------------------------------------------------------------------------
S = SG.S
skin_in = S["door_z"][1] - S["t"]
sag = dict(body=SG.body(), gasket=SG.gasket(), door=SG.door(), door_ground_stud=SG.ground_studs()[0])
gx, gy, gw = S["gasket"][0], S["gasket"][1], S["gasket"][2]
rows = {}
for name, h in HOLES.items():
    x, y = step_xy(h["world"])
    hole = cyl(x, y, S["door_z"][1] - 12.5, S["door_z"][1] + 1, h["d"] / 2)
    nut = ring(x, y, skin_in - 6.0, skin_in, h["d"] / 2 - 0.25, h["nut_d"] / 2)
    rows[name] = dict(step_xy=[round(x, 2), round(y, 2)],
                      hole_edge_from_center_line_mm=round(abs(x) + h["d"] / 2, 2),
                      opening_half_width_mm=S["open"][0] / 2, gasket_bead_mm=[(gx - gw) / 2, (gx + gw) / 2],
                      hole_into_gasket_bead_mm=round(abs(x) + h["d"] / 2 - (gx - gw) / 2, 2),
                      nut_into_gasket_bead_mm=round(abs(x) + h["nut_d"] / 2 - (gx - gw) / 2, 2),
                      door_ground_stud_from_hole_center_mm=round(
                          ((S["gstud_door"][0] - x) ** 2 + (S["gstud_door"][1] - y) ** 2) ** 0.5, 2),
                      hole_cuts=dict(gasket_mm3=vol(hole, sag["gasket"]), body_and_collar_mm3=vol(hole, sag["body"]),
                                     door_ground_stud_mm3=vol(cyl(x, y, S["door_z"][0] - 20, S["door_z"][1] + 1, h["d"] / 2),
                                                              sag["door_ground_stud"])),
                      nut_overlaps=dict(gasket_mm3=vol(nut, sag["gasket"]), body_and_collar_mm3=vol(nut, sag["body"])))
res["boxes"]["Saginaw SCE-16EL1208SSLP (the repo's model, ef_saginaw.py)"] = rows

# --- the Wiegmann, from the maker's STEP ----------------------------------------------------------------------------
W = cq.importers.importStep(step).solids().vals()
order = sorted(range(len(W)), key=lambda i: -W[i].Volume())
body, door = W[order[0]], W[order[1]]
db = door.BoundingBox()
# the gasket: the solid, other than body and door, whose box is nearly as wide and long as the door's and thin in z
gask = None
for i in order[2:]:
    b = W[i].BoundingBox()
    if b.xlen > 200 and b.ylen > 300 and b.zlen < 15:
        gask = W[i]
        gb = b
        break
skin_in_w = db.zmax - 1.88
rows = {}
for name, h in HOLES.items():
    x, y = step_xy(h["world"])
    hole = cyl(x, y, db.zmax - 12.5, db.zmax + 1, h["d"] / 2)
    nut = ring(x, y, skin_in_w - 6.0, skin_in_w, h["d"] / 2 - 0.25, h["nut_d"] / 2)
    hits_hole, hits_nut = [], []
    for i in order:
        if i == order[1]:
            continue                                     # the door itself: the hole is meant to cut it
        b = W[i].BoundingBox()
        if b.xmin > x + 40 or b.xmax < x - 40 or b.ymin > y + 40 or b.ymax < y - 40:
            continue
        label = "body" if i == order[0] else ("gasket" if gask is not None and W[i] is gask else
                                              "solid %d (%.1f cm3; x %.1f..%.1f, y %.1f..%.1f, z %.1f..%.1f)" % (
                                                  i, W[i].Volume() / 1000, b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
        for shape, hits in ((hole, hits_hole), (nut, hits_nut)):
            v = vol(shape, W[i])
            if v:
                hits.append(dict(part=label, volume_mm3=v))
    rows[name] = dict(step_xy=[round(x, 2), round(y, 2)], hole_edge_from_center_line_mm=round(abs(x) + h["d"] / 2, 2),
                      door_edge_on_the_hinge_side_mm=round(-db.xmin, 2),
                      gasket_box_mm=None if gask is None else dict(x=[round(gb.xmin, 2), round(gb.xmax, 2)],
                                                                    z=[round(gb.zmin, 2), round(gb.zmax, 2)]),
                      hole_cuts=hits_hole, nut_overlaps=hits_nut)
res["boxes"]["Wiegmann SSN4161208 (maker's STEP)"] = rows
res["relief_flange_60mm"] = dict(
    reaches_from_center_line_mm=round(abs(step_xy(HOLES["relief (36.5 mm hole, M36 nut)"]["world"])[0]) + 30.0, 2),
    saginaw_door_edge_mm=round(-S["door"][0], 2), wiegmann_door_edge_mm=round(-db.xmin, 2))
json.dump(res, open(out_path, "w"), indent=1)
print(json.dumps(res, indent=1))
