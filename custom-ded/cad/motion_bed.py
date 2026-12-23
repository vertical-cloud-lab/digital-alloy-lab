"""CuDED-1 motion, bed and heater: derived models of the bought parts (issue 519, reconstruction 4 of 6).

`model.py` calls this file for its motion section (`motion_parts`), its bed section (`bed_parts`), the Z module and
carriage in `head_parts` (`z_parts`) and the robot table's heater stack (`robot_bed`). Every function takes the
`model` module itself as `M`, so it uses the model's `Part`, geometry helpers, parameters and variant flag.

The parts are drawn from the makers' drawings and data sheets listed in `SRC` (each read on the date given there):
real outlines, mounting holes and bolt patterns, motor folds, connectors and cable exits, the energy chains and
the clearances they imply. Vendor files are never committed: `VENDOR` lists their URLs and sha256 for
`FIDELITY.md`, and this file holds only our own models derived from them.

Frame as in `model.py`: origin at the frame's front-left floor corner, X right, Y back, Z up, millimeters.
The substrate top stays at Z = 1092 (the head and its stand-off are set from it), so the stack below it is
re-balanced inside the same 242 mm.

Run:  python custom-ded/cad/model.py      # model.py imports this file
"""
from __future__ import annotations

import math

import numpy as np
import cadquery as cq

# ------------------------------------------------------------------------------------------------ sources
READ = "read 2026-12-17"
SRC = {}          # filled below the data tables (key -> "url (what, read date)")

# ------------------------------------------------------------------------------------------------ part data
# Ball-screw module (X, Y and Z). Local frame of a module: s along the travel from the motor end of the body,
# w across, h up from the mounting base; the carriage rides on top.
FSL = dict(
    W=120.0,          # body width
    Hb=63.0,          # body height (base to the top of the cover)
    H=76.0,           # base to the carriage's top face
    Lb0=225.0,        # body length = stroke + Lb0
    s0=102.0,         # carriage center from the body's motor end at the start of the stroke
    Lc=150.0,         # carriage length along the travel
    Wc=110.0,         # carriage width
    sensor_w=8.25,    # limit sensors stand out of one side (136.5 mm overall)
    Lf=46.0,          # fold (belt) housing beyond the body's motor end
    Hf=76.0,          # fold housing height
    fold_gap=4.0,     # body side to motor flange edge
    screw_h=38.0,     # screw (and folded motor) axis above the base
    hole_pitch=100.0, # body mounting holes along the travel
    hole_w=100.0,     # body mounting hole spacing across
    car_holes=(130.0, 90.0, "M6"),   # carriage top tapped pattern (along, across, thread)
    mass_body_per_m=12.0, mass_carriage=1.6,
)
NEMA23 = dict(sq=57.2, flange_t=6.0, holes=47.14, hole_d=5.1, pilot_d=38.1, pilot_h=1.6, shaft_d=8.0, shaft_l=21.0,
              body_l=112.0, enc_l=21.0, brake_l=38.0, mass=1.4, mass_brake=0.5)
CL57T = dict(L=118.0, W=75.5, H=34.0, ear=7.0, hole_pitch=112.0, mass=0.29)
MESA = dict(L=157.5, W=99.0, t=1.6, standoff=10.0, holes=((4.0, 4.0), (153.5, 4.0), (4.0, 95.0), (153.5, 95.0)),
            mass=0.12)
PSU48 = dict(L=215.0, W=115.0, H=30.0, mass=0.75)
CHAIN = {
    # igus series: (inner width, inner height, outer width, outer height, bend radius, pitch, kg/m)
    "y": dict(series="igus E2.1 micro (estimate)", Bi=50.0, hi=17.0, Ba=64.0, ha=23.0, R=63.0, pitch=20.0, kgm=0.3),
    "x": dict(series="igus E2.1 micro (estimate)", Bi=38.0, hi=17.0, Ba=52.0, ha=23.0, R=48.0, pitch=20.0, kgm=0.25),
    "z": dict(series="igus E2.1 micro (estimate)", Bi=38.0, hi=17.0, Ba=52.0, ha=23.0, R=48.0, pitch=20.0, kgm=0.25),
}
HEATER = dict(d=12.7, L=152.4, n=6, w=250.0, lead_l=300.0, bore=12.85, pitch_y=30.0, lead_d=5.0, bore_depth=180.0)
TC_HOLES = ((60.0, 100.0), (-60.0, 60.0))     # (X from the plate center, depth from the back face): between bores
CLAMP_AT = ((-92, 0), (92, 0), (0, -92), (0, 92))
INSUL = dict(t=25.0, k=(0.09, 0.10, 0.11), rho=740.0)        # W/mK at 200/300/400 C mean, kg/m3 (placeholder)
STANDOFF = dict(d=15.9, L=25.4, thread="M5", k=2.5)           # steatite (placeholder)
CLAMP = dict(L=38.0, W=19.0, H=6.4, toe=8.0, screw="M6")       # low-profile toe clamp (placeholder)
TC = dict(d=3.2, L=100.0, fitting=12.0)
PMETER = dict(D=100.0, H=63.0, ap=50.0, mass=1.6)

# ------------------------------------------------------------------------------------------------ the stack
# Z of the chamber floor plate's top (850) to the substrate top (1092): 242 mm (unchanged from PR 471).
STACK = dict(base=13.0, adapter=0.0, table=15.0, ins=25.0, heater=25.0, sub=12.0)


