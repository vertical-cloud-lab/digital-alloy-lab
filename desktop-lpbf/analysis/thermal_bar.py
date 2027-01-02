"""3D steady CalculiX model of the B3 module (112 x 51 mm plate, 20 mm stroke; tensile-bars.md §10.3, issue #338, PR #266).

thermal_module.py's model is axisymmetric and can't draw B3's rectangular plate. This one answers, in 3D and with
thermal_module.py's materials, contact layers and boundary conditions:
  - the heater power that holds the plate top center at 200 C, and where it goes (the study's hand estimate of the
    loss: 99-134 W, the L75's FEA end / start powers x 1.37 for the longer perimeter);
  - how much cooler the plate's ends, sides and corners run than its middle (hand estimate 1-3 K);
  - what the bore seal, the port O-ring, the rod-gland O-rings, the coupling face (magnet) and the block see.

Model: a quarter (x >= 0, y >= 0; both planes are planes of symmetry, adiabatic). Every part of the module is a prism in z
(a plan outline extruded over a z range), so the mesh is a 2D gmsh mesh of the quarter plan with every outline in it,
extruded layer by layer through every z level. Each wedge (C3D6) takes the material of the part at its plan region and
z layer, or is left out (argon inside the cylinder below the head and inside the hollow rod: adiabatic, as in
thermal_module.py). Geometry from cad/module_params.py and cad/modules_low.py (add_bar_module, block_layout), with:
  - plate 112 x 51 x 10 (6061, R4.8 corners) in the bore (R5, 316L; module_params: 112.52 x 51.4 since 2026-12-09, 112.4 x
    51.4 before): a 0.26 mm argon gap a side along x and 0.2 mm across, both drawn 0.2 mm wide with the conductance kept;
  - heater block 111.8 x 50.8 x 14 (6061): its 0.3 mm gap is drawn 0.2 mm wide with argon's conductivity x 0.2/0.3 (the
    same conductance; thermal_module.py draws thin layers the same way, k = h t), so the plate, block and head share one
    outline; the plate-block face is a 0.1 mm layer of 5000 W/m2K (graphite foil), as thermal_module.py;
  - six 50 W cartridges, Ø6, vertical from below, at (x, y) = (-37, +/-12.7), (0, +/-12.7), (37, +/-12.7): the heat is
    a body flux in the 13 mm of each cartridge inside the block (the 9 mm below the block, in the break, is left out);
  - the 8 mm break: argon and radiation through the two shields smeared into one conductivity (thermal_module.k_break),
    four Macor Ø8 posts at (+/-48, +/-16) (modules_low.block_layout), each bored Ø3.4 for an M3 316 stack screw, drawn as a
    Ø3.4 cylinder whose conductivity passes one screw's calibrated conductance (thermal_module.stack_screw_link; B3 uses
    L75's screws);
  - the 18 mm 6061 piston head with the felt/PTFE bore seal on its rim (thermal_module.py's band: 2 mm deep, 6 mm tall,
    8 mm under the head's top);
  - the 316L body: port plug (module_params.PORT_RECT, 119 x 100 R12 since 2026-12-09, 0.1 mm argon side gap to the
    floor), its 6 mm flange in the floor's rebate
    (0.2 mm air side gap, top face on the rebate's ceiling at 1500 W/m2K as thermal_module.py's module flange, with the
    3.53 mm FKM port seal in its groove), and below the floor the body with 10 mm walls (modules_low.BAR_WALL) down to its
    bottom at z_p_min - STACK = -72; a 14 mm 316L gland plate under it with the two FKM rod glands;
  - L75's rod (5/8 in. x 0.065 in. 316), 161 mm, with the rod end (316 cap, potting, 430 striker) and its coupling face;
  - the 6061 chamber floor, 20 mm (14 over the rebate), out to r = 120 mm, its edge held at the chamber temperature.
Boundary conditions as thermal_module.py: plate top (and the gap and plug tops) argon film h = 17 (50/D)^0.5 W/m2K with
D = 51 mm (the plate's length along the cross-flow, y) plus radiation (powder eps 0.5) to the chamber; module outside
under the floor and the rod 5 W/m2K plus eps 0.3 to 25 C; coupling face 10 W/m2K; floor top and underside adiabatic.

Run:  OMP_NUM_THREADS=1 python desktop-lpbf/analysis/thermal_bar.py        build start (z_p 0) and build end (z_p -20), 25 C
      python desktop-lpbf/analysis/thermal_bar.py start                       build start only (or: end); one process per
                                                                             case runs them side by side
      python desktop-lpbf/analysis/thermal_bar.py collect                     b3_3d.json and .md from the solved cases
      python desktop-lpbf/analysis/thermal_bar.py report                      rewrite b3_3d.md from b3_3d.json
      The mesh: THERMAL_BAR_H (plan element size inside the module, mm; default 2.5), THERMAL_BAR_HGAP (along the 0.2 mm
      strips; 0.5), THERMAL_BAR_HDET (along the other outlines; 1.0), THERMAL_BAR_DZ (layer height; 3.0, twice that below
      the piston head except in the gland plate). Each solved case goes to /tmp/thermal-bar (THERMAL_BAR_RUN) as <case>__<mesh>.json; collect takes
      the finest mesh's cases as the result and every mesh's as the mesh check. Results: analysis/out/thermal/b3_3d.{md,json}
      and b3_plate_top.png. The default mesh is about 130,000 nodes, 1-2 min per ccx solve on one core, 3-4 solves per
      case; THERMAL_BAR_H=2 THERMAL_BAR_HGAP=0.4 THERMAL_BAR_HDET=0.8 THERMAL_BAR_DZ=2.5 is the finer check (about
      230,000 nodes, 3-4 min per solve).
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("THERMAL_RUN", "/tmp/thermal-bar")
import thermal_module as TM  # noqa: E402

MP = TM.MP
OUT = HERE / "out" / "thermal"
RUN = pathlib.Path(os.environ.get("THERMAL_BAR_RUN", "/tmp/thermal-bar"))
KEY = "B3"
H_PLAN = float(os.environ.get("THERMAL_BAR_H", "2.5"))
H_GAP = float(os.environ.get("THERMAL_BAR_HGAP", "0.5"))
H_DET = float(os.environ.get("THERMAL_BAR_HDET", "1.0"))
DZ = float(os.environ.get("THERMAL_BAR_DZ", "3.0"))
MESH_TAG = f"h{H_PLAN:g}_g{H_GAP:g}_d{H_DET:g}_z{DZ:g}"

M = MP.MODULES[KEY]
BAR_WALL = 10.0                                   # modules_low.BAR_WALL: the body's walls under the flange (module_params: 6, the minimum)
BX, BY = M["bore_xy"][0] / 2, M["bore_xy"][1] / 2
BR = M["bore_r"]
GAP_IN = M["plate_clear"]                         # 0.2 mm: the drawn strip round the plate (and, by the k scaling, block and head)
PXT, PYT = M["plate_xy"][0] / 2, M["plate_xy"][1] / 2   # the plate's true half-sizes (112 x 51)
GAP_X, GAP_Y = BX - PXT, BY - PYT                 # its true gaps a side: 0.26 along x (the ends) since 2026-12-09, 0.20 across
BINIT = (112.4, 51.4)                             # the study's bore, which the first run of this model had (b3_3d.md §4)
HEATERS_XY = [(x, 12.7) for x in (0.0, 37.0)]     # quarter: the x = 0 one is cut in half by the symmetry plane
POSTS_XY = [(48.0, 16.0)]                         # Macor posts, Ø8, bored Ø3.4 for the stack screw (modules_low.block_layout)
POST_D, SCREW_HOLE = 8.0, TM.like(KEY, TM.SCREW)["hole"]
HEATER_R = M["heater_d"] / 2
PR, RB, PS = MP.PORT_RECT, MP.PORT_REBATE, MP.PORT_SEAL
ROD_OD, ROD_ID = MP.ROD_OD, MP.ROD_ID
RRI, RRO = ROD_ID / 2, ROD_OD / 2
RG = RRO + TM.GLAND_CLR
R_GROOVE = RG + TM.GLAND_DEPTH                    # thermal_module.py's rod-gland O-ring band: rod OD to the clearance + 2.3 mm
# the two 0.1 mm gaps (the plug's side gap in the port, the rod's clearance in the gland plate) are drawn 0.2 mm wide with the
# gas's conductivity doubled (the same conductance), so the plan mesh's finest triangles stay ~0.4 mm along them
GAP_W = 0.2
PLUG_FIT = GAP_W                                  # plug outline 0.2 mm inside the port (the plug is drawn 0.1 mm smaller a side)
RG_M = RRO + GAP_W
OX, OY, OR = BX + BAR_WALL, BY + BAR_WALL, BR + BAR_WALL

# extra materials: the block and head gaps drawn 0.2 mm wide, and one stack screw as a Ø3.4 cylinder
K_GAPB_SCALE = GAP_IN / MP.CLEAR["A"]["block"]
TM.MATS["ARGON_B"] = (lambda T: TM.k_ar(T) * K_GAPB_SCALE, 1.6, 520.0)
# the plate's strip is drawn GAP_IN wide all round; at the ends (outward normal nearer x than y) its true width is GAP_X, so
# its argon there carries GAP_X's conductance, as the block's and head's strips carry 0.3 mm's
TM.MATS["ARGON_PX"] = (lambda T: TM.k_ar(T) * GAP_IN / GAP_X, 1.6, 520.0)
TM.MATS["ARGON_P"] = (lambda T: TM.k_ar(T) * GAP_W / PR["fit"], 1.6, 520.0)
TM.MATS["ARGON_G"] = (lambda T: TM.k_ar(T) * GAP_W / TM.GLAND_CLR, 1.6, 520.0)
_lk = TM.stack_screw_link(KEY, "316")
A_HOLE = math.pi * SCREW_HOLE ** 2 / 4
TM.MATS["SCR316_B3"] = (_lk["G_screw"] * MP.BREAK_T * 1e-3 / (A_HOLE * 1e-6), 8000.0, 500.0)
RODLIKE = ("ROD", "RODCAP", "POTTING", "STRIKER")


# ---------------------------------------------------------------- plan (x, y) outlines
def in_rrect(x, y, a, b, r):
    """Point(s) inside the rounded rectangle |x| <= a, |y| <= b with corner radius r (centered on the axis)."""
    x, y = np.abs(x), np.abs(y)
    dx, dy = x - (a - r), y - (b - r)
    corner = (dx > 0) & (dy > 0)
    return np.where(corner, dx ** 2 + dy ** 2 <= r ** 2, (x <= a) & (y <= b))


def plan_regions(cx, cy):
    """Boolean masks of every plan outline at the triangle centroids."""
    r = np.hypot(cx, cy)
    d = {}
    d["inner"] = in_rrect(cx, cy, BX - GAP_IN, BY - GAP_IN, BR - GAP_IN)            # plate / block / head outline
    d["bore"] = in_rrect(cx, cy, BX, BY, BR)
    ddx, ddy = np.abs(cx) - (BX - BR), np.abs(cy) - (BY - BR)
    d["xend"] = (ddx > 0) & (ddx > ddy)                                            # the ends and the x half of each corner
    d["seal_in"] = in_rrect(cx, cy, BX - TM.SEAL_DEPTH, BY - TM.SEAL_DEPTH, BR - TM.SEAL_DEPTH)
    d["body"] = in_rrect(cx, cy, OX, OY, OR)
    d["plug"] = in_rrect(cx, cy, PR["x"] - PLUG_FIT, PR["y"] - PLUG_FIT, PR["r"] - PLUG_FIT)
    d["port"] = in_rrect(cx, cy, PR["x"], PR["y"], PR["r"])
    d["flange"] = in_rrect(cx, cy, RB["x"] - RB["fit"], RB["y"] - RB["fit"], RB["r"] - RB["fit"])
    d["rebate"] = in_rrect(cx, cy, RB["x"], RB["y"], RB["r"])
    d["groove"] = (in_rrect(cx, cy, PS["x"] + PS["width"], PS["y"] + PS["width"], PS["r"] + PS["width"])
                   & ~in_rrect(cx, cy, PS["x"], PS["y"], PS["r"]))
    d["floor"] = r <= TM.R_FLOOR
    d["rod_in"], d["rod_out"], d["gland_clr"], d["gland_groove"] = r < RRI, r < RRO, r < RG_M, r < R_GROOVE
    d["heater"] = np.zeros_like(r, bool)
    for hx, hy in HEATERS_XY:
        d["heater"] |= np.hypot(cx - hx, cy - hy) < HEATER_R
    d["post"], d["screw"] = np.zeros_like(r, bool), np.zeros_like(r, bool)
    for px, py in POSTS_XY:
        rr = np.hypot(cx - px, cy - py)
        d["post"] |= rr < POST_D / 2
        d["screw"] |= rr < SCREW_HOLE / 2
    return d


def sdf_rrect(x, y, a, b, r):
    """Signed distance to the rounded rectangle's outline (negative inside)."""
    qx, qy = abs(x) - (a - r), abs(y) - (b - r)
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


