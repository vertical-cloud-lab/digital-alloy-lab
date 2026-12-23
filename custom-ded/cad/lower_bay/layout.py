"""Where the lower bay's cooling, power and safety parts sit in CuDED-1, and the swap into model.py (issue 521).

`swap(parts, M, state)` is called at the end of `model.machine_parts()`. It removes the envelopes that
`model.lower_parts()` (and `model.rack_parts()` in the rack variant) still build for this subsystem (the drip tray, the
cooling skid, the heat exchanger, the electrical cabinet and the buck-boost transformer) and adds the parts drawn in
`cooling.py`, `cabinet.py` and `safety.py`, placed here, in the baseline and in the rack variant
(`model.py --variant rack`). Leaving `model.lower_parts()` untouched keeps this branch from conflicting with the laser's
and the enclosure's children, which edit the lines around those envelopes; the merging session may delete the
envelope lines.

Designed contacts for this subsystem's parts are exact name pairs (`joint()`), so the old envelopes' joints in
`checks.py` (which match by name fragment, for example "Cooling skid" with "Laser shelf") can't hide a clash of a real
part.

The cabinet's ~150 items are grouped into one model part per bought part (all its terminal blocks are one part, for
example), so the machine model and its parts list stay readable; their overlaps with each other are checked inside the
cabinet by `cabinet.overlaps()` (run from `checks_lb.py`), and the machine checks treat pairs inside the cabinet as
designed contacts.

Coordinates are the model's: origin at the frame's front-left floor corner, X right, Y back, Z up, mm.
"""
from __future__ import annotations

import itertools
import math

import numpy as np

from . import common as C

STATE = 6                       # laser and lower bay
STATE_SAFETY = 7                # e-stops and the room O2 monitor go on with the enclosure panels

# The envelopes model.lower_parts() and model.rack_parts() build for this subsystem (exact names), removed by swap()
OLD = ("Drip tray", "Cooling skid (HX, pump, 5 gal reservoir, filter, flow switches)",
       "Brazed-plate heat exchanger (Duda B3-12A, 60 plates)", "Electrical cabinet",
       "Buck-boost transformer 208 -> 230 V, 1.5 kVA")

# ---------------------------------------------------------------------------------------------- placement (mm)
# The lower bay (model.py): posts X 0-40 and 960-1000, Y 0-40 and 810-850; bottom rails Z 50-90; top rails Z 800-840
# (lb_top 800) and two floor-plate cross members at Y 260-300 and 460-500, Z 800-840. Other children's parts in it:
# the HEPA housing X 705-955, Y 60-310, Z 100-450 (enclosure child); the laser shelf X 290-960, Y 300-810, Z 550-560
# and the laser on it (laser child); the spare fiber coil, a vertical ring at X 146-174, Y 306-734, Z 116-544 (laser
# child); the exhaust hose down X 944, Y 230 into the HEPA's top (enclosure child). Rack variant: everything above the
# lower bay is 150 mm lower (cross members at Z 650-690), and the laser, its shelf and the coil are in the rack.
FLOOR_Z = 90.0                  # top of the bottom rails
PAN_T = 2.0                     # lower-bay floor pan, 2 mm steel (this subsystem: it carries the skid and cabinet)
TRAY = dict(x0=187.0, x1=957.0, y0=317.0, y1=808.0, wall=60.0, t=1.2)  # drip tray, 1.2 mm stainless, 60 mm walls
SKID_ORIGIN = (TRAY["x0"] + 3.0, TRAY["y0"] + 3.0, FLOOR_Z + PAN_T + TRAY["t"])   # the skid frame (cooling.py)
CAB_XY = (45.0, 72.0)           # the cabinet body's front-left corner; Y 72 keeps the S0 handle (64.1 proud of the
                                # body) 6 mm behind the lower-bay doors (Y 0-1.5)
