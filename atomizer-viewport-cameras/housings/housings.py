#!/usr/bin/env python3
"""Printed housings for the three rePowder viewport camera units (issue #147), in CadQuery.

Every number measured on the machine is in MEAS below, with the photo or comment it came from; every bought part is
drawn to its maker's published size (the functions under "bought parts"). Each unit is built in its own frame, so a
measurement that changes only moves what touches it:

* front: origin at the center of the LED ring's front face, +z out along the port's axis (toward the operator),
  +y toward 12 o'clock (the furnace), +x toward 3 o'clock (the switch pod);
* door: origin at the center of the door window's nut face, +z out of the door, +y up, +x toward the door's front
  edge (the star knob);
* top: world axes, origin on the post's axis on top of the blue cabinet.

    python housings.py          # -> exports/<unit>_unit.step, exports/stl/*.stl, exports/parts.json

place() puts each unit on the machine model in viz3d/ (also used by animate.py).
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import cadquery as cq
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "exports"

# ---------------------------------------------------------------------------------------------- measured on the machine
# Gage Erickson's photos and comments on #147: 21 Dec 2026, first set (IMG_0809-0821, read in ../measure/2026-12-21-photos)
# and second set (IMG_0826-0829, read in ../measure/2026-12-22-photos). "est." = not measured, an estimate to check.
MEAS = dict(
    ring_af=(168.0, "LED ring across flats: 12 sides of 45 mm (IMG_0810); 170 across by tape (IMG_0809)"),
    ring_depth=(49.0, "LED ring depth, front face to back edge: A = 49 (comment); 48.x on the caliper (IMG_0826)"),
    ring_face=(140.0, "LED ring's front face across: 140.04 on the caliper (IMG_0828); dished toward the hole"),
    ring_hole=(65.0, "hole through the LED ring (IMG_0812)"),
    ring_glass=(35.0, "LED ring's front edge down to the glass (comment)"),
    pod=((85.0, 30.0), "switch pod footprint, along the ring's edge x out from it (IMG_0811); at 3 o'clock (IMG_0821)"),
    pod_depth=(46.0, "switch pod depth: 45.9 on the caliper (IMG_0827); read as the pod, the ring being A"),
    port_nut=(148.1, "front port nut, DIN 11851 DN100 (IMG_0813)"),
    port_glass=(99.0, "front port clear glass (IMG_0814)"),
    port_tilt=(41.0, "front port's slope (comment), read as its axis rising 41 deg from level"),
    furnace_gap=(0.0, "D: the furnace foot touches the LED ring's back edge at the top (comment)"),
    door_nut=(78.0, "door window nut, DIN 11851 DN40 (IMG_0818)"),
    door_open=(36.9, "door window clear opening inside the PTFE ring (IMG_0816)"),
    door_above=(34.6, "door window nut's top up to the furnace above: 34.57 on the caliper (IMG_0829)"),
    door_below=(8.0, "door window nut's bottom down to the stack's flange: about 8 (comment)"),
    door_hinge_side=(27.0, "door window nut's edge to the hinge plate, scaled off IMG_0829 (est.)"),
    door_knob_side=(70.0, "door window nut's edge to the star knob, scaled off IMG_0829 (est.)"),
    door_nut_proud=(25.0, "how far the door window's nut stands off the door (est., not measured)"),
    lid_window=((68.0, 58.0), "lid window opening, J x K (comment)"),
    lid_slope=(45.0, "lid window's slope (comment)"),
    cabinet_top=(1603.4, "top of the blue cabinet above the floor: 63 1/8 in (comment)"),
)
M = {k: v[0] for k, v in MEAS.items()}

# ------------------------------------------------------------------------------------------------ fits and print rules
FIT = 0.4            # clearance a side on a sliding fit (printed PETG/ASA)
WALL = 2.4           # walls: six perimeters of a 0.4 mm nozzle
INSERT_M3 = 4.0      # hole for an M3 heat-set insert (M3 x 5.7)
INSERT_M25 = 3.6     # hole for an M2.5 heat-set insert (M2.5 x 4)
PILOT_M2 = 1.8       # M2 self-tapping into a printed boss
MAGNET = (8.0, 3.0)  # N52 disc magnets, diameter x thickness


# ---------------------------------------------------------------------------------------------------- small helpers
def box(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def rbox(cx, cy, w, h, z0, z1, r) -> cq.Workplane:
    """A box w x h centered on (cx, cy), from z0 to z1, its vertical edges rounded to r."""
    b = cq.Workplane("XY").box(w, h, z1 - z0, centered=(True, True, False)).translate((cx, cy, z0))
    return b.edges("|Z").fillet(r) if r > 0 else b


def cyl(d, z0, z1, x=0.0, y=0.0) -> cq.Workplane:
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def ngon(n, af, z0, z1, rot=0.0) -> cq.Workplane:
    """A regular n-gon prism, af across flats, a flat at the top (+y) unless rotated."""
    circ = af / math.cos(math.pi / n)
    return (cq.Workplane("XY").polygon(n, circ).extrude(z1 - z0)
            .rotate((0, 0, 0), (0, 0, 1), 180.0 / n + rot).translate((0, 0, z0)))


def holes(wp: cq.Workplane, pts, d, z0, z1) -> cq.Workplane:
    for x, y in pts:
        wp = wp.cut(cyl(d, z0, z1, x, y))
    return wp


def frame_matrix(origin, ex, ey, ez) -> np.ndarray:
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = ex, ey, ez, origin
    return m


def unit(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def moved(shape: cq.Shape, m: np.ndarray) -> cq.Shape:
    """Shape moved by the rigid 4 x 4 matrix m."""
    return shape.moved(cq.Location(_gp_trsf(m)))


def _gp_trsf(m: np.ndarray):
    from OCP.gp import gp_Trsf
    t = gp_Trsf()
    t.SetValues(*[float(m[i, j]) for i in range(3) for j in range(4)])
    return t


# ----------------------------------------------------------------------------------------------------- bought parts
# Each in its own frame. Cameras look down -z with the board's front face at z = 0; boards and displays are centered.

def pi5() -> cq.Workplane:
    """Raspberry Pi 5 with the Active Cooler, from Raspberry Pi's mechanical drawing: board 85 x 56, four M2.5 holes
    (2.7) 3.5 mm in from each corner, so 58 x 49 apart. Bottom face at z = 0, parts on top; USB and Ethernet at +x."""
    b = rbox(0, 0, 85, 56, 0, 1.6, 3.0)
    b = holes(b, PI5_HOLES, 2.7, -1, 3)
    b = b.union(box(22.5, 44.5, -25.5, 25.5, 1.6, 17.6))           # 2 x USB stacks + Ethernet, past the edge
    b = b.union(box(-36, 16, -21, 19, 1.6, 11.6))                  # Active Cooler: fin block and fan over the SoC
    b = b.union(box(-25.5, 25.5, 21.5, 26.5, 1.6, 10.1))           # 40-pin header along the top edge
    b = b.union(box(-35.8, -26.8, -29.5, -22, 1.6, 4.9))          # USB-C power
    for x in (-16.7, -3.3):                                         # micro-HDMI 0 and 1
        b = b.union(box(x - 3.75, x + 3.75, -29, -21, 1.6, 5.1))
    return b


PI5_HOLES = [(sx * 29.0, sy * 24.5) for sx in (-1, 1) for sy in (-1, 1)]


def hq_camera(m12: bool) -> cq.Workplane:
    """HQ Camera (IMX477), from Raspberry Pi's drawing: board 38 x 38, four M2.5 holes 30 x 30 apart. The C/CS
    version has the 36 mm mount ring (with the C adapter, 15 mm); the M12 version a lens holder with an M12 lens."""
    b = rbox(0, 0, 38, 38, 0, 1.6, 1.0)
    b = holes(b, HQ_HOLES, 2.7, -1, 3)
    b = b.union(box(-7, 7, -17.5, -12.5, 1.6, 4.5))                # FPC connector, bottom edge, back side
    if m12:
        b = b.union(rbox(0, 0, 20, 20, -9, 0, 1.0))               # M12 holder (its base on the board)
        b = b.union(cyl(14.0, -25, -9))                             # 16 mm M12 lens, about 14 across
    else:
        b = b.union(cyl(36.0, -15, 0))                              # CS mount ring + C-CS adapter
        b = b.union(cyl(39.0, -65, -15))                            # 16 mm C-mount lens (39 x 50)
        b = b.union(cyl(40.5, -77, -65))                            # hot mirror + variable ND, front-thread filters
    return b


HQ_HOLES = [(sx * 15.0, sy * 15.0) for sx in (-1, 1) for sy in (-1, 1)]


def cm3_wide() -> cq.Workplane:
    """Camera Module 3 Wide, from Raspberry Pi's drawing: board 25 x 24, four M2 holes 21 x 12.5 apart, 12.4 deep
    overall. Origin on the lens axis; the lens sits 9.46 mm below the board's top edge, the holes 2 mm in."""
    b = box(-12.5, 12.5, -14.54, 9.46, 0, 1.0)
    b = holes(b, CM3_HOLES, 2.2, -1, 2)
    b = b.union(box(-4.5, 4.5, -4.5, 4.5, -6.0, 0))                 # sensor and lens housing
    b = b.union(cyl(8.5, -11.4, -6.0))                              # wide lens
    b = b.union(box(-8.0, 8.0, -14.54, -10.0, 1.0, 3.5))            # FPC connector, back side
    return b