# every plan outline: (name, kind, size class); kind ("rr", a, b, r) or ("c", x, y, r). Size class "gap" bounds a 0.2 mm strip
OUTLINES = [("inner", ("rr", BX - GAP_IN, BY - GAP_IN, BR - GAP_IN), "gap"), ("bore", ("rr", BX, BY, BR), "gap"),
            ("seal_in", ("rr", BX - TM.SEAL_DEPTH, BY - TM.SEAL_DEPTH, BR - TM.SEAL_DEPTH), "detail"),
            ("body", ("rr", OX, OY, OR), "detail"),
            ("plug", ("rr", PR["x"] - PLUG_FIT, PR["y"] - PLUG_FIT, PR["r"] - PLUG_FIT), "gap"),
            ("port", ("rr", PR["x"], PR["y"], PR["r"]), "gap"),
            ("flange", ("rr", RB["x"] - RB["fit"], RB["y"] - RB["fit"], RB["r"] - RB["fit"]), "gap"),
            ("rebate", ("rr", RB["x"], RB["y"], RB["r"]), "gap"),
            ("groove_in", ("rr", PS["x"], PS["y"], PS["r"]), "detail"),
            ("groove_out", ("rr", PS["x"] + PS["width"], PS["y"] + PS["width"], PS["r"] + PS["width"]), "detail"),
            ("floor", ("c", 0.0, 0.0, TM.R_FLOOR), "floor"),
            ("rod_in", ("c", 0.0, 0.0, RRI), "detail"), ("rod_out", ("c", 0.0, 0.0, RRO), "gap"),
            ("gland_clr", ("c", 0.0, 0.0, RG_M), "gap"), ("gland_groove", ("c", 0.0, 0.0, R_GROOVE), "detail")]
OUTLINES += [(f"heater{i}", ("c", hx, hy, HEATER_R), "detail") for i, (hx, hy) in enumerate(HEATERS_XY)]
OUTLINES += [(f"post{i}", ("c", px, py, POST_D / 2), "detail") for i, (px, py) in enumerate(POSTS_XY)]
OUTLINES += [(f"screw{i}", ("c", px, py, SCREW_HOLE / 2), "detail") for i, (px, py) in enumerate(POSTS_XY)]


def _dist(kind, x, y):
    if kind[0] == "rr":
        return abs(sdf_rrect(x, y, *kind[1:]))
    return abs(math.hypot(x - kind[1], y - kind[2]) - kind[3])


def plan_mesh(h_plate=H_PLAN, h_gap=H_GAP, h_detail=H_DET):
    """Quarter-plan triangle mesh (gmsh OCC: every outline as a surface, fragmented into one conformal partition). Sizes:
    h_gap along the 0.2 mm strips, h_detail at the other outlines, h_plate inside the module, growing to 4 h_plate at r = 120."""
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("b3plan")
    occ = gmsh.model.occ
    Rf = TM.R_FLOOR
    quarter = occ.addRectangle(0, 0, 0, Rf + 5, Rf + 5)
    shapes = []
    for _, kind, _ in OUTLINES:
        if kind[0] == "rr":
            _, a, b, r = kind
            shapes.append(occ.addRectangle(-a, -b, 0, 2 * a, 2 * b, roundedRadius=r))
        else:
            _, x, y, r = kind
            shapes.append(occ.addDisk(x, y, 0, r, r))
    occ.synchronize()
    cut = []
    for sh in shapes:                                         # each outline clipped to the quarter
        out, _ = occ.intersect([(2, sh)], [(2, quarter)], removeObject=True, removeTool=False)
        cut += out
    occ.remove([(2, quarter)], recursive=True)
    occ.fragment(cut[:1], cut[1:])
    occ.synchronize()
    groups = {"gap": [], "detail": [], "floor": []}
    for _, c in gmsh.model.getEntities(1):
        t0, t1 = gmsh.model.getParametrizationBounds(1, c)
        x, y, _ = gmsh.model.getValue(1, c, [0.5 * (t0[0] + t1[0])])
        if abs(x) < 1e-7 or abs(y) < 1e-7:
            continue                                          # on a symmetry plane
        name, kind, cls = min(OUTLINES, key=lambda o: _dist(o[1], x, y))
        assert _dist(kind, x, y) < 1e-4, (c, x, y, name)
        groups[cls].append(c)
    fields = []
    for cls, hmin, dmin, dmax in (("gap", h_gap, 0.25, 3.0), ("detail", h_detail, 0.0, 3.0)):
        f1 = gmsh.model.mesh.field.add("Distance")
        gmsh.model.mesh.field.setNumbers(f1, "CurvesList", groups[cls])
        gmsh.model.mesh.field.setNumber(f1, "Sampling", 600)
        f2 = gmsh.model.mesh.field.add("Threshold")
        gmsh.model.mesh.field.setNumber(f2, "InField", f1)
        gmsh.model.mesh.field.setNumber(f2, "SizeMin", hmin)
        gmsh.model.mesh.field.setNumber(f2, "SizeMax", 4 * h_plate)
        gmsh.model.mesh.field.setNumber(f2, "DistMin", dmin)
        gmsh.model.mesh.field.setNumber(f2, "DistMax", dmax + 4 * h_plate)
        fields.append(f2)
    f3 = gmsh.model.mesh.field.add("MathEval")              # h_plate inside the flange, 4 h_plate at the floor's edge
    gmsh.model.mesh.field.setString(f3, "F", f"{h_plate} * (1 + 3 * max(0, sqrt(x*x + y*y) - 75) / {Rf - 75})")
    fields.append(f3)
    f4 = gmsh.model.mesh.field.add("Min")
    gmsh.model.mesh.field.setNumbers(f4, "FieldsList", fields)
    gmsh.model.mesh.field.setAsBackgroundMesh(f4)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.model.mesh.generate(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    xy = np.asarray(xyz).reshape(-1, 3)[:, :2]
    idx = {int(t): i for i, t in enumerate(tags)}
    tris = []
    for et, _, enodes in zip(*gmsh.model.mesh.getElements(2)):
        if et == 2:
            tris.append(np.asarray(enodes, int).reshape(-1, 3))
    tri = np.vectorize(idx.get)(np.concatenate(tris))
    gmsh.finalize()
    # drop the quarter square's corner beyond r = 120 and unused nodes; make every triangle counterclockwise
    c = xy[tri].mean(axis=1)
    tri = tri[np.hypot(c[:, 0], c[:, 1]) <= TM.R_FLOOR]
    a = xy[tri]
    area2 = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1])
    tri[area2 < 0] = tri[area2 < 0][:, [0, 2, 1]]
    used = np.unique(tri)
    remap = -np.ones(len(xy), int)
    remap[used] = np.arange(len(used))
    return xy[used], remap[tri]


