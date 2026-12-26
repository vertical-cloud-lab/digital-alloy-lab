#!/usr/bin/env python3
"""Dump JLCPCB/EasyEDA library symbol pins and footprint pads for cached C-numbers.
Units in the EasyEDA file are 10 mil; converted to mm here. Pad coordinates are given relative to the
footprint origin (head.x, head.y) and with +y DOWN (same sense as KiCad)."""
import json, sys
CACHE = "/tmp/r5/cache"
U = 0.254
for c in sys.argv[1:]:
    try:
        r = json.load(open(f"{CACHE}/easyeda_{c}.json"))["result"]
    except Exception as e:
        print(c, "no easyeda data", repr(e)[:80]); continue
    print("=====", c, r.get("title"), "| symbol pkg:", r["dataStr"]["head"]["c_para"].get("package"))
    pins = []
    for s in r["dataStr"]["shape"]:
        if s.startswith("P~"):
            segs = s.split("^^")
            f = segs[0].split("~")
            num = f[3]
            name = segs[3].split("~")[4] if len(segs) > 3 else "?"
            numtxt = segs[4].split("~")[4] if len(segs) > 4 else "?"
            pins.append((numtxt, name, num))
    def key(t):
        try: return (0, int(t[0]))
        except: return (1, t[0])
    print(" symbol pins (number: name):", "; ".join(f"{n}:{nm}" for n, nm, _ in sorted(pins, key=key)))
    pd = r.get("packageDetail")
    if not pd: print(" no package"); continue
    h = pd["dataStr"]["head"]; ox, oy = float(h["x"]), float(h["y"])
    print(" footprint:", pd["title"], "| origin", ox, oy)
    for s in pd["dataStr"]["shape"]:
        f = s.split("~")
        if f[0] == "PAD":
            shape, x, y, w, hgt, layer, net, num, hole_r = f[1], float(f[2]), float(f[3]), float(f[4]), float(f[5]), f[6], f[7], f[8], float(f[9] or 0)
            rot = f[11] if len(f) > 11 else ""
            slot = f[13] if len(f) > 13 else ""
            print(f"   PAD {num:>4} {shape:8} x={(x-ox)*U:8.3f} y={(y-oy)*U:8.3f} w={w*U:6.3f} h={hgt*U:6.3f} hole_d={2*hole_r*U:5.3f} rot={rot} slotlen={float(slot or 0)*U:.3f} layer={layer}")
        elif f[0] in ("HOLE",):
            print(f"   HOLE x={(float(f[1])-ox)*U:8.3f} y={(float(f[2])-oy)*U:8.3f} d={2*float(f[3])*U:.3f}")
