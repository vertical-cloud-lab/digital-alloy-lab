"""3-D models of the machines, workholding, holders and tools, built from the makers' published dimensions.

None of these are the makers' own CAD: each says so on screen ("approximate"). The numbers and their sources are in
MACHINES, VISES and tooling.HOLDERS; README.md lists the sources. To use a maker's model instead, put its mesh in
the job (`"mesh"` with a path under vendor-cache/) and it replaces the built one.
"""
from __future__ import annotations

import math

import numpy as np
import pyvista as pv

IN = 25.4

# Haas spec pages and flyers, read 2026-12-29 (README: Sources)
MACHINES = {
    "DM-1": dict(kind="mill", name="Haas DM-1 drill/mill", travel=(508, 406, 394), table=(660, 381), table_h=70.0,
                 tslots=dict(n=3, w=16.0, pitch=125.0), nose_to_table=(152.0, 546.0), rapid=(61000, 61000, 61000),
                 tool_change_s=1.4, taper="40 taper (CT or BT)"),
    "VF-4": dict(kind="mill", name="Haas VF-4 vertical mill", travel=(1270, 508, 635), table=(1321, 457), table_h=90.0,
                 tslots=dict(n=5, w=16.0, pitch=80.0), nose_to_table=(107.0, 742.0), rapid=(25400, 25400, 25400),
                 tool_change_s=4.2, taper="40 taper (CT or BT)"),
    "ST-25Y": dict(kind="lathe", name="Haas ST-25Y lathe with Y axis", chuck=254.0, max_cut=(298.0, 572.0),
                   travel=(213.0, 101.6, 572.0), turret="BMT65, 12 stations", rapid=(24000, 12000, 24000),
                   tool_change_s=0.5),
    "bandsaw": dict(kind="saw", name="horizontal bandsaw (make not recorded)", rapid=(1000, 1000, 1000)),
}
VISES = {
    # Kurt DX6 (sold by Haas Tooling as 05-0404HKDX6): jaw 6.0 x 1.735 in, opening 0-9.08 in, 18.258 in long,
    # 4.36 in base to jaw top, 7.391 in wide
    "DX6": dict(name="Kurt DX6 6 in. vise", jaw_w=152.4, jaw_h=44.07, jaw_t=12.0, length=463.75, height=110.74,
                width=187.73, base_t=20.8, max_open=230.6),
}

# colors (one muted scheme; the stock and the active tool carry the eye)
C = dict(table="#5b6470", tslot="#2f353d", casting="#3a3f46", sheet="#c9cdd2", head="#24272b", vise="#3d5a80",
         jaw="#9aa3ad", parallel="#b8bec6", stock="#d9dee4", part="#d9dee4", tool="#c8ccd2", flute="#9da3ab",
         holder="#7d848d", nose="#4a4f57", saw="#c0c6cc", hit="#e5484d", path="#3fb6c8", rapid="#9aa0a6",
         gold="#d29922")


def box(lo, hi):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    c = (lo + hi) / 2
    return pv.Box(bounds=(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])).triangulate()


def revolve(profile, n=72, axis_origin=(0, 0, 0)):
    """surface of revolution of [(r, z), ...] about the Z axis (closed with caps when r starts or ends at 0)"""
    prof = np.asarray(profile, float)
    th = np.linspace(0, 2 * np.pi, n + 1)
    R, T = np.meshgrid(prof[:, 0], th, indexing="ij")
    Z = np.repeat(prof[:, 1][:, None], n + 1, axis=1)
    X = R * np.cos(T) + axis_origin[0]
    Y = R * np.sin(T) + axis_origin[1]
    g = pv.StructuredGrid(X, Y, Z + axis_origin[2])
    return g.extract_surface(algorithm="dataset_surface").triangulate().clean()


def cylinder(r, z0, z1, n=48, x=0.0, y=0.0):
    return revolve([(0, z0), (r, z0), (r, z1), (0, z1)], n=n, axis_origin=(x, y, 0))


