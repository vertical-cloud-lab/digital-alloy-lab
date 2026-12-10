"""Panel-mounted devices (#352): 22 mm operator devices (E-stop, key switch, push buttons, pilot lights), the 1/16 DIN
PID controllers and the limit controller on the cabinet door, and the stack light on the frame.

Local frame of a panel device: the panel's outer face at z = 0, the operator side +z, the body behind the panel -z,
the device centered on x = y = 0 (a 1/16 DIN controller: its bezel centered). Numbers from catalog.SPEC.
"""
from __future__ import annotations

import cadquery as cq

from .catalog import SPEC
from .geom import Item, V, box, comp, cyl, cut_all, rbox, tube


def _contact_blocks(n, depth, w=10.0, h=26.0, z0=-8.0, color="white"):
    """n contact blocks stacked behind a 22 mm operator (est. block size where the data sheet gives only the depth)."""
    blocks = []
    for k in range(n):
        x = (k - (n - 1) / 2) * (w + 0.5)
        blocks.append(box(x - w / 2, x + w / 2, -h / 2, h / 2, z0 - depth, z0))
    return blocks


def estop(spec=None):
    s = dict(SPEC["estop"]) if spec is None else spec
    ring = cyl(s["bezel_d"] / 2, (0, 0, 0), "z", s["bezel_h"])
    stem = cyl(s["stem_d"] / 2, (0, 0, s["bezel_h"]), "z", s["head_z"] - s["bezel_h"])
    head = cq.Solid.makeSphere(s["head_d"] / 2, V(0, 0, s["head_z"] - s["head_d"] * 0.38), V(0, 0, 1), 0, 90, 360) \
        .cut(box(-50, 50, -50, 50, -200, s["head_z"] - s["head_h"])).intersect(cyl(s["head_d"] / 2, (0, 0, 0), "z", 200))
    head = head.fuse(cyl(s["head_d"] / 2, (0, 0, s["head_z"] - s["head_h"]), "z", s["head_h"] * 0.45))
    body = cyl(s["body_d"] / 2, (0, 0, -s["nut_t"] - 4.0), "z", s["nut_t"] + 4.0)
    blocks = _contact_blocks(s["blocks"], s["depth"] - s["nut_t"] - 4.0, z0=-s["nut_t"] - 4.0)
    it = Item("estop", s["pn"])
    it.add("head", head, "red")
    it.add("bezel", comp([ring, stem]), "yellow" if s.get("yellow_ring") else "dark")
    it.add("body", comp([body] + blocks), "dark")
    it.port("wires", (0, 0, -s["depth"] - 5.0), (0, 0, -1))
    it.meta.update(hole=22.3, front=s["head_z"], depth=s["depth"])
    return it


def key_switch(spec=None):
    s = dict(SPEC["key_switch"]) if spec is None else spec
    bezel = cyl(s["bezel_d"] / 2, (0, 0, 0), "z", s["bezel_h"])
    cyl_ = cyl(s["cyl_d"] / 2, (0, 0, s["bezel_h"]), "z", s["front_h"] - s["bezel_h"])
    key = box(-1.2, 1.2, -9.0, 9.0, s["front_h"], s["front_h"] + 22.0).fuse(
        cyl(11.0, (0, 0, s["front_h"] + 22.0), "y", 2.4).translate(V(0, -1.2, 0)).rotate(V(0, 0, 0), V(0, 0, 1), 0)
        .intersect(box(-12, 12, -1.2, 1.2, s["front_h"] + 10.0, s["front_h"] + 40.0)))
    body = cyl(s["body_d"] / 2, (0, 0, -8.0), "z", 8.0)
    blocks = _contact_blocks(s["blocks"], s["depth"] - 8.0, z0=-8.0)
    it = Item("key_switch", s["pn"])
    it.add("bezel", comp([bezel, cyl_]), "steel")
    it.add("key", key, "brass")
    it.add("body", comp([body] + blocks), "dark")
    it.port("wires", (0, 0, -s["depth"] - 5.0), (0, 0, -1))
    it.meta.update(hole=22.3, front=s["front_h"] + 40.0, depth=s["depth"])
    return it


def push_button(color, spec=None):
    s = dict(SPEC["push_button"]) if spec is None else spec
    bezel = tube(s["bezel_d"] / 2, s["btn_d"] / 2 + 0.3, (0, 0, 0), "z", s["bezel_h"])
    btn = cyl(s["btn_d"] / 2, (0, 0, 0.5), "z", s["bezel_h"] - 0.5 + s["btn_proud"])
    body = cyl(s["body_d"] / 2, (0, 0, -8.0), "z", 8.0)
    blocks = _contact_blocks(1, s["depth"] - 8.0, z0=-8.0)
    it = Item(f"button_{color}", f"{s['pn']} ({color})")
    it.add("bezel", bezel, "steel" if s.get("metal") else "dark")
    it.add("button", btn, color)
    it.add("body", comp([body] + blocks), "dark")
    it.port("wires", (0, 0, -s["depth"] - 5.0), (0, 0, -1))
    it.meta.update(hole=22.3, front=s["bezel_h"] + s["btn_proud"], depth=s["depth"])
    return it


