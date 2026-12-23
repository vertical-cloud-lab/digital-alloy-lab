#!/usr/bin/env python3
"""Printed housings for the three rePowder viewport camera units (issue #147), in CadQuery.

Every number measured on the machine is in MEAS below, with the photo or comment it came from; every bought part is
drawn to its maker's published size (the functions under "bought parts"). Each unit is built in its own frame, so a
measurement that changes only moves what touches it:

* front: origin at the center of the LED ring's front face, +z out along the port's axis (toward the operator),
  +y toward 12 o'clock (the furnace), +x toward 3 o'clock (the switch pod);
* door: origin at the center of the door window's nut face, +z out of the door, +y up, +x toward the door's front
  edge (the star knob);
* top: world axes, origin on the cabinet top under the magnetic base's center.

    python housings.py              # -> exports/<unit>_unit.step, exports/print/*.step, exports/stl/*.stl, parts.json
    python housings.py front door   # only those units' files (parts.json still covers all three)

The front and door units' STEP files hold only their printed casings; exports/print/ has one STEP per printed part of
those casings (bottom = box, top = bezel), laid on the bed, the front's TPU sleeve a body of its own (PRINT_FILES).

place() puts each unit on the machine model in viz3d/ (also used by animate.py).
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "exports"

# ---------------------------------------------------------------------------------------------- measured on the machine
# Gage Erickson's photos and comments on #147, 21 Dec 2026: first set (IMG_0809-0821) and second set (IMG_0826-0829),
# both read in ../measure/2026-12-21-photos. "est." = not measured, an estimate to check.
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
# The Pi 5's four holes are not centered on its board: Raspberry Pi's drawing puts them 3.5 mm in from the end away from
# the USB and Ethernet ports, so their center is 10 mm toward the USB-C end of the board's center (pi5_rpi()). pi5()
# above draws them centered. The front casing keeps its Pi's board where it was drawn and checked (centered on the
# casing's axis, under its USB-C opening and vents), so its bosses sit on the drawing's holes, 10 mm toward -x
# (23 Dec: before, a real Pi screwed on would have sat 10 mm toward the Ethernet end and half blocked its USB-C plug).
PI5_HOLES_DX = -10.0
F_PI_HOLES = [(x + PI5_HOLES_DX, y) for x, y in PI5_HOLES]


def pi5_front(z: float, dx: float = PI5_HOLES_DX) -> cq.Shape:
    """The front casing's Pi 5 with its Active Cooler, both to Raspberry Pi's drawings (pi5_rpi(), active_cooler()),
    board's underside at z, its holes' center at x = dx: by default its board centered on the casing's axis and its
    holes on F_PI_HOLES (the one-camera casing); the two-camera casing centers its holes instead (dx = 0)."""
    sink, fan = active_cooler()
    return place_local(pi5_rpi().union(sink).union(fan), (dx, 0, z))


def hq_camera(m12: bool) -> cq.Workplane:
    """HQ Camera (IMX477), from the "Physical specification" page of Raspberry Pi's HQ Camera product brief
    (February 2025, https://datasheets.raspberrypi.com/hq-camera/hq-camera-product-brief.pdf): board 38 x 38 x 1.4,
    four M2.5 holes (2.75) 4 mm in from the edges, so 30 x 30 apart. Both versions carry a milled aluminum lens mount
    on the board's front, with a 1/4-20 tripod tab (13.97 wide) that hangs 12.2 below the board's bottom edge, and the
    camera connector on the back at the bottom edge (5.71 tall, 2.75 deep). The M12 version's mount is a 34.8 disc,
    10.64 deep (12.04 to the board's back); the C/CS version's is the 36 mm focus ring, 14.43 deep, here with the
    C-CS adapter and a 16 mm C-mount lens."""
    b = rbox(0, 0, 38, 38, 0, HQ_PCB, 1.0)
    b = holes(b, HQ_HOLES, 2.75, -1, 3)
    b = b.union(box(-10, 10, -19, -19 + 5.71, HQ_PCB, HQ_PCB + 2.75))        # camera connector, bottom edge, back
    if m12:
        d, depth = HQ_M12_MOUNT
        b = b.union(cyl(d, -depth, 0))                                       # aluminum mount, M12 x 0.5 thread
        b = b.union(box(-HQ_TAB[0] / 2, HQ_TAB[0] / 2, -19 - HQ_TAB[1], -15, -depth, 0))     # tripod tab
        b = b.union(cyl(15.95, -depth - 2.5, -depth))                        # lens lock ring
        b = b.union(cyl(14.0, -HQ_M12_LENS, -depth - 2.5))                   # Commonlands CIL160 16 mm (est. size)
    else:
        depth = 14.43                                                        # 18.58 - 2.75 - 1.4
        b = b.union(cyl(36.0, -depth, 0))                                    # CS mount and focus ring
        b = b.union(box(-HQ_TAB[0] / 2, HQ_TAB[0] / 2, -19 - HQ_TAB[1], -15, -12.04 + HQ_PCB, 0))   # tripod tab
        b = b.union(cyl(30.0, -depth - 5, -depth))                           # C-CS adapter, 5 mm
        b = b.union(cyl(39.0, -depth - 55, -depth - 5))                      # 16 mm C-mount lens (39 x 50)
    return b


HQ_HOLES = [(sx * 15.0, sy * 15.0) for sx in (-1, 1) for sy in (-1, 1)]
HQ_PCB = 1.4                        # HQ Camera board thickness (Raspberry Pi's drawing)
HQ_M12_MOUNT = (34.8, 10.64)        # M12 version's aluminum mount: diameter, depth in front of the board
HQ_TAB = (13.97, 12.2)              # tripod tab: width, and how far it hangs below the board's bottom edge
HQ_M12_LENS = 26.6                  # lens front ahead of the board's front face: the mount (10.64), lock ring (2.5) and
#                                     about 13.5 of the CIL160's barrel (est.: Commonlands gives no length in text)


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
    print_flip: bool = False              # printed turned over (face down), when print_shape is not given


PRINT_COL = {"front": (0.16, 0.17, 0.19), "door": (0.16, 0.17, 0.19), "top": (0.80, 0.42, 0.12)}
TPU_COL = (0.05, 0.62, 0.66)              # teal, so the TPU body stands out; print it in any color of TPU
PCB = (0.10, 0.45, 0.22)
ALU = (0.72, 0.74, 0.77)
BLACK = (0.08, 0.08, 0.09)
GLASS = (0.18, 0.30, 0.45)
MAGNET_COL = (0.55, 0.56, 0.60)
MACH = (0.33, 0.34, 0.37)
STEEL = (0.78, 0.79, 0.81)
RIBBON_COL = (0.93, 0.78, 0.38)       # a camera ribbon: amber, so it stands out from the boards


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
# One camera, on the port's axis and square to the glass (Gage, 22 Dec). Nothing screws into AMAZEMET's LED ring, and
# nothing reaches down its sides (Gage, 22 Dec: the lip that cupped its bottom facets is gone): a 12-sided spigot in a
# TPU sleeve grips the ring's 12-sided hole, and the plate sits on the ring's face. The port slopes, so the unit's
# weight presses it onto the face (about two thirds of it) and down onto the spigot (the rest); it would only tip off
# with its center of mass more than 60 mm out from the face, and it is about 35 mm out (the two-camera one about 40).
# The furnace foot touches the ring's back edge (D = 0), so nothing reaches over the ring's top either.
F_CAM = "hq"                        # "hq": HQ Camera M12 + 16 mm (ME Order 13653); "cm3": Camera Module 3
F_ZCAM = 10.0                       # Camera Module 3's board front face, above the ring face
F_ZCAM_HQ = 11.5                    # HQ Camera's board front face: its mount's face is then 0.86 above the ring face,
#                                     so the mount and tripod tab drop through the plate but stay clear of the spigot
F_ZPI = 22.0                        # Pi 5 board's underside
F_PLATE = 4.0                       # base plate on the ring face
F_SPIGOT = 18.0                     # spigot depth below the ring face; the dish is 6 deep, so 12 mm grip the hole
F_SLEEVE = 1.2                      # TPU sleeve's wall; printed 0.2 mm a side bigger than the hole, so it grips
F_SLEEVE_H = 14.0                   # the sleeve's length, centered on the spigot's 18 (Gage, 23 Dec): 2 mm of bare spigot
#                                     at each end. Before, it ran from the spigot's end to 6.5 mm short of the plate.
F_SLEEVE_CH = 0.8                   # 45 deg chamfer round both outer ends: a lead-in for the ring's hole, and the
#                                     bottom one lets it print 2 mm above the bed with only a 0.4 mm ledge to overhang
F_BORDER = 6.5                      # bezel border round the display pocket
F_BOXZ = 45.0                       # top of the box = back of the display


def front_sleeve() -> cq.Workplane:
    """The TPU sleeve: a 12-sided tube 1.2 mm thick round the spigot, F_SLEEVE_H long and centered on its length, its
    outer ends chamfered. Its outside is 0.2 mm a side bigger than the ring's hole, so it grips; its bore is the
    spigot's size, and the two are on one axis (the same 12-gon, turned the same way)."""
    hole = M["ring_hole"]
    sp_af = hole + 0.4 - 2 * F_SLEEVE                                   # 63.0: the spigot's outside
    zc = -F_SPIGOT / 2
    z0, z1 = zc - F_SLEEVE_H / 2, zc + F_SLEEVE_H / 2
    s = ngon(12, hole + 0.4, z0, z1)
    s = s.faces("<Z").edges().chamfer(F_SLEEVE_CH).faces(">Z").edges().chamfer(F_SLEEVE_CH)
    return s.cut(ngon(12, sp_af, z0 - 1, z1 + 1))


def front_unit(cam: str = F_CAM) -> list[Piece]:
    d = ELECROW5
    ow, oh = d["w"] + 2 * FIT + 2 * F_BORDER, d["h"] + 2 * FIT + 2 * F_BORDER
    bez_pts = [(sx * 40.0, sy * (oh / 2 - F_BORDER / 2 - 0.6)) for sx in (-1, 1) for sy in (-1, 1)]
    # --- box: base plate (12 sides, inside the ring face), walls, spigot
    shell = ngon(12, M["ring_face"] - 2.0, 0, F_PLATE)
    shell = shell.union(rbox(0, 0, ow, oh, 0, F_BOXZ, 4.0))
    shell = shell.cut(rbox(0, 0, ow - 2 * WALL, oh - 2 * WALL, F_PLATE, F_BOXZ + 1, 2.0))
    hole = M["ring_hole"]
    sp_af = hole + 0.4 - 2 * F_SLEEVE                                   # 63.0: the sleeve's bore
    shell = shell.union(ngon(12, sp_af, -F_SPIGOT, 0.0)).cut(ngon(12, sp_af - 2 * WALL, -F_SPIGOT - 1, 0.5))
    # camera bosses (from the plate to the board's front face) and the lens opening through the plate
    if cam == "hq":
        for x, y in HQ_HOLES:
            shell = shell.union(cyl(6.0, F_PLATE - 0.5, F_ZCAM_HQ, x, y))
        # the HQ's round aluminum mount and its tripod tab (toward 6 o'clock) drop through the plate; the hole is a
        # 0.4 mm a side fit round the mount, so it centers the camera on the port's axis
        shell = shell.cut(cyl(HQ_M12_MOUNT[0] + 2 * FIT, -1, F_PLATE + 0.6))
        shell = shell.cut(box(-HQ_TAB[0] / 2 - FIT, HQ_TAB[0] / 2 + FIT, -19 - HQ_TAB[1] - 0.3, -15, 0.0,
                              F_PLATE + 0.6))
        shell = holes(shell, HQ_HOLES, 2.2, 0.5, F_ZCAM_HQ + 1)                         # M2.5 self-tapping
        camera = Piece("hq_camera_m12", "front", place_local(hq_camera(True), (0, 0, F_ZCAM_HQ)), "bought", PCB,
                       "HQ Camera M12 + 16 mm M12 lens, on the port's axis", "cameras")
    else:
        for x, y in CM3_HOLES:
            shell = shell.union(cyl(4.6, F_PLATE - 0.5, F_ZCAM, x, y))
        shell = shell.cut(box(-5.2, 5.2, -5.2, 5.2, -1, F_PLATE + 0.6))                # lens housing
        shell = holes(shell, CM3_HOLES, PILOT_M2, 0.5, F_ZCAM + 1)
        camera = Piece("cm3", "front", place_local(cm3(False), (0, 0, F_ZCAM)), "bought", PCB,
                       "Camera Module 3, on the port's axis", "cameras")
    # Pi 5 bosses, on the plate either side of the camera
    for x, y in F_PI_HOLES:                                            # on the drawing's holes
        shell = shell.union(cyl(6.4, F_PLATE - 0.5, F_ZPI, x, y))
    shell = holes(shell, F_PI_HOLES, INSERT_M25, F_ZPI - 5, F_ZPI + 1)
    # bezel screw bosses on the top and bottom walls
    for x, y in bez_pts:
        shell = shell.union(cyl(7.5, F_BOXZ - 12, F_BOXZ, x, y)).union(
            box(x - 3.75, x + 3.75, y, math.copysign(oh / 2 - 0.5, y), F_BOXZ - 12, F_BOXZ))
    shell = holes(shell, bez_pts, INSERT_M3, F_BOXZ - 7, F_BOXZ + 1)
    # cable exit (USB-C, bottom wall, under the Pi's power socket) and vents (top and bottom walls, at the Pi)
    shell = shell.cut(box(-42, -20, -oh / 2 - 1, -oh / 2 + WALL + 1, F_ZPI - 2, F_ZPI + 9))
    for k in range(7):
        x = 8 + 6.5 * k
        for y in (oh / 2, -oh / 2):                                     # through each wall, inside to out
            shell = shell.cut(box(x - 1.5, x + 1.5, y - math.copysign(WALL + 1, y), y + math.copysign(1, y),
                                  F_ZPI + 3, F_ZPI + 16))
    sleeve = front_sleeve()
    bezel, _ = display_bezel(d, F_BORDER, 2.5, bez_pts, "front")
    bezel = bezel.translate((0, 0, F_BOXZ))
    sfx = "" if cam == "hq" else "_cm3"
    return [
        Piece("front_box" + sfx, "front", shell.val(), "print", PRINT_COL["front"],
              "the casing's bottom: base plate, spigot, walls, camera and Pi bosses; print standing on the spigot "
              "(18 mm under the plate), supports under the plate and inside the spigot", "box", "PETG, black"),
        Piece("front_sleeve", "front", sleeve.val(), "print", TPU_COL,
              "TPU sleeve on the spigot: grips the ring's hole (0.2 mm a side); its own body in the bottom's print "
              "file, or print it alone, upright", "box", "TPU 95A"),
        Piece("front_bezel", "front", bezel.val(), "print", PRINT_COL["front"],
              "the casing's top: holds the 5 in display; print face down", "bezel", "PETG, black", print_flip=True),
        camera,
        Piece("pi5", "front", pi5_front(F_ZPI), "bought", PCB,
              "Pi 5 + Active Cooler, to Raspberry Pi's drawings", "pi"),
        Piece("display_5in_hdmi", "front", place_local(display(**d), (0, 0, F_BOXZ + d["t"])), "bought", BLACK,
              "Elecrow 5 in HDMI", "bezel"),
    ]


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


# ============================================================================================ front unit, two cameras
# Two cameras after all (Sterling, 22 Dec): the front unit's job is to show where the melt stream lands, and square to
# the glass the HQ's 16 mm lens only just catches that spot in one stack set-up and misses it in the other two. So:
#
# * a Camera Module 3 Wide, square to the glass, toward 3 o'clock, its lens 1 mm inside the spigot's end, for the
#   plate, the landing spot and the upper sonotrode in every set-up (102 x 67 deg);
# * the HQ Camera M12 and its 16 mm lens, toward 9 o'clock on a printed cradle that tilts about a level axis (parallel
#   to x), so it can be aimed at the landing spot for the close-up.
#
# Simplified 23 Dec, after Gage's review (it was not clear how both cameras fit, and some geometry was not needed):
# the tilt axis now runs through the cradle's ring, 5 mm in front of the HQ's board (near the middle of its lens
# mount), not through the board's face, and the HQ sits 6 mm higher. Turned through its whole range, nothing of the
# HQ or its cradle then comes within 1 mm of the plate, so the plate's opening is just the spigot's 12-sided bore
# (before, a 51 mm circle and a notch were cut into the plate and the spigot's top for the swinging mount and tab).
# An M3 screw through the 9 o'clock wall into the cradle's lever plate is the pivot; an M3 thumbscrew through one arc
# slot in the wall into the lever sets the tilt (slide it along the slot) and locks it (tighten it). Raised ticks beside
# the slot read the tilt every 5 deg. The HQ is turned so its tripod tab points to 12 o'clock (its picture is then
# upside down: rotate it 180 deg in software, which costs nothing).
#
# The round cradle and its half-circle holder are back (Gage, 23 Dec, second review): the cradle is a ring the board
# screws onto, a round tube (12 mm) on the tilt axis out to the 9 o'clock wall, and the 6 mm lever plate there; the tube
# lies in an open-topped half-circle holder on the plate, so the cradle drops in from above and turns in it. The ring
# is 2 mm thicker (9 mm) so the tube's underside is level with the ring's, and the cradle still prints flat with no
# supports. The tilt axis, the lever, the arc slot and the range are as before.
#
# The Camera Module 3 Wide's ribbon (Gage, 23 Dec): its connector is on the back of the board, at the edge farther
# from the lens, which faces 6 o'clock here. The ribbon leaves that edge flat, toward 6 o'clock, folds up along the
# spigot's 6 o'clock wall, through the plate's opening and up into the box, and goes out past the Pi's 6 o'clock edge to
# CAM/DISP 0 (f2_wide_ribbon(); drawn up to the Pi's edge, the part the HQ could reach). It is on the far side of the
# spigot from the HQ, behind both lenses, and the tilt sweep checks it against the HQ and its cradle at every angle.
#
# Everything else is as the one-camera casing: the 12-sided spigot in its TPU sleeve, the plate on the ring's face,
# nothing screwed into the ring and nothing down its sides. The Pi's four holes are centered on the casing, so all
# four bosses stand on the plate (before, two overhung the bore).
F2_HQ_X = -13.0                     # the HQ's axis, toward 9 o'clock
F2_PIV_Z = 17.0                     # tilt axis height (y = 0): through the cradle ring, 5 mm in front of the HQ board
F2_BOARD_Z = F2_PIV_Z + 5.0         # the HQ board's front face at 0 deg; its lens front is then 4.6 mm under the
#                                     ring's face, and its mount's face 11.4 mm above it
F2_TILT_RANGE = (-10.0, 25.0)       # positive: the HQ looks toward 12 o'clock (the furnace)
F2_TILT = -7.5                      # as drawn: aimed at the landing spot in the 8 Oct set-up (how the lab runs it now)
F2_W_X = 11.0                       # the Camera Module 3 Wide's lens axis, toward 3 o'clock
F2_W_LENS = -17.0                   # its lens front: 1 mm inside the spigot's end, so it can't touch a table
CM3W_LENS = 11.4                    # Camera Module 3 Wide: lens front ahead of the board's front face
F2_ZPI = 37.0                       # Pi 5 board's underside: above the HQ's tab and connector at full tilt
F2_BOXZ = 59.0                      # top of the box = back of the display
F2_SLOT_R = 22.0                    # the lock thumbscrew's radius from the tilt axis
F2_RING = (9.0, 2.0)                # the cradle's ring: thickness, and its gap to the HQ board
F2_TUBE_R = F2_PIV_Z - (F2_BOARD_Z - F2_RING[1] - F2_RING[0])    # 6: the round tube on the tilt axis; its underside
#                                     is level with the ring's, so the cradle prints flat on both
F2_TUBE_END = F2_HQ_X - 21.0        # the tube runs from the lever plate into the ring's 9 o'clock side, to x = -34
F2_HOLDER = (-50.0, 5.0, 0.35, 3.0)  # the half-circle holder under the tube: x of its 9 o'clock face, its thickness
#                                     along the tube, the clearance round the tube, and its arms' thickness
F2_LEVER_T = 6.0                    # the lever plate's thickness, against the wall's inside (holds the inserts)
FFC_T = 0.3                         # a camera ribbon's thickness (Raspberry Pi's Standard-Mini cable)
F2_RIBBON = (16.0, 2.0, 2.0, 6.0, -50.0, 46.0)   # the Wide's ribbon: width (15-way, 1 mm pitch), its first fold's
#                                     radius (up, against the spigot's 6 o'clock wall), the other folds', the height of
#                                     its run across the plate (2 mm over it), the run up the box's 6 o'clock wall (2 mm
#                                     off it), and how high it is drawn (past the Pi's board)
F2_KNOB = (10.0, 4.0)               # the lock thumbscrew's knurled head: diameter, height
F2_PI_DX = 0.0                      # the Pi's holes' center, x: on the casing's axis


def f2_wall_x() -> float:
    """x of the inside face of the casing's 9 o'clock wall."""
    return -(ELECROW5["w"] + 2 * FIT + 2 * F_BORDER) / 2 + WALL


def f2_tilt(shape: cq.Shape, deg: float) -> cq.Shape:
    """A shape of the tilting group (the HQ, its cradle and the thumbscrew, drawn at 0 deg) turned to `deg` about the
    tilt axis."""
    return shape.rotate(cq.Vector(0, 0, F2_PIV_Z), cq.Vector(1, 0, F2_PIV_Z), deg)


def f2_tilt_matrix(deg: float) -> np.ndarray:
    """The same turn as f2_tilt, as a 4 x 4 matrix (for the animation and the camera views)."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    r = np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.0]])
    t, ti = np.eye(4), np.eye(4)
    t[2, 3], ti[2, 3] = F2_PIV_Z, -F2_PIV_Z
    return t @ r @ ti


def f2_hq_lens(deg: float = F2_TILT):
    """The HQ's lens front (ring frame) and its viewing direction, at a tilt."""
    m = f2_tilt_matrix(deg)
    p = (m @ np.array([F2_HQ_X, 0.0, F2_BOARD_Z - HQ_M12_LENS, 1.0]))[:3]
    d = m[:3, :3] @ np.array([0.0, 0.0, -1.0])
    return p, d


def f2_aim(target) -> float:
    """The tilt that puts a point (ring frame) on the HQ's optical axis, seen along the tilt axis (the axis crosses
    the optical axis, so this holds at any tilt)."""
    t = np.asarray(target, float)
    return math.degrees(math.atan2(t[1], F2_PIV_Z - t[2]))


def f2_arc_slot(r: float, a0: float, a1: float, w: float, x0: float, x1: float) -> cq.Workplane:
    """A slot w wide along an arc of radius r about the tilt axis, from tilt a0 to a1 (deg), through x0..x1."""
    def pt(rr, a):
        a = math.radians(a)
        return (-rr * math.sin(a), F2_PIV_Z + rr * math.cos(a))
    ro, ri, am = r + w / 2, r - w / 2, (a0 + a1) / 2
    wp = (cq.Workplane("YZ", origin=(x0, 0, 0)).moveTo(*pt(ro, a0)).threePointArc(pt(ro, am), pt(ro, a1))
          .lineTo(*pt(ri, a1)).threePointArc(pt(ri, am), pt(ri, a0)).close().extrude(x1 - x0))
    for a in (a0, a1):
        wp = wp.union(cq.Workplane("YZ", origin=(x0, 0, 0)).moveTo(*pt(r, a)).circle(w / 2).extrude(x1 - x0))
    return wp


def f2_cradle() -> cq.Workplane:
    """The HQ's tilting cradle at 0 deg (PETG): a ring round the lens mount with the four bosses the board screws onto
    from behind (M2.5 self-tapping), a gap for the tripod tab (12 o'clock), a round tube on the tilt axis out to the
    9 o'clock wall (it turns in the box's half-circle holder), and the lever plate there, with heat-set inserts for the
    pivot screw (on the axis) and the lock thumbscrew (F2_SLOT_R above it). The ring's underside, the tube's and the
    lever's foot are on one plane, F2_TUBE_R under the axis: it prints on that, with no supports."""
    zp, xh, zb = F2_PIV_Z, F2_HQ_X, F2_BOARD_Z
    t, gap = F2_RING
    z1 = zb - gap                                                        # the ring's top, under the board
    z0 = z1 - t                                                          # its underside: on the bed
    xw = f2_wall_x()
    xl0, xl1 = xw + 0.4, xw + 0.4 + F2_LEVER_T                           # lever plate, 0.4 off the wall
    ring = cyl(44.0, z0, z1, xh, 0)
    for x, y in HQ_HOLES:
        ring = ring.union(cyl(6.0, z0, zb, xh + x, y))
    tube = (cq.Workplane("YZ", origin=(xl1 - 0.5, 0, 0)).moveTo(0, zp).circle(F2_TUBE_R)
            .extrude(F2_TUBE_END - (xl1 - 0.5)))
    # a 45 deg chamfer round the ring's and the bosses' outer bottom edge (20 mm out at the bed, 1:1): it keeps them
    # clear of the plate's edge at full tilt, 2 mm lower than a 7 mm ring, and prints with no supports. The tube and
    # its joint into the ring are left round.
    cone = cq.Solid.makeCone(19.0, 26.0, 7.0, cq.Vector(xh, 0, z0 - 1.0), cq.Vector(0, 0, 1))
    cutter = cyl(80.0, z0 - 1.0, z0 + 6.0, xh, 0).val().cut(cone)
    cutter = cutter.cut(box(-120, xh - 15.0, -F2_TUBE_R - 1.0, F2_TUBE_R + 1.0, z0 - 2, z0 + 8).val())
    ring = ring.cut(cutter)
    ring = ring.union(tube)
    ring = ring.cut(cyl(HQ_M12_MOUNT[0] + 2 * 0.8, z0 - 1, zb + 1, xh, 0))                    # 0.8 round the mount
    ring = ring.cut(box(xh - HQ_TAB[0] / 2 - 0.8, xh + HQ_TAB[0] / 2 + 0.8, 14.0, 40.0, z0 - 1, zb + 1))   # tab
    ring = holes(ring, [(xh + x, y) for x, y in HQ_HOLES], 2.2, z0 - 1, zb + 1)                    # M2.5 pilots
    r_end = 5.5
    lever = (cq.Workplane("YZ", origin=(xl0, 0, 0)).moveTo(0, zp).circle(7.0).extrude(F2_LEVER_T)
             .union(box(xl0, xl1, -r_end, r_end, zp, zp + F2_SLOT_R))
             .union(cq.Workplane("YZ", origin=(xl0, 0, 0)).moveTo(0, zp + F2_SLOT_R).circle(r_end)
                    .extrude(F2_LEVER_T)))
    lever = lever.cut(box(xl0 - 1, xl1 + 1, -10, 10, z0 - 10, z0))                 # flat on the bed
    c = ring.union(lever)
    for z in (zp, zp + F2_SLOT_R):                                                  # M3 x 5.7 inserts, from the wall
        c = c.cut(cq.Workplane("YZ", origin=(xl0 - 0.5, 0, 0)).moveTo(0, z).circle(INSERT_M3 / 2).extrude(6.5))
    return c


def f2_holder() -> cq.Workplane:
    """The half-circle holder on the plate (part of the box): an open-topped U under the cradle's tube, F2_HOLDER[2]
    clear of it, its arms rising 1 mm past the axis so the tube can't slip out sideways. The cradle drops in from
    above, and the tube turns in it as the HQ tilts."""
    x0, w, c, arm = F2_HOLDER
    zp, r = F2_PIV_Z, F2_TUBE_R + F2_HOLDER[2]
    u = box(x0, x0 + w, -(r + arm), r + arm, F_PLATE - 0.5, zp + 1.0)
    u = u.edges("|X and >Z").fillet(1.2)
    u = u.cut(cq.Workplane("YZ", origin=(x0 - 1, 0, 0)).moveTo(0, zp).circle(r).extrude(w + 2))
    return u.cut(box(x0 - 1, x0 + w + 1, -r, r, zp, zp + 5))


def f2_wide_ribbon() -> cq.Workplane:
    """The Camera Module 3 Wide's ribbon (Raspberry Pi's Standard-Mini cable), as it lies: out of the connector on the
    board's back at its 6 o'clock edge, flat toward 6 o'clock; folded up just short of the spigot's 6 o'clock wall
    (as close as its 5 o'clock flat lets the ribbon's 3 o'clock edge come); up that wall to the plate; folded out over
    the plate's edge and across the plate to the box's 6 o'clock wall; and up that wall to the Pi's height. From there
    it goes over the Pi's 6 o'clock edge and into CAM/DISP 0 from above (a 45 deg fold turns it to the socket), which
    is not drawn: the HQ never reaches that high, and it is the Pi's own business. Straight up the middle of the box
    instead, it would pass within 1.7 mm of the HQ's board at +17.5 deg."""
    w, r1, r2, ze, yw, zt = F2_RIBBON
    t = FFC_T
    x0, x1 = F2_W_X - w / 2, F2_W_X + w / 2
    zc = F2_W_LENS + CM3W_LENS + 1.0 + 1.25                 # the connector's middle, on the board's back (2.5 tall)
    y_conn = -14.54 - 0.06                                  # the board's 6 o'clock edge, where the ribbon leaves it
    # the fold's line: the vertical run's outer face 0.55 mm inside the 5 o'clock flat at the ribbon's 3 o'clock edge
    hole_af = M["ring_hole"] + 0.4 - 2 * F_SLEEVE - 2 * WALL             # the spigot's bore, 58.2 across flats
    y_wall = -(hole_af / 2 - 0.5 * x1) / math.cos(math.radians(30))     # the 5 o'clock flat, at x = x1
    yv = y_wall + 0.55 + t / 2                                           # the run up the spigot's wall
    yb = yv + r1                                                         # where the first fold starts

    def arc(cy, cz, r, a0, a1):
        """A bend of the strip about an x-axis line at (cy, cz), radius r (center line), from angle a0 to a1 (deg, in
        the y-z plane, 0 = +y)."""
        ro, ri, am = r + t / 2, r - t / 2, math.radians((a0 + a1) / 2)
        a0, a1 = math.radians(a0), math.radians(a1)
        p = lambda rr, a: (cy + rr * math.cos(a), cz + rr * math.sin(a))      # noqa: E731
        return (cq.Workplane("YZ", origin=(x0, 0, 0)).moveTo(*p(ro, a0)).threePointArc(p(ro, am), p(ro, a1))
                .lineTo(*p(ri, a1)).threePointArc(p(ri, am), p(ri, a0)).close().extrude(x1 - x0))
    s = box(x0, x1, yb, y_conn, zc - t / 2, zc + t / 2)                            # out of the connector
    s = s.union(arc(yb, zc + r1, r1, -90.0, -180.0))                              # folded up
    s = s.union(box(x0, x1, yv - t / 2, yv + t / 2, zc + r1, ze - r2))            # up the spigot's 6 o'clock wall
    s = s.union(arc(yv - r2, ze - r2, r2, 0.0, 90.0))                             # out over the plate's edge
    s = s.union(box(x0, x1, yw + r2, yv - r2, ze - t / 2, ze + t / 2))            # across the plate
    s = s.union(arc(yw + r2, ze + r2, r2, -90.0, -180.0))                         # up the box's 6 o'clock wall
    return s.union(box(x0, x1, yw - t / 2, yw + t / 2, ze + r2, zt))


def f2_hq_camera() -> cq.Shape:
    """The HQ Camera M12 at 0 deg: board front face at F2_BOARD_Z, tab (and connector) toward 12 o'clock."""
    s = hq_camera(True).val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180.0)
    return s.translate(cq.Vector(F2_HQ_X, 0, F2_BOARD_Z))


def f2_screws() -> tuple[cq.Shape, cq.Shape]:
    """The pivot screw (M3 x 8 button head, on the axis; it turns in place) and the lock thumbscrew (M3, knurled head,
    in the slot at 0 deg; it moves with the cradle), both from outside the 9 o'clock wall."""
    xo = f2_wall_x() - WALL                                             # the wall's outside face
    def screw(z, head_d, head_h, length):
        h = cq.Workplane("YZ", origin=(xo - 0.1 - head_h, 0, 0)).moveTo(0, z).circle(head_d / 2).extrude(head_h)
        return h.union(cq.Workplane("YZ", origin=(xo - 0.1, 0, 0)).moveTo(0, z).circle(1.45).extrude(length)).val()
    return screw(F2_PIV_Z, 5.7, 1.65, 8.0), screw(F2_PIV_Z + F2_SLOT_R, F2_KNOB[0], F2_KNOB[1], 8.0)


def f2_box() -> cq.Workplane:
    """The two-camera casing's bottom (PETG): plate, spigot, walls, the Camera Module 3 Wide's holder, the half-circle
    holder for the HQ cradle's tube, the pivot hole, arc slot and scale on the 9 o'clock wall, and the Pi and bezel
    bosses. The plate's opening is the spigot's bore."""
    d = ELECROW5
    ow, oh = d["w"] + 2 * FIT + 2 * F_BORDER, d["h"] + 2 * FIT + 2 * F_BORDER
    bez_pts = [(sx * 40.0, sy * (oh / 2 - F_BORDER / 2 - 0.6)) for sx in (-1, 1) for sy in (-1, 1)]
    zp, xw = F2_PIV_Z, f2_wall_x()
    hole = M["ring_hole"]
    sp_af = hole + 0.4 - 2 * F_SLEEVE                                   # 63.0: the sleeve's bore
    bore = sp_af - 2 * WALL                                             # 58.2
    shell = ngon(12, M["ring_face"] - 2.0, 0, F_PLATE)
    shell = shell.union(rbox(0, 0, ow, oh, 0, F2_BOXZ, 4.0))
    shell = shell.cut(rbox(0, 0, ow - 2 * WALL, oh - 2 * WALL, F_PLATE, F2_BOXZ + 1, 2.0))
    shell = shell.union(ngon(12, sp_af, -F_SPIGOT, 0.0)).cut(ngon(12, bore, -F_SPIGOT - 1, F_PLATE + 1))
    # Camera Module 3 Wide: four bosses on a bridge from the spigot's 3 o'clock wall; M2 screws go in from the lens side
    zw = F2_W_LENS + CM3W_LENS + 1.0                                    # the board's back
    bridge = box(F2_W_X - 12.5, bore / 2 + 1.5, -9.5, 11.5, zw + 1.5, zw + 3.5)
    for x, y in CM3_HOLES:
        bridge = bridge.union(cyl(4.6, zw, zw + 3.5, F2_W_X + x, y))
    bridge = holes(bridge, [(F2_W_X + x, y) for x, y in CM3_HOLES], PILOT_M2, zw - 1, zw + 3.5)
    # trimmed to the spigot's outside: its 2 o'clock corner used to poke 0.75 mm out through the wall's corner there
    # (into the TPU sleeve, now that the sleeve is centered and reaches up to 2 mm under the ring's face)
    bridge = bridge.intersect(ngon(12, sp_af, zw - 2, zw + 6))
    shell = shell.union(bridge)
    shell = shell.union(f2_holder())                                    # the half-circle holder under the cradle's tube
    # 9 o'clock wall: the pivot screw's hole, the lock thumbscrew's arc slot (1 deg past each end of the range), and
    # raised ticks every 5 deg (long every 10), outside the thumbscrew's head, which is the pointer
    x0, x1 = xw - WALL - 1.0, xw + 1.0
    shell = shell.cut(cq.Workplane("YZ", origin=(x0, 0, 0)).moveTo(0, zp).circle(1.7).extrude(x1 - x0))
    shell = shell.cut(f2_arc_slot(F2_SLOT_R, F2_TILT_RANGE[0] - 1.0, F2_TILT_RANGE[1] + 1.0, 3.4, x0, x1))
    xo = xw - WALL                                                      # the wall's outside face
    rk = F2_SLOT_R + F2_KNOB[0] / 2 + 1.5
    for deg in range(int(F2_TILT_RANGE[0]), int(F2_TILT_RANGE[1]) + 1, 5):
        r1 = rk + (4.5 if deg % 10 == 0 else 2.5)
        tk = box(xo - 0.6, xo + 0.2, -0.45, 0.45, zp + rk, zp + r1)
        shell = shell.union(tk.rotate((0, 0, zp), (1, 0, zp), deg))
    # Pi 5 bosses: its holes centered on the casing, so all four stand on the plate, clear of the bore
    pi_pts = [(x + F2_PI_DX, y) for x, y in PI5_HOLES]
    for x, y in pi_pts:
        shell = shell.union(cyl(6.4, F_PLATE - 0.5, F2_ZPI, x, y))
    shell = holes(shell, pi_pts, INSERT_M25, F2_ZPI - 5, F2_ZPI + 1)
    for x, y in bez_pts:
        shell = shell.union(cyl(7.5, F2_BOXZ - 12, F2_BOXZ, x, y)).union(
            box(x - 3.75, x + 3.75, y, math.copysign(oh / 2 - 0.5, y), F2_BOXZ - 12, F2_BOXZ))
    shell = holes(shell, bez_pts, INSERT_M3, F2_BOXZ - 7, F2_BOXZ + 1)
    # USB-C out through the 6 o'clock wall, under the Pi's power socket (pi5_rpi: 6.7..15.7 from the board's end)
    ux = F2_PI_DX - 32.5 + (6.7 + 15.7) / 2
    shell = shell.cut(box(ux - 11, ux + 11, -oh / 2 - 1, -oh / 2 + WALL + 1, F2_ZPI - 2, F2_ZPI + 9))
    # vents in the 12 and 6 o'clock walls, beside the Active Cooler, clear of the USB-C opening and the bezel bosses
    for k in range(7):
        x = -6 + 6.5 * k
        for y in (oh / 2, -oh / 2):                                     # through each wall, inside to out
            shell = shell.cut(box(x - 1.5, x + 1.5, y - math.copysign(WALL + 1, y), y + math.copysign(1, y),
                                  F2_ZPI + 3, F2_ZPI + 16))
    return shell


def front_unit_dual(tilt: float = F2_TILT) -> list[Piece]:
    d = ELECROW5
    ow, oh = d["w"] + 2 * FIT + 2 * F_BORDER, d["h"] + 2 * FIT + 2 * F_BORDER
    bez_pts = [(sx * 40.0, sy * (oh / 2 - F_BORDER / 2 - 0.6)) for sx in (-1, 1) for sy in (-1, 1)]
    sleeve = front_sleeve()
    bezel, _ = display_bezel(d, F_BORDER, 2.5, bez_pts, "front")
    bezel = bezel.translate((0, 0, F2_BOXZ))
    cradle = f2_cradle().val()
    cr_print = moved(cradle, bed_matrix([cradle]))      # prints as drawn: ring, tube and lever on one plane, no supports
    pivot, knob = f2_screws()
    return [
        Piece("front_box", "front", f2_box().val(), "print", PRINT_COL["front"],
              "the casing's bottom: plate, spigot, walls, the Camera Module 3 Wide's holder, the pivot hole, the arc "
              "slot and scale; print standing on the spigot (18 mm under the plate), supports under the plate and "
              "inside the spigot", "box", "PETG, black"),
        Piece("front_sleeve", "front", sleeve.val(), "print", TPU_COL,
              "TPU sleeve on the spigot: grips the ring's hole (0.2 mm a side); its own body in the bottom's print "
              "file, or print it alone, upright", "box", "TPU 95A"),
        Piece("front_hq_cradle", "front", f2_tilt(cradle, tilt), "print", (0.30, 0.31, 0.36),
              "the HQ Camera's tilting cradle: print as drawn, the ring, the tube's underside and the lever's foot "
              "on the bed, the lever standing up; no supports", "tilt", "PETG, black",
              print_shape=cr_print),
        Piece("front_bezel", "front", bezel.val(), "print", PRINT_COL["front"],
              "the casing's top: holds the 5 in display; print face down", "bezel", "PETG, black", print_flip=True),
        Piece("hq_camera_m12", "front", f2_tilt(f2_hq_camera(), tilt), "bought", PCB,
              "HQ Camera M12 + 16 mm M12 lens, on the tilting cradle", "tilt"),
        Piece("front_pivot_screw", "front", pivot, "bought", STEEL,
              "M3 x 8 button head: the tilt's pivot, through the 9 o'clock wall into the cradle's lower insert",
              "screws"),
        Piece("front_thumbscrew", "front", f2_tilt(knob, tilt), "bought", STEEL,
              "M3 x 8 knurled thumbscrew: through the arc slot into the cradle's upper insert; loosen, slide, "
              "tighten", "tilt"),
        Piece("cm3_wide", "front", place_local(cm3(True), (F2_W_X, 0, F2_W_LENS + CM3W_LENS)), "bought", PCB,
              "Camera Module 3 Wide, square to the glass", "cameras"),
        Piece("cm3_wide_ribbon", "front", f2_wide_ribbon().val(), "bought", RIBBON_COL,
              "the Wide's ribbon (Standard-Mini cable, 200 mm): out of the board's 6 o'clock edge, up the spigot's "
              "6 o'clock wall, across the plate and up the box's 6 o'clock wall; drawn to the Pi's height", "cameras"),
        Piece("pi5", "front", pi5_front(F2_ZPI, F2_PI_DX), "bought", PCB,
              "Pi 5 + Active Cooler, to Raspberry Pi's drawings", "pi"),
        Piece("display_5in_hdmi", "front", place_local(display(**d), (0, 0, F2_BOXZ + d["t"])), "bought", BLACK,
              "Elecrow 5 in HDMI", "bezel"),
    ]


def _rot_y(deg: float) -> np.ndarray:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.0]])


