"""Blender entry point: one part travels through its qualification tests, station by station.

    blender -b -P tests.py -- --part e2_vane --out DIR [--quality draft|preview] [--frames a:b|f1,f2] [--measure]

The order is ``../test_order.csv`` (from thread 3's cross-field test matrix, PR 642; see ``test_order.py``). Every
station is a small set of primitives sized to the part, or drawn at true scale around it (``stations.py``). The part
keeps one mesh for the whole shot, so visibility is measured on it directly. A station's props are shown only while
the part is at or traveling to it. Writes PNG frames, ``timeline.json`` (station frame ranges for captions and
charts) and, with --measure, ``visibility.csv``.

Adapted from PR 598's ``assemblies/scripts/tests.py`` (issue 571); the stations it added for this thread's six parts
are in ``stations.py``.
"""
import argparse
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Euler, Matrix, Vector  # noqa: E402

import lib  # noqa: E402
import stations as stn  # noqa: E402
from lib import M  # noqa: E402
from stations import flame, flicker, ghost, key_socket, noocc  # noqa: E402,F401

DWELL, TRAVEL = 26, 8

FIELD = lib.FIELD
PARTS = {
    "e1_burner": ("E1-h2-burner", f"{FIELD}/energy/stuttgart-am-micro-injector-porous-pilot/"
                  "stuttgart-am-micro-injector-porous-pilot.stl", "in718"),
    "e2_vane": ("E2-cooled-vane", lib.VANE_STL, "ni_superalloy"),
    "i1_cage": ("I1-interbody-cage", f"{FIELD}/medical-implants/stryker-tritanium-pl-cage/stryker-tritanium-pl-cage.stl",
                "ti64"),
    "i3_plate": ("I3-patient-specific", f"{FIELD}/medical-implants/kls-martin-ips-implants-mandibular-reconstruction/"
                 "kls-martin-ips-implants-mandibular-reconstruction.stl", "ti_cp"),
    "n1_nozzle": ("N1-debris-filter", f"{FIELD}/nuclear-fission/westinghouse-am-bottom-nozzle-ambn-farley/"
                  "westinghouse-am-bottom-nozzle-ambn-farley.stl", "in718"),
    "n2_capsule": ("N2-irradiation-capsule", f"{FIELD}/nuclear-fission/ornl-lpbf-316h-hfir-rabbit-irradiation-capsule/"
                   "ornl-lpbf-316h-hfir-rabbit-irradiation-capsule.stl", "ss316"),
}


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--part", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--quality", default="draft")
    p.add_argument("--frames", default=None)
    p.add_argument("--measure", action="store_true")
    p.add_argument("--no-render", action="store_true")
    p.add_argument("--save-blend", action="store_true", help="save the animated scene as <part>-tests.blend in --out")
    return p.parse_args(argv)


class Station:
    def __init__(self, kind, root, u):
        self.kind, self.root, self.u = kind, root, u
        self.mount = Vector((0, 0, 0))     # where the part's lowest point sits (station local)
        self.pose = Euler((0, 0, 0))       # part rotation at this station
        self.cam = dict(az=-60, el=22, fill=0.78)
        self.anim = None                   # f(f0, f1, part_local, station) adds keyframes
        self.props = []

    def add(self, ob):
        ob.parent = self.root
        self.props.append(ob)
        return ob


# --------------------------------------------------------------------------------------------- stations

def st_ct(s, post=False):
    u = s.u
    s.add(lib.box("ct_cabinet", (3.2 * u, 2.4 * u, 0.5 * u), M("paint_gray"), loc=(0, 0, -0.25 * u), bevel=0.02 * u))
    s.add(lib.cyl("ct_turntable", 1.0 * u, 0.15 * u, M("steel"), loc=(0, 0, 0)))
    src = s.add(lib.box("ct_source", (0.9 * u, 0.8 * u, 0.8 * u), M("paint_dark"), loc=(-2.6 * u, 0, 0.9 * u),
                        bevel=0.03 * u))
    s.add(lib.cyl("ct_source_nose", 0.18 * u, 0.4 * u, M("steel"), loc=(-2.15 * u, 0, 0.9 * u),
                  rot=(0, math.radians(90), 0)))
    s.add(lib.box("ct_detector", (0.12 * u, 2.2 * u, 2.0 * u), M("paint_dark"), loc=(2.5 * u, 0, 1.0 * u),
                  bevel=0.02 * u))
    s.add(lib.box("ct_detector_face", (0.01 * u, 1.9 * u, 1.7 * u), lib.emissive("detector", (0.15, 0.5, 0.35), 0.6),
                  loc=(2.43 * u, 0, 1.0 * u)))
    beam = s.add(lib.cyl("ct_beam", 0.02 * u, 4.3 * u, lib.emissive("xray", (0.35, 0.7, 1.0), 0.35, alpha_edge=True),
                         r2=1.05 * u, loc=(-1.95 * u, 0, 0.9 * u), rot=(0, math.radians(90), 0), seg=32))
    noocc([beam])
    walls = [s.add(lib.box("ct_wall_back", (5.8 * u, 0.06 * u, 2.4 * u), M("lead"), loc=(0, 1.4 * u, 0.9 * u))),
             s.add(lib.box("ct_glass", (5.8 * u, 0.03 * u, 2.4 * u), M("glass"), loc=(0, -1.4 * u, 0.9 * u)))]
    ghost(walls[1:])
    s.mount = Vector((0, 0, 0.15 * u))
    s.cam = dict(az=-70, el=18, fill=0.85)

    def anim(f0, f1, part_local, st):
        e = part_local.rotation_euler.copy()
        part_local.keyframe_insert("rotation_euler", frame=f0)
        part_local.rotation_euler = (e.x, e.y, e.z + math.radians(300))
        part_local.keyframe_insert("rotation_euler", frame=f1)
        part_local.rotation_euler = e
        part_local.keyframe_insert("rotation_euler", frame=f1 + 1)
    s.anim = anim


