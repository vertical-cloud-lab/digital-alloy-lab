"""Before and after stills of CuDED-1's enclosure subsystem (issue 520).

Builds the model straight from a `model.py` (this branch's, or main's copy for "before") at the home pose and renders
three views with this subsystem's parts in color and everything else in light gray:

- `front`: the door, window, glove ports and gloves, hinges, latches and interlocks, from the front left;
- `right`: the exhaust port, hose, spark arrestor, HEPA unit, O2 analyzer and the relief valve, from the right;
- `inside`: the chamber with the front plate and door hidden: diffuser, exhaust and sample ports, light, gloves.

Run:  xvfb-run -a python custom-ded/cad/enclosure/render_enclosure.py --tag after
      git show origin/main:custom-ded/cad/model.py > /tmp/before/model.py
      xvfb-run -a python custom-ded/cad/enclosure/render_enclosure.py --tag before --model-dir /tmp/before
Writes custom-ded/cad/enclosure/out/<tag>-<view>.png (about 10 s for the three).
"""
from __future__ import annotations

import argparse
import importlib.util
import pathlib
import sys

import numpy as np
import pyvista as pv
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parent

# this subsystem's parts, by name prefix (both the envelope names on main and this branch's names)
MINE = ("Chamber left wall", "Chamber right wall", "Chamber back wall", "Chamber front plate", "Front door",
        "Laser-safety window", "Glove", "Door hinges", "Door interlock", "LED light bar", "Ar diffuser",
        "Exhaust", "O2 sample", "O2 analyzer", "HEPA", "Spark arrestor", "Relief valve", "Chamber relief",
        "Argon inlet", "Building exhaust", "Door latch", "Door gasket")
HIDE_INSIDE = ("Chamber front plate", "Front door", "Laser-safety window", "Door hinges", "Door interlock",
               "Door latch", "Door gasket", "Glove ports", "Hood over", "Chamber right wall")


def load_model(model_dir: pathlib.Path):
    sys.path.insert(0, str(model_dir))
    if str(CAD) not in sys.path:
        sys.path.append(str(CAD))
    spec = importlib.util.spec_from_file_location("model", model_dir / "model.py")
    M = importlib.util.module_from_spec(spec)
    sys.modules["model"] = M
    spec.loader.exec_module(M)
    return M


def to_pv(m):
    faces = np.hstack([np.full((len(m.faces), 1), 3), np.asarray(m.faces)]).ravel()
    return pv.PolyData(np.asarray(m.vertices, float), faces)


def mine(name):
    return any(name.startswith(k) for k in MINE)


def scene(M, view, tag):
    ps = M.machine_parts(*M.HOME, state=7)
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1050))
    pl.set_background("white")
    for p in ps:
        if view == "inside" and any(p.name.startswith(h) for h in HIDE_INSIDE) and not p.name.startswith("Glove"):
            continue
        if view == "inside" and p.name.startswith("Glove ports"):
            continue
        m = to_pv(M.part_mesh(p))
        if mine(p.name):
            op = 0.45 if "window" in p.name.lower() and "frame" not in p.name.lower() else 1.0
            if view == "right" and p.name.startswith(("Chamber right wall", "Lower-bay")):
                op = 0.25
            pl.add_mesh(m, color=p.color, opacity=op, smooth_shading=False, specular=0.2)
        else:
            op = 0.30
            if view == "right" and p.name.startswith(("Lower-bay", "Gas panel", "Buck-boost")):
                op = 0.12
            pl.add_mesh(m, color="#d5d8dc", opacity=op, smooth_shading=False)
    cams = {
        "front": [(-950, -2450, 1850), (520, 120, 1130), (0, 0, 1)],
        "right": [(3350, -250, 1750), (870, 420, 900), (0, 0, 1)],
        "inside": [(500, -1950, 1560), (500, 450, 1110), (0, 0, 1)],
    }
    pl.camera_position = cams[view]
    pl.camera.view_angle = 30
    pl.add_text(f"{tag}: {view}", position="upper_left", font_size=11, color="#333333")
    pl.enable_anti_aliasing("ssaa")
    img = pl.screenshot(return_img=True, window_size=(1400, 1050))
    pl.close()
    im = Image.fromarray(img).convert("RGB").quantize(colors=200, method=Image.Quantize.MEDIANCUT,
                                                      dither=Image.Dither.NONE)
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    path = out / f"{tag}-{view}.png"
    im.save(path, optimize=True)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="after")
    ap.add_argument("--model-dir", default=str(CAD))
    ap.add_argument("--views", default="front,right,inside")
    a = ap.parse_args()
    M = load_model(pathlib.Path(a.model_dir))
    for v in a.views.split(","):
        p = scene(M, v, a.tag)
        print(p.relative_to(CAD.parent.parent), p.stat().st_size)


if __name__ == "__main__":
    main()
