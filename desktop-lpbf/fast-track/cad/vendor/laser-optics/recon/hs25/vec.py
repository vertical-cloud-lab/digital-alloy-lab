"""Circles in a PDF page's vector paths (PyMuPDF): runs of Bezier segments that close on themselves, returned as
(center x, center y, mean radius, line width, filled, number of segments) in points, inside a region (x0, y0, x1, y1).

    python vec.py sheet.pdf <page index> x0 y0 x1 y1
"""
import math
import sys
import warnings

try:
    import pymupdf as fitz
except ImportError:            # PyMuPDF before 1.24.3
    import fitz

warnings.filterwarnings("ignore")


def circles(page, reg):
    x0, y0, x1, y1 = reg
    out = []
    for d in page.get_drawings():
        its = d["items"]
        i = 0
        while i < len(its):
            if its[i][0] == "c":
                j = i
                while j < len(its) and its[j][0] == "c":
                    j += 1
                run = its[i:j]
                k = 0                                   # split the run into closed loops
                while k < len(run):
                    start = run[k][1]
                    m = k
                    while m < len(run):
                        if abs(run[m][4] - start) < 0.05 and m > k:
                            m += 1
                            break
                        m += 1
                    loop = run[k:m]
                    if len(loop) >= 4 and abs(loop[-1][4] - start) < 0.05:
                        P = [seg[1] for seg in loop]
                        cx = sum(p.x for p in P) / len(P)
                        cy = sum(p.y for p in P) / len(P)
                        r = sum(math.hypot(p.x - cx, p.y - cy) for p in P) / len(P)
                        if x0 <= cx <= x1 and y0 <= cy <= y1:
                            out.append((round(cx, 3), round(cy, 3), round(r, 3), d.get("width"),
                                        d.get("fill") is not None, len(loop)))
                    k = m
                i = j
            else:
                i += 1
    return out


if __name__ == "__main__":
    doc = fitz.open(sys.argv[1])
    pg = doc[int(sys.argv[2])]
    reg = tuple(float(v) for v in sys.argv[3:7])
    seen = set()
    for c in sorted(circles(pg, reg), key=lambda t: (t[1], t[0])):
        key = (round(c[0], 1), round(c[1], 1), round(c[2], 1))
        if key not in seen:
            seen.add(key)
            print(c)
