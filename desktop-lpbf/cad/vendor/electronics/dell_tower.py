"""Dell Pro Tower QCT1250 (the OptiPlex Tower 7020's case), drawn from Dell's owner's manual (#363, wave 2).

Source: Dell Pro Tower QCT1250 Owner's Manual,
https://dl.dell.com/content/manual20644456-dell-pro-tower-qct1250-owner-s-manual.pdf?language=en-us
(41,446,076 bytes, sha256 eb84c7394ecc257ea7d27885aabde52311b58c899029161de25e9d3cf3f8542e). Its Table 2 gives the
envelope, 324.30 x 154 x 293 mm. Figures 1, 2 and 4 (front, back, top) embed orthographic renders, 1800 x 1560 px
each (pdfimages -png). The case fills 711 x 1497 px in the front and back views, 4.617 px/mm across and 4.616 up,
and 765 x 1459 px (4.968 px/mm) in the top view, which puts the depth at 293.7 mm.

Dell publishes no dimensioned drawing or CAD for this tower, so every feature's position below was read off those
views (grade C). The renders are orthographic: three spacings set by standards read true within 0.3 %:
  - the four slot covers' vent rows sit 20.287 mm apart (least squares, residuals under 0.07 mm), against the PCIe
    CEM's 20.32 (-0.16 %);
  - the serial knockout's jackscrew holes are 25.02 mm apart, against 24.99 for a DE-9 (+0.12 %);
  - the C14 inlet's line and neutral blades are 14.04 mm apart, against 14.0 in IEC 60320-1 (+0.29 %).
The USB-A openings measure 5.6-6.1 x 12.8-13.4 with their shells' edges, against a 5.12 x 12.5 mouth.
Edges were read from dark-pixel connected components (threshold 70 of 255) and from 2x and 3x gridded crops, to
+-1 px: +-0.25 mm. A blurred edge adds a pixel, so a feature's position is good to +-0.5 mm and an opening's size
to +-0.3 mm. Sizes of the connectors themselves follow their standards (B). Depths are not in any view: the ports'
depths, the bezel's grooves and the grip pocket's depth are estimates (est.), and so are the feet.

fit/dell_views.py renders this model (a cover in every slot, as Dell shows it) at the views' scale and compares:
  - back, the openings (gray < 70): IoU 0.874; 445 of 526 openings matched one-to-one within 3 mm,
    centroids 0.09 mm median, 0.21 p95, 0.91 max; their widths and heights 0.43 p95;
  - front, the I/O inset (gray > 90): IoU 0.931, its four edges 0.0 median; its openings IoU 0.65, 4 matched at
    0.23 mm; the logo's outline within 0.22 (drawn as a block, not letters); the grooves at z 60, 23 of 23 at 0.11 mm
    median (Dell's: first center 5.86, pitch 6.503; here 5.96 and 6.498).

Frame (computing.py's PC frame): standing on its feet at z = 0, the front face at y = 0 facing -y, the rear at
y = D, the left side (seen from the front) at x = 0. Seen from the rear, the image's left is x = W, so a rear
feature's x is W - u, u measured from the image's left edge of the case.
"""
from __future__ import annotations

import cadquery as cq

from .geom import Item, box, comp, cyl, rbox

W, D, H = 154.0, 293.0, 324.3
FEET = 2.0                     # rubber pads under the base (est.: the views show none below the case's edge)
WALL = 0.8                     # sheet-steel covers and rear panel (est.)
BEZEL_T = 14.0                 # the plastic front bezel's depth (est., as before)
FRONT_T = 3.5                  # its front wall, under the 3.0 deep grooves (est.)

# ---------------------------------------------------------------- rear (Figure 2, back view; x = W - u, z up)
REAR_PANEL = (14.5, 144.4, 5.7, 313.8)        # the silver panel inside the covers' dark rims
SLOT_PITCH = 20.32
SLOT_Z0 = 91.04                               # the bottom opening's center (vent rows, residuals <= 0.1 with 20.32)
N_SLOTS = 4                                   # bottom first: the blank, the x16 (the RTC4's), x1, x1 (Dell's labels 4, 3, 2)
CARD_SLOT = 1
COVER_X = (33.5, 138.0)                       # a slot cover's visible face
COVER_HALF = 8.9                              # half its height: chassis bars 2.5 between covers
SEAT_X = (28.6, 140.8)                        # the open slot: the RTC4 bracket's face, x 28.85..140.5
MB_X = 141.0                                  # the system board's face (catalog "mb_x", est. from the case's depth)
CARD_X = MB_X - 3.40 - 4.50                   # the RTC4's lowest edge (its z = 0), 133.10: the CEM puts the fingers'
                                              # tips 3.40 above the system board (Fig. 6-16) and the lowest edge 4.50
                                              # above the tips (Fig. 6-1). The bracket's flange top (CEM: z 100.36)
                                              # is then at x 32.74, against the retention latch (x 27.5-32.4, read off
                                              # the back view +-0.5), and its tongue's tip (z -19.66) at x 152.76,
                                              # 0.44 inside the right wall: both agree with the CEM seat
