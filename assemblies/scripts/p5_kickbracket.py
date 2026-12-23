"""P5-kickbracket: the printed titanium F-22 cockpit kick-panel bracket in a forward-fuselage cockpit section.

Anchor mesh: the catalog reconstruction (grade C). The canopy is grade B: its envelope is the published size of the
F-22's one-piece canopy, 140 in long, 45 in wide and 27 in tall. Everything else is grade D, an envelope built from
public photographs and the aircraft's published size: the chined forward fuselage and nose (a hollow skin, so the
cockpit opening shows the interior), the cockpit floor, side walls and forward bulkhead, the side consoles with
throttle and side-stick, the instrument panel with its six displays, glareshield and HUD, the ejection seat, the
rudder pedals, and the kick panels, the lower side walls of the footwell. The USAF photo (190116-F-OD616-0001) shows
the bracket on riveted floor structure under a lever bar; it is placed on the floor against the left kick panel
here, its exact station unknown. No interior detail beyond what public photographs show is modeled.
"""
import math

import bpy

import lib
from lib import M

PART_ID = "P5-kickbracket"
TITLE = "Printed titanium kick-panel bracket in an F-22 cockpit section"
SYSTEM = "F-22 forward fuselage cockpit section: tub, consoles, instrument panel, seat, canopy, kick panels"
STL = f"{lib.AERO}/f22-cockpit-kick-panel-bracket/f22-cockpit-kick-panel-bracket.stl"

IN = 0.0254
CANOPY_L, CANOPY_W, CANOPY_H = 140 * IN, 45 * IN, 27 * IN      # published envelope of the one-piece canopy
CANOPY_X0 = -1.85                                              # windscreen base (est.); X is aft
Z_RAIL = 0.77                                                  # canopy rail above the cockpit floor (est.)

# chined cross-sections: x, chine half-width, chine z, rail half-width, rail z, top z, keel half-width, keel z
STATIONS = [
    (-5.05, 0.010, 0.36, 0.006, 0.37, 0.38, 0.006, 0.35),
    (-4.55, 0.24, 0.34, 0.14, 0.47, 0.52, 0.10, 0.20),
    (-3.75, 0.58, 0.32, 0.33, 0.60, 0.68, 0.26, -0.02),
    (-2.80, 0.84, 0.32, 0.47, 0.71, 0.79, 0.38, -0.24),
    (-1.85, 0.99, 0.32, 0.55, 0.76, 0.84, 0.47, -0.40),
    (-0.60, 1.07, 0.32, 0.58, 0.77, 0.85, 0.52, -0.50),
    (0.80, 1.11, 0.32, 0.60, 0.78, 0.86, 0.55, -0.55),
    (2.20, 1.14, 0.32, 0.61, 0.80, 0.90, 0.57, -0.58),
    (3.00, 1.16, 0.32, 0.62, 0.81, 0.93, 0.58, -0.59),
]


def section(x, wc, zc, wr, zr, zt, wk, zk):
    """One chined cross-section as a loop of points (keel, chine, rail, top), counter-clockwise from +X."""
    right = [(x, wk, zk), (x, wc, zc), (x, wr, zr), (x, wr * 0.45, (zr + zt) / 2 + 0.02)]
    left = [(x, -y, z) for (x, y, z) in reversed(right)]
    return [(x, 0, zk - 0.01)] + right + [(x, 0, zt)] + left