def stack_z(M):
    """Z levels of the XY stack (the substrate top must stay at model.D['sub_top'])."""
    z = {"floor": M.V("ch_z0")}
    z["y_base"] = z["floor"] + STACK["base"]
    z["y_car"] = z["y_base"] + FSL["H"]
    z["x_base"] = z["y_car"] + STACK["adapter"]
    z["x_car"] = z["x_base"] + FSL["H"]
    z["table"] = z["x_car"] + STACK["table"]
    z["heater0"] = z["table"] + STACK["ins"]
    z["sub0"] = z["heater0"] + STACK["heater"]
    z["sub_top"] = z["sub0"] + STACK["sub"]
    assert abs(z["sub_top"] - M.D["sub_top"]) < 1e-6, (z["sub_top"], M.D["sub_top"])
    return z


# ------------------------------------------------------------------------------------------------ helpers
def _trsf(shape, R, t):
    """Rigid transform of a CadQuery shape: world = R @ local + t (R a proper rotation)."""
    from OCP.gp import gp_Trsf
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    R = np.asarray(R, float)
    assert abs(np.linalg.det(R) - 1.0) < 1e-9
    tr = gp_Trsf()
    tr.SetValues(*R[0], t[0], *R[1], t[1], *R[2], t[2])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())


def frame_rot(s, h):
    """Rotation whose columns are the local s, w, h axes in world coordinates, with w = h x s (right-handed)."""
    s, h = np.asarray(s, float), np.asarray(h, float)
    w = np.cross(h, s)
    return np.column_stack([s, w, h])


def lbox(M, s0, s1, w0, w1, h0, h1):
    return M.box(min(s0, s1), max(s0, s1), min(w0, w1), max(w0, w1), min(h0, h1), max(h0, h1))


def lcyl_s(cs, cw, ch, r, s0, s1):
    """Cylinder along local s."""
    return cq.Solid.makeCylinder(r, s1 - s0, cq.Vector(s0, cw, ch), cq.Vector(1, 0, 0))


def lcyl_h(cs, cw, h0, h1, r):
    return cq.Solid.makeCylinder(r, h1 - h0, cq.Vector(cs, cw, h0), cq.Vector(0, 0, 1))


def rect_sweep_mesh(pts, wvec, width, height):
    """Watertight mesh of a rectangular section (width along wvec, height in the path's plane) swept along a
    planar polyline whose plane has normal wvec."""
    import trimesh
    pts = np.asarray(pts, float)
    keep = [0]
    for i in range(1, len(pts)):
        if np.linalg.norm(pts[i] - pts[keep[-1]]) > 0.5:
            keep.append(i)
    pts = pts[keep]
    w = np.asarray(wvec, float) / np.linalg.norm(wvec)
    tang = np.gradient(pts, axis=0)
    tang /= np.linalg.norm(tang, axis=1)[:, None]
    verts = []
    for p, t in zip(pts, tang):
        n = np.cross(w, t)
        n /= np.linalg.norm(n)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            verts.append(p + a * width / 2 * w + b * height / 2 * n)
    verts = np.array(verts)
    m = len(pts)
    faces = []
    for i in range(m - 1):
        for j in range(4):
            a, b = i * 4 + j, i * 4 + (j + 1) % 4
            c, d = a + 4, b + 4
            faces += [[a, c, b], [b, c, d]]
    faces += [[0, 2, 1], [0, 3, 2], [(m - 1) * 4, (m - 1) * 4 + 1, (m - 1) * 4 + 2],
              [(m - 1) * 4, (m - 1) * 4 + 2, (m - 1) * 4 + 3]]
    mesh = trimesh.Trimesh(verts, np.array(faces), process=True)
    trimesh.repair.fix_normals(mesh)
    if mesh.volume < 0:
        mesh.invert()
    assert mesh.is_watertight, "chain mesh not watertight"
    return mesh


def chain_centerline(F, u, n, R, L, m, ds=4.0):
    """Centerline of an energy chain. F: the fixed end (start of the fixed run); u: unit vector from the fixed end
    toward the bend; n: unit vector from the fixed run to the moving run; R: bend radius to the centerline; L: chain
    length along the centerline; m: the moving end's coordinate along u relative to F (the moving end sits at
    F + m u + 2 R n). The bend travels half as far as the moving end. Returns (points, info)."""
    F, u, n = (np.asarray(v, float) for v in (F, u, n))
    B = (L + m - math.pi * R) / 2.0
    l_fix, l_mov = B, B - m
    pts = [F + u * t for t in np.linspace(0, B, max(2, int(B / ds) + 1))] if B > 0.5 else [F]
    C = F + u * B + n * R
    for th in np.linspace(0, math.pi, max(8, int(math.pi * R / ds)))[1:]:
        pts.append(C - n * R * math.cos(th) + u * R * math.sin(th))
    end = F + u * m + 2 * R * n
    if l_mov > 0.5:
        pts += [F + u * B + 2 * R * n - u * t for t in np.linspace(0, l_mov, max(2, int(l_mov / ds) + 1))[1:]]
    return np.array(pts), {"fixed_run": l_fix, "moving_run": l_mov, "apex": F + u * (B + R) + n * R, "end": end,
                           "ok": l_fix >= -1e-6 and l_mov >= -1e-6}


# ------------------------------------------------------------------------------------------------ bought parts
def nema23_local(M, L_body, brake=False):
    """NEMA 23 closed-loop stepper in its own frame: shaft along +x from the flange face at x = 0, body toward -x,
    encoder (and brake) behind the body, cable gland at the back. Returns one solid."""
    q = NEMA23
    h = q["sq"] / 2
    body = M.box(-L_body, -q["flange_t"], -h + 2, h - 2, -h + 2, h - 2)       # body, a little inside the flange
    flange = M.box(-q["flange_t"], 0, -h, h, -h, h)
    for sy in (-1, 1):
        for sz in (-1, 1):
            flange = flange.cut(lcyl_s(0, sy * q["holes"] / 2, sz * q["holes"] / 2, q["hole_d"] / 2,
                                       -q["flange_t"] - 1, 1))
    pilot = lcyl_s(0, 0, 0, q["pilot_d"] / 2, 0, q["pilot_h"])
    shaft = lcyl_s(0, 0, 0, q["shaft_d"] / 2, q["pilot_h"] - 0.5, q["shaft_l"])
    tail = q["enc_l"] + (q["brake_l"] if brake else 0.0)
    enc = M.box(-L_body - tail, -L_body + 0.5, -h + 4, h - 4, -h + 4, h - 4)
    gland = lcyl_s(0, 0, 0, 6.0, -L_body - tail - 14, -L_body - tail + 0.5).translate(cq.Vector(0, 0, h - 14))
    return M.fuse(body, flange, pilot, shaft, enc, gland)