def st_pressure(s, mode):
    """proof, leak, hold, cycle, cycle_fail and burst: the part on a ring stand with a hose, a gauge and an enclosure.

    hold and burst run behind concrete walls. burst ruptures the part (a glowing crack and a spray) only when the
    matrix row takes it to failure (P1-T11, P2-T13); P3-T11 shows the tips holding their burst pressure. cycle_fail
    cycles until the part cracks (P2-T12). The crack is placed on the part's surface in main().
    """
    u = s.u
    t = s.row.get("test", "").lower()
    fail = mode == "cycle_fail" or (mode == "burst" and ("failure" in t or "destructive" in t))
    s.fail = fail
    s.add(lib.box("p_bench", (4.5 * u, 3.0 * u, 0.25 * u), M("paint_gray"), loc=(0, 0, -0.125 * u)))
    s.add(lib.tube("p_stand", 0.55 * u, 0.42 * u, 0.35 * u, M("steel"), loc=(0, 0, 0)))
    s.add(lib.pipe("p_hose", [(0.2 * u, 0, 0.3 * u), (0.8 * u, -0.4 * u, 0.15 * u), (1.6 * u, -0.6 * u, 0.1 * u),
                              (1.9 * u, -0.6 * u, 0.5 * u)], 0.05 * u, M("rubber")))
    s.add(lib.box("p_pump", (0.8 * u, 0.7 * u, 0.9 * u), M("paint_blue"), loc=(1.9 * u, -0.6 * u, 0.45 * u),
                  bevel=0.03 * u))
    s.add(lib.cyl("p_gauge", 0.38 * u, 0.06 * u, M("steel"), loc=(1.9 * u, -0.98 * u, 1.25 * u),
                  rot=(math.radians(90), 0, 0)))
    s.add(lib.cyl("p_gauge_face", 0.34 * u, 0.01 * u, M("paint_white"), loc=(1.9 * u, -1.045 * u, 1.25 * u),
                  rot=(math.radians(90), 0, 0)))
    pivot = lib.empty("p_needle_pivot", (1.9 * u, -1.06 * u, 1.25 * u))
    s.add(pivot)
    lib.box("p_needle", (0.03 * u, 0.008 * u, 0.30 * u), M("red"), loc=(0, 0, 0.13 * u), parent=pivot)
    pivot.rotation_euler = (0, math.radians(135), 0)
    s.mount = Vector((0, 0, 0.35 * u))
    s.cam = dict(az=-62, el=20, fill=0.8)
    if mode in ("proof", "cycle", "cycle_fail"):
        ghost([s.add(lib.box("p_shield", (2.0 * u, 0.03 * u, 1.8 * u), M("glass"), loc=(0, -1.3 * u, 0.9 * u)))])
    if mode == "leak":
        jar = s.add(lib.lathe("p_belljar", [(0, 2.1 * u), (0.5 * u, 2.05 * u), (0.95 * u, 1.7 * u), (1.05 * u, 0.0),
                                            (1.0 * u, 0.0), (0.9 * u, 1.68 * u), (0.48 * u, 2.0 * u), (0, 2.05 * u)],
                              M("glass"), seg=48))
        ghost([jar])
        s.jar = jar
        s.add(lib.box("p_leak_detector", (0.9 * u, 0.7 * u, 0.6 * u), M("paint_white"), loc=(-1.9 * u, 0.5 * u, 0.3 * u),
                      bevel=0.03 * u))
    if mode in ("burst", "hold"):
        for k, (x, y, w, d) in enumerate(((0, 1.6 * u, 4.4 * u, 0.3 * u), (-2.1 * u, 0, 0.3 * u, 3.2 * u),
                                          (2.6 * u, 0.6 * u, 0.3 * u, 2.0 * u))):
            s.add(lib.box(f"p_pit{k}", (w, d, 1.6 * u), M("concrete"), loc=(x, y, 0.8 * u)))
    if fail:
        big = mode == "burst"
        s.crack = s.add(lib.box("p_crack", (0.02 * u, 0.12 * u, (0.5 if big else 0.3) * u),
                                lib.emissive("crack", (1.0, 0.25, 0.05), 6.0), loc=(0, -0.62 * u, 0.9 * u)))
        noocc([s.crack])
        s.crack.scale = (0.001, 0.001, 0.001)
        s.spray = s.add(lib.cyl("p_spray", 0.02 * u, (1.2 if big else 0.7) * u,
                                lib.emissive("spray", (0.6, 0.8, 1.0), 0.8, alpha_edge=True),
                                r2=(0.4 if big else 0.18) * u, loc=(0, -0.62 * u, 0.9 * u), rot=(math.radians(90), 0, 0),
                                seg=24))
        noocc([s.spray])
        s.spray.scale = (0.001, 0.001, 0.001)

    def needle(deg, frame):
        pivot.rotation_euler = (0, math.radians(135 - deg), 0)
        pivot.keyframe_insert("rotation_euler", frame=frame)

    def rupture(st, fa, f1):
        for ob in (st.crack, st.spray):
            ob.scale = (0.001, 0.001, 0.001)
            ob.keyframe_insert("scale", frame=fa)
            ob.scale = (1.0, 1.0, 1.0)
            ob.keyframe_insert("scale", frame=fa + 2)
            ob.keyframe_insert("scale", frame=f1)
            if not st.is_last:          # the last station ends on the failure
                ob.scale = (0.001, 0.001, 0.001)
                ob.keyframe_insert("scale", frame=f1 + 1)

    def anim(f0, f1, part_local, st):
        needle(0, f0)
        if mode in ("cycle", "cycle_fail"):
            end = f1 - 7 if fail else f1
            for k, f in enumerate(range(f0 + 2, end, 3)):
                needle(200 if k % 2 == 0 else 40, f)
            if fail:
                needle(200, f1 - 6)
                needle(10, f1 - 4)          # pressure lost through the crack
                rupture(st, f1 - 6, f1)
        elif mode == "burst" and fail:
            needle(120, f0 + 10)            # hold at the qualification or proof level
            needle(120, f0 + 14)
            needle(260, f1 - 6)             # on to failure
            needle(20, f1 - 3)
            rupture(st, f1 - 6, f1)
        elif mode == "burst":
            needle(235, f0 + 12)            # up to the burst pressure, held, no rupture
            needle(235, f1 - 3)
        elif mode == "hold":
            needle(200, f0 + 12)            # 2x MEOP, held: no deformation or leak
            needle(200, f1 - 3)
        else:
            needle(150 if mode == "proof" else 60, f0 + 12)
            needle(150 if mode == "proof" else 60, f1 - 3)
        needle(0, f1)
        if mode == "leak":
            st.jar.location = (0, 0, 1.5 * st.u)
            st.jar.keyframe_insert("location", frame=f0)
            st.jar.location = (0, 0, 0)
            st.jar.keyframe_insert("location", frame=f0 + 8)
            st.jar.keyframe_insert("location", frame=f1 - 4)
            st.jar.location = (0, 0, 1.5 * st.u)
            st.jar.keyframe_insert("location", frame=f1)
    s.anim = anim


