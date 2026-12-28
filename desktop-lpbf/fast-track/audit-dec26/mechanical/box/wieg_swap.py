"""Put the maker's Wiegmann SSN4161208 STEP where the model has the Saginaw box and test it against every other part.
Clash = OCC common volume > 0.5 mm3 (the repo's own threshold). Near miss = minimum distance < 5 mm."""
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

step, mdir, out = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]
rows = json.load(open(mdir / "ft1_parts.json"))
lv = json.load(open(mdir / "ft1_levels.json"))
XC, YC, FLOOR = -28.0, 45.0, lv["floor_top"]
T_WALL = 1.88   # the maker's STEP: inside floor at z = 1.88

r = STEPControl_Reader(); assert r.ReadFile(step) == 1; r.TransferRoots(); shape = r.OneShape()
exp = TopExp_Explorer(shape, TopAbs_SOLID); ws = []
while exp.More():
    ws.append(TopoDS.Solid_s(exp.Current())); exp.Next()
names = {5: "tub", 9: "lid", 7: "lid gasket", 10: "hinge leaf (lid)", 12: "hinge leaf (tub)", 11: "hinge pin", 8: "lid ground stud",
         6: "hasp", 3: "staple", 0: "foot", 1: "foot", 2: "foot", 4: "foot", 13: "collar stud", 14: "collar stud", 15: "collar stud", 16: "collar stud"}
for i in (27, 17, 22, 32): names[i] = "clamp body"
for i in (21, 26, 31, 36): names[i] = "clamp bracket"
for i in (33, 18, 23, 28): names[i] = "clamp screw"
for i in (25, 30, 20, 35, 29, 34, 19, 24): names[i] = "clamp washer/spring"
# model_x = XC + step_y ; model_y = YC - step_x ; model_z = FLOOR - T_WALL + step_z   (hinge on the back, +y, as the Saginaw's)
tr = gp_Trsf(); tr.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), -math.pi / 2)
tt = gp_Trsf(); tt.SetTranslation(gp_Vec(XC, YC, FLOOR - T_WALL))
tt.Multiply(tr)

def bbox(s):
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False); return b.Get()

W = []
for i, s in enumerate(ws):
    m = BRepBuilderAPI_Transform(s, tt, True).Shape()
    W.append((i, names.get(i, f"#{i}"), m, bbox(m)))
for i, n, m, b in W:
    if n in ("tub", "lid", "hinge pin", "foot", "collar stud", "lid ground stud", "hasp", "clamp body"):
        print("W %-18s bb %s" % (n, [round(v, 1) for v in b]))

def load(i):
    s = TopoDS_Shape(); BRepTools.Read_s(s, str(mdir / "ft1" / f"{i:03d}.brep"), BRep_Builder()); return s

SAG = {r_["i"] for r_ in rows if r_["pid"] == "E1"} | {104}
res = []
def overlap(a, b, pad=0.0):
    return all(a[k] - pad <= b[k + 3] and b[k] - pad <= a[k + 3] for k in range(3))
for r_ in rows:
    if r_["i"] in SAG: continue
    pb = r_["bb"]
    cands = [(i, n, m, b) for i, n, m, b in W if overlap(b, pb, 5.0)]
    if not cands: continue
    ps = load(r_["i"])
    for i, n, m, b in cands:
        vol = 0.0
        if overlap(b, pb, 0.0):
            try:
                c = BRepAlgoAPI_Common(m, ps); c.Build()
                g = GProp_GProps(); BRepGProp.VolumeProperties_s(c.Shape(), g); vol = g.Mass()
            except Exception as e:
                vol = float("nan")
        d = None
        if not vol > 0.5:
            try:
                ds = BRepExtrema_DistShapeShape(m, ps); ds.Perform()
                d = ds.Value() if ds.IsDone() else None
            except Exception:
                d = None
        if vol > 0.5 or (d is not None and d < 5.0) or vol != vol:
            res.append(dict(w=n, wi=i, part=r_["name"], pi=r_["i"], pid=r_["pid"], sub=r_["sub"], clash_mm3=round(vol, 1) if vol == vol else None, gap_mm=None if d is None else round(d, 2)))
res.sort(key=lambda x: (-(x["clash_mm3"] or 0), x["gap_mm"] if x["gap_mm"] is not None else 0))
json.dump(res, open(out, "w"), indent=1)
print(len(res), "clashes / near misses")
for x in res:
    print("%-18s vs %3d %-5s %-90s clash %8s mm3  gap %s" % (x["w"], x["pi"], x["pid"], x["part"][:90], x["clash_mm3"], x["gap_mm"]))
