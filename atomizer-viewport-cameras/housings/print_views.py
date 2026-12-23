#!/usr/bin/env python3
"""renders/print_files.png: what is in each STEP file of the front and door casings.

One row per casing. Left: <unit>_unit.step, the printed casing alone, its top lifted off. Middle and right: the print
files in exports/print/, the bottom (box) and the top (bezel), laid on a 180 mm bed the way they print. The TPU sleeve
is teal: a body of its own in front_bottom.step.

    xvfb-run -a -s "-screen 0 1920x1080x24" python print_views.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "viz3d"))
import housings as H      # noqa: E402
import scene as S         # noqa: E402

PANEL = (900, 640)
BED = 180.0               # an A1 mini's bed; the H2D's is 325 x 320
LIFT = 45.0               # how far the top is lifted off the bottom in the unit view


def tess(shape, tol=0.08) -> pv.PolyData:
    vs, fs = shape.tessellate(tol, 0.2)
    v = np.array([[p.x, p.y, p.z] for p in vs])
    f = np.hstack([[3, *t] for t in fs])
    return pv.PolyData(v, f).compute_normals(split_vertices=True, feature_angle=35)


def panel(meshes, cam, bed=True) -> Image.Image:
    pl = pv.Plotter(off_screen=True, window_size=PANEL, lighting="light kit")
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    for m, color in meshes:
        pl.add_mesh(m, color=color, smooth_shading=True, specular=0.25)
    if bed:
        pl.add_mesh(pv.Box((-BED / 2, BED / 2, -BED / 2, BED / 2, -2.0, 0.0)), color=(0.86, 0.87, 0.89))
        grid = pv.Plane(center=(0, 0, 0.05), direction=(0, 0, 1), i_size=BED, j_size=BED, i_resolution=18,
                        j_resolution=18)
        pl.add_mesh(grid, style="wireframe", color=(0.70, 0.71, 0.74), line_width=1)
    pl.camera_position = cam
    pl.camera.view_angle = 30.0
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    return img


def caption(img: Image.Image, title: str, lines: list[str]) -> Image.Image:
    d = ImageDraw.Draw(img)
    d.text((22, 16), title, font=S.font(27, bold=True), fill=(20, 20, 24))
    for k, t in enumerate(lines):
        d.text((22, 56 + 30 * k), t, font=S.font(21), fill=(55, 56, 62))
    return img


def unit_view(pieces) -> list:
    out = []
    for p in pieces:
        if p.kind != "print":
            continue
        s = p.shape if p.step != "bezel" else p.shape.translate(H.cq.Vector(0, 0, LIFT))
        out.append((tess(s), p.color))
    return out


def iso(center, dist, elev=0.55, az=(-0.75, -1.0)):
    c = np.asarray(center, float)
    d = np.array([az[0], az[1], elev])
    d = d / np.linalg.norm(d)
    return [tuple(c + d * dist), tuple(c), (0, 0, 1)]


def main():
    P = H.front_unit_dual() + H.door_unit()
    rows = []
    for u, label in (("front", "Front casing"), ("door", "Door casing")):
        mine = [p for p in P if p.unit == u]
        bb = H.cq.Compound.makeCompound([p.shape for p in mine if p.kind == "print"]).BoundingBox()
        mid = ((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax + LIFT) / 2)
        # the unit file looks at the casing from the ring's side and below, so the spigot or skirt shows
        view = panel(unit_view(mine), iso(mid, 520, elev=-0.35, az=(-0.8, -1.0)), bed=False)
        names = " + ".join(p.name for p in mine if p.kind == "print")
        cols = [caption(view, f"{u}_unit.step", [f"{label}, assembled: {names}",
                                                 f"top lifted {LIFT:.0f} mm; no Pi, cameras, screen or magnets"])]
        stems = [(f"{u}_bottom", "bottom: the box"), (f"{u}_top", "top: the bezel")]
        if u == "front":
            stems.append(("front_hq_cradle", "inside: the HQ's tilting cradle"))
        for stem, part in stems:
            bodies = H.print_file_bodies(P, stem)
            meshes = [(tess(s), p.color) for p, s in bodies]
            bbp = H.cq.Compound.makeCompound([s for _, s in bodies]).BoundingBox()
            if stem.endswith("_bottom"):      # low, so the spigot (or skirt) it stands on shows under the plate
                img = panel(meshes, iso((0, 0, 22.0), 440, elev=0.16))
            elif stem == "front_hq_cradle":
                img = panel(meshes, iso((0, 0, bbp.zmax * 0.4), 260, elev=0.55, az=(0.75, -1.0)))
            else:
                img = panel(meshes, iso((0, 0, bbp.zmax * 0.35), 430, elev=0.62))
            body_txt = ", ".join(f"{p.name}_{H.MATERIAL_TAG[p.material]}" for p, _ in bodies)
            how = {"front_bottom": "stands on its spigot; supports under the plate",
                   "front_top": "face down; no supports",
                   "door_bottom": "stands on its skirt; supports under the back",
                   "door_top": "face down; no supports",
                   "front_hq_cradle": "as drawn, on its ring, tube and lever; no supports"}[stem]
            lines = [f"{label}, {part}: {len(bodies)} bod{'y' if len(bodies) == 1 else 'ies'} ({body_txt})",
                     f"{bbp.xlen:.0f} x {bbp.ylen:.0f} x {bbp.zlen:.0f} mm, {how}"]
            cols.append(caption(img, f"print/{stem}.step", lines))
        rows.append(cols)
    W, Hh = PANEL
    sheet = Image.new("RGB", (4 * W, 2 * Hh + 70), "white")
    d = ImageDraw.Draw(sheet)
    d.text((22, 18), "Front and door casings: the unit files hold only the printed parts; print from the bottom and top "
                     "files (teal = TPU, its own body)", font=S.font(30, bold=True), fill=(20, 20, 24))
    for r, cols in enumerate(rows):
        for c, img in enumerate(cols):
            sheet.paste(img, (c * W, 70 + r * Hh))
    for c in (1, 2, 3):
        d.line([(c * W, 80), (c * W, 70 + (2 if c < 3 else 1) * Hh - 10)], fill=(215, 216, 220), width=2)
    d.line([(10, 70 + Hh), (4 * W - 10, 70 + Hh)], fill=(215, 216, 220), width=2)
    out = HERE / "renders" / "print_files.png"
    sheet.save(out, optimize=True)
    print(out)


if __name__ == "__main__":
    main()
