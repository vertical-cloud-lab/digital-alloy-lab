"""Readings from Gage's Dec 4 2026 measurement photos (issue 269, IMG_0611-0613), and the annotated crops in img/.

    python dims/measure_dec4.py [DIR]     # DIR holds IMG_0611/0612/0613 as .jpg or .pdf (default /tmp/dl-gage)

- IMG_0611: calipers across the cone's outlet flange: 75.89 mm (read off the display).
- IMG_0612: the calipers' inside jaws in the flange's bore: 48.88 mm (read off the display).
- IMG_0613: a tape from the concrete floor to the flange's sealing face, and the neck and side port beside it.
  This script finds the tape's cm and inch lines in the pixels, labels them by the inch-to-cm cross-check
  (8, 9 and 10 in must land at 20.32, 22.86 and 25.40 cm), and reads the face's height between them. The same
  photo, scaled by the 75.89 mm flange, gives the neck's OD and where the side port sits.
Pixel coordinates are in the full-resolution image (1932 x 2576), as extracted from the PDF with `pdfimages -j`.
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/dl-gage")
IMG = HERE / "img"

FLANGE_OD = 75.89          # calipers, IMG_0611
BORE = 48.88               # calipers, IMG_0612
# Hand readings off 2x zoom crops of IMG_0613, where the automatic edge finder is fooled (the flange's rim reflects
# the yellow tape on the left and the blue paint on the right): the ends of the flange's rim at its sealing face,
# and the end of the side port.
READ = {"flange_left": (722.5, 711), "flange_right": (1395, 758), "port_end_x": 1500}


def load(name):
    jpg = SRC / f"{name}.jpg"
    if not jpg.exists():
        pdf = SRC / f"{name}.pdf"
        subprocess.run(["pdfimages", "-j", str(pdf), str(SRC / name)], check=True)
        (SRC / f"{name}-000.jpg").rename(jpg)
    return Image.open(jpg).convert("RGB")


def dark_runs(gray, x0, x1, y0, y1, thr=110):
    """Rows (start, end) where the mean of columns x0..x1 is darker than thr: tick lines and numerals."""
    prof = gray[y0:y1, x0:x1].mean(axis=1)
    out, start = [], None
    for i, d in enumerate(prof < thr):
        if d and start is None:
            start = i
        if not d and start is not None:
            if start > 0:                       # a run cut off by the window's top edge is not a whole line
                out.append((y0 + start, y0 + i - 1))
            start = None
    return out


def thin(runs, max_h=3):
    return [0.5 * (a + b) for a, b in runs if b - a + 1 <= max_h]


def tape_reading(im):
    g = np.asarray(im.convert("L")).astype(float)
    cm_lines = thin(dark_runs(g, 684, 690, 600, 1100))          # cm lines cross the cm band beside the divider
    in_lines = thin(dark_runs(g, 655, 665, 600, 1100))          # inch lines cross the inch band
    # Each single-digit cm numeral sits just below its line; the one under the 657 line is "5" (25 cm). Check that
    # labelling against the inch lines: 10, 9 and 8 in must fall at 25.40, 22.86 and 20.32 cm.
    cm_lines = sorted(y for y in cm_lines if 640 < y < 1080)     # 25 cm down to 20 cm (below: the "20" numeral)
    labels = {25 - i: y for i, y in enumerate(cm_lines)}
    def y_at_cm(c):          # piecewise linear between labelled lines, extrapolated from the end segments
        ks = sorted(labels)
        segs = list(zip(ks, ks[1:]))
        lo, hi = next(((a, b) for a, b in segs if a <= c <= b), segs[0] if c < ks[0] else segs[-1])
        return labels[lo] + (c - lo) * (labels[hi] - labels[lo]) / (hi - lo)
    check = {f"{inch} in": {"line_y": y, "predicted_y": round(y_at_cm(inch * 2.54), 1)}
             for inch, y in zip((10, 9, 8), sorted(in_lines))}
    # the flange's sealing face where it meets the tape: the bright rim's lower edge just right of the tape
    col = g[650:800, 785:800].mean(axis=1)
    face_y = 650 + int(np.where(col > 150)[0].max()) + 1
    ks = sorted(labels)
    for lo, hi in zip(ks, ks[1:]):
        if labels[hi] <= face_y <= labels[lo]:
            h_cm = lo + (labels[lo] - face_y) / (labels[lo] - labels[hi])
            break
    return dict(cm_lines_y=labels, inch_check=check, face_y=face_y, height_cm=round(h_cm, 2))


def neck_and_port(im):
    a = np.asarray(im).astype(float)
    blue = (a[..., 2] - a[..., 0]) > 60                          # the frame's blue paint behind the outlet
    def edges(y, x0=650, x1=1600):
        row = blue[y, x0:x1]
        return [x0 + i for i in range(1, len(row)) if row[i] != row[i - 1]]
    # flange: its two ends (read by hand); the face line joins them, and their distance is the 75.89 mm diameter
    (xl, yl), (xr, yr) = READ["flange_left"], READ["flange_right"]
    dia_px = float(np.hypot(xr - xl, yr - yl))
    s = dia_px / FLANGE_OD                                       # px per mm in the flange's plane
    tilt = float(np.degrees(np.arctan2(yr - yl, xr - xl)))
    neck = [edges(y) for y in (450, 465, 480)]
    neck_w = float(np.mean([e[-1] - e[-2] for e in neck])) * np.cos(np.radians(tilt))
    tops, bots = [], []
    for x in range(1360, 1470, 20):
        nb = np.where(~blue[470:680, x])[0]
        tops.append(470 + nb.min())
        bots.append(470 + nb.max())
    x_port = 1400
    y_face = yl + (x_port - xl) * (yr - yl) / (xr - xl)
    under = (y_face - np.interp(x_port, range(1360, 1470, 20), bots)) * np.cos(np.radians(tilt)) / s
    od = float(np.mean(np.array(bots) - np.array(tops))) * np.cos(np.radians(tilt)) / s
    # the projected axis leans with the camera's roll: at the port's centre row it sits right of the flange's centre
    y_port = 0.5 * (np.mean(tops) + np.mean(bots))
    axis_x = (xl + xr) / 2 + (0.5 * (yl + yr) - y_port) * np.tan(np.radians(tilt))
    r_end = (READ["port_end_x"] - axis_x) * np.cos(np.radians(tilt)) / s
    return dict(px_per_mm=round(s, 3), camera_roll_deg=round(tilt, 1), flange_px=round(dia_px, 1),
                neck_od_mm=round(neck_w / s, 1), port_od_mm=round(od, 1), port_underside_above_face_mm=round(under, 1),
                port_reach_from_axis_mm=round(r_end, 1),
                pixels=dict(flange_left=(xl, yl), flange_right=(xr, yr), neck_edges=neck, port_top=tops, port_bottom=bots))


def annotate(im13, tape, geo):
    IMG.mkdir(exist_ok=True)
    c = im13.crop((540, 380, 1560, 1110)).copy()
    d = ImageDraw.Draw(c)
    ox, oy = 540, 380
    from PIL import ImageFont
    font = ImageFont.load_default(size=22)
    for cm, y in tape["cm_lines_y"].items():
        d.line([(690 - ox, y - oy), (770 - ox, y - oy)], fill=(255, 0, 160), width=2)
        d.text((775 - ox, y - oy - 6), f"{cm} cm", fill=(255, 0, 160), font=font)
    y = tape["face_y"]
    d.line([(600 - ox, y - oy), (1400 - ox, y - oy + 49)], fill=(0, 255, 0), width=2)
    d.text((870 - ox, y - oy + 50), f"sealing face: {tape['height_cm']:.1f} cm above the floor", fill=(0, 255, 0), font=font)
    p = geo["pixels"]
    for x, yy in (p["flange_left"], p["flange_right"]):
        d.ellipse([x - ox - 5, yy - oy - 5, x - ox + 5, yy - oy + 5], outline=(255, 255, 0), width=2)
    d.text((870 - ox, 850 - oy), f"flange {FLANGE_OD} mm (calipers) = {geo['flange_px']:.0f} px", fill=(255, 255, 0), font=font)
    e = p["neck_edges"][1]
    d.line([(e[-2] - ox, 465 - oy), (e[-1] - ox, 465 - oy)], fill=(0, 220, 255), width=2)
    d.text((e[-2] - ox + 150, 465 - oy - 30), f"neck ~{geo['neck_od_mm']:.1f} mm", fill=(0, 220, 255), font=font)
    d.rectangle([1360 - ox, min(p["port_top"]) - oy, READ["port_end_x"] - ox, max(p["port_bottom"]) - oy],
                outline=(255, 140, 0), width=2)
    d.text((1080 - ox, 660 - oy), f"side port ~{geo['port_od_mm']:.1f} mm, underside\n{geo['port_underside_above_face_mm']:.1f} mm "
           "above the sealing face", fill=(255, 140, 0), font=font)
    c.save(IMG / "14_dec4_tape_neck_port.jpg", quality=90)


def main():
    im11, im12, im13 = load("IMG_0611"), load("IMG_0612"), load("IMG_0613")
    tape = tape_reading(im13)
    geo = neck_and_port(im13)
    annotate(im13, tape, geo)
    im11.crop((300, 500, 2400, 1400)).resize((1050, 450)).save(IMG / "12_dec4_flange_od_calipers.jpg", quality=88)
    im12.crop((150, 0, 1932, 1500)).resize((891, 750)).save(IMG / "13_dec4_bore_calipers.jpg", quality=88)
    out = dict(flange_od_calipers_mm=FLANGE_OD, bore_calipers_mm=BORE, tape=tape, geometry=geo)
    print(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    return out


if __name__ == "__main__":
    main()
