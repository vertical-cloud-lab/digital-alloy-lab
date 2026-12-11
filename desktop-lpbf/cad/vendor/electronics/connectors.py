"""Connectors, cable glands and cable ends (#352). Shell and flange sizes of D-subs follow MIL-DTL-24308 / IEC 60807
(shell size E = 9 pins, A = 15 pins, B = 25 pins); IEC 60320 C13/C14 and RJ45/USB-A plug bodies are drawn to typical molded-plug
sizes (est. where noted in catalog.py).

A plug's local frame: its mating face at z = 0, the plug body and cable going +z (the cable exits along +z at the
body's end), x along the D-sub's long axis.
"""
from __future__ import annotations

import cadquery as cq

from .geom import Item, V, box, comp, cyl, hexagon, rbox

# D-sub: (flange width, flange height, D outside width at the top, mounting-hole spacing, hood width, hood thickness,
# hood length, cable exit) by shell size. MIL-DTL-24308: E 30.81 x 12.55, 24.99 c/c; A 39.14 x 12.55, 33.32 c/c;
# B 53.04 x 12.55, 47.04 c/c.
DSUB = {
    "E": dict(fw=30.81, fh=12.55, dw=16.92, hole=24.99, hw=31.8, ht=15.4, hl=41.4, cw=20.8, n=9),    # HARTING 09670090344
    "A": dict(fw=39.14, fh=12.55, dw=25.25, hole=33.32, hw=41.0, ht=15.5, hl=42.0, n=15),
    "B": dict(fw=53.04, fh=12.55, dw=38.96, hole=47.04, hw=54.0, ht=15.4, hl=46.7, cw=31.7, n=25),   # HARTING 09670250344
}


def dsub_plug(shell="B", cable_d=8.0, exit_="straight", color="steel", hw=None):
    """A D-sub plug with a metal hood and two jack screws, mating face at z = 0; the cable leaves at z = hl. hw: a
    narrower hood than HARTING's (a slim molded hood where two plugs sit side by side)."""
    s = dict(DSUB[shell])
    if hw:
        s["hw"] = hw
    D = cq.Workplane("XY").polyline([(-s["dw"] / 2, 3.3), (s["dw"] / 2, 3.3), (s["dw"] / 2 - 1.6, -3.0),
                                     (-s["dw"] / 2 + 1.6, -3.0)]).close().extrude(6.0).val()           # the D (6 long)
    fl = box(-s["fw"] / 2, s["fw"] / 2, -s["fh"] / 2, s["fh"] / 2, 6.0, 7.0)
    hood = rbox(-s["hw"] / 2, s["hw"] / 2, -s["ht"] / 2, s["ht"] / 2, 7.0, 7.0 + s["hl"] * 0.55, r=2.0)
    taper = cq.Solid.makeLoft([cq.Wire.makePolygon([V(-s["hw"] / 2, -s["ht"] / 2, 7.0 + s["hl"] * 0.55),
                                                    V(s["hw"] / 2, -s["ht"] / 2, 7.0 + s["hl"] * 0.55),
                                                    V(s["hw"] / 2, s["ht"] / 2, 7.0 + s["hl"] * 0.55),
                                                    V(-s["hw"] / 2, s["ht"] / 2, 7.0 + s["hl"] * 0.55)], close=True),
                               cq.Wire.makePolygon([V(-s.get("cw", cable_d * 1.8) / 2, -s["ht"] / 2 + 1, 7.0 + s["hl"]),
                                                    V(s.get("cw", cable_d * 1.8) / 2, -s["ht"] / 2 + 1, 7.0 + s["hl"]),
                                                    V(s.get("cw", cable_d * 1.8) / 2, s["ht"] / 2 - 1, 7.0 + s["hl"]),
                                                    V(-s.get("cw", cable_d * 1.8) / 2, s["ht"] / 2 - 1, 7.0 + s["hl"])],
                                                   close=True)])
    screws = [cyl(2.6, (sx, 0, 7.0), "z", s["hl"] * 0.55 + 3.0) for sx in (-s["hole"] / 2, s["hole"] / 2)]
    it = Item(f"dsub_{shell}", f"D-sub {s['n']}-pin plug, metal hood")
    it.add("plug", comp([D, fl, hood, taper]), color)
    it.add("jackscrews", comp(screws), "dark")
    it.port("cable", (0, 0, 7.0 + s["hl"]), (0, 0, 1))
    it.meta.update(length=7.0 + s["hl"])
    return it


