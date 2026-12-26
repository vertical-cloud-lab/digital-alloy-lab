import sys, pcbnew
from shapely.geometry import Polygon
b = pcbnew.LoadBoard(sys.argv[1])
nets = set(sys.argv[2].split(','))
lim = float(sys.argv[3])
pads = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        if not p.IsOnLayer(pcbnew.F_Cu): continue
        poly = p.GetEffectivePolygon(pcbnew.F_Cu)
        pts = []
        for i in range(poly.OutlineCount()):
            o = poly.Outline(i)
            pts = [(pcbnew.ToMM(o.CPoint(j).x), pcbnew.ToMM(o.CPoint(j).y)) for j in range(o.PointCount())]
        if len(pts) < 3: continue
        pads.append((fp.GetReference()+":"+p.GetNumber(), p.GetNetname(), Polygon(pts)))
out = []
for i,(a,na,pa) in enumerate(pads):
    for (c,nc,pc) in pads[i+1:]:
        if na == nc: continue
        if not (na in nets or nc in nets): continue
        d = pa.distance(pc)
        if d < lim: out.append((d,a,na,c,nc))
for d,a,na,c,nc in sorted(out):
    print(f"{d:.3f} mm  {a} ({na})  -  {c} ({nc})")
