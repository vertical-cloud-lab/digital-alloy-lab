#!/usr/bin/env python3
"""Render PDF pages to PNG: pdf_png.py in.pdf outprefix dpi page [page...] ; optional clip via env CLIP=x0,y0,x1,y1 (fractions)."""
import sys, os
sys.path.append("/home/runner/.local/lib/python3.14/site-packages")  # -I drops the user site; add it back explicitly
import pymupdf
src, pre, dpi = sys.argv[1], sys.argv[2], int(sys.argv[3])
doc = pymupdf.open(src)
clip = os.environ.get("CLIP")
for a in sys.argv[4:]:
    n = int(a); p = doc[n-1]
    r = p.rect
    c = None
    if clip:
        x0, y0, x1, y1 = [float(v) for v in clip.split(",")]
        c = pymupdf.Rect(r.x0 + x0*r.width, r.y0 + y0*r.height, r.x0 + x1*r.width, r.y0 + y1*r.height)
    pix = p.get_pixmap(dpi=dpi, clip=c)
    out = f"{pre}_p{n}.png"; pix.save(out); print(out, pix.width, pix.height)