def front_one_camera(cam: str) -> list[Piece]:
    """The one-camera casing (22 Dec), kept as a fallback: its box, renamed front_box_1cam_<cam>."""
    p = [q for q in front_unit(cam) if q.name.startswith("front_box")][0]
    p.name = f"front_box_1cam_{cam}"
    p.unit = "front1"
    return [p]


F2_MOVING = ("front_hq_cradle", "hq_camera_m12", "front_thumbscrew")


def tilt_sweep(angles=None) -> dict:
    """The HQ, its cradle and the thumbscrew turned through the whole tilt range in 2.5 deg steps, against every other
    piece of the front unit and the measured port: at each angle any overlap, the smallest gap (mm) and what it is
    to, the gap to the box's plate and spigot alone (the floor), to the Wide's ribbon, and the cradle's tube to its
    half-circle holder. The lever plate runs 0.4 mm off the 9 o'clock wall, the tube in its holder, and the screws sit
    in their hole and slot, by design: the wall and the holder are left out of the gap (not of the overlap check), and
    the screws out of the gap."""
    angles = angles if angles is not None else np.arange(F2_TILT_RANGE[0], F2_TILT_RANGE[1] + 0.01, 2.5)
    P = front_unit_dual(0.0)
    fixed = [p for p in P + front_context() if p.name not in F2_MOVING and p.name != "display_5in_hdmi"]
    moving0 = [(p.name, p.shape) for p in P if p.name in F2_MOVING]
    xw = f2_wall_x()
    x0, w = F2_HOLDER[0], F2_HOLDER[1]
    holder = box(x0 - 0.01, x0 + w + 0.01, -20, 20, F_PLATE - 1, F2_PIV_Z + 2).val()
    away = box(xw - 10, xw + 0.01, -60, 60, -30, 80).val().fuse(holder)
    floor = box(-80, 80, -80, 80, -30, F_PLATE + 0.01).val()
    ribbon = [p.shape for p in P if p.name == "cm3_wide_ribbon"][0]
    box_shape = [p.shape for p in P if p.name == "front_box"][0]
    out = {}
    for a in angles:
        worst, fl, rb = (1e9, "", ""), 1e9, (1e9, "")
        overl = []
        for mn, ms in moving0:
            s = f2_tilt(ms, float(a))
            for p in fixed:
                v = s.intersect(p.shape).Volume()
                if v > 0.05:
                    overl.append(dict(a=mn, b=p.name, overlap_mm3=round(v, 2)))
                if mn == "front_thumbscrew" or p.name == "front_pivot_screw":
                    continue
                other = p.shape.cut(away) if p.name == "front_box" else p.shape
                g = s.distance(other)
                if g < worst[0]:
                    worst = (g, mn, p.name)
                if p.name == "front_box":
                    fl = min(fl, s.distance(p.shape.intersect(floor)))
            if mn != "front_thumbscrew":
                g = s.distance(ribbon)
                if g < rb[0]:
                    rb = (g, mn)
        tube = f2_tilt([p.shape for p in P if p.name == "front_hq_cradle"][0], float(a))
        out[f"{a:+.1f}"] = dict(gap_mm=round(worst[0], 2), moving=worst[1], to=worst[2], floor_gap_mm=round(fl, 2),
                                ribbon_gap_mm=round(rb[0], 2), ribbon_nearest=rb[1],
                                holder_gap_mm=round(tube.distance(box_shape.intersect(holder)), 2),
                                overlaps=overl)
    return out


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
              "the casing's bottom: skirt over the window nut, magnet pockets, camera bosses; print standing on the "
              "skirt (12 mm under the back), supports under the back", "box", "PETG, black"),
        Piece("door_bezel", "door", bezel.val(), "print", PRINT_COL["door"],
              "the casing's top: holds the Touch Display 2; print face down", "bezel", "PETG, black",
              print_flip=True),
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
# Gage's pick (22 Dec): a Neoteck 176 lb on/off magnetic base for dial indicators (Amazon B08ZC5PCN4, $31.99): lower
# arm 5 in, upper arm 4.5 in, one locking knob, a 3/8 in (9.52 mm) stem clamp. It stands in a printed dock on the blue
# cabinet's top (where Gage pointed), so it goes back to the same spot if it is lifted off. Its clamp holds a 3/8 in
# steel rod, and the camera pod is on the rod's end: a Camera Module 3 (standard lens, not Wide), 200 mm from the lid
# window on the line through it to the melt. The Pi 5 and the 5 in Touch Display 2 (23 Dec; the 2.8 in screen of 22 Dec
# is the fallback) are in a box at the cabinet top's front edge beside the dock, facing the operator; Raspberry Pi's own
# 500 mm camera cable runs from the box's top along the rod to the pod (cable.py).
T_BASE_XY = (-90.0, 195.0)          # base's center on the cabinet top: its front-left corner, where Gage pointed
T_BASE = (50.0, 60.0, 55.0)         # Neoteck base, x y z (est.: the listing gives no size; a 60 mm, 80 kg base)
T_ARMS = (127.0, 114.3)             # lower and upper arm, joint to joint: 5 in and 4.5 in (listing)
T_ROD = (3 * 25.4 / 8, 254.0)       # 3/8 in steel rod, 10 in long
T_ROD_IN = 18.0                     # how far the rod goes into the pod's socket
T_GRIP = 25.0                       # the clamp's center from the rod's far end
T_CAM_DIST = 200.0                  # lid window's center to the lens front, along the line to the melt
T_AIM_ABOVE = 20.0                  # aim at the furnace axis, this far above the crucible datum (the melt's surface)
T_BOX_XY = (45.0, 230.0)            # the Pi + screen box's back on the cabinet top, beside the dock
CM3_LENS = 10.5                     # Camera Module 3 (standard): lens front ahead of the board's front face
T_SOCK_Z = -5.0                     # the rod socket's axis, in the pod's frame (board front face at z = 0)
# The Camera Module 3 is turned over in its pod (23 Dec), so its connector, on the board's bottom edge, faces the rod:
# its ribbon then leaves the pod's lid on the rod's side instead of doubling back over the lid, which saves about 30 mm
# of cable (cable.py). Turn the picture 180 deg in software (picamera2's Transform(hflip=1, vflip=1)).
T_CAM_FLIP = True
POD_OW = 25.0 + 2 * FIT + 2 * WALL + 1.0                       # the pod's outside, square: 31.6
POD_CY = 2.5 if T_CAM_FLIP else -2.5                            # the pod is centered on the board, not on the lens
POD_SOCK_TOP = POD_CY + POD_OW / 2 + 21.5                       # the rod socket's top end, along +y


