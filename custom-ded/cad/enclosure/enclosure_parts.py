"""CuDED-1 enclosure subsystem built from real parts (issue 520, CAD fidelity 5 of 6).

The steel Class 1 chamber, its door with the window, glove ports, gloves, hinges, clamps, gasket and interlock
switches, the argon diffuser, the exhaust and O2 sample ports, the relief and check valves, and the exhaust train in
the lower bay (HEPA unit, hose, duct to the building) plus the chamber's O2 analyzer.

`model.py` loads this file by path (no package import) and passes itself in as `M`, so the geometry helpers
(`M.box`, `M.cylz`, `M.Part`...) and the layout parameters (`M.V`, `M.D`) are the model's own. Every dimension here
has a source key in `SRC` (a maker's CAD, drawing or data sheet, with the date it was read), comes from the model,
or is labeled an estimate. Vendor files are never committed; their URLs and sha256 are in `sources.csv`, and the
parts here are this folder's own reconstructions from the dimensions read.

Entry points used by model.py and checks.py:
    chamber_parts(M)        state 7: chamber shell, door and everything on it, diffuser, ports, valves, light
    exhaust_parts(M)        state 6: exhaust hose, HEPA unit, duct stub, O2 analyzer and its sample line
    swap(M, ps, state)      drops main's envelope versions of the state-6 parts and adds exhaust_parts()
    door_hinge(M), door_swing_radius(M), glove_ports(M), DOOR_OPEN_DEG, GLOVE_REACH_MM, GLOVE_REACH_SRC,
    JOINTS, CHANGES
"""
from __future__ import annotations

import math

import numpy as np

# ------------------------------------------------------------------------------------------------ sources
READ = "2026-12-17"
SRC = {
    "model": "this model (computed)",
    "estimate": "estimate",
    "design": "custom-ded/design/parts-for-cad.md v2 (design worker, 2026-12-16)",
    "gn128": "Ganter GN 128-100-ST weld-on hinge: maker's STEP (JW Winco CDN) and sheet "
             "https://live-katalog.ganternorm.com/pdf/ganter/en/128.pdf (read 2026-12-17)",
    "din444": "DIN 444-M8-50 swing bolt (Ganter): maker's STEP (JW Winco CDN) and sheet "
              "https://live-katalog.ganternorm.com/pdf/ganter/en/444.pdf (read 2026-12-17)",
    "gn5336": "Ganter GN 5336-40-M8-D-MT star knob, sheet https://live-katalog.ganternorm.com/pdf/ganter/en/5336.pdf "
              "(read 2026-12-17)",
    "d4ns": "Omron D4NS-2CF and D4DS-K1 key, data sheet C23I-E-01 p. 8 and p. 11 "
            "https://assets.omron.com/m/7967720f50378da1/original/D4NS_D4NS-SK_Datasheet_en_201507_C23I-E-01_rev8-pdf.pdf "
            "(read 2026-12-17)",
    "sheet": "SendCutSend mild steel and bend data https://sendcutsend.com/materials/mild-steel/ and "
             "https://sendcutsend.com/guidelines/bending/ (11 ga = 0.120 in. = 3.05 mm; read 2026-12-17)",
}

# parts on main that this file replaces (dropped by name prefix wherever they come from)
REPLACES = ("HEPA exhaust housing", "Exhaust hose 3/4 in. to HEPA", "Exhaust elbow at the port",
            "O2 analyzer (outside right side)")

CHANGES = []          # (title, text) pairs appended to model.CHANGES; filled in below next to each decision
JOINTS = []           # designed contacts for checks.py, (name fragment A, name fragment B, why)


def _change(title, text):
    CHANGES.append((title + " (issue 520)", text))


def _joint(a, b, why):
    JOINTS.append((a, b, why))


# ------------------------------------------------------------------------------------------------ helpers
def _ycyl(M, x, y, z, r, length):
    """Cylinder along +Y from (x, y, z)."""
    return M.cyl((x, y, z), (0, 1, 0), r, length)


def _xcyl(M, x, y, z, r, length):
    return M.cyl((x, y, z), (1, 0, 0), r, length)


def _rbox(M, x0, x1, y0, y1, z0, z1, r, axis="|Y"):
    """Box with the four edges parallel to `axis` rounded to radius r."""
    import cadquery as cq
    w = cq.Workplane().add(M.box(x0, x1, y0, y1, z0, z1)).edges(axis).fillet(r)
    return w.solids().val()


def _hex(M, p, d, af, length):
    """Hexagonal prism (a fitting's hex, across flats `af`) from point p along unit axis d (one of +-X, +-Y, +-Z)."""
    import cadquery as cq
    d = tuple(float(v) for v in d)
    planes = {(1, 0, 0): "YZ", (-1, 0, 0): "YZ", (0, 1, 0): "XZ", (0, -1, 0): "XZ", (0, 0, 1): "XY", (0, 0, -1): "XY"}
    pl = cq.Plane(origin=tuple(p), xDir=(0, 0, 1) if abs(d[2]) < 0.5 else (1, 0, 0), normal=d)
    w = cq.Workplane(pl).polygon(6, af / math.cos(math.pi / 6)).extrude(length)
    assert d in planes
    return w.solids().val()


def _tube_ring(M, x0, x1, z0, z1, y0, y1, s, t):
    """Rectangular frame of square tube s x s x t (hollow), outer edges x0..x1, z0..z1, lying in y0..y1."""
    def bar(a0, a1, b0, b1, along):
        outer = M.box(a0, a1, y0, y1, b0, b1)
        if along == "x":
            inner = M.box(a0 - 1, a1 + 1, y0 + t, y1 - t, b0 + t, b1 - t)
        else:
            inner = M.box(a0 + t, a1 - t, y0 + t, y1 - t, b0 - 1, b1 + 1)
        return outer.cut(inner)
    bars = [bar(x0, x1, z0, z0 + s, "x"), bar(x0, x1, z1 - s, z1, "x"),
            bar(x0, x0 + s, z0 + s, z1 - s, "z"), bar(x1 - s, x1, z0 + s, z1 - s, "z")]
    return M.fuse(*bars)