# ---------------------------------------------------------------- z levels and the material of every (triangle, layer)
def levels(z_p):
    """z of every interface for a plate top at z_p, and the named levels."""
    L = {}
    L["zp"] = z_p
    L["zpb"] = z_p - MP.PLATE_T
    L["zbb"] = L["zpb"] - MP.BLOCK_T
    L["zht"] = L["zbb"] - MP.BREAK_T
    L["zhb"] = L["zht"] - MP.HEAD_T
    L["zre"] = L["zhb"] - MP.ROD_L
    L["zcap"] = L["zre"] + MP.ROD_END_T
    L["zstr"] = L["zre"] + TM.STRIKER_T
    L["zht_heat"] = L["zpb"] - 1.0                           # cartridge top: 1 mm under the block's top (block_layout heater_top)
    L["zs1"] = L["zht"] - TM.SEAL_BELOW_HEAD_TOP
    L["zs0"] = L["zs1"] - TM.SEAL_H
    L["zF"] = -MP.FLOOR_T
    L["zR"] = -MP.FLOOR_T + RB["depth"]                      # rebate ceiling, -14
    L["zG"] = L["zR"] - PS["depth"]                          # port-seal groove bottom
    L["zBT"] = MP.z_p_min(KEY) - MP.STACK                    # body bottom, -72
    L["zBB"] = L["zBT"] - MP.BOT_FLANGE_T
    g1 = L["zBT"] - TM.GLAND_INSET
    g2 = L["zBB"] + TM.GLAND_INSET
    L["gl1"] = (g1 - TM.GLAND_W / 2, g1 + TM.GLAND_W / 2)
    L["gl2"] = (g2 - TM.GLAND_W / 2, g2 + TM.GLAND_W / 2)
    zs = {0.0, L["zp"], L["zpb"], L["zpb"] - TM.T_PB, L["zbb"], L["zht"], L["zhb"], L["zre"], L["zcap"], L["zstr"], L["zht_heat"],
          L["zs1"], L["zs0"], L["zF"], L["zR"], L["zR"] - TM.T_FF, L["zG"], L["zBT"], L["zBB"], *L["gl1"], *L["gl2"]}
    zs = sorted(round(z, 6) for z in zs)
    out = [zs[0]]
    for a, b in zip(zs[:-1], zs[1:]):
        dz = DZ if b > L["zhb"] - 1e-9 or (L["zBB"] - 1e-9 < a and b < L["zBT"] + 1e-9) else 2 * DZ
        n = max(1, math.ceil((b - a) / dz - 1e-9))
        out += [a + (b - a) * k / n for k in range(1, n + 1)]
    return np.array(out), L


def materials(reg, zm, L):
    """Material name (TM.MATS key) of every triangle at the layer whose mid-height is zm; None = no element."""
    n = len(reg["bore"])
    mat = np.full(n, None, object)
    tag = np.full(n, "", object)                             # region tag for the post-processing

    def put(mask, m, t):
        mat[mask] = m
        tag[mask] = t
    inner, bore, strip = reg["inner"], reg["bore"], reg["bore"] & ~reg["inner"]
    zp, zpb, zbb, zht, zhb = L["zp"], L["zpb"], L["zbb"], L["zht"], L["zhb"]
    # chamber floor and the module body (fixed)
    if L["zR"] < zm < 0:
        put(reg["floor"] & ~reg["port"], "AL6061", "floor")
        put(reg["port"] & ~reg["plug"], "ARGON_P", "pgap")               # plug side gap (chamber side of the port seal)
        put(reg["plug"] & ~bore, "SS316L", "body")
    elif L["zF"] < zm < L["zR"]:
        put(reg["floor"] & ~reg["rebate"], "AL6061", "floor")
        put(reg["rebate"] & ~reg["flange"], "AIR", "fgap")               # flange side gap (air side of the port seal)
        put(reg["flange"] & ~bore, "SS316L", "body")
        if zm > L["zR"] - TM.T_FF:
            put(reg["flange"] & ~reg["port"], "C_FF", "cff")             # flange top on the rebate's ceiling
        if zm > L["zG"]:
            put(reg["groove"] & reg["flange"], "FKM", "oring")           # port seal
    elif L["zBT"] < zm < L["zF"]:
        put(reg["body"] & ~bore, "SS316L", "body")
    elif L["zBB"] < zm < L["zBT"]:
        put(reg["body"] & ~reg["gland_clr"], "SS316L", "botfl")
        put(reg["gland_clr"] & ~reg["rod_out"], "ARGON_G", "ggap")
        if L["gl1"][0] < zm < L["gl1"][1] or L["gl2"][0] < zm < L["gl2"][1]:
            put(reg["gland_groove"] & ~reg["rod_out"], "FKM", "goring")
    # powder cake over a lowered plate
    if zp < zm < 0:
        put(bore, "POWDER", "cake")
    # the heater stack
    if zpb < zm < zp:
        put(inner, "AL6061", "plate")
        put(strip, "ARGON", "gap_p")
        if abs(GAP_X - GAP_IN) > 1e-9:
            put(strip & reg["xend"], "ARGON_PX", "gap_p")
    elif zbb < zm < zpb:
        if zm > zpb - TM.T_PB:
            put(inner, "C_PB", "cpb")
        else:
            put(inner, "AL6061", "block")
            if zm < L["zht_heat"]:
                put(reg["heater"] & inner, "AL6061", "heater")
        put(strip, "ARGON_B", "gap_b")
    elif zht < zm < zbb:
        put(bore, "BREAK", "brk")
        put(reg["post"], "MACOR", "macor")
        put(reg["screw"], "SCR316_B3", "scr")
    elif zhb < zm < zht:
        put(inner, "AL6061", "head")
        put(strip, "ARGON_B", "gap_h")
        if L["zs0"] < zm < L["zs1"]:
            put(bore & ~reg["seal_in"], "SEAL", "seal")
    # the rod and its end
    if L["zcap"] < zm < zhb:
        put(reg["rod_out"] & ~reg["rod_in"], "SS316L", "rod")
    elif L["zstr"] < zm < L["zcap"]:
        put(reg["rod_out"] & ~reg["rod_in"], "SS316L", "rodcap")
        put(reg["rod_in"], "POTTING", "potting")
    elif L["zre"] < zm < L["zstr"]:
        put(reg["rod_out"], "SS430", "striker")
    return mat, tag


# ---------------------------------------------------------------- the 3D mesh
class Mesh3:
    def __init__(self, xy, tri, z_p):
        self.xy, self.tri = xy, tri
        self.zl, self.L = levels(z_p)
        c = xy[tri].mean(axis=1)
        self.reg = plan_regions(c[:, 0], c[:, 1])
        nt, nl = len(tri), len(self.zl) - 1
        mats = np.full((nl, nt), None, object)
        tags = np.full((nl, nt), "", object)
        for k in range(nl):
            mats[k], tags[k] = materials(self.reg, 0.5 * (self.zl[k] + self.zl[k + 1]), self.L)
        self.mats, self.tags = mats, tags
        act = mats != None  # noqa: E711
        K, T = np.nonzero(act)
        self.K, self.T = K, T                                # element e: layer K[e], triangle T[e]
        nn = len(xy)
        conn = np.concatenate([tri[T] + nn * K[:, None], tri[T] + nn * (K[:, None] + 1)], axis=1)
        used = np.unique(conn)
        self.nid = np.zeros(nn * (nl + 1), int)
        self.nid[used] = np.arange(1, len(used) + 1)
        self.used = used
        self.conn = self.nid[conn]
        self.emat = mats[K, T].astype(str)
        self.etag = tags[K, T].astype(str)
        self.eid = -np.ones((nl, nt), int)
        self.eid[K, T] = np.arange(len(K))
        self.nn, self.nl, self.nt = nn, nl, nt
        self.z_p = z_p
        self._faces()

    def node_xyz(self, g):
        """Coordinates of global lattice node(s) g (index = layer * nn + plan node)."""
        k, i = np.divmod(g, self.nn)
        return np.column_stack([self.xy[i, 0], self.xy[i, 1], self.zl[k]])

    def _faces(self):
        """Free faces, classified as thermal_module.Mesh._classify does: 'top' (chamber), 'under' (air under the floor),
        'rod' (rod in air), 'rodend' (coupling face), or adiabatic (floor top/underside, inside the cylinder or the rod)."""
        tri, nl = self.tri, self.nl
        # plan neighbors across each triangle edge (edge j: nodes j, j+1)
        edges = {}
        for t, (a, b, c) in enumerate(tri):
            for j, (p, q) in enumerate(((a, b), (b, c), (c, a))):
                edges.setdefault((min(p, q), max(p, q)), []).append((t, j))
        nb = -np.ones((len(tri), 3), int)
        for lst in edges.values():
            if len(lst) == 2:
                (t1, j1), (t2, j2) = lst
                nb[t1, j1], nb[t2, j2] = t2, t1
        self.nb = nb
        L = self.L
        out = {"top": [], "under": [], "rod": [], "rodend": []}
        xy = self.xy
        for e in range(len(self.K)):
            k, t = self.K[e], self.T[e]
            tg = self.etag[e]
            cands = []
            if k == 0 or self.eid[k - 1, t] < 0:
                cands.append((1, None))
            if k == nl - 1 or self.eid[k + 1, t] < 0:
                cands.append((2, None))
            for j in range(3):
                n2 = nb[t, j]
                if n2 < 0 or self.eid[k, n2] < 0:
                    cands.append((3 + j, n2))
            for f, n2 in cands:
                z0, z1 = self.zl[k], self.zl[k + 1]
                if f in (1, 2):
                    pc = xy[tri[t]].mean(axis=0)
                    zc = z0 if f == 1 else z1
                else:
                    p, q = tri[t][[j for j in range(3)][f - 3]], tri[t][(f - 3 + 1) % 3]
                    pc = 0.5 * (xy[p] + xy[q])
                    zc = 0.5 * (z0 + z1)
                    if n2 < 0 and (abs(pc[0]) < 1e-6 or abs(pc[1]) < 1e-6):
                        continue                                  # symmetry plane: adiabatic
                    if n2 < 0 and tg == "floor":
                        continue                                  # floor edge at r = 120: held at the chamber temperature
                rr = math.hypot(*pc)
                if f == 2 and abs(zc) < 1e-9:
                    if tg != "floor":
                        out["top"].append((e, f))
                elif tg == "floor":
                    continue                                      # floor top and underside adiabatic
                elif tg.upper() in RODLIKE and f == 1 and abs(zc - L["zre"]) < 1e-9:
                    out["rodend"].append((e, f))
                elif tg.upper() in RODLIKE and (f in (1, 2) and rr < RRI or f > 2 and rr < RRI + 1e-3):
                    continue                                      # inside the hollow rod
                elif in_rrect(pc[0], pc[1], BX + 1e-3, BY + 1e-3, BR + 1e-3) and L["zBT"] - 1e-9 <= zc <= L["zhb"] + 1e-9 and f != 2 or \
                        (f == 2 and in_rrect(pc[0], pc[1], BX, BY, BR) and L["zBT"] - 1e-9 <= zc < L["zhb"] - 1e-9):
                    continue                                      # argon inside the cylinder, below the piston head
                else:
                    assert zc < -MP.FLOOR_T + 1e-6 or (f > 2 and zc < -MP.FLOOR_T + RB["depth"]), (tg, f, pc, zc)
                    out["rod" if tg.upper() in RODLIKE else "under"].append((e, f))
        self.bc = out

    def edge_nodes(self):
        """Nodes on the floor's outer edge (r = 120)."""
        g = self.used
        p = self.node_xyz(g)
        on = (np.abs(np.hypot(p[:, 0], p[:, 1]) - TM.R_FLOOR) < 1e-3) & (p[:, 2] > -MP.FLOOR_T - 1e-6)
        return self.nid[g[on]]


