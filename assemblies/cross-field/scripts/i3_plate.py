"""I3-patient-specific: the KLS Martin IPS mandibular reconstruction plate (Ti, grade B) bridging a segmental
defect of the mandible's angle, with a fibula free flap.

Anchor mesh: the medical-implants field thread's grade B reconstruction (PR 600, ``kls-martin-ips-implants-
mandibular-reconstruction``: 100 x 8 x 2.5 mm, a 120 degree in-plane arc, 2.4 mm holes at 8 mm pitch, from the
510(k) summary K163579's stated ranges). Anatomy: BodyParts3D 4.0 (CC BY 4.0), a reference body, not a patient:
the mandible, the lower and upper teeth and the maxilla. The plate is laid on the lateral surface of the angle and
ramus, fitted to the reference mandible's own outline (a real IPS plate is designed on the patient's CT and follows
the bone exactly; the catalog's flat arc does not). The resected angle segment, the two fibula segments and the
2.0 mm screws are grade D.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import lib
from lib import M

PART_ID = "I3-patient-specific"
TITLE = "KLS Martin IPS patient-specific plate bridging a mandibular angle defect with a fibula flap"
SYSTEM = ("mandible, teeth and maxilla (BodyParts3D, CC BY 4.0): segmental angle resection, two fibula segments, "
          "the IPS plate and 2.0 mm screws")
STL = (f"{lib.FIELD}/medical-implants/kls-martin-ips-implants-mandibular-reconstruction/"
       "kls-martin-ips-implants-mandibular-reconstruction.stl")
R_ARC = 0.100 / (2 * math.pi / 3)        # 100 mm of plate on a 120 degree arc: 47.7 mm
TEETH = [f"FJ{n}" for n in range(1254, 1282)]
SEG = math.radians(32)                    # half-angle of the resected segment about the plate's middle (est.)


def plate_fit():
    """Lay the plate on the reference mandible's angle: returns (plate_M, Rm, C, n, c0), all relative to the
    mandible's mean vertex c0 (the plate mesh maps through plate_M; the arc center C sits on the bone surface)."""
    mand_ref = lib.import_obj(f"{lib.BP3D}/FJ3289.obj", "mand_ref")
    V = np.array([v.co[:] for v in mand_ref.data.vertices])
    c0 = V.mean(axis=0)
    V = V - c0
    side = V[V[:, 0] > 0.55 * V[:, 0].max()]          # the lateral half of one side: body, angle, ramus
    sc = side.mean(axis=0)
    w, vec = np.linalg.eigh(np.cov((side - sc).T))
    n = Vector(vec[:, 0])
    if n.x < 0:
        n = -n
    # in-plane axes: v up (world Z projected), u posterior (+Y projected)
    ev = (Vector((0, 0, 1)) - n * n.z).normalized()
    eu = ev.cross(n).normalized()
    if eu.y < 0:
        eu = -eu
    P = (side - sc)
    pu, pv, pn = P @ np.array(eu), P @ np.array(ev), P @ np.array(n)
    k = np.argmax(pu - pv)                               # gonial corner: most posterior-inferior point
    corner_u, corner_v = pu[k], pv[k]
    inward = Vector((-1, 1)).normalized()
    cu = corner_u + inward.x * (R_ARC + 0.0055)
    cv = corner_v + inward.y * (R_ARC + 0.0055)
    near = (np.hypot(pu - cu, pv - cv) > R_ARC - 0.012) & (np.hypot(pu - cu, pv - cv) < R_ARC + 0.012)
    surf = float(np.percentile(pn[near], 92)) if near.any() else float(pn.max())
    C = Vector(sc) + eu * cu + ev * cv + n * surf        # arc center on the bone surface (relative to c0)
    out = (eu - ev).normalized()                          # plate's middle direction (posterior-inferior)
    Yp, Zp = out, n
    Xp = Yp.cross(Zp).normalized()
    Rm = Matrix((Xp, Yp, Zp)).transposed().to_4x4()
    plate_M = Matrix.Translation(C) @ Rm @ Matrix.Translation((0, R_ARC, 0))
    bpy.data.objects.remove(mand_ref, do_unlink=True)
    return plate_M, Rm, C, n, c0


