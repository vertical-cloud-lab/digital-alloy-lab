"""Sections the Wiegmann lid pan (the maker's STEP, solid of volume 228,034 mm3) at several heights and prints the
   skirt's outer extents in the STEP's frame. Run: python -I lid_section.py SSN4161208.STEP. Model frame: world (X, Y) =
   (y_step - 28, 45 - x_step), world z = z_step - 64.58. Result (2026-12-29): z 212 to 224, x -133.39..130.13, y +-180.18
   (263.5 x 360.4, the drawing's pan); z 209, a flare at the skirt's bottom edge, x to 134.99, y +-185.04; z 228.5
   (the top's edge), x -132.77..129.51, y +-179.55."""
import sys
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
r = STEPControl_Reader(); r.ReadFile(sys.argv[1]); r.TransferRoots(); shp = r.OneShape()
ex = TopExp_Explorer(shp, TopAbs_SOLID); sols = []
while ex.More():
    sols.append(ex.Current()); ex.Next()
# pick the solid with volume ~228034 (the lid pan)
lid = None
for s in sols:
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g)
    if abs(g.Mass() - 228034) < 50: lid = s
assert lid is not None
for z in (209.0, 212.0, 216.0, 220.0, 224.0, 228.5):
    sec = BRepAlgoAPI_Section(lid, gp_Pln(gp_Pnt(0, 0, z), gp_Dir(0, 0, 1)))
    sec.Build()
    b = Bnd_Box(); BRepBndLib.Add_s(sec.Shape(), b)
    if b.IsVoid():
        print(z, 'void'); continue
    x0, y0, z0, x1, y1, z1 = b.Get()
    print(f"z {z}: STEP x {x0:.2f}..{x1:.2f} ({x1-x0:.2f}), y {y0:.2f}..{y1:.2f} ({y1-y0:.2f})")