FLANGE_OUT = 10.57                            # a bracket's flange runs 11.43 out from its plate's inside face, 10.57
                                              # past its outside face, away from the card (PCI Express CEM r2.0,
                                              # Fig. 6-4: the mounting tabs bend toward the card, the flange the other
                                              # way)
SLOT_Y = D - WALL - FLANGE_OUT                # 281.63: the slot covers' and the RTC4 bracket's outside face, set in so
                                              # that the flanges end at the rear panel's inside (est. +-0.8). Dell's
                                              # Figures 34-35 (pp. 59-60) show the card-retention bracket closing over the flanges
                                              # inside the case, the top view (Figure 4) shows nothing behind the back
                                              # face at the slots (only the thumbscrew and the padlock ring), and the
                                              # back view shows a dark gap beside the latch in each slot, x 32.0-33.3
                                              # and 1.5-7.5 above the slot's center, about where the CEM puts the
                                              # flange's V-notch (x 32.74-33.60, 1.71-4.76 above)
CARD_Y = SLOT_Y
RAIL_X = (33.60, 34.40)                       # the rail the flanges rest on, under them, from the slot plane to the
                                              # panel (est.: hidden in every view; 0.8 sheet like the panel)
FLANGE_NOTCH = (28.6, 34.2, 9.0, 12.8)        # x0, x1, and z above the slot's center: the RTC4's flange is 21.59
                                              # wide, 3.17 past its plate toward the next slot up (CEM Fig. 6-4), so
                                              # the next cover is cut there (the real covers' flanges overlap theirs)
VENTS_TOP_BOTTOM = (129.96, 124.54, 119.12, 113.60, 108.08, 102.66, 97.14,     # 7 + 7 on the top and bottom covers
                    70.39, 64.97, 59.45, 53.93, 48.51, 43.09, 37.57)
VENTS_MIDDLE = (127.36, 121.94, 116.53, 111.11, 105.70, 100.28, 68.11, 62.70, 57.28, 51.87, 46.45, 41.04)
VENT = dict(w=4.2, h=4.0, dz=2.73)            # rows at +-2.73 from the cover's center
COVER_PLATE = (74.0, 94.0)                    # the raised plate between the two vent groups (a "+" on top and bottom)
COVER_SLOT = (133.53, 135.26, 6.6)            # a 1.7 x 13.2 slot in the top and bottom covers
LATCH_BAR = (27.5, 32.4, 77.2, 165.5)         # the slot covers' retention latch, beside them
GRILLES = {                                   # name: (x of the first column, z of the first row, pitch x, pitch z, n x, n z, square)
    "exhaust": (18.75, 186.68, 6.197, 6.200, 14, 14, 5.0),       # the system fan's grille, all 196 open
    "slot side": (19.16, 90.41, 5.416, 5.439, 2, 13, 4.0),
    "chassis": (31.90, 21.60, 6.185, 6.181, 7, 8, 4.0),          # beside the supply
}
CHASSIS_SHUT = ((6, 7),)                      # (column, row) of the chassis grille left closed
PSU_FACE = (76.8, 141.0, 8.0, 69.6)
PSU_GRILLE = (81.33, 15.46, 6.189, 6.199, 9, 9, 4.9)
PSU_OPEN = (".####..##", ".####..##", "#########", "########.", "########.", "##.....##", "##.....##",
            ".#.....##", ".#.....##")     # bottom row first, x ascending (as read off the view)
C14 = dict(flange=(90.42, 121.62, 43.86, 68.13), recess=(94.11, 117.93, 47.98, 64.23), chamfer=3.5,
           blades=((99.02, 58.13), (113.06, 58.13)), earth=(106.13, 53.94), proud=1.0, depth=10.0)
