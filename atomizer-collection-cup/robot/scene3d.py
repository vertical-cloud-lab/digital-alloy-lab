"""A 3-D model of the atomizer for the measuring guides, the next-visit sheet and the measured floor plan.

    xvfb-run -a python robot/scene3d.py        # a test render of the whole machine: /tmp/scene3d_test.png

Used by guides3d.py (the seven picture guides), readings.py (out/img/measured_plan.png) and
measuring_sheet_visit2.py (its two sketches). Each part carries a key, so a guide can draw the part being measured
in solid color and everything else see-through.

Frame: mm, from Mark A (the floor under the cone's axis), x to the operator's right, y back into the machine, z up
from the floor. That is readings.py's frame with heights from the floor; the CAD's frame (z = 0 at the KF joint's
mid-plane) is shifted up by FACE - 2.

Where each part comes from:
- the cone, its measured KF flange (75.89 OD, 48.88 bore), its side port, the cone's handles and the KF joint's
  centering ring, O-ring and clamp: the folder's CAD (../cad/parts.py: cone_section, joint_hardware), with the side
  port at 0 deg as Audrey read it;
- the stock cup: ../cad/parts.py stock_cup (the layout in ../dims/README.md);
- measured on Dec 29 (readings.py M, photo_readings_2026-12-29.md): the KF face 246 above the concrete, the chamber's
  front (120 ahead of the axis) and underside (179 above the face), the blue cabinet's front (148 behind) and
  underside (134), the rails (460 left, 205 right, 92-134 up, from 4 mm behind the axis), the couplings' nearest edge
  (66 right) and bottom (63 under the face), the hose loop's far leg (166-184 right), Mark A, the 670 mm tape, the
  walls (3.685 m left, 1.73 m right), the walkway (400 mm in front of A), the lid knob, the door's swing;
- Audrey's answers of Dec 30: every height at Mark A is to the concrete; the closer hose hangs in the plane through
  the axis; the stay-out zone (stay_out_zone(): right of the couplings' nearest edge, from the couplings down to the
  floor), which the other hose is inside;
- estimated (labeled so in every image): the chamber's top and sides, the furnace and lid, the latch, the door and
  its knobs, the ultrasonic tower and its cable (params_r.ROOM, the training-video models, heights lowered about 60 mm
  to the measured knob; visit2's schematic), the hoses' path (photo A), the mat's edges (Q2), the touchscreen.
"""

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for p_ in (ROOT, ROOT / "cad", HERE, HERE / "catalog"):
    if str(p_) not in sys.path:
        sys.path.insert(0, str(p_))
import params as P  # noqa: E402
import readings as RD  # noqa: E402

M = RD.M
CACHE = Path("/tmp/scene3d_cache")
FACE = M["face_to_floor"]                          # 246: the cone's KF sealing face above the concrete
G = P.CONE_KF.ring_thk / 2                         # 2: the face sits this far above the joint's mid-plane
DZ = FACE - G                                      # CAD frame (z 0 at the joint's mid-plane) -> floor frame
UNDER = FACE + M["chamber_bot_above_face"]         # 425: the chamber's underside (measured)
CH = dict(x0=-403.0, x1=182.0, y0=M["chamber_front_y"], y1=120.0, top=1070.0)   # D-shaped, round right end
FUR = dict(c=(-288.0, 0.0), r=135.0, top=1290.0)   # the furnace housing on the chamber (estimated)
LID = dict(r=128.0, top=1440.0)
KNOB = (M["knob"]["x"], M["chamber_front_y"] + M["knob"]["y_back_of_front"],
        FACE + M["chamber_bot_above_face"] + M["knob"]["above_underside"])       # (-180, -50, 1405): measured
LATCH = dict(y=-30.0, foot=1105.0, top=1255.0, keeper=1312.0)                    # on the furnace's right side
DOOR = dict(x=-403.0, y0=-128.0, y1=128.0, z0=715.0, z1=1055.0, knobs=(975.0, 780.0))
TOWER = dict(door_end=(-410.0, 820.0), out_end=(-655.0, 575.0), r=45.0)        # the ultrasonic tower (x, z), y 0
CAB = dict(x0=-403.0, x1=342.0, y0=M["cabinet_front_y"], y1=665.0, z0=M["cabinet_bot"], z1=1600.0)
HMI = dict(c=(420.0, 120.0, 1420.0), w=400.0, h=263.0)                           # the screen of photo E6
RAIL_W = 40.0
COUPLING = dict(x=65.97 + 33.64 / 2, d=33.64, z_top=304.0, z_bot=FACE - 63.0, fit_d=20.0, fit_len=20.0, hose_d=18.0)
HOSE_FAR = 166.0 + 18.0 / 2                         # the loop's far leg: its center (A1 166 to its near side, Dec 30)
MAT = dict(x0=-110.0, x1=1400.0, y0=-1300.0, y1=-70.0, t=M["mat_t"])            # edges estimated (Q2)
WALK_Y = M["walkway_y"]
# Audrey's stay-out zone (Dec 30): right of the couplings' nearest edge, from the couplings down to the floor. Drawn
# from the chamber's front to the cabinet's, out to the right rail's inside face, up to the couplings' elbow.
STAY_OUT = dict(x0=M["stay_out_x"], x1=M["rail_right_x"] - RAIL_W / 2, y0=M["chamber_front_y"],
                y1=M["cabinet_front_y"], z1=COUPLING["z_top"])

# colors (RGB 0-1)
STEEL = (0.78, 0.79, 0.81)
STEEL_DK = (0.55, 0.57, 0.60)
BLUE_CAB = (0.17, 0.26, 0.62)
BLACK = (0.08, 0.08, 0.09)
FKM = (0.13, 0.13, 0.14)
CONCRETE = (0.86, 0.86, 0.84)
MAT_C = (0.50, 0.51, 0.53)
TAPE_C = (0.93, 0.89, 0.74)
GHOST = (0.70, 0.73, 0.78)
HI = (0.96, 0.52, 0.10)          # the part being measured
RED = (0.78, 0.16, 0.13)
GREEN = (0.12, 0.52, 0.29)
NICKEL = (0.72, 0.72, 0.70)
PURPLE = (0.55, 0.38, 0.68)


