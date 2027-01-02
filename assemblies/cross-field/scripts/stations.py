"""Test stations for the six cross-field anchors (issue 637). ``tests.py`` keeps PR 598's stations (CT, pressure,
flow, cut-up, rig, load frame) and adds these.

Most stations are a few primitives sized to the part (``s.u`` is the part's bounding radius in meters), so the part
fills the frame however small it is. The true-scale stations (gas turbine, plant, reactor, pool, HFIR) are drawn in
meters around the part and open on a wide shot that pushes in. All grade D: they show what the test does, not a
particular lab's rig. ``s.mn``, ``s.mx`` and ``s.c`` are the part mesh's own bounds and center (m, before
centering); a station that sets ``s.center_at`` puts the part's center there instead of standing it on ``s.mount``.
"""
import math
import random

import bpy
from mathutils import Euler, Matrix, Vector

import lib
from lib import M


def ghost(objs):
    for o in objs:
        o["ghost"] = 1.0
    return objs


def noocc(objs):
    for o in objs:
        o["no_occlude"] = 1
    return objs


def key_socket(sock, value, frame):
    sock.default_value = value
    sock.keyframe_insert("default_value", frame=frame)


def flame(name, length, r0, r1, color, strength):
    ob = lib.cyl(name, r0, length, lib.emissive(name, color, strength, alpha_edge=True), r2=r1, seg=32)
    noocc([ob])
    return ob


def flicker(ob, f0, f1, base=(1, 1, 1), seed=1):
    rnd = random.Random(seed)
    ob.scale = (0.001, 0.001, 0.001)
    ob.keyframe_insert("scale", frame=f0)
    for f in range(f0 + 3, f1 - 1, 2):
        k = 0.85 + 0.3 * rnd.random()
        ob.scale = (base[0] * (0.9 + 0.2 * rnd.random()), base[1] * (0.9 + 0.2 * rnd.random()), base[2] * k)
        ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001, 0.001, 0.001)
    ob.keyframe_insert("scale", frame=f1)


def gap_tube(name, ro, ri, z0, z1, mat, gap_deg=120, axis="z", toward=(0, -1, 0), parent=None, seg=64):
    """A tube from z0 to z1 along ``axis`` ("z", or "x") with a ``gap_deg`` sector cut away, centered on ``toward``
    (the camera's side), so the camera sees in without ghosting the whole shell."""
    gap = math.radians(gap_deg)
    ob = lib.lathe(name, [(ri, z0), (ro, z0), (ro, z1), (ri, z1), (ri, z0)], mat, seg, parent=parent,
                   angle=2 * math.pi - gap)
    tx, ty, tz = toward
    if axis == "z":
        ob.rotation_euler = (0, 0, math.atan2(ty, tx) + gap / 2)
    else:
        # local Z -> world X (Ry 90), and local angle b -> world (0, sin b, -cos b)
        ob.rotation_mode = "ZYX"
        ob.rotation_euler = (0, math.radians(90), math.atan2(ty, -tz) + gap / 2)
    return ob


def key_hide(objs, frames_hidden):
    """frames_hidden: [(frame, hidden)] keys for hide_render."""
    for o in objs:
        for fr, h in frames_hidden:
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=fr)


def loadframe_body(s, prefix, height=5.0, width=2.6):
    """Base, two columns, a crosshead and the actuator: the frame around a fixture (no ram). Sizes in part radii."""
    u = s.u
    W = width * u
    s.add(lib.box(f"{prefix}_base", (W + 0.8 * u, 1.6 * u, 0.5 * u), M("paint_gray"), loc=(0, 0, -0.25 * u),
                  bevel=0.03 * u))
    for sx in (-1, 1):
        s.add(lib.cyl(f"{prefix}_column{sx}", 0.13 * u, height * u, M("steel"), loc=(sx * W / 2, 0, -0.1 * u)))
    s.add(lib.box(f"{prefix}_crosshead", (W + 0.6 * u, 1.0 * u, 0.5 * u), M("paint_gray"),
                  loc=(0, 0, (height - 0.4) * u), bevel=0.03 * u))
    s.add(lib.box(f"{prefix}_actuator", (0.6 * u, 0.6 * u, 1.2 * u), M("paint_blue"), loc=(0, 0, (height + 0.4) * u)))


# ------------------------------------------------------------------------------------------- hot gas path

def st_hprig(s):
    """High-pressure single-burner rig (E1-T06): the burner fires into a quartz liner inside a thick steel vessel at
    engine pressure and preheat; the vessel is cut open on the camera's side."""
    u = s.u
    s.add(lib.box("hp_floor", (8.0 * u, 3.8 * u, 0.2 * u), M("paint_gray"), loc=(2.2 * u, 0, -2.05 * u)))
    for k, x in enumerate((0.0, 4.4 * u)):
        s.add(lib.box(f"hp_saddle{k}", (0.6 * u, 2.2 * u, 0.7 * u), M("paint_yellow"), loc=(x, 0, -1.6 * u)))
    toward = (0, -0.94, 0.34)
    s.add(gap_tube("hp_vessel", 1.35 * u, 1.10 * u, -1.0 * u, 5.6 * u, M("steel"), 130, "x", toward))
    for k, x in enumerate((-1.0 * u, 5.35 * u)):
        s.add(gap_tube(f"hp_flange{k}", 1.65 * u, 1.10 * u, x, x + 0.25 * u, M("steel"), 130, "x", toward))
    ghost([s.add(lib.tube("hp_liner", 0.78 * u, 0.72 * u, 4.2 * u, M("quartz"), loc=(0.35 * u, 0, 0),
                          rot=(0, math.radians(90), 0)))])
    s.add(lib.pipe("hp_air", [(-2.6 * u, 0.6 * u, -0.2 * u), (-1.8 * u, 0.6 * u, -0.2 * u),
                              (-1.4 * u, 0.4 * u, 0.0)], 0.22 * u, M("steel")))
    s.add(lib.pipe("hp_h2", [(-2.4 * u, -0.5 * u, 1.6 * u), (-1.2 * u, -0.2 * u, 1.6 * u), (-0.9 * u, 0, 0.6 * u)],
                   0.05 * u, M("paint_yellow")))
    s.add(lib.cyl("hp_gauge", 0.3 * u, 0.06 * u, M("steel"), loc=(2.0 * u, -0.4 * u, 1.55 * u)))
    fl = s.add(flame("hp_flame", 3.6 * u, 0.28 * u, 0.7 * u, (1.0, 0.55, 0.25), 5.0))
    fl.rotation_euler = (0, math.radians(90), 0)
    fl.location = (0.1 * u, 0, 0)
    hz = (s.mx.z - s.mn.z) / 2
    s.pose = Euler((0, math.radians(90), 0))      # burner axis (+Z, tip up in its own file) along +X
    s.center_at = Vector((-hz + 0.04 * u, 0, 0))
    s.cam = dict(az=-72, el=16, fill=0.85, tx=1.4 * u)

    def anim(f0, f1, part_local, st):
        flicker(fl, f0 + 4, f1 - 1, seed=17)
    s.anim = anim


# the 501F-class engine around E1's can and E2's vane ring (gt.py's stage-1 numbers; the rest plausible, grade D)
ENGINE_PROFILE = [(1.95, -9.0), (1.55, -8.2), (1.10, -4.0), (1.75, -3.3), (1.75, -0.6), (1.25, -0.25),
                  (1.30, 0.6), (1.60, 2.4), (1.80, 2.6), (1.95, 5.0)]
AXIS_H = 2.3          # engine centerline above the floor (m)


