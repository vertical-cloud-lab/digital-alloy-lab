#!/usr/bin/env python3
"""List a footprint's graphics (silk, fab, courtyard) from the board file, in the footprint's own frame.

Usage: python3 fp_graphics.py <board.kicad_pcb> REF [REF ...] [--layers=F.SilkS,F.Fab,F.CrtYd]

KiCad stores a footprint's child items relative to the footprint's anchor in its unrotated frame (+y down),
so these numbers compare directly with the pad positions lx, ly in parts_table.md.
Prints, per layer: the bounding box of all graphics, and each line / circle / polygon.
"""
import re
import sys


def parse(text):
    """Minimal S-expression parser -> nested lists of strings."""
    tok = re.compile(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+')
    stack = [[]]
    for m in tok.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append([])
        elif t == ")":
            x = stack.pop()
            stack[-1].append(x)
        else:
            stack[-1].append(t[1:-1] if t.startswith('"') else t)
    return stack[0][0]


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def main():
    path = sys.argv[1]
    refs = [a for a in sys.argv[2:] if not a.startswith("--")]
    layers = ["F.SilkS", "F.Fab", "F.CrtYd"]
    for a in sys.argv[2:]:
        if a.startswith("--layers="):
            layers = a.split("=", 1)[1].split(",")
    root = parse(open(path).read())
    for fp in find(root, "footprint"):
        ref = None
        for prop in find(fp, "property"):
            if prop[1] == "Reference":
                ref = prop[2]
        if ref not in refs:
            continue
        print("== %s  %s  at %s" % (ref, fp[1], find(fp, "at")[0][1:]))
        for layer in layers:
            xs, ys, items = [], [], []
            for kind in ("fp_line", "fp_rect", "fp_circle", "fp_poly", "fp_arc"):
                for g in find(fp, kind):
                    lay = find(g, "layer")
                    if not lay or lay[0][1] != layer:
                        continue
                    pts = []
                    for k in ("start", "end", "center", "mid"):
                        for p in find(g, k):
                            pts.append((float(p[1]), float(p[2])))
                    for pl in find(g, "pts"):
                        for p in find(pl, "xy"):
                            pts.append((float(p[1]), float(p[2])))
                    for x, y in pts:
                        xs.append(x)
                        ys.append(y)
                    items.append("%s %s" % (kind, " ".join("(%.3f,%.3f)" % p for p in pts)))
            if xs:
                print("  %s bbox x[%.3f, %.3f] y[%.3f, %.3f]" % (layer, min(xs), max(xs), min(ys), max(ys)))
                for it in items:
                    print("     " + it)


if __name__ == "__main__":
    main()
