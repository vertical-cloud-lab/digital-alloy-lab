#!/usr/bin/env python3
"""What the front and top cameras see from where the housings hold them, rendered on the machine model (viz3d/):
the HQ Camera with its 16 mm lens next to a Camera Module 3 (standard lens), from the same spot and aim.

    xvfb-run -a -s "-screen 0 1920x1080x24" python camera_views.py      # -> renders/camera_views.png
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "viz3d"))
os.environ.setdefault("VIZ3D_FPS", "15")
import housings as H          # noqa: E402
import model as MD            # noqa: E402
import scene as S             # noqa: E402

# (horizontal, vertical) field of view in degrees, and the image size
HQ16 = (22.2, 16.75, (960, 720))        # IMX477, 6.29 x 4.71 mm, behind a 16 mm lens
CM3 = (66.0, 41.0, (1280, 720))         # Camera Module 3, standard lens (Raspberry Pi's figures)


def tess(shape, tol=0.3) -> pv.PolyData:
    vs, fs = shape.tessellate(tol, 0.25)
    v = np.array([[p.x, p.y, p.z] for p in vs])
    return pv.PolyData(v, np.hstack([[3, *t] for t in fs])).compute_normals(split_vertices=True, feature_angle=35)


def hood_see_through():
    """The model's lid (viz3d/model.py, hood_parts) with its window cut right through the wall, glass left out: the
    model only recesses it, since it is drawn to be seen from outside."""
    import math
    import cadquery as cq
    outer = MD.hexframe(MD.HOOD_R0, MD.HOOD_R1, MD.HOOD_Z0, MD.HOOD_H1, MD.HOOD_H2)
    inner = MD.hexframe(MD.HOOD_R0 - 5, MD.HOOD_R1 - 5, MD.HOOD_Z0 - 1, MD.HOOD_H1 + 1, MD.HOOD_H2 - 6)
    a0, a1 = MD.HOOD_R0 * math.cos(math.pi / 6), MD.HOOD_R1 * math.cos(math.pi / 6)
    zc = MD.HOOD_Z0 + MD.HOOD_H1 + MD.HOOD_H2 / 2
    tilt = math.atan2(a0 - a1, MD.HOOD_H2)
    n = np.array([0, -math.cos(tilt), math.sin(tilt)])
    c = np.array([0, -(a0 + a1) / 2, zc])
    plane = cq.Plane(origin=tuple(c - n * 30.0), xDir=(1, 0, 0), normal=tuple(n))
    return outer.cut(inner).cut(cq.Workplane(plane).rect(MD.LID_WIN_W, MD.LID_WIN_H).extrude(60).val())


def view(lens, look, up, fov, mark=True) -> Image.Image:
    hfov, vfov, size = fov
    sc = S.Scene("cv", "", size=size, gif=False, mp4=False)
    S.load_machine(sc, hide=("viewport_flange", "viewport_glass", "door_glass", "hood_window", "hood"))
    sc.add("hood_open", tess(hood_see_through()), MD.STEEL, "hood")
    if mark:
        imp = np.asarray(MD.IMPACT, float)
        sc.add("stream", pv.Line((0, 0, MD.NOZZLE_EXIT_Z), imp).tube(radius=1.4, n_sides=12), (1.0, 0.45, 0.05),
               "marks")
        sc.add("landing", pv.Sphere(radius=4.0, center=imp), (0.9, 0.05, 0.05), "marks")
    sc.cam = [tuple(lens), tuple(np.asarray(lens) + np.asarray(look) * 100.0), tuple(up)]
    sc.view_angle = vfov
    img = Image.fromarray(sc.render_base())
    sc.pl.close()
    return img


def tile(img: Image.Image, title: str, note: str, w=640) -> Image.Image:
    img = img.resize((w, round(img.height * w / img.width)))
    out = Image.new("RGB", (w, img.height + 74), "white")
    out.paste(img, (0, 74))
    d = ImageDraw.Draw(out)
    d.text((8, 6), title, font=S.font(22, bold=True), fill=(20, 20, 24))
    d.text((8, 38), note, font=S.font(18), fill=(60, 60, 66))
    return out


def main():
    pl = H.placements(MD)["front"]
    n_in = -pl[:3, 2]                                   # into the chamber, along the port's axis
    up_f = pl[:3, 1]                                    # the ring's 12 o'clock
    lens_hq = (pl @ np.array([0, 0, H.F_ZCAM_HQ - H.HQ_M12_LENS, 1.0]))[:3]
    lens_c3 = (pl @ np.array([0, 0, H.F_ZCAM - H.CM3_LENS, 1.0]))[:3]
    g = H.top_geometry(MD)
    cm3_px = 57.1 * 4.74 / g["melt_dist"] / 1.4e-3      # crucible bore across, in full-resolution pixels
    hq_px = 57.1 * 16.0 / g["melt_dist"] / 1.55e-3
    tiles = [
        tile(view(lens_hq, n_in, up_f, HQ16), "Front: HQ Camera + 16 mm, square to the glass",
             "22 x 17 deg; red dot: where the stream lands (8 Oct set-up)"),
        tile(view(lens_c3, n_in, up_f, CM3), "Front: Camera Module 3, same spot",
             "66 x 41 deg: plate, nozzle and sonotrodes"),
        tile(view(g["lens"], g["look"], g["ey"], HQ16, mark=False), "Top: HQ Camera + 16 mm (October design)",
             f"crucible bore about {hq_px:.0f} px across at full resolution"),
        tile(view(g["lens"], g["look"], g["ey"], CM3, mark=False), "Top: Camera Module 3 (this design)",
             f"crucible bore about {cm3_px:.0f} px across at full resolution"),
    ]
    w = tiles[0].width
    rows = [max(tiles[0].height, tiles[1].height), max(tiles[2].height, tiles[3].height)]
    fig = Image.new("RGB", (2 * w + 30, sum(rows) + 30), "white")
    for k, t in enumerate(tiles):
        fig.paste(t, ((k % 2) * (w + 10) + 10, (k // 2) * (rows[0] + 10) + 10))
    out = HERE / "renders" / "camera_views.png"
    fig.save(out, optimize=True)
    print(out, round(cm3_px), round(hq_px))


if __name__ == "__main__":
    main()
