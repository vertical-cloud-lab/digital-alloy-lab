"""Where the lower bay's cooling, power and safety parts sit in CuDED-1, and the swap into model.py (issue 521).

`swap(parts, M, state)` is called at the end of `model.machine_parts()`. It removes the five envelopes that
`model.lower_parts()` still builds for this subsystem (the drip tray, the cooling skid, the heat exchanger, the
electrical cabinet and the buck-boost transformer) and adds the parts drawn in `cooling.py`, `cabinet.py` and
`safety.py`, placed here, in the baseline and in the rack variant (`model.py --variant rack`). Leaving
`model.lower_parts()` untouched keeps this branch from conflicting with the laser's and the enclosure's children,
which edit the lines around those envelopes; the merging session may delete the five envelope lines.

Designed contacts for this subsystem's parts are exact name pairs (`joint()`), so the old envelopes' joints in
`checks.py` (which match by name fragment, for example "Cooling skid" with "Laser shelf") can't hide a clash of a real
part.

Coordinates are the model's: origin at the frame's front-left floor corner, X right, Y back, Z up, mm.
"""
from __future__ import annotations

import itertools
import math

import numpy as np

from . import common as C

STATE = 6                       # laser and lower bay
STATE_SAFETY = 7                # e-stops and the room O2 monitor go on with the enclosure panels

# The envelopes model.lower_parts() builds for this subsystem (exact names), removed by swap()
OLD = ("Drip tray", "Cooling skid (HX, pump, 5 gal reservoir, filter, flow switches)",
       "Brazed-plate heat exchanger (Duda B3-12A, 60 plates)", "Electrical cabinet",
       "Buck-boost transformer 208 -> 230 V, 1.5 kVA")

# ---------------------------------------------------------------------------------------------- placement (mm)
# The lower bay (model.py): posts X 0-40 and 960-1000, Y 0-40 and 810-850; bottom rails Z 50-90; top rails Z 800-840
# (lb_top 800). Other children's parts in it: the HEPA housing X 705-955, Y 60-310, Z 100-450 (enclosure child);
# the laser shelf X 290-960, Y 300-810, Z 550-560 and the laser on it (laser child); the spare fiber coil at X 160,
# Y 320-720, Z 130-530 (laser child); the exhaust hose down X 944, Y 230 into the HEPA's top (enclosure child).
FLOOR_Z = 90.0                  # top of the bottom rails
PAN_T = 2.0                     # lower-bay floor pan, 2 mm steel (this subsystem: it carries the skid and cabinet)
SKID_ORIGIN = (190.0, 255.0, FLOOR_Z + PAN_T + 8.0)     # skid base's front-left-bottom corner (in the drip tray)
SKID_SPACE = (765.0, 550.0, 448.0)                      # X, Y, Z room given to cooling.skid_assembly()
TRAY = dict(x0=185.0, x1=958.0, y0=250.0, y1=808.0, wall=60.0, t=1.2)  # drip tray, 1.2 mm stainless, 60 mm walls
CAB_FEET = 80.0                                         # the cabinet stands on two 80 mm channel feet
CAB_ORIGIN = (45.0, 48.0, FLOOR_Z + PAN_T + CAB_FEET)   # cabinet body's front-bottom-left corner

JOINTS = {}                     # frozenset({name_a, name_b}) -> why
OWN = set()                     # names of this subsystem's parts (filled by swap)
NOTES = []                      # (topic, text) layout notes for checks_lb.py's report
OPEN_PORTS = []                 # ports left for other children (laser, head, building tap ...), machine coordinates
HOSES = []                      # routed lines: {name, points (machine), od, min_bend_r, bend_src}
HEIGHTS = []                    # {what, z, min, max, rule} heights above the floor with a rule (checks_lb.py (c))
DOORS = []                      # {part, hinge (x, y), sign (+1 = counterclockwise seen from above), stop_deg, ...}
SERVICE = []                    # {what, value, need, ok, note} service-access and containment checks


def add_joint(a, b, why):
    JOINTS[frozenset((a, b))] = why


def joint(a, b):
    """Designed-contact lookup for checks.py: None if neither part is this subsystem's, else the reason or ''."""
    if a not in OWN and b not in OWN:
        return None
    return JOINTS.get(frozenset((a, b)), "")


# ---------------------------------------------------------------------------------------------- helpers
def _part(M, name, shape, b=None, state=STATE, color=None, mass=None, grade=None, src=None, material=None,
          note="", mesh=None):
    p = M.Part(name, "lower", color or (b.color if b else "#8a8f96"), state, shape,
               mass=mass if mass is not None else (b.mass_kg if b else None),
               material=material if material is not None else (b.material if b else None),
               grade=grade or (b.grade if b else "M"), src=src or (b.src_text() if b else "this model"),
               mesh=mesh, note=note)
    OWN.add(name)
    return p


