import re, sys, math, collections
txt = open(sys.argv[1]).read()
nets = dict((int(a), b) for a, b in re.findall(r'\(net (\d+) "([^"]*)"\)', txt[:200000]))
seg_re = re.compile(r'\(segment\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)\s+\(width ([\d.]+)\)\s+\(layer "([^"]+)"\)\s+\(net (\d+)\)')
via_re = re.compile(r'\(via\s+\(at ([-\d.]+) ([-\d.]+)\)\s+\(size ([\d.]+)\)\s+\(drill ([\d.]+)\)\s+\(layers "([^"]+)" "([^"]+)"\)(?:[^()]|\([^()]*\))*?\(net (\d+)\)')
L = collections.defaultdict(float); W = collections.defaultdict(set); LY = collections.defaultdict(lambda: collections.defaultdict(float))
for m in seg_re.finditer(txt):
    x1, y1, x2, y2, w, layer, n = m.groups()
    l = math.hypot(float(x2)-float(x1), float(y2)-float(y1))
    name = nets.get(int(n), n)
    L[name] += l; W[name].add(float(w)); LY[name][layer] += l
vias = collections.Counter(); vsz = collections.Counter()
for m in via_re.finditer(txt):
    vias[nets.get(int(m.group(7)), m.group(7))] += 1; vsz[(m.group(3), m.group(4))] += 1
print('segments nets:', len(L), ' vias:', sum(vias.values()), ' via sizes (pad, drill):', dict(vsz))
want = sys.argv[2].split(',')
for n in sorted(L, key=lambda k: -L[k]):
    if any(re.fullmatch(p, n) for p in want):
        print(f"{n:14s} len={L[n]:7.1f} mm widths={sorted(W[n])} vias={vias[n]} by layer: " + ', '.join(f"{k}:{v:.0f}" for k, v in LY[n].items()))
