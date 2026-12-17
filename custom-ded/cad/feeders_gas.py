"""CuDED-1 powder feeders and gas (issue 518): derived models of the bought parts, the lab-built weighing feeder,
the powder lines and the gas panel, with their sources and grades.

`model.py` calls `feeder_parts`, `head_feed_parts` and `gas_parts` here, passing itself as `M`, so these builders
use the model's own helpers and parameters whichever way the model was loaded (as a script or imported by
`checks.py`). Vendor files are never committed: their URLs and sha256 are in `VENDOR_FG`, and the shapes below are
this repo's own simplified models built from the numbers read off them.

Grades: A maker's CAD, B dimensioned drawing or data sheet, C scaled from photos from a named known dimension,
M made (designed here). Every dimension has a source key in `SRC_FG`, comes from this design, or is labeled an
estimate.
"""
from __future__ import annotations

import math

import numpy as np
import cadquery as cq

import feeders_gas_flow as FL

# ------------------------------------------------------------------------------------------------ sources
SRC_FG = {
    "fg": "custom-ded/cad/feeders_gas.py (designed here, issue 518)",
}

# Vendor files read for this subsystem (never committed; kept in /tmp/vendor-cad/feeders-gas on the runner):
# (title, url, {file: sha256}, note)
VENDOR_FG = []

COLF = {"feeder": "#3f9e5a", "feeder_dark": "#2b6e3f", "hopper": "#c9d6df", "steel": "#9aa3ab", "al": "#b8c0c8",
        "black": "#262626", "motor": "#3a3a3a", "pcb": "#1e5aa8", "hose": "#5fb8e6", "brass": "#c9a23f",
        "mfc": "#d8dde2", "valve": "#2d2d2d", "panel": "#7d8790", "gas": "#3d7ea6", "rubber": "#4a4a4a",
        "acrylic": "#d6eef5", "stand": "#5b6470"}


# ------------------------------------------------------------------------------------------------ small helpers
def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def _cyl(p, d, r, h):
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p), cq.Vector(*d))


def _cylz(cx, cy, z0, z1, r):
    return cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(cx, cy, z0), cq.Vector(0, 0, 1))


def _cone(p, d, r1, r2, h):
    return cq.Solid.makeCone(r1, r2, h, cq.Vector(*p), cq.Vector(*d))


def _fuse(*shapes):
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    return s.clean()


def _move(shape, dx=0.0, dy=0.0, dz=0.0, rot_z_deg=0.0, about=(0.0, 0.0)):
    if rot_z_deg:
        shape = shape.rotate(cq.Vector(about[0], about[1], 0), cq.Vector(about[0], about[1], 1), rot_z_deg)
    return shape.translate(cq.Vector(dx, dy, dz))


# ------------------------------------------------------------------------------------------------ bought parts
# Dimensions read off the makers' drawings and data sheets (sources in SRC_FG; files in VENDOR_FG).
NEMA17 = {  # Pololu 2267 = SY42STH38-1684A
    "sq": 42.3, "len": 38.0, "boss_d": 22.0, "boss_h": 2.0, "shaft_d": 5.0, "shaft_l": 24.0, "hole_pitch": 31.0,
    "hole": "M3", "mass": 0.285, "src": "pololu2267", "grade": "B",
}
TAL220B = {  # SparkFun SEN-14729 (TAL220B, 5 kg)
    "l": 80.0, "w": 12.7, "h": 12.7, "holes": [(5.0, "M5"), (20.0, "M5"), (60.0, "M5"), (75.0, "M5")],
    "cap_kg": 5.0, "mass": 0.04, "src": "tal220b", "grade": "B",
}