CM3_HOLES = [(sx * 10.5, y) for sx in (-1, 1) for y in (7.46, -5.04)]


def display(w, h, t, aw, ah) -> cq.Workplane:
    """A display module: outline w x h, t deep, front face at z = 0 facing +z, active area aw x ah (centered)."""
    d = box(-w / 2, w / 2, -h / 2, h / 2, -t, -0.6)
    return d.union(box(-aw / 2, aw / 2, -ah / 2, ah / 2, -0.6, 0.0))


# Elecrow 5 in HDMI (B07FDYXPT7): outline 121.11 x 95.24 (sgbaird, 11 Nov); 800 x 480, active 108 x 65 (PR #189);
#   15 deep with its connectors (est.).
ELECROW5 = dict(w=121.11, h=95.24, t=15.0, aw=108.0, ah=65.0)
# Raspberry Pi Touch Display 2, 5 in: outline 143.5 x 91.5, 16 deep, viewing area 111.5 x 63 (Raspberry Pi's
#   documentation); the Pi screws onto its back, on four corner stand-offs.
TD2_5 = dict(w=143.5, h=91.5, t=16.0, aw=111.5, ah=63.0)
# Waveshare 2.8 in DSI, 480 x 640: active 43.2 x 57.6 (0.09 mm pixels); its outline is only on a drawing, 62 x 86 x 8
#   assumed as in PR #189. Check it before printing the top unit's bezel.
WS28 = dict(w=62.0, h=86.0, t=8.0, aw=43.2, ah=57.6)


# ---------------------------------------------------------------------------------------------- parts list structure
@dataclass
class Piece:
    name: str            # file name: <unit>_<part>
    unit: str            # front | door | top
    shape: cq.Shape      # in the unit's frame
    kind: str            # print | bought | machine
    color: tuple
    note: str = ""
    step: str = ""       # animation step it arrives in
    material: str = ""
    print_shape: cq.Shape | None = None   # the STL's orientation, when it differs from the mounted one


PRINT_COL = {"front": (0.16, 0.17, 0.19), "door": (0.16, 0.17, 0.19), "top": (0.80, 0.42, 0.12)}
PCB = (0.10, 0.45, 0.22)
ALU = (0.72, 0.74, 0.77)
BLACK = (0.08, 0.08, 0.09)
GLASS = (0.18, 0.30, 0.45)
MAGNET_COL = (0.55, 0.56, 0.60)
MACH = (0.33, 0.34, 0.37)
STEEL = (0.78, 0.79, 0.81)


def display_bezel(d: dict, border: float, face: float, screw_pts, unit_name: str):
    """A bezel that holds the display in a pocket: outline (display + 2 FIT + 2 border), the pocket as deep as the
    display, a face `face` thick with a window over the active area. Its back sits on the box rim at z = 0."""
    pw, ph = d["w"] + 2 * FIT, d["h"] + 2 * FIT
    ow, oh = pw + 2 * border, ph + 2 * border
    t = d["t"]
    bz = rbox(0, 0, ow, oh, 0, t + face, 4.0)
    bz = bz.cut(box(-pw / 2, pw / 2, -ph / 2, ph / 2, -1, t))
    bz = bz.cut(rbox(0, 0, d["aw"] + 1.0, d["ah"] + 1.0, t - 1, t + face + 1, 1.0))
    bz = holes(bz, screw_pts, 3.4, -1, t + face + 1)
    bz = holes(bz, screw_pts, 6.2, t + face - 2.0, t + face + 1)      # counterbore for M3 pan heads
    return bz, (ow, oh)


