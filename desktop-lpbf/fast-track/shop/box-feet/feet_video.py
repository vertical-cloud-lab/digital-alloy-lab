#!/usr/bin/env python3
"""The feet job as a short video, with the real geometry moving on the paths feet_sim.py checked.

- The box: the maker's STEP file (feet_geom.box_step()). The back feet's tabs are milled off 0.1 mm outside the end
  walls, four Ø6.6 holes are drilled from outside, and the box goes onto FT-1's frame as drawn.
- The frame: FT-1's parts from cad/ft_model.py (feet_geom.ft1_parts(), the BREP cache build_ft1.py writes).
- The tools: the sizes in feet_geom.TOOLS, the same poses as feet_sim.tool_pose(). The key's tilt (12 degrees toward
  the box's center) is inside the cone feet_sim.py found open (9 to 25 degrees, out/feet_sim.json "D_reach").

    xvfb-run -a -s "-screen 0 1920x1080x24" python3 -P -E feet_video.py            # out/feet-video.mp4, out/stills/
    xvfb-run -a -s "-screen 0 1920x1080x24" python3 -P -E feet_video.py --preview  # a few frames per scene

The video is uploaded (unlisted) and not committed; the stills are.
"""
import argparse
import json
import math
import os
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np          # noqa: E402

import feet_geom as G       # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--preview", action="store_true", help="every 12th frame as PNG at 640 x 360, no video")
ap.add_argument("--only", default="", help="comma-separated scene names to render (default: all)")
ap.add_argument("--final-text", default="", help="the closing card's text (default: in the script)")
args = ap.parse_args()

import pyvista as pv        # noqa: E402
import trimesh              # noqa: E402
import vtk                  # noqa: E402

T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


W, H = (640, 360) if args.preview else (1280, 720)
FS = W / 1280                                   # font scale
FPS = 30
TMP = pathlib.Path(os.environ.get("FEET_VIDEO_TMP", "/tmp/feet-video"))
TMP.mkdir(parents=True, exist_ok=True)
STILLS = G.OUT / "stills"
STILLS.mkdir(parents=True, exist_ok=True)
SIM = json.load(open(G.OUT / "feet_sim.json"))

# ------------------------------------------------------------------------------------------------- OCC helpers
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut      # noqa: E402
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder  # noqa: E402
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt  # noqa: E402


def obox(x0, y0, z0, x1, y1, z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(min(x0, x1), min(y0, y1), min(z0, z1)),
                               gp_Pnt(max(x0, x1), max(y0, y1), max(z0, z1))).Shape()


def ocyl(x, y, z0, r, h):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y, z0), gp_Dir(0, 0, 1)), r, h).Shape()


def ocut(a, b):
    c = BRepAlgoAPI_Cut(a, b)
    c.Build()
    return c.Shape()


def ocommon(a, b):
    c = BRepAlgoAPI_Common(a, b)
    c.Build()
    return c.Shape()


def pvm(obj, tol=0.1):
    """OCC shape, (v, f) or trimesh -> PolyData with split normals (or None if empty)."""
    if isinstance(obj, trimesh.Trimesh):
        v, f = np.asarray(obj.vertices, float), np.asarray(obj.faces, int)
    elif isinstance(obj, tuple):
        v, f = obj
    else:
        v, f = G.to_mesh(obj, tol=tol)
    if len(f) == 0:
        return None
    m = pv.PolyData(np.asarray(v, float), np.hstack([np.full((len(f), 1), 3), f]).ravel())
    return m.compute_normals(split_vertices=True, feature_angle=35.0, consistent_normals=False,
                             auto_orient_normals=False)


# ------------------------------------------------------------------------------------------------- the box's states
log("box: STEP, trimmed feet, cut states, holes")
S = G.read_step_solids(G.box_step())
STUB = 0.1                                       # the VF-4 route (feet_sim E: end mill 0.1 mm off the wall line)
EM = G.TOOLS["endmill"]
R_EM = EM["d"] / 2
HOLES = G.hold_points(front_tab=True)
LID_PARTS = (G.SOLIDS["lid"], G.SOLIDS["gasket"], G.SOLIDS["lid_stud"])   # what feet_sim swings open


def end_sign(i):
    return 1 if G.bbox(S[i])[4] > 0 else -1


NCUT = 28
cut_states, offcut, trimmed = {}, {}, {}
for i in G.BACK_FEET:
    sy = end_sign(i)
    yw = sy * (G.HALF_L + STUB)
    y2 = sy * (G.HALF_L + STUB + 2 * R_EM)
    trimmed[i] = G.half_space_cut(S[i], yw)
    offcut[i] = ocommon(S[i], obox(-500, y2, -50, 500, sy * 400, 50))
    xs = np.linspace(-G.FOOT["x1"] - R_EM - 2, -G.FOOT["x0"] + R_EM + 2, NCUT)
    st = [ocut(S[i], obox(-500, yw, -50, xk, y2, 50)) for xk in xs]
    cut_states[i] = (xs, [pvm(s) for s in st])

foot_of = {}                                    # hold point -> the foot it goes through
for h in HOLES:
    for i in G.SOLIDS["feet"]:
        b = G.bbox(S[i])
        if b[0] <= h["X"] <= b[3] and b[1] <= h["Y"] <= b[4]:
            foot_of[h["name"]] = i
DRILL_ORDER = ["back +Y end", "back -Y end", "front -Y end", "front +Y end"]
hp_by = {h["name"]: h for h in HOLES}
cur = {i: (trimmed[i] if i in trimmed else S[i]) for i in range(len(S))}
hole_stages = []                                 # after each hole: {solid: mesh}
for nm in DRILL_ORDER:
    h = hp_by[nm]
    c = ocyl(h["X"], h["Y"], -20.0, 3.3, 40.0)
    ch = {}
    for i in ([foot_of[nm], G.SOLIDS["tub"]] if h["through"] == "pad+floor" else [foot_of[nm]]):
        cur[i] = ocut(cur[i], c)
        ch[i] = pvm(cur[i])
    hole_stages.append(ch)