CAB = {"base": dict(height_in=24, reserve_controls=True, feet="upn80", z0=FLOOR_Z + PAN_T + 80.0, buckboost=True),
       "rack": dict(height_in=20, reserve_controls=False, feet="tube40", z0=FLOOR_Z + PAN_T + 40.0, buckboost=False)}
DOOR_KG = 6.0                   # est.: 14 ga steel, 0.59 x 0.56 m, with its print pocket and hinges
RACK_BB = (-740.0, 425.0 + 54.1, 104.0)   # rack variant: the transformer on the rack's bottom shelf (Z 104), where
                                          # model.rack_parts() put its envelope (X -840..-640, Y 350-500)

JOINTS = {}                     # frozenset({name_a, name_b}) -> why
OWN = set()                     # names of this subsystem's parts (filled by swap)
NOTES = []                      # (topic, text) layout notes for checks_lb.py's report
OPEN_PORTS = []                 # ports left for other children (laser, head, building tap ...), machine coordinates
HOSES = []                      # routed lines: {name, points (machine), od, min_bend_r, bend_src}
HEIGHTS = []                    # {what, z, min, max, rule, level} heights above the floor (checks_lb.py (c))
DOORS = []                      # {parts, hinge (x, y), sign (+1 = counterclockwise seen from above), stop_deg, ...}
SERVICE = []                    # {what, value, need, ok, note} service-access and containment checks
CABINET = {}                    # the cabinet's items in machine coordinates, for checks_lb.py (g)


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
    if b is not None and mass is None and b.mass_kg is None and not (material or b.material) and shape is not None:
        mass = _est_mass(shape)
        note = (note + "; " if note else "") + "mass est. from the volume at 1.5 g/cm3 (plastic and metal mix)"
    p = M.Part(name, "lower", color or (b.color if b else "#8a8f96"), state, shape,
               mass=mass if mass is not None else (b.mass_kg if b else None),
               material=material if material is not None else (b.material if b else None),
               grade=grade or (b.grade if b else "M"), src=src or (b.src_text() if b else "this model"),
               mesh=mesh, note=note)
    OWN.add(name)
    return p


def _est_mass(shape, rho=1.5e-6):
    try:
        return round(abs(shape.Volume()) * rho, 3)
    except Exception:
        return 0.1


def floor_pan(M, holes=()):
    """Lower-bay floor pan: 2 mm steel on the bottom rails, notched round the posts (made, this subsystem), with the
    building chilled-water lines' holes."""
    t, W, Dp = M.V("tube"), M.V("frame_w"), M.V("frame_d")
    s = C.box(4, W - 4, 4, Dp - 4, FLOOR_Z, FLOOR_Z + PAN_T)
    for x in (0, W - t):
        for y in (0, Dp - t):
            s = s.cut(C.box(x - 1, x + t + 1, y - 1, y + t + 1, FLOOR_Z - 1, FLOOR_Z + PAN_T + 1))
    for (x, y, r) in holes:
        s = s.cut(C.cylz(x, y, FLOOR_Z - 1, FLOOR_Z + PAN_T + 1, r))
    return s


def drip_tray(holes=()):
    """1.2 mm stainless pan with 60 mm walls under the skid (made); returns (solid, liters it holds)."""
    x0, x1, y0, y1, h, t = TRAY["x0"], TRAY["x1"], TRAY["y0"], TRAY["y1"], TRAY["wall"], TRAY["t"]
    z0 = FLOOR_Z + PAN_T
    outer = C.box(x0, x1, y0, y1, z0, z0 + h)
    inner = C.box(x0 + t, x1 - t, y0 + t, y1 - t, z0 + t, z0 + h + 1)
    s = outer.cut(inner)
    for (x, y, r) in holes:      # the building lines pass through the floor in sealed bulkheads
        s = s.cut(C.cylz(x, y, z0 - 1, z0 + t + 1, r))
    return s, (x1 - x0 - 2 * t) * (y1 - y0 - 2 * t) * (h - t) / 1e6


