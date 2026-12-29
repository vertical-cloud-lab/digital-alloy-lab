#!/usr/bin/env python3
"""Extract per-page text of a PDF to a .txt (pages separated by '=== page N ===')."""
import sys, os
sys.path.append("/home/runner/.local/lib/python3.14/site-packages")  # -I drops the user site; add it back explicitly
import pymupdf
src, dst = sys.argv[1], sys.argv[2]
doc = pymupdf.open(src)
with open(dst, "w") as f:
    for i, p in enumerate(doc, 1):
        f.write(f"\n=== page {i} ===\n"); f.write(p.get_text())
print(os.path.basename(src), "pages:", len(doc))
