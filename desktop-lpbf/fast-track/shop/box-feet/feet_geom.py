"""Shared geometry for the Wiegmann box's foot trim and bolt-down (decision 8, option a): the maker's STEP placed in
FT-1's frame on its feet, the trimmed back feet, the hold-down hardware, and the tools that do the job.

The box is Hubbell Wiegmann SSN4161208. Its STEP is the maker's file as AutomationDirect serves it (not committed: the
maker's terms keep it theirs); `box_step()` fetches it to /tmp and checks its sha256. FT-1's parts come from this
branch's `cad/ft_model.py`, built once and cached as BREP files (`ft1_parts()`).

Frames:
  box (the STEP's own): X across the 12 in. width (+X is the clamp side, -X the hinge side), Y along the 16 in.
      length, Z from the back's outer face (0) to the open rim (223.55). The feet are under the back, Z -3.175 to 0.
  model (FT-1's world): x = Y + xc, y = -X + yc, z = Z + under + foot. The hinge is at the back (+y), the box's
      center over the deck's center (xc, yc), and the feet stand on the support rails' top face (z = under).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import pathlib
import subprocess
import sys
import urllib.request

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]                                   # desktop-lpbf/fast-track
OUT = HERE / "out"

STEP_URL = "https://ftp.automationdirect.com/support/drawings/3d/step/SSN4161208.STEP"
STEP_SHA = "6d8ed7eec687f8226c30e99d8b4fe09935d48bc37b34c96f27e8fb9ab736384f"
STEP_TMP = pathlib.Path(os.environ.get("WIEG_STEP", "/tmp/wieg-step/SSN4161208.STEP"))
DRAWING_URL = "https://hubbellcdn.com/salesdrawings/HWDSSN4161208-S.pdf"   # the maker's dimension drawing

# --- the box, from the maker's STEP (mm; checked against the maker's drawing HWDSSN4161208) -----------------------
SOLIDS = dict(tub=5, lid=9, gasket=7, hinge=(10, 11, 12), hasp=3, staple=6, lid_stud=8, studs=(13, 14, 15, 16),
              clamps=tuple(range(17, 37)), feet=(0, 1, 2, 4))
BACK_FEET = (1, 2)            # STEP X < 0: the hinge side, which is FT-1's back (+y); 1 at the +Y end, 2 at the -Y end
FRONT_FEET = (0, 4)
HALF_L, HALF_W = 203.2, 152.4                # 16 x 12 in. outside
WALL = 1.88                                  # tub and lid, from the STEP (14 ga 304 per the maker's catalog)
FOOT = dict(t=3.175, w=50.8, l=63.5, x0=95.25, x1=146.05, y_in=171.45, y_out=234.95,
            hole=(120.65, 15.875, 11.13))     # every foot: an Ø11.13 hole and an open slot, 15.875 each side of the wall
OPENING = (117.48, 168.28)                   # the upturned lip's inner faces: clear opening 234.96 x 336.56
FLANGE_IN = (120.15, 170.95, 201.32)         # the roof flange's inner edge and underside, round the opening
BEND_R = 2.673                               # outside radius of the back-to-wall bends
HINGE_AXIS = ((-145.55, 0.0, 208.28), (0.0, 1.0, 0.0))   # the continuous hinge's pin (solid 11)

# --- FT-1 as drawn (cad/ft_model.py at this branch) -----------------------------------------------------------------
XC, YC = -28.0, 45.0           # P["deck_c"]
UNDER = -64.61                 # L["under"]: the support rails' top face
RAIL_DY = 133.35               # P["rail_dy"]: rails at yc +- 133.35 (30-3030, slot 8.13 open, lips 2.21 to 2.38)
SLOT_OPEN, SLOT_DEPTH, LIP = 8.13, 9.18, 2.38
POST_X = 260.0                 # back posts (45-4545) at xc +- 260 on the back rail; inner faces at xc +- 237.5
BRACKET = dict(leg=30.0, t=4.0, w=27.0, hole=15.0)      # 80/20 30-4302 (ef_tslot.py)

# the hold-down holes: audit 2 M-01's four, through pad and back, on the rails' slot lines
HOLD_DX, HOLD_DY = 184.15, 133.35
# FRONT_TAB: this run's variant for the two front feet, which keep their tabs: a hole through the tab outside the box
FRONT_TAB_DX = HALF_L + FOOT["hole"][1]      # 219.075 from the box's center, on the front rail's slot line


def box_step() -> pathlib.Path:
    """The maker's STEP in /tmp, fetched if missing, sha256 checked."""
    p = STEP_TMP
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(STEP_URL, headers={"User-Agent": "Mozilla/5.0"})
        p.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != STEP_SHA:
        raise SystemExit(f"{p}: sha256 {h} is not the file this was written for ({STEP_SHA})")
    return p


