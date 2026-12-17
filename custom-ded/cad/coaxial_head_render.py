"""Before and after stills of CuDED-1's coaxial head subsystem (issue 516).

Reads an export (parts.json + stl/*.stl) the way render.py does, so the same cameras show the envelopes on `main`
("before") and the reconstructed head ("after").

Run:  xvfb-run -a python custom-ded/cad/coaxial_head_render.py after                 # this branch's out/
      xvfb-run -a python custom-ded/cad/coaxial_head_render.py before <cad dir>      # another export's out/
Writes out/coaxial-head/render-<tag>-<view>.png (< 400 KB each).
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import pyvista as pv
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
TAG = sys.argv[1] if len(sys.argv) > 1 else "after"
SRC = pathlib.Path(sys.argv[2]) / "out" if len(sys.argv) > 2 else HERE / "out"
META = json.loads((SRC / "parts.json").read_text())
DEST = HERE / "out" / "coaxial-head"
DEST.mkdir(parents=True, exist_ok=True)

# what the head views leave out (the enclosure, the lower bay, the feeders and the hood)
HIDE = ("Front door", "Laser-safety window", "Chamber front plate", "Glove ports", "Door hinges", "Door interlock",
        "Hood over", "LED light bar", "Chamber right wall", "Chamber left wall", "Chamber back wall", "Feeder",
        "Powder feeder", "Lower-bay", "O2 analyzer", "Gas panel", "Y mixer", "Main powder hose", "Exhaust",
        "Ar diffuser", "Frame posts", "Frame rails", "Leveling feet", "Chamber floor plate", "Process fiber",
        "Fiber laser", "Laser shelf", "Cooling skid", "Brazed-plate", "Drip tray", "Electrical cabinet", "HEPA",
        "Buck-boost", "Spare fiber", "O2 sample")
GHOST = ("Chamber roof plate", "Fabric bellows", "Bellows seat collar", "Z ballscrew module", "Z carriage plate",
         "Z column", "Bellows lower flange")


def load():
    out = []
    for p in META["parts"]:
        if p["state"] > 7 or any(h in p["name"] for h in HIDE):
            continue
        out.append((p, pv.read(str(SRC / p["file"]))))
    return out


def head_axis():
    """Head axis from the export: the nozzle's bounding box (x, y center) and its lowest point."""
    noz = next(p for p in META["parts"] if "nozzle" in p["name"].lower() and p["subsystem"] == "head")
    b = np.array(noz["bbox_mm"])
    return np.array([(b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2, b[0][2]])


def shoot(items, cam, name, ghost=GHOST, ghost_opacity=0.22, extra=(), size=(1400, 1050)):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    for p, m in items:
        op = ghost_opacity if any(g in p["name"] for g in ghost) else 1.0
        pl.add_mesh(m, color=p["color"], opacity=op, smooth_shading=False, specular=0.15)
    for mesh, color, op in extra:
        pl.add_mesh(mesh, color=color, opacity=op)
    pl.camera_position = cam
    pl.camera.view_angle = 30
    pl.enable_anti_aliasing("ssaa")
    img = pl.screenshot(return_img=True, window_size=size)
    pl.close()
    im = Image.fromarray(img).convert("RGB").quantize(colors=200, method=Image.Quantize.MEDIANCUT,
                                                      dither=Image.Dither.NONE)
    path = DEST / f"render-{TAG}-{name}.png"
    im.save(path, optimize=True)
    return path, path.stat().st_size


def overlays():
    """Beam cone and powder-jet axes from coaxial_head.py (after only; the envelopes had none)."""
    try:
        sys.path.insert(0, str(HERE))
        import coaxial_head as CH
    except Exception:
        return []
    out = []
    for kind, pts, r in CH.overlay_lines(META):
        line = pv.Spline(np.asarray(pts), 40).tube(radius=r)
        out.append((line, "#e74c3c" if kind == "beam" else "#2c7fb8", 0.85))
    return out


if __name__ == "__main__":
    items = load()
    tip = head_axis()
    ex = overlays() if TAG == "after" else []
    hx, hy, tz = tip
    views = {
        # the whole head stack, from the front right, above the roof and down to the wall
        "assembly": [(hx + 760, hy - 820, tz + 520), (hx, hy, tz + 250), (0, 0, 1)],
        # the nozzle over the 40 mm test wall, from the side, at the height of the tip
        "nozzle": [(hx + 330, hy - 300, tz + 70), (hx, hy, tz + 10), (0, 0, 1)],
        # the clamp, tilt mount and bellows top, from the back left
        "clamp": [(hx - 620, hy - 520, tz + 640), (hx, hy + 60, tz + 380), (0, 0, 1)],
    }
    for name, cam in views.items():
        path, size = shoot(items, cam, name, extra=ex)
        print(path.relative_to(HERE), size)
