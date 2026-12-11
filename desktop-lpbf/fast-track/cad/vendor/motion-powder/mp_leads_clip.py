"""A turntable clip of #363 child 8's parts, before (left) and after (right): the well block's leads in FT-1 (Ø40 bed)
and FT-1V, then a front knee brace's 30-2565 and its hardware.

    FT_LEADS_HIFI=0 is the "before" build of the leads (ft_model's Ø6 tube); the knee brace's "before" is its old
    counterbores (seat 8, Ø17, hole 8.5), drawn by ef_tslot.support_45 with those numbers.

    python mp_leads_clip.py /tmp/c8/clip            # frames, then clip.mp4 (ffmpeg)
"""
from __future__ import annotations

import math
import os
import pathlib
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[1]
sys.path.insert(0, str(CAD))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(CAD / "vendor" / "enclosure-frame"))

import pyvista as pv  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

pv.OFF_SCREEN = True
W, H = 960, 720
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MAT = dict(smooth_shading=True, specular=0.3, specular_power=18, ambient=0.25, diffuse=0.85)


def tess(shape, tol=0.05, ang=0.2):
    vs, ts = shape.tessellate(tol, ang)
    if not ts:
        return None
    pts = np.array([(v.x, v.y, v.z) for v in vs], dtype=float)
    faces = np.hstack([np.full((len(ts), 1), 3), np.array(ts)]).ravel()
    return pv.PolyData(pts, faces).compute_normals(split_vertices=True, feature_angle=35, auto_orient_normals=False)


def hex2rgb(h):
    return tuple(int(h[k:k + 2], 16) / 255 for k in (1, 3, 5))


def _parts(state, bed, hifi, box):
    """the parts whose bounding box lies inside box ((x0, x1), (y0, y1), (z0, z1)), tessellated"""
    import ft_model as M
    import mp_model as MP
    MP.LEADS_ON = hifi                     # what FT_LEADS_HIFI=0 / 1 sets at import
    parts = M.build(state, bed=bed)
    out = []
    (x0, x1), (y0, y1), (z0, z1) = box
    for p in parts:
        b = p.shape.BoundingBox()
        if b.xmin < x0 or b.xmax > x1 or b.ymin < y0 or b.ymax > y1 or b.zmin < z0 or b.zmax > z1:
            continue
        m = tess(p.shape, 0.05 if "lead" in p.name.lower() or "TC" in p.name else 0.2)
        if m is not None:
            out.append((p.name, m, hex2rgb(p.color), p.opacity))
    return out


def _brace(old):
    import ef_tslot as EFT
    s2 = math.sqrt(0.5)
    keep = dict(EFT.SUP45)
    if old:
        EFT.SUP45.update(seat=8.0, cb=17.0, hole=8.5)
    s, scr, was, nut = EFT.support_45((0, 0, -15.0), (0, -s2, -s2), (0, s2, -s2), (0, 0, -145.0), (0, -s2, s2),
                                      (0, s2, s2), (1, 0, 0), series=(30, 30))
    EFT.SUP45.clear()
    EFT.SUP45.update(keep)
    cut = lambda m: m.clip(normal="x", origin=(0.0, 0.0, 0.0))         # noqa: E731  (the half at x < 0: a section)
    out = [("30-2565", cut(tess(s, 0.03)), hex2rgb("#b9c2cc"), 1.0)]
    for grp, col in ((scr, "#3a3f46"), (was, "#e2c35a"), (nut, "#8a6d3b")):
        for x in grp:
            out.append(("hw", cut(tess(x, 0.03)), hex2rgb(col), 1.0))
    return out


def _frame(pl2, scenes, view, titles, sub):
    pl = pv.Plotter(off_screen=True, window_size=(2 * W, H), shape=(1, 2), border=False)
    for k, sc in enumerate(scenes):
        pl.subplot(0, k)
        pl.set_background("#f7f9fb", top="#dce5ee")
        for _, m, col, op in sc:
            pl.add_mesh(m, color=col, opacity=op, **MAT)
        pl.camera.position, pl.camera.focal_point, pl.camera.up = view
        pl.camera.view_angle = 28
    img = pl.screenshot(return_img=True)
    pl.close()
    im = Image.fromarray(img)
    band = 56
    out = Image.new("RGB", (im.width, im.height + band), "#26323f")
    out.paste(im, (0, band))
    d = ImageDraw.Draw(out)
    f1, f2 = ImageFont.truetype(FONT, 20), ImageFont.truetype(FONT, 14)
    for k, t in enumerate(titles):
        d.text((12 + k * W, 6), t, fill="#ffffff", font=f1)
    d.text((12, 32), sub, fill="#b8c4d0", font=f2)
    return np.asarray(out)


def main(dest):
    dest = pathlib.Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    shots = []
    # 1. FT-1, Ø40 bed: the block, its heaters and TC, the bundle to the back wall's gland
    box = ((-160, 140), (-110, 240), (-90, 60))
    a, b = _parts("FT-1", "d40", False, box), _parts("FT-1", "d40", True, box)
    shots.append(((a, b), (-60.0, 70.0, -15.0), 330.0, 30.0, 150, (-120.0, 360.0),
                  ("Before: ft_model's Ø6 tube (grade D)", "After: 8 leads, 8 splices, the block TC, the loop clamp (B / C)"),
                  "FT-1, Ø40 bed: the well block's heater and thermocouple leads, from the cartridges to the back wall's M20 gland"))
    # 2. FT-1V: the bundle climbs over the vibration motor's cable to the cube's feedthroughs (TC: 1, heaters: 2)
    a, b = _parts("FT-1V", None, False, box), _parts("FT-1V", None, True, box)
    shots.append(((a, b), (-70.0, 100.0, 20.0), 300.0, 25.0, 120, (-120.0, 360.0),
                  ("Before: the tube", "After: the wires, 9.0 mm over the motor cable: the TC to feedthrough 1, the heaters to 2"),
                  "FT-1V: the well block's leads in the cube"))
    # 3. the front knee brace's counterbores
    a, b = _brace(True), _brace(False)
    shots.append(((a, b), (0.0, -4.0, -24.0), 130.0, 12.0, 150, (-50.0, 100.0),
                  ("Before: counterbores estimated (seat 8, Ø17, hole 8.5)", "After: 80/20's model (seat 6.35, Ø19.05, hole 8.33)"),
                  "Front knee brace, cut on its center plane: 80/20 30-2565, M8 x 16 SHCS, 11-6042 washer and 13025 T-nut at each end"))
    n = 0
    for scenes, focal, dist, elev, frames, (az0, span), titles, sub in shots:
        for i in range(frames):
            f = i / frames if span >= 360 else 0.5 - 0.5 * math.cos(2 * math.pi * i / frames)    # round, or there and back
            az = math.radians(az0 + span * f)
            el = math.radians(elev)
            pos = (focal[0] + dist * math.cos(el) * math.cos(az), focal[1] + dist * math.cos(el) * math.sin(az),
                   focal[2] + dist * math.sin(el))
            img = _frame(None, scenes, (pos, focal, (0, 0, 1)), titles, sub)
            Image.fromarray(img).save(dest / f"f{n:04d}.png")
            n += 1
        print("scene done", n, flush=True)
    try:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        ff = "ffmpeg"
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "30", "-i", str(dest / "f%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(dest / "clip.mp4")], check=True)
    print(dest / "clip.mp4")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/c8/clip")