def to_model(X, Y, Z, dz=0.0):
    """box -> model coordinates (dz: extra lift, e.g. a shim)."""
    return (Y + XC, -X + YC, Z + UNDER + FOOT["t"] + dz)


def to_box(x, y, z, dz=0.0):
    return (YC - y, x - XC, z - UNDER - FOOT["t"] - dz)


def hold_points(front_tab=True):
    """The four hold-down screws (box coordinates X, Y; Z is the top of whatever the head sits on).
    Back two: through pad and floor, head inside on a sealing washer. Front two: through the kept tab (front_tab) or
    through pad and floor (audit 2's plan)."""
    pts = []
    for sy in (-1, 1):                                  # the two ends
        pts.append(dict(name=f"back {'+' if sy > 0 else '-'}Y end", X=-HOLD_DY, Y=sy * HOLD_DX, through="pad+floor"))
        if front_tab:
            pts.append(dict(name=f"front {'+' if sy > 0 else '-'}Y end", X=HOLD_DY, Y=sy * FRONT_TAB_DX, through="tab"))
        else:
            pts.append(dict(name=f"front {'+' if sy > 0 else '-'}Y end", X=HOLD_DY, Y=sy * HOLD_DX,
                            through="pad+floor"))
    return pts


# ---------------------------------------------------------------------------------------------------------------------
# OCC helpers
def read_step_solids(path):
    from OCP.STEPControl import STEPControl_Reader
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    r = STEPControl_Reader()
    assert r.ReadFile(str(path)) == 1
    r.TransferRoots()
    e = TopExp_Explorer(r.OneShape(), TopAbs_SOLID)
    out = []
    while e.More():
        out.append(TopoDS.Solid_s(e.Current()))
        e.Next()
    return out


def trsf_box_to_model(dz=0.0, rot_deg=-90.0):
    from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec
    tr = gp_Trsf()
    tr.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), math.radians(rot_deg))
    tt = gp_Trsf()
    tt.SetTranslation(gp_Vec(XC, YC, UNDER + FOOT["t"] + dz))
    tt.Multiply(tr)
    return tt


def transform(shape, trsf):
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    return BRepBuilderAPI_Transform(shape, trsf, True).Shape()


def rotate_lid_open(shape, deg=100.0):
    """The lid (or a lid part) swung open about the hinge pin, box coordinates."""
    from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir
    (px, py, pz), (dx, dy, dz) = HINGE_AXIS
    tr = gp_Trsf()
    tr.SetRotation(gp_Ax1(gp_Pnt(px, py, pz), gp_Dir(dx, dy, dz)), math.radians(-deg))
    return transform(shape, tr)


def half_space_cut(shape, y_plane, keep="in"):
    """Cut a foot at Y = y_plane (box coordinates); keep the part toward the box's center ("in")."""
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
    from OCP.gp import gp_Pnt
    big = 1000.0
    if y_plane > 0:
        tool = BRepPrimAPI_MakeBox(gp_Pnt(-big, y_plane, -big), gp_Pnt(big, big, big)).Shape()
    else:
        tool = BRepPrimAPI_MakeBox(gp_Pnt(-big, -big, -big), gp_Pnt(big, y_plane, big)).Shape()
    c = BRepAlgoAPI_Cut(shape, tool)
    c.Build()
    return c.Shape()


def bbox(shape):
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, b, False, False)
    return list(b.Get())


def common_volume(a, b):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    c = BRepAlgoAPI_Common(a, b)
    c.Build()
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(c.Shape(), g)
    return g.Mass()


def distance(a, b):
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    d = BRepExtrema_DistShapeShape(a, b)
    d.Perform()
    if not d.IsDone():
        return None, None, None
    return d.Value(), d.PointOnShape1(1), d.PointOnShape2(1)