# ======================================================================================================== front unit
# Screwed to the front face of AMAZEMET's LED ring (soft plastic: Gage, 21 Dec, says it may be modified), located by a
# round spigot in the ring's 65 mm hole. The furnace foot touches the ring's back edge (D = 0), so nothing goes over
# the ring's top or behind its face: the whole unit stays inside the ring's face (140) seen along the axis.
F_XQ, F_XW = -16.0, 18.0            # HQ (M12) and Camera Module 3 Wide lens axes, either side of the port's axis
F_ZCAM = 10.0                       # both camera boards' front faces (at their centers), above the ring face
F_HQ_TILT = 6.0                     # the HQ is tipped this far toward 6 o'clock, so it sees where the stream lands in
                                    # the measured set-up (8.6 deg below the port's axis; its picture is +-8.4 deg tall)
F_ZPI = 22.0                        # Pi 5 board's underside
F_PLATE = 4.0                       # base plate on the ring face
F_SPIGOT = (M["ring_hole"] - 2 * FIT, 8.0)     # round spigot (fits the 12-gon hole's flats), depth into the hole
F_BORDER = 6.5                      # bezel border round the display pocket
F_BOXZ = 45.0                       # top of the box = back of the display
F_RING_SCREWS = [(sx * 16.0, sy * 61.5) for sx in (-1, 1) for sy in (-1, 1)]   # into the ring face, r 63.5


def front_unit() -> list[Piece]:
    d = ELECROW5
    ow, oh = d["w"] + 2 * FIT + 2 * F_BORDER, d["h"] + 2 * FIT + 2 * F_BORDER
    bez_pts = [(sx * 40.0, sy * (oh / 2 - F_BORDER / 2 - 0.6)) for sx in (-1, 1) for sy in (-1, 1)]
    # --- box: base plate (12 sides, inside the ring face), spigot, walls, bosses, holes
    plate_af = M["ring_face"] - 2.0
    shell = ngon(12, plate_af, 0, F_PLATE)
    shell = shell.union(rbox(0, 0, ow, oh, 0, F_BOXZ, 4.0))
    shell = shell.cut(rbox(0, 0, ow - 2 * WALL, oh - 2 * WALL, F_PLATE, F_BOXZ + 1, 2.0))
    sp_d, sp_h = F_SPIGOT
    shell = shell.union(cyl(sp_d, -sp_h, 0)).cut(cyl(sp_d - 2 * WALL, -sp_h - 1, 0.5))
    # camera bosses (from the plate to the boards' front faces) and lens openings through the plate
    hq_bosses = None
    for x, y in HQ_HOLES:
        b = cyl(6.0, F_PLATE - 0.5, F_ZCAM + 4, F_XQ + x, y)
        hq_bosses = b if hq_bosses is None else hq_bosses.union(b)
    behind = box(F_XQ - 40, F_XQ + 40, -40, 40, 0, 30).translate((0, 0, F_ZCAM)).rotate(
        (F_XQ, 0, F_ZCAM), (F_XQ + 1, 0, F_ZCAM), -F_HQ_TILT)          # everything behind the tipped board's face
    shell = shell.union(hq_bosses.cut(behind))
    for x, y in CM3_HOLES:
        shell = shell.union(cyl(4.6, F_PLATE - 0.5, F_ZCAM, F_XW + x, y))
    # Pi 5 bosses: on the plate, between the cameras
    for x, y in PI5_HOLES:
        shell = shell.union(cyl(6.4, F_PLATE - 0.5, F_ZPI, x, y))
    # bezel screw bosses on the top and bottom walls
    for x, y in bez_pts:
        shell = shell.union(cyl(7.5, F_BOXZ - 12, F_BOXZ, x, y)).union(
            box(x - 3.75, x + 3.75, y, math.copysign(oh / 2 - 0.5, y), F_BOXZ - 12, F_BOXZ))
    shell = shell.cut(rbox(F_XQ, 0, 23.0, 23.0, -1, F_PLATE + 0.6, 1.0))          # M12 holder through the plate
    shell = shell.cut(box(F_XW - 5.2, F_XW + 5.2, -5.2, 5.2, -1, F_PLATE + 0.6))  # Module 3's lens housing
    shell = holes(shell, [(F_XQ + x, y) for x, y in HQ_HOLES], 2.2, 0.5, F_ZCAM + 5)
    shell = holes(shell, [(F_XW + x, y) for x, y in CM3_HOLES], PILOT_M2, 0.5, F_ZCAM + 1)
    shell = holes(shell, PI5_HOLES, INSERT_M25, F_ZPI - 5, F_ZPI + 1)
    shell = holes(shell, bez_pts, INSERT_M3, F_BOXZ - 7, F_BOXZ + 1)
    # ring screws (4 x M4 thread-forming, through the plate outside the box) and their heads' seats
    shell = holes(shell, F_RING_SCREWS, 4.5, -1, F_PLATE + 1)
    # cable exit (USB-C, bottom wall, under the Pi's power socket) and vents (top and bottom walls, at the Pi)
    shell = shell.cut(box(-42, -20, -oh / 2 - 1, -oh / 2 + WALL + 1, F_ZPI - 2, F_ZPI + 9))
    for k in range(7):
        x = 8 + 6.5 * k
        for y in (oh / 2, -oh / 2):
            shell = shell.cut(box(x - 1.5, x + 1.5, y - WALL - 1, y + 1, F_ZPI + 3, F_ZPI + 16))
    bezel, _ = display_bezel(d, F_BORDER, 2.5, bez_pts, "front")
    bezel = bezel.translate((0, 0, F_BOXZ))
    zd = F_BOXZ + d["t"] + 2.5 - 2.5          # display's front face, under the bezel face
    P = [
        Piece("front_box", "front", shell.val(), "print", PRINT_COL["front"],
              "base plate, spigot, walls, camera and Pi bosses; print on its base plate", "box", "PETG, black"),
        Piece("front_bezel", "front", bezel.val(), "print", PRINT_COL["front"],
              "holds the 5 in display; print face down", "bezel", "PETG, black"),
        Piece("hq_camera_m12", "front", place_local(hq_camera(True), (F_XQ, 0, F_ZCAM),
                                                    rot=((1, 0, 0), -F_HQ_TILT)), "bought", PCB,
              "HQ Camera M12 + 16 mm M12 lens, tipped 6 deg", "cameras"),
        Piece("cm3_wide", "front", place_local(cm3_wide(), (F_XW, 0, F_ZCAM)), "bought", PCB,
              "Camera Module 3 Wide", "cameras"),
        Piece("pi5", "front", place_local(pi5(), (0, 0, F_ZPI)), "bought", PCB, "Pi 5 + Active Cooler", "pi"),
        Piece("display_5in_hdmi", "front", place_local(display(**d), (0, 0, F_BOXZ + d["t"])), "bought", BLACK,
              "Elecrow 5 in HDMI", "bezel"),
    ]
    return P