# ---------------------------------------------------------------- ccx deck, solve, post-processing
FACE_NODES = {1: (0, 2, 1), 2: (3, 4, 5), 3: (0, 1, 4, 3), 4: (1, 2, 5, 4), 5: (2, 0, 3, 5)}   # C3D6 faces (local nodes)


def _lines(ids, per=16):
    return TM._lines(ids, per)


def write_inp(job, ms, case, P_quarter, T0=None):
    L = ["*HEADING", job, "*NODE"]
    p = ms.node_xyz(ms.used)
    for n, (x, y, z) in zip(ms.nid[ms.used], p):
        L.append(f"{n}, {x:.6f}, {y:.6f}, {z:.6f}")
    L.append("*ELEMENT, TYPE=C3D6, ELSET=EALL")
    for e, row in enumerate(ms.conn):
        L.append(f"{e + 1}, " + ", ".join(map(str, row)))
    for mat in sorted(set(ms.emat)):
        L += [f"*ELSET, ELSET=M_{mat}"] + _lines(np.nonzero(ms.emat == mat)[0] + 1)
    L += ["*ELSET, ELSET=R_HEATER"] + _lines(np.nonzero(ms.etag == "heater")[0] + 1)
    for mat in sorted(set(ms.emat)):
        k, rho, c = TM.MATS[mat]
        L += [f"*MATERIAL, NAME={mat}", "*CONDUCTIVITY"]
        if callable(k):
            L += [f"{k(T):.6g}, {T:.1f}" for T in np.arange(0.0, 801.0, 50.0)]
        else:
            L.append(f"{k:.6g}")
        L += ["*DENSITY", f"{rho * 1e-12:.6g}", "*SPECIFIC HEAT", f"{c * 1e6:.6g}"]
        L.append(f"*SOLID SECTION, ELSET=M_{mat}, MATERIAL={mat}")
    nall = ms.nid[ms.used]
    L += ["*NSET, NSET=NALL"] + _lines(nall)
    L += ["*NSET, NSET=NEDGE"] + _lines(ms.edge_nodes())
    bcsets = []
    for grp, faces in ms.bc.items():
        for f in range(1, 6):
            els = [e + 1 for e, ff in faces if ff == f]
            if els:
                nm = f"B_{grp.upper()}_F{f}"
                L += [f"*ELSET, ELSET={nm}"] + _lines(els)
                bcsets.append((grp, f, nm))
    L.append("*PHYSICAL CONSTANTS, ABSOLUTE ZERO=-273.15, STEFAN BOLTZMANN=5.669E-11")
    L.append("*INITIAL CONDITIONS, TYPE=TEMPERATURE")
    if T0 is None:
        L.append(f"NALL, {case.get('T_init', 100.0):.3f}")
    else:
        L += [f"{n}, {T0[n]:.4f}" for n in nall]
    L += ["*STEP, INC=200", "*HEAT TRANSFER, STEADY STATE", "1., 1.", "*BOUNDARY", f"NEDGE, 11, 11, {case['T_ch']:.3f}"]
    vq = heater_volume(ms)
    L += ["*DFLUX", f"R_HEATER, BF, {P_quarter * 1e3 / vq:.8g}"]
    par = bc_params(case)
    L.append("*FILM")
    L += [f"{nm}, F{f}, {par[grp][2]:.3f}, {par[grp][0] * 1e-3:.6g}" for grp, f, nm in bcsets]
    rad = [(grp, f, nm) for grp, f, nm in bcsets if par[grp][1] > 0]
    if rad:
        L.append("*RADIATE")
        L += [f"{nm}, R{f}, {par[grp][2]:.3f}, {par[grp][1]:.4g}" for grp, f, nm in rad]
    L += ["*NODE PRINT, NSET=NALL", "NT", "*NODE PRINT, NSET=NEDGE, TOTALS=ONLY", "RFL", "*END STEP"]
    (RUN / f"{job}.inp").write_text("\n".join(L) + "\n")
    return par


def bc_params(case):
    h_top = TM.H_TOP_D50 * math.sqrt(50.0 / M["plate_d"])       # plate_d = 51: the plate's length along the cross-flow (y)
    return {"top": (h_top, case["eps"], case["T_ch"]), "under": (TM.H_UNDER, TM.EPS_UNDER, TM.T_ROOM),
            "rod": (TM.H_UNDER, TM.EPS_UNDER, TM.T_ROOM), "rodend": (TM.H_ROD_END, 0.0, TM.T_ROOM)}


def elem_volume(ms, els):
    a = ms.xy[ms.tri[ms.T[els]]]
    area = 0.5 * np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1]))
    return area * (ms.zl[ms.K[els] + 1] - ms.zl[ms.K[els]])


def heater_volume(ms):
    return float(elem_volume(ms, np.nonzero(ms.etag == "heater")[0]).sum())


def run_ccx(job):
    TM.RUN = RUN
    TM.run_ccx(job)


def solve(ms, case, P_quarter, T0, job):
    par = write_inp(job, ms, case, P_quarter, T0=T0)
    run_ccx(job)
    T = np.full(len(ms.used) + 1, np.nan)
    rfl = {}
    for kind, s, t, rows in read_dat(job):
        if kind == "temperatures":
            a = np.array(rows)
            T[a[:, 0].astype(int)] = a[:, 1]
        elif kind.startswith("total heat generation"):
            rfl[s] = rows[0][0] * 1e-3                       # mW -> W (a real quarter, no sector factor)
    return T, rfl, par


def read_dat(job):
    TM.RUN = RUN
    return TM.read_dat(job)


def face_points(ms, e, f):
    """Corner coordinates (n, 3) and node ids of face f of element e."""
    loc = FACE_NODES[f]
    nodes = ms.conn[e][list(loc)]
    k, t = ms.K[e], ms.T[e]
    tri = ms.tri[t]
    lat = [tri[i % 3] + ms.nn * (k + (1 if i >= 3 else 0)) for i in loc]
    return ms.node_xyz(np.array(lat)), nodes


def surface_loss(ms, T, faces, h, eps, T_inf):
    """Heat leaving through faces (W, this quarter), h (T - T_inf) + eps sigma (T^4 - T_inf^4), linear interpolation."""
    Q = 0.0
    for e, f in faces:
        p, n = face_points(ms, e, f)
        Tn = T[n]
        if len(n) == 3:
            area = 0.5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0]))
            pts = [(2 / 3, 1 / 6, 1 / 6), (1 / 6, 2 / 3, 1 / 6), (1 / 6, 1 / 6, 2 / 3)]
            vals = [np.dot(w, Tn) for w in pts]
            ws = [area / 3] * 3
        else:
            g = 1 / math.sqrt(3)
            vals, ws = [], []
            for s in (-g, g):
                for u in (-g, g):
                    N = np.array([(1 - s) * (1 - u), (1 + s) * (1 - u), (1 + s) * (1 + u), (1 - s) * (1 + u)]) / 4
                    dxs = (-(1 - u) * p[0] + (1 - u) * p[1] + (1 + u) * p[2] - (1 + u) * p[3]) / 4
                    dxu = (-(1 - s) * p[0] - (1 + s) * p[1] + (1 + s) * p[2] + (1 - s) * p[3]) / 4
                    vals.append(N @ Tn)
                    ws.append(np.linalg.norm(np.cross(dxs, dxu)))
        for T_, w in zip(vals, ws):
            Q += w * (h * (T_ - T_inf) + eps * TM.SIGMA * ((T_ + 273.15) ** 4 - (T_inf + 273.15) ** 4))
    return Q * 1e-6


