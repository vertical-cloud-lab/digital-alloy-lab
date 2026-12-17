"""P5-kickbracket: the printed titanium F-22 cockpit kick-panel bracket in a forward-fuselage cockpit section.

Anchor mesh: the catalog reconstruction (grade C). Everything else is grade D, an envelope built from public
photographs and the aircraft's published size: the chined forward fuselage, the one-piece canopy, the cockpit tub
with side consoles, instrument panel, glareshield and HUD, the ejection seat, rudder pedals, side-stick and
throttle, and the kick panels in the footwell. The USAF photo (190116-F-OD616-0001) shows the bracket on riveted
floor structure under a lever bar; it is placed on the left kick-panel structure here, its exact station unknown.
No interior detail beyond what public photographs show is modeled.
"""
import math

import lib
from lib import M

PART_ID = "P5-kickbracket"
TITLE = "Printed titanium kick-panel bracket in an F-22 cockpit section"
SYSTEM = "F-22 forward fuselage cockpit section: tub, consoles, instrument panel, seat, canopy, kick panels"
STL = f"{lib.AERO}/f22-cockpit-kick-panel-bracket/f22-cockpit-kick-panel-bracket.stl"


def section(x, w, h, chine, zb):
    """Chined fuselage cross-section at station x: (x, y, z) loop, counter-clockwise seen from +X."""
    return [(x, 0, zb), (x, w * 0.42, zb + 0.06), (x, w / 2, zb + chine), (x, w * 0.36, zb + h * 0.78),
            (x, 0, zb + h), (x, -w * 0.36, zb + h * 0.78), (x, -w / 2, zb + chine), (x, -w * 0.42, zb + 0.06)]


