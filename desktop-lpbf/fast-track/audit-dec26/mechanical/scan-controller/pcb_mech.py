"""Outline (Edge.Cuts bounding box), mounting holes and connector footprints' positions from .kicad_pcb files."""
import re, sys, json
def parse(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    # footprints: (footprint "lib:name" ... (at x y [rot]) ... (property "Reference" "J1"
    fps = []
    for m in re.finditer(r'\(footprint\s+"([^"]+)"', t):
        start = m.start()
        # find the block end by paren matching
        depth = 0; i = start
        while True:
            c = t[i]
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    break
            i += 1
        blk = t[start:i + 1]
        at = re.search(r'\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+([-\d.]+))?\)', blk)
        ref = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', blk) or re.search(r'\(fp_text\s+reference\s+"?([^"\s)]+)', blk)
        fps.append({"lib": m.group(1), "ref": ref.group(1) if ref else "?", "x": float(at.group(1)), "y": float(at.group(2)),
                    "rot": float(at.group(3) or 0)})
    xs, ys = [], []
    for m in re.finditer(r'\(gr_(line|arc|rect|circle)\s(.*?)\(layer\s+"Edge\.Cuts"\)', t, re.S):
        for p in re.finditer(r'\((?:start|end|mid|center)\s+([-\d.]+)\s+([-\d.]+)\)', m.group(2)):
            xs.append(float(p.group(1))); ys.append(float(p.group(2)))
    bb = [min(xs), min(ys), max(xs), max(ys)] if xs else None
    keep = [f for f in fps if f["ref"].startswith(("J", "H", "MH", "SW", "U1")) or "MountingHole" in f["lib"] or "Pico" in f["lib"]]
    return {"edge_bbox": bb, "parts": sorted(keep, key=lambda f: f["ref"])}
out = {p: parse(p) for p in sys.argv[1:]}
print(json.dumps(out, indent=0))