def place_local(wp: cq.Workplane, xyz, rot=None) -> cq.Shape:
    s = wp.val() if isinstance(wp, cq.Workplane) else wp
    if rot is not None:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(*rot[0]), rot[1])
    return s.translate(cq.Vector(*xyz))


def front_context() -> list[Piece]:
    """The measured port in the front unit's frame: LED ring (12 sides, dished face, 65 hole), switch pod, DN100 nut
    and glass. z = 0 is the ring's front face."""
    A = M["ring_depth"]
    ring = ngon(12, M["ring_af"], -A, -A + 22)
    ring = ring.union(cq.Workplane("XY").workplane(offset=-A + 22)
                      .polygon(12, M["ring_af"] / math.cos(math.pi / 12))
                      .workplane(offset=A - 22).polygon(12, M["ring_face"] / math.cos(math.pi / 12))
                      .loft().rotate((0, 0, 0), (0, 0, 1), 15.0))
    ring = ring.cut(ngon(12, M["ring_hole"], -A - 1, 1))
    ring = ring.cut(cq.Workplane("XY").workplane(offset=-6).circle(M["ring_hole"] / 2)
                    .workplane(offset=6.2).circle(M["ring_face"] / 2 - 4).loft())      # the dished face
    ring = ring.cut(cyl(M["port_nut"] + 1, -A - 1, -A + 30))                         # it pushes on over the nut
    pw, po = M["pod"]
    r0 = M["ring_af"] / 2
    pod = box(r0 - 2, r0 + po, -pw / 2, pw / 2, -A + 1, -A + 1 + M["pod_depth"])
    switch = box(r0 + 6, r0 + 24, pw / 2 - 16, pw / 2 - 4, -A + M["pod_depth"] + 1, -A + M["pod_depth"] + 4)
    nut = cyl(M["port_nut"], -A - 6, -A + 26).cut(cyl(130.0, -A - 7, -A + 27))
    glass = cyl(M["port_glass"] + 6, -M["ring_glass"] - 8, -M["ring_glass"])
    led = cyl(M["ring_hole"] + 22, -M["ring_glass"] + 0.5, -M["ring_glass"] + 4).cut(cyl(M["ring_hole"] + 2, -40, 0))
    return [
        Piece("led_ring", "front", ring.val(), "machine", (0.30, 0.31, 0.34), "AMAZEMET's LED ring (measured)"),
        Piece("led_ring_pod", "front", pod.val(), "machine", (0.30, 0.31, 0.34), "its switch pod (measured)"),
        Piece("led_ring_switch", "front", switch.val(), "machine", (0.85, 0.12, 0.10), "its rocker switch"),
        Piece("port_nut", "front", nut.val(), "machine", STEEL, "DIN 11851 DN100 nut (measured)"),
        Piece("port_glass", "front", glass.val(), "machine", GLASS, "the port's glass (measured)"),
        Piece("led_diffuser", "front", led.val(), "machine", (0.95, 0.95, 0.92), "the white LED ring round the glass"),
    ]


# ========================================================================================================= door unit
# Held by four magnets on the window's nut (Gage: a magnet holds on the nut or on the door) and centered by a skirt
# over the nut. The display box is offset up and toward the star knob, so that seen along the axis it stays clear of
# the hinge plate (27 mm from the nut), the furnace (34.6 above) and the stack's flange (8 below).
D_OFF = (12.0, 7.0)                 # display box center from the window axis: toward the front edge, and up
D_ZCAM = 10.4                       # Camera Module 3's board front face; its lens tip is then 1 mm inside the nut
D_BOXZ = 34.0                       # top of the box = the display's back, where the Pi sits on its stand-offs
D_BORDER = 5.0
D_SKIRT = 12.0                      # how far the skirt reaches back over the nut (less than the nut stands off)
D_MAG_R = 33.0                      # magnets' circle, on the nut's face outside the PTFE ring


