# Measure, on the built FT-1 model, how deep an M6 screw can go into the cross-beams' top slots under MK-09d's holes A
import json, sys
from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape, TopoDS
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin, gp_Pnt, gp_Dir
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

ix = json.load(open('/tmp/helperB/out/model-FT-1/index.json'))
def load(i):
    s = TopoDS_Shape(); BRepTools.Read_s(s, ix[i]['file'], BRep_Builder()); return s
def find(sub):
    return [e for e in ix if sub in e['name']]
fl = find('Head-plate top flange')[0]
beams = [find('Gantry cross-beam (clamped')[0], find('Gantry cross-beam, front')[0]]
print('flange', fl['bbox'])
S = load(fl['i'])
# vertical cylinders in the flange
cyl = {}
ex = TopExp_Explorer(S, TopAbs_FACE)
while ex.More():
    f = TopoDS.Face_s(ex.Current())
    a = BRepAdaptor_Surface(f)
    if a.GetType() == GeomAbs_Cylinder:
        c = a.Cylinder(); ax = c.Axis().Direction(); p = c.Location()
        if abs(ax.Z()) > 0.99:
            b = Bnd_Box(); BRepBndLib.Add_s(f, b); x0,y0,z0,x1,y1,z1 = b.Get()
            key = (round(p.X(),1), round(p.Y(),1), round(2*c.Radius(),2))
            cyl.setdefault(key, []).append((round(z0,2), round(z1,2)))
    ex.Next()
for k in sorted(cyl): print('  hole', k, cyl[k])
# rays down the axis of every hole that lies over a beam
for b in beams:
    B = load(b['i']); bb = b['bbox']
    inter = IntCurvesFace_ShapeIntersector(); inter.Load(B, 1e-6)
    for (x, y, d), zz in sorted(cyl.items()):
        if not (bb[0] <= x <= bb[3] and bb[1] <= y <= bb[4]): continue
        if d > 7.0: continue
        ztop = bb[5]
        inter.Perform(gp_Lin(gp_Pnt(x, y, ztop + 5), gp_Dir(0, 0, -1)), 0, 100)
        hits = sorted(inter.WParameter(i) - 5 for i in range(1, inter.NbPnt() + 1))
        print(b['name'][:40], 'hole at', (x, y), 'dia', d, 'beam top z', ztop, 'first metal below the top face at depth(s):', [round(h, 2) for h in hits[:4]])

print('no vertical holes are drawn in the model flange; casting at the slot center line instead')
for b in beams:
    B = load(b['i']); bb = b['bbox']
    inter = IntCurvesFace_ShapeIntersector(); inter.Load(B, 1e-6)
    yc = 0.5 * (bb[1] + bb[4]); ztop = bb[5]
    for x in (-130.0, -104.65, -80.0):
        for dy in (0.0, 2.9):
            inter.Perform(gp_Lin(gp_Pnt(x, yc + dy, ztop + 5), gp_Dir(0, 0, -1)), 0, 100)
            hits = sorted(inter.WParameter(i) - 5 for i in range(1, inter.NbPnt() + 1))
            print(b['name'][:45], 'x', x, 'y', round(yc + dy, 2), 'beam top z', ztop, 'metal below the top face at depth(s):', [round(h, 2) for h in hits[:4]])