@dataclass
class Part:
    key: str                     # group key a guide highlights or hides by
    name: str
    mesh: object                 # pyvista.PolyData, floor frame
    color: tuple
    est: bool = False            # estimated place or shape (labeled in the images)
    opacity: float = 1.0         # its own opacity when not ghosted (the mat, the walkway's tint)
    meta: dict = field(default_factory=dict)


# ------------------------------------------------------------------------------------------------- meshes
def pv():
    import pyvista
    return pyvista


def tess(shape, tol=0.15, ang=0.3):
    """A CadQuery shape as a pyvista mesh with split normals."""
    v, t = shape.tessellate(tol, ang)
    pts = np.array([(q.x, q.y, q.z) for q in v], float)
    faces = np.hstack([np.full((len(t), 1), 3), np.array(t, int)]).ravel()
    return pv().PolyData(pts, faces).compute_normals(split_vertices=True, feature_angle=35.0,
                                                     auto_orient_normals=False)


def cached(name, build):
    """build() -> CadQuery shape; tessellated once and kept in CACHE (delete it after the CAD changes)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (name.replace(" ", "_").replace("/", "_").replace(":", "") + ".vtp")
    if f.exists():
        return pv().read(str(f))
    m = tess(build())
    m.save(str(f))
    return m


def up(m, dz=DZ):
    return m.translate((0.0, 0.0, dz), inplace=False)


def box(x0, x1, y0, y1, z0, z1):
    return pv().Box((x0, x1, y0, y1, z0, z1))


def cyl(c0, c1, r, res=48, capping=True):
    c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
    d = c1 - c0
    L = float(np.linalg.norm(d))
    return pv().Cylinder(center=(c0 + c1) / 2, direction=d / L, radius=r, height=L, resolution=res, capping=capping)


def sphere(c, r, res=24):
    return pv().Sphere(radius=r, center=c, theta_resolution=res, phi_resolution=max(8, res * 2 // 3))


def tube_path(pts, r, n=120, sides=20):
    """A round tube along a smooth spline through pts."""
    sp = pv().Spline(np.asarray(pts, float), n)
    return sp.tube(radius=r, n_sides=sides, capping=True)


def prism(xy, z0, z1):
    """A vertical prism over a closed plan outline xy [(x, y), ...] (counter-clockwise)."""
    xy = np.asarray(xy, float)
    n = len(xy)
    pts = np.c_[xy, np.full(n, z0)]
    face = np.r_[n, np.arange(n)]
    poly = pv().PolyData(pts, face)
    return poly.extrude((0, 0, z1 - z0), capping=True).triangulate().compute_normals(
        split_vertices=True, feature_angle=35.0, auto_orient_normals=True)


def d_outline(x0, x1, y0, y1, n=40):
    """A D in plan: flat left side at x0, round right end reaching x1, from y0 to y1."""
    r = (y1 - y0) / 2
    cx, cy = x1 - r, (y0 + y1) / 2
    pts = [(x0, y0), (cx, y0)]
    for a in np.linspace(-math.pi / 2, math.pi / 2, n)[1:-1]:
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts += [(cx, y1), (x0, y1)]
    return pts


# --------------------------------------------------------------------------------------------- the CAD
def _cad(fn_name):
    import parts as PT
    return getattr(PT, fn_name)


def cone_parts():
    """The cone and its outlet from ../cad/parts.py, in the floor frame: [(name, mesh, color)]. The cone's frame and
    handles go up 5 mm to the measured underside (the CAD has the underside 176 above the joint; Audrey read 179
    above the face)."""
    import parts as PT
    out = []
    items = PT.cone_section()
    for i, (n, s, c, _m) in enumerate(items):
        if n.startswith("jacket water fitting"):
            continue                                   # the CAD's guessed barbs: the photos show the couplings
        m = up(cached(f"cone_{i}_{n}", lambda s=s: s))
        if n.startswith(("cone frame", "toggle latch", "latch grip")):
            m = m.translate((0, 0, 5.0), inplace=False)
        out.append((n, m, c))
    return out


def joint_parts(section=False):
    """The KF joint's centering ring, O-ring and clamp (wing nut at 180 deg, away from the side port), floor frame.
    section=True cuts away the quarter facing the front right (x > 0, y < 0) to show the inside."""
    import cadquery as cq
    import parts as PT
    import params_r as R
    kf = P.JOINT
    ring, oring = PT.kf_centring_ring(kf, 0.0)
    clamp = PT.kf_clamp(kf, 0.0, hinge_angle=R.KF_CLAMP_WING_DEG - 180.0)
    items = [("centering ring", ring, STEEL_DK), ("O-ring", oring, FKM), ("KF clamp", clamp, STEEL)]
    out = []
    cutter = cq.Workplane("XY").box(400, 400, 400).val().translate((200, -200, 0))
    for n, s, c in items:
        key = f"joint_{n}" + ("_sec" if section else "")
        m = cached(key, (lambda s=s: s.cut(cutter)) if section else (lambda s=s: s))
        out.append((n, up(m), c))
    return out


def cone_flange_section():
    """The cone's KF flange and neck, quarter cut away (as joint_parts(section=True))."""
    import cadquery as cq
    import parts as PT
    kf = P.CONE_KF
    cutter = cq.Workplane("XY").box(400, 400, 400).val().translate((200, -200, 0))
    m = cached("cone_flange_sec", lambda: PT.kf_flange(kf, +G, down=False, tube_len=P.CONE_OUTLET_LEN).cut(cutter))
    return up(m)