PSU_LED = (115.23, 18.53, 5.5, 3.0)          # center x, z, outer radius, lens radius
PSU_SCREWS = ((80.57, 63.68), (80.57, 17.55), (135.26, 37.15))
IO = {                                        # rear I/O openings (x0, x1, z0, z1): the dark mouths as seen
    "dp": (133.31, 138.95, 271.31, 288.21),
    "hdmi": (133.75, 138.51, 250.73, 264.81),
    "usb_5g_1": (132.66, 138.73, 188.56, 201.99), "usb_5g_2": (124.22, 130.06, 188.78, 201.99),
    "usb2_1": (132.66, 138.30, 168.63, 181.41), "usb2_2": (124.22, 129.85, 168.63, 181.41),
    "rj45": (109.92, 120.75, 168.42, 181.63),
}
RJ45_LEDS = ((110.79, 112.73, 179.25, 182.28), (110.79, 112.73, 167.77, 170.58))
SERIAL_KO = dict(plate=(113.97, 124.43, 256.42, 275.42), holes=((119.23, 253.33), (119.23, 278.35)), hole_d=3.4)
MODULE = dict(plate=(116.7, 131.43, 207.6, 243.5), screws=((110.79, 242.72), (110.79, 208.82)), screw_d=2.8)
KO_CROSSES = ((116.9, 121.6, 265.0, 266.8), (118.4, 120.1, 261.1, 270.4),       # the serial knockout's "+"
              (121.3, 126.7, 224.8, 226.6), (123.1, 124.9, 221.0, 230.4))       # the optional-port plate's
GRIP = (27.0, 97.9, 282.5, 309.0, 12.0)       # the carry pocket above the exhaust; depth est.
HOLES = dict(square=(92.2, 99.5, 273.3, 280.3), round=(22.95, 276.8, 2.6))
LIP = dict(slot=(67.1, 87.1, 316.1, 320.2), eyelet=(44.1, 318.0), latch_recess=(18.3, 29.8, 314.2, 319.6))
LATCH_TAB = (27.0, 34.8, 5.2)                 # the cover latch's silver tab (top view): proud 5.2 behind the rear
SERVICE_TAG = (28.26, 89.12, 170.58, 183.15)
RIM = dict(slots=((3.5, 7.1, 301.0, 315.1), (3.7, 7.5, 19.3, 32.3)), kensington=(6.6, 64.9),
           thumbscrews=((8.55, 287.3), (9.1, 47.4)), padlock=(3.5, 7.5, 173.6, 191.6))
THUMB = dict(d=10.1, proud=7.0)               # the top view: proud 7.05 at x 4.2..14.3
# ---------------------------------------------------------------- front (Figure 1; x = (px - 544) / 4.617)
GROOVES = dict(x0=5.96, pitch=6.498, n=23, w=3.2, depth=3.0, z0=2.8, z1=321.6)   # the bezel's vertical grooves
FRONT_IO = (116.4, 148.5, 189.6, 317.7)       # the inset I/O panel, in a 1.9 mm groove (its left and top edges
                                              # re-read by fit/dell_views.py at the 50 % points of four rows and
                                              # two columns, +-0.2: they were 0.8 and 1.0 short)
FRONT_PORTS = {
    "front_usb2_1": (124.32, 130.82, 239.12, 252.76), "front_usb2_2": (132.99, 139.27, 239.12, 252.76),
    "front_usb_5g": (124.32, 130.82, 216.16, 229.80),
}
USB_C = (136.78, 222.88)                      # 8.34 x 2.56, standing on end
HEADSET = (136.1, 266.4)
POWER = (131.8, 307.0, 6.4)                   # center and the ring's radius
ODD = (6.9, 19.5, 172.4, 302.8)               # the slim optical drive's blank (128 x 12.7: a slim drive's face)
ODD_EJECT = (14.4, 251.5, 260.0)
FRONT_PAD = (126.9, 146.95, 13.1, 33.1)       # a plain pad interrupting three grooves (its use not stated)
LOGO = (60.0, 93.78, 114.36, 125.41)


def cut_all(shape, cutters):
    """Cut with each tool as its own argument: OCC mis-cuts with one compound of tools that overlap one another."""
    cutters = [c for c in cutters if c is not None]
    return shape.cut(*cutters) if cutters else shape


def _grid(spec, skip=()):
    x0, z0, px, pz, nx, nz, sq = spec
    return [(x0 + i * px, z0 + j * pz, sq) for i in range(nx) for j in range(nz) if (i, j) not in skip]


def _sq(x, z, s, y0, y1, h=None):
    h = s if h is None else h
    return box(x - s / 2, x + s / 2, y0, y1, z - h / 2, z + h / 2)