def nema17(face_center, up=True):
    """NEMA 17 body hanging below its mounting face (shaft up). face_center = (x, y, z) of the mounting face."""
    d = NEMA17
    x, y, z = face_center
    s = d["sq"] / 2
    body = _box(x - s, x + s, y - s, y + s, z - d["len"], z)
    # chamfered corners of the end caps (estimate: 4 mm at 45 deg on the 42.3 mm square)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cut = _box(-3, 3, -3, 3, -1, d["len"] + 1).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 45)
            body = body.cut(cut.translate(cq.Vector(x + sx * s, y + sy * s, z - d["len"] - 0.5)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            body = body.cut(_cylz(x + sx * d["hole_pitch"] / 2, y + sy * d["hole_pitch"] / 2, z - 4.5, z + 1, 1.25))
    boss = _cylz(x, y, z, z + d["boss_h"], d["boss_d"] / 2)
    shaft = _cylz(x, y, z, z + d["shaft_l"], d["shaft_d"] / 2)
    conn = _box(x + s - 1, x + s + 7, y - 8, y + 8, z - d["len"] + 2, z - d["len"] + 14)   # side connector (JST)
    return _fuse(body, boss, shaft, conn)


def load_cell(x0, y, z0, along=(1, 0, 0)):
    """Straight-bar load cell lying along +X from x0, bottom at z0, centered on y."""
    d = TAL220B
    bar = _box(x0, x0 + d["l"], y - d["w"] / 2, y + d["w"] / 2, z0, z0 + d["h"])
    # the parallel-beam cut-out (two joined bores and a slot) through the middle, as on the data sheet
    for xc in (x0 + d["l"] / 2 - 8, x0 + d["l"] / 2 + 8):
        bar = bar.cut(_cyl((xc, y - 10, z0 + d["h"] / 2), (0, 1, 0), 4.5, 20))
    bar = bar.cut(_box(x0 + d["l"] / 2 - 8, x0 + d["l"] / 2 + 8, y - 10, y + 10, z0 + d["h"] / 2 - 1.2,
                       z0 + d["h"] / 2 + 1.2))
    for xh, _ in d["holes"]:
        bar = bar.cut(_cylz(x0 + xh, y, z0 - 1, z0 + d["h"] + 1, 2.5))
    return bar


# ------------------------------------------------------------------------------------------------ weighing feeder
# The lab-built small-lot feeder (BOM H05), designed here. A hopper hangs from a straight-bar load cell inside a
# sealed, argon-pressurized aluminum housing. Its outlet tube drops into a fixed PTFE shoe that rides on a grooved
# disc, with 1 mm of radial clearance, so the weighed hopper touches nothing but the load cell. The disc carries the
# powder half a turn to a suction pickup. The housing gas flows into the pickup and out through the powder bulkhead.
# Local frame: origin at the center of the isolation pad's bottom, X right, Y back, Z up.
WF = {
    "pad": (220.0, 220.0, 10.0),            # isolation pad (cut from 10 mm neoprene sheet; design)
    "base": (220.0, 220.0, 8.0),            # base plate
    "standoff_z": 62.0, "standoff_at": 92.0, "standoff_r": 6.0,
    "floor": (200.0, 200.0, 12.0),          # housing floor, carries the motor below and the disc above
    "housing": 180.0, "wall": 6.0, "housing_h": 180.0, "lid_t": 12.0,
    "disc_d": 110.0, "disc_t": 10.0, "disc_gap": 2.0,   # disc 2 mm over the floor
    "groove_r": 40.0, "groove_w": 2.0, "groove_d": 1.0,  # 2 x 1 mm groove at R 40: 503 mm3, ~2.2 g a turn
    "hopper_R": 30.0, "hopper_wall": 2.0, "hopper_r0": 3.0, "hopper_theta": 18.0, "hopper_tube": 12.0,
    "hopper_cyl": 31.4, "flange_d": 80.0, "flange_t": 4.0,
    "tube_wall": 1.0,                       # outlet tube 6 x 8 mm
    "shoe_bore_r": 5.0, "shoe_h": 8.0, "tube_in_shoe": 5.0,   # the hopper tube ends 3 mm over the disc, 1 mm radial gap
}


def wf_levels():
    w = WF
    z = {}
    z["pad1"] = w["pad"][2]
    z["base1"] = z["pad1"] + w["base"][2]
    z["floor0"] = z["base1"] + w["standoff_z"]
    z["floor1"] = z["floor0"] + w["floor"][2]
    z["disc0"] = z["floor1"] + w["disc_gap"]
    z["disc1"] = z["disc0"] + w["disc_t"]
    z["tube0"] = z["disc1"] + (w["shoe_h"] - w["tube_in_shoe"])       # hopper outlet tube end over the disc
    z["cone0"] = z["tube0"] + w["hopper_tube"]
    z["cone1"] = z["cone0"] + (w["hopper_R"] - w["hopper_r0"]) / math.tan(math.radians(w["hopper_theta"]))
    z["cyl1"] = z["cone1"] + w["hopper_cyl"]
    z["flange1"] = z["cyl1"] + w["flange_t"]
    z["yoke1"] = z["flange1"] + 6.0
    z["cell0"] = z["yoke1"] + 2.0
    z["cell1"] = z["cell0"] + TAL220B["h"]
    z["wall1"] = z["floor1"] + w["housing_h"]
    z["lid1"] = z["wall1"] + w["lid_t"]
    return z


def wf_hopper_volume_ml():
    w = WF
    cone = FL.cone_volume_mm3(w["hopper_R"], w["hopper_r0"], w["hopper_theta"])
    cyl = math.pi * w["hopper_R"] ** 2 * w["hopper_cyl"]
    tube = math.pi * w["hopper_r0"] ** 2 * w["hopper_tube"]
    return (cone + cyl + tube) / 1000.0


def wf_hopper_dict():
    """The weighing feeder's hopper in the form feeders_gas_flow.heel() takes."""
    w = WF
    return {"R": w["hopper_R"], "r0": w["hopper_r0"], "theta": w["hopper_theta"],
            "gap": w["shoe_h"] - w["tube_in_shoe"], "tube": w["hopper_tube"], "vol_ml": wf_hopper_volume_ml(),
            "shoe_r": w["shoe_bore_r"],
            "note": "hopper tube ends 3 mm over the disc inside the fixed shoe; the shoe's walls limit the heap"}


def _revolve_profile(pts, cx, cy):
    """Solid of revolution about the vertical axis through (cx, cy) from a closed (r, z) profile."""
    wp = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return wp.val().translate(cq.Vector(cx, cy, 0))


def weighing_feeder(M, origin, state=5, name="Weighing feeder"):
    """Parts of the lab-built weighing feeder with its local origin (pad bottom center) at `origin`."""
    w, z = WF, wf_levels()
    ox, oy, oz = origin
    T = lambda s: s.translate(cq.Vector(ox, oy, oz))           # noqa: E731
    P = []
    hx = w["groove_r"]                                              # hopper axis over the groove, at +X
    px = -w["groove_r"]                                             # pickup half a turn later, at -X
    ph, pw = w["pad"][0] / 2, w["pad"][1] / 2
    P.append(M.Part(f"{name}: isolation pad (10 mm neoprene)", "feed", COLF["rubber"], state,
                    T(_box(-ph, ph, -pw, pw, 0, z["pad1"])), material="rubber", grade="M", src="fg"))
    base = _box(-ph, ph, -pw, pw, z["pad1"], z["base1"])
    P.append(M.Part(f"{name}: base plate", "feed", COLF["al"], state, T(base), material="al", grade="M", src="fg"))
    so = [_cylz(sx * w["standoff_at"], sy * w["standoff_at"], z["base1"], z["floor0"], w["standoff_r"])
          for sx in (-1, 1) for sy in (-1, 1)]
    P.append(M.Part(f"{name}: standoffs (4)", "feed", COLF["steel"], state, T(_fuse(*so)), material="al",
                    grade="M", src="fg"))
    fh = w["floor"][0] / 2
    floor = _box(-fh, fh, -fh, fh, z["floor0"], z["floor1"])
    floor = floor.cut(_cylz(0, 0, z["floor0"] - 1, z["floor1"] + 1, 4.0))                 # shaft and lip seal
    floor = floor.cut(_cylz(0, 0, z["floor0"] - 1, z["floor0"] + 2.5, 11.25))             # boss recess
    P.append(M.Part(f"{name}: housing floor with shaft seal", "feed", COLF["al"], state, T(floor), material="al",
                    grade="M", src="fg"))
    P.append(M.Part(f"{name}: stepper (Pololu 2267, NEMA 17, 42 x 38)", "feed", COLF["motor"], state,
                    T(nema17((0, 0, z["floor0"]))), mass=NEMA17["mass"], grade=NEMA17["grade"],
                    src=NEMA17["src"]))
    disc = _cylz(0, 0, z["disc0"], z["disc1"], w["disc_d"] / 2)
    disc = disc.cut(_cylz(0, 0, z["disc1"] - w["groove_d"], z["disc1"] + 1, w["groove_r"] + w["groove_w"] / 2).cut(
        _cylz(0, 0, z["disc1"] - w["groove_d"] - 1, z["disc1"] + 2, w["groove_r"] - w["groove_w"] / 2)))
    disc = disc.cut(_cylz(0, 0, z["disc0"] - 1, z["disc1"] + 1, NEMA17["shaft_d"] / 2))
    P.append(M.Part(f"{name}: grooved disc (groove 2 x 1 at R 40)", "feed", COLF["steel"], state, T(disc),
                    material="ss", grade="M", src="fg"))
    hs = w["housing"] / 2
    wt = w["wall"]
    shell = _box(-hs, hs, -hs, hs, z["floor1"], z["wall1"]).cut(
        _box(-hs + wt, hs - wt, -hs + wt, hs - wt, z["floor1"] - 1, z["wall1"] + 1))
    # ports: powder out and gas in on the left wall, cable gland on the back wall
    shell = shell.cut(_cyl((-hs - 1, 0, z["disc1"] + 26), (1, 0, 0), 6.5, wt + 2))
    shell = shell.cut(_cyl((-hs - 1, 50, z["wall1"] - 40), (1, 0, 0), 6.5, wt + 2))
    shell = shell.cut(_cyl((hx, hs + 1, z["wall1"] - 22), (0, -1, 0), 6.0, wt + 2))
    P.append(M.Part(f"{name}: housing (6 mm walls, O-ring lid)", "feed", COLF["al"], state, T(shell), material="al",
                    grade="M", src="fg"))
    lid = _box(-hs, hs, -hs, hs, z["wall1"], z["lid1"])
    P.append(M.Part(f"{name}: lid", "feed", COLF["al"], state, T(lid), material="al", grade="M", src="fg"))
    knobs = [_cylz(sx * (hs - 14), sy * (hs - 14), z["lid1"], z["lid1"] + 7.5, 12.0).fuse(
        _cylz(sx * (hs - 14), sy * (hs - 14), z["lid1"] + 7.5, z["lid1"] + 9.5, 6.0))
        for sx in (-1, 1) for sy in (-1, 1)]
    P.append(M.Part(f"{name}: lid thumb screws (4, DIN 464 M6)", "feed", COLF["steel"], state, T(_fuse(*knobs)),
                    mass=0.08, grade="B", src="din464"))
    # hopper: outlet tube, 18 deg cone (mass flow, see feeders_gas_flow), cylinder, flange
    R, r0, tw = w["hopper_R"], w["hopper_r0"], w["hopper_wall"]
    prof = [(r0, z["tube0"]), (r0 + w["tube_wall"], z["tube0"]), (r0 + w["tube_wall"], z["cone0"] - 1.0),
            (r0 + tw, z["cone0"]), (R + tw, z["cone1"]),
            (R + tw, z["cyl1"]), (w["flange_d"] / 2, z["cyl1"]), (w["flange_d"] / 2, z["flange1"]),
            (R, z["flange1"]), (R, z["cone1"]), (r0, z["cone0"])]
    hop = _revolve_profile(prof, hx, 0)
    P.append(M.Part(f"{name}: hopper (176 mL, 18 deg cone, 6 mm outlet)", "feed", COLF["hopper"], state, T(hop),
                    material="ss", grade="M", src="fg"))
    yoke = _box(hx - 6, hx + 6, -w["flange_d"] / 2, w["flange_d"] / 2, z["flange1"], z["yoke1"])
    yoke = yoke.fuse(_box(hx - 6, hx + 6, -6, 26, z["yoke1"], z["cell0"]))
    P.append(M.Part(f"{name}: hopper yoke", "feed", COLF["steel"], state, T(yoke), material="al", grade="M",
                    src="fg"))
    # load cell along Y above the hopper: free end over the hopper axis, fixed end on a bracket on the back wall
    cell = load_cell(-0.0, 0.0, 0.0).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90)
    cell = cell.translate(cq.Vector(hx, -6.0, z["cell0"]))
    P.append(M.Part(f"{name}: load cell (TAL220B, 5 kg)", "feed", "#9e9e9e", state, T(cell), mass=TAL220B["mass"],
                    grade=TAL220B["grade"], src=TAL220B["src"]))
    brk = _box(hx - 8, hx + 8, 48, hs - wt, z["cell0"] - 40, z["cell0"])
    P.append(M.Part(f"{name}: load-cell bracket", "feed", COLF["steel"], state, T(brk), material="al", grade="M",
                    src="fg"))
    # fixed PTFE shoe around the outlet tube, riding on the disc, on an arm from the floor
    shoe = _cylz(hx, 0, z["disc1"] + 0.2, z["disc1"] + w["shoe_h"], 9.0).cut(
        _cylz(hx, 0, z["disc1"], z["disc1"] + w["shoe_h"] + 1, w["shoe_bore_r"]))
    shoe = shoe.fuse(_box(hx + 9, hs - wt, -5, 5, z["disc1"] + 2, z["disc1"] + w["shoe_h"]))
    P.append(M.Part(f"{name}: outlet shoe (PTFE) and arm", "feed", "#f0f0f0", state, T(shoe), material="pc",
                    grade="M", src="fg"))
    pick = _box(px - 8, px + 8, -7, 7, z["disc1"] + 0.3, z["disc1"] + 14).fuse(
        _cylz(px, 0, z["disc1"] + 14, z["disc1"] + 26, 3.0))
    P.append(M.Part(f"{name}: suction pickup", "feed", COLF["brass"], state, T(pick), material="brass", grade="M",
                    src="fg"))
    pts = [[px, 0, z["disc1"] + 26], [px, 0, z["disc1"] + 26 + 0.1], [-hs + 2, 0, z["disc1"] + 26]]
    return P


# ------------------------------------------------------------------------------------------------ powder lines
def polyline_radii(pts):
    """Minimum radius of curvature along a polyline (circumcircle of points ~10 mm apart), mm."""
    pts = np.asarray(pts, float)
    if len(pts) < 3:
        return float("inf")
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    rmin = float("inf")
    for i in range(1, len(pts) - 1):
        j0 = min(int(np.searchsorted(s, s[i] - 10.0)), i - 1)
        j1 = max(min(len(pts) - 1, int(np.searchsorted(s, s[i] + 10.0))), i + 1)
        a, b, c = pts[j0], pts[i], pts[j1]
        ab, bc, ca = np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(a - c)
        area2 = np.linalg.norm(np.cross(b - a, c - a))
        if area2 > 1e-9:
            rmin = min(rmin, ab * bc * ca / (2 * area2))
    return rmin


def polyline_length(pts):
    pts = np.asarray(pts, float)
    return float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())