def cm3(wide: bool = True) -> cq.Workplane:
    """Camera Module 3, from Raspberry Pi's drawing: board 25 x 24, four M2 holes 21 x 12.5 apart; 11.5 deep overall
    (Wide 12.4). Origin on the lens axis; the lens sits 9.46 mm below the board's top edge, the holes 2 mm in."""
    b = box(-12.5, 12.5, -14.54, 9.46, 0, 1.0)
    b = holes(b, CM3_HOLES, 2.2, -1, 2)
    b = b.union(box(-4.5, 4.5, -4.5, 4.5, -6.0, 0))                 # sensor and lens housing
    b = b.union(cyl(8.5, -11.4, -6.0) if wide else cyl(7.6, -CM3_LENS, -6.0))
    b = b.union(box(-8.0, 8.0, -14.54, -10.0, 1.0, 3.5))            # FPC connector, back side
    return b


def top_geometry(model=None) -> dict:
    """Where the top unit sits, in world coordinates (mm): the lid window's center and normal (from the model), the
    line to the melt, the lens front, the camera's frame, the rod, the clamp and the arm's joints."""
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
    ez = -d                                                     # the camera frame: it looks down -z
    ex = unit(np.cross([0.0, 0.0, 1.0], ez))
    ey = np.cross(ez, ex)                                       # up and back, toward the cabinet: the rod's way
    board = lens + ez * CM3_LENS                                # the board's front face
    rod_at = lambda s: board + ez * T_SOCK_Z + ey * s                # noqa: E731 - a point on the rod's axis
    s0 = POD_SOCK_TOP + 0.7 - T_ROD_IN                         # rod's end inside the socket
    rod0, rod1 = rod_at(s0), rod_at(s0 + T_ROD[1])
    grip = rod_at(s0 + T_ROD[1] - T_GRIP)
    j2 = grip + ez * 22.0                                       # the clamp's joint, above the rod
    base = np.array([T_BASE_XY[0], T_BASE_XY[1], M["cabinet_top"]])
    j0 = base + np.array([0, 0, T_BASE[2] + 12.0])             # the swivel on the base's top
    L1, L2 = T_ARMS
    v = j2 - j0
    dist = float(np.linalg.norm(v))
    a = (L1 ** 2 - L2 ** 2 + dist ** 2) / (2 * dist)
    h = math.sqrt(max(L1 ** 2 - a ** 2, 0.0))
    u = v / dist
    side = unit(np.cross(u, [0.0, 0.0, 1.0]))
    up = np.cross(side, u)                                      # in the vertical plane through j0 and j2, upward
    knee = j0 + u * a + up * h
    return dict(window=win, normal=n, aim=aim, look=d, lens=lens, ex=ex, ey=ey, ez=ez, board=board,
                rod0=rod0, rod1=rod1, grip=grip, j0=j0, knee=knee, j2=j2, base=base, post=base,
                reach=dist, knee_bend=math.degrees(math.pi - math.acos(max(-1.0, min(1.0,
                    (L1 ** 2 + L2 ** 2 - dist ** 2) / (2 * L1 * L2))))),
                off_normal=math.degrees(math.acos(-d @ n)), below_level=math.degrees(math.asin(-d[2])),
                facet=90 - math.degrees(tilt), melt_dist=float(np.linalg.norm(aim - lens)))


