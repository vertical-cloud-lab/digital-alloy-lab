"""SCANLAB RTC4 PCIe board: the card, its I/O bracket and its two D-subs, drawn to the PCI Express CEM r2.0 and
placed from SCANLAB's data sheet photo solved on the CEM's datums (#363, wave 2, child 6; fit/rtc4_photo.py).

What fixes what:
  - B, the PCI Express CEM r2.0 (fit/sources.py "pcie_cem_r2"): the card's outline (Fig. 6-1: 106.65 from its lowest
    edge, the bracket end's 15.00 block, the main edge 8.25 up, the PCI blocker 33.35-41.35, the notch to 45.00),
    the x1 edge (Fig. 5-3: 12.15 before datum A, 8.15 after, the 1.90 key 8.40 deep, pads 0.70 on 1.00, pins 1-11
    toward the bracket), the bracket (Fig. 6-4: 0.86 steel, 18.42 wide, 112.75 from the flange's top to the plate's
    foot and 120.02 to the tongue's tip, the tongue 10.19 wide from 4.11 in, the 45 deg chamfers, the 2.54 relief under
    the flange, the flange 11.43 out and from 2.54 in from the far edge to 21.59 from it, 3.17 past the tab-side edge,
    its 4.42 slot and its V-notch) and where the bracket sits on
    the card (Fig. 6-2: its outside face 59.05 +-0.25 from datum A, 1.03 from the card's end to its inside, the flange's
    top 100.36 above the lowest edge; the connector opening 12.06 x 89.90 from 10.16 below the top). The flange bends
    out, away from the card (Fig. 6-2's top view, Fig. 6-4's side view): the old model bent it in over the card.
  - B, SCANLAB: 161 x 106 (data sheet); the manual's legend: VB2 SCAN HEAD a female 25-pin D-SUB, VB3 LASER a
    female 9-pin D-SUB; EXTENSION 1 40-pin, 2. SCANHEAD and LASER EXTENSION 26-pin (rev. 1.3e, the PCI board).
  - B, MIL-DTL-24308: the D-subs' flanges (B 53.04 x 12.55, holes 47.04; E 30.81 x 12.55, 24.99), the female shells,
    the 2.77 x 2.84 contact grid, #4-40 screwlocks (hex 4.8 across flats, 4.8 long: est.).
  - C, the photo (fit/rtc4_photo.py): one view, 310 edge samples on the CEM's lines at 0.55 px RMS, the key 0.23 px
    off, the PCB's silhouette IoU 0.915. The D-subs' axes cut out of it: the DB-25 at 64.45 and the DE-9 at 20.0 above
    the lowest edge (+-1.0; their post spacings read 4.2 and 3.8 % long, the posts' outer edges having been read, so
    the centers are kept and the standard spacings used). The headers' bases and the chips from the earlier read
    (c5ba7b9a), carried on to the CEM's datums (moves up to 0.64 mm), +-1.0. The two holes by the card's end, at u 3.7
    z 97.6 and u 2.1 z 9.5 (+-1), are not the CEM's tab holes (7.50 at 4.85 and 90.25), and no screw shows at those:
    the bracket is held by the D-subs' four screwlocks, so the CEM's mounting tabs are not drawn.

Card frame (as computing.rtc4_card had it; ft_electrical.pc() puts it at the tower's card_x and card_y): x across the
card, its solder side at x = 0 and the 1.57 PCB to x = 1.57, components on +x; y along it from the bracket's outside
face (y = 0, facing -y, out of the PC); z up from the card's lowest edge (the bracket end's block), the fingers' tips
at -4.50.
The bracket spans x -1.89..16.53 (its center line x 7.32 holds the D-subs), its tab-side edge 1.89 past the solder
side (Fig. 6-5's standard mounting). Ports at the receptacles' mating faces, as before.
"""
from __future__ import annotations

import cadquery as cq

from .connectors import DSUB
from .geom import Item, V, box, comp, cyl, hexagon

T_PCB = 1.57
T_BR = 0.86
Y_END = T_BR + 1.03                  # the card's end: the bracket's inside + 1.03 (CEM Fig. 6-2)
A_U = 57.15                          # datum A (the key's center) from the card's end: 59.05 from the bracket's face
H_CARD = 106.65
TIPS = -4.50
FLANGE_TOP = 100.36
XC = 7.32                            # the bracket's center line: x -1.89..16.53
X0_BR, X1_BR = XC - 9.21, XC + 9.21
LENGTH = 161.0
DSUB_FEMALE = {"B": (38.30, 7.90, 13, 12), "E": (16.30, 7.90, 5, 4)}    # D's outer width at the top, height, rows