# ------------------------------------------------------------------------------------------------ the chamber shell
# The walls are 11 ga (3.05 mm) mild steel, welded to the 10 mm floor plate and to each other (gas-tight seams). The
# roof plate with the Z tower and bellows collar lifts off: the walls' top edges are bent inward into 20 mm flanges
# (an inside bend radius of one thickness, sheet), and the roof bolts down onto a silicone sponge strip on them, so the
# walls' flanges stop GASKET_ROOF under the roof. The front plate is widened to the frame's inner faces (X 40-960) so
# the hinges, clamps and interlock switches have a face to weld or bolt to beside the door.
GASKET_ROOF = 3.0          # compressed roof strip (6 mm sponge at 50 %; Rogers BISCO HT-800 class, estimate)
FLANGE = 20.0              # bent-in top flange (sheet: 11 ga minimum flange is about 0.4 in., so 20 mm is easy)
FACE_X = (40.0, 960.0)     # front plate spans between the frame posts' inner faces
OPEN_R = 25.0              # door-opening corner radius (laser cut)
BOLT_PITCH = 100.0         # M6 roof screws on 100 mm centers (estimate)

_change("Chamber roof joint", "The walls' top edges are bent inward into 20 mm flanges and the removable roof plate "
        "seals on a silicone sponge strip on them (3 mm compressed); main's walls ran straight up into the roof.")
_change("Front plate", "Widened from the chamber's inside width (X 75-925) to the frame posts' inner faces "
        "(X 40-960) so the hinges, door clamps and interlock switches have a face beside the door; the door "
        "opening has R 25 corners.")


def door_opening(M):
    hx = M.V("head_x")
    z0, z1 = M.V("ch_z0"), M.V("ch_z1")
    ox0, ox1 = hx - M.V("door_w") / 2, hx + M.V("door_w") / 2
    oz0 = (z0 + z1) / 2 - M.V("door_h") / 2
    return ox0, ox1, oz0, oz0 + M.V("door_h")


def roof_bolts(M):
    """M6 roof-screw positions on the walls' top flanges, 10 mm in from the walls' inner faces."""
    x0, x1, y0, y1 = (M.V(k) for k in ("ch_x0", "ch_x1", "ch_y0", "ch_y1"))
    e = FLANGE / 2
    pts = []
    nx = max(1, int(round((x1 - x0 - 2 * e) / BOLT_PITCH)))
    ny = max(1, int(round((y1 - y0 - 2 * e) / BOLT_PITCH)))
    for i in range(nx + 1):
        x = x0 + e + i * (x1 - x0 - 2 * e) / nx
        pts += [(x, y0 + e), (x, y1 - e)]
    for j in range(1, ny):
        y = y0 + e + j * (y1 - y0 - 2 * e) / ny
        pts += [(x0 + e, y), (x1 - e, y)]
    return pts


def _shell(M, holes):
    """Walls, front plate and their bent top flanges; `holes` maps a wall name to a list of cutting solids."""
    x0, x1, y0, y1, z0, z1 = (M.V(k) for k in ("ch_x0", "ch_x1", "ch_y0", "ch_y1", "ch_z0", "ch_z1"))
    wt = M.V("wall_t")
    zt = z1 - GASKET_ROOF          # top of the flanges
    parts = []

    def cut(s, key):
        for h in holes.get(key, []):
            s = s.cut(h)
        return s

    def flange_holes(s):
        for bx, by in roof_bolts(M):
            s = s.cut(M.cylz(bx, by, zt - wt - 1, zt + 1, 3.4))
        return s

    src_w = "design M2 (3 mm steel sheet; 11 ga is 3.05 mm, sheet); welded to the floor plate, bent-in top flange " \
            "on the roof gasket (this model)"
    lw = M.box(x0 - wt, x0, y0, y1 + wt, z0, zt).fuse(M.box(x0, x0 + FLANGE, y0, y1, zt - wt, zt))
    parts.append(M.Part("Chamber left wall (3 mm)", "encl", M.COL["encl"], 7, flange_holes(cut(lw, "left")),
                        material="steel", grade="M", src=src_w))
    rw = M.box(x1, x1 + wt, y0, y1 + wt, z0, zt).fuse(M.box(x1 - FLANGE, x1, y0, y1, zt - wt, zt))
    parts.append(M.Part("Chamber right wall (3 mm)", "encl", M.COL["encl"], 7, flange_holes(cut(rw, "right")),
                        material="steel", grade="M", src=src_w))
    bw = M.box(x0, x1, y1, y1 + wt, z0, zt).fuse(M.box(x0 + FLANGE, x1 - FLANGE, y1 - FLANGE, y1, zt - wt, zt))
    parts.append(M.Part("Chamber back wall (3 mm)", "encl", M.COL["encl"], 7, flange_holes(cut(bw, "back")),
                        material="steel", grade="M", src=src_w))
    ox0, ox1, oz0, oz1 = door_opening(M)
    fp = M.box(FACE_X[0], FACE_X[1], y0 - wt, y0, z0, zt).fuse(
        M.box(x0 + FLANGE, x1 - FLANGE, y0, y0 + FLANGE, zt - wt, zt))
    fp = fp.cut(_rbox(M, ox0, ox1, y0 - wt - 5, y0 + 5, oz0, oz1, OPEN_R))
    parts.append(M.Part("Chamber front plate with door opening (face to X 40-960)", "encl", M.COL["encl"], 7,
                        flange_holes(cut(fp, "front")), material="steel", grade="M",
                        src="design (opening 750 x 500); R 25 corners, face widened for the door hardware, bent-in "
                            "top flange (this model)"))
    # roof gasket: closed-cell silicone sponge strip on the flanges, compressed under the roof plate
    ring = M.box(x0, x1, y0, y1, zt, z1).cut(M.box(x0 + FLANGE, x1 - FLANGE, y0 + FLANGE, y1 - FLANGE, zt - 1, z1 + 1))
    for bx, by in roof_bolts(M):
        ring = ring.cut(M.cylz(bx, by, zt - 1, z1 + 1, 3.4))
    parts.append(M.Part("Chamber roof gasket (silicone sponge strip 20 x 6, compressed to 3)", "encl", "#c0392b", 7,
                        ring, mass=0.15, grade="D",
                        src="estimate (closed-cell silicone sponge strip, 20 mm wide, 6 mm thick at 50 % compression)"))
    _joint("Chamber roof gasket", "Chamber roof plate", "gasket under the roof plate")
    _joint("Chamber roof gasket", "Chamber left wall", "gasket on the flange")
    _joint("Chamber roof gasket", "Chamber right wall", "gasket on the flange")
    _joint("Chamber roof gasket", "Chamber back wall", "gasket on the flange")
    _joint("Chamber roof gasket", "Chamber front plate", "gasket on the flange")
    for a in ("left", "right", "back"):
        _joint(f"Chamber {a} wall", "Chamber front plate", "flange corner seam (welded)")
    _joint("Chamber left wall", "Chamber back wall", "flange corner seam (welded)")
    _joint("Chamber right wall", "Chamber back wall", "flange corner seam (welded)")
    return parts


