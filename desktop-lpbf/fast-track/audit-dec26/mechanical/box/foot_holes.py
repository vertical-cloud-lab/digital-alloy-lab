"""Where are the holes in the Wiegmann's feet, in model coordinates, against the designed M6 box screws?"""
import sys, json
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
IN = 25.4
XC, YC = -28.0, 45.0
step = sys.argv[1]
solids = cq.importers.importStep(step).solids().vals()
out = []
for i, s in enumerate(solids):
    bb = s.BoundingBox()
    if bb.zmax > 1.0 or bb.zmin > 0.5:      # feet lie under the back (z <= 0 in the maker's file, inches)
        continue
    cyl = []
    for f in s.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() == GeomAbs_Cylinder:
            c = a.Cylinder()
            p = c.Location()
            d = c.Axis().Direction()
            if abs(d.Z()) > 0.99:
                cyl.append((round(p.X(), 2), round(p.Y(), 2), round(2 * c.Radius(), 3)))
    cyl = sorted(set(cyl))
    out.append(dict(solid=i, bb_mm=[round(v, 2) for v in (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)],
                    holes_step_xyd=cyl,
                    holes_model_xy=[(round(XC + y, 2), round(YC - x, 2), d) for x, y, d in cyl]))
for o in out:
    print(o)
print("designed M6 box screws (model):", [(XC + sx * 184.15, YC + sy * 133.35) for sx in (-1, 1) for sy in (-1, 1)])
