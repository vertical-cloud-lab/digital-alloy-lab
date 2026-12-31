"""A clip of layer 1 of FT-1's first coupons being scanned, in the order and at the speed the scan controller runs
it (Dec 31 program, 30 mm keep-out).

    python desktop-lpbf/fast-track/process/clip_layer1.py [--slow 20] [--fps 30] [--out /tmp/ft1-layer1.mp4]

The layer is the one the supervisor hands over (backref.inward_program of out/build_first_coupons_15mm.npz, which
turns none of its vectors now), built into records by the XY2-100 driver with the program's own sky-writing
(meta["skywriting"]) and played frame by frame by xy2.render: the commanded mirror position every 10 us, and the
gate. So the order, the jumps, the run-ins and run-outs and the timing are the controller's. What it does not show
is the mirrors' lag behind the command (about 0.5 ms; process/sky_ends.py models it).

Needs imageio-ffmpeg (pip install imageio-ffmpeg) for the encoder. Writes the MP4 and, beside it, a JSON with the
layer's numbers.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_programs as CP  # noqa: E402,F401  (puts ../control on the path)
import scan_program as SPG  # noqa: E402
from keepout import AXIS, KEEPOUT_MM  # noqa: E402
from ftctl import backref  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import load_npz  # noqa: E402

W, H = 1280, 720
BG, PLATE, PLATE_EDGE, INK, INK2, GRID = (255, 255, 255), (244, 244, 244), (156, 156, 156), (25, 25, 25), \
    (102, 102, 102), (200, 200, 200)
HATCH, CONTOUR, INSIDE, MOVE, BEAM = (37, 125, 224), (0, 184, 148), (220, 60, 61), (190, 190, 190), (244, 114, 48)
CONTOUR_W = 150.0


def font(size: int, bold: bool = False):
    for name in (("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),):
        try:
            import matplotlib
            return ImageFont.truetype(str(pathlib.Path(matplotlib.get_data_path()) / "fonts" / "ttf" / name), size)
        except Exception:                                              # noqa: BLE001
            pass
    return ImageFont.load_default()


def field_to_machine(bx, by, card, cfg):
    """xy2 field bits -> machine mm: Rtc5Scan._xy undone (signs, swap, then the lens-axis offset)."""
    sc = cfg.scan
    x, y = np.asarray(bx, float) / card.K, np.asarray(by, float) / card.K
    if sc.flip_y:
        y = -y
    if sc.flip_x:
        x = -x
    if sc.swap_xy:
        x, y = y, x
    return x + sc.x_offset_mm, y + sc.y_offset_mm


class View:
    """mm -> px for a panel: (x0, y0) px of the panel's top-left, scale px/mm, mm window."""

    def __init__(self, box, xlim, ylim):
        self.box, self.xlim, self.ylim = box, xlim, ylim
        bx0, by0, bx1, by1 = box
        self.s = min((bx1 - bx0) / (xlim[1] - xlim[0]), (by1 - by0) / (ylim[1] - ylim[0]))

    def __call__(self, x, y):
        return (self.box[0] + (np.asarray(x) - self.xlim[0]) * self.s,
                self.box[1] + (self.ylim[1] - np.asarray(y)) * self.s)


def dashed_circle(d: ImageDraw.ImageDraw, view: View, c, r, color, width=1, dash_deg=4.0, gap_deg=3.0):
    a = 0.0
    while a < 360.0:
        t = np.radians(np.linspace(a, min(a + dash_deg, 360.0), 6))
        px, py = view(c[0] + r * np.cos(t), c[1] + r * np.sin(t))
        d.line(list(zip(px, py)), fill=color, width=width)
        a += dash_deg + gap_deg