def _shift(shape, ports, d):
    return C.place(shape, ports, d)


def floor_pan(M):
    """Lower-bay floor pan: 2 mm steel on the bottom rails, notched round the posts (made, this subsystem)."""
    t, W, Dp = M.V("tube"), M.V("frame_w"), M.V("frame_d")
    s = C.box(4, W - 4, 4, Dp - 4, FLOOR_Z, FLOOR_Z + PAN_T)
    for x in (0, W - t):
        for y in (0, Dp - t):
            s = s.cut(C.box(x - 1, x + t + 1, y - 1, y + t + 1, FLOOR_Z - 1, FLOOR_Z + PAN_T + 1))
    # holes: the building chilled-water lines drop through at the back (set in building_lines())
    return s


def drip_tray():
    """1.2 mm stainless pan with 60 mm walls under the skid (holds 25 L, more than the 18 L loop)."""
    x0, x1, y0, y1, h, t = TRAY["x0"], TRAY["x1"], TRAY["y0"], TRAY["y1"], TRAY["wall"], TRAY["t"]
    z0 = FLOOR_Z + PAN_T
    outer = C.box(x0, x1, y0, y1, z0, z0 + h)
    inner = C.box(x0 + t, x1 - t, y0 + t, y1 - t, z0 + t, z0 + h + 1)
    return outer.cut(inner), (x1 - x0 - 2 * t) * (y1 - y0 - 2 * t) * (h - t) / 1e6


# ---------------------------------------------------------------------------------------------- the swap
def swap(parts, M, state=7):
    """Replace this subsystem's envelopes in `parts` (a model.machine_parts list) with the real parts."""
    keep = [p for p in parts if p.name not in OLD]
    if state < STATE:
        return keep
    for reg in (OWN, JOINTS, NOTES, OPEN_PORTS, HOSES, HEIGHTS, DOORS, SERVICE):
        reg.clear()
    rack = getattr(M, "VARIANT", None) == "rack"
    new = build(M, rack)
    return keep + [p for p in new if p.state <= state]


def build(M, rack=False):
    """All of this subsystem's parts, placed (baseline, or the rack variant when rack=True)."""
    out = []
    pan = floor_pan(M)
    out.append(_part(M, "Lower-bay floor pan (2 mm steel)", pan, material="steel", grade="M",
                     src="this model (issue 521): carries the skid and the cabinet", color="#7d8288"))
    add_joint("Lower-bay floor pan (2 mm steel)", "Frame rails", "pan on the bottom rails")
    add_joint("Lower-bay floor pan (2 mm steel)", "Frame posts", "pan notched round the posts")
    add_joint("Lower-bay floor pan (2 mm steel)", "Leveling feet (4)", "pan edge over the feet")
    tray, litres = drip_tray()
    SERVICE.append({"what": "drip tray holds the loop's water", "value": f"{litres:.1f} L", "need": "18 L (cooling.md)",
                    "ok": litres >= 18.0, "note": "1.2 mm stainless pan, 60 mm walls, under the whole skid"})
    out.append(_part(M, "Cooling skid: drip tray (1.2 mm stainless, 60 mm walls)", tray, material="ss", grade="M",
                     src=f"this model (issue 521): holds {litres:.0f} L, more than the loop's 18 L (cooling.md)",
                     color="#9aa0a6"))
    add_joint("Cooling skid: drip tray (1.2 mm stainless, 60 mm walls)", "Lower-bay floor pan (2 mm steel)",
              "tray on the pan")
    out += skid(M, rack)
    out += cabinet(M, rack)
    out += safety(M, rack)
    return out


def skid(M, rack=False):
    """The cooling skid from cooling.skid_assembly(), moved to SKID_ORIGIN; hoses as tube meshes."""
    try:
        from . import cooling
    except Exception as e:  # pragma: no cover - the module is written by the cooling sourcing step
        NOTES.append(("cooling", f"cooling.py not available: {e}"))
        return []
    items, hoses, notes = cooling.skid_assembly()
    out = []
    for key, name, shape, ports, b in items:
        s, pp = C.place(shape, ports, SKID_ORIGIN)
        nm = name if name.startswith(("Cooling skid", "Brazed-plate")) else f"Cooling skid: {name}"
        out.append(_part(M, nm, s, b))
    for h in hoses:
        pts = np.asarray(h["points"], float) + np.asarray(SKID_ORIGIN)
        mesh = M.tube_mesh(pts, h["od"] / 2)
        HOSES.append({"name": f"Cooling skid: {h['name']}", "points": pts.tolist(), "od": h["od"],
                      "min_bend_r": h.get("min_bend_r", 0.0), "bend_src": h.get("bend_src", h.get("src", ""))})
        out.append(_part(M, f"Cooling skid: {h['name']}", None, mesh=mesh, grade=h.get("grade", "B"),
                         src=h.get("src", "hose data sheet"), color=h.get("color", "#2b2b2b"),
                         mass=h.get("mass_kg", 0.2)))
    NOTES.append(("cooling", notes if isinstance(notes, str) else "; ".join(map(str, notes))))
    return out


