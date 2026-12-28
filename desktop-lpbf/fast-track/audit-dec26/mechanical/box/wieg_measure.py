"""Measure the maker's STEP of the Wiegmann SSN4161208 (inches in file; OCC converts to mm)."""
import sys, json, math
import cadquery as cq
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TopoDS import TopoDS

path = sys.argv[1]
r = STEPControl_Reader()
assert r.ReadFile(path) == 1
r.TransferRoots()
shape = r.OneShape()
exp = TopExp_Explorer(shape, TopAbs_SOLID)
solids = []
while exp.More():
    solids.append(TopoDS.Solid_s(exp.Current()))
    exp.Next()
print("solids:", len(solids))
rows = []
for i, s in enumerate(solids):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g)
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False)
    x0, y0, z0, x1, y1, z1 = b.Get()
    ga = GProp_GProps(); BRepGProp.SurfaceProperties_s(s, ga)
    c = g.CentreOfMass()
    rows.append(dict(i=i, vol=g.Mass(), area=ga.Mass(), bb=[x0, y0, z0, x1, y1, z1], size=[x1-x0, y1-y0, z1-z0], com=[c.X(), c.Y(), c.Z()]))
rows.sort(key=lambda r: -r["vol"])
tot = sum(r["vol"] for r in rows)
print("total volume mm3 %.0f  -> mass at 8.00 g/cc: %.2f kg = %.1f lb" % (tot, tot*8.0e-6, tot*8.0e-6*2.20462))
for r_ in rows:
    t_est = 2*r_["vol"]/r_["area"] if r_["area"] else 0
    print("#%-3d vol %10.0f mm3  area %9.0f  2V/A=%.3f mm  size %7.1f x %7.1f x %7.1f  bb [%.1f %.1f %.1f | %.1f %.1f %.1f]" % (r_["i"], r_["vol"], r_["area"], t_est, *r_["size"], *r_["bb"]))
json.dump(rows, open(sys.argv[2], "w"), indent=1)