# ---------------------------------------------------------------------------------------------- the swap
def swap(parts, M, state=7):
    """Replace this subsystem's envelopes in `parts` (a model.machine_parts list) with the real parts."""
    keep = [p for p in parts if p.name not in OLD]
    if state < STATE:
        return keep
    for reg in (OWN, JOINTS, NOTES, OPEN_PORTS, HOSES, HEIGHTS, DOORS, SERVICE, CABINET):
        reg.clear()
    rack = getattr(M, "VARIANT", None) == "rack"
    new = build(M, rack)
    return keep + [p for p in new if p.state <= state]


def build(M, rack=False):
    """All of this subsystem's parts, placed (baseline, or the rack variant when rack=True)."""
    out = []
    skid_parts, holes = skid(M, rack)
    pan_name = "Lower-bay floor pan (2 mm steel)"
    out.append(_part(M, pan_name, floor_pan(M, holes), material="steel", grade="M",
                     src="this model (issue 521): carries the skid and the cabinet", color="#7d8288"))
    add_joint(pan_name, "Frame rails", "pan on the bottom rails")
    add_joint(pan_name, "Frame posts (4)", "pan notched round the posts")
    add_joint(pan_name, "Leveling feet (4)", "pan edge over the feet")
    add_joint(pan_name, "Lower-bay side and back skins", "skins stand on the pan's edge")
    add_joint(pan_name, "HEPA exhaust housing", "housing stands on the pan")
    tray, liters = drip_tray(holes)
    SERVICE.append({"what": "drip tray holds the loop's water", "value": f"{liters:.1f} L", "need": "18 L (cooling.md)",
                    "ok": liters >= 18.0, "note": "1.2 mm stainless pan, 60 mm walls, under the whole skid"})
    tray_name = "Cooling skid: drip tray (1.2 mm stainless, 60 mm walls)"
    out.append(_part(M, tray_name, tray, material="ss", grade="M",
                     src=f"this model (issue 521): holds {liters:.0f} L, more than the loop's 18 L (cooling.md); "
                         "no bought tray of this size was found (lines-tray research, 2026-12-17)", color="#9aa0a6"))
    add_joint(tray_name, pan_name, "tray on the pan")
    out += skid_parts
    out += cabinet(M, rack)
    if rack:
        out += rack_transformer(M)
    out += safety(M, rack)
    return out


