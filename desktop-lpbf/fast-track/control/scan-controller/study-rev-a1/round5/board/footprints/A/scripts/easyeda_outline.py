#!/usr/bin/env python3
"""List the non-pad shapes (tracks, rects, circles, arcs, solid regions, SVG nodes) of a cached JLCPCB/EasyEDA
footprint, converted to mm relative to the footprint origin (+y down), grouped by layer, with a bounding box.
EasyEDA layer ids: 1 top copper, 3 top silk, 5 top paste, 7 top mask, 10 outline, 12 document, 13 top assembly,
15 mechanical, 99 component shape, 100 lead shape, 101 component marking."""
import json, os, re, sys
U = 0.254
for c in sys.argv[1:]:
    r = json.load(open(f"/tmp/r5/cache/easyeda_{c}.json"))["result"]
    pd = r["packageDetail"]; h = pd["dataStr"]["head"]; ox, oy = float(h["x"]), float(h["y"])
    print("=====", c, pd["title"])
    bb = {}
    def add(layer, xs, ys, what):
        b = bb.setdefault(layer, [1e9, 1e9, -1e9, -1e9, []])
        b[0] = min(b[0], *xs); b[1] = min(b[1], *ys); b[2] = max(b[2], *xs); b[3] = max(b[3], *ys); b[4].append(what)
    for s in pd["dataStr"]["shape"]:
        f = s.split("~")
        t = f[0]
        try:
            if t == "TRACK":
                layer = f[2]; pts = [float(v) for v in f[4].split()]
                xs = [(v - ox) * U for v in pts[0::2]]; ys = [(v - oy) * U for v in pts[1::2]]
                add(layer, xs, ys, "track " + " ".join(f"({x:.2f},{y:.2f})" for x, y in zip(xs, ys)))
            elif t == "RECT":
                x, y, w, hh, layer = float(f[1]), float(f[2]), float(f[3]), float(f[4]), f[5]
                add(layer, [(x - ox) * U, (x + w - ox) * U], [(y - oy) * U, (y + hh - oy) * U], f"rect ({(x-ox)*U:.2f},{(y-oy)*U:.2f}) w={w*U:.2f} h={hh*U:.2f}")
            elif t == "CIRCLE":
                x, y, rr, layer = float(f[1]), float(f[2]), float(f[3]), f[5]
                add(layer, [(x - rr - ox) * U, (x + rr - ox) * U], [(y - rr - oy) * U, (y + rr - oy) * U], f"circle c=({(x-ox)*U:.2f},{(y-oy)*U:.2f}) r={rr*U:.2f}")
            elif t == "SOLIDREGION":
                layer = f[1]; nums = [float(v) for v in re.findall(r"-?\d+\.?\d*", f[3])]
                xs = [(v - ox) * U for v in nums[0::2]]; ys = [(v - oy) * U for v in nums[1::2]]
                add(layer, xs, ys, f"solidregion n={len(xs)} x {min(xs):.2f}..{max(xs):.2f} y {min(ys):.2f}..{max(ys):.2f}")
            elif t == "ARC":
                layer = f[2]; nums = [float(v) for v in re.findall(r"-?\d+\.?\d*", f[4])]
                add(layer, [(nums[0] - ox) * U, (nums[-2] - ox) * U], [(nums[1] - oy) * U, (nums[-1] - oy) * U], "arc " + f[4][:60])
            elif t == "TEXT":
                print(f"   TEXT layer {f[7] if len(f)>7 else '?'} '{f[10] if len(f)>10 else ''}' at ({(float(f[2])-ox)*U:.2f},{(float(f[3])-oy)*U:.2f})")
            elif t == "SVGNODE":
                j = json.loads(s[len("SVGNODE~"):])
                a = j.get("attrs", {})
                print(f"   SVGNODE layer {a.get('layerid')} title={a.get('title')} c_origin={a.get('c_origin')} z={a.get('z')} c_rotation={a.get('c_rotation')} c_width={a.get('c_width')} c_height={a.get('c_height')}")
        except Exception as e:
            print("   ?", t, repr(e)[:80], s[:80])
    for layer, b in sorted(bb.items()):
        print(f"  layer {layer}: bbox x {b[0]:.2f}..{b[2]:.2f}  y {b[1]:.2f}..{b[3]:.2f}  ({len(b[4])} shapes)")
        for w in b[4][:int(sys.modules['os'].environ.get('NSHAPES', '6'))]:
            print("      ", w[:230])
