import pcbnew, re, sys, collections
SA = sys.argv[1]
b = pcbnew.LoadBoard(SA + '/round4/scan-controller.kicad_pcb')
def parse_flashes(path):
    txt = open(path).read()
    fl = []
    cur = None
    x = y = 0
    for m in re.finditer(r'(%[^%]*%)|([^*%]*)\*', txt):
        tok = m.group(1) or m.group(2)
        if tok is None: continue
        tok = tok.strip()
        if tok.startswith('%'): continue
        md = re.fullmatch(r'D(\d+)', tok)
        if md and int(md.group(1)) >= 10: cur = int(md.group(1)); continue
        mc = re.match(r'(?:G0?1)?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+)?(?:J-?\d+)?D0?([123])$', tok)
        if mc:
            if mc.group(1) is not None: x = int(mc.group(1))
            if mc.group(2) is not None: y = int(mc.group(2))
            if mc.group(3) == '3': fl.append((cur, x/1e6, -y/1e6))
    return fl
fl = parse_flashes(sys.argv[2])
print('flashes', len(fl))
pads = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        pads.append((fp, p))
hits = collections.defaultdict(list)
orphan = []
for (d, x, y) in fl:
    pt = pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
    found = []
    for fp, p in pads:
        if not p.IsOnLayer(pcbnew.F_Cu): continue
        if p.HitTest(pt):
            found.append((fp.GetReference(), p.GetNumber()))
    if not found: orphan.append((d, x, y))
    for f in found: hits[f].append((d,x,y))
print('orphan flashes (no F.Cu pad under the center):', len(orphan))
for o in orphan[:20]: print('  ', o)
# Every SMD pad on F.Cu: paste present?
dnp_with = []; fitted_without = []
for fp, p in pads:
    if p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or not p.IsOnLayer(pcbnew.F_Cu): continue
    key = (fp.GetReference(), p.GetNumber())
    has = key in hits
    if fp.IsDNP() and has: dnp_with.append(key)
    if not fp.IsDNP() and not has and not fp.IsExcludedFromPosFiles(): fitted_without.append(key)
print('DNP pads with paste:', dnp_with)
print('fitted SMD pads without paste flash over them:', fitted_without)
