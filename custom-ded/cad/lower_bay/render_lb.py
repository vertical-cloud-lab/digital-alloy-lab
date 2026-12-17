"""Before and after stills of the CuDED-1 lower bay (issue 521), from an export (parts.json + stl/).

    xvfb-run -a python custom-ded/cad/lower_bay/render_lb.py --tag before --src <export dir>
    xvfb-run -a python custom-ded/cad/lower_bay/render_lb.py --tag after           # custom-ded/cad/out
    python custom-ded/cad/lower_bay/render_lb.py --pair                             # side-by-side JPEGs

Writes custom-ded/cad/out/lower-bay/<tag>-<view>.png (the same cameras for both tags) and, with --pair,
before-after-<view>.jpg. The skins, the lower-bay doors and everything above the lower bay are hidden or ghosted so
the bay's contents show.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parent
DEST = CAD / "out" / "lower-bay"


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


# hidden in every view: skins, doors and the parts above the lower bay that would block the view
HIDE_ALWAYS = ("Lower-bay front doors", "Front door", "Laser-safety window", "Glove ports", "Door hinges",
               "Door interlock", "Lower-bay side and back skins", "Chamber left wall", "Chamber right wall",
               "Chamber back wall", "Chamber front plate", "Hood over", "LED light bar", "Powder feeder",
               "Feeder shelf", "Feeder 1", "Feeder 2", "Y mixer", "Main powder hose")
# ghosted: the chamber's floor and what stands on it
GHOST = ("Chamber floor plate", "Chamber roof plate", "XY base plate", "ballscrew", "carriage", "bellows",
         "Bellows", "Fabric", "Calcium", "Ceramic", "Cartridge", "Heater plate", "Substrate", "Low toe",
         "Type-K", "Power-meter", "Test wall", "nozzle", "Nozzle", "Protective window", "Focusing", "Collimator",
         "QBH", "Powder", "Plate gland", "Z ", "Head clamp", "Ar diffuser", "Exhaust port", "O2 sample",
         "Frame posts", "Frame rails")

VIEWS = {
    # name: (camera position, focal point, view up, view angle, extra hidden, extra ghosted)
    "front": ((2300, -2200, 1500), (520, 420, 420), (0, 0, 1), 30, (), ()),
    "back": ((-1300, 2900, 1500), (520, 430, 420), (0, 0, 1), 30, (), ()),
    "top": ((520, 300, 2600), (520, 430, 300), (0, 1, 0), 30,
            ("Chamber floor plate", "Chamber roof plate", "XY base plate", "ballscrew", "carriage", "bellows",
             "Bellows", "Fabric", "Calcium", "Ceramic", "Cartridge", "Heater plate", "Substrate", "Low toe",
             "Type-K", "Power-meter", "Test wall", "nozzle", "Nozzle", "Protective window", "Focusing",
             "Collimator", "QBH", "Powder", "Plate gland", "Z ", "Head clamp", "Ar diffuser", "Exhaust",
             "O2 sample", "Fiber laser", "Laser shelf", "Process fiber"), ("Frame rails", "Frame posts")),
}


def render(src: pathlib.Path, tag: str):
    import pyvista as pv
    from PIL import Image
    meta = json.loads((src / "parts.json").read_text())
    items = []
    for p in meta["parts"]:
        if p["state"] > 7:
            continue
        items.append((p, pv.read(str(src / p["file"]))))
    DEST.mkdir(parents=True, exist_ok=True)
    out = []
    for view, (cpos, focal, up, angle, hide_x, ghost_x) in VIEWS.items():
        pl = pv.Plotter(off_screen=True, window_size=(1300, 1000))
        pl.set_background("white")
        hide = HIDE_ALWAYS + tuple(hide_x)
        ghost = GHOST + tuple(ghost_x)
        for p, m in items:
            name = p["name"]
            if any(h in name for h in hide):
                continue
            # parts above the lower bay that are not in the ghost list are hidden (keeps the bay readable)
            bb = p.get("bbox_mm")
            if bb and bb[0][2] > 845 and not any(g in name for g in ghost):
                continue
            op = 0.15 if any(g in name for g in ghost) else 1.0
            pl.add_mesh(m, color=p["color"], opacity=op, smooth_shading=False, specular=0.15)
        pl.camera_position = [cpos, focal, up]
        pl.camera.view_angle = angle
        pl.add_text(f"{tag}: {view}", position="upper_left", font_size=12, color="#333333")
        pl.enable_anti_aliasing("ssaa")
        img = pl.screenshot(return_img=True, window_size=(1300, 1000))
        pl.close()
        im = Image.fromarray(img).convert("RGB").quantize(colors=200, method=Image.Quantize.MEDIANCUT,
                                                          dither=Image.Dither.NONE)
        path = DEST / f"{tag}-{view}.png"
        im.save(path, optimize=True)
        out.append((path.name, path.stat().st_size))
    return out


def pair():
    from PIL import Image
    out = []
    for view in VIEWS:
        a, b = DEST / f"before-{view}.png", DEST / f"after-{view}.png"
        if not (a.exists() and b.exists()):
            continue
        ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
        w = ia.width + ib.width
        im = Image.new("RGB", (w, max(ia.height, ib.height)), "white")
        im.paste(ia, (0, 0))
        im.paste(ib, (ia.width, 0))
        im = im.resize((w * 3 // 4, im.height * 3 // 4))
        path = DEST / f"before-after-{view}.jpg"
        im.save(path, quality=82, optimize=True)
        out.append((path.name, path.stat().st_size))
    return out


if __name__ == "__main__":
    if "--pair" in sys.argv:
        for r in pair():
            print(*r)
    else:
        src = pathlib.Path(arg("--src", str(CAD / "out")))
        for r in render(src, arg("--tag", "after")):
            print(*r)
