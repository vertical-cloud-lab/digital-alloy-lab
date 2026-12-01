"""Still renders: full-vehicle half section and exploded view coloured by metal-AM verdict, and close-ups.

    xvfb-run -a -s "-screen 0 2400x1200x24" python viz/render.py
    writes img/rocket_am_cutaway.png, img/rocket_exploded.png, img/aft_section_am.png, img/engine_cutaway.png
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import P, am_color, legend_entries, load, mat_color, plotter, side_camera  # noqa: E402

CALLOUTS = {
    "chamber": "regen chamber (GRCop-42)",
    "injector": "injector (IN718)",
    "thrust_structure": "thrust structure (AlSi10Mg)",
    "press_manifold": "pressurant manifold (316L)",
    "lox_aft_bulkhead": "LOX bulkhead + baffle",
    "fuel_fwd_bulkhead": "fuel bulkhead",
    "mov": "main valves",
    "copv_cradles": "COPV cradles",
    "fin_brackets": "fin brackets",
    "nose_tip": "Ti nose tip",
}


def main():
    meta = load()
    zmax = max(m["bbox_mm"][5] for m in meta)

    # 1. full vehicle, half section, AM colours
    pl = plotter((2400, 760))
    for m in meta:
        conv = m["verdict"] == "no"
        pl.add_mesh(m["half"], color=am_color(m), opacity=0.35 if conv and m["subsystem"] in (
            "airframe", "fuel tank", "LOX tank", "recovery", "avionics", "nose") else 1.0,
            smooth_shading=False, specular=0.2)
    pts, labs = [], []
    for m in meta:
        if m["key"] in CALLOUTS:
            c = np.array(m["mesh"].center)
            pts.append([c[0] - 160, 0, c[2]])
            labs.append(CALLOUTS[m["key"]])
    pl.add_point_labels(np.array(pts), labs, font_size=15, text_color="black", shape_opacity=0.75,
                        point_size=1, always_visible=True, show_points=False)
    pl.add_legend(legend_entries(), bcolor="white", border=False, size=(0.2, 0.17), loc="lower right", face="r")
    side_camera(pl, -50, zmax + 50, dist_scale=0.52, elev=8)
    pl.screenshot(str(P.IMG / "rocket_am_cutaway.png"))
    pl.close()

    # 2. exploded along the axis, by assembly step
    pl = plotter((2400, 700))
    for m in meta:
        u = np.array(m["insert"], float)
        off = -u * m["explode"] * 1.2 if m["explode"] > 0 else np.zeros(3)
        off = off + np.array([0, 0, (m["step"] - 5) * 140.0])
        mesh = m["mesh"].translate(off, inplace=False)
        pl.add_mesh(mesh, color=am_color(m), smooth_shading=False, specular=0.2,
                    opacity=1.0 if m["verdict"] != "no" else 0.55)
    pl.add_legend(legend_entries(), bcolor="white", border=False, size=(0.2, 0.17), loc="lower right", face="r")
    side_camera(pl, -800, zmax + 900, dist_scale=0.5, elev=22, azim=0)
    pl.screenshot(str(P.IMG / "rocket_exploded.png"))
    pl.close()

    # 3. aft section (engine bay, engine, fin can) half section, AM colours, oblique
    keep = {"engine", "structure", "feed system", "fasteners", "airframe", "fuel tank"}
    z_hi = next(m for m in meta if m["key"] == "fuel_aft_bulkhead")["bbox_mm"][5] + 40
    pl = plotter((1600, 1100))
    for m in meta:
        if m["subsystem"] not in keep or m["bbox_mm"][2] > z_hi:
            continue
        mesh = m["half"].clip(normal=(0, 0, 1), origin=(0, 0, z_hi), invert=True)
        if not mesh.n_points:
            continue
        pl.add_mesh(mesh, color=am_color(m), smooth_shading=False, specular=0.3,
                    opacity=0.3 if m["subsystem"] == "airframe" else 1.0)
    pl.add_legend(legend_entries(), bcolor="white", border=False, size=(0.3, 0.13), loc="upper left", face="r")
    pl.camera.position = (900, -1300, 900)
    pl.camera.focal_point = (0, 0, 420)
    pl.camera.up = (0, 0, 1)
    pl.camera.zoom(1.25)
    pl.screenshot(str(P.IMG / "aft_section_am.png"))
    pl.close()

    # 4. engine module close-up, material colours, quarter section to show channels and manifolds
    pl = plotter((1500, 1200))
    for m in meta:
        if m["key"] not in ("chamber", "injector", "igniter", "engine_bolts", "thrust_structure", "lox_feed",
                            "fuel_feed"):
            continue
        mesh = m["mesh"].clip_box([0, 250, -250, 0, -50, 900], invert=True)    # remove the +x/-y quadrant
        pl.add_mesh(mesh, color=mat_color(m), smooth_shading=False, specular=0.4, specular_power=20)
    pl.camera.position = (650, -800, 520)
    pl.camera.focal_point = (0, 0, 230)
    pl.camera.up = (0, 0, 1)
    pl.camera.zoom(1.35)
    pl.add_text("Engine module, quarter section: 48 printed coolant channels, inlet manifold and elbow (GRCop-42),\n"
                "injector with LOX dome and fuel ring (IN718), torch igniter, AlSi10Mg thrust structure",
                position="upper_left", font_size=11, color="black")
    pl.screenshot(str(P.IMG / "engine_cutaway.png"))
    pl.close()
    print("renders written")


if __name__ == "__main__":
    main()
