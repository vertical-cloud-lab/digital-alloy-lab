import sys, pcbnew
MM=1e6
b=pcbnew.LoadBoard(sys.argv[1])
segs=[t for t in b.GetTracks() if t.Type()!=pcbnew.PCB_VIA_T and t.GetNetname()=="XY_SYNC" and t.GetLayer()==pcbnew.F_Cu and 102<min(t.GetStart().x,t.GetEnd().x)/MM<110 and max(t.GetStart().y,t.GetEnd().y)/MM<10]
print("segments", [((s.GetStart().x/MM,s.GetStart().y/MM),(s.GetEnd().x/MM,s.GetEnd().y/MM)) for s in segs])
rows=[]
for s in segs:
    sh=s.GetEffectiveShape(pcbnew.F_Cu)
    for t in b.GetTracks():
        if t.GetNetname()=="XY_SYNC": continue
        if not t.IsOnLayer(pcbnew.F_Cu): continue
        d=sh.GetClearance(t.GetEffectiveShape(pcbnew.F_Cu))/MM
        if d<1.2: rows.append((round(d,3), t.GetClass(), t.GetNetname(), round(t.GetStart().x/MM,2), round(t.GetStart().y/MM,2), round(t.GetEnd().x/MM,2), round(t.GetEnd().y/MM,2)))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.IsOnLayer(pcbnew.F_Cu) and p.GetNetname()!="XY_SYNC":
                d=sh.GetClearance(p.GetEffectiveShape(pcbnew.F_Cu))/MM
                if d<1.5: rows.append((round(d,3), "pad", fp.GetReference()+"."+p.GetNumber(), p.GetNetname()))
    for z in b.Zones():
        if z.GetIsRuleArea() or not z.IsOnLayer(pcbnew.F_Cu): continue
print(sorted(set(rows))[:12])
# plane under the jog: In1 fill contains the points along y=9.4 ?
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for lay in (pcbnew.In1_Cu,):
        if z.IsOnLayer(lay) and z.GetNetname()=="GND":
            f=z.GetFilledPolysList(lay)
            pts=[(x/10, 9.4) for x in range(1029, 1092, 3)]+[(103.2,8.9),(108.8,8.9)]
            miss=[p for p in pts if not f.Contains(pcbnew.VECTOR2I(int(p[0]*MM), int(p[1]*MM)))]
            print("In1 GND plane under the reroute: sample points", len(pts), "not over copper:", miss)
# silk near MH pads: any silk text within washer radius 3.5mm of MH centers
for fp in b.GetFootprints():
    if fp.GetReference().startswith("MH"):
        c=fp.GetPosition()
        hits=[]
        for g in b.GetDrawings():
            if g.GetClass()=="PCB_TEXT" and g.GetLayer()==pcbnew.F_SilkS:
                bb=g.GetBoundingBox()
                dx=max(bb.GetLeft()-c.x,0,c.x-bb.GetRight()); dy=max(bb.GetTop()-c.y,0,c.y-bb.GetBottom())
                d=(dx*dx+dy*dy)**0.5/MM
                if d<4.5: hits.append((round(d,2), g.GetText()))
        for f2 in b.GetFootprints():
            for fld in f2.GetFields():
                if fld.IsVisible() and fld.GetLayer()==pcbnew.F_SilkS:
                    bb=fld.GetBoundingBox()
                    dx=max(bb.GetLeft()-c.x,0,c.x-bb.GetRight()); dy=max(bb.GetTop()-c.y,0,c.y-bb.GetBottom())
                    d=(dx*dx+dy*dy)**0.5/MM
                    if d<4.5: hits.append((round(d,2), fld.GetText()))
        print(fp.GetReference(), "silk text boxes within 4.5 mm of center (pad radius 3.2):", sorted(hits))
