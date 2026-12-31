"""A 3-D model of the atomizer for the measuring guides, the next-visit sheet and the measured floor plan.

    xvfb-run -a python robot/scene3d.py        # a test render of the whole machine: /tmp/scene3d_test.png

Used by visit2_guides.py, kf_clamp_guide.py and kf_spares_guide.py (the seven picture guides), readings.py
(out/img/measured_plan.png) and measuring_sheet_visit2.py (its two sketches). Each part carries a key, so a guide can
draw the part being measured in solid color and everything else see-through.

Frame: mm, from Mark A (the floor under the cone's axis), x to the operator's right, y back into the machine, z up
from the concrete. The CAD's frame (z = 0 at the KF joint's mid-plane) is shifted up by FACE - 2.

Since 2026-12-31 the machine is byu-vcl's refined rePowder model (repowder_ref.py, pinned to one commit there), which
was refined with Audrey's Dec 29 readings and marks every dimension measured, video, vendor or assumed. What comes from
where:
- the refined model (repowder_ref.GROUPS): the chamber, the furnace, its lid, knob and latch, the side door and its two
  swing bolts, the ultrasonic stack's housing and its cable, the blue cabinet, the red switch, the touchscreen on its
  arm, the base rails and feet, the measured cone (split here into the cone, its KF flange and its side port), the cone's
  two toggle latches, the couplings (their elbow's height fitted to photo A), and the second hose. Parts inside the
  furnace, the stack and the chamber are left out, and so are the utilities, which the model only assumes;
- this PR, kept on top of it: the hose loop from the coupling (far leg 166-184 mm from the axis, its center at 175;
  the closer hose in the plane through the axis, Dec 30), the stay-out zone (stay_out_zone(): right of the couplings'
  nearest edge, from the couplings down to the floor), and the room as Audrey measured it (the floor, the walls, the
  walkway, the mat, Mark A and the 670 mm tape: the same numbers as the model's room);
- the folder's CAD (../cad/parts.py), for the close-ups of the KF joint: the cone's flange cut open, the centering ring,
  its O-ring and the KF clamp, and the stock cup (Gage's Dec 4 layout, ../dims/README.md). The refined model's cone was
  built from the same numbers: its surface is within 1.7 mm of the CAD's for 90 % of it, 4.7 mm at most (the flange's
  collar).
Estimated parts are marked est (from the training videos or assumed) and labeled so in every image.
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
import repowder_ref as RW  # noqa: E402

M = RD.M
CACHE = Path("/tmp/scene3d_cache")
FACE = M["face_to_floor"]                          # 246: the cone's KF sealing face above the concrete
assert abs(FACE - RW.face()) < 0.01, "readings.py and the refined model disagree on the KF face's height"
G = P.CONE_KF.ring_thk / 2                         # 2: the face sits this far above the joint's mid-plane
DZ = FACE - G                                      # CAD frame (z 0 at the joint's mid-plane) -> floor frame


def _b(name):
    return RW.box(name)


# The refined model's places that the guides point at (Mark A, mm). Measured: the chamber's front and underside, the
# cabinet's front and underside, the rails, the couplings. The rest is from the training videos (status "video").
UNDER = RW.dim("chamber.underside_z")              # 425 (measured)
CH = dict(x0=RW.dim("chamber.left_x"), x1=RW.dim("chamber.round_c_x") + RW.dim("chamber.depth") / 2,
          y0=RW.dim("chamber.front_y"), y1=RW.dim("chamber.front_y") + RW.dim("chamber.depth"),
          top=RW.dim("chamber.top_z"), round_c=RW.dim("chamber.round_c_x"))       # x -403 to 62: round end at 62
FUR = dict(c=(RW.dim("furnace.axis_x"), 0.0), r=RW.dim("furnace.body_r"), top=RW.dim("furnace.body_top"))
LID = dict(top=_b("hood")[5], hinge=tuple(RW.joint("lid")["point"]))
KNOB_READ = (M["knob"]["x"], M["chamber_front_y"] + M["knob"]["y_back_of_front"],
             FACE + M["chamber_bot_above_face"] + M["knob"]["above_underside"])   # (-180, -50, 1405): Audrey, F7
KNOB = RW.point("lid_knob_ball")                    # the drawn knob's ball (-153, -10, 1446): the model kept the videos'
_lv, _kp = _b("latch_lever"), _b("latch_keeper")
LATCH = dict(x=(_lv[0] + _lv[1]) / 2, y=(_lv[2] + _lv[3]) / 2, pin=tuple(RW.joint("latch")["point"]),
             top=_lv[5], bottom=_lv[4], keeper=_kp[5], open_deg=RW.joint("latch")["deg"])
_db = _b("door")
_kn = [_b(f"clamp{i}") for i in (0, 1)]
DOOR = dict(x=RW.dim("chamber.left_x"), x_out=_db[0], y0=_db[2], y1=_db[3], z0=_db[4], z1=_db[5],
            hinge=tuple(RW.joint("door")["point"][:2]), open_deg=RW.joint("door")["deg"],
            knobs=tuple((k[4] + k[5]) / 2 for k in _kn),
            knob_pts=tuple((k[0] + 7.0, (k[2] + k[3]) / 2, (k[4] + k[5]) / 2) for k in _kn))   # the star knobs' faces
_so, _sd, _sr = RW.stack_axis()
TOWER = dict(out_end=(_so[0], _so[2]), door_end=(_sd[0], _sd[2]), r=_sr, y=_so[1], low=_b("stack_cover")[4])
_cb = _b("cabinet")
CAB = dict(x0=_cb[0], x1=_cb[1], y0=_cb[2], y1=_cb[3], z0=_cb[4], z1=_cb[5])
_hb = RW.union_box(("hmi", "hmi_screen"))
HMI = dict(c=((_hb[0] + _hb[1]) / 2, (_hb[2] + _hb[3]) / 2, (_hb[4] + _hb[5]) / 2), box=_hb)
SWITCH = _b("main_switch")
RAIL_W = RW.dim("rails.w")
RAILS = dict(left=(RW.dim("rails.inside_x")[0] - RAIL_W, RW.dim("rails.inside_x")[0]),
             right=(RW.dim("rails.inside_x")[1], RW.dim("rails.inside_x")[1] + RAIL_W),
             z=tuple(RW.dim("rails.z")), y0=RW.dim("rails.front_y"))   # the 460 and 205 as inside faces (open)
_cp = _b("cone_couplings")
COUPLING = dict(x=M["coupling_r"] + 33.64 / 2, d=33.64, z_top=_cp[5], z_bot=FACE - 63.0, fit_d=20.0, fit_len=20.0,
                hose_d=18.0)
HOSE_FAR = 166.0 + 18.0 / 2                         # the loop's far leg: its center (A1 166 to its near side, Dec 30)
MAT = dict(x0=-110.0, x1=1400.0, y0=-1300.0, y1=-70.0, t=M["mat_t"])            # edges estimated (Q2)
WALK_Y = M["walkway_y"]
# Audrey's stay-out zone (Dec 30): right of the couplings' nearest edge, from the couplings down to the floor. Drawn
# from the chamber's front to the cabinet's, out to the right rail's inside face, up to the couplings' top.
STAY_OUT = dict(x0=M["stay_out_x"], x1=RAILS["right"][0], y0=M["chamber_front_y"], y1=M["cabinet_front_y"],
                z1=COUPLING["z_top"])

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
def _pv_from_trimesh(meshes_):
    """trimesh pieces (Mark A mm) as one cleaned pyvista mesh with split normals."""
    import trimesh
    g = trimesh.util.concatenate(meshes_)
    faces = np.hstack([np.full((len(g.faces), 1), 3), np.asarray(g.faces, int)]).ravel()
    m = pv().PolyData(np.asarray(g.vertices, float), faces).clean(tolerance=1e-6)
    return m.compute_normals(split_vertices=True, feature_angle=35.0, auto_orient_normals=False)


def split_chute():
    """The refined model's measured cone ("chute", one part there) as the guides' three keys: cone_flange (the KF
    flange and its spigot), side_port, and cone (the funnel, its jacket and the frame plate). The GLB keeps each face
    of the solid as its own piece, so the split follows the solid's edges."""
    g = RW._scene().geometry["chute"]
    groups = {"cone_flange": [], "side_port": [], "cone": []}
    for c in g.split(only_watertight=False):
        (x0, y0, z0), (x1, y1, z1) = c.bounds
        if x0 > 20.0 and max(abs(y0), abs(y1)) < 9.0 and z0 > 255.0 and z1 < 276.0:
            groups["side_port"].append(c)
        elif max(abs(x0), abs(x1), abs(y0), abs(y1)) < 39.0 and z1 < 285.0:
            groups["cone_flange"].append(c)
        else:
            groups["cone"].append(c)
    return {k: _pv_from_trimesh(v) for k, v in groups.items() if v}


