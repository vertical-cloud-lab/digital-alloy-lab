"""Computing (#352): the PC tower that hosts the RTC4, the SCANLAB RTC4 PCIe card, and the Raspberry Pi 5 I/O node
(Pi 5, MCC 134 and MCC 128 HATs) on its DIN-rail carrier with the opto-input and relay-driver boards.

PC local frame: standing on its feet at z = 0, its front face at y = 0 facing -y, the rear (I/O, slots, the supply)
at y = D, the left side (seen from the front) at x = 0, so the case spans x 0..W, y 0..D, z 0..H.
RTC4 local frame: the board in the x-z plane (x along the board, z up the bracket), the bracket's outer face at
y = 0 facing -y, the PCIe edge at z = 0. Pi node: the din.py rail frame. Numbers from catalog.SPEC.
"""
from __future__ import annotations

import cadquery as cq

from .catalog import SPEC
from .connectors import DSUB
from .din import RAIL_H, din_profile_body
from .geom import Item, V, box, comp, cyl, cut_all, rbox, slot_row


def pc_tower(key="pc"):
    """A tower PC: a sheet-steel case (hollow, walls 1 mm, a 15 mm plastic front bezel) with its rear I/O panel, the
    supply's fan grille and IEC C14 inlet, and the expansion-slot covers. Only the slot named by s["card_slot"] is
    open (the RTC4's); the others show as covers. The motherboard is on the right wall (x = W), so the slots are
    horizontal strips on the rear, stacked at the PCI pitch of 20.32 mm, the cards' brackets running -x from it."""
    s = dict(SPEC[key])
    W, D, H = s["W"], s["D"], s["H"]
    fz = s.get("feet_h", 0.0)
    case = rbox(0, W, 0, D, fz, H, r=s.get("r", 3.0), edges="|Y")
    case = case.cut(box(1.0, W - 1.0, s.get("bezel", 15.0), D - 1.0, fz + 1.0, H - 1.0))
    cuts = []
    x0s, x1s = s["slots_x"]
    for k in range(s["n_slots"]):
        zc = s["slot_z0"] + k * 20.32
        if k == s.get("card_slot", 0):
            cuts.append(box(x0s, x1s, D - 1.5, D + 0.1, zc - 6.0, zc + 6.0))       # open: the card's bracket fills it
        else:
            cuts.append(box(x0s, x1s, D - 0.4, D + 0.1, zc - 8.5, zc + 8.5))       # a slot cover, set in 0.4 mm
    px0, px1, pz0, pz1 = s["psu"]
    cuts.append(box(px0, px1, D - 0.6, D + 0.1, pz0, pz1))
    for (x0, x1, z0, z1) in s.get("rear_io", ()):
        cuts.append(box(x0, x1, D - 0.6, D + 0.1, z0, z1))
    for (x0, x1, z0, z1) in s.get("front_ports", ()):
        cuts.append(box(x0, x1, -0.1, 1.5, z0, z1))
    for v in s.get("side_vents", ()):                       # (n, pitch, w, L, y0, z)
        n, pitch, w, L, y0, z = v
        cuts += [box(-0.1, 1.1, y0 + k * pitch - w / 2, y0 + k * pitch + w / 2, z - L / 2, z + L / 2)
                 for k in range(n)]
    case = cut_all(case, cuts)
    it = Item(key, s["pn"])
    it.add("case", case, s.get("color", "black"))
    if fz:
        it.add("feet", comp([box(x - 15, x + 15, y - 8, y + 8, 0, fz) for x in (25.0, W - 25.0)
                             for y in (30.0, D - 30.0)]), "dark")
    if s.get("power_button"):
        bx, bz = s["power_button"]
        it.add("button", cyl(5.0, (bx, -0.8, bz), "y", 0.8), "light_gray")
    gx0, gx1, gz0, gz1 = s.get("psu_grille", (px0 + 4, px0 + 64, pz0 + 6, pz1 - 6))
    it.add("psu_grille", box(gx0, gx1, D - 0.6, D - 0.1, gz0, gz1), "dark")
    ix, iz = s["iec"]
    it.add("iec_inlet", box(ix - 13.75, ix + 13.75, D - 0.6, D + 0.6, iz - 9.75, iz + 9.75), "dark")
    it.port("iec", (ix, D + 0.6, iz), (0, 1, 0))
    for name, (x, z) in s.get("rear_ports", {}).items():
        it.port(name, (x, D, z), (0, 1, 0))
    it.meta.update(W=W, D=D, H=H, slots_x=(x0s, x1s), slot_z0=s["slot_z0"], card_slot=s.get("card_slot", 0),
                   mb_x=s.get("mb_x", W - 20.0))
    return it


