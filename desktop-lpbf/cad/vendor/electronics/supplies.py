"""Power supplies (#352): Mean Well's enclosed supplies (HRP-600-24, LRS-350-24) on the panel, the DIN-rail ones
(SDR-240-24, HDR-150-15, HDR-60-5, DDR-15G-12) and Zaber's PS14S-48V37 desktop supply.

Enclosed supply local frame: lying on its mounting (bottom) face at z = 0, length along x with the terminal block at
the x = 0 end, width along y from 0, height z. DIN supply: the din.py rail frame (x along the rail, y up the panel, z
out of the panel, the rail's top at z = 7.5). Numbers from catalog.SPEC (the makers' drawings).
"""
from __future__ import annotations

import cadquery as cq

from .catalog import SPEC
from .din import RAIL_H, din_profile_body
from .geom import Item, V, box, comp, cyl, cut_all, rbox, slot_row


def enclosed_supply(key):
    """An enclosed supply (U chassis and cover). HRP-600 style (s["blocks"]): the AC block out through the fan-end
    wall, the DC block out of the open output end, the fan behind its guard on the fan end, the exhaust slots in the
    output-end cover wall. LRS style (s["term"]): one block in the open end under the cover's edge, screws up, and the
    fan under a grille in the cover. M4 holes in the bottom and sides as the drawing gives them."""
    from .vendor_cad import swap                                              # noqa: PLC0415
    s = dict(SPEC[key])
    L, W, H = s["L"], s["W"], s["H"]
    case = box(0, L, 0, W, 0, H)
    cuts, blocks, screws, dark = [], [], [], []
    for (name, (x0, x1, y0, y1, z0, z1), face, ys, zs, sd) in s.get("blocks", ()):
        cuts.append(box(max(x0, -1.0) if face < 0 else x0 - 0.5, min(x1, L + 1.0) + (0.5 if face < 0 else 1.0),
                        y0 - 0.5, y1 + 0.5, z0 - 0.5, z1 + 0.5))
        blocks.append(box(x0, x1, y0, y1, z0, z1))
        xh = x0 if face < 0 else x1
        for y in ys:                                                          # screw heads facing out of the end
            screws.append(cyl(sd / 2, (xh + (2.5 if face < 0 else -2.5), y, zs), "x", 2.0))
    tp = s.get("term")
    if tp:
        cuts.append(box(-0.1, tp["depth"], tp["y0"], tp["y0"] + tp["n"] * tp["pitch"], tp["z0"], H + 0.1))
        blocks.append(box(2.5, tp["depth"] + 2.0, tp["y0"] + 0.3, tp["y0"] + tp["n"] * tp["pitch"] - 0.3, tp["z0"],
                          tp["z0"] + tp["h"]))
        screws += [cyl(tp["screw_d"] / 2, (tp["depth"] * 0.5, tp["y0"] + (k + 0.5) * tp["pitch"], tp["z0"] + tp["h"]),
                       "z", 1.5) for k in range(tp["n"])]
    if s.get("exhaust"):                                                      # obround slots in the output-end wall
        n, pitch, y0, w, h, zc = s["exhaust"]
        cuts += [rbox(L - 6.0, L + 0.1, y0 + k * pitch - w / 2, y0 + k * pitch + w / 2, zc - h / 2, zc + h / 2,
                      r=w / 2 - 0.01, edges="|X") for k in range(n)]
    if s.get("fan_end"):                                                      # intake guard on the fan end
        y0, y1, z0, z1 = s["fan_end"]
        dark.append(box(-2.4, -0.4, y0, y1, z0, z1).cut(cyl((y1 - y0) / 2 - 3.0, (-3.0, (y0 + y1) / 2, (z0 + z1) / 2),
                                                             "x", 4.0)))
        dark.append(cyl(25.0, (0.0, (y0 + y1) / 2, (z0 + z1) / 2), "x", 0.6))
    for (hx, hy) in s.get("holes_bottom", ()):
        cuts.append(cyl(s["hole_d"] / 2, (hx, hy, -0.1), "z", 6.0))
    for (hx, hz) in s.get("holes_side", ()):
        cuts += [cyl(s["hole_d"] / 2, (hx, -0.1, hz), "y", 4.0), cyl(s["hole_d"] / 2, (hx, W - 3.9, hz), "y", 4.0)]
    case = cut_all(case, cuts)
    it = Item(key, s["pn"])
    it.add("case", case, s.get("color", "mw"))
    it.add("terminals", comp(blocks), "black")
    it.add("screws", comp(screws), "steel")
    if s.get("fan"):
        fx, fy, fd, _ = s["fan"]
        dark.append(cyl(fd / 2, (fx, fy, H - 0.6), "z", 0.8))
    if dark:
        it.add("fan", comp(dark), "black")
    if s.get("label"):
        lx0, lx1, ly0, ly1 = s["label"]
        it.add("label", box(lx0, lx1, ly0, ly1, H, H + 0.2), "label")
    if s.get("blocks"):
        (_, ab, _, ays, azs, _), (_, db, _, dys, dzs, _) = s["blocks"]
        it.port("ac", (ab[0] - 15.0, sum(ays) / len(ays), azs), (-1, 0, 0))
        it.port("dc", (db[1] + 15.0, sum(dys) / len(dys), dzs), (1, 0, 0))
    else:
        it.port("ac", (-15.0, tp["y0"] + 1.5 * tp["pitch"], tp["z0"] + tp["h"] / 2), (-1, 0, 0))
        it.port("dc", (-15.0, tp["y0"] + 6.5 * tp["pitch"], tp["z0"] + tp["h"] / 2), (-1, 0, 0))
    it.port("terminals", it.ports["ac"][0], it.ports["ac"][1])
    it.meta.update(L=L, W=W, H=H)
    return swap(it, key)


