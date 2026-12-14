"""Render the concept CAD from concept_cad.py (offscreen; run under xvfb-run).

    xvfb-run -a -s "-screen 0 1600x1000x24" python desktop-lpbf/large-format/concept_render.py

Reads out/cad/<name>.npz and <name>_parts.json, writes out/cad/render_<name>_<view>.png (1500 x 950 px).
"""

import json
from pathlib import Path

import numpy as np
import pyvista as pv

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "cad"
pv.OFF_SCREEN = True
SIZE = (1500, 950)

LABELS = {
    "gantry_bay": [
        ((1060, -900, 870), "8 galvo heads on their own carriages"),
        ((1350, 1375, 1100), "steel box bridge, 0.6 m above the carriages"),
        ((1060, 1080, 130), "traveling argon shroud"),
        ((1525, -1100, 360), "line profilometers"),
        ((1600, 1060, 25), "leveling roller"),
        ((1690, -1060, 420), "slot doser"),
        ((1000, -830, -150), "1.6 m ring in printed walls"),
        ((2500, 900, 0), "bed modules on screw jacks (Z)"),
        ((250, -1090, 4), "fiducial targets every 250 mm"),
        ((4800, 1250, 200), "next module bolts on"),
    ],
    "rotary_bed": [
        ((1000, 0, 950), "fixed galvo heads (8)"),
        ((600, 600, 420), "doser and leveler station"),
        ((900, 520, 360), "profilometer"),
        ((-1000, -300, -150), "ring in the annular bed"),
        ((0, -1100, -360), "turntable turns and steps down"),
        ((0, 0, 1150), "central post"),
    ],
}
VIEWS = {
    "gantry_bay": {
        "overview": [(-3300, -5600, 4300), (1500, 0, -150), (0, 0, 1)],
        "heads": [(350, -2900, 1250), (1350, -300, 250), (0, 0, 1)],
    },
    "rotary_bed": {
        "overview": [(-3200, -4200, 3900), (0, 0, -100), (0, 0, 1)],
    },
}


def load(name):
    d = np.load(OUT / f"{name}.npz")
    meta = json.load(open(OUT / f"{name}_parts.json"))
    return [(m, d[f"v{m['i']}"], d[f"f{m['i']}"]) for m in meta]


def render(name, view, cam, skip_kinds=()):
    p = pv.Plotter(off_screen=True, window_size=SIZE)
    p.set_background("white")
    for m, v, f in load(name):
        if m["kind"] in skip_kinds or len(f) == 0:
            continue
        mesh = pv.PolyData(v.astype(float), np.c_[np.full(len(f), 3), f].ravel())
        p.add_mesh(mesh, color=m["color"], opacity=m["opacity"], smooth_shading=False,
                   specular=0.15 if m["kind"] in ("part", "head", "bridge") else 0.0)
    labels = LABELS.get(name, [])
    if labels and view == "overview":
        pts = np.array([q for q, _ in labels], float)
        p.add_point_labels(pts, [t for _, t in labels], font_size=15, point_size=8, point_color="#d62828",
                           text_color="#1b1b1b", shape_color="white", shape_opacity=0.75, always_visible=True)
    p.camera_position = cam
    p.enable_anti_aliasing("ssaa")
    path = OUT / f"render_{name}_{view}.png"
    p.screenshot(str(path))
    p.close()
    print("wrote", path)


def main():
    for name, views in VIEWS.items():
        for view, cam in views.items():
            skip = ("panel", "frame") if view != "overview" else ()
            render(name, view, cam, skip)


if __name__ == "__main__":
    main()
