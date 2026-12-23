"""I1-interbody-cage: the Stryker Tritanium PL cage (Ti-6Al-4V, grade B) in a lumbar L4-L5 fusion.

Anchor mesh: the medical-implants field thread's grade B reconstruction (PR 600, ``stryker-tritanium-pl-cage``:
28 x 9 x 10 mm, 6 degrees of lordosis, from FDA GUDID records). Anatomy: BodyParts3D 4.0 (Database Center for Life
Science, CC BY 4.0), a reference adult body, not a patient: L3, L4 and L5, the L3-L4 and L5-S1 discs and the
sacrum. The L4-L5 disc is taken out (a discectomy) and two cages go in from behind (posterior lumbar interbody
fusion), held by four pedicle screws and two rods (grade D, plausible sizes).
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import lib
from lib import M

PART_ID = "I1-interbody-cage"
TITLE = "Stryker Tritanium PL cage in an L4-L5 posterior lumbar interbody fusion"
SYSTEM = ("lumbar spine L3 to the sacrum (BodyParts3D, CC BY 4.0): two PL cages in the L4-L5 disc space, four "
          "pedicle screws, two rods")
STL = f"{lib.FIELD}/medical-implants/stryker-tritanium-pl-cage/stryker-tritanium-pl-cage.stl"
OBJ = {"L3": "FJ3162", "L4": "FJ3165", "L5": "FJ3168", "disc34": "FJ3215", "disc45": "FJ3216", "disc5s": "FJ3217",
       "sacrum": "FJ3393"}
LAT = 0.0115          # est.: cage centerline 11.5 mm either side of the midline (bilateral PLIF)


def _verts(ob):
    return np.array([ob.matrix_world @ v.co for v in ob.data.vertices])


def build():
    a = lib.Asm(PART_ID, TITLE)
    # reference frame: the L4-L5 disc's centroid at the origin, its principal axes measured
    tmp = lib.import_obj(f"{lib.BP3D}/{OBJ['disc45']}.obj", "disc45_ref")
    vd = np.array([v.co[:] for v in tmp.data.vertices])
    c0 = vd.mean(axis=0)
    w, vec = np.linalg.eigh(np.cov((vd - c0).T))
    nrm = Vector(vec[:, 0])            # smallest spread: the disc's normal
    if nrm.z < 0:
        nrm = -nrm
    thick = float(np.ptp((vd - c0) @ vec[:, 0]))
    bpy.data.objects.remove(tmp, do_unlink=True)
    shift = Matrix.Translation(Vector(-c0))

    def bone(key, name, mat, comp):
        ob = lib.import_obj(f"{lib.BP3D}/{OBJ[key]}.obj", name, mat, parent=comp.root, subdiv=1)
        ob.data.transform(shift)
        return ob

    c = a.comp("sacrum", "Sacrum and L5-S1 disc", role="context", explode=(0, 0, -0.035), order=0, grade="B",
               note="BodyParts3D 4.0 (CC BY 4.0), reference body")
    bone("sacrum", "sacrum", M("bone"), c)
    bone("disc5s", "disc5s", M("cartilage"), c)
    c = a.comp("L5", "L5 vertebra", role="occluder", explode=(0, 0, -0.02), order=1, grade="B",
               note="BodyParts3D 4.0 (CC BY 4.0)")
    l5 = bone("L5", "L5", M("bone"), c)
    c = a.comp("L4", "L4 vertebra", role="occluder", explode=(0, 0, 0.035), order=2, grade="B",
               note="BodyParts3D 4.0 (CC BY 4.0)")
    l4 = bone("L4", "L4", M("bone"), c)
    c = a.comp("L3", "L3 vertebra and L3-L4 disc", role="context", explode=(0, 0, 0.06), order=3, grade="B",
               note="BodyParts3D 4.0 (CC BY 4.0)")
    bone("L3", "L3", M("bone"), c)
    bone("disc34", "disc34", M("cartilage"), c)

    # cage frame: long axis anterior (-Y), height along the disc normal
    rz = Matrix.Rotation(math.radians(-90), 4, "Z")
    tilt = Vector((0, 0, 1)).rotation_difference(nrm).to_matrix().to_4x4()
    R = tilt @ rz

    def cage(name, x, comp, mat):
        ob = lib.import_stl(STL, name, mat, parent=comp.root, smooth_angle=30)
        ob.matrix_basis = Matrix.Translation(Vector((x, 0.0015, 0))) @ R
        return ob

    c = a.comp("cage_r", "Second PL cage", role="context", explode=(0, 0.05, 0), order=4, grade="B")
    cage("cage_right", -LAT, c, M("ti64"))

    # pedicle screws (6.5 x 45 mm) and rods (5.5 mm), grade D: trajectories from each vertebra's body
    def body_center(ob):
        v = _verts(ob)
        ymin, ymax = v[:, 1].min(), v[:, 1].max()
        body = v[v[:, 1] < ymin + 0.42 * (ymax - ymin)]
        return Vector(body.mean(axis=0)), float(ymin), float(ymax)

    c = a.comp("screws", "Pedicle screws (4) and rods (2)", role="occluder", explode=(0, 0.07, 0), order=5,
               grade="D")
    heads = {}
    for vert, ob in (("L4", l4), ("L5", l5)):
        bc, ymin, ymax = body_center(ob)
        for sx in (-1, 1):
            tip = bc + Vector((sx * 0.007, -0.004, 0))
            head = Vector((sx * 0.026, bc.y + 0.048, bc.z + 0.002))
            d = (tip - head).normalized()
            L = (tip - head).length
            scr = lib.cyl(f"screw_{vert}{sx}", 0.00325, L, M("ti_anod_gold"), loc=head, parent=c.root, seg=16)
            scr.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
            tulip = lib.cyl(f"tulip_{vert}{sx}", 0.0055, 0.012, M("ti64"), loc=head - d * 0.012, parent=c.root, seg=20)
            tulip.rotation_euler = scr.rotation_euler
            heads[(vert, sx)] = head - d * 0.006
    for sx in (-1, 1):
        p4, p5 = heads[("L4", sx)], heads[("L5", sx)]
        dvec = (p4 - p5)
        rod = lib.cyl(f"rod{sx}", 0.00275, dvec.length + 0.012, M("ti_cp"), loc=p5 - dvec.normalized() * 0.006,
                      parent=c.root, seg=16)
        rod.rotation_euler = Vector((0, 0, 1)).rotation_difference(dvec.normalized()).to_euler()

    c = a.comp("cage", "Printed Ti-6Al-4V PL cage (anchor)", role="anchor", explode=(0.03, 0.07, 0.0), order=6,
               grade="B", note=f"field thread's grade B reconstruction (PR 600); disc space {thick * 1000:.1f} mm "
                               "thick across its principal axis in the reference body")
    cage("cage_left", LAT, c, M("ti64"))
    return a


SHOTS = {
    "exploded": dict(az=-25, el=20, fill=0.9, lens=60, anchor_az=-30, anchor_el=25),
    "assembly": dict(az0=-20, az1=40, el0=18, el1=30, lens0=50, lens1=70, end_fill=0.40, end_az=55, end_el=38,
                     ghost_final=["L4", "L3", "screws", "L5"], end_orbit=10),
}