def pilot_light(color, spec=None):
    s = dict(SPEC["pilot_light"]) if spec is None else spec
    bezel = tube(s["bezel_d"] / 2, s["lens_d"] / 2, (0, 0, 0), "z", s["bezel_h"])
    lens = cyl(s["lens_d"] / 2, (0, 0, 0.3), "z", s["bezel_h"] + s["lens_proud"] - 0.3)
    body = cyl(s["body_d"] / 2, (0, 0, -s["depth"]), "z", s["depth"])
    it = Item(f"lamp_{color}", f"{s['pn']} ({color})")
    it.add("bezel", bezel, "dark")
    it.add("lens", lens, color)
    it.add("body", body, "dark")
    it.port("wires", (0, 0, -s["depth"] - 5.0), (0, 0, -1))
    return it


def din_1_16_controller(spec=None, key="solo"):
    """A 1/16 DIN (48 x 48) controller: bezel with its display window and keys in front of the panel, the housing
    behind it through a 45 x 45 cutout, its mounting bracket, and the rear terminal block."""
    s = dict(SPEC[key]) if spec is None else spec
    fw, fh = s["front"]
    bz = rbox(-fw / 2, fw / 2, -fh / 2, fh / 2, 0.0, s["bezel_t"], r=1.5)
    disp = box(-fw / 2 + 4.0, fw / 2 - 4.0, fh / 2 - 4.0 - s["display_h"], fh / 2 - 4.0, s["bezel_t"] - 0.4,
               s["bezel_t"] + 0.1)
    keys = [box(x - 3.5, x + 3.5, -fh / 2 + 4.0, -fh / 2 + 9.0, s["bezel_t"], s["bezel_t"] + 1.0)
            for x in s.get("keys_x", (-15.0, -5.0, 5.0, 15.0))]
    cw, ch = s["case"]
    case = box(-cw / 2, cw / 2, -ch / 2, ch / 2, -s["depth"], 0.0)
    bracket = [box(-cw / 2 - 2.0, -cw / 2, -10.0, 10.0, -s["depth"] * 0.55, -2.0),     # behind a panel up to 2 mm
               box(cw / 2, cw / 2 + 2.0, -10.0, 10.0, -s["depth"] * 0.55, -2.0)]
    tb = box(-cw / 2 + 1.0, cw / 2 - 1.0, -ch / 2 + 1.0, ch / 2 - 1.0, -s["depth"] - s["tb_d"], -s["depth"])
    it = Item(key, s["pn"])
    it.add("bezel", comp([bz] + keys), "black")
    it.add("display", disp, s.get("display_color", "red"))
    it.add("case", comp([case] + bracket), "dark")
    it.add("terminals", tb, "term")
    it.port("wires", (0, 0, -s["depth"] - s["tb_d"] - 5.0), (0, 0, -1))
    it.meta.update(cutout=s["cutout"], depth=s["depth"] + s["tb_d"])
    return it


def stack_light(spec=None, tiers=("red", "amber", "green")):
    """A modular stack light on a pole: base (with its fixing), pole, LED tiers bottom-up as `tiers` reversed (the
    first one on top), cap. Local frame: the mounting surface at z = 0, the light up +z."""
    s = dict(SPEC["stack_light"]) if spec is None else spec
    base = cyl(s["base_d"] / 2, (0, 0, 0), "z", s["base_h"])
    pole = cyl(s["pole_d"] / 2, (0, 0, s["base_h"]), "z", s["pole_l"])
    z = s["base_h"] + s["pole_l"]
    body = [cyl(s["d"] / 2, (0, 0, z), "z", s["body_h"])]
    z += s["body_h"]
    lens = []
    for c in reversed(tiers):
        lens.append((cyl(s["d"] / 2, (0, 0, z), "z", s["tier_h"]), c))
        z += s["tier_h"]
    cap = cyl(s["d"] / 2, (0, 0, z), "z", s["cap_h"])
    it = Item("stack_light", s["pn"])
    it.add("base", comp([base, pole] + body), "dark")
    for k, (sh, c) in enumerate(lens):
        it.add(f"tier{k}", sh, c)
    it.add("cap", cap, "dark")
    it.port("cable", (s["base_d"] / 2 + 3.0, 0, s["base_h"] / 2), (1, 0, 0))
    it.meta.update(height=z + s["cap_h"])
    return it
