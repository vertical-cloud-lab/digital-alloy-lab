#!/usr/bin/env python3
"""Small PDF helper for reading data sheets kept outside the repository.

Usage (run with python3 -I; the user site-packages path that holds PyMuPDF is added by hand):
  pdftool.py text <pdf> [first_page [last_page]] [--max=N]   print the text of the pages (1-based)
  pdftool.py find <pdf> <regex>                              list pages whose text matches
  pdftool.py png  <pdf> <page> <out.png> [dpi] [x0 y0 x1 y1] render a page (or a clip, in fractions 0..1 of the page)
"""
import re
import sys

sys.path.append("/home/runner/.local/lib/python3.14/site-packages")
import pymupdf  # noqa: E402


def main():
    cmd, pdf = sys.argv[1], sys.argv[2]
    d = pymupdf.open(pdf)
    if cmd == "text":
        args = [a for a in sys.argv[3:] if not a.startswith("--")]
        mx = 100000
        for a in sys.argv[3:]:
            if a.startswith("--max="):
                mx = int(a[6:])
        a = int(args[0]) if args else 1
        b = int(args[1]) if len(args) > 1 else (a if args else len(d))
        print("##### %s pages=%d" % (pdf, len(d)))
        for i in range(a, min(b, len(d)) + 1):
            t = d[i - 1].get_text()
            print("--- page %d (%d chars)" % (i, len(t)))
            print(t[:mx])
    elif cmd == "find":
        rx = re.compile(sys.argv[3], re.I)
        for i, pg in enumerate(d):
            t = pg.get_text()
            hits = [m.group(0) for m in rx.finditer(t)]
            if hits:
                print("page %d: %d hits: %s" % (i + 1, len(hits), sorted(set(hits))[:8]))
    elif cmd == "png":
        page, out = int(sys.argv[3]), sys.argv[4]
        dpi = int(sys.argv[5]) if len(sys.argv) > 5 else 150
        pg = d[page - 1]
        clip = None
        if len(sys.argv) > 9:
            x0, y0, x1, y1 = [float(v) for v in sys.argv[6:10]]
            r = pg.rect
            clip = pymupdf.Rect(r.x0 + x0 * r.width, r.y0 + y0 * r.height, r.x0 + x1 * r.width, r.y0 + y1 * r.height)
        pix = pg.get_pixmap(dpi=dpi, clip=clip)
        pix.save(out)
        print(out, pix.width, pix.height)


if __name__ == "__main__":
    main()