def build():
    a = lib.Asm(PART_ID, TITLE)
    plate_M, Rm, C, n, c0 = plate_fit()
    shift = Matrix.Translation(Vector(-c0))

    c = a.comp("maxilla", "Maxilla and upper teeth", role="context", explode=(0, 0, 0.05), order=0, grade="B",
               note="BodyParts3D 4.0 (CC BY 4.0)")
    teeth_objs = []
    for fj in ("FJ3269", "FJ3375"):
        ob = lib.import_obj(f"{lib.BP3D}/{fj}.obj", f"maxilla_{fj}", M("bone"), parent=c.root, subdiv=1)
        ob.data.transform(shift)
    for fj in TEETH:
        ob = lib.import_obj(f"{lib.BP3D}/{fj}.obj", f"tooth_{fj}", M("tooth"), parent=c.root)
        ob.data.transform(shift)
        teeth_objs.append(ob)
    zs = sorted(np.mean([v.co.z for v in t.data.vertices]) for t in teeth_objs)
    zcut = (zs[len(zs) // 2 - 1] + zs[len(zs) // 2]) / 2

    c = a.comp("mandible", "Mandible and lower teeth (angle resected)", role="occluder", explode=(0, 0, 0),
               order=1, grade="B", note="BodyParts3D 4.0 (CC BY 4.0); resection planes plausible (D)")
    mand = lib.import_obj(f"{lib.BP3D}/FJ3289.obj", "mandible", M("bone"), parent=c.root, subdiv=1)
    mand.data.transform(shift)
    for t in teeth_objs:
        if np.mean([v.co.z for v in t.data.vertices]) < zcut:
            t.parent = c.root
    # the resected segment: a wedge about the arc center between the two osteotomy planes, kept as a live boolean
    wedge_pts = [(0, 0)]
    for i in range(9):
        th = -SEG + 2 * SEG * i / 8
        wedge_pts.append((0.09 * math.sin(th), 0.09 * math.cos(th)))
    cutter = lib.prism("resection_cutter", wedge_pts, 0.06, None, parent=c.root)
    cutter.matrix_basis = Matrix.Translation(C) @ Rm @ Matrix.Translation((0, 0, -0.045))
    cutter.hide_render = True
    cutter.hide_viewport = True
    cutter["is_cutter"] = 1
    md = mand.modifiers.new("resection", "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.object = cutter
    md.solver = "EXACT"

    c = a.comp("fibula", "Fibula free flap, two segments", role="context", explode=(0, 0, -0.045), order=2,
               grade="D", note="plausible: two osteotomized fibula segments across the defect")
    for j, (t0, t1) in enumerate(((-SEG - 0.05, 0.0), (0.0, SEG + 0.05))):
        p0 = C + Rm.to_3x3() @ Vector((R_ARC * 0.80 * math.sin(t0), R_ARC * 0.80 * math.cos(t0), -0.009))
        p1 = C + Rm.to_3x3() @ Vector((R_ARC * 0.80 * math.sin(t1), R_ARC * 0.80 * math.cos(t1), -0.009))
        d = p1 - p0
        seg = lib.cyl(f"fibula_seg{j}", 0.0068, d.length, M("bone_cut"), loc=p0, parent=c.root, seg=10)
        seg.rotation_euler = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
        md2 = seg.modifiers.new("round", "SUBSURF")
        md2.levels = md2.render_levels = 1

    c = a.comp("screws", "2.0 mm bone screws (8)", role="context", explode=(0, 0, 0), order=3, grade="D")
    holes = [0.0042 + 0.008 * k for k in range(12)]
    for k in (0, 1, 2, 5, 6, 9, 10, 11):
        th = math.radians(150) - holes[k] / R_ARC
        p_local = Vector((R_ARC * math.cos(th), R_ARC * math.sin(th) - R_ARC, 0.0035))
        p = plate_M @ p_local
        scr = lib.cyl(f"screw{k}", 0.001, 0.010, M("ti_anod_blue"), loc=p, parent=c.root, seg=12)
        scr.rotation_euler = Vector((0, 0, 1)).rotation_difference(-n).to_euler()
        lib.cyl(f"screwhead{k}", 0.0019, 0.0012, M("ti_anod_blue"), loc=p - n * 0.0002, parent=c.root, seg=16)
    c.explode = n * 0.05

    c = a.comp("plate", "Printed Ti IPS reconstruction plate (anchor)", role="anchor", explode=(0, 0, 0), order=4,
               grade="B", note="field thread's grade B reconstruction (PR 600); laid on the reference mandible")
    pl = lib.import_stl(STL, "ips_plate", M("ti_cp"), parent=c.root, smooth_angle=30)
    pl.matrix_basis = plate_M
    c.explode = n * 0.035
    return a


SHOTS = {
    "exploded": dict(az=15, el=8, fill=0.9, lens=60, anchor_az=0, anchor_el=20),
    "assembly": dict(az0=-20, az1=30, el0=12, el1=6, lens0=50, lens1=80, end_fill=0.7, end_az=10, end_el=4,
                     ghost_on_arrive=[], ghost_final=["maxilla"], end_orbit=8),
}