def stock_parts(section=False):
    """The stock cup (its KF flange, reducer, valve, plates, glass, guard, tie rods), floor frame. section: the
    flange and neck only, quarter cut away."""
    import cadquery as cq
    import parts as PT
    if section:
        kf, s = P.JOINT, P.STOCK
        cutter = cq.Workplane("XY").box(400, 400, 400).val().translate((200, -200, 0))
        m = cached("stock_flange_sec", lambda: PT.kf_flange(kf, -G, down=True, tube_len=s["neck_len"]).cut(cutter))
        return [("stock cup's KF flange", up(m), STEEL)]
    out = []
    for i, (n, s, c, _m) in enumerate(PT.stock_cup()):
        out.append((n, up(cached(f"stock_{i}_{n}", lambda s=s: s)), c))
    return out


def ring_meshes(kf, z_mid, cut=None, free=False):
    """The centering ring and its O-ring in the CAD frame (z up), as pyvista meshes. cut: "quarter" (x > 0, y < 0
    away, as the joint's section), "half" (y < 0 away) or None. free: the O-ring round (5.33), as off the joint."""
    import cadquery as cq
    import parts as PT
    pv_ = pv()
    tag_ = f"{kf.ring_id:.1f}_{z_mid:.1f}_{cut}"
    cutter = {"quarter": cq.Workplane("XY").box(400, 400, 400).val().translate((200, -200, 0)),
              "half": cq.Workplane("XY").box(400, 400, 400).val().translate((0, -200, 0))}.get(cut)

    def build(i):
        s = PT.kf_centring_ring(kf, z_mid)[i]
        return s.cut(cutter) if cutter is not None else s
    ring = cached(f"guide_ring_{tag_}", lambda: build(0))
    if not free:
        return ring, cached(f"guide_oring_{tag_}", lambda: build(1))
    a = kf.oring_cs / 2
    oring = pv_.ParametricTorus(ringradius=kf.ring_od / 2 + a, crosssectionradius=a, u_res=120, v_res=40)
    oring = oring.translate((0, 0, z_mid)).triangulate()
    if cut == "half":
        oring = oring.clip(normal=(0, -1, 0), origin=(0, 0.0, 0), invert=True)
    return ring, oring


