"""Section the maker's Wiegmann STEP on the planes y = 0 (across the 12 in. width) and x = 0, and draw them."""
import sys
import cadquery as cq
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_SOLID, TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection

r = STEPControl_Reader(); assert r.ReadFile(sys.argv[1]) == 1; r.TransferRoots(); shape = r.OneShape()
exp = TopExp_Explorer(shape, TopAbs_SOLID); solids = []
while exp.More():
    solids.append(TopoDS.Solid_s(exp.Current())); exp.Next()
names = {5: "tub", 9: "lid", 7: "gasket", 10: "hinge leaf a", 12: "hinge leaf b", 11: "hinge pin", 13: "stud", 14: "stud", 15: "stud", 16: "stud", 8: "lid ground stud"}

def section(s, pln):
    sec = BRepAlgoAPI_Section(s, pln, False); sec.Build()
    e = TopExp_Explorer(sec.Shape(), TopAbs_EDGE); polys = []
    while e.More():
        c = BRepAdaptor_Curve(TopoDS.Edge_s(e.Current()))
        d = GCPnts_QuasiUniformDeflection(c, 0.02)
        pts = [c.Value(d.Parameter(i)) for i in range(1, d.NbPoints() + 1)] if d.IsDone() else []
        polys.append([(p.X(), p.Y(), p.Z()) for p in pts]); e.Next()
    return polys

fig, axs = plt.subplots(2, 2, figsize=(16, 11))
cases = [("y = 0 (across the 12 in. width): hinge side", gp_Pln(gp_Pnt(0, 0, 0), gp_Dir(0, 1, 0)), 0, (-165, -105), (195, 240)),
         ("y = -117.5 (through a side clamp): clamp side", gp_Pln(gp_Pnt(0, -117.5, 0), gp_Dir(0, 1, 0)), 0, (105, 165), (195, 240)),
         ("x = 0 (along the 16 in. length): end with a clamp", gp_Pln(gp_Pnt(0, 0, 0), gp_Dir(1, 0, 0)), 1, (155, 215), (195, 240)),
         ("x = -92.07 (through two studs): floor", gp_Pln(gp_Pnt(-92.075, 0, 0), gp_Dir(1, 0, 0)), 1, (-215, -110), (-8, 50))]
cols = plt.cm.tab20.colors
out = {}
for ax, (title, pln, hax, xl, zl) in zip(axs.flat, cases):
    for i, s in enumerate(solids):
        for poly in section(s, pln):
            if len(poly) < 2: continue
            h = [p[hax] for p in poly]; z = [p[2] for p in poly]
            ax.plot(h, z, "-", color=cols[i % 20], lw=1.2)
            if any(xl[0] <= a <= xl[1] and zl[0] <= b <= zl[1] for a, b in zip(h, z)):
                out.setdefault(title, {}).setdefault(names.get(i, f"#{i}"), []).append((round(min(h), 2), round(max(h), 2), round(min(z), 2), round(max(z), 2)))
    ax.set_xlim(*xl); ax.set_ylim(*zl); ax.set_aspect("equal"); ax.grid(True, lw=0.3); ax.set_title(title, fontsize=10)
    ax.set_xlabel("mm"); ax.set_ylabel("z above the outside back, mm")
fig.suptitle("Hubbell-Wiegmann SSN4161208, sections of the maker's STEP (as modeled by the maker)", fontsize=12)
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=110)
for t, d in out.items():
    print("==", t)
    for n, bbs in d.items():
        x0 = min(b[0] for b in bbs); x1 = max(b[1] for b in bbs); z0 = min(b[2] for b in bbs); z1 = max(b[3] for b in bbs)
        print("   %-16s h %.2f..%.2f  z %.2f..%.2f" % (n, x0, x1, z0, z1))
