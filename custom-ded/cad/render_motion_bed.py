"""Close-up stills of CuDED-1's motion, bed and heater subsystem (issue 519), from the exported meshes.

Reads only `out/parts.json` and `out/stl/*.stl`, as `render.py` does, so the same script renders the baseline
("before", from the files PR 471 committed) and this subsystem's upgrade ("after").

Run:  xvfb-run -a python custom-ded/cad/render_motion_bed.py before   # out/motion-bed/before-*.png
      xvfb-run -a python custom-ded/cad/render_motion_bed.py after    # out/motion-bed/after-*.png
"""
from __future__ import annotations

import json
import pathlib
import sys

import pyvista as pv
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
DEST = OUT / "motion-bed"
META = json.loads((OUT / "parts.json").read_text())
TAG = sys.argv[1] if len(sys.argv) > 1 else "after"

ENCL = ("Chamber left wall", "Chamber right wall", "Chamber back wall", "Chamber front plate", "Front door",
        "Laser-safety window", "Hood over", "Lower-bay", "Glove ports", "Door hinges", "Door interlock",
        "LED light bar", "Ar diffuser", "Exhaust port", "O2 sample port", "Exhaust elbow")
UPPER = ("Powder feeder", "Feeder", "Y mixer", "Main powder hose", "Gas panel", "O2 analyzer", "Process fiber")


def load(pred):
    return [(p, pv.read(str(OUT / p["file"]))) for p in META["parts"] if pred(p)]


def save(pl, name, size=(1400, 1050)):
    img = pl.screenshot(return_img=True, window_size=size)
    pl.close()
    im = Image.fromarray(img).convert("RGB")
    im = im.quantize(colors=200, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    DEST.mkdir(parents=True, exist_ok=True)
    path = DEST / f"{TAG}-{name}.png"
    im.save(path, optimize=True)
    return path, path.stat().st_size


def add(pl, items, ghost=(), hide=(), op_ghost=0.15):
    for p, m in items:
        if any(h in p["name"] for h in hide):
            continue
        op = op_ghost if any(g in p["name"] for g in ghost) else 1.0
        pl.add_mesh(m, color=p["color"], opacity=op, smooth_shading=False, specular=0.2, show_edges=False)


def plotter():
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1050))
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    return pl


def xy_table():
    """The XY table and heater stack from the front right, enclosure and head hidden, frame ghosted."""
    items = load(lambda p: p["state"] <= 7 and p["state"] != 4 and p["subsystem"] not in ("head",))
    pl = plotter()
    add(pl, items, ghost=("Frame posts", "Frame rails", "Chamber roof plate", "Lower-bay", "Electrical cabinet",
                          "Cooling skid", "HEPA", "Buck-boost", "Laser shelf", "Fiber laser", "Drip tray",
                          "Spare fiber", "Brazed-plate", "Exhaust hose"),
        hide=ENCL + UPPER, op_ghost=0.12)
    pl.camera_position = [(1350, -520, 1420), (500, 425, 960), (0, 0, 1)]
    pl.camera.view_angle = 34
    return save(pl, "xy-table")


def bed():
    """Heater stack close-up: plate, cartridges, clamps, thermocouple, standoffs, power-meter head."""
    items = load(lambda p: p["state"] in (2, 3))
    pl = plotter()
    add(pl, items, hide=("Y ballscrew", "Y bellows", "XY base plate"))
    pl.camera_position = [(820, -120, 1260), (480, 330, 1060), (0, 0, 1)]
    pl.camera.view_angle = 32
    return save(pl, "bed")


def z_axis():
    """The Z module, its carriage, column and arm from the right, roof and hood ghosted."""
    items = load(lambda p: p["state"] <= 7)
    pl = plotter()
    add(pl, items, ghost=("Hood over", "Chamber roof plate", "Fabric bellows", "Bellows seat collar",
                          "Frame posts", "Frame rails", "Chamber back wall", "Chamber right wall"),
        hide=("Powder feeder", "Feeder shelf", "Feeder 1", "Feeder 2", "Gas panel", "O2 analyzer", "Front door",
              "Glove ports", "Laser-safety window", "Door hinges", "Door interlock", "Lower-bay",
              "Chamber front plate", "Chamber left wall"), op_ghost=0.18)
    pl.camera_position = [(1650, 250, 1950), (500, 690, 1640), (0, 0, 1)]
    pl.camera.view_angle = 30
    return save(pl, "z-axis")


if __name__ == "__main__":
    for f in (xy_table, bed, z_axis):
        path, size = f()
        print(path.relative_to(HERE), size)