def plate_top(ms, T):
    """Plate-top nodes (x, y, T) at z = z_p."""
    k = int(np.argmin(np.abs(ms.zl - ms.z_p)))
    els = np.nonzero((ms.etag == "plate") & (ms.K == k - 1))[0]
    lat = np.unique(ms.tri[ms.T[els]]) + ms.nn * k
    p = ms.node_xyz(lat)
    return p[:, 0], p[:, 1], T[ms.nid[lat]]


def post(ms, case, P_quarter, T, rfl, par):
    r = dict(case=case)
    P = 4 * P_quarter
    r["P_heater_W"] = P
    x, y, Tp = plate_top(ms, T)
    c = np.argmin(np.hypot(x, y))
    r["T_plate_centre"] = float(Tp[c])
    px, py, pr = BX - GAP_IN, BY - GAP_IN, BR - GAP_IN
    def at(x0, y0):
        i = np.argmin(np.hypot(x - x0, y - y0))
        return float(Tp[i]), float(np.hypot(x[i] - x0, y[i] - y0))
    a45 = (px - pr + pr * math.cos(math.pi / 4), py - pr + pr * math.sin(math.pi / 4))
    r["T_plate_end_mid"], _ = at(px, 0.0)                     # middle of the short end (x = 56)
    r["T_plate_side_mid"], _ = at(0.0, py)                   # middle of the long side (y = 25.5)
    r["T_plate_corner"], r["corner_node_off_mm"] = at(*a45)
    r["T_plate_min"] = float(Tp.min())
    i = int(np.argmin(Tp))
    r["plate_min_at"] = (float(x[i]), float(y[i]))
    r["T_plate_max"] = float(Tp.max())
    # the three 104 x 13 blanks, 3 mm apart (y 0 and +/-16) and 4 mm from the plate's ends
    blanks = {}
    for nm, yc in (("middle blank (y 0)", 0.0), ("side blank (y 16)", 16.0)):
        sel = (np.abs(x) <= 52.0 + 1e-6) & (np.abs(y - yc) <= 6.5 + 1e-6)
        blanks[nm] = dict(T_min=float(Tp[sel].min()), T_max=float(Tp[sel].max()), T_mean=float(Tp[sel].mean()))
    r["blanks"] = blanks

    def tmax(*tags):
        els = np.nonzero(np.isin(ms.etag, tags))[0]
        return float(np.nanmax(T[np.unique(ms.conn[els])])) if len(els) else float("nan")
    r["T_block_max"] = tmax("block", "heater", "cpb")
    r["T_seal_max"] = tmax("seal")
    r["T_oring_max"] = tmax("oring")
    r["T_gland_max"] = tmax("goring")
    r["T_head_max"] = tmax("head")
    # coupling face: node mean over the striker's bottom face
    fr = ms.bc["rodend"]
    nodes = np.unique(np.concatenate([face_points(ms, e, f)[1] for e, f in fr])) if fr else []
    r["T_rod_end"] = float(np.mean(T[nodes])) if len(nodes) else float("nan")
    # where the heat goes (full module = 4 quarters)
    top_plate = [(e, f) for e, f in ms.bc["top"] if ms.etag[e] in ("plate", "cake", "gap_p")]
    top_rest = [(e, f) for e, f in ms.bc["top"] if ms.etag[e] not in ("plate", "cake", "gap_p")]
    s = {}
    s["chamber_plate_top"] = 4 * surface_loss(ms, T, top_plate, *par["top"])
    s["chamber_body_top"] = 4 * surface_loss(ms, T, top_rest, *par["top"])
    s["floor"] = -4 * rfl["NEDGE"]
    s["under_floor_module"] = 4 * surface_loss(ms, T, ms.bc["under"], *par["under"])
    s["rod"] = 4 * (surface_loss(ms, T, ms.bc["rod"], *par["rod"]) + surface_loss(ms, T, ms.bc["rodend"], *par["rodend"]))
    r["sinks_W"] = s
    r["into_chamber_W"] = s["chamber_plate_top"] + s["chamber_body_top"] + s["floor"]
    r["balance_err_pct"] = 100 * (sum(s.values()) - P) / P
    # hot plate-to-bore clearance a side, along x (the ends) and y (the sides), from the mean plate and bore-wall temperatures
    def mean_T(tags, extra=None):
        els = np.nonzero(np.isin(ms.etag, tags))[0]
        if extra is not None:
            els = els[extra(els)]
        v = elem_volume(ms, els)
        Te = T[ms.conn[els]].mean(axis=1)
        return float((v * Te).sum() / v.sum())
    Tpm = mean_T(("plate",))
    zc = lambda els: 0.5 * (ms.zl[ms.K[els]] + ms.zl[ms.K[els] + 1])  # noqa: E731
    ring = lambda els: (zc(els) > ms.L["zpb"]) & (zc(els) < ms.z_p)  # noqa: E731
    Tbm = mean_T(("body",), ring)
    r["T_plate_mean"], r["T_bore_ring_mean"] = Tpm, Tbm
    # the bore's own surface level with the plate: the hottest 316L round the plate, so an upper bound on the bore's growth
    k0, k1 = int(np.argmin(np.abs(ms.zl - ms.L["zpb"]))), int(np.argmin(np.abs(ms.zl - ms.z_p)))
    on = np.array([abs(sdf_rrect(xx, yy, BX, BY, BR)) < 1e-6 for xx, yy in ms.xy])
    lat = (np.nonzero(on)[0][None, :] + ms.nn * np.arange(k0, k1 + 1)[:, None]).ravel()
    lat = lat[ms.nid[lat] > 0]
    Tbw = float(np.nanmean(T[ms.nid[lat]]))
    r["T_bore_wall_mean"] = Tbw
    for ax, (hb, hp) in (("x", (BX, PXT)), ("y", (BY, PYT))):                 # the true plate (the probes above use the drawn edge)
        r[f"clear_plate_hot_{ax}_mm"] = (hb - hp) + hb * TM.ALPHA["SS"] * (Tbm - 20) - hp * TM.ALPHA["AL"] * (Tpm - 20)
        r[f"clear_plate_hot_{ax}_wall_mm"] = (hb - hp) + hb * TM.ALPHA["SS"] * (Tbw - 20) - hp * TM.ALPHA["AL"] * (Tpm - 20)
    return r


def solve_case(case, xy, tri):
    t0 = time.time()
    ms = Mesh3(xy, tri, case["z_p"])
    job = f"{case['name']}__{MESH_TAG}"
    x, y, _ = plate_top(ms, np.zeros(len(ms.used) + 1))
    T_set, T_ch = case["T_set"], case["T_ch"]
    P = case.get("P_guess", 30.0)                            # W in the quarter
    hist, T0 = [], None
    for it in range(10):
        T, rfl, par = solve(ms, case, P, T0, job)
        xx, yy, Tp = plate_top(ms, T)
        Tc = Tp[np.argmin(np.hypot(xx, yy))]
        hist.append((P, float(Tc)))
        print(f"  {job}: P = {4 * P:.2f} W -> plate center {Tc:.2f} C ({time.time() - t0:.0f} s)", flush=True)
        if abs(Tc - T_set) < 0.02:
            break
        if len(hist) == 1:
            P = P * (T_set - T_ch) / max(Tc - T_ch, 1.0)
        else:
            (p1, t1), (p2, t2) = hist[-2], hist[-1]
            P = p2 + (T_set - t2) * (p2 - p1) / (t2 - t1)
        T0 = T
    r = post(ms, case, hist[-1][0], T, rfl, par)
    r.update(iterations=len(hist), seconds=round(time.time() - t0, 1), nodes=int(len(ms.used)), elements=int(len(ms.K)),
             plan_triangles=int(len(tri)), layers=int(ms.nl), mesh=MESH_TAG, h_plan=H_PLAN, h_gap=H_GAP, h_detail=H_DET, dz=DZ,
             history=hist, heater_volume_quarter_mm3=heater_volume(ms), port=dict(rect=PR, rebate=RB, seal=PS))
    np.save(RUN / f"{job}_T.npy", T)
    (RUN / f"{job}.json").write_text(json.dumps(r, indent=1, default=float))
    return r