def to_mesh(shape, tol=0.15, ang=0.35):
    """Triangulate an OCC shape -> (vertices (n,3), faces (m,3))."""
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    from OCP.BRep import BRep_Tool
    from OCP.TopLoc import TopLoc_Location
    BRepMesh_IncrementalMesh(shape, tol, False, ang, True)
    vs, fs, off = [], [], 0
    e = TopExp_Explorer(shape, TopAbs_FACE)
    while e.More():
        f = TopoDS.Face_s(e.Current())
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f, loc)
        if tri is not None:
            t = loc.Transformation()
            n = tri.NbNodes()
            for i in range(1, n + 1):
                p = tri.Node(i).Transformed(t)
                vs.append((p.X(), p.Y(), p.Z()))
            rev = f.Orientation() == TopAbs_REVERSED
            for i in range(1, tri.NbTriangles() + 1):
                a, b, c = tri.Triangle(i).Get()
                fs.append((off + a - 1, off + c - 1, off + b - 1) if rev else (off + a - 1, off + b - 1, off + c - 1))
            off += n
        e.Next()
    return np.array(vs, float).reshape(-1, 3), np.array(fs, int).reshape(-1, 3)


# ---------------------------------------------------------------------------------------------------------------------
# FT-1's parts (built from cad/ft_model.py, cached as BREP)
FT1_CACHE = pathlib.Path(os.environ.get("FT1_CACHE", "/tmp/ft1-build"))


def ft1_parts():
    """[(row, shape)] for every FT-1 part; builds the cache with ft_model.build('FT-1') if it is missing."""
    from OCP.TopoDS import TopoDS_Shape
    from OCP.BRepTools import BRepTools
    from OCP.BRep import BRep_Builder
    if not (FT1_CACHE / "parts.json").exists():
        subprocess.run([sys.executable, "-P", str(HERE / "build_ft1.py"), str(FT / "cad"), str(FT1_CACHE), "FT-1"],
                       check=True)
    rows = json.load(open(FT1_CACHE / "parts.json"))
    out = []
    for r in rows:
        s = TopoDS_Shape()
        BRepTools.Read_s(s, str(FT1_CACHE / "parts" / f"{r['i']:03d}.brep"), BRep_Builder())
        out.append((r, s))
    return out


ON_THE_BOX = ("E1", "E8", "MK-01", "MK-02", "MK-06", "MK-07", "MK-10", "MK-12", "MK-15", "MK-19", "MK-20", "MK-21",
              "MK-24", "MK-25", "MK-26", "MK-27", "MK-28", "MK-30", "M1d", "M1e", "M3", "H1", "H2", "H3", "H4", "MON1",
              "MON2", "MON3", "MON5", "MON6", "S5", "L8b", "G3b", "C7")


def is_frame(row):
    """Parts that stay put when the box rises on its feet: the frame and everything not carried by the box."""
    if row["pid"] in ON_THE_BOX:
        return False
    return row["i"] != 105            # the Saginaw's mounting screws: replaced by this job's hold-down


# ---------------------------------------------------------------------------------------------------------------------
# tools (box coordinates; dimensions from the makers' data where named, else generic and marked so)
TOOLS = dict(
    hacksaw=dict(name="12 in. hacksaw, bi-metal blade 12 x 1/2 x 0.025 in., 24 TPI (frame: 100 mm throat)",
                 blade=(305.0, 12.7, 0.64), kerf=0.90, throat=100.0, frame_bar=(22.0, 12.0)),
    multitool=dict(name="Oscillating multi-tool, 32 mm bi-metal or carbide plunge blade, cranked (flush-cut) shank",
                   blade_w=32.0, blade_l=40.0, blade_t=0.8, crank=9.0, head=(56.0, 75.0), body=(52.0, 200.0)),
    grinder=dict(name="4-1/2 in. angle grinder, 115 x 1.0 mm cut-off wheel, type 1A guard",
                 wheel=(115.0, 1.0), nut=(38.0, 6.0), gear=(62.0, 66.0), body=(64.0, 250.0), guard_r=62.0),
    bandsaw=dict(name="Vertical band saw, 1/2 in. blade, guide 60 x 60 mm", blade=(12.7, 0.64), kerf=1.0,
                 guide=(60.0, 60.0, 50.0)),
    endmill=dict(name="Haas DM-1 T6: 1/2 in. bull-nose end mill, 1.25 LOC, 0.06 R, in an ER32 holder",
                 d=12.7, loc=31.75, stick=28.0, holder=(50.0, 45.0)),
    drill=dict(name="6.6 mm cobalt jobber drill (DIN 338: 101 long, 63 flute) in a 1/2 in. keyed chuck (Ø47.6 x 82)",
               d=6.6, L=101.0, flute=63.0, chuck=(47.6, 82.0), grip=30.0),
    key=dict(name="4 mm ball-end hex key or bit (ISO 7380 M6 button head)", r=2.31, L=260.0),
    driver=dict(name="1/4 in. drive extension with a 4 mm ball-end hex socket", r=6.35, socket=(7.5, 32.0), L=260.0),
)