def skin(name, secs, mat, parent, thick=0.012):
    """Open loft through the sections (a skin, not a solid), thickened inward."""
    verts, faces = [], []
    n = len(secs[0])
    for s in secs:
        verts.extend(s)
    for k in range(len(secs) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    ob = lib.mesh_obj(name, verts, faces, mat, smooth_angle=28, parent=parent)
    md = ob.modifiers.new("skin", "SOLIDIFY")
    md.thickness = thick
    md.offset = -1.0
    return ob


def canopy_shape(u):
    """Half-width and height of the canopy at fraction u (0 front, 1 aft) of its length."""
    a = 0.5 * CANOPY_W * max(math.sin(math.pi * min(max(u, 0), 1) ** 0.62), 0) ** 0.55
    b = CANOPY_H * max(math.sin(math.pi * min(max(u, 0), 1) ** 0.80), 0) ** 0.75
    return a, b


def canopy(name, mat, parent, nu=40, nth=24):
    verts, faces = [], []
    for i in range(nu + 1):
        u = i / nu
        x = CANOPY_X0 + u * CANOPY_L
        a, b = canopy_shape(u)
        for j in range(nth + 1):
            th = math.pi * j / nth
            verts.append((x, a * math.cos(th), Z_RAIL + b * math.sin(th)))
    w = nth + 1
    for i in range(nu):
        for j in range(nth):
            faces.append((i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j))
    ob = lib.mesh_obj(name, verts, faces, mat, smooth_angle=60, parent=parent)
    md = ob.modifiers.new("shell", "SOLIDIFY")
    md.thickness = 0.008
    return ob


def opening_cutter(fus, parent):
    """Cutter shaped like the canopy's footprint, so the skin opens exactly under the canopy."""
    pts = []
    for i in range(41):
        u = i / 40
        a, _ = canopy_shape(u)
        pts.append((CANOPY_X0 + u * CANOPY_L, -max(a, 0.004) - 0.004))
    pts += [(x, -y) for (x, y) in reversed(pts)]
    c = lib.prism("cockpit_cutter", pts, 1.5, None, loc=(0, 0, Z_RAIL - 0.05), parent=parent)
    c.display_type = "WIRE"
    c.hide_render = True
    c.hide_viewport = True
    c["is_cutter"] = 1
    md = fus.modifiers.new("cockpit_opening", "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.object = c
    md.solver = "EXACT"
    return c


def build():
    a = lib.Asm(PART_ID, TITLE)
    # X aft, Y right (pilot's right), Z up; cockpit floor at z = 0

    c = a.comp("fuselage", "Forward fuselage skin, chined, with nose", role="occluder", explode=(0, 0, -0.9),
               order=0, grade="D")
    fus = skin("fuselage", [section(*s) for s in STATIONS], M("f22_gray"), c.root)
    opening_cutter(fus, fus)
    # nose radome seam and the chine edge line read as panel lines
    lib.box("radome_seam", (0.01, 0.6, 0.4), M("paint_dark"), loc=(-3.75, 0, 0.30), parent=c.root)

    c = a.comp("canopy", "One-piece canopy (140 x 45 x 27 in)", role="occluder", explode=(0, 0, 0.9), order=9,
               grade="B")
    canopy("canopy", M("canopy"), c.root)

    c = a.comp("tub", "Cockpit floor, side walls and bulkheads", role="context", explode=(0, 0, -0.45), order=1,
               grade="D")
    lib.box("floor", (2.70, 0.86, 0.03), M("paint_gray"), loc=(0.0, 0, -0.015), parent=c.root)
    lib.box("fwd_bulkhead", (0.03, 0.86, 0.75), M("paint_gray"), loc=(-1.36, 0, 0.30), parent=c.root)
    lib.box("aft_bulkhead", (0.03, 0.86, 0.95), M("paint_gray"), loc=(1.36, 0, 0.45), parent=c.root)
    for s in (-1, 1):
        lib.box(f"side_wall{s}", (1.80, 0.03, 0.52), M("paint_gray"), loc=(0.45, s * 0.42, 0.26), parent=c.root)
        # floor stringers, as in the USAF photo of the bracket
        for k in range(3):
            lib.box(f"stringer{s}{k}", (2.6, 0.02, 0.025), M("paint_dark"), loc=(0.0, s * (0.12 + 0.11 * k), 0.012),
                    parent=c.root)

    c = a.comp("consoles", "Side consoles, throttle and side-stick", role="context", explode=(0, 0, 0.35), order=2,
               grade="D")
    for s in (-1, 1):
        lib.box(f"console{s}", (1.10, 0.15, 0.07), M("paint_dark"), loc=(0.45, s * 0.345, 0.555), parent=c.root,
                bevel=0.006)
        for k in range(4):
            lib.box(f"console_panel{s}{k}", (0.20, 0.11, 0.004),
                    lib.emissive("console_lit", (0.35, 0.30, 0.18), 0.4), loc=(0.05 + 0.26 * k, s * 0.345, 0.592),
                    parent=c.root)
    lib.box("throttle", (0.10, 0.05, 0.13), M("paint_dark"), loc=(0.22, -0.345, 0.66),
            rot=(0, math.radians(-15), 0), parent=c.root, bevel=0.01)
    lib.cyl("sidestick", 0.018, 0.15, M("paint_dark"), loc=(0.30, 0.345, 0.59), parent=c.root, seg=16)

    c = a.comp("panel", "Instrument panel (six displays), glareshield and HUD", role="context",
               explode=(-0.45, 0, 0.25), order=3, grade="D")
    tilt = math.radians(-14)
    lib.box("instrument_panel", (0.06, 0.80, 0.44), M("paint_dark"), loc=(-0.58, 0, 0.62), rot=(0, tilt, 0),
            parent=c.root, bevel=0.01)
    # one 8 x 8 in primary display, three 6.25 x 6.25 in, two 3 x 4 in up-front displays (published layout)
    disp = [(0.0, 0.58, 8 * IN, 8 * IN), (-0.22, 0.58, 6.25 * IN, 6.25 * IN), (0.22, 0.58, 6.25 * IN, 6.25 * IN),
            (0.0, 0.41, 6.25 * IN, 6.25 * IN), (-0.13, 0.77, 4 * IN, 3 * IN), (0.13, 0.77, 4 * IN, 3 * IN)]
    for i, (y, z, w, h) in enumerate(disp):
        lib.box(f"display{i}", (0.012, w, h), lib.emissive("screen", (0.10, 0.35, 0.18), 1.2),
                loc=(-0.548 - 0.25 * (z - 0.62) * math.tan(-tilt), y, z), rot=(0, tilt, 0), parent=c.root)
    lib.box("glareshield", (0.34, 0.76, 0.05), M("paint_dark"), loc=(-0.70, 0, 0.88), parent=c.root, bevel=0.01)
    lib.box("hud_combiner", (0.006, 0.17, 0.15), M("glass"), loc=(-0.60, 0, 1.00), rot=(0, math.radians(22), 0),
            parent=c.root)

    c = a.comp("seat", "Ejection seat", role="context", explode=(0.6, 0, 0.4), order=4, grade="D")
    lib.box("seat_bucket", (0.48, 0.50, 0.12), M("paint_dark"), loc=(0.62, 0, 0.30), parent=c.root, bevel=0.02)
    lib.box("seat_back", (0.13, 0.52, 0.86), M("paint_dark"), loc=(0.92, 0, 0.74), rot=(0, math.radians(-12), 0),
            parent=c.root, bevel=0.02)
    lib.box("headrest", (0.15, 0.32, 0.24), M("paint_dark"), loc=(1.02, 0, 1.24), rot=(0, math.radians(-12), 0),
            parent=c.root, bevel=0.02)
    for s in (-1, 1):
        lib.box(f"seat_rail{s}", (0.06, 0.04, 1.1), M("steel"), loc=(1.0, s * 0.28, 0.62),
                rot=(0, math.radians(-12), 0), parent=c.root)
    lib.torus("ejection_handle", 0.07, 0.009, M("paint_yellow"), loc=(0.40, 0, 0.40), rot=(0, math.radians(80), 0),
              parent=c.root)

    c = a.comp("pedals", "Rudder pedals", role="context", explode=(-0.35, 0, -0.1), order=5, grade="D")
    for s in (-1, 1):
        lib.box(f"pedal{s}", (0.03, 0.11, 0.24), M("steel"), loc=(-1.12, s * 0.15, 0.22),
                rot=(0, math.radians(-25), 0), parent=c.root, bevel=0.005)
        lib.box(f"pedal_arm{s}", (0.30, 0.03, 0.03), M("steel"), loc=(-1.24, s * 0.15, 0.30), parent=c.root)

    c = a.comp("kick_panels", "Kick panels (footwell side walls)", role="occluder", explode=(-0.25, 0, 0.15),
               order=6, grade="D")
    for s in (-1, 1):
        lib.box(f"kick_panel{s}", (0.90, 0.025, 0.42), M("paint_gray"), loc=(-0.90, s * 0.40, 0.21),
                parent=c.root, bevel=0.004)
        for k in range(5):     # rivet rows
            lib.box(f"kick_rivets{s}{k}", (0.80, 0.004, 0.006), M("steel"), loc=(-0.90, s * 0.386, 0.05 + 0.08 * k),
                    parent=c.root)
    # the lever bar above the bracket in the USAF photo
    lib.box("lever_bar", (0.45, 0.025, 0.02), M("paint_dark"), loc=(-0.72, -0.255, 0.06), parent=c.root)

    c = a.comp("bracket", "Printed titanium kick-panel bracket (anchor)", role="anchor", explode=(-0.1, -0.55, 0.55),
               order=7, grade="C", note="catalog reconstruction; station est.")
    lib.import_stl(STL, "kick_bracket", M("ti64"), parent=c.root)
    c.root.location = (-0.72, -0.335, 0.0)
    c.root.rotation_euler = (0, 0, 0)
    c.home = c.root.location.copy()
    bpy.context.view_layer.update()
    return a


SHOTS = {
    "exploded": dict(az=-125, el=26, fill=0.92, lens=40, ghost=["kick_panels"]),
    # the end shot looks down into the left footwell from above the right console, with the kick panel and floor
    # solid again, so the bracket ends in its real surroundings rather than in an X-ray
    "assembly": dict(az0=-140, az1=-110, el0=26, el1=36, lens0=35, lens1=35, end_fill=0.10,
                     ghost_final=["fuselage", "canopy", "consoles", "panel", "seat", "pedals"],
                     ghost_on_arrive=["canopy", "fuselage", "tub", "kick_panels"], solid_final=["tub", "kick_panels"],
                     end_az=25, end_el=50, end_orbit=6),
}
