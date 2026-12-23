#!/usr/bin/env python3
"""renders/hq_fit.png: how the HQ Camera (M12) sits in the front casing's bottom (front_bottom.step).

Left and middle: the base plate's camera opening seen along the port's axis from the operator's side, with the camera's
outline from Raspberry Pi's drawing (HQ Camera product brief, February 2025): before 22 December the opening was a
23 mm square, so the camera's 34.8 mm aluminum mount and its tripod tab (red) ran into the plate; now it is a 35.6 mm
hole and a slot for the tab. Right: the open box from behind with the camera on its four bosses (no Pi or screen).

    xvfb-run -a -s "-screen 0 1920x1080x24" python hq_fit.py
"""
from __future__ import annotations

import io
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pyvista as pv  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "viz3d"))
import housings as H  # noqa: E402
import scene as S  # noqa: E402

PANEL = (760, 760)
PLATE = "#3a3c41"
HOLE = "white"
CAM = "#1f7a3a"
HIT = "#d7301f"


def ngon(af, n=12):
    r = af / 2 / math.cos(math.pi / n)
    a = [math.radians(90 + 180 / n + 360 * k / n) for k in range(n)]
    return [(r * math.cos(t), r * math.sin(t)) for t in a]


def camera_outline(ax, z=4):
    d, _ = H.HQ_M12_MOUNT
    w, h = H.HQ_TAB
    ax.add_patch(Rectangle((-19, -19), 38, 38, fill=False, ec=CAM, lw=1.6, ls=(0, (5, 3)), zorder=z))
    ax.add_patch(Circle((0, 0), d / 2, fill=False, ec=CAM, lw=2.4, zorder=z))
    ax.add_patch(Rectangle((-w / 2, -19 - h), w, 19 + h - math.sqrt((d / 2) ** 2 - (w / 2) ** 2), fill=False, ec=CAM,
                           lw=2.4, zorder=z))
    ax.add_patch(Circle((0, 0), 15.95 / 2, fill=False, ec=CAM, lw=1.2, zorder=z))
    for x, y in H.HQ_HOLES:
        ax.add_patch(Circle((x, y), 1.375, fill=False, ec=CAM, lw=1.2, zorder=z))


def plate_view(ax, before: bool):
    ax.add_patch(FancyBboxPatch((-33, -36), 66, 66, boxstyle="round,pad=0,rounding_size=4", fc=PLATE, ec="none",
                                zorder=0))                   # a window onto the base plate round the camera
    d, _ = H.HQ_M12_MOUNT
    w, h = H.HQ_TAB
    if before:                                       # the camera's mount and tab where the plate is solid: red
        ax.add_patch(Circle((0, 0), d / 2, fc=HIT, ec="none", alpha=0.9, zorder=1))
        ax.add_patch(Rectangle((-w / 2, -19 - h), w, 19 + h - 10, fc=HIT, ec="none", alpha=0.9, zorder=1))
        ax.add_patch(FancyBboxPatch((-11.5, -11.5), 23, 23, boxstyle="round,pad=0,rounding_size=1", fc=HOLE,
                                    ec="none", zorder=2))
    else:
        ax.add_patch(Circle((0, 0), d / 2 + H.FIT, fc=HOLE, ec="none", zorder=2))
        ax.add_patch(Rectangle((-w / 2 - H.FIT, -19 - h - 0.3), w + 2 * H.FIT, 19 + h + 0.3 - 15, fc=HOLE, ec="none",
                               zorder=2))
    for x, y in H.HQ_HOLES:                          # the four bosses the board screws onto
        ax.add_patch(Circle((x, y), 3.0, fc="#6b6e76", ec="#202226", lw=1.0, zorder=3))
        ax.add_patch(Circle((x, y), 1.1, fc="#202226", ec="none", zorder=3))
    camera_outline(ax)
    ax.set_xlim(-62, 62)
    ax.set_ylim(-48, 34)
    ax.set_aspect("equal")
    ax.axis("off")