def st_thermal(s):
    """Thermal cycling at MEOP (P2-T11): a climatic chamber with a ghosted door, the tank pressurized with nitrogen
    and wired with thermocouples to a logger; the chamber's walls glow cold and hot in turn."""
    u = s.u
    s.add(lib.box("th_floor", (4.6 * u, 3.0 * u, 0.25 * u), M("paint_gray"), loc=(0, 0, -0.125 * u)))
    s.add(lib.box("th_back", (3.2 * u, 0.2 * u, 3.0 * u), M("paint_white"), loc=(0, 1.5 * u, 1.4 * u)))
    s.add(lib.box("th_top", (3.2 * u, 3.2 * u, 0.2 * u), M("paint_white"), loc=(0, 0, 2.9 * u)))
    # the side walls are ghosted: the part travels in and out through them
    ghost([s.add(lib.box("th_side", (0.2 * u, 3.2 * u, 3.0 * u), M("paint_white"), loc=(1.6 * u, 0, 1.4 * u))),
           s.add(lib.box("th_side2", (0.2 * u, 3.2 * u, 3.0 * u), M("paint_white"), loc=(-1.6 * u, 0, 1.4 * u)))])
    ghost([s.add(lib.box("th_door", (3.2 * u, 0.06 * u, 3.0 * u), M("glass"), loc=(0, -1.55 * u, 1.4 * u)))])
    s.add(lib.box("th_shelf", (2.6 * u, 2.4 * u, 0.08 * u), M("steel"), loc=(0, 0, 0.1 * u)))
    wall_mat = lib.emissive("th_wall", (0.2, 0.45, 1.0), 0.7)
    s.add(lib.box("th_liner", (2.8 * u, 0.04 * u, 2.6 * u), wall_mat, loc=(0, 1.38 * u, 1.4 * u)))
    noocc(s.props[-1:])
    s.add(lib.box("th_logger", (0.9 * u, 0.6 * u, 0.5 * u), M("paint_dark"), loc=(2.4 * u, -0.6 * u, 0.25 * u),
                  bevel=0.03 * u))
    s.add(lib.box("th_logger_screen", (0.6 * u, 0.02 * u, 0.3 * u), lib.emissive("logger", (0.2, 0.8, 0.4), 1.0),
                  loc=(2.4 * u, -0.91 * u, 0.3 * u)))
    s.add(lib.cyl("th_n2_bottle", 0.28 * u, 2.2 * u, M("paint_blue"), loc=(-2.4 * u, 0.6 * u, 0)))
    # the nitrogen line and the thermocouple leads (13 in SDL's test; five drawn) are hooked up only while the tank
    # is in the chamber
    leads = [s.add(lib.pipe("th_n2_line", [(-2.4 * u, 0.6 * u, 2.2 * u), (-2.0 * u, 0.4 * u, 2.5 * u),
                                           (-1.6 * u, 0.2 * u, 1.6 * u), (-0.3 * u, 0.0, 0.9 * u)], 0.04 * u,
                            M("steel")))]
    for k, (x, y, z) in enumerate(((0.35, -0.3, 0.6), (-0.3, -0.35, 0.8), (0.0, -0.4, 1.1), (0.4, 0.1, 1.2),
                                   (-0.4, 0.2, 0.5))):
        leads.append(s.add(lib.pipe(f"th_tc{k}", [(x * u, y * u, z * u), ((x + 0.6) * u, (y - 0.4) * u, (z + 0.6) * u),
                                                  (1.5 * u, -0.6 * u, 1.2 * u), (2.4 * u, -0.6 * u, 0.5 * u)],
                                    0.012 * u, M("paint_yellow"))))
    noocc(leads)
    s.mount = Vector((0, 0, 0.14 * u))
    s.cam = dict(az=-66, el=18, fill=0.85, tz=0.2 * u)
    em = wall_mat.node_tree.nodes["Emission"]

    def anim(f0, f1, part_local, st):
        cols = [(0.2, 0.45, 1.0, 1), (1.0, 0.35, 0.1, 1)] * 3 + [(0.2, 0.45, 1.0, 1)]
        for k, col in enumerate(cols):
            key_socket(em.inputs["Color"], col, f0 + int(k * (f1 - f0) / (len(cols) - 1)))
        for ob in leads:
            for fr, hide in ((1, True), (f0 + 1, False), (f1, True)):
                ob.hide_render = hide
                ob.keyframe_insert("hide_render", frame=fr)
    s.anim = anim


def st_flow(s, pattern=False):
    u = s.u
    s.add(lib.tube("f_basin", 1.4 * u, 1.3 * u, 0.5 * u, M("steel"), loc=(0, 0, -2.4 * u)))
    s.add(lib.cyl("f_basin_floor", 1.4 * u, 0.04 * u, M("steel"), loc=(0, 0, -2.42 * u)))
    s.add(lib.box("f_arm", (2.4 * u, 0.25 * u, 0.25 * u), M("paint_yellow"), loc=(1.4 * u, 0, 1.0 * u)))
    s.add(lib.box("f_post", (0.25 * u, 0.25 * u, 3.6 * u), M("paint_yellow"), loc=(2.5 * u, 0, -0.7 * u)))
    s.add(lib.box("f_meter", (0.4 * u, 0.4 * u, 0.6 * u), M("paint_blue"), loc=(2.5 * u, -0.45 * u, 0.4 * u)))
    spray = s.add(lib.cyl("f_spray", 0.15 * u, 2.2 * u, lib.emissive("water", (0.55, 0.75, 1.0), 0.9, alpha_edge=True),
                          r2=1.1 * u, loc=(0, 0, -0.05 * u), rot=(math.radians(180), 0, 0), seg=32))
    noocc([spray])
    spray.scale = (0.001, 0.001, 0.001)
    s.spray = spray
    if pattern:
        for i in range(-3, 4):
            for j in range(-3, 4):
                if i * i + j * j <= 9:
                    s.add(lib.tube(f"f_pat{i}{j}", 0.13 * u, 0.1 * u, 0.6 * u, M("glass"),
                                   loc=(i * 0.3 * u, j * 0.3 * u, -2.3 * u)))
    s.mount = Vector((0, 0, 0.0))
    s.cam = dict(az=-60, el=10, fill=0.85, tz=-1.0 * u)

    def anim(f0, f1, part_local, st):
        spray.keyframe_insert("scale", frame=f0 + 3)
        spray.scale = (1, 1, 1)
        spray.keyframe_insert("scale", frame=f0 + 7)
        spray.keyframe_insert("scale", frame=f1 - 2)
        spray.scale = (0.001, 0.001, 0.001)
        spray.keyframe_insert("scale", frame=f1)
    s.anim = anim
    s.hang = True   # the part hangs from the arm, face down


def st_hotfire(s):
    u = s.u
    rc = 0.45 * u
    s.add(lib.lathe("h_chamber", [(rc, 0), (rc + 0.1 * u, 0), (rc + 0.1 * u, -2.4 * u), (0.32 * u, -3.0 * u),
                                  (0.62 * u, -3.9 * u), (0.55 * u, -3.9 * u), (0.22 * u, -3.0 * u), (rc, -2.4 * u),
                                  (rc, 0)], M("grcop"), seg=48))
    for sx in (-1, 1):
        s.add(lib.box(f"h_post{sx}", (0.25 * u, 0.25 * u, 7.5 * u), M("paint_yellow"), loc=(sx * 2.0 * u, 0, -1.2 * u)))
    s.add(lib.box("h_plate", (4.3 * u, 1.2 * u, 0.25 * u), M("paint_yellow"), loc=(0, 0, 2.6 * u)))
    s.add(lib.box("h_deflector", (4.5 * u, 3.0 * u, 0.6 * u), M("concrete"), loc=(0, 0, -8.0 * u),
                  rot=(math.radians(-25), 0, 0)))
    plume = s.add(flame("h_plume", 3.8 * u, 0.5 * u, 0.9 * u, (1.0, 0.55, 0.25), 6.0))
    plume.rotation_euler = (math.radians(180), 0, 0)
    plume.location = (0, 0, -3.9 * u)
    core = s.add(flame("h_core", 2.6 * u, 0.3 * u, 0.25 * u, (0.6, 0.7, 1.0), 9.0))
    core.rotation_euler = (math.radians(180), 0, 0)
    core.location = (0, 0, -3.9 * u)
    s.mount = Vector((0, 0, 0.0))
    s.cam = dict(az=-65, el=6, fill=0.9, tz=-2.6 * u)
    s.fit_pts = [Vector((x, y, z)) for x in (-1.2 * u, 1.2 * u) for y in (-1.0 * u, 1.0 * u) for z in (1.0 * u, -6.5 * u)]

    def anim(f0, f1, part_local, st):
        flicker(plume, f0 + 4, f1 - 2, seed=3)
        flicker(core, f0 + 4, f1 - 2, seed=5)
    s.anim = anim