def report(data):
    """b3_3d.md from b3_3d.json."""
    C = data["cases"]
    order = [k for k in ("B3_start_ch25_e0.5", "B3_end_ch25_e0.5") if k in C]
    lab = {"B3_start_ch25_e0.5": "build start (z_p 0)", "B3_end_ch25_e0.5": f"build end (z_p −{MP.stroke(KEY):.0f})"}
    tj = json.loads((OUT / "thermal.json").read_text())["steady"] if (OUT / "thermal.json").exists() else {}
    l75 = {p: tj.get(f"L75_{p}_ch25_e0.5") for p in ("start", "end")}
    lim = dict(seal=204.0, oring_pref=150.0, oring=200.0, magnet=80.0, limit=235.0)
    mn = lambda v, f="g": format(v, f).replace("-", "−")  # noqa: E731
    inst = M["heaters"] * M["heater_w"]
    g = data["geometry"]
    r0 = C[order[0]]
    pr = r0.get("port", {}).get("rect", g["port_rect"])
    L = ["# B3 (112 × 51 mm plate, 20 mm stroke): 3D steady thermal model", "",
         "Generated by [`analysis/thermal_bar.py`](../../thermal_bar.py) (CalculiX, steady heat transfer, a 3D quarter model "
         f"in {r0['elements']:,} six-node wedges and {r0['nodes']:,} nodes; mesh `{data['mesh']}`). B3 is rectangular, so the "
         "axisymmetric model of the round modules ([`thermal_module.py`](../../thermal_module.py), [`thermal.md`](thermal.md)) "
         "can't draw it. This model uses that script's materials, contact layers, break conductivity, stack-screw calibration "
         "and boundary conditions unchanged, on B3's geometry from [`cad/module_params.py`](../../../cad/module_params.py) and "
         "[`cad/modules_low.py`](../../../cad/modules_low.py) as of this run: the 112 × 51 × 10 mm 6061 plate in the "
         f"{g['bore_xy'][0]:g} × {g['bore_xy'][1]:g} mm 316L bore (R{g['bore_r']:g}, "
         + (f"{g.get('gap_x', g['gap']):.2f} mm argon a side at the ends and {g['gap']:.2f} along the sides"
            if abs(g.get('gap_x', g['gap']) - g['gap']) > 1e-6 else f"{g['gap']:.2f} mm argon a side") + "), the "
         f"{M['block_xy'][0]:g} × {M['block_xy'][1]:g} × 14 mm block with six 50 W cartridges at (±37 and 0, ±12.7), the 8 mm break (argon and the two polished "
         f"shields smeared into one conductivity) with four Macor Ø8 posts at (±{g['posts_quarter'][0][0]:g}, "
         f"±{g['posts_quarter'][0][1]:g}), each with its M3 316 stack screw, the 18 mm 6061 head with the felt/PTFE bore seal, "
         f"the 316L body with its {2 * pr['x']:g} × {2 * pr['y']:g} mm port plug ({pr['x'] - pr['fit'] - BX:.1f} mm wall at the "
         "bore's ends) and 6 mm flange in "
         f"the floor's rebate (the 3.53 mm FKM port seal), {g['wall']:g} mm walls below the floor down to z "
         f"{mn(g['z_body_bottom'])}, the 14 mm gland plate with the two FKM rod glands, and the {g['rod_l']:g} mm L75 rod with "
         "its coupling face. The heaters hold the plate top's center at 200 °C; chamber 25 °C, powder on the plate (ε 0.5), "
         "air under the floor 25 °C.", ""]
    # ---- 1. power
    L += ["## 1. Heater power and where it goes", "",
          "| Case | Heater (W) | Plate and gap top, to the chamber (W) | Plug and flange top, to the chamber (W) | Chamber floor (W) | "
          "Module outside under the floor (W) | Rod and coupling face (W) | Heat balance |", "|---|---|---|---|---|---|---|---|"]
    for k in order:
        r, s = C[k], C[k]["sinks_W"]
        L.append(f"| B3, {lab[k]} | **{r['P_heater_W']:.1f}** | {s['chamber_plate_top']:.1f} | {s['chamber_body_top']:.1f} | "
                 f"{s['floor']:.1f} | {s['under_floor_module']:.1f} | {s['rod']:.2f} | {r['balance_err_pct']:+.2f} % |")
    for p in ("start", "end"):
        v = l75.get(p)
        if v:
            s = v["sinks_W"]
            top = s.get("chamber_plate_top", 0.0) + s.get("chamber_spigot_top", 0.0)
            L.append(f"| L75 (thermal.md), {'build start' if p == 'start' else 'build end (z_p −40)'} | {v['P_heater_W']:.1f} | "
                     f"{top:.1f} (plate and spigot top) | | {s['floor']:.1f} | {s['under_floor_module']:.1f} | {s['rod']:.2f} | |")
    ws = max(C[k]["P_heater_W"] for k in order)
    he = data.get("hand_estimate", {}).get("loss_W", (99.0, 134.0))
    sentences = []
    if "B3_start_ch25_e0.5" in C:
        rs = C["B3_start_ch25_e0.5"]
        sentences.append(f"At build start B3 needs **{rs['P_heater_W']:.0f} W** to hold 200 °C; the study's hand estimate (L75's "
                         f"FEA power × 1.37 for the longer perimeter) was {he[1]:.0f} W. {rs['sinks_W']['floor']:.0f} W of it "
                         "goes into the chamber floor through the port plug, its flange and the floor round it, as in the round "
                         "modules, where the spigot carries most of the loss.")
    if "B3_end_ch25_e0.5" in C:
        re_ = C["B3_end_ch25_e0.5"]
        sentences.append(f"At the build end, with the plate {MP.stroke(KEY):.0f} mm down, it needs **{re_['P_heater_W']:.0f} W** "
                         f"(hand estimate {he[0]:.0f} W).")
        if "B3_start_ch25_e0.5" in C:
            s0, s1 = C["B3_start_ch25_e0.5"]["sinks_W"], re_["sinks_W"]
            sentences.append("Unlike the round modules, B3 gets no cheaper at its build end. With only "
                             f"{MP.stroke(KEY):.0f} mm of stroke its plate stops level with the floor's underside, right under the "
                             f"flange, and the {g['wall']:g} mm 316L walls round the plate and block carry heat to the flange and "
                             f"the floor as well as the plug does at build start (floor {s0['floor']:.0f} → {s1['floor']:.0f} W, "
                             f"module outside under the floor {s0['under_floor_module']:.0f} → {s1['under_floor_module']:.0f} W), "
                             f"while the {MP.stroke(KEY):.0f} mm of powder over the plate cuts the top's loss from "
                             f"{s0['chamber_plate_top']:.0f} to {s1['chamber_plate_top']:.0f} W. The hand estimate's "
                             f"{he[0]:.0f} W scaled the L75 at 40 mm down, a position B3 never reaches. Most of the loss, at "
                             "either position, crosses the 0.2-0.3 mm argon gaps round the plate and block into 316L that the "
                             "floor keeps near 50-75 °C.")
    sentences.append(f"The six 50 W cartridges ({inst:.0f} W) are {inst / ws:.2f} times the worst steady power "
                     f"(the study asks for 1.5: {1.5 * ws:.0f} W).")
    L += ["", " ".join(sentences), ""]
    # ---- 2. uniformity
    L += ["## 2. How even the plate top is", "",
          "Plate top (z = z_p), °C. The end is the middle of a 51 mm end (x = 56), the side the middle of a 112 mm side "
          "(y = 25.5), the corner the middle of an R4.8 corner arc. The three 104 × 13 mm blanks sit at y = 0 and ±16, "
          "x within ±52.", "",
          "| Case | Center | End | Side | Corner | Coolest point (x, y) | Hottest | Middle blank, min–max | Side blank, min–max |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k in order:
        r = C[k]
        bm, bs = r["blanks"]["middle blank (y 0)"], r["blanks"]["side blank (y 16)"]
        L.append(f"| B3, {lab[k]} | {r['T_plate_centre']:.1f} | {r['T_plate_end_mid']:.1f} | {r['T_plate_side_mid']:.1f} | "
                 f"{r['T_plate_corner']:.1f} | {r['T_plate_min']:.1f} ({r['plate_min_at'][0]:.0f}, {r['plate_min_at'][1]:.0f}) | "
                 f"{r['T_plate_max']:.1f} | {bm['T_min']:.1f}–{bm['T_max']:.1f} | {bs['T_min']:.1f}–{bs['T_max']:.1f} |")
    hs = data.get("hand_estimate", {}).get("plate_spread_K", (1.0, 3.0))
    us = []
    for k in order:
        r = C[k]
        c = r["T_plate_centre"]
        blank_lo = min(b["T_min"] for b in r["blanks"].values())
        blank_hi = max(b["T_max"] for b in r["blanks"].values())
        us.append(f"At {lab[k].split(' (')[0]} the ends run {c - r['T_plate_end_mid']:.1f} K cooler than the center, the sides "
                  f"{c - r['T_plate_side_mid']:.1f} K and the corners {c - r['T_plate_corner']:.1f} K; under the three blanks the "
                  f"plate spans {blank_hi - blank_lo:.1f} K ({blank_lo:.1f} to {blank_hi:.1f} °C).")
    L += ["", " ".join(us) + f" The hand estimate was {hs[0]:.0f}–{hs[1]:.0f} K for the ends and corners.", "",
          "![B3 plate-top temperature at build start and build end](b3_plate_top.png)", ""]
    # ---- 3. seals
    L += ["## 3. Seals, magnet and block", "",
          "| Case | Block max (°C, latching limit 235) | Head max (°C) | Bore seal (°C, felt/PTFE 204) | Port O-ring (°C, FKM 200, 150 preferred) | "
          "Rod-gland O-rings (°C, FKM 200, 150 preferred) | Coupling face, magnet (°C, NdFeB 80) |", "|---|---|---|---|---|---|---|"]
    for k in order:
        r = C[k]
        L.append(f"| B3, {lab[k]} | {r['T_block_max']:.0f} | {r['T_head_max']:.0f} | {r['T_seal_max']:.1f} | {r['T_oring_max']:.1f} | "
                 f"{r['T_gland_max']:.1f} | {r['T_rod_end']:.1f} |")
    for p in ("start", "end"):
        v = l75.get(p)
        if v:
            L.append(f"| L75 (thermal.md), {'build start' if p == 'start' else 'build end (z_p −40)'} | {v['T_block_max']:.0f} | – | "
                     f"{v['T_seal_max']:.1f} | {v['T_oring_max']:.1f} (spigot) | {v['T_gland_max']:.1f} | {v['T_rod_end']:.1f} |")
    wseal = max(C[k]["T_seal_max"] for k in order)
    wor = max(C[k]["T_oring_max"] for k in order)
    wgl = max(C[k]["T_gland_max"] for k in order)
    wmag = max(C[k]["T_rod_end"] for k in order)
    wblk = max(C[k]["T_block_max"] for k in order)
    L += ["", f"Margins, worst of the cases above: bore seal {lim['seal'] - wseal:.0f} K, port O-ring {lim['oring_pref'] - wor:.0f} K "
          f"to the preferred 150 °C, rod-gland O-rings {lim['oring_pref'] - wgl:.0f} K to 150 °C ({lim['oring'] - wgl:.0f} K to "
          f"FKM's 200 °C), coupling face {lim['magnet'] - wmag:.0f} K to the magnet's 80 °C, block {lim['limit'] - wblk:.0f} K to "
          "the 235 °C latching limit ([`electrical.md`](../../../electrical.md) §9.1; steady: a full-power heat-up overshoots, "
          "as thermal.md shows for the round modules, and wasn't run here).", ""]
    # ---- 4. clearance
    gx, gy = g.get("gap_x", g["gap"]), g["gap"]
    cold = f"{gx:.2f} mm cold along x and {gy:.2f} across" if abs(gx - gy) > 1e-6 else f"{gy:.2f} mm cold"
    L += ["## 4. Hot clearance between the plate and the bore", "",
          "A side, from {}, from the plate's mean temperature and the bore's, with thermal_module.py's expansion "
          "coefficients (6061 {:.1f}, 316L {:.1f} µm/m·K). The bore's growth is taken two ways: from the mean temperature of all "
          "the 316L level with the plate, as thermal_module.py does for the round modules, and (in brackets) from the mean of "
          "the bore's own surface there, the hottest 316L round the plate, which is the most the bore could grow.".format(
              cold, TM.ALPHA["AL"] * 1e6, TM.ALPHA["SS"] * 1e6), "",
          "| Case | Plate mean (°C) | 316L level with the plate, mean (°C) | Bore surface there (°C) | Ends, along x (µm) | "
          "Sides, along y (µm) |", "|---|---|---|---|---|---|"]
    wall = all("T_bore_wall_mean" in C[k] for k in order)
    for k in order:
        r = C[k]
        bx = f" ({mn(1000 * r['clear_plate_hot_x_wall_mm'], '.0f')})" if wall else ""
        by = f" ({mn(1000 * r['clear_plate_hot_y_wall_mm'], '.0f')})" if wall else ""
        tw = f"{r['T_bore_wall_mean']:.0f}" if wall else "–"
        L.append(f"| B3, {lab[k]} | {r['T_plate_mean']:.0f} | {r['T_bore_ring_mean']:.0f} | {tw} | "
                 f"**{mn(1000 * r['clear_plate_hot_x_mm'], '.0f')}**{bx} | {mn(1000 * r['clear_plate_hot_y_mm'], '.0f')}{by} |")
    kx = min(order, key=lambda k: C[k]["clear_plate_hot_x_mm"])
    rx = C[kx]
    cx = rx["clear_plate_hot_x_mm"]
    bxh = g["bore_xy"][0] / 2
    pxh = g["plate_xy"][0] / 2 if "plate_xy" in g else bxh - gx
    grow_p = 1000 * pxh * TM.ALPHA["AL"] * (rx["T_plate_mean"] - 20)
    grow_b = 1000 * bxh * TM.ALPHA["SS"] * (rx["T_bore_ring_mean"] - 20)
    wtxt = f" ({mn(1000 * rx['clear_plate_hot_x_wall_mm'], '.0f')} µm with the bore at its surface temperature)" if wall else ""
    why = (f"At 200 °C the plate's {2 * pxh:g} mm length grows about {grow_p:.0f} µm a side, while the 316L round it, cooled by "
           f"the floor, stays near {rx['T_bore_ring_mean']:.0f} °C and the bore grows only {grow_b:.0f} µm. ")
    yside = (f"The sides keep {1000 * min(C[k]['clear_plate_hot_y_mm'] for k in order):.0f} µm or more, since the plate is only "
             f"{g.get('plate_xy', (0, 51))[1]:g} mm across. ")
    if cx < 0.03:
        need = gx + (0.05 - cx)
        L += ["", "**The ends close up.** " + why + f"So at {lab[kx].split(' (')[0]} the {gx:.2f} mm cold gap at each end shrinks "
              f"to {mn(1000 * cx, '.0f')} µm{wtxt}: the plate's ends would touch or nearly touch the bore. The comment on "
              "`PLATE_CLEAR_A` in module_params.py takes the bore at the plate's temperature; the model puts it "
              f"{rx['T_plate_mean'] - rx['T_bore_ring_mean']:.0f} K cooler. " + yside +
              "Keeping about 50 µm hot at the ends, as the round modules have at build start (51-64 µm, thermal.md), needs about "
              f"{need:.2f} mm a side cold along x: a {2 * pxh:g} mm plate in a {2 * pxh + 2 * need:.2f} mm long bore, or a "
              f"{2 * (bxh - need):.1f} mm plate in the {2 * bxh:g} mm bore. The estimate ignores the plate's own temperature "
              "differences and any bowing.", ""]
    else:
        old = cx - (gx - (BINIT[0] - 2 * pxh) / 2)
        L += ["", f"**The ends keep {1000 * cx:.0f} µm.** " + why + f"So at {lab[kx].split(' (')[0]} the {gx:.2f} mm cold gap "
              f"at each end shrinks to {1000 * cx:.0f} µm{wtxt}, about what the round modules keep at build start (51-64 µm, "
              "thermal.md). " + yside +
              f"The bore is {2 * bxh:g} mm long because of this model: its first run, on the study's {BINIT[0]:g} × {BINIT[1]:g} "
              f"mm bore ({(BINIT[0] - 2 * pxh) / 2:.2f} mm a side), found the ends closing to −6 µm at build start (here about "
              f"{mn(1000 * old, '.0f')} µm with this run's temperatures), since the comment on `PLATE_CLEAR_A` in "
              "module_params.py had taken the bore at the plate's temperature, while the model puts it "
              f"{rx['T_plate_mean'] - rx['T_bore_ring_mean']:.0f} K cooler. The estimate ignores the plate's own temperature "
              "differences and any bowing.", ""]
    # ---- 5. mesh check
    mc = data.get("mesh_check", [])
    if len({c["mesh"] for c in mc}) > 1:
        L += ["## 5. Mesh check", "", "The same cases on other meshes (`h` plan size inside the module, `g` along the 0.2 mm strips, `d` "
              "along the other outlines, `z` layer height in the stack, all mm):", "",
              "| Case | Mesh | Nodes | Heater (W) | Center − end (K) | Center − corner (K) | Bore seal (°C) | Rod glands (°C) | "
              "Magnet (°C) | Ends, hot (µm) |", "|---|---|---|---|---|---|---|---|---|---|"]
        mc = sorted(mc, key=lambda c: (order.index(c["case"]) if c["case"] in order else 9, c["nodes"]))
        for c in mc:
            L.append(f"| {lab.get(c['case'], c['case'])} | `{c['mesh']}` | {c['nodes']:,} | {c['P_heater_W']:.1f} | "
                     f"{200.0 - c['T_plate_end_mid']:.2f} | {200.0 - c['T_plate_corner']:.2f} | {c['T_seal_max']:.1f} | "
                     f"{c['T_gland_max']:.1f} | {c['T_rod_end']:.1f} | {mn(1000 * c['clear_x'], '.0f')} |")
        dev = []
        for k in order:
            rows = sorted((c for c in mc if c["case"] == k), key=lambda c: c["nodes"])
            if len(rows) > 1:
                dev.append((k, rows))
        if dev:
            parts, rel, dT = [], 0.0, 0.0
            for k, rows in dev:
                f_, m_ = rows[-1], rows[-2]
                parts.append(f"{abs(m_['P_heater_W'] - f_['P_heater_W']):.1f} W at {lab[k].split(' (')[0]}")
                rel = max(rel, abs(m_["P_heater_W"] - f_["P_heater_W"]) / f_["P_heater_W"])
                dT = max(dT, *(abs(m_[q] - f_[q]) for q in ("T_plate_end_mid", "T_plate_corner", "T_plate_side_mid")))
            three = all(len(rows) > 2 for _, rows in dev)
            L += ["", ("The two finer meshes" if three else "The two meshes") + " agree on the heater power within " + " and ".join(parts)
                  + f" ({100 * rel:.1f} % or less), and on the plate's temperature differences within {dT:.2f} K; the results above are "
                  "the finest mesh's."]
            if three:
                worst_c = max((abs(rows[0]["P_heater_W"] - rows[-1]["P_heater_W"]) / rows[-1]["P_heater_W"], k) for k, rows in dev)
                L[-1] += (f" The coarsest is {100 * worst_c[0]:.0f} % off on the power at {lab[worst_c[1]].split(' (')[0]}, so it is "
                          "too coarse there.")
        L.append("")
    # ---- 6. limits of the model
    n = 6 if len({c["mesh"] for c in mc}) > 1 else 5
    import thermal_laser as TL
    a_plate = 4 * (BX - GAP_IN) * (BY - GAP_IN) - (4 - math.pi) * (BR - GAP_IN) ** 2
    def q_abs(fill, absorptance):
        t_scan = fill * a_plate / (TL.V_SCAN * TL.HATCH) + TL.T_JUMP
        return absorptance * TL.P_LASER * t_scan / (t_scan + TL.T_RECOAT)
    qs, qd, qk = q_abs(0.25, TL.ABS), q_abs(0.70, TL.ABS), q_abs(0.70, TL.ABS_KEYHOLE)
    pmin = min(C[k]["P_heater_W"] for k in order)
    L += [f"## {n}. What the model leaves out", "",
          f"- The laser. With [`laser_heat.md`](laser_heat.md)'s scan and recoat assumptions, B3's {a_plate:,.0f} mm² plate takes "
          f"about {qs:.0f} W (sparse, 25 % scanned), {qd:.0f} W (dense, 70 %) or {qk:.0f} W (dense, keyhole) of time-averaged "
          f"absorbed power. Its loss at 200 °C is {pmin:.0f} W or more at both positions, so the heater keeps control of the plate "
          + ("in every layout but the dense keyhole one, unlike the round modules at their build end." if qk > pmin else
             "in every layout, unlike the round modules at their build end.") + " Not modeled here.",
          "- The 60 °C chamber, a bare plate, powder in the gaps and the heat-up and cool-down transients, which thermal.md runs "
          "for the round modules. Only the two 25 °C, powder-covered steady cases are here.",
          "- The break as drawn in thermal_module.py: argon and radiation through the two shields as one smeared conductivity, "
          "not the shields as parts. The cartridges' heat goes into their 13 mm inside the block, none into the 9 mm that hangs "
          "in the break.",
          "- The 0.3 mm gaps of the block and head are drawn 0.2 mm wide with argon's conductivity × 2/3, "
          + (f"the plate's {gx:.2f} mm gap at its ends 0.2 mm wide with it × {0.2 / gx:.2f} (so the plate is drawn "
             f"{1000 * (gx - 0.2):.0f} µm a side longer than it is), " if gx > 0.2 + 1e-6 else "")
          + "and the plug's and the "
          "rod's 0.1 mm clearances 0.2 mm wide with it doubled: the same conductance, so the same heat flow, on a coarser mesh.",
          "- The geometry is the CAD as it stood at the run (2026-12-09, after the port was narrowed from 124 to 119 mm, which "
          f"left B3's plug a {pr['x'] - pr['fit'] - bxh:.1f} mm wall at the bore's ends instead of 5.7). The body's "
          f"walls below the floor are {g['wall']:g} mm, as modules_low.py draws them; module_params.py's `wall` for B3 is 6 mm, "
          "the minimum.", ""]
    L.append(f"Run time on the finest mesh: {max(C[k]['seconds'] for k in order) / 60:.0f} min for the two cases side by side "
             f"(one core each, {sum(C[k]['iterations'] for k in order)} ccx solves in all; the {data['mesh']} mesh).")
    (OUT / "b3_3d.md").write_text("\n".join(L) + "\n")
    print("wrote", OUT / "b3_3d.md")


def plot_plate(data, path=None):
    """Plate-top temperature of the result cases, the quarter mirrored to the whole plate (b3_plate_top.png)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.patches import Circle, Rectangle
    global DZ
    C = data["cases"]
    order = [k for k in ("B3_start_ch25_e0.5", "B3_end_ch25_e0.5") if k in C]
    r0 = C[order[0]]
    xy, tri = plan_mesh(r0["h_plan"], r0["h_gap"], r0["h_detail"])
    DZ = r0["dz"]
    fields = []
    for k in order:
        ms = Mesh3(xy, tri, C[k]["case"]["z_p"])
        T = np.load(RUN / f"{k}__{C[k]['mesh']}_T.npy")
        kz = int(np.argmin(np.abs(ms.zl - ms.z_p)))
        els = np.nonzero((ms.etag == "plate") & (ms.K == kz - 1))[0]
        t3 = ms.tri[ms.T[els]]
        used = np.unique(t3)
        loc = -np.ones(len(xy), int)
        loc[used] = np.arange(len(used))
        P, Tn, tt = xy[used], T[ms.nid[used + ms.nn * kz]], loc[t3]
        X, Y, V, TT = [], [], [], []
        for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
            X.append(sx * P[:, 0])
            Y.append(sy * P[:, 1])
            V.append(Tn)
            TT.append(tt + i * len(P))
        fields.append((k, np.concatenate(X), np.concatenate(Y), np.concatenate(V), np.concatenate(TT)))
    vmin = math.floor(round(min(f[3].min() for f in fields), 2) * 2) / 2
    vmax = math.ceil(round(max(f[3].max() for f in fields), 2) * 2) / 2
    levels = np.arange(vmin, vmax + 1e-9, 0.5)
    cm = LinearSegmentedColormap.from_list("heat1", ["#fdf1e7", "#f6b48f", "#eb6834", "#b8461b", "#6e2508"])
    ink, grid = "#333333", "#8a8a8a"
    fig, axes = plt.subplots(len(fields), 1, figsize=(7.6, 2.5 * len(fields) + 1.6), constrained_layout=True)
    axes = np.atleast_1d(axes)
    lab = {"B3_start_ch25_e0.5": "build start (z_p 0)", "B3_end_ch25_e0.5": f"build end (z_p −{MP.stroke(KEY):.0f})"}
    for ax, (k, X, Y, V, TT) in zip(axes, fields):
        V = np.clip(V, vmin, vmax)                            # the set point's last 0.001 K would leave a speck unfilled
        cs = ax.tricontourf(X, Y, TT, V, levels=levels, cmap=cm)
        ax.tricontour(X, Y, TT, V, levels=levels[:-1][::2], colors="white", linewidths=0.5, alpha=0.7)
        for yc in (-16.0, 0.0, 16.0):                         # the three 104 x 13 blanks
            ax.add_patch(Rectangle((-52.0, yc - 6.5), 104.0, 13.0, fill=False, ec=ink, lw=0.9, ls="--"))
        for hx in (-37.0, 0.0, 37.0):                         # cartridges, under the block
            for hy in (-12.7, 12.7):
                ax.add_patch(Circle((hx, hy), HEATER_R, fill=False, ec=grid, lw=0.8))
        for px in (-POSTS_XY[0][0], POSTS_XY[0][0]):           # Macor posts, under the block
            for py in (-POSTS_XY[0][1], POSTS_XY[0][1]):
                ax.add_patch(Circle((px, py), POST_D / 2, fill=False, ec=grid, lw=0.8, ls=":"))
        r = C[k]
        ax.set_title(f"{lab[k][0].upper() + lab[k][1:]}, heater {r['P_heater_W']:.0f} W: center {r['T_plate_centre']:.1f}, "
                     f"ends {r['T_plate_end_mid']:.1f}, corners {r['T_plate_corner']:.1f} °C", fontsize=9, color=ink, loc="left")
        ax.set_aspect("equal")
        ax.set_xlim(-58, 58)
        ax.set_ylim(-27.5, 27.5)
        ax.set_ylabel("y (mm)", color=ink)
        ax.tick_params(colors=ink, labelsize=8)
        for sp in ax.spines.values():
            sp.set_color(grid)
    axes[-1].set_xlabel("x (mm)", color=ink)
    cb = fig.colorbar(cs, ax=list(axes), orientation="horizontal", shrink=0.7, pad=0.02, aspect=40)
    cb.set_label("plate top (°C)", color=ink)
    cb.ax.tick_params(labelsize=8, colors=ink)
    fig.suptitle("B3 plate top with the heaters holding its center at 200 °C\n(dashed: the three 104 × 13 mm blanks; "
                 "circles: cartridges, dotted: Macor posts, both under the block)", fontsize=9.5, color=ink)
    path = path or OUT / "b3_plate_top.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("wrote", path)


CASES = [dict(name="B3_start_ch25_e0.5", key=KEY, z_p=0.0, pos="start", T_set=MP.T_SET_A, T_ch=25.0, eps=TM.EPS_POWDER,
              P_guess=33.7),                                                   # W in the quarter: the first guess
         dict(name="B3_end_ch25_e0.5", key=KEY, z_p=-MP.stroke(KEY), pos="end", T_set=MP.T_SET_A, T_ch=25.0, eps=TM.EPS_POWDER,
              P_guess=34.2)]


def collect():
    """b3_3d.json from every solved case in RUN: the finest mesh's cases are the result, every mesh's the mesh check."""
    found = [json.loads(f.read_text()) for f in sorted(RUN.glob("B3_*__*.json"))]
    assert found, f"no solved cases in {RUN}"
    best = max({(r["nodes"], r["mesh"]) for r in found if r["case"]["pos"] == "start"} or {(r["nodes"], r["mesh"]) for r in found})[1]
    cases = {r["case"]["name"]: r for r in found if r["mesh"] == best}
    check = [dict(mesh=r["mesh"], case=r["case"]["name"], nodes=r["nodes"], P_heater_W=r["P_heater_W"],
                  T_plate_end_mid=r["T_plate_end_mid"], T_plate_side_mid=r["T_plate_side_mid"], T_plate_corner=r["T_plate_corner"],
                  T_plate_min=r["T_plate_min"], T_seal_max=r["T_seal_max"], T_gland_max=r["T_gland_max"], T_rod_end=r["T_rod_end"],
                  clear_x=r["clear_plate_hot_x_mm"], clear_y=r["clear_plate_hot_y_mm"]) for r in found]
    data = dict(cases=cases, mesh=best, mesh_check=sorted(check, key=lambda c: (c["case"], c["nodes"])), screw_link=_lk,
                k_screw=TM.MATS["SCR316_B3"][0],
                geometry=dict(bore_xy=M["bore_xy"], bore_r=BR, gap=GAP_Y, gap_x=GAP_X, plate_xy=M["plate_xy"], wall=BAR_WALL, heaters_quarter=HEATERS_XY,
                              posts_quarter=POSTS_XY, post_d=POST_D, screw_hole=SCREW_HOLE, rod=(ROD_OD, ROD_ID),
                              port_rect=PR, port_rebate=RB, z_body_bottom=MP.z_p_min(KEY) - MP.STACK, rod_l=MP.ROD_L),
                hand_estimate=dict(loss_W=(99.0, 134.0), plate_spread_K=(1.0, 3.0)))
    (OUT / "b3_3d.json").write_text(json.dumps(data, indent=1, default=float))
    return data


def main(argv):
    RUN.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    if "report" in argv:
        report(json.loads((OUT / "b3_3d.json").read_text()))
        return
    if "collect" in argv:
        data = collect()
        plot_plate(data)
        report(data)
        return
    t0 = time.time()
    xy, tri = plan_mesh()
    print(f"plan ({MESH_TAG}): {len(xy)} nodes, {len(tri)} triangles ({time.time() - t0:.1f} s)", flush=True)
    pick = [c for c in CASES if c["pos"] in argv] or CASES
    for c in pick:
        solve_case(c, xy, tri)
    print(f"solved {', '.join(c['name'] for c in pick)} in {time.time() - t0:.0f} s", flush=True)
    if not [c for c in CASES if c["pos"] in argv]:
        data = collect()
        plot_plate(data)
        report(data)


if __name__ == "__main__":
    main(sys.argv[1:])
