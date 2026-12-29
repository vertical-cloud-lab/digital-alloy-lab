#!/usr/bin/env python3
"""Does each footprint's courtyard (board file, via board.json) cover the part's largest outline?

Usage: python3 -I courtyard_body.py /path/to/board.json

OUT holds, per LCSC number, the largest outline read from the maker's package drawing (the numbers and
pages are in parts.json), in the footprint's own frame: x across the lead rows (lead tip to lead tip),
y along the body. The SOT-89 is not symmetric in x (leads on -x, tab on +x): its x limits are a
cautious envelope, lead tips at -2.60 (body 0.10 mm toward the leads, widest body 2.60, longest lead
1.20) and tab tip at +2.00 (the end of the tab pad; the maker's overall length is 4.35 at most).
Prints, per LCSC number, the courtyard in the footprint's frame and the smallest distance from the
largest outline to the courtyard line (positive = inside).
"""
import json, math, sys

OUT = {  # LCSC: (xmin, xmax, ymin, ymax) mm
    "C14996": (-2.65, 2.65, -1.40, 1.40),      # SMA: overall 5.30, body width 2.80
    "C113957": (-2.65, 2.65, -1.40, 1.40),
    "C113958": (-2.65, 2.65, -1.40, 1.40),
    "C135085": (-2.795, 2.795, -1.97, 1.97),   # SMB: overall 5.59, body width 3.94
    "C8598": (-1.925, 1.925, -0.85, 0.85),     # SOD-123: overall 3.85, body width 1.70
    "C81598": (-1.925, 1.925, -0.825, 0.825),  # SOD-123: overall 3.85, body width 1.65
    "C12624": (-0.85, 0.85, -0.45, 0.45),      # 0603 LED 1.6 x 0.8, tolerance +/-0.10
    "C2286": (-0.85, 0.85, -0.45, 0.45),
    "C2287": (-0.85, 0.85, -0.45, 0.45),
    "C32677": (-1.25, 1.25, -1.52, 1.52),      # SOT-23: span 2.50, body length 3.04
    "C8545": (-1.275, 1.275, -1.50, 1.50),     # span 2.55, length 3.00
    "C75547": (-1.25, 1.25, -1.50, 1.50),      # span 2.5, length 3.0
    "C11334": (-1.32, 1.32, -1.52, 1.52),      # span 2.64, length 3.04
    "C347258": (-2.60, 2.00, -2.30, 2.30),     # SOT-89: see the docstring; body length 4.60
    "C6186": (-3.645, 3.645, -3.355, 3.355),   # SOT-223: overall 7.29, body length 6.71
    "C524800": (-2.525, 2.525, -1.55, 1.55),   # VSSOP-8 (DGK): span 5.05, body 3.10
    "C79274": (-3.10, 3.10, -2.50, 2.50),      # SOIC-8: span 6.20, body length 5.00
    "C8963": (-3.00, 3.00, -2.45, 2.45),       # NSOIC8: E 6.00, D 4.90 (both BSC)
    "C99395": (-1.50, 1.50, -1.525, 1.525),    # SOT-23-5 (DBV): span 3.0, body length 3.05
    "C7666": (-1.50, 1.50, -1.525, 1.525),
    "C2859595": (-1.50, 1.50, -1.525, 1.525),
    "C22046": (-1.50, 1.50, -1.525, 1.525),    # SOT-23-6 (DBV)
    "C128412": (-1.50, 1.50, -1.525, 1.525),
    "C77273": (-1.60, 1.60, -1.05, 1.05),      # SOT765-1: HE 3.2, D 2.1
    "C98856": (-1.60, 1.60, -1.05, 1.05),      # DCU: span 3.20, body length 2.10
}

def main():
    b = json.load(open(sys.argv[1]))["parts"]
    rows = {}
    n = 0
    for ref, e in sorted(b.items()):
        c = e["fields"].get("LCSC", "")
        if c not in OUT or e.get("attrs", {}).get("dnp"):
            continue
        th = math.radians(e["rot"])
        x0, y0 = e["x"], e["y"]
        cx0, cy0, cx1, cy1 = e["courtyard"]
        pts = []
        for bx, by in ((cx0, cy0), (cx0, cy1), (cx1, cy0), (cx1, cy1)):
            dx, dy = bx - x0, by - y0
            pts.append((dx * math.cos(th) - dy * math.sin(th), dx * math.sin(th) + dy * math.cos(th)))
        lx0, lx1 = min(p[0] for p in pts), max(p[0] for p in pts)
        ly0, ly1 = min(p[1] for p in pts), max(p[1] for p in pts)
        xa, xb, ya, yb = OUT[c]
        m = min(xa - lx0, lx1 - xb, ya - ly0, ly1 - yb)
        n += 1
        r = rows.setdefault(c, {"fp": e["fpid"].split(":")[-1], "refs": [], "m": m,
                                "cy": (round(lx0, 3), round(lx1, 3), round(ly0, 3), round(ly1, 3))})
        r["refs"].append(ref)
        r["m"] = min(r["m"], m)
    print("fitted placements looked at:", n)
    for c, r in rows.items():
        cy = r["cy"]
        print(f"{c:9s} {r['fp']:26s} {len(r['refs']):2d} placed  courtyard x[{cy[0]}..{cy[1]}] y[{cy[2]}..{cy[3]}]"
              f"  smallest margin {r['m']:+.3f} mm")
    print("smallest margin overall: %+.3f mm" % min(r["m"] for r in rows.values()))

if __name__ == "__main__":
    main()
