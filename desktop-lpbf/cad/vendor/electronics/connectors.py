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
    "E": dict(fw=30.81, fh=12.55, dw=16.92, hole=24.99, hw=31.0, ht=15.5, hl=40.0, n=9),
    "A": dict(fw=39.14, fh=12.55, dw=25.25, hole=33.32, hw=41.0, ht=15.5, hl=42.0, n=15),
    "B": dict(fw=53.04, fh=12.55, dw=38.96, hole=47.04, hw=55.0, ht=15.5, hl=45.0, n=25),
}


def dsub_plug(shell="B", cable_d=8.0, exit_="straight", color="steel"):
    """A D-sub plug with a metal hood and two jack screws, mating face at z = 0; the cable leaves at z = hl."""
    s = DSUB[shell]
    D = cq.Workplane("XY").polyline([(-s["dw"] / 2, 3.3), (s["dw"] / 2, 3.3), (s["dw"] / 2 - 1.6, -3.0),
                                     (-s["dw"] / 2 + 1.6, -3.0)]).close().extrude(6.0).val()           # the D (6 long)
    fl = box(-s["fw"] / 2, s["fw"] / 2, -s["fh"] / 2, s["fh"] / 2, 6.0, 7.0)
    hood = rbox(-s["hw"] / 2, s["hw"] / 2, -s["ht"] / 2, s["ht"] / 2, 7.0, 7.0 + s["hl"] * 0.55, r=2.0)
    taper = cq.Solid.makeLoft([cq.Wire.makePolygon([V(-s["hw"] / 2, -s["ht"] / 2, 7.0 + s["hl"] * 0.55),
                                                    V(s["hw"] / 2, -s["ht"] / 2, 7.0 + s["hl"] * 0.55),
                                                    V(s["hw"] / 2, s["ht"] / 2, 7.0 + s["hl"] * 0.55),
                                                    V(-s["hw"] / 2, s["ht"] / 2, 7.0 + s["hl"] * 0.55)], close=True),
                               cq.Wire.makePolygon([V(-cable_d * 0.9, -s["ht"] / 2 + 1, 7.0 + s["hl"]),
                                                    V(cable_d * 0.9, -s["ht"] / 2 + 1, 7.0 + s["hl"]),
                                                    V(cable_d * 0.9, s["ht"] / 2 - 1, 7.0 + s["hl"]),
                                                    V(-cable_d * 0.9, s["ht"] / 2 - 1, 7.0 + s["hl"])], close=True)])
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


def cable_gland(thread="M20", clamp=(6.0, 12.0), wall_t=2.0, through=True):
    """Nylon dome-top cable gland (SKINTOP / HSK-K class): wrench hex, dome, thread stub through the wall and its
    locknut on the wall's inner face. z = 0 is the wall's outer face; the gland's outside is +z, the wall from z = 0 to
    -wall_t. through=False leaves the thread out (for a wall the model draws without its hole)."""
    g = dict(M16=dict(af=19.0, dome=18.5, h=21.0, tl=8.0, td=15.8, nut_af=19.0),     # td: the thread drawn
             M20=dict(af=24.0, dome=23.0, h=24.0, tl=9.0, td=19.8, nut_af=24.0),     # 0.2 under its size, so
             M25=dict(af=29.0, dome=28.0, h=27.0, tl=10.0, td=24.8, nut_af=30.0))[thread]  # it clears its hole
    hx = hexagon(g["af"], (0, 0, 0), "z", 6.0)
    dome = cq.Solid.makeCone(g["dome"] / 2, clamp[1] / 2 + 2.0, g["h"] - 6.0, V(0, 0, 6.0), V(0, 0, 1))
    tl = max(g["tl"], wall_t + 5.0)
    thr = cyl(g["td"] / 2, (0, 0, -tl), "z", tl)
    nut = hexagon(g["nut_af"], (0, 0, -wall_t - 4.0), "z", 4.0)
    if not through:
        nut = nut.cut(cyl(g["td"] / 2, (0, 0, -wall_t - 5.0), "z", 6.0))
    it = Item(f"gland_{thread}", f"Cable gland {thread} x 1.5, nylon, clamping {clamp[0]:g}-{clamp[1]:g} mm")
    it.add("gland", comp([hx, dome, thr]) if through else comp([hx, dome]), "dark")
    it.add("locknut", nut, "dark")
    it.port("out", (0, 0, g["h"]), (0, 0, 1))
    it.port("in", (0, 0, -tl), (0, 0, -1))
    it.meta.update(hole=g["td"] + 0.5, af=g["af"], h=g["h"])
    return it