# ------------------------------------------------------------------------------------- the whole machine
def machine(cup=True):
    """Every part of the model, floor frame. cup: the stock cup hangs on the cone (with the KF joint's ring and
    clamp); on Dec 29 it was off."""
    parts = []
    add = lambda *a, **k: parts.append(Part(*a, **k))  # noqa: E731

    # the floor, the walls (measured from A), the walkway and the mat
    flat = dict(flat=True)
    add("floor", "concrete floor", box(-2700, 1850, -1700, 2600, -6, 0), CONCRETE, meta=flat)
    for x, lab in ((M["wall_left_x"], "left wall"), (M["wall_right_x"], "right wall")):
        x0, x1 = (x - 120, x) if x < 0 else (x, x + 120)
        add("walls", lab, box(x0, x1, -1700, 1500, 0, 2740), (0.90, 0.89, 0.84))
        add("wall_base", lab + " (its foot)", box(x0, x1, -1700, 1500, 0, 160), (0.80, 0.79, 0.74), meta=flat)
    add("walkway", "walkway, from 400 mm in front of A", box(-2700, M["wall_right_x"], -1700, WALK_Y,
                                                            M["mat_t"] + 0.3, M["mat_t"] + 0.8), (0.97, 0.55, 0.50),
        opacity=0.20, meta=flat)
    add("walkway_line", "the walkway's edge", box(-2700, M["wall_right_x"], WALK_Y - 10, WALK_Y + 10,
                                                 0.3, M["mat_t"] + 1.5), RED, meta=flat)
    add("mat", "antistatic mat (edges estimated)", box(MAT["x0"], MAT["x1"], MAT["y0"], MAT["y1"], 0.0, MAT["t"]),
        MAT_C, est=True, meta=flat)
    # Mark A: a tape cross, the flange-edge ticks, and the 670 mm tape a little behind it (photos A, D)
    add("markA", "Mark A", pv().merge([box(-90, 90, -12, 12, 0, 0.8), box(-12, 12, -120, 90, 0, 0.8)]), TAPE_C,
        meta=flat)
    add("markA_line", "Mark A's lines", pv().merge([box(-90, 90, -0.8, 0.8, 0.8, 1.2),
                                                    box(-0.8, 0.8, -120, 90, 0.8, 1.2)]), BLACK)
    add("tape670", "the 670 mm tape between the feet", box(-465, 205, 52, 76, 0, 0.8), TAPE_C, meta=flat)

    # the base rails (460 left, 205 right of A; 92-134 up; from 4 mm behind the axis), the leveling feet
    for x, lab in ((M["rail_left_x"], "left rail"), (M["rail_right_x"], "right rail")):
        add("rails", lab, box(x - RAIL_W / 2, x + RAIL_W / 2, M["rail_front_y"], 700, M["rail_bot"], M["rail_top"]),
            BLUE_CAB)
        add("feet", lab + "'s foot", pv().merge([cyl((x, 30, 0), (x, 30, 14), 28),
                                                 cyl((x, 30, 14), (x, 30, M["rail_bot"]), 8)]), BLACK)
    # the blue cabinet behind (front 148 behind A, underside 134 up: measured; the rest from the model)
    add("cabinet", "blue cabinet", box(CAB["x0"], CAB["x1"], CAB["y0"], CAB["y1"], CAB["z0"], CAB["z1"]), BLUE_CAB)
    h = HMI
    add("hmi", "screen (photo E6; not yet installed?)", box(h["c"][0] - h["w"] / 2, h["c"][0] + h["w"] / 2,
                                                           CAB["y0"] - 40, CAB["y0"] - 10, h["c"][2] - h["h"] / 2,
                                                           h["c"][2] + h["h"] / 2), (0.15, 0.16, 0.18), est=True)
    # the chamber: D-shaped, its front 120 ahead of the axis, its underside 425 up (measured); the rest estimated
    add("chamber", "atomization chamber", prism(d_outline(CH["x0"], CH["x1"], CH["y0"], CH["y1"]), UNDER, CH["top"]),
        STEEL, est=True)
    # the furnace on top, its lid, the knob (measured), the latch on the furnace's right side
    add("furnace", "furnace", cyl((*FUR["c"], CH["top"]), (*FUR["c"], FUR["top"]), FUR["r"], res=64), STEEL,
        est=True)
    add("lid", "furnace lid", cyl((*FUR["c"], FUR["top"]), (*FUR["c"], LID["top"]), LID["r"], res=64), STEEL_DK,
        est=True)
    kx, ky, kz = KNOB
    add("knob", "lid knob (measured)", pv().merge([sphere((kx, ky, kz + 18), 13), cyl((kx, ky, kz - 10),
                                                                                   (kx, ky, kz + 8), 4)]), BLACK)
    xr = FUR["c"][0] + math.sqrt(FUR["r"] ** 2 - LATCH["y"] ** 2)     # the furnace's right side at the latch
    lat = [box(xr, xr + 9, LATCH["y"] - 9, LATCH["y"] + 9, LATCH["foot"], LATCH["top"]),
           box(xr - 2, xr + 14, LATCH["y"] - 14, LATCH["y"] + 14, LATCH["foot"] - 22, LATCH["foot"])]
    add("latch", "the furnace lid's latch", pv().merge(lat), (0.62, 0.65, 0.70), est=True)
    xl = FUR["c"][0] + math.sqrt(LID["r"] ** 2 - LATCH["y"] ** 2)
    add("latch", "the latch's wire loop and keeper", pv().merge([
        tube_path([(xr + 5, LATCH["y"] - 6, LATCH["top"] - 25), (xr + 3, LATCH["y"] - 6, LATCH["keeper"] - 20),
                   (xl + 4, LATCH["y"] - 6, LATCH["keeper"] + 4)], 1.6, n=30, sides=10),
        tube_path([(xr + 5, LATCH["y"] + 6, LATCH["top"] - 25), (xr + 3, LATCH["y"] + 6, LATCH["keeper"] - 20),
                   (xl + 4, LATCH["y"] + 6, LATCH["keeper"] + 4)], 1.6, n=30, sides=10),
        box(xl - 2, xl + 10, LATCH["y"] - 13, LATCH["y"] + 13, LATCH["keeper"], LATCH["keeper"] + 16)]),
        (0.62, 0.65, 0.70), est=True)
    # the side door on the chamber's left face (hinged at its back edge), its two black knobs on the front edge
    d = DOOR
    add("door", "side door", box(d["x"] - 10, d["x"], d["y0"], d["y1"], d["z0"], d["z1"]), (0.70, 0.71, 0.74),
        est=True)
    add("door_knobs", "door knobs", pv().merge([cyl((d["x"] - 10, d["y0"] + 22, z), (d["x"] - 42, d["y0"] + 22, z),
                                                    13, res=8) for z in d["knobs"]]), BLACK, est=True)
    # the ultrasonic tower on the door (estimated: rises toward the door at 45 deg; photo E), its cable
    (x1, z1), (x0, z0) = TOWER["door_end"], TOWER["out_end"]
    a = np.array([x0, 0, z0])
    b = np.array([x1, 0, z1])
    u = (b - a) / np.linalg.norm(b - a)
    add("tower", "ultrasonic tower", pv().merge([cyl(a + u * 40, b, TOWER["r"]),
                                                  cyl(a, a + u * 40, TOWER["r"] * 0.55),
                                                  cyl(b - u * 70, b - u * 30, TOWER["r"] * 1.45, res=8)]),
        (0.60, 0.58, 0.66), est=True)
    low = M["tower_cable_low"]
    add("cable", "the tower's cable (path estimated; lowest point 620 measured)",
        tube_path([a + u * 10 + np.array([0, -10, 0]), (x0 - 120, -40, low + 40), (x0 - 260, -60, low),
                   (x0 - 450, -30, low + 60), (x0 - 620, 40, low + 180)], 7.0), BLACK, est=True)

    # the cone (CAD), its outlet flange and side port (side port at 0 deg, as read), the handles
    for n, m, c in cone_parts():
        key = ("cone_flange" if "outlet flange" in n else "side_port" if "side port" in n else
               "handles" if n.startswith(("toggle latch", "latch grip")) else "cone")
        add(key, n, m, c)
    # the cooling-water couplings and hoses (photo A; the hoses' path is estimated)
    cp = COUPLING
    cx = cp["x"]
    add("couplings", "cooling-water coupling (nearest edge 66 mm right of A)", pv().merge([
        cyl((38, 0, cp["z_top"]), (cx, 0, cp["z_top"]), 9),                 # the stub out of the cone's jacket
        sphere((cx, 0, cp["z_top"]), 12),                                   # the elbow
        cyl((cx, 0, cp["z_top"]), (cx, 0, cp["z_top"] - 45), 11),
        cyl((cx, 0, cp["z_top"] - 45), (cx, 0, cp["z_bot"]), cp["d"] / 2, res=6),   # the coupling's hex body
        cyl((cx, 0, cp["z_bot"]), (cx, 0, cp["z_bot"] - cp["fit_len"]), cp["fit_d"] / 2)]), NICKEL)
    hz = cp["z_bot"] - cp["fit_len"]
    add("hoses", "hose from the coupling (in the plane through the axis, Dec 30; its path estimated)",
        tube_path([(cx, 0, hz), (cx, 0, hz - 60), (cx + 8, 0, 60), (cx + 35, 0, 24), (HOSE_FAR - 20, 0, 40),
                   (HOSE_FAR, 0, 110), (HOSE_FAR + 4, 6, 230), (HOSE_FAR + 15, 60, 330), (HOSE_FAR + 25, 140, 360)],
                  cp["hose_d"] / 2), BLACK, est=True)
    add("hoses", "second hose, from the barbed fitting behind the elbow (path estimated)",
        tube_path([(cx + 18, 22, cp["z_top"] - 22), (cx + 45, 40, cp["z_top"] - 30), (cx + 70, 90, cp["z_top"] - 10),
                   (cx + 80, 140, cp["z_top"] + 10)], 9.0), BLACK, est=True)
    if cup:
        for n, m, c in joint_parts():
            add({"centering ring": "ring", "O-ring": "oring", "KF clamp": "kf_clamp"}[n], n, m, c)
        for n, m, c in stock_parts():
            add("stock_flange" if "KF flange" in n else "stock_cup", n, m, c)
    return parts