def fsl_module_local(M, stroke, motor_side=1, with_motor=True, brake=False, s_car=None):
    """A ball-screw module in its local frame (s from the motor end of the body, w across, h up). Returns a dict of
    solids: body (with end blocks and cover), fold housing, motor, sensors, carriage (at s_car)."""
    f = FSL
    Lb = stroke + f["Lb0"]
    W, Hb, H = f["W"], f["Hb"], f["H"]
    out = {}
    body = lbox(M, 0, Lb, -W / 2, W / 2, 0, Hb)
    # base slots and counterbored mounting holes (through the base flanges, pitch along the travel)
    n_holes = int(Lb // f["hole_pitch"])
    s_first = (Lb - (n_holes - 1) * f["hole_pitch"]) / 2
    for k in range(n_holes):
        for sw in (-1, 1):
            body = body.cut(lcyl_h(s_first + k * f["hole_pitch"], sw * f["hole_w"] / 2, -1, 12, 3.4))
            body = body.cut(lcyl_h(s_first + k * f["hole_pitch"], sw * f["hole_w"] / 2, 6, 14, 5.5))
    # the slot the carriage rides in (cover strip), shown as a 2 mm recess on top
    body = body.cut(lbox(M, 30, Lb - 30, -f["Wc"] / 2 + 15, f["Wc"] / 2 - 15, Hb - 2, Hb + 1))
    out["body"] = body
    # limit sensors (two at the ends, one home) in the side slot opposite the folded motor
    sw = -motor_side * (W / 2)
    sens = []
    for s in (40.0, 60.0, Lb - 40.0):
        sens.append(lbox(M, s - 6, s + 6, sw, sw - motor_side * f["sensor_w"], Hb - 30, Hb - 12))
    out["sensors"] = M.fuse(*sens)
    if with_motor:
        mw = motor_side * (W / 2 + f["fold_gap"] + NEMA23["sq"] / 2)
        fold = lbox(M, -f["Lf"], 0, -W / 2, mw + motor_side * NEMA23["sq"] / 2, 0, f["Hf"])
        out["fold"] = fold
        motor = nema23_local(M, NEMA23["body_l"], brake=brake)
        # motor shaft points -s into the fold housing; flange at s = 0, body along +s beside the module body
        motor = motor.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180).translate(
            cq.Vector(0, mw, f["screw_h"]))
        out["motor"] = motor
    if s_car is not None:
        car = lbox(M, s_car - f["Lc"] / 2, s_car + f["Lc"] / 2, -f["Wc"] / 2, f["Wc"] / 2, Hb + 0.5, H)
        a, b, _ = f["car_holes"]
        for sa in (-1, 1):
            for sb in (-1, 1):
                car = car.cut(lcyl_h(s_car + sa * a / 2, sb * b / 2, H - 12, H + 1, 2.5))
        out["carriage"] = car
    return out


def place(shapes, R, t):
    return {k: _trsf(v, R, t) for k, v in shapes.items()}


# ------------------------------------------------------------------------------------------------ layout
S_XY, S_Z = 300.0, 200.0
# Y module: motor end at the back, motor on the right (+X). X module: motor end on the right, motor folded to the
# front (-Y), where it stays clear of the power-meter head (front-left of the table); the X chain and the heater's
# terminal box are on the table's back side. The Y chain lies on its side left of the Y module.
R_Y = frame_rot((0, -1, 0), (0, 0, 1))      # s = -Y, h = +Z -> w = +X
R_X = frame_rot((-1, 0, 0), (0, 0, 1))      # s = -X, h = +Z -> w = -Y
R_Z = frame_rot((0, 0, -1), (0, -1, 0))     # s = -Z, h = -Y -> w = +X
MOTOR_SIDE = {"y": +1, "x": +1, "z": -1}     # local w side of each folded motor (+X, -Y and -X in the world)


def y_origin(M):
    return np.array([M.V("head_x"), M.V("head_y") + FSL["s0"] + S_XY / 2, stack_z(M)["y_base"]])


def x_origin(M, y):
    return np.array([M.V("head_x") + FSL["s0"] + S_XY / 2, M.V("head_y") + y, stack_z(M)["x_base"]])


def chain_xy_geom(M, which, x, y):
    """Energy chain centerline at table position (x, y). 'y': lies on its side in a tray on the base plate, left of
    the Y module; fixed end at mid-travel, moving end on the X module. 'x': lies on its side in a tray on the X
    module's back face; fixed end on the X module, moving end on the table's back edge."""
    c = CHAIN[which]
    z = stack_z(M)
    hx, hy = M.V("head_x"), M.V("head_y")
    if which == "y":
        xi = hx - FSL["W"] / 2 - 8.0 - c["ha"] / 2          # fixed (inner) run, 8 mm off the Y body's side
        F = np.array([xi, hy - 50.0, z["y_base"] + 3.0 + c["Ba"] / 2])
        u, n, w = np.array((0, 1.0, 0)), np.array((-1.0, 0, 0)), np.array((0, 0, 1.0))
        end_axial = hy - 50.0 + y                            # moving end on the X module, 50 mm in front of its axis
    else:
        yi = hy + y + FSL["W"] / 2 + 8.0 + c["ha"] / 2      # fixed run beside the X body's back face (rides Y)
        F = np.array([hx + X_CHAIN_END, yi, z["x_base"] + 6.0 + c["Ba"] / 2])
        u, n, w = np.array((-1.0, 0, 0)), np.array((0, 1.0, 0)), np.array((0, 0, 1.0))
        end_axial = hx + X_CHAIN_END + x                     # moving end on the table's back edge
    m = float(np.dot(np.array([end_axial, end_axial, 0.0]) * np.abs(u) - F * np.abs(u), u))
    L = S_XY / 2 + math.pi * c["R"] + 2 * c["pitch"]
    pts, info = chain_centerline(F, u, n, c["R"], L, m)
    info.update(L=L, F=F, u=u, n=n, w=w, m=m)
    return pts, info


