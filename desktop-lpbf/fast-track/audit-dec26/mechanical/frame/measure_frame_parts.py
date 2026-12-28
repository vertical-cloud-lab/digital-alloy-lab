"""Measure the frame's solids in the built model (ft1/NNN.brep): count, bounding box, volume, and for profiles the
length = volume / section area. Usage: python measure_frame_parts.py /tmp/scripts/model > frame_solids.csv"""
import json, sys, math
from OCP.TopoDS import TopoDS_Shape, TopoDS
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

root = sys.argv[1]
parts = json.load(open(f"{root}/ft1_parts.json"))
print("i,name,solid,dx,dy,dz,x0,y0,z0,vol_mm3,pax_len")
for p in parts:
    if not (7 <= p["i"] <= 31 or p["i"] == 104):
        continue
    s = TopoDS_Shape()
    BRepTools.Read_s(s, f"{root}/ft1/{p['i']:03d}.brep", BRep_Builder())
    ex = TopExp_Explorer(s, TopAbs_SOLID)
    k = 0
    while ex.More():
        so = TopoDS.Solid_s(ex.Current())
        g = GProp_GProps()
        BRepGProp.VolumeProperties_s(so, g)
        b = Bnd_Box()
        BRepBndLib.AddOptimal_s(so, b, False, False)
        x0, y0, z0, x1, y1, z1 = b.Get()
        # principal-axis length: sqrt(12 * largest central second moment / volume) is exact for a prism
        pr = g.PrincipalProperties()
        m = sorted(pr.Moments())
        V = g.Mass()
        # for a prism of length L and a small section: I_max ~ V (L^2 / 12 + r^2); report L from the smallest-I axis pair
        L = math.sqrt(max(0.0, 12 * (m[1] + m[2] - m[0]) / 2 / V))
        print(f"{p['i']},\"{p['name'][:60]}\",{k},{x1-x0:.2f},{y1-y0:.2f},{z1-z0:.2f},{x0:.2f},{y0:.2f},{z0:.2f},{V:.0f},{L:.1f}")
        k += 1
        ex.Next()
