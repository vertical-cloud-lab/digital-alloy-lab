"""FT-1 piece of the E-029-03 test structure, built directly inside the piece's box (see ../make_print_sections.py,
kind "hook"): the body's walls and sleeves are cut from a plain solid and the gyroid layers are generated for the box
only, from part.yaml's dimensions and build.py's coordinates, then glued into one watertight solid."""
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from tpms import gyroid_level_for_fraction, gyroid_sheet_layers  # noqa: E402


def piece(name, p):
    v = {k: x["value"] for k, x in yaml.safe_load((HERE / "part.yaml").read_text())["dimensions"].items()}
    BW, BL, BH = v["body_w"], v["body_l"], v["body_h"]
    LW, LH = v["lat_w"], v["lat_h"]
    z_lat0, z_lat1 = v["wall_bot"], v["wall_bot"] + LH
    holes = [(sx * (BW / 2 - v["tc_x"]), sy * (BL / 2 - v["tc_y"])) for sx in (-1, 1) for sy in (-1, 1)]
    rs = v["tc_sleeve_d"] / 2
    body = cq.Workplane("XY").box(BW, BL, BH, centered=(True, True, False))
    body = body.cut(cq.Workplane("XY").box(LW, BL + 2, LH, centered=(True, True, False)).translate((0, 0, z_lat0)))
    for hx, hy in holes:
        body = body.union(cq.Workplane("XY").workplane(offset=z_lat0).center(hx, hy).circle(rs)
                          .extrude(v["tc_depth"] + 0.5 - z_lat0))
        body = body.cut(cq.Workplane("XY").center(hx, hy).circle(v["tc_d"] / 2).extrude(v["tc_depth"]))
    x0, x1, y0, y1, z0, z1 = (p[k] for k in ("x0", "x1", "y0", "y1", "z0", "z1"))
    box = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
    walls = body.intersect(box)
    cell = (v["cell"],) * 3
    level = gyroid_level_for_fraction(v["vf"], cell)
    keep = [(hx, hy, rs, z_lat0, v["tc_depth"] + 0.5) for hx, hy in holes]
    gy = gyroid_sheet_layers((max(x0, -LW / 2), min(x1, LW / 2)), (y0, y1), (max(z0, z_lat0), min(z1, z_lat1)), cell,
                             level, dz=v["layer"], res=0.1, spline=True, step=1.0, keepout=keep)
    layers = list(gy.Solids())
    gy_one = layers[0].fuse(*layers[1:], glue=True)  # the layers only touch each other
    w = list(walls.solids().vals())
    return cq.Workplane("XY").add(w[0].fuse(*w[1:], gy_one))  # a plain fuse where the sleeves overlap the lattice
