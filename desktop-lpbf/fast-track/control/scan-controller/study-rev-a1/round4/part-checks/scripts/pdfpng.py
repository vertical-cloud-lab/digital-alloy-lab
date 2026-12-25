#!/usr/bin/env python3
"""pdfpng.py <pdf> <out prefix> <dpi> <page> [<page> ...] [--clip x0,y0,x1,y1 as fractions]: render pages to PNG. Run with python3 -I."""
import sys
sys.path.append("/home/runner/.local/lib/python3.14/site-packages")  # pip --user; -I hides it
import pymupdf
args = sys.argv[1:]
clip = None
if "--clip" in args:
    i = args.index("--clip")
    clip = [float(v) for v in args[i + 1].split(",")]
    del args[i:i + 2]
doc = pymupdf.open(args[0])
dpi = int(args[2])
for p in args[3:]:
    page = doc[int(p) - 1]
    r = page.rect
    c = pymupdf.Rect(r.x0 + clip[0] * r.width, r.y0 + clip[1] * r.height, r.x0 + clip[2] * r.width, r.y0 + clip[3] * r.height) if clip else r
    pix = page.get_pixmap(dpi=dpi, clip=c)
    out = "%s_p%03d.png" % (args[1], int(p))
    pix.save(out)
    print(out, pix.width, pix.height)