# ------------------------------------------------------------------------------------------------ tools
def fluted(r, z0, z1, flutes=3, helix_deg=35.0, depth=0.22, nz=40, nt=96, tip=None):
    """a fluted cutter body from z0 to z1 (tip at z0); `tip` = point half-angle (radians) for drills"""
    zs = np.linspace(z0, z1, nz)
    th = np.linspace(0, 2 * np.pi, nt + 1)
    Zg, Tg = np.meshgrid(zs, th, indexing="ij")
    lead = 2 * np.pi * r / math.tan(math.radians(helix_deg)) if helix_deg > 0 else 1e9
    phase = (Zg - z0) / lead * 2 * np.pi
    s = 0.5 * (1 + np.cos(flutes * (Tg - phase)))           # 1 on the lands, 0 in the flutes
    Rg = r * (1 - depth * (1 - s ** 3))
    if tip is not None:
        Rg = np.minimum(Rg, (Zg - z0) * math.tan(tip) + 1e-3)
    X, Y = Rg * np.cos(Tg), Rg * np.sin(Tg)
    g = pv.StructuredGrid(X, Y, Zg).extract_surface(algorithm="dataset_surface").triangulate()
    caps = cylinder(r * (1 - depth), z0, z0 + 1e-3, n=nt) if tip is None else None
    return g if caps is None else g.merge(caps)


def tool_mesh(tool: dict):
    """the tool (flutes and shank) with its programmed point at the origin, axis +Z"""
    d, so = tool["d"], tool.get("stickout", 40.0)
    r = d / 2
    shape = tool.get("shape", "endmill")
    if shape == "saw":
        return saw_mesh(tool)
    edge = min(tool.get("edge", so), so)
    if shape in ("drill", "tap"):
        body = fluted(r, 0, edge, flutes=2, helix_deg=30, depth=0.30, tip=math.radians(tool.get("angle", 118) / 2))
    elif shape == "spot":
        body = fluted(r, 0, edge, flutes=2, helix_deg=0.0, depth=0.25, tip=math.radians(tool.get("angle", 90) / 2))
    else:
        body = fluted(r, 0, edge, flutes=tool.get("flutes", 3), helix_deg=35, depth=0.22)
    if so > edge:
        body = body.merge(cylinder(tool.get("shank_d", d) / 2, edge, so))
    return body


def saw_mesh(tool: dict):
    """slitting saw on its arbor: toothed blade (lower face at z 0), collar above, screw head below, arbor body"""
    R, w = tool["d"] / 2, tool["w"]
    teeth = int(tool.get("teeth", 72))
    th = np.linspace(0, 2 * np.pi, teeth * 2 + 1)[:-1]
    rr = np.where(np.arange(len(th)) % 2 == 0, R, R - 1.2)
    pts = np.c_[rr * np.cos(th), rr * np.sin(th), np.zeros(len(th))]
    face = pv.PolyData(pts, faces=np.r_[len(pts), np.arange(len(pts))]).triangulate()
    blade = face.extrude((0, 0, w), capping=True).triangulate()
    collar_h = tool.get("collar_h", 12.0)
    parts = [blade,
             cylinder(tool.get("hub_d", 38.0) / 2, w, w + collar_h),
             cylinder(tool.get("nut_d", 20.0) / 2, -tool.get("nut_h", 6.0), 0.0, n=6),
             cylinder(tool.get("arbor_d", 25.4) / 2, w + collar_h, tool.get("stickout", 70.0))]
    m = parts[0]
    for p in parts[1:]:
        m = m.merge(p)
    return m


def holder_mesh(holder: dict, z0: float):
    """the holder's stack from its nose at z0 up to the gauge line, a CAT40 V-flange, then the spindle nose"""
    prof = []
    z = z0
    for L, dia in holder["stack"]:
        r = dia / 2
        if abs(dia - 63.5) < 0.1:          # the V-flange: two cones for the groove
            prof += [(r - 3, z), (r, z + 2), (r, z + 4), (r - 4, z + L / 2), (r, z + L - 3), (r, z + L)]
        else:
            prof += [(r * 0.96, z), (r, z + 1.0), (r, z + L - 1.0), (r * 0.96, z + L)]
        z += L
    prof = [(0.0, z0)] + prof + [(0.0, z)]
    m = revolve(prof, n=64)
    return m, z


