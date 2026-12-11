"""Cutaway render of a generic US Navy destroyer for the CubXL poster.

Everything is built procedurally here (no downloaded models): a flared,
destroyer-like hull with a sonar dome, a sloped superstructure with two stacks,
a mast, a gun and Aegis-style array faces; a cutaway window amidships showing
copper-nickel seawater piping (sea chest, strainer, pump, fire main, two heat
exchangers); and twin shafts with struts, rudders and 5-blade skewed
nickel-aluminum bronze propellers. Cycles (CPU) renders it on a transparent
background, and the script writes pixel anchors for the poster's leader lines.

Run (Blender 4.2 LTS, headless):
    blender -b -P render_ship.py -- --out DIR [--res 100] [--samples 160]

Ship axes: x forward (0 at the transom), y to port (starboard is -y),
z up (0 at the design waterline), meters.
"""
import argparse
import json
import math
import os
import sys
import time

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

# ----------------------------------------------------------------- arguments
def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
    p = argparse.ArgumentParser()
    p.add_argument("--out", default=here, help="output directory")
    p.add_argument("--width", type=int, default=2600)
    p.add_argument("--height", type=int, default=1400)
    p.add_argument("--res", type=float, default=100.0, help="resolution percentage (drafts: 25)")
    p.add_argument("--samples", type=int, default=160)
    p.add_argument("--png", default="ship.png")
    p.add_argument("--anchors", default="ship_anchors.json")
    p.add_argument("--save-blend", default="", help="optional .blend path for inspection")
    p.add_argument("--lines", type=float, default=2.0, help="Freestyle outline width in px at 100%% (0 = off)")
    return p.parse_args(argv)


ARGS = parse_args()

# ---------------------------------------------------------------- colors (sRGB)
HAZE = "#8d98a4"        # haze gray topsides
BOOT = "#1d1f22"        # black boot-top
ANTIFOUL = "#7c3326"    # red-brown antifouling
DECK = "#565c63"        # deck gray
COPPER = "#b4581f"      # copper-nickel piping
NAB = "#d2a24c"         # nickel-aluminum bronze
INTERIOR = "#eef1f4"    # cutaway walls
FRAMES = "#d5dbe1"      # frames on the cutaway's back wall
MACHINE = "#7f93a8"     # pump and heat exchanger paint
MOTOR = "#5d7187"
DARK = "#2a2e33"        # stack tops, array faces, fittings
GLASS = "#141c26"
WHITE = "#f1f1ee"
SHAFT = "#3b3f45"

Z_BOOT_LO, Z_BOOT_HI = -0.45, 0.85   # boot-top band (m about the waterline)


def lin(h):
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


# ----------------------------------------------------------------- scene setup
bpy.ops.wm.read_factory_settings(use_empty=True)
SCN = bpy.context.scene
COLL = SCN.collection


def link(ob):
    COLL.objects.link(ob)
    return ob


