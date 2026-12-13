import re, sys, collections
txt = open(sys.argv[1], encoding='latin-1').read()
ents = dict(re.findall(r'#(\d+)\s*=\s*([^;]*);', txt))
def nums(s): return [float(x) for x in re.findall(r'[-+]?\d*\.\d+(?:[Ee][-+]?\d+)?|[-+]?\d+(?:[Ee][-+]?\d+)?', s)]
res = collections.Counter()
for k, v in ents.items():
    m = re.match(r"\s*CYLINDRICAL_SURFACE\s*\(\s*'[^']*'\s*,\s*#(\d+)\s*,\s*([-+0-9.Ee]+)", v)
    if not m: continue
    r = float(m.group(2))
    if not (0.45 < r < 0.60): continue
    ax = ents[m.group(1)]
    refs = re.findall(r'#(\d+)', ax)
    pt = nums(re.sub(r"'[^']*'", '', ents[refs[0]]))
    d = nums(re.sub(r"'[^']*'", '', ents[refs[1]]))
    key = (round(r*2*25.4, 2), round(pt[0]*25.4, 1), round(pt[1]*25.4, 1), tuple(round(x, 2) for x in d))
    res[key] += 1
for k, c in sorted(res.items()): print('dia_mm %.2f  x %.1f y %.1f  axis %s  (%d faces)' % (k[0], k[1], k[2], k[3], c))
