import sys, pcbnew
MM=1e-6
def boxes(path):
    b=pcbnew.LoadBoard(path); out=[]
    for fp in b.GetFootprints():
        r=fp.Reference()
        if r.IsVisible() and r.GetLayer()==pcbnew.F_SilkS:
            bb=r.GetBoundingBox(); out.append(("ref "+fp.GetReference(),(bb.GetLeft()*MM,bb.GetTop()*MM,bb.GetRight()*MM,bb.GetBottom()*MM)))
        for it in fp.GraphicalItems():
            if it.GetClass() in ("PCB_TEXT",) and it.GetLayer()==pcbnew.F_SilkS and it.IsVisible():
                bb=it.GetBoundingBox(); out.append(("fptext %s %s"%(fp.GetReference(),it.GetText()),(bb.GetLeft()*MM,bb.GetTop()*MM,bb.GetRight()*MM,bb.GetBottom()*MM)))
    for d in b.GetDrawings():
        if d.GetClass() in ("PCB_TEXT","PCB_TEXTBOX") and d.GetLayer()==pcbnew.F_SilkS:
            bb=d.GetBoundingBox(); out.append(("text "+d.GetText().replace("\n"," ")[:30],(bb.GetLeft()*MM,bb.GetTop()*MM,bb.GetRight()*MM,bb.GetBottom()*MM)))
    return out
def pairs(bx):
    s=set()
    for i in range(len(bx)):
        for j in range(i+1,len(bx)):
            a=bx[i][1]; c=bx[j][1]
            if a[0]<c[2] and c[0]<a[2] and a[1]<c[3] and c[1]<a[3]:
                s.add(tuple(sorted((bx[i][0],bx[j][0]))))
    return s
a=pairs(boxes(sys.argv[1])); c=pairs(boxes(sys.argv[2]))
print("pairs r4",len(a),"r6",len(c)); print("only r6:",sorted(c-a)); print("only r4:",sorted(a-c))