# ------------------------------------------------------------------------------------------------ the door
GASKET_T = 4.0       # door gasket compressed thickness (6.4 mm sponge at about 35 %; see DOOR_GASKET)
DOOR_SKIN = 3.0      # design M2
DOOR_TUBE = 25.0     # design M2 (25 x 25 tube; 2 mm wall, estimate)
DOOR_TUBE_T = 2.0
OVERLAP = 25.0       # the door overlaps the opening by one tube width on every side
DOOR_OPEN_DEG = 100  # the swing the checks sweep (the door's face meets the front plate near 145 degrees)
# parts that swing out of the way before the door opens (the clamps), left out of the door-swing check
SWING_EXCLUDE = ("Door hinges", "Door clamp swing bolts", "Door clamp star knobs")
DOOR_GASKET = {"w": 12.7, "t_free": 6.4, "t": GASKET_T, "src": "estimate (closed-cell silicone sponge strip "
               "1/2 x 1/4 in. with adhesive backing, compressed about 35 %)"}


def door_geom(M):
    ox0, ox1, oz0, oz1 = door_opening(M)
    yf = M.V("ch_y0") - M.V("wall_t")          # front plate's outer face
    yb = yf - GASKET_T                         # door frame's back face
    yt = yb - DOOR_TUBE                        # door frame's front face = skin's back face
    yo = yt - DOOR_SKIN                        # door's outer face
    return {"ox0": ox0, "ox1": ox1, "oz0": oz0, "oz1": oz1, "yf": yf, "yb": yb, "yt": yt, "yo": yo,
            "dx0": ox0 - OVERLAP, "dx1": ox1 + OVERLAP, "dz0": oz0 - OVERLAP, "dz1": oz1 + OVERLAP}


# Ganter GN 128-100-ST weld-on lift-off hinge (maker's STEP, read 2026-12-17): barrel d1 = 16, pin d2 = 10, l = 100;
# the fixed half carries the pin and is 48.9 mm long with its dome, a 2.25 mm washer (Ø15), then the loose half
# 48.9 mm; each half has a teardrop weld tab reaching s1 = 20 mm across the barrel, i.e. 12 mm from the pin axis
# (tab tip 1-3 mm thick). The fixed halves' tabs are welded to the front plate, the door halves' tabs to the door's
# left tube, so the pin axis sits 12 mm in front of the front plate and 12 mm left of the door.
HINGE = {"r": 8.0, "pin_r": 5.0, "l": 100.0, "half": 48.875, "washer": 2.25, "washer_r": 7.5, "tab": 12.0,
         "tab_tip": 1.0, "pin_in": 25.0, "dome": 8.0}
_change("Door hinges", "Two Ganter GN 128-100-ST weld-on lift-off hinges (maker's STEP) replace the 12 x 80 mm "
        "envelopes; the pin axis is 12 mm in front of the front plate and 12 mm left of the door's edge.")


def door_hinge(M):
    """The hinges' pin axis (X, Y)."""
    g = door_geom(M)
    return (g["dx0"] - HINGE["tab"], g["yf"] - HINGE["tab"])


def hinge_z(M):
    g = door_geom(M)
    return (g["dz0"] + 70.0, g["dz1"] - 70.0)          # the joint between the halves (estimate: 70 mm in)


def _teardrop(M, ax, ay, z0, z1, direction):
    """Barrel Ø16 plus its weld tab toward `direction` ((1, 0) = +X, (0, 1) = +Y), z0..z1 along Z."""
    import cadquery as cq
    r, tip, tt = HINGE["r"], HINGE["tab"], HINGE["tab_tip"]
    phi = math.acos(r / tip)
    ux, uy = direction
    vx, vy = -uy, ux
    pts = [(r * math.cos(phi), r * math.sin(phi)), (tip, tt), (tip, -tt), (r * math.cos(phi), -r * math.sin(phi))]
    world = [(ax + px * ux + py * vx, ay + px * uy + py * vy) for px, py in pts]
    tab = cq.Workplane("XY", origin=(0, 0, z0)).polyline(world).close().extrude(z1 - z0).solids().val()
    return M.cylz(ax, ay, z0, z1, r).fuse(tab)


def hinge_parts(M):
    import cadquery as cq
    ax, ay = door_hinge(M)
    h = HINGE
    fixed, door = [], []
    for zj in hinge_z(M):
        # fixed half (below the joint): barrel with a domed end, the washer, and the pin up into the loose half
        fb = _teardrop(M, ax, ay, zj - h["half"] + h["dome"], zj, (0, 1))
        dome = cq.Solid.makeSphere(h["r"], cq.Vector(ax, ay, zj - h["half"] + h["dome"]), angleDegrees1=-90,
                                   angleDegrees2=0)
        fb = fb.fuse(dome)
        fb = fb.fuse(M.cylz(ax, ay, zj, zj + h["washer"], h["washer_r"]))
        fb = fb.fuse(M.cylz(ax, ay, zj + h["washer"], zj + h["washer"] + h["pin_in"], h["pin_r"]))
        fixed.append(fb)
        # loose half (on the door): bored for the pin, domed top
        z0 = zj + h["washer"]
        top = z0 + h["half"] - h["dome"]
        db = _teardrop(M, ax, ay, z0, top, (1, 0))
        db = db.fuse(cq.Solid.makeSphere(h["r"], cq.Vector(ax, ay, top), angleDegrees1=0, angleDegrees2=90))
        db = db.cut(M.cylz(ax, ay, z0 - 1, z0 + h["pin_in"] + 1, h["pin_r"] + 0.05))
        door.append(db)
    src = SRC["gn128"]
    return [M.Part("Door hinges, fixed halves (2, Ganter GN 128-100-ST)", "encl", "#5d6166", 7, M.fuse(*fixed),
                   material="steel", grade="A", src=src),
            M.Part("Door hinges, door halves (2, Ganter GN 128-100-ST)", "encl", "#5d6166", 7, M.fuse(*door),
                   group="door", material="steel", grade="A", src=src)]