def rise(pts):
    """Largest climb along the line in the flow direction (mm): powder must be lifted by the gas there."""
    z = np.asarray(pts, float)[:, 2]
    return float(max(0.0, z.max() - z[0])), float(z[-1] - z[0])


# ------------------------------------------------------------------------------------------------ gas-panel parts
# Local frames: flow along +X, mounting face on Z = 0 (MFC base, valve body bottom), Y across.
ALICAT = {   # Alicat BASIS 2 spec sheet DOC-SPECS-BASIS rev 19 Aug 2026, p. 3 (grade B; connector position C)
    "10": {"W": 84.0, "D": 25.4, "H": 45.7, "port_z": 14.8, "mass": 0.171, "pn": "BC-010L-N2V25A-00LV05"},
    "50": {"W": 114.8, "D": 35.0, "H": 52.3, "port_z": 14.7, "mass": 0.350, "pn": "BC-050L-N2V25A-00FV18"},
    "conn_from_outlet": 7.5, "conn_from_side": 8.3, "conn": (10.75, 4.25, 4.05), "plug_room": 20.0,
}
ASCO = {     # ASCO 8262/8263 H-series catalog p. 34, construction ref 4 (1/4 NPT), 8262H022 24/DC (grade B)
    "L": 40.0, "W": 43.0, "H": 75.0, "port_z": 9.0, "K": 44.0, "hub": 19.0, "coil_l": 40.0, "mass": 0.46,
    "pn": "8262H022 24/DC",
}
RMC = {      # Dwyer Bulletin F-43 rev 26, fig. 2 (grade B; valve knob C)
    "A": 384.2, "J": 50.8, "K": 390.5, "L": 57.15, "F": 63.5, "H": 50.0, "G": 36.5, "knob": 100.0,
    "inlet_z": 25.4, "outlet_z": 336.6, "holes_z": (69.85, 292.15), "mass": 1.106, "pn": "RMC-104-SSV",
}
GT350 = {    # ESAB/Victor 2023 catalog p. 2-38 (overall size, mass) + scaled Cyberweld photo (grade C)
    "W": 172.5, "H": 134.9, "D": 172.7, "bonnet_d": 79.0, "gauge_bezel": 59.5, "mass": 1.70,
    "gauges": ((-37.0, 68.0), (41.0, 66.0)), "inlet": (64.0, 106.0), "outlet": (-41.0, -32.0),
    "pn": "GT350-60-580 (0781-4264)",
}
KQ2E06 = {   # SMC KQ2 catalog p. 2.1-27: bulkhead union for 6 mm tube (grade B)
    "thread": 14.0, "hex": 17.0, "L": 34.5, "hole": 15.0, "max_panel": 11.0, "mass": 0.033, "pn": "KQ2E06-00",
}


