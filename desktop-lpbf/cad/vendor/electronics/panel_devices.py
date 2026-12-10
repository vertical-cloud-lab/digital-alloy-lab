"""Panel-mounted devices (#352): 22 mm operator devices (E-stop, key switch, push buttons, pilot lights), the 1/16 DIN
PID controllers and the limit controller on the cabinet door, and the stack light on the frame.

Local frame of a panel device: the panel's outer face at z = 0, the operator side +z, the body behind the panel -z,
the device centered on x = y = 0 (a 1/16 DIN controller: its bezel centered). Numbers from catalog.SPEC.
"""
from __future__ import annotations

import cadquery as cq

from .catalog import SPEC
from .geom import Item, V, box, comp, cyl, cut_all, rbox, tube


def estop(spec=None):
    """IDEC XW1E-BV403M-R (idec.py)."""
    from . import idec                                                        # noqa: PLC0415
    return idec.estop(spec)


def key_switch(spec=None):
    """IDEC HW1K-2PB11 (idec.py)."""
    from . import idec                                                        # noqa: PLC0415
    return idec.key_switch(spec)


def push_button(color, spec=None):
    """IDEC HW1B-M1F10-S (idec.py)."""
    from . import idec                                                        # noqa: PLC0415
    return idec.push_button(color, spec)


def pilot_light(color, spec=None):
    """IDEC HW1P-1FQD-R-24V (idec.py)."""
    from . import idec                                                        # noqa: PLC0415
    return idec.pilot_light(color, spec)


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
    studs on a 30 dia. circle under it, the cable straight down through the center (spec drawing; the maker's STEP may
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