def rtc4_card(key="rtc4"):
    """The board (PCB with its main chips), its full-height bracket with the SCAN HEAD and LASER D-subs.

    Card frame: the bracket's outer face in the plane y = 0, facing -y (out of the PC's rear); z up the bracket from
    the PCIe edge (z = 0, the motherboard) to the bracket's screw tab; the PCB in the y-z plane at x 0..1.6, running
    +y (into the PC) for its length, its components on +x. The bracket spans x -3.0..15.42 (18.42 wide); the D-subs
    sit on its center line, x = 6.21, at the heights s["connectors"] gives. Ports at the receptacles' mating faces."""
    s = dict(SPEC[key])
    L, Hb = s["board"]
    t = s["bracket"][2]
    pcb = box(0.0, 1.6, t + 1.0, t + 1.0 + L, 0.0, Hb)
    fingers = box(0.0, 1.6, t + s["pcie_y"][0], t + s["pcie_y"][1], -8.0, 0.0)
    chips = [box(1.6, 1.6 + h, t + y - w / 2, t + y + w / 2, z - d / 2, z + d / 2) for y, z, w, d, h in s.get("chips", ())]
    hbr = s["bracket"][0]
    xc = 6.21
    bracket = box(-3.0, 15.42, 0.0, t, -4.0, hbr)
    tab = box(-3.0, 15.42, t, t + 10.0, hbr - 1.0, hbr)
    it = Item(key, s["pn"])
    it.add("board", comp([pcb, fingers]), "pcb_blue")
    if chips:
        it.add("chips", comp(chips), "dark")
    recs, cuts = [], []
    for name, (shell, z) in s["connectors"].items():
        d = DSUB[shell]
        fl = box(xc - d["fh"] / 2, xc + d["fh"] / 2, -1.0, 0.0, z - d["fw"] / 2, z + d["fw"] / 2)
        sh = box(xc - 3.7, xc + 3.7, -7.0, -1.0, z - d["dw"] / 2 - 0.4, z + d["dw"] / 2 + 0.4)
        posts = [cyl(2.5, (xc, -5.5, z + sgn * d["hole"] / 2), "y", 4.5) for sgn in (-1, 1)]
        recs += [fl, sh] + posts
        it.port(name, (xc, -7.0, z), (0, -1, 0))
    it.add("bracket", comp([bracket, tab]), "steel")
    it.add("dsubs", comp(recs), "steel")
    it.meta.update(xc=xc, t=t)
    return it


def pi_node(key="pi_node"):
    """The Pi 5 with the MCC 134 and MCC 128 stacked on it, on a DIN-rail carrier plate (rail frame): the boards
    stand vertically on the carrier, components facing out (+z)."""
    s = dict(SPEC[key])
    cw, ch, ct = s["carrier"]
    z0 = RAIL_H
    carrier = box(0, cw, -ch / 2, ch / 2, z0, z0 + ct)
    clip = din_profile_body(cw, [(-20.0, z0 - 0.01), (20.0, z0 - 0.01), (20.0, z0 + 0.01), (-20.0, z0 + 0.01)], "dark")
    bx0, by0 = s["board_at"]
    pi_w, pi_h = 85.0, 56.0
    sz = z0 + ct + s["standoff"]
    boards = [box(bx0, bx0 + pi_w, by0, by0 + pi_h, sz, sz + 1.6)]
    parts = []
    # the Pi's connectors on the x = 85 edge (USB, Ethernet), USB-C and micro HDMI on the y = 0 edge
    for (y0, y1, h) in s["pi_edge"]:
        parts.append(box(bx0 + pi_w - 21.0, bx0 + pi_w + 2.5, by0 + y0, by0 + y1, sz + 1.6, sz + 1.6 + h))
    hz = sz + 1.6
    for k, (name, h) in enumerate(s["hats"]):
        hz += s["stack"]
        boards.append(box(bx0, bx0 + 65.0, by0, by0 + 56.5, hz, hz + 1.6))
        parts.append(box(bx0 + 2.0, bx0 + 2.0 + s["hat_term"][0], by0 + 2.0, by0 + 2.0 + s["hat_term"][1], hz + 1.6,
                         hz + 1.6 + s["hat_term"][2]))
    it = Item(key, s["pn"])
    it.add("carrier", comp([carrier, clip]), "dark")
    it.add("boards", comp(boards), "pcb")
    it.add("connectors", comp(parts), "steel")
    it.port("ethernet", (bx0 + pi_w + 2.5, by0 + s["pi_edge"][0][0] + 8.0, sz + 8.0), (1, 0, 0))
    it.meta.update(w=cw, H=ch, D=hz + 12.0)
    return it


def din_board(key):
    """A PCB on a DIN-rail carrier (the opto-input and relay-driver boards): carrier, board, its terminal rows."""
    s = dict(SPEC[key])
    cw, ch, ct = s["carrier"]
    z0 = RAIL_H
    carrier = box(0, cw, -ch / 2, ch / 2, z0, z0 + ct)
    sz = z0 + ct + s["standoff"]
    bw, bh = s["board"]
    board = box((cw - bw) / 2, (cw + bw) / 2, -bh / 2, bh / 2, sz, sz + 1.6)
    terms = []
    for (y, n, pitch) in s["terms"]:
        L = n * pitch
        terms.append(box(cw / 2 - L / 2, cw / 2 + L / 2, y - 4.0, y + 4.0, sz + 1.6, sz + 1.6 + 10.0))
    chips = [box(cw / 2 + x - 3.5, cw / 2 + x + 3.5, y - 5.0, y + 5.0, sz + 1.6, sz + 1.6 + 3.0)
             for x, y in s.get("chips", ())]
    it = Item(key, s["pn"])
    it.add("carrier", carrier, "dark")
    it.add("board", board, "pcb")
    it.add("terminals", comp(terms + chips), "term")
    it.meta.update(w=cw, H=ch, D=sz + 12.0 - z0)
    return it
