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
    """A DIN panel controller (SOLO 48 x 48, CN708 75 x 34): its gasket plate on the panel's front face (z 0), the
    bezel with its display window and keys in front of it, the housing behind the panel through its cutout, the two
    mounting brackets, the rear terminals inside the housing's depth. The SOLO is the maker's STEP when cached."""
    from .vendor_cad import swap                                              # noqa: PLC0415
    s = dict(SPEC[key]) if spec is None else spec
    fw, fh = s["front"]
    gw, gt = s.get("gasket", (fw, 0.0))
    z0 = gt
    bz = rbox(-fw / 2, fw / 2, -fh / 2, fh / 2, z0, z0 + s["bezel_t"], r=1.5)
    disp = box(-fw / 2 + 4.0, fw / 2 - 4.0, fh / 2 - 4.0 - s["display_h"], fh / 2 - 4.0, z0 + s["bezel_t"] - 0.4,
               z0 + s["bezel_t"] + 0.1)
    keys = [box(x - 3.5, x + 3.5, -fh / 2 + 3.0, -fh / 2 + 8.0, z0 + s["bezel_t"], z0 + s["bezel_t"] + 1.0)
            for x in s.get("keys_x", (-15.0, -5.0, 5.0, 15.0))]
    cw, ch = s["case"]
    case = box(-cw / 2, cw / 2, -ch / 2, ch / 2, -s["depth"], 0.0)
    bracket = [box(-4.0, 4.0, ch / 2, ch / 2 + 2.0, -s["depth"] * 0.55, -2.0),        # behind a panel up to 2 mm
               box(-4.0, 4.0, -ch / 2 - 2.0, -ch / 2, -s["depth"] * 0.55, -2.0)]
    tb = [cyl(3.24, (x, y, -s["depth"] + 4.0), "z", 1.0) for x in (-13.0, 0.0, 13.0)
          for y in ([17.13, 8.39, -0.35, -9.08, -17.82] if ch > 40 else [-6.0, 6.0])]
    it = Item(key, s["pn"])
    parts = [bz] + keys
    if gt:
        parts.append(box(-gw / 2, gw / 2, -gw / 2, gw / 2, 0.0, gt))
    it.add("bezel", comp(parts), "black")
    it.add("display", disp, s.get("display_color", "red"))
    it.add("case", comp([case] + bracket), "dark")
    it.add("terminals", comp(tb), "steel")
    it.port("wires", (0, 0, -s["depth"] - 5.0), (0, 0, -1))
    it.meta.update(cutout=s["cutout"], depth=s["depth"])
    return swap(it, key) if key == "solo" else it


def stack_light(spec=None, tiers=("red", "amber", "green")):
    """A PATLITE LR4 signal tower, direct mount: the 40 dia. body (80 tall) on its silicone packing, the LED units
    (40 tall each) bottom-up as `tiers` reversed (the first one on top), the head cover (19 with its dome), the three M3
    studs on a 30 dia. circle under it, the cable straight down through the centre (spec drawing; the maker's STEP may
    not be fetched by non-members). Local frame: the mounting surface at z = 0, the light up +z."""
    s = dict(SPEC["stack_light"]) if spec is None else spec
    r = s["d"] / 2
    pd, pt = s["packing"]
    packing = cyl(pd / 2, (0, 0, 0), "z", pt)
    body = cyl(r, (0, 0, pt), "z", s["body_h"])
    z = pt + s["body_h"]
    lens = []
    for c in reversed(tiers):
        lens.append((cyl(r, (0, 0, z), "z", s["tier_h"] - 0.6), c))
        lens.append((cyl(r - 0.3, (0, 0, z + s["tier_h"] - 0.6), "z", 0.6), "light_gray"))
        z += s["tier_h"]
    cap = cyl(r, (0, 0, z), "z", s["cap_h"] - s["cap_dome"])
    dome = cq.Solid.makeSphere(r * 1.4, cq.Vector(0, 0, z + s["cap_h"] - r * 1.4), angleDegrees1=60, angleDegrees2=90)
    sd, sl = s["stud"]
    studs = [cyl(sd / 2, (x, y, -sl), "z", sl) for x, y in s["studs"]]
    cable = cyl(s["cable_d"] / 2, (0, 0, -40.0), "z", 40.0)
    it = Item("stack_light", s["pn"])
    it.add("base", comp([packing, body]), "dark")
    for k, (sh, c) in enumerate(lens):
        it.add(f"tier{k}" if c != "light_gray" else f"ring{k}", sh, c)
    it.add("cap", comp([cap, dome]), "light_gray")
    it.add("studs", comp(studs), "steel")
    it.add("cable", cable, "cable_gray")
    it.port("cable", (0, 0, -40.0), (0, 0, -1))
    it.meta.update(height=z + s["cap_h"])
    return it