def two_d(before: bool) -> Image.Image:
    fig = plt.figure(figsize=(PANEL[0] / 100, PANEL[1] / 100), dpi=100)
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.80])
    plate_view(ax, before)
    kw = dict(fontsize=12.5, color="#1b1c20", zorder=6)
    line = dict(arrowstyle="-", color="#1b1c20", lw=1.0)
    if before:
        ax.annotate("23 mm\nsquare hole", (-9, 9), (-61, 22), arrowprops=line, **kw)
        ax.annotate("the camera's\nmount and tab\nrun into the\nplate (red)", (14, -10), (35, -6), arrowprops=line,
                    **kw)
    else:
        ax.annotate("35.6 mm hole,\n0.4 mm round\nthe mount", (13.5, 11), (35, 18), arrowprops=line, **kw)
        ax.annotate("slot for the\ntripod tab", (-7.4, -28), (-61, -36), arrowprops=line, **kw)
        ax.annotate("4 bosses,\nM2.5 screws", (-15, -15), (-61, -10), arrowprops=line, **kw)
    ax.text(35, -40, "green: HQ Camera\nM12, from\nRaspberry Pi's\ndrawing", fontsize=11.5, color=CAM, zorder=6)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor="white")
    plt.close(fig)
    return Image.open(buf).convert("RGB").resize(PANEL)


def tess(shape, tol=0.08) -> pv.PolyData:
    vs, fs = shape.tessellate(tol, 0.2)
    v = np.array([[p.x, p.y, p.z] for p in vs])
    f = np.hstack([[3, *t] for t in fs])
    return pv.PolyData(v, f).compute_normals(split_vertices=True, feature_angle=35)


def three_d() -> Image.Image:
    P = {p.name: p for p in H.front_unit("hq")}
    pl = pv.Plotter(off_screen=True, window_size=PANEL, lighting="light kit")
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    # cut the box at x = 0 so the mount is seen going through the plate into the spigot
    half = H.cq.Solid.makeBox(400, 400, 400, H.cq.Vector(0, -200, -200))
    box = P["front_box"].shape.cut(half)
    sleeve = P["front_sleeve"].shape.cut(half)
    pl.add_mesh(tess(box), color=(0.30, 0.31, 0.35), smooth_shading=True, specular=0.25)
    pl.add_mesh(tess(sleeve), color=H.TPU_COL, smooth_shading=True, specular=0.25)
    pl.add_mesh(tess(P["hq_camera_m12"].shape, 0.05), color=(0.13, 0.55, 0.27), smooth_shading=True, specular=0.3)
    pl.camera_position = [(250.0, -190.0, 95.0), (0.0, -8.0, 2.0), (0.0, 0.0, 1.0)]
    pl.camera.view_angle = 30.0
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    return img


def caption(img: Image.Image, title: str, line: str) -> Image.Image:
    out = Image.new("RGB", (img.width, img.height + 92), "white")
    out.paste(img, (0, 92))
    d = ImageDraw.Draw(out)
    d.text((22, 14), title, font=S.font(25, bold=True), fill=(20, 20, 24))
    d.text((22, 52), line, font=S.font(19), fill=(55, 56, 62))
    return out


def main():
    tiles = [
        caption(two_d(True), "Until today: no room for its mount",
                "Base plate seen from the screen side; the old opening"),
        caption(two_d(False), "Now: a hole and a slot that fit it",
                "front_bottom.step, 22 Dec, same view"),
        caption(three_d(), "Seated, box cut in half",
                "The mount drops through the plate into the spigot"),
    ]
    W = sum(t.width for t in tiles)
    sheet = Image.new("RGB", (W, tiles[0].height), "white")
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0))
        x += t.width
    out = HERE / "renders" / "hq_fit.png"
    sheet.save(out, optimize=True)
    print("wrote", out, sheet.size)


if __name__ == "__main__":
    main()