def principled(name, hexcol, metallic=0.0, rough=0.5, spec=0.5, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(hexcol)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    m.diffuse_color = lin(hexcol)
    return m


def hull_paint():
    """Antifouling / boot-top / haze gray bands by world height."""
    m = bpy.data.materials.new("hull_paint")
    m.use_nodes = True
    nt = m.node_tree
    N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ")
    Lk.new(geo.outputs["Position"], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -20.0
    mr.inputs["From Max"].default_value = 20.0
    Lk.new(sep.outputs["Z"], mr.inputs["Value"])
    pos = lambda z: (z + 20.0) / 40.0
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, lin(ANTIFOUL)
    el[1].position, el[1].color = pos(Z_BOOT_LO), lin(BOOT)
    e = el.new(pos(Z_BOOT_HI))
    e.color = lin(HAZE)
    Lk.new(mr.outputs["Result"], ramp.inputs["Fac"])
    Lk.new(ramp.outputs["Color"], b.inputs["Base Color"])
    rr = N.new("ShaderNodeValToRGB")
    rr.color_ramp.interpolation = "CONSTANT"
    el = rr.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.7, 0.7, 0.7, 1)
    el[1].position, el[1].color = pos(Z_BOOT_LO), (0.55, 0.55, 0.55, 1)
    e = el.new(pos(Z_BOOT_HI))
    e.color = (0.6, 0.6, 0.6, 1)
    Lk.new(mr.outputs["Result"], rr.inputs["Fac"])
    Lk.new(rr.outputs["Color"], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.3
    m.diffuse_color = lin(HAZE)
    return m


M = {
    "hull": hull_paint(),
    "deck": principled("deck", DECK, rough=0.85, spec=0.3),
    "interior": principled("interior", INTERIOR, rough=0.75, spec=0.3),
    "frames": principled("frames", FRAMES, rough=0.7, spec=0.3),
    "copper": principled("copper_nickel", COPPER, metallic=1.0, rough=0.27),
    "nab": principled("nickel_aluminum_bronze", NAB, metallic=1.0, rough=0.18),
    "machine": principled("machinery", MACHINE, rough=0.38, spec=0.5, coat=0.3),
    "motor": principled("motor", MOTOR, rough=0.4, coat=0.3),
    "dark": principled("dark", DARK, rough=0.5, spec=0.4),
    "glass": principled("glass", GLASS, rough=0.08, spec=0.8),
    "white": principled("white", WHITE, rough=0.35),
    "door": principled("door", "#76828f", rough=0.55),
    "shaft": principled("shaft", SHAFT, metallic=0.7, rough=0.35),
}


# ---------------------------------------------------------------- mesh helpers
def mark_sharp(bm, angle_deg=35.0):
    lim = math.radians(angle_deg)
    for e in bm.edges:
        if len(e.link_faces) == 2:
            f0, f1 = e.link_faces
            e.smooth = (e.calc_face_angle(0.0) < lim) and f0.material_index == f1.material_index
        else:
            e.smooth = False
    for f in bm.faces:
        f.smooth = True


def bm_to_obj(name, bm, mats, smooth_angle=35.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if smooth_angle is None:
        for f in bm.faces:
            f.smooth = False
    else:
        mark_sharp(bm, smooth_angle)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return link(bpy.data.objects.new(name, me))


def loft(name, rings, mats, cap0=True, cap1=True, closed=True, smooth_angle=None, weld=True):
    bm = bmesh.new()
    vs = [[bm.verts.new(Vector(p)) for p in r] for r in rings]
    n = len(rings[0])
    for k in range(len(vs) - 1):
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            try:
                bm.faces.new((vs[k][i], vs[k][j], vs[k + 1][j], vs[k + 1][i]))
            except ValueError:
                pass
    if cap0:
        bm.faces.new(list(reversed(vs[0])))
    if cap1:
        bm.faces.new(vs[-1])
    if weld:
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-6)
    return bm_to_obj(name, bm, mats, smooth_angle)


def chamfer_rect(x0, x1, hw, cf, cb, z):
    cf, cb = max(cf, 0.03), max(cb, 0.03)
    return [(x0 + cb, -hw, z), (x1 - cf, -hw, z), (x1, -hw + cf, z), (x1, hw - cf, z),
            (x1 - cf, hw, z), (x0 + cb, hw, z), (x0, hw - cb, z), (x0, -hw + cb, z)]


def block(name, x0, x1, hw, z0, z1, mat, side=8.0, front=0.0, back=0.0, cf=0.0, cb=0.0,
          tcf=None, tcb=None, y0=0.0):
    h = z1 - z0
    ds = h * math.tan(math.radians(side))
    dfr = h * math.tan(math.radians(front))
    dbk = h * math.tan(math.radians(back))
    bot = chamfer_rect(x0, x1, hw, cf, cb, z0)
    top = chamfer_rect(x0 + dbk, x1 - dfr, hw - ds, cf if tcf is None else tcf,
                       cb if tcb is None else tcb, z1)
    bot = [(x, y + y0, z) for x, y, z in bot]
    top = [(x, y + y0, z) for x, y, z in top]
    ob = loft(name, [bot, top], [mat])
    ob["bot"], ob["top"] = [list(p) for p in bot], [list(p) for p in top]
    return ob


def box(name, c, size, mat):
    cx, cy, cz = c
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    bot = [(cx - sx, cy - sy, cz - sz), (cx + sx, cy - sy, cz - sz), (cx + sx, cy + sy, cz - sz), (cx - sx, cy + sy, cz - sz)]
    top = [(x, y, cz + sz) for x, y, _ in bot]
    return loft(name, [bot, top], [mat])


def frame_for(axis):
    axis = Vector(axis).normalized()
    e1 = axis.orthogonal().normalized()
    e2 = axis.cross(e1).normalized()
    return axis, e1, e2


def lathe(name, prof, origin, axis, mat, seg=48, smooth_angle=50.0):
    """Surface of revolution; prof = [(distance along axis, radius), ...]."""
    ax, e1, e2 = frame_for(axis)
    o = Vector(origin)
    rings = []
    for a, r in prof:
        r = max(r, 1e-4)
        rings.append([o + ax * a + (e1 * math.cos(2 * math.pi * k / seg) + e2 * math.sin(2 * math.pi * k / seg)) * r
                      for k in range(seg)])
    return loft(name, rings, [mat], smooth_angle=smooth_angle)


def cylinder(name, p0, p1, r, mat, seg=40, r1=None, smooth_angle=40.0):
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    return lathe(name, [(0.0, r), (L, r if r1 is None else r1)], p0, p1 - p0, mat, seg, smooth_angle)


def ellipsoid(name, c, radii, mat, seg=48, rings=24, tail=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        sx = radii[0] if (tail is None or x >= 0) else tail
        v.co = Vector((c[0] + x * sx, c[1] + y * radii[1], c[2] + z * radii[2]))
    return bm_to_obj(name, bm, [mat], 60.0)


def fillet_path(pts, rad, seg=10):
    pts = [Vector(p) for p in pts]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, p, b = pts[i - 1], pts[i], pts[i + 1]
        d1, d2 = (p - a), (b - p)
        l1, l2 = d1.length, d2.length
        d1.normalize()
        d2.normalize()
        ang = d1.angle(d2, 0.0)
        if ang < 1e-3:
            out.append(p)
            continue
        td = min(rad * math.tan(ang / 2), 0.45 * l1, 0.45 * l2)
        A, B = p - d1 * td, p + d2 * td
        for k in range(seg + 1):
            s = k / seg
            out.append((1 - s) ** 2 * A + 2 * (1 - s) * s * p + s * s * B)
    out.append(pts[-1])
    return out


PIPES = {}


def pipe(name, pts, r, mat=None, fillet=None, flanges=True):
    mat = mat or M["copper"]
    path = fillet_path(pts, fillet or 2.0 * r)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(path) - 1)
    for i, p in enumerate(path):
        sp.points[i].co = (p.x, p.y, p.z, 1.0)
    cu.bevel_mode = "ROUND"
    cu.bevel_depth = r
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    ob = link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(mat)
    PIPES[name] = (pts, r)
    if flanges:
        P = [Vector(p) for p in pts]
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            d = (b - a)
            L = d.length
            if L < 6 * r:
                continue
            d.normalize()
            for s in (2.6 * r, L - 2.6 * r):
                c = a + d * s
                cylinder(f"{name}_fl{i}_{int(s)}", c - d * 0.09, c + d * 0.09, r * 1.32, mat, seg=32)
    return ob


# ---------------------------------------------------------------- hull form
L_WL = 145.5    # stem at the waterline
X_BOW = 154.0   # stem at the deck edge
X_FORE = 131.0  # forefoot (keel meets stem)
BW = 9.3        # max half-breadth, waterline
BD = 10.1       # max half-breadth, deck edge
T = 6.3         # draft at the keel
CAMBER = 0.25
NU, NA, ND = 30, 12, 7


def sstep(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def stem_x(lam):
    if lam >= 0:
        return L_WL + (X_BOW - L_WL) * lam ** 1.15
    return L_WL - (L_WL - X_FORE) * (-lam) ** 2.0


def bow_w(t):
    return sstep(0.55, 1.0, t)


def a_wl(t):
    x = t * L_WL
    fs = 0.80 + 0.20 * math.sin(min(1.0, x / 62.0) * math.pi / 2)
    d = L_WL - x
    fb = 1.0 - max(0.0, 1.0 - d / 80.0) ** 1.5
    return BW * fs * fb


def x_deck(t):
    return t * L_WL + (X_BOW - L_WL) * bow_w(t)


def a_dk(t):
    x = x_deck(t)
    gs = 0.86 + 0.14 * math.sin(min(1.0, x / 55.0) * math.pi / 2)
    d = X_BOW - x
    gb = 1.0 - max(0.0, 1.0 - d / 72.0) ** 2.3
    return BD * gs * gb


def draft(t):
    return T * (0.11 + 0.89 * sstep(0.0, 0.36, t))


def freeboard(t):
    f = 5.5 + 1.3 * sstep(0.0, 0.45, t)
    if t > 0.55:
        f += 3.2 * ((t - 0.55) / 0.45) ** 2
    return f


def sec_n(t):
    return 2.9 - 1.0 * sstep(0.62, 1.0, t) + 0.4 * (1 - sstep(0.0, 0.3, t))


def section_points(t):
    b, a, ad, D, n = draft(t), a_wl(t), a_dk(t), freeboard(t), sec_n(t)
    w = bow_w(t)
    pts = []
    for i in range(NU + 1):                       # keel -> waterline
        th = (math.pi / 2) * (1 - i / NU)
        c, s = max(math.cos(th), 0.0), max(math.sin(th), 0.0)
        y = a * c ** (2.0 / n)
        q = s ** (2.0 / n)
        x = t * L_WL + (stem_x(-q) - L_WL) * w
        pts.append((x, y, -b * q, False))
    for i in range(1, NA + 1):                    # waterline -> deck edge
        lam = i / NA
        x = t * L_WL + (stem_x(lam) - L_WL) * w
        pts.append((x, a + (ad - a) * lam, D * lam, False))
    xe = pts[-1][0]
    cam = CAMBER * ad / BD
    for i in range(1, ND + 1):                    # deck edge -> centerline
        y = ad * (1 - i / ND)
        z = D + (cam * (1 - (y / ad) ** 2) if ad > 1e-6 else 0.0)
        pts.append((xe, y, z, True))
    return pts


def t_of_x(x):
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if x_deck(mid) < x:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def deck_z(x):
    t = t_of_x(x)
    return freeboard(t) + CAMBER * a_dk(t) / BD


def deck_hw(x):
    return a_dk(t_of_x(x))


def hull_z_at(x, y):
    """Height of the hull bottom at (x, |y|), aft of the bow region."""
    t = x / L_WL
    a, b, n = a_wl(t), draft(t), sec_n(t)
    r = min(abs(y) / a, 0.999)
    return -b * (1 - r ** n) ** (1.0 / n)


def build_hull():
    NT = 300
    M_ = NU + 1 + NA + ND
    R = 2 * M_ - 2
    pidx = list(range(M_)) + [M_ - 2 - m for m in range(M_ - 2)]
    edge_i = NU + NA
    bm = bmesh.new()
    rings = []
    for k in range(NT + 1):
        t = k / NT
        pts = section_points(t)
        S = [(x, -y, z) for (x, y, z, _) in pts]
        P = [(x, y, z) for (x, y, z, _) in pts]
        ring = S + list(reversed(P[1:-1]))
        rings.append([bm.verts.new(p) for p in ring])
    for k in range(NT):
        for j in range(R):
            jn = (j + 1) % R
            f = bm.faces.new((rings[k][j], rings[k][jn], rings[k + 1][jn], rings[k + 1][j]))
            f.material_index = 1 if (pidx[j] >= edge_i and pidx[jn] >= edge_i) else 0
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5)
    return bm_to_obj("hull", bm, [M["hull"], M["deck"]], 35.0)


def hull_point(t, th):
    """Starboard hull surface point for section t at superellipse angle th (0 = waterline)."""
    b, a, n = draft(t), a_wl(t), sec_n(t)
    c, s = max(math.cos(th), 0.0), max(math.sin(th), 0.0)
    q = s ** (2.0 / n)
    x = t * L_WL + (stem_x(-q) - L_WL) * bow_w(t)
    return Vector((x, -a * c ** (2.0 / n), -b * q))


# ---------------------------------------------------------------- camera
CAM_AZ = math.radians(46.0)        # aft of the starboard beam
CAM_DIST = 250.0
TARGET = Vector((70.0, 0.0, 4.0))
CAM_POS = TARGET + Vector((-math.sin(CAM_AZ) * CAM_DIST, -math.cos(CAM_AZ) * CAM_DIST, -5.2))

# ---------------------------------------------------------------- cutaway
WIN_X0, WIN_X1 = 47.0, 99.0       # window edges at the hull surface (x)
WIN_Z0, WIN_Z1 = -5.3, 5.2
WIN_YF, WIN_YB = -14.0, -0.5      # cutter front (outside the hull) and back wall


def sight_slant(x):
    """dx/dy of the camera ray at the hull side near x, so the end walls are seen edge-on."""
    p = Vector((x, -9.3, 0.0))
    d = p - CAM_POS
    return d.x / d.y


SL_A, SL_F = sight_slant(WIN_X0), sight_slant(WIN_X1)
CUT_PLANES = []
CUT_BOUNDS = []


def win_x(u, y):
    """x at fraction u across the visible window, at depth y."""
    xa = WIN_X0 + SL_A * (y + 9.3)
    xf = WIN_X1 + SL_F * (y + 9.3)
    return xa + u * (xf - xa)


def build_cutter():
    def xa(y):
        return WIN_X0 + SL_A * (y + 9.3)

    def xf(y):
        return WIN_X1 + SL_F * (y + 9.3)

    bot = [(xa(WIN_YF), WIN_YF, WIN_Z0), (xf(WIN_YF), WIN_YF, WIN_Z0),
           (xf(WIN_YB), WIN_YB, WIN_Z0), (xa(WIN_YB), WIN_YB, WIN_Z0)]
    top = [(x, y, WIN_Z1) for x, y, _ in bot]
    ob = loft("cutter", [bot, top], [M["interior"]])
    me = ob.data
    for poly in me.polygons:
        CUT_PLANES.append((Vector(poly.center), Vector(poly.normal)))
    vs = [v.co for v in me.vertices]
    CUT_BOUNDS[:] = [Vector([min(v[k] for v in vs) for k in range(3)]), Vector([max(v[k] for v in vs) for k in range(3)])]
    return ob


def apply_boolean(obj, cutter):
    mod = obj.modifiers.new("cut", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter
    try:
        mod.material_mode = "TRANSFER"
    except Exception:
        pass
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    obj.modifiers.remove(mod)
    old = obj.data
    obj.data = me
    bpy.data.meshes.remove(old)
    bm = bmesh.new()
    bm.from_mesh(me)
    names = [m.name for m in me.materials]
    if M["interior"].name not in names:
        me.materials.append(M["interior"])
        names.append(M["interior"].name)
    ii = names.index(M["interior"].name)
    lo, hi = CUT_BOUNDS
    for f in bm.faces:
        c = f.calc_center_median()
        if not all(lo[k] - 0.05 <= c[k] <= hi[k] + 0.05 for k in range(3)):
            continue
        for p0, n in CUT_PLANES:
            if abs((c - p0).dot(n)) < 0.02 and abs(f.normal.dot(n)) > 0.98:
                f.material_index = ii
                break
    mark_sharp(bm, 35.0)
    bm.to_mesh(me)
    bm.free()


# ================================================================ BUILD
t0 = time.time()
HULL = build_hull()
cutter = build_cutter()
apply_boolean(HULL, cutter)
bpy.data.objects.remove(cutter, do_unlink=True)

# sonar dome (teardrop) and skeg
ellipsoid("sonar_dome", (134.0, 0.0, -6.4), (8.5, 2.15, 2.45), M["hull"], tail=17.0)
skeg_prof = [(82, -5.4), (82, -6.2), (42, -6.45), (33, -6.3), (28.8, -5.4), (27.2, -4.0), (27.0, -2.6), (45, -2.6)]
loft("skeg", [[(x, -0.38, z) for x, z in skeg_prof], [(x, 0.38, z) for x, z in skeg_prof]], [M["hull"]], smooth_angle=None)

# ---------------------------------------------------------------- stern gear
R_PROP = 3.9     # drawn about 1.5x a real destroyer's so it reads on the poster
PROP_X = 15.0
PROP_Y = 4.8
PROP_Z = -5.95
TOE = math.radians(4.0)     # shafts diverge slightly aft
RISE = math.radians(1.0)    # and rise slightly forward


def propeller(name, hub_c, R, mat, nb=5, hand=1.0, phase=0.25, axis=(1, 0, 0)):
    hub_c = Vector(hub_c)
    X = Vector(axis).normalized()
    E1 = (Vector((0, 0, 1)) - X * X.z).normalized()
    E2 = X.cross(E1) * hand
    rho0 = 0.25
    P = 2.3 * R
    NR, NS = 30, 28
    bm = bmesh.new()
    for k in range(nb):
        phi0 = 2 * math.pi * k / nb + phase
        rings = []
        for i in range(NR + 1):
            u = i / NR
            rho = rho0 + (1.0 - rho0) * math.sin(u * math.pi / 2)
            r = rho * R
            if rho < 0.6:
                f = 0.70 + 0.30 * math.sin(0.5 * math.pi * (rho - rho0) / (0.6 - rho0))
            else:
                f = math.sqrt(max(0.0, 1 - ((rho - 0.6) / 0.4) ** 2))
            c = max(0.66 * R * f, 0.05 * R)
            th = R * (0.085 * (1 - rho) + 0.012)
            beta = math.atan2(P, 2 * math.pi * r)
            v_ = (rho - rho0) / (1 - rho0)
            skew = 0.62 * v_ ** 1.8 - 0.10 * v_
            rake = -0.06 * R * v_
            ring = []
            for j in range(NS):
                v = 2 * math.pi * j / NS
                s = 0.5 * c * math.cos(v)
                h = 0.5 * th * math.sin(v) + 0.025 * c * (1 - (2 * s / c) ** 2)
                phi = phi0 + skew + (s * math.cos(beta) - h * math.sin(beta)) / r
                xa = rake + s * math.sin(beta) + h * math.cos(beta)
                ring.append(bm.verts.new(hub_c + X * xa + (E1 * math.cos(phi) + E2 * math.sin(phi)) * r))
            rings.append(ring)
        for i in range(NR):
            for j in range(NS):
                jn = (j + 1) % NS
                bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
        bm.faces.new(rings[-1])
        bm.faces.new(list(reversed(rings[0])))
    ob = bm_to_obj(name, bm, [mat], 70.0)
    lathe(name + "_hub", [(0.62 * R, 0.16 * R), (0.50 * R, 0.27 * R), (-0.30 * R, 0.28 * R),
                          (-0.46 * R, 0.24 * R), (-0.58 * R, 0.16 * R), (-0.66 * R, 0.07 * R), (-0.685 * R, 0.0)],
          hub_c, X, mat, seg=48)
    return ob


def foil_ring(xle, chord, y, z, t=0.17, ns=28):
    pts = []
    for j in range(ns):
        v = 2 * math.pi * j / ns
        xc = 0.5 * (1 - math.cos(v))
        yt = 5 * t * (0.2969 * math.sqrt(xc) - 0.1260 * xc - 0.3516 * xc ** 2 + 0.2843 * xc ** 3 - 0.1036 * xc ** 4)
        side = 1.0 if j < ns / 2 else -1.0
        pts.append((xle - xc * chord, y + side * yt * chord, z))
    return pts


def strut_leg(name, p0, p1, chord, thick, mat):
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    fwd = Vector((1, 0, 0))
    side = d.cross(fwd).normalized()
    rings = []
    for p in (p0, p1):
        ring = []
        for j in range(20):
            v = 2 * math.pi * j / 20
            ring.append(p + fwd * (0.5 * chord * math.cos(v)) + side * (0.5 * thick * math.sin(v)))
        rings.append(ring)
    return loft(name, rings, [mat], smooth_angle=60.0)


for sgn, tag in ((-1.0, "stbd"), (1.0, "port")):
    y = sgn * PROP_Y
    hub = Vector((PROP_X, y, PROP_Z))
    X = Vector((math.cos(TOE) * math.cos(RISE), -sgn * math.sin(TOE) * math.cos(RISE), math.sin(RISE)))
    propeller(f"prop_{tag}", hub, R_PROP, M["nab"], hand=-sgn, phase=0.25 if sgn < 0 else 0.9, axis=X)
    # shaft from the hub forward into the hull
    s1 = hub + X * (0.6 * R_PROP)
    s0 = hub + X * ((54.0 - PROP_X) / X.x)
    cylinder(f"shaft_{tag}", s0, s1, 0.34, M["shaft"], seg=32)

    def on_shaft(x):
        return s1 + X * ((x - s1.x) / X.x)

    for xs, legs in ((PROP_X + 0.6 * R_PROP + 2.2, ((2.0, 0.7), (7.2, 0.7))), (31.0, ((2.4, 0.9), (6.6, 0.9)))):
        c = on_shaft(xs)
        cylinder(f"boss_{tag}_{int(xs)}", c - X * 1.1, c + X * 1.1, 0.62, M["shaft"], seg=32)
        for yy, extra in legs:
            top = Vector((xs, sgn * yy, hull_z_at(xs, yy) + extra))
            strut_leg(f"strut_{tag}_{int(xs)}_{int(yy)}", c, top, 1.25, 0.34, M["shaft"])
    # rudder aft of the propeller
    xle = PROP_X - 0.69 * R_PROP - 1.8
    yr = sgn * (PROP_Y + 0.3)
    zr = hull_z_at(xle - 2.0, PROP_Y) + 0.6
    zt = -7.3
    rings = [foil_ring(xle, 3.9, yr, zr), foil_ring(xle - 0.25, 3.7, yr, -5.0), foil_ring(xle - 0.5, 3.2, yr, zt)]
    loft(f"rudder_{tag}", rings, [M["hull"]], smooth_angle=50.0)

# ---------------------------------------------------------------- superstructure
H = M["hull"]
zd = deck_z

# hangar and aft deckhouse (with aft array faces)
hangar = block("hangar", 20.5, 42.0, 7.9, zd(30) - 0.6, 13.3, H, side=9, back=0, cb=1.2, cf=0.5)
aftdh = block("aft_deckhouse", 33.5, 48.0, 6.6, 11.4, 19.0, H, side=9, back=6, cb=3.9, cf=1.2, tcb=3.2)
middh = block("mid_deckhouse", 41.0, 86.0, 7.7, zd(60) - 0.6, 11.6, H, side=9, cb=1.0, cf=1.0)
stack_a = block("stack_aft", 50.0, 57.0, 4.4, 11.2, 20.2, H, side=6, front=12, back=12, cb=1.4, cf=1.4)
stack_f = block("stack_fwd", 70.5, 77.5, 4.4, 11.2, 21.4, H, side=6, front=12, back=12, cb=1.4, cf=1.4)
fwdss = block("fwd_superstructure", 84.0, 105.0, 8.1, zd(95) - 0.6, 19.0, H, side=9, front=14, cf=4.6, cb=1.0, tcf=3.8)
bridge = block("bridge", 91.0, 102.9, 6.7, 18.8, 22.4, H, side=7, front=16, cf=3.0, cb=0.8, tcf=2.4)
block("bridge_roof", 92.0, 101.6, 5.8, 22.3, 22.9, H, side=5, front=10, cf=2.4, cb=0.6)
block("bridge_wings", 98.6, 101.4, 9.3, 19.6, 20.05, H, side=0, cf=0.3, cb=0.3)
block("fwd_step", 103.0, 112.0, 6.4, zd(108) - 0.6, zd(108) + 2.6, H, side=10, front=22, cf=2.0, cb=0.4)

# stack tops and exhausts
for nm, (x0, x1, ztop) in {"a": (50.0, 57.0, 20.2), "f": (70.5, 77.5, 21.4)}.items():
    h = ztop - 11.2
    dx = h * math.tan(math.radians(12))
    xa, xb = x0 + dx, x1 - dx
    hw = 4.4 - h * math.tan(math.radians(6))
    block(f"stacktop_{nm}", xa + 0.1, xb - 0.1, hw - 0.1, ztop - 0.05, ztop + 0.7, M["dark"], side=0, cb=1.0, cf=1.0)
    for i, yy in enumerate((-2.2, -0.75, 0.75, 2.2)):
        cylinder(f"exhaust_{nm}{i}", (0.5 * (xa + xb), yy, ztop + 0.5), (0.5 * (xa + xb) - 0.3, yy, ztop + 1.6), 0.55, M["dark"], seg=24)

# bridge windows: a dark band on the front and side faces of the bridge
bw = block("bridge_glass", 91.6, 103.15, 6.78, 20.3, 21.5, M["glass"], side=7, front=16, cf=3.0, cb=0.8, tcf=2.85)


def plate_on_face(name, quad, frac, mat, depth=0.18, sides=8, rot=math.pi / 8):
    """Polygon plate (octagon by default) centered on a quad face, offset outward."""
    q = [Vector(p) for p in quad]
    c = sum(q, Vector()) / 4.0
    u = (q[1] - q[0]).normalized()
    v = (q[3] - q[0])
    v = (v - u * v.dot(u)).normalized()
    n = u.cross(v).normalized()
    if n.dot(c - Vector((c.x, 0.0, c.z)) + Vector((0, 0, 0))) < 0 and abs(c.y) > 0.1:
        pass
    w = min((q[1] - q[0]).length, (q[3] - q[0]).length)
    r = frac * w / 2
    ring0, ring1 = [], []
    for k in range(sides):
        a = rot + 2 * math.pi * k / sides
        p = c + (u * math.cos(a) + v * math.sin(a)) * r
        ring0.append(p - n * 0.05)
        ring1.append(p + n * depth)
    return loft(name, [ring0, ring1], [mat], smooth_angle=None), n


def chamfer_face(ob, which):
    """Corner faces of a block: 'aft_stbd' or 'fwd_stbd' chamfer as a bottom-left-first quad."""
    b, t = ob["bot"], ob["top"]
    if which == "aft_stbd":   # bot[7] (x0, -hw+cb) -> bot[0] (x0+cb, -hw)
        return [b[7], b[0], t[0], t[7]]
    if which == "fwd_stbd":   # bot[1] (x1-cf, -hw) -> bot[2] (x1, -hw+cf)
        return [b[1], b[2], t[2], t[1]]
    raise ValueError(which)


# Aegis-style array faces: aft-starboard on the aft deckhouse, forward-starboard on the bridge block
q = chamfer_face(aftdh, "aft_stbd")
plate_on_face("array_aft", q, 0.92, M["dark"])
q = chamfer_face(fwdss, "fwd_stbd")
plate_on_face("array_fwd", q, 0.80, M["dark"])

# hangar doors on the aft face
hb = hangar["bot"]
x_aft_face = hb[7][0]
for yy in (-3.6, 3.6):
    box(f"hangar_door_{yy:+.0f}", (x_aft_face - 0.05, yy, zd(25) + 3.0), (0.25, 5.2, 5.4), M["door"])

# mast: tripod with yardarms and a pole topmast
base = Vector((88.6, 0.0, 18.8))
top = Vector((86.2, 0.0, 37.0))
cylinder("mast_main", base, top, 0.75, H, seg=16, r1=0.45, smooth_angle=None)
for yy in (-2.8, 2.8):
    cylinder(f"mast_leg{yy:+.0f}", (84.2, yy, 18.8), (86.0, 0.0, 31.5), 0.45, H, seg=12, smooth_angle=None)
box("yard_low", (86.6, 0.0, 31.6), (0.6, 10.0, 0.45), H)
box("yard_high", (86.3, 0.0, 34.6), (0.5, 6.4, 0.4), H)
box("mast_platform", (86.7, 0.0, 29.2), (3.2, 3.4, 0.35), H)
box("radar_bar", (86.1, 0.0, 37.4), (0.9, 4.6, 0.65), M["dark"])
cylinder("topmast", (86.1, 0.0, 37.0), (85.8, 0.0, 45.5), 0.16, H, seg=12)
ellipsoid("radome", (86.0, 0.0, 39.6), (0.8, 0.8, 0.8), M["white"], seg=24, rings=12)
for yy in (-3.2, 3.2):
    cylinder(f"yard_ant{yy:+.0f}", (86.6, yy, 31.8), (86.6, yy, 33.6), 0.07, M["dark"], seg=8)

# whip antennas
for (xx, yy, zz, hh) in ((46.0, -6.2, 11.6, 6.5), (60.0, -6.0, 11.6, 5.5), (66.0, -6.0, 11.6, 5.5), (82.0, -6.2, 11.6, 6.0)):
    cylinder(f"whip_{int(xx)}", (xx, yy, zz), (xx - 0.4, yy - 0.3, zz + hh), 0.07, M["dark"], seg=8)
# directors on the bridge roof and aft deckhouse
for (xx, zz) in ((99.0, 22.9), (40.0, 19.0)):
    cylinder(f"director_ped_{int(xx)}", (xx, 0, zz), (xx, 0, zz + 1.2), 0.55, H, seg=24)
    cylinder(f"director_dish_{int(xx)}", (xx + 0.2, 0, zz + 1.9), (xx + 0.6, 0, zz + 1.9), 1.0, M["white"], seg=32, r1=0.8)

# CIWS mounts: white pedestal and dome
for (xx, zz) in ((24.5, 13.3), (107.2, zd(108) + 2.6)):
    cylinder(f"ciws_base_{int(xx)}", (xx, 0, zz), (xx, 0, zz + 1.0), 1.05, M["white"], seg=32)
    ellipsoid(f"ciws_dome_{int(xx)}", (xx, 0, zz + 2.0), (0.95, 0.95, 1.25), M["white"], seg=32, rings=16)
    cylinder(f"ciws_gun_{int(xx)}", (xx + 0.6, 0, zz + 1.3), (xx + 2.4, 0, zz + 1.45), 0.18, M["dark"], seg=12)

# 5-inch gun: faceted shield and barrel
gx = 129.0
gz = zd(gx) - 0.2
gun = block("gun_shield", gx - 3.4, gx + 2.4, 1.85, gz, gz + 2.5, H, side=24, front=38, back=10, cf=0.9, cb=0.6)
cylinder("gun_ring", (gx - 0.5, 0, gz - 0.3), (gx - 0.5, 0, gz + 0.25), 2.3, H, seg=40)
cylinder("gun_barrel", (gx + 1.2, 0, gz + 1.35), (gx + 9.8, 0, gz + 2.1), 0.27, H, seg=20, r1=0.22)

# jackstaff and ensign staff
cylinder("jackstaff", (X_BOW - 1.0, 0, deck_z(X_BOW - 1.0)), (X_BOW - 1.2, 0, deck_z(X_BOW - 1.0) + 3.5), 0.07, H, seg=8)

# lifelines along the forecastle and fantail
for (xa_, xb_) in ((1.0, 151.5),):
    n = int((xb_ - xa_) / 3.0)
    for side in (-1,):
        pts = []
        for i in range(n + 1):
            x = xa_ + (xb_ - xa_) * i / n
            hw = deck_hw(x) - 0.15
            z = freeboard(t_of_x(x))
            pts.append((x, side * hw, z))
            cylinder(f"stanchion_{int(xa_)}_{i}", (x, side * hw, z), (x, side * hw, z + 1.1), 0.05, H, seg=6)
        for hgt in (0.55, 1.1):
            cu = bpy.data.curves.new("lifeline", "CURVE")
            cu.dimensions = "3D"
            sp = cu.splines.new("POLY")
            sp.points.add(len(pts) - 1)
            for i, p in enumerate(pts):
                sp.points[i].co = (p[0], p[1], p[2] + hgt, 1.0)
            cu.bevel_depth = 0.035
            cu.bevel_resolution = 1
            ob = link(bpy.data.objects.new("lifeline", cu))
            ob.data.materials.append(H)

# ---------------------------------------------------------------- the seawater system
YB = WIN_YB
# frames on the cutaway's back wall
for i in range(9):
    u = (i + 0.5) / 9
    x = win_x(u, YB)
    box(f"frame_{i}", (x, YB - 0.2, 0.5 * (WIN_Z0 + WIN_Z1)), (0.45, 0.4, WIN_Z1 - WIN_Z0 + 0.1), M["frames"])

ZF = WIN_Z0            # floor (tank top)
ZM = 3.0               # fire main height
YM = -6.2              # fire main depth
YP = -5.2              # pump, strainer and sea chest depth
YH = -3.6              # heat exchangers
YD = -2.2              # discharge header
R_MAIN, R_BR = 0.72, 0.5

# fire main, running fore and aft through both end walls
pipe("fire_main", [(win_x(0.0, YM) - 8.0, YM, ZM), (win_x(1.0, YM) + 8.0, YM, ZM)], R_MAIN)
for u in (0.2, 0.5, 0.8):
    x = win_x(u, YM)
    cylinder(f"main_flange_{u}", (x - 0.12, YM, ZM), (x + 0.12, YM, ZM), R_MAIN * 1.28, M["copper"], seg=40)

# sea chest -> strainer -> pump -> riser (with valve) -> fire main
xsc = win_x(0.885, YP)
box("sea_chest", (xsc, YP, ZF + 0.2), (3.6, 3.0, 1.6), M["dark"])
pipe("suction_riser", [(xsc, YP, ZF + 0.9), (xsc, YP, ZF + 1.6)], R_BR, flanges=False)
cylinder("strainer", (xsc, YP, ZF + 1.5), (xsc, YP, ZF + 3.6), 0.95, M["copper"], seg=48)
cylinder("strainer_cap", (xsc, YP, ZF + 3.6), (xsc, YP, ZF + 4.0), 1.08, M["dark"], seg=48)
xp = win_x(0.72, YP)
pipe("suction", [(xsc - 0.6, YP, ZF + 2.9), (xp + 2.6, YP, ZF + 2.9), (xp + 2.6, YP, ZF + 1.5),
                 (xp + 1.0, YP, ZF + 1.5)], R_BR, fillet=0.9, flanges=False)
box("pump_base", (xp, YP, ZF + 0.25), (3.2, 3.0, 0.5), M["dark"])
cylinder("pump_casing", (xp, YP, ZF + 0.5), (xp, YP, ZF + 2.5), 1.3, M["machine"], seg=48)
cylinder("pump_neck", (xp, YP, ZF + 2.5), (xp, YP, ZF + 3.1), 0.6, M["machine"], seg=32)
cylinder("pump_motor", (xp, YP, ZF + 3.1), (xp, YP, ZF + 5.9), 1.1, M["motor"], seg=48)
cylinder("pump_fan", (xp, YP, ZF + 5.9), (xp, YP, ZF + 6.4), 0.9, M["dark"], seg=32)
xr = win_x(0.585, YP)
pipe("discharge_riser", [(xp - 1.0, YP, ZF + 1.5), (xr, YP, ZF + 1.5), (xr, YP, ZM), (xr, YM + 0.3, ZM)], R_BR, fillet=1.0)
vz = -0.4
cylinder("valve_body", (xr, YP, vz - 0.75), (xr, YP, vz + 0.75), 0.75, M["copper"], seg=40)
cylinder("valve_stem", (xr, YP, vz), (xr, YP - 2.0, vz), 0.12, M["dark"], seg=12)
lathe("valve_wheel", [(0.0, 0.85), (0.16, 0.85), (0.16, 0.66), (0.0, 0.66)], (xr, YP - 2.0, vz), (0, -1, 0), M["dark"], seg=40)

# two heat exchangers fed from the fire main, discharging into a header that runs aft
for i, u0 in enumerate((0.06, 0.31)):
    xa_, xb_ = win_x(u0, YH), win_x(u0 + 0.19, YH)
    zc = ZF + 2.0
    cylinder(f"hx{i}_shell", (xa_ + 0.8, YH, zc), (xb_ - 0.8, YH, zc), 1.3, M["machine"], seg=56)
    for xx, dd in ((xa_ + 0.8, -1), (xb_ - 0.8, 1)):
        lathe(f"hx{i}_head{dd}", [(0.0, 1.42), (0.3, 1.42), (0.36, 1.25), (0.65, 1.12), (0.85, 0.7), (0.92, 0.0)],
              (xx, YH, zc), (dd, 0, 0), M["copper"], seg=56)
    for xx in (xa_ + 2.0, xb_ - 2.0):
        box(f"hx{i}_saddle_{int(xx)}", (xx, YH, ZF + 0.4), (0.6, 2.4, 0.8), M["dark"])
    xin = xb_ - 1.6
    pipe(f"hx{i}_in", [(xin, YM, ZM), (xin, YM, ZF + 4.6), (xin, YH, ZF + 4.6), (xin, YH, zc + 1.2)], R_BR, fillet=0.9)
    xout = xa_ + 1.6
    pipe(f"hx{i}_out", [(xout, YH, zc + 1.2), (xout, YH, ZF + 5.4), (xout, YD, ZF + 5.4)], R_BR, fillet=0.9, flanges=False)
pipe("overboard", [(win_x(0.30, YD), YD, ZF + 5.4), (win_x(0.0, YD) - 8.0, YD, ZF + 5.4)], R_BR)

# sea-chest grating on the hull bottom under the window
tg = xsc / L_WL
gc = hull_point(tg, math.radians(62))
gn = (hull_point(tg, math.radians(62.5)) - hull_point(tg, math.radians(61.5)))
gn = Vector((0, gn.z, -gn.y)).normalized()  # outward normal in the section plane
if gn.y > 0:
    gn = -gn
gu = Vector((1, 0, 0))
gv = gn.cross(gu).normalized()
ring0, ring1 = [], []
for (a_, b_) in ((-1.9, -1.0), (1.9, -1.0), (1.9, 1.0), (-1.9, 1.0)):
    p = gc + gu * a_ + gv * b_
    ring0.append(p - gn * 0.15)
    ring1.append(p + gn * 0.05)
loft("sea_chest_grate", [ring0, ring1], [M["dark"]])
for k in range(7):
    a_ = -1.5 + k * 0.5
    cylinder(f"grate_bar{k}", gc + gu * a_ - gv * 0.9 + gn * 0.07, gc + gu * a_ + gv * 0.9 + gn * 0.07, 0.08, M["shaft"], seg=8)

print(f"[build] geometry in {time.time() - t0:.1f}s, objects: {len(bpy.data.objects)}")

# ================================================================ LIGHTS & WORLD
world = bpy.data.worlds.new("studio")
SCN.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
bg = wn["Background"]
tc = wn.new("ShaderNodeTexCoord")
sep = wn.new("ShaderNodeSeparateXYZ")
wl.new(tc.outputs["Generated"], sep.inputs[0])
mr = wn.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = -1.0
mr.inputs["From Max"].default_value = 1.0
wl.new(sep.outputs["Z"], mr.inputs["Value"])
ramp = wn.new("ShaderNodeValToRGB")
el = ramp.color_ramp.elements
el[0].position, el[0].color = 0.0, (0.12, 0.125, 0.13, 1)
el[1].position, el[1].color = 1.0, (0.95, 0.97, 1.0, 1)
e = el.new(0.5)
e.color = (0.42, 0.44, 0.46, 1)
wl.new(mr.outputs["Result"], ramp.inputs["Fac"])
wl.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.85


def sun(name, frm, strength, angle_deg):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = strength
    ld.angle = math.radians(angle_deg)
    ob = link(bpy.data.objects.new(name, ld))
    d = -Vector(frm).normalized()
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def area(name, loc, look_at, size, power, shape="RECTANGLE", size_y=None, cam_visible=False):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = shape
    ld.size = size
    if size_y:
        ld.size_y = size_y
    ld.energy = power
    ob = link(bpy.data.objects.new(name, ld))
    ob.location = loc
    d = (Vector(look_at) - Vector(loc)).normalized()
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = cam_visible
    ob.visible_glossy = True
    return ob


sun("key", (-0.72, -0.5, 0.52), 3.4, 6.0)
sun("rim", (0.45, 0.65, 0.62), 1.4, 3.0)
sun("under", (-0.2, -0.5, -0.84), 0.35, 20.0)
# softbox behind the camera for highlights on the metals
area("softbox", CAM_POS + Vector((-10, -20, 30)), (40, 0, -3), 70.0, 6.0e4, size_y=40.0)
# kicker on the stern gear so the bronze reads against the dark underbody
area("prop_kicker", (PROP_X - 30.0, -PROP_Y - 26.0, PROP_Z - 9.0), (PROP_X, -PROP_Y, PROP_Z), 14.0, 6.0e3, shape="DISK")
# fill inside the cutaway
mid_x = win_x(0.5, -7.6)
area("cutaway_fill", (mid_x, -7.6, WIN_Z1 - 0.35), (mid_x + 2.0, YB, WIN_Z0), 34.0, 1.2e3, size_y=1.6)

# ================================================================ CAMERA
cam_d = bpy.data.cameras.new("cam")
cam_d.lens = 50.0
cam_d.sensor_fit = "HORIZONTAL"
cam_d.sensor_width = 36.0
cam_d.clip_start = 1.0
cam_d.clip_end = 3000.0
CAM = link(bpy.data.objects.new("cam", cam_d))
CAM.location = CAM_POS
CAM.rotation_euler = (TARGET - CAM_POS).normalized().to_track_quat("-Z", "Y").to_euler()
SCN.camera = CAM

R = SCN.render
R.resolution_x, R.resolution_y = ARGS.width, ARGS.height
R.resolution_percentage = int(ARGS.res)
W_PX = int(ARGS.width * ARGS.res / 100)
H_PX = int(ARGS.height * ARGS.res / 100)


def all_world_verts():
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for ob in SCN.objects:
        if ob.type not in {"MESH", "CURVE"} or ob.hide_render:
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ob.matrix_world
        out.extend(mw @ v.co for v in me.vertices)
        ev.to_mesh_clear()
    return out


def project(p):
    v = world_to_camera_view(SCN, CAM, Vector(p))
    return v.x * W_PX, (1.0 - v.y) * H_PX, v.z


VERTS = all_world_verts()
# fit: ship spans FIT of the frame width, centered
FIT = 0.95
for _ in range(4):
    bpy.context.view_layer.update()
    xs, ys = [], []
    for p in VERTS:
        v = world_to_camera_view(SCN, CAM, p)
        xs.append(v.x)
        ys.append(v.y)
    w = max(xs) - min(xs)
    cam_d.lens *= FIT / w
    bpy.context.view_layer.update()
    xs, ys = [], []
    for p in VERTS:
        v = world_to_camera_view(SCN, CAM, p)
        xs.append(v.x)
        ys.append(v.y)
    cx, cy = 0.5 * (max(xs) + min(xs)), 0.5 * (max(ys) + min(ys))
    cam_d.shift_x += (cx - 0.5)
    cam_d.shift_y += (cy - 0.5) * ARGS.height / ARGS.width
bpy.context.view_layer.update()
print(f"[camera] lens {cam_d.lens:.1f} mm, shift {cam_d.shift_x:.3f} {cam_d.shift_y:.3f}")

# ================================================================ RENDER SETTINGS
SCN.render.engine = "CYCLES"
cy = SCN.cycles
cy.device = "CPU"
cy.samples = ARGS.samples
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.01
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 8
cy.diffuse_bounces = 3
cy.glossy_bounces = 4
cy.transmission_bounces = 4
cy.sample_clamp_indirect = 6.0
cy.caustics_reflective = False
cy.caustics_refractive = False
R.film_transparent = True
R.threads_mode = "AUTO"
R.image_settings.file_format = "PNG"
R.image_settings.color_mode = "RGBA"
R.image_settings.color_depth = "8"
SCN.view_settings.view_transform = "AgX"
SCN.view_settings.exposure = 0.35
SCN.view_settings.gamma = 1.0

if ARGS.lines > 0:
    R.use_freestyle = True
    R.line_thickness_mode = "ABSOLUTE"
    R.line_thickness = ARGS.lines * ARGS.res / 100.0
    vl = SCN.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(120)
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("outline")
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("outline")
    ls.select_by_visibility = True
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    ls.select_material_boundary = False
    ls.linestyle.color = (0.10, 0.12, 0.14)
    ls.linestyle.alpha = 0.55
    ls.linestyle.thickness = 1.0

os.makedirs(ARGS.out, exist_ok=True)
png = os.path.join(ARGS.out, ARGS.png)
R.filepath = png
if ARGS.save_blend:
    bpy.ops.wm.save_as_mainfile(filepath=ARGS.save_blend)

# ================================================================ ANCHORS
def bbox_px(points):
    pp = [project(p) for p in points]
    xs = [p[0] for p in pp]
    ys = [p[1] for p in pp]
    return [round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))]


hub_st = Vector((PROP_X, -PROP_Y, PROP_Z))
# most visible copper pipe: the fire main at the window's middle, on its camera-facing side
fm_mid = Vector((win_x(0.5, YM), YM, ZM))
to_cam = (CAM_POS - fm_mid).normalized()
fm_pt = fm_mid + to_cam * R_MAIN
win_pts = []
me = HULL.data
ii = [m.name for m in me.materials].index(M["interior"].name)
for poly in me.polygons:
    if poly.material_index == ii:
        win_pts.extend(HULL.matrix_world @ me.vertices[k].co for k in poly.vertices)
wl_pt = hull_point(0.5 * X_BOW / L_WL, 0.0)   # starboard waterline at mid-length (inside the window's span)
anchors = {
    "image_size": [W_PX, H_PX],
    "propeller": [round(c) for c in project(hub_st)[:2]],
    "propeller_port": [round(c) for c in project(Vector((PROP_X, PROP_Y, PROP_Z)))[:2]],
    "pipes": [round(c) for c in project(fm_pt)[:2]],
    "pipes_box": bbox_px(win_pts),
    "hull_box": bbox_px(VERTS),
    "waterline_y": round(project(wl_pt)[1]),
    "waterline_ends": [[round(c) for c in project(hull_point(0.0, 0.0))[:2]],
                       [round(c) for c in project(hull_point(1.0, 0.0))[:2]]],
    "notes": "pixels in ship.png, origin top-left; boxes are [x0, y0, x1, y1]; "
             "propeller = starboard hub center; pipes = fire main, camera-facing side; "
             "waterline_y = the design waterline (in the black boot-top band) at mid-length; "
             "waterline_ends = that line at the transom and at the stem.",
}
print("[anchors]", json.dumps(anchors))
with open(os.path.join(ARGS.out, ARGS.anchors), "w") as fh:
    json.dump(anchors, fh, indent=2)

t1 = time.time()
bpy.ops.render.render(write_still=True)
print(f"[render] {W_PX}x{H_PX}, {ARGS.samples} spp, {time.time() - t1:.1f}s -> {png}")
