#!/usr/bin/env python3
"""Decision 4 (Sterling, Dec 31, PR 294): the slow-release knob that holds each half of the beam tube (MK-10a) on, and
the key slide that carries the half's interlock key. The parts, their STEPs and their checks in FT-1's model.

    /tmp/venv/bin/python -P knob.py          # STEPs in step/, checks.json; about 3 minutes (the model is cached)

Needs what ../mk-10c/asm_check.py needs (CadQuery, trimesh, python-fcl). The machine's model, the Wiegmann box and the
two halves come from asm_check.scene(); nothing here edits them.

How it works, per half (the -x set is the mirror image of the +x set):
- MK-10e, the bracket, is screwed to the half's outside with two M4 button heads into two blind tapped holes in
  MK-10a. It carries the knob and the slide, and comes off with the half.
- MK-10k, the knob, is a stock 10-32 x 2 in. knurled-head thumb screw (McMaster 91746A380) with a Ø3.2 undercut turned
  in it. It hangs in the bracket's collar and screws 16 mm (20 turns) into a stock steel coupling nut (90264A430) held
  in MK-10h, the nut block, which is screwed to the lid. A Ø2.5 x 6 spring pin in the collar keeps it captive.
- MK-10f, the key slide, is a piece of 2-1/2 x 2-1/2 x 1/4 in. 6061 angle. Its upright carries the half's D4DS-K1 key;
  its top leg rides on the bracket's rail between two shoulder screws, and in its closed place lies 0.5 mm over the
  knob's head. It must be pulled out 18 mm (the key then out of the switch) before the knob can turn more than 1.45
  turns, and it can only go back in once the knob is screwed fully home.
- MK-10g, the switch fin: a 1/2 x 1-1/4 in. 6061 bar screwed to the lid, with both D4NS-4CF switches back to back on it
  where MK-10c's README proposed them (behind the tube, the key slots facing +-x).

World frame as asm_check's: x to the right, y to the back, z up; the tube's axis at (0, -10).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SHOP = HERE.parent
sys.path.insert(0, str(SHOP / "mk-10c"))
sys.dont_write_bytecode = True

import asm_check as A  # noqa: E402  (puts box-feet, cad and laser-optics on the path)
import cadquery as cq  # noqa: E402
import fcl  # noqa: E402
import lo_parts as LO  # noqa: E402
import mk10c as C10  # noqa: E402

V = cq.Vector
IN = 25.4
STEP_DIR = HERE / "step"

# ---------------------------------------------------------------------------------------------------------------
# The stock parts. McMaster-Carr's category tables, read 2027-01-01 07:05 to 07:12 UTC through the lab's browser rig
# (McMaster's product pages now want a login, so the tables are the read; prices are each unless a pack is given).
# ---------------------------------------------------------------------------------------------------------------
STOCK = [
    dict(id="KNOB", pn="91746A380", what="18-8 stainless knurled-head thumb screw, 10-32 x 2 in., head 5/8 in. dia. x "
         "3/16 in., thread 1-15/16 in. (partially threaded)", qty=2, each=11.61, pack=1,
         url="https://www.mcmaster.com/products/knurled-head-thumb-screws/stainless-steel-knurled-head-thumb-screws~~/"
             "thread-size~10-32/"),
    dict(id="NUT", pn="90264A430", what="zinc-plated steel coupling nut, 10-32, 3/4 in. long, 5/16 in. hex", qty=2,
         each=0.58, pack=1, url="https://www.mcmaster.com/products/coupling-nuts/thread-size~10-32/coupling-nuts-3~/"),
    dict(id="SHOULDER", pn="90265A210", what="18-8 stainless hex-drive shoulder screw, 6 mm shoulder x 7 mm, M4 x 0.7 "
         "thread, head 10 x 4.5", qty=4, each=13.24, pack=1,
         url="https://www.mcmaster.com/products/shoulder-screws/system-of-measurement~metric/shoulder-diameter~6-mm/"
             "stainless-steel-hex-drive-shoulder-screws~~/"),
    dict(id="PIN", pn="97161A115", what="spring steel slotted spring pin, 2.5 mm x 6 mm (ISO 13337), pack of 100",
         qty=2, each=None, pack=100, pack_price=15.66, url="https://www.mcmaster.com/products/spring-pins/diameter~2-5-mm/"),
    dict(id="SHCS-M4x35", pn="91292A131", what="18-8 socket head screw, M4 x 35 (switches to the fin), pack of 50",
         qty=8, each=None, pack=50, pack_price=10.66,
         url="https://www.mcmaster.com/products/socket-head-screws/thread-size~m4-1/stainless-steel-socket-head-screws~~/"),
    dict(id="SHCS-M4x10", pn="91292A116", what="18-8 socket head screw, M4 x 10 (up through the lid into the fin and "
         "the nut blocks), pack of 100", qty=6, each=None, pack=100, pack_price=10.34,
         url="https://www.mcmaster.com/products/socket-head-screws/thread-size~m4-1/stainless-steel-socket-head-screws~~/"),
    dict(id="SHCS-M4x8", pn="91292A108", what="18-8 socket head screw, M4 x 8 (each K1 key to its slide), pack of 100",
         qty=4, each=None, pack=100, pack_price=9.69,
         url="https://www.mcmaster.com/products/socket-head-screws/thread-size~m4-1/stainless-steel-socket-head-screws~~/"),
    dict(id="BHCS-M4x16", pn="(not read)", what="18-8 button head screw, M4 x 16 (each bracket to its half)", qty=4,
         each=None, pack=None, url=""),
]

# ---------------------------------------------------------------------------------------------------------------
# The numbers
# ---------------------------------------------------------------------------------------------------------------
TX, TY, R_TUBE = 0.0, -10.0, 50.8              # MK-10a as bought (L043, 4 in. x 0.250)
T0 = 178.374                                   # the tube's foot (asm_check scene t0): MK-10a's z = 0
LID_TOP = 164.874                              # the Wiegmann lid's top over the window (scene lid_top)
LASER_STOP_S = 0.515                           # the laser's stopping time, the LSO sheet (206 J at 400 W)

# The switch, Omron D4NS-4CF (the list's S5-SHELL-SW: 2NC/1NO slow-action, M20 entry; its body is the D4NS-2CF's in
# MK-10c's model, only the conduit thread differs), and its key, D4DS-K1 (Omron's D4NS datasheet, the copy at
# https://www.farnell.com/datasheets/35392.pdf, pp. 4-7: key models' travel and the K1's drawing)
FIN_T = 0.5 * IN                               # MK-10g, 1/2 x 1-1/4 in. bar: the switches' back faces at x = +-6.35
FIN_H = 1.25 * IN
SW_LIFT = 0.5                                  # the switch's side 0.5 over the lid (asm_check)
Y_HEAD = 56.0                                  # the heads' ends, 2.5 behind the window flange's back edge (asm_check)
SW_W, SW_HD = 31.0, 30.6                       # the switch lying on its side: 31 tall (its width), the head 30.6 deep
K_IF = (44.0, 46.5)                            # K1 fully in: its insertion face this far from the switch's back face
K_PT = (3.0, 9.0)                              # pretravel 6 +- 3: the NC contacts open this far out
K_DOT = 10.0                                   # direct opening travel, min: positively open this far out
K_BLADE_L, K_BLADE_W, K_T = 28.0, 13.0, 2.0    # the K1: blade 28 long x 13 wide, 2 thick
K_BASE = (17.5, 30.0)                          # its base: 17.5 along the blade x 30 across
K_HOLE_IN, K_HOLE_PITCH, K_HOLE_D = 4.3, 15.0, 4.3   # its two mounting slots: 4.3 in from the base's back edge
ZK = LID_TOP + SW_LIFT + SW_W / 2              # the key slots' height (180.874)
KY = Y_HEAD + 4.4                              # the key's mid-plane (60.4): the slot 4.4 from the head's end
X_IF = FIN_T / 2 + sum(K_IF) / 2               # 51.6: K1's insertion face, the middle of Omron's band

# The knob (MK-10k) and its nut
KNOB_D, PITCH = 0.190 * IN, IN / 32.0          # 10-32: major 4.826, pitch 0.794
KNOB_L, HEAD_D, HEAD_H = 2.0 * IN, 0.625 * IN, 0.1875 * IN
ENGAGE = 16.0                                  # thread in the nut: 20.2 turns
THREAD_KEEP = 18.0                             # the stock thread left at the tip
UNDERCUT_D = 3.2                               # turned: under the thread's root (3.85), over the pin's reach (1.9)
UC = (18.0, 44.5)                              # the undercut, from the tip (30 deg chamfers 0.6 long at each end)
NUT_L, NUT_AF = 0.75 * IN, 0.3125 * IN
NB = dict(x=52.0, y=82.0, w=1.0 * IN, lip=2.0, float=1.0)   # MK-10h: 1 in. square bar, its axis at (52, 82)
NB_H = NUT_L + NB["float"] + NB["lip"]         # 22.05: the nut in a pocket from below, under a 2 mm lip
NB_SLOT = (NUT_AF + 0.11, 10.5, 3.2)           # the pocket: 8.05 across the nut's flats x 10.5, R3.2 corners (1/4 in.
#                                                end mill); the nut's corners clear them by 0.05
NB_TOP = LID_TOP + NB_H                        # 186.924
Z_TIP = NB_TOP - NB["lip"] - ENGAGE            # the knob's tip, screwed home (168.924)
Z_CT = Z_TIP + KNOB_L                          # the collar's top: the head's seat (219.724)
HEAD_TOP = Z_CT + HEAD_H                       # 224.486
RISE_NEED = NB_TOP + 0.5 - Z_TIP               # lift the knob this far and its tip clears the nut block: 18.5

# The bracket (MK-10e)
TH_C = 60.0                                    # its pad on the half at 60 deg from +x toward +y (+x set)
PAD_R, PAD_V, PAD_U = 50.9, 12.0, 64.6         # the seat R50.9 on the tube's R50.8; +-12 wide; the back face at 64.6:
#                                                an M4 x 16 reaches 2.3 into MK-10a's wall, short of its 2.5 of full thread
Z_PB = T0 + 20.0                               # the bracket's underside: 198.374 (2.0 over the switches' tops)
Z_PT = Z_PB + 10.0                             # the plate's top (208.374)
HOLE_Z = {"+x": (35.0, 55.0), "-x": (35.0, 51.0)}   # MK-10a's holes, from its foot: 20 apart on +x, 16 on -x
PAD_TOP = {"+x": T0 + 63.0, "-x": T0 + 59.0}   # 8 over the top hole: 43 and 39 tall
PIN_D, PIN_L = 2.5, 6.0
PIN_OFF = UNDERCUT_D / 2 + 0.3 + PIN_D / 2     # 3.15: 0.3 off the undercut, 0.51 over the thread's crest
PIN_TOP = 212.5                                # its blind hole from below ends here; the pin pressed to the end
PIN_BOT = PIN_TOP - PIN_L                      # 206.5: the thread's top stops here
BORE_D, COLLAR_D = 5.0, 16.0
CORNER_R = 6.5                                 # the plate level's inside corners (a 1/2 in. end mill leaves R6.35)
SLAB_CORNERS = ((38.5, 42.372), (38.5, 74.0), (73.0, 90.0))   # +x set, world x, y: the pad's back face / the neck,
#                                                the neck / the plate, the plate / the rail's foot
RAIL = dict(x0=73.0, x1=104.0, y0=96.0, y1=116.0)
SCREWS_X, SLOT_Y = (78.5, 98.5), 106.0         # the shoulder screws on the rail; the slide's slot over them

# The key slide (MK-10f), 2-1/2 x 2-1/2 x 1/4 in. 6061 angle
ANG, ANG_T, ANG_R = 2.5 * IN, 0.25 * IN, 0.25 * IN
GAP_HEAD = 0.5                                 # its top leg over the knob's head
Z_ST = HEAD_TOP + GAP_HEAD + ANG_T             # the slide's top (231.336)
PLAY = 7.0 - ANG_T                             # 0.65: the shoulder (7) less the leg (6.35)
SL_X0, SL_L, TRAVEL = 40.0, 67.0, 30.0         # closed: x 40 to 107; it pulls out 30
SLOT_W = 6.1
K_HOLES_X = (X_IF + K_BASE[0] - K_HOLE_IN - SL_X0, SL_L - (X_IF + K_BASE[0] - K_HOLE_IN - SL_X0))   # 24.8, 42.2

# Finger and hand
TURN_RATES = (3.0, 5.0, 10.0)                  # rev/s: wrist limit, the design's fast person, a finger spin past any
#   measured wrist speed (Marras & Schoenmarklin 1993: peak pronation/supination 2,200 deg/s mean)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, p, d, h):
    return cq.Solid.makeCylinder(r, h, V(*p), V(*d))


def blind(x, y, z_face, sense, depth, d=3.3):
    """a blind tap-drill hole along z from the face at z_face into the part (sense +1: up, -1: down), `depth` of full
    diameter and the drill's 118 deg point (the thread itself isn't modeled)"""
    pt = (d / 2) / math.tan(math.radians(59.0))
    z0 = z_face - sense * 1.0
    h = cyl(d / 2, (x, y, z0), (0, 0, sense), depth + 1.0)
    return h.fuse(cq.Solid.makeCone(d / 2, 0.0, pt, V(x, y, z_face + sense * depth), V(0, 0, sense)))


def mir(s, side):
    return s if side > 0 else s.mirror("YZ")


# ---------------------------------------------------------------------------------------------------------------
# The parts, in the world frame (+x set; mir() for -x)
# ---------------------------------------------------------------------------------------------------------------
def switch(side):
    sw = LO.d4ns_2cf()
    sw = sw.rotate(V(0, 0, 0), V(0, 0, 1), -90).rotate(V(0, 0, 0), V(1, 0, 0), 90)
    if side < 0:
        sw = sw.mirror("YZ")
    bb = sw.BoundingBox()
    t = ((FIN_T / 2 - bb.xmin) if side > 0 else (-FIN_T / 2 - bb.xmax), Y_HEAD - bb.ymin, LID_TOP + SW_LIFT - bb.zmin)
    return sw.translate(V(*t))


def key(side, out=0.0):
    x = X_IF + out
    k = box(x, x + K_BASE[0], KY - K_T / 2, KY + K_T / 2, ZK - K_BASE[1] / 2, ZK + K_BASE[1] / 2).fuse(
        box(x - K_BLADE_L, x, KY - K_T / 2, KY + K_T / 2, ZK - K_BLADE_W / 2, ZK + K_BLADE_W / 2))
    for dz in (-K_HOLE_PITCH / 2, K_HOLE_PITCH / 2):
        k = k.cut(cyl(K_HOLE_D / 2, (x + K_BASE[0] - K_HOLE_IN, KY - 2, ZK + dz), (0, 1, 0), 4))
    return mir(k.clean(), side)


def slide_local():
    """MK-10f in its own frame: x 0 at the end, y 0 on the upright's outer face, z 0 on the top leg's top"""
    s = box(0, SL_L, 0, ANG_T, -ANG, 0).fuse(box(0, SL_L, 0, ANG, -ANG_T, 0))
    fil = box(0, SL_L, ANG_T, ANG_T + ANG_R, -ANG_T - ANG_R, -ANG_T).cut(
        cyl(ANG_R, (0, ANG_T + ANG_R, -ANG_T - ANG_R), (1, 0, 0), SL_L))
    s = s.fuse(fil)
    ys = SLOT_Y - (KY + K_T / 2)
    xa = SCREWS_X[0] - SLOT_W / 2 - TRAVEL - SL_X0
    xb = SCREWS_X[1] + SLOT_W / 2 - SL_X0
    slot = box(xa + SLOT_W / 2, xb - SLOT_W / 2, ys - SLOT_W / 2, ys + SLOT_W / 2, -ANG_T - 1, 1).fuse(
        cyl(SLOT_W / 2, (xa + SLOT_W / 2, ys, -ANG_T - 1), (0, 0, 1), ANG_T + 2)).fuse(
        cyl(SLOT_W / 2, (xb - SLOT_W / 2, ys, -ANG_T - 1), (0, 0, 1), ANG_T + 2))
    s = s.cut(slot)
    for x in K_HOLES_X:                                   # M4 tapped through the upright (tap drill 3.3 modeled)
        for dz in (-K_HOLE_PITCH / 2, K_HOLE_PITCH / 2):
            s = s.cut(cyl(1.65, (x, -1, ZK + dz - Z_ST), (0, 1, 0), ANG_T + 2))
    return s.clean()


def slide(side, out=0.0):
    return mir(slide_local().translate(V(SL_X0 + out, KY + K_T / 2, Z_ST)), side)


def bracket(side):
    lab = "+x" if side > 0 else "-x"
    c, s = math.cos(math.radians(TH_C)), math.sin(math.radians(TH_C))
    def pad(z0, z1):
        return box(40.0, PAD_U, -PAD_V, PAD_V, z0, z1).rotate(V(0, 0, 0), V(0, 0, 1), TH_C).translate(V(TX, TY, 0))
    seat = cyl(PAD_R, (TX, TY, Z_PB - 1), (0, 0, 1), 60)
    # the plate level (10 thick): the pad's foot, the neck and the plate; its three inside corners rounded R6.5 for
    # the 1/2 in. end mill that cuts them (MK-10e's drawing: inside corners R6.5)
    slab = pad(Z_PB, Z_PT).fuse(box(14.0, 38.5, 35.0, 75.0, Z_PB, Z_PT)).fuse(
        box(14.0, RAIL["x1"], 74.0, 90.0, Z_PB, Z_PT)).fuse(box(RAIL["x0"], RAIL["x1"], 89.0, RAIL["y1"], Z_PB, Z_PT))
    slab = slab.cut(seat).clean()
    corners = [(x, y) for x, y in SLAB_CORNERS]
    edges = [e for e in slab.Edges() if e.geomType() == "LINE" and abs(e.startPoint().z - e.endPoint().z) > 5.0
             and any(math.hypot(e.startPoint().x - x, e.startPoint().y - y) < 0.05 for x, y in corners)]
    assert len(edges) == len(corners), "slab corners: found %d edges" % len(edges)
    slab = slab.fillet(CORNER_R, edges)
    collar = cyl(COLLAR_D / 2, (NB["x"], NB["y"], Z_PT - 0.5), (0, 0, 1), Z_CT - Z_PT + 0.5)
    rail = box(RAIL["x0"], RAIL["x1"], RAIL["y0"], RAIL["y1"], Z_PT - 0.5, Z_ST - ANG_T)
    b = slab.fuse(pad(Z_PT - 0.5, PAD_TOP[lab]).cut(seat)).fuse(collar).fuse(rail)
    b = b.cut(cyl(BORE_D / 2, (NB["x"], NB["y"], Z_PB - 1), (0, 0, 1), Z_CT - Z_PB + 2))
    b = b.cut(cyl(PIN_D / 2, (NB["x"] + PIN_OFF, NB["y"], Z_PB - 1), (0, 0, 1), PIN_TOP - Z_PB + 1))
    for x in SCREWS_X:                                    # M4 tapped, 12 deep (tap drill modeled)
        b = b.cut(blind(x, SLOT_Y, Z_ST - ANG_T, -1, 14.0))          # M4 x 12 of thread: tap drill 3.3 x 14
    for zp in HOLE_Z[lab]:                                # Ø4.2 close fit for the M4 button heads, along the pad's axis
        p = (TX + 40.0 * c, TY + 40.0 * s, T0 + zp)
        b = b.cut(cyl(2.1, p, (c, s, 0), 30.0))
    return mir(b.clean(), side)


def knob_local(raise_=0.0):
    """MK-10k as a solid of revolution about z; z 0 at the tip (the thread modeled at its major diameter)"""
    r_t, r_u, ch = KNOB_D / 2, UNDERCUT_D / 2, 0.6
    pts = [(0, 0), (r_t - 0.4, 0), (r_t, 0.4), (r_t, UC[0]), (r_u, UC[0] + ch), (r_u, UC[1] - ch), (r_t, UC[1]),
           (r_t, KNOB_L), (HEAD_D / 2, KNOB_L), (HEAD_D / 2, KNOB_L + HEAD_H - 0.5), (HEAD_D / 2 - 0.5, KNOB_L + HEAD_H),
           (0, KNOB_L + HEAD_H)]
    w = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return w.val().translate(V(0, 0, raise_))


def knob(side, raise_=0.0):
    return mir(knob_local(raise_).translate(V(NB["x"], NB["y"], Z_TIP)), side)


def nut_block(side):
    x, y, h = NB["x"], NB["y"], NB["w"] / 2
    b = box(x - h, x + h, y - h, y + h, LID_TOP, NB_TOP)
    sw, sl, r = NB_SLOT
    pocket = cq.Workplane("XY").workplane(offset=LID_TOP - 1).center(x, y).rect(sw, sl).extrude(
        NUT_L + NB["float"] + 1).edges("|Z").fillet(r).val()
    b = b.cut(pocket)
    b = b.cut(cyl(BORE_D / 2, (x, y, LID_TOP), (0, 0, 1), NB_H + 1))
    b = b.cut(cq.Solid.makeCone(BORE_D / 2, BORE_D / 2 + 0.51, 0.51, V(x, y, NB_TOP - 0.5), V(0, 0, 1)))   # 0.5 x 45
    for dx, dy in ((8.5, 8.5), (-8.5, -8.5)):
        b = b.cut(blind(x + dx, y + dy, LID_TOP, 1, 12.0))           # M4 x 10 of thread: tap drill 3.3 x 12
    return mir(b.clean(), side)


def coupling_nut(side):
    x, y = NB["x"], NB["y"]
    hx = cq.Workplane("XY").workplane(offset=NB_TOP - NB["lip"] - NUT_L).center(x, y).polygon(
        6, NUT_AF / math.cos(math.radians(30))).extrude(NUT_L).val()
    return mir(hx.cut(cyl(2.0, (x, y, NB_TOP - NB["lip"] - NUT_L - 1), (0, 0, 1), NUT_L + 2)), side)


def fin():
    f = box(-FIN_T / 2, FIN_T / 2, Y_HEAD, Y_HEAD + 96.0, LID_TOP, LID_TOP + FIN_H)
    for y, dz in ((Y_HEAD + 41.0, 10.5), (Y_HEAD + 88.0, 11.0)):     # the D4NS's slots (41 from the head's end) and
        for sz in (-1, 1):                                           # holes 47 below: M4 tapped through
            f = f.cut(cyl(1.65, (-FIN_T, y, ZK + sz * dz), (1, 0, 0), 2 * FIN_T))
    for y in (Y_HEAD + 14.0, Y_HEAD + 66.0):                         # M4 tapped from below, 10 deep (the lid's screws)
        f = f.cut(blind(0, y, LID_TOP, 1, 12.0))                    # M4 x 10 of thread: tap drill 3.3 x 12
    return f.clean()


def shoulder_screws(side):
    out = None
    for x in SCREWS_X:
        z0 = Z_ST - ANG_T
        s = cyl(3.0, (x, SLOT_Y, z0), (0, 0, 1), 7.0).fuse(cyl(5.0, (x, SLOT_Y, z0 + 7.0), (0, 0, 1), 4.5)).fuse(
            cyl(1.9, (x, SLOT_Y, z0 - 10.0), (0, 0, 1), 10.0))
        out = s if out is None else out.fuse(s)
    return mir(out, side)


def spring_pin(side):
    return mir(cyl(PIN_D / 2 - 0.02, (NB["x"] + PIN_OFF, NB["y"], PIN_BOT), (0, 0, 1), PIN_L), side)


def assembly(side, slide_out=0.0, knob_raise=0.0):
    """-> {name: solid}: what rides with the half, what rides with the slide, what is on the lid"""
    lab = "+x" if side > 0 else "-x"
    return {
        "half": {"MK-10e bracket %s" % lab: bracket(side), "MK-10k knob %s" % lab: knob(side, knob_raise),
                 "spring pin %s" % lab: spring_pin(side), "shoulder screws %s" % lab: shoulder_screws(side)},
        "slide": {"MK-10f key slide %s" % lab: slide(side, slide_out), "D4DS-K1 key %s" % lab: key(side, slide_out)},
        "lid": {"D4NS-4CF %s" % lab: switch(side), "MK-10h nut block %s" % lab: nut_block(side),
                "coupling nut %s" % lab: coupling_nut(side)},
    }


# ---------------------------------------------------------------------------------------------------------------
# The checks
# ---------------------------------------------------------------------------------------------------------------
def meshes(d, tol=0.1):
    return {k: A.mesh_of(s, tol=tol) for k, s in d.items()}


def gap(m1, m2):
    d, _ = A.dist(A.bvh(m1), A.bvh(m2))
    return float(d)


def hits(m, st):
    return [k for k, f in st.items() if fcl.collide(A.bvh(m), f, fcl.CollisionRequest(), fcl.CollisionResult())]


def timing():
    turns_total = ENGAGE / PITCH
    gate_turns = (GAP_HEAD + PLAY) / PITCH
    last = 1.0                                     # the last thread: not counted (it might cam out under a pull)
    turns = turns_total - gate_turns - last
    rows = []
    for r in TURN_RATES:
        t = turns / r
        rows.append(dict(rev_per_s=r, seconds=round(t, 2), x_the_515_ms_stop=round(t / LASER_STOP_S, 1),
                         x_a_stop_twice_as_slow=round(t / (2 * LASER_STOP_S), 1)))
    r_flat = HEAD_D / 2 - 0.6                      # the head's flat top (its edge rounded about 0.5 to 0.6)
    t_gate = NB["x"] + r_flat - 1.0 - SL_X0        # the slide's top leg still over >= 1 mm of the head's flat top
    t_clear = NB["x"] + HEAD_D / 2 + 0.5 - SL_X0
    blade_in = (X_IF - (FIN_T / 2 + SW_HD))        # the blade's depth in the head with the key fully in: 14.65 nominal
    return dict(
        thread="10-32 (0.794 mm a turn), %.0f mm in the nut" % ENGAGE, turns_in_the_nut=round(turns_total, 1),
        turns_the_gate_allows_before_the_slide_is_out=round(gate_turns, 2),
        turn_not_counted_the_last_thread=last, turns_counted=round(turns, 1),
        slide_travel_mm=dict(nc_contacts_open=list(K_PT), positively_open=K_DOT,
                             blade_fully_out=round(blade_in + (K_IF[1] - sum(K_IF) / 2), 2),
                             knob_still_blocked_up_to=round(t_gate, 1), knob_head_fully_clear=round(t_clear, 1),
                             full_travel=TRAVEL),
        at_rates=rows,
        rate_that_would_use_up_the_515_ms=round(turns / LASER_STOP_S, 1),
        not_counted="pulling the slide the last 9 to 18 mm, lifting the knob 18.5 mm, sliding the half 5.6 mm before "
                    "a seam opens past its strip; each only adds to the time",
        sources=dict(turning="Marras, W. S. & Schoenmarklin, R. W. (1993), Dynamic capabilities of the wrist joint in "
                             "industrial workers, Int. J. Industrial Ergonomics 11(3), 207-224, "
                             "https://stacks.cdc.gov/view/cdc/204524: peak pronation/supination velocity 2,200 deg/s "
                             "(mean). A turn of a knob needs at least two grips (the forearm turns 180 deg at most), "
                             "so even at that peak a wrist gives about 3 rev/s; 5 rev/s is the design's fast person "
                             "(a finger spin), 10 rev/s a check past it.",
                     switch="Omron D4NS datasheet (https://www.farnell.com/datasheets/35392.pdf): key models, "
                            "pretravel 6 +- 3 mm, direct opening travel 10 mm min, D4DS-K1 inserted 44 to 46.5 from "
                            "the back face",
                     rule="ISO 14119 (interlocking devices associated with guards): an interlock without guard locking "
                          "is acceptable where the time to reach the hazard exceeds the machine's overall stopping "
                          "time; ISO 13855 sets the approach speeds"))


def thread_strength():
    """the knob's 16 mm of 10-32 in the steel nut, new and with the threads 3/4 worn, against a hand's pull"""
    d = KNOB_D
    a_new = math.pi * d * ENGAGE * 0.75 * 0.5      # the nut's thread sheared at the screw's major dia., 0.75 engagement
    tau = 0.6 * 400.0                              # MPa, low-carbon steel nut (UTS about 400)
    f_new = a_new * tau / 1000.0
    a_uc = math.pi * UNDERCUT_D ** 2 / 4
    return dict(strip_kN_new=round(f_new, 1), strip_kN_three_quarters_worn=round(f_new / 4, 1),
                undercut_breaks_kN=round(a_uc * 550.0 / 1000.0, 1), hand_pull_on_a_16_mm_knob_N=200,
                note="the half can't rise (the collar is 1.0 mm over its top end), so pulling the half puts no load "
                     "along the knob; only a pull on the knob's head does, and it can't exceed a hand's grip on a "
                     "5/8 in. knurl")


def run():
    t = time.time()
    sc = A.scene()
    assert abs(sc["lid_top"] - LID_TOP) < 0.01 and abs(sc["t0"] - T0) < 0.01, (sc["lid_top"], sc["t0"])
    res = dict(made_by="shop/mk-10e/knob.py", date=time.strftime("%Y-%m-%d"), timing=timing(),
               thread=thread_strength())
    print("scene %.0f s" % (time.time() - t), flush=True)
    base = {k: p["mesh"] for k, p in sc["parts"].items() if p["kind"] in ("fixed", "lens", "door", "wlid", "wbox")}
    fin_m = A.mesh_of(fin(), tol=0.1)
    closed = {s: assembly(s) for s in (1, -1)}
    M = {s: {g: meshes(d) for g, d in closed[s].items()} for s in (1, -1)}
    lid_all = {"MK-10g switch fin": fin_m}
    for s in (1, -1):
        lid_all.update(M[s]["lid"])
    # 1. assembled: every new part against the machine's parts and the halves
    stat = {}
    bstat = {k: A.bvh(m) for k, m in base.items()}
    for s in (1, -1):
        lab = "+x" if s > 0 else "-x"
        for g in ("half", "slide"):
            for k, m in M[s][g].items():
                near = sorted(((gap(m, mm), kk) for kk, mm in base.items()), key=lambda r: r[0])[:2]
                stat[k] = dict(meets=hits(m, bstat), nearest=[(round(d, 1), kk) for d, kk in near])
        for k, m in M[s]["lid"].items():
            stat[k] = dict(meets=hits(m, bstat), nearest=[(round(d, 1), kk) for d, kk in sorted(
                ((gap(m, mm), kk) for kk, mm in base.items()), key=lambda r: r[0])[:2]])
        h = sc["halves"][lab]
        stat["MK-10e bracket %s to its half" % lab] = round(gap(M[s]["half"]["MK-10e bracket %s" % lab], h), 2)
        stat["MK-10f slide %s to the switch" % lab] = round(gap(M[s]["slide"]["MK-10f key slide %s" % lab],
                                                               M[s]["lid"]["D4NS-4CF %s" % lab]), 2)
        stat["MK-10f slide %s to the nut block" % lab] = round(gap(M[s]["slide"]["MK-10f key slide %s" % lab],
                                                                  M[s]["lid"]["MK-10h nut block %s" % lab]), 2)
        stat["MK-10e bracket %s to the switch" % lab] = round(gap(M[s]["half"]["MK-10e bracket %s" % lab],
                                                                 M[s]["lid"]["D4NS-4CF %s" % lab]), 2)
        stat["MK-10e bracket %s to the nut block" % lab] = round(gap(M[s]["half"]["MK-10e bracket %s" % lab],
                                                                    M[s]["lid"]["MK-10h nut block %s" % lab]), 2)
        stat["MK-10e bracket %s to the slide" % lab] = round(gap(M[s]["half"]["MK-10e bracket %s" % lab],
                                                                M[s]["slide"]["MK-10f key slide %s" % lab]), 2)
        stat["MK-10f slide %s over the knob's head" % lab] = round(gap(M[s]["slide"]["MK-10f key slide %s" % lab],
                                                                      M[s]["half"]["MK-10k knob %s" % lab]), 2)
        stat["D4NS-4CF %s to the fin" % lab] = round(gap(M[s]["lid"]["D4NS-4CF %s" % lab], fin_m), 2)
    stat["MK-10g switch fin"] = dict(meets=hits(fin_m, bstat))
    res["assembled"] = stat
    print("assembled", json.dumps(stat)[:1500], flush=True)
    # 2. each half with its set slides off (slide out, knob lifted), the other half and its set in place
    so = {}
    for s in (1, -1):
        lab = "+x" if s > 0 else "-x"
        o = -s
        olab = "+x" if o > 0 else "-x"
        mov = [sc["halves"][lab]] + list(meshes(assembly(s, TRAVEL, RISE_NEED + 1.0)["half"]).values()) + \
            list(meshes(assembly(s, TRAVEL, RISE_NEED + 1.0)["slide"]).values())
        fix = dict(base)
        fix.update(lid_all)
        fix["the other half"] = sc["halves"][olab]
        fix.update({k + " (in place)": m for k, m in M[o]["half"].items()})
        fix.update({k + " (in place)": m for k, m in M[o]["slide"].items()})
        fo = {k: A.bvh(m) for k, m in fix.items() if not k.startswith("Surface thermocouples")}
        first = None
        for d in np.arange(1.0, 70.0 + 1e-9, 1.0):
            hit = []
            for m in mov:
                hit += hits(A.moved(m, t=np.array([s * d, 0, 0.25])), fo)
            if hit:
                first = dict(at_mm=float(d), parts=sorted(set(hit))[:4])
                break
        so[lab] = dict(first_contact=first, free_mm=(first["at_mm"] - 1.0) if first else 70.0,
                       needed_to_clear_spigots_mm=47.4)
        print("slide-off", lab, json.dumps(so[lab]), flush=True)
    res["slide_off"] = so
    # 3. the lid's swing with the fin, both switches, the nut blocks and nuts on it (the halves and their sets off)
    for k, m in lid_all.items():
        sc["parts"][k] = dict(mesh=m, pid="S5", kind="door")
    res["lid"] = A.lid_swing(sc, True)
    for k in lid_all:
        sc["parts"].pop(k)
    print("lid", json.dumps(res["lid"]), flush=True)
    # 4. fingers: Ø16 fingers coming down beside the knob's head (slide out), and a thumb behind the slide's end (in)
    acc = {}
    for s in (1, -1):
        lab = "+x" if s > 0 else "-x"
        op = assembly(s, TRAVEL, 0.0)
        others = dict(base)
        others.update(lid_all)
        others.update({k: m for k, m in meshes(op["slide"]).items()})
        others["MK-10e bracket %s" % lab] = A.mesh_of(op["half"]["MK-10e bracket %s" % lab], tol=0.1)
        others["the %s half" % lab] = sc["halves"][lab]
        fo = {k: A.bvh(m) for k, m in others.items()}
        free = []
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            cx, cy = s * NB["x"] + (HEAD_D / 2 + 8.2) * math.cos(a), NB["y"] + (HEAD_D / 2 + 8.2) * math.sin(a)
            f = A.mesh_of(cyl(8.0, (cx, cy, Z_CT + 1.0), (0, 0, 1), 80.0), tol=0.2)
            h = hits(f, fo)
            free.append(dict(from_deg=ang, clear=not h, meets=h[:2]))
        x_end = s * (SL_X0 + SL_L + 8.2)
        th = A.mesh_of(cyl(8.0, (x_end, KY + K_T / 2 + 30.0, Z_ST - 40.0), (0, 0, 1), 60.0), tol=0.2)
        cl = assembly(s)
        oc = dict(base)
        oc.update(lid_all)
        oc.update(meshes(cl["half"]))
        acc[lab] = dict(head_fingers=free, n_free=sum(r["clear"] for r in free),
                        thumb_behind_the_slide_end=hits(th, {k: A.bvh(m) for k, m in oc.items()}) or "clear")
        print("access", lab, acc[lab]["n_free"], flush=True)
    res["access"] = acc
    # 5. swaps and light
    res["no_swap"] = dict(
        holes_from_the_foot_mm=HOLE_Z, spacing_mm={k: v[1] - v[0] for k, v in HOLE_Z.items()},
        brackets="mirror images, and their two holes 20 apart (+x) and 16 apart (-x): a bracket on the wrong half "
                 "meets only one of the half's holes",
        keys="each key can reach only its own switch: the other switch faces the other way across the 12.7 fin",
        knobs_nuts_slides="the two knobs, nuts, nut blocks and slides are the same parts: swapping them changes nothing")
    drill_pt = (3.3 / 2) / math.tan(math.radians(59.0))
    tip_r = 50.8 - 4.0 - drill_pt
    res["light"] = dict(mk10a_holes="blind: Ø3.3 x 4.0 deep, the point to R%.2f: %.2f of wall left at an 88.9 bore, "
                                    "%.2f at 90.2 (the largest MK-10a's note 1 accepts)"
                        % (tip_r, tip_r - 88.9 / 2, tip_r - 90.2 / 2),
                        screw_reach=dict(into_the_wall_mm=round(50.8 - (PAD_U - (PAD_R - 50.8) - 16.0), 2),
                                         full_thread_mm=2.5, note="M4 x 16 button head through the pad (%.1f thick on "
                                         "its axis), the seat pulled onto the OD" % (PAD_U - 50.9)),
                        nut_pockets="open only downward onto the lid's unbroken top",
                        lid_holes="6 x M4 through the lid, each filled by its screw under its head and bonded seal "
                                  "(no straight line through), as MK-10c's README proposed for the switch plate")
    res["seconds"] = round(time.time() - t)
    (HERE / "checks.json").write_text(json.dumps(res, indent=1) + "\n")
    print("checks.json written, %d s" % res["seconds"])
    return res


# ---------------------------------------------------------------------------------------------------------------
# STEPs: each made part in its own frame, and the two sets in the world frame
# ---------------------------------------------------------------------------------------------------------------
PART_FRAMES = {
    # name: (builder, translation from world to part)
    "MK-10e_plus_x": (lambda: bracket(1), (-TX, -TY, -Z_PB)),
    "MK-10e_minus_x": (lambda: bracket(-1), (-TX, -TY, -Z_PB)),
    "MK-10f": (slide_local, (0, 0, 0)),
    "MK-10g": (fin, (0, -Y_HEAD, -LID_TOP)),
    "MK-10h": (lambda: nut_block(1), (-NB["x"], -NB["y"], -LID_TOP)),
    "MK-10k": (knob_local, (0, 0, 0)),
}


def steps():
    STEP_DIR.mkdir(exist_ok=True)
    out = {}
    for name, (fn, t) in PART_FRAMES.items():
        s = fn().translate(V(*t))
        C10.write_step(s, STEP_DIR / ("%s.step" % name), name)
        bb = s.BoundingBox()
        out[name] = dict(bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                         volume_mm3=round(s.Volume(), 0))
    allp = [fin()]
    for s in (1, -1):
        for g in assembly(s).values():
            allp += list(g.values())
    C10.write_step(cq.Compound.makeCompound(allp), STEP_DIR / "knob_sets_in_FT-1.step", "knob sets in FT-1")
    (STEP_DIR / "parts.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


if __name__ == "__main__":
    print(json.dumps(steps(), indent=1), flush=True)
    if "--no-checks" not in sys.argv:
        run()