final_box = {i: pvm(cur[i]) for i in range(len(S))}
asrec_box = {i: pvm(S[i]) for i in range(len(S))}
log("  box meshes ready")

# ------------------------------------------------------------------------------------------------- FT-1's frame
log("FT-1 frame parts")
parts = G.ft1_parts()
SHOW = (0, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 21, 22, 23, 26, 27, 28, 29, 30, 31, 32, 33, 41, 44, 45, 46, 47,
        48, 49, 50, 52, 55, 57, 59)
rows = {r["i"]: (r, s) for r, s in parts}
tr_model = G.trsf_box_to_model()
overlap = []                                     # as received: back feet inside the 30-4302 brackets and screws
for i in G.BACK_FEET:
    fm = G.transform(S[i], tr_model)
    for pid in (29, 30):
        c = ocommon(fm, rows[pid][1])
        m = pvm(c, tol=0.05)
        if m is not None:
            overlap.append(m)
gap_lines = []                                   # trimmed: the nearest bracket point to each back foot
for i in G.BACK_FEET:
    fm = G.transform(trimmed[i], tr_model)
    d, p1, p2 = G.distance(fm, rows[29][1])
    gap_lines.append((round(d, 1), np.array([p1.X(), p1.Y(), p1.Z()]), np.array([p2.X(), p2.Y(), p2.Z()])))
log("  bracket gaps after trimming:", [g[0] for g in gap_lines])

# ------------------------------------------------------------------------------------------------- transforms
XC, YC, UNDER, TF = G.XC, G.YC, G.UNDER, G.FOOT["t"]
ZB = 229.45 + 25.4                               # shop: the back's outer face, box upside down on 1 in. parallels


def T(x=0.0, y=0.0, z=0.0):
    M = np.eye(4)
    M[:3, 3] = (x, y, z)
    return M


def Rz(deg):
    a = math.radians(deg)
    M = np.eye(4)
    M[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    return M


def Ry(deg):
    a = math.radians(deg)
    M = np.eye(4)
    M[0, 0], M[0, 2], M[2, 0], M[2, 2] = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    return M


def Rx(deg):
    a = math.radians(deg)
    M = np.eye(4)
    M[1, 1], M[1, 2], M[2, 1], M[2, 2] = math.cos(a), -math.sin(a), math.sin(a), math.cos(a)
    return M


def M_model(dz=0.0):
    """box -> FT-1 model coordinates (feet_geom.to_model), lifted dz."""
    return np.array([[0, 1, 0, XC], [-1, 0, 0, YC], [0, 0, 1, UNDER + TF + dz], [0, 0, 0, 1.0]])


M_SHOP = np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, ZB], [0, 0, 0, 1.0]])     # box upside down


def M_lid(deg):
    """The lid swung open deg about the hinge pin (box coordinates), as feet_geom.rotate_lid_open()."""
    (px, py, pz), _ = G.HINGE_AXIS
    return T(px, 0, pz) @ Ry(-deg) @ T(-px, 0, -pz)


def apply(M, p):
    return (M @ np.r_[p, 1.0])[:3]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * t


# ------------------------------------------------------------------------------------------------- the scene
pv.global_theme.allow_empty_mesh = True
pl = pv.Plotter(off_screen=True, window_size=(W, H), lighting="three lights")
pl.set_background("#eef1f5", top="#ffffff")
try:
    pl.enable_anti_aliasing("fxaa")
except Exception:                                 # noqa: BLE001
    pass
CUT = vtk.vtkProperty()                           # what a clipping plane shows: the inside of a solid
CUT.SetColor(0.89, 0.35, 0.05)
CUT.SetAmbient(0.35)
CUT.SetDiffuse(0.7)

CUT_TOOL = vtk.vtkProperty()                      # the same for a tool cut by the plane
CUT_TOOL.SetColor(0.20, 0.33, 0.47)
CUT_TOOL.SetAmbient(0.35)

STEEL, FOOTC, ALU, BRK = "#b9bec6", "#a3a9b2", "#d5dae1", "#bfc5cd"


def add(mesh, color, M=None, opacity=1.0, spec=0.35, name=None, cut=True):
    if mesh is None:
        return None
    a = pl.add_mesh(mesh, color=color, smooth_shading=True, specular=spec, specular_power=25, opacity=opacity,
                    show_scalar_bar=False, name=name)
    if M is not None:
        a.user_matrix = M
    return a


def set_mesh(actor, mesh):
    actor.GetMapper().SetInputData(mesh)


# the box: one actor per solid (box coordinates; placed with user_matrix)
def solid_color(i):
    if i in G.SOLIDS["feet"]:
        return FOOTC
    if i == G.SOLIDS["gasket"]:
        return "#2e2e2e"
    if i in G.SOLIDS["studs"]:
        return "#8d939b"
    return STEEL


box = {i: add(asrec_box[i], solid_color(i)) for i in range(len(S))}
offcut_act = {i: add(pvm(offcut[i]), FOOTC) for i in G.BACK_FEET}
for a in offcut_act.values():
    a.visibility = False

# the frame (model coordinates)
frame = []
for pid in SHOW:
    r, s = rows[pid]
    color = "#c9a777" if pid == 0 else (BRK if pid == 29 else ("#d9c27a" if pid in (14, 23, 28, 31) else (
        "#5b6068" if pid in (13, 16, 22, 27, 30) else ("#c8ccd2" if pid >= 32 else ALU))))
    frame.append((pid, add(pvm(s, tol=0.35), color, spec=0.25)))