def door_unit() -> list[Piece]:
    d = TD2_5
    ox, oy = D_OFF
    ow, oh = d["w"] + 2 * FIT + 2 * D_BORDER, d["h"] + 2 * FIT + 2 * D_BORDER
    bez_pts = [(ox + sx * 45.0, oy + sy * (oh / 2 - D_BORDER / 2 - 0.4)) for sx in (-1, 1) for sy in (-1, 1)]
    skirt_id = M["door_nut"] + 2 * FIT
    shell = rbox(ox, oy, ow, oh, 0, D_BOXZ, 4.0)
    shell = shell.cut(rbox(ox, oy, ow - 2 * WALL, oh - 2 * WALL, 3.0, D_BOXZ + 1, 2.0))
    shell = shell.union(cyl(skirt_id + 2 * 3.2, -D_SKIRT, 0.01)).cut(cyl(skirt_id, -D_SKIRT - 1, 0))
    # camera bosses and the lens opening; a shallow recess over the PTFE ring; magnet pockets on the nut's face
    for x, y in CM3_HOLES:
        shell = shell.union(cyl(4.6, 2.5, D_ZCAM, x, y))
    for x, y in bez_pts:
        shell = shell.union(cyl(7.5, D_BOXZ - 12, D_BOXZ, x, y)).union(
            box(x - 3.75, x + 3.75, y, oy + math.copysign(oh / 2 - 0.5, y - oy), D_BOXZ - 12, D_BOXZ))
    shell = shell.cut(box(-5.2, 5.2, -5.2, 5.2, -1, 3.6))
    shell = shell.cut(cyl(56.0, -1, 1.2))
    mags = [(D_MAG_R * math.cos(math.radians(a)), D_MAG_R * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
    shell = holes(shell, mags, MAGNET[0] + 0.2, -1, MAGNET[1] + 0.2)
    shell = holes(shell, CM3_HOLES, PILOT_M2, 0.5, D_ZCAM + 1)
    shell = holes(shell, bez_pts, INSERT_M3, D_BOXZ - 7, D_BOXZ + 1)
    # cable exit (bottom wall, toward the hinge side where the Pi's USB-C is) and vents in the top wall
    shell = shell.cut(box(ox - 40, ox - 16, oy - oh / 2 - 1, oy - oh / 2 + WALL + 1, 14, 26))
    for k in range(8):
        x = ox - 24 + 7 * k
        shell = shell.cut(box(x - 1.5, x + 1.5, oy + oh / 2 - WALL - 1, oy + oh / 2 + 1, 14, 30))
    bezel, _ = display_bezel(d, D_BORDER, 2.5, [(x - ox, y - oy) for x, y in bez_pts], "door")
    bezel = bezel.translate((ox, oy, D_BOXZ))
    magnets = None
    for x, y in mags:
        m = cyl(MAGNET[0], 0.0, MAGNET[1], x, y)
        magnets = m if magnets is None else magnets.union(m)
    # the Pi rides on the display's back, components toward the camera (Raspberry Pi's way of mounting it)
    pi = pi5().val().rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180).translate(cq.Vector(ox, oy, D_BOXZ))
    return [
        Piece("door_box", "door", shell.val(), "print", PRINT_COL["door"],
              "skirt over the window nut, magnet pockets, camera bosses; print on its back", "box", "PETG, black"),
        Piece("door_bezel", "door", bezel.val(), "print", PRINT_COL["door"],
              "holds the Touch Display 2; print face down", "bezel", "PETG, black"),
        Piece("magnets", "door", magnets.val(), "bought", MAGNET_COL, "4 x N52 discs 8 x 3, glued in", "box"),
        Piece("cm3_wide", "door", place_local(cm3_wide(), (0, 0, D_ZCAM)), "bought", PCB, "Camera Module 3 Wide",
              "cameras"),
        Piece("pi5", "door", pi, "bought", PCB, "Pi 5 + Active Cooler, on the display's back", "bezel"),
        Piece("touch_display_2_5in", "door", place_local(display(**d), (ox, oy, D_BOXZ + d["t"])), "bought",
              BLACK, "Raspberry Pi Touch Display 2, 5 in", "bezel"),
    ]


def door_context() -> list[Piece]:
    """The measured door window in the door unit's frame: the DN40 nut and PTFE ring, the door, the stack's flange
    below and the furnace's base above (positions from IMG_0829)."""
    F = M["door_nut_proud"]
    r = M["door_nut"] / 2
    nut = cyl(M["door_nut"], -F, 0).cut(cyl(52.0, -F - 1, 1))
    for a in (0, 90, 180, 270):                                  # the nut's four wrench slots
        nut = nut.cut(box(-4.7, 4.7, r - 5, r + 1, -F - 1, 1).rotate((0, 0, 0), (0, 0, 1), a + 45))
    ptfe = cyl(52.0, -F, -0.5).cut(cyl(M["door_open"], -F - 1, 1))
    glass = cyl(52.0, -F - 6, -F + 2)
    wall = box(-120, 120, -150, 90, -F - 4, -F)
    fl_top = -r - M["door_below"]
    flange = cyl(112.0, -F, -F + 16, 0, fl_top - 56).union(
        cq.Workplane("XY").circle(24).extrude(120).rotate((0, 0, 0), (1, 0, 0), 45).translate((0, fl_top - 56, -F + 16)))
    above = box(-30, 30, r + M["door_above"], r + M["door_above"] + 60, -F, -F + 45)
    hinge = box(-r - M["door_hinge_side"] - 40, -r - M["door_hinge_side"], -40, 40, -F, -F + 12)
    return [
        Piece("door_nut", "door", nut.val(), "machine", STEEL, "DIN 11851 DN40 nut (measured)"),
        Piece("door_ptfe", "door", ptfe.val(), "machine", (0.96, 0.96, 0.96), "PTFE ring"),
        Piece("door_glass", "door", glass.val(), "machine", GLASS, "the window's glass"),
        Piece("door_plate", "door", wall.val(), "machine", STEEL, "the door (sketch)"),
        Piece("stack_flange", "door", flange.val(), "machine", STEEL, "the stack's flange (sketch)"),
        Piece("furnace_base", "door", above.val(), "machine", STEEL, "the furnace's base above (sketch)"),
        Piece("hinge_plate", "door", hinge.val(), "machine", STEEL, "the hinge plate (sketch)"),
    ]


# ========================================================================================================== top unit
# A switchable magnetic base on the blue cabinet's top (Gage: where the figure pointed), a 5/8 in post, a printed hub
# that turns on it and clicks into two dimples of a clamped collar (working and parked, 90 deg apart), and a 2020
# extrusion out over the furnace. The camera pod hangs under the extrusion on a pan bolt and a tilt bolt; the display
# box hangs at the tip, facing the operator. Positions on the machine come from viz3d/model.py (top_geometry()).
T_POST = (-90.0, 195.0)             # post axis (x, y) on the cabinet top: its front-left corner, as in PR #189
T_BASE = (50.0, 60.0, 55.0)         # switchable magnetic base, x y z (a 60 kg base; M8 thread on top)
T_ARM_Z = 190.0                     # the extrusion's center line above the cabinet top
T_EXT = (12.0, 512.0)               # the extrusion from / to, along the arm, from the post's axis (a 500 mm length, uncut)
T_CAM_DIST = 200.0                  # lid window's center to the lens front, along the line to the melt
T_AIM_ABOVE = 20.0                  # aim at the furnace axis, this far above the crucible datum (the melt's surface)
T_DISP_R = 488.0                    # display box's hanger along the arm: past the camera pod
T_DISP_TILT = 25.0                  # the display faces the operator, tipped down this much
T_PARK = 90.0                       # the parked dimple: the arm swings back over the cabinet


def top_geometry(model=None) -> dict:
    """Where the top unit sits: the lid window's center and normal (from the model), the line to the melt, the lens
    front, the arm's heading. World coordinates (mm)."""
    if model is None:
        model = _model()
    a0 = model.HOOD_R0 * math.cos(math.pi / 6)
    a1 = model.HOOD_R1 * math.cos(math.pi / 6)
    zc = model.HOOD_Z0 + model.HOOD_H1 + model.HOOD_H2 / 2
    tilt = math.atan2(a0 - a1, model.HOOD_H2)
    n = np.array([0.0, -math.cos(tilt), math.sin(tilt)])
    win = np.array([0.0, -(a0 + a1) / 2, zc])
    aim = np.array([0.0, 0.0, model.Z_CR + T_AIM_ABOVE])
    d = unit(aim - win)
    lens = win - d * T_CAM_DIST
    post = np.array([T_POST[0], T_POST[1], M["cabinet_top"]])
    hxy = unit((lens - post)[:2])
    return dict(window=win, normal=n, aim=aim, look=d, lens=lens, post=post, heading=np.array([hxy[0], hxy[1], 0.0]),
                r_cam=float(np.linalg.norm((lens - post)[:2])), off_normal=math.degrees(math.acos(-d @ n)),
                below_level=math.degrees(math.asin(-d[2])), facet=90 - math.degrees(tilt))


def top_unit(g: dict | None = None) -> list[Piece]:
    """Built in world axes about the post: origin on the post's axis at the cabinet's top. The arm, pod and display
    box are built along +x and turned to the arm's heading."""
    g = g or top_geometry()
    head = math.degrees(math.atan2(g["heading"][1], g["heading"][0]))
    bx, by, bz = T_BASE
    base = box(-bx / 2, bx / 2, -by / 2, by / 2, 0, bz).union(
        cyl(22, 0, 12).rotate((0, 0, 0), (0, 1, 0), 90).translate((bx / 2, 0, bz / 2)))
    post_top = T_ARM_Z + 40.0
    post = cyl(15.875, bz, post_top)
    # detent collar: split, clamped to the post under the hub; two dimples on top, working (0) and parked (T_PARK)
    cz0, cz1 = T_ARM_Z - 30.0, T_ARM_Z - 16.0
    collar = cyl(44.0, cz0, cz1).cut(cyl(15.875 + 0.3, cz0 - 1, cz1 + 1))
    collar = collar.cut(box(-0.75, 0.75, -23, -7, cz0 - 1, cz1 + 1))                    # clamp slit (at -y)
    collar = collar.union(box(-7, 7, -30, -20, cz0, cz1)).cut(box(-0.75, 0.75, -31, -7, cz0 - 1, cz1 + 1))
    collar = collar.cut(cyl(4.5, -13, 13).rotate((0, 0, 0), (0, 1, 0), 90).translate((0, -25, (cz0 + cz1) / 2)))
    plunger_r = 17.0
    for a in (0.0, T_PARK):
        a_r = math.radians(head + a)
        collar = collar.cut(cq.Workplane("XY").sphere(2.2).translate(
            (plunger_r * math.cos(a_r), plunger_r * math.sin(a_r), cz1)))
    # hub: turns on the post; a 20.4 socket for the extrusion along +x; M6 ball plunger down onto the collar
    hz0, hz1 = cz1 + 0.5, T_ARM_Z + 16.0
    hub = cyl(44.0, hz0, hz1).union(box(0, 46, -16, 16, hz0, hz1))
    hub = hub.cut(cyl(15.875 + 0.4, hz0 - 1, hz1 + 1))
    hub = hub.cut(box(12.0, 47, -10.2, 10.2, T_ARM_Z - 10.2, T_ARM_Z + 10.2))
    hub = hub.cut(cyl(5.3, T_ARM_Z, hz1 + 1, 34.0, 0))                                   # M5 into a T-nut
    hub = hub.cut(cyl(5.0, hz0 - 1, hz0 + 14, plunger_r, 0))                               # M6 plunger, tapped
    hub = hub.rotate((0, 0, 0), (0, 0, 1), head)
    shaft_collar = cyl(32.0, hz1 + 0.5, hz1 + 11.5).cut(cyl(15.9, hz1, hz1 + 12))
    ext = box(T_EXT[0], T_EXT[1], -10, 10, T_ARM_Z - 10, T_ARM_Z + 10)
    for s in (-1, 1):                                                                       # its T-slots, roughly
        ext = ext.cut(box(T_EXT[0] - 1, T_EXT[1] + 1, -3, 3, T_ARM_Z + s * 10 - 2, T_ARM_Z + s * 10 + 2))
        ext = ext.cut(box(T_EXT[0] - 1, T_EXT[1] + 1, s * 10 - 2, s * 10 + 2, T_ARM_Z - 3, T_ARM_Z + 3))
    ext = ext.rotate((0, 0, 0), (0, 0, 1), head)
    pod_parts = top_pod(g, head)
    disp_parts = top_display(g, head)
    P = [
        Piece("magnetic_base", "top", base.val(), "bought", (0.20, 0.22, 0.25), "switchable magnetic base", "base"),
        Piece("post", "top", post.val(), "bought", ALU, "5/8 in aluminum bar, tapped M8 into the base", "base"),
        Piece("top_detent_collar", "top", collar.val(), "print", PRINT_COL["top"],
              "clamped to the post (M4); dimples for working and parked", "hub", "ASA"),
        Piece("top_hub", "top", hub.val(), "print", PRINT_COL["top"],
              "turns on the post; extrusion socket; M6 ball plunger", "hub", "ASA"),
        Piece("shaft_collar", "top", shaft_collar.val(), "bought", ALU, "5/8 in shaft collar over the hub", "hub"),
        Piece("extrusion_2020", "top", ext.val(), "bought", ALU, "2020 extrusion, 500 mm", "arm"),
    ] + pod_parts + disp_parts
    return P


def _arm_frame(g: dict, head: float, r: float, zc: float) -> np.ndarray:
    """A point on the arm, at distance r from the post along the heading, at height zc (cabinet-top frame)."""
    h = math.radians(head)
    return np.array([r * math.cos(h), r * math.sin(h), zc])


def top_pod(g: dict, head: float) -> list[Piece]:
    """The camera pod: a box round the HQ Camera's board, its C-mount lens and filters out through the front, on a
    yoke that tilts about a level axis (M5) and pans on one M5 into the extrusion's bottom slot."""
    post = g["post"]
    lens_w = g["lens"] - post                      # in the cabinet-top frame (origin on the post's axis)
    d = g["look"]
    ez = -d                                         # the pod's +z: out of the back of the camera (up and forwards)
    ex = unit(np.cross([0.0, 0.0, 1.0], ez)) if abs(ez[2]) < 0.999 else np.array([1.0, 0, 0])
    ey = np.cross(ez, ex)
    origin = lens_w - d * 77.0                      # board front face: the filter front is 77 mm ahead of it
    # in the pod's own frame (camera looks down -z):
    body = rbox(0, 0, 46, 46, -6, 18, 4.0).cut(rbox(0, 0, 46 - 2 * WALL, 46 - 2 * WALL, -3, 19, 2.0))
    body = body.cut(cyl(37.0, -7, -2))
    for x, y in HQ_HOLES:
        body = body.union(cyl(6.0, -3.5, -0.0, x, y))
    body = holes(body, HQ_HOLES, INSERT_M25, -4, 0.5)
    body = body.cut(box(-8, 8, -24, -18, 4, 14))                  # ribbon out of the bottom side
    for sx in (-1, 1):                                             # tilt bosses, out of each side
        body = body.union(cyl(14.0, 0, 5).rotate((0, 0, 0), (0, 1, 0), 90 * sx).translate((sx * 23, 0, 6)))
    body = body.cut(cyl(5.3, -40, 40).rotate((0, 0, 0), (0, 1, 0), 90).translate((0, 0, 6)))
    lid = rbox(0, 0, 46, 46, 18, 21, 4.0).union(rbox(0, 0, 46 - 2 * WALL - 0.4, 46 - 2 * WALL - 0.4, 15, 18, 2.0)) \
        .cut(rbox(0, 0, 46 - 4 * WALL, 46 - 4 * WALL, 14, 18.5, 1.0))
    m_pod = frame_matrix(origin, ex, ey, ez)
    pivot_w = (m_pod @ np.array([0, 0, 6.0, 1.0]))[:3]
    # yoke: two cheeks on the tilt axis (ex), joined over the pod, up to the extrusion's underside
    arm_pt = _arm_frame(g, head, g["r_cam"], T_ARM_Z)
    top_z = T_ARM_Z - 10.0
    hx = np.array([math.cos(math.radians(head)), math.sin(math.radians(head)), 0.0])
    # yoke frame: x = tilt axis (ex, level), z up; centered over the pivot
    yz = np.array([0.0, 0.0, 1.0])
    yx = unit(ex - yz * (ex @ yz))
    yy = np.cross(yz, yx)
    ystart = pivot_w[2]
    h_y = top_z - ystart
    cheek_x = 23 + 5 + 0.5
    yoke = None
    for sx in (-1, 1):
        c = box(min(sx * cheek_x, sx * (cheek_x + 4)), max(sx * cheek_x, sx * (cheek_x + 4)), -9, 9, -9, h_y)
        c = c.cut(cyl(5.3, -40, 40).rotate((0, 0, 0), (0, 1, 0), 90))
        yoke = c if yoke is None else yoke.union(c)
    yoke = yoke.union(box(-cheek_x - 4, cheek_x + 4, -11, 11, h_y - 6, h_y))
    yoke = yoke.cut(cyl(5.3, h_y - 7, h_y + 1))                    # pan bolt, M5 into a T-nut
    m_yoke = frame_matrix(pivot_w, yx, yy, yz)
    pod_x = (m_yoke @ np.array([0, 0, h_y, 1.0]))[:3]
    return [
        Piece("top_camera_pod", "top", moved(body.val(), m_pod), "print", PRINT_COL["top"],
              "round the HQ Camera's board; print on its front face", "pod", "ASA or PA6-CF",
              body.val().translate(cq.Vector(0, 0, 6))),
        Piece("top_pod_lid", "top", moved(lid.val(), m_pod), "print", PRINT_COL["top"], "closes the pod", "pod",
              "ASA or PA6-CF", lid.val().rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180).translate(
                  cq.Vector(0, 0, 21))),
        Piece("top_pod_yoke", "top", moved(yoke.val(), m_yoke), "print", PRINT_COL["top"],
              "tilt (M5 through the pod) and pan (M5 into the extrusion)", "pod", "ASA or PA6-CF",
              yoke.val().rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180).translate(cq.Vector(0, 0, h_y))),
        Piece("hq_camera_c", "top", moved(hq_camera(False).val(), m_pod), "bought", PCB,
              "HQ Camera + 16 mm C lens + hot mirror + ND", "pod"),
    ]


