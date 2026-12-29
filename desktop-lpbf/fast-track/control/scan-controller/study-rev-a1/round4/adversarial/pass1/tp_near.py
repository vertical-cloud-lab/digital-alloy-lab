import sys, pcbnew
MM=1e6
b=pcbnew.LoadBoard(sys.argv[1])
texts=[g for g in b.GetDrawings() if g.GetClass()=="PCB_TEXT" and g.GetLayer()==pcbnew.F_SilkS]
def bbd(bb, c, r):
    dx=max(bb.GetLeft()-c.x,0,c.x-bb.GetRight()); dy=max(bb.GetTop()-c.y,0,c.y-bb.GetBottom())
    return (dx*dx+dy*dy)**0.5/MM - r
for ref in sys.argv[2:]:
    fp=b.FindFootprintByReference(ref); p=list(fp.Pads())[0]; c=p.GetPosition(); r=p.GetSize(pcbnew.F_Cu).x/2/MM
    rows=sorted((round(bbd(g.GetBoundingBox(), c, r),2), g.GetText().replace("\n"," "), (round(g.GetPosition().x/MM,2), round(g.GetPosition().y/MM,2))) for g in texts)[:4]
    # other test pads near its own-name label
    print(ref, p.GetNetname(), "pad at", (round(c.x/MM,2), round(c.y/MM,2)), "nearest text boxes (edge to pad edge):", rows)
