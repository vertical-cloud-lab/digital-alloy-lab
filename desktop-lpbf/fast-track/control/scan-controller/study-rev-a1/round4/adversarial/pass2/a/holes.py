import sys, re, collections, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); drl = sys.argv[2]
mm = pcbnew.ToMM
bh = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.HasHole():
            d = p.GetDrillSize()
            bh.append((round(mm(p.GetPosition().x),3), round(-mm(p.GetPosition().y),3), round(mm(d.x),3), round(mm(d.y),3), p.GetAttribute(), fp.GetReference(), p.GetNumber(), p.GetNetname()))
vias = []
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        vias.append((round(mm(t.GetPosition().x),3), round(-mm(t.GetPosition().y),3), round(mm(t.GetDrillValue()),3)))
print('board: pad holes', len(bh), 'vias', len(vias), 'via drills', collections.Counter(v[2] for v in vias))
att = {pcbnew.PAD_ATTRIB_PTH: 'PTH', pcbnew.PAD_ATTRIB_NPTH: 'NPTH'}
c = collections.Counter((att.get(h[4], h[4]), h[2], h[3], h[5][:2]) for h in bh)
for k, v in sorted(c.items(), key=str): print('  ', k, v)
# parse drill
tools = {}; cur = None; hits = []
for line in open(drl):
    line = line.strip()
    m = re.match(r'^T(\d+)C([\d.]+)$', line)
    if m: tools[m.group(1)] = float(m.group(2)); continue
    m = re.match(r'^T(\d+)$', line)
    if m: cur = m.group(1); continue
    m = re.match(r'^X(-?[\d.]+)Y(-?[\d.]+)(?:G85X(-?[\d.]+)Y(-?[\d.]+))?$', line)
    if m: hits.append((float(m.group(1)), float(m.group(2)), tools[cur], m.group(3) is not None))
print('drill file hits', len(hits), collections.Counter((h[2], h[3]) for h in hits))
# match
from math import hypot
allb = [(h[0], h[1], h[2]) for h in bh if h[4] == pcbnew.PAD_ATTRIB_PTH] + vias
miss = [h for h in allb if not any(abs(h[0]-d[0]) < 0.01 and abs(h[1]-d[1]) < 0.01 and abs(min(h[2], 99)-d[2]) < 0.011 for d in hits)]
extra = [d for d in hits if not any(abs(h[0]-d[0]) < 0.01 and abs(h[1]-d[1]) < 0.01 for h in allb)]
print('board PTH holes missing from drill:', len(miss), miss[:10]); print('drill hits not on board:', len(extra), extra[:10])
for h in bh:
    if h[5].startswith('MH') or h[4] != pcbnew.PAD_ATTRIB_PTH or h[2] != h[3]: print('  hole', h)