bracket_actor = [a for pid, a in frame if pid == 29][0]
HEAD_PIDS = {32, 33, 41, 44, 45, 46, 47, 48, 49, 50, 52, 55, 57, 59}     # the scan head, its lens and its plate
LID_OPEN = 75.0          # before the scan head is mounted the back braces stop the lid at 76 deg; with it, about 25-30


def show_head(on):
    for pid, a in frame:
        if pid in HEAD_PIDS:
            a.visibility = on
overlap_act = [add(m, "#e03131", cut=False) for m in overlap]

# the shop: the VF-4's table, parallels, toe clamps and stops; the bench for the hand route
shop = []
shop.append(add(pv.Box(bounds=(-260, 260, -700, 700, -70, 0)), "#4b5563", spec=0.2, cut=False))
for x in (-127.0, 0.0, 127.0):
    shop.append(add(pv.Box(bounds=(x - 9, x + 9, -700, 700, -0.5, 0.4)), "#1f2937", spec=0.0, cut=False))
for x in (-60.0, 60.0):
    shop.append(add(pv.Box(bounds=(x - 12.7, x + 12.7, -185, 185, 0, 25.4)), "#9ca3af", spec=0.5, cut=False))
for sx in (-1, 1):                                # toe clamps on the long walls, low, with soft pads
    for yy in (-110.0, 110.0):
        x0 = sx * 152.4
        shop.append(add(pv.Box(bounds=tuple(sorted((x0 + sx * 3, x0 + sx * 45))) + (yy - 20, yy + 20, 40, 70)),
                        "#374151", cut=False))
        shop.append(add(pv.Box(bounds=tuple(sorted((x0, x0 + sx * 3))) + (yy - 20, yy + 20, 42, 68)),
                        "#2563eb", cut=False))
shop.append(add(pv.Box(bounds=(-40, 40, 205, 245, 0, 70)), "#374151", cut=False))     # an end stop (box +y)
bench = [add(pv.Box(bounds=(-450, 450, -420, 420, -45, 0)), "#c9a777", spec=0.1, cut=False),
         add(pv.Box(bounds=(-170, 170, -190, 190, 0, 6)), "#3f4f5f", spec=0.0, cut=False)]
for a in shop + bench:
    a.visibility = False

# ------------------------------------------------------------------------------------------------- tools (box coords)
YW = G.HALF_L


def tri_box(ext, c):
    m = trimesh.creation.box(extents=ext)
    m.apply_translation(c)
    return m


def tri_cyl(r, h, c, axis=(0, 0, 1), sections=48):
    m = trimesh.creation.cylinder(radius=r, height=abs(h), sections=sections)
    ax = np.asarray(axis, float)
    ax /= np.linalg.norm(ax)
    z = np.array([0, 0, 1.0])
    if abs(np.dot(z, ax)) < 0.999:
        m.apply_transform(trimesh.transformations.rotation_matrix(math.acos(np.dot(z, ax)), np.cross(z, ax)))
    m.apply_translation(c)
    return m


def tool_actor(meshes_colors):
    return [add(pvm(m), c, cut=False) for m, c in meshes_colors]


# end mill at the origin of its own frame: axis along box Z, cutting end at Z = 0, body toward -Z (out of the back)
stick = max(EM["stick"], EM["loc"] + 6.0)      # drawn with a little shank showing; feet_sim's 28 mm is the worst case
em_parts = [(tri_cyl(R_EM, EM["loc"], [0, 0, -EM["loc"] / 2]), "#9aa3ad"),
            (tri_cyl(R_EM, stick - EM["loc"], [0, 0, -EM["loc"] - (stick - EM["loc"]) / 2]), "#c3c9d0"),
            (tri_cyl(EM["holder"][0] / 2, EM["holder"][1], [0, 0, -stick - EM["holder"][1] / 2]), "#2f3439"),
            (tri_cyl(32.0, 60.0, [0, 0, -stick - EM["holder"][1] - 30]), "#1f2328")]
endmill = tool_actor(em_parts)

DR = G.TOOLS["drill"]
prot = DR["L"] - DR["grip"]
drill = tool_actor([(tri_cyl(DR["d"] / 2, prot, [0, 0, -prot / 2], sections=24), "#c8a24a"),
                    (tri_cyl(DR["chuck"][0] / 2, DR["chuck"][1], [0, 0, -prot - DR["chuck"][1] / 2]), "#3d4247"),
                    (tri_cyl(30.0, 120.0, [0, 0, -prot - DR["chuck"][1] - 60]), "#2a2e33")])

HS = G.TOOLS["hacksaw"]
L_b, w_b, _ = HS["blade"]
th = HS["throat"]
hacksaw = tool_actor([(tri_box([L_b, HS["kerf"], w_b], [0, 0, -w_b / 2]), "#e8eaed"),
                      (tri_box([L_b + 40, HS["frame_bar"][1], HS["frame_bar"][0]], [0, 0, -th - HS["frame_bar"][0] / 2]),
                       "#1f5fbf"),
                      (tri_box([12, 12, th - w_b], [-L_b / 2 - 6, 0, -w_b - (th - w_b) / 2]), "#1f5fbf"),
                      (tri_box([12, 12, th - w_b], [L_b / 2 + 6, 0, -w_b - (th - w_b) / 2]), "#1f5fbf"),
                      (tri_box([110, 28, 34], [-L_b / 2 - 60, 0, -th / 2]), "#202326")])

# hold-down hardware (box coordinates), as feet_sim C: seal 18 x 1.5, DIN 125 washer 12 x 1.6, ISO 7380 M6 head
SEAL, WASH, HEAD = (18.0, 1.5), (12.0, 1.6), (10.5, 3.3)


