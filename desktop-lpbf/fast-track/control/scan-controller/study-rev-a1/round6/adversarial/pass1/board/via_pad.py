import sys, pcbnew
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
MM=1e-6
b=pcbnew.LoadBoard(sys.argv[1])
pads=[]
for fp in b.GetFootprints():
    for p in fp.Pads():
        for lid,mask in ((pcbnew.F_Cu,pcbnew.F_Mask),(pcbnew.B_Cu,pcbnew.B_Mask)):
            if p.IsOnLayer(mask):
                s=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, lid, 0, 5000, pcbnew.ERROR_INSIDE)
                o=s.Outline(0); pads.append((Polygon([(o.CPoint(j).x*MM,o.CPoint(j).y*MM) for j in range(o.PointCount())]), fp.GetReference()+"."+p.GetNumber()))
tree=STRtree([g for g,_ in pads])
n=0; near=[]; tot=0
for t in b.GetTracks():
    if t.GetClass()!="PCB_VIA": continue
    tot+=1
    q=t.GetPosition(); ring=Point(q.x*MM,q.y*MM).buffer(t.GetWidth(pcbnew.F_Cu)*MM/2)
    d=min(ring.distance(pads[i][0]) for i in tree.query(ring.buffer(1.0))) if len(tree.query(ring.buffer(1.0))) else 9
    if d<0.35: n+=1; near.append((round(q.x*MM,3),round(q.y*MM,3),t.GetNetname(),round(d,3)))
print(sys.argv[1].split('/')[-2], "vias", tot, "ring within 0.35 mm of a pad opening:", n)
for v in near:
    if 94<v[0]<112 and 36<v[1]<62 or 80<v[0]<90 and 76<v[1]<86: print("  near U20/U27:", v)