def alicat(size="10"):
    d = ALICAT[size]
    W, Dd, H = d["W"], d["D"], d["H"]
    body = _box(0, W, -Dd / 2, Dd / 2, 0, H)
    # top cover sits slightly inside the flow block at both ends (assumption, see FIDELITY)
    body = body.cut(_box(-1, 3, -Dd / 2 - 1, Dd / 2 + 1, H - 6, H + 1)).cut(
        _box(W - 3, W + 1, -Dd / 2 - 1, Dd / 2 + 1, H - 6, H + 1))
    for x0, dirn in ((0.0, (1, 0, 0)), (W, (-1, 0, 0))):
        body = body.cut(_cyl((x0, 0, d["port_z"]), dirn, 8.5, 14))           # 3/8 NPT ports (tap drill)
    a = ALICAT
    cx = W - a["conn_from_outlet"]
    cy = -Dd / 2 + a["conn_from_side"]
    cw, cdp, ch = a["conn"]
    conn = _box(cx - cw / 2, cx + cw / 2, cy - cdp / 2, cy + cdp / 2, H, H + ch)
    return body.fuse(conn)


def asco_8262():
    d = ASCO
    body = _box(0, d["L"], -d["L"] / 2, d["L"] / 2, 0, 22.0)                     # brass body, ports 9 mm up
    for x0, dirn in ((0.0, (1, 0, 0)), (d["L"], (-1, 0, 0))):
        body = body.cut(_cyl((x0, 0, d["port_z"]), dirn, 5.6, 12))           # 1/4 NPT (tap drill)
    coil = _box(d["L"] / 2 - d["coil_l"] / 2, d["L"] / 2 + d["coil_l"] / 2, -d["W"] / 2, d["W"] / 2, 22.0, 66.0)
    nut = _cylz(d["L"] / 2, 0, 66.0, d["H"], 9.0)
    hub = _cyl((d["L"] / 2 + d["coil_l"] / 2, 0, d["port_z"] + d["K"]), (1, 0, 0), 8.0, d["hub"])
    return _fuse(body, coil, nut, hub)


