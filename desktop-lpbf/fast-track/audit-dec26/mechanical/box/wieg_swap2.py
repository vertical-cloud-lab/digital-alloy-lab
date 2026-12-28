"""Targeted re-checks with the Wiegmann raised onto its feet (+3.18 mm), per solid, against chosen model parts."""
import sys, json, math, pathlib
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS, TopoDS_Shape
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
step, mdir = sys.argv[1], pathlib.Path(sys.argv[2])
rows = {r["i"]: r for r in json.load(open(mdir / "ft1_parts.json"))}
lv = json.load(open(mdir / "ft1_levels.json"))
XC, YC, FLOOR, T_WALL, FOOT = -28.0, 45.0, lv["floor_top"], 1.88, 3.18
r = STEPControl_Reader(); assert r.ReadFile(step) == 1; r.TransferRoots(); shape = r.OneShape()
exp = TopExp_Explorer(shape, TopAbs_SOLID); ws = []
while exp.More():
    ws.append(TopoDS.Solid_s(exp.Current())); exp.Next()
def place(dz):
    tr = gp_Trsf(); tr.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), -math.pi / 2)
    tt = gp_Trsf(); tt.SetTranslation(gp_Vec(XC, YC, FLOOR - T_WALL + dz)); tt.Multiply(tr)
    return [BRepBuilderAPI_Transform(s, tt, True).Shape() for s in ws]
def bbox(s):
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False); return [round(v, 2) for v in b.Get()]
def load(i):
    s = TopoDS_Shape(); BRepTools.Read_s(s, str(mdir / "ft1" / f"{i:03d}.brep"), BRep_Builder()); return s
def solids(s):
    e = TopExp_Explorer(s, TopAbs_SOLID); o = []
    while e.More(): o.append(TopoDS.Solid_s(e.Current())); e.Next()
    return o
def common(a, b):
    c = BRepAlgoAPI_Common(a, b); c.Build(); g = GProp_GProps(); BRepGProp.VolumeProperties_s(c.Shape(), g); return g.Mass()
def dist(a, b):
    d = BRepExtrema_DistShapeShape(a, b); d.Perform(); return d.Value() if d.IsDone() else None
def bbgap(a, b):
    g = [max(a[k] - b[k + 3], b[k] - a[k + 3], 0.0) for k in range(3)]; return math.sqrt(sum(x * x for x in g))

print("=== A. the box standing on its feet (+3.18 mm): feet against the frame")
W = place(FOOT)
feet = [(i, W[i]) for i in (0, 1, 2, 4)]
for i, f in feet:
    fb = bbox(f); print(" foot", i, "bb", fb)
    for pi in (7, 8, 29, 30, 31, 104, 24, 26):
        for k, s in enumerate(solids(load(pi))):
            sb = bbox(s)
            if bbgap(fb, sb) > 6: continue
            v = common(f, s); d = dist(f, s) if v < 0.5 else 0.0
            print("    vs part %3d solid %2d %-70s bb %s  common %.1f mm3  gap %s" % (pi, k, rows[pi]["name"][:70], sb, v, None if d is None else round(d, 2)))

print("=== B. clamps, hasp, staple, hinge against everything within 12 mm (box on its feet)")
hw = {27: "clamp front (x 89.5)", 32: "clamp front (x -145.5)", 17: "clamp end", 22: "clamp end", 31: "clamp bracket", 36: "clamp bracket", 21: "clamp bracket", 26: "clamp bracket",
      28: "clamp screw", 33: "clamp screw", 18: "clamp screw", 23: "clamp screw", 6: "hasp", 3: "staple", 10: "hinge leaf (lid)", 12: "hinge leaf (tub)", 11: "hinge pin"}
skip = {r_["i"] for r_ in rows.values() if r_["pid"] == "E1"}
for wi, nm in hw.items():
    wb = bbox(W[wi])
    for pi, r_ in rows.items():
        if pi in skip: continue
        if bbgap(wb, r_["bb"]) > 12: continue
        ps = load(pi)
        best = None
        for k, s in enumerate(solids(ps)):
            sb = bbox(s)
            if bbgap(wb, sb) > 12: continue
            v = common(W[wi], s); d = 0.0 if v > 0.5 else dist(W[wi], s)
            if best is None or (v, -(d or 0)) > (best[0], -(best[1] or 0)): best = (v, d, sb)
        if best: print("  %-22s bb %s vs %3d %-5s %-62s common %.1f gap %s  (its bb %s)" % (nm, wb, pi, r_["pid"], r_["name"][:62], best[0], None if best[1] is None else round(best[1], 2), best[2]))