def spindle_mesh(z_gauge: float, machine: str = "DM-1"):
    """spindle nose and the head above it (approximate proportions)"""
    nose = cylinder(60.0, z_gauge, z_gauge + 40.0, n=64)
    keys = box((-35, -8, z_gauge - 4), (-25, 8, z_gauge)).merge(box((25, -8, z_gauge - 4), (35, 8, z_gauge)))
    head = box((-150, -170, z_gauge + 40.0), (150, 190, z_gauge + 520.0))
    return nose.merge(keys), head


# ------------------------------------------------------------------------------------------------ machines
def mill_table(machine: str, z_top: float, center=(0.0, 0.0)):
    """the table (top at z_top) with its T-slots along X, and the saddle under it"""
    M = MACHINES[machine]
    L, W = M["table"]
    T = M["table_h"]
    cx, cy = center
    ts = M["tslots"]
    ys = [(k - (ts["n"] - 1) / 2) * ts["pitch"] + cy for k in range(ts["n"])]
    edges = [cy - W / 2] + sum(([y - ts["w"] / 2, y + ts["w"] / 2] for y in ys), []) + [cy + W / 2]
    top = None
    for k in range(0, len(edges), 2):
        b = box((cx - L / 2, edges[k], z_top - 25), (cx + L / 2, edges[k + 1], z_top))
        top = b if top is None else top.merge(b)
    under = box((cx - L / 2, cy - W / 2, z_top - T), (cx + L / 2, cy + W / 2, z_top - 25))
    slots = None
    for y in ys:      # the slots' wider bottoms, dark
        b = box((cx - L / 2, y - ts["w"], z_top - 25), (cx + L / 2, y + ts["w"], z_top - 24))
        slots = b if slots is None else slots.merge(b)
    saddle = box((cx - L * 0.32, cy - W / 2 - 40, z_top - T - 160), (cx + L * 0.32, cy + W / 2 + 40, z_top - T))
    return dict(table=top.merge(under), tslot=slots, casting=saddle)


def mill_enclosure(z_table: float, center=(0.0, 0.0), machine="DM-1"):
    """the back wall and the chip pan, as a light backdrop"""
    M = MACHINES[machine]
    L, W = M["table"]
    cx, cy = center
    back = box((cx - L, cy + W / 2 + 420, z_table - 400), (cx + L, cy + W / 2 + 430, z_table + 900))
    pan = box((cx - L, cy - W - 200, z_table - 420), (cx + L, cy + W / 2 + 430, z_table - 400))
    column = box((cx - 260, cy + W / 2 + 180, z_table - 400), (cx + 260, cy + W / 2 + 420, z_table + 900))
    return dict(sheet=back.merge(pan), casting=column)


