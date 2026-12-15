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

LABELS = {  # (model, view) -> [(anchor point in mm, text)]
    ("gantry_bay", "overview"): [
        ((1060, -875, 860), "8 galvo heads on their own carriages"),
        ((1350, 1375, 1100), "steel box bridge, 0.6 m above the carriages"),
        ((1060, -1080, 130), "traveling argon shroud"),
        ((1000, -830, -150), "1.6 m ring in printed walls"),
        ((2500, -900, 0), "bed modules lowered on screw jacks (Z)"),
        ((250, -1090, 4), "fiducial targets every 250 mm"),
        ((4700, 1250, 200), "next module bolts on"),
        ((1060, 375, 270), "one head's 400 mm field"),
    ],
    ("gantry_bay", "tools"): [
        ((1690, -1000, 430), "slot doser, fluted feed roller"),
        ((1600, -1000, 25), "leveling roller"),
        ((1525, -900, 200), "line profilometer"),
        ((1060, -875, 700), "galvo head"),
        ((900, -1000, 100), "traveling shroud"),
        ((1350, -1000, 800), "bridge (columns hidden)"),
    ],
    ("rotary_bed", "overview"): [
        ((-1000, 0, 700), "fixed galvo heads (8)"),
        ((-636, -636, 420), "doser and leveler"),
        ((-465, -997, 300), "profilometer"),
        ((-916, -333, 0), "ring in the annular bed"),
        ((900, -700, 0), "turntable turns and steps down"),
        ((700, 0, 130), "gas shroud under each arm"),
        ((0, 0, 1150), "central post"),
    ],
}
VIEWS = {
    "gantry_bay": {
        "overview": [(-3300, -5600, 4300), (1500, 0, -150), (0, 0, 1)],
        "heads": [(350, -2900, 1250), (1350, -300, 250), (0, 0, 1)],
        "tools": [(1450, -2700, 750), (1400, 0, 250), (0, 0, 1)],
    },
    "rotary_bed": {
        "overview": [(-3600, -4400, 3300), (0, 0, -100), (0, 0, 1)],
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
    labels = LABELS.get((name, view), [])
    if labels:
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
            if view == "tools":  # a cutaway: columns, carriages and rails hidden so the row of tools shows in profile
                skip += ("column", "carriage", "rail_beam", "rail", "scale")
            render(name, view, cam, skip)


if __name__ == "__main__":
    main()