def st_cutup(s):
    u = s.u
    s.add(lib.box("c_table", (4.0 * u, 2.6 * u, 0.3 * u), M("paint_gray"), loc=(0, 0, -0.15 * u)))
    blade = s.add(lib.box("c_blade", (3.0 * u, 0.02 * u, 0.5 * u), M("steel"), loc=(0, 0, 2.6 * u)))
    s.add(lib.box("c_saw_head", (3.4 * u, 0.5 * u, 0.5 * u), M("paint_blue"), loc=(0, 0, 3.0 * u)))
    s.add(lib.cyl("c_scope_post", 0.1 * u, 2.2 * u, M("steel"), loc=(2.4 * u, 0.9 * u, 0)))
    s.add(lib.cyl("c_scope", 0.18 * u, 0.8 * u, M("paint_white"), loc=(2.4 * u, 0.9 * u, 1.4 * u), rot=(0, math.radians(30), 0)))
    s.mount = Vector((0, 0, 0))
    s.cam = dict(az=-55, el=28, fill=0.8)
    s.section = True

    def anim(f0, f1, part_local, st):
        blade.keyframe_insert("location", frame=f0)
        blade.location = (0, 0, 0.4 * u)
        blade.keyframe_insert("location", frame=f0 + 10)
        blade.location = (0, 0, 2.6 * u)
        blade.keyframe_insert("location", frame=f0 + 16)
    s.anim = anim