def top_display(g: dict, head: float) -> list[Piece]:
    """The display box at the arm's tip: the Pi 5 behind a 2.8 in DSI display, hanging under the extrusion on a
    saddle, its face toward the operator and tipped down."""
    d = WS28
    bw, bh, bd = 96.0, 98.0, 40.0                  # outside: Pi 5 (85 x 56) behind the display (62 x 86)
    face = 2.5
    # box frame: z = face normal (out of the screen), y = up the screen; built with the screen's face at z = bd
    shell = rbox(0, 0, bw, bh, 0, bd - face, 5.0).cut(rbox(0, 0, bw - 2 * WALL, bh - 2 * WALL, WALL, bd, 3.0))
    for x, y in PI5_HOLES:
        shell = shell.union(cyl(6.4, WALL - 0.5, WALL + 5, x, y + 8))
    shell = holes(shell, [(x, y + 8) for x, y in PI5_HOLES], INSERT_M25, WALL, WALL + 6)
    corners = [(sx * (bw / 2 - 6), sy * (bh / 2 - 6)) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y in corners:
        shell = shell.union(cyl(8.0, WALL, bd - face, x, y))
    shell = holes(shell, corners, INSERT_M3, bd - face - 7, bd)
    shell = shell.cut(box(-30, -10, -bh / 2 - 1, -bh / 2 + WALL + 1, WALL + 6, WALL + 16))   # cable exit (bottom)
    shell = shell.cut(box(-8, 8, bh / 2 - WALL - 1, bh / 2 + 1, bd - 20, bd - 8))          # DSI ribbon past the top
    for k in range(6):
        y = -20 + 8 * k
        shell = shell.cut(box(-bw / 2 - 1, -bw / 2 + WALL + 1, y - 1.5, y + 1.5, WALL + 4, WALL + 22))
    # saddle on the back, angled so the face tips down T_DISP_TILT: built as a wedge from the back wall
    bezel = rbox(0, 0, bw, bh, bd - face, bd, 5.0).cut(rbox(0, 1.0, d["aw"] + 1, d["ah"] + 1, bd - face - 1, bd + 1, 1))
    bezel = bezel.union(box(-d["w"] / 2 - FIT - 1.6, d["w"] / 2 + FIT + 1.6, -d["h"] / 2 - FIT - 1.6 + 1,
                            d["h"] / 2 + FIT + 1.6 + 1, bd - face - d["t"], bd - face)
                        .cut(box(-d["w"] / 2 - FIT, d["w"] / 2 + FIT, -d["h"] / 2 - FIT + 1, d["h"] / 2 + FIT + 1,
                                 bd - face - d["t"] - 1, bd - face)))
    bezel = holes(bezel, corners, 3.4, bd - face - 1, bd + 1)
    # hanger: a block on the box's top edge, up to the extrusion's underside, with the saddle's M5
    # place: the box's face normal = arm heading tipped down; its top edge under the extrusion
    t = math.radians(T_DISP_TILT)
    h = math.radians(head)
    hx = np.array([math.cos(h), math.sin(h), 0.0])
    ez = hx * math.cos(t) - np.array([0, 0, 1.0]) * math.sin(t)      # out of the screen, toward the operator
    ex = np.array([math.sin(h), -math.cos(h), 0.0])                   # level, across the arm (the screen's right)
    ex = -ex if np.cross(ez, ex) @ np.array([0, 0, 1.0]) < 0 else ex
    ey = np.cross(ez, ex)                                              # up the screen
    tip = _arm_frame(g, head, T_DISP_R, T_ARM_Z - 10.0)            # on the extrusion's underside
    center = tip - np.array([0, 0, 22.0]) - ey * (bh / 2) - ez * (bd / 2)
    m = frame_matrix(center, ex, ey, ez)
    # hanger: level on top (flat under the extrusion), one M5 into a T-nut; built in the arm's frame, fused on
    hanger = box(-11, 11, -11, 11, -26, 0).cut(cyl(5.3, -30, 1)).rotate((0, 0, 0), (0, 0, 1), head)
    hanger = hanger.translate(tuple(tip))
    shell_w = moved(shell.val(), m).fuse(hanger.val()).clean()
    pi = pi5().val().translate(cq.Vector(0, 8, WALL + 5))
    disp = display(**d).val().translate(cq.Vector(0, 1.0, bd - face))
    return [
        Piece("top_display_box", "top", shell_w, "print", PRINT_COL["top"],
              "holds the Pi 5; hangs under the extrusion's tip on one M5; print on its back", "box", "ASA",
              moved(shell_w, np.linalg.inv(m))),
        Piece("top_display_bezel", "top", moved(bezel.val(), m), "print", PRINT_COL["top"],
              "holds the 2.8 in display; print face down", "box", "ASA",
              bezel.val().rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180).translate(cq.Vector(0, 0, bd))),
        Piece("pi5_top", "top", moved(pi, m), "bought", PCB, "Pi 5 + Active Cooler", "box"),
        Piece("display_2in8_dsi", "top", moved(disp, m), "bought", BLACK, "Waveshare 2.8 in DSI", "box"),
    ]