def stay_out_zone():
    """Audrey's stay-out zone of Dec 30 as a box, for render()'s extras: right of the couplings' nearest edge (x 66),
    from the floor up to the couplings."""
    z = STAY_OUT
    return box(z["x0"], z["x1"], z["y0"], z["y1"], 0.4, z["z1"])


# ---------------------------------------------------------------------------------- 3-D annotation parts
def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def arrow(p0, p1, r=1.2, head=None, both=False):
    """A shaft from p0 to p1 with a cone head at p1 (and at p0 if both)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    u = _unit(p1 - p0)
    L = float(np.linalg.norm(p1 - p0))
    hl = head or min(r * 7.0, L * 0.4)
    a0 = p0 + u * (hl if both else 0.0)
    a1 = p1 - u * hl
    out = [cyl(a0, a1, r, res=16)]
    out.append(pv().Cone(center=p1 - u * hl / 2, direction=u, height=hl, radius=r * 3.0, resolution=24))
    if both:
        out.append(pv().Cone(center=p0 + u * hl / 2, direction=-u, height=hl, radius=r * 3.0, resolution=24))
    return pv().merge(out)


def dim(p0, p1, off, r=0.8, ext=True, gap=1.5):
    """A dimension between two faces: extension lines from p0 and p1 along off (a vector), and a double arrow
    between their ends. Returns (mesh, midpoint of the dimension line)."""
    p0, p1, off = (np.asarray(v, float) for v in (p0, p1, off))
    q0, q1 = p0 + off, p1 + off
    parts = [arrow(q0, q1, r=r, both=True)]
    if ext and np.linalg.norm(off) > 0:
        o = _unit(off)
        for p, q in ((p0, q0), (p1, q1)):
            parts.append(cyl(p + o * gap, q + o * r * 4, r * 0.55, res=10))
    return pv().merge(parts), (q0 + q1) / 2


def calipers(a, b, side, up_, jaw=None, beam_len=None, outside=True, scale=1.0):
    """Digital calipers measuring from point a (the fixed jaw's face) to point b (the sliding jaw's face).
    side: the direction the blade's flat faces look (its normal); up_: from the measured points toward the beam.
    outside=True: the big jaws close on a and b from outside. outside=False: the small top jaws spread inside a bore
    (their outer edges on a and b), with the beam above.
    Returns {"beam", "jaws", "display"}: meshes."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ex = _unit(b - a)                                   # along the beam, from the fixed jaw to the sliding one
    up_ = np.asarray(up_, float)
    ey = _unit(up_ - np.dot(up_, ex) * ex)              # from the points toward the beam
    sd = np.asarray(side, float)
    ez = _unit(sd - np.dot(sd, ex) * ex - np.dot(sd, ey) * ey)   # the blade's face with the display
    s = scale
    t = 3.4 * s                                         # blade thickness
    L = float(np.linalg.norm(b - a))
    jaw = jaw or (40.0 * s if outside else 16.0 * s)
    beam_h = 16.0 * s
    beam_len = beam_len or max(150.0 * s, L + 110.0 * s)

    def blk(c, hx, hy, hz):
        c = np.asarray(c, float)
        pts = []
        for sx_, sy_, sz_ in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                              (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
            pts.append(c + sx_ * hx * ex + sy_ * hy * ey + sz_ * hz * ez)
        faces = np.array([4, 0, 3, 2, 1, 4, 4, 5, 6, 7, 4, 0, 1, 5, 4, 4, 1, 2, 6, 5, 4, 2, 3, 7, 6, 4, 3, 0, 4, 7])
        return pv().PolyData(np.array(pts), faces).triangulate().compute_normals(auto_orient_normals=True)

    jw = 7.0 * s
    if outside:
        y_beam = jaw + beam_h / 2
        beam_c = a + ex * (beam_len / 2 - 25.0 * s) + ey * y_beam
        jaws = [blk(a - ex * jw / 2 + ey * (jaw / 2 - 2.0 * s), jw / 2, jaw / 2 + 2.0 * s, t / 2),
                blk(b + ex * jw / 2 + ey * (jaw / 2 - 2.0 * s), jw / 2, jaw / 2 + 2.0 * s, t / 2)]
        slider_c = b + ex * (28.0 * s) + ey * y_beam
    else:
        y_beam = -(jaw + beam_h / 2)                      # the beam below the points, the small jaws up into the bore
        beam_c = a + ex * (beam_len / 2 - 25.0 * s) + ey * y_beam
        jaws = [blk(a + ex * jw / 2 - ey * (jaw / 2 - 1.0 * s), jw / 2, jaw / 2 + 1.0 * s, t / 2),
                blk(b - ex * jw / 2 - ey * (jaw / 2 - 1.0 * s), jw / 2, jaw / 2 + 1.0 * s, t / 2)]
        slider_c = b + ex * (28.0 * s) + ey * y_beam
    beam = blk(beam_c, beam_len / 2, beam_h / 2, t / 2 * 0.9)
    slider = blk(slider_c, 34.0 * s, beam_h / 2 + 7.0 * s, t / 2 + 2.6 * s)
    display = blk(slider_c + ez * (t / 2 + 2.7 * s) + ey * 1.5 * s, 22.0 * s, 8.0 * s, 0.3 * s)
    return dict(beam=pv().merge([beam, slider]), jaws=pv().merge(jaws), display=display)


def tape(p0, p1, normal, width=19.0, case=True, ticks=10.0):
    """A tape measure laid from p0 (its hook) to p1 (where it is read), lying flat on a surface with the given
    normal. Returns {"blade", "ticks", "case"}."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    ex = _unit(p1 - p0)
    nz = _unit(normal)
    ey = _unit(np.cross(nz, ex))
    L = float(np.linalg.norm(p1 - p0))
    lift = nz * 0.6
    c0 = p0 + lift
    quad = [c0 - ey * width / 2, c0 + ey * width / 2, c0 + ex * (L + 40) + ey * width / 2,
            c0 + ex * (L + 40) - ey * width / 2]
    blade = pv().PolyData(np.array(quad), np.array([4, 0, 1, 2, 3])).triangulate()
    blade = blade.extrude(nz * 0.4, capping=True).compute_normals(auto_orient_normals=True)
    tk = []
    k = 0
    while k * ticks <= L + 35:
        ln = width * (0.55 if k % 10 == 0 else 0.35 if k % 5 == 0 else 0.22)
        q = c0 + ex * k * ticks + nz * 0.5
        tk.append(pv().Line(q + ey * width / 2, q + ey * (width / 2 - ln)))
        k += 1
    hook = cyl(p0 - ex * 1.0 + lift, p0 - ex * 1.0 + lift + nz * 6.0, width / 2.2, res=4)
    out = dict(blade=pv().merge([blade, hook]), ticks=pv().merge(tk))
    if case:
        cc = p1 + ex * (40 + 36) + nz * 30
        out["case"] = pv().Box((-36, 36, -32, 32, -18, 18)).transform(_frame(cc, ex, nz), inplace=False)
    return out


def _frame(c, ex, ez):
    ex, ez = _unit(ex), _unit(ez)
    ey = np.cross(ez, ex)
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = ex, ey, ez, c
    return T


def probe(tip, direction, length=110.0, color_body=(0.80, 0.10, 0.10)):
    """A multimeter probe touching tip, its handle back along -direction. Returns (needle, body)."""
    tip = np.asarray(tip, float)
    u = _unit(direction)
    needle = cyl(tip - u * 18.0, tip, 1.0, res=10)
    body = pv().merge([cyl(tip - u * 18.0, tip - u * (18.0 + length), 5.5, res=20),
                       cyl(tip - u * 24.0, tip - u * 30.0, 8.0, res=20)])
    return needle, body


def bar_floor(p0, p1, w=10.0, z=1.5, t=1.0):
    """A flat bar on the floor from p0 to p1 (x, y)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = float(np.linalg.norm(d))
    b = pv().Box((-L / 2, L / 2, -w / 2, w / 2, z, z + t)).rotate_z(math.degrees(math.atan2(d[1], d[0])),
                                                                 inplace=False)
    return b.translate((*((p0 + p1) / 2), 0.0), inplace=False)


def ring_floor(x0, x1, y0, y1, z=1.5, w=10.0):
    """A dashed rectangle on the floor (four bars) for an area to look at."""
    segs = []
    for (a, b) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        u = (b - a) / L
        n = max(2, int(L / 90))
        for k in range(n):
            s0, s1 = k * L / n, k * L / n + L / n * 0.6
            p, q = a + u * s0, a + u * s1
            segs.append(box(min(p[0], q[0]) - w / 2, max(p[0], q[0]) + w / 2, min(p[1], q[1]) - w / 2,
                            max(p[1], q[1]) + w / 2, z, z + 1.0))
    return pv().merge(segs)


# ------------------------------------------------------------------------------------------------ render
GHOST_STYLE = dict(color=GHOST, opacity=0.13)
_EDGES = {}


def edges_of(mesh, angle=38.0):
    """The mesh's outline: sharp edges (over angle deg) and open boundaries, on the cleaned mesh. Cached."""
    k = (id(mesh), angle)
    if k not in _EDGES:
        c = mesh.clean(tolerance=1e-7) if mesh.n_points else mesh
        try:
            c = c.extract_surface(algorithm="dataset_surface") if not isinstance(c, pv().PolyData) else c
            fe = c.extract_feature_edges(angle, boundary_edges=True, non_manifold_edges=False, manifold_edges=False)
        except Exception:  # noqa: BLE001
            fe = pv().PolyData()
        _EDGES[k] = (fe, mesh)                     # keep the mesh alive so its id stays unique
    return _EDGES[k][0]


class View:
    """One rendered view: the image and a projector from the floor frame to its pixels."""

    def __init__(self, img, proj, size):
        self.img, self._proj, self.size = img, proj, size

    def px(self, p):
        return self._proj(p)


def render(parts, cam, highlight=(), solid=(), hide=(), ghost=None, extras=(), size=(1400, 1000),
           edges=True, bg="white", parallel=None, view_angle=30.0, light=1.0, gray=False):
    """Render the parts from camera cam = (position, focal point, view up).
    highlight: keys drawn in their own color, solid, with dark edges (the part being measured).
    solid: keys drawn in their own color and opacity (context that should read clearly, e.g. the floor).
    hide: keys left out. Every other part is ghosted: see-through gray with faint outlines.
    ghost: {key: opacity} to override the ghosting per key.
    extras: [(mesh, color, opacity)] or [(mesh, color, opacity, dict(style))]: calipers, tape, arrows.
    gray: draw the highlighted parts darker and the ghosts lighter, for printing in black and white."""
    import pyvista
    pyvista.global_theme.allow_empty_mesh = True
    pl = pyvista.Plotter(off_screen=True, window_size=size)
    pl.set_background(bg)
    pl.enable_anti_aliasing("ssaa")          # MSAA (pyvista's default here) breaks depth peeling under Mesa/Xvfb
    pl.enable_depth_peeling(number_of_peels=10, occlusion_ratio=0.0)
    ghost = dict(ghost or {})
    for p in parts:
        if p.key in hide:
            continue
        if p.key in highlight:
            pl.add_mesh(p.mesh, color=p.color if p.meta.get("hi_color") is None else p.meta["hi_color"],
                        opacity=1.0, smooth_shading=True, specular=0.25, ambient=0.18)
            if edges:
                fe = edges_of(p.mesh)
                if fe.n_points:
                    pl.add_mesh(fe, color=(0.12, 0.12, 0.12), line_width=1.6, opacity=0.9)
        elif p.key in solid:
            if p.meta.get("flat"):
                pl.add_mesh(p.mesh, color=p.color, opacity=p.opacity, ambient=0.75, diffuse=0.3, specular=0.0)
            else:
                pl.add_mesh(p.mesh, color=p.color, opacity=p.opacity, smooth_shading=True, ambient=0.25,
                            specular=0.1)
        else:
            op = ghost.get(p.key, GHOST_STYLE["opacity"])
            if op <= 0:
                continue
            pl.add_mesh(p.mesh, color=GHOST if not gray else (0.80, 0.80, 0.80), opacity=op, smooth_shading=True,
                        ambient=0.35)
            if edges:
                fe = edges_of(p.mesh, 40.0)
                if fe.n_points:
                    pl.add_mesh(fe, color=(0.35, 0.38, 0.44), line_width=1.0, opacity=min(0.6, op * 3.5))
    for e in extras:
        mesh, color, op = e[:3]
        st = e[3] if len(e) > 3 else {}
        if mesh is None or mesh.n_points == 0:
            continue
        if isinstance(mesh, pyvista.PolyData) and mesh.n_cells and mesh.n_lines == mesh.n_cells:
            pl.add_mesh(mesh, color=color, opacity=op, line_width=st.get("lw", 2.0))
        else:
            pl.add_mesh(mesh, color=color, opacity=op, smooth_shading=True, ambient=st.get("ambient", 0.25),
                        specular=st.get("specular", 0.2))
            if st.get("edges"):
                fe = edges_of(mesh)
                if fe.n_points:
                    pl.add_mesh(fe, color=(0.1, 0.1, 0.1), line_width=1.3, opacity=0.9)
    pl.enable_lightkit()
    if light != 1.0:
        for lt in pl.renderer.lights:
            lt.SetIntensity(lt.GetIntensity() * light)
    pos, foc, vup = cam
    pl.camera_position = [tuple(pos), tuple(foc), tuple(vup)]
    if parallel:
        pl.enable_parallel_projection()
        pl.camera.parallel_scale = parallel
    else:
        pl.camera.view_angle = view_angle
    pl.renderer.ResetCameraClippingRange()
    img = pl.screenshot(None, return_img=True)
    H, W = img.shape[:2]
    ren = pl.renderer
    sx, sy = W / size[0], H / size[1]

    def proj(p):
        ren.SetWorldPoint(float(p[0]), float(p[1]), float(p[2]), 1.0)
        ren.WorldToDisplay()
        x, y, _ = ren.GetDisplayPoint()
        return (x * sx, H - y * sy)

    # project lazily needs the renderer alive: precompute through a closure that keeps pl
    v = View(img, proj, (W, H))
    v._pl = pl
    return v


def close(view):
    try:
        view._pl.close()
    except Exception:  # noqa: BLE001
        pass


# ----------------------------------------------------------------------------------------- figure helpers
def mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    return plt


def show(ax, view, crop=None):
    """Put a rendered view in a matplotlib axes, in pixel coordinates (y down). crop = (x0, y0, x1, y1) px."""
    img = view.img
    if crop:
        x0, y0, x1, y1 = crop
        img = img[y0:y1, x0:x1]
        view.crop = (x0, y0)
    else:
        view.crop = (0, 0)
    ax.imshow(img, interpolation="lanczos")
    ax.set_axis_off()
    ax.set_autoscale_on(False)          # a leader's end outside the picture mustn't shrink it
    return ax


def px(view, p):
    """Pixel coordinates of a 3-D point in the (cropped) image shown by show()."""
    x, y = view.px(p)
    cx, cy = getattr(view, "crop", (0, 0))
    return (x - cx, y - cy)


def callout(ax, view, p3, text, xytext, color="#111", fs=11, weight="normal", ha="left", va="center",
            box=True, lw=1.1, tcolor=None, arrow=True):
    """A label at xytext (pixels in the shown image) with a leader to the 3-D point p3."""
    xy = px(view, p3)
    kw = dict(fontsize=fs, color=tcolor or color, fontweight=weight, ha=ha, va=va, zorder=20)
    if box:
        kw["bbox"] = dict(boxstyle="round,pad=0.22", fc="white", ec="none", alpha=0.85)
    ap = dict(arrowstyle="-", color=color, lw=lw, shrinkA=2, shrinkB=1) if arrow else None
    ax.annotate(text, xy=xy, xytext=xytext, textcoords="data", arrowprops=ap, **kw)
    if arrow:
        ax.plot(*xy, marker="o", ms=3.0, color=color, zorder=21)
    return xy


def note(ax, view, p3, text, dxy=(0, 0), color="#111", fs=10.5, weight="normal", ha="center", va="center",
         leader=None):
    """A short label beside the projected 3-D point p3, offset dxy pixels; a leader if leader (or the offset is
    large)."""
    x, y = px(view, p3)
    tx, ty = x + dxy[0], y + dxy[1]
    kw = dict(fontsize=fs, color=color, fontweight=weight, ha=ha, va=va, zorder=20,
              bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88))
    if leader or (leader is None and math.hypot(*dxy) > 60):
        ax.annotate(text, xy=(x, y), xytext=(tx, ty), arrowprops=dict(arrowstyle="-", color=color, lw=1.0,
                                                                      shrinkA=0, shrinkB=1), **kw)
    else:
        ax.text(tx, ty, text, **kw)
    return (tx, ty)