X_CHAIN_END = 87.0      # X of the X chain's moving end on the table, from the table's center (and the fixed end)


def chain_z_geom(M, z, zc_face, car0):
    """Z chain: hangs beside the Z module (right side), fixed end on the column, moving end on the Z carriage."""
    c = CHAIN["z"]
    hx = M.V("head_x")
    xw = hx + 100.0 + 6.0 + c["Ba"] / 2                        # chain plane, right of the column plate (X 600)
    rt = M.D["roof_top"]
    Ff = np.array([xw, zc_face + FSL["H"] + 14.0 - c["ha"] / 2 - 6.0, rt + 330.0])   # fixed run near the column
    u, n = (0, 0, -1.0), (0, -1.0, 0)                          # hangs down, the moving run in front (toward -Y)
    L = S_Z / 2 + math.pi * c["R"] + 2 * c["pitch"]
    # moving end: on the carriage plate's side, 60 mm above its bottom; m measured along u (down) from the fixed end
    zm = car0 + 60.0
    m = Ff[2] - zm
    pts, info = chain_centerline(Ff, u, n, c["R"], L, m)
    info.update(L=L, F=Ff, u=np.array(u), n=np.array(n), w=np.array((1.0, 0, 0)))
    return pts, info


def chain_mesh(which, pts, info):
    c = CHAIN[which]
    return rect_sweep_mesh(pts, info["w"], c["Ba"], c["ha"])


# ------------------------------------------------------------------------------------------------ the XY table
def _module_parts(M, which, origin, R, s_car, group_body, group_car, state, names, colors, brake=False,
                  stroke=S_XY):
    loc = fsl_module_local(M, stroke, motor_side=MOTOR_SIDE[which], with_motor=True, brake=brake, s_car=s_car)
    w = place(loc, R, origin)
    body = M.fuse(w["body"], w["sensors"])
    out = [M.Part(names["body"], "motion", colors["body"], state, body, group=group_body,
                  mass=FSL["mass_body_per_m"] * (stroke + FSL["Lb0"]) / 1000.0, grade=GRADE["fsl"], src=SRC["fsl"]),
           M.Part(names["motor"], "motion", colors["motor"], state, M.fuse(w["fold"], w["motor"]), group=group_body,
                  mass=NEMA23["mass"] + (NEMA23["mass_brake"] if brake else 0.0) + 0.6, grade=GRADE["motor"],
                  src=SRC["motor"]),
           M.Part(names["carriage"], "motion", colors["carriage"], state, w["carriage"], group=group_car,
                  mass=FSL["mass_carriage"], grade=GRADE["fsl"], src=SRC["fsl"])]
    return out


def motion_parts(M, x=0.0, y=0.0):
    """XY base plate, Y and X modules with folded motors, carriages, the water-cooled table, the Y and X energy
    chains with their trays and brackets (state 2); the motion controls in the electrical cabinet (state 6)."""
    hx, hy = M.V("head_x"), M.V("head_y")
    z = stack_z(M)
    blue, dark, car_c = M.COL["motion"], "#23364d", "#5b7da8"
    parts = []
    # base plate: under the Y module, its folded motor and the Y chain's tray (made, aluminum)
    bp = M.box(hx - 230, hx + 135, hy - 330, hy + 345, z["floor"], z["y_base"])
    bp = bp.cut(M.cylz(hx, 120.0, z["floor"] - 1, z["y_base"] + 1, 21))         # over the floor's cable gland
    parts.append(M.Part("XY base plate (13 mm aluminum)", "motion", blue, 2, bp, material="al", grade="M",
                        src="this model (carries the Y module, its motor and the Y chain tray)"))
    # Y module (fixed), its carriage (y)
    yo = y_origin(M)
    parts += _module_parts(M, "y", yo, R_Y, FSL["s0"] + S_XY / 2 - y, "static", "y",
                           2, {"body": "Y ballscrew module FUYU FSL120, 300 mm stroke",
                               "motor": "Y ballscrew motor, NEMA 23 closed loop, folded (right side)",
                               "carriage": "Y carriage block (FSL120)"},
                           {"body": blue, "motor": dark, "carriage": car_c})
    # X module on the Y carriage (y), its carriage (xy)
    xo = x_origin(M, y)
    parts += _module_parts(M, "x", xo, R_X, FSL["s0"] + S_XY / 2 - x, "y", "xy",
                           2, {"body": "X ballscrew module FUYU FSL120, 300 mm stroke",
                               "motor": "X ballscrew motor, NEMA 23 closed loop, folded (back side)",
                               "carriage": "X carriage block (FSL120)"},
                           {"body": blue, "motor": dark, "carriage": car_c})
    # the table: water-cooled aluminum plate on the X carriage
    parts += table_parts(M, x, y)
    # energy chains (re-shaped with y and x: motion groups "chain_y" and "chain_x")
    parts += chain_parts(M, "y", x, y)
    parts += chain_parts(M, "x", x, y)
    if getattr(M, "VARIANT", None) != "rack":
        parts += control_parts(M)
    return parts


