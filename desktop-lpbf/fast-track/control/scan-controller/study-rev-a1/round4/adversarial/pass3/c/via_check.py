import pcbnew, re, sys, collections
sys.path.insert(0,'/tmp/pass3/c')
from paste_check_lib import parse_flashes
SA = sys.argv[1]
b = pcbnew.LoadBoard(SA + '/round4/scan-controller.kicad_pcb')
vias = [t for t in b.GetTracks() if t.GetClass() in ('PCB_VIA',)]
print('vias', len(vias), collections.Counter(round(pcbnew.ToMM(v.GetDrillValue()),3) for v in vias), collections.Counter(round(pcbnew.ToMM(v.GetWidth(pcbnew.F_Cu)),3) for v in vias))
# tenting flags
print('tent', collections.Counter((v.IsTented(pcbnew.F_Mask), v.IsTented(pcbnew.B_Mask)) for v in vias))
for layer in ('F_Mask.gts','B_Mask.gbs'):
    fl = parse_flashes('/tmp/pass3/c/zip/scan-controller-'+layer)
    pts = {(round(x,3), round(y,3)) for d,x,y in fl}
    n = 0
    for v in vias:
        p = v.GetPosition(); key = (round(pcbnew.ToMM(p.x),3), round(pcbnew.ToMM(p.y),3))
        if key in pts: n += 1
    print(layer, 'flashes', len(fl), 'flashes at via centers', n)
# vias in SMD pads (any part, including DNP and test points), using hole edge
hits = []
for v in vias:
    p = v.GetPosition(); r = v.GetDrillValue()//2
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            if pd.GetAttribute() != pcbnew.PAD_ATTRIB_SMD: continue
            if not (pd.IsOnLayer(pcbnew.F_Cu) or pd.IsOnLayer(pcbnew.B_Cu)): continue
            if pd.HitTest(p, r):
                hits.append((fp.GetReference(), pd.GetNumber(), pcbnew.ToMM(p.x), pcbnew.ToMM(p.y), fp.IsDNP()))
print('vias touching SMD pads (hole radius):', len(hits))
for h in hits: print('  ', h)
# min track width
tw = collections.Counter(round(pcbnew.ToMM(t.GetWidth()),3) for t in b.GetTracks() if t.GetClass()=='PCB_TRACK')
print('track widths', sorted(tw.items()))
