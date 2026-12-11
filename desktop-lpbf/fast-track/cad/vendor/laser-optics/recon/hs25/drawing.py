"""Read the hurrySCAN 25's holes off SCANLAB's sheets' vector paths and check them against lo_parts.py's tables.

Both sheets draw the beam-entrance side and the bottom at 0.66 pt per mm. The entrance view is measured from the beam
entrance's center (the input axis: b up, c toward the +y side, which is to the left on the sheet); the bottom view from
the objective's center (x toward the far face, y toward +y). Each table row is matched to the nearest drawn circle of
its diameter; the script prints each deviation and the largest. The 2003 sheet's entrance view is read the same way
as a cross-check. The outline numbers (206.9 x 140 x 180, 57.15, 29.88, 50 + 29.88 = 79.88 to the -y side) are
printed dimensions; the objective plate (R65, 4.6 below the bottom face) is read off the sheets' side outlines.

    python drawing.py            # the sheets from sources.py, in /tmp/hs25-src/wayback (HS25_WB to change)
"""
import math
import sys
import warnings

try:
    import pymupdf as fitz
except ImportError:            # PyMuPDF before 1.24.3
    import fitz

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import WB  # noqa: E402
from vec import circles  # noqa: E402

warnings.filterwarnings("ignore")
S = 0.66                                                    # pt per mm on both sheets
# entrance face, (b, c, drawn diameter) from the input axis: lo_parts.HS25_ENTRANCE and HS25_HEADS, the D-subs' jack
# screw holes (drawing.py's own: the column at c 59.0, i.e. y +29.12), and the entrance (Ø35 H7; M39 x 1 drawn Ø38)
ENT = ([(bb, cc, 3.3) for bb in (-13.0, 13.0) for cc in (-25.0, 25.0)] + [(0.0, cc, 4.0) for cc in (-25.0, 25.0)]
       + [(34.93, 57.15, 5.0), (34.93, -38.1, 5.0), (119.93, -38.1, 5.0), (0.0, 57.15, 6.0), (0.0, -38.1, 6.0)]
       + [(zz - 30.0, yy + 29.88, 9.0) for yy, zz in ((52.62, 72.5), (53.12, 173.0), (-9.88, 72.5), (-61.38, 72.5),
                                                       (-72.88, 173.0))]
       + [(141.5, 59.0, 3.5), (94.5, 59.0, 3.5), (83.4, 59.0, 3.5), (58.4, 59.0, 3.5), (0.0, 0.0, 35.0),
          (0.0, 0.0, 38.0)])
# bottom face, (x, y, drawn diameter): lo_parts.HS25_BOTTOM, the objective plate's 4 screws on R60 and the M85 bore
BOT = ([(x, y, 5.0) for x, y in ((36.0, -72.0), (-36.0, -72.0), (72.0, -36.0), (72.0, 36.0), (132.0, -36.0),
                                 (132.0, 36.0))]
       + [(x, y, 6.0) for x, y in ((21.0, -72.0), (-21.0, -72.0), (72.0, -21.0), (72.0, 21.0))]
       + [(x, y, 9.0) for x, y in ((144.95, -71.88), (77.35, -71.88), (-49.15, -71.88), (144.95, -9.88),
                                   (144.95, 52.12), (77.35, 52.12), (-49.15, 52.12))]
       + [(sx * 37.5, sy * 46.84, 3.3) for sx in (-1, 1) for sy in (-1, 1)] + [(0.0, 0.0, 84.0), (0.0, 0.0, 86.0)])
SHEETS = (("06_hurrySCAN25_e_2002.pdf", "2002 entrance", (225, 255, 365, 440), (299.109, 385.947), "ent"),
          ("06_hurrySCAN25_e_2002.pdf", "2002 bottom", (380, 255, 525, 450), (458.733, 370.618), "bot"),
          ("hurrySCAN20_hurrySCAN25_EN_2003.pdf", "2003 entrance", (560, 330, 700, 500), (626.784, 438.486), "ent"))


def read(page, reg, origin, kind):
    out = []
    for x, y, r, *_ in circles(page, reg):
        d = 2 * r / S
        if kind == "ent":
            out.append((-(y - origin[1]) / S, -(x - origin[0]) / S, d))      # (b, c, d)
        else:
            out.append(((origin[1] - y) / S, (x - origin[0]) / S, d))        # (x, y, d)
    return out


if __name__ == "__main__":
    worst = 0.0
    for fname, what, reg, origin, kind in SHEETS:
        drawn = read(fitz.open(WB / fname)[1], reg, origin, kind)
        print(f"{what} view: {len(drawn)} circles")
        dev = []
        for u, v, d in (ENT if kind == "ent" else BOT):
            near = [(math.hypot(p - u, q - v), p, q, dd) for p, q, dd in drawn if abs(dd - d) < 0.1]
            if not near:
                print(f"   ({u:7.2f}, {v:7.2f}) Ø{d:4.1f}: not drawn")
                continue
            e, p, q, dd = min(near)
            dev.append(e)
            print(f"   ({u:7.2f}, {v:7.2f}) Ø{d:4.1f}: drawn ({p:8.3f}, {q:8.3f}) Ø{dd:6.3f}, off {e:.3f}")
        print(f"   largest deviation {max(dev):.3f} mm over {len(dev)} features")
        worst = max(worst, max(dev))
    print(f"all sheets: largest deviation {worst:.3f} mm")