def table_parts(M, x, y):
    """The table on the X carriage: a 6061 plate with a gun-drilled water loop (two legs along Y at +-45 mm, joined
    by a cross bore at the front, plugged), push-in fittings on the back face, counterbored screws to the carriage,
    tapped holes for the standoffs, the notch for the power-meter head."""
    hx, hy = M.V("head_x") + x, M.V("head_y") + y
    z = stack_z(M)
    z0, z1 = z["x_car"], z["table"]
    T = 125.0
    t = M.box(hx - T, hx + T, hy - T, hy + T, z0, z1)
    t = t.cut(M.cylz(hx - 150, hy - 150, z0 - 1, z1 + 1, 56))                   # notch for the power-meter head
    a, b, _ = FSL["car_holes"]
    for sa in (-1, 1):                                                         # to the X carriage (along X, across Y)
        for sb in (-1, 1):
            t = t.cut(M.cylz(hx + sa * a / 2, hy + sb * b / 2, z0 - 1, z1 + 1, 3.3))
            t = t.cut(M.cylz(hx + sa * a / 2, hy + sb * b / 2, z1 - 6.5, z1 + 1, 5.5))
    for sx in (-1, 1):                                                         # standoff screws (tapped M5)
        for sy in (-1, 1):
            t = t.cut(M.cylz(hx + sx * 90, hy + sy * 90, z0 - 1, z1 + 1, 2.1))
    zc = (z0 + z1) / 2
    for xr in (-45.0, 45.0):                                                   # legs, drilled from the back face
        t = t.cut(M.cyl((hx + xr, hy + T + 1, zc), (0, -1, 0), 4.0, T + 105 + 1))
    t = t.cut(M.cyl((hx + T + 1, hy - 105, zc), (-1, 0, 0), 4.0, T + 45 + 1))   # cross bore from the right, plugged
    parts = [M.Part("X carriage table, water-cooled 250 x 250 x 15 (aluminum)", "motion", "#3d79c2", 2, t,
                    group="xy", material="al", grade="M",
                    src="this model: 6061 plate, Ø8 gun-drilled loop (plugged), 4 x M6 to the carriage")]
    fit = [M.cyl((hx + xr, hy + T - 0.5, zc), (0, 1, 0), 6.0, 14.5) for xr in (-45.0, 45.0)]
    parts.append(M.Part("Table water fittings, push-in 1/8 NPT x 6 mm (2)", "motion", "#9aa0a6", 2, M.fuse(*fit),
                        group="xy", mass=0.04, grade=GRADE["fitting"], src=SRC["fitting"]))
    return parts


def chain_parts(M, which, x, y):
    """Chain mesh (motion group chain_y or chain_x), its tray (made) and its two end brackets (made)."""
    pts, info = chain_xy_geom(M, which, x, y)
    c = CHAIN[which]
    parts = [M.Part(f"{which.upper()} energy chain, {c['series']}", "motion", "#2b2b2b", 2, None,
                    group=f"chain_{which}", mesh=chain_mesh(which, pts, info), mass=c["kgm"] * info["L"] / 1000.0,
                    grade=GRADE["chain"], src=SRC["chain"], note=f"length {info['L']:.0f} mm, R {c['R']:.0f}")]
    z = stack_z(M)
    F, e = info["F"], info["end"]
    reach = S_XY / 2 + c["R"] + 2 * c["pitch"] + c["ha"] / 2 + 15
    if which == "y":
        x_in, x_out = F[0] + c["ha"] / 2 + 2, F[0] - 2 * c["R"] - c["ha"] / 2 - 2
        y0, y1 = F[1] - 20, F[1] + reach
        tray = M.box(x_out - 2, x_in + 2, y0, y1, z["y_base"], z["y_base"] + 3)
        tray = tray.fuse(M.box(x_out - 4, x_out - 2, y0, y1, z["y_base"], z["y_base"] + 30))
        parts.append(M.Part("Y energy-chain tray (2 mm steel)", "motion", "#7d8790", 2, tray, material="steel",
                            grade="M", src="this model (support for a chain lying on its side)"))
        fb = M.box(F[0] - c["ha"] / 2, F[0] + c["ha"] / 2, F[1] - 12, F[1], z["y_base"] + 3, F[2] + c["Ba"] / 2)
        parts.append(M.Part("Y energy-chain fixed bracket", "motion", "#7d8790", 2, fb, material="steel",
                            grade="M", src="this model"))
        mb = M.box(e[0] - c["ha"] / 2, e[0] + c["ha"] / 2, e[1], e[1] + 12, F[2] - c["Ba"] / 2 + 2, z["x_base"])
        parts.append(M.Part("Y energy-chain moving bracket (under the X module)", "motion", "#7d8790", 2, mb,
                            group="y", material="steel", grade="M", src="this model"))
    else:
        hx, hy = M.V("head_x"), M.V("head_y") + y
        y_in, y_out = F[1] - c["ha"] / 2 - 2, F[1] + 2 * c["R"] + c["ha"] / 2 + 2
        x0, x1 = F[0] - reach, F[0] + 20
        zt0 = z["x_base"] + 3.0
        tray = M.box(x0, x1, y_in, y_out + 2, zt0, zt0 + 3)
        tray = tray.fuse(M.box(x0, x1, y_out, y_out + 2, zt0, zt0 + 30))
        tray = tray.fuse(M.box(x0, x1, hy + FSL["W"] / 2, y_in, zt0, zt0 + 40))     # flange on the X body's face
        parts.append(M.Part("X energy-chain tray (2 mm steel, on the X module's back face)", "motion", "#7d8790",
                            2, tray, group="y", material="steel", grade="M",
                            src="this model (support for a chain lying on its side)"))
        fb = M.box(F[0], F[0] + 12, F[1] - c["ha"] / 2, F[1] + c["ha"] / 2, zt0 + 3, F[2] + c["Ba"] / 2)
        parts.append(M.Part("X energy-chain fixed bracket", "motion", "#7d8790", 2, fb, group="y",
                            material="steel", grade="M", src="this model"))
        ex = e[0]
        mb = M.box(ex, ex + 12, e[1] - c["ha"] / 2, e[1] + c["ha"] / 2, F[2] - c["Ba"] / 2 + 2, z["x_car"])
        mb = mb.fuse(M.box(ex, ex + 12, hy + 70.0, e[1] + c["ha"] / 2, z["x_car"] - 6, z["x_car"]))
        parts.append(M.Part("X energy-chain moving bracket (under the table's back edge)", "motion", "#7d8790", 2,
                            mb, group="xy", material="steel", grade="M", src="this model"))
    return parts