def refined_second_hose():
    """The refined model's second hose, from the barbed fitting behind the couplings' elbow (its route assumed there,
    as here). Its first hose, the loop, is replaced by this PR's (far leg 166-184)."""
    g = RW._scene().geometry["cone_hoses"]
    keep = []
    for c in g.split(only_watertight=False):
        (x0, y0, _), (x1, _, _) = c.bounds
        if y0 >= 15.0 and x1 <= 170.0:
            keep.append(c)
    return _pv_from_trimesh(keep)


def machine(cup=True, utilities=False):
    """Every part of the model, floor frame. cup: the stock cup hangs on the cone (with the KF joint's ring and
    clamp); on Dec 29 it was off, and it still is. utilities: add the refined model's assumed utilities."""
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

    # the refined model (repowder_ref.py): every group but the cone, which is split below, and its hoses
    for key, items in RW.meshes(utilities=utilities).items():
        if key in ("chute", "hoses_refined"):
            continue
        for n, m, c, st in items:
            add(key, f"{n} ({st}, byu-vcl {RW.SHA[:7]})", m, c, est=st != "measured")
    for key, m in split_chute().items():
        add(key, f"cone: {key} (measured, byu-vcl {RW.SHA[:7]})", m, STEEL)

    # the hoses: this PR's loop from the coupling (in the plane through the axis, far leg 166-184, Dec 30), and the
    # refined model's second hose from the barbed fitting behind the elbow; both routes estimated
    cp = COUPLING
    cx = cp["x"]
    hz = cp["z_bot"] - cp["fit_len"]
    add("hoses", "hose from the coupling (in the plane through the axis, Dec 30; its path estimated)",
        tube_path([(cx, 0, hz), (cx, 0, hz - 60), (cx + 8, 0, 60), (cx + 35, 0, 24), (HOSE_FAR - 20, 0, 40),
                   (HOSE_FAR, 0, 110), (HOSE_FAR + 4, 6, 230), (HOSE_FAR + 15, 60, 330), (HOSE_FAR + 25, 140, 360)],
                  cp["hose_d"] / 2), BLACK, est=True)
    add("hoses", f"second hose, from the barbed fitting behind the elbow (byu-vcl {RW.SHA[:7]}; path assumed)",
        refined_second_hose(), BLACK, est=True)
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