def dsub_socket_cut(shell="B"):
    """The panel cutout for a D-sub (D + 2 mounting holes), as cutters in the panel's plane (z from -10 to 10)."""
    s = DSUB[shell]
    d = box(-s["dw"] / 2 - 0.6, s["dw"] / 2 + 0.6, -4.2, 4.2, -10, 10)
    h = [cyl(1.6, (sx, 0, -10), "z", 20) for sx in (-s["hole"] / 2, s["hole"] / 2)]
    return [d] + h


def dsub_receptacle(shell="B", color="steel"):
    """A panel- or bracket-mounted D-sub receptacle seen from outside: flange + D shroud + two hex jack posts
    (z = 0 on the panel's outer face, mating direction +z)."""
    s = DSUB[shell]
    fl = box(-s["fw"] / 2, s["fw"] / 2, -s["fh"] / 2, s["fh"] / 2, 0.0, 1.0)
    D = cq.Workplane("XY").polyline([(-s["dw"] / 2 - 0.4, 3.7), (s["dw"] / 2 + 0.4, 3.7), (s["dw"] / 2 - 1.2, -3.4),
                                     (-s["dw"] / 2 + 1.2, -3.4)]).close().extrude(6.0).val().translate(V(0, 0, 1.0))
    posts = [hexagon(4.8, (sx, 0, 1.0), "z", 4.6) for sx in (-s["hole"] / 2, s["hole"] / 2)]
    it = Item(f"dsub_rcpt_{shell}", f"D-sub {s['n']}-pin receptacle")
    it.add("rcpt", comp([fl, D] + posts), color)
    it.port("mate", (0, 0, 7.0), (0, 0, 1))
    return it


def iec_c13_plug(cable_d=7.6):
    """IEC 60320 C13 straight molded plug (est. 22 x 31 face, 45 long with the strain relief); mating face z = 0."""
    body = rbox(-15.5, 15.5, -11.0, 11.0, 0.0, 30.0, r=3.0)
    relief = cq.Solid.makeCone(7.0, cable_d / 2 + 0.8, 18.0, V(0, 0, 30.0), V(0, 0, 1))
    it = Item("iec_c13", "IEC 60320 C13 plug, molded")
    it.add("plug", comp([body, relief]), "black")
    it.port("cable", (0, 0, 48.0), (0, 0, 1))
    return it


def rj45_plug(cable_d=6.0):
    """RJ45 plug with a snagless boot (est. 11.7 x 14.0 plug, 38 long with the boot)."""
    plug = box(-5.85, 5.85, -7.0, 7.0, 0.0, 22.0)
    boot = cq.Solid.makeCone(6.5, cable_d / 2 + 0.5, 16.0, V(0, 0, 22.0), V(0, 0, 1))
    it = Item("rj45", "RJ45 plug with boot")
    it.add("plug", comp([plug, boot]), "glass")
    it.port("cable", (0, 0, 38.0), (0, 0, 1))
    return it


def usb_a_plug(cable_d=4.5):
    """USB-A plug: 12.0 x 4.5 shell 12 long into an overmold 16 x 8 x 26 (est.)."""
    shell = box(-6.0, 6.0, -2.25, 2.25, 0.0, 12.0)
    mold = rbox(-8.0, 8.0, -4.0, 4.0, 12.0, 38.0, r=1.5)
    it = Item("usb_a", "USB-A plug, overmolded")
    it.add("plug", shell, "steel")
    it.add("mold", mold, "black")
    it.port("cable", (0, 0, 38.0), (0, 0, 1))
    return it


def m8_plug(cable_d=5.0, L=42.0):
    """M8 4-pin straight female cable connector: knurled nut Ø10 x 9, molded body Ø9 to L (est.)."""
    nut = cyl(5.0, (0, 0, 0), "z", 9.0)
    body = cyl(4.6, (0, 0, 9.0), "z", L - 9.0 - 8.0)
    tail = cq.Solid.makeCone(4.6, cable_d / 2 + 0.4, 8.0, V(0, 0, L - 8.0), V(0, 0, 1))
    it = Item("m8", "M8 4-pin straight female connector")
    it.add("nut", nut, "steel")
    it.add("body", comp([body, tail]), "black")
    it.port("cable", (0, 0, L), (0, 0, 1))
    return it


