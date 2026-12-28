"""How far the Wiegmann lid opens under the head, with the beam tube's halves off.

The lid is taken as its pan's box (from the maker's STEP as the box helper placed it: x -213.2..157.2, y -90.2..178.4,
z 142.65..164.87), the hinge pin at y 190.55, z 143.70 (6.85 mm inside the back wall's outer face, 5.1 mm above the
tub's rim flange). What rides on the lid comes from the built model (ft1/NNN.brep), dropped 0.85 mm because the
Wiegmann's lid skin is that much lower than the Saginaw's. Everything is in the box's frame: the head is assumed raised
3.18 mm with the box (the feet), so the head-to-lid relation is the model's less 0.85 mm.
usage: python lid_swing.py /tmp/scripts/model
"""
import sys, json, math, pathlib
from OCP.TopoDS import TopoDS_Shape
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

mdir = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(__file__).parent
rows = {r["i"]: r for r in json.load(open(mdir / "ft1_parts.json"))}
HY, HZ = 190.55, 143.70
DROP = -0.85


def load(i):
    s = TopoDS_Shape()
    BRepTools.Read_s(s, str(mdir / "ft1" / f"{i:03d}.brep"), BRep_Builder())
    return s


def moved(s, tr):
    return BRepBuilderAPI_Transform(s, tr, True).Shape()


def bb(s):
    b = Bnd_Box()
    BRepBndLib.Add_s(s, b)
    return b.Get()


def near(a, b, pad):
    return all(a[k] - pad <= b[k + 3] and b[k] - pad <= a[k + 3] for k in range(3))


drop = gp_Trsf()
drop.SetTranslation(gp_Vec(0, 0, DROP))
LID = {"lid pan (box)": BRepPrimAPI_MakeBox(gp_Pnt(-213.23, -90.18, 142.65), gp_Pnt(157.23, 178.39, 164.87)).Shape()}
for i in (107, 108, 110, 112, 173, 176, 177, 178, 179, 202, 119):
    LID[f"{i} {rows[i]['name'][:48]}"] = moved(load(i), drop)
FIXED_IDS = [114, 116, 41, 42, 32, 33, 50, 51, 52, 54, 55, 56, 57, 58, 83, 84, 85, 86, 87, 88, 89, 44, 45, 46, 47, 48,
             49, 9, 10, 11, 15, 8, 40, 566, 569, 568, 571]
FIXED = {i: load(i) for i in FIXED_IDS}
FBB = {i: bb(s) for i, s in FIXED.items()}

res = []
first = {}
for deg10 in range(0, 1001, 5):                    # 0 to 100 deg in 0.5 deg steps
    a = deg10 / 10.0
    tr = gp_Trsf()
    # opening: the front edge (-y of the hinge) rises, so rotate by -a about +x through the hinge pin
    tr.SetRotation(gp_Ax1(gp_Pnt(0, HY, HZ), gp_Dir(1, 0, 0)), -math.radians(a))
    for ln, ls in LID.items():
        if ln in first:
            continue
        m = moved(ls, tr)
        mb = bb(m)
        for i in FIXED_IDS:
            if not near(mb, FBB[i], 1.0):
                continue
            d = BRepExtrema_DistShapeShape(m, FIXED[i])
            d.Perform()
            if d.IsDone() and d.Value() < 0.5:
                first[ln] = (a, i, rows[i]["name"][:60], round(d.Value(), 2))
                break
    if len(first) == len(LID):
        break

print("first contact (gap under 0.5 mm) of each lid-mounted part as the lid opens, tube halves off:")
for ln, v in sorted(first.items(), key=lambda kv: kv[1][0]):
    print("  %5.1f deg  %-58s meets %d %s" % (v[0], ln, v[1], v[2]))
for ln in LID:
    if ln not in first:
        print("  none to 100 deg  %s" % ln)
json.dump({k: v for k, v in first.items()}, open(OUT / "lid_swing.json", "w"), indent=1)
amin = min(v[0] for v in first.values()) if first else 100.0
front = math.hypot(-90.18 - HY, 164.87 - HZ)
print("free angle %.1f deg; the lid's front edge then stands %.0f mm above its closed height"
      % (amin - 0.5, front * (math.sin(math.radians(amin - 0.5) + math.atan2(164.87 - HZ, HY + 90.18))
                              - math.sin(math.atan2(164.87 - HZ, HY + 90.18)))))