def badge(ax, xy, text, color="#c0392b", fs=12, **kw):
    kw.setdefault("ha", "center")
    kw.setdefault("va", "center")
    ax.text(*xy, text, color="white", fontsize=fs, fontweight="bold", zorder=25,
            bbox=dict(boxstyle="round,pad=0.25", fc=color, ec="none"), **kw)


def hexc(rgb):
    return "#%02x%02x%02x" % tuple(int(round(255 * c)) for c in rgb)


# ---------------------------------------------------------------------------------------------- the test
def main():
    parts = machine(cup=True)
    cam = ((-2600, -3200, 2300), (-300, 100, 600), (0, 0, 1))
    v = render(parts, cam, highlight=("couplings", "hoses"), solid=("floor", "mat", "markA", "walkway",
                                                                    "walkway_line", "rails"), size=(1600, 1100))
    plt = mpl()
    fig, ax = plt.subplots(figsize=(16, 11))
    show(ax, v)
    callout(ax, v, (COUPLING["x"], 0, 250), "couplings", (1200, 700), color="#c0392b")
    fig.savefig("/tmp/scene3d_test.png", dpi=80)
    print("ok", v.size)


if __name__ == "__main__":
    main()


# ------------------------------------------------------------------------------------------ guide layout
INK, MUTED = "#151515", "#555555"
RED_H, BLUE_H, GREEN_H, PURPLE_H, ORANGE_H = "#b03024", "#1f5fa8", "#1e7a45", "#6c3483", "#c4610f"


