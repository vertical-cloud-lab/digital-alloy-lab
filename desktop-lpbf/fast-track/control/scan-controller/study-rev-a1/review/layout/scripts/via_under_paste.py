#!/usr/bin/env python3
"""Via holes under or beside a solder-paste aperture.

    via_under_paste.py name=<dump.json> ... <out.json>

The via checks elsewhere measure from the copper pads. Some footprints print paste beyond the pad: the Pico module's
castellation pads are 3.2 x 1.6 mm with a separate paste aperture of 3.8 x 2.2 mm over each. This takes every
aperture on the paste layers (paste-only ones included), as the pad's bounding box, and gives the distance from each
via hole to the nearest one.
The bounding box makes a pad with rounded corners look up to 0.06 mm closer than it is to a via off its corner, so
the count within 0.20 mm is an upper bound (KiCad's rule engine, with true pad shapes, gives the exact one).
"""
import json
import sys
from collections import Counter

from shapely.geometry import Point, box


def paste_apertures(board):
    out = []
    for fp in board["footprints"]:
        for pad in fp["pads"]:
            if "F.Paste" in pad["layers"] or "B.Paste" in pad["layers"]:
                out.append((fp["ref"], pad["num"], box(*pad["bbox"]), "F.Cu" in pad["layers"] or "B.Cu" in pad["layers"]))
    return out


def measure(board):
    apertures = paste_apertures(board)
    rows = []
    for via in board["vias"]:
        x, y = via["pos"]
        hole = Point(x, y).buffer(via["drill"] / 2, 64)
        best = None
        for ref, num, shape, has_copper in apertures:
            if abs(shape.centroid.x - x) > 6 or abs(shape.centroid.y - y) > 6:
                continue
            dist = shape.distance(hole)
            if best is None or dist < best[0]:
                best = (dist, ref, num, has_copper)
        if best:
            rows.append({"gap_mm": round(best[0], 3), "part": best[1], "pad": best[2],
                         "aperture_is_paste_only": not best[3], "net": via["net"],
                         "at": [round(x, 3), round(y, 3)], "drill": via["drill"]})
    rows.sort(key=lambda r: (r["gap_mm"], r["part"], r["pad"]))
    under = [r for r in rows if r["gap_mm"] == 0]
    near = [r for r in rows if 0 < r["gap_mm"] < 0.20]
    return {"paste_apertures": len(apertures), "paste_only_apertures": sum(1 for a in apertures if not a[3]),
            "vias": len(board["vias"]),
            "holes_under_paste": len(under), "holes_under_paste_by_part": dict(Counter(r["part"] for r in under)),
            "holes_within_0.10": sum(1 for r in rows if 0 < r["gap_mm"] < 0.10),
            "holes_within_0.20": len(near), "of_those_at_a_paste_only_aperture": sum(1 for r in near if r["aperture_is_paste_only"]),
            "closest_not_under": near[:30], "under": under if len(under) <= 10 else under[:10]}


def main():
    *boards, out = sys.argv[1:]
    result = {}
    for item in boards:
        name, path = item.split("=", 1)
        result[name] = measure(json.load(open(path)))
        r = result[name]
        print(f"{name}: {r['holes_under_paste']} of {r['vias']} via holes under paste {r['holes_under_paste_by_part'] if r['holes_under_paste'] <= 10 else ''}; "
              f"{r['holes_within_0.10']} more within 0.10 mm; {r['holes_within_0.20']} within 0.20 mm, "
              f"{r['of_those_at_a_paste_only_aperture']} of them at a paste-only aperture")
    json.dump(result, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