# ============================================================================================= placing on the machine
def _model():
    sys.path.insert(0, str(HERE / "viz3d"))
    import model
    return model


def placements(model=None) -> dict:
    """4 x 4 matrices from each unit's frame to the machine model's (viz3d/model.py, z up from the floor)."""
    model = model or _model()
    n = unit(model.VIEWPORT_N)
    # the LED ring sits where the model's port cover was: its back 6 mm behind VIEWPORT, its face M["ring_depth"] on
    face = np.asarray(model.VIEWPORT, float) + n * (M["ring_depth"] - 6.0)
    up = unit(np.array([0, 0, 1.0]) - n * n[2])
    front = frame_matrix(face, np.cross(up, n), up, n)
    x0 = model.CH_X[0] - model.DOOR_T
    nut_face = np.array([x0 - M["door_nut_proud"], -45.0, model.SIGHT_Z])
    door = frame_matrix(nut_face, np.array([0, -1.0, 0]), np.array([0, 0, 1.0]), np.array([-1.0, 0, 0]))
    top = frame_matrix(np.array([T_POST[0], T_POST[1], M["cabinet_top"]]), np.array([1.0, 0, 0]),
                       np.array([0, 1.0, 0]), np.array([0, 0, 1.0]))
    return dict(front=front, door=door, top=top)


