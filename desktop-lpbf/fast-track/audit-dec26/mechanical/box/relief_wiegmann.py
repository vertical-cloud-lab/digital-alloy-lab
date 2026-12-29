"""M-22: the box's relief after the box change.

Part 1 (arithmetic): with the exhaust blocked, how fast the Wiegmann's pressure rises at the gas line's capped flow,
and at what pressure its 1.88 mm floor and lid start to yield (small-deflection plate formulas; membrane action
makes the real figure higher, so this is where trouble starts, not where the box bursts).

Part 2 (maker's STEP): PR 506's door-top holes for the relief (R, Ø36.5 for an M36 spigot, Ø60 flange outside,
an M36 thin nut inside) and the purge vent (V, Ø14.6 for a 3/8 in. tube bulkhead union), placed on the Wiegmann's
lid at the same world positions, against the lid's foam gasket ring and its flat top.

Run with the maker's STEP as the only argument:  python -I relief_wiegmann.py SSN4161208.STEP
"""
import sys, json, math
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane

out = {}

# ---------------------------------------------------------------- part 1: pressure rise and yield
P_ATM = 1013.0                      # mbar
# inside of the tub, from the maker's STEP (16 x 12 x 8 in. outside, 1.88 mm walls; floor to the lid's inner
# skin 225.7 mm, `box/wieg_measure.py`)
L_IN, W_IN, H_IN = 406.4 - 2 * 1.88, 304.8 - 2 * 1.88, 225.7
V_GROSS = L_IN * W_IN * H_IN / 1e6  # L
V_CONTENTS = (2.0, 4.0)             # L: deck 0.75, well block and stage, hopper, window stack (estimate)
FLOWS = {"PR 506's cap, O'Keefe No. 81 at 30 psig (114.6 L/min at the box)": 114.6,
         "the 40 psig line relief's limit (141.6 L/min)": 141.6,
         "the T3 lasing flow (86 L/min), PR 506's own blocked-exhaust case": 86.0}
rise = {}
for name, q in FLOWS.items():
    lo = P_ATM * (q / 60.0) / (V_GROSS - V_CONTENTS[0])
    hi = P_ATM * (q / 60.0) / (V_GROSS - V_CONTENTS[1])
    rise[name] = [round(lo, 1), round(hi, 1)]
out["box_volume_L"] = {"gross_inside": round(V_GROSS, 1), "free": [round(V_GROSS - c, 1) for c in V_CONTENTS[::-1]]}
out["rise_mbar_per_s_isothermal"] = rise

# Roark (7th ed.) table 11.4: rectangular plate, uniform load q, short side b, long side a, thickness t.
# Case 1a, all edges simply supported: sigma_max = beta q b^2 / t^2 at the center.
# Case 8a, all edges fixed: sigma_max = beta1 q b^2 / t^2 at the center of the long edges.
B_SS = {1.0: 0.2874, 1.2: 0.3762, 1.4: 0.4530, 1.6: 0.5172, 1.8: 0.5688, 2.0: 0.6102}
B_FX = {1.0: 0.3078, 1.2: 0.3834, 1.4: 0.4356, 1.6: 0.4680, 1.8: 0.4872, 2.0: 0.4974}
def interp(tab, r):
    ks = sorted(tab)
    for a, b in zip(ks, ks[1:]):
        if a <= r <= b:
            return tab[a] + (tab[b] - tab[a]) * (r - a) / (b - a)
    raise ValueError(r)
T = 1.88                            # mm, the STEP's skin (14 ga likely; 16 ga would be 1.52)
SY = 205.0                          # MPa, annealed 304, ASTM A240 minimum yield
plates = {"floor (inside 402.6 x 301.0)": (L_IN, W_IN), "lid's top (inside the gasket, about 356.6 x 259.8)": (356.6, 259.8)}
yld = {}
for name, (a, b) in plates.items():
    r = a / b
    for t in (T, 1.52):
        q_ss = SY / (interp(B_SS, r) * b * b / (t * t)) * 1e4   # MPa -> mbar
        q_fx = SY / (interp(B_FX, r) * b * b / (t * t)) * 1e4
        yld[f"{name}, t {t}"] = {"first_yield_mbar_simply_supported": round(q_ss), "first_yield_mbar_fixed": round(q_fx)}
out["first_yield_small_deflection"] = yld
fl = yld[f"floor (inside 402.6 x 301.0), t {T}"]
q_first = min(fl.values())
out["seconds_from_+10_mbar_to_first_floor_yield"] = {
    k: [round((q_first - 10) / v[1], 1), round((q_first - 10) / v[0], 1)] for k, v in rise.items()}

# ---------------------------------------------------------------- part 2: PR 506's holes on the Wiegmann's lid
r_ = STEPControl_Reader(); assert r_.ReadFile(sys.argv[1]) == 1; r_.TransferRoots(); shape = r_.OneShape()
e = TopExp_Explorer(shape, TopAbs_SOLID); solids = []
while e.More():
    solids.append(TopoDS.Solid_s(e.Current())); e.Next()
def vol(s):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); return g.Mass()
def bb(s):
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False); return b.Get()
def pick(v0):
    return min(solids, key=lambda s: abs(vol(s) - v0))
tub, lid, gasket = pick(891903.7), pick(228034.0), pick(85229.3)