# ---------------------------------------------------------------------------------------------- the cooling skid
def skid(M, rack=False):
    """The cooling skid from cooling.skid_assembly(), moved to SKID_ORIGIN; hoses as tube meshes. Returns (parts,
    holes) where holes are the building lines' (x, y, r) through the floor pan and the tray."""
    try:
        from . import cooling
    except Exception as e:  # pragma: no cover - the module is written by the cooling sourcing step
        NOTES.append(("cooling", f"cooling.py not available: {e}"))
        return [], []
    items, hoses, notes = cooling.skid_assembly()
    out, names, port_owner = [], {}, []
    tray_name = "Cooling skid: drip tray (1.2 mm stainless, 60 mm walls)"
    for key, name, shape, ports, b in items:
        s, pp = C.place(shape, ports, SKID_ORIGIN)
        nm = name if name.startswith(("Cooling skid", "Brazed-plate")) else f"Cooling skid: {name}"
        names[name] = nm
        out.append(_part(M, nm, s, b))
        for k, prt in (pp or {}).items():
            port_owner.append((np.asarray(prt.pos, float), nm))
        bb = s.BoundingBox()
        if bb.zmin < SKID_ORIGIN[2] + 1.0:
            add_joint(nm, tray_name, "stands in the drip tray")
    for a, b_, why in getattr(cooling, "CONTACTS", []):
        add_joint(names.get(a, a), names.get(b_, b_), why)
    for h in hoses:
        pts = np.asarray(h["points"], float) + np.asarray(SKID_ORIGIN)
        mesh = M.tube_mesh(pts, h["od"] / 2)
        nm = f"Cooling skid: {h['name']}"
        HOSES.append({"name": nm, "points": pts.tolist(), "od": h["od"], "min_bend_r": h.get("min_bend_r", 0.0),
                      "bend_src": h.get("bend_src", h.get("src", ""))})
        out.append(_part(M, nm, None, mesh=mesh, grade=h.get("grade", "B"), src=h.get("src", "hose data sheet"),
                         color=h.get("color", "#2b2b2b"), mass=h.get("mass_kg", 0.2)))
        # a hose's ends sit on the ports it joins: those contacts are designed
        for end in (pts[0], pts[-1]):
            for pos, owner in port_owner:
                if np.linalg.norm(pos - end) < 25.0:
                    add_joint(nm, owner, "hose on its fitting")
    ext = getattr(cooling, "EXTERNAL_PORTS", {}) or {}
    holes = []
    for k, prt in ext.items():
        q = tuple(prt.pos[i] + SKID_ORIGIN[i] for i in range(3))
        to = {"laser": "laser child (ping 4): the laser's water inlet and outlet",
              "qbh": "laser child (ping 4): the QBH's water", "head": "head child (ping 5): optics, nozzle, plate",
              "meter": "bed child: the power meter's water (checks only)",
              "building": "BYU Facilities tie-in (BOM F01) through the floor"}.get(k.split("_")[0], "electrical cabinet")
        OPEN_PORTS.append({"what": f"cooling {k}", "pos": tuple(round(v) for v in q),
                           "dir": tuple(round(v, 2) for v in prt.dir), "kind": prt.kind, "to": to})
        if k.startswith("building") and prt.dir[2] < -0.5:
            holes.append((q[0], q[1], max(prt.size, 20.0) / 2 + 6.0))
    NOTES.append(("cooling", "; ".join(map(str, notes)) if not isinstance(notes, str) else notes))
    return out, holes


# ---------------------------------------------------------------------------------------------- the cabinet
def _group_cabinet(items):
    """Group the cabinet's items into one model part per bought part (door, handle and PID stay apart)."""
    groups = {}
    for key, name, shape, ports, b in items:
        if key in ("door", "Q0_handle", "P1", "T1", "feet", "enclosure"):
            gk = key
        else:
            gk = b.key if b is not None else key
        groups.setdefault(gk, []).append((key, name, shape, ports, b))
    return groups