def din_supply(key):
    """A DIN-rail supply drawn from its side profile s["profile"] [(y, z)] (z from the panel; SDR-240: the bowed front),
    its rail bracket behind the case, the input block at the bottom and the output block at the top (wire windows in
    the bottom and top faces, screws reached from the front), the DC OK LED and the label."""
    from .din import _clip_recess                                             # noqa: PLC0415
    from .vendor_cad import swap                                              # noqa: PLC0415
    s = dict(SPEC[key])
    w = s["W"]
    body = din_profile_body(w, s["profile"], s.get("color", "mw"))
    cuts, screws = [], []
    for (n, pitch, x0, ys, zt, (wx0, wx1, wz0, wz1), side) in s["terms"]:
        yf = s["profile"][0][0] if side < 0 else s["profile"][1][0]
        cuts.append(box(wx0, wx1, yf - 14.0 if side > 0 else yf - 0.1, yf + 0.1 if side > 0 else yf + 14.0, wz0, wz1))
        for k in range(n):
            cx = x0 + k * pitch
            cuts.append(cyl(2.4, (cx, ys, zt - 12.0), "z", 20.0))           # the screwdriver hole from the front
            screws.append(cyl(2.0, (cx, ys, zt - 12.0), "z", 2.0))
    body = cut_all(body, cuts)
    it = Item(key, s["pn"])
    it.add("case", body, s.get("color", "mw"))
    if s.get("bracket"):
        x0, x1, y0, y1, z0, z1 = s["bracket"]
        it.add("bracket", box(x0, x1, y0, y1, z0, z1).cut(_clip_recess(w)), "dark")
    it.add("screws", comp(screws), "steel")
    if s.get("label"):
        x0, x1, y0, y1 = s["label"]
        zf = max(z for _, z in s["profile"])
        it.add("label", box(x0, x1, y0, y1, zf - 3.5, zf - 3.2), "label")
    if s.get("led"):
        x0, x1, y0, y1, zf = s["led"]
        it.add("led", box(x0, x1, y0, y1, zf - 1.0, zf), "green")
    ti, to = s["terms"][0], s["terms"][-1]
    it.port("in", (ti[2] + (ti[0] - 1) * ti[1] / 2, s["profile"][0][0] - 10.0, (ti[5][2] + ti[5][3]) / 2), (0, -1, 0))
    it.port("out", (to[2] + (to[0] - 1) * to[1] / 2, s["profile"][1][0] + 10.0, (to[5][2] + to[5][3]) / 2), (0, 1, 0))
    it.meta.update(w=w)
    return swap(it, key)