def control_parts(M):
    return []


def heater_stack(M, cx, cy, zt, group="xy", state=3, robot=False):
    """Insulation board, standoffs, heater plate with its cartridges and thermocouples, substrate, clamps, terminal
    box: centered at (cx, cy) on a surface at Z = zt. `robot` names the parts for the robot table's scene."""
    tag = " (robot table)" if robot else ""
    sub = "robot" if robot else "bed"
    parts = []
    zi1 = zt + STACK["ins"]
    ins = M.box(cx - 125, cx + 125, cy - 125, cy + 125, zt, zi1)
    if not robot:
        ins = ins.cut(M.cylz(cx - 150, cy - 150, zt - 1, zi1 + 1, 56))          # notch for the power meter
    for sx in (-1, 1):
        for sy in (-1, 1):
            ins = ins.cut(M.cylz(cx + sx * 90, cy + sy * 90, zt - 1, zi1 + 1, STANDOFF["d"] / 2 + 0.6))
    parts.append(M.Part(f"Calcium-silicate insulation board{tag}", sub, "#e8e2cf", state, ins, group=group,
                        material="calsil", grade=GRADE["ins"], src=SRC["ins"]))
    so = [M.cylz(cx + sx * 90, cy + sy * 90, zt, zi1, STANDOFF["d"] / 2) for sx in (-1, 1) for sy in (-1, 1)]
    parts.append(M.Part(f"Ceramic standoffs (4){tag}", sub, "#f4f1ea", state, M.fuse(*so), group=group,
                        material="ceramic", grade=GRADE["standoff"], src=SRC["standoff"]))
    zh0, zh1 = zi1, zi1 + STACK["heater"]
    zb = zh0 + STACK["heater"] / 2                                               # bore axis
    hp = M.box(cx - 100, cx + 100, cy - 100, cy + 100, zh0, zh1)
    xs = [(-2.5 + k) * HEATER["pitch_y"] for k in range(HEATER["n"])]
    for xx in xs:                                                               # bores from the back (+Y) face
        hp = hp.cut(M.cyl((cx + xx, cy + 101, zb), (0, -1, 0), HEATER["bore"] / 2, 1 + HEATER["bore_depth"]))
    for xx, depth in TC_HOLES:                                                  # two thermocouple holes
        hp = hp.cut(M.cyl((cx + xx, cy + 101, zb), (0, -1, 0), TC["d"] / 2 + 0.2, depth + 1))
    for sx in (-1, 1):                                                          # standoff screws from the top
        for sy in (-1, 1):
            hp = hp.cut(M.cylz(cx + sx * 90, cy + sy * 90, zh0 - 1, zh1 + 1, 2.75))
            hp = hp.cut(cq.Solid.makeCone(2.75, 5.3, 2.6, cq.Vector(cx + sx * 90, cy + sy * 90, zh1 - 2.6)))
    for (dx, dy) in CLAMP_AT:                                                   # clamp screws, tapped M6 x 12
        hp = hp.cut(M.cylz(cx + dx, cy + dy, zh1 - 12, zh1 + 1, 2.5))
    parts.append(M.Part(f"Heater plate 200 x 200 x 25 (steel){tag}", sub, M.COL["heat"], state, hp, group=group,
                        material="steel", grade="M", src="this model (six blind bores from the back face, two "
                                                         "thermocouple holes, tapped clamp and standoff holes)"))
    # cartridges recessed in their bores so the heated length is centered on the plate; leads leave the back face
    y0 = cy + HEATER["L"] / 2
    ch = [M.cyl((cx + xx, y0, zb), (0, -1, 0), HEATER["d"] / 2, HEATER["L"]) for xx in xs]
    leads = [M.cyl((cx + xx, y0 - 0.5, zb), (0, 1, 0), HEATER["lead_d"] / 2, 100 - y0 + cy + 12.0) for xx in xs]
    parts.append(M.Part(f"Cartridge heaters 6 x 250 W (12.7 x 152){tag}", sub, "#7f8c8d", state,
                        M.fuse(*ch, *leads), group=group, mass=6 * 0.16, grade=GRADE["heater"], src=SRC["heater"]))
    tcs = []
    for xx, depth in TC_HOLES:
        tcs.append(M.cyl((cx + xx, cy + 100 - depth, zb), (0, 1, 0), TC["d"] / 2, depth + TC["fitting"]).fuse(
            M.cyl((cx + xx, cy + 100 + TC["fitting"] - 0.5, zb), (0, 1, 0), 2.5, 20)))
    parts.append(M.Part(f"Type-K thermocouples (2: control, over-temperature){tag}", sub, "#999999", state,
                        M.fuse(*tcs), group=group, mass=0.04, grade=GRADE["tc"], src=SRC["tc"]))
    zs0, zs1 = zh1, zh1 + STACK["sub"]
    parts.append(M.Part(f"Substrate 150 x 150 x 12{tag}" if robot else "Substrate 150 x 150 x 12", sub,
                        "#b87333", state, M.box(cx - 75, cx + 75, cy - 75, cy + 75, zs0, zs1), group=group,
                        material="steel", grade="M", src="design P6"))
    cl = []
    for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        cl.append(_clamp(M, cx, cy, dx, dy, zh1, zs1))
    parts.append(M.Part(f"Low toe clamps (4){tag}", sub, "#555b60", state, M.fuse(*cl), group=group,
                        material="steel", grade=GRADE["clamp"], src=SRC["clamp"]))
    return parts


