"""Detail measurements on the maker's Wiegmann SSN4161208 STEP: sections of the tub and lid, stud profile, faces."""
import sys, json, math
import cadquery as cq
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE, TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

r = STEPControl_Reader(); assert r.ReadFile(sys.argv[1]) == 1; r.TransferRoots(); shape = r.OneShape()
exp = TopExp_Explorer(shape, TopAbs_SOLID); solids = []
while exp.More():
    solids.append(TopoDS.Solid_s(exp.Current())); exp.Next()

def bb(s):
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False); return b.Get()

def faces(s):
    e = TopExp_Explorer(s, TopAbs_FACE); out = []
    while e.More():
        f = TopoDS.Face_s(e.Current()); out.append(f); e.Next()
    return out

def planar_levels(s, axis):
    """areas of planar faces normal to axis, by coordinate"""
    lev = {}
    for f in faces(s):
        a = BRepAdaptor_Surface(f)
        if a.GetType() != GeomAbs_Plane: continue
        pl = a.Plane(); n = pl.Axis().Direction(); loc = pl.Location()
        comp = [n.X(), n.Y(), n.Z()][axis]
        if abs(abs(comp) - 1) > 1e-6: continue
        g = GProp_GProps(); BRepGProp.SurfaceProperties_s(f, g)
        c = round([loc.X(), loc.Y(), loc.Z()][axis], 2)
        lev[c] = lev.get(c, 0) + g.Mass()
    return dict(sorted(lev.items()))

tub, lid, gasket = solids[5], solids[9], solids[7]
print("TUB bb", [round(v, 2) for v in bb(tub)])
for ax, nm in ((2, "z"), (0, "x"), (1, "y")):
    print(" tub planar faces normal to", nm, {k: round(v) for k, v in planar_levels(tub, ax).items() if v > 200})
print("LID bb", [round(v, 2) for v in bb(lid)])
for ax, nm in ((2, "z"), (0, "x"), (1, "y")):
    print(" lid planar faces normal to", nm, {k: round(v) for k, v in planar_levels(lid, ax).items() if v > 100})
print("GASKET bb", [round(v, 2) for v in bb(gasket)])
for ax, nm in ((2, "z"), (0, "x"), (1, "y")):
    print(" gasket planar faces normal to", nm, {k: round(v) for k, v in planar_levels(gasket, ax).items() if v > 50})

# cylinders in studs and tub (holes)
def cyls(s):
    out = []
    for f in faces(s):
        a = BRepAdaptor_Surface(f)
        if a.GetType() == GeomAbs_Cylinder:
            c = a.Cylinder(); ax = c.Axis(); p = ax.Location(); d = ax.Direction()
            x0, y0, z0, x1, y1, z1 = bb(f)
            out.append((round(2 * c.Radius(), 3), (round(p.X(), 2), round(p.Y(), 2), round(p.Z(), 2)), (round(d.X(), 2), round(d.Y(), 2), round(d.Z(), 2)), (round(z0, 2), round(z1, 2))))
    return out
print("STUD #13 cylinders (dia, axis point, dir, z-range):")
for c in sorted(set(cyls(solids[13]))): print("  ", c)
print("  stud planar z:", {k: round(v, 1) for k, v in planar_levels(solids[13], 2).items()})
print("GROUND STUD #8 cylinders:")
for c in sorted(set(cyls(solids[8]))): print("  ", c)
print("TUB cylinders with axis along z or holes (dia < 20):")
for c in sorted(set(cyls(tub))):
    if c[0] < 20: print("  ", c)
print("LID cylinders (dia < 30):")
for c in sorted(set(cyls(lid))):
    if c[0] < 30: print("  ", c)
print("FOOT #0 cylinders:")
for c in sorted(set(cyls(solids[0]))): print("  ", c)
print(" foot planar z:", {k: round(v, 1) for k, v in planar_levels(solids[0], 2).items()})
print("HINGE parts bb:", [[round(v, 2) for v in bb(solids[i])] for i in (10, 12, 11)])
for i in (10, 12, 11):
    cs = [c for c in sorted(set(cyls(solids[i]))) if abs(c[2][1]) > 0.99]
    print("  hinge solid", i, "cyl along y:", cs[:6])
print("CLAMP #27 bb", [round(v, 2) for v in bb(solids[27])], "bracket #31", [round(v, 2) for v in bb(solids[31])], "screw #28", [round(v, 2) for v in bb(solids[28])])
print("HASP #6", [round(v, 2) for v in bb(solids[6])], "STAPLE #3", [round(v, 2) for v in bb(solids[3])])