# ============================================================================================================ export
def all_pieces(with_context=True) -> list[Piece]:
    g = top_geometry()
    P = front_unit() + door_unit() + top_unit(g)
    if with_context:
        P += front_context() + door_context()
    return P


def export(P: list[Piece]) -> dict:
    (OUT / "stl").mkdir(parents=True, exist_ok=True)
    info = {"units": {}, "parts": []}
    for u in ("front", "door", "top"):
        assy = cq.Assembly(name=f"{u}_unit")
        for p in P:
            if p.unit == u and p.kind != "machine":
                assy.add(p.shape, name=p.name, color=cq.Color(*p.color))
        path = OUT / f"{u}_unit.step"
        assy.export(str(path))
        ctx = cq.Assembly(name=f"{u}_unit_on_port")
        for p in P:
            if p.unit == u:
                ctx.add(p.shape, name=p.name, color=cq.Color(*p.color))
        if u != "top":
            ctx.export(str(OUT / f"{u}_unit_with_port.step"))
        info["units"][u] = str(path.relative_to(HERE))
    for p in P:
        if p.kind != "print":
            continue
        path = OUT / "stl" / f"{p.name}.stl"
        ps = p.print_shape if p.print_shape is not None else p.shape
        cq.exporters.export(cq.Workplane().add(ps), str(path), tolerance=0.05, angularTolerance=0.15)
        bb = ps.BoundingBox()
        vol = ps.Volume() / 1000.0
        info["parts"].append(dict(name=p.name, unit=p.unit, material=p.material, note=p.note,
                                  bbox_mm=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
                                  volume_cm3=round(vol, 1), grams_petg=round(vol * 1.27, 0),
                                  stl=str(path.relative_to(HERE)), valid=p.shape.isValid()))
    return info


def clearances(P: list[Piece]) -> dict:
    """Each printed or bought piece of a unit against its port's measured parts, and against the unit's other parts."""
    out = []
    for u in ("front", "door"):
        mine = [p for p in P if p.unit == u and p.kind != "machine"]
        ctx = [p for p in P if p.unit == u and p.kind == "machine"]
        for a in mine:
            for b in ctx:
                common = a.shape.intersect(b.shape)
                v = common.Volume() if common is not None else 0.0
                out.append(dict(unit=u, a=a.name, b=b.name, overlap_mm3=round(v, 2)))
    for u in ("front", "door", "top"):
        mine = [p for p in P if p.unit == u and p.kind != "machine"]
        for i, a in enumerate(mine):
            for b in mine[i + 1:]:
                v = a.shape.intersect(b.shape).Volume()
                if v > 0.5:
                    out.append(dict(unit=u, a=a.name, b=b.name, overlap_mm3=round(v, 2)))
    return {"overlaps": [o for o in out if o["overlap_mm3"] > 0.5], "pairs_checked": len(out)}


if __name__ == "__main__":
    P = all_pieces()
    info = export(P)
    info["top_geometry"] = {k: (np.round(v, 1).tolist() if isinstance(v, np.ndarray) else round(v, 2))
                            for k, v in top_geometry().items()}
    info["measurements"] = {k: dict(value=v[0], source=v[1]) for k, v in MEAS.items()}
    info["checks"] = clearances(P)
    (OUT / "parts.json").write_text(json.dumps(info, indent=1) + "\n")
    for p in info["parts"]:
        print(f"{p['name']:22s} {p['bbox_mm']} {p['volume_cm3']:6.1f} cm3 valid={p['valid']}")
    print("overlaps:", info["checks"]["overlaps"])
    print({k: info["top_geometry"][k] for k in ("lens", "r_cam", "below_level", "off_normal", "facet")})