def annulus(d, t, z0):
    m = trimesh.creation.annulus(r_min=3.2, r_max=d / 2, height=t, sections=48)
    m.apply_translation([0, 0, z0 + t / 2])
    return m


def button_screw(L):
    head = trimesh.creation.icosphere(subdivisions=3, radius=1.0)
    head.apply_scale([HEAD[0] / 2, HEAD[0] / 2, HEAD[1]])
    head = head.slice_plane([0, 0, 0], [0, 0, 1], cap=True)
    return trimesh.util.concatenate([head, tri_cyl(3.0, L, [0, 0, -L / 2], sections=24)])


hw = {}                                           # name -> [(actor, local z offset)] in a frame at the hole, Z up
for h in HOLES:
    if h["through"] == "pad+floor":
        z_seat = G.WALL
        items = [(annulus(SEAL[0], SEAL[1], 0.0), "#4b5058", 0.0), (annulus(WASH[0], WASH[1], 0.0), "#cfd3d9", SEAL[1]),
                 (button_screw(16.0), "#7d838c", SEAL[1] + WASH[1])]
    else:
        z_seat = 0.0
        items = [(annulus(WASH[0], WASH[1], 0.0), "#cfd3d9", 0.0), (button_screw(12.0), "#7d838c", WASH[1])]
    hw[h["name"]] = dict(X=h["X"], Y=h["Y"], z_seat=z_seat,
                         items=[(add(pvm(m), c, cut=False), dz) for m, c, dz in items])
    for a, _ in hw[h["name"]]["items"]:
        a.visibility = False
TN = trimesh.creation.box(extents=[16.0, 8.0, 6.0])  # 13117 along the rail (model x), its top on the slot's lips
tnuts = []
for h in HOLES:
    x, y, _ = G.to_model(h["X"], h["Y"], 0.0)
    a = add(pvm(TN), "#d9c27a", cut=False)
    a.visibility = False
    tnuts.append((a, x, y))

# the 4 mm ball-end key: hex blade 230 long, T-handle; local frame: tip at 0, along +Z
KEY_L = 230.0
key = tool_actor([(tri_cyl(G.TOOLS["key"]["r"], KEY_L, [0, 0, KEY_L / 2], sections=6), "#26292d"),
                  (tri_cyl(11.0, 95.0, [0, 0, KEY_L + 8], axis=(1, 0, 0)), "#c0392b")])
ghost = tool_actor([(tri_cyl(DR["d"] / 2, prot, [0, 0, prot / 2], sections=24), "#e03131"),
                    (tri_cyl(DR["chuck"][0] / 2, DR["chuck"][1], [0, 0, prot + DR["chuck"][1] / 2]), "#e03131"),
                    (tri_cyl(30.0, 120.0, [0, 0, prot + DR["chuck"][1] + 60]), "#e03131")])
for grp in (endmill, drill, hacksaw, key, ghost):
    for a in grp:
        a.visibility = False
for a in ghost:
    a.prop.opacity = 0.55

# labels
def text_actor(size, pos, bold=False, bg=True, justify="left", valign="bottom"):
    t = vtk.vtkTextActor()
    p = t.GetTextProperty()
    p.SetFontSize(int(size * FS))
    p.SetColor(0.07, 0.08, 0.10)
    p.SetBold(bold)
    p.SetFontFamilyToArial()
    {"left": p.SetJustificationToLeft, "center": p.SetJustificationToCentered, "right": p.SetJustificationToRight}[justify]()
    {"bottom": p.SetVerticalJustificationToBottom, "top": p.SetVerticalJustificationToTop,
     "center": p.SetVerticalJustificationToCentered}[valign]()
    if bg:
        p.SetBackgroundColor(1, 1, 1)
        p.SetBackgroundOpacity(0.82)
    t.SetDisplayPosition(int(pos[0] * FS), int(pos[1] * FS))
    pl.renderer.AddViewProp(t)
    return t


title = text_actor(24, (24, 720 - 22), bold=True, valign="top")
caption = text_actor(19, (24, 22))
big = text_actor(34, (640, 420), bold=True, bg=True, justify="center", valign="center")
sub = text_actor(20, (640, 350), bg=True, justify="center", valign="top")
stamp = text_actor(13, (1280 - 16, 720 - 18), bg=False, justify="right", valign="top")
stamp.SetInput("FT-1 / decision 8 (a) / simulation, not footage")


def say(t="", c="", b="", s=""):
    title.SetInput(t)
    caption.SetInput(c)
    big.SetInput(b)
    sub.SetInput(s)


label_pts = None


def set_label(points, texts):
    global label_pts
    if label_pts is not None:
        pl.remove_actor(label_pts)
        label_pts = None
    if points is not None and len(points):
        label_pts = pl.add_point_labels(np.asarray(points, float), texts, font_size=int(18 * FS), point_size=1,
                                        shape_color="white", shape_opacity=0.85, text_color="#b91c1c",
                                        always_visible=True, show_points=False, margin=4)


# ------------------------------------------------------------------------------------------------- placing things
def place_box(M_world, lid_deg=0.0, hide_feet=()):
    for i, a in box.items():
        a.visibility = i not in hide_feet
        a.user_matrix = M_world @ M_lid(lid_deg) if (i in LID_PARTS and lid_deg) else M_world


def box_meshes(which):
    for i, a in box.items():
        set_mesh(a, which[i])


def show(group, on=True):
    for a in group:
        if isinstance(a, tuple):
            a = a[1]
        a.visibility = on


def place(group, M):
    for a in group:
        a.user_matrix = M


def cam(pos, foc, up=(0, 0, 1), va=30.0):
    c = pl.camera
    c.position, c.focal_point, c.up = tuple(map(float, pos)), tuple(map(float, foc)), tuple(map(float, up))
    c.view_angle = va
    pl.renderer.ResetCameraClippingRange()