# Labfacility's miniature in-line socket, drawing FAR009/0313 ("Miniature In-Line Sockets", as Farnell serves it:
# https://www.farnell.com/datasheets/2646662.pdf, read 2026-12-11): 26.65 long, 16.60 x 8.0 across, the contacts 7.90
# apart, as the IM-K-M plug it takes (FAR007/0313: 16.60 x 8.00, flat pins 10.1 x 3.2 x 0.9, 7.90 apart). The sheet's
# type K number reads IM-K-LCF; the IM-K-F is taken to be the same body. Its 6.00 (a step at the mating end) and the
# cable's boot are not drawn to a number: the boot, Ø3.2 x 4.5, is the plug's (ours). Takes cable up to 4 mm.
MINI_TC = dict(L=26.65, W=16.60, T=8.0, pitch=7.90, slot=(3.8, 1.5, 10.6), boot=(1.6, 4.5))


def mini_tc_socket(color="term_green"):
    """Labfacility IM-K-F miniature in-line thermocouple socket (type K, IEC green): mating face at z = 0, the body to
    z = 26.65, x across its 16.60 (the contacts' spacing), y across its 8.0; two slots take the plug's flat pins."""
    s = MINI_TC
    body = rbox(-s["W"] / 2, s["W"] / 2, -s["T"] / 2, s["T"] / 2, 0.0, s["L"], r=1.0, edges="|Z")
    sw, st, sd = s["slot"]
    for sx in (-1, 1):
        body = body.cut(box(sx * s["pitch"] / 2 - sw / 2, sx * s["pitch"] / 2 + sw / 2, -st / 2, st / 2, -1.0, sd))
    br, bl = s["boot"]
    boot = cyl(br, (0, 0, s["L"]), "z", bl)
    it = Item("im_k_f", "Labfacility IM-K-F miniature in-line socket, type K")
    it.add("socket", comp([body, boot]), color)
    it.port("cable", (0, 0, s["L"] + bl), (0, 0, 1))
    it.meta.update(length=s["L"] + bl, source="FAR009/0313")
    return it


def cable_gland(thread="M20", clamp=(6.0, 12.0), wall_t=2.0, through=True):
    """Nylon dome-top cable gland (SKINTOP / HSK-K class): wrench hex, dome, thread stub through the wall and its
    locknut on the wall's inner face. z = 0 is the wall's outer face; the gland's outside is +z, the wall from z = 0 to
    -wall_t. through=False leaves the thread out (for a wall the model draws without its hole)."""
    # HUMMEL HSK-K / LAPP SKINTOP ST-M drawings (M16, M20; M25 est. from the series): body hex and cap nut SW, the
    # dome's height above the wall (mid of the min/max), thread length; locknut SW and height (Lapp T21). td: the
    # thread drawn 0.2 under its size, so it clears its hole
    g = dict(M16=dict(af=19.0, dome=18.5, h=23.5, tl=8.0, td=15.8, nut_af=22.0, nut_h=5.0),
             M20=dict(af=25.0, dome=24.0, h=26.5, tl=9.0, td=19.8, nut_af=27.0, nut_h=6.0),
             M25=dict(af=30.0, dome=29.0, h=29.0, tl=10.0, td=24.8, nut_af=32.0, nut_h=6.0))[thread]
    hx = comp([hexagon(g["af"], (0, 0, 0), "z", 6.0), hexagon(g["af"], (0, 0, 6.0), "z", 7.0)])   # body hex, cap nut
    dome = cq.Solid.makeCone(g["dome"] / 2, clamp[1] / 2 + 2.0, g["h"] - 13.0, V(0, 0, 13.0), V(0, 0, 1))
    tl = max(g["tl"], wall_t + 5.0)
    thr = cyl(g["td"] / 2, (0, 0, -tl), "z", tl)
    nut = hexagon(g["nut_af"], (0, 0, -wall_t - g["nut_h"]), "z", g["nut_h"])
    if not through:
        nut = nut.cut(cyl(g["td"] / 2, (0, 0, -wall_t - g["nut_h"] - 1.0), "z", g["nut_h"] + 2.0))
    it = Item(f"gland_{thread}", f"Cable gland {thread} x 1.5, nylon, clamping {clamp[0]:g}-{clamp[1]:g} mm")
    it.add("gland", comp([hx, dome, thr]) if through else comp([hx, dome]), "dark")
    it.add("locknut", nut, "dark")
    it.port("out", (0, 0, g["h"]), (0, 0, 1))
    it.port("in", (0, 0, -tl), (0, 0, -1))
    it.meta.update(hole=g["td"] + 0.5, af=g["af"], h=g["h"])
    return it
