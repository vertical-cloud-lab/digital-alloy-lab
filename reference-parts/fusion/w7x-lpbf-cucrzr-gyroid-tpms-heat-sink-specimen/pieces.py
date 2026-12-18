"""FT-1 pieces of the W7-X gyroid specimen, built directly from the generator inside each piece's box.

Called by ../make_print_sections.py (kind "hook"). Cutting the full layered model with a box needs more than 3 GB, so
the shell and the gyroid are rebuilt only inside the box, from the same dimensions (read from part.yaml) and the same
global coordinates as build.py, and glued into one solid so the mesh is watertight.
"""
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from tpms import gyroid_level_for_thickness, gyroid_sheet_layers  # noqa: E402


def piece(name, p):
    dims = {k: v["value"] for k, v in yaml.safe_load((HERE / "part.yaml").read_text())["dimensions"].items()}
    H, W, s = dims["ch_h"], dims["ch_w"], dims["shell"]
    cell = (dims["cell_x"], dims["cell_y"], dims["cell_z"])
    level = gyroid_level_for_thickness(dims["gy_wall"], cell)
    x0, x1, y0, y1, z0, z1 = (p[k] for k in ("x0", "x1", "y0", "y1", "z0", "z1"))
    zg0, zg1 = max(z0, 0.0), min(z1, H)
    gy = gyroid_sheet_layers((x0, x1), (max(y0, -W / 2), min(y1, W / 2)), (zg0, zg1), cell, level, dz=dims["layer"],
                             res=0.1, spline=True, step=1.0)
    solids = list(gy.Solids())
    if z0 < 0:  # bottom shell under the channel
        solids.append(cq.Solid.makeBox(x1 - x0, y1 - y0, -z0, cq.Vector(x0, y0, z0)))
    if z1 > H:  # roof over the channel
        solids.append(cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - H, cq.Vector(x0, y0, H)))
    return cq.Workplane("XY").add(solids[0].fuse(*solids[1:], glue=True))