def cabinet(M, rack=False):
    try:
        from . import cabinet as CB
    except Exception as e:  # pragma: no cover
        NOTES.append(("cabinet", f"cabinet.py not available: {e}"))
        return []
    cfg = CAB["rack" if rack else "base"]
    items, notes = CB.cabinet_assembly(cfg["height_in"], cfg["reserve_controls"], buckboost=cfg["buckboost"],
                                       feet=cfg["feet"], body_z0=cfg["z0"])
    origin = (CAB_XY[0], CAB_XY[1], cfg["z0"])
    placed = []
    for key, name, shape, ports, b in items:
        s, pp = C.place(shape, ports, origin)
        placed.append((key, name, s, pp, b))
    CABINET["items"] = placed
    CABINET["origin"] = origin
    CABINET["cfg"] = cfg
    out, names = [], []
    for gk, its in _group_cabinet(placed).items():
        key, name, shape, ports, b = its[0]
        if len(its) == 1:
            nm = name
        else:
            nm = f"{b.name} (x {len(its)})" if b is not None else f"{name} (x {len(its)})"
        if not nm.startswith(("Electrical cabinet", "Buck-boost")):
            nm = f"Electrical cabinet: {nm}"
        shp = shape if len(its) == 1 else C.compound(*[i[2] for i in its])
        mass = None
        if b is not None and b.mass_kg is not None:
            mass = b.mass_kg * len(its)
        if gk == "door":            # the enclosure's mass estimate covers body and door: split it (door est.)
            mass = DOOR_KG
        elif gk == "enclosure" and mass is not None:
            mass -= DOOR_KG
        tags = ", ".join(i[0] for i in its if i[0][:1].isupper() and not i[0].startswith(("ES_", "XS", "XT", "XB", "PE")))
        out.append(_part(M, nm, shp, b, mass=mass, note=(f"tags {tags}" if tags else "")))
        names.append(nm)
    for a, b_ in itertools.combinations(names, 2):
        add_joint(a, b_, "assembled in the cabinet (their overlaps are checked by cabinet.overlaps(): checks_lb.py (g))")
    pan = "Lower-bay floor pan (2 mm steel)"
    feet = next(n for n in names if "feet" in n)
    add_joint(feet, pan, "cabinet feet bolted to the floor pan")
    NOTES.append(("cabinet", "; ".join(map(str, notes))))
    # heights above the floor (checks_lb.py (c))
    z0 = cfg["z0"]
    for key, name, s, pp, b in placed:
        bb = s.BoundingBox()
        if key == "Q0_handle":
            zc = (bb.zmin + bb.zmax) / 2
            HEIGHTS.append({"what": "disconnect handle, grip center", "z": round(zc), "min": None, "max": 2000,
                            "rule": "NEC 404.8(A); NFPA 79 5.3.4.1", "level": "shall"})
            HEIGHTS.append({"what": "disconnect handle, lowest point (operator device)", "z": round(bb.zmin),
                            "min": 600, "max": None, "rule": "IEC 60204-1 10.1", "level": "shall"})
        elif key == "P1":
            HEIGHTS.append({"what": "cooling PID on the door (operator device), lowest point", "z": round(bb.zmin),
                            "min": 600, "max": None, "rule": "IEC 60204-1 10.1", "level": "shall"})
        elif key in ("K1", "K2", "K3", "K4", "K5", "K6", "A1", "A2", "G1", "G2", "Q0") or key.startswith(("Q", "F")) \
                and len(key) <= 3 and key[1:].isdigit():
            HEIGHTS.append({"what": f"controlgear {key}, lowest point", "z": round(bb.zmin), "min": 400, "max": 2000,
                            "rule": "IEC 60204-1 11.2.1", "level": "should"})
        elif key.startswith(("XT", "XS", "XB", "PE")) and key[2:].isdigit() and key.endswith("1"):
            HEIGHTS.append({"what": f"terminals {key[:2]}, lowest point", "z": round(bb.zmin), "min": 200,
                            "max": None, "rule": "IEC 60204-1 11.2.1 (recommendation)", "level": "should"})
    # the door's swing: hinges on the left at the knuckles' axis (cabinet frame X 14.65, Y -18.25), opens toward -Y
    door_parts = [n for n in names if n.startswith("Electrical cabinet door")] + \
                 [n for n in names if "disconnect handle" in n or "PID" in n]
    DOORS.append({"parts": door_parts, "hinge": (origin[0] + 14.65, origin[1] - 18.25), "sign": -1, "stop_deg": 100,
                  "ignore": ("Lower-bay front doors (2)",), "ignore_frag": ("Electrical cabinet",),
                  "note": "opens toward -Y, out through the lower bay's front doors, which open first"})
    # cable bend space under the bottom glands (cables leave the glands downward and turn toward the back)
    space = z0 - (FLOOR_Z + PAN_T)
    for key, name, s, pp, b in placed:
        if not key.startswith("gland_"):
            continue
        for k, prt in pp.items():
            if prt.dir[2] > -0.5 or prt.size <= 0:
                continue
            gl_h = z0 - prt.pos[2]                     # how far the gland's cable end hangs under the body
            need = gl_h + 6.0 * prt.size + prt.size / 2
            SERVICE.append({"what": f"cable bend under gland {k} ({prt.kind.split(' ')[0]})", "value": f"{space:.0f} mm",
                            "need": f"{need:.0f} mm (gland {gl_h:.0f} + 6 x OD {prt.size:g} + OD/2)",
                            "ok": space >= need - 0.5, "level": "should",
                            "note": "a 90 deg (elbow) gland or a deeper plinth fixes a miss; bend radius 6 x OD "
                                    "for a fixed cord is an estimate"})
    return out