def guide_figure(title, sub, size=(16.0, 10.4)):
    """A guide page: title and one-line subtitle; returns fig."""
    import textwrap
    plt = mpl()
    fig = plt.figure(figsize=size)
    fig.text(0.015, 0.978, title, fontsize=21, fontweight="bold", va="top", color=INK)
    fig.text(0.015, 0.932, "\n".join(textwrap.wrap(sub, 165)), fontsize=12.2, va="top", color="#333",
             linespacing=1.3)
    return fig


def panel_title(fig, rect, num, text, color=RED_H):
    """A numbered panel heading above rect = [x, y, w, h] (figure fraction)."""
    x, y, w, h = rect
    fig.text(x + 0.004, y + h + 0.012, f" {num} ", fontsize=13.5, fontweight="bold", color="white", va="bottom",
             bbox=dict(boxstyle="round,pad=0.25", fc=color, ec="none"))
    fig.text(x + 0.034, y + h + 0.012, text, fontsize=14, fontweight="bold", color=INK, va="bottom")


def write_box(fig, rect, items, title="Write down", width=34):
    """The 'write down' column: items are (text, style) with style keys color, bold, size, gap."""
    import textwrap
    from matplotlib.patches import FancyBboxPatch
    x, y, w, h = rect
    ax = fig.add_axes(rect)
    ax.set_axis_off()
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.0,rounding_size=0.02", transform=ax.transAxes,
                                fc="#f8f5ee", ec="#cdbf98", lw=1.0))
    yy = 0.975
    ax.text(0.05, yy, title, fontsize=14.5, fontweight="bold", va="top", transform=ax.transAxes, color=INK)
    yy -= 0.06
    for text, st in items:
        if text == "":
            yy -= 0.022
            continue
        fs = st.get("size", 11.6)
        lines = textwrap.wrap(text, st.get("width", int(width * (0.86 if st.get("bold") else 1.0))))
        ax.text(0.05, yy, "\n".join(lines), fontsize=fs, va="top", transform=ax.transAxes,
                color=st.get("color", INK), fontweight="bold" if st.get("bold") else "normal", linespacing=1.28)
        yy -= (len(lines) * 0.0265 * fs / 11.6 + 0.012)
    return ax


