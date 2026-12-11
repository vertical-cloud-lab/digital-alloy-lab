"""Crop a photo region, upscale it, and draw a labeled pixel grid in the photo's own coordinates.
    python grid.py IMG x0 y0 x1 y1 OUT [step] [scale] [marks: x,y,label;...]"""
import sys
from PIL import Image, ImageDraw, ImageFont
img, x0, y0, x1, y1, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
step = int(sys.argv[7]) if len(sys.argv) > 7 else 10
sc = float(sys.argv[8]) if len(sys.argv) > 8 else 4.0
marks = sys.argv[9] if len(sys.argv) > 9 else ""
im = Image.open(img).convert("RGB").crop((x0, y0, x1, y1))
im = im.resize((int((x1 - x0) * sc), int((y1 - y0) * sc)), Image.LANCZOS)
d = ImageDraw.Draw(im)
try:
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
except Exception:
    f = ImageFont.load_default()
for gx in range((x0 // step + 1) * step, x1, step):
    X = (gx - x0) * sc
    major = gx % (step * 5) == 0
    d.line([(X, 0), (X, im.height)], fill=(255, 0, 255) if major else (0, 200, 255), width=1)
    if major:
        d.text((X + 2, 2), str(gx), fill=(255, 0, 255), font=f)
for gy in range((y0 // step + 1) * step, y1, step):
    Y = (gy - y0) * sc
    major = gy % (step * 5) == 0
    d.line([(0, Y), (im.width, Y)], fill=(255, 0, 255) if major else (0, 200, 255), width=1)
    if major:
        d.text((2, Y + 2), str(gy), fill=(255, 0, 255), font=f)
for m in [m for m in marks.split(";") if m]:
    x, y, lab = m.split(",")
    X, Y = (float(x) - x0) * sc, (float(y) - y0) * sc
    d.ellipse([X - 4, Y - 4, X + 4, Y + 4], outline=(255, 0, 0), width=2)
    d.text((X + 6, Y - 6), lab, fill=(255, 0, 0), font=f)
im.save(out)
print(out, im.size)