_joint("Door hinges, fixed", "Chamber front plate", "hinge tab welded to the front plate")
_joint("Door hinges, door", "Front door", "hinge tab welded to the door's left tube")
_joint("Door hinges, fixed", "Door hinges, door", "pin in its barrel")


# Door clamps on the latch side: a DIN 444-M8-50 swing bolt (maker's STEP: eye Ø18 x 9 on an Ø8 pin, 50 mm from the
# eye's center to the bolt's end, 32 mm of thread) pivots on a clevis welded to the front plate and swings down into a
# slotted lug welded to the door's right tube; a Ganter GN 5336-40-M8-D star knob (Ø40, 25 high, Ø14 hub 12.5 long)
# pulls the door onto its gasket. Two clamps plus the two hinges close the door; each M8 bolt is good for several kN.
SWING = {"eye_r": 9.0, "eye_s": 9.0, "pin_r": 4.0, "l1": 50.0, "thread": 32.0, "d": 8.0,
         "knob_d": 40.0, "knob_h": 25.0, "hub_d": 14.0, "hub_h": 12.5, "lug_t": 6.0, "clevis_t": 5.0}
_change("Door clamps", "Two swing-bolt clamps (DIN 444-M8-50 with GN 5336 star knobs) on the latch side close the door "
        "on its gasket; main's door had no latch. Toggle clamps were tried and don't fit the 60 mm between the "
        "door and the frame post.")


def clamp_xz(M):
    g = door_geom(M)
    xb = g["dx1"] + 18.0                                   # bolt line, 18 mm right of the door's edge
    return xb, (g["dz0"] + 60.0, g["dz1"] - 60.0)


def clamp_parts(M):
    g = door_geom(M)
    s = SWING
    xb, zs = clamp_xz(M)
    yp = g["yf"] - 11.0                                    # pivot: the eye clears the front plate by 2 mm
    bolts, knobs, clevises, lugs = [], [], [], []
    for zc in zs:
        eye = _xcyl(M, xb - s["eye_s"] / 2, yp, zc, s["eye_r"], s["eye_s"]).cut(
            _xcyl(M, xb - 10, yp, zc, s["pin_r"], 20))
        shank = _ycyl(M, xb, yp - s["l1"], zc, s["d"] / 2, s["l1"] - s["eye_r"] + 1)
        bolts.append(eye.fuse(shank))
        # star knob seated on the lug's front face (modeled as its Ø40 envelope and hub)
        yl = g["yo"]                                       # lug flush with the door's outer face
        hub = _ycyl(M, xb, yl - s["hub_h"], zc, s["hub_d"] / 2, s["hub_h"])
        star = _ycyl(M, xb, yl - s["knob_h"], zc, s["knob_d"] / 2, s["knob_h"] - s["hub_h"])
        knobs.append(hub.fuse(star).cut(_ycyl(M, xb, yl - s["knob_h"] - 1, zc, s["d"] / 2 + 0.05, s["knob_h"] + 2)))
        # clevis: two 5 mm lugs either side of the eye, with the pin; welded to the front plate
        c = []
        for side in (-1, 1):
            x_in = xb + side * (s["eye_s"] / 2 + 0.5)
            xa, xz = sorted((x_in, x_in + side * s["clevis_t"]))
            c.append(M.box(xa, xz, yp - 13, g["yf"], zc - 15, zc + 15))
        pin = _xcyl(M, xb - s["eye_s"] / 2 - 0.5 - s["clevis_t"] - 2, yp, zc, s["pin_r"],
                    s["eye_s"] + 1 + 2 * s["clevis_t"] + 4)
        clevises.append(M.fuse(*c, pin))
        # slotted lug on the door's right tube: 6 mm plate, slot 9 wide open downward
        lug = M.box(g["dx1"], xb + 12, yl, yl + s["lug_t"], zc - 18, zc + 18)
        lug = lug.cut(M.box(xb - 4.5, xb + 4.5, yl - 1, yl + s["lug_t"] + 1, zc - 19, zc))
        lug = lug.cut(_ycyl(M, xb, yl - 1, zc, 4.5, s["lug_t"] + 2))
        lugs.append(lug)
    return [
        M.Part("Door clamp swing bolts (2, DIN 444-M8-50)", "encl", "#3b3f44", 7, M.fuse(*bolts), material="steel",
               grade="A", src=SRC["din444"]),
        M.Part("Door clamp star knobs (2, Ganter GN 5336-40-M8-D)", "encl", "#b9bec4", 7, M.fuse(*knobs),
               mass=2 * 0.05, grade="B", src=SRC["gn5336"]),
        M.Part("Door clamp clevises (2, welded)", "encl", "#5d6166", 7, M.fuse(*clevises), material="steel",
               grade="M", src="this model (5 mm lugs, Ø8 pin as GN 732.1 shoulder bolt)"),
        M.Part("Door clamp lugs (2, welded to the door)", "encl", "#5d6166", 7, M.fuse(*lugs), group="door",
               material="steel", grade="M", src="this model (6 mm plate, slot for M8)"),
    ]


_joint("Door clamp swing bolts", "Door clamp clevises", "eye on its pin")
_joint("Door clamp swing bolts", "Door clamp star knobs", "knob on the bolt's thread")
_joint("Door clamp swing bolts", "Door clamp lugs", "bolt in the lug's slot")
_joint("Door clamp star knobs", "Door clamp lugs", "knob seated on the lug")
_joint("Door clamp clevises", "Chamber front plate", "clevis welded to the front plate")
_joint("Door clamp lugs", "Front door", "lug welded to the door's right tube")


# Omron D4NS-2CF safety-door switch (1-conduit G1/2, 2NC/1NO slow action, plastic head; data sheet p. 8): head
# 30.2 x 30.6 x 41 above the upper mounting holes, body 31 x 31.5 x 55 below them, key slot 15.3 x 4.4 at 7.5 mm
# under the head's top; M4 mounting holes 20 apart (upper) and 22 apart 47 mm lower. The switch stands on the front
# plate right of the door with its front key slot facing out; the D4DS-K1 key (2 mm flat, base 30 x 17.5, tongue
# 13 x 28) sits on a bent bracket screwed to the door, so it enters the slot as the door closes. Setting zone: the
# key's base 0.5-3 mm from the head (data sheet p. 13); the model uses 1.5 mm.
D4NS = {"w": 31.0, "head_w": 30.2, "d": 31.5, "head_d": 30.6, "head_h": 41.0, "body_h": 55.0, "slot_w": 15.3,
        "slot_h": 4.4, "slot_z": 7.5, "conduit_r": 10.5, "conduit_l": 12.0, "gland_r": 12.0, "gland_l": 25.0}
