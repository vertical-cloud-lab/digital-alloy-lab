"""Cross-section of the Zaber X-LSM150 base at its mounting slots, and the height of the carriage block above them, from
Zaber's STEP (path as the argument; the file is not kept in the repo). Prints the levels of the horizontal faces and the
vertical cylinders of the channel and of the carriage block. Usage: python -I zaber_slot.py <X-LSM150x.step>"""
import sys, collections
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
r = STEPControl_Reader(); assert r.ReadFile(sys.argv[1]) == 1; r.TransferRoots(); sh = r.OneShape()
def bb(s):
    b = Bnd_Box(); b.SetGap(0.0); BRepBndLib.AddOptimal_s(s, b, False, False); return [round(v, 2) for v in b.Get()]
ex = TopExp_Explorer(sh, TopAbs_SOLID); k = 0
while ex.More():
    s = TopoDS.Solid_s(ex.Current()); b = bb(s)
    # the channel (base) and the carriage block
    if (abs(b[2] - 4.0) < 0.1 and abs(b[5] - 206.8) < 0.1 and b[0] < -22) or (abs(b[0] + 17.5) < 0.1 and abs(b[3] - 17.5) < 0.1):
        name = "channel" if b[0] < -22 else "carriage block"
        print("==", name, b)
        fx = TopExp_Explorer(s, TopAbs_FACE); lev = collections.defaultdict(float); cyl = collections.Counter(); samples = {}
        while fx.More():
            f = TopoDS.Face_s(fx.Current()); a = BRepAdaptor_Surface(f); fb = bb(f)
            g = GProp_GProps(); BRepGProp.SurfaceProperties_s(f, g)
            if a.GetType() == GeomAbs_Plane:
                n = a.Plane().Axis().Direction()
                if abs(n.Y()) > 0.99:
                    lev[round(fb[1], 2)] += g.Mass()
                    samples.setdefault(round(fb[1], 2), []).append(fb)
            elif a.GetType() == GeomAbs_Cylinder:
                c = a.Cylinder(); ax = c.Axis().Direction()
                if abs(ax.Y()) > 0.99:
                    cyl[(round(2 * c.Radius(), 2), fb[1], fb[4])] += 1
            fx.Next()
        for y in sorted(lev):
            xs = sorted({(q[0], q[3]) for q in samples[y]})[:6]
            print("   horizontal faces at y", y, "(%.2f above the underside)" % (y - b[1]), "area", round(lev[y], 1), "x ranges", xs)
        for kk in sorted(cyl):
            print("   vertical cylinders dia", kk[0], "from y", kk[1], "to", kk[2], "n", cyl[kk])
    ex.Next()