def loft(name, secs, mat, parent):
    verts, faces = [], []
    n = len(secs[0])
    for s in secs:
        verts.extend(s)
    for k in range(len(secs) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    faces.append(tuple(range(n - 1, -1, -1)))
    last = len(secs) - 1
    faces.append(tuple(last * n + i for i in range(n)))
    return lib.mesh_obj(name, verts, faces, mat, smooth_angle=0, parent=parent)


def build():
    a = lib.Asm(PART_ID, TITLE)
    # X aft, Y right (pilot's right), Z up; cockpit floor near z = 0

    c = a.comp("fuselage", "Forward fuselage skin (chined)", role="occluder", explode=(0, 0, -0.9), order=0,
               grade="D")
    secs = [section(-3.2, 0.25, 0.30, 0.10, 0.05), section(-2.2, 0.95, 0.95, 0.35, -0.35),
            section(-1.0, 1.45, 1.15, 0.45, -0.55), section(0.4, 1.75, 1.20, 0.50, -0.62),
            section(1.6, 1.95, 1.25, 0.52, -0.65)]
    fus = loft("fuselage", secs, M("f22_gray"), c.root)
    lib.cut(fus, (6.0, 2.0, 1.2), (-0.8, -1.0, 0.45))

    c = a.comp("canopy", "One-piece canopy", role="occluder", explode=(0, 0, 0.9), order=9, grade="D")
    can = lib.lathe("canopy", [(0, -1.6), (0.25, -1.4), (0.42, -0.6), (0.45, 0.2), (0.40, 0.9), (0.2, 1.5), (0, 1.6)],
                    M("canopy"), seg=48, rot=(0, math.radians(90), 0), loc=(-0.2, 0, 0.55), parent=c.root)
    can.scale = (0.75, 1.0, 1.0)

    c = a.comp("tub", "Cockpit tub and floor", role="context", explode=(0, 0, -0.45), order=1, grade="D")
    lib.box("floor", (2.2, 0.80, 0.03), M("paint_gray"), loc=(-0.2, 0, -0.02), parent=c.root)
    for s in (-1, 1):
        lib.box(f"tub_wall{s}", (2.2, 0.03, 0.55), M("paint_gray"), loc=(-0.2, s * 0.41, 0.25), parent=c.root)

    c = a.comp("consoles", "Side consoles, throttle and side-stick", role="context", explode=(0, 0, 0.35), order=2,
               grade="D")
    for s in (-1, 1):
        lib.box(f"console{s}", (0.85, 0.16, 0.06), M("paint_dark"), loc=(0.35, s * 0.33, 0.52), parent=c.root,
                bevel=0.006)
    lib.box("throttle", (0.10, 0.05, 0.12), M("paint_dark"), loc=(0.25, -0.33, 0.6), rot=(0, math.radians(-15), 0),
            parent=c.root, bevel=0.01)
    lib.cyl("sidestick", 0.018, 0.14, M("paint_dark"), loc=(0.30, 0.33, 0.55), parent=c.root, seg=16)

    c = a.comp("panel", "Instrument panel, glareshield and HUD", role="context", explode=(-0.45, 0, 0.25), order=3,
               grade="D")
    lib.box("instrument_panel", (0.06, 0.74, 0.42), M("paint_dark"), loc=(-0.55, 0, 0.62),
            rot=(0, math.radians(-12), 0), parent=c.root)
    for i, (y, z, w) in enumerate(((0, 0.66, 0.2), (-0.22, 0.62, 0.15), (0.22, 0.62, 0.15), (-0.12, 0.47, 0.11),
                                   (0.12, 0.47, 0.11), (0, 0.80, 0.22))):
        lib.box(f"mfd{i}", (0.012, w, w * 0.8), lib.emissive("screen", (0.10, 0.35, 0.18), 1.2),
                loc=(-0.515, y, z), rot=(0, math.radians(-12), 0), parent=c.root)
    lib.box("glareshield", (0.32, 0.70, 0.05), M("paint_dark"), loc=(-0.62, 0, 0.86), parent=c.root, bevel=0.01)
    lib.box("hud", (0.01, 0.16, 0.14), M("glass"), loc=(-0.55, 0, 0.98), rot=(0, math.radians(20), 0), parent=c.root)

    c = a.comp("seat", "Ejection seat", role="context", explode=(0.6, 0, 0.4), order=4, grade="D")
    lib.box("seat_pan", (0.45, 0.48, 0.10), M("paint_dark"), loc=(0.55, 0, 0.32), parent=c.root, bevel=0.02)
    lib.box("seat_back", (0.12, 0.48, 0.80), M("paint_dark"), loc=(0.82, 0, 0.72), rot=(0, math.radians(-12), 0),
            parent=c.root, bevel=0.02)
    lib.box("headrest", (0.14, 0.30, 0.22), M("paint_dark"), loc=(0.90, 0, 1.20), rot=(0, math.radians(-12), 0),
            parent=c.root, bevel=0.02)
    lib.torus("ejection_handle", 0.07, 0.008, M("paint_yellow"), loc=(0.40, 0, 0.40), rot=(0, math.radians(80), 0),
              parent=c.root)

    c = a.comp("pedals", "Rudder pedals", role="context", explode=(-0.35, 0, -0.1), order=5, grade="D")
    for s in (-1, 1):
        lib.box(f"pedal{s}", (0.03, 0.10, 0.22), M("steel"), loc=(-0.85, s * 0.14, 0.20), rot=(0, math.radians(-25), 0),
                parent=c.root, bevel=0.005)

    c = a.comp("kick_panels", "Kick panels (footwell side structure)", role="occluder", explode=(0, -0.45, 0),
               order=6, grade="D")
    for s in (-1, 1):
        lib.box(f"kick_panel{s}", (0.70, 0.025, 0.40), M("paint_dark"), loc=(-0.70, s * 0.37, 0.22),
                parent=c.root, bevel=0.004)
    # the lever bar above the bracket in the USAF photo
    lib.box("lever_bar", (0.45, 0.025, 0.02), M("paint_dark"), loc=(-0.72, -0.30, 0.075), parent=c.root)

    c = a.comp("bracket", "Printed titanium kick-panel bracket (anchor)", role="anchor", explode=(0, -0.0, 0.45),
               order=7, grade="C", note="catalog reconstruction; station est.")
    lib.import_stl(STL, "kick_bracket", M("ti64"), parent=c.root)
    c.root.location = (-0.72, -0.335, 0.0)
    c.root.rotation_euler = (0, 0, 0)
    c.home = c.root.location.copy()
    return a


SHOTS = {
    "exploded": dict(az=-120, el=24, fill=0.92, lens=40, ghost=["kick_panels"]),
    "assembly": dict(az0=-140, az1=-110, el0=22, el1=30, lens0=35, lens1=60, end_fill=0.5,
                     ghost_final=["fuselage", "canopy", "consoles", "panel", "seat", "kick_panels", "pedals", "tub"],
                     ghost_on_arrive=["canopy", "fuselage", "tub", "kick_panels"], end_az=-100, end_el=35),
}