def _seg(p0, p1, dia) -> cq.Workplane:
    """A round bar of diameter dia from p0 to p1."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    pl = cq.Plane(origin=tuple(p0), xDir=tuple(_perp(p1 - p0)), normal=tuple(unit(p1 - p0)))
    return cq.Workplane(pl).circle(dia / 2).extrude(L)


def _perp(v):
    v = unit(v)
    a = np.array([1.0, 0, 0]) if abs(v[0]) < 0.9 else np.array([0, 1.0, 0])
    return unit(np.cross(v, a))


def _ball(c, dia) -> cq.Workplane:
    return cq.Workplane("XY").sphere(dia / 2).translate(tuple(np.asarray(c, float)))


def top_unit(g: dict | None = None) -> list[Piece]:
    """Built in the unit's frame: world axes, origin on the cabinet top under the base's center."""
    g = g or top_geometry()
    o = g["base"]
    L = {k: (g[k] - o) for k in ("j0", "knee", "j2", "grip", "rod0", "rod1", "board")}
    bx, by, bz = T_BASE
    base = box(-bx / 2, bx / 2, -by / 2, by / 2, 0, bz)
    base = base.union(cyl(22, 0, 14).rotate((0, 0, 0), (0, 1, 0), -90).translate((-bx / 2, 0, bz / 2)))   # on/off
    base = base.union(cyl(24, bz, bz + 10)).union(_ball(L["j0"], 22))                                   # swivel
    arms = _seg(L["j0"], L["knee"], 14).union(_seg(L["knee"], L["j2"], 12)).union(_ball(L["knee"], 26))
    arms = arms.union(_seg(L["knee"], L["knee"] + unit(np.cross(L["j2"] - L["j0"], [0, 0, 1.0])) * 30, 10))
    arms = arms.union(_seg(L["knee"] + unit(np.cross(L["j2"] - L["j0"], [0, 0, 1.0])) * 30,
                           L["knee"] + unit(np.cross(L["j2"] - L["j0"], [0, 0, 1.0])) * 40, 30))      # the knob
    rod_dir = unit(g["ey"])
    clamp = _seg(L["grip"] - rod_dir * 11, L["grip"] + rod_dir * 11, 20).union(_seg(L["grip"], L["j2"], 14))
    clamp = clamp.union(_ball(L["j2"], 18)).cut(_seg(L["rod0"], L["rod1"], T_ROD[0] + 0.2))
    rod = _seg(L["rod0"], L["rod1"], T_ROD[0])
    # dock: a U of three walls round the base, open toward the furnace (the base slides in from the front); four
    # magnets in its underside hold it on the cabinet. No floor, so the base's magnet sits on the steel.
    dw, dh = 6.0, 14.0
    ix, iy = bx / 2 + FIT, by / 2 + FIT
    dock = box(-ix - dw, ix + dw, -iy, iy + dw, 0, dh).cut(box(-ix, ix, -iy - 1, iy, -1, dh + 1))
    dock = dock.union(box(-ix - dw - 14, -ix, -iy, iy + dw, 0, 4)).union(box(ix, ix + dw + 14, -iy, iy + dw, 0, 4))
    mags = [(sx * (ix + dw + 6), y) for sx in (-1, 1) for y in (-iy + 10, iy - 4)]
    dock = holes(dock, mags, MAGNET[0] + 0.2, -1, MAGNET[1] + 0.2)
    magnets = None
    for x, y in mags:
        m = cyl(MAGNET[0], 0.0, MAGNET[1], x, y)
        magnets = m if magnets is None else magnets.union(m)
    P = [
        Piece("top_dock", "top", dock.val(), "print", PRINT_COL["top"],
              "U-shaped stop on the cabinet top that the base slides into; 4 magnets underneath", "base", "PETG",
              None),
        Piece("dock_magnets", "top", magnets.val(), "bought", MAGNET_COL, "4 x N52 discs 8 x 3, glued in", "base"),
        Piece("magnetic_base", "top", base.val(), "bought", (0.20, 0.22, 0.25),
              "Neoteck 176 lb on/off magnetic base (B08ZC5PCN4)", "base"),
        Piece("base_arms", "top", arms.val(), "bought", ALU, "its two arms and locking knob", "arm"),
        Piece("base_clamp", "top", clamp.val(), "bought", ALU, "its 3/8 in stem clamp", "arm"),
        Piece("rod", "top", rod.val(), "bought", STEEL, "3/8 in steel rod, 10 in", "arm"),
    ] + top_pod(g) + top_screen(g)
    return P


def top_pod(g: dict) -> list[Piece]:
    """The camera pod: a small box round the Camera Module 3 board, a window recess in front of the lens, and a socket
    on its top for the 3/8 in rod (an M3 set screw into a heat-set insert)."""
    o = g["base"]
    m_pod = frame_matrix(g["board"] - o, g["ex"], g["ey"], g["ez"])
    cy, ow = POD_CY, POD_OW                                         # the box is centered on the board, not the lens
    cam_holes = [(x, -y) for x, y in CM3_HOLES] if T_CAM_FLIP else CM3_HOLES     # turned over: connector toward +y
    body = rbox(0, cy, ow, ow, -CM3_LENS - 3.5, 4.0, 4.0)
    body = body.cut(rbox(0, cy, ow - 2 * WALL, ow - 2 * WALL, -CM3_LENS - 0.5, 5.0, 2.0))
    body = body.cut(cyl(12.0, -CM3_LENS - 5, -CM3_LENS))                                  # the lens looks out here
    body = body.cut(cyl(25.6, -CM3_LENS - 4.5, -CM3_LENS - 2.3))                          # recess: 25 mm window
    for x, y in cam_holes:
        body = body.union(cyl(4.6, -CM3_LENS - 0.6, 0.0, x, y))
    body = holes(body, cam_holes, PILOT_M2, -CM3_LENS + 1, 0.5)
    top_y = cy + ow / 2
    sock = cq.Workplane("XZ").circle(9.0).extrude(-22.0).translate((0, top_y - 0.5, T_SOCK_Z))
    body = body.union(sock)
    body = body.cut(cq.Workplane("XZ").circle(T_ROD[0] / 2 + 0.15).extrude(-30.0).translate(
        (0, top_y + 21.6 - T_ROD_IN, T_SOCK_Z)))
    body = body.cut(cyl(INSERT_M3, -1, 12).rotate((0, 0, 0), (0, 1, 0), 90).translate((0, top_y + 12.0, T_SOCK_Z)))
    lid = rbox(0, cy, ow, ow, 4.0, 6.5, 4.0).union(
        rbox(0, cy, ow - 2 * WALL - 0.4, ow - 2 * WALL - 0.4, 2.0, 4.0, 2.0))
    lid = lid.cut(rbox(0, cy, ow - 4 * WALL, ow - 4 * WALL, 1.5, 4.2, 1.0))
    sy = (cy + ow / 2 - WALL - 2.5) if T_CAM_FLIP else (cy - ow / 2 + WALL + 0.5)   # ribbon slot, at the connector's end
    lid = lid.cut(box(-9.0, 9.0, sy, sy + 2.0, 1.0, 7.0))
    return [
        Piece("top_camera_pod", "top", moved(body.val(), m_pod), "print", PRINT_COL["top"],
              "round the Camera Module 3; rod socket on top; print on its front face", "pod", "ASA",
              body.val().translate(cq.Vector(0, 0, CM3_LENS + 3.5))),
        Piece("top_pod_lid", "top", moved(lid.val(), m_pod), "print", PRINT_COL["top"],
              "closes the pod; slot for the ribbon at the rod's end", "pod", "ASA",
              lid.val().rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180).translate(cq.Vector(0, 0, 6.5))),
        Piece("cm3_top", "top", moved(cm3(False).rotate((0, 0, 0), (0, 0, 1), 180 if T_CAM_FLIP else 0).val(),
                                      m_pod), "bought", PCB, "Camera Module 3 (standard lens)", "pod"),
    ]


def top_display_2in8(g: dict) -> list[Piece]:
    """The fallback (22 Dec): the Pi 5 behind the Waveshare 2.8 in DSI display, in a box standing on the cabinet top
    beside the dock, its face toward the operator; a foot with four magnets keeps it in place. Unchanged except for its
    pieces' names (suffix _2in8) and unit ("top28"), so it is exported to exports/top-2in8/ and kept out of the checks."""
    o = g["base"]
    d = WS28
    bw, bh, bd = 96.0, 98.0, 40.0                  # outside: Pi 5 (85 x 56) behind the display (62 x 86)
    face = 2.5
    foot = 4.0
    # box frame: z = face normal (out of the screen), y = up the screen; the screen's face at z = bd
    shell = rbox(0, 0, bw, bh, 0, bd - face, 5.0).cut(rbox(0, 0, bw - 2 * WALL, bh - 2 * WALL, WALL, bd, 3.0))
    for x, y in PI5_HOLES:
        shell = shell.union(cyl(6.4, WALL - 0.5, WALL + 5, x, y + 8))
    shell = holes(shell, [(x, y + 8) for x, y in PI5_HOLES], INSERT_M25, WALL, WALL + 6)
    corners = [(sx * (bw / 2 - 6), sy * (bh / 2 - 6)) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y in corners:
        shell = shell.union(cyl(8.0, WALL, bd - face, x, y))
    shell = holes(shell, corners, INSERT_M3, bd - face - 7, bd)
    shell = shell.cut(box(-bw / 2 - 1, -bw / 2 + WALL + 1, -30, -14, WALL + 6, WALL + 16))   # power, left side
    shell = shell.cut(box(bw / 2 - WALL - 1, bw / 2 + 1, -6, 12, WALL + 3, WALL + 6))       # camera ribbon, right
    shell = shell.cut(box(-8, 8, bh / 2 - WALL - 1, bh / 2 + 1, bd - 20, bd - 8))           # DSI ribbon past the top
    for k in range(6):
        y = -20 + 8 * k
        shell = shell.cut(box(-bw / 2 - 1, -bw / 2 + WALL + 1, y - 1.5, y + 1.5, WALL + 18, WALL + 30))
    # the foot: under the box's bottom wall, reaching forward under the face; 4 magnets in its underside
    shell = shell.union(box(-bw / 2, bw / 2, -bh / 2 - foot, -bh / 2, -6, bd - face - d["t"]))
    fm = [(sx * (bw / 2 - 10), z) for sx in (-1, 1) for z in (0.0, bd - face - d["t"] - 6.0)]
    for x, z in fm:
        shell = shell.cut(cq.Workplane("XZ").circle(MAGNET[0] / 2 + 0.1).extrude(-(MAGNET[1] + 0.2))
                          .translate((x, -bh / 2 - foot - 0.01, z)))
    bezel = rbox(0, 0, bw, bh, bd - face, bd, 5.0).cut(rbox(0, 1.0, d["aw"] + 1, d["ah"] + 1, bd - face - 1, bd + 1, 1))
    bezel = bezel.union(box(-d["w"] / 2 - FIT - 1.6, d["w"] / 2 + FIT + 1.6, -d["h"] / 2 - FIT - 1.6 + 1,
                            d["h"] / 2 + FIT + 1.6 + 1, bd - face - d["t"], bd - face)
                        .cut(box(-d["w"] / 2 - FIT, d["w"] / 2 + FIT, -d["h"] / 2 - FIT + 1, d["h"] / 2 + FIT + 1,
                                 bd - face - d["t"] - 1, bd - face)))
    bezel = holes(bezel, corners, 3.4, bd - face - 1, bd + 1)
    # place: upright, face toward the operator (-y), its foot on the cabinet top, its back at T_BOX_XY
    bxw = np.array([T_BOX_XY[0], T_BOX_XY[1], M["cabinet_top"] + foot + bh / 2]) - o
    m = frame_matrix(bxw, np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, -1.0, 0]))
    pi = pi5().val().translate(cq.Vector(0, 8, WALL + 5))
    disp = display(**d).val().translate(cq.Vector(0, 1.0, bd - face))
    return [
        Piece("top_display_box_2in8", "top28", moved(shell.val(), m), "print", PRINT_COL["top"],
              "fallback: holds the Pi 5; stands on the cabinet top on a foot with 4 magnets; print on its back", "box",
              "PETG", shell.val()),
        Piece("top_display_bezel_2in8", "top28", moved(bezel.val(), m), "print", PRINT_COL["top"],
              "fallback: holds the 2.8 in display; print face down", "box", "PETG",
              bezel.val().rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180).translate(cq.Vector(0, 0, bd))),
        Piece("pi5_top_2in8", "top28", moved(pi, m), "bought", PCB, "Pi 5 + Active Cooler", "box"),
        Piece("display_2in8_dsi", "top28", moved(disp, m), "bought", BLACK, "Waveshare 2.8 in DSI", "box"),
    ]