def outline_uz():
    """The card's outline (u from its end, z up), CEM Fig. 6-1 and 5-3 at the RTC4's 161 length."""
    key = (A_U - 0.95, A_U + 0.95)
    b, a = 12.15, 8.15
    return [(0.0, H_CARD), (0.0, 0.0), (15.0, 0.0), (15.0, 8.25), (33.35, 8.25), (33.35, 0.0), (41.35, 0.0),
            (41.35, 7.25), (A_U - b, 7.25), (A_U - b, TIPS + 0.5), (A_U - b + 0.5, TIPS), (key[0], TIPS),
            (key[0], TIPS + 8.40), (key[1], TIPS + 8.40), (key[1], TIPS), (A_U + a - 0.5, TIPS), (A_U + a, TIPS + 0.5),
            (A_U + a, 8.25), (LENGTH, 8.25), (LENGTH, H_CARD)]


def _pcb(holes):
    w = cq.Workplane("YZ").polyline([(Y_END + u, z) for u, z in outline_uz()]).close().extrude(T_PCB).val()
    for (u, z) in holes:
        w = w.cut(cyl(1.6, (-0.1, Y_END + u, z), "x", T_PCB + 0.2))
    return w


def _fingers():
    pads = []
    us = [A_U - 11.5 + k for k in range(11)] + [A_U + 1.5 + k for k in range(7)]
    for n, u in enumerate(us, 1):
        z0 = TIPS + (2.40 if n == 17 else 0.30)          # B17 (PRSNT2#) is the short pad (Fig. 5-3)
        for x0 in (-0.03, T_PCB):
            pads.append(box(x0, x0 + 0.03, Y_END + u - 0.35, Y_END + u + 0.35, z0, TIPS + 5.60))
    return pads


def _bracket(dsubs):
    """The CEM bracket (Fig. 6-4), outside face at y = 0, the flange bent out to -y."""
    x0, x1 = X0_BR, X1_BR
    zf = FLANGE_TOP - T_BR                                # the flange's underside
    foot = FLANGE_TOP - 112.75                            # the plate's foot (-12.39)
    tip = FLANGE_TOP - 120.02                             # the tongue's tip (-19.66)
    tx0, tx1 = x0 + 4.11, x0 + 14.30                      # the tongue, 10.19 wide
    ch = x1 - tx1                                         # the 45 deg chamfer down to the tongue (4.12)
    prof = [(x0, zf), (x0, foot), (tx0, foot), (tx0, tip + 1.91), (tx0 + 1.91, tip), (tx1 - 1.91, tip),
            (tx1, tip + 1.91), (tx1, foot), (x1, foot + ch), (x1, zf - 3.08 - 2.54), (x1 - 2.54, zf - 3.08),
            (x1 - 2.54, zf)]                              # the relief under the flange: 2.54 in, 3.94 from the top
    plate = cq.Workplane("XZ").polyline(prof).close().extrude(-T_BR).val()
    for shell, zc in dsubs:
        s = DSUB[shell]
        dw, dh = DSUB_FEMALE[shell][:2]
        d = cq.Workplane("XZ").polyline([(XC - dh / 2 - 0.5, zc - dw / 2 - 0.6), (XC - dh / 2 - 0.5, zc + dw / 2 + 0.6),
                                         (XC + dh / 2 + 0.5, zc + dw / 2 - 0.8), (XC + dh / 2 + 0.5, zc - dw / 2 + 0.8)]
                                        ).close().extrude(-5.0).val().translate(V(0, -2.0, 0))
        plate = plate.cut(d)
        for sg in (-1, 1):
            plate = plate.cut(cyl(1.6, (XC, -1.0, zc + sg * s["hole"] / 2), "y", 3.0))
    # the flange: 11.43 out from the plate's inside face, from 2.54 in from the far edge (over the relief) to 21.59
    # from it, 3.17 past the plate's tab-side edge (Fig. 6-4's front and top views)
    fx0 = x1 - 21.59
    flange = box(fx0, x1 - 2.54, -(11.43 - T_BR), T_BR, zf, FLANGE_TOP)
    ys = -(5.08 - T_BR)                                   # the slot's center line: 5.08 out from the plate
    slot = box(fx0 - 0.1, x1 - 17.15 - 2.21, ys - 2.21, ys + 2.21, zf - 0.1, FLANGE_TOP + 0.1).fuse(
        cyl(2.21, (x1 - 17.15 - 2.21, ys, zf - 0.1), "z", T_BR + 0.2))
    notch = cq.Workplane("XY").polyline([(x1 - 13.97, -(11.43 - T_BR) - 0.1), (x1 - 10.92, -(11.43 - T_BR) - 0.1),
                                         (x1 - 12.445, -(11.43 - T_BR) + 2.6)]).close().extrude(T_BR + 0.2).val() \
        .translate(V(0, 0, zf - 0.1))
    flange = flange.cut(slot).cut(notch)
    return plate, flange