KEY = {"base_w": 30.0, "base_l": 17.5, "tongue_w": 13.0, "tongue_l": 28.0, "t": 2.0, "gap": 1.5}
_change("Door interlocks", "The two Omron D4NS-2CF switches are drawn from Omron's dimensioned drawing with their "
        "D4DS-K1 keys on door brackets; the switch's front slot takes the key as the door closes.")


def interlock_z(M):
    g = door_geom(M)
    zc = (g["dz0"] + g["dz1"]) / 2
    return (zc - 140.0, zc + 70.0)            # switch bottoms (below and above the middle, between the clamps)


def interlock_parts(M):
    g = door_geom(M)
    d, k = D4NS, KEY
    xc = g["dx1"] + 5.0 + d["w"] / 2           # 5 mm right of the door's edge
    sw, keys, brackets = [], [], []
    for zb in interlock_z(M):
        zh = zb + d["body_h"]                   # upper mounting-hole line = top of the body
        ztop = zh + d["head_h"]
        body = M.box(xc - d["w"] / 2, xc + d["w"] / 2, g["yf"] - d["d"], g["yf"], zb, zh)
        head = M.box(xc - d["head_w"] / 2, xc + d["head_w"] / 2, g["yf"] - d["head_d"] - 0.9, g["yf"] - 0.9, zh,
                     ztop)
        zs = ztop - d["slot_z"]
        y_face = g["yf"] - d["head_d"] - 0.9
        slot = M.box(xc - d["slot_w"] / 2, xc + d["slot_w"] / 2, y_face - 1, y_face + k["tongue_l"] + 1,
                     zs - d["slot_h"] / 2, zs + d["slot_h"] / 2)
        conduit = M.cylz(xc, g["yf"] - d["d"] / 2, zb - d["conduit_l"], zb, d["conduit_r"])
        gland = M.cylz(xc, g["yf"] - d["d"] / 2, zb - d["conduit_l"] - d["gland_l"], zb - d["conduit_l"],
                       d["gland_r"])
        sw.append(M.fuse(body, head, conduit, gland).cut(slot))
        # key: tongue in the slot, base 1.5 mm in front of the head
        yk = y_face - k["gap"]
        tongue = M.box(xc - k["tongue_w"] / 2, xc + k["tongue_w"] / 2, yk, yk + k["tongue_l"], zs - k["t"] / 2,
                       zs + k["t"] / 2)
        base = M.box(xc - k["base_w"] / 2, xc + k["base_w"] / 2, yk - k["base_l"], yk, zs - k["t"] / 2,
                     zs + k["t"] / 2)
        keys.append(tongue.fuse(base))
        # bracket: 2 mm bent steel; a leg on the door's outer face, a shelf under the key's base
        zb0 = zs - k["t"] / 2 - 2.0
        shelf = M.box(g["dx1"] - 20, xc + k["base_w"] / 2, yk - k["base_l"], g["yo"], zb0, zb0 + 2.0)
        leg = M.box(g["dx1"] - 20, g["dx1"], g["yo"] - 2.0, g["yo"], zb0 - 30, zb0 + 2.0)
        brackets.append(shelf.fuse(leg))
    return [
        M.Part("Door interlock switches (2, Omron D4NS-2CF)", "encl", "#f1c40f", 7, M.fuse(*sw), mass=2 * 0.18,
               grade="B", src=SRC["d4ns"] + "; cable gland on the G1/2 conduit, estimate"),
        M.Part("Door interlock keys (2, Omron D4DS-K1)", "encl", "#d0d3d4", 7, M.fuse(*keys), group="door",
               mass=2 * 0.01, grade="B", src=SRC["d4ns"]),
        M.Part("Door interlock key brackets (2)", "encl", "#5d6166", 7, M.fuse(*brackets), group="door",
               material="steel", grade="M", src="this model (2 mm bent steel)"),
    ]


_joint("Door interlock switches", "Chamber front plate", "switch screwed to the front plate")
_joint("Door interlock keys", "Door interlock key brackets", "key screwed to its bracket")
_joint("Door interlock keys", "Door interlock switches", "key in the switch head")
_joint("Door interlock key brackets", "Front door", "bracket screwed to the door")


# ------------------------------------------------------------------------------------------------ window and gloves
# Window: Laservision USA P5P21 gold polycarbonate, OD 8+ at 1065-1075 nm (data sheet p. 1), 0.125 +- 0.02 in.
# (3.2 mm) thick, cut 297 x 210 mm (A4) from a 12 x 12 in. stock sheet, in a uvex LaserVision A00.FRAME.1012
# exchangeable-window frame on the door's outside: outer 342 x 265 x 21 mm, clear aperture 288 x 198 mm, 4 x Ø6.5 holes
# on a 317 x 240 mm rectangle, 1.76 kg (maker's drawing, A00-FRAME-xxxx Rev06 p. 4). The door's cut-out matches the
# aperture (the maker gives no cut-out). OD 8 covers the 5.2 (1 kW) and 5.5 (2 kW) that laser_hazard.md asks for
# from scattered and convex-pool light; no window is rated for the direct beam or a flat copper mirror (the uvex P1P21
# with the same filter is rated 40.7 kW/m2 for 105 s), so the beam path must stay off the door.
WINDOW = {"w": 297.0, "h": 210.0, "t": 3.2, "grade": "B", "name": "Laser-safety window P5P21 297 x 210 x 3.2 (OD 8+ "
          "at 1065-1075 nm)", "src": "Laservision USA P5P21 data sheet 000_P5P21_50XX rev A "
          "https://lasersafety.com/product/p5p21-window/ (OD 8+ at 1065-1075 nm, 0.125 in. thick; read 2026-12-17); "
          "297 x 210 cut for the A00.FRAME.1012", "mass": None}
WFRAME = {"w": 342.0, "h": 265.0, "d": 21.0, "ap_w": 288.0, "ap_h": 198.0, "hole_w": 317.0, "hole_h": 240.0,
          "hole_r": 3.25, "mass": 1.76, "grade": "B", "name": "Laser-safety window frame (uvex A00.FRAME.1012)",
          "src": "uvex LaserVision A00.FRAME.1012 drawing, A00-FRAME-xxxx_Rev06.pdf p. 4 "
                 "https://www.uvex-laservision.de/en/A00FRAME1012/details.pdf (342 x 265 x 21, aperture 288 x 198, "
                 "4 x Ø6.5 on 317 x 240, 1.76 kg; read 2026-12-17)"}
