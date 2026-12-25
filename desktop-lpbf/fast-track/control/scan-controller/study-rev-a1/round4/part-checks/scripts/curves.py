#!/usr/bin/env python3
"""curves.py <pdf> <page> : list vector paths on a page (bounding box, item count), to find plot frames and curves."""
import sys
sys.path.append("/home/runner/.local/lib/python3.14/site-packages")  # pip --user; -I hides it
import pymupdf
doc = pymupdf.open(sys.argv[1])
page = doc[int(sys.argv[2]) - 1]
print("page", page.rect)
for i, d in enumerate(page.get_drawings()):
    r = d["rect"]
    kinds = "".join(it[0] for it in d["items"])
    if r.width > 40 or r.height > 40:
        print(i, "rect (%.1f %.1f %.1f %.1f)" % (r.x0, r.y0, r.x1, r.y1), "w %.1f h %.1f" % (r.width, r.height), "n", len(d["items"]), kinds[:30], "width", d.get("width"), "color", d.get("color"))
