"""Depth of the 30-series T-slot as the model draws it: section one support rail and list the levels under its top face."""
import sys, json
from pathlib import Path
from OCP.TopoDS import TopoDS_Shape
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.BRepTools import BRepTools
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_VERTEX
from OCP.TopoDS import TopoDS
s = TopoDS_Shape(); BRepTools.Read_s(s, str(Path(sys.argv[1])), BRep_Builder())
x0 = float(sys.argv[2])
sec = BRepAlgoAPI_Section(s, gp_Pln(gp_Pnt(x0, 0, 0), gp_Dir(1, 0, 0)), False); sec.Build()
pts = set()
ex = TopExp_Explorer(sec.Shape(), TopAbs_VERTEX)
while ex.More():
    p = BRep_Tool.Pnt_s(TopoDS.Vertex_s(ex.Current()))
    pts.add((round(p.Y(), 2), round(p.Z(), 2)))
    ex.Next()
# the back support rail: y 163.35..193.35, top at z = -64.61
top = [p for p in pts if 160 < p[0] < 196 and -96 < p[1] < -64]
zs = sorted(set(z for _, z in top), reverse=True)
print("levels under the top face (mm):", [round(-64.61 - z, 2) for z in zs][:14])
ys = sorted(set(y for y, z in top if z > -76))
print("y of points within 11 mm of the top:", ys)
