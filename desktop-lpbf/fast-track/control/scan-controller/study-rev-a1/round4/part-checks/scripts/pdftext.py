#!/usr/bin/env python3
"""pdftext.py <pdf> <out dir>: one text file per page (p001.txt ...), plus meta.txt. Run with python3 -I."""
import sys
sys.path.append("/home/runner/.local/lib/python3.14/site-packages")  # pip --user; -I hides it
import pymupdf
doc = pymupdf.open(sys.argv[1])
out = sys.argv[2]
import os
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "meta.txt"), "w") as f:
    f.write("pages %d\n" % len(doc))
    for k, v in (doc.metadata or {}).items():
        f.write("%s: %s\n" % (k, v))
for i, page in enumerate(doc, start=1):
    with open(os.path.join(out, "p%03d.txt" % i), "w") as f:
        f.write(page.get_text("text"))
print(sys.argv[1], len(doc), "pages")