def footer(fig, text, width=210):
    import textwrap
    fig.text(0.015, 0.008, "\n".join(textwrap.wrap(text, width)), fontsize=9.2, color=MUTED, va="bottom",
             linespacing=1.25)


def ring_mark(ax, view, p3, r_px=38, color=ORANGE_H, lw=2.6):
    """A circle round a 3-D point, to find a small part in a whole-machine view."""
    from matplotlib.patches import Circle
    x, y = px(view, p3)
    ax.add_patch(Circle((x, y), r_px, fc="none", ec=color, lw=lw, zorder=18))
    return (x, y)


def save_guide(fig, name, dpi=110):
    out = HERE / "out" / "img" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=dpi, facecolor="white")
    mpl().close(fig)
    print(out.relative_to(ROOT.parent))
    return out


CAL_STEEL = (0.83, 0.85, 0.88)
CAL_DARK = (0.13, 0.15, 0.18)
TAPE_Y = (0.96, 0.80, 0.18)
DIM_RED = (0.80, 0.12, 0.10)
BLUE_DIM = (0.12, 0.37, 0.66)


def cal_extras(c, opacity=1.0):
    """calipers() meshes as render() extras: steel blade and jaws, a dark display."""
    return [(c["beam"], CAL_STEEL, opacity, dict(edges=True, specular=0.5)),
            (c["jaws"], CAL_STEEL, opacity, dict(edges=True, specular=0.5)),
            (c["display"], CAL_DARK, opacity)]


def tape_extras(t):
    out = [(t["blade"], TAPE_Y, 1.0, dict(edges=True)), (t["ticks"], (0.1, 0.1, 0.1), 1.0, dict(lw=1.2))]
    if "case" in t:
        out.append((t["case"], (0.85, 0.20, 0.12), 1.0, dict(edges=True)))
    return out


def polar(r, deg, z):
    a = math.radians(deg)
    return np.array([r * math.cos(a), r * math.sin(a), z])
