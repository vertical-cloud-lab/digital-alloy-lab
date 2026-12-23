"""Shared 501F-class gas-turbine geometry for E1 (burner in a can combustor) and E2 (row-1 vane in the first stage).

The engine axis is X (flow +X), meters. The row-1 vane ring's flow path is stated in EPRI 1011622 (Table 2-1: hub
and tip diameters 66.61 and 79.70 in; 32 single-vane segments), so the vane ring is grade B for its radii and count
and the vane itself is the grade C rebuild (``assemblies/cross-field/vane``). Everything else (16 cans, transition
ducts, casings, blades, disc) is grade D: plausible shapes sized to that flow path.
"""
import math

import bpy
from mathutils import Matrix, Vector

import lib
from lib import M

IN = 0.0254
R_HUB = 66.61 / 2 * IN          # 0.846 m (EPRI 1011622 Table 2-1)
R_TIP = 79.70 / 2 * IN          # 1.012 m
R_MEAN = (R_HUB + R_TIP) / 2
N_VANES = 32                    # EPRI 1011622 sec. 1
N_CANS = 16                     # est.: 501F class, two vanes per transition duct
N_BLADES = 72                   # est.
X_BLADE = 0.20                  # est.: row-1 blade leading edge, m downstream of the vane leading edge
R_CAN = 1.30                    # est.: can axis radius
CAN_R = 0.155                   # est.: basket (liner) radius
X_HEAD = -1.45                  # est.: burner face
X_CAN_EXIT = -0.80              # est.: basket exit, start of the transition duct
CUT0, CUT1 = math.radians(32), math.radians(168)      # sector left open toward the camera (-Y side; angles about X from +Z)


def vane_mesh(name="vane_src"):
    """The grade C vane, mm -> m, engine axis moved to the origin (the STL has it at Z = -R_mean)."""
    ob = lib.import_stl(lib.VANE_STL, name, M("ni_superalloy"), scale=0.001, smooth_angle=35)
    ob.data.transform(Matrix.Translation((0, 0, R_MEAN)))
    return ob


def ang_vec(phi, r, x=0.0):
    """Point at angle phi about the X axis (phi = 0 is +Z, positive toward -Y) and radius r."""
    return Vector((x, -r * math.sin(phi), r * math.cos(phi)))


def in_cut(phi):
    a = phi % (2 * math.pi)
    return CUT0 < a < CUT1


def ring(name, r_in, r_out, x0, x1, mat, parent, seg=96, cut=True):
    """Ring about the engine axis, with the camera-side sector left open."""
    if cut:
        span = 2 * math.pi - (CUT1 - CUT0)
        ob = lib.lathe(name, [(r_in, x0), (r_out, x0), (r_out, x1), (r_in, x1), (r_in, x0)], mat, seg=seg,
                       angle=span, parent=parent)
        # lathe revolves about local Z from local +X; with Ry(90) local Z is world +X and lathe angle a is phi + pi,
        # so start the revolution at CUT1 (rotation about local Z first: mode ZYX gives Ry * Rz)
        ob.rotation_mode = "ZYX"
        ob.rotation_euler = (0, math.radians(90), CUT1 + math.pi)
        return ob
    ob = lib.lathe(name, [(r_in, x0), (r_out, x0), (r_out, x1), (r_in, x1), (r_in, x0)], mat, seg=seg, parent=parent)
    ob.rotation_euler = (0, math.radians(90), 0)
    return ob


def blade_mesh(name, mat):
    """A plain row-1 blade (D): cambered slab with a platform and a fir-tree block, radial along +Z at R_HUB."""
    root = lib.empty(name)
    ch, span = 0.11, R_TIP - R_HUB - 0.004
    pts = []
    for i in range(13):
        t = i / 12
        x = ch * t
        y = 0.05 * math.sin(math.pi * t) - 0.06 * t
        pts.append((x, y + 0.012 * math.sin(math.pi * t)))
    for i in range(12, -1, -1):
        t = i / 12
        x = ch * t
        y = 0.05 * math.sin(math.pi * t) - 0.06 * t
        pts.append((x, y - 0.010 * math.sin(math.pi * t) - 0.002))
    foil = lib.prism(name + "_foil", pts[:-1], span, mat, loc=(0, 0, R_HUB), parent=root)
    lib.box(name + "_plat", (0.13, 0.075, 0.012), mat, loc=(ch / 2, -0.005, R_HUB - 0.006), parent=root)
    lib.box(name + "_root", (0.10, 0.03, 0.07), mat, loc=(ch / 2, -0.005, R_HUB - 0.047), parent=root)
    return root, foil


def transition_duct(name, mat, parent, phi, x0=X_CAN_EXIT, x1=-0.035, n=10, seg=40):
    """Lofted duct from the round basket exit (radius CAN_R about the can axis at R_CAN) to an annular sector at the
    vane inlet (R_HUB..R_TIP, 360/N_CANS degrees wide), as rings of points blended from circle to sector."""
    half = math.pi / N_CANS * 0.97
    rings = []
    for k in range(n + 1):
        t = k / n
        s = t * t * (3 - 2 * t)
        x = x0 + (x1 - x0) * t
        pts = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            # circle about the can axis
            cy, cz = CAN_R * math.cos(a), R_CAN + CAN_R * math.sin(a)
            # sector boundary point at the same parameter (rounded rectangle in angle-radius)
            u = math.cos(a)
            v = math.sin(a)
            m = max(abs(u), abs(v))
            u, v = u / m, v / m
            ang = -u * half
            rr = R_MEAN + v * (R_TIP - R_HUB) / 2 * 0.98
            sy, sz = -rr * math.sin(ang), rr * math.cos(ang)
            pts.append((x, cy * (1 - s) + sy * s, cz * (1 - s) + sz * s))
        rings.append(pts)
    verts = [p for r in rings for p in r]
    faces = []
    for k in range(n):
        for j in range(seg):
            a, b = k * seg + j, k * seg + (j + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    ob = lib.mesh_obj(name, verts, faces, mat, smooth_angle=50, parent=parent)
    md = ob.modifiers.new("thick", "SOLIDIFY")
    md.thickness = 0.006
    ob.rotation_euler = (phi, 0, 0)
    return ob


def can(name, mat_liner, mat_sleeve, parent, phi, with_sleeve=True):
    """One can: basket (liner) with dilution holes suggested by rings, a flow sleeve, along the can axis."""
    root = lib.empty(name, parent=parent)
    root.rotation_euler = (phi, 0, 0)
    L = X_CAN_EXIT - X_HEAD
    liner = lib.tube(name + "_liner", CAN_R + 0.004, CAN_R, L, mat_liner, loc=(X_HEAD, 0, R_CAN),
                     rot=(0, math.radians(90), 0), parent=root, seg=48)
    for k in range(5):
        lib.torus(name + f"_rib{k}", CAN_R + 0.006, 0.003, mat_liner, loc=(X_HEAD + 0.08 + k * 0.11, 0, R_CAN),
                  rot=(0, math.radians(90), 0), parent=root, seg=48, rseg=6)
    parts = [liner]
    if with_sleeve:
        parts.append(lib.tube(name + "_sleeve", CAN_R + 0.045, CAN_R + 0.040, L * 0.85, mat_sleeve,
                              loc=(X_HEAD + 0.06, 0, R_CAN), rot=(0, math.radians(90), 0), parent=root, seg=48))
    return root, parts
