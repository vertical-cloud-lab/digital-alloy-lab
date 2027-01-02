"""Before and after, side by side: the right half of render_door.py's frames (the guard's right end and the gas module),
shut and open, with callouts on the rail's end and the carriages.

Run after render_door.py has written both sets (from the repo root, a second or two):
  /tmp/venv/bin/python desktop-lpbf/guard-door/compare_renders.py
Writes desktop-lpbf/guard-door/renders/compare.png.

The callout points are pixel positions in the 1600 x 900 frames, read off them (render_door.py prints where the rail and the
door land in the frame): the old top rail's right end (model x 720) at about (1138, 57), the new rail's end at the guard's
corner (model x 310) at about (918, 60), and the carriages at the door's left end when it is open (model x 100..310).
"""
from __future__ import annotations

import pathlib

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
R = HERE / "renders"
CROP = (600, 0, 1600, 900)                 # the guard's right end, the gas module and the bench's west end
S = 0.62
FONTS = ["/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
INK, INK2, ACC = (25, 25, 25), (102, 102, 102), (220, 60, 61)


def font(px):
    for path in FONTS:
        try:
            return ImageFont.truetype(path, px)
        except OSError:
            continue
    return ImageFont.load_default(size=px)


def panel(name):
    im = Image.open(R / f"{name}.png").convert("RGB").crop(CROP)
    return im.resize((round(im.width * S), round(im.height * S)), Image.LANCZOS)


def to_panel(xy):
    return ((xy[0] - CROP[0]) * S, (xy[1] - CROP[1]) * S)


def callout(d, at, text, box_xy, f):
    """A line from the text box to the point `at` (frame pixels), the text on a white box at box_xy (panel pixels)."""
    ax, ay = to_panel(at)
    tb = d.multiline_textbbox(box_xy, text, font=f, spacing=4)
    pad = 6
    rect = (tb[0] - pad, tb[1] - pad, tb[2] + pad, tb[3] + pad)
    bx = min(max(ax, rect[0]), rect[2])
    by = rect[3] if ay > rect[3] else rect[1]
    d.line([(bx, by), (ax, ay)], fill=ACC, width=3)
    d.ellipse([ax - 5, ay - 5, ax + 5, ay + 5], outline=ACC, width=3)
    d.rectangle(rect, fill=(255, 255, 255), outline=ACC, width=2)
    d.multiline_text(box_xy, text, fill=INK, font=f, spacing=4)


def main():
    p = {k: panel(k) for k in ("before_closed", "before_open", "after_closed", "after_open")}
    pw, ph = p["before_closed"].size
    left, top, gap = 120, 110, 16
    W = left + 2 * pw + gap + 20
    H = top + 2 * ph + gap + 70
    out = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(out)
    f_t, f_h, f_c, f_n = font(30), font(26), font(21), font(19)
    d.text((20, 18), "The guard door's rails, before and after (the CB 154 camera at 1:00, right half of the frame)", fill=INK, font=f_t)
    for c, lab in enumerate(("Shut", "Open, 515 mm")):
        d.text((left + c * (pw + gap) + pw / 2, top - 16), lab, fill=INK, font=f_h, anchor="ms")
    for r_, lab in enumerate(("Before", "After")):
        d.text((left - 18, top + r_ * (ph + gap) + ph / 2), lab, fill=INK, font=f_h, anchor="rm")
    grid = {("before_closed"): (0, 0), ("before_open"): (0, 1), ("after_closed"): (1, 0), ("after_open"): (1, 1)}
    for k, (r_, c) in grid.items():
        x0, y0 = left + c * (pw + gap), top + r_ * (ph + gap)
        out.paste(p[k], (x0, y0))
        d.rectangle((x0, y0, x0 + pw - 1, y0 + ph - 1), outline=(200, 200, 200), width=1)
    # callouts, drawn on per-panel layers so the coordinates stay the panel's own
    def on(k, fn):
        r_, c = grid[k]
        x0, y0 = left + c * (pw + gap), top + r_ * (ph + gap)
        layer = out.crop((x0, y0, x0 + pw, y0 + ph))
        fn(ImageDraw.Draw(layer))
        out.paste(layer, (x0, y0))
    on("before_closed", lambda dd: callout(dd, (1138, 57), "The rails run on 410 mm\npast the guard, shut or open,\nacross the gas module", (300, 120), f_c))
    on("before_open", lambda dd: callout(dd, (1138, 57), "The door rides the long rails", (330, 150), f_c))
    on("after_closed", lambda dd: callout(dd, (918, 60), "The rails end at the guard:\nnothing sticks out when shut", (300, 120), f_c))
    on("after_open", lambda dd: callout(dd, (850, 70), "Two carriages at the door's\nleft end carry it, tubes\nalong its edges stiffen it;\nit hangs out only while open", (300, 140), f_c))
    d.text((20, H - 46), "Renders: guard-door/render_door.py on cad/lpbf_low.py before and after 2026-12-16; the camera is byu-vcl's CAM_GUARD "
           "(lpbf-videos/video2_install.py, beat 7).", fill=INK2, font=f_n)
    out.save(R / "compare.png", optimize=True)
    print("wrote", R / "compare.png", out.size)


if __name__ == "__main__":
    main()