# ======================================================================================== top unit: the 5 in screen box
# Sterling, 23 Dec: the melt chamber Pi already runs its live view on a Raspberry Pi Touch Display 2, 5 in, so the
# top unit keeps that screen instead of the Waveshare 2.8 in (whose box is kept as a fallback, top_display_2in8). The
# screen sits in the door casing's bezel, unchanged (same function, same numbers, so the same part), on a new box.
#
# The 5 in Touch Display 2, from the "Physical specification" page of Raspberry Pi's product brief ("Raspberry Pi
# Touch Display 2 - 5" Portrait", published October 2026, https://datasheets.raspberrypi.com/display/
# touch-display-2-product-brief.pdf). Display frame: origin at the cover glass's front face, centered; X across the
# 91.46 width, Y up the 143.4 length as in the drawing's front view (portrait), Z out of the screen. The drawing's rear
# view is the back seen with the display turned top over bottom, so its "from the bottom" numbers are from the top here.
TD2_DWG = dict(
    outline=(91.46, 143.4), r=5.0, lens=0.7,          # cover glass ("lens"), 0.7 thick
    active=(62.1, 110.4), view=(63.1, 111.4),         # active and viewing area, centered
    back=6.42,                                        # glass front to the back frame (14.92 - 8.5)
    frame=(72.96, 122.74), frame_top=12.8,           # back frame, centered across; its top edge 12.8 below the glass's
    tabs=(25.5, 51.85), tab_h=3.0,                   # 4 corner tabs (M2.5), 51 x 103.7 apart, 3 proud of the back frame
    pi_x=24.5, pi_y=(71.7 - 33.91, 71.7 - 91.91),    # Pi stand-offs: 49 x 58 apart, 33.91 and 91.91 below the top edge
    depth=14.92,                                      # glass front to the stand-offs' ends (no protective film)
    dsi=(0.0, 71.7 - 36.0), j1=(-21.4, 71.7 - 49.4),  # FFC connector (J2) and power socket (J1), scaled off the drawing
)
T5_FACE_Z = TD2_5["t"]              # in the bezel's pocket the glass front is 16 above the bezel's back (the box's rim)
T5_DEPTH = 27.0                     # the box behind the rim: back wall 2.4, and 10.4 mm from the Active Cooler's top (its
#                                     fan's screw heads) to the back wall; 24 before the cooler was drawn to its drawing
# Cooling (Sterling, 23 Dec: the melt chamber Pi gets a Raspberry Pi Active Cooler; it ran at 65 C on an open bench
# with only the live view, and will also stream to YouTube, in this box near the furnace). The fan is a blower: it draws
# air in through the round intake in its top, which faces the box's back, and blows it sideways through the fins. So:
# - intake: a grille in the back wall right over the fan, and a funnel from it down to just above the fan, so the fan
#   breathes air from behind the box rather than its own exhaust; the box's inside is then the exhaust side;
# - exhaust: louvers in the left wall, the side the fins blow toward, sloping back toward the outside, so the warm air
#   leaves backward and to the operator's left: not at the operator (the screen's side), not toward the lid (in front
#   of the cabinet, and on the left when open), and away from the intake in the middle of the back;
# - nothing on the top face but the camera cable's slot; the back's other opening is the USB-C plug's hole.
T5_FUNNEL = (34.0, 24.0, 1.2, 1.0)  # the intake funnel: bore at the back wall, bore at its mouth, wall, and the mouth's
#                                     gap over the fan's top (it stops 1.4 mm short of the fan's screw heads sideways)
T5_GRILLE = (2.0, 3.2)              # the intake grille's slots in the back wall, inside the funnel: width and pitch
T5_LOUVERS = (4, 6.0, 2.4, 45.0)    # the exhaust louvers in the left wall: rows across its depth, their pitch, the
#                                     opening, and how far they slope back (no straight line of sight through them)
T5_LOUVER_SPANS = ((-36.0, -13.0), (-11.0, 11.0), (13.0, 36.0))   # each row, upright, in three between two ribs
T5_FOOT = (4.2, 30.5)               # the foot under the box: thickness (4.0 under the 0.2 gap to the bezel), and how
#                                     far in front of the rim it reaches
T5_SKIN = 0.8                       # the foot's skin under each magnet: the pockets open on its top (the inside)
T5_BOSS = 8.0                       # the 4 bosses in the back that take the M2.5 screws into the Pi's stand-offs
T5_STANDOFF = (5.0, 16.0, 6.0)      # M2.5 male-female hex stand-off in each of the Pi's holes, in place of the display's
#                                     screws: across flats, length, its female thread's depth (the M.2 HAT+'s kind)
T5_SCREW = (12.0, 4.5, 1.7, 5.6, 2.2)   # the M2.5 screws through the back: length, pan head diameter and height, and
#                                         each boss's counterbore for it (diameter, depth from the back's outside)
T5_XY = (45.0, 196.0)               # the box on the cabinet top: rim's center x, and the rim's y (world)
T5_MAG = 3.0                        # one 8 x 3 N52 disc's pull on the cabinet's painted sheet steel through the foot's
#                                     0.8 mm skin, N (est., see README; about 5 N with the magnet on the paint)
T5_CAM_SLOT_Z = -12.0               # the camera ribbon's slot in the box's top wall: its center, this far behind the rim


def td2_5() -> cq.Workplane:
    """Raspberry Pi Touch Display 2, 5 in, in its display frame (see TD2_DWG): glass, module and back frame, corner
    tabs, the Pi's four stand-offs, the FFC connector and the power socket."""
    d = TD2_DWG
    w, h = d["outline"]
    glass = rbox(0, 0, w, h, -d["lens"], 0.0, d["r"])
    fw, fh = d["frame"]
    fy1 = h / 2 - d["frame_top"]
    mod = box(-fw / 2, fw / 2, fy1 - fh, fy1, -d["back"], -d["lens"])
    s = glass.union(mod)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * d["tabs"][0], sy * d["tabs"][1]
            s = s.union(box(x - 4, x + 4, y - 4, y + 4, -d["back"] - d["tab_h"], -d["back"]))
            s = s.cut(cyl(2.5, -d["back"] - d["tab_h"] - 1, -d["back"] + 0.5, x, y))
    for sx in (-1, 1):
        for y in d["pi_y"]:
            s = s.union(cyl(5.0, -d["depth"], -d["back"], sx * d["pi_x"], y))
            s = s.cut(cyl(2.2, -d["depth"] - 1, -d["back"] - 1, sx * d["pi_x"], y))
    x, y = d["dsi"]
    s = s.union(box(x - 11.8, x + 11.8, y - 6.8, y + 6.8, -d["back"] - 2.5, -d["back"]))
    x, y = d["j1"]
    s = s.union(box(x - 2.5, x + 2.5, y - 4.0, y + 4.0, -d["back"] - 4.5, -d["back"]))
    return s


def pi5_rpi() -> cq.Workplane:
    """Raspberry Pi 5, to Raspberry Pi's mechanical drawing
    (https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf): the four M2.5 holes are 3.5 mm in
    from the end away from the USB and Ethernet ports and 58 x 49 apart, so they are not centered on the board (pi5()
    above draws them centered). Origin at the holes' center, board's bottom face at z = 0, parts on top; the USB and
    Ethernet end at +x, the USB-C and micro-HDMI edge at -y, the 40-pin header along +y. Port positions from the drawing,
    as in quickstart/make_figures.py. Its Active Cooler is drawn apart, active_cooler(), so that the box can be checked
    with it and without it."""
    ox, oy = 32.5, 28.0                                              # drawing's corner origin to the holes' center

    def b(x0, x1, y0, y1, z0, z1):
        return box(x0 - ox, x1 - ox, y0 - oy, y1 - oy, z0, z1)
    s = rbox(42.5 - ox, 0, 85, 56, 0, 1.6, 3.0)
    s = holes(s, PI5_HOLES, 2.7, -1, 3)
    s = s.union(b(6.7, 15.7, -1.3, 6.3, 1.6, 4.9))                  # USB-C power
    for x0 in (22.6, 36.0):                                           # micro-HDMI 0 and 1
        s = s.union(b(x0, x0 + 6.4, -1.0, 6.0, 1.6, 4.6))
    for x0 in (47.2, 53.5):                                           # CAM/DISP 1 and 0: vertical 22-way FFC sockets
        s = s.union(b(x0, x0 + 2.9, 0.7, 16.0, 1.6, 7.1))
    s = s.union(b(66.8, 88.0, 0.0, 18.2, 1.6, 15.1))                 # Ethernet
    s = s.union(b(70.9, 88.0, 22.0, 36.5, 1.6, 17.6))                # USB 3 (two stacked)
    s = s.union(b(70.9, 88.0, 40.2, 54.6, 1.6, 17.6))                # USB 2 (two stacked)
    s = s.union(b(7.1, 57.9, 49.5, 54.6, 1.6, 10.1))                 # 40-pin header
    s = s.union(b(*AC["fan_header"], 1.6, 1.6 + 4.25))              # FAN: the cooler's 4-pin JST-SH socket
    return s


# Raspberry Pi Active Cooler for Raspberry Pi 5, from Raspberry Pi's mechanical drawing (RP-008187-DS-1, "Active Cooler
# for Raspberry Pi 5", 1:1 on A4, https://pip-assets.raspberrypi.com/categories/993-raspberry-pi-active-cooler/documents/
# RP-008187-DS-1-raspberry-pi-active-cooler-mechanical-drawing.pdf): 63.50 x 42.50 outline, a 30 x 30 blower fan, and
# 13.70 from its push pins' tips to its fan's screw heads, the only height the drawing gives. Its two push pins clip into
# the Pi 5's two cooler holes (3.5, 9.5) and (61.5, 46.5), which places it on the board; everything else is scaled off
# the drawing's top and side views. Board coordinates, mm: x from the USB-C end, y from the HDMI edge (as pi5_rpi's b()).
#
# Heights are above the board's top face. The drawing's 13.70 is taken as the cooler's height above the board, which is
# the safe side: it includes the push pins' tips, which go through the board and latch under it, so the real cooler
# stands lower, by about the board's 1.6 mm, and has that much more room over its fan (and a wider gap under the
# funnel, which a foam ring on the funnel's mouth closes). Down from the top, the drawing's side view gives: fan screw
# heads 1.20, fan 6.81 (and 0.99 of feet), heatsink plate 1.50 under it; fins from 2.06 below the top down to the plate.
AC = dict(
    pins=((3.5, 9.5), (61.5, 46.5)),                  # push pins, on the Pi 5's cooler holes; hex caps 5.4 across
    fan=(27.5, 57.5, 18.1, 48.1),                     # the blower's housing, 30 x 30: x0, x1, y0, y1
    intake=(41.8, 33.7, 21.0),                        # the round intake in the fan's top: center x, y, and diameter
    fins=(7.0, 26.7, 9.0, 49.0),                      # the block of pin fins (6 x 9), beside the fan toward the USB-C end
    screws=((31.4, 46.3), (54.4, 45.5), (54.4, 20.5)),   # the fan's three screw heads, 3.4 across
    outline=[(7.0, 49.0), (64.0, 49.0), (64.0, 20.9), (61.0, 18.0), (45.7, 18.0), (36.5, 9.0), (6.0, 9.0),
             (3.5, 6.5), (1.0, 9.0), (1.0, 12.0), (7.0, 18.4)],   # the heatsink plate, round the pins' lobes
    top=13.7, plate=1.5, fins_top=13.7 - 2.06, fan_top=13.7 - 1.2, fan_h=6.81,
    fan_header=(64.3, 70.3, 49.5, 53.5),              # the Pi 5's FAN socket, beside the header's end (scaled off the
    #                                                   22 Dec photos): x0, x1, y0, y1
)


