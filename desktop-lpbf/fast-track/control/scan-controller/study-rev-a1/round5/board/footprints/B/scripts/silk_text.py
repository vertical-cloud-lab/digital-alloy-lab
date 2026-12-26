import sys, re, json
pcb = open(sys.argv[1], encoding="utf-8").read()
b = json.load(open("/tmp/r5/board.json"))
# board-level gr_text items
out = []
for m in re.finditer(r'\(gr_text\s+"((?:[^"\\]|\\.)*)"\s*(?:\(locked [a-z]+\)\s*)?\(at ([-0-9.]+) ([-0-9.]+)(?: ([-0-9.]+))?\)\s*\(layer "([^"]+)"', pcb):
    out.append((m.group(5), float(m.group(2)), float(m.group(3)), m.group(1)))
print("gr_text count:", len(out))
for ref in sys.argv[2:]:
    p = b["parts"][ref]
    print("==", ref, "at", p["x"], p["y"], "rot", p["rot"])
    for lay, x, y, t in sorted(out, key=lambda r: (r[1]-p["x"])**2 + (r[2]-p["y"])**2)[:14]:
        print("   %-8s (%.2f, %.2f) d=%.1f  %r" % (lay, x, y, ((x-p["x"])**2+(y-p["y"])**2)**0.5, t))
