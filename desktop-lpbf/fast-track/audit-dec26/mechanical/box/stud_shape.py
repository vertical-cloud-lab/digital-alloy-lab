"""The Wiegmann's collar studs as the maker's STEP draws them: every cylinder's diameter and z-range."""
import sys
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
solids = cq.importers.importStep(sys.argv[1]).solids().vals()
for i, s in enumerate(solids):
    bb = s.BoundingBox()
    if bb.xlen < 20 and bb.ylen < 20 and 30 < bb.zlen < 50 and bb.zmin < 5:
        cyl = set()
        for f in s.Faces():
            a = BRepAdaptor_Surface(f.wrapped)
            if a.GetType() == GeomAbs_Cylinder:
                fb = f.BoundingBox()
                cyl.add((round(2 * a.Cylinder().Radius(), 2), round(fb.zmin, 2), round(fb.zmax, 2)))
        print(i, "bbox", [round(v, 2) for v in (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)], "vol", round(s.Volume(), 1))
        for c in sorted(cyl, key=lambda c: c[1]):
            print("    dia", c[0], "z", c[1], "to", c[2], "(above the inside floor:", round(c[1] - 1.88, 2), "to", round(c[2] - 1.88, 2), ")")