def st_gtengine(s, pid, field=False):
    """Engine test (E1-T08, E2-T06) or field validation with a borescope (E1-T10, E2-T07): the part at its true place
    in a 501F-class engine cut open toward the camera; the wide shot shows the whole engine, then pushes in."""
    import gt
    H = AXIS_H
    phi_gap = math.radians(55)
    toward = (0, -math.sin(phi_gap), math.cos(phi_gap))
    prof_o = [(r + 0.035, x) for r, x in ENGINE_PROFILE]
    prof_i = [(r, x) for r, x in reversed(ENGINE_PROFILE)]
    case = lib.lathe("eng_case", prof_o + prof_i + [prof_o[0]], M("paint_white"), 96, angle=2 * math.pi - math.radians(150))
    case.rotation_mode = "ZYX"
    case.rotation_euler = (0, math.radians(90), math.atan2(toward[1], -toward[2]) + math.radians(75))
    case.location = (0, 0, H)
    s.add(case)
    X = (0, math.radians(90), 0)
    s.add(lib.cyl("eng_shaft", 0.32, 13.0, M("steel"), loc=(-8.6, 0, H), rot=X))
    s.add(lib.lathe("eng_compressor", [(0, -8.4), (0.55, -8.4), (0.80, -4.2), (0, -4.2)], M("ti64"), 64,
                    loc=(0, 0, H), rot=X))
    for k, x in enumerate([-8.1 + 0.46 * i for i in range(9)]):
        r_hub = 0.55 + (0.80 - 0.55) * (x + 8.4) / 4.2
        r_tip = 1.50 - 0.40 * (x + 8.2) / 4.2
        s.add(lib.tube(f"eng_crow{k}", r_tip, r_hub, 0.08, M("ti64"), loc=(x, 0, H), rot=X, seg=64))
    for k, x in enumerate((gt.X_BLADE, 0.85, 1.55, 2.15)):
        s.add(lib.cyl(f"eng_disc{k}", 0.80, 0.16, M("in718"), loc=(x, 0, H), rot=X))
        s.add(lib.tube(f"eng_blades{k}", gt.R_TIP + 0.1 * k, gt.R_HUB - 0.02, 0.10, M("in718"), loc=(x + 0.03, 0, H),
                       rot=X, seg=72))
    # 16 cans and their transition ducts (simplified to straight tubes)
    cans = []
    for k in range(gt.N_CANS):
        phi = 2 * math.pi * k / gt.N_CANS
        p = gt.ang_vec(phi, gt.R_CAN, gt.X_HEAD)
        q = gt.ang_vec(phi, gt.R_MEAN, gt.X_CAN_EXIT + 0.55)
        d = (Vector(q) - Vector(p))
        liner = lib.cyl(f"eng_can{k}", gt.CAN_R, d.length, M("hastx"), loc=(p[0], p[1], p[2] + H), seg=32)
        liner.rotation_euler = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
        s.add(liner)
        cans.append(liner)
    # the cans on the camera's side of the top (where both anchors sit) are ghosted
    ghost([c for k, c in enumerate(cans) if (360 * k / gt.N_CANS) % 360 <= 70])
    if pid == "E1-h2-burner":
        s.add(lib.tube("eng_vane_ring", gt.R_TIP, gt.R_HUB, 0.15, M("ni_superalloy"), loc=(0, 0, H), rot=X, seg=96))
        hz = (s.mx.z - s.mn.z) / 2
        s.pose = Euler((0, math.radians(90), 0))
        s.center_at = Vector((gt.X_HEAD - hz + 0.01, 0, H + gt.R_CAN))
        s.ctx = 0.13
    else:
        # the vane ring: 31 linked copies of the anchor's own mesh, the anchor itself at the top (phi = 0)
        A = Vector((0, 0, H))
        off = s.c + Vector((0, 0, gt.R_MEAN))
        s.ring_copies = []
        for k in range(1, gt.N_VANES):
            th = 2 * math.pi * k / gt.N_VANES
            if 0 < math.degrees(th) <= 60:
                continue          # the camera-side neighbors are left out, as in the cut sector of the E2 scene
            s.ring_copies.append((Vector(A + Matrix.Rotation(th, 3, "X") @ off), th))
        s.center_at = A + off
        s.ctx = 0.55
    s.add(lib.box("eng_floor", (16.0, 7.0, 0.1), M("concrete"), loc=(-2.0, 0, -0.05)))
    for k, x in enumerate((-7.0, -1.5, 3.8)):
        s.add(lib.box(f"eng_pedestal{k}", (0.6, 1.8, H - 1.6), M("paint_yellow"), loc=(x, 0, (H - 1.6) / 2)))
    if field:
        s.add(lib.box("plant_generator", (4.5, 3.2, 3.2), M("paint_green"), loc=(-12.0, 0, 1.6)))
        s.add(lib.cyl("plant_coupling", 0.35, 1.6, M("steel"), loc=(-9.8, 0, H), rot=X))
        s.add(lib.box("plant_wall", (22.0, 0.3, 9.0), M("concrete"), loc=(-4.0, 4.5, 4.5)))
        s.add(lib.box("plant_stack", (3.0, 3.0, 8.0), M("paint_gray"), loc=(6.6, 0, 4.0)))
        # borescope: a cart beside the engine; the probe goes up over the case and down through a port behind and
        # above the part, out of the camera's line of sight
        tip = s.center_at + (Vector((0.06, 0.07, 0.09)) if pid == "E1-h2-burner" else Vector((0.12, 0.18, 0.22)))
        s.add(lib.box("bs_cart", (0.8, 0.6, 1.0), M("paint_dark"), loc=(-0.6, -3.0, 0.5)))
        s.add(lib.box("bs_screen", (0.6, 0.04, 0.4), lib.emissive("bs_screen", (0.85, 0.65, 0.40), 1.2),
                      loc=(-0.6, -3.32, 1.3)))
        probe = s.add(lib.pipe("bs_probe", [(-0.6, -2.8, 1.0), (-0.6, -2.4, H + 2.4), (tip.x, tip.y, tip.z + 1.2),
                                            (tip.x, tip.y, tip.z + 0.3), tuple(tip)], 0.006, M("paint_dark")))
        noocc([probe])
        lamp = s.add(lib.cyl("bs_light", 0.008, 0.012, lib.emissive("bs_light", (1.0, 0.95, 0.85), 4.0), loc=tuple(tip)))
        noocc([lamp])
    xs = [-9.2 if not field else -14.5, 5.2 if not field else 8.2]
    s.wide_pts = [Vector((x, y, z)) for x in xs for y in (-2.2, 2.2) for z in (0.0, H + 2.0)]
    s.dwell = 50
    s.true_scale = True
    s.cam = dict(az=-68, el=18, fill=0.85)

    def anim(f0, f1, part_local, st):
        pass
    s.anim = anim


def st_thermography(s):
    """Water flow test of the cooling circuit, then hot-air thermography (E2-T03): the vane on a flow plenum, an IR
    camera on a tripod, and the false-color image on the monitor warming as hot air pulses through."""
    u = s.u
    s.add(lib.box("tg_bench", (5.0 * u, 3.0 * u, 0.2 * u), M("paint_gray"), loc=(0, 0, -0.1 * u)))
    s.add(lib.box("tg_plenum", (1.3 * u, 1.1 * u, 0.5 * u), M("steel"), loc=(0, 0, 0.25 * u), bevel=0.02 * u))
    s.add(lib.pipe("tg_hose", [(0.5 * u, 0.4 * u, 0.25 * u), (1.4 * u, 1.0 * u, 0.1 * u), (2.2 * u, 1.0 * u, 0.3 * u)],
                   0.12 * u, M("rubber")))
    s.add(lib.cyl("tg_heater", 0.35 * u, 0.9 * u, M("paint_blue"), loc=(2.2 * u, 1.0 * u, 0.0)))
    cam_at = Vector((-1.7 * u, -1.7 * u, 1.1 * u))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        foot = cam_at + Vector((0.45 * u * math.cos(a), 0.45 * u * math.sin(a), -1.1 * u))
        s.add(lib.pipe(f"tg_leg{k}", [tuple(foot), tuple(cam_at - Vector((0, 0, 0.1 * u)))], 0.025 * u, M("paint_dark")))
    body = s.add(lib.box("tg_ircam", (0.5 * u, 0.3 * u, 0.3 * u), M("paint_dark"), loc=tuple(cam_at)))
    body.rotation_euler = (0, 0, math.atan2(cam_at.y, cam_at.x) + math.pi)
    s.add(lib.box("tg_monitor", (1.0 * u, 0.06 * u, 0.65 * u), M("paint_dark"), loc=(1.5 * u, -0.9 * u, 1.0 * u)))
    scr = lib.emissive("tg_screen", (0.1, 0.2, 0.9), 1.4)
    s.add(lib.box("tg_screen", (0.9 * u, 0.02 * u, 0.55 * u), scr, loc=(1.5 * u, -0.94 * u, 1.0 * u)))
    s.mount = Vector((0, 0, 0.5 * u))
    s.cam = dict(az=-62, el=20, fill=0.8)
    em = scr.node_tree.nodes["Emission"]

    def anim(f0, f1, part_local, st):
        cols = [(0.1, 0.2, 0.9, 1), (0.9, 0.5, 0.1, 1), (1.0, 0.85, 0.3, 1), (0.9, 0.4, 0.1, 1), (0.1, 0.2, 0.9, 1)]
        for k, col in enumerate(cols):
            key_socket(em.inputs["Color"], col, f0 + int(k * (f1 - f0) / (len(cols) - 1)))
    s.anim = anim


