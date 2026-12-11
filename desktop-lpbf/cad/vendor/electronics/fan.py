"""The box fan (#352): a 119 x 119 mm axial fan with its wire guard and a bent bracket.

Local frame: the fan's axis along +z (airflow +z: it blows out of the +z face), the frame centered on x = y = 0,
the intake face at z = 0. Dimensions from catalog.SPEC["fan"] (the maker's drawing) and SPEC["fan_guard"].
"""
from __future__ import annotations

import math

import cadquery as cq

from .catalog import SPEC
from .geom import Item, V, box, comp, cyl, cut_all, rbox, tube


def fan120(spec=None):
    s = dict(SPEC["fan"]) if spec is None else spec
    a = s["frame"] / 2
    t = s["depth"]
    fl = s["flange_t"]
    # the frame: a square tube with a round venturi, and the four corner flanges at both faces
    outer = rbox(-a, a, -a, a, 0.0, t, r=s["corner_r"])
    bore = cyl(s["venturi_d"] / 2, (0, 0, -1), "z", t + 2)
    core = box(-a + fl, a - fl, -a + fl, a - fl, fl, t - fl)        # the hollow between the flanges
    frame = outer.cut(bore)
    frame = frame.cut(core.cut(cyl(s["venturi_d"] / 2 + 2.5, (0, 0, fl - 1), "z", t - 2 * fl + 2)))
    hp = s["hole_pitch"] / 2
    frame = cut_all(frame, [cyl(s["hole_d"] / 2, (x, y, -1), "z", t + 2) for x in (-hp, hp) for y in (-hp, hp)])
    # hub (motor) with the struts on the outlet side, and the impeller blades
    hub = cyl(s["hub_d"] / 2, (0, 0, 1.5), "z", t - 3.0)
    struts = []
    for k in range(s["struts"]):
        ang = math.radians(45 + k * 360 / s["struts"])
        L = s["venturi_d"] / 2 + 2.0
        struts.append(box(0, L, -1.6, 1.6, t - 4.0, t - 1.0).rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(ang)))
    blades = []
    rb0, rb1 = s["hub_d"] / 2 - 1.0, s["venturi_d"] / 2 - 1.5
    for k in range(s["blades"]):
        b = cq.Workplane("XY").polyline([(rb0, -9.0), (rb1, -16.0), (rb1, 14.0), (rb0, 8.0)]).close() \
            .extrude(1.6).val().translate(V(0, 0, t / 2 - 0.8))
        b = b.rotate(V(rb0, 0, t / 2), V(rb1, 0, t / 2), 28.0)            # blade pitch
        blades.append(b.rotate(V(0, 0, 0), V(0, 0, 1), k * 360.0 / s["blades"]))
    label = cyl(s["hub_d"] / 2 - 4.0, (0, 0, t - 1.0), "z", 0.6)
    leads = cyl(1.6, (a - fl - 4.0, -a + fl + 4.0, t - 5.0), (1, -1, 0), 9.0)
    it = Item("fan", s["pn"])
    it.add("frame", comp([frame] + struts), "fan")
    it.add("rotor", comp([hub] + blades), "dark")
    it.add("label", label, "label")
    it.add("leads", leads, "red")
    it.port("leads", (a, -a, t - 5.0), (1, -1, 0))
    it.meta.update(frame=s["frame"], depth=t, hole_pitch=s["hole_pitch"])
    from .vendor_cad import swap                                              # noqa: PLC0415
    return swap(it, "fan")


def fan_guard(spec=None, z0=0.0, face=-1):
    """A wire finger guard on the fan's intake (face -1: z < z0) or outlet (+1) face: concentric rings, 4 spokes,
    4 corner tabs on the hole pitch."""
    s = dict(SPEC["fan_guard"]) if spec is None else spec
    wd = s["wire_d"]
    rings = []
    for r in s["rings"]:
        rings.append(tube(r + wd / 2, r - wd / 2, (0, 0, z0 + face * (s["height"] - wd) - (wd if face < 0 else 0)),
                          "z", wd))
    spokes = []
    for k in range(4):
        sp = box(0, s["rings"][-1] + 6.0, -wd / 2, wd / 2, 0, wd).rotate(V(0, 0, 0), V(0, 0, 1), 45 + 90 * k)
        spokes.append(sp.translate(V(0, 0, z0 + face * (s["height"] - wd) - (wd if face < 0 else 0))))
    hp = s["hole_pitch"] / 2
    tabs = []
    for x in (-hp, hp):
        for y in (-hp, hp):
            tabs.append(tube(4.0, s["hole_d"] / 2, (x, y, z0 - (wd if face < 0 else 0)), "z", wd))
    it = Item("fan_guard", s["pn"])
    it.add("guard", comp(rings + spokes + tabs), "steel")
    return it


def fan_bracket(frame=119.0, hole_pitch=105.0, stand_off=25.0, t=2.0, wall_holes=True):
    """A bent 2 mm aluminum bracket (this model): a 130 x 130 plate on the fan's outlet face, with a Ø112 hole, its
    two legs bent back to stand the fan `stand_off` off a wall (the airflow then fans out over the wall)."""
    a = frame / 2 + 5.5
    plate = box(-a, a, -a, a, 0, t).cut(cyl(56.0, (0, 0, -1), "z", t + 2))
    hp = hole_pitch / 2
    plate = cut_all(plate, [cyl(2.2, (x, y, -1), "z", t + 2) for x in (-hp, hp) for y in (-hp, hp)])
    legs = [box(-a, -a + t, -a, a, t, t + stand_off), box(a - t, a, -a, a, t, t + stand_off)]
    feet = [box(-a - 18.0, -a + t, -a, a, t + stand_off - t, t + stand_off),
            box(a - t, a + 18.0, -a, a, t + stand_off - t, t + stand_off)]
    it = Item("fan_bracket", "Fan bracket, 2 mm 5052 bent (this model)")
    it.add("bracket", comp([plate] + legs + feet), "alu")
    return it