def section_xy_extents(s, z):
    """bounding boxes of the edges cut by the plane z: returns the outer and inner extents in x and y"""
    sec = BRepAlgoAPI_Section(s, gp_Pln(gp_Pnt(0, 0, z), gp_Dir(0, 0, 1))); sec.Build()
    sh = sec.Shape()
    from OCP.TopAbs import TopAbs_EDGE
    ee = TopExp_Explorer(sh, TopAbs_EDGE); pts = []
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    while ee.More():
        c = BRepAdaptor_Curve(TopoDS.Edge_s(ee.Current()))
        n = 24
        for k in range(n + 1):
            p = c.Value(c.FirstParameter() + (c.LastParameter() - c.FirstParameter()) * k / n)
            pts.append((p.X(), p.Y()))
        ee.Next()
    return pts

gb = bb(gasket); zg = 0.5 * (gb[2] + gb[5])
gp = section_xy_extents(gasket, zg)
# inner edge of the ring: on the x axis (y ~ 0) and on the y axis (x ~ 0), the points nearest the center
def inner_outer(pts, axis):
    on = [p for p in pts if abs(p[1 - axis]) < 20.0]
    neg = sorted(p[axis] for p in on if p[axis] < 0); pos = sorted(p[axis] for p in on if p[axis] > 0)
    return {"outer": [round(neg[0], 2), round(pos[-1], 2)], "inner": [round(neg[-1], 2), round(pos[0], 2)]}
gx, gy = inner_outer(gp, 0), inner_outer(gp, 1)
tb = bb(tub)
tp = section_xy_extents(tub, gb[2] - 1.0)          # just under the gasket: the lip
lip_x, lip_y = inner_outer(tp, 0), inner_outer(tp, 1)
# the lid's flat top: planar faces of the lid normal to z at its top
lb = bb(lid); ztop = lb[5]
fe = TopExp_Explorer(lid, TopAbs_FACE); flat = None
while fe.More():
    f = TopoDS.Face_s(fe.Current()); s_ = BRepAdaptor_Surface(f)
    if s_.GetType() == GeomAbs_Plane:
        n = s_.Plane().Axis().Direction()
        b = Bnd_Box(); BRepBndLib.AddOptimal_s(f, b, False, False); fb = b.Get()
        if abs(abs(n.Z()) - 1) < 1e-6 and abs(fb[5] - ztop) < 0.05:
            area = (fb[3] - fb[0]) * (fb[4] - fb[1])
            if flat is None or area > flat[0]:
                flat = (area, fb)
    fe.Next()
flat_top = [round(v, 2) for v in flat[1]]
out["wiegmann_step"] = {"gasket_mid_z": round(zg, 2), "gasket_x": gx, "gasket_y": gy, "lip_x": lip_x, "lip_y": lip_y,
                        "lid_flat_top_bbox": flat_top, "lid_bbox": [round(v, 2) for v in lb]}

# the model's frame: the STEP turned -90 degrees about z and centered on world (-28, 45) (`box/wieg_swap2.py`),
# so world (X, Y) = (y + XC, -x + YC), and STEP x = YC - Y, y = X - XC. Front = world -Y = STEP +x; hinge = STEP -x.
XC, YC = -28.0, 45.0
def to_step(X, Y):
    return YC - Y, X - XC
# PR 506 (2837a3a) wiring/drawings/door-top: origin the door's front-left corner, world = (x - 231.2, y - 107.4)
holes = {"R relief": {"door_xy": (60.0, 254.8), "hole_d": 36.5, "outside_d": 60.0, "inside_d": (46.0, 55.0),
                      "inside": "M36 x 1.5 thin nut, 6 thick (6061; across corners 46 if turned round, 55 if a DIN 439 hex)"},
         "V vent": {"door_xy": (346.4, 254.8), "hole_d": 14.6, "outside_d": 25.6, "inside_d": (25.6, 25.6),
                    "inside": "3/8 in. tube bulkhead union's locknut, 7/8 in. hex (25.6 across corners)"}}
res = {}
g_in_hinge = gx["inner"][0]            # the gasket's inner edge on the hinge side (STEP -x)
lip_in_hinge = lip_x["inner"][0]
top_hinge = flat_top[0]
for name, h in holes.items():
    X, Y = h["door_xy"][0] - 231.2, h["door_xy"][1] - 107.4
    xs, ys = to_step(X, Y)
    rr = {"world_xy": (round(X, 1), round(Y, 1)), "step_xy": (round(xs, 1), round(ys, 1)),
          "hole_past_gasket_inner_edge_mm": round(g_in_hinge - (xs - h["hole_d"] / 2), 2),
          "inside_part_past_gasket_inner_edge_mm": [round(g_in_hinge - (xs - d / 2), 2) for d in h["inside_d"]],
          "inside_part_past_lip_inner_edge_mm": [round(lip_in_hinge - (xs - d / 2), 2) for d in h["inside_d"]],
          "outside_flange_past_flat_top_mm": round(top_hinge - (xs - h["outside_d"] / 2), 2),
          "inside_part": h["inside"]}
    # the move toward the front (world -Y, STEP +x) that leaves 3 mm between the inside part and the gasket's inner
    # edge and 3 mm between the outside flange and the end of the flat top
    need = max(rr["inside_part_past_gasket_inner_edge_mm"][1] + 3.0, rr["outside_flange_past_flat_top_mm"] + 3.0, 0.0)
    rr["move_toward_front_mm"] = round(need, 1)
    res[name] = rr
out["pr506_door_top_on_wiegmann_lid"] = res
# what else sits on that part of the lid, from the built model (world bounding boxes, `ft1_parts.json`)
out["neighbors_world"] = {"window stack, rings Ø120": [-60.0, -66.5, 60.0, 53.5],
                          "camera port block MK-19b": [-120.0, -75.0, -70.0, -25.0],
                          "lid interlock key bracket": [117.0, -116.4, 147.0, -74.3]}
json.dump(out, sys.stdout, indent=1)
print()