def active_cooler() -> tuple[cq.Workplane, cq.Workplane]:
    """(heatsink, fan) in pi5_rpi()'s frame: the heatsink plate, its block of fins and the two spring-loaded push pins;
    the fan's housing with its round intake on top, and its three screw heads."""
    ox, oy = 32.5, 28.0
    zt = 1.6                                                          # the board's top face
    top = zt + AC["top"]
    p0 = top - 10.5                                                   # the plate's underside: 10.5 below the screw heads
    pts = [(x - ox, y - oy) for x, y in AC["outline"]]
    sink = cq.Workplane("XY").polyline(pts).close().extrude(AC["plate"]).translate((0, 0, p0))
    fx0, fx1, fy0, fy1 = AC["fins"]
    fins = box(fx0 - ox, fx1 - ox, fy0 - oy, fy1 - oy, p0 + AC["plate"], zt + AC["fins_top"])
    for k in range(1, 6):                                             # the 6 x 9 pin fins: slots between the columns
        x = fx0 - ox + k * (fx1 - fx0) / 6
        fins = fins.cut(box(x - 0.6, x + 0.6, fy0 - oy - 1, fy1 - oy + 1, p0 + AC["plate"] + 1.0, top))
    for k in range(1, 9):                                             # and between the rows
        y = fy0 - oy + k * (fy1 - fy0) / 9
        fins = fins.cut(box(fx0 - ox - 1, fx1 - ox + 1, y - 0.8, y + 0.8, p0 + AC["plate"] + 1.0, top))
    sink = sink.union(fins)
    for x, y in AC["pins"]:
        sink = sink.union(cyl(2.4, zt, p0, x - ox, y - oy))                     # the pin's shank, down to the board
        sink = sink.union(cyl(4.4, p0 + AC["plate"], top - 1.5, x - ox, y - oy))  # its spring
        sink = sink.union(ngon(6, 4.7, top - 1.5, top).translate((x - ox, y - oy, 0)))   # its cap
    x0, x1, y0, y1 = AC["fan"]
    f1 = zt + AC["fan_top"]
    fan = box(x0 - ox, x1 - ox, y0 - oy, y1 - oy, f1 - AC["fan_h"], f1)
    for sx in (0, 1):                                                 # its feet on the plate
        for sy in (0, 1):
            cx, cy = (x0 + 3 if sx == 0 else x1 - 3) - ox, (y0 + 3 if sy == 0 else y1 - 3) - oy
            fan = fan.union(cyl(4.0, p0 + AC["plate"], f1 - AC["fan_h"] + 0.01, cx, cy))
    ix, iy, idia = AC["intake"]
    fan = fan.cut(cyl(idia, f1 - 0.8, f1 + 1, ix - ox, iy - oy)).union(cyl(idia - 8.0, f1 - 1.0, f1 - 0.2, ix - ox,
                                                                           iy - oy))      # the intake and its hub
    for x, y in AC["screws"]:
        fan = fan.union(cyl(3.4, f1, top, x - ox, y - oy))
    return sink, fan


def t5_display_matrix() -> np.ndarray:
    """Display frame -> box frame. Box frame: origin at the center of the rim (the bezel's back face), x to the viewer's
    right, y up, z toward the viewer. Sideways (landscape): the display's portrait top is to the viewer's left."""
    return frame_matrix(np.array([0.0, 0.0, T5_FACE_Z]), np.array([0, 1.0, 0]), np.array([-1.0, 0, 0]),
                        np.array([0, 0, 1.0]))


def t5_pi_matrix() -> np.ndarray:
    """Pi frame (pi5_rpi) -> box frame. The Pi sits on the display's four stand-offs the way Raspberry Pi's guide shows
    it: its USB and Ethernet ports toward the display's portrait bottom, its header along the side with the display's
    power socket (J1), so the supplied power lead reaches pins 2 and 6. Underside toward the display."""
    d = TD2_DWG
    on_display = frame_matrix(np.array([0.0, sum(d["pi_y"]) / 2, -d["depth"]]), np.array([0, -1.0, 0]),
                              np.array([-1.0, 0, 0]), np.array([0, 0, -1.0]))
    return t5_display_matrix() @ on_display


def t5_pt(p, m=None) -> np.ndarray:
    """A point of the Pi's frame (default) in the box frame."""
    m = t5_pi_matrix() if m is None else m
    return (m @ np.append(np.asarray(p, float), 1.0))[:3]