def _usb_a(x0, x1, z0, z1, y_face):
    """A USB-A receptacle behind a panel opening: the shell's walls round a 5.12 x 12.5 mouth, its back (dark from
    outside), and the tongue on the far side."""
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    shell = box(xc - 3.0, xc + 3.0, y_face - 13.0, y_face, zc - 6.85, zc + 6.85)
    shell = shell.cut(box(xc - 2.56, xc + 2.56, y_face - 13.1, y_face + 0.1, zc - 6.25, zc + 6.25))
    back = box(xc - 3.0, xc + 3.0, y_face - 14.0, y_face - 13.0, zc - 6.85, zc + 6.85)
    tongue = box(xc + 0.4, xc + 2.2, y_face - 13.0, y_face - 1.5, zc - 5.6, zc + 5.6)
    return shell, back, tongue


def _rect_shell(x0, x1, z0, z1, y_face, depth, wall=0.4):
    """A receptacle's walls round the mouth (x0..x1, z0..z1) and its back plate."""
    sh = box(x0 - wall, x1 + wall, y_face - depth + 1.0, y_face, z0 - wall, z1 + wall)
    sh = sh.cut(box(x0, x1, y_face - depth + 0.9, y_face + 0.1, z0, z1))
    return sh, box(x0 - wall, x1 + wall, y_face - depth, y_face - depth + 1.0, z0 - wall, z1 + wall)