def _clamp(M, cx, cy, dx, dy, zh1, zs1):
    """One low-profile toe clamp on the substrate edge, screw into the heater plate at 92 mm from the center."""
    c = CLAMP
    # local: along the clamp's axis (pointing inward), across
    r_out, r_in = 75.0 + c["L"] - c["toe"], 75.0 - c["toe"]
    if dx:
        lo, hi = sorted((cx + dx * r_in, cx + dx * r_out))
        body = M.box(lo, hi, cy - c["W"] / 2, cy + c["W"] / 2, zs1, zs1 + c["H"] - 1)
        heel = M.box(*sorted((cx + dx * (75.0 + 2), cx + dx * r_out)), cy - c["W"] / 2, cy + c["W"] / 2, zh1, zs1)
        scr = M.cylz(cx + dx * 92, cy, zs1 + c["H"] - 1, zs1 + c["H"], 5.0)
    else:
        lo, hi = sorted((cy + dy * r_in, cy + dy * r_out))
        body = M.box(cx - c["W"] / 2, cx + c["W"] / 2, lo, hi, zs1, zs1 + c["H"] - 1)
        heel = M.box(cx - c["W"] / 2, cx + c["W"] / 2, *sorted((cy + dy * (75.0 + 2), cy + dy * r_out)), zh1, zs1)
        scr = M.cylz(cx, cy + dy * 92, zs1 + c["H"] - 1, zs1 + c["H"], 5.0)
    return M.fuse(body, heel, scr)


def bed_parts(M, x=0.0, y=0.0, with_wall=True):
    """The heater stack on the table, the power-meter head and its bracket, the heater terminal box (state 3)."""
    hx, hy = M.V("head_x") + x, M.V("head_y") + y
    z = stack_z(M)
    parts = heater_stack(M, hx, hy, z["table"])
    # terminal box for the six cartridges' leads and the thermocouples, hung on the table's back face (made)
    zb0 = z["x_car"] - 11.0
    tb = M.box(hx - 122, hx - 57, hy + 125, hy + 160, zb0, z["table"] + 4)
    tb = tb.cut(M.box(hx - 120.5, hx - 58.5, hy + 126.5, hy + 158.5, zb0 + 1.5, z["table"] + 5))
    parts.append(M.Part("Heater terminal box (ceramic block, 1.5 mm steel)", "bed", "#5a6570", 3, tb, group="xy",
                        material="steel", grade="M", src="this model"))
    # power-meter head (table offset -150, -150), top 10 mm under the substrate top, and its bracket
    pmz1 = z["sub_top"] - 10.0
    pc = (hx - 150, hy - 150)
    parts.append(M.Part("Power-meter head (water-cooled, 1-1.5 kW)", "bed", "#1f1f1f", 3,
                        M.cylz(pc[0], pc[1], pmz1 - PMETER["H"], pmz1, PMETER["D"] / 2), group="xy",
                        mass=PMETER["mass"], grade=GRADE["pm"], src=SRC["pm"]))
    zb0 = pmz1 - PMETER["H"] - 6
    parts.append(M.Part("Power-meter bracket", "bed", "#5a6570", 3,
                        M.box(hx - 200, hx - 60, hy - 200, hy - 137, zb0, zb0 + 6).fuse(
                            M.box(hx - 100, hx - 60, hy - 137, hy - 125, zb0, z["table"])),
                        group="xy", material="al", grade="M", src="this model"))
    if with_wall:
        zw = z["sub_top"]
        parts.append(M.Part("Test wall 60 x 10 x 40 (the build)", "build", M.COL["build"], 3,
                            M.box(hx - 30, hx + 30, hy - 5, hy + 5, zw, zw + M.V("wall_h")), group="xy",
                            material="cu", grade="M", src="task"))
    return parts


def robot_bed(M, pc, zt):
    """The robot table's heater stack (state 8): the same stack as the machine's, no power-meter notch."""
    return heater_stack(M, pc[0], pc[1], zt, group="static", state=8, robot=True)


def z_geom(M, zc_face, rt):
    """Where the Z module sits: its base on the column's front face, the fold housing at the top. Returns the local
    origin (the body's motor end, at the top) and the carriage-center Z at z = 0."""
    Lb = S_Z + FSL["Lb0"]
    z_top = rt + 2.0 + Lb                         # body bottom 2 mm over the roof
    origin = np.array([M.V("head_x"), zc_face + 14.0 + FSL["H"], z_top])
    zc0 = z_top - FSL["s0"] - S_Z                  # carriage center at the bottom of the stroke (z = 0)
    return origin, zc0