def t5_layout() -> dict:
    """Where the Pi's parts, and its Active Cooler's, land in the box frame (the box's cut-outs are placed from these).
    The cooler's spans are from Raspberry Pi's drawing (AC); 'intake' is the center of the round intake in the fan's
    top, 'pins' the cooler's two push pins."""
    def span(x0, x1, y0, y1, z0, z1):
        pts = np.array([t5_pt((x - 32.5, y - 28.0, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
        return pts.min(axis=0), pts.max(axis=0)
    zt = 1.6                                                          # the board's top face, Pi frame
    xs, ys = zip(*AC["outline"])
    f1 = zt + AC["fan_top"]
    ix, iy, _ = AC["intake"]
    return dict(holes=[t5_pt((x, y, 0))[:2] for x, y in PI5_HOLES],
                usbc=span(6.7, 15.7, -1.3, 6.3, 1.6, 4.9), cam0=span(53.5, 56.4, 0.7, 16.0, 1.6, 7.1),
                cam1=span(47.2, 50.1, 0.7, 16.0, 1.6, 7.1), ports=span(66.8, 88.0, 0.0, 54.6, 1.6, 17.6),
                cooler=span(min(xs), max(xs), min(ys), max(ys), zt, zt + AC["top"]),
                fan=span(*AC["fan"], f1 - AC["fan_h"], f1), fins=span(*AC["fins"], zt, zt + AC["fins_top"]),
                intake=t5_pt((ix - 32.5, iy - 28.0, f1)),
                pins=[t5_pt((x - 32.5, y - 28.0, zt))[:2] for x, y in AC["pins"]],
                fan_header=span(*AC["fan_header"], zt, zt + 4.25), board=span(0, 85, 0, 56, 0, 1.6))


def t5_vents() -> dict:
    """The Active Cooler's air in the box frame. In: a grille in the back wall over the fan, and a funnel from the
    grille to just over the fan's intake (T5_FUNNEL, T5_GRILLE), so the fan breathes the air behind the box. Out:
    louvers in the left wall, the side the fins blow toward, sloping back toward the outside (T5_LOUVERS). Returns the
    funnel (to add to the box), the grille's and the louvers' cutters, and their numbers."""
    d = TD2_5
    ow = d["w"] + 2 * FIT + 2 * D_BORDER
    L = t5_layout()
    zb = -T5_DEPTH
    zw = zb + WALL                                                    # the back wall's inside face
    ix, iy, _ = L["intake"]
    db, dm, fw, fgap = T5_FUNNEL
    zm = L["fan"][0][2] - fgap                                        # the mouth: fgap behind the fan's top
    k = (db - dm) / 2 / (zm - zw)                                     # the taper: radius lost per mm toward the fan

    def cone(r_w, z0, z1):                                            # radius r_w at the wall, tapering at k
        r0, r1 = r_w - k * (z0 - zw), r_w - k * (z1 - zw)
        return cq.Workplane("XY").add(cq.Solid.makeCone(r0, r1, z1 - z0, cq.Vector(ix, iy, z0), cq.Vector(0, 0, 1)))
    funnel = cone(db / 2 + fw, zw - 1.0, zm).cut(cone(db / 2, zw - 0.01, zm + 1.0))
    gw, gp = T5_GRILLE
    gr = db / 2 - 0.8                                                 # the grille's slots stop 0.8 inside the bore
    n = int((gr - gw / 2) // gp)
    slots = None
    for j in range(-n, n + 1):
        y = iy + j * gp
        sl = box(ix - gr - 1, ix + gr + 1, y - gw / 2, y + gw / 2, zb - 1, zw + 0.01)
        slots = sl if slots is None else slots.union(sl)
    grille = slots.intersect(cyl(2 * gr, zb - 1, zw + 0.01, ix, iy))
    nl, pitch, h, ang = T5_LOUVERS
    t = math.tan(math.radians(ang))
    xi, xo = -ow / 2 + WALL, -ow / 2                                  # the left wall's inside and outside faces
    zs = [zw + 2.8 + h / 2 + j * pitch for j in range(nl)]            # each row's middle at the wall's inside face
    louvers = None
    for zc in zs:
        dz = t * WALL                                                 # back by this much at the outside face
        pts = [(xi + 1.0, zc - h / 2 + t), (xi + 1.0, zc + h / 2 + t), (xo - 1.0, zc - dz + h / 2 - t),
               (xo - 1.0, zc - dz - h / 2 - t)]
        for y0, y1 in T5_LOUVER_SPANS:
            sl = cq.Workplane("XZ").polyline(pts).close().extrude(-(y1 - y0)).translate((0, y0, 0))
            louvers = sl if louvers is None else louvers.union(sl)
    return dict(funnel=funnel, grille=grille, louvers=louvers, axis=(ix, iy), wall_z=zw, mouth_z=zm, taper=k,
                grille_area=grille.val().Volume() / (zw + 0.01 - (zb - 1)),
                louver_area=nl * h * math.cos(math.radians(ang)) * sum(y1 - y0 for y0, y1 in T5_LOUVER_SPANS),
                louver_z=[zs[0] - h / 2 - t * WALL, zs[-1] + h / 2])


def t5_box() -> tuple[cq.Workplane, list, list]:
    """The new box (PETG), in the box frame: walls the door bezel's outline, the bezel's four screw bosses (M3 inserts
    where the door box has them), four bosses that press on the Pi's stand-off screws so the screen and Pi can't move,
    a foot with four magnets underneath, and the openings: a hole in the back for the USB-C power plug (through a 90 deg
    adapter in the Pi's port), the right wall open at the USB and Ethernet ports, a slot in the top for the camera's
    ribbon over CAM/DISP 0, and the Active Cooler's air (t5_vents): a grille in the back with a funnel down to the fan,
    and louvers in the left wall. Returns (box, bezel screw points, magnet points)."""
    d = TD2_5
    ow, oh = d["w"] + 2 * FIT + 2 * D_BORDER, d["h"] + 2 * FIT + 2 * D_BORDER          # 154.3 x 102.3: the door bezel
    bez_pts = [(sx * 45.0, sy * (oh / 2 - D_BORDER / 2 - 0.4)) for sx in (-1, 1) for sy in (-1, 1)]
    L = t5_layout()
    zb = -T5_DEPTH
    shell = rbox(0, 0, ow, oh, zb, 0, 4.0).cut(rbox(0, 0, ow - 2 * WALL, oh - 2 * WALL, zb + WALL, 1, 2.0))
    for x, y in bez_pts:              # as on the door box, but down to the back wall: the box prints on its back
        shell = shell.union(cyl(7.5, zb + 1, 0, x, y)).union(box(x - 3.75, x + 3.75, y,
                                                                 math.copysign(oh / 2 - 0.5, y), zb + 1, 0))
    shell = holes(shell, bez_pts, INSERT_M3, -7, 1)
    # the Pi's four holes carry M2.5 male-female stand-offs (in place of the display's screws; T5_STANDOFF): a boss
    # from the back wall to 0.2 mm short of each one's end, with a clearance hole and a counterbore from outside, so
    # an M2.5 screw through the back pulls the box, Pi and screen together. The bosses stop behind the Active Cooler's
    # top, so they no longer need cutting back round its push pins and FAN socket
    ztip = t5_standoff_top() - 0.2
    sl, hd, hh, cbd, cbh = T5_SCREW
    for x, y in L["holes"]:
        shell = shell.union(cyl(T5_BOSS, zb + 1, ztip, x, y))
    shell = holes(shell, L["holes"], 2.9, zb - 1, ztip + 1)
    shell = holes(shell, L["holes"], cbd, zb - 1, zb + cbh)
    # USB-C: a 90 deg adapter in the Pi's port turns it to face the back; the plug goes in through this hole
    (ux0, uy0, uz0), (ux1, uy1, uz1) = L["usbc"]
    ucx = (ux0 + ux1) / 2
    shell = shell.cut(rbox(ucx, uy1 + 5.0, 17.0, 12.0, zb - 1, zb + WALL + 1, 2.0))
    # USB and Ethernet: the right wall open from the rim down past the stack's top
    (px0, py0, pz0), (px1, py1, pz1) = L["ports"]
    shell = shell.cut(box(ow / 2 - WALL - 1, ow / 2 + 1, py0 - 1.5, py1 + 1.5, pz0 - 2.5, 1))
    # the camera's ribbon, up out of the top wall over CAM/DISP 0, the way Raspberry Pi's 500 mm cable reaches the arm
    # (cable.py): 19 x 6.5. The back wall has no slot behind the socket any more: it would let the box's warm air out
    # beside the cooler's intake (and the cable came up short that way)
    (cx0, cy0, _), (cx1, cy1, _) = L["cam0"]
    cxm = (cx0 + cx1) / 2
    shell = shell.cut(box(cxm - 9.5, cxm + 9.5, oh / 2 - WALL - 1, oh / 2 + 1, T5_CAM_SLOT_Z - 3.25,
                          T5_CAM_SLOT_Z + 3.25))
    # the Active Cooler's air: in through the back's grille and the funnel, out through the left wall's louvers
    V = t5_vents()
    shell = shell.union(V["funnel"]).cut(V["grille"]).cut(V["louvers"])
    # the foot: under the bottom wall, from the back to T5_FOOT[1] in front of the rim (under the bezel too)
    ft, fz1 = T5_FOOT
    foot = box(-ow / 2, ow / 2, -oh / 2 - ft, -oh / 2 - 0.2, zb, fz1).edges("|Y").fillet(3.0)   # 0.2 below the bezel
    foot = foot.union(box(-ow / 2 + 3.0, ow / 2 - 3.0, -oh / 2 - 0.3, -oh / 2 + 0.01, zb + 3.0, -0.05))  # joins the wall
    shell = shell.union(foot)
    # magnet pockets: blind, opening on the foot's inside (Gage, 23 Dec), each leaving a skin T5_SKIN thick under
    # the magnet, so nothing shows underneath and the steel pulls each magnet down into its pocket. The two at the
    # back open into the box (through its bottom wall); the two in front of the bezel open on the foot's top face
    mags = [(sx * (ow / 2 - 10.0), z) for sx in (-1, 1) for z in (zb + 9.0, fz1 - 7.0)]
    y0 = -oh / 2 - ft + T5_SKIN
    for x, z in mags:
        y1 = -oh / 2 + WALL + 1.0 if z < 0 else -oh / 2 + 0.5
        shell = shell.cut(cq.Workplane("XZ").circle(MAGNET[0] / 2 + 0.1).extrude(-(y1 - y0)).translate((x, y0, z)))
    return shell, bez_pts, mags


def t5_standoff_top() -> float:
    """z (box frame) of the stand-offs' ends: the Pi's top face plus their length."""
    return t5_layout()["board"][0][2] - T5_STANDOFF[1]


def t5_fasteners() -> tuple[cq.Shape, cq.Shape]:
    """The four M2.5 stand-offs (hex, their female thread drawn as a bore; the male thread down through the Pi's hole
    into the display's stand-off is left out) and the four M2.5 screws through the back into them, in the box frame."""
    af, ln, fd = T5_STANDOFF
    sl, hd, hh, cbd, cbh = T5_SCREW
    L = t5_layout()
    z0 = L["board"][0][2]                                              # the Pi's top face (toward the back)
    zt = z0 - ln
    zb = -T5_DEPTH
    so = sc = None
    for x, y in L["holes"]:
        s = ngon(6, af, zt, z0).translate((x, y, 0)).cut(cyl(2.5, zt - 1, zt + fd, x, y))
        h = cyl(hd, zb + cbh - hh, zb + cbh, x, y).union(cyl(2.4, zb + cbh, zb + cbh + sl, x, y))
        so = s if so is None else so.union(s)
        sc = h if sc is None else sc.union(h)
    return so.val(), sc.val()


def t5_place(g: dict) -> np.ndarray:
    """Box frame -> the top unit's frame: the screen faces the operator (-y), the foot on the cabinet top, the rim's
    center at T5_XY."""
    oh = TD2_5["h"] + 2 * FIT + 2 * D_BORDER
    o = g["base"]
    org = np.array([T5_XY[0], T5_XY[1], M["cabinet_top"] + T5_FOOT[0] + oh / 2]) - o
    return frame_matrix(org, np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, -1.0, 0]))


def top_screen(g: dict) -> list[Piece]:
    """The top unit's screen: the 5 in Touch Display 2 in the door casing's bezel, on a new box (t5_box) that stands on
    the cabinet top beside the dock, its face toward the operator."""
    d = TD2_5
    shell, bez_pts, mags = t5_box()
    bezel, _ = display_bezel(d, D_BORDER, 2.5, bez_pts, "top")          # the door bezel: same function and numbers
    m = t5_place(g)
    disp = moved(td2_5().val(), t5_display_matrix())
    pi = moved(pi5_rpi().val(), t5_pi_matrix())
    sink, fan = active_cooler()
    cooler = moved(sink.union(fan).val(), t5_pi_matrix())
    oh = d["h"] + 2 * FIT + 2 * D_BORDER
    magnets = None
    for x, z in mags:
        mm = cq.Workplane("XZ").circle(MAGNET[0] / 2).extrude(-MAGNET[1]).translate(
            (x, -oh / 2 - T5_FOOT[0] + T5_SKIN, z))
        magnets = mm if magnets is None else magnets.union(mm)
    standoffs, screws = t5_fasteners()
    box_print = moved(shell.val(), bed_matrix([shell.val()]))           # on its back: walls up, no supports
    return [
        Piece("top_screen_box", "top", moved(shell.val(), m), "print", PRINT_COL["top"],
              "the screen's box: walls, the bosses that hold the Pi, the foot with 4 magnets, openings for USB-C, "
              "USB and Ethernet and the camera ribbon (out of its top), and the Active Cooler's air: a grille and "
              "funnel in the back, louvers in the left wall; print on its back", "box", "PETG", box_print),
        Piece("top_screen_bezel", "top", moved(bezel.val(), m), "print", PRINT_COL["top"],
              "the door casing's bezel, unchanged: holds the Touch Display 2; print face down", "box", "PETG",
              print_shape=moved(bezel.val(), bed_matrix([bezel.val()], True))),
        Piece("top_screen_magnets", "top", moved(magnets.val(), m), "bought", MAGNET_COL,
              "4 x N52 discs 8 x 3, in blind pockets in the foot's top (inside), 0.8 mm above its underside; a drop "
              "of glue each", "box"),
        Piece("top_standoffs", "top", moved(standoffs, m), "bought", ALU,
              "4 x M2.5 x 16 male-female hex stand-offs (5 mm across flats), in place of the display's 4 Pi screws",
              "box"),
        Piece("top_back_screws", "top", moved(screws, m), "bought", STEEL,
              "4 x M2.5 x 12 pan head screws: through the back's bosses into the stand-offs", "box"),
        Piece("pi5_top", "top", moved(pi, m), "bought", PCB, "Pi 5 (the melt chamber Pi), on the display's stand-offs",
              "box"),
        Piece("active_cooler_top", "top", moved(cooler, m), "bought", COOLER_COL,
              "Raspberry Pi Active Cooler, clipped on the Pi 5: drawn to Raspberry Pi's drawing RP-008187 (not found or "
              "fitted yet; the box works without it)", "box"),
        Piece("touch_display_2_5in_top", "top", moved(disp, m), "bought", BLACK,
              "Raspberry Pi Touch Display 2, 5 in (already on the melt chamber Pi)", "box"),
    ]


# mass of the bought parts, g (the Touch Display 2's is not published: its glass, module and frame at 2.5 g/cm3 for
# the glass and 2.0 for the module, about 125 g; the Pi 5 with its Active Cooler about 66 g, of which the cooler's
# aluminum heatsink and fan about 20 g, est.)
T5_MASS = {"pi5_top": 46.0, "active_cooler_top": 20.0, "touch_display_2_5in_top": 125.0, "top_screen_magnets": 4.6,
           "top_standoffs": 4.0, "top_back_screws": 2.0}
COOLER_COL = (0.62, 0.64, 0.68)       # the Active Cooler: anodized aluminum and a black fan, drawn gray


def t5_stability(P: list[Piece], g: dict | None = None) -> dict:
    """Is the screen box stable where it stands? Its center of mass (printed parts at PETG's 1.27 g/cm3, bought parts
    from T5_MASS), the foot's footprint, and the push at the box's top edge, square to the screen, that tips it over
    backward or forward: with its weight alone, and with the four magnets' pull (T5_MAGNET each). Also the side pull
    that slides it (friction 0.3)."""
    g = g or top_geometry()
    o = g["base"]
    names = SCREEN_PIECES
    mass, mom = 0.0, np.zeros(3)
    parts = {}
    for p in P:
        if p.name not in names:
            continue
        mg = T5_MASS.get(p.name, p.shape.Volume() / 1000.0 * 1.27)
        c = p.shape.Center() if p.kind == "bought" else cq.Shape.centerOfMass(p.shape)
        c = np.array([c.x, c.y, c.z]) + o
        mass += mg
        mom += mg * c
        parts[p.name] = round(mg, 1)
    com = mom / mass
    box_ = [p for p in P if p.name == "top_screen_box"][0].shape.BoundingBox()
    top_z = max(p.shape.BoundingBox().zmax for p in P if p.name in names) + o[2]
    y_front, y_back = box_.ymin + o[1], box_.ymax + o[1]          # the foot's front edge and the box's back
    h = top_z - M["cabinet_top"]
    W = mass / 1000.0 * 9.81
    mags_y = [y_front + 7.0, y_back - 9.0]                        # magnet rows: front of the foot, under the back
    out = dict(mass_g=round(mass), parts_g=parts, com=np.round(com, 1).tolist(),
               com_height_mm=round(com[2] - M["cabinet_top"], 1), top_height_mm=round(h, 1),
               foot_y=[round(y_front, 1), round(y_back, 1)])
    # tipping backward (pushed on the screen) about the back edge; forward (pulled from the back) about the foot's front
    for name, edge, lever_w, mag_lev in (("backward", y_back, y_back - com[1], [y_back - y for y in mags_y]),
                                         ("forward", y_front, com[1] - y_front, [y - y_front for y in mags_y])):
        alone = W * lever_w / 1000.0 / (h / 1000.0)
        held = (W * lever_w + 2 * T5_MAG * sum(mag_lev)) / 1000.0 / (h / 1000.0)
        out[f"tip_{name}_N"] = dict(weight_only=round(alone, 2), with_magnets=round(held, 1))
    out["slide_N"] = dict(weight_only=round(0.3 * W, 2), with_magnets=round(0.3 * (W + 4 * T5_MAG), 1))
    return out


def t5_cooling(P: list[Piece] | None = None, g: dict | None = None, model=None) -> dict:
    """The Active Cooler in the box (Sterling, 23 Dec): the room over its fan, the funnel's gaps, the areas the air
    goes through, how far the cables stay from the fan and the funnel, that the box takes the Pi with the cooler and
    without it, and which way the warm air leaves (world: from the operator's side, the lid at each angle)."""
    L = t5_layout()
    V = t5_vents()
    zb, zw = -T5_DEPTH, -T5_DEPTH + WALL
    shell = t5_box()[0].val()
    sink, fan = active_cooler()
    pim = t5_pi_matrix()
    pi, cooler, fan_ = (moved(w.val(), pim) for w in (pi5_rpi(), sink.union(fan), fan))
    funnel = V["funnel"].val()
    ix, iy = V["axis"]
    # the cables near the fan, in the box frame: the camera's (cable.in_box, drawn 3 mm thick as in cable.py), the
    # USB-C plug and its 90 deg adapter (the back's hole, from the back wall to the port), and the FAN socket
    import cable
    pts = cable.in_box("top")
    cam = _seg(pts[0], pts[1], 3.0)
    for a, b in zip(pts[1:-1], pts[2:]):
        cam = cam.union(_seg(a, b, 3.0))
    (ux0, uy0, uz0), (ux1, uy1, uz1) = L["usbc"]
    ucx = (ux0 + ux1) / 2
    usbc = box(ucx - 8.5, ucx + 8.5, uy0, uy1 + 11.0, zb - 20.0, uz1)
    (hx0, hy0, hz0), (hx1, hy1, hz1) = L["fan_header"]
    hdr = box(hx0, hx1, hy0, hy1, hz0 - 4.0, hz1)                     # the socket and the plug on it, 4 mm
    near = {}
    for n, c in (("camera_cable", cam), ("usb_c_plug_and_adapter", usbc), ("fan_socket_and_plug", hdr)):
        near[n] = dict(to_fan_mm=round(c.val().distance(fan_), 1), to_funnel_mm=round(c.val().distance(funnel), 1),
                       to_grille_mm=round(c.val().distance(V["grille"].val()), 1))
    screws = [t5_pt((x - 32.5, y - 28.0, 0.0), pim)[:2] for x, y in AC["screws"]]
    r_out = T5_FUNNEL[1] / 2 + T5_FUNNEL[2]
    out = dict(
        cooler="Raspberry Pi Active Cooler, to Raspberry Pi's drawing RP-008187: 63.5 x 42.5, 13.7 tall, taken as its "
               "height over the board (the safe side: its push pins go through the board, so the real one stands "
               "lower, by about 1.6 mm)",
        cooler_top_to_back_wall_mm=round(L["cooler"][0][2] - zw, 2),
        fan_top_to_back_wall_mm=round(L["fan"][0][2] - zw, 2),
        funnel=dict(bore_mm=list(T5_FUNNEL[:2]), wall_mm=T5_FUNNEL[2], length_mm=round(V["mouth_z"] - zw, 2),
                    off_vertical_deg=round(math.degrees(math.atan(V["taper"])), 1),
                    mouth_gap_over_fan_mm=round(funnel.distance(fan_), 2),
                    side_gap_to_fan_screws_mm=round(min(math.hypot(x - ix, y - iy) for x, y in screws) - 1.7 - r_out,
                                                    2),
                    gap_to_cooler_mm=round(funnel.distance(cooler), 2)),
        areas_mm2=dict(fan_intake=round(math.pi / 4 * AC["intake"][2] ** 2), funnel_mouth=round(
            math.pi / 4 * T5_FUNNEL[1] ** 2), grille_open=round(V["grille_area"]), louvers_open=round(V["louver_area"]),
            mouth_leak_ring=round(math.pi * T5_FUNNEL[1] * T5_FUNNEL[3])),
        other_openings_mm2=dict(usb_c_hole=round(17.0 * 12.0 - (4 - math.pi) * 2.0 ** 2),
                                port_opening=round((L["ports"][1][1] - L["ports"][0][1] + 3.0) *
                                                   (1.0 - (L["ports"][0][2] - 2.5) - 1.0)),
                                camera_slot=round(19.0 * 6.5)),
        cables=near,
        with_cooler=dict(box_to_pi_gap_mm=round(shell.distance(pi), 2), box_to_cooler_gap_mm=round(
            shell.distance(cooler), 2), box_pi_overlap_mm3=round(shell.intersect(pi).Volume(), 3),
            box_cooler_overlap_mm3=round(shell.intersect(cooler).Volume(), 3),
            pi_cooler_overlap_mm3=round(pi.intersect(cooler).Volume(), 3)),
        without_cooler=dict(box_to_pi_gap_mm=round(shell.distance(pi), 2),
                            box_pi_overlap_mm3=round(shell.intersect(pi).Volume(), 3),
                            funnel_mouth_to_board_mm=round(funnel.distance(pi), 1)),
        print=dict(funnel_overhang_deg_from_vertical=round(math.degrees(math.atan(V["taper"])), 1),
                   louvers_overhang_deg_from_vertical=T5_LOUVERS[3], supports="none (the box prints on its back)"),
    )
    # which way the air goes, in the world: the grille faces away from the operator; the louvers blow back and to
    # the operator's left. The lid at each angle (as lid_swing turns it): its nearest point to the louvers.
    g = g or top_geometry(model)
    model = model or _model()
    m = placements(model)["top"] @ t5_place(g)
    lc = np.array([-(TD2_5["w"] + 2 * FIT + 2 * D_BORDER) / 2, 0.0, sum(V["louver_z"]) / 2])
    lw = (m @ np.append(lc, 1.0))[:3]
    t = math.radians(T5_LOUVERS[3])
    dirw = m[:3, :3] @ np.array([-math.cos(t), 0.0, -math.sin(t)])
    gw = m[:3, :3] @ np.array([0.0, 0.0, -1.0])
    hood = [q.shape for q in model.hood_parts() if q.name in ("hood", "hood_window", "hood_knob")]
    hinge = np.asarray(model.HINGE, float)
    lid = {}
    pt = cq.Vertex.makeVertex(*lw)
    for a in range(0, 106, 15):
        hs = [h.rotate(cq.Vector(*hinge), cq.Vector(*(hinge + np.array([0, -1.0, 0]))), float(a)) for h in hood]
        best = None
        for h in hs:
            ext = BRepExtrema_DistShapeShape(pt.wrapped, h.wrapped)
            ext.Perform()
            q = ext.PointOnShape2(1)
            q = np.array([q.X(), q.Y(), q.Z()])
            if best is None or ext.Value() < best[0]:
                best = (ext.Value(), q)
        v = best[1] - lw
        lid[a] = dict(distance_mm=round(best[0]), off_exhaust_deg=round(math.degrees(math.acos(
            float(np.dot(v, dirw) / np.linalg.norm(v))))), lid_in_front_by_mm=round(lw[1] - best[1][1]))
    out["air_world"] = dict(grille_faces=np.round(gw, 2).tolist(), louvers_blow=np.round(dirw, 2).tolist(),
                            louvers_center=np.round(lw, 1).tolist(),
                            operator_off_exhaust_deg=round(math.degrees(math.acos(float(np.dot(
                                np.array([0, -1.0, 0]), dirw))))), lid=lid)
    return out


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
    top = frame_matrix(np.array([T_BASE_XY[0], T_BASE_XY[1], M["cabinet_top"]]), np.array([1.0, 0, 0]),
                       np.array([0, 1.0, 0]), np.array([0, 0, 1.0]))
    return dict(front=front, door=door, top=top)


# ============================================================================================================ export
def all_pieces(with_context=True) -> list[Piece]:
    g = top_geometry()
    P = front_unit_dual() + door_unit() + top_unit(g)
    import cable                                # the top unit's camera cable, along its route (cable.py)
    P.append(cable.cable_piece(g))
    if with_context:
        P += front_context() + door_context()
    return P


# Print files (Gage, 22 Dec): one STEP for each printed part of the front and door casings, its bottom (the box) and
# its top (the bezel), each laid on the bed the way it prints. The front bottom carries the TPU sleeve as a body of its
# own, on the spigot where it goes: slicers load each body of a STEP as a part of one object, so the sleeve can be given
# TPU and printed with the box on a two-nozzle printer (the H2D), or the two printed apart from their STLs.
PRINT_FILES = {
    "front_bottom": ("front_box", "front_sleeve"),
    "front_top": ("front_bezel",),
    "front_hq_cradle": ("front_hq_cradle",),
    "door_bottom": ("door_box",),
    "door_top": ("door_bezel",),
    "top_screen_bottom": ("top_screen_box",),
    "top_screen_top": ("top_screen_bezel",),      # the door casing's bezel: the same part as door_top
}
# The one-camera front casing of 22 Dec, kept as a fallback in exports/one-camera/: its bottom for the HQ Camera M12 or
# for a Camera Module 3, with the same TPU sleeve. Its top is front_top.step, the same bezel.
FALLBACK_FILES = {
    "front_bottom_1cam_hq": ("front_box_1cam_hq", "front_sleeve"),
    "front_bottom_1cam_cm3": ("front_box_1cam_cm3", "front_sleeve"),
}
CASING_ONLY = ("front", "door")     # <unit>_unit.step holds only the printed casing; the top's keeps its bought parts
MATERIAL_TAG = {"PETG, black": "PETG", "TPU 95A": "TPU", "PETG": "PETG", "ASA": "ASA"}


def bed_matrix(shapes, flip: bool = False) -> np.ndarray:
    """The rigid move that lays these shapes on a print bed together: turned over about x if flip (face down), then
    centered on x = y = 0 with the lowest point at z = 0."""
    r = np.diag([1.0, -1.0, -1.0, 1.0]) if flip else np.eye(4)
    bbs = [moved(s, r).BoundingBox() for s in shapes]
    t = np.eye(4)
    t[:3, 3] = (-(min(b.xmin for b in bbs) + max(b.xmax for b in bbs)) / 2,
                -(min(b.ymin for b in bbs) + max(b.ymax for b in bbs)) / 2, -min(b.zmin for b in bbs))
    return t @ r


def print_shape(p: Piece) -> cq.Shape:
    """The piece alone, laid on the bed the way it prints (as its STL)."""
    if p.print_shape is not None:
        return p.print_shape
    return moved(p.shape, bed_matrix([p.shape], p.print_flip))


def print_file_bodies(P: list[Piece], stem: str) -> list[tuple[Piece, cq.Shape]]:
    """The bodies of one print file, laid on the bed together (they keep their places relative to each other)."""
    by_name = {p.name: p for p in P}
    ps = [by_name[n] for n in {**PRINT_FILES, **FALLBACK_FILES}[stem]]
    if len(ps) == 1 and ps[0].print_shape is not None:
        return [(ps[0], ps[0].print_shape)]
    m = bed_matrix([p.shape for p in ps], ps[0].print_flip)
    return [(p, moved(p.shape, m)) for p in ps]


def export(P: list[Piece], units=("front", "door", "top")) -> dict:
    """Writes the files of `units` (STEP, print STEPs, STLs) and returns parts.json's content for all of them."""
    (OUT / "stl").mkdir(parents=True, exist_ok=True)
    (OUT / "print").mkdir(parents=True, exist_ok=True)
    (OUT / "one-camera").mkdir(parents=True, exist_ok=True)
    (OUT / "top-2in8").mkdir(parents=True, exist_ok=True)
    P = P + front_one_camera("hq") + front_one_camera("cm3") + top_display_2in8(top_geometry())
    info = {"units": {}, "print_files": [], "parts": []}
    for u in ("front", "door", "top", "top28"):
        keep = ("print",) if u in CASING_ONLY else ("print", "bought")
        assy = cq.Assembly(name="top_display_2in8" if u == "top28" else f"{u}_unit")
        for p in P:
            if p.unit == u and p.kind in keep and not p.name.endswith("_cm3"):
                assy.add(p.shape, name=p.name, color=cq.Color(*p.color))
        path = OUT / "top-2in8" / "top_display_2in8.step" if u == "top28" else OUT / f"{u}_unit.step"
        if u in units or (u == "top28" and "top" in units):
            assy.export(str(path))
        info["units"][u] = dict(step=str(path.relative_to(HERE)), holds=" + ".join(assy.children[i].name
                                for i in range(len(assy.children))))
    for stem in list(PRINT_FILES) + list(FALLBACK_FILES):
        bodies = print_file_bodies(P, stem)
        u = "front" if stem in FALLBACK_FILES else bodies[0][0].unit
        path = OUT / ("one-camera" if stem in FALLBACK_FILES else "print") / f"{stem}.step"
        assy = cq.Assembly(name=stem)
        for p, s in bodies:
            assy.add(s, name=f"{p.name}_{MATERIAL_TAG[p.material]}", color=cq.Color(*p.color))
        if u in units:
            assy.export(str(path))
        bb = cq.Compound.makeCompound([s for _, s in bodies]).BoundingBox()
        rec = dict(file=str(path.relative_to(HERE)), bodies=[f"{p.name}_{MATERIAL_TAG[p.material]}" for p, _ in bodies],
                   materials=[p.material for p, _ in bodies],
                   bbox_mm=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
                   on_bed=[round(bb.zmin, 3), round(bb.zmax, 1)], valid=all(s.isValid() for _, s in bodies))
        if len(bodies) > 1:
            a, b = bodies[0][1], bodies[1][1]
            rec["bodies_overlap_mm3"] = round(a.intersect(b).Volume(), 3)
            rec["bodies_gap_mm"] = round(a.distance(b), 3)
        info["print_files"].append(rec)
    for p in P:
        if p.kind != "print":
            continue
        sub = {"front1": "one-camera", "top28": "top-2in8"}.get(p.unit, "stl")
        path = OUT / sub / f"{p.name}.stl"
        ps = print_shape(p)
        if p.unit in units or (p.unit == "front1" and "front" in units) or (p.unit == "top28" and "top" in units):
            cq.exporters.export(cq.Workplane().add(ps), str(path), tolerance=0.05, angularTolerance=0.15)
        bb = ps.BoundingBox()
        vol = ps.Volume() / 1000.0
        info["parts"].append(dict(name=p.name, unit=p.unit, material=p.material, note=p.note,
                                  bbox_mm=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
                                  volume_cm3=round(vol, 1), grams_petg=round(vol * 1.27, 0),
                                  stl=str(path.relative_to(HERE)), valid=p.shape.isValid()))
    return info


ONE_PART = {"magnetic_base", "base_arms", "base_clamp"}
CABLE_TOUCHES = {"cm3_top", "top_camera_pod", "top_pod_lid", "rod", "pi5_top"}   # the camera cable's contacts by design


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
                rec = dict(unit=u, a=a.name, b=b.name, overlap_mm3=round(v, 2))
                if a.name == "front_sleeve" and b.name == "led_ring":
                    rec["by_design"] = "the TPU sleeve is 0.2 mm a side bigger than the ring's hole, so it grips"
                out.append(rec)
    for u in ("front", "door", "top"):
        mine = [p for p in P if p.unit == u and p.kind != "machine"]
        for i, a in enumerate(mine):
            for b in mine[i + 1:]:
                if {a.name, b.name} <= ONE_PART:
                    continue                    # pieces of one bought part (the Neoteck base, its arms and clamp)
                v = a.shape.intersect(b.shape).Volume()
                if v > 0.5:
                    rec = dict(unit=u, a=a.name, b=b.name, overlap_mm3=round(v, 2))
                    if "camera_cable" in (a.name, b.name) and {a.name, b.name} & CABLE_TOUCHES:
                        rec["by_design"] = ("the cable is drawn as a 3 mm bar along its center line: it plugs into the "
                                            "camera and the Pi, goes out through the pod lid's 2 mm slot and lies on "
                                            "the rod")
                    out.append(rec)
    return {"overlaps": [o for o in out if o["overlap_mm3"] > 0.5 and "by_design" not in o],
            "by_design": [o for o in out if "by_design" in o], "pairs_checked": len(out)}


def lid_swing(P: list[Piece], model=None, angles=range(0, 106, 15)) -> dict:
    """The furnace lid turned about its hinge (as animate.py opens it) against each piece of the top unit: the
    smallest gap at each angle, in mm (0 = touching or overlapping)."""
    model = model or _model()
    pl = placements(model)["top"]
    mine = [(p.name, moved(p.shape, pl)) for p in P if p.unit == "top"]
    hood = [p.shape for p in model.hood_parts() if p.name in ("hood", "hood_window", "hood_knob")]
    hinge = np.asarray(model.HINGE, float)
    out = {}
    for a in angles:
        lid = [h.rotate(cq.Vector(*hinge), cq.Vector(*(hinge + np.array([0, -1.0, 0]))), float(a)) for h in hood]
        gaps = {n: min(s.distance(h) for h in lid) for n, s in mine}
        n = min(gaps, key=gaps.get)
        arm = {k: v for k, v in gaps.items() if k in ARM_PIECES}
        na = min(arm, key=arm.get)
        out[int(a)] = dict(gap_mm=round(gaps[n], 1), nearest=n, arm_gap_mm=round(arm[na], 1), arm_nearest=na,
                           screen_gap_mm=round(min(v for k, v in gaps.items() if k in SCREEN_PIECES), 1))
    return out


ARM_PIECES = {"base_arms", "base_clamp", "rod", "top_camera_pod", "top_pod_lid", "cm3_top", "camera_cable"}
SCREEN_PIECES = ("top_screen_box", "top_screen_bezel", "top_screen_magnets", "pi5_top", "active_cooler_top",
                 "touch_display_2_5in_top", "top_standoffs", "top_back_screws")


def _vertex_diff(a: cq.Shape, b: cq.Shape):
    """The largest difference between two solids' sorted vertices (mm), or None if their counts differ: a check that
    two solids are the same that doesn't lean on a boolean of coincident faces (which can leave slivers)."""
    va = sorted((v.X, v.Y, v.Z) for v in a.Vertices())
    vb = sorted((v.X, v.Y, v.Z) for v in b.Vertices())
    if len(va) != len(vb):
        return None
    return round(float(np.abs(np.array(va) - np.array(vb)).max()), 6)


def top_screen_checks(P: list[Piece], model=None) -> dict:
    """The 5 in screen box where it stands: inside the cabinet top's outline, on it and not into it, its gaps to the
    arm's parts and to the closed lid, and that its bezel is the door casing's (same solid, laid on the bed)."""
    model = model or _model()
    pl = placements(model)["top"]
    mine = {p.name: moved(p.shape, pl) for p in P if p.name in SCREEN_PIECES}
    bb = cq.Compound.makeCompound(list(mine.values())).BoundingBox()
    fx, fy = model.FR_X, model.FR_Y
    cab = [q.shape for q in model.frame_parts() if q.name == "cabinet"][0]
    hood = [q.shape for q in model.hood_parts() if q.name in ("hood", "hood_window", "hood_knob", "hood_hinge")]
    others = {p.name: moved(p.shape, pl) for p in P if p.unit == "top" and p.name not in SCREEN_PIECES}
    gaps = {n: round(min(s.distance(o) for s in mine.values()), 1) for n, o in others.items()}
    by = {p.name: p for p in P}
    a, b = print_shape(by["top_screen_bezel"]), print_shape(by["door_bezel"])
    return dict(
        footprint_mm=dict(x=[round(bb.xmin, 1), round(bb.xmax, 1)], y=[round(bb.ymin, 1), round(bb.ymax, 1)],
                          z=[round(bb.zmin, 1), round(bb.zmax, 1)]),
        on_cabinet_top=bool(fx[0] <= bb.xmin and bb.xmax <= fx[1] and fy[0] <= bb.ymin and bb.ymax <= fy[1]),
        cabinet_edges_mm=dict(left=round(bb.xmin - fx[0], 1), front=round(bb.ymin - fy[0], 1)),
        overlap_with_cabinet_mm3=round(sum(s.intersect(cab).Volume() for s in mine.values()), 2),
        gap_to_closed_lid_mm=round(min(s.distance(h) for s in mine.values() for h in hood), 1),
        gaps_to_top_unit_mm=gaps,
        bezel_same_as_door=dict(volume_cm3=[round(a.Volume() / 1000, 3), round(b.Volume() / 1000, 3)],
                                bbox_mm=[[round(v, 2) for v in (x.BoundingBox().xlen, x.BoundingBox().ylen,
                                                                x.BoundingBox().zlen)] for x in (a, b)],
                                difference_mm3=round(a.cut(b).Volume() + b.cut(a).Volume(), 3),
                                vertex_max_diff_mm=_vertex_diff(a, b)),
    )


if __name__ == "__main__":
    UNITS = tuple(sys.argv[1:]) or ("front", "door", "top")      # which units' files to write; parts.json covers all
    P = all_pieces()
    info = export(P, UNITS)
    info["top_geometry"] = {k: (np.round(v, 1).tolist() if isinstance(v, np.ndarray) else round(v, 2))
                            for k, v in top_geometry().items()}
    info["measurements"] = {k: dict(value=v[0], source=v[1]) for k, v in MEAS.items()}
    info["checks"] = clearances(P)
    info["checks"]["front_tilt_sweep"] = tilt_sweep()
    info["checks"]["lid_swing_top_unit"] = lid_swing(P)
    info["checks"]["top_screen"] = top_screen_checks(P)
    info["checks"]["top_screen_cooling"] = t5_cooling(P)
    import cable
    info["top_screen"] = dict(stability=t5_stability(P), cable=cable.summary(),
                              pi_in_box={k: (np.round(np.asarray(v), 1).tolist()) for k, v in t5_layout().items()})
    info["front_tilt"] = dict(range_deg=list(F2_TILT_RANGE), drawn_at_deg=F2_TILT, pivot_z=F2_PIV_Z,
                              hq_board_z=F2_BOARD_Z, hq_x=F2_HQ_X,
                              wide_x=F2_W_X, wide_lens_z=F2_W_LENS)
    (OUT / "parts.json").write_text(json.dumps(info, indent=1) + "\n")
    for p in info["parts"]:
        print(f"{p['name']:22s} {p['bbox_mm']} {p['volume_cm3']:6.1f} cm3 valid={p['valid']}")
    for f in info["print_files"]:
        print(f)
    print("overlaps:", info["checks"]["overlaps"])
    for a, v in info["checks"]["front_tilt_sweep"].items():
        print("tilt", a, v)
    print("by design:", info["checks"]["by_design"])
    print("lid swing:", info["checks"]["lid_swing_top_unit"])
    print("top screen:", json.dumps(info["checks"]["top_screen"], indent=1))
    print("stability:", json.dumps(info["top_screen"]["stability"], indent=1))
    print("cooling:", json.dumps(info["checks"]["top_screen_cooling"], indent=1))
    print("cable:", {k: v for k, v in info["top_screen"]["cable"].items() if k != "route"})
    print({k: info["top_geometry"][k] for k in ("lens", "reach", "knee_bend", "below_level", "off_normal",
                                                 "melt_dist")})
