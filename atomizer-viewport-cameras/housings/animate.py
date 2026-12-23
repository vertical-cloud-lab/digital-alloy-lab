#!/usr/bin/env python3
"""Assembly animations and stills of the three housings on the rePowder model (viz3d/).

Each unit is put together off the machine, then pushed onto its window; the top unit is built up on the cabinet, the
lid opens past it, and it is lifted out of its dock and put back. The housings are housings.py's parts, placed with
housings.placements(); the machine is viz3d/model.py (with Gage's 21 Dec numbers) drawn with viz3d/scene.py.

    xvfb-run -a -s "-screen 0 1920x1080x24" python animate.py            # -> renders/*.gif, *_still.png, overall.png
    xvfb-run -a -s "-screen 0 1920x1080x24" python animate.py front      # one of front, door, top, stills
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import numpy as np
import pyvista as pv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "viz3d"))
os.environ.setdefault("VIZ3D_FPS", "15")

import housings as H          # noqa: E402
import model as MD            # noqa: E402
import scene as S             # noqa: E402

S.OUT = HERE / "renders"      # GIFs, stills and step timings go here
HIDE = ("viewport_flange", "viewport_glass", "door_glass")      # drawn from the measurements instead


def tess(shape, tol=0.15) -> pv.PolyData:
    vs, fs = shape.tessellate(tol, 0.25)
    v = np.array([[p.x, p.y, p.z] for p in vs])
    f = np.hstack([[3, *t] for t in fs])
    return pv.PolyData(v, f).compute_normals(split_vertices=True, feature_angle=35)


PL = H.placements(MD)
G = H.top_geometry(MD)
PIECES = H.all_pieces()
ARM_GAP = min(v["arm_gap_mm"] for v in H.lid_swing(PIECES, MD).values())
SCREEN = np.array([H.T5_XY[0], H.T5_XY[1] + 4.0, MD.FR_Z[1] + 52.0])       # the top screen box's middle (world)


def world(unit, local):
    return (PL[unit] @ np.append(np.asarray(local, float), 1.0))[:3]


def add_unit(sc: S.Scene, unit: str, steps: dict[str, str]) -> dict[str, list[str]]:
    """Each piece of `unit` into group '<unit>:<step>' (parent '<unit>:unit', which carries the placement). Pieces of
    the port ('machine') ride on '<unit>:port'. Returns {step: [actor names]}."""
    names: dict[str, list[str]] = {}
    for k, p in enumerate(PIECES):
        if p.unit != unit:
            continue
        st = "port" if p.kind == "machine" else steps.get(p.name, p.step or "box")
        g = f"{unit}:{st}"
        name = f"{unit}:{p.name}:{k}"
        sc.add(name, tess(p.shape), p.color, g, specular=0.3)
        names.setdefault(st, []).append(name)
        sc.parent[g] = f"{unit}:frame" if st == "port" else f"{unit}:unit"
        sc.gmat.setdefault(g, np.eye(4))
    sc.parent[f"{unit}:unit"] = f"{unit}:frame"
    sc.gmat[f"{unit}:frame"] = PL[unit]
    sc.gmat.setdefault(f"{unit}:unit", np.eye(4))
    return names


def fly(sc: S.Scene, group: str, names: list[str], along, dist: float):
    """update(u) that fades the group in and slides it `dist` along `along` (unit frame) into place."""
    a = np.asarray(along, float)

    def up(u):
        sc.gmat[group] = S.T(a * dist * (1 - u))
        sc.show(names, min(1.0, u * 2.5))
    return up


def chain(*fs):
    def up(u):
        for f in fs:
            f(u)
    return up


def new_scene(name, title) -> S.Scene:
    sc = S.Scene(name, title, mp4=False)
    S.load_machine(sc, hide=HIDE)
    sc.intro = 1.2
    return sc


# ================================================================================================= front
def front():
    sc = new_scene("front_unit_assembly", "Front port: two cameras and a 5 in screen on AMAZEMET's LED ring, no screws")
    N = add_unit(sc, "front", {"display_5in_hdmi": "bezel", "hq_camera_m12": "hq", "front_thumbscrew": "knob",
                               "front_pivot_screw": "pivot"})
    for st in ("hq", "knob"):                     # the HQ and the thumbscrew ride on the cradle when it tilts
        sc.parent[f"front:{st}"] = "front:tilt"
    for st in ("box", "cameras", "tilt", "hq", "knob", "pivot", "pi", "bezel"):
        sc.show(N[st], 0.0)
    off = 230.0
    sc.gmat["front:unit"] = S.T((0, 0, off))
    face = world("front", (0, 0, 0))
    out = world("front", (0, 0, off))
    R = PL["front"][:3, :3]
    cam_far = [tuple(face + np.array([-430.0, -760.0, 560.0])), tuple(face + np.array([0, 0, 40.0])), (0, 0, 1)]
    cam_unit = [tuple(out + np.array([-330.0, -330.0, 330.0])), tuple(out), (0, 0, 1)]
    # into the casing's open top, from the screen's side, a little toward 9 and 6 o'clock: both cameras side by side,
    # the cradle, its lever and the 9 o'clock wall (12 o'clock up)
    into = world("front", (-8.0, 0, off + 12.0))
    cam_into = [tuple(world("front", (-95.0, -165.0, off + 310.0))), tuple(into), tuple(R @ np.array([0, 1.0, 0]))]
    sc.cam = cam_far
    lab_ring = [("LED ring: 168 across,\n49 deep, 65 hole", world("front", (-70, 30, -25)), (0.12, 0.58)),
                ("switch pod", world("front", (100, 0, -20)), (0.86, 0.62))]
    sc.step("F.0", "The front port, as measured on 21 Dec: AMAZEMET's LED ring sits on the DN100 window nut; its axis "
            "rises 41 deg. The furnace's foot touches the ring's back edge, so the unit stays inside the ring's face.",
            1.5, hold=1.5, labels=lab_ring)
    sc.step("F.1", "The casing's bottom (black PETG): a 12-sided spigot in a TPU sleeve (teal), centered on its length, "
            "fits the ring's 12-sided hole. Its plate's only opening is the spigot's bore. Nothing screws into the ring "
            "or reaches down its sides.", 2.2, fly(sc, "front:box", N["box"], (0, 0, 1), 80.0), hold=0.8, cam_to=cam_unit,
            labels=[("TPU sleeve", world("front", (0, -33, off - 12)), (0.14, 0.72))])

    def cams(u):
        fly(sc, "front:cameras", N["cameras"], (0, 0, 1), 90.0)(u)
        sc.show(N["box"], 1.0 - 0.7 * min(1.0, u * 3))
    sc.step("F.2", "Camera 1, the Camera Module 3 Wide, square to the glass on the 3 o'clock side on a bridge across the "
            "spigot (M2 screws). Its ribbon (amber) leaves toward 6 o'clock: up the spigot's wall, across the plate "
            "and up the box's 6 o'clock wall, away from the HQ.", 2.0, cams, hold=0.8,
            cam_to=cam_into, labels=[("Camera Module 3 Wide", world("front", (H.F2_W_X, -20, off - 5)), (0.80, 0.30)),
                                     ("the Wide's ribbon", world("front", (H.F2_W_X, -38, off + 6.5)), (0.80, 0.78))])
    sc.step("F.3", "The HQ's cradle (gray, one flat print): a ring, a round tube on the tilt axis, and a lever plate "
            "with two M3 inserts against the 9 o'clock wall. The tube rests in an open half-circle holder on the "
            "plate.", 2.0,
            fly(sc, "front:tilt", N["tilt"], (0, 0, 1), 90.0), hold=0.8,
            labels=[("lever plate", world("front", (H.f2_wall_x() + 3, 0, off + H.F2_PIV_Z + 14)), (0.20, 0.30)),
                    ("round tube", world("front", (H.F2_TUBE_END - 4, 0, off + H.F2_PIV_Z + H.F2_TUBE_R)),
                     (0.38, 0.16)),
                    ("half-circle holder", world("front", (H.F2_HOLDER[0] + H.F2_HOLDER[1] / 2, -H.F2_TUBE_R - 2,
                                                           off + H.F2_PIV_Z - 2)), (0.16, 0.70)),
                    ("cradle ring", world("front", (H.F2_HQ_X, -24, off + H.F2_BOARD_Z - 4)), (0.62, 0.78))])
    sc.step("F.4", "Camera 2, the HQ Camera M12 with its 16 mm lens, screws onto the cradle's four bosses from behind "
            "(M2.5). Its lens mount sits in the ring, its tripod tab toward 12 o'clock.", 2.0,
            fly(sc, "front:hq", N["hq"], (0, 0, 1), 70.0), hold=0.8,
            labels=[("HQ Camera M12", world("front", (H.F2_HQ_X, -25, off + 30)), (0.62, 0.22))])

    def screws(u):
        fly(sc, "front:pivot", N["pivot"], (-1, 0, 0), 40.0)(u)
        fly(sc, "front:knob", N["knob"], (-1, 0, 0), 40.0)(u)
    sc.step("F.5", "From outside the 9 o'clock wall: an M3 pivot screw on the tilt axis, and an M3 thumbscrew through the "
            "arc slot, both into the lever's inserts.", 2.0, screws, hold=0.8,
            labels=[("pivot screw", world("front", (H.f2_wall_x() - 10, 0, off + H.F2_PIV_Z)), (0.18, 0.62)),
                    ("thumbscrew", world("front", (H.f2_wall_x() - 10, 0, off + H.F2_PIV_Z + H.F2_SLOT_R)),
                     (0.18, 0.28))])
    sc.step("F.6", "Pi 5 with its Active Cooler on four M2.5 inserts, over both cameras. Its USB-C power comes out of "
            "the bottom wall.", 1.8, fly(sc, "front:pi", N["pi"], (0, 0, 1), 90.0), hold=0.8, cam_to=cam_unit)

    def bez(u):
        fly(sc, "front:bezel", N["bezel"], (0, 0, 1), 90.0)(u)
        sc.show(N["box"], 0.3 + 0.7 * u)
    sc.step("F.7", "The 5 in HDMI screen sits in the casing's top, the bezel, which closes the box with four M3 screws "
            "into inserts.", 1.8, bez, hold=0.8)

    def on(u):
        sc.gmat["front:unit"] = S.T((0, 0, off * (1 - u)))
    sc.step("F.8", "Onto the ring: the spigot pushes into the hole and the plate sits on the ring's face. The port "
            "slopes, so the unit's own weight holds it on. Pull it straight off.", 2.5, on, hold=1.2,
            cam_to=cam_far, still=True)
    # the HQ swings through its range: seen from the 9 o'clock side, with the box and bezel see-through
    wall = world("front", (H.f2_wall_x() - 2.4, 0, 30))
    side = [tuple(wall + (R @ np.array([-420.0, -60.0, 140.0]))), tuple(world("front", (-20, 0, 5))),
            tuple(R @ np.array([0, 1.0, 0]))]
    lo, hi = H.F2_TILT_RANGE

    def swing(u):
        sc.show(N["box"] + N["bezel"] + N["pi"], 1.0 - 0.75 * min(1.0, u * 4))
        a = H.F2_TILT + (hi - H.F2_TILT) * math.sin(math.pi * 2 * u) if u < 0.5 else \
            H.F2_TILT + (lo - H.F2_TILT) * math.sin(math.pi * 2 * (u - 0.5))
        sc.gmat["front:tilt"] = H.f2_tilt_matrix(a - H.F2_TILT)
    sc.step("F.9", f"The HQ tilts {lo:+.0f} to {hi:+.0f} deg toward 12 o'clock and back: loosen the thumbscrew, slide it "
            "along the slot while watching the screen, and tighten it. The tube turns in its holder; nothing touches at "
            "any angle, and the Wide's ribbon stays 7 mm clear.", 4.0, swing,
            hold=0.6, cam_to=side)

    def back(u):
        sc.show(N["box"] + N["bezel"] + N["pi"], 0.25 + 0.75 * u)
    sc.step("F.10", "Drawn at -7.5 deg: aimed at the landing spot in the 8 Oct set-up, how the lab runs the stack now.",
            1.5, back, hold=1.2)
    return sc.save()


def door():
    sc = new_scene("door_unit_assembly", "Door window: one camera and the 5 in Touch Display 2, held by magnets")
    N = add_unit(sc, "door", {})
    for st in ("box", "cameras", "bezel"):
        sc.show(N[st], 0.0)
    plate = [n for n in N["port"] if "door_plate" in n or "hinge_plate" in n or "furnace_base" in n
             or "stack_flange" in n]
    sc.show(plate, 0.0)                      # the model has the door, stack and furnace already
    off = 220.0
    sc.gmat["door:unit"] = S.T((0, 0, off))
    face = world("door", (0, 0, 0))
    out = world("door", (0, 0, off))
    cam_far = [tuple(face + np.array([-700.0, -420.0, 330.0])), tuple(face + np.array([0, 0, -20.0])), (0, 0, 1)]
    cam_unit = [tuple(out + np.array([-300.0, -300.0, 260.0])), tuple(out), (0, 0, 1)]
    sc.cam = cam_far
    sc.step("D.0", "The door window, as measured: a DN40 nut (78 mm), 34.6 mm under the furnace and 8 mm above the "
            "stack's flange. A magnet holds on the nut and on the door.", 1.5, hold=1.5,
            labels=[("DN40 nut, 78", world("door", (0, 39, 0)), (0.20, 0.30)),
                    ("ultrasonic stack", world("door", (0, -110, -10)), (0.22, 0.80))])
    sc.step("D.1", "Printed box (black PETG): a skirt slips over the nut and four 8 x 3 mm magnets sit on its face. "
            "The box is offset up and toward the front, clear of the hinge plate and the flange.", 2.2,
            fly(sc, "door:box", N["box"], (0, 0, 1), 80.0), hold=0.8, cam_to=cam_unit)

    def cams(u):
        fly(sc, "door:cameras", N["cameras"], (0, 0, 1), 80.0)(u)
        sc.show(N["box"], 1.0 - 0.7 * min(1.0, u * 3))
    sc.step("D.2", "Camera Module 3 Wide on the window's axis, its lens 1 mm into the nut's opening.", 1.8, cams,
            hold=0.8)

    def bez(u):
        fly(sc, "door:bezel", N["bezel"], (0, 0, 1), 90.0)(u)
        sc.show(N["box"], 0.3 + 0.7 * u)
    sc.step("D.3", "The Pi 5 screws onto the Touch Display 2's back, as Raspberry Pi intends; the bezel holds the display "
            "and closes the box with four M3 screws.", 2.0, bez, hold=0.8)

    def on(u):
        sc.gmat["door:unit"] = S.T((0, 0, off * (1 - u)))
    sc.step("D.4", "Onto the window: the skirt centers it on the nut, the magnets hold it. Pull it off before opening "
            "the door.", 2.3, on, hold=1.6, cam_to=cam_far, still=True)
    return sc.save()


# =================================================================================================== top
def top():
    sc = new_scene("top_unit_assembly", "Lid window: Camera Module 3 on a magnetic arm from the cabinet's top")
    N = add_unit(sc, "top", {"top_screen_bezel": "sbezel", "touch_display_2_5in_top": "sbezel", "pi5_top": "spi",
                             "active_cooler_top": "spi", "top_standoffs": "spi", "top_screen_magnets": "smag",
                             "top_back_screws": "sscrew"})
    for st in N:
        sc.show(N[st], 0.0)
    for st in ("base", "arm", "pod"):
        sc.parent[f"top:{st}"] = "top:lift"
    sc.parent["top:lift"] = "top:unit"
    sc.gmat["top:lift"] = np.eye(4)
    sc.parent["top:spi"] = "top:sbezel"            # the Pi rides on the display once it is on its stand-offs
    sc.gmat.setdefault("top:sbezel", np.eye(4))
    # the line of sight, from the lens through the window to the melt (world, its own group)
    line = pv.Line(G["lens"], G["aim"]).tube(radius=2.0, n_sides=12)
    sc.add("sight", line, (0.85, 0.10, 0.08), "sightline", opacity=0.9, shown=False)
    base = G["base"]
    focal = (base + G["lens"]) / 2 + np.array([0, 0, 60.0])
    cam_a = [tuple(focal + np.array([-950.0, -1150.0, 560.0])), tuple(focal), (0, 0, 1)]
    cam_b = [tuple(focal + np.array([-700.0, -700.0, 300.0])), tuple(focal + np.array([0, -40.0, -30.0])), (0, 0, 1)]
    cam_lid = [tuple(focal + np.array([-1250.0, -1000.0, 900.0])), tuple(focal + np.array([0, 60.0, -60.0])),
               (0, 0, 1)]
    sc.cam = cam_a
    sc.step("T.0", "The lid window, as measured: 68 x 58 mm on a 45 deg facet. The arm stands on the blue cabinet, "
            "whose top is 1603 mm (63 1/8 in) off the floor.", 1.5, hold=1.2,
            labels=[("lid window", G["window"], (0.20, 0.40)),
                    ("cabinet top", base + np.array([60.0, 40.0, 0.0]), (0.85, 0.35))])
    sc.step("T.1", "A printed dock with four magnets sits on the cabinet top where Gage pointed. The Neoteck magnetic "
            "base slides into it, and its switch turns the magnet on.", 2.0,
            fly(sc, "top:base", N["base"], (0, 0, 1), 160.0), hold=0.6, cam_to=cam_b)
    sc.step("T.2", "The base's two arms (5 in and 4.5 in) lock with one knob. Its clamp holds a 3/8 in steel rod, "
            "10 in long.", 2.0, fly(sc, "top:arm", N["arm"], (0, 0, 1), 140.0), hold=0.6)
    sc.step("T.3", "Camera pod (ASA) on the rod's end: a Camera Module 3, its lens 200 mm from the window on the line "
            "to the melt. An M3 set screw holds it on the rod.", 2.0,
            fly(sc, "top:pod", N["pod"], -G["ey"], 120.0), hold=0.6)
    # the screen's box, put together on the cabinet top beside the dock: close up from the front left, then behind
    scr_front = [tuple(SCREEN + np.array([190.0, -390.0, 190.0])), tuple(SCREEN + np.array([0, -45.0, -20.0])),
                 (0, 0, 1)]
    scr_back = [tuple(SCREEN + np.array([-250.0, 340.0, 210.0])), tuple(SCREEN + np.array([0, 10.0, -5.0])), (0, 0, 1)]
    fb = fly(sc, "top:box", N["box"], (0, 0, 1), 120.0)
    sc.step("T.4", "The screen's box (orange PETG) stands on the cabinet top at its front edge, beside the dock: its "
            "foot reaches forward under the screen.", 1.8, fb, hold=0.6, cam_to=scr_front)

    def mags(u):
        fly(sc, "top:smag", N["smag"], (0, 0, 1), 70.0)(u)
        sc.show(N["box"], 1.0 - 0.6 * math.sin(math.pi * u))
    sc.step("T.5", "Four 8 x 3 mm magnets drop into blind pockets in the foot's top: two in front of the screen, two "
            "inside the box. 0.8 mm of the foot stays under each, so the steel pulls them in.", 2.0, mags, hold=0.6)
    out_y = -150.0

    def screen_in(u):
        sc.gmat["top:sbezel"] = S.T((0, out_y, 0))
        sc.show(N["sbezel"], min(1.0, u * 2.5))
        fly(sc, "top:spi", N["spi"], (0, 0, 1), 90.0)(max(0.0, min(1.0, (u - 0.3) / 0.7)))
    sc.step("T.6", "The Pi 5 with its Active Cooler goes on the Touch Display 2's back, on four M2.5 x 16 stand-offs in "
            "place of the display's screws. The display sits in the bezel, the door casing's.", 2.4, screen_in,
            hold=0.8)

    def close(u):
        sc.gmat["top:sbezel"] = S.T((0, out_y * (1 - u), 0))
    sc.step("T.7", "Screen, Pi and bezel close the box's open front; four M3 screws through the bezel into its inserts.",
            1.8, close, hold=0.6)

    def screws(u):
        fly(sc, "top:sscrew", N["sscrew"], (0, 1, 0), 60.0)(u)
        sc.show(N["box"], 1.0 - 0.55 * math.sin(math.pi * min(1.0, u * 1.2)))
    sc.step("T.8", "From behind: four M2.5 screws through the bosses in the back into the stand-offs, so the box, Pi "
            "and screen are one piece. The cooler breathes through the grille and funnel in the back.", 2.2, screws,
            hold=0.8, cam_to=scr_back)

    def cable(u):
        sc.show(N.get("cable", []), u)
    sc.step("T.9", "Raspberry Pi's 500 mm camera cable runs from the box's top along the rod to the camera.", 1.6,
            cable, hold=0.6, cam_to=cam_b)
    def sight(u):
        sc.show(["sight"], u)
    sc.step("T.10", f"The camera looks through the window to the melt, {G['below_level']:.0f} deg below level and "
            f"{G['off_normal']:.0f} deg off the window's normal, {G['melt_dist']:.0f} mm away.", 1.5, sight,
            hold=1.2, cam_to=cam_a, labels=[("line of sight", (G["lens"] + G["window"]) / 2, (0.18, 0.55))],
            still=True)
    hinge = np.asarray(MD.HINGE, float)
    def lid(u):
        sc.gmat["hood"] = S.R((0, -1, 0), 105.0 * math.sin(math.pi * u), hinge)
        sc.show(["sight"], 1.0 - min(1.0, 4 * u) if u < 0.5 else min(1.0, 4 * (u - 0.75)) if u > 0.75 else 0.0)
    sc.step("T.11", f"The lid opens and closes past the arm: in the model the nearest gap is {ARM_GAP:.0f} mm. Check "
            "it on the machine before the first run.", 3.2, lid, hold=0.4, cam_to=cam_lid)
    def lift(u):
        k = math.sin(math.pi * u)
        sc.gmat["top:lift"] = S.T((0, 0, 90.0 * k))
    sc.step("T.12", "To take it off, switch the magnet off and lift the base out of the dock. It goes back in the same "
            "spot, aimed as before, as long as the knob stays locked.", 2.6, lift, hold=1.2, cam_to=cam_a)
    return sc.save()


# ================================================================================================ stills
def stills(names=None):
    """The stills; names: only these views (default all)."""
    out = HERE / "renders"
    out.mkdir(exist_ok=True)
    sc = S.Scene("overall", "", size=(1600, 900), gif=False, mp4=False)
    S.load_machine(sc, hide=HIDE)
    for u in ("front", "door", "top"):
        N = add_unit(sc, u, {})
        if u == "door":
            sc.show([n for n in N["port"] if any(k in n for k in ("door_plate", "hinge_plate", "furnace_base",
                                                                  "stack_flange"))], 0.0)
    sc.add("sight", pv.Line(G["lens"], G["aim"]).tube(radius=2.0, n_sides=12), (0.85, 0.10, 0.08), "sightline")
    views = {
        "overall": [(-1500, -2600, 2250), (0, 0, 1250), (0, 0, 1)],
        "front_unit": [tuple(world("front", (0, 0, 0)) + np.array([-380.0, -620.0, 420.0])),
                       tuple(world("front", (0, 0, 20))), (0, 0, 1)],
        "door_unit": [tuple(world("door", (0, 0, 0)) + np.array([-560.0, -380.0, 260.0])),
                      tuple(world("door", (0, 0, 15))), (0, 0, 1)],
        "top_unit": [(-1000, -1300, 2300), tuple((G["post"] + G["lens"]) / 2 + np.array([0, 0, 40.0])), (0, 0, 1)],
        # the 5 in screen's box, close up: from the operator's side, and from behind on the left (the Active Cooler's
        # grille in the back, the louvers in the left wall, the USB-C hole and the camera cable's slot)
        "top_screen": [tuple(SCREEN + np.array([260.0, -560.0, 260.0])), tuple(SCREEN), (0, 0, 1)],
        "top_screen_back": [tuple(SCREEN + np.array([-430.0, 560.0, 300.0])), tuple(SCREEN), (0, 0, 1)],
    }
    for name, cam in views.items():
        if names and name not in names:
            continue
        sc.cam = cam
        sc.pl.camera_position = cam
        sc.pl.camera.view_angle = 30.0
        img = sc.render_base()
        from PIL import Image
        Image.fromarray(img).save(out / f"{name}.png", optimize=True)
        print("still", name)
    sc.pl.close()


def sections():
    """Each wall-mounted unit cut through its camera's axis, in its own frame, with the measured port."""
    from PIL import Image, ImageDraw
    out = HERE / "renders"
    cuts = {"front": (H.F2_HQ_X, 15.0, "Front unit, cut through the HQ Camera's axis (up: 12 o'clock)"),
            "door": (0.0, 10.0, "Door unit on the window nut, cut through its axis (up: up)")}
    import cadquery as cq
    for u, (x0, zc, title) in cuts.items():
        half = cq.Solid.makeBox(1000, 1000, 1000, cq.Vector(x0, -500, -500))
        pl = pv.Plotter(off_screen=True, window_size=(1400, 1000), lighting="light kit")
        pl.set_background("white")
        pl.enable_anti_aliasing("ssaa")
        for p in PIECES:
            if p.unit != u or p.name in ("door_plate", "hinge_plate", "furnace_base"):
                continue
            try:
                c = p.shape.intersect(half)
            except Exception:  # noqa: BLE001 - a failed boolean just leaves the piece out of the section
                continue
            if c is None or c.Volume() < 1e-3:
                continue
            pl.add_mesh(tess(c, 0.08), color=p.color, smooth_shading=True, specular=0.2)
        pl.camera_position = [(x0 - 1000, 0, zc), (x0, 0, zc), (0, 1, 0)]
        pl.camera.view_angle = 13.0
        img = Image.fromarray(pl.screenshot(return_img=True))
        pl.close()
        d = ImageDraw.Draw(img)
        d.text((24, 18), title, font=S.font(30, bold=True), fill=(20, 20, 24))
        img.save(out / f"{u}_section.png", optimize=True)
        print("section", u)


if __name__ == "__main__":
    which = sys.argv[1:] or ["stills", "sections", "front", "door", "top"]
    for w in which:                 # "stills:top_unit,top_screen" renders only those stills
        if w.startswith("stills:"):
            print(stills(w.split(":", 1)[1].split(",")))
            continue
        print({"front": front, "door": door, "top": top, "stills": stills, "sections": sections}[w]())
