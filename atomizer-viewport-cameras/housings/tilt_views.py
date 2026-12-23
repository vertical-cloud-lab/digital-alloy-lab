#!/usr/bin/env python3
"""renders/front_tilt.png: how the front unit's HQ Camera tilts. Left, the casing cut through the HQ's axis with the
HQ and its cradle at both ends of the range (see-through) and as drawn; middle, a slice through the half-circle holder
with the cradle's round tube resting in it; right, the casing's 9 o'clock wall from outside, with the pivot screw, the
arc slot and its ticks, and the lock thumbscrew where it sits as drawn.

    xvfb-run -a -s "-screen 0 1920x1080x24" python tilt_views.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "viz3d"))
import housings as H          # noqa: E402
import scene as S             # noqa: E402

PANEL = (900, 760)


def tess(shape, tol=0.08) -> pv.PolyData:
    vs, fs = shape.tessellate(tol, 0.2)
    v = np.array([[p.x, p.y, p.z] for p in vs])
    return pv.PolyData(v, np.hstack([[3, *t] for t in fs])).compute_normals(split_vertices=True, feature_angle=35)


def plotter():
    pl = pv.Plotter(off_screen=True, window_size=PANEL, lighting="light kit")
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    pl.enable_depth_peeling(number_of_peels=8, occlusion_ratio=0.0)
    return pl


def section(pieces) -> Image.Image:
    x0 = H.F2_HQ_X
    half = cq.Solid.makeBox(1000, 1000, 1000, cq.Vector(x0, -500, -500))
    pl = plotter()
    fixed = [p for p in pieces if p.step != "tilt"
             and p.name not in ("display_5in_hdmi", "front_bezel", "led_ring_switch")]
    for p in fixed:
        c = p.shape.intersect(half)
        if c.Volume() > 1e-3:
            pl.add_mesh(tess(c), color=p.color, smooth_shading=True, specular=0.2)
    lo, hi = H.F2_TILT_RANGE
    for a, op in ((lo, 0.28), (hi, 0.28), (H.F2_TILT, 1.0)):
        for s in (H.f2_cradle().val(), H.f2_hq_camera()):
            c = H.f2_tilt(s, a).intersect(half)
            col = (0.30, 0.31, 0.36) if s.Volume() < 9000 and op == 1.0 else ((0.10, 0.45, 0.22) if op == 1.0
                                                                                   else (0.35, 0.55, 0.85))
            pl.add_mesh(tess(c), color=col, opacity=op, smooth_shading=True, specular=0.2)
        lens, d = H.f2_hq_lens(a)
        p0 = lens + np.array([0.5, 0, 0])
        pl.add_mesh(pv.Line(p0, p0 + d * 34.0).tube(radius=0.45), color=(0.85, 0.12, 0.08) if op == 1.0
                    else (0.35, 0.55, 0.85))
    zc = 8.0
    pl.camera_position = [(x0 - 1000, 0, zc), (x0, 0, zc), (0, 1, 0)]
    pl.camera.view_angle = 6.4
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    return img


def holder(pieces) -> Image.Image:
    """A 2 mm slice through the middle of the half-circle holder, seen the same way as the cut on the left (12 o'clock
    up, the ring on the left): the cradle's round tube resting in the holder on the plate. The tube turns on its own
    axis, so the slice looks the same at every tilt."""
    xh = H.F2_HOLDER[0] + H.F2_HOLDER[1] / 2
    slab = cq.Solid.makeBox(2.0, 400, 400, cq.Vector(xh - 1.0, -200, -200))
    size = (640, PANEL[1])
    pl = pv.Plotter(off_screen=True, window_size=size, lighting="light kit")
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    for p in pieces:
        if p.name in ("front_box", "led_ring"):
            c = p.shape.intersect(slab)
            if c.Volume() > 1e-3:
                pl.add_mesh(tess(c), color=p.color, smooth_shading=True, specular=0.2)
    tube = H.f2_tilt(H.f2_cradle().val(), H.F2_TILT).intersect(slab)
    pl.add_mesh(tess(tube), color=(0.62, 0.63, 0.68), smooth_shading=True, specular=0.2)
    zc = 12.0
    pl.camera_position = [(xh - 1000, 0, zc), (xh, 0, zc), (0, 1, 0)]
    pl.camera.view_angle = 2.75
    img = Image.fromarray(pl.screenshot(return_img=True))
    ren = pl.renderer
    zp, r = H.F2_PIV_Z, H.F2_TUBE_R
    xf = xh - 1.2
    marks = [(f"tube, {2 * r:.0f} mm, on the tilt axis", (xf, 0.45 * r, zp + 0.8 * r), (0.52, 0.07)),
             ("half-circle holder,\npart of the box", (xf, -r - 1.8, zp - 2.0), (0.50, 0.80)),
             (f"{H.F2_HOLDER[2]:.2f} mm clear", (xf, -0.4 * r, zp - r - 0.2), (0.62, 0.64)),
             ("plate", (xf, -17.0, 2.0), (0.30, 0.93)),
             ("LED ring", (xf, 16.0, -4.0), (0.05, 0.10))]
    pts = []
    for txt, p, t in marks:
        ren.SetWorldPoint(*p, 1.0)
        ren.WorldToDisplay()
        dx, dy, _ = ren.GetDisplayPoint()
        pts.append((txt, (dx, size[1] - dy), (t[0] * size[0], t[1] * size[1])))
    pl.close()
    d = ImageDraw.Draw(img)
    f = S.font(19)
    for txt, (px, py), (tx, ty) in pts:
        lines = txt.split("\n")
        w = max(d.textlength(t, font=f) for t in lines)
        h = 23 * len(lines)
        d.rectangle((tx - 4, ty - 3, tx + w + 4, ty + h), fill=(255, 255, 255), outline=(120, 120, 126))
        ex = tx + w / 2
        ey = ty + h if py > ty + h else ty - 3
        d.line([(ex, ey), (px, py)], fill=(200, 60, 40), width=2)
        d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(200, 60, 40))
        for k, t in enumerate(lines):
            d.text((tx, ty + 23 * k), t, font=f, fill=(20, 20, 24))
    return img


def wall() -> Image.Image:
    xw = H.f2_wall_x()
    pl = plotter()
    box = H.f2_box().val()
    pl.add_mesh(tess(box, 0.1), color=(0.66, 0.67, 0.70), smooth_shading=True, specular=0.1)
    zp, r = H.F2_PIV_Z, H.F2_SLOT_R
    xo = xw - H.WALL
    rk = r + H.F2_KNOB[0] / 2 + 1.5                                                  # the ticks' inner end
    for deg in range(int(H.F2_TILT_RANGE[0]), int(H.F2_TILT_RANGE[1]) + 1, 5):      # the raised ticks, in black
        r1 = rk + (4.5 if deg % 10 == 0 else 2.5)
        t = H.box(xo - 0.7, xo - 0.55, -0.45, 0.45, zp + rk, zp + r1).rotate((0, 0, zp), (1, 0, zp), deg).val()
        pl.add_mesh(tess(t), color=(0.05, 0.05, 0.06), ambient=1.0, diffuse=0.0, specular=0.0)
    lo, hi = H.F2_TILT_RANGE                                                          # the slot, in black
    slot = H.f2_arc_slot(r, lo - 1.0, hi + 1.0, 3.4, xo - 0.8, xo - 0.6).val()
    pl.add_mesh(tess(slot), color=(0.05, 0.05, 0.06), ambient=1.0, diffuse=0.0, specular=0.0)
    steel = (0.80, 0.81, 0.83)
    pivot, knob = H.f2_screws()
    pl.add_mesh(tess(pivot), color=steel, smooth_shading=True, specular=0.5)
    pl.add_mesh(tess(H.f2_tilt(knob, H.F2_TILT)), color=steel, smooth_shading=True, specular=0.5)
    c = np.array([xo, 0.0, zp + 16.0])
    pl.camera_position = [tuple(c + np.array([-600.0, 0, 0])), tuple(c), (0, 0, 1)]
    pl.camera.view_angle = 6.0
    img = Image.fromarray(pl.screenshot(return_img=True))
    # label the ends and the zero of the scale, where they land on the image
    pl.camera_position = [tuple(c + np.array([-600.0, 0, 0])), tuple(c), (0, 0, 1)]
    marks = []
    ren = pl.renderer
    for deg, txt in ((H.F2_TILT_RANGE[0], f"{H.F2_TILT_RANGE[0]:+.0f} deg"), (0.0, "0"),
                     (H.F2_TILT_RANGE[1], f"{H.F2_TILT_RANGE[1]:+.0f} deg")):
        aa = math.radians(deg)
        p = (xo - 1.0, -(rk + 8.0) * math.sin(aa), zp + (rk + 8.0) * math.cos(aa))
        ren.SetWorldPoint(*p, 1.0)
        ren.WorldToDisplay()
        dx, dy, _ = ren.GetDisplayPoint()
        marks.append((txt, dx, PANEL[1] - dy))
    pl.close()
    d = ImageDraw.Draw(img)
    for txt, dx, dy in marks:
        f = S.font(22, bold=True)
        w = d.textlength(txt, font=f)
        d.text((dx - w / 2, dy - 14), txt, font=f, fill=(170, 40, 30))
    return img


def caption(img: Image.Image, title: str, lines: list[str]) -> Image.Image:
    out = Image.new("RGB", (img.width, img.height + 40 + 28 * len(lines)), "white")
    out.paste(img, (0, 40 + 28 * len(lines)))
    d = ImageDraw.Draw(out)
    d.text((18, 8), title, font=S.font(25, bold=True), fill=(20, 20, 24))
    for k, t in enumerate(lines):
        d.text((18, 42 + 28 * k), t, font=S.font(19), fill=(60, 60, 66))
    return out


def main():
    lo, hi = H.F2_TILT_RANGE
    pieces = H.front_unit_dual() + H.front_context()
    a = caption(section(pieces), "Cut through the HQ Camera's axis (up: 12 o'clock)",
                [f"Solid: as drawn, {H.F2_TILT:+.1f} deg (the 8 Oct set-up). See-through: {lo:+.0f} and {hi:+.0f} deg.",
                 "Red line: where the HQ looks. Amber: the Wide's ribbon, 7 mm or more from the HQ",
                 "and its cradle at any tilt. Apart from the tube in its holder, nothing comes within",
                 "1.3 mm of the plate, so the plate's opening is just the spigot's 12-sided bore."])
    m = caption(holder(pieces), "Slice through the half-circle holder",
                ["The cradle's round tube rests in an open U on the",
                 "plate and turns on its own axis, so this slice is the",
                 "same at every tilt. With the Pi out, take out the two",
                 "M3 screws and the cradle lifts straight out of it."])
    b = caption(wall(), "The 9 o'clock wall, from outside",
                ["Pivot screw (M3, into an insert in the cradle's lever) and the lock thumbscrew in the arc slot.",
                 "Loosen it, slide it along the slot to aim, tighten it. Ticks every 5 deg, long ones every 10."])
    fig = Image.new("RGB", (a.width + m.width + b.width + 40, max(a.height, m.height, b.height) + 20), "white")
    x = 10
    d = ImageDraw.Draw(fig)
    for k, im in enumerate((a, m, b)):
        fig.paste(im, (x, 10))
        x += im.width + 10
        if k < 2:
            d.line([(x - 5, 20), (x - 5, fig.height - 20)], fill=(215, 216, 220), width=2)
    out = HERE / "renders" / "front_tilt.png"
    fig.save(out, optimize=True)
    print(out)


if __name__ == "__main__":
    main()