def background(view_c: View, zoom: View, meta) -> Image.Image:
    """The canvas: the overview panel (drawn on its own image, so nothing spills out of its box) and the titles."""
    bw, bh = int(view_c.box[2] - view_c.box[0]), int(view_c.box[3] - view_c.box[1])
    view = View((0, 0, bw, bh), view_c.xlim, view_c.ylim)
    im = Image.new("RGB", (bw, bh), BG)
    d = ImageDraw.Draw(im)
    x0, y0 = view(-SPG.PLATE_R, SPG.PLATE_R)
    x1, y1 = view(SPG.PLATE_R, -SPG.PLATE_R)
    d.ellipse([x0, y0, x1, y1], fill=PLATE, outline=PLATE_EDGE, width=2)
    dashed_circle(d, view, (0, 0), SPG.USABLE_R, GRID, 1)
    for a in SPG.SCREW_ANG:
        c = (SPG.SCREW_R * math.cos(math.radians(a)), SPG.SCREW_R * math.sin(math.radians(a)))
        p0 = view(c[0] - SPG.SCREW_HEAD_R, c[1] + SPG.SCREW_HEAD_R)
        p1 = view(c[0] + SPG.SCREW_HEAD_R, c[1] - SPG.SCREW_HEAD_R)
        d.ellipse([p0[0], p0[1], p1[0], p1[1]], fill=(220, 220, 220), outline=PLATE_EDGE)
    # the keep-out, shaded where it covers the panel
    ov = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    p0, p1 = view(AXIS[0] - KEEPOUT_MM, AXIS[1] + KEEPOUT_MM), view(AXIS[0] + KEEPOUT_MM, AXIS[1] - KEEPOUT_MM)
    od.ellipse([p0[0], p0[1], p1[0], p1[1]], fill=INSIDE + (20,))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im)
    dashed_circle(d, view, AXIS, KEEPOUT_MM, INSIDE, 2)
    dashed_circle(d, view, AXIS, 15.0, INK2, 1, 1.5, 2.5)
    ax, ay = view(*AXIS)
    d.line([ax - 9, ay, ax + 9, ay], fill=INK, width=2)
    d.line([ax, ay - 9, ax, ay + 9], fill=INK, width=2)
    f = font(14)
    d.text((ax + 12, ay - 8), "lens axis", fill=INK, font=f)
    px, py = view(view.xlim[0] + 0.8, -27.0)
    d.text((px, py), f"shaded: the {KEEPOUT_MM:g} mm keep-out", fill=INK, font=f)
    d.text((px, py + 18), "(no mark above 50 W inside it)", fill=INK2, font=font(12))
    a = math.radians(62)
    px, py = view(AXIS[0] + 15 * math.cos(a), AXIS[1] + 15 * math.sin(a))
    d.text((px + 6, py - 8), "15 mm", fill=INK2, font=f)
    for q in meta["parts"]:
        px, py = view(q["cx"], q["cy"] + q["sy"] / 2)
        d.text((px, py - 4), q["name"].replace("coupon ", ""), fill=INK, font=font(13), anchor="mb")
    d.rectangle([0, 0, bw - 1, bh - 1], outline=GRID)
    canvas = Image.new("RGB", (W, H), BG)
    canvas.paste(im, (int(view_c.box[0]), int(view_c.box[1])))
    ImageDraw.Draw(canvas).rectangle(zoom.box, outline=GRID)
    return canvas


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--program", default=str(HERE / "out" / "build_first_coupons_15mm.npz"))
    ap.add_argument("--layer", type=int, default=0)
    ap.add_argument("--slow", type=float, default=20.0, help="slow-motion factor (default 20)")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--out", default="/tmp/ft1-layer1.mp4")
    a = ap.parse_args(argv)
    import imageio_ffmpeg

    prog = load_npz(pathlib.Path(a.program))
    cfg = Config().for_bed("d40")
    lim = xy2.default_limits(cfg)
    b = [x["name"] for x in lim.beds].index("d40")
    sky = prog.meta.get("skywriting") or CP.SKY_DEFAULT
    card = xy2.Xy2Scan(cfg, prog.timing(), link=None, bed=b, heartbeat_hz=0, skywriting=sky)
    card.limits = lim
    axis = backref.axis_xy(cfg.scan)
    turned, n_turned = backref.inward_program(prog, axis, cfg.backref.min_angle_deg)
    layer = turned.layer(a.layer)
    blob, info = card.build_records(layer)
    bad = xy2.check_list(blob, lim, b)
    R = xy2.render(blob, start=card.park())
    T = int(R["ticks"])
    X, Y = field_to_machine(R["x"], R["y"], card, cfg)
    gate = np.asarray(R["gate"]) != 0
    power = np.asarray(R["power"], float)
    # power code -> W for the label: the codes the list used, matched to the layer's powers
    code_W = {card.da(P): P for P in np.unique(layer.power_W)}
    dur = T * xy2.TICK
    n_frames = int(math.ceil(dur * a.slow * a.fps)) + a.fps          # one second held at the end
    per = max(1, int(round(T / (dur * a.slow * a.fps))))

    xl, yl = (-21.0, 21.0), (-31.5, 21.0)
    s_ov = 630.0 / (yl[1] - yl[0])
    view = View((20, 70, 20 + int(round((xl[1] - xl[0]) * s_ov)), 700), xl, yl)
    zx = (-13.2, 13.2)
    zoom_win = 7.0                                                    # mm across the zoom panel
    ZB = 560
    zx0 = view.box[2] + 40
    zoom = View((zx0, 140, zx0 + ZB, 140 + ZB), (0, zoom_win), (0, zoom_win))
    bg = background(view, zoom, prog.meta)
    # the trails: one image at the overview's scale, one at the zoom's over the coupon row
    trail = bg.copy()
    td = ImageDraw.Draw(trail)
    ys = [q["cy"] - q["sy"] / 2 for q in prog.meta["parts"]] + [q["cy"] + q["sy"] / 2 for q in prog.meta["parts"]]
    zy = (min(ys) - 1.5, max(ys) + 1.5)
    zs = zoom.s
    ZW, ZH = int((zx[1] - zx[0]) * zs) + 1, int((zy[1] - zy[0]) * zs) + 1
    zmoves = Image.new("RGB", (ZW, ZH), PLATE)
    zmd = ImageDraw.Draw(zmoves)
    zmarks = Image.new("RGBA", (ZW, ZH), (0, 0, 0, 0))
    zd = ImageDraw.Draw(zmarks)

    def zpx(x, y):
        return (np.asarray(x) - zx[0]) * zs, (zy[1] - np.asarray(y)) * zs

    f_big, f, f_small = font(20, True), font(15), font(13)
    writer = imageio_ffmpeg.write_frames(a.out, (W, H), fps=a.fps, codec="libx264", pix_fmt_out="yuv420p",
                                         quality=8, macro_block_size=8)
    writer.send(None)
    i = 0
    cx_c, cy_c = 0.0, 4.0
    marks_on = 0
    for fr in range(n_frames):
        j = min(T, (fr + 1) * per)
        if j > i:
            sl = slice(max(i - 1, 0), j)
            xs, ys_, g, pw = X[sl], Y[sl], gate[sl], power[sl]
            ox, oy = view(xs, ys_)
            zx_, zy_ = zpx(xs, ys_)
            for k in range(1, len(xs)):
                if xs[k] == xs[k - 1] and ys_[k] == ys_[k - 1]:
                    continue
                on = g[k]
                if on:
                    col = CONTOUR if abs(code_W.get(int(pw[k]), 0.0) - CONTOUR_W) < 1e-6 else HATCH
                    td.line([(ox[k - 1], oy[k - 1]), (ox[k], oy[k])], fill=col, width=1)
                    zd.line([(zx_[k - 1], zy_[k - 1]), (zx_[k], zy_[k])], fill=col + (255,), width=3)
                    marks_on += 1
                else:
                    zmd.line([(zx_[k - 1], zy_[k - 1]), (zx_[k], zy_[k])], fill=MOVE, width=1)
            i = j
        k = min(i, T - 1)
        frame = trail.copy()
        d = ImageDraw.Draw(frame)
        # the zoom: a window that follows the beam inside the coupon row
        bx, by = float(X[k]), float(Y[k])
        if zx[0] <= bx <= zx[1] and zy[0] <= by <= zy[1]:
            cx_c += 0.25 * (bx - cx_c)
            cy_c += 0.25 * (by - cy_c)
        wx0 = min(max(cx_c - zoom_win / 2, zx[0]), zx[1] - zoom_win)
        wy1 = min(max(cy_c + zoom_win / 2, zy[0] + zoom_win), zy[1])
        c0, r0 = (wx0 - zx[0]) * zs, (zy[1] - wy1) * zs
        box = (int(c0), int(r0), int(c0) + ZB, int(r0) + ZB)
        crop = Image.alpha_composite(zmoves.crop(box).convert("RGBA"), zmarks.crop(box)).convert("RGB")
        frame.paste(crop, (zoom.box[0], zoom.box[1]))
        d.rectangle(zoom.box, outline=GRID)
        # where the zoom is, on the overview
        p0, p1 = view(wx0, wy1), view(wx0 + zoom_win, wy1 - zoom_win)
        d.rectangle([p0[0], p0[1], p1[0], p1[1]], outline=INK2)
        # the beam
        on = bool(gate[k])
        px, py = view(bx, by)
        rr = 6 if on else 4
        d.ellipse([px - rr, py - rr, px + rr, py + rr], outline=BEAM if on else INK2, width=2)
        zxp, zyp = zoom.box[0] + (bx - wx0) * zs, zoom.box[1] + (wy1 - by) * zs
        if zoom.box[0] <= zxp <= zoom.box[2] and zoom.box[1] <= zyp <= zoom.box[3]:
            d.ellipse([zxp - 7, zyp - 7, zxp + 7, zyp + 7], outline=BEAM if on else INK2, width=3)
        t = k * xy2.TICK
        Pw = code_W.get(int(power[k]), None) if on else None
        d.text((20, 14), "FT-1's first coupons, layer 1, in the order the scan controller runs it", fill=INK,
               font=f_big)
        d.text((20, 42), f"Dec 31 program: three 7 mm coupons beyond the {KEEPOUT_MM:g} mm keep-out; "
                         f"commanded mirror position every 10 us; slowed {a.slow:g}x", fill=INK2, font=f_small)
        d.text((zx0, 70), f"t = {t * 1e3:7.1f} ms of {dur * 1e3:.0f} ms", fill=INK, font=f)
        d.text((zx0, 95), ("laser gate on: " + (f"{Pw:.0f} W" if Pw else "") if on else "laser gate off (jump, "
                           "run-in or run-out)"), fill=INK if on else INK2, font=f)
        d.text((zx0, 118), f"zoom: {zoom_win:g} mm across", fill=INK2, font=f_small)
        lx, ly = zoom.box[2] + 16, zoom.box[1] + 4
        for col, lab in ((HATCH, "hatch"), (CONTOUR, "contour"), (MOVE, "gate off"), (BEAM, "beam")):
            if lab == "beam":
                d.ellipse([lx + 8, ly + 1, lx + 20, ly + 13], outline=col, width=2)
            else:
                d.line([(lx, ly + 7), (lx + 28, ly + 7)], fill=col, width=4)
            d.text((lx, ly + 16), lab, fill=INK, font=f_small)
            ly += 44
        writer.send(np.asarray(frame, dtype=np.uint8).tobytes())
    writer.close()
    meta = dict(program=pathlib.Path(a.program).name, layer=a.layer + 1, list_s=dur, ticks=T,
                records=info["n_records"], marks=info["n_mark_list"], refused=(None if bad is None else
                                                                              xy2.RULE_NAMES.get(bad[0])),
                skywriting=sky, hatch_vectors_turned_by_supervisor=int(n_turned), slow=a.slow, fps=a.fps,
                frames=n_frames, seconds=n_frames / a.fps)
    pathlib.Path(a.out).with_suffix(".json").write_text(json.dumps(meta, indent=1) + "\n")
    print(json.dumps(meta))
    return 0


if __name__ == "__main__":
    sys.exit(main())