def st_coat(s):
    """Bond coat and thermal barrier coating (E2-T05): the vane turns on a fixture while a plasma gun on a robot arm
    sweeps it."""
    u = s.u
    s.add(lib.box("co_floor", (5.0 * u, 4.0 * u, 0.15 * u), M("paint_gray"), loc=(0, 0.4 * u, -0.075 * u)))
    s.add(lib.box("co_back", (5.0 * u, 0.15 * u, 3.6 * u), M("paint_gray"), loc=(0, 2.4 * u, 1.8 * u)))
    s.add(lib.cyl("co_turntable", 0.7 * u, 0.25 * u, M("steel"), loc=(0, 0, 0)))
    s.add(lib.cyl("co_robot_base", 0.35 * u, 0.6 * u, M("paint_yellow"), loc=(0.4 * u, 1.7 * u, 0)))
    gun = lib.empty("co_gun_pivot", (0.4 * u, 1.7 * u, 0.6 * u))
    s.add(gun)
    lib.box("co_arm", (0.22 * u, 0.22 * u, 1.0 * u), M("paint_yellow"), loc=(0, 0, 0.5 * u), parent=gun)
    lib.box("co_arm2", (0.2 * u, 0.9 * u, 0.2 * u), M("paint_yellow"), loc=(0, -0.45 * u, 1.0 * u), parent=gun)
    lib.cyl("co_gun", 0.09 * u, 0.4 * u, M("copper"), loc=(0, -0.9 * u, 1.0 * u), rot=(math.radians(90), 0, 0),
            parent=gun)
    plume = flame("co_plume", 1.0 * u, 0.06 * u, 0.30 * u, (0.75, 0.85, 1.0), 6.0)
    plume.parent = gun
    plume.location = (0, -1.05 * u, 1.0 * u)
    plume.rotation_euler = (math.radians(90), 0, 0)
    s.props.append(plume)
    s.mount = Vector((0, 0, 0.25 * u))
    s.cam = dict(az=-60, el=18, fill=0.85)

    def anim(f0, f1, part_local, st):
        e = part_local.rotation_euler.copy()
        part_local.keyframe_insert("rotation_euler", frame=f0)
        part_local.rotation_euler = (e.x, e.y, e.z + math.radians(360))
        part_local.keyframe_insert("rotation_euler", frame=f1)
        part_local.rotation_euler = e
        part_local.keyframe_insert("rotation_euler", frame=f1 + 1)
        for fr, z in ((f0, -0.35 * u), ((f0 + f1) // 2, 0.35 * u), (f1, -0.35 * u)):
            gun.location = (0.4 * u, 1.7 * u, 0.6 * u + z)
            gun.keyframe_insert("location", frame=fr)
        flicker(plume, f0 + 2, f1 - 1, seed=23)
    s.anim = anim


# --------------------------------------------------------------------------------------------- spine (F2077)

def st_spine(s, mode):
    """ASTM F2077 on a load frame (I1-T03..T08): the cage between two steel test blocks; axial compression,
    compression-shear (blocks and cage at 45 degrees) or torsion, static or to runout."""
    u = s.u
    loadframe_body(s, "sp", height=6.5, width=3.0)
    hz = (s.mx.z - s.mn.z) / 2
    tilt = math.radians(45) if "shear" in mode else 0.0
    Rt = Matrix.Rotation(tilt, 3, "Y")
    C = Vector((0, 0, 1.9 * u + hz))
    s.add(lib.box("sp_pedestal", (1.0 * u, 1.0 * u, 0.9 * u), M("steel"), loc=(0, 0, 0.45 * u)))
    lower = s.add(lib.box("sp_block_lo", (1.8 * u, 1.3 * u, 0.7 * u), M("steel"), loc=tuple(C + Rt @ Vector((0, 0, -hz - 0.35 * u))),
                          bevel=0.02 * u))
    lower.rotation_euler = (0, tilt, 0)
    ram = lib.empty("sp_ram", tuple(C + Rt @ Vector((0, 0, hz + 0.35 * u))))
    s.add(ram)
    up = lib.box("sp_block_up", (1.8 * u, 1.3 * u, 0.7 * u), M("steel"), loc=(0, 0, 0), parent=ram, bevel=0.02 * u)
    up.rotation_euler = (0, tilt, 0)
    lib.cyl("sp_rod", 0.16 * u, 2.6 * u, M("steel"), loc=(0, 0, 0.3 * u), parent=ram)
    lib.cyl("sp_loadcell", 0.3 * u, 0.35 * u, M("paint_dark"), loc=(0, 0, 2.2 * u), parent=ram)
    if "torsion" in mode:
        lib.box("sp_arm", (1.6 * u, 0.15 * u, 0.15 * u), M("paint_blue"), loc=(0.6 * u, 0, 1.6 * u), parent=ram)
    s.pose = Euler((0, tilt, 0))
    s.center_at = C
    s.cam = dict(az=-58, el=14, fill=0.85)
    s.fit_pts = [Vector((x, y, z)) for x in (-1.7 * u, 1.7 * u) for y in (-0.8 * u, 0.8 * u)
                 for z in (C.z - hz - 1.1 * u, C.z + hz + 1.4 * u)]
    home = ram.location.copy()

    def anim(f0, f1, part_local, st):
        ram.location = home + Vector((0, 0, 1.4 * u))
        ram.keyframe_insert("location", frame=f0)
        ram.location = home
        ram.keyframe_insert("location", frame=f0 + 8)
        if "torsion" in mode:
            for k, f in enumerate(range(f0 + 10, f1 - 4, 2 if "fatigue" in mode else 6)):
                a = math.radians(8 if k % 2 else -8) if "fatigue" in mode else math.radians(12)
                ram.rotation_euler = (0, 0, a)
                ram.keyframe_insert("rotation_euler", frame=f)
            ram.rotation_euler = (0, 0, 0)
            ram.keyframe_insert("rotation_euler", frame=f1 - 2)
            ram.keyframe_insert("rotation_euler", frame=f0 + 8)
        elif "fatigue" in mode:
            for k, f in enumerate(range(f0 + 10, f1 - 4, 2)):
                ram.location = home + Vector((0, 0, (0.04 if k % 2 else -0.015) * u))
                ram.keyframe_insert("location", frame=f)
        else:
            ram.location = home + Vector((0, 0, -0.02 * u))
            ram.keyframe_insert("location", frame=f0 + 16)
            ram.keyframe_insert("location", frame=f1 - 5)
        ram.location = home + Vector((0, 0, 1.4 * u))
        ram.keyframe_insert("location", frame=f1)
    s.anim = anim


def st_foam(s, mode):
    """Subsidence into polyurethane foam blocks (ASTM F2267, I1-T09) or expulsion (push-out) from them (I1-T10)."""
    u = s.u
    loadframe_body(s, "fo", height=6.0, width=3.0)
    hz = (s.mx.z - s.mn.z) / 2
    C = Vector((0, 0, 1.9 * u + hz))
    s.add(lib.box("fo_pedestal", (1.2 * u, 1.2 * u, 0.9 * u), M("steel"), loc=(0, 0, 0.45 * u)))
    s.add(lib.box("fo_block_lo", (2.2 * u, 1.6 * u, 1.0 * u), M("foam"), loc=tuple(C + Vector((0, 0, -hz - 0.5 * u)))))
    ram = lib.empty("fo_ram", tuple(C + Vector((0, 0, hz + 0.5 * u))))
    s.add(ram)
    lib.box("fo_block_up", (2.2 * u, 1.6 * u, 1.0 * u), M("foam"), loc=(0, 0, 0), parent=ram)
    lib.cyl("fo_rod", 0.16 * u, 2.4 * u, M("steel"), loc=(0, 0, 0.5 * u), parent=ram)
    home = ram.location.copy()
    if mode == "pushout":
        push = lib.empty("fo_push", tuple(C + Vector((2.4 * u, 0, 0))))
        s.add(push)
        lib.cyl("fo_pushrod", 0.12 * u, 1.6 * u, M("steel"), loc=(0, 0, 0), rot=(0, math.radians(-90), 0), parent=push)
        lib.box("fo_pushact", (0.9 * u, 0.5 * u, 0.5 * u), M("paint_blue"), loc=(0.45 * u, 0, 0), parent=push)
    s.center_at = C
    s.cam = dict(az=-60, el=16, fill=0.85)
    x1 = 3.6 * u if mode == "pushout" else 1.7 * u
    x0 = -2.2 * u if mode == "pushout" else -1.7 * u
    s.fit_pts = [Vector((x, y, z)) for x in (x0, x1) for y in (-0.9 * u, 0.9 * u)
                 for z in (C.z - hz - 1.1 * u, C.z + hz + 1.4 * u)]

    def anim(f0, f1, part_local, st):
        ram.location = home + Vector((0, 0, 1.2 * u))
        ram.keyframe_insert("location", frame=f0)
        ram.location = home
        ram.keyframe_insert("location", frame=f0 + 8)
        base = part_local.location.copy()
        if mode == "subsidence":
            part_local.keyframe_insert("location", frame=f0 + 8)
            ram.location = home + Vector((0, 0, -0.30 * u))
            ram.keyframe_insert("location", frame=f1 - 4)
            part_local.location = base + Vector((0, 0, -0.15 * u))
            part_local.keyframe_insert("location", frame=f1 - 4)
            ram.location = home + Vector((0, 0, 1.2 * u))
            ram.keyframe_insert("location", frame=f1)
        else:
            ram.keyframe_insert("location", frame=f1)
            p0 = push.location.copy()
            push.keyframe_insert("location", frame=f0 + 9)
            part_local.keyframe_insert("location", frame=f0 + 13)
            push.location = p0 + Vector((-0.9 * u, 0, 0))
            push.keyframe_insert("location", frame=f0 + 13)
            push.location = p0 + Vector((-2.0 * u, 0, 0))
            push.keyframe_insert("location", frame=f1 - 3)
            part_local.location = base + Vector((-1.1 * u, 0, 0))
            part_local.keyframe_insert("location", frame=f1 - 3)
            part_local.location = base
            part_local.keyframe_insert("location", frame=f1 + 1)
        part_local.location = base
        part_local.keyframe_insert("location", frame=f1 + 1)
    s.anim = anim


def st_impaction(s):
    """Impaction (I1-T11): the cage on its inserter, driven by a slide hammer into the gap between two foam blocks."""
    u = s.u
    hz = (s.mx.z - s.mn.z) / 2
    hx = (s.mx.x - s.mn.x) / 2
    s.add(lib.box("im_table", (6.0 * u, 2.6 * u, 0.2 * u), M("paint_gray"), loc=(0.6 * u, 0, -0.1 * u)))
    z0 = 1.2 * u
    s.add(lib.box("im_block_lo", (2.4 * u, 1.8 * u, z0 - hz), M("foam"), loc=(-0.6 * u, 0, (z0 - hz) / 2)))
    s.add(lib.box("im_block_up", (2.4 * u, 1.8 * u, 1.0 * u), M("foam"), loc=(-0.6 * u, 0, z0 + hz + 0.5 * u)))
    s.add(lib.box("im_clamp", (0.3 * u, 2.0 * u, 2.8 * u), M("steel"), loc=(-1.95 * u, 0, 1.3 * u)))
    start = Vector((hx + 0.9 * u, 0, z0))
    ins = lib.empty("im_inserter", tuple(start + Vector((hx, 0, 0))))
    s.add(ins)
    lib.cyl("im_shaft", 0.09 * u, 2.3 * u, M("steel"), loc=(0, 0, 0), rot=(0, math.radians(90), 0), parent=ins)
    lib.box("im_grip", (0.25 * u, 0.6 * u, 0.5 * u), M("steel"), loc=(0.1 * u, 0, 0), parent=ins)
    lib.cyl("im_stop", 0.25 * u, 0.15 * u, M("steel"), loc=(2.15 * u, 0, 0), rot=(0, math.radians(90), 0), parent=ins)
    hammer = lib.cyl("im_hammer", 0.3 * u, 0.5 * u, M("paint_dark"), loc=(1.1 * u, 0, 0), rot=(0, math.radians(90), 0),
                     parent=ins)
    s.center_at = start
    s.cam = dict(az=-62, el=22, fill=0.85)
    s.fit_pts = [Vector((x, y, z)) for x in (-1.9 * u, start.x + hx + 2.4 * u) for y in (-1.0 * u, 1.0 * u)
                 for z in (0.0, z0 + hz + 1.0 * u)]
    i0 = ins.location.copy()

    def anim(f0, f1, part_local, st):
        base = part_local.location.copy()
        step = (start.x - (-0.6 * u)) / 3
        f = f0 + 2
        for k in range(3):
            for fr, hx_ in ((f, 1.1 * u), (f + 3, 1.5 * u), (f + 5, 1.82 * u)):
                hammer.location = (hx_, 0, 0)
                hammer.keyframe_insert("location", frame=fr)
            part_local.location = base + Vector((-step * k, 0, 0))
            part_local.keyframe_insert("location", frame=f + 5)
            ins.location = i0 + Vector((-step * k, 0, 0))
            ins.keyframe_insert("location", frame=f + 5)
            part_local.location = base + Vector((-step * (k + 1), 0, 0))
            part_local.keyframe_insert("location", frame=f + 7)
            ins.location = i0 + Vector((-step * (k + 1), 0, 0))
            ins.keyframe_insert("location", frame=f + 7)
            f += 7
        part_local.keyframe_insert("location", frame=f1)
        part_local.location = base
        part_local.keyframe_insert("location", frame=f1 + 1)
    s.anim = anim


# --------------------------------------------------------------------------------------------- bench work

def st_scope(s, mode):
    """A bench with a digital microscope: dimensional and visual inspection with a micrometer (N2-T02), or the wear
    debris filtered from the three dynamic series counted and sized (I1-T12)."""
    u = s.u
    s.add(lib.box("sc_bench", (5.0 * u, 2.8 * u, 0.2 * u), M("paint_gray"), loc=(0.8 * u, 0, -0.1 * u)))
    s.add(lib.cyl("sc_stage", 0.8 * u, 0.12 * u, M("paint_dark"), loc=(0, 0, 0)))
    s.add(lib.box("sc_base", (1.0 * u, 1.0 * u, 0.25 * u), M("paint_white"), loc=(0, 1.3 * u, 0.12 * u)))
    s.add(lib.cyl("sc_column", 0.12 * u, 2.6 * u, M("steel"), loc=(0, 1.3 * u, 0.2 * u)))
    head = lib.empty("sc_head", (0, 0, 2.2 * u))
    s.add(head)
    lib.box("sc_arm", (0.3 * u, 1.3 * u, 0.3 * u), M("paint_white"), loc=(0, 0.65 * u, 0.25 * u), parent=head)
    lib.cyl("sc_objective", 0.18 * u, 0.6 * u, M("paint_dark"), loc=(0, 0, -0.3 * u), parent=head)
    s.add(lib.box("sc_monitor", (1.3 * u, 0.06 * u, 0.85 * u), M("paint_dark"), loc=(2.3 * u, 0.6 * u, 1.2 * u)))
    s.add(lib.box("sc_screen", (1.2 * u, 0.02 * u, 0.75 * u), lib.emissive("sc_screen", (0.55, 0.62, 0.70), 1.1),
                  loc=(2.3 * u, 0.56 * u, 1.2 * u)))
    if mode == "metrology":
        mic = lib.empty("sc_micrometer", (1.6 * u, -0.7 * u, 0.45 * u))
        s.add(mic)
        lib.torus("sc_mic_frame", 0.5 * u, 0.06 * u, M("paint_blue"), rot=(math.radians(90), 0, 0), parent=mic,
                  arc=math.pi)
        lib.cyl("sc_mic_spindle", 0.05 * u, 1.0 * u, M("steel"), loc=(0.5 * u, 0, 0), rot=(0, 0, 0), parent=mic)
        lib.cyl("sc_mic_thimble", 0.11 * u, 0.6 * u, M("steel"), loc=(0.5 * u, 0, 0.55 * u), parent=mic)
    else:
        s.add(lib.tube("sc_beaker", 0.45 * u, 0.42 * u, 1.0 * u, M("glass"), loc=(-1.4 * u, -0.5 * u, 0)))
        ghost(s.props[-1:])
        s.add(lib.cyl("sc_fluid", 0.41 * u, 0.6 * u, M("water"), loc=(-1.4 * u, -0.5 * u, 0.01 * u)))
        ghost(s.props[-1:])
        s.add(lib.cyl("sc_funnel", 0.45 * u, 0.6 * u, M("glass"), r2=0.08 * u, loc=(-1.4 * u, 0.8 * u, 1.4 * u),
                      rot=(math.radians(180), 0, 0)))
        ghost(s.props[-1:])
        s.add(lib.cyl("sc_filter", 0.5 * u, 0.01 * u, M("paint_white"), loc=(1.0 * u, -0.9 * u, 0.0)))
        rnd = random.Random(5)
        for k in range(14):
            a, r = rnd.random() * 2 * math.pi, 0.4 * u * rnd.random() ** 0.5
            s.add(lib.cyl(f"sc_particle{k}", 0.012 * u, 0.01 * u, M("paint_dark"),
                          loc=(1.0 * u + r * math.cos(a), -0.9 * u + r * math.sin(a), 0.012 * u), seg=6))
    s.mount = Vector((0, 0, 0.12 * u))
    s.cam = dict(az=-58, el=26, fill=0.8)

    def anim(f0, f1, part_local, st):
        e = part_local.rotation_euler.copy()
        part_local.keyframe_insert("rotation_euler", frame=f0 + 2)
        part_local.rotation_euler = (e.x, e.y, e.z + math.radians(90))
        part_local.keyframe_insert("rotation_euler", frame=f1 - 2)
        part_local.rotation_euler = e
        part_local.keyframe_insert("rotation_euler", frame=f1 + 1)
        head.keyframe_insert("location", frame=f0)
        head.location = (0, 0, 1.6 * u)
        head.keyframe_insert("location", frame=f0 + 10)
        head.keyframe_insert("location", frame=f1 - 4)
        head.location = (0, 0, 2.2 * u)
        head.keyframe_insert("location", frame=f1)
    s.anim = anim


def st_scan(s):
    """Optical 3D scan against the CAD (I3-T02): the plate on a turntable under a structured-light scanner's fringes."""
    u = s.u
    s.add(lib.box("sn_bench", (4.6 * u, 3.4 * u, 0.2 * u), M("paint_gray"), loc=(0, 0.4 * u, -0.1 * u)))
    s.add(lib.cyl("sn_turntable", 0.9 * u, 0.12 * u, M("paint_dark"), loc=(0, 0, 0)))
    s.add(lib.cyl("sn_post", 0.08 * u, 2.4 * u, M("steel"), loc=(0, 2.0 * u, 0)))
    head = s.add(lib.box("sn_head", (2.0 * u, 0.35 * u, 0.3 * u), M("paint_dark"), loc=(0, 1.9 * u, 2.2 * u),
                         rot=(math.radians(-38), 0, 0)))
    for k, x in enumerate((-0.8 * u, 0.0, 0.8 * u)):
        lib.cyl(f"sn_lens{k}", 0.1 * u, 0.12 * u, M("steel") if k != 1 else M("paint_blue"), loc=(x, -0.2 * u, 0),
                rot=(math.radians(90), 0, 0), parent=head)
    beam = s.add(lib.cyl("sn_fringes", 0.04 * u, 2.2 * u, lib.emissive("fringes", (0.35, 0.55, 1.0), 0.5, alpha_edge=True),
                         r2=0.75 * u, loc=(0, 1.75 * u, 2.05 * u), seg=32))
    beam.rotation_euler = Vector((0, 0, 1)).rotation_difference(Vector((0, -1.75, -2.05)).normalized()).to_euler()
    noocc([beam])
    s.add(lib.box("sn_monitor", (1.2 * u, 0.06 * u, 0.8 * u), M("paint_dark"), loc=(2.0 * u, 0.9 * u, 1.0 * u)))
    s.add(lib.box("sn_screen", (1.1 * u, 0.02 * u, 0.7 * u), lib.emissive("sn_screen", (0.30, 0.75, 0.45), 1.0),
                  loc=(2.0 * u, 0.86 * u, 1.0 * u)))
    s.mount = Vector((0, 0, 0.12 * u))
    s.cam = dict(az=-70, el=30, fill=0.8)
    s.fit_pts = [Vector((x, y, z)) for x in (-1.4 * u, 2.6 * u) for y in (-1.0 * u, 2.2 * u) for z in (0.0, 2.4 * u)]

    def anim(f0, f1, part_local, st):
        e = part_local.rotation_euler.copy()
        part_local.keyframe_insert("rotation_euler", frame=f0)
        part_local.rotation_euler = (e.x, e.y, e.z + math.radians(300))
        part_local.keyframe_insert("rotation_euler", frame=f1)
        part_local.rotation_euler = e
        part_local.keyframe_insert("rotation_euler", frame=f1 + 1)
        for k, f in enumerate(range(f0, f1, 3)):
            beam.hide_render = (k % 3 == 2)
            beam.keyframe_insert("hide_render", frame=f)
        beam.hide_render = False
        beam.keyframe_insert("hide_render", frame=f1)
    s.anim = anim


def st_fourpoint(s, mode):
    """ASTM F382 four-point bending (I3-T03 static, I3-T04 fatigue): the plate on two support rollers, loaded by two
    rollers on the ram."""
    u = s.u
    loadframe_body(s, "fp", height=5.5, width=3.0)
    span, inner, rr = 0.80 * u, 0.28 * u, 0.07 * u
    s.add(lib.box("fp_lower", (2.4 * u, 1.4 * u, 0.5 * u), M("steel"), loc=(0, 0, 0.25 * u)))
    for sx in (-1, 1):
        s.add(lib.box(f"fp_post{sx}", (0.16 * u, 1.0 * u, 0.4 * u), M("steel"), loc=(sx * span, 0, 0.7 * u)))
        s.add(lib.cyl(f"fp_roll{sx}", rr, 1.3 * u, M("steel"), loc=(sx * span, 0.65 * u, 0.9 * u + rr),
                      rot=(math.radians(90), 0, 0), seg=24))
    z_top = 0.9 * u + 2 * rr
    ram = lib.empty("fp_ram", (0, 0, 3.0 * u))
    s.add(ram)
    lib.box("fp_bar", (1.0 * u, 1.0 * u, 0.18 * u), M("steel"), loc=(0, 0, 0.30 * u), parent=ram)
    for sx in (-1, 1):
        lib.cyl(f"fp_load{sx}", rr, 1.3 * u, M("steel"), loc=(sx * inner, 0.65 * u, rr), rot=(math.radians(90), 0, 0),
                parent=ram, seg=24)
        lib.box(f"fp_lpost{sx}", (0.12 * u, 1.0 * u, 0.16 * u), M("steel"), loc=(sx * inner, 0, 0.2 * u), parent=ram)
    lib.cyl("fp_rod", 0.12 * u, 2.0 * u, M("steel"), loc=(0, 0, 0.38 * u), parent=ram)
    s.mount = Vector((0, 0, z_top))
    s.cam = dict(az=-62, el=18, fill=0.85)
    s.fit_pts = [Vector((x, y, z)) for x in (-1.3 * u, 1.3 * u) for y in (-0.7 * u, 0.7 * u) for z in (0.3 * u, 1.9 * u)]

    def anim(f0, f1, part_local, st):
        top = st.part_top
        ram.location = (0, 0, 3.0 * u)
        ram.keyframe_insert("location", frame=f0)
        ram.location = (0, 0, top)
        ram.keyframe_insert("location", frame=f0 + 8)
        if mode == "fatigue":
            for k, f in enumerate(range(f0 + 10, f1 - 4, 2)):
                ram.location = (0, 0, top + (0.03 if k % 2 else -0.01) * u)
                ram.keyframe_insert("location", frame=f)
        else:
            ram.location = (0, 0, top - 0.02 * u)
            ram.keyframe_insert("location", frame=f0 + 16)
            ram.keyframe_insert("location", frame=f1 - 5)
        ram.location = (0, 0, 3.0 * u)
        ram.keyframe_insert("location", frame=f1)
    s.anim = anim


def st_release(s):
    """Per-patient release (I3-T08): the plate on a printed model of the mandible it was planned on (here the
    BodyParts3D reference, not a patient), its witness coupons beside it."""
    import i3_plate
    u = s.u
    plate_M, Rm, C, n, c0 = i3_plate.plate_fit()
    model = lib.import_obj(f"{lib.BP3D}/FJ3289.obj", "rl_model", M("paint_white"))
    model.data.transform(Matrix.Translation(Vector(-c0)))
    mn, mx = lib.mesh_bounds(model)
    Tm = Vector((0, 0, 0.35 * u - mn.z))
    model.location = Tm
    s.add(model)
    s.add(lib.box("rl_tray", (4.0 * u, 3.6 * u, 0.1 * u), M("paint_blue"), loc=(0.4 * u, 0, -0.05 * u)))
    s.add(lib.box("rl_stand", (1.0 * u, 1.0 * u, 0.35 * u), M("paint_gray"), loc=(0, 0, 0.175 * u)))
    for k in range(4):
        s.add(lib.box(f"rl_coupon{k}", (0.9 * u, 0.12 * u, 0.05 * u), M("ti_cp"),
                      loc=(1.9 * u, -1.0 * u + 0.25 * u * k, 0.03 * u)))
    s.add(lib.box("rl_label", (0.8 * u, 0.5 * u, 0.01 * u), M("paint_white"), loc=(-1.6 * u, -1.1 * u, 0.01 * u)))
    world_plate = Matrix.Translation(Tm) @ plate_M
    s.center_at = world_plate @ s.c
    s.pose = Rm.to_3x3().to_euler()
    away = n.normalized()
    s.cam = dict(az=math.degrees(math.atan2(away.y, away.x)), el=12, fill=0.7)
    s.fit_pts = [Vector(p) for p in lib.bbox_points([model])]

    def anim(f0, f1, part_local, st):
        base = part_local.location.copy()
        part_local.location = base + away * 0.6 * u
        part_local.keyframe_insert("location", frame=f0)
        part_local.location = base
        part_local.keyframe_insert("location", frame=f0 + 10)
        part_local.keyframe_insert("location", frame=f1)
    s.anim = anim


def st_penetrant(s):
    """Dye penetrant and visual inspection, and a witness section at 50x (N1-T03): spray cans, a UV lamp that switches
    on, and a microscope."""
    u = s.u
    s.add(lib.box("dp_bench", (4.4 * u, 2.6 * u, 0.15 * u), M("paint_dark"), loc=(0.4 * u, 0, -0.075 * u)))
    for k, (col, x) in enumerate((("red", -1.7), ("paint_white", -1.4))):
        s.add(lib.cyl(f"dp_can{k}", 0.09 * u, 0.5 * u, M(col), loc=(x * u, 0.9 * u, 0)))
        s.add(lib.cyl(f"dp_nozzle{k}", 0.03 * u, 0.06 * u, M("paint_dark"), loc=(x * u, 0.9 * u, 0.5 * u)))
    lamp_mat = lib.emissive("dp_uv", (0.45, 0.2, 1.0), 0.0)
    s.add(lib.cyl("dp_lamp_post", 0.04 * u, 1.6 * u, M("steel"), loc=(1.3 * u, 0.9 * u, 0)))
    s.add(lib.box("dp_lamp", (0.7 * u, 0.3 * u, 0.12 * u), M("paint_dark"), loc=(0.9 * u, 0.55 * u, 1.55 * u),
                  rot=(math.radians(-30), 0, math.radians(-30))))
    s.add(lib.box("dp_lamp_face", (0.6 * u, 0.24 * u, 0.02 * u), lamp_mat, loc=(0.9 * u, 0.55 * u, 1.48 * u),
                  rot=(math.radians(-30), 0, math.radians(-30))))
    ld = bpy.data.lights.new("dp_uv_light", "AREA")
    ld.color = (0.55, 0.3, 1.0)
    ld.size = 0.6 * u
    ld.energy = 0.0
    lo = bpy.data.objects.new("dp_uv_light", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = s.root
    lo.location = (0.9 * u, 0.5 * u, 1.4 * u)
    lib.look_at(lo, s.root.matrix_world @ Vector((0, 0, 0.2 * u)))
    s.add(lib.cyl("dp_scope", 0.12 * u, 0.6 * u, M("paint_white"), loc=(2.0 * u, -0.5 * u, 0.7 * u)))
    s.add(lib.box("dp_scope_base", (0.5 * u, 0.5 * u, 0.7 * u), M("paint_white"), loc=(2.0 * u, -0.3 * u, 0.35 * u)))
    s.mount = Vector((0, 0, 0))
    s.cam = dict(az=-62, el=26, fill=0.8)
    em = lamp_mat.node_tree.nodes["Emission"]

    def anim(f0, f1, part_local, st):
        key_socket(em.inputs["Strength"], 0.0, f0 + 6)
        key_socket(em.inputs["Strength"], 6.0, f0 + 9)
        key_socket(em.inputs["Strength"], 6.0, f1 - 3)
        key_socket(em.inputs["Strength"], 0.0, f1)
        for fr, e in ((f0 + 6, 0.0), (f0 + 9, 2500 * u * u), (f1 - 3, 2500 * u * u), (f1, 0.0)):
            ld.energy = e
            ld.keyframe_insert("energy", frame=fr)
    s.anim = anim


# ------------------------------------------------------------------------------------------- flow loops (N1)

def st_flowloop(s, mode):
    """The nozzle in a transparent test section of a hydraulic loop: pressure drop (N1-T05), debris capture with
    standard debris (N1-T06), full-assembly flow endurance with the rods above (N1-T07), or the GSI-191 fiber bed
    building under the core inlet (N1-T08)."""
    u = s.u
    hx = (s.mx.x - s.mn.x) / 2
    w = hx + 0.06 * u
    z_top = (6.5 if mode == "fullloop" else 2.6) * u
    z_bot = -1.3 * u
    walls = []
    for k, (x, y, sx, sy) in enumerate(((0, w, 2 * w, 0.03 * u), (0, -w, 2 * w, 0.03 * u),
                                        (w, 0, 0.03 * u, 2 * w), (-w, 0, 0.03 * u, 2 * w))):
        walls.append(s.add(lib.box(f"fl_wall{k}", (sx, sy, z_top - z_bot), M("glass"), loc=(x, y, (z_top + z_bot) / 2))))
    ghost(walls)
    noocc(walls)
    s.add(lib.box("fl_plenum", (2 * w + 0.3 * u, 2 * w + 0.3 * u, 0.5 * u), M("steel"), loc=(0, 0, z_bot - 0.25 * u)))
    s.add(lib.box("fl_head", (2 * w + 0.3 * u, 2 * w + 0.3 * u, 0.4 * u), M("steel"), loc=(0, 0, z_top + 0.2 * u)))
    s.add(lib.pipe("fl_loop", [(0, 0.5 * w, z_top + 0.4 * u), (0, 0.5 * w, z_top + 0.9 * u),
                               (2.8 * u, 1.0 * u, z_top + 0.9 * u), (2.8 * u, 1.0 * u, z_bot - 0.3 * u),
                               (0.9 * u, 0.5 * w, z_bot - 0.3 * u)], 0.22 * u, M("steel")))
    s.add(lib.cyl("fl_pump", 0.5 * u, 0.7 * u, M("paint_blue"), loc=(2.8 * u, 1.0 * u, -0.6 * u)))
    s.add(lib.box("fl_motor", (0.6 * u, 0.6 * u, 0.6 * u), M("paint_blue"), loc=(2.8 * u, 1.9 * u, -0.25 * u)))
    s.add(lib.box("fl_dp", (0.45 * u, 0.3 * u, 0.6 * u), M("paint_white"), loc=(-w - 1.1 * u, -0.6 * u, 0.5 * u)))
    for k, z in enumerate((-0.6 * u, 0.9 * u)):
        s.add(lib.pipe(f"fl_tap{k}", [(-w, 0, z), (-w - 0.6 * u, -0.3 * u, z), (-w - 1.1 * u, -0.6 * u, 0.5 * u)],
                       0.025 * u, M("steel")))
    rnd = random.Random(31)
    parts = []
    water = lib.emissive("fl_water", (0.45, 0.75, 1.0), 2.0)
    for k in range(36):
        p = s.add(lib.cyl(f"fl_bubble{k}", 0.025 * u, 0.12 * u, water, loc=(0, 0, 0), seg=8))
        noocc([p])
        parts.append((p, (rnd.uniform(-0.85, 0.85) * w, rnd.uniform(-0.85, 0.85) * w), rnd.random()))
    debris = []
    if mode in ("debrisloop", "gsi191"):
        for k in range(10):
            mat = M("copper") if k % 2 else M("steel")
            ob = s.add(lib.box(f"fl_debris{k}", (0.03 * u, 0.03 * u, 0.25 * u * (0.5 + rnd.random())), mat))
            ob.rotation_euler = (rnd.random() * 3, rnd.random() * 3, 0)
            debris.append((ob, (rnd.uniform(-0.6, 0.6) * w, rnd.uniform(-0.6, 0.6) * w)))
    bed = None
    if mode == "gsi191":
        bed = s.add(lib.box("fl_fiber_bed", (2 * w - 0.05 * u, 2 * w - 0.05 * u, 0.18 * u), M("foam"),
                            loc=(0, 0, -0.10 * u)))
        bed.scale = (1, 1, 0.01)
    rods_root = None
    if mode == "fullloop":
        import n1_nozzle
        rods_root = lib.empty("fl_rods")
        s.add(rods_root)
        rod_len = z_top - 0.6 * u
        src = lib.cyl("fl_rod_src", n1_nozzle.ROD_R, rod_len, M("zirc"), seg=12)
        src.hide_render = True
        src["is_cutter"] = 1
        gts = set(n1_nozzle.GT) | {n1_nozzle.IT}
        for i in range(17):
            for j in range(17):
                if (i, j) in gts:
                    continue
                lib.instance(src, f"fl_rod{i}_{j}", loc=((i - 8) * n1_nozzle.P, (j - 8) * n1_nozzle.P, 0.55 * u),
                             parent=rods_root)
        for k, z in enumerate((1.6 * u, 4.4 * u)):
            s.add(lib.tube(f"fl_grid{k}", 0.99 * 2 ** 0.5 * hx, 0.95 * 2 ** 0.5 * hx, 0.25 * u, M("in718"),
                           loc=(0, 0, z), seg=4, rot=(0, 0, math.radians(45))))
    s.mount = Vector((0, 0, 0))
    s.cam = dict(az=-58, el=22 if mode != "fullloop" else 16, fill=0.85, tz=(0.6 if mode != "fullloop" else 2.0) * u)

    def anim(f0, f1, part_local, st):
        for p, (x, y), ph in parts:
            span = z_top - z_bot
            za = z_bot + ph * span
            fr_wrap = f0 + int((1 - ph) * (f1 - f0))
            p.location = (x, y, za)
            p.keyframe_insert("location", frame=f0)
            if f0 < fr_wrap < f1:
                p.location = (x, y, z_top)
                p.keyframe_insert("location", frame=fr_wrap)
                p.location = (x, y, z_bot)
                p.keyframe_insert("location", frame=fr_wrap + 1)
            p.location = (x, y, za)
            p.keyframe_insert("location", frame=f1)
            for fc in lib._fcurves(p.animation_data.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        for ob, (x, y) in debris:
            ob.location = (x, y, z_bot + 0.1 * u)
            ob.keyframe_insert("location", frame=f0 + 2)
            ob.location = (x, y, -0.2 * u)
            ob.keyframe_insert("location", frame=f0 + 14)
            ob.keyframe_insert("location", frame=f1)
        if bed is not None:
            bed.scale = (1, 1, 0.01)
            bed.keyframe_insert("scale", frame=f0 + 4)
            bed.scale = (1, 1, 1)
            bed.keyframe_insert("scale", frame=f1 - 4)
        if rods_root is not None:
            for f in range(f0 + 2, f1 - 1, 2):
                rods_root.location = (0.002 * math.sin(f * 1.3), 0.002 * math.cos(f * 1.7), 0)
                rods_root.keyframe_insert("location", frame=f)
    s.anim = anim


# ------------------------------------------------------------------------------------- reactor and pool (N1)

def _assembly_body(name, mat, z0, height, side, parent=None):
    ob = lib.box(name, (side, side, height), mat, loc=(0, 0, z0 + height / 2), parent=parent)
    return ob


def st_reactor(s):
    """Lead use assemblies inserted at a refueling outage (N1-T10): the new assembly, bottom nozzle first, lowered by
    the refueling machine's mast into its place on the lower core plate of a three-loop PWR."""
    import n1_nozzle
    W = n1_nozzle.W_ASM
    z_plate = 1.6
    toward = (0.25, -1, 0)
    s.add(gap_tube("rx_vessel", 2.20, 1.98, 0.0, 8.0, M("steel"), 100, "z", toward))
    s.add(lib.lathe("rx_head", [(0, -0.4), (1.2, -0.3), (1.98, 0.0), (2.20, 0.0), (1.3, -0.52), (0, -0.62)],
                    M("steel"), 64))
    s.add(gap_tube("rx_barrel", 1.82, 1.76, z_plate - 0.4, 6.0, M("ss316"), 100, "z", toward))
    s.add(lib.cyl("rx_core_plate", 1.76, 0.38, M("ss316"), loc=(0, 0, z_plate - 0.38)))
    src = lib.box("rx_fa_src", (W - 0.004, W - 0.004, 4.06), M("zirc"))
    src.data.transform(Matrix.Translation((0, 0, 2.03)))
    src.hide_render = True
    src["is_cutter"] = 1
    slot = (0, -7)
    for i in range(-7, 8):
        for j in range(-7, 8):
            if (i * W) ** 2 + (j * W) ** 2 > 1.52 ** 2 or (i, j) == slot:
                continue
            lib.instance(src, f"rx_fa{i}_{j}", loc=(i * W, j * W, z_plate), parent=s.root)
    sx, sy = slot[0] * W, slot[1] * W
    hz = (s.mx.z - s.mn.z) / 2
    s.center_at = Vector((sx, sy, z_plate + hz))
    lift = 2.2
    mast = lib.empty("rx_mast", (sx, sy, z_plate + 2 * hz))
    s.add(mast)
    # ghosted: the assembly sits on the nozzle and hid its top plate, the filter itself (the station read 0.20 visible)
    ghost([_assembly_body("rx_lua", M("zirc"), 0.0, 3.99, W - 0.004, parent=mast),
           lib.box("rx_top_nozzle", (W, W, 0.09), M("ss316"), loc=(0, 0, 4.03), parent=mast)])
    lib.box("rx_mast_tube", (0.35, 0.35, 5.0), M("paint_white"), loc=(0, 0, 4.1 + 2.5), parent=mast)
    pool = lib.emissive("rx_pool_glow", (0.2, 0.55, 1.0), 0.6)
    s.add(lib.cyl("rx_glow", 1.6, 0.02, pool, loc=(0, 0, z_plate + 0.02)))
    noocc(s.props[-1:])
    s.wide_pts = [Vector((x, y, z)) for x in (-2.4, 2.4) for y in (-2.4, 2.4) for z in (-0.6, 9.0)]
    s.dwell = 50
    s.true_scale = True
    s.ctx = 0.35
    s.cam = dict(az=-72, el=18, fill=0.85)

    def anim(f0, f1, part_local, st):
        base = part_local.location.copy()
        m0 = mast.location.copy()
        part_local.location = base + Vector((0, 0, lift))
        part_local.keyframe_insert("location", frame=f0)
        mast.location = m0 + Vector((0, 0, lift))
        mast.keyframe_insert("location", frame=f0)
        part_local.location = base
        part_local.keyframe_insert("location", frame=f0 + 30)
        part_local.keyframe_insert("location", frame=f1)
        mast.location = m0
        mast.keyframe_insert("location", frame=f0 + 30)
    s.anim = anim


def st_pool(s):
    """Poolside inspection at a refueling outage (N1-T11): the assembly stands in an inspection stand in the spent
    fuel pool while an underwater camera on a pole circles the bottom nozzle."""
    import n1_nozzle
    W = n1_nozzle.W_ASM
    hz = (s.mx.z - s.mn.z) / 2
    z_n = 0.8
    s.add(lib.box("pl_floor", (6.0, 6.0, 0.2), M("concrete"), loc=(0, 1.0, -0.1)))
    s.add(lib.box("pl_wall_back", (6.0, 0.3, 6.5), M("ss316"), loc=(0, 4.0, 3.25)))
    s.add(lib.box("pl_wall_side", (0.3, 6.0, 6.5), M("ss316"), loc=(-3.0, 1.0, 3.25)))
    for k, x in enumerate((-0.3, 0.3)):
        s.add(lib.box(f"pl_stand{k}", (0.06, 0.06, z_n + 4.2), M("ss316"), loc=(x, 0.3, (z_n + 4.2) / 2)))
    s.add(lib.box("pl_stand_back", (0.66, 0.04, 0.5), M("ss316"), loc=(0, 0.3, z_n - 0.2)))
    s.add(lib.box("pl_stand_base", (0.7, 0.7, 0.08), M("ss316"), loc=(0, 0.1, z_n - 0.5)))
    # ghosted, as at the reactor: the assembly above the nozzle hid its top plate
    ghost([s.add(_assembly_body("pl_fa", M("zirc"), z_n + 2 * hz, 3.99, W - 0.004)),
           s.add(lib.box("pl_top_nozzle", (W, W, 0.09), M("ss316"), loc=(0, 0, z_n + 2 * hz + 4.03)))])
    s.center_at = Vector((0, 0, z_n + hz))
    pole = lib.empty("pl_pole_pivot", (0, 0, z_n + hz))
    s.add(pole)
    lib.cyl("pl_pole", 0.02, 5.5, M("steel"), loc=(0, -0.55, 0.0), parent=pole)
    lib.box("pl_cam", (0.10, 0.16, 0.10), M("paint_yellow"), loc=(0, -0.50, 0.0), parent=pole)
    lt = lib.cyl("pl_cam_light", 0.03, 0.01, lib.emissive("pl_light", (1.0, 0.95, 0.85), 6.0), loc=(0, -0.42, 0.0),
                 rot=(math.radians(90), 0, 0), parent=pole)
    noocc([lt])
    glow = lib.emissive("pl_water", (0.15, 0.45, 0.9), 0.35)
    s.add(lib.box("pl_glow", (5.6, 0.02, 6.0), glow, loc=(0, 3.84, 3.2)))
    noocc(s.props[-1:])
    s.wide_pts = [Vector((x, y, z)) for x in (-1.8, 1.8) for y in (-1.0, 1.4) for z in (0.0, z_n + 5.2)]
    s.dwell = 44
    s.true_scale = True
    s.ctx = 0.3
    s.cam = dict(az=-64, el=12, fill=0.85)

    def anim(f0, f1, part_local, st):
        pole.rotation_euler = (0, 0, math.radians(-40))
        pole.keyframe_insert("rotation_euler", frame=f0)
        pole.rotation_euler = (0, 0, math.radians(60))
        pole.keyframe_insert("rotation_euler", frame=f1)
    s.anim = anim


# ------------------------------------------------------------------------------------------- HFIR and hot cell

def st_hfir(s):
    """First irradiation (N2-T09): the capsule goes down HFIR's hydraulic tube to the core midplane in the flux trap
    (dimensions approximate, grade D), and the core's Cherenkov glow comes up."""
    import n2_capsule as n2
    zc = 1.6
    toward = (0.3, -1, 0)
    s.add(gap_tube("hf_vessel", 1.22, 1.18, zc - 1.4, zc + 1.6, M("paint_gray"), 110, "z", toward))
    s.add(gap_tube("hf_reflector", 0.42, 0.24, zc - n2.H_CORE / 2, zc + n2.H_CORE / 2, M("beryllium"), 110, "z", toward))
    s.add(gap_tube("hf_control", 0.232, 0.222, zc - n2.H_CORE / 2, zc + n2.H_CORE / 2, M("in718"), 110, "z", toward))
    s.add(gap_tube("hf_ofe", 0.2172, 0.1503, zc - n2.H_FUEL / 2, zc + n2.H_FUEL / 2, M("fuel_plate"), 110, "z", toward))
    s.add(gap_tube("hf_ife", 0.1346, 0.0714, zc - n2.H_FUEL / 2, zc + n2.H_FUEL / 2, M("fuel_plate"), 110, "z", toward))
    s.add(gap_tube("hf_basket", 0.0635, 0.060, zc - n2.H_CORE / 2, zc + n2.H_CORE / 2, M("alu"), 110, "z", toward))
    glow_mat = lib.emissive("hf_cherenkov", (0.25, 0.5, 1.0), 0.0, alpha_edge=True)
    glow = s.add(gap_tube("hf_glow", 0.215, 0.07, zc - n2.H_FUEL / 2, zc + n2.H_FUEL / 2, glow_mat, 110, "z", toward))
    noocc([glow])
    ht = s.add(lib.tube("hf_hydraulic_tube", 0.0075, 0.0065, 3.0, M("alu"), loc=(0, 0, zc - 0.4), seg=24))
    ghost([ht])
    s.add(lib.box("hf_floor", (4.0, 4.0, 0.1), M("concrete"), loc=(0, 0.6, -0.05)))
    ld = bpy.data.lights.new("hf_lamp", "AREA")
    ld.size, ld.energy, ld.color = 0.3, 12.0, (0.85, 0.92, 1.0)
    lo = bpy.data.objects.new("hf_lamp", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = s.root
    lo.location = (0.25, -0.6, zc + 0.35)
    lib.look_at(lo, Vector((0, 0, zc)))
    s.pose = Euler((0, math.radians(-90), 0))
    s.center_at = Vector((0, 0, zc))
    s.wide_pts = [Vector((x, y, z)) for x in (-1.3, 1.3) for y in (-1.3, 1.3) for z in (zc - 1.5, zc + 1.7)]
    s.dwell = 50
    s.true_scale = True
    s.ctx = 0.12
    s.cam = dict(az=-70, el=20, fill=0.85)
    em = glow_mat.node_tree.nodes["Emission"]

    def anim(f0, f1, part_local, st):
        base = part_local.location.copy()
        part_local.location = base + Vector((0, 0, 1.2))
        part_local.keyframe_insert("location", frame=f0)
        part_local.location = base
        part_local.keyframe_insert("location", frame=f0 + 20)
        part_local.keyframe_insert("location", frame=f1)
        key_socket(em.inputs["Strength"], 0.0, f0 + 20)
        key_socket(em.inputs["Strength"], 1.2, f0 + 30)
        key_socket(em.inputs["Strength"], 1.2, f1 + 1)
        key_socket(em.inputs["Strength"], 0.0, f1 + 4)
    s.anim = anim


def st_hotcell(s):
    """Post-irradiation examination in a hot cell (N2-T10): behind a thick shielding window, manipulators open the
    capsule on a fixture and retrieve the specimens."""
    u = s.u
    s.add(lib.box("hc_floor", (7.0 * u, 5.0 * u, 0.2 * u), M("ss316"), loc=(0, 1.0 * u, -0.1 * u)))
    s.add(lib.box("hc_back", (7.0 * u, 0.6 * u, 5.0 * u), M("concrete"), loc=(0, 3.6 * u, 2.4 * u)))
    for sx in (-1, 1):
        s.add(lib.box(f"hc_side{sx}", (0.6 * u, 5.0 * u, 5.0 * u), M("concrete"), loc=(sx * 3.6 * u, 1.0 * u, 2.4 * u)))
    wy = -1.6 * u
    s.add(lib.box("hc_front_lo", (7.8 * u, 1.2 * u, 0.9 * u), M("concrete"), loc=(0, wy, 0.25 * u)))
    s.add(lib.box("hc_front_hi", (7.8 * u, 1.2 * u, 1.4 * u), M("concrete"), loc=(0, wy, 4.2 * u)))
    for sx in (-1, 1):
        s.add(lib.box(f"hc_front_side{sx}", (2.2 * u, 1.2 * u, 3.0 * u), M("concrete"), loc=(sx * 2.8 * u, wy, 2.2 * u)))
    win = s.add(lib.box("hc_window", (3.4 * u, 1.1 * u, 3.0 * u), M("glass"), loc=(0, wy, 2.2 * u)))
    ghost([win])
    s.add(lib.box("hc_table", (2.6 * u, 1.6 * u, 0.2 * u), M("ss316"), loc=(0, 0.3 * u, 0.6 * u)))
    for sx in (-1, 1):
        s.add(lib.box(f"hc_vblock{sx}", (0.3 * u, 0.6 * u, 0.25 * u), M("steel"), loc=(sx * 0.6 * u, 0, 0.82 * u)))
    arms = []
    for k, sx in enumerate((-1, 1)):
        piv = lib.empty(f"hc_arm{k}", (sx * 1.2 * u, wy, 4.0 * u))
        s.add(piv)
        lib.pipe(f"hc_tube{k}", [(0, 0, 0), (0, 0.9 * u, -0.4 * u), (-sx * 0.3 * u, 1.4 * u, -2.6 * u)], 0.08 * u,
                 M("steel"), parent=piv)
        lib.box(f"hc_tong{k}", (0.08 * u, 0.08 * u, 0.4 * u), M("steel"), loc=(-sx * 0.3 * u, 1.4 * u, -2.8 * u),
                parent=piv)
        arms.append((piv, sx))
    saw = lib.empty("hc_saw", (0, 0, 2.6 * u))
    s.add(saw)
    lib.cyl("hc_blade", 0.45 * u, 0.02 * u, M("steel"), rot=(math.radians(90), 0, 0), parent=saw)
    lib.box("hc_saw_arm", (0.2 * u, 0.2 * u, 1.4 * u), M("paint_yellow"), loc=(0, 0.2 * u, 0.7 * u), parent=saw)
    s.mount = Vector((0, 0, 0.95 * u))
    s.cam = dict(az=-80, el=12, fill=0.75, tz=0.4 * u)
    s.section = True
    s.fit_pts = [Vector((x, y, z)) for x in (-1.4 * u, 1.4 * u) for y in (-0.5 * u, 0.8 * u) for z in (0.5 * u, 1.6 * u)]

    def anim(f0, f1, part_local, st):
        for piv, sx in arms:
            r0 = piv.rotation_euler.copy()
            piv.keyframe_insert("rotation_euler", frame=f0)
            piv.rotation_euler = (math.radians(6), 0, math.radians(-8 * sx))
            piv.keyframe_insert("rotation_euler", frame=f0 + 10)
            piv.rotation_euler = r0
            piv.keyframe_insert("rotation_euler", frame=f1)
        saw.keyframe_insert("location", frame=f0)
        saw.location = (0, 0, 1.0 * u)
        saw.keyframe_insert("location", frame=f0 + 10)
        saw.location = (0, 0, 2.6 * u)
        saw.keyframe_insert("location", frame=f0 + 16)
    s.anim = anim