def clip(actors, origin=None, normal=None, prop=None):
    for a in actors:
        if a is None:
            continue
        a = a[1] if isinstance(a, tuple) else a
        m = a.GetMapper()
        m.RemoveAllClippingPlanes()
        a.SetBackfaceProperty((prop or CUT) if origin is not None else None)
        if origin is not None:
            p = vtk.vtkPlane()
            p.SetOrigin(*map(float, origin))
            p.SetNormal(*map(float, normal))
            m.AddClippingPlane(p)


ALL_CLIPPABLE = list(box.values()) + [a for _, a in frame] + list(offcut_act.values())

# ------------------------------------------------------------------------------------------------- output
ff = None
FRAME = [0]
SEG = TMP / (f"seg-{args.only.replace(',', '-')}.mp4" if args.only else "feet-video.mp4")


def start_video():
    global ff
    if args.preview:
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(SEG)],
                          stdin=subprocess.PIPE)


W2I = None


def grab():
    """Render and read the frame straight from VTK (pyvista's screenshot() checks the GL context and was flaky
    under Xvfb here)."""
    global W2I
    if pl._first_time:
        pl._on_first_render_request()
    rw = pl.ren_win
    rw.Render()
    if W2I is None:
        W2I = vtk.vtkWindowToImageFilter()
        W2I.SetInput(rw)
        W2I.SetInputBufferTypeToRGB()
        W2I.ReadFrontBufferOff()
    W2I.Modified()
    W2I.Update()
    from vtkmodules.util.numpy_support import vtk_to_numpy
    out = W2I.GetOutput()
    w, h, _ = out.GetDimensions()
    return vtk_to_numpy(out.GetPointData().GetScalars()).reshape(h, w, -1)[::-1].copy()


def emit(still=None):
    FRAME[0] += 1
    if args.preview and FRAME[0] % 12 and not still:
        return
    img = grab()
    if args.preview:
        import imageio.v3 as iio
        iio.imwrite(TMP / f"p{FRAME[0]:05d}.png", img)
    else:
        ff.stdin.write(np.ascontiguousarray(img[:, :, :3]).tobytes())
    if still:
        import imageio.v3 as iio
        iio.imwrite(STILLS / f"{still}.png", img)


# ------------------------------------------------------------------------------------------------- scenes
def reset():
    for a in ALL_CLIPPABLE:
        a.GetMapper().RemoveAllClippingPlanes()
        a.SetBackfaceProperty(None)
    show(frame, False)
    show(shop + bench, False)
    for grp in (endmill, drill, hacksaw, key, ghost, overlap_act):
        show(grp, False)
    for v in hw.values():
        for a, _ in v["items"]:
            a.visibility = False
    for a, _, _ in tnuts:
        a.visibility = False
    for a in offcut_act.values():
        a.visibility = False
    for i in G.BACK_FEET:
        box[i].prop.opacity = 1.0
    bracket_actor.prop.opacity = 1.0
    set_label(None, None)
    say()


CORNER_FOC = np.array([XC + 195.0, YC + 128.0, UNDER + 4.0])    # the back right corner: box +Y end, back rail
CORNER_POS = CORNER_FOC + np.array([300.0, 125.0, 175.0])
POST_CUT = XC + 237.0                                           # just inside the back post's inner face (x = xc + 237.5)


def frame_section(on):
    clip([a for _, a in frame], origin=(POST_CUT, 0, 0) if on else None, normal=(-1, 0, 0))


def scene_title():
    reset()
    box_meshes(asrec_box)
    show(frame, True)
    n = 75
    for k in range(n):
        place_box(M_model(140.0))
        a = math.radians(-35 + 10 * k / n)
        cam([XC - 1700 * math.sin(a), YC - 1700 * math.cos(a), 1150], [XC, YC, 60], va=30)
        say(b="Trimming the Wiegmann box's back feet\nand bolting it to FT-1's frame",
            s="Hubbell Wiegmann SSN4161208 (maker's STEP file) on the frame as drawn, with the tools' real sizes.\n"
              "Decision 8 (a): a feasibility check before anyone cuts it. Dec 31, 2026.")
        emit("00-title" if k == n - 1 else None)


def scene_as_received():
    reset()
    box_meshes(asrec_box)
    show(frame, True)
    n = 210
    for k in range(n):
        t = k / n
        dz = 140.0 * (1 - smooth(k / 80))
        place_box(M_model(dz))
        c0p, c0f = np.array([XC + 900, YC + 1050, 520]), np.array([XC + 60, YC + 60, 0])
        cp, cf = lerp(c0p, CORNER_POS, smooth((k - 70) / 70)), lerp(c0f, CORNER_FOC, smooth((k - 70) / 70))
        cam(cp, cf, va=30)
        frame_section(k >= 70)
        bracket_actor.SetBackfaceProperty(None)          # it is see-through here, not cut
        if k >= 120:
            for i in G.BACK_FEET:
                box[i].prop.opacity = 0.35
            bracket_actor.prop.opacity = 0.35
            show(overlap_act, True)
        a = SIM["A_as_received"]
        v = [h["common_mm3"] for f in ("1", "2") for h in a[f]["hits"] if h["part"] == 29]
        say("1. The box as it comes, on the frame as drawn",
            "" if k < 100 else
            "Section through the back post. The back feet run into the 30-4302 corner brackets at both back posts:\n"
            f"{v[0]:,.0f} and {v[1]:,.0f} mm³ of overlap (red). The front feet sit on the front rail. This is audit 2's "
            "M-01.")
        emit("01-as-received" if k == n - 1 else None)