def dell_tower(spec):
    """The tower as an Item. spec: catalog.SPEC["pc"] (its numbers are checked against this module's)."""
    fz = FEET
    it = Item("pc", spec["pn"])
    # -------- the case: covers (left, right, top, bottom) and the dark rims around the rear panel
    case = rbox(0.0, W, BEZEL_T, D, fz, H, r=3.0, edges="|Y")
    case = case.cut(box(WALL, W - WALL, BEZEL_T - 0.1, D - WALL, fz + WALL, H - WALL))
    px0, px1, pz0, pz1 = REAR_PANEL
    cuts = [box(px0, px1, D - WALL - 0.1, D + 0.1, pz0, pz1)]        # the rear panel sits in this opening
    zc_card = SLOT_Z0 + CARD_SLOT * SLOT_PITCH
    cuts.append(box(SEAT_X[0], SEAT_X[1], D - WALL - 0.1, D + 0.1, zc_card - 9.45, zc_card + 9.45))  # the RTC4's seat
    for (x0, x1, z0, z1) in RIM["slots"]:
        cuts.append(box(x0, x1, D - WALL - 0.1, D + 0.1, z0, z1))
    kx, kz = RIM["kensington"]
    cuts.append(box(kx - 1.5, kx + 1.5, D - WALL - 0.1, D + 0.1, kz - 3.5, kz + 3.5))
    sx0, sx1, sz0, sz1 = LIP["slot"]
    cuts.append(box(sx0, sx1, D - WALL - 0.1, D + 0.1, sz0, sz1))
    lx0, lx1, lz0, lz1 = LIP["latch_recess"]
    cuts.append(box(lx0, lx1, D - WALL - 0.1, D + 0.1, lz0, lz1))
    case = cut_all(case, cuts)
    it.add("case", case, "black")
    # the Kensington slot's backing block, the latch recess's tray
    backs = [box(kx - 4.0, kx + 4.0, D - WALL - 6.0, D - WALL, kz - 6.0, kz + 6.0)
             .cut(box(kx - 1.5, kx + 1.5, D - WALL - 4.0, D, kz - 3.5, kz + 3.5)),
             box(lx0, lx1, D - WALL - 4.0, D - WALL, lz0, lz1)]
    it.add("rims", comp(backs), "dark")
    # -------- the rear panel (zinc-plated steel) with its openings
    panel = box(px0, px1, D - WALL, D, pz0, pz1)
    pc = []
    for (x, z, s) in _grid(GRILLES["exhaust"]) + _grid(GRILLES["slot side"]) + _grid(GRILLES["chassis"], CHASSIS_SHUT):
        pc.append(_sq(x, z, s, D - WALL - 0.1, D + 0.1))
    for k in range(N_SLOTS):
        zc = SLOT_Z0 + k * SLOT_PITCH
        if k == CARD_SLOT:
            pc.append(box(SEAT_X[0], SEAT_X[1], D - WALL - 0.1, D + 0.1, zc - 9.45, zc + 9.45))
        else:
            pc.append(box(COVER_X[0], COVER_X[1], D - WALL - 0.1, D + 0.1, zc - COVER_HALF, zc + COVER_HALF))
    fx0, fx1, fz0, fz1 = PSU_FACE
    pc.append(box(fx0, fx1, D - WALL - 0.1, D + 0.1, fz0, fz1))      # the supply's own face fills it
    for name, (x0, x1, z0, z1) in IO.items():
        pc.append(box(x0 - 0.3, x1 + 0.3, D - WALL - 0.1, D + 0.1, z0 - 0.3, z1 + 0.3))
    for (x, z) in SERIAL_KO["holes"]:
        pc.append(cyl(SERIAL_KO["hole_d"] / 2, (x, D - WALL - 0.1, z), "y", WALL + 0.2))
    for (x, z) in MODULE["screws"]:
        pc.append(cyl(MODULE["screw_d"] / 2, (x, D - WALL - 0.1, z), "y", WALL + 0.2))
    for (a0, a1, b0, b1) in KO_CROSSES:                          # the knockouts' pry crosses, cut through
        pc.append(box(a0, a1, D - WALL - 0.1, D + 0.3, b0, b1))
    gx0, gx1, gz0, gz1, gd = GRIP
    pc.append(box(gx0, gx1, D - WALL - 0.1, D + 0.1, gz0, gz1))
    qx0, qx1, qz0, qz1 = HOLES["square"]
    pc.append(box(qx0, qx1, D - WALL - 0.1, D + 0.1, qz0, qz1))
    rx, rz, rr = HOLES["round"]
    pc.append(cyl(rr, (rx, D - WALL - 0.1, rz), "y", WALL + 0.2))
    panel = cut_all(panel, pc)
    # the grip pocket's tray (pressed into the panel), the knockouts' plates
    tray = rbox(gx0 - WALL, gx1 + WALL, D - gd, D - WALL + 0.01, gz0 - WALL, gz1 + WALL, r=3.0, edges="|Y")
    tray = tray.cut(rbox(gx0, gx1, D - gd + WALL, D, gz0, gz1, r=2.2, edges="|Y"))
    kx0, kx1, kz0, kz1 = SERIAL_KO["plate"]
    ko = cut_all(rbox(kx0, kx1, D, D + 0.2, kz0, kz1, r=1.0, edges="|Y"),
                 [box(a0, a1, D - 0.1, D + 0.3, b0, b1) for (a0, a1, b0, b1) in KO_CROSSES[:2]])
    mx0, mx1, mz0, mz1 = MODULE["plate"]
    mo = cut_all(rbox(mx0, mx1, D, D + 0.2, mz0, mz1, r=1.0, edges="|Y"),
                 [box(a0, a1, D - 0.1, D + 0.3, b0, b1) for (a0, a1, b0, b1) in KO_CROSSES[2:]])
    it.add("rear panel", comp([panel, tray, ko, mo]), "steel")
    # -------- slot covers (all but the RTC4's), their vents and plates; the retention latch bar
    covers = []
    for k in range(N_SLOTS):
        if k == CARD_SLOT:
            continue
        zc = SLOT_Z0 + k * SLOT_PITCH
        cv = box(COVER_X[0] - 0.2, COVER_X[1] + 0.2, SLOT_Y - 0.86, SLOT_Y, zc - COVER_HALF - 0.2, zc + COVER_HALF + 0.2)
        edge = k in (0, N_SLOTS - 1)
        xs = VENTS_TOP_BOTTOM if edge else VENTS_MIDDLE
        vc = [box(x - VENT["w"] / 2, x + VENT["w"] / 2, SLOT_Y - 1.0, SLOT_Y + 0.1, zc + s * VENT["dz"] - VENT["h"] / 2,
                  zc + s * VENT["dz"] + VENT["h"] / 2) for x in xs for s in (-1, 1)]
        if edge:
            a0, a1, h = COVER_SLOT
            vc.append(box(a0, a1, SLOT_Y - 1.0, SLOT_Y + 0.1, zc - h, zc + h))
            vc += [box(80.4, 87.6, SLOT_Y - 1.0, SLOT_Y + 0.1, zc - 0.9, zc + 0.9), box(83.1, 84.9, SLOT_Y - 1.0, SLOT_Y + 0.1, zc - 3.6, zc + 3.6)]
        if k == CARD_SLOT + 1:                                             # the RTC4's flange
            vc.append(box(FLANGE_NOTCH[0], FLANGE_NOTCH[1], SLOT_Y - 1.0, SLOT_Y + 0.1, zc_card + FLANGE_NOTCH[2],
                          zc_card + FLANGE_NOTCH[3]))
        cv = cut_all(cv, vc)
        plate = rbox(COVER_PLATE[0], COVER_PLATE[1], SLOT_Y, SLOT_Y + 0.3, zc - 4.3, zc + 4.3, r=1.5, edges="|Y")
        if edge:                                                            # embossed 0.3 on the cover's face
            plate = plate.cut(box(80.4, 87.6, SLOT_Y - 0.1, SLOT_Y + 0.4, zc - 0.9, zc + 0.9)).cut(
                box(83.1, 84.9, SLOT_Y - 0.1, SLOT_Y + 0.4, zc - 3.6, zc + 3.6))
        covers += [cv, plate]
    rz0 = SLOT_Z0 - 9.5                                    # the flanges span -9.21..+12.38 about their
    rz1 = SLOT_Z0 + (N_SLOTS - 1) * SLOT_PITCH + 12.5      # slots' centers
    covers.append(box(RAIL_X[0], RAIL_X[1], SLOT_Y, D - WALL, rz0, rz1))   # the flanges' rail
    bx0, bx1, bz0, bz1 = LATCH_BAR
    covers.append(rbox(bx0, bx1, D, D + 2.0, bz0, bz1, r=1.0, edges="|Y"))
    it.add("slot covers", comp(covers), "steel")
    # -------- the supply's face: grille, C14 inlet, diagnostic light, its screws
    face = box(fx0, fx1, D - WALL, D, fz0, fz1)
    sq = []
    x0g, z0g, pxg, pzg, nxg, nzg, sg = PSU_GRILLE
    for j, row in enumerate(PSU_OPEN):
        for i, ch in enumerate(row):
            if ch == "#":
                sq.append(_sq(x0g + i * pxg, z0g + j * pzg, sg, D - WALL - 0.1, D + 0.1))
    cx0, cx1, cz0, cz1 = C14["flange"]
    rx0, rx1, rz0, rz1 = C14["recess"]
    sq.append(box(cx0, cx1, D - WALL - 0.1, D + 0.1, cz0, cz1))                  # the inlet's flange fills it
    lxc, lzc, lro, lri = PSU_LED
    sq.append(cyl(lro, (lxc, D - WALL - 0.1, lzc), "y", WALL + 0.2))
    face = cut_all(face, sq)
    it.add("supply face", face, "gray")
    # the C14 inlet (IEC 60320-1): flange proud of the face, a 23.8 x 16.2 recess chamfered on the earth side
    pr, dp = C14["proud"], C14["depth"]
    body = box(cx0, cx1, D - dp - 2.0, D + pr, cz0, cz1)
    ch = C14["chamfer"]
    rec = (cq.Workplane("XZ").polyline([(rx0, rz1), (rx1, rz1), (rx1, rz0 + ch), (rx1 - ch, rz0), (rx0 + ch, rz0),
                                         (rx0, rz0 + ch)]).close().extrude(-(dp + 0.1)).val()
           .translate(cq.Vector(0, D + pr + 0.05 - dp - 0.1, 0)))
    body = body.cut(rec)
    blades = [box(x - 1.0, x + 1.0, D + pr - dp, D + pr - 2.5, z - 2.0, z + 2.0) for (x, z) in C14["blades"]]
    ex, ez = C14["earth"]
    blades.append(box(ex - 1.0, ex + 1.0, D + pr - dp, D + pr - 2.0, ez - 2.0, ez + 2.0))
    it.add("inlet", body, "black")
    # the diagnostic light's bezel and lens; the supply's screws (#6-32 pan heads, est.)
    led = cyl(lro, (lxc, D - 3.0, lzc), "y", 3.6).cut(cyl(lri, (lxc, D - 3.1, lzc), "y", 3.8))
    lens = cyl(lri, (lxc, D - 3.0, lzc), "y", 3.2)
    screws = [cyl(3.25, (x, D, z), "y", 2.2) for (x, z) in PSU_SCREWS]
    screws += [cyl(THUMB["d"] / 2, (x, D, z), "y", THUMB["proud"]).cut(box(x - 3.0, x + 3.0, D + THUMB["proud"] - 0.8,
               D + THUMB["proud"] + 0.1, z - 0.5, z + 0.5)) for (x, z) in RIM["thumbscrews"]]
    ex_, ez_ = LIP["eyelet"]
    screws.append(cyl(2.25, (ex_, D, ez_), "y", 0.5).cut(cyl(1.2, (ex_, D - 0.1, ez_), "y", 0.7)))
    # the padlock ring (a bent strap, end-on in the back view; proud 6, est.) and the cover latch's tab
    p0, p1, q0, q1 = RIM["padlock"]
    ring = box(p0, p1, D, D + 6.0, q0, q1).cut(box(p0 - 0.1, p1 + 0.1, D - 0.1, D + 4.5, q0 + 1.5, q1 - 1.5))
    t0, t1, tp = LATCH_TAB
    tab = box(t0, t1, D, D + tp, 313.0, 320.0).cut(box(t0 + 2.5, t1 - 2.5, D + 1.5, D + tp + 0.1, 316.0, 320.1))
    it.add("hardware", comp(blades + screws + [led, ring, tab]), "steel")
    it.add("diagnostic light", lens, "green")
    # -------- rear I/O receptacles behind the panel
    shells, backs, tongues = [], [], []
    for name in ("usb_5g_1", "usb_5g_2", "usb2_1", "usb2_2"):
        s_, b_, t_ = _usb_a(*IO[name], D - WALL)
        shells.append(s_)
        backs.append(b_)
        tongues.append(t_)
    for name in ("dp", "hdmi"):
        x0, x1, z0, z1 = IO[name]
        s_, b_ = _rect_shell(x0, x1, z0, z1, D - WALL, 9.0)
        shells.append(s_)
        backs.append(b_)
        xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
        tongues.append(box(xc - 0.6, xc + 0.6, D - WALL - 8.0, D - WALL - 1.2, zc - (z1 - z0) / 2 + 1.5,
                           zc + (z1 - z0) / 2 - 1.5))
    x0, x1, z0, z1 = IO["rj45"]
    rj = box(x0 - 1.5, x1 + 1.5, D - WALL - 18.0, D - WALL, z0 - 1.5, z1 + 1.5)
    rj = rj.cut(box(x0, x1, D - WALL - 18.1, D - WALL + 0.1, z0, z1))
    rj = rj.cut(comp([box(a, b, D - WALL - 0.5, D - WALL + 0.1, c, d) for (a, b, c, d) in RJ45_LEDS]))
    shells.append(rj)
    backs.append(box(x0 - 1.5, x1 + 1.5, D - WALL - 21.0, D - WALL - 18.0, z0 - 1.5, z1 + 1.5))
    contacts = [box(x1 - 2.6, x1 - 0.2, D - WALL - 18.0, D - WALL - 8.0, z0 + 1.15 + 1.02 * k + 0.6 - 0.2,
                    z0 + 1.15 + 1.02 * k + 0.6 + 0.2) for k in range(8)]
    leds = [box(a, b, D - WALL - 0.5, D - WALL, c, d) for (a, b, c, d) in RJ45_LEDS]
    it.add("rear receptacles", comp(shells), "steel")
    it.add("rear mouths", comp(backs), "black")                                 # the receptacles' backs, dark
    it.add("rear tongues", comp(tongues), "dark")
    it.add("rj45 contacts", comp(contacts), "brass")
    it.add("rj45 lights", comp(leds), "amber")
    # -------- labels
    l0, l1, m0, m1 = SERVICE_TAG
    it.add("service tag", box(l0, l1, D, D + 0.15, m0, m1), "label")
    # -------- front bezel (plastic) with its grooves, the I/O inset, the slim drive's blank
    bezel = rbox(0.0, W, 0.0, BEZEL_T, fz, H, r=3.0, edges="|Y")
    bezel = bezel.cut(box(2.0, W - 2.0, FRONT_T, BEZEL_T + 0.1, fz + 2.0, H - 2.0))  # a molded shell (est.)
    g = GROOVES
    io0, io1, iz0, iz1 = FRONT_IO
    gc = []
    for k in range(g["n"]):
        xc = g["x0"] + k * g["pitch"]
        z1 = g["z1"] if xc + g["w"] / 2 < io0 - 1.9 else iz0 - 1.9 - 2.0
        segs = [(g["z0"], z1)]
        a0, a1, b0, b1 = FRONT_PAD
        if a0 < xc < a1:
            segs = [(g["z0"], b0), (b1, z1)]
        for (s0, s1) in segs:
            gc.append(box(xc - g["w"] / 2, xc + g["w"] / 2, -0.1, g["depth"], s0, s1))
    o0, o1, oz0, oz1 = ODD
    extra = [box(io0 - 1.9, io1 + 1.9, -0.1, FRONT_T, iz0 - 1.9, iz1 + 1.9),     # the inset and its groove
             box(o0 - 0.5, o1 + 0.5, -0.1, 0.8, oz0 - 0.5, oz1 + 0.5)]           # the drive blank's seam
    bezel = cut_all(bezel, gc + extra)
    odd = cut_all(box(o0, o1, 0.3, 0.8, oz0, oz1), gc)                           # the grooves run across it
    ex0, ez0, ez1 = ODD_EJECT
    odd = odd.fuse(box(ex0 - 1.2, ex0 + 1.2, 0.0, 0.3, ez0, ez1))
    it.add("bezel", comp([bezel, odd]), "dark")
    floors = []                                                                  # the grooves' floors, darker
    for c in gc:
        bb = c.BoundingBox()
        floors.append(box(bb.xmin, bb.xmax, g["depth"] - 0.2, g["depth"], bb.zmin, bb.zmax))
    it.add("bezel grooves", comp(floors), "black")
    # the I/O inset: power button in its ring, headset jack, three USB-A and a USB-C
    inset = box(io0, io1, 1.0, FRONT_T, iz0, iz1)
    carrier = box(io0 - 1.9, io1 + 1.9, FRONT_T, FRONT_T + 1.0, iz0 - 1.9, iz1 + 1.9)
    ic = []
    for name, (x0, x1, z0, z1) in FRONT_PORTS.items():
        xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
        ic.append(box(xc - 3.0, xc + 3.0, 0.9, FRONT_T + 1.1, zc - 6.85, zc + 6.85))
    ux, uz = USB_C
    ic.append(rbox(ux - 1.68, ux + 1.68, 0.9, FRONT_T + 1.1, uz - 4.57, uz + 4.57, r=1.5, edges="|Y"))
    hx, hz = HEADSET
    ic.append(cyl(3.6, (hx, 0.9, hz), "y", FRONT_T + 0.2))
    bx_, bz_, br = POWER
    ic.append(cyl(br, (bx_, 0.9, bz_), "y", FRONT_T + 0.2))
    inset = cut_all(inset, ic)
    it.add("front panel carrier", cut_all(carrier, ic), "black")       # dark in the inset's groove, as Dell shows it
    it.add("front panel", inset, "relay")
    fr = []
    for name, (x0, x1, z0, z1) in FRONT_PORTS.items():
        for part in _usb_a(x0, x1, z0, z1, 1.0):
            fr.append(part.mirror("XZ", (0, 1.0, 0)))
    usbc = rbox(ux - 1.68, ux + 1.68, 1.0, 9.0, uz - 4.57, uz + 4.57, r=1.5, edges="|Y")
    usbc = usbc.cut(rbox(ux - 1.28, ux + 1.28, 0.9, 8.0, uz - 4.17, uz + 4.17, r=1.2, edges="|Y"))
    jack = cyl(3.6, (hx, 1.0, hz), "y", 12.0).cut(cyl(1.75, (hx, 0.9, hz), "y", 11.0))
    fr += [usbc, jack, box(ux - 0.35, ux + 0.35, 2.0, 8.0, uz - 3.3, uz + 3.3)]
    it.add("front receptacles", comp(fr), "dark")
    it.add("power button", cyl(br - 0.6, (bx_, 0.6, bz_), "y", 3.0), "light_gray")
    lg0, lg1, lz0_, lz1_ = LOGO
    it.add("logo", box(lg0, lg1, -0.2, 0.0, lz0_, lz1_), "light_gray")
    it.add("feet", comp([cyl(6.0, (x, y, 0.0), "z", fz) for x in (16.0, W - 16.0) for y in (24.0, D - 24.0)]), "dark")
    # -------- ports (the plugs' mating faces)
    it.port("iec", ((C14["blades"][0][0] + C14["blades"][1][0]) / 2, D + pr, (rz0 + rz1) / 2), (0, 1, 0))
    for name, (x0, x1, z0, z1) in IO.items():
        it.port("eth" if name == "rj45" else name, ((x0 + x1) / 2, D, (z0 + z1) / 2), (0, 1, 0))
    it.ports["usb"] = it.ports["usb_5g_1"]
    for name, (x0, x1, z0, z1) in FRONT_PORTS.items():
        it.port(name, ((x0 + x1) / 2, 0.0, (z0 + z1) / 2), (0, -1, 0))
    it.port("front_usb_c", (ux, 0.0, uz), (0, -1, 0))
    return it


def check_spec(spec):
    """The catalog's numbers that other code reads (slots, motherboard plane) against this module's."""
    bad = []
    for k, v in (("W", W), ("D", D), ("H", H), ("slot_z0", SLOT_Z0), ("n_slots", N_SLOTS), ("card_slot", CARD_SLOT),
                 ("mb_x", MB_X)):
        if abs(float(spec[k]) - v) > 1e-6:
            bad.append(f"{k}: catalog {spec[k]} vs dell_tower {v}")
    return bad
