"""Narrow gaps between copper of one and the same net (this review's own code).

    python3 same_net_gaps.py DUMP.json

JLCPCB's capabilities page has a row "Same-net track spacing 0.25mm". For each layer and net with a pour: all the
net's copper is merged, then closed by half of each width in turn (grown and shrunk back). What the closing adds is
the area of gaps narrower than that width. Pieces under 0.002 mm2 are rounding at corners and are left out.
"""
import json
import sys

from shapely.ops import unary_union

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from copper import copper  # noqa: E402

cu = copper(json.load(open(sys.argv[1])))
WIDTHS = (0.10, 0.13, 0.15, 0.20, 0.25)
print(f"{'layer':7} {'net':6} " + " ".join(f"{'<' + format(w, '.2f'):>14}" for w in WIDTHS) + "   (pieces, total mm2)")
first = {}
for L in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"):
    for n in ("GND", "GND_H", "GND_L", "0V_F"):
        items = cu[L].get(n, [])
        if not items:
            continue
        u = unary_union([g for g, _, _ in items])
        cells = []
        for w in WIDTHS:
            closed = u.buffer(w / 2 - 0.0005, join_style=2).buffer(-(w / 2 - 0.0005), join_style=2)
            add = closed.difference(u)
            pieces = [p for p in (list(add.geoms) if hasattr(add, "geoms") else ([add] if not add.is_empty else [])) if p.area > 0.002]
            cells.append(f"{len(pieces):5d} {sum(p.area for p in pieces):8.3f}")
            if pieces and (L, n) not in first:
                big = max(pieces, key=lambda p: p.area)
                first[(L, n)] = (w, big.centroid.x, big.centroid.y, big.area)
        print(f"{L:7} {n:6} " + " ".join(cells))
print()
for (L, n), (w, x, y, a) in first.items():
    print(f"narrowest class found on {L} {n}: under {w:.2f}, largest piece {a:.3f} mm2 at ({x:.1f}, {y:.1f})")