def cabinet(M, rack=False):
    try:
        from . import cabinet as CB
    except Exception as e:  # pragma: no cover
        NOTES.append(("cabinet", f"cabinet.py not available: {e}"))
        return []
    items, notes = CB.cabinet_assembly()
    out = []
    for key, name, shape, ports, b in items:
        s, pp = C.place(shape, ports, CAB_ORIGIN)
        nm = name if name.startswith(("Electrical cabinet", "Buck-boost")) else f"Electrical cabinet: {name}"
        out.append(_part(M, nm, s, b))
    NOTES.append(("cabinet", notes if isinstance(notes, str) else "; ".join(map(str, notes))))
    return out


# safety devices: (function in safety.py, machine position of the mounting face's center, rz, rack dz)
# - the operator station on a bracket plate on the front of the front-right post (X 960-1000), e-stop at about 1.2 m;
# - e-stop 2 on the right face of the front-right post, under the feeder shelf's front bracket (Z 900), so it is
#   in reach from the front and from the right side (gas panel, feeders);
# - the room O2 monitor on the left lower-bay skin (the side without the gas panel), height from its manual.
STATION = dict(x=980.0, y=-3.0, z=1150.0, rz=0.0)
STATION_PLATE = dict(x0=925.0, x1=1035.0, z0=1030.0, z1=1270.0, t=3.0)
ESTOP2 = dict(x=1000.0, y=20.0, z=850.0, rz=90.0)
O2MON = dict(x=0.0, y=430.0, z=600.0, rz=-90.0)


def _items(ret, default_key, default_name):
    """Normalize a safety.py builder's return value to [(key, name, shape, ports, Bought|None)]."""
    if isinstance(ret, tuple) and len(ret) == 2 and not isinstance(ret[0], list):
        shape, ports = ret
        return [(default_key, default_name, shape, ports, None)]
    if isinstance(ret, tuple) and isinstance(ret[0], list):
        ret = ret[0]
    out = []
    for it in ret:
        if len(it) == 5:
            out.append(tuple(it))
        elif len(it) == 4:
            out.append((it[0], it[1], it[2], it[3], None))
    return out


def safety(M, rack=False):
    try:
        from . import safety as SF
    except Exception as e:  # pragma: no cover
        NOTES.append(("safety", f"safety.py not available: {e}"))
        return []
    dz = -M.RACK_DZ if rack else 0.0
    out = []
    # operator station bracket (made): 3 mm steel plate bolted to the post's front face
    sp = STATION_PLATE
    plate = C.box(sp["x0"], sp["x1"], -sp["t"], 0.0, sp["z0"] + dz, sp["z1"] + dz)
    nm_plate = "Operator station bracket plate (3 mm steel)"
    out.append(_part(M, nm_plate, plate, state=STATE_SAFETY, material="steel", grade="M",
                     src="this model (issue 521)", color="#5a5f66"))
    add_joint(nm_plate, "Frame posts (4)", "plate bolted to the post's front face")
    groups = [("operator_station", "Operator station", STATION, True),
              ("estop_box", "E-stop 2 station", ESTOP2, False),
              ("o2_monitor", "Room O2 monitor", O2MON, False)]
    for fn, label, pos, on_plate in groups:
        if not hasattr(SF, fn):
            NOTES.append(("safety", f"safety.{fn}() missing"))
            continue
        items = _items(getattr(SF, fn)(), fn, label)
        names = []
        for key, name, shape, ports, b in items:
            s_, pp = C.place(shape, ports, (pos["x"], pos["y"], pos["z"] + dz), rz_deg=pos["rz"])
            nm = name if name.startswith(label) else f"{label}: {name}"
            out.append(_part(M, nm, s_, b, state=STATE_SAFETY))
            names.append(nm)
            for k, prt in (pp or {}).items():
                OPEN_PORTS.append({"what": f"{nm} {k}", "pos": tuple(round(v) for v in prt.pos),
                                   "dir": tuple(round(v, 2) for v in prt.dir), "kind": prt.kind,
                                   "to": "cable to the electrical cabinet"})
        for a, b_ in itertools.combinations(names, 2):
            add_joint(a, b_, f"{label}: assembled parts")
        for n in names:
            add_joint(n, nm_plate if on_plate else "Frame posts (4)",
                      "station on its bracket plate" if on_plate else "box on the post")
            if fn == "o2_monitor":
                add_joint(n, "Lower-bay side and back skins", "monitor box on the left skin")
    return out
