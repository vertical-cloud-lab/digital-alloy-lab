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
    if s.get("exhaust"):
        ex0, ex1, ez0, ez1 = s["exhaust"]
        it.add("exhaust", box(ex0, ex1, D - 0.6, D - 0.1, ez0, ez1), "dark")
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
    fingers = box(0.0, 1.6, t + s["pcie_y"][0], t + s["pcie_y"][1], -s.get("finger_d", 8.0), 0.0)
    chips = [box(1.6, 1.6 + h, t + y - w / 2, t + y + w / 2, z - d / 2, z + d / 2) for y, z, w, d, h in s.get("chips", ())]
    hbr = s["bracket"][0]
    xc = 6.21
    bracket = box(-3.0, 15.42, 0.0, t, -4.0, hbr)
    tab = box(-3.0, 15.42, t, t + 11.43, hbr - 1.0, hbr)          # the 21.59 x 11.43 flange, bent in at the top
    headers = [box(1.6, 1.6 + 8.5, t + x0, t + x1, z0, z1) for (x0, x1, z0, z1) in s.get("headers", ())]
    it = Item(key, s["pn"])
    it.add("board", comp([pcb, fingers]), "pcb_blue")
    if headers:
        it.add("headers", comp(headers), "black")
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
    """The Pi 5 with the MCC 128 and the MCC 134 stacked on it (mcc_hat.py), on a Winford DINP07-PI01M plate (rail
    frame). The FR4 plate (69.6 x 85.85 x 3.23) stands square to the panel on its steel DIN clip, so the boards are
    parallel to the plate and the HATs stack along the rail (the maker's drawing). The Pi's USB and Ethernet edge
    faces out of the cabinet's panel (+z), where its cables plug in.

    The stack (#363, wave 2): each HAT on a Samtec SSQ-120-03-T-D receptacle with extended leads and four M2.5 x 11
    standoffs (MCC's install page; the 11 follows from the parts, mcc_hat.stack_heights()). The MCC 128 is at address
    0 next to the Pi and the MCC 134 at address 1 on top, its A0 shunt in: MCC asks for the MCC 134 farthest from the
    Pi, whose heat would upset its cold-junction sensing. The boards' frames are right-handed: the Pi's component side
    faces +x, its 85 edge runs +z to the USB end, so its 56 edge runs -y (Pi y = 0 at node y 28)."""
    from . import mcc_hat as MH                                # noqa: PLC0415
    from .vendor_cad import swap                               # noqa: PLC0415
    s = dict(SPEC[key])
    pw, ph, pt = s["carrier"]                                  # 69.6 along the panel (y), 85.85 out (z), 3.23 thick
    cw, cy, cz = s["clip"]
    z0 = RAIL_H
    zc = z0 + 9.8                                              # the clip's height above the rail (est.)
    clip = din_profile_body(cw, [(-cy / 2 - 9.0, z0), (cy / 2 + 9.0, z0), (cy / 2 + 9.0, zc), (-cy / 2 - 9.0, zc)],
                            "steel")
    plate = box(cw / 2 - pt / 2, cw / 2 + pt / 2, -pw / 2, pw / 2, zc, zc + ph)
    xp = cw / 2 + pt / 2 + 10.0                                # the Pi's PCB on 10 mm nylon standoffs
    pi_z0 = zc + 0.43                                          # the Pi's 85 along z (holes 3.5 in)
    Y0 = 28.0                                                  # node y of the Pi's (and the HATs') y = 0 edge
    pt_pi = 1.3
    top = xp + pt_pi                                           # the Pi's component face
    boards = [box(xp, top, Y0 - 56.0, Y0, pi_z0, pi_z0 + 85.0)]
    parts = []
    for (y0, y1, h) in s["pi_edge"]:                           # RJ45 and the two USB stacks on the outer (85) edge
        parts.append(box(top, top + h, Y0 - y1, Y0 - y0, pi_z0 + 85.0 - 21.0, pi_z0 + 88.0))
    stand = [cyl(1.5, (cw / 2 + pt / 2, Y0 - y, pi_z0 + z), "x", 10.0) for y in (3.5, 52.5) for z in (3.5, 61.5)]
    it = Item(key, s["pn"])

    def put(item, x_bottom):                                   # HAT frame -> node frame, its z = 0 at x_bottom
        return item.placed((x_bottom, Y0, pi_z0), (0, 0, 1), (1, 0, 0))

    def add(item, prefix):
        for sfx, shp, col in item.bodies:
            it.add(f"{prefix} {sfx}", shp, col)

    H = MH.stack_heights()
    hdr = MH.HEADER40                                          # the Pi's 2x20 header, under the HATs' header holes
    pins = [box(hdr["pin1_x"] + 2.54 * j - 0.32, hdr["pin1_x"] + 2.54 * j + 0.32, r - 0.32, r + 0.32,
                0.0, MH.PI_HEADER["top"]) for r in hdr["row_y"] for j in range(20)]
    gpio = Item("pi_gpio", "Pi 5 GPIO header")
    gpio.add("base", box(hdr["pin1_x"] - 1.27, hdr["pin1_x"] + 19 * 2.54 + 1.27, hdr["row_y"][0] - 1.27,
                         hdr["row_y"][1] + 1.27, 0.0, MH.PI_HEADER["base"]), "black")
    gpio.add("pins", comp(pins), "brass")
    add(put(gpio, top), "Pi 5 GPIO header")
    hats = s["hats"]                                           # (catalog key, address-jumper rows), the Pi first
    for k, (hk, jump) in enumerate(hats):
        hat = MH.mcc_hat(hk, jumpers=jump)
        if hk == "mcc134":
            hat = swap(hat, "mcc134")                          # Digilent's STEP when it is cached (grade A)
        add(put(hat, top + H["hat"][k]), MH.BOARDS[hk]["name"])
        add(put(MH.ssq_receptacle(), top + H["ssq"][k][0]), f"SSQ-120-03-T-D under the {MH.BOARDS[hk]['name']}")
        base = top if k == 0 else top + H["hat"][k - 1] + MH.T_PCB
        so = [MH.standoff().moved(cq.Location(cq.Vector(x, y, 0))) for x, y in MH.HOLES]
        for shp in so:
            it.add(f"standoffs under the {MH.BOARDS[hk]['name']}", put_shape(shp, base, Y0, pi_z0), "steel")
        it.port(f"{hk}_terminals", put(hat, top + H["hat"][k]).ports["terminal_0"][0],
                put(hat, top + H["hat"][k]).ports["terminal_0"][1])
    last = top + H["hat"][len(hats) - 1] + MH.T_PCB
    heads = [cyl(2.25, (last, Y0 - y, pi_z0 + x), "x", 1.75) for x, y in MH.HOLES]   # M2.5 pan heads (est.)
    it.add("carrier", comp([plate]), "pcb_green")
    it.add("clip", clip, "steel")
    it.add("boards", comp(boards), "pcb")
    it.add("connectors", comp(parts + stand + heads), "steel")
    xmax = it.shape().BoundingBox().xmax
    w = max(xp + 1.3 + 2 * 12.6 + 12.0, xmax + 2.0)          # the rail pitch the layout had (62.6): kept, the
    it.port("ethernet", (top + 8.0, Y0 - 10.25, pi_z0 + 88.0 + 20.0), (0, 0, 1))   # stack fits inside it
    it.meta.update(w=w, H=pw, D=zc + ph - z0, stack=H)
    return it