def desktop_brick(key):
    """The Zaber PS14S-48V37 (EDAC EA1170 housing, catalog.SPEC["ps14s"]): the body on its four feet, the top's three
    jogging grooves, the LED, the parting line, the C14 end's recess and inlet with the AC cord's C13 plug in it, the
    ribbed DC boot and a stub of its cable. Frame: x from the C14 end, y from the LED's long edge, z up from the feet's
    undersides. Ports: "ac" (the C13 plug's cable end, -x) and "dc" (the DC cable stub's end, +x)."""
    from shapely.geometry import LineString                                  # noqa: PLC0415
    from .connectors import iec_c13_plug                                      # noqa: PLC0415
    s = SPEC[key]
    L, W, H = s["L"], s["W"], s["H"]
    fd, fh, fx, fy = s["feet"]
    z0 = fh                                                                   # the body sits on its feet
    w = cq.Workplane("XY").box(L, W, H, centered=False)
    try:
        w = w.edges("|Z").fillet(s["r_corner"]).faces(">Z or <Z").edges().fillet(s["r_edge"])
    except Exception:                                                         # noqa: BLE001
        w = cq.Workplane("XY").box(L, W, H, centered=False).edges("|X").fillet(s["r_edge"])
    body = w.val().translate(V(0, 0, z0))
    cuts = []
    gw, gd = s["groove"]
    for path in s["grooves"]:                                                 # the top's grooves
        band = LineString(path).buffer(gw / 2, cap_style=2, join_style=2)
        cuts.append(cq.Workplane("XY").polyline(list(band.exterior.coords)[:-1]).close().extrude(gd + 1.0).val()
                    .translate(V(0, 0, z0 + H - gd)))
    lx, ly, lw, ll = s["led"]                                                 # the LED's window
    cuts.append(box(lx - lw / 2, lx + lw / 2, ly - ll / 2, ly + ll / 2, z0 + H - 0.6, z0 + H + 1.0))
    zm = z0 + H / 2                                                           # the parting line, 0.5 x 0.5
    ring = box(-1, L + 1, -1, W + 1, zm - 0.25, zm + 0.25).cut(box(0.5, L - 0.5, 0.5, W - 0.5, zm - 1, zm + 1))
    cuts.append(ring)
    rw, rh, fw_, fh_, rd = s["recess"]                                        # the C14 end's recess and the inlet
    yc = W / 2
    cuts.append(box(-1.0, rd, yc - rw / 2, yc + rw / 2, zm - rh / 2, zm + rh / 2))
    cw, ch, cdp = s["c14"]
    cav = cq.Workplane("YZ").polyline([(-cw / 2, -ch / 2), (cw / 2, -ch / 2), (cw / 2, ch / 2 - 4.0),
                                       (cw / 2 - 4.0, ch / 2), (-cw / 2 + 4.0, ch / 2), (-cw / 2, ch / 2 - 4.0)]
                                      ).close().extrude(cdp).val().translate(V(rd - 0.01, yc, zm))
    cuts.append(cav)
    lbl_l, lbl_w, lbl_d = s["label"]                                          # the label's recess underneath
    cuts.append(box(L / 2 - lbl_l / 2, L / 2 + lbl_l / 2, yc - lbl_w / 2, yc + lbl_w / 2, z0 - 1.0, z0 + lbl_d))
    for c in cuts:                                                            # one by one: the ring crosses the recess
        body = body.cut(c)
    pe = rd + cdp - 0.05                                                      # the pins stand off the cavity's back
    pins = [box(pe - 8.0, pe, yc + dy - 1.0, yc + dy + 1.0, zm + dz - 2.0, zm + dz + 2.0)
            for dy, dz in ((-7.0, -2.0), (7.0, -2.0))] + [box(pe - 8.0, pe, yc - 1.0, yc + 1.0, zm + 2.0, zm + 6.0)]
    feet = [cyl(fd / 2, (x, y, 0.0), "z", fh) for x in (fx, L - fx) for y in (fy, W - fy)]
    label = box(L / 2 - lbl_l / 2 + 0.5, L / 2 + lbl_l / 2 - 0.5, yc - lbl_w / 2 + 0.5, yc + lbl_w / 2 - 0.5, z0 - 0.0,
                z0 + lbl_d)
    led = box(lx - lw / 2 + 0.1, lx + lw / 2 - 0.1, ly - ll / 2 + 0.1, ly + ll / 2 - 0.1, z0 + H - 0.6, z0 + H - 0.2)
    by, bd0, bd1, bl, nr = s["boot"]                                          # the ribbed boot, then the cable
    boot = []
    for k in range(nr):
        x0 = L + k * bl / nr
        r0 = bd0 / 2 - (bd0 - bd1) / 2 * k / nr
        boot.append(cyl(r0, (x0, by, zm), "x", bl / nr * 0.6))
        boot.append(cyl(r0 - 1.0, (x0 + bl / nr * 0.6 - 0.01, by, zm), "x", bl / nr * 0.4 + 0.02))
    cable = cyl(s["cable_d"] / 2, (L + bl - 0.01, by, zm), "x", s["cable_stub"])
    plug = iec_c13_plug(cable_d=7.6).placed((rd, yc, zm), (0, 1, 0), (-1, 0, 0))
    it = Item(key, s["pn"])
    it.add("body", body, "#34373b")                                         # Zaber's photo: charcoal
    it.add("feet", comp(feet), "dark")
    it.add("label", label, "label")
    it.add("LED", led, "green")
    it.add("C14 inlet pins", comp(pins), "brass")
    it.add("DC boot and cable", comp(boot + [cable]), "black")
    for nm, sh, col in plug.bodies:
        it.add("AC cord's C13 plug", sh, col)
    it.port("ac", plug.ports["cable"][0], plug.ports["cable"][1])
    it.port("dc", (L + bl + s["cable_stub"], by, zm), (1, 0, 0))
    it.meta.update(L=L, W=W, H=H + fh, grade="B",
                   threads="none: a sealed case; the AC side is an IEC C14 inlet, the DC side a fixed cord")
    return it