# Glove ports: MIP Ltd PORT192 (phenolic) with two neoprene gaskets and the inner securing ring ISR192 (MIP circular
# glove ports page, "192mm Dimensions", and price list, read 2026-12-17): flange Ø236.6 with 12 x Ø7 on a 219 PCD
# (M6 x 30 countersunk), snout (glove cuff seat) Ø203 with two grooves, bore Ø192; gaskets Ø244.5 x Ø193.7; ring
# Ø244.5 x Ø192 with 12 M6 inserts. Not published, so estimates: port length 40 mm (MIP's other ports are 38-45),
# flange 10 mm, gaskets 3 mm, ring 12 mm, panel cut-out Ø194.
PORT = {"flange_r": 118.3, "flange_t": 10.0, "snout_r": 101.5, "bore_r": 96.0, "len": 40.0, "gasket_r": 122.25,
        "gasket_t": 3.0, "ring_r": 122.25, "ring_t": 12.0, "hole_r": 97.0, "pcd_r": 109.5, "screw_r": 3.5,
        "grade": "B", "mass": 2 * 0.6, "name": "Glove ports 8 in. (2, MIP PORT192 with ISR192 rings)",
        "src": "MIP Ltd PORT192 https://mipltd.co.uk/circular-glove-ports/ (flange Ø236.6, 12 x Ø7 on 219 PCD, snout "
               "Ø203, bore Ø192; gaskets and ring Ø244.5; read 2026-12-17); length 40, flange 10, gasket 3, ring 12 "
               "and mass are estimates"}
# Gloves: Honeywell North 8B1532A butyl, 8 in. port, 32 +- 1 in. (813 mm), 15 mil (0.28-0.66 mm), ambidextrous
# (Honeywell butyl glovebox glove data sheet p. 1-2). The cuff's rolled bead sits in the snout's groove outside the
# door and the glove passes through the bore into the chamber. Hanging free, 813 mm of glove would lie across the XY
# table and its covers, so between uses each glove is rolled back to the port's inner mouth (the roll is drawn as a
# torus, an estimate) where it stays in front of the table's forward travel.
GLOVE = {"len": 813.0, "wall": 0.5, "roll_r": 32.0, "grade": "B", "mass": 2 * 0.3,
         "name": "Gloves (2, Honeywell 8B1532A butyl, 32 in., rolled up inside)",
         "src": "Honeywell butyl glovebox glove data sheet https://prod-edam.honeywell.com/content/dam/honeywell-edam/"
                "sps/his/en-us/products/hand-protection/documents/sps-ppe-Hand-Datasheet-Butyl-Glovebox-Gloves.pdf "
                "(8 in. port, 32 +- 1 in., 15 mil; read 2026-12-17); the rolled shape is an estimate"}
# Steel caps over the ports while the laser runs: butyl and phenolic are not laser barriers, and a pierced glove
# would open a hole in the Class 1 enclosure. 2 mm steel cups over the snout, on the port flange (this model).
CAP = {"r_in": 108.0, "t": 2.0, "depth": 34.0}
# Reach past the port's outer face (snout end), ANSUR II arms with the shoulder 75 mm behind it (sources in
# README): 600 mm for a 5th percentile woman's fingertip, 786 mm for a 95th percentile man's; work should sit within
# 380 mm (frequent) and 560 mm (occasional) per US 9,895,816 B2.
GLOVE_REACH_MM = 600.0
GLOVE_REACH_SRC = ("5th percentile woman's fingertip past the port's outer face (ANSUR II, shoulder set-back 75 mm; "
                   "95th percentile man 786 mm); frequent work within 380 mm, occasional within 560 mm "
                   "(US 9,895,816 B2)")
PORT_SPACING = 440.0       # LANL LA-UR-16-21213: a 95th percentile man needs 437 mm; Labconco uses 432 mm
_change("Window and glove ports", "The window is a 297 x 210 mm Laservision P5P21 (OD 8+ at 1070 nm) in a uvex "
        "A00.FRAME.1012 frame on the door's outside, high in the door; the two MIP PORT192 glove ports sit 440 mm "
        "apart under it, as high as the frame lets them. Main had a 300 x 200 window over ports 420 mm apart.")


def window_xz(M):
    g = door_geom(M)
    # highest the frame's inner bolts allow: the bolt nuts (M6) must clear the door's top tube inside
    zw = min(g["oz1"] - WFRAME["hole_h"] / 2 - 6.0, g["dz1"] - WFRAME["h"] / 2)
    return (M.V("head_x"), zw)


def glove_xz(M):
    """Port centers: 440 mm apart, as high as the window frame and the door's bottom tube let them."""
    g = door_geom(M)
    hx = M.V("head_x")
    wx, wz = window_xz(M)
    xs = (hx - PORT_SPACING / 2, hx + PORT_SPACING / 2)
    # the flange (outside) must stay under the window frame where they share X
    dxw = (wx - WFRAME["w"] / 2) - xs[0]
    top = wz - WFRAME["h"] / 2 - (math.sqrt(max(PORT["flange_r"] ** 2 - dxw ** 2, 0.0)) if dxw < PORT["flange_r"]
                                  else 0.0) - 2.0
    zc = max(g["oz0"] + PORT["ring_r"] + 2.0, top)
    return [(xs[0], zc), (xs[1], zc)]


def glove_ports(M):
    """Port reference points for the reach check: the snout's outer end on each port's axis."""
    g = door_geom(M)
    y = g["yo"] - PORT["gasket_t"] - PORT["len"]
    return {k: np.array([x, y, z]) for k, (x, z) in zip(("left", "right"), glove_xz(M))}