def put_shape(shp, x_bottom, y0, z0):
    """A shape in the HAT frame -> the Pi node's frame (see pi_node)."""
    return shp.moved(cq.Location(cq.Plane(origin=cq.Vector(x_bottom, y0, z0), xDir=cq.Vector(0, 0, 1),
                                          normal=cq.Vector(1, 0, 0))))


def din_board(key):
    """A board on the rail: in its own DIN case (s["case"], the eletechsup module: case, terminal rows on its ends);
    a USB dongle on a printed carrier (s["dongle"], the Waveshare RS485 adapter, USB plug up, terminals down); or a
    bare PCB on a carrier plate (the ULN2803A relay-interface board: est., no maker drawing found)."""
    s = dict(SPEC[key])
    z0 = RAIL_H
    it = Item(key, s["pn"])
    if "case" in s:
        cw, ch, cd = s["case"]
        case = din_profile_body(cw, [(-ch / 2, z0), (ch / 2, z0), (ch / 2, z0 + cd - 12.0), (ch / 2 - 12.0, z0 + cd),
                                     (-ch / 2 + 12.0, z0 + cd), (-ch / 2, z0 + cd - 12.0)], "light_gray")
        terms = [box(cw / 2 - n * p / 2, cw / 2 + n * p / 2, y - 5.0, y + 5.0, z0 + cd - 22.0, z0 + cd - 8.0)
                 for (y, n, p) in s["terms"]]
        it.add("case", case, "light_gray")
        it.add("terminals", comp(terms), "term")
        it.meta.update(w=cw, H=ch, D=cd)
        return it
    cw, ch, ct = s["carrier"]
    carrier = box(0, cw, -ch / 2, ch / 2, z0, z0 + ct)
    clip = din_profile_body(cw, [(-20.0, z0 - 0.01), (20.0, z0 - 0.01), (20.0, z0 + 0.01), (-20.0, z0 + 0.01)], "dark")
    if "dongle" in s:
        dw, dl, dh = s["dongle"]
        tw, tp, th = s["tb"]
        y0 = -dl / 2
        dongle = box(cw / 2 - dw / 2, cw / 2 + dw / 2, y0, y0 + dl, z0 + ct, z0 + ct + dh)
        tb = box(cw / 2 - tw / 2, cw / 2 + tw / 2, y0 - tp, y0, z0 + ct + 1.5, z0 + ct + 1.5 + th)
        plug = box(cw / 2 - 6.0, cw / 2 + 6.0, y0 + dl, y0 + dl + s["plug"], z0 + ct + 3.0, z0 + ct + 7.5)
        it.add("carrier", comp([carrier]), "dark")
        it.add("dongle", dongle, "dark")
        it.add("terminals", tb, "term_green")
        it.add("usb", plug, "steel")
        it.port("usb", (cw / 2, y0 + dl + s["plug"] + 5.0, z0 + ct + 5.25), (0, 1, 0))
        it.meta.update(w=cw, H=ch, D=ct + dh)
        return it
    sz = z0 + ct + s["standoff"]
    bw, bh = s["board"]
    board = box((cw - bw) / 2, (cw + bw) / 2, -bh / 2, bh / 2, sz, sz + 1.6)
    terms = []
    for (y, n, pitch) in s["terms"]:
        L = n * pitch
        terms.append(box(cw / 2 - L / 2, cw / 2 + L / 2, y - 4.0, y + 4.0, sz + 1.6, sz + 1.6 + 10.0))
    chips = [box(cw / 2 + x - 3.5, cw / 2 + x + 3.5, y - 5.0, y + 5.0, sz + 1.6, sz + 1.6 + 3.0)
             for x, y in s.get("chips", ())]
    it.add("carrier", carrier, "dark")
    it.add("board", board, "pcb")
    it.add("terminals", comp(terms + chips), "term")
    it.meta.update(w=cw, H=ch, D=sz + 12.0 - z0)
    return it