def _dsub(shell, zc):
    """A female right-angle D-sub on the bracket: flange on its outside face, the D shell and its socket face, two
    #4-40 screwlocks; behind the bracket, the insulator body down to the PCB and the board-lock nuts (red in the photo).
    Returns (steel bodies, insulator bodies, nuts, port)."""
    s = DSUB[shell]
    dw, dh, n1, n2 = DSUB_FEMALE[shell]
    fl = box(XC - s["fh"] / 2, XC + s["fh"] / 2, -1.0, 0.0, zc - s["fw"] / 2, zc + s["fw"] / 2)
    def trap(w, h, c, y0, L):                               # the D: a trapezoid from y0 out (-y) by L
        return cq.Workplane("XZ").polyline([(XC - h / 2, zc - w / 2), (XC - h / 2, zc + w / 2),
                                            (XC + h / 2, zc + w / 2 - c), (XC + h / 2, zc - w / 2 + c)]
                                           ).close().extrude(L).val().translate(V(0, y0, 0))
    shell_ = trap(dw, dh, 1.4, -1.0, 6.0).cut(trap(dw - 1.0, dh - 1.0, 1.4, -2.0, 5.1))
    ins = trap(dw - 1.0, dh - 1.0, 1.4, -2.0, 4.0)        # the socket insulator, 1 mm back from the shell's mouth
    holes = []
    for row, (n, dx) in enumerate(((n1, -1.42), (n2, 1.42))):
        for k in range(n):
            zz = zc + (k - (n - 1) / 2) * 2.77
            holes.append(cyl(0.55, (XC + dx, -6.1, zz), "y", 1.5))
    ins = ins.cut(comp(holes))
    posts = []
    for sg in (-1, 1):
        zp = zc + sg * s["hole"] / 2
        posts.append(hexagon(4.8, (XC, -1.0, zp), "-y", 4.8).cut(cyl(1.0, (XC, -6.0, zp), "y", 4.0)))
    # behind the bracket: the insulator body (to the photo's 13 mm, est.), standing on the PCB
    body = box(T_PCB, XC + s["fh"] / 2 - 0.3, T_BR, Y_END + 12.0, zc - s["fw"] / 2 + 6.5, zc + s["fw"] / 2 - 6.5)
    locks = [box(T_PCB, XC + s["fh"] / 2 - 0.3, T_BR, T_BR + 1.0, zc + sg * s["hole"] / 2 - 3.5,
                 zc + sg * s["hole"] / 2 + 3.5) for sg in (-1, 1)]
    nuts = [hexagon(4.8, (XC, T_BR + 1.0, zc + sg * s["hole"] / 2), "y", 2.4) for sg in (-1, 1)]
    return [fl, shell_] + posts + locks, [body, ins], nuts, ((XC, -7.0, zc), (0, -1, 0))


def rtc4_card(spec, key="rtc4"):
    s = dict(spec)
    dsubs = [(sh, z) for (sh, z) in s["connectors"].values()]
    pcb = _pcb(s.get("holes", ()))
    it = Item(key, s["pn"])
    it.add("board", pcb, "pcb")
    it.add("fingers", comp(_fingers()), "brass")
    hdr = {"term_green": [], "black": []}
    pins = []
    for (_label, ncol, nrow, uc, vlow, col) in s.get("headers", ()):
        ya = Y_END + uc - ncol * 2.54 / 2
        hdr[col].append(box(T_PCB, T_PCB + 2.54, ya, ya + ncol * 2.54, vlow, vlow + nrow * 2.54))
        pins += [box(T_PCB + 2.54, T_PCB + 8.5, ya + 1.27 + i * 2.54 - 0.32, ya + 1.27 + i * 2.54 + 0.32,
                     vlow + 1.27 + r * 2.54 - 0.32, vlow + 1.27 + r * 2.54 + 0.32) for i in range(ncol) for r in range(nrow)]
    it.add("headers", comp(hdr["term_green"]), "term_green")
    if hdr["black"]:
        it.add("headers, black", comp(hdr["black"]), "black")
    it.add("header pins", comp(pins), "brass")
    chips = [box(T_PCB, T_PCB + h, Y_END + u0, Y_END + u1, v0, v1) for (_label, u0, u1, v0, v1, h) in s.get("chips", ())]
    caps = [cyl(r, (T_PCB, Y_END + u, v), "x", h) for (u, v, r, h) in s.get("caps", ())]
    it.add("chips", comp(chips + caps), "dark")
    plate, flange = _bracket(dsubs)
    it.add("bracket", comp([plate, flange]), "steel")
    steel, ins, nuts = [], [], []
    for name, (shell, zc) in s["connectors"].items():
        a, b, c, port = _dsub(shell, zc)
        steel += a
        ins += b
        nuts += c
        it.port(name, *port)
    it.add("dsubs", comp(steel), "steel")
    it.add("dsub insulators", comp(ins), "black")
    it.add("dsub nuts (thread-locked)", comp(nuts), "red")
    it.meta.update(xc=XC, t=T_BR, y_end=Y_END, flange_top=FLANGE_TOP, tips=TIPS, datum_a_y=Y_END + A_U)
    return it