def z_parts(M, z, zc_face, car0, rt, state=4):
    """Z module (fixed), its folded braked motor at the top, the carriage (z), the adapter plate to the Z arm (z),
    and the Z energy chain beside the column (re-shaped with z)."""
    origin, zc0 = z_geom(M, zc_face, rt)
    s_car = FSL["s0"] + S_Z - z                      # s grows downward from the top end
    blue, dark, car_c = M.COL["motion"], "#23364d", "#5b7da8"
    parts = _module_parts(M, "z", origin, R_Z, s_car, "static", "z", state,
                          {"body": "Z ballscrew module FUYU FSL120, 200 mm stroke",
                           "motor": "Z ballscrew motor, NEMA 23 closed loop with 24 V brake, folded (left side)",
                           "carriage": "Z carriage block (FSL120)"},
                          {"body": blue, "motor": dark, "carriage": car_c}, brake=True, stroke=S_Z)
    hx = M.V("head_x")
    ctop = zc0 + z + FSL["Lc"] / 2
    plate = M.box(hx - 60, hx + 60, zc_face, zc_face + 14.0, car0, ctop)
    a, b, _ = FSL["car_holes"]
    for sa in (-1, 1):
        for sb in (-1, 1):
            plate = plate.cut(M.cyl((hx + sb * b / 2, zc_face - 1, zc0 + z + sa * a / 2), (0, 1, 0), 3.3, 16))
    parts.append(M.Part("Z carriage plate (adapter to the Z arm, 14 mm aluminum)", "motion", blue, state, plate,
                        group="z", material="al", grade="M", src="this model (carriage pattern to the Z arm)"))
    pts, info = chain_z_geom(M, z, zc_face, car0)
    c = CHAIN["z"]
    parts.append(M.Part(f"Z energy chain, {c['series']}", "motion", "#2b2b2b", state, None, group="chain_z",
                        mesh=chain_mesh("z", pts, info), mass=c["kgm"] * info["L"] / 1000.0, grade=GRADE["chain"],
                        src=SRC["chain"], note=f"length {info['L']:.0f} mm, R {c['R']:.0f}"))
    F, e = info["F"], info["end"]
    xw1 = F[0] + c["Ba"] / 2
    fb = M.box(hx + 100.0, xw1, F[1] - c["ha"] / 2, F[1] + c["ha"] / 2 + 6.0, F[2], F[2] + 14)
    parts.append(M.Part("Z energy-chain fixed bracket (on the column)", "motion", "#7d8790", state, fb,
                        material="steel", grade="M", src="this model"))
    mb = M.box(hx + 60.0, xw1, e[1] - c["ha"] / 2, e[1] + c["ha"] / 2, e[2] - 14, e[2])
    mb = mb.fuse(M.box(hx + 60.0, hx + 66.0, e[1] - c["ha"] / 2, zc_face + 14.0, e[2] - 14, e[2]))
    parts.append(M.Part("Z energy-chain moving bracket (on the carriage plate)", "motion", "#7d8790", state, mb,
                        group="z", material="steel", grade="M", src="this model"))
    return parts


# Designed contacts of this subsystem's parts (name fragments, matched in either order), added to checks.JOINTS
JOINTS = [
    ("Y ballscrew motor", "Y ballscrew module", "fold housing bolted to the body's end"),
    ("Y ballscrew motor", "XY base plate", "fold housing on the base plate"),
    ("Y carriage block", "Y ballscrew module", "carriage on its module"),
    ("X ballscrew module", "Y carriage block", "X module bolted on the Y carriage"),
    ("X ballscrew motor", "X ballscrew module", "fold housing bolted to the body's end"),
    ("X ballscrew motor", "Y carriage block", "fold housing over the Y carriage"),
    ("X carriage block", "X ballscrew module", "carriage on its module"),
    ("X carriage table", "X carriage block", "table bolted to the carriage"),
    ("Table water fittings", "X carriage table", "fittings threaded into the table"),
    ("Calcium-silicate insulation board", "X carriage table", "board on the table"),
    ("Ceramic standoffs", "X carriage table", "standoff screwed to the table"),
    ("Heater terminal box", "X carriage table", "box hung on the table's back face"),
    ("Power-meter bracket", "X carriage table", "bracket bolted to the table's front face"),
    ("Y energy chain", "Y energy-chain tray", "chain lies in its tray"),
    ("Y energy chain", "Y energy-chain fixed bracket", "end link in its bracket"),
    ("Y energy chain", "Y energy-chain moving bracket", "end link in its bracket"),
    ("Y energy-chain tray", "XY base plate", "tray screwed to the base plate"),
    ("Y energy-chain fixed bracket", "Y energy-chain tray", "bracket on the tray"),
    ("Y energy-chain moving bracket", "X ballscrew module", "bracket under the X module"),
    ("X energy chain", "X energy-chain tray", "chain lies in its tray"),
    ("X energy chain", "X energy-chain fixed bracket", "end link in its bracket"),
    ("X energy chain", "X energy-chain moving bracket", "end link in its bracket"),
    ("X energy-chain tray", "X ballscrew module", "tray screwed to the X module's back face"),
    ("X energy-chain fixed bracket", "X energy-chain tray", "bracket on the tray"),
    ("X energy-chain moving bracket", "X carriage table", "bracket under the table's back edge"),
    ("Z ballscrew motor", "Z ballscrew module", "fold housing bolted to the body's end"),
    ("Z ballscrew motor", "Z column plate", "fold housing against the column"),
    ("Z carriage block", "Z ballscrew module", "carriage on its module"),
    ("Z carriage plate", "Z carriage block", "plate bolted to the carriage"),
    ("Z energy chain", "Z energy-chain fixed bracket", "end link in its bracket"),
    ("Z energy chain", "Z energy-chain moving bracket", "end link in its bracket"),
    ("Z energy-chain fixed bracket", "Z column plate", "bracket on the column's front face"),
    ("Z energy-chain moving bracket", "Z carriage plate", "bracket on the carriage plate's side"),
    ("insulation board (robot table)", "Fixed table", "board on the table"),
    ("Ceramic standoffs (4) (robot table)", "Fixed table", "standoffs screwed to the table"),
    ("Motion controls", "Electrical cabinet", "mounted on the cabinet's backplate (the cabinet is an envelope)"),
]
VENDOR = []
GRADE = {"fsl": "B", "motor": "B", "chain": "B", "fitting": "B", "ins": "B", "standoff": "B", "heater": "B",
         "tc": "B", "clamp": "B", "pm": "B"}
SRC.update({k: "placeholder" for k in GRADE})