def scene_inside():
    """Why the holes are drilled from outside: the roof flange is over the hole line."""
    reset()
    box_meshes(asrec_box)
    h = hp_by["back +Y end"]
    n = 165
    Mw = M_model(0.0)
    hx, hy, hz = G.to_model(h["X"], h["Y"], 0.0)
    x_cut = hx                                             # model x through the back +Y hole
    z_top = G.FLANGE_IN[2] + 1.88                          # the flange's top face (box Z 203.2)
    axis_line = add(pvm(tri_cyl(0.7, z_top + 40, [h["X"], h["Y"], (z_top + 40) / 2 - 20], sections=12)), "#e03131",
                    cut=False)
    axis_line.user_matrix = Mw
    axis_line.visibility = False
    for k in range(n):
        lid = LID_OPEN * smooth(k / 40)
        place_box(Mw, lid_deg=lid)
        clip(list(box.values()), origin=(x_cut, 0, 0), normal=(-1, 0, 0))
        zt = lerp(z_top + 160, z_top, smooth((k - 50) / 50))        # the ghost drill, straight down from inside
        show(ghost, k >= 45)
        axis_line.visibility = k >= 45
        place(ghost, Mw @ T(h["X"], h["Y"], float(zt)))
        f0 = np.array([x_cut, hy - 30, hz + 130])
        cam(f0 + np.array([720, -190, 80]), f0, va=30)
        say("2. Why the holes are drilled from outside",
            "" if k < 45 else
            "Section through the back hole (red line). The box's roof flange and its lip overhang the hole by 13 to "
            "16 mm,\nso a drill can't come straight down from inside. The holes go in from outside, box upside down.")
        if k == 100:
            set_label([apply(Mw, (h["X"], h["Y"], z_top + 4)), apply(Mw, (h["X"], h["Y"], G.WALL + 4))],
                      ["roof flange", "hole"])
        emit("02-flange-over-hole" if k == n - 20 else None)
    axis_line.visibility = False


def endmill_pass(i, n_in, n_cut, n_out, cam_fn, section=False, still=None):
    """Mill back foot i's tab off 0.1 mm outside the end wall; the box upside down on the VF-4."""
    sy = end_sign(i)
    xs, states = cut_states[i]
    yc = sy * (YW + STUB + R_EM)
    zb = 0.5                                               # the cutter's end, 0.5 mm past the back's outer face
    n = n_in + n_cut + n_out
    for k in range(n):
        if k < n_in:
            x, z = xs[0], lerp(-70.0, zb, smooth(k / n_in))
            st = 0
        elif k < n_in + n_cut:
            t = (k - n_in) / n_cut
            x, z = xs[0] + (xs[-1] - xs[0]) * t, zb
            st = min(len(states) - 1, int(t * (len(states) - 1) + 0.5))
        else:
            x, z = xs[-1], lerp(zb, -90.0, smooth((k - n_in - n_cut) / n_out))
            st = len(states) - 1
        if k < n_in + n_cut:
            set_mesh(box[i], states[st])
            offcut_act[i].visibility = False
        else:
            set_mesh(box[i], pvm(trimmed[i]) if not hasattr(endmill_pass, f"t{i}") else getattr(endmill_pass, f"t{i}"))
            setattr(endmill_pass, f"t{i}", box[i].GetMapper().GetInput())
            fall = smooth((k - n_in - n_cut) / max(1, n_out - 5))
            offcut_act[i].visibility = True
            offcut_act[i].user_matrix = M_SHOP @ T(0, 0, 0) @ T(0, 0, 0)
            off_world = M_SHOP.copy()
            off_world = T(0, 0, -(ZB - 20) * fall) @ T(0, -sy * 25 * fall, 0) @ off_world
            offcut_act[i].user_matrix = off_world
        place(endmill, M_SHOP @ T(float(x), yc, float(z)))
        show(endmill, True)
        sec = section and (n_in + n_cut * 0.25 <= k <= n_in + n_cut * 0.75)
        if sec:
            clip(list(box.values()) + [offcut_act[i]], origin=(x, 0, 0), normal=(1, 0, 0))
            clip(endmill, origin=(x, 0, 0), normal=(1, 0, 0), prop=CUT_TOOL)
        else:
            clip(list(box.values()) + [offcut_act[i]] + endmill)
        cam_fn(k, n, x, sec)
        emit(still if (still and sec and abs(k - (n_in + n_cut * 0.5)) < 0.5) else None)
    show(endmill, False)
    clip(endmill)


