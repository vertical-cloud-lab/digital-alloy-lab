import sys, pcbnew
MM=1e-6
b=pcbnew.LoadBoard(sys.argv[1])
x0,y0,x1,y1=[float(v) for v in sys.argv[2].split(',')]
nets=set(sys.argv[3].split(','))
for t in b.GetTracks():
    if t.GetNetname() not in nets: continue
    if t.GetClass()=="PCB_VIA":
        p=t.GetPosition()
        if x0<=p.x*MM<=x1 and y0<=p.y*MM<=y1:
            print("via", t.GetNetname(), "(%.3f,%.3f)"%(p.x*MM,p.y*MM), "d%.2f"%(t.GetWidth(pcbnew.F_Cu)*MM), "drill %.2f"%(t.GetDrillValue()*MM))
    else:
        s,e=t.GetStart(),t.GetEnd()
        if any(x0<=q.x*MM<=x1 and y0<=q.y*MM<=y1 for q in (s,e)):
            L=((s.x-e.x)**2+(s.y-e.y)**2)**0.5*MM
            print("trk", t.GetNetname(), b.GetLayerName(t.GetLayer()), "(%.3f,%.3f)-(%.3f,%.3f) w%.2f L%.2f"%(s.x*MM,s.y*MM,e.x*MM,e.y*MM,t.GetWidth()*MM,L))
