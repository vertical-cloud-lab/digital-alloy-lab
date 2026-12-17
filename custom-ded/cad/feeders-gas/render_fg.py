"""Close-up stills of CuDED-1's powder feeders and gas parts, from an export (parts.json + stl/), issue 518.

Reads only the export, as `../render.py` does, so the same script draws the "before" stills (from main's export,
copied aside before this branch changed the model) and the "after" stills (from this branch's export).

Run:  xvfb-run -a python custom-ded/cad/feeders-gas/render_fg.py <export dir> <prefix>
      e.g. ... render_fg.py custom-ded/cad/out after      # writes custom-ded/cad/feeders-gas/after-*.png
"""
from __future__ import annotations

import json
import pathlib
import sys

import pyvista as pv
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent / "out"
PREFIX = sys.argv[2] if len(sys.argv) > 2 else "after"
META = json.loads((SRC / "parts.json").read_text())

GHOST = ("Chamber left wall", "Chamber right wall", "Chamber back wall", "Chamber front plate", "Front door",
         "Laser-safety window", "Hood over", "Lower-bay side", "Lower-bay front", "Glove ports", "Door hinges",
         "Door interlock")
# subsystem parts drawn solid in every view; everything else is ghosted so the feeders and gas parts stand out
MINE = ("feed", "gas")


def load(pred):
    return [(p, pv.read(str(SRC / p["file"]))) for p in META["parts"] if pred(p)]


def save(pl, name, size=(1400, 1050)):
    img = pl.screenshot(return_img=True, window_size=size)
    pl.close()
    im = Image.fromarray(img).convert("RGB")
    im = im.quantize(colors=200, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    path = HERE / f"{PREFIX}-{name}.png"
    im.save(path, optimize=True)
    return path, path.stat().st_size


def is_mine(p):
    return p["subsystem"] in MINE or p["name"].startswith(("Gas panel", "Feeder", "Powder", "Weighing", "Y mixer",
                                                           "Main powder", "Plate gland", "Carrier", "MFC"))


def scene(cam, hide=(), ghost_all=True, ghost_op=0.12):
    items = load(lambda p: p["state"] <= 7)
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1050))
    pl.set_background("white")
    for p, m in items:
        if any(h in p["name"] for h in hide):
            continue
        if is_mine(p):
            op = 1.0
        elif any(g in p["name"] for g in GHOST):
            op = 0.08
        else:
            op = ghost_op if ghost_all else 1.0
        pl.add_mesh(m, color=p["color"], opacity=op, smooth_shading=False, specular=0.15, show_edges=False)
    pl.camera_position = cam
    pl.camera.view_angle = 30
    pl.enable_anti_aliasing("ssaa")
    return pl


def views():
    out = []
    # 1. the whole machine from the front right, the feeder and gas parts solid (same camera before and after)
    out.append(save(scene([(3300, -2600, 2600), (800, 430, 1100), (0, 0, 1)], ghost_op=0.18), "machine"))
    if PREFIX == "before":
        # 2. the powder path from the shelf feeders to the head, from above the right front
        out.append(save(scene([(150, -1250, 2550), (850, 450, 1480), (0, 0, 1)], ghost_op=0.10), "powder-path"))
        # 3. the gas panel box and the lower right side
        out.append(save(scene([(2500, -900, 1100), (1050, 450, 650), (0, 0, 1)], ghost_op=0.12), "gas-panel"))
        return out
    # after (issue 518): the feeders stand on the floor at the right side and the gas panel is on the back face
    # 2. the powder path: floor feeders and the weighing feeder up to the mixer on the top rail and on to the head
    out.append(save(scene([(3000, -1900, 2300), (1050, 300, 1000), (0, 0, 1)], ghost_op=0.10), "powder-path"))
    # 3. the gas panel on the back face, from behind the machine
    out.append(save(scene([(1500, 2750, 1500), (680, 960, 860), (0, 0, 1)], ghost_op=0.10), "gas-panel"))
    # 4. the weighing feeder on its stand, from the front right
    out.append(save(scene([(2050, -1150, 1350), (1360, -190, 860), (0, 0, 1)], ghost_op=0.10), "weighing-feeder"))
    # 5. the mixer, the clamp and the main hose's bend over the right top rail
    out.append(save(scene([(1650, -350, 1900), (1050, 425, 1500), (0, 0, 1)], ghost_op=0.10), "mixer"))
    # 6. the weighing feeder cut through its axis (Y = -190), seen from the front
    out.append(save(section(), "weighing-feeder-section"))
    # 7. the purge rotameter (from Dwyer's STEP: tapered front, knob on the inlet axis), side profile from -X
    out.append(save(rotameter_profile(), "rotameter"))
    return out


def rotameter_profile():
    """The gas panel seen edge-on from -X with a narrow lens: the rotameter's front face rises from 50 mm off the
    plate at the inlet end to 63.5 mm at the outlet end (Dwyer's STEP), and the valve knob sits on the inlet axis."""
    pl = scene([(-1800, 960, 830), (435, 960, 830), (0, 0, 1)], ghost_op=0.04)
    pl.camera.view_angle = 14
    y0, z0 = 893.0, 630.0                       # panel front face; rotameter bottom (panel frame v0 = 30)
    labels = {"front face 63.5 mm off the plate (outlet end)": (435, y0 + 63.5, z0 + 380),
              "50.0 mm (inlet end)": (435, y0 + 50.0, z0 + 2),
              "valve knob, tip 100 mm out": (435, y0 + 100.0, z0 + 25.4),
              "bulkhead unions (KQ2E06-00A)": (435, y0 + 12.0, z0 + 460)}
    pl.add_point_labels(list(labels.values()), list(labels.keys()), font_size=18, point_size=8,
                        point_color="#c0392b", shape_opacity=0.7, always_visible=True)
    return pl


def section(y_cut=-190.0):
    """The weighing feeder's parts cut by the plane Y = y_cut (the module's axis), the far half kept."""
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1050))
    pl.set_background("white")
    keep = lambda p: p["name"].startswith("Weighing feeder") and "hose to the mixer" not in p["name"]   # noqa: E731
    for p, m in load(keep):
        c = m.clip(normal=(0, -1, 0), origin=(0, y_cut, 0), invert=True)
        if c.n_points:
            pl.add_mesh(c, color=p["color"], smooth_shading=False, specular=0.15)
    labels = {"hopper, 176 mL, 15 deg cone": (1412, y_cut, 935), "grooved disc": (1475, y_cut, 842),
              "stepper (under the plate)": (1412, y_cut, 805), "TAL220B load cell": (1415, y_cut, 776),
              "overload stop": (1342, y_cut + 120, 790)}
    pl.add_point_labels(list(labels.values()), list(labels.keys()), font_size=18, point_size=8,
                        point_color="#c0392b", shape_opacity=0.7, always_visible=True)
    pl.camera_position = [(1370, -930, 925), (1370, -150, 885), (0, 0, 1)]
    pl.camera.view_angle = 30
    pl.enable_anti_aliasing("ssaa")
    return pl


if __name__ == "__main__":
    for path, size in views():
        print(path.name, size)
