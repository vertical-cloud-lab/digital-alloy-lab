import sys, pcbnew
MM=1e6
b=pcbnew.LoadBoard(sys.argv[1])
texts=[g for g in b.GetDrawings() if g.GetClass()=="PCB_TEXT" and g.GetLayer()==pcbnew.F_SilkS]
def bbd(bb, c, r=0):
    dx=max(bb.GetLeft()-c.x,0,c.x-bb.GetRight()); dy=max(bb.GetTop()-c.y,0,c.y-bb.GetBottom())
    return (dx*dx+dy*dy)**0.5/MM - r
norm=lambda s: s.replace("+","").replace("_","").replace(" ","").upper()
ok=0; bad=[]
for fp in b.GetFootprints():
    ref=fp.GetReference()
    if not ref.startswith("TP"): continue
    p=list(fp.Pads())[0]; c=p.GetPosition(); r=p.GetSize(pcbnew.F_Cu).x/2/MM
    rows=sorted((round(bbd(g.GetBoundingBox(), c, r),2), g.GetText()) for g in texts)
    if norm(rows[0][1])==norm(p.GetNetname()): ok+=1
    else: bad.append((ref,p.GetNetname(),rows[:2]))
print("test points whose nearest board text (box edge to pad edge) is their own net name:", ok, "of", ok+len(bad), bad)
# reference texts far from their own part
rows=[]
for fp in b.GetFootprints():
    f=fp.Reference()
    if not f.IsVisible() or f.GetLayer()!=pcbnew.F_SilkS: continue
    bb=f.GetBoundingBox()
    own=min(bbd(bb,p.GetPosition(),0) for p in fp.Pads())
    oth=min(((bbd(bb,p.GetPosition(),0), f2.GetReference()) for f2 in b.GetFootprints() if f2.GetReference()!=fp.GetReference() for p in f2.Pads()), default=(9,""))
    if own>2.4 and oth[0]<own: rows.append((round(own,2), fp.GetReference(), fp.GetValue(), "text at (%.1f, %.1f)"%(f.GetPosition().x/MM,f.GetPosition().y/MM), "nearest other part's pad: %s %.2f mm"%(oth[1],oth[0])))
print("reference texts more than 2.4 mm (box to own pad center) from their own part and nearer another part:", len(rows))
for r in sorted(rows, reverse=True)[:9]: print("  ", r)