def st_vibe(s):
    u = s.u
    s.add(lib.lathe("v_body", [(0, -2.2 * u), (1.6 * u, -2.2 * u), (1.7 * u, -1.6 * u), (1.7 * u, -0.5 * u),
                               (1.4 * u, -0.35 * u), (0, -0.35 * u)], M("paint_blue"), seg=48))
    for sx in (-1, 1):
        s.add(lib.box(f"v_trunnion{sx}", (0.4 * u, 0.6 * u, 2.2 * u), M("paint_blue"), loc=(sx * 1.9 * u, 0, -1.3 * u)))
    s.add(lib.box("v_base", (4.6 * u, 2.4 * u, 0.3 * u), M("paint_dark"), loc=(0, 0, -2.35 * u)))
    head = lib.empty("v_head")
    s.add(head)
    lib.cyl("v_armature", 1.0 * u, 0.25 * u, M("al"), loc=(0, 0, -0.35 * u), parent=head)
    lib.cyl("v_expander", 1.35 * u, 0.12 * u, M("al"), loc=(0, 0, -0.12 * u), parent=head)
    lib.box("v_accel", (0.12 * u, 0.12 * u, 0.1 * u), M("paint_yellow"), loc=(1.0 * u, 0.2 * u, 0.05 * u), parent=head)
    s.mount = Vector((0, 0, 0.0))
    s.cam = dict(az=-60, el=18, fill=0.8, tz=-0.6 * u)

    def anim(f0, f1, part_local, st):
        base_loc = part_local.location.copy()
        for f in range(f0 + 2, f1 - 1):
            a = (0.05 * u) * (1 if f % 2 else -1) * (0.6 + 0.4 * math.sin(f * 0.7))
            head.location = (0, 0, a)
            head.keyframe_insert("location", frame=f)
            part_local.location = base_loc + Vector((0, 0, a))
            part_local.keyframe_insert("location", frame=f)
            for fc in lib._fcurves(head.animation_data.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        head.location = (0, 0, 0)
        head.keyframe_insert("location", frame=f1)
        part_local.location = base_loc
        part_local.keyframe_insert("location", frame=f1 - 1)
        part_local.keyframe_insert("location", frame=f0 + 1)
    s.anim = anim


def st_loadframe(s, mode):
    u = s.u
    s.add(lib.box("l_base", (3.4 * u, 1.6 * u, 0.6 * u), M("paint_gray"), loc=(0, 0, -0.5 * u), bevel=0.03 * u))
    for sx in (-1, 1):
        s.add(lib.cyl(f"l_column{sx}", 0.14 * u, 5.0 * u, M("steel"), loc=(sx * 1.3 * u, 0, -0.2 * u)))
    s.add(lib.box("l_crosshead", (3.2 * u, 1.0 * u, 0.5 * u), M("paint_gray"), loc=(0, 0, 4.5 * u), bevel=0.03 * u))
    s.add(lib.box("l_fixture", (1.8 * u, 1.2 * u, 0.2 * u), M("steel"), loc=(0, 0, -0.1 * u)))
    ram = lib.empty("l_ram", (0, 0, 2.6 * u))
    s.add(ram)
    lib.cyl("l_loadcell", 0.3 * u, 0.4 * u, M("steel"), loc=(0, 0, 0.9 * u), parent=ram)
    lib.cyl("l_rod", 0.12 * u, 1.0 * u, M("steel"), loc=(0, 0, 1.3 * u), parent=ram)
    lib.box("l_pad", (0.6 * u, 0.6 * u, 0.12 * u), M("paint_dark"), loc=(0, 0, 0.0), parent=ram)
    s.add(lib.box("l_actuator", (0.6 * u, 0.6 * u, 1.4 * u), M("paint_blue"), loc=(0, 0, 3.6 * u)))
    s.mount = Vector((0, 0, 0.0))
    s.cam = dict(az=-58, el=14, fill=0.85, tz=1.2 * u)
    s.ram = ram

    def anim(f0, f1, part_local, st):
        top = st.part_top
        ram.location = (0, 0, 2.6 * u)
        ram.keyframe_insert("location", frame=f0)
        ram.location = (0, 0, top + 0.06 * u)
        ram.keyframe_insert("location", frame=f0 + 8)
        if mode == "fatigue":
            for k, f in enumerate(range(f0 + 10, f1 - 4, 2)):
                ram.location = (0, 0, top + (0.06 if k % 2 else -0.02) * u)
                ram.keyframe_insert("location", frame=f)
        else:
            ram.location = (0, 0, top - 0.03 * u)
            ram.keyframe_insert("location", frame=f0 + 16)
            ram.keyframe_insert("location", frame=f1 - 5)
        ram.location = (0, 0, 2.6 * u)
        ram.keyframe_insert("location", frame=f1)
    s.anim = anim


def st_fit(s, part_id):
    u = s.u
    s.add(lib.box("fit_plate", (4.0 * u, 2.8 * u, 0.12 * u), M("primer_green"), loc=(0, 0, -0.06 * u)))
    for i in range(-3, 4):
        for j in (-1, 1):
            s.add(lib.cyl(f"fit_rivet{i}{j}", 0.05 * u, 0.03 * u, M("al"), loc=(i * 0.55 * u, j * 1.1 * u, 0)))
    if part_id == "P5-kickbracket":
        s.add(lib.box("fit_bar", (3.6 * u, 0.25 * u, 0.12 * u), M("paint_dark"), loc=(0, 0.9 * u, 0.55 * u)))
        s.add(lib.box("fit_panel", (4.0 * u, 0.1 * u, 1.6 * u), M("paint_dark"), loc=(0, 1.45 * u, 0.8 * u)))
    else:
        s.add(lib.box("fit_rib", (0.08 * u, 2.8 * u, 1.8 * u), M("ti64"), loc=(-1.1 * u, 0, 0.9 * u)))
        s.add(lib.pipe("fit_harness", [(-2.0 * u, -0.3 * u, 0.9 * u), (2.0 * u, -0.3 * u, 0.9 * u)], 0.08 * u, M("cable")))
    s.mount = Vector((0, 0, 0))
    s.cam = dict(az=-60, el=34, fill=0.8)

    def anim(f0, f1, part_local, st):
        base = part_local.location.copy()
        part_local.location = base + Vector((0, 0, 1.2 * u))
        part_local.keyframe_insert("location", frame=f0)
        part_local.location = base
        part_local.keyframe_insert("location", frame=f0 + 10)
        part_local.keyframe_insert("location", frame=f1)
    s.anim = anim


def st_rough(s):
    u = s.u
    s.add(lib.box("r_granite", (4.0 * u, 2.6 * u, 0.4 * u), M("paint_dark"), loc=(0, 0, -0.2 * u)))
    s.add(lib.box("r_column", (0.3 * u, 0.3 * u, 3.0 * u), M("paint_gray"), loc=(-1.8 * u, 0.8 * u, 1.5 * u)))
    arm = lib.empty("r_arm", (0, 0, 0))
    s.add(arm)
    lib.box("r_beam", (2.2 * u, 0.15 * u, 0.15 * u), M("steel"), loc=(-0.7 * u, 0.8 * u, 2.4 * u), parent=arm)
    lib.box("r_stylus_arm", (0.05 * u, 0.05 * u, 1.2 * u), M("steel"), loc=(0.35 * u, 0.8 * u, 1.8 * u), parent=arm)
    lib.box("r_stylus_link", (0.05 * u, 0.8 * u, 0.05 * u), M("steel"), loc=(0.35 * u, 0.4 * u, 1.2 * u), parent=arm)
    s.add(lib.box("r_display", (1.0 * u, 0.1 * u, 0.7 * u), lib.emissive("screen2", (0.15, 0.35, 0.6), 1.0),
                  loc=(1.6 * u, 1.1 * u, 0.8 * u)))
    s.mount = Vector((0, 0, 0))
    s.cam = dict(az=-60, el=24, fill=0.8)

    def anim(f0, f1, part_local, st):
        arm.location = (-0.5 * u, 0, 0)
        arm.keyframe_insert("location", frame=f0 + 2)
        arm.location = (0.3 * u, 0, 0)
        arm.keyframe_insert("location", frame=f1 - 2)
    s.anim = anim


def st_rf(s, mode):
    """s11: VNA and frequency extender on the WR-08 port; pattern: robot probe sweeping in front of the aperture."""
    u = s.u
    s.add(lib.box("rf_table", (4.6 * u, 3.0 * u, 0.3 * u), M("paint_gray"), loc=(0, 0, -0.15 * u)))
    s.add(lib.box("rf_post", (0.5 * u, 0.5 * u, 0.6 * u), M("al"), loc=(0, 0, 0.3 * u)))
    wall = []
    for i in range(-3, 4):
        for j in range(0, 5):
            wall.append(s.add(lib.cyl(f"rf_absorber{i}{j}", 0.28 * u, 0.6 * u, M("paint_dark"), r2=0.01 * u, seg=4,
                                      loc=(3.4 * u, i * 0.56 * u, j * 0.56 * u), rot=(0, math.radians(-90), 0))))
    s.add(lib.box("rf_extender", (0.9 * u, 0.5 * u, 0.4 * u), M("al"), loc=(-1.0 * u, 0, 1.0 * u), bevel=0.02 * u))
    s.add(lib.box("rf_vna", (1.4 * u, 1.0 * u, 0.8 * u), M("paint_gray"), loc=(-1.6 * u, 1.0 * u, 0.4 * u), bevel=0.03 * u))
    s.add(lib.box("rf_vna_screen", (0.8 * u, 0.02 * u, 0.5 * u), lib.emissive("vna", (0.2, 0.5, 0.9), 1.2),
                  loc=(-1.6 * u, 0.49 * u, 0.5 * u)))
    s.add(lib.pipe("rf_cable", [(-1.0 * u, 0.25 * u, 1.0 * u), (-1.3 * u, 0.6 * u, 0.9 * u), (-1.6 * u, 0.5 * u, 0.6 * u)],
                   0.04 * u, M("cable")))
    s.mount = Vector((0, 0, 0.6 * u))
    s.pose = Euler((0, math.radians(90), 0))
    s.cam = dict(az=-62, el=20, fill=0.8)
    if mode == "pattern":
        pivot = lib.empty("rf_probe_pivot", (0, 0, 1.0 * u))
        s.add(pivot)
        lib.box("rf_probe_arm", (2.4 * u, 0.12 * u, 0.12 * u), M("paint_white"), loc=(1.2 * u, 0, 0), parent=pivot)
        lib.cyl("rf_probe", 0.12 * u, 0.4 * u, M("brass"), r2=0.2 * u, loc=(2.4 * u, 0, 0),
                rot=(0, math.radians(-90), 0), parent=pivot)
        s.add(lib.box("rf_robot_base", (0.7 * u, 0.7 * u, 1.0 * u), M("paint_yellow"), loc=(0, 1.6 * u, 0.5 * u)))

        def anim(f0, f1, part_local, st):
            pivot.rotation_euler = (0, 0, math.radians(-60))
            pivot.keyframe_insert("rotation_euler", frame=f0)
            pivot.rotation_euler = (0, 0, math.radians(60))
            pivot.keyframe_insert("rotation_euler", frame=f1)
        s.anim = anim
        s.cam = dict(az=-110, el=30, fill=0.85)


def st_tvac(s):
    u = s.u
    shell = s.add(lib.lathe("t_shell", [(1.9 * u, -2.2 * u), (2.0 * u, -2.2 * u), (2.0 * u, 2.2 * u), (1.9 * u, 2.2 * u),
                                        (1.9 * u, -2.2 * u)], M("steel"), seg=48, rot=(math.radians(90), 0, 0),
                              loc=(0, 0, 1.2 * u)))
    ghost([shell])
    s.add(lib.cyl("t_back", 2.0 * u, 0.1 * u, M("steel"), loc=(0, 2.25 * u, 1.2 * u), rot=(math.radians(90), 0, 0)))
    shroud_mat = lib.emissive("shroud", (0.2, 0.45, 1.0), 0.6, alpha_edge=True)
    shroud = s.add(lib.tube("t_shroud", 1.7 * u, 1.65 * u, 4.0 * u, shroud_mat, rot=(math.radians(90), 0, 0),
                            loc=(0, 2.0 * u, 1.2 * u)))
    noocc([shroud])
    s.add(lib.box("t_platen", (2.0 * u, 2.4 * u, 0.12 * u), M("copper"), loc=(0, 0, -0.06 * u)))
    for sx in (-1, 1):
        s.add(lib.box(f"t_leg{sx}", (0.3 * u, 4.0 * u, 0.4 * u), M("paint_gray"), loc=(sx * 1.4 * u, 0, -0.7 * u)))
    s.mount = Vector((0, 0, 0))
    s.cam = dict(az=-75, el=16, fill=0.9, tz=0.6 * u)
    em = shroud_mat.node_tree.nodes["Emission"]

    def anim(f0, f1, part_local, st):
        cols = [(0.2, 0.45, 1.0, 1), (1.0, 0.35, 0.1, 1), (0.2, 0.45, 1.0, 1), (1.0, 0.35, 0.1, 1), (0.2, 0.45, 1.0, 1)]
        for k, col in enumerate(cols):
            key_socket(em.inputs["Color"], col, f0 + int(k * (f1 - f0) / (len(cols) - 1)))
    s.anim = anim


def st_hotsection(s, mode):
    """rig: sector rig with windows and a flame; coking: furnace cycling; engine: core engine in a test cell."""
    u = s.u
    if mode == "rig":
        s.add(lib.box("g_floor", (7.0 * u, 2.6 * u, 0.2 * u), M("paint_gray"), loc=(2.0 * u, 0, -1.3 * u)))
        s.add(lib.box("g_duct_top", (6.0 * u, 2.0 * u, 0.12 * u), M("in625"), loc=(2.6 * u, 0, 1.0 * u)))
        s.add(lib.box("g_duct_bot", (6.0 * u, 2.0 * u, 0.12 * u), M("in625"), loc=(2.6 * u, 0, -1.0 * u)))
        s.add(lib.box("g_duct_back", (6.0 * u, 0.12 * u, 2.0 * u), M("in625"), loc=(2.6 * u, 1.0 * u, 0)))
        ghost([s.add(lib.box("g_window", (6.0 * u, 0.06 * u, 2.0 * u), M("glass"), loc=(2.6 * u, -1.0 * u, 0)))])
        fl = s.add(flame("g_flame", 4.0 * u, 0.3 * u, 0.9 * u, (1.0, 0.55, 0.2), 5.0))
        fl.rotation_euler = (0, math.radians(90), 0)
        fl.location = (0.55 * u, 0, 0)
        s.mount = Vector((0, 0, -0.5 * u))
        s.pose = Euler((0, math.radians(90), 0))
        s.cam = dict(az=-70, el=14, fill=0.85, tx=1.6 * u)

        def anim(f0, f1, part_local, st):
            flicker(fl, f0 + 4, f1 - 1, seed=7)
        s.anim = anim
    elif mode == "coking":
        s.add(lib.box("k_furnace_back", (3.0 * u, 0.3 * u, 3.0 * u), M("paint_gray"), loc=(0, 1.5 * u, 1.2 * u)))
        s.add(lib.box("k_furnace_top", (3.0 * u, 3.0 * u, 0.3 * u), M("paint_gray"), loc=(0, 0, 2.7 * u)))
        for sx in (-1, 1):
            s.add(lib.box(f"k_furnace_side{sx}", (0.3 * u, 3.0 * u, 3.0 * u), M("paint_gray"), loc=(sx * 1.5 * u, 0, 1.2 * u)))
        s.add(lib.box("k_furnace_floor", (3.0 * u, 3.0 * u, 0.3 * u), M("paint_gray"), loc=(0, 0, -0.3 * u)))
        glow_mat = lib.emissive("glow", (1.0, 0.35, 0.08), 1.5)
        s.add(lib.box("k_glow", (2.6 * u, 0.05 * u, 2.6 * u), glow_mat, loc=(0, 1.33 * u, 1.2 * u)))
        s.add(lib.pipe("k_fuel", [(0, 0, 0.6 * u), (0, -0.8 * u, 1.6 * u), (0, -2.0 * u, 1.6 * u)], 0.06 * u, M("steel")))
        s.mount = Vector((0, 0, -0.15 * u))
        s.cam = dict(az=-75, el=16, fill=0.85, tz=0.9 * u)
        em = glow_mat.node_tree.nodes["Emission"]

        def anim(f0, f1, part_local, st):
            # the furnace glows and cools about once a second, however long the dwell (two cycles in the usual 26
            # frames; eight in P3's longer last dwell)
            n = max(4, 2 * round((f1 - f0) / 13))
            for k in range(n + 1):
                key_socket(em.inputs["Strength"], 0.3 if k % 2 == 0 else 4.0, f0 + int(k * (f1 - f0) / n))
        s.anim = anim
    else:
        # engine test: a ghosted core engine at true scale with the nozzle tip at its combustor. Thread 3 dropped it
        # (P3-T09) at 155a475: the engine-level tests belong to the engine program, as P1's do. Kept so that the
        # order of a92010e and earlier still builds.
        k = 0.03 / u if u > 0 else 1
        s.add(lib.box("e_floor", (5.0, 3.0, 0.05), M("concrete"), loc=(0.4, 0, -1.25)))
        eng = s.add(lib.lathe("e_case", [(0.95, -1.6), (1.0, -1.55), (0.98, -0.6), (0.55, 0.0), (0.42, 0.6),
                                         (0.40, 1.6), (0.30, 2.2), (0.0, 2.2)], M("paint_white"), seg=64,
                              rot=(0, math.radians(90), 0)))
        ghost([eng])
        # what sits inside the case, so the tip has its neighbors: fan, core shaft, the ring of 19 nozzles and
        # their manifold, a ghosted combustor liner and the first turbine disc (all grade D)
        X = (0, math.radians(90), 0)
        s.add(lib.cyl("e_spinner", 0.25, 0.30, M("ti64"), loc=(-1.45, 0, 0), rot=(0, math.radians(-90), 0), r2=0.02))
        s.add(lib.cyl("e_hub", 0.26, 0.14, M("ti64"), loc=(-1.52, 0, 0), rot=X))
        for b in range(18):
            th = 2 * math.pi * b / 18
            bl = s.add(lib.box(f"e_blade{b}", (0.16, 0.012, 0.66), M("ti64"),
                               loc=(-1.45, 0.60 * math.cos(th), 0.60 * math.sin(th))))
            bl.rotation_mode = "ZYX"
            bl.rotation_euler = (th - math.pi / 2, 0, math.radians(40))
        s.add(lib.cyl("e_shaft", 0.06, 3.4, M("steel"), loc=(-1.4, 0, 0), rot=X))
        s.add(lib.cyl("e_turbine", 0.33, 0.05, M("in625"), loc=(0.32, 0, 0), rot=X))
        ghost([s.add(lib.tube("e_liner", 0.335, 0.235, 0.24, M("cocr"), loc=(-0.02, 0, 0), rot=X))])
        for b in range(19):
            th = math.pi + 2 * math.pi * b / 19      # nozzle 0 at -Y, where the tip is mounted
            c_, s_ = math.cos(th), math.sin(th)
            st_ = s.add(lib.cyl(f"e_stem{b}", 0.011, 0.27, M("steel"), loc=(-0.035, 0.31 * c_, 0.31 * s_ - 0.02 * (b == 0))))
            st_.rotation_euler = (th - math.pi / 2, 0, 0)
        s.add(lib.torus("e_manifold", 0.585, 0.012, M("steel"), loc=(-0.035, 0, 0), rot=X))
        # thrust-stand cradle under the fan case and a rear post, both clear of the combustor at x = 0
        s.add(lib.box("e_cradle", (0.3, 1.3, 0.3), M("paint_yellow"), loc=(-1.25, 0, -1.08)))
        s.add(lib.box("e_post", (0.18, 0.18, 0.84), M("paint_yellow"), loc=(1.25, 0, -0.81)))
        s.wide_pts = [Vector((x, y, z)) for x in (-1.7, 2.6) for y in (-1.0, 1.0) for z in (-1.25, 1.0)]
        s.dwell = 44
        fl = s.add(flame("e_exhaust", 2.4, 0.30, 0.55, (0.9, 0.6, 0.4), 1.2))
        fl.rotation_euler = (0, math.radians(90), 0)
        fl.location = (2.2, 0, 0)
        s.mount = Vector((0.0, -0.29, -0.02))
        s.pose = Euler((0, math.radians(90), 0))
        s.cam = dict(az=-70, el=16, fill=0.9)
        s.true_scale = True

        def anim(f0, f1, part_local, st):
            flicker(fl, f0 + 2, f1, seed=11)
        s.anim = anim


BUILDERS = {
    "ct": lambda s, pid: st_ct(s), "ct_post": lambda s, pid: st_ct(s, post=True),
    "proof": lambda s, pid: st_pressure(s, "proof"), "leak": lambda s, pid: st_pressure(s, "leak"),
    "cycle": lambda s, pid: st_pressure(s, "cycle"), "burst": lambda s, pid: st_pressure(s, "burst"),
    "hold": lambda s, pid: st_pressure(s, "hold"), "cycle_fail": lambda s, pid: st_pressure(s, "cycle_fail"),
    "thermal": lambda s, pid: st_thermal(s),
    "flow": lambda s, pid: st_flow(s, pattern=(pid == "P3-fuelnozzle")), "hotfire": lambda s, pid: st_hotfire(s),
    "cutup": lambda s, pid: st_cutup(s), "vibe": lambda s, pid: st_vibe(s),
    "static": lambda s, pid: st_loadframe(s, "static"), "fatigue": lambda s, pid: st_loadframe(s, "fatigue"),
    "fit": lambda s, pid: st_fit(s, pid), "rough": lambda s, pid: st_rough(s),
    "s11": lambda s, pid: st_rf(s, "s11"), "s11_post": lambda s, pid: st_rf(s, "s11"),
    "pattern": lambda s, pid: st_rf(s, "pattern"), "tvac": lambda s, pid: st_tvac(s),
    "rig": lambda s, pid: st_hotsection(s, "rig"), "coking": lambda s, pid: st_hotsection(s, "coking"),
    "engine": lambda s, pid: st_hotsection(s, "engine"),
    # this thread's stations (stations.py)
    "hprig": lambda s, pid: stn.st_hprig(s),
    "gtengine": lambda s, pid: stn.st_gtengine(s, pid), "field": lambda s, pid: stn.st_gtengine(s, pid, field=True),
    "thermography": lambda s, pid: stn.st_thermography(s), "coat": lambda s, pid: stn.st_coat(s),
    "spine_static": lambda s, pid: stn.st_spine(s, "static"), "spine_fatigue": lambda s, pid: stn.st_spine(s, "fatigue"),
    "spine_shear": lambda s, pid: stn.st_spine(s, "shear"),
    "spine_shear_fatigue": lambda s, pid: stn.st_spine(s, "shear_fatigue"),
    "spine_torsion": lambda s, pid: stn.st_spine(s, "torsion"),
    "spine_torsion_fatigue": lambda s, pid: stn.st_spine(s, "torsion_fatigue"),
    "subsidence": lambda s, pid: stn.st_foam(s, "subsidence"), "pushout": lambda s, pid: stn.st_foam(s, "pushout"),
    "impaction": lambda s, pid: stn.st_impaction(s),
    "debris": lambda s, pid: stn.st_scope(s, "debris"), "metrology": lambda s, pid: stn.st_scope(s, "metrology"),
    "scan": lambda s, pid: stn.st_scan(s), "release": lambda s, pid: stn.st_release(s),
    "fourpoint": lambda s, pid: stn.st_fourpoint(s, "static"),
    "fourpoint_fatigue": lambda s, pid: stn.st_fourpoint(s, "fatigue"),
    "penetrant": lambda s, pid: stn.st_penetrant(s),
    "flowloop": lambda s, pid: stn.st_flowloop(s, "flowloop"), "debrisloop": lambda s, pid: stn.st_flowloop(s, "debrisloop"),
    "fullloop": lambda s, pid: stn.st_flowloop(s, "fullloop"), "gsi191": lambda s, pid: stn.st_flowloop(s, "gsi191"),
    "reactor": lambda s, pid: stn.st_reactor(s), "pool": lambda s, pid: stn.st_pool(s),
    "hfir": lambda s, pid: stn.st_hfir(s), "hotcell": lambda s, pid: stn.st_hotcell(s),
}


POSE = {
    ("E1-h2-burner", "flow"): Euler((math.pi, 0, 0)),      # tip down, spraying into the basin
}

# the dwell (frames) of a last station whose narration runs long (set after the voice track is timed)
LAST_DWELL = {}


def read_order(pid):
    rows = list(csv.DictReader(open(os.path.join(HERE, "..", "test_order.csv"))))
    return sorted([r for r in rows if r["part_id"] == pid], key=lambda r: int(r["seq"]))


def main():
    args = parse()
    os.makedirs(args.out, exist_ok=True)
    pid, stl, mat = PARTS[args.part]
    sc = lib.reset()
    lib.world()
    order = read_order(pid)

    # the part: travel (station to station) -> local (pose and station motion) -> mesh centered on its bbox
    travel = lib.empty("part_travel")
    local = lib.empty("part_local", parent=travel)
    mesh = lib.import_stl(stl, "anchor", M(mat), parent=local)
    vs = [v.co for v in mesh.data.vertices]
    mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    ctr = (mn + mx) / 2
    mesh.data.transform(Matrix.Translation(-ctr))
    R = (mx - mn).length / 2
    u = R

    def extents(rot):
        m = rot.to_matrix()
        zs = [(m @ v.co).z for v in mesh.data.vertices]
        return min(zs), max(zs)

    stations, x = [], 0.0
    for i, row in enumerate(order):
        root = lib.empty(f"station{i}_{row['station']}")
        s = Station(row["station"], root, u)
        s.row = row
        s.hang = False
        s.mn, s.mx, s.c = mn.copy(), mx.copy(), ctr.copy()
        s.center_at = None
        BUILDERS[row["station"]](s, pid)
        bpy.context.view_layer.update()
        pts = lib.bbox_points(s.props) if s.props else [Vector((0, 0, 0))]
        xs = [p.x for p in pts]
        s.ext = (min(xs), max(xs))
        stations.append(s)
    # lay the stations out along X with a gap
    gap = 1.5 * u
    x = 0.0
    for i, s in enumerate(stations):
        if i > 0:
            x += -s.ext[0] + gap
        s.root.location = (x, 0, 0)
        x += s.ext[1]
    bpy.context.view_layer.update()

    cam, tgt = lib.camera(50, clip=(0.002, 200))
    timeline = []
    f = 1
    for i, s in enumerate(stations):
        dwell = getattr(s, "dwell", DWELL)
        if i == len(stations) - 1:
            dwell = LAST_DWELL.get((pid, s.kind), dwell)
        f0, f1 = f, f + dwell
        if (pid, s.kind) in POSE:
            s.pose = POSE[(pid, s.kind)]
        zmin, zmax = extents(s.pose)
        base = s.root.matrix_world @ s.mount
        if s.center_at is not None:
            loc = s.root.matrix_world @ s.center_at
        elif s.hang:
            loc = Vector((base.x, base.y, base.z + 0.875 * u - zmax))
            if hasattr(s, "spray"):
                s.spray.location.z = (loc.z + zmin) - s.root.matrix_world.translation.z
        else:
            loc = base - Vector((0, 0, zmin))
        s.part_top = (loc.z + zmax) - s.root.matrix_world.translation.z
        if getattr(s, "crack", None):
            # the crack and its spray go on the part's surface, at mid-height on the side facing the camera
            rm = s.pose.to_matrix()
            vr = [rm @ v.co for v in mesh.data.vertices]
            zmid = (zmin + zmax) / 2
            band = [v for v in vr if abs(v.z - zmid) < 0.2 * (zmax - zmin) and abs(v.x) < 0.35 * R]
            ymin = min(v.y for v in (band or vr))
            rel = loc - s.root.matrix_world.translation
            s.crack.location = (rel.x, rel.y + ymin, rel.z + zmid)
            s.spray.location = (rel.x, rel.y + ymin, rel.z + zmid)
        # travel in from the previous station with a lift
        if i > 0:
            prev = timeline[-1]["part_loc"]
            mid = (Vector(prev) + loc) / 2 + Vector((0, 0, 1.5 * u))
            lib.key_loc(travel, mid, f0 - TRAVEL // 2)
        lib.key_loc(travel, loc, f0)
        lib.key_loc(travel, loc, f1)
        local.rotation_euler = s.pose
        local.keyframe_insert("rotation_euler", frame=f0)
        local.keyframe_insert("rotation_euler", frame=f1)
        local.location = (0, 0, 0)
        local.keyframe_insert("location", frame=f0)
        local.keyframe_insert("location", frame=f1)
        # camera
        bpy.context.view_layer.update()
        travel.location = loc
        local.rotation_euler = s.pose
        bpy.context.view_layer.update()
        pts = lib.bbox_points(s.props + [mesh])
        cen = sum(pts, Vector()) / len(pts)
        cen = Vector((loc.x + s.cam.get("tx", 0), loc.y, loc.z + s.cam.get("tz", 0)))
        if getattr(s, "fit_pts", None):
            pts = [s.root.matrix_world @ p for p in s.fit_pts]
        if getattr(s, "true_scale", False):
            ctx = getattr(s, "ctx", 0.4)
            pts = lib.bbox_points([mesh]) + [loc + Vector((d, 0, 0)) for d in (-ctx, ctx)]
        d = lib.fit_dist(pts, cen, s.cam["az"], s.cam["el"], 50, fill=s.cam.get("fill", 0.8))
        if getattr(s, "wide_pts", None):
            # start wide on the whole rig (the part is a few pixels), then push in through the ghosted case
            wpts = [s.root.matrix_world @ p for p in s.wide_pts]
            wcen = sum(wpts, Vector()) / len(wpts)
            dw = lib.fit_dist(wpts, wcen, s.cam["az"] + 15, s.cam["el"] + 6, 50, fill=0.9)
            lib.cam_key(cam, tgt, f0, lib.orbit_point(wcen, dw, s.cam["az"] + 15, s.cam["el"] + 6), wcen, 50)
            lib.cam_key(cam, tgt, f0 + 12, lib.orbit_point(wcen, dw * 0.97, s.cam["az"] + 12, s.cam["el"] + 6), wcen,
                        50)
            lib.cam_key(cam, tgt, f1 - 6, lib.orbit_point(cen, d, s.cam["az"], s.cam["el"]), cen, 50)
            lib.cam_key(cam, tgt, f1, lib.orbit_point(cen, d * 0.96, s.cam["az"] + 3, s.cam["el"] + 1), cen, 50)
        else:
            lib.cam_key(cam, tgt, f0, lib.orbit_point(cen, d, s.cam["az"], s.cam["el"]), cen, 50)
            lib.cam_key(cam, tgt, f1, lib.orbit_point(cen, d * 0.93, s.cam["az"] + 10, s.cam["el"] + 2), cen, 50)
        if getattr(s, "section", False):
            cutter = lib.box("section_cutter", (4 * u, 4 * u, 4 * u), None, loc=(0, -2 * u - 10 * u, 0), parent=local)
            cutter.hide_render = True
            cutter["is_cutter"] = 1
            md = mesh.modifiers.new("section", "BOOLEAN")
            md.operation = "DIFFERENCE"
            md.object = cutter
            md.solver = "FAST"
            cutter.keyframe_insert("location", frame=f0 + 8)
            cutter.location = (0, -2 * u, 0)
            cutter.keyframe_insert("location", frame=f0 + 12)
            if i < len(stations) - 1:
                # a later station tests another unit (P1-T11: the third unit), so the next part arrives whole
                cutter.keyframe_insert("location", frame=f1)
                cutter.location = (0, -2 * u - 10 * u, 0)
                cutter.keyframe_insert("location", frame=f1 + 1)
        s.is_last = i == len(stations) - 1
        if s.anim:
            s.anim(f0, f1, local, s)
        timeline.append(dict(index=i, station=s.kind, seq=int(s.row["seq"]), row_id=s.row["row_id"],
                             test=s.row["test"], standard=s.row["standard"], source=s.row["source"],
                             f_start=f0, f_end=f1, fail=bool(getattr(s, "fail", False)), part_loc=list(loc)))
        f = f1 + TRAVEL
    n = timeline[-1]["f_end"] + 6
    # linked copies of the anchor's own mesh (the E2 vane ring), then each station shown only around its own dwell
    for i, s in enumerate(stations):
        for k, (p, th) in enumerate(getattr(s, "ring_copies", [])):
            lib.instance(mesh, f"station{i}_ring{k}", loc=p, rot=(th, 0, 0), parent=s.root)
    for i, (s, t) in enumerate(zip(stations, timeline)):
        keys = [(1, i > 0)]
        if i > 0:
            keys += [(t["f_start"] - TRAVEL - 1, False)]
        if i < len(stations) - 1:
            keys += [(t["f_end"] + TRAVEL + 1, True)]
        if keys:
            stn.key_hide(list(s.root.children_recursive), keys)
    lib.key_prop([mesh], "hl", 0.0, 1)
    lib.key_prop([mesh], "hl", 0.35, 6)
    sc.frame_start, sc.frame_end = 1, n
    # studio lights follow the stations: one rig per station
    for s, t in zip(stations, timeline):
        lib.studio_lights(Vector(t["part_loc"]), max(2.5 * u, 0.06), key=0.45)
    lib.render_settings(args.quality)
    json.dump(dict(part=pid, frames=n, fps=12, dwell=DWELL, travel=TRAVEL, stations=timeline, radius_m=R),
              open(os.path.join(args.out, "timeline.json"), "w"), indent=1)
    if args.measure:
        rows = lib.measure_visibility([mesh], list(range(1, n + 1)), n=700)
        with open(os.path.join(args.out, "visibility.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["frame", "visible_fraction", "in_frame_fraction", "screen_bbox_fraction", "anchor_x", "anchor_y"])
            for r in rows:
                w.writerow([r[0], f"{r[1]:.3f}", f"{r[2]:.3f}", f"{r[3]:.4f}", f"{r[4]:.4f}", f"{r[5]:.4f}"])
        print(f"VISIBILITY {pid} tests min {min(r[1] for r in rows):.3f}")
    if not args.no_render:
        frames = list(range(1, n + 1))
        if args.frames and ":" in args.frames:
            a, b = (int(v) for v in args.frames.split(":"))
            # hi:lo renders backward, so a second process can meet a forward one in the middle (frames that exist
            # are skipped)
            frames = list(range(a, b + 1)) if a <= b else list(range(a, b - 1, -1))
        elif args.frames:
            frames = [int(v) for v in args.frames.split(",")]
        frames = [fr for fr in frames if 1 <= fr <= n]     # a split range may run past the end
        for fr in frames:
            sc.frame_set(fr)
            sc.render.filepath = os.path.join(args.out, f"f{fr:04d}.png")
            if os.path.exists(sc.render.filepath):
                continue
            bpy.ops.render.render(write_still=True)
    if args.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out, f"{pid}-tests.blend"), compress=True)


if __name__ == "__main__":
    main()
