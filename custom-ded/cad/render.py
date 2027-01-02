"""Still renders of CuDED-1 from the exported meshes (out/parts.json + out/stl/*.stl), issue 469.

Reads only the export, the way a video renderer would, so it also tests the export format.

Run:  xvfb-run -a python custom-ded/cad/render.py      # writes out/render-*.png (< 400 KB each, ~20 s)
      xvfb-run -a python custom-ded/cad/render.py --variant rack   # out/variant-rack/render-rack.png
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import pyvista as pv
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
VARIANT = sys.argv[sys.argv.index("--variant") + 1] if "--variant" in sys.argv else None
OUT = HERE / "out" / "variant-rack" if VARIANT == "rack" else HERE / "out"
META = json.loads((OUT / "parts.json").read_text())

GHOST = ("Chamber left wall", "Chamber right wall", "Chamber back wall", "Chamber front plate", "Front door",
         "Laser-safety window", "Hood over", "Lower-bay side", "Lower-bay front", "Glove ports",
         "Door hinges", "Door interlock")


def load(pred):
    out = []
    for p in META["parts"]:
        if pred(p):
            out.append((p, pv.read(str(OUT / p["file"]))))
    return out


def save(pl, name, size):
    img = pl.screenshot(return_img=True, window_size=size)
    pl.close()
    im = Image.fromarray(img).convert("RGB")
    im = im.quantize(colors=200, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    path = OUT / f"render-{name}.png"
    im.save(path, optimize=True)
    return path, path.stat().st_size


def add(pl, items, ghost=(), hide=(), ghost_opacity=0.18):
    for p, m in items:
        if any(h in p["name"] for h in hide):
            continue
        op = ghost_opacity if any(g in p["name"] for g in ghost) else 1.0
        if "window" in p["name"].lower() and op == 1.0:
            op = 0.45
        pl.add_mesh(m, color=p["color"], opacity=op, smooth_shading=False, specular=0.15,
                    show_edges=False)


def machine():
    items = load(lambda p: p["state"] <= 7)
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1050))
    pl.set_background("white")
    add(pl, items, ghost=GHOST)
    pl.camera_position = [(3700, -3100, 2900), (600, 430, 1080), (0, 0, 1)]
    pl.camera.view_angle = 30
    pl.enable_anti_aliasing("ssaa")
    return save(pl, "machine", (1400, 1050))


def head():
    items = load(lambda p: p["state"] <= 7)
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1050))
    pl.set_background("white")
    hide = ("Front door", "Laser-safety window", "Chamber front plate", "Glove ports", "Door hinges",
            "Door interlock", "Hood over", "LED light bar", "Chamber right wall", "Feeder", "Powder feeder",
            "Lower-bay", "O2 analyzer", "Gas panel")
    add(pl, items, ghost=("Chamber left wall", "Chamber back wall", "Fabric bellows", "Bellows seat collar",
                          "Chamber roof plate", "Frame posts", "Frame rails"), hide=hide, ghost_opacity=0.25)
    pl.camera_position = [(1250, -420, 1620), (500, 425, 1330), (0, 0, 1)]
    pl.camera.view_angle = 30
    pl.enable_anti_aliasing("ssaa")
    return save(pl, "head", (1400, 1050))


def lower_bay():
    items = load(lambda p: p["state"] <= 7)
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1050))
    pl.set_background("white")
    hide = ("Lower-bay front doors", "Front door", "Laser-safety window", "Glove ports", "Door hinges",
            "Door interlock")
    add(pl, items, ghost=GHOST + ("Electrical cabinet", "HEPA", "Buck-boost"), hide=hide, ghost_opacity=0.2)
    pl.camera_position = [(-1500, -3300, 2400), (500, 420, 1050), (0, 0, 1)]
    pl.camera.view_angle = 32
    pl.enable_anti_aliasing("ssaa")
    return save(pl, "lower-bay-fiber", (1400, 1050))


def robot():
    items = load(lambda p: p["state"] == 8)
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1050))
    pl.set_background("white")
    add(pl, items)
    floor = pv.Plane(center=(2450, 300, -1), direction=(0, 0, 1), i_size=2200, j_size=1600)
    pl.add_mesh(floor, color="#eeeeee")
    pl.camera_position = [(3900, -2200, 2300), (2550, 300, 600), (0, 0, 1)]
    pl.camera.view_angle = 30
    pl.enable_anti_aliasing("ssaa")
    return save(pl, "robot", (1400, 1050))


def rack():
    """Rack variant: machine and laser rack from the front left, enclosure and rack skins ghosted."""
    items = load(lambda p: p["state"] <= 7)
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1050))
    pl.set_background("white")
    add(pl, items, ghost=GHOST + ("19-inch rack cabinet",), ghost_opacity=0.2)
    pl.camera_position = [(-2600, -3600, 2500), (100, 430, 950), (0, 0, 1)]
    pl.camera.view_angle = 33
    pl.enable_anti_aliasing("ssaa")
    return save(pl, "rack", (1400, 1050))


if __name__ == "__main__":
    for f in ((rack,) if VARIANT == "rack" else (machine, head, lower_bay, robot)):
        path, size = f()
        print(path.name, size)