def rmc_104():
    """Rotameter standing on its back face (Z = 0 is the back, Z up the depth), length along +X (its height)."""
    d = RMC
    back = _box(0, d["A"], -d["J"] / 2, d["J"] / 2, 0, d["G"])
    front = _box(-3.0, d["K"] - 3.0, -d["L"] / 2, d["L"] / 2, d["G"], d["F"])
    tube = _cyl((40, 0, d["F"] - 12), (1, 0, 0), 9, 300)                       # sight tube (estimate)
    knob = _cyl((d["inlet_z"], 0, d["G"]), (0, 0, 1), 9.0, d["knob"] - d["G"])  # valve knob, tip 100 mm out (C)
    return _fuse(back, front, knob).cut(tube)


def gt350():
    """Regulator: body center at the origin; bonnet axis along +Z (out of the panel); gauges up (+Y)."""
    d = GT350
    body = _cylz(0, 0, 40.0, 120.0, d["bonnet_d"] / 2)                          # bonnet
    body = body.fuse(_cylz(0, 0, 120.0, 150.0, 16.0)).fuse(_cylz(0, 0, 150.0, d["D"], 22.0))   # knob
    body = body.fuse(_box(-45, 45, -40, 40, 0.0, 60.0))                         # forged body (estimate from photo)
    for gx, gy in d["gauges"]:
        body = body.fuse(_cylz(gx, gy, 22.0, 52.0, d["gauge_bezel"] / 2)).fuse(
            _cyl((gx * 0.5, gy * 0.5, 30.0), (gx, gy, 0), 6.0, math.hypot(gx, gy) * 0.5))
    body = body.fuse(_cyl((45, 0, 30.0), (1, 0, 0), 9.0, d["inlet"][1] - 45))    # inlet stem to the CGA 580 nipple
    body = body.fuse(_cyl((d["inlet"][0], 0, 30.0), (1, 0, 0), 16.0, 14.0))      # CGA 580 nut (1-1/8 in. hex)
    ox, oy = d["outlet"]
    body = body.fuse(_cyl((-30, -20, 30.0), (ox + 30, oy + 20, 0), 8.0, 25.0))   # outlet, 40 deg below horizontal
    return body