def door_parts(M):
    import cadquery as cq
    g = door_geom(M)
    wx, wz = window_xz(M)
    F, W, P = WFRAME, WINDOW, PORT
    skin = M.box(g["dx0"], g["dx1"], g["yo"], g["yt"], g["dz0"], g["dz1"])
    skin = skin.cut(M.box(wx - F["ap_w"] / 2, wx + F["ap_w"] / 2, g["yo"] - 1, g["yt"] + 1, wz - F["ap_h"] / 2,
                          wz + F["ap_h"] / 2))
    for sx in (-1, 1):
        for sz in (-1, 1):
            skin = skin.cut(_ycyl(M, wx + sx * F["hole_w"] / 2, g["yo"] - 1, wz + sz * F["hole_h"] / 2, F["hole_r"],
                                  DOOR_SKIN + 2))
    for gx, gz in glove_xz(M):
        skin = skin.cut(_ycyl(M, gx, g["yo"] - 1, gz, P["hole_r"], DOOR_SKIN + 2))
        for k in range(12):
            a = math.radians(15 + 30 * k)
            skin = skin.cut(_ycyl(M, gx + P["pcd_r"] * math.cos(a), g["yo"] - 1, gz + P["pcd_r"] * math.sin(a),
                                  P["screw_r"], DOOR_SKIN + 2))
    frame = _tube_ring(M, g["dx0"], g["dx1"], g["dz0"], g["dz1"], g["yt"], g["yb"], DOOR_TUBE, DOOR_TUBE_T)
    door = skin.fuse(frame).clean()
    parts = [M.Part("Front door (3 mm skin, 25 x 25 x 2 tube frame)", "encl", "#aab3bb", 7, door, group="door",
                    material="steel", grade="M", src="design M2 (3 mm skin on a 25 x 25 tube frame; 2 mm tube wall "
                                                     "estimate)")]
    # gasket ring on the frame's back face, centered on the overlap
    gw = DOOR_GASKET["w"]
    m = (OVERLAP - gw) / 2
    gring = M.box(g["dx0"] + m, g["dx1"] - m, g["yb"], g["yf"], g["dz0"] + m, g["dz1"] - m).cut(
        M.box(g["dx0"] + m + gw, g["dx1"] - m - gw, g["yb"] - 1, g["yf"] + 1, g["dz0"] + m + gw, g["dz1"] - m - gw))
    parts.append(M.Part("Door gasket (silicone sponge 1/2 x 1/4 in., compressed)", "encl", "#c0392b", 7, gring,
                        group="door", mass=0.12, grade="D", src=DOOR_GASKET["src"]))
    # window frame on the outside face: the base with its 4 holes, the window held in it 10 mm out from the wall
    yf0 = g["yo"] - F["d"]
    fr = M.box(wx - F["w"] / 2, wx + F["w"] / 2, yf0, g["yo"], wz - F["h"] / 2, wz + F["h"] / 2)
    fr = fr.cut(M.box(wx - F["ap_w"] / 2, wx + F["ap_w"] / 2, yf0 - 1, g["yo"] + 1, wz - F["ap_h"] / 2,
                      wz + F["ap_h"] / 2))
    yw = g["yo"] - 10.0 - W["t"]
    fr = fr.cut(M.box(wx - W["w"] / 2 - 0.5, wx + W["w"] / 2 + 0.5, yw, yw + W["t"], wz - W["h"] / 2 - 0.5,
                      wz + W["h"] / 2 + 0.5))
    for sx in (-1, 1):
        for sz in (-1, 1):
            fr = fr.cut(_ycyl(M, wx + sx * F["hole_w"] / 2, yf0 - 1, wz + sz * F["hole_h"] / 2, F["hole_r"],
                              F["d"] + 2))
    parts.append(M.Part(F["name"], "encl", "#555555", 7, fr, group="door", mass=F["mass"], grade=F["grade"],
                        src=F["src"]))
    win = M.box(wx - W["w"] / 2, wx + W["w"] / 2, yw, yw + W["t"], wz - W["h"] / 2, wz + W["h"] / 2)
    parts.append(M.Part(W["name"], "encl", M.COL["window"], 7, win, group="door", material="pc",
                        mass=W["mass"], grade=W["grade"], src=W["src"]))
    # glove ports: outside gasket, flange and snout; inside gasket and securing ring
    rings, gloves, caps = [], [], []
    yo, yt = g["yo"], g["yt"]
    for gx, gz in glove_xz(M):
        yfl = yo - P["gasket_t"]                       # flange's back face
        y_end = yfl - P["len"]                         # snout's outer end
        port = _ycyl(M, gx, yfl - P["flange_t"], gz, P["flange_r"], P["flange_t"]).fuse(
            _ycyl(M, gx, y_end, gz, P["snout_r"], P["len"] - P["flange_t"]))
        gas_o = _ycyl(M, gx, yfl, gz, P["gasket_r"], P["gasket_t"])
        gas_i = _ycyl(M, gx, yt, gz, P["gasket_r"], P["gasket_t"])
        ring = _ycyl(M, gx, yt + P["gasket_t"], gz, P["ring_r"], P["ring_t"])
        bore = _ycyl(M, gx, y_end - 1, gz, P["bore_r"], 200)
        hole = _ycyl(M, gx, y_end - 1, gz, P["hole_r"], 200)
        rings.append(port.cut(bore).fuse(gas_o.cut(hole)).fuse(gas_i.cut(hole)).fuse(ring.cut(bore)))
        # glove: cuff over the snout's outer 15 mm, the sleeve through the bore, the roll inside the chamber
        r_in = P["bore_r"] - 0.05
        cuff = _ycyl(M, gx, y_end - GLOVE["wall"], gz, P["snout_r"] + 3.0, 15.0 + GLOVE["wall"]).cut(
            _ycyl(M, gx, y_end - 2, gz, P["snout_r"] + 0.05, 20))
        lip = _ycyl(M, gx, y_end - GLOVE["wall"], gz, P["snout_r"] + 0.05, GLOVE["wall"]).cut(
            _ycyl(M, gx, y_end - 2, gz, r_in - GLOVE["wall"], 4))
        y_roll = g["yf"] + M.V("wall_t") + GLOVE["roll_r"] + 1.0
        sleeve = _ycyl(M, gx, y_end - GLOVE["wall"], gz, r_in, y_roll - y_end + GLOVE["wall"]).cut(
            _ycyl(M, gx, y_end - 2, gz, r_in - GLOVE["wall"], y_roll - y_end + 4))
        roll = cq.Solid.makeTorus(r_in - GLOVE["wall"] + GLOVE["roll_r"] - 8.0, GLOVE["roll_r"],
                                  cq.Vector(gx, y_roll, gz), cq.Vector(0, 1, 0))
        gloves.append(M.fuse(cuff, lip, sleeve, roll))
        # laser cap: a 2 mm steel cup over the snout and cuff, seated on the flange
        cap = _ycyl(M, gx, y_end - CAP["t"] - 1.0, gz, CAP["r_in"] + CAP["t"], CAP["depth"] + CAP["t"]).cut(
            _ycyl(M, gx, y_end - 1.0, gz, CAP["r_in"], CAP["depth"] + 1))
        caps.append(cap)
    parts.append(M.Part(P["name"], "encl", "#333333", 7, M.fuse(*rings), group="door", mass=P["mass"],
                        grade=P["grade"], src=P["src"]))
    parts.append(M.Part(GLOVE["name"], "encl", "#1c1c1c", 7, M.fuse(*gloves), group="door", mass=GLOVE["mass"],
                        grade=GLOVE["grade"], src=GLOVE["src"]))
    parts.append(M.Part("Glove port laser caps (2, 2 mm steel, on while the laser runs)", "encl", "#7b8088", 7,
                        M.fuse(*caps), group="door", material="steel", grade="M",
                        src="this model (butyl and phenolic are not laser barriers)"))
    return parts