def scene_vf4():
    reset()
    box_meshes(asrec_box)
    show(shop, True)
    place_box(M_SHOP)
    n = 60
    for k in range(n):
        a = math.radians(-50 + 20 * k / n)
        cam([900 * math.sin(a), -900 * math.cos(a), 640], [0, 0, 140], va=30)
        say("3. Trim the back tabs on the VF-4",
            "In the box job's setup for its back face (cut order row 7): upside down on 1 in. parallels, lid shut\n"
            "and clamped, soft toe clamps on the long walls, a stop at one end. The front feet stay.")
        emit("03-vf4-setup" if k == n - 1 else None)
    i = 1                                                   # the +Y end's back foot: world y < 0 when upside down

    def cam1(k, n, x, sec):
        if sec:
            cam([x - 300, -209.6, ZB + 20], [x, -207.0, ZB - 4], va=11)
        else:
            cam([-360, -620, ZB + 280], [-120, -205, ZB - 10], va=26)
        say("3. Trim the back tabs on the VF-4",
            ("Section at the cutter: its side runs 0.1 mm outside the end wall's face. Closest approach to the wall "
             "and\nits bend: 0.85 mm. The holder clears the box by 24 mm. The tab's outer part drops free.") if sec else
            "A 1/2 in. end mill slots through the tab at the end wall, 0.1 mm outside its face, along the foot's\n"
            "51 mm width. Box geometry from the maker's STEP file; tool sizes from feet_geom.TOOLS.")
    endmill_pass(i, 20, 150, 40, cam1, section=True, still="03-endmill-section")

    def cam2(k, n, x, sec):
        cam([-360, 620, ZB + 280], [-120, 205, ZB - 10], va=26)
        say("3. Trim the back tabs on the VF-4", "Then the other back foot, the same way.")
    endmill_pass(2, 12, 60, 25, cam2)
    # drill the four holes from outside
    show(drill, True)
    for si, nm in enumerate(DRILL_ORDER):
        h = hp_by[nm]
        z_top = -G.FOOT["t"]
        z_end = (G.WALL + 1.5) if h["through"] == "pad+floor" else 1.5
        n = 40
        for k in range(n):
            if k < 12:
                z = lerp(z_top - 60, z_top - 1, smooth(k / 12))
            elif k < 28:
                z = lerp(z_top - 1, z_end, (k - 12) / 16)
            else:
                z = lerp(z_end, z_top - 70, smooth((k - 28) / 12))
            if k == 20:
                for sid, m in hole_stages[si].items():
                    set_mesh(box[sid], m)
            place(drill, M_SHOP @ T(h["X"], h["Y"], float(z)))
            cam([380, -700, ZB + 520], [0, 0, ZB - 30], va=30)
            say("3. Drill four Ø6.6 holes from outside",
                "Located by probing the end walls and long sides. Back: through pad and floor (5.1 mm), 4.2 mm from "
                "the foot's own\nhole. Front: through the tabs, which stay, outside the box (no seal). Chuck clear "
                "of the box by 63 mm.")
            emit("03-drill" if (si == 0 and k == 22) else None)
    show(drill, False)


def scene_hand():
    reset()
    box_meshes(asrec_box)
    show(bench, True)
    place_box(T(0, 0, -25.4) @ M_SHOP)                      # on the padded bench, no parallels
    Mw = T(0, 0, -25.4) @ M_SHOP
    i = 1
    XWC = -(G.FOOT["x0"] + G.FOOT["x1"]) / 2
    yb = YW + 0.3 + HS["kerf"] / 2
    show(hacksaw, True)
    n = 165
    for k in range(n):
        t = k / (n - 30)
        zt = lerp(-G.FOOT["t"] - 1.0, 1.5, min(1.0, t))
        dx = 55.0 * math.sin(2 * math.pi * k / 22)
        place(hacksaw, Mw @ T(XWC + dx, yb, float(zt)))
        if k == n - 30:
            set_mesh(box[i], pvm(G.half_space_cut(S[i], YW + 0.3)))
            offcut_act[i].visibility = False
        if k >= n - 30:
            show(hacksaw, False)
        cam([-430, -640, 520], [-120, -205, 200], va=26)
        say("4. Or by hand, if the VF-4 slot slips",
            "Hacksaw on the same line, blade 0.3 mm off the wall: teeth at least 0.5 mm from the box, frame and handle"
            " 8 mm clear,\nstrokes up to 63 mm each way before the blade reaches the front foot. Then file flush. "
            "Not a grinder: 1° of roll puts\nthe wheel on the end wall. 117 EB's band saw can't take the box "
            "(it needs 233 mm under the guide, has 152).")
        emit("04-hacksaw" if k == 60 else None)


def scene_onto_frame():
    reset()
    box_meshes(final_box)
    show(frame, True)
    show_head(False)
    n = 210
    for k in range(n):
        dz = 150.0 * (1 - smooth((k - 30) / 90))
        place_box(M_model(dz))
        for j, (a, x, y) in enumerate(tnuts):
            a.visibility = True
            zt = lerp(UNDER + 60, UNDER - G.LIP - 3.0, smooth(k / 30))
            a.user_matrix = T(x, y, float(zt))
        cp = lerp([XC + 820, YC + 900, 420], CORNER_POS, smooth((k - 60) / 80))
        cf = lerp([XC + 60, YC + 60, -20], CORNER_FOC, smooth((k - 60) / 80))
        cam(cp, cf, va=30)
        frame_section(k >= 60)
        if k == 140:
            g = gap_lines[0] if gap_lines[0][1][0] > XC else gap_lines[1]
            set_label([(g[1] + g[2]) / 2 + np.array([0, 0, 14])], [f"{g[0]:.1f} mm to the bracket"])
        say("5. Right side up, onto the frame as drawn",
            "Before the scan head goes on. T-nuts (80/20 13117) go in the rails' top slots under the holes. Section "
            "through the\nback post: the trimmed back feet clear the corner brackets by 4.2 mm (3.3 mm with a 1 mm "
            "stub).\nNo frame length changes: L079 and L082 as drawn.")
        emit("05-trimmed-gap" if k == n - 1 else None)


