#!/usr/bin/env python3
"""Assembly animations and stills of the three housings on the rePowder model (viz3d/).

Each unit is put together off the machine, then pushed onto its window; the top unit is built up on the cabinet and
swung to its parked dimple and back while the lid opens. The housings are housings.py's parts, placed with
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
    sc = new_scene("front_unit_assembly", "Front port: two cameras and a 5 in screen on AMAZEMET's LED ring")
    N = add_unit(sc, "front", {"display_5in_hdmi": "bezel"})
    for st in ("box", "cameras", "pi", "bezel"):
        sc.show(N[st], 0.0)
    off = 230.0
    sc.gmat["front:unit"] = S.T((0, 0, off))
    face = world("front", (0, 0, 0))
    out = world("front", (0, 0, off))
    cam_far = [tuple(face + np.array([-430.0, -760.0, 560.0])), tuple(face + np.array([0, 0, 40.0])), (0, 0, 1)]
    cam_unit = [tuple(out + np.array([-330.0, -330.0, 330.0])), tuple(out), (0, 0, 1)]
    sc.cam = cam_far
    lab_ring = [("LED ring: 168 across,\n49 deep, 65 hole", world("front", (-70, 30, -25)), (0.12, 0.58)),
                ("switch pod", world("front", (100, 0, -20)), (0.86, 0.62))]
    sc.step("F.0", "The front port, as measured on 21 Dec: AMAZEMET's LED ring sits on the DN100 window nut; its axis "
            "rises 41 deg. The furnace's foot touches the ring's back edge, so the unit stays inside the ring's face.",
            1.5, hold=1.5, labels=lab_ring)
    sc.step("F.1", "Printed box (black PETG). Its base plate sits on the ring's 140 mm face; a round spigot drops into "
            "the ring's 65 mm hole.", 2.0, fly(sc, "front:box", N["box"], (0, 0, 1), 80.0), hold=0.8,
            cam_to=cam_unit)

    def cams(u):
        fly(sc, "front:cameras", N["cameras"], (0, 0, 1), 90.0)(u)
        sc.show(N["box"], 1.0 - 0.7 * min(1.0, u * 3))
    sc.step("F.2", "HQ Camera (M12, 16 mm lens) and Camera Module 3 Wide on their bosses, lenses down through the "
            "plate into the ring's hole; 35 mm above the glass.", 2.0, cams, hold=1.0,
            labels=[("HQ M12", world("front", (H.F_XQ, -12, 0)), (0.15, 0.35)),
                    ("Module 3 Wide", world("front", (H.F_XW, -12, 0)), (0.85, 0.40))])
    sc.step("F.3", "Pi 5 with its Active Cooler on four M2.5 inserts, over the cameras. Its USB-C power comes out of the "
            "bottom wall.", 1.8, fly(sc, "front:pi", N["pi"], (0, 0, 1), 90.0), hold=0.8)

    def bez(u):
        fly(sc, "front:bezel", N["bezel"], (0, 0, 1), 90.0)(u)
        sc.show(N["box"], 0.3 + 0.7 * u)
    sc.step("F.4", "The 5 in HDMI screen sits in the bezel, which closes the box with four M3 screws into inserts.",
            1.8, bez, hold=0.8)

    def on(u):
        sc.gmat["front:unit"] = S.T((0, 0, off * (1 - u)))
    sc.step("F.5", "Onto the ring: the spigot centers it; four M4 screws for plastic go into the ring's face (drill "
            "through the plate's holes). The pod and its switch stay clear.", 2.5, on, hold=1.6, cam_to=cam_far,
            still=True)
    mid = world("front", (0, 0, 30))
    side = [tuple(mid + np.array([-820.0, -260.0, 160.0])), tuple(mid + np.array([0, -10.0, -30.0])), (0, 0, 1)]
    sc.step("F.6", "From the side: the unit stands 62 mm off the ring along the port's axis, and the screen faces the "
            "operator, tipped back 41 deg.", 2.5, cam_to=side, hold=1.5)
    return sc.save()


# ================================================================================================== door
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
    sc = new_scene("top_unit_assembly", "Lid window: HQ Camera on a swing arm from the cabinet's top")
    N = add_unit(sc, "top", {})
    for st in N:
        sc.show(N[st], 0.0)
    for st in ("hub", "arm", "pod", "box"):
        sc.parent[f"top:{st}"] = "top:swing"
    sc.parent["top:swing"] = "top:unit"
    sc.gmat["top:swing"] = np.eye(4)
    # the line of sight, from the lens through the window to the melt (world, its own group)
    line = pv.Line(G["lens"], G["aim"]).tube(radius=2.0, n_sides=12)
    sc.add("sight", line, (0.85, 0.10, 0.08), "sightline", opacity=0.9, shown=False)
    post = G["post"]
    focal = (post + G["lens"]) / 2 + np.array([0, 0, 60.0])
    cam_a = [tuple(focal + np.array([-950.0, -1150.0, 560.0])), tuple(focal), (0, 0, 1)]
    cam_b = [tuple(focal + np.array([-760.0, -760.0, 260.0])), tuple(focal + np.array([0, -60.0, -40.0])), (0, 0, 1)]
    cam_park = [tuple(focal + np.array([-1250.0, -1000.0, 900.0])), tuple(focal + np.array([0, 60.0, -60.0])),
                (0, 0, 1)]
    sc.cam = cam_a
    sc.step("T.0", "The lid window, as measured: 68 x 58 mm on a 45 deg facet. The arm stands on the blue cabinet, "
            "whose top is 1603 mm (63 1/8 in) off the floor.", 1.5, hold=1.2,
            labels=[("lid window", G["window"], (0.20, 0.40)),
                    ("cabinet top", post + np.array([60.0, 40.0, 0.0]), (0.85, 0.35))])
    sc.step("T.1", "Switchable magnetic base on the cabinet's top, and a 5/8 in aluminum post screwed into it.", 1.8,
            fly(sc, "top:base", N["base"], (0, 0, 1), 160.0), hold=0.6)
    sc.step("T.2", "Printed detent collar (clamped, M4) and hub (turns on the post; M6 ball plunger into the collar's "
            "dimples), with a shaft collar on top.", 1.8, fly(sc, "top:hub", N["hub"], (0, 0, 1), 120.0), hold=0.6,
            cam_to=cam_b)
    h = G["heading"]
    sc.step("T.3", "A 500 mm 2020 extrusion slides into the hub; an M5 into a T-nut locks it.", 1.8,
            fly(sc, "top:arm", N["arm"], -h, 300.0), hold=0.6)
    sc.step("T.4", "Camera pod (ASA or PA6-CF): HQ Camera, 16 mm C lens, hot mirror and ND, on a yoke that tilts and "
            "pans on two M5 bolts. Lens 200 mm from the window.", 2.0,
            fly(sc, "top:pod", N["pod"], (0, 0, -1), 120.0), hold=0.6)
    sc.step("T.5", "Display box at the tip: the Pi 5 behind a 2.8 in DSI screen, facing the operator, on one M5.", 1.8,
            fly(sc, "top:box", N["box"], (0, 0, -1), 120.0), hold=0.6)

    def sight(u):
        sc.show(["sight"], u)
    sc.step("T.6", f"The camera looks through the window to the melt, {G['below_level']:.0f} deg below level and "
            f"{G['off_normal']:.0f} deg off the window's normal.", 1.5, sight, hold=1.2, cam_to=cam_a,
            labels=[("line of sight", (G["lens"] + G["window"]) / 2, (0.18, 0.55))], still=True)

    def park(u):
        sc.gmat["top:swing"] = S.R((0, 0, 1), H.T_PARK * u)
        sc.show(["sight"], 1.0 - u)
    sc.step("T.7", "For loading the crucible, swing the arm back over the cabinet: it clicks into the parked dimple, "
            "90 deg round.", 2.2, park, hold=0.6, cam_to=cam_park)
    hinge = np.asarray(MD.HINGE, float)

    def lid(u):
        sc.gmat["hood"] = S.R((0, -1, 0), 105.0 * math.sin(math.pi * u), hinge)
    sc.step("T.8", "The lid opens and closes under the parked arm.", 3.0, lid, hold=0.4)

    def back(u):
        sc.gmat["top:swing"] = S.R((0, 0, 1), H.T_PARK * (1 - u))
        sc.show(["sight"], u)
    sc.step("T.9", "Swing it back: it clicks into the working dimple, and the camera is aimed as before.", 2.2, back,
            hold=1.5, cam_to=cam_a)
    return sc.save()


# ================================================================================================ stills
def stills():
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
    }
    for name, cam in views.items():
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
    cuts = {"front": (H.F_XQ, 5.0, "Front unit on the LED ring, cut through the HQ Camera (up: 12 o'clock)"),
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
    for w in which:
        print({"front": front, "door": door, "top": top, "stills": stills, "sections": sections}[w]())