_joint("Front door", "Laser-safety window frame", "frame bolted on the door's outside")
_joint("Laser-safety window frame", "Laser-safety window P5P21", "window held in its frame")
_joint("Front door", "Glove ports", "ports clamped through the door")
_joint("Gloves", "Glove ports", "cuff on the snout, sleeve through the bore")
_joint("Glove port laser caps", "Glove ports", "cap seated on the port flange")
_joint("Glove port laser caps", "Gloves", "cap over the cuff")
_joint("Front door", "Door gasket", "gasket on the door frame")
_joint("Door gasket", "Chamber front plate", "gasket compressed on the front plate")


# ------------------------------------------------------------------------------------------------ inside: gas and light
def gas_parts(M):
    x0, x1, y0, y1, z0, z1 = (M.V(k) for k in ("ch_x0", "ch_x1", "ch_y0", "ch_y1", "ch_z0", "ch_z1"))
    parts = []
    pl = [M.box(100, 370, y1 - 30, y1, z0 + 10, z0 + 110), M.box(630, 900, y1 - 30, y1, z0 + 10, z0 + 110)]
    parts.append(M.Part("Ar diffuser plenums (2)", "encl", "#8fa3b0", 7, M.fuse(*pl), material="ss", grade="M",
                        src="design M6 (split, CHANGES 2)"))
    parts.append(M.Part("Exhaust port 1 in. (right wall, high)", "encl", "#777777", 7,
                        M.cyl((x1 - 35, 600, 1400), (1, 0, 0), 17, 38), mass=0.2, grade="D", src="design"))
    parts.append(M.Part("O2 sample port", "encl", "#777777", 7, M.cyl((300, y1 - 25, 1150), (0, 1, 0), 6, 25),
                        mass=0.05, grade="D", src="design P16"))
    lights = [M.box(200, 800, y0 + 30, y0 + 50, z1 - 60, z1 - 45)]
    parts.append(M.Part("LED light bar", "encl", M.COL["light"], 7, M.fuse(*lights), mass=0.4, grade="D",
                        src="estimate"))
    return parts


def wall_holes(M):
    x0, x1, y0, y1 = (M.V(k) for k in ("ch_x0", "ch_x1", "ch_y0", "ch_y1"))
    return {"right": [M.cyl((x1 - 5, 600, 1400), (1, 0, 0), 17, 20)],
            "back": [M.cyl((300, y1 - 5, 1150), (0, 1, 0), 4, 20)]}


# ------------------------------------------------------------------------------------------------ state 7 entry
def chamber_parts(M):
    parts = _shell(M, wall_holes(M))
    parts += door_parts(M)
    parts += hinge_parts(M)
    parts += clamp_parts(M)
    parts += interlock_parts(M)
    parts += gas_parts(M)
    return parts


def door_swing_radius(M):
    """Hinge axis to the farthest point of anything on the door (mm): how far the open door reaches out."""
    ax, ay = door_hinge(M)
    best = 0.0
    for p in door_parts(M) + [q for q in clamp_parts(M) + interlock_parts(M) + hinge_parts(M) if q.group == "door"]:
        m = M.part_mesh(p)
        r = np.hypot(m.vertices[:, 0] - ax, m.vertices[:, 1] - ay).max()
        best = max(best, float(r))
    return round(best, 0)


# ------------------------------------------------------------------------------------------------ state 6: exhaust train
def dz(M):
    """How far the rack variant moved everything above the lower bay (0 for the baseline)."""
    return M.RACK_DZ if getattr(M, "VARIANT", None) == "rack" else 0.0


def exhaust_parts(M):
    """Main's envelopes for now (placeholders until the sources are read), rack-aware."""
    s = dz(M)
    parts = [M.Part("HEPA exhaust housing", "lower", "#e0e0e0", 6, M.box(705, 955, 60, 310, 100, 450), mass=6.0,
                    grade="D", src="design P15 (250 x 250 x 350)"),
             M.Part("O2 analyzer (outside right side)", "lower", "#2b5f75", 6,
                    M.box(1000, 1100, 60, 260, 1250 - s, 1400 - s), mass=2.0, grade="D", src="design P16")]
    ex, _ = M.fillet_path([[944, 600, 1385 - s], [944, 600, 1000 - s], [944, 230, 1000 - s], [944, 230, 440]], 60)
    parts.append(M.Part("Exhaust hose 3/4 in. to HEPA", "lower", "#8f8f8f", 6, None, mesh=M.tube_mesh(ex, 13.5),
                        mass=0.5, grade="D", src="design P15 says 1 in.; OD 27 is the most the 32 mm gap takes"))
    parts.append(M.Part("Exhaust elbow at the port", "lower", "#777777", 6,
                        M.cyl((928, 600, 1400 - s), (1, 0, 0), 13.5, 16).fuse(
                            M.cylz(944, 600, 1383 - s, 1413.5 - s, 13.5)), mass=0.1, grade="D", src="estimate"))
    return parts


def swap(M, ps, state):
    """Drop main's envelope versions of the exhaust train and O2 analyzer (made in lower_parts() and, for the rack
    variant, in rack_variant()) and add this file's real ones. The rest of `ps` is untouched."""
    out = [p for p in ps if not any(p.name.startswith(k) for k in REPLACES)]
    if state >= 6:
        out += [p for p in exhaust_parts(M) if p.state <= state]
    return out