def rack_transformer(M):
    """Rack variant: the Acme T181051 on the rack's bottom shelf, in place of model.rack_parts()' envelope."""
    from . import cabinet as CB
    b = CB.PARTS["bb_t181051"]
    shp, ports = b.build()
    s, pp = C.place(shp, ports, RACK_BB)
    nm = "Buck-boost transformer, Acme T181051 (0.5 kVA, boost 208 -> 229 V), in the rack"
    p = _part(M, nm, s, b)
    add_joint(nm, "Rack shelves (3)", "stands on the bottom shelf")
    OPEN_PORTS.append({"what": nm + " leads", "pos": tuple(round(v) for v in pp["leads"].pos),
                       "dir": pp["leads"].dir, "kind": pp["leads"].kind,
                       "to": "laser mains (in the rack) and the cabinet's K1 (cable through the lower bay's left skin)"})
    return [p]


# ---------------------------------------------------------------------------------------------- safety devices
# (function in safety.py, machine position of the mounting face's center, rz, rack dz)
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
    pos_over = getattr(SF, "PLACEMENT", {}) or {}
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
    contacts = getattr(SF, "CONTACTS", [])
    for fn, label, pos0, on_plate in groups:
        if not hasattr(SF, fn):
            NOTES.append(("safety", f"safety.{fn}() missing"))
            continue
        pos = {**pos0, **pos_over.get(fn, {})}
        items = _items(getattr(SF, fn)(), fn, label)
        names, raw = [], {}
        for key, name, shape, ports, b in items:
            xyz = (pos["x"], pos["y"], pos["z"] + dz)
            if fn == "o2_monitor" and key not in ("ox6", items[0][0]) and pos_over.get(key):
                q = pos_over[key]
                xyz, rz = (q["x"], q["y"], q["z"] + dz), q.get("rz", pos["rz"])
            else:
                rz = pos["rz"]
            s_, pp = C.place(shape, ports, xyz, rz_deg=rz)
            nm = name if name.startswith(label) else f"{label}: {name}"
            out.append(_part(M, nm, s_, b, state=STATE_SAFETY))
            names.append(nm)
            raw[name] = nm
            bb = s_.BoundingBox()
            low = name.lower()
            if "e-stop" in low or "emergency" in low or "mushroom" in low:
                HEIGHTS.append({"what": f"{nm}, center", "z": round((bb.zmin + bb.zmax) / 2), "min": 600, "max": 1700,
                                "rule": "IEC 60204-1 10.1 (0.6 m min); 1.7 m upper reach (est., ISO 13850 'readily "
                                        "accessible')", "level": "shall"})
            elif any(w in low for w in ("key", "pushbutton", "push button", "pilot", "selector", "reset")):
                HEIGHTS.append({"what": f"{nm}, lowest point", "z": round(bb.zmin), "min": 600, "max": None,
                                "rule": "IEC 60204-1 10.1", "level": "shall"})
            for k, prt in (pp or {}).items():
                OPEN_PORTS.append({"what": f"{nm} {k}", "pos": tuple(round(v) for v in prt.pos),
                                   "dir": tuple(round(v, 2) for v in prt.dir), "kind": prt.kind,
                                   "to": "cable to the electrical cabinet"})
        for a, b_ in itertools.combinations(names, 2):
            add_joint(a, b_, f"{label}: assembled parts")
        for a, b_, why in contacts:
            if a in raw and b_ in raw:
                add_joint(raw[a], raw[b_], why)
        for n in names:
            add_joint(n, nm_plate if on_plate else "Frame posts (4)",
                      "station on its bracket plate" if on_plate else "box on the post")
            if fn == "o2_monitor":
                add_joint(n, "Lower-bay side and back skins", "monitor box on the left skin")
    return out