def kq2e06(t_panel=3.0):
    """Bulkhead union through a panel: axis along +Z from the panel's back face (Z = 0) to the front."""
    d = KQ2E06
    z0 = -(d["L"] - t_panel) / 2
    body = _cylz(0, 0, z0, z0 + d["L"], 6.0)
    nuts = [cq.Solid.makeCylinder(d["hex"] / 2 / math.cos(math.pi / 6), 5.0, cq.Vector(0, 0, zz), cq.Vector(0, 0, 1))
            for zz in (-5.0, t_panel)]
    return _fuse(body, *nuts)


def frame_matrix(origin, u, v, w):
    """4x4 matrix mapping local (x, y, z) to world origin + x u + y v + z w."""
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = u, v, w, origin
    return T


def place(shape, T):
    """Rigid placement of a CadQuery shape by a 4x4 rotation + translation matrix."""
    from OCP.gp import gp_Trsf
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    tr = gp_Trsf()
    tr.SetValues(*[float(T[i, j]) for i in range(3) for j in range(4)])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())


def to_world(T, p):
    return (T @ np.array([p[0], p[1], p[2], 1.0]))[:3]


# Gas panel layout in the panel's own frame: u right, v up, w out of the front face; origin at the front face's
# bottom-left corner. Designed here (M) around the makers' outlines above. Flow: cylinder pigtail -> regulator ->
# main valve -> manifold -> purge valve -> rotameter (behind the panel, through-panel ports) and carrier and shield
# valves -> MFCs on two shelves -> bulkhead unions along the top edge. Shelf 2 keeps room for two more carrier MFCs.
GP = {"PU": 600.0, "PV": 520.0, "t": 3.0,
      "reg": (95.0, 100.0),
      "valves_u": (275.0, 335.0, 395.0, 455.0), "valve_v0": 60.0,
      "rmc_u": 545.0, "rmc_v0": 30.0,
      "shelves_v": (225.0, 345.0), "shelf_u": (15.0, 480.0), "shelf_d": 62.0, "shelf_flange": 30.0,
      "mfc": (("10", 30.0, 0), ("10", 175.0, 0), ("10", 320.0, 0), ("50", 30.0, 1)),
      "fitting_l": 20.0,                      # 3/8 NPT x 6 mm push-in adapter past the MFC port face (estimate)
      "outlets_u": (60.0, 140.0, 220.0, 300.0, 380.0, 460.0), "outlet_v": 490.0}