def vise(kind: str, clamp_axis: str, jaw_top: float, faces: tuple, center=(0.0, 0.0)):
    """a vise gripping between `faces` (the two gripped coordinates along `clamp_axis`), jaw tops at jaw_top.
    Returns meshes and the fixture boxes (setup frame) the checks use."""
    V = VISES[kind]
    jaw_h, jaw_w, jaw_t = V["jaw_h"], V["jaw_w"], V["jaw_t"]
    bed = jaw_top - jaw_h
    base_z = jaw_top - V["height"]
    lo_face, hi_face = min(faces), max(faces)
    mid = (lo_face + hi_face) / 2
    # in the vise's own (u along the clamp axis, v across) coordinates
    c_other = center[1] if clamp_axis == "x" else center[0]
    half_w = V["width"] / 2

    def B(u0, u1, v0, v1, z0, z1):
        if clamp_axis == "y":
            return box((v0, u0, z0), (v1, u1, z1))
        return box((u0, v0, z0), (u1, v1, z1))

    def bx(u0, u1, v0, v1, z0, z1):
        if clamp_axis == "y":
            return ((v0, u0, z0), (v1, u1, z1))
        return ((u0, v0, z0), (u1, v1, z1))

    vc = c_other
    fixed_u = hi_face                       # fixed jaw on the + side (back or right)
    body_u0 = lo_face - 230.0
    body_u1 = fixed_u + jaw_t + 70.0
    body = B(body_u0, body_u1, vc - half_w, vc + half_w, base_z, base_z + V["base_t"])
    rails = B(body_u0, body_u1, vc - half_w, vc - half_w + 38, base_z, bed).merge(
        B(body_u0, body_u1, vc + half_w - 38, vc + half_w, base_z, bed))
    fixed_blk = B(fixed_u + jaw_t, fixed_u + jaw_t + 70.0, vc - half_w, vc + half_w, base_z, jaw_top - 2)
    move_blk = B(lo_face - jaw_t - 75.0, lo_face - jaw_t, vc - half_w + 4, vc + half_w - 4, bed - 20, jaw_top - 2)
    jaw_f = B(fixed_u, fixed_u + jaw_t, vc - jaw_w / 2, vc + jaw_w / 2, bed, jaw_top)
    jaw_m = B(lo_face - jaw_t, lo_face, vc - jaw_w / 2, vc + jaw_w / 2, bed, jaw_top)
    screw = None
    if clamp_axis == "y":
        screw = revolve([(0, 0), (16, 0), (16, 120), (0, 120)], n=6)
        screw = screw.rotate_x(90, inplace=False).translate((vc, lo_face - jaw_t - 75.0, base_z + 55), inplace=False)
    else:
        screw = revolve([(0, 0), (16, 0), (16, 120), (0, 120)], n=6)
        screw = screw.rotate_y(-90, inplace=False).translate((lo_face - jaw_t - 75.0, vc, base_z + 55), inplace=False)
    meshes = dict(vise=body.merge(rails).merge(fixed_blk).merge(move_blk).merge(screw), jaw=jaw_f.merge(jaw_m))
    boxes = [("fixed jaw", bx(fixed_u, fixed_u + jaw_t, vc - jaw_w / 2, vc + jaw_w / 2, bed, jaw_top)),
             ("moving jaw", bx(lo_face - jaw_t, lo_face, vc - jaw_w / 2, vc + jaw_w / 2, bed, jaw_top)),
             ("fixed jaw block", bx(fixed_u + jaw_t, fixed_u + jaw_t + 70.0, vc - half_w, vc + half_w, base_z,
                                    jaw_top - 2)),
             ("moving jaw block", bx(lo_face - jaw_t - 75.0, lo_face - jaw_t, vc - half_w + 4, vc + half_w - 4,
                                     bed - 20, jaw_top - 2))]
    return meshes, boxes, base_z, bed


def parallels(clamp_axis: str, faces: tuple, bed: float, top: float, center=(0.0, 0.0), inset=1.0, t=4.0,
              length=150.0):
    lo_face, hi_face = min(faces), max(faces)
    out, boxes = None, []
    for u0, u1 in ((lo_face + inset, lo_face + inset + t), (hi_face - inset - t, hi_face - inset)):
        if clamp_axis == "y":
            lo, hi = (center[0] - length / 2, u0, bed), (center[0] + length / 2, u1, top)
        else:
            lo, hi = (u0, center[1] - length / 2, bed), (u1, center[1] + length / 2, top)
        b = box(lo, hi)
        out = b if out is None else out.merge(b)
        boxes.append(("parallel", (lo, hi)))
    return out, boxes


# ------------------------------------------------------------------------------------------------ the bandsaw
def band_mesh(tool: dict):
    """the band's straight run between its guides (teeth down at z 0), the guide blocks and the arm above"""
    k = tool.get("w", 1.4)
    band = box((-150, -k / 2, 0.0), (150, k / 2, 25.4))
    guides = box((62, -18, -6.0), (96, 18, 70.0)).merge(box((-96, -18, -6.0), (-62, 18, 70.0)))
    arm = box((-170, -40, 70.0), (170, 40, 130.0))
    return band, guides.merge(arm)


def bandsaw_bed(bar_lo, bar_hi, grip_y):
    """the saw's bed under the bar and its vise jaws on the bar's sides, at grip_y (y0, y1)"""
    z0 = bar_lo[2]
    bed = box((bar_lo[0] - 160, grip_y[0] - 120, z0 - 60), (bar_hi[0] + 160, grip_y[1] + 160, z0))
    jaws = box((bar_lo[0] - 30, grip_y[0], z0), (bar_lo[0], grip_y[1], z0 + 70)).merge(
        box((bar_hi[0], grip_y[0], z0), (bar_hi[0] + 30, grip_y[1], z0 + 70)))
    return dict(table=bed, jaw=jaws)