def scene_bolt():
    reset()
    box_meshes(final_box)
    show(frame, True)
    for a, x, y in tnuts:
        a.visibility = True
        a.user_matrix = T(x, y, UNDER - G.LIP - 3.0)
    show_head(False)
    Mw = M_model(0.0)
    hb = hw["back +Y end"]
    th_k, ph_k = 12.0, 315.0                                 # inside feet_sim's open cone (9 to 25 deg, phi 310-320)
    d = np.array([math.sin(math.radians(th_k)) * math.cos(math.radians(ph_k)),
                  math.sin(math.radians(th_k)) * math.sin(math.radians(ph_k)), math.cos(math.radians(th_k))])
    z_head = hb["z_seat"] + SEAL[1] + WASH[1] + HEAD[1]
    tip = np.array([hb["X"], hb["Y"], z_head - 1.2])
    # key orientation: local +Z -> d
    zax = np.array([0, 0, 1.0])
    axis = np.cross(zax, d)
    ang = math.degrees(math.acos(float(np.dot(zax, d))))
    Rk = trimesh.transformations.rotation_matrix(math.radians(ang), axis)
    p_world = apply(Mw, tip)
    n_world = apply(Mw, tip + np.cross(d, [0, 0, 1.0])) - p_world          # normal of the plane holding the key
    n_world /= np.linalg.norm(n_world)
    n = 330
    for k in range(n):
        lid = LID_OPEN * smooth(k / 40)
        place_box(Mw, lid_deg=lid)
        # hardware drops in: seal, washer, screw
        if k >= 40:
            for j, (a, dz0) in enumerate(hb["items"]):
                a.visibility = True
                drop = 120.0 * (1 - smooth((k - 40 - 12 * j) / 25))
                a.user_matrix = Mw @ T(hb["X"], hb["Y"], hb["z_seat"] + dz0 + drop)
        sec = 110 <= k < 230
        if sec:
            clip(ALL_CLIPPABLE, origin=p_world, normal=-n_world)
        else:                                               # posts and braces cut away above the rails
            clip(list(box.values()))
            clip([a for _, a in frame], origin=(0, 0, UNDER + 40.0), normal=(0, 0, -1))
        if 110 <= k < 230:
            show(key, True)
            ins = 1 - smooth((k - 115) / 50)
            spin = 0.0 if k < 170 else (k - 170) * 9.0
            Mk = T(*(tip + d * 260.0 * ins)) @ Rk @ Rz(spin)
            place(key, Mw @ Mk)
            fp = apply(Mw, tip + d * 115)
            cam(fp + n_world * 640 + np.array([0, 0, 90]), fp, va=28)
            say("6. Bolt it down: the back screws, inside",
                "M6 x 16 button head over a bonded seal and a flat washer, into the T-nut. The roof flange hides the "
                "head from straight\nabove, so the key goes in tilted 9° or more toward the middle (12° here): "
                "a 4 mm ball-end key 230 mm or longer. With the\nscan head on, only an extra-long ball-end L-key "
                "(160 mm arm) reaches, at 11° or more, turned inside the box.")
            emit("06-key-section" if k == 175 else None)
        elif k < 110:
            show(key, False)
            fp = apply(Mw, (hb["X"], hb["Y"], 60.0))
            cam(fp + np.array([380, -640, 560]), fp, va=30)
            say("6. Bolt it down: the back screws, inside",
                "Bolt it down before the scan head goes on: then the lid opens to about 75° (the back braces stop it)."
                "\nWith the head on it stops at 25 to 30° on the lens. Posts cut away above the rails here so the box "
                "shows.")
            emit()
        else:
            show(key, False)
            # front tabs: washer and M6 x 12 from outside, straight key
            for nm in ("front +Y end", "front -Y end"):
                hf = hw[nm]
                for j, (a, dz0) in enumerate(hf["items"]):
                    a.visibility = True
                    drop = 100.0 * (1 - smooth((k - 232 - 10 * j) / 25))
                    a.user_matrix = Mw @ T(hf["X"], hf["Y"], hf["z_seat"] + dz0 + drop)
            hf = hw["front +Y end"]
            fp = apply(Mw, (hf["X"], hf["Y"], 0.0))
            show(key, k >= 270)
            if k >= 270:
                ztip = WASH[1] + HEAD[1] - 1.2
                ins = 1 - smooth((k - 270) / 30)
                place(key, Mw @ T(hf["X"], hf["Y"], ztip + 200 * ins) @ Rz((k - 300) * 9.0 if k > 300 else 0))
            cam(fp + np.array([220, -250, 280]), fp + np.array([0, 0, 10]), va=30)
            say("6. Bolt it down: the front screws, outside",
                "The front feet keep their tabs: M6 x 12 over a washer through each tab into the front rail, outside "
                "the box. No seal\nneeded, and a straight key reaches.")
            emit("06-front-tab" if k == 300 else None)


def scene_final(text):
    reset()
    box_meshes(final_box)
    show(frame, True)
    Mw = M_model(0.0)
    for a, x, y in tnuts:
        a.visibility = True
        a.user_matrix = T(x, y, UNDER - G.LIP - 3.0)
    for v in hw.values():
        for a, dz0 in v["items"]:
            a.visibility = True
            a.user_matrix = Mw @ T(v["X"], v["Y"], v["z_seat"] + dz0)
    n = 150
    for k in range(n):
        place_box(Mw, lid_deg=0.0)
        a = math.radians(-30 + 40 * k / n)
        cam([XC + 1150 * math.sin(a), YC - 1150 * math.cos(a), 380], [XC, YC + 20, 10], va=30)
        say("7. Bolted down", text)
        emit("07-final" if k == n - 1 else None)


FINAL = args.final_text or (
    "Feasible with the frame as drawn: trim the two back tabs, drill four Ø6.6 holes, two screws inside (sealed) "
    "and two outside.\nBolt it down before the scan head goes on, with each foot within 0.1 mm of the rails (shim). "
    "Main risk: the real\nbox. Its feet may sit off the drawing or have weld crowns; measure row B5 before cutting.")
SCENES = dict(title=scene_title, as_received=scene_as_received, inside=scene_inside, vf4=scene_vf4, hand=scene_hand,
              onto=scene_onto_frame, bolt=scene_bolt, final=lambda: scene_final(FINAL))
only = [s for s in args.only.split(",") if s]
start_video()
for nm, fn in SCENES.items():
    if only and nm not in only:
        continue
    log("scene", nm)
    fn()
if ff is not None:
    ff.stdin.close()
    ff.wait()
    log("video", SEG, f"{FRAME[0]} frames, {FRAME[0] / FPS:.1f} s")
log("done")