GP_NAMES = ("main", "purge", "carrier", "shield")
GP_OUT = ("carrier 1", "carrier 2", "carrier 3", "shield / center gas", "chamber purge", "spare (plugged)")
GP_MFC = ("carrier 1", "carrier 2", "carrier 3", "shield")


def gas_panel_local():
    """The panel's parts in its own frame: list of (label, shape, kwargs)."""
    g = GP
    out = []
    plate = _box(0, g["PU"], 0, g["PV"], -g["t"], 0)
    for uu in g["outlets_u"]:
        plate = plate.cut(_cylz(uu, g["outlet_v"], -10, 10, KQ2E06["hole"] / 2))
    ru0, rv0 = g["rmc_u"], g["rmc_v0"]
    for vz, dia in ((RMC["inlet_z"], 23.8), (RMC["outlet_z"], 23.8), (RMC["holes_z"][0], 10.3),
                    (RMC["holes_z"][1], 10.3)):                           # Dwyer surface-mount holes (F-43)
        plate = plate.cut(_cylz(ru0, rv0 + vz, -10, 10, dia / 2))
    for cu, cv in ((15, 15), (g["PU"] - 15, 15), (15, g["PV"] - 15), (g["PU"] - 15, g["PV"] - 15)):
        plate = plate.cut(_cylz(cu, cv, -10, 10, 3.3))                       # M6 mounting holes
    out.append(("panel plate (3 mm aluminum)", plate, dict(material="al", grade="M", src="fg", color="panel")))
    ru, rv = g["reg"]
    out.append((f"two-stage argon regulator (Victor {GT350['pn']}, on a CGA 580 pigtail)",
                gt350().translate(cq.Vector(ru, rv, 0)),
                dict(mass=GT350["mass"], grade="C", src="gt350", color="brass")))
    brk = _box(ru - 5, ru + 45, rv - 70, rv - 40, 0, 60).fuse(_box(ru - 5, ru + 45, rv - 70, rv - 40, 0, 3))
    out.append(("regulator bracket", brk, dict(material="steel", grade="M", src="fg", color="steel")))
    for nm, uu in zip(GP_NAMES, g["valves_u"]):
        v = asco_8262().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90).translate(cq.Vector(uu, g["valve_v0"], 0))
        out.append((f"solenoid valve, {nm} (ASCO {ASCO['pn']}, NC)", v,
                    dict(mass=ASCO["mass"], grade="B", src="asco", color="valve")))
    rm = rmc_104().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90).translate(cq.Vector(ru0, rv0, 0))
    out.append((f"purge rotameter (Dwyer {RMC['pn']}, 40-400 SCFH)", rm,
                dict(mass=RMC["mass"], grade="B", src="dwyer", color="rmc")))
    u0, u1 = g["shelf_u"]
    for k, sv in enumerate(g["shelves_v"]):
        sh = _box(u0, u1, sv - 3, sv, 0, g["shelf_d"]).fuse(_box(u0, u1, sv - g["shelf_flange"], sv, 0, 3))
        out.append((f"MFC shelf {k + 1}", sh, dict(material="al", grade="M", src="fg", color="steel")))
    for (size, uu, row), lab in zip(g["mfc"], GP_MFC):
        a = ALICAT[size]
        m = alicat(size).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90).translate(
            cq.Vector(uu, g["shelves_v"][row], g["shelf_d"] / 2))
        out.append((f"MFC, {lab} (Alicat BASIS {a['pn']})", m, dict(mass=a["mass"], grade="B", src="alicat",
                                                                    color="mfc")))
    bh = [kq2e06(g["t"]).translate(cq.Vector(uu, g["outlet_v"], -g["t"])) for uu in g["outlets_u"]]
    out.append((f"bulkhead unions ({len(bh)}, SMC {KQ2E06['pn']})", _fuse(*bh),
                dict(mass=len(bh) * KQ2E06["mass"], grade="B", src="smc_kq2", color="brass")))
    return out


def gas_panel_ports():
    """Named connection points in the panel frame (for hoses leaving the panel): bulkhead backs (w < 0)."""
    g = GP
    return {nm: (uu, g["outlet_v"], -g["t"] - (KQ2E06["L"] - g["t"]) / 2) for nm, uu in zip(GP_OUT, g["outlets_u"])}


def gas_panel_parts(M, T, state=6, name="Gas panel"):
    """Gas panel parts placed by the 4x4 matrix T (panel frame -> world)."""
    P = []
    for lab, shp, kw in gas_panel_local():
        kw = dict(kw)
        col = COLF.get(kw.pop("color"), "#999999")
        P.append(M.Part(f"{name}: {lab}", "gas", col, state, place(shp, T), **kw))
    return P