# ------------------------------------------------------------------------------------------------ the lathe
def lathe_chuck(jaw_face_z: float, grip_r: float, chuck_d=254.0):
    """a 10 in. 3-jaw chuck: body behind the jaws' face, three hard jaws gripping at grip_r, the headstock"""
    face = jaw_face_z - 40.0
    body = cylinder(chuck_d / 2, face - 105.0, face, n=72)
    jaws = None
    for k in range(3):
        a = math.radians(90 + 120 * k)
        j = box((grip_r, -14, face), (grip_r + 38, 14, jaw_face_z)).merge(
            box((grip_r + 18, -16, face - 2), (grip_r + 75, 16, face + 22)))
        j = j.rotate_z(math.degrees(a), point=(0, 0, 0), inplace=False)
        jaws = j if jaws is None else jaws.merge(j)
    head = box((-260, -260, face - 600), (260, 260, face - 105))
    return dict(vise=body, jaw=jaws, casting=head)


def lathe_tool_mesh(tool: dict):
    """the tool at C = 0 with its tip at the origin: X radial (toward the turret), Z the spindle axis.
    Returns (tool, holder, turret) meshes."""
    kind = tool.get("kind", "od")
    turret_r = 193.0
    if tool.get("live") == "radial":
        t = tool_mesh(dict(tool, stickout=tool.get("stickout", 40.0)))
        t = t.rotate_y(90, inplace=False)        # +Z -> +X
        hold = cylinder(21.0, 0, 30).merge(cylinder(30.0, 30, 70)).rotate_y(90, inplace=False).translate(
            (tool.get("stickout", 40.0), 0, 0), inplace=False)
        tc = (tool.get("stickout", 40.0) + 70 + turret_r, 0.0, 0.0)
    elif tool.get("live") == "axial" or kind in ("drill", "tap"):
        so = tool.get("stickout", 45.0)
        t = tool_mesh(dict(tool, stickout=so, shape="drill" if kind in ("drill", "tap") else "endmill"))
        hold = cylinder(21.0, so, so + 35).merge(cylinder(30.0, so + 35, so + 70))
        tc = (turret_r - 40.0, 0.0, so + 70 + 40.0)
    elif kind == "id":
        d = tool.get("d", 8.0)
        bar = cylinder(d / 2, 3.0, 90.0).translate((-d / 2, 0, 0), inplace=False)
        tip = box((-d / 2, -1.5, 0), (0.0, 1.5, 6.0))
        t = bar.merge(tip)
        hold = cylinder(20.0, 90.0, 140.0).translate((-d / 2, 0, 0), inplace=False)
        tc = (turret_r - 40.0, 0.0, 180.0)
    else:
        # 55 deg rhombic insert in the XZ plane, nose at the origin, on a 25 x 25 shank going up +X
        s = 11.6
        a = math.radians(55.0)
        lead = math.radians(-3.0)
        p1 = (s * math.sin(lead), s * math.cos(lead))
        p3 = (s * math.sin(lead + a), s * math.cos(lead + a))
        p2 = (p1[0] + p3[0], p1[1] + p3[1])
        pts = np.array([[0, 0, 0], [p1[1], 0, p1[0] + 0.0], [p2[1], 0, p2[0]], [p3[1], 0, p3[0]]], float)
        pts = pts[:, [0, 1, 2]]
        poly = pv.PolyData(pts, faces=[4, 0, 1, 2, 3]).triangulate()
        t = poly.extrude((0, -4.0, 0), capping=True).triangulate().translate((0, 2.0, 0), inplace=False)
        hold = box((6.0, -12.5, 2.0), (130.0, 12.5, 27.0))
        tc = (130.0 + turret_r - 20, 0.0, 14.0)
    n = 12
    th = np.linspace(0, 2 * np.pi, n + 1)
    prof = [(0, -45), (turret_r, -45), (turret_r, 45), (0, 45)]
    tur = revolve(prof, n=n).translate(tc, inplace=False)
    return t, hold, tur
