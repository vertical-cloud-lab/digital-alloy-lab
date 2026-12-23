#!/usr/bin/env python3
"""The top unit's screen box: how the Active Cooler's air goes through it (#147). Writes renders/top_screen_airflow.png.

Left: the box cut level with the middle of the fan's intake, seen from above, with its back at the top and the
operator at the bottom. Right: the whole box from behind, on the operator's left. Blue is the room's air, coming in
through the grille in the back and down the funnel to the fan. Red is the warm air, blown through the fins and out of
the louvers in the left wall, back and to the operator's left. The box is drawn light here (it prints orange) so the
arrows show.

    xvfb-run -a -s "-screen 0 1920x1080x24" python airflow.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "viz3d"))
import cable                  # noqa: E402
import housings as H          # noqa: E402
import scene as S             # noqa: E402  (its fonts)

BLUE, RED = (0.10, 0.35, 0.90), (0.86, 0.08, 0.10)
BOX = (0.93, 0.80, 0.62)


def tess(shape, tol=0.08) -> pv.PolyData:
    vs, fs = shape.tessellate(tol, 0.2)
    v = np.array([[p.x, p.y, p.z] for p in vs])
    f = np.hstack([[3, *t] for t in fs])
    return pv.PolyData(v, f).compute_normals(split_vertices=True, feature_angle=35)


def parts() -> list[tuple[str, object, tuple]]:
    """The screen box's parts in the box frame (housings.t5_box: x to the operator's right, y up, z toward the
    operator, the rim at z = 0)."""
    shell, bez_pts, _ = H.t5_box()
    bezel, _ = H.display_bezel(H.TD2_5, H.D_BORDER, 2.5, bez_pts, "top")
    sink, fan = H.active_cooler()
    m = H.t5_pi_matrix()
    pts = cable.in_box("top")
    cab = H._seg(pts[0], pts[1], 3.0)
    for a, b in zip(pts[1:-1], pts[2:]):
        cab = cab.union(H._seg(a, b, 3.0))
    return [("box", shell.val(), BOX), ("bezel", bezel.val(), BOX),
            ("display", H.moved(H.td2_5().val(), H.t5_display_matrix()), H.BLACK),
            ("pi", H.moved(H.pi5_rpi().val(), m), H.PCB),
            ("heatsink", H.moved(sink.val(), m), H.COOLER_COL), ("fan", H.moved(fan.val(), m), (0.18, 0.18, 0.20)),
            ("cable", cab.val(), cable.CABLE_COL)]


def arrow(pts, r=1.5, head=7.0) -> pv.PolyData:
    """A tube along pts with a cone at its end."""
    pts = [np.asarray(p, float) for p in pts]
    d = pts[-1] - pts[-2]
    d /= np.linalg.norm(d)
    body = pv.lines_from_points(np.array(pts[:-1] + [pts[-1] - head * d])).tube(radius=r, n_sides=20)
    cone = pv.Cone(center=pts[-1] - head / 2 * d, direction=d, height=head, radius=2.6 * r, resolution=28)
    return body.merge(cone.triangulate())


def plotter(size) -> pv.Plotter:
    pl = pv.Plotter(off_screen=True, window_size=size, lighting="light kit")
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    return pl


def project(pl: pv.Plotter, xyz) -> tuple[float, float]:
    ren = pl.renderer
    ren.SetWorldPoint(float(xyz[0]), float(xyz[1]), float(xyz[2]), 1.0)
    ren.WorldToDisplay()
    x, y, _ = ren.GetDisplayPoint()
    return x, pl.window_size[1] - y


def label(d: ImageDraw.ImageDraw, xy, text, color=(25, 25, 30), anchor="lm", size=21, box=True):
    f = S.font(size, bold=True)
    color = tuple(int(round(255 * c)) if isinstance(c, float) else c for c in color)
    bb = d.textbbox(xy, text, font=f, anchor=anchor)
    if box:
        d.rounded_rectangle((bb[0] - 5, bb[1] - 4, bb[2] + 5, bb[3] + 4), 5, fill=(255, 255, 255, 225))
    d.text(xy, text, font=f, fill=color, anchor=anchor)


PLAN = (1200, 660)
SIDE = (820, 660)


def plan(P) -> Image.Image:
    """A 5 mm slab of the box, its top level with the fan's intake axis, seen from above: the back at the top. (The
    slab stays inside the louvers' middle span, so they show as gaps through the left wall.)"""
    V = H.t5_vents()
    ix, iy = V["axis"]
    keep = H.box(-300, 300, iy - 5.0, iy, -300, 300).val()
    pl = plotter(PLAN)
    for name, s, col in P:
        c = s.intersect(keep)
        if c is None or c.Volume() < 1e-3:
            continue
        pl.add_mesh(tess(c), color=col, smooth_shading=True, specular=0.15)
    y = iy + 2.0
    zw = V["wall_z"]
    zb = -H.T5_DEPTH
    ow = H.TD2_5["w"] + 2 * H.FIT + 2 * H.D_BORDER
    L = H.t5_layout()
    (fx0, _, fz0), (fx1, _, fz1) = L["fan"]
    (kx0, _, _), (kx1, _, _) = L["fins"]
    zf = (fz0 + fz1) / 2
    arrows = {
        BLUE: [[(ix, y, zb - 40), (ix, y, zb - 5)], [(ix, y, zw + 0.5), (ix, y, V["mouth_z"] + 1.0)]],
        RED: [[(fx0 + 4, y, zf), (kx0 - 3, y, zf)], [(kx0 - 6, y, zf - 1), (-ow / 2 + 6, y, zf - 5)],
              [(-ow / 2 - 3, y, zf - 9), (-ow / 2 - 36, y, zf - 42)]],
    }
    for col, lst in arrows.items():
        for a in lst:
            pl.add_mesh(arrow(a), color=col, smooth_shading=True)
    pl.enable_parallel_projection()
    c = np.array([-20.0, iy, -27.0])
    pl.camera_position = [tuple(c + np.array([0, 800.0, 0])), tuple(c), (0, 0, -1)]
    pl.camera.parallel_scale = 57.0
    img = Image.fromarray(pl.screenshot(return_img=True)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    P2 = lambda p: project(pl, p)      # noqa: E731
    label(d, P2((ix + 5, y, zb - 34)), "room air in, through the grille", BLUE)
    label(d, P2((ix + 19, y, (zw + V["mouth_z"]) / 2 - 1)), "funnel to the fan's intake", BLUE)
    label(d, P2((fx1 - 6, y, zf + 1)), "fan", (30, 30, 34), anchor="mm")
    label(d, P2(((kx0 + kx1) / 2, y, zf - 10)), "fins", (30, 30, 34), anchor="mm")
    label(d, P2((-ow / 2 - 4, y, zf + 9)), "louvers in", (30, 30, 34), anchor="rm")
    label(d, P2((-ow / 2 - 4, y, zf + 16)), "the left wall", (30, 30, 34), anchor="rm")
    label(d, P2((-ow / 2 - 31, y, zf - 56)), "warm air out,", RED)
    label(d, P2((-ow / 2 - 31, y, zf - 49)), "back and to the left", RED)
    label(d, P2((-20, y, 9.5)), "Touch Display 2", (30, 30, 34), anchor="mm", size=18)
    label(d, P2((-58, y, -1)), "Pi 5", (30, 30, 34), anchor="mm", size=18)
    label(d, P2((28, y, zb - 12)), "back of the box", (90, 90, 96), size=18)
    label(d, P2((-20, y, 26)), "the operator's side (the furnace lid is further out, and to the left when open)",
          (90, 90, 96), anchor="mm", size=18)
    pl.close()
    return img


def outside(P) -> Image.Image:
    """The whole box from behind, on the operator's left."""
    V = H.t5_vents()
    ix, iy = V["axis"]
    zb = -H.T5_DEPTH
    ow = H.TD2_5["w"] + 2 * H.FIT + 2 * H.D_BORDER
    pl = plotter(SIDE)
    for name, s, col in P:
        pl.add_mesh(tess(s, 0.12), color=col, smooth_shading=True, specular=0.15)
    pl.add_mesh(arrow([(ix, iy, zb - 80), (ix, iy, zb - 4)], 2.0, 10.0), color=BLUE, smooth_shading=True)
    zl = sum(V["louver_z"]) / 2
    for yy in (-26.0, 0.0, 26.0):
        pl.add_mesh(arrow([(-ow / 2 - 3, yy, zl - 3), (-ow / 2 - 58, yy, zl - 58)], 2.0, 10.0), color=RED,
                    smooth_shading=True)
    c = np.array([-45.0, 0.0, -38.0])
    pl.camera_position = [tuple(c + np.array([-470.0, 300.0, -300.0])), tuple(c), (0, 1, 0)]
    pl.camera.view_angle = 25.0
    img = Image.fromarray(pl.screenshot(return_img=True)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    P2 = lambda p: project(pl, p)      # noqa: E731
    label(d, P2((ix, iy - 14, zb - 82)), "room air in", BLUE, anchor="mm")
    label(d, P2((-ow / 2 - 62, -40, zl - 62)), "warm air out", RED, anchor="mm")
    (ux0, uy0, _), (ux1, uy1, _) = H.t5_layout()["usbc"]
    label(d, P2(((ux0 + ux1) / 2 + 14, uy1 + 13, zb - 1)), "USB-C plug", (30, 30, 34), size=18)
    label(d, P2((14.0, H.TD2_5["h"] / 2 + 14, -12.0)), "camera cable's slot", (30, 30, 34), size=18)
    pl.close()
    return img


def main():
    P = parts()
    a, b = plan(P), outside(P)
    W, Hh = PLAN[0] + SIDE[0] + 30, PLAN[1] + 110
    img = Image.new("RGBA", (W, Hh), (255, 255, 255, 255))
    img.paste(a, (10, 60))
    img.paste(b, (PLAN[0] + 20, 60))
    d = ImageDraw.Draw(img)
    d.text((24, 16), "Cut level with the fan's intake, seen from above", font=S.font(28, bold=True),
           fill=(20, 20, 24))
    d.text((PLAN[0] + 34, 16), "From behind, on the operator's left", font=S.font(28, bold=True), fill=(20, 20, 24))
    d.text((24, Hh - 40), "Raspberry Pi Active Cooler in the top unit's screen box: the fan breathes the room's air "
           "through its own funnel, and the box's inside is the warm side. The box prints orange; it is drawn light "
           "here.", font=S.font(19), fill=(60, 60, 66))
    out = HERE / "renders" / "top_screen_airflow.png"
    img.convert("RGB").save(out, optimize=True)
    print(out)


if __name__ == "__main__":
    main()
