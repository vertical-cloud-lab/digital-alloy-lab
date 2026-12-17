"""CuDED-1 (provisional) parametric CadQuery model, issue 469.

A 1 kW IR fiber laser, coaxial powder head, 300 x 300 mm XY table carrying a 400 C substrate heater, 200 mm Z
stage on the chamber roof with the head passing through a fabric bellows, two powder feeders on a side shelf,
an argon flow-purged Class 1 steel chamber, and a lower bay holding the laser, electrical cabinet, cooling skid
and HEPA housing. A second scene holds the robot variant: a UR12e on a MiR250 next to a fixed table.

Layout and bought-part outlines follow the design worker's `custom-ded/design/parts-for-cad.md` (v1, 2026-12-16
21:25 UTC; cited below as "design"). Where those notes left a placement open, or two of their parts overlapped,
this model makes the smallest change that fits and lists it in `CHANGES` (reported in out/checks.md).

Coordinates (design, section 0): origin at the front-left corner of the frame on the floor, X to the right,
Y to the back, Z up, millimeters. Every dimension below is from a source in `SRC`, from this model, or is
labeled "estimate".

Build states (order index): 1 frame, 2 motion, 3 bed and heater, 4 head, 5 feeders and hoses, 6 laser and lower
bay, 7 enclosure panels and door; 8 is the robot variant, a separate scene placed at X >= 1700.

Run:  python custom-ded/cad/model.py            # exports out/stl/*.stl, out/parts.json, out/cuded1.step
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

import numpy as np
import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"

# ------------------------------------------------------------------------------------------------ sources
SRC = {
    "design": "custom-ded/design/parts-for-cad.md v1 (design worker, 2026-12-16)",
    "raycus": "https://lenlasers.ru/upload/iblock/044/100W_750W-CW-fiber-laser-User-Guide.pdf",
    "raycus1k": "https://en.raycuslaser.com/products/3000w-single-module-cw-fiber-laser.html (single-module family "
                "485 x 727 x 172 with handle, under 55 kg; via design P1 v2)",
    "nlight": "nLIGHT AFX series sheet (445 x 677 x 177; via design P1 v2)",
    "ipg": "https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf",
    "ur_dh": "https://www.universal-robots.com/articles/ur/application-installation/"
             "dh-parameters-for-calculations-of-kinematics-and-dynamics/",
    "ur12e": "https://www.universal-robots.com/products/ur12e/",
    "ur_limits": "https://github.com/UniversalRobots/Universal_Robots_ROS2_Description/blob/rolling/"
                 "config/ur12e/joint_limits.yaml",
    "mir250": "https://mobile-industrial-robots.com/products/robots/mir250/specifications (800 x 580 x 300 mm, "
              "94 kg; docking to a VL-marker +-3 mm X and Y, +-0.5 deg; moving to a position +-60 mm X, "
              "+-85 mm Y, +-4 deg)",
    "omron": "https://www.ia.omron.com/products/family/1294/",
    "duda": "https://www.dudadiesel.com/choose_item.php?id=B3-12A",
    "cyl300": "size-300 argon cylinder, about 9.25 in. x 55 in. (common US size; estimate)",
    "model": "this model (computed)",
    "estimate": "estimate",
}

# ------------------------------------------------------------------------------------------------ parameters
# (value, source key or text). All lengths in mm.
P = {
    # frame and chamber (design section 0 and M1/M2)
    "frame_w": (1000, "design"), "frame_d": (850, "design"), "frame_h": (1600, "design"),
    "tube": (40, "design (40 x 40 x 3 steel tube)"),
    "lb_top": (800, "design (lower bay floor to Z = 800)"),
    "ch_x0": (75, "design (850 wide chamber centered in the 1000 frame)"), "ch_x1": (925, "design"),
    "ch_y0": (50, "design (750 deep chamber centered in the 850 frame)"), "ch_y1": (800, "design"),
    "ch_z0": (850, "design (floor plate top at Z = 850)"), "ch_z1": (1450, "design (600 mm inside height)"),
    "floor_t": (10, "design"), "roof_t": (6, "design"), "wall_t": (3, "design"),
    "head_x": (500, "design"), "head_y": (425, "design"),
    # motion (design P4, P5; all envelopes are design estimates)
    "xy_base_t": (20, "design"), "mod_l": (710, "design"), "mod_w": (120, "design"), "mod_h": (80, "design"),
    "xy_stroke": (300, "design"), "table": (250, "design"),
    "z_stroke": (200, "design"), "zmod_w": (120, "design"), "zmod_d": (90, "design"), "zmod_l": (480, "design"),
    "z_arm": (300, "design (300 mm cantilever arm)"),
    # heater stack (design P6)
    "ins_t": (25, "design"), "heater": (200, "design"), "heater_t": (25, "design"),
    "sub": (150, "design"), "sub_t": (12, "design"),
    # head (design P3)
    "head_w": (90, "design (90 x 90 body)"), "head_l": (420, "design (QBH receiver top to tip)"),
    "standoff": (12, "design (lowest Z = substrate + 12)"), "powder_focus": (14, "task: 12-16 mm below the tip"),
    "qbh_d": (32, "design P2 (estimate)"), "qbh_l": (110, "design P2 (estimate)"),
    "fiber_mbr_spec": (150, "task requirement"), "fiber_mbr_armored": (200, "design P1 (estimate)"),
    "fiber_len": (10000, "design P1 (10 m armored fiber)"),
    # bellows (design P8)
    "bel_id": (220, "design"), "bel_od": (300, "design"), "bel_min": (60, "design"), "bel_max": (260, "design"),
    "roof_hole": (250, "design"),
    # door (design section 0)
    "door_w": (750, "design (opening)"), "door_h": (500, "design (opening)"),
    # test wall (task)
    "wall_l": (60, "task"), "wall_wd": (10, "task"), "wall_h": (40, "task"),
    # laser (design P1, Raycus RFL-C box)
    "laser_w": (485, "raycus1k"), "laser_d": (727, "raycus1k"), "laser_h": (172, "raycus1k"),
    "laser_env_d": (760, "design P1 v2 envelope (covers RECI FSC 1000 at 754 deep)"),
    "fiber_bend_lb": (150, "this model: largest bend the lower bay allows with a 727 mm laser"),
    # feeders (design P7)
    "feeder_w": (300, "design (estimate)"), "feeder_d": (400, "design (estimate)"), "feeder_h": (550, "design (estimate)"),
}


def V(k):
    return P[k][0]


# Changes from the design notes that this model needed to fit everything (reported in checks.md and README).
CHANGES = [
    ("Bellows seat", "The roof ring is a 80 mm deep collar sunk into the chamber (ID 320) with the bellows' lower "
     "flange at its bottom. As written (ring on the roof), the 60 mm compressed bellows puts its top flange 12 mm "
     "above the head's top at the lowest Z, so nothing would be left to clamp (see checks, bellows)."),
    ("Ar diffuser", "Split into two plenums (X 100-370 and 630-900): a full-width plenum low on the back wall "
     "overlaps the Y module's back end and the XY base plate."),
    ("Feeders", "On a shelf outside the frame's right side (X 1000-1320, Z 1450): two 300 x 400 feeders do not fit "
     "on the roof inside the frame next to the hood."),
    ("Laser", "The expected Raycus RFL-C1000 box (727 mm deep) lies flat on a shelf above the cooling skid with its "
     "front panel facing -X. That leaves room for a 150 mm fiber bend inside the frame (the task's minimum), not "
     "the 200 mm the design notes estimate for the armored fiber, and no room for the rear connectors (see checks, "
     "laser fit). Front-facing, the box leaves no room for any bend in an 850 mm frame."),
    ("Fiber route", "Up the 32 mm gap between the chamber's left wall and the frame, through grommets in the floor "
     "and roof plates (outside the argon), then a rolling U-loop in the hood down to the QBH. The fiber never "
     "enters the argon: the bellows is the only gas seal around the head."),
    ("HEPA housing", "In the lower bay, front right (not on the back of the frame) so the footprint stays inside "
     "the frame. The exhaust hose runs down the 32 mm gap beside the right wall, which takes a 3/4 in. hose "
     "(OD 27), not the 1 in. the notes give, then forward to Y 230 above the floor plate (the laser, its shelf "
     "and the cooling skid fill the lower bay's right side behind Y 300) and down into the housing's top."),
    ("Powder inlets and window", "The four powder inlets (design: tip + 120) and the window cartridge would share "
     "the same 30 mm of head; the inlets go on a 90 x 90 x 30 block on top of the nozzle (tip + 110-140) and the "
     "window cartridge sits above it (tip + 140-170), so the focusing module is 30 mm shorter (estimate)."),
    ("Power meter", "The table top's and insulation board's front-left corners are notched (R 56) so the Ø100 "
     "power-meter head at the table offset (-150, -150) clears them; at x = y = +150 it sits under the nozzle."),
    ("Buck-boost transformer", "On a shelf over the HEPA housing (design: beside the electrical cabinet)."),
    ("Gas panel, O2 analyzer", "Outside the right side panel (gas panel Z 300-700, analyzer Z 1250-1400) because "
     "the lower bay is full."),
    ("Hood", "Spans X 40-700 to cover the fiber loop; its height comes from the fiber loop (check d)."),
]

# ------------------------------------------------------------------------------------------------ colors
COL = {
    "frame": "#6e7378", "motion": "#2f6db5", "bed": "#d9822b", "head": "#c8a04a", "feed": "#3f9e5a",
    "laser": "#7a4fa3", "lower": "#8a8f96", "encl": "#c9ced3", "window": "#2e8b57", "fiber": "#f2c230",
    "hose": "#5fb8e6", "build": "#b5651d", "robot": "#9fb6c8", "mir": "#3a3f44", "table": "#7d6b5d",
    "heat": "#c0392b", "light": "#fff6c8", "cable": "#222222",
}

DENS = {"steel": 7.85e-6, "al": 2.70e-6, "ss": 8.0e-6, "cu": 8.9e-6, "calsil": 0.25e-6, "pc": 1.2e-6,
        "rubber": 1.2e-6, "fabric": 0.4e-6, "ceramic": 2.4e-6, "brass": 8.5e-6}  # kg/mm3 (handbook values)


class Part:
    def __init__(self, name, sub, color, state, shape=None, group="static", mass=None, material=None,
                 grade="M", src="model", mesh=None, note=""):
        self.name, self.sub, self.color, self.state = name, sub, color, state
        self.shape, self.group, self.material = shape, group, material
        self.grade, self.src, self.mesh, self.note = grade, src, mesh, note
        self._mass = mass

    @property
    def mass(self):
        if self._mass is not None:
            return self._mass
        if self.material and self.shape is not None:
            return self.shape.Volume() * DENS[self.material]
        if self.material and self.mesh is not None:
            return abs(self.mesh.volume) * DENS[self.material]
        return 0.0


# ------------------------------------------------------------------------------------------------ geometry helpers
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cylz(cx, cy, z0, z1, r):
    return cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(cx, cy, z0), cq.Vector(0, 0, 1))


def cyl(p, d, r, h):
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p), cq.Vector(*d))


def cone(p, d, r1, r2, h):
    return cq.Solid.makeCone(r1, r2, h, cq.Vector(*p), cq.Vector(*d))


def ringz(cx, cy, z0, z1, ri, ro):
    return cylz(cx, cy, z0, z1, ro).cut(cylz(cx, cy, z0 - 1, z1 + 1, ri))


def fuse(*shapes):
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    return s.clean()


def line_pts(a, b, ds):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(1, int(math.ceil(np.linalg.norm(b - a) / ds)))
    return [a + (b - a) * k / n for k in range(1, n + 1)]


def fillet_path(pts, R, ds=4.0):
    """Polyline through `pts` with each corner replaced by a circular arc of radius R (3D). Returns (points,
    problems): a problem is a corner whose tangent lengths do not fit in the neighboring segments."""
    pts = [np.asarray(p, float) for p in pts]
    out, probs = [pts[0]], []
    cur, used = pts[0], 0.0
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        u = (b - a) / np.linalg.norm(b - a)
        v = (c - b) / np.linalg.norm(c - b)
        th = math.acos(float(np.clip(np.dot(u, v), -1, 1)))
        if th < 1e-6:
            continue
        t = R * math.tan(th / 2)
        if t + used > np.linalg.norm(b - a) + 1e-6 or t > np.linalg.norm(c - b) + 1e-6:
            probs.append(i)
        p1, p2 = b - u * t, b + v * t
        out += line_pts(cur, p1, ds)
        n = v - u * np.dot(u, v)
        n /= np.linalg.norm(n)
        ctr = p1 + n * R
        k = max(2, int(math.ceil(R * th / ds)))
        for j in range(1, k + 1):
            g = th * j / k
            out.append(ctr - n * R * math.cos(g) + u * R * math.sin(g))
        cur, used = p2, t
    out += line_pts(cur, pts[-1], ds)
    return np.array(out), probs


def hermite(p0, t0, p1, t1, n=80):
    """Cubic Hermite curve: the small-deflection shape of a flexible line clamped at both ends."""
    p0, t0, p1, t1 = (np.asarray(x, float) for x in (p0, t0, p1, t1))
    s = np.linspace(0, 1, n)[:, None]
    h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
    return h00 * p0 + h10 * t0 + h01 * p1 + h11 * t1


def radii_along(pts):
    """Radius of curvature at each interior point (circumcircle of neighbors ~10 mm apart)."""
    pts = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    r = np.full(len(pts), np.inf)
    for i in range(1, len(pts) - 1):
        j0 = np.searchsorted(s, s[i] - 10.0)
        j1 = min(len(pts) - 1, np.searchsorted(s, s[i] + 10.0))
        j0 = min(j0, i - 1)
        j1 = max(j1, i + 1)
        a, b, c = pts[j0], pts[i], pts[j1]
        ab, bc, ca = np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(a - c)
        area2 = np.linalg.norm(np.cross(b - a, c - a))
        if area2 > 1e-9:
            r[i] = ab * bc * ca / (2 * area2)
    return r


def tube_mesh(pts, radius, nseg=14):
    """Closed (watertight) tube mesh along a polyline, rotation-minimizing frames, capped ends."""
    import trimesh
    pts = np.asarray(pts, float)
    keep = [0]
    for i in range(1, len(pts)):
        if np.linalg.norm(pts[i] - pts[keep[-1]]) > 0.5:
            keep.append(i)
    pts = pts[keep]
    tang = np.gradient(pts, axis=0)
    tang /= np.linalg.norm(tang, axis=1)[:, None]
    ref = np.array([0, 0, 1.0]) if abs(tang[0][2]) < 0.9 else np.array([1.0, 0, 0])
    nrm = np.cross(tang[0], ref)
    nrm /= np.linalg.norm(nrm)
    frames = []
    for i, t in enumerate(tang):
        if i > 0:
            nrm = nrm - np.dot(nrm, t) * t
            nrm /= np.linalg.norm(nrm)
        frames.append((nrm.copy(), np.cross(t, nrm)))
    ang = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
    verts = []
    for p, (n1, n2) in zip(pts, frames):
        for a in ang:
            verts.append(p + radius * (math.cos(a) * n1 + math.sin(a) * n2))
    verts = np.array(verts)
    faces = []
    m = len(pts)
    for i in range(m - 1):
        for j in range(nseg):
            a, b = i * nseg + j, i * nseg + (j + 1) % nseg
            c, d = a + nseg, b + nseg
            faces += [[a, c, b], [b, c, d]]
    c0, c1 = len(verts), len(verts) + 1
    verts = np.vstack([verts, pts[0], pts[-1]])
    for j in range(nseg):     # caps wound against the side faces' boundary edges (consistent winding)
        faces.append([c0, j, (j + 1) % nseg])
        faces.append([c1, (m - 1) * nseg + (j + 1) % nseg, (m - 1) * nseg + j])
    mesh = trimesh.Trimesh(verts, np.array(faces), process=True)
    if mesh.volume < 0:
        mesh.invert()
    assert mesh.is_watertight and mesh.is_winding_consistent
    return mesh


# ------------------------------------------------------------------------------------------------ derived positions
def derived():
    d = {}
    d["sub_top"] = V("ch_z0") + V("xy_base_t") + 2 * V("mod_h") + V("ins_t") + V("heater_t") + V("sub_t")
    d["tip_low"] = d["sub_top"] + V("standoff")
    d["roof_top"] = V("ch_z1") + V("roof_t")
    d["collar_depth"] = 80.0                          # estimate (sized so the head can be clamped; see CHANGES)
    d["bel_flange_t"] = 10.0                          # estimate
    d["bel_seat"] = d["roof_top"] - d["collar_depth"]  # top of the collar's annular bottom plate
    d["plate_t"] = 10.0                               # bellows top flange = head clamp plate (estimate)
    return d


D = derived()


def head_z(z):
    """Positions for a Z carriage position z in [0, z_stroke] (0 = lowest)."""
    tip = D["tip_low"] + z
    plate0 = D["bel_seat"] + D["bel_flange_t"] + V("bel_min") + z   # clamp plate bottom
    return {"tip": tip, "plate0": plate0, "plate1": plate0 + D["plate_t"],
            "head_top": tip + V("head_l"), "qbh_top": tip + V("head_l") + V("qbh_l")}


# ------------------------------------------------------------------------------------------------ the machine
TUBE_FILL = (4 * 40 * 3 - 4 * 9) / 1600.0     # 40 x 40 x 3 tube area / solid square


def frame_parts():
    W, Dp, H, t = V("frame_w"), V("frame_d"), V("frame_h"), V("tube")
    parts = []
    feet = [cylz(x, y, 0, 50, 30) for x in (30, W - 30) for y in (30, Dp - 30)]
    parts.append(Part("Leveling feet (4)", "frame", COL["frame"], 1, fuse(*feet), mass=4 * 0.8,
                      grade="D", src="estimate"))
    posts = fuse(*[box(x, x + t, y, y + t, 50, H) for x in (0, W - t) for y in (0, Dp - t)])
    parts.append(Part("Frame posts (4)", "frame", COL["frame"], 1, posts, mass=posts.Volume() * 7.85e-6 * TUBE_FILL,
                      grade="M", src="design M1 (40 x 40 x 3 steel tube)"))
    rails = []
    for z0 in (50, V("lb_top"), H - t):
        rails += [box(t, W - t, 0, t, z0, z0 + t), box(t, W - t, Dp - t, Dp, z0, z0 + t),
                  box(0, t, t, Dp - t, z0, z0 + t), box(W - t, W, t, Dp - t, z0, z0 + t)]
    # rails under the roof plate: sides and back only (the door sits where a front rail would be)
    z0 = V("ch_z1") - t
    rails += [box(0, t, t, Dp - t, z0, z0 + t), box(W - t, W, t, Dp - t, z0, z0 + t),
              box(t, W - t, Dp - t, Dp, z0, z0 + t)]
    # floor-plate cross members at Z 800-840, clear of the fiber (Y 562) and exhaust hose (Y 230)
    rails += [box(t, W - t, y, y + t, V("lb_top"), V("lb_top") + t) for y in (260, 460)]
    rails = fuse(*rails)
    parts.append(Part("Frame rails", "frame", COL["frame"], 1, rails, mass=rails.Volume() * 7.85e-6 * TUBE_FILL,
                      grade="M", src="design M1"))
    corners = [box(x, x + t, y, y + t, 0, 2000) for x in (0, W - t) for y in (0, Dp - t)]
    fl = box(0, W, 0, Dp, V("ch_z0") - V("floor_t"), V("ch_z0"))
    for c in corners:
        fl = fl.cut(c)
    fl = fl.cut(cylz(56, 562, V("ch_z0") - 150, V("ch_z0") + 50, 12))   # fiber grommet hole (outside the chamber)
    fl = fl.cut(cylz(944, 230, V("ch_z0") - 150, V("ch_z0") + 50, 18))  # exhaust hose hole (outside the chamber)
    fl = fl.cut(cylz(V("head_x"), 120, V("ch_z0") - 150, V("ch_z0") + 50, 20))   # stage cable gland
    parts.append(Part("Chamber floor plate (10 mm steel)", "frame", COL["frame"], 1, fl, material="steel",
                      src="design M2"))
    rf = box(0, W, 0, Dp, V("ch_z1"), V("ch_z1") + V("roof_t"))
    for c in corners:
        rf = rf.cut(c)
    rf = rf.cut(cylz(V("head_x"), V("head_y"), V("ch_z1") - 5, V("ch_z1") + 20, 163))   # collar hole
    rf = rf.cut(cylz(56, 562, V("ch_z1") - 5, V("ch_z1") + 20, 12))                    # fiber grommet
    parts.append(Part("Chamber roof plate (6 mm steel)", "frame", COL["frame"], 1, rf, material="steel",
                      src="design M2"))
    return parts


def motion_parts(x=0.0, y=0.0):
    hx, hy = V("head_x"), V("head_y")
    L, Wm, Hm = V("mod_l"), V("mod_w"), V("mod_h")
    z0 = V("ch_z0")
    parts = []
    parts.append(Part("XY base plate", "motion", COL["motion"], 2,
                      box(hx - 120, hx + 120, hy - 370, hy + 370, z0, z0 + V("xy_base_t")), material="al",
                      grade="M", src="design P5 (20 mm base plate); outline estimate"))
    zb = z0 + V("xy_base_t")
    parts.append(Part("Y ballscrew module (300 mm stroke)", "motion", COL["motion"], 2,
                      box(hx - Wm / 2, hx + Wm / 2, hy - L / 2, hy + L / 2, zb, zb + Hm - 15), mass=12.0,
                      grade="D", src="design P5 (710 x 120 x 80, estimate)"))
    # motors are folded beside the module ends, inside the design's envelope (estimate)
    yc = box(hx - 90, hx + 90, hy - 80 + y, hy + 80 + y, zb + Hm - 15, zb + Hm)
    parts.append(Part("Y carriage plate", "motion", COL["motion"], 2, yc, group="y", material="al",
                      grade="D", src="estimate"))
    zx = zb + Hm
    parts.append(Part("X ballscrew module (300 mm stroke)", "motion", COL["motion"], 2,
                      box(hx - L / 2, hx + L / 2, hy - Wm / 2 + y, hy + Wm / 2 + y, zx, zx + Hm - 15), group="y",
                      mass=12.0, grade="D", src="design P5 (710 x 120 x 80, estimate)"))
    T = V("table")
    tt = box(hx - T / 2 + x, hx + T / 2 + x, hy - T / 2 + y, hy + T / 2 + y, zx + Hm - 15, zx + Hm)
    tt = tt.cut(cylz(hx - 150 + x, hy - 150 + y, zx, zx + Hm + 1, 56))     # notch for the power-meter head
    parts.append(Part("X carriage / table top 250 x 250", "motion", COL["motion"], 2, tt,
                      group="xy", material="al", grade="D", src="design P5 (corner notched for P18)"))
    # bellows covers on the screws (folded fabric, shown at mid compression)
    parts.append(Part("Y bellows covers", "motion", "#333a40", 2,
                      fuse(box(hx - 50, hx + 50, hy - L / 2 + 40, hy - 80 + y - 2, zb + Hm - 15, zb + Hm - 2),
                           box(hx - 50, hx + 50, hy + 80 + y + 2, hy + L / 2 - 40, zb + Hm - 15, zb + Hm - 2)),
                      group="flexy", mass=0.3, grade="D", src="design P5 (bellows covers)"))
    parts.append(Part("X bellows covers", "motion", "#333a40", 2,
                      fuse(box(hx - L / 2 + 40, hx - T / 2 + x - 2, hy - 50 + y, hy + 50 + y, zx + Hm - 15, zx + Hm - 2),
                           box(hx + T / 2 + x + 2, hx + L / 2 - 40, hy - 50 + y, hy + 50 + y, zx + Hm - 15, zx + Hm - 2)),
                      group="flexxy", mass=0.3, grade="D", src="design P5 (bellows covers)"))
    return parts


def bed_parts(x=0.0, y=0.0, with_wall=True):
    hx, hy = V("head_x") + x, V("head_y") + y
    zt = V("ch_z0") + V("xy_base_t") + 2 * V("mod_h")
    parts = []
    ins = box(hx - 125, hx + 125, hy - 125, hy + 125, zt, zt + V("ins_t"))
    ins = ins.cut(cylz(hx - 150, hy - 150, zt - 1, zt + V("ins_t") + 1, 56))   # notch for the power meter
    for sx in (-1, 1):
        for sy in (-1, 1):
            ins = ins.cut(cylz(hx + sx * 90, hy + sy * 90, zt - 1, zt + V("ins_t") + 1, 8.5))
    parts.append(Part("Calcium-silicate insulation board", "bed", "#e8e2cf", 3, ins, group="xy",
                      material="calsil", grade="D", src="design P6"))
    so = [cylz(hx + sx * 90, hy + sy * 90, zt, zt + V("ins_t"), 8) for sx in (-1, 1) for sy in (-1, 1)]
    parts.append(Part("Ceramic standoffs (4)", "bed", "#f4f1ea", 3, fuse(*so), group="xy", material="ceramic",
                      grade="D", src="design P6"))
    zh = zt + V("ins_t")
    hp = box(hx - 100, hx + 100, hy - 100, hy + 100, zh, zh + V("heater_t"))
    holes = [cyl((hx - 75, hy + yy, zh + 12.5), (1, 0, 0), 6.6, 150) for yy in (-75, -45, -15, 15, 45, 75)]
    for h in holes:
        hp = hp.cut(h)
    hp = hp.cut(cyl((hx + 101, hy + 60, zh + 6), (-1, 0, 0), 1.6, 61))        # thermocouple hole
    parts.append(Part("Heater plate 200 x 200 x 25 (steel)", "bed", COL["heat"], 3, hp, group="xy",
                      material="steel", grade="M", src="design P6"))
    ch = [cyl((hx - 75, hy + yy, zh + 12.5), (1, 0, 0), 6.35, 150) for yy in (-75, -45, -15, 15, 45, 75)]
    parts.append(Part("Cartridge heaters 6 x 250 W (12.7 x 150)", "bed", "#7f8c8d", 3, fuse(*ch), group="xy",
                      mass=6 * 0.15, grade="D", src="design P6"))
    zs = zh + V("heater_t")
    parts.append(Part("Substrate 150 x 150 x 12", "bed", "#b87333", 3,
                      box(hx - 75, hx + 75, hy - 75, hy + 75, zs, zs + V("sub_t")), group="xy", material="steel",
                      grade="M", src="design P6"))
    # low toe clamps on the substrate's edges: 6 mm above the substrate top (estimate)
    cl = []
    for sx, sy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if sx:
            lo, hi = sorted((hx + sx * 68, hx + sx * 99))
            hlo, hhi = sorted((hx + sx * 80, hx + sx * 99))
            cl.append(box(lo, hi, hy - 12, hy + 12, zs + V("sub_t"), zs + V("sub_t") + 6).fuse(
                box(hlo, hhi, hy - 12, hy + 12, zs, zs + V("sub_t"))))
        else:
            lo, hi = sorted((hy + sy * 68, hy + sy * 99))
            hlo, hhi = sorted((hy + sy * 80, hy + sy * 99))
            cl.append(box(hx - 12, hx + 12, lo, hi, zs + V("sub_t"), zs + V("sub_t") + 6).fuse(
                box(hx - 12, hx + 12, hlo, hhi, zs, zs + V("sub_t"))))
    parts.append(Part("Low toe clamps (4)", "bed", "#555b60", 3, fuse(*cl), group="xy", material="steel",
                      grade="D", src="estimate (6 mm tall over the substrate)"))
    parts.append(Part("Type-K thermocouple", "bed", "#999999", 3,
                      cyl((hx + 100, hy + 60, zh + 6), (-1, 0, 0), 1.6, 60).fuse(
                          cyl((hx + 100, hy + 60, zh + 6), (1, 0, 0), 3, 25)), group="xy", mass=0.02,
                      grade="D", src="design P6"))
    # power-meter head (design P18): table offset (-150, -150), top 10 mm under the substrate top, so the bed
    # can bring it under the nozzle at x = y = +150
    pmz1 = zs + V("sub_t") - 10
    parts.append(Part("Power-meter head (water-cooled, 1-1.5 kW)", "bed", "#1f1f1f", 3,
                      cylz(hx - 150, hy - 150, pmz1 - 70, pmz1, 50), group="xy", mass=2.0, grade="D",
                      src="design P18 (Ø100 x 70, estimate)"))
    parts.append(Part("Power-meter bracket", "bed", "#5a6570", 3,
                      box(hx - 200, hx - 60, hy - 200, hy - 137, pmz1 - 76, pmz1 - 70).fuse(
                          box(hx - 100, hx - 60, hy - 137, hy - 125, pmz1 - 76, zt)),
                      group="xy", material="al", grade="M", src="estimate"))
    if with_wall:
        zw = zs + V("sub_t")
        parts.append(Part("Test wall 60 x 10 x 40 (the build)", "build", COL["build"], 3,
                          box(hx - 30, hx + 30, hy - 5, hy + 5, zw, zw + V("wall_h")), group="xy", material="cu",
                          grade="M", src="task"))
    return parts


def head_parts(z=0.0, state=4):
    """Head, bellows, Z stage and their supports at Z carriage position z (0 = lowest)."""
    hx, hy = V("head_x"), V("head_y")
    h = head_z(z)
    tip, w = h["tip"], V("head_w") / 2
    parts = []
    # head body (design P3: 90 x 90 square, 420 long, nozzle Ø40 -> Ø16 over the last 60 mm)
    # the nozzle's top block (tip + 110-140) carries the four powder inlets, so the window cartridge sits above it
    noz = cone((hx, hy, tip), (0, 0, 1), 8, 20, 60).fuse(cylz(hx, hy, tip + 60, tip + 110, 30)).fuse(
        box(hx - w, hx + w, hy - w, hy + w, tip + 110, tip + 140))
    parts.append(Part("Water-cooled 4-jet nozzle", "head", "#b87333", state, noz, group="z", material="cu",
                      grade="D", src="design P3 (tip Ø40 -> Ø16 over 60 mm); inlet block 90 x 90 x 30 (estimate)"))
    parts.append(Part("Protective window cartridge", "head", "#d4b25c", state,
                      box(hx - w, hx + w, hy - w, hy + w, tip + 140, tip + 170).fuse(
                          box(hx - 20, hx + 20, hy - w - 18, hy - w, tip + 145, tip + 165)), group="z",
                      mass=0.4, grade="D", src="design P3 (above the inlet block, estimate)"))
    parts.append(Part("Focusing module (f 200-300)", "head", COL["head"], state,
                      box(hx - w, hx + w, hy - w, hy + w, tip + 170, tip + 300), group="z", mass=1.6,
                      grade="D", src="design P3"))
    parts.append(Part("Collimator (f 100)", "head", "#b8923c", state,
                      box(hx - w, hx + w, hy - w, hy + w, tip + 300, tip + 380), group="z", mass=1.0,
                      grade="D", src="design P3"))
    parts.append(Part("QBH receiver", "head", "#8c6d2c", state, cylz(hx, hy, tip + 380, tip + 420, 32),
                      group="z", mass=0.4, grade="D", src="design P3"))
    parts.append(Part("QBH connector on the fiber", "head", "#444444", state,
                      cylz(hx, hy, tip + 420, tip + 420 + V("qbh_l"), V("qbh_d") / 2), group="z", mass=0.5,
                      grade="D", src="design P2 (Ø32 x 110, estimate)"))
    # powder inlets at tip + 120 on the four faces (design P3), water and gas barbs on the nozzle body
    barbs = []
    for ang in (0, 90, 180, 270):
        dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        barbs.append(cyl((hx + dx * w, hy + dy * w, tip + 125), (dx, dy, 0), 4, 22))
    parts.append(Part("Powder inlet barbs (4)", "head", "#9a9a9a", state, fuse(*barbs), group="z", mass=0.05,
                      grade="D", src="design P3"))
    # powder distributor ring around the head and four short hoses to the jets (rigid with the head)
    import trimesh
    rz_ring = tip + 170
    ring = trimesh.creation.torus(major_radius=80, minor_radius=7, major_sections=48, minor_sections=10)
    ring.apply_translation([hx, hy, rz_ring])
    parts.append(Part("Powder distributor ring", "feed", "#4aa36a", 5, None, group="z", mesh=ring, mass=0.15,
                      grade="D", src="estimate (annular distributor)"))
    hs = []
    for ang in (0, 90, 180, 270):
        dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        # straight down from the ring, a 20 mm bend (estimate), then onto the barb from outside (9 mm on it)
        pts = [[hx + dx * 80, hy + dy * 80, rz_ring - 7], [hx + dx * 80, hy + dy * 80, tip + 125],
               [hx + dx * (w + 13), hy + dy * (w + 13), tip + 125]]
        hs.append(tube_mesh(fillet_path(pts, 20.0)[0], 3.0))
    parts.append(Part("Powder hoses, ring to jets (4)", "feed", COL["hose"], 5, None, group="z",
                      mesh=trimesh.util.concatenate(hs), mass=0.05, grade="D", src="estimate"))
    pz = h["plate0"]
    sx, sy = hx + 85, hy
    parts.append(Part("Powder hose, plate gland to ring", "feed", COL["hose"], 5, None, group="z",
                      mesh=tube_mesh(np.array([[sx, sy, pz + 30], [sx, sy, rz_ring + 12]]), 5.0), mass=0.03,
                      grade="D", src="estimate"))
    # bellows: top flange = head clamp plate; convolutions between the seat flange and the plate
    plate = cylz(hx, hy, pz, pz + D["plate_t"], 155).cut(box(hx - w, hx + w, hy - w, hy + w, pz - 1, pz + 20))
    plate = plate.cut(cylz(sx, sy, pz - 1, pz + 20, 6))
    parts.append(Part("Bellows top flange / head clamp plate", "head", "#9aa3ab", state, plate, group="z",
                      material="al", grade="M", src="estimate"))
    parts.append(Part("Plate gland (powder)", "feed", "#777777", 5, cylz(sx, sy, pz + D["plate_t"], pz + 30, 9),
                      group="z", mass=0.05, grade="D", src="estimate"))
    parts.append(Part("Plate gland elbow (powder)", "feed", "#777777", 5,
                      cylz(sx, sy, pz + 30, pz + 46, 7).fuse(cyl((sx, sy, pz + 38), (1, 0, 0), 5, 30)),
                      group="z", mass=0.05, grade="D", src="estimate"))
    blk = box(hx - w - 20, hx + w + 20, hy - w - 20, hy + w + 20, pz + D["plate_t"], pz + D["plate_t"] + 60)
    blk = blk.cut(box(hx - w, hx + w, hy - w, hy + w, pz, pz + 100))
    blk = blk.cut(cylz(sx, sy, pz, pz + 100, 11))
    parts.append(Part("Head clamp block", "head", "#5a6570", state, blk, group="z", material="al", grade="M",
                      src="estimate"))
    # Z arm from the clamp block back to the carriage (design M3: 300 mm cantilever, 25 mm thick)
    za0 = pz + D["plate_t"] + 30
    zc_face = hy + V("z_arm") - 25
    arm = box(hx - 50, hx + 50, hy + w + 20, zc_face, za0, za0 + 25)
    parts.append(Part("Z arm (25 mm aluminum)", "head", "#5a6570", state, arm, group="z", material="al",
                      grade="M", src="design M3"))
    car0 = za0 - 10
    parts.append(Part("Z carriage plate", "motion", COL["motion"], state,
                      box(hx - 60, hx + 60, zc_face, zc_face + 15, car0, car0 + 150), group="z", material="al",
                      grade="D", src="estimate"))
    rt = D["roof_top"]
    parts.append(Part("Z ballscrew module (200 mm stroke)", "motion", COL["motion"], state,
                      box(hx - V("zmod_w") / 2, hx + V("zmod_w") / 2, zc_face + 15, zc_face + V("zmod_d"),
                          rt, rt + V("zmod_l")), mass=6.0, grade="D", src="design P4 (120 x 90 x 480, estimate)"))
    cp0 = zc_face + V("zmod_d")
    parts.append(Part("Z column plate (10 mm steel)", "head", COL["frame"], state,
                      box(hx - 100, hx + 100, cp0, cp0 + 10, rt, rt + 500), material="steel", grade="M",
                      src="design M3 (200 W x 500 H)"))
    gus = []
    for gx in (hx - 100, hx + 90):
        gus.append(box(gx, gx + 10, zc_face + 15, cp0, rt, rt + 150))
    parts.append(Part("Z column gussets (2)", "head", COL["frame"], state, fuse(*gus), material="steel",
                      grade="M", src="design M3 (gusseted)"))
    # bellows seat collar sunk into the roof (CHANGES 1)
    seat = D["bel_seat"]
    collar = ringz(hx, hy, seat - 10, rt, 160, 163).fuse(ringz(hx, hy, seat - 10, seat, V("roof_hole") / 2, 163))
    parts.append(Part("Bellows seat collar (sunk 80 mm)", "head", "#9aa3ab", state, collar, material="steel",
                      grade="M", src="this model (CHANGES 1)"))
    parts.append(Part("Bellows lower flange", "head", "#9aa3ab", state,
                      ringz(hx, hy, seat, seat + D["bel_flange_t"], V("bel_id") / 2, 158), material="al",
                      grade="D", src="design P8"))
    bl = pz - (seat + D["bel_flange_t"])
    parts.append(Part("Fabric bellows (ID 220 / OD 300)", "head", "#3b3b3b", state,
                      ringz(hx, hy, seat + D["bel_flange_t"], pz, V("bel_id") / 2, V("bel_od") / 2),
                      group="bellows", mass=1.0, grade="D", src="design P8", note=f"length {bl:.0f} mm"))
    return parts


def fiber_route(z=0.0, R_lb=None):
    """Fiber centerline from the laser's front panel to the QBH connector at Z position z.
    Returns dict(points, fixed_probs, loop) - the loop is a rolling U between the fixed leg (in the frame's
    left gap) and the moving leg above the QBH."""
    h = head_z(z)
    M = np.array([V("head_x"), V("head_y")])
    F = np.array([56.0, 562.0])
    R_u = np.linalg.norm(F - M) / 2
    relief = 50.0                                  # straight strain relief above the connector (estimate)
    zm = h["qbh_top"] + relief
    zm_hi = head_z(V("z_stroke"))["qbh_top"] + relief
    zc = zm_hi - (zm_hi - zm) / 2                 # rolling loop: the U's center moves at half the speed
    R_lb = V("fiber_bend_lb") if R_lb is None else R_lb
    exit_pt = np.array([957.0 - V("laser_d"), 562.0, 640.0])
    fixed, probs = fillet_path([exit_pt, [56.0, 562.0, 640.0], [56.0, 562.0, zc]], R_lb)
    hdir = np.append((M - F) / np.linalg.norm(M - F), 0.0)
    ctr = np.array([*(F + M) / 2, zc])
    arc = [ctr - hdir * R_u * math.cos(a) + np.array([0, 0, R_u * math.sin(a)])
           for a in np.linspace(0, math.pi, 120)[1:]]
    leg = line_pts(np.array([*M, zc]), np.array([*M, h["qbh_top"]]), 4.0)
    pts = np.vstack([fixed, np.array(arc), np.array(leg)])
    return {"points": pts, "fixed_probs": probs, "R_u": R_u, "zc": zc, "top": zc + R_u, "exit": exit_pt}


def hose_route(z=0.0):
    """Main powder hose from the Y mixer (fixed, beside the feeders) to the plate gland (moves with Z)."""
    h = head_z(z)
    p0 = np.array([925.0, 425.0, MIX_Z])
    p1 = np.array([V("head_x") + 115, V("head_y"), h["plate0"] + 38])   # end of the gland's elbow
    return hermite(p0, (-HOSE_K, 0, 0), p1, (-HOSE_K, 0, 0), 160)


MIX_Z = 1530.0    # mixer height: below the frame's top rail (Z 1560-1600), near mid-stroke of the gland (estimate)
HOSE_K = 400.0    # Hermite tangent length (sets the S-span's shape)


def feeder_parts():
    parts = []
    fz = 1450.0
    parts.append(Part("Feeder shelf (side bracket)", "feed", COL["frame"], 5,
                      fuse(box(1000, 1320, 10, 840, fz - 10, fz),
                           box(1000, 1040, 10, 40, 900, fz - 10), box(1000, 1040, 810, 840, 900, fz - 10)),
                      material="steel", grade="M", src="this model (CHANGES 3)"))
    for i, (y0, y1) in enumerate(((15, 415), (435, 835))):
        parts.append(Part(f"Powder feeder {i + 1} (disc, Ar carrier)", "feed", COL["feed"], 5,
                          box(1010, 1310, y0, y1, fz, fz + V("feeder_h")), mass=20.0, grade="D",
                          src="design P7 (300 x 400 x 550, estimate)"))
        yo = (y0 + y1) / 2
        parts.append(Part(f"Feeder {i + 1} outlet hose", "feed", COL["hose"], 5, None,
                          mesh=tube_mesh(fillet_path([[1010, yo, MIX_Z], [945, yo, MIX_Z], [945, 425 + (1 if i else -1) * 45, MIX_Z]], 40)[0], 4.0),
                          mass=0.05, grade="D", src="estimate"))
    parts.append(Part("Y mixer", "feed", "#2e7d4f", 5, box(925, 965, 380, 470, MIX_Z - 15, MIX_Z + 15), mass=0.2,
                      grade="D", src="design P7 (Y mixer)"))
    parts.append(Part("Main powder hose (mixer to head)", "feed", COL["hose"], 5, None, group="flexz",
                      mesh=tube_mesh(hose_route(0.0), 5.0), mass=0.15, grade="D", src="estimate"))
    return parts


def lower_parts():
    parts = []
    lw, ld, lh = V("laser_w"), V("laser_d"), V("laser_h")
    parts.append(Part("Drip tray", "lower", "#9aa0a6", 6, box(345, 958, 400, 808, 90, 100), mass=4.0,
                      grade="M", src="design P14 (smaller than 24 x 36 in. to fit); 1.2 mm SS, mass estimate"))
    parts.append(Part("Cooling skid (HX, pump, 5 gal reservoir, filter, flow switches)", "lower", "#4f7fa6", 6,
                      box(355, 955, 405, 805, 100, 550), mass=35.0, grade="D",
                      src="design P14 (600 x 400 x 450)"))
    hx = box(370, 455, 420, 570, 330, 529)
    parts.append(Part("Brazed-plate heat exchanger (Duda B3-12A, 60 plates)", "lower", "#b0b7bd", 6, hx, mass=4.0,
                      grade="B", src="design P20: Duda table 199 x 85 (40-plate 107 thick); 60-plate ~150 thick "
                                     "(estimate)"))
    parts.append(Part("Laser shelf", "lower", COL["frame"], 6, box(290, 960, 300, 810, 550, 560), mass=9.0,
                      grade="M", src="this model (3 mm steel tray on angles, mass estimate)"))
    lz = 560.0
    # 727 along X, 485 along Y: front panel at X = 957 - 727 = 230; fiber exits 80 mm above the bottom (estimate)
    laser = box(957 - ld, 957, 315, 315 + lw, lz, lz + lh)
    parts.append(Part("Fiber laser 1 kW (Raycus RFL-C1000 single-module box)", "laser", COL["laser"], 6, laser,
                      mass=55.0, grade="B", src="raycus1k"))
    parts.append(Part("Electrical cabinet", "lower", "#c4c9ce", 6, box(45, 645, 45, 245, 100, 700), mass=25.0,
                      grade="D", src="design P12 (600 x 200 x 600)"))
    parts.append(Part("HEPA exhaust housing", "lower", "#e0e0e0", 6, box(705, 955, 60, 310, 100, 450), mass=6.0,
                      grade="D", src="design P15 (250 x 250 x 350)"))
    parts.append(Part("Buck-boost transformer 208 -> 230 V, 1.5 kVA", "lower", "#4d4d4d", 6,
                      box(715, 915, 70, 220, 455, 705), mass=15.0, grade="D", src="design P19 (200 x 150 x 250)"))
    parts.append(Part("Gas panel (outside right side)", "lower", "#3d7ea6", 6, box(1000, 1120, 300, 700, 300, 700),
                      mass=5.0, grade="D", src="design P13 (400 x 120 x 400)"))
    parts.append(Part("O2 analyzer (outside right side)", "lower", "#2b5f75", 6,
                      box(1000, 1100, 60, 260, 1250, 1400), mass=2.0, grade="D", src="design P16"))
    # exhaust hose: chamber outlet (right wall, high) -> down the right gap -> forward above the floor plate (the
    # laser, its shelf and the cooling skid fill the lower bay's right side behind Y 300) -> into the HEPA's top
    ex, _ = fillet_path([[944, 600, 1385], [944, 600, 1000], [944, 230, 1000], [944, 230, 440]], 60)
    parts.append(Part("Exhaust hose 3/4 in. to HEPA", "lower", "#8f8f8f", 6, None, mesh=tube_mesh(ex, 13.5),
                      mass=0.5, grade="D", src="design P15 says 1 in.; OD 27 is the most the 32 mm gap takes"))
    parts.append(Part("Exhaust elbow at the port", "lower", "#777777", 6,
                      cyl((928, 600, 1400), (1, 0, 0), 13.5, 16).fuse(cylz(944, 600, 1383, 1413.5, 13.5)),
                      mass=0.1, grade="D", src="estimate"))
    # spare fiber coil (vertical, in the free space at the left back)
    import trimesh
    coil = trimesh.creation.torus(major_radius=200, minor_radius=14, major_sections=48, minor_sections=10)
    coil.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0]))
    coil.apply_translation([160, 520, 330])
    parts.append(Part("Spare fiber coil (Ø400 storage, R 200)", "laser", COL["fiber"], 6, None, mesh=coil,
                      mass=1.0, grade="D", src="this model (excess of the 10 m fiber)"))
    fr = fiber_route(0.0)
    parts.append(Part("Process fiber (armored, laser to QBH)", "laser", COL["fiber"], 6, None, group="flexz",
                      mesh=tube_mesh(fr["points"], 6.0), mass=0.8, grade="D", src="design P1 (10 m armored)"))
    return parts


def enclosure_parts():
    W, Dp, t = V("frame_w"), V("frame_d"), V("tube")
    x0, x1, y0, y1, z0, z1 = V("ch_x0"), V("ch_x1"), V("ch_y0"), V("ch_y1"), V("ch_z0"), V("ch_z1")
    wt = V("wall_t")
    hx = V("head_x")
    parts = []
    parts.append(Part("Chamber left wall (3 mm)", "encl", COL["encl"], 7, box(x0 - wt, x0, y0 - wt, y1 + wt, z0, z1),
                      material="steel", grade="M", src="design M2"))
    rw = box(x1, x1 + wt, y0 - wt, y1 + wt, z0, z1).cut(cyl((x1 - 5, 600, 1400), (1, 0, 0), 17, 20))
    parts.append(Part("Chamber right wall (3 mm)", "encl", COL["encl"], 7, rw, material="steel", grade="M",
                      src="design M2"))
    bw = box(x0, x1, y1, y1 + wt, z0, z1).cut(cyl((300, y1 - 5, 1150), (0, 1, 0), 4, 20))
    parts.append(Part("Chamber back wall (3 mm)", "encl", COL["encl"], 7, bw, material="steel", grade="M",
                      src="design M2"))
    ox0, ox1 = hx - V("door_w") / 2, hx + V("door_w") / 2
    oz0 = (z0 + z1) / 2 - V("door_h") / 2
    oz1 = oz0 + V("door_h")
    fp = box(x0, x1, y0 - wt, y0, z0, z1).cut(box(ox0, ox1, y0 - 10, y0 + 10, oz0, oz1))
    parts.append(Part("Chamber front plate with door opening", "encl", COL["encl"], 7, fp, material="steel",
                      grade="M", src="design (opening 750 x 500)"))
    # door: 3 mm skin + 25 x 25 tube frame, overlapping the opening by 25 mm; hinge on the left
    dx0, dx1, dz0, dz1 = ox0 - 25, ox1 + 25, oz0 - 25, oz1 + 25
    dy0, dy1 = y0 - wt - 28, y0 - wt - 0.5
    wx0, wx1 = hx - 150, hx + 150
    wz0 = oz1 - 20 - 200
    door = box(dx0, dx1, dy0, dy0 + 3, dz0, dz1)
    door = door.fuse(box(dx0, dx1, dy0 + 3, dy1, dz0, dz0 + 25)).fuse(box(dx0, dx1, dy0 + 3, dy1, dz1 - 25, dz1))
    door = door.fuse(box(dx0, dx0 + 25, dy0 + 3, dy1, dz0, dz1)).fuse(box(dx1 - 25, dx1, dy0 + 3, dy1, dz0, dz1))
    door = door.cut(box(wx0, wx1, dy0 - 5, dy1 + 5, wz0, wz0 + 200))
    gp = [(hx - 210, oz0 + 128), (hx + 210, oz0 + 128)]
    for gx, gz in gp:
        door = door.cut(cyl((gx, dy0 - 5, gz), (0, 1, 0), 100, 40))
    parts.append(Part("Front door (3 mm skin, 25 x 25 frame)", "encl", "#aab3bb", 7, door, group="door",
                      material="steel", grade="M", src="design M2"))
    wf = box(wx0 - 20, wx1 + 20, dy0 - 8, dy0, wz0 - 20, wz0 + 220).cut(box(wx0, wx1, dy0 - 10, dy0 + 1, wz0, wz0 + 200))
    parts.append(Part("Laser-safety window frame", "encl", "#555555", 7, wf, group="door", material="steel",
                      grade="D", src="design P9"))
    parts.append(Part("Laser-safety window 300 x 200 x 6 (1070 nm, OD 7+)", "encl", COL["window"], 7,
                      box(wx0, wx1, dy0 + 1, dy0 + 7, wz0, wz0 + 200), group="door", material="pc", grade="D",
                      src="design P9"))
    gps = []
    for gx, gz in gp:
        gps.append(cyl((gx, dy0 - 40, gz), (0, 1, 0), 130, 40).cut(cyl((gx, dy0 - 45, gz), (0, 1, 0), 100, 50)))
        gps.append(cyl((gx, dy0, gz), (0, 1, 0), 100, 28).cut(cyl((gx, dy0 - 1, gz), (0, 1, 0), 95, 30)))
    parts.append(Part("Glove ports 8 in. (2)", "encl", "#333333", 7, fuse(*gps), group="door", mass=2.0,
                      grade="D", src="design P10 (flange Ø260 x 40)"))
    hinges = [box(dx0 - 12, dx0, dy0 - 4, y0 - wt, hz, hz + 80) for hz in (dz0 + 60, dz1 - 140)]
    parts.append(Part("Door hinges (2)", "encl", "#444444", 7, fuse(*hinges), mass=0.6, grade="D", src="estimate"))
    sw = [box(dx1 + 5, dx1 + 35, y0 - wt - 30, y0 - wt, sz, sz + 95) for sz in (dz0 + 80, dz1 - 175)]
    parts.append(Part("Door interlock switches (2, Omron D4NS class)", "encl", "#f1c40f", 7, fuse(*sw),
                      mass=0.2, grade="B", src="omron (30 x 30 x 95 class), position estimate"))
    lights = [box(200, 800, y0 + 10, y0 + 30, z1 - 25, z1 - 10)]
    parts.append(Part("LED light bar", "encl", COL["light"], 7, fuse(*lights), mass=0.4, grade="D", src="estimate"))
    pl = [box(100, 370, y1 - 30, y1, z0 + 10, z0 + 110), box(630, 900, y1 - 30, y1, z0 + 10, z0 + 110)]
    parts.append(Part("Ar diffuser plenums (2)", "encl", "#8fa3b0", 7, fuse(*pl), material="ss", grade="M",
                      src="design M6 (split, CHANGES 2)"))
    parts.append(Part("Exhaust port 1 in. (right wall, high)", "encl", "#777777", 7,
                      cyl((x1 - 35, 600, 1400), (1, 0, 0), 17, 38), mass=0.2, grade="D", src="design"))
    parts.append(Part("O2 sample port", "encl", "#777777", 7, cyl((300, y1 - 25, 1150), (0, 1, 0), 6, 25), mass=0.05,
                      grade="D", src="design P16"))
    # lower-bay skins (1.5 mm) and front doors
    skins = [box(0, 1.5, t, Dp - t, 90, V("lb_top")), box(W - 1.5, W, t, Dp - t, 90, V("lb_top")),
             box(t, W - t, Dp - 1.5, Dp, 90, V("lb_top"))]
    parts.append(Part("Lower-bay side and back skins", "encl", "#b8bec4", 7, fuse(*skins), material="steel",
                      grade="M", src="estimate (1.5 mm)"))
    lbd = [box(t + 2, W / 2 - 2, 0, 1.5, 92, V("lb_top") - 2), box(W / 2 + 2, W - t - 2, 0, 1.5, 92, V("lb_top") - 2)]
    parts.append(Part("Lower-bay front doors (2)", "encl", "#a7aeb5", 7, fuse(*lbd), material="steel", grade="M",
                      src="estimate (1.5 mm)"))
    # hood over the Z tower, head top and fiber loop (CHANGES 8); height from the fiber loop
    top = fiber_route(V("z_stroke"))["top"] + 6 + 20
    rt = D["roof_top"]
    hood = box(40, 700, 200, 810, rt, top).cut(box(41.5, 698.5, 201.5, 808.5, rt - 1, top - 1.5))
    hood = hood.cut(box(690, 710, 380, 470, rt + 1, top - 20))   # brush slot for the powder hose
    hood = hood.cut(box(30, 90, 520, 605, rt - 1, rt + 40))       # fiber entry at the left gap
    parts.append(Part("Hood over Z tower and fiber loop (1.5 mm)", "encl", "#c9ced3", 7, hood, material="steel",
                      grade="M", src="design M4 (this model sizes it)", note=f"top Z {top:.0f}"))
    return parts


HOME = (0.0, 0.0, 40.0)   # tip 12 mm over the finished 40 mm test wall


def machine_parts(x=0.0, y=0.0, z=0.0, state=7, with_wall=True):
    ps = _machine_parts_base(x, y, z, state, with_wall)
    if VARIANT == "rack":
        ps = rack_variant(ps, z, state)
    # issue 521: the lower bay's real cooling, power and safety parts replace their envelopes (lower_bay/layout.py)
    sys.path.insert(0, str(HERE)) if str(HERE) not in sys.path else None
    from lower_bay import layout as LB
    return LB.swap(ps, sys.modules[__name__], state)


def _machine_parts_base(x=0.0, y=0.0, z=0.0, state=7, with_wall=True):
    ps = frame_parts()
    if state >= 2:
        ps += motion_parts(x, y)
    if state >= 3:
        ps += bed_parts(x, y, with_wall)
    if state >= 4:
        ps += head_parts(z)
    if state >= 5:
        ps += feeder_parts()
        if z:
            for p in ps:
                if p.name.startswith("Main powder hose"):
                    p.mesh = tube_mesh(hose_route(z), 5.0)
    if state >= 6:
        ps += lower_parts()
        if z:
            for p in ps:
                if p.name.startswith("Process fiber"):
                    p.mesh = tube_mesh(fiber_route(z)["points"], 6.0)
    if state >= 7:
        ps += enclosure_parts()
    return [p for p in ps if p.state <= state]


# ------------------------------------------------------------------------------------------------ variant "rack"
# `python model.py --variant rack`: the laser, the electrical cabinet's contents, the buck-boost transformer and the
# spare fiber coil move into a 19-inch rack cabinet on the machine's left, and the lower bay is RACK_DZ shorter.
# Everything above the lower bay is the baseline geometry moved down by RACK_DZ, so its clearances are unchanged.
VARIANT = None
RACK_DZ = 150.0            # lower bay 800 -> 650 mm: the cooling skid (top Z 550) is the tallest part left in it
RACK = {"x0": -1140.0, "x1": -140.0, "y0": 125.0, "y1": 725.0, "z1": 1200.0, "units": 24}
# 600 W x 1000 D x 24U floor cabinet (estimate), its depth along X and its front facing -X (away from the machine);
# 24U = 24 x 44.45 = 1,067 mm of rails, about 1,200 mm outside with plinth and roof (estimate).
RACK_FIBER = {"x": -164.0, "y": 562.0, "z": 700.0, "R": 200.0}
# The laser lies in the rack with its front panel (fiber exit) toward the machine; the fiber leaves it heading +X,
# bends up at R 200 into the frame's left gap (X 56) and joins the baseline's rolling U-loop.
RACK_DROP = ("Fiber laser 1 kW", "Laser shelf", "Electrical cabinet", "Buck-boost transformer", "Spare fiber coil",
             "Process fiber", "Leveling feet", "Frame posts", "Frame rails", "Chamber floor plate",
             "Chamber roof plate", "Lower-bay side and back skins", "Lower-bay front doors", "Exhaust hose")
RACK_KEEP = ("Drip tray", "Cooling skid", "Brazed-plate heat exchanger", "HEPA exhaust housing", "Gas panel")


def _shifted(p, dz):
    q = Part(p.name, p.sub, p.color, p.state, None, group=p.group, mass=p._mass, material=p.material,
             grade=p.grade, src=p.src, note=p.note)
    if p.shape is not None:
        q.shape = p.shape.translate(cq.Vector(0, 0, dz))
    if p.mesh is not None:
        q.mesh = p.mesh.copy()
        q.mesh.apply_translation([0, 0, dz])
    if q._mass is None and p.material:
        q._mass = p.mass
    return q


def fiber_route_rack(z=0.0):
    """Variant fiber: laser front panel in the rack -> R 200 bend up into the left gap -> the baseline U-loop."""
    h = head_z(z)
    M = np.array([V("head_x"), V("head_y")])
    F = np.array([56.0, RACK_FIBER["y"]])
    R_u = np.linalg.norm(F - M) / 2
    relief = 50.0
    zm = h["qbh_top"] - RACK_DZ + relief
    zm_hi = head_z(V("z_stroke"))["qbh_top"] - RACK_DZ + relief
    zc = zm_hi - (zm_hi - zm) / 2
    exit_pt = np.array([RACK_FIBER["x"], RACK_FIBER["y"], RACK_FIBER["z"]])
    fixed, probs = fillet_path([exit_pt, [56.0, RACK_FIBER["y"], RACK_FIBER["z"]], [56.0, RACK_FIBER["y"], zc]],
                               RACK_FIBER["R"])
    hdir = np.append((M - F) / np.linalg.norm(M - F), 0.0)
    ctr = np.array([*(F + M) / 2, zc])
    arc = [ctr - hdir * R_u * math.cos(a) + np.array([0, 0, R_u * math.sin(a)])
           for a in np.linspace(0, math.pi, 120)[1:]]
    leg = line_pts(np.array([*M, zc]), np.array([*M, h["qbh_top"] - RACK_DZ]), 4.0)
    pts = np.vstack([fixed, np.array(arc), np.array(leg)])
    return {"points": pts, "fixed_probs": probs, "R_u": R_u, "zc": zc, "top": zc + R_u, "exit": exit_pt}


def rack_parts():
    import trimesh
    x0, x1, y0, y1, z1 = RACK["x0"], RACK["x1"], RACK["y0"], RACK["y1"], RACK["z1"]
    parts = []
    shell = box(x0, x1, y0, y1, 0, z1).cut(box(x0 + 2, x1 - 2, y0 + 2, y1 - 2, 80, z1 - 2))
    shell = shell.cut(box(x0 + 2, x1 - 2, y0 + 2, y1 - 2, 2, 78))                 # plinth, hollow
    shell = shell.cut(box(x1 - 5, x1 + 5, RACK_FIBER["y"] - 40, RACK_FIBER["y"] + 40,
                          RACK_FIBER["z"] - 40, RACK_FIBER["z"] + 60))              # brush slot for the fiber
    parts.append(Part("19-inch rack cabinet 600 W x 1000 D x 24U (estimate)", "rack", "#2f3439", 6, shell,
                      mass=70.0, grade="D", src="estimate (600 x 1000 floor cabinet, 24U = 1,067 mm of rails)"))
    lz0 = RACK_FIBER["z"] - 80.0                                   # fiber exits 80 mm above the box's bottom
    ld, lw, lh = V("laser_d"), V("laser_w"), V("laser_h")
    lx1 = RACK_FIBER["x"]
    yc = (y0 + y1) / 2
    shelves = [box(x0 + 40, x1 - 40, y0 + 20, y1 - 20, zz - 4, zz) for zz in (104.0, 380.0, lz0)]
    parts.append(Part("Rack shelves (3)", "rack", "#555c63", 6, fuse(*shelves), mass=9.0, grade="D",
                      src="estimate (1.5 mm steel fixed shelves)"))
    parts.append(Part("Fiber laser 1 kW (Raycus RFL-C1000 single-module box)", "laser", COL["laser"], 6,
                      box(lx1 - ld, lx1, yc - lw / 2, yc + lw / 2, lz0, lz0 + lh), mass=55.0, grade="B",
                      src="raycus1k", note="4U; front panel (fiber exit) toward the machine"))
    parts.append(Part("Controls (rack-mount, 8U: PC, Mesa cards, drives, PSU, PIDs)", "lower", "#c4c9ce", 6,
                      box(x0 + 60, x0 + 660, yc - 241, yc + 241, 812, 812 + 8 * 44.45), mass=25.0, grade="D",
                      src="design P12 contents in 8U (estimate)"))
    parts.append(Part("Buck-boost transformer 208 -> 230 V, 1.5 kVA", "lower", "#4d4d4d", 6,
                      box(x0 + 300, x0 + 500, yc - 75, yc + 75, 104, 354), mass=15.0, grade="D",
                      src="design P19 (200 x 150 x 250)"))
    coil = trimesh.creation.torus(major_radius=200, minor_radius=14, major_sections=48, minor_sections=10)
    coil.apply_translation([x0 + 330, yc, 380.0 + 14])
    parts.append(Part("Spare fiber coil (Ø400, flat on a rack shelf)", "laser", COL["fiber"], 6, None, mesh=coil,
                      mass=1.0, grade="D", src="estimate"))
    return parts


def rack_variant(ps, z=0.0, state=7):
    """The baseline parts turned into the rack variant (see RACK_*)."""
    out = []
    for p in ps:
        if any(p.name.startswith(k) for k in RACK_DROP):
            continue
        if any(p.name.startswith(k) for k in RACK_KEEP):
            out.append(p)
            continue
        out.append(_shifted(p, -RACK_DZ))
    saved = {k: P[k] for k in ("lb_top", "ch_z0", "ch_z1", "frame_h")}
    try:
        for k in saved:
            P[k] = (saved[k][0] - RACK_DZ, saved[k][1] + f" (variant rack: {RACK_DZ:.0f} mm lower)")
        out = frame_parts() + out
        W, Dp, t, lb = V("frame_w"), V("frame_d"), V("tube"), V("lb_top")
    finally:
        P.update(saved)
    if state >= 6:
        ex, _ = fillet_path([[944, 600, 1385 - RACK_DZ], [944, 600, 1000 - RACK_DZ], [944, 230, 1000 - RACK_DZ],
                             [944, 230, 440]], 60)
        out.append(Part("Exhaust hose 3/4 in. to HEPA", "lower", "#8f8f8f", 6, None, mesh=tube_mesh(ex, 13.5),
                        mass=0.5, grade="D", src="design P15 says 1 in.; OD 27 is the most the 32 mm gap takes"))
        out += rack_parts()
        out.append(Part("Process fiber (armored, laser to QBH)", "laser", COL["fiber"], 6, None, group="flexz",
                        mesh=tube_mesh(fiber_route_rack(z)["points"], 6.0), mass=1.0, grade="D",
                        src="design P1 (10 m armored, Ø12)"))
    if state >= 7:
        skins = [box(0, 1.5, t, Dp - t, 90, lb), box(W - 1.5, W, t, Dp - t, 90, lb), box(t, W - t, Dp - 1.5, Dp, 90, lb)]
        out.append(Part("Lower-bay side and back skins", "encl", "#b8bec4", 7, fuse(*skins), material="steel",
                        grade="M", src="estimate (1.5 mm)"))
        lbd = [box(t + 2, W / 2 - 2, 0, 1.5, 92, lb - 2), box(W / 2 + 2, W - t - 2, 0, 1.5, 92, lb - 2)]
        out.append(Part("Lower-bay front doors (2)", "encl", "#a7aeb5", 7, fuse(*lbd), material="steel", grade="M",
                        src="estimate (1.5 mm)"))
    return [p for p in out if p.state <= state]


# ------------------------------------------------------------------------------------------------ UR12e kinematics
UR_A = [0.0, -612.7, -571.55, 0.0, 0.0, 0.0]            # mm, ur_dh (UR10e/UR12e table)
UR_D = [180.7, 0.0, 0.0, 174.15, 119.85, 116.55]        # mm
UR_ALPHA = [math.pi / 2, 0.0, 0.0, math.pi / 2, -math.pi / 2, 0.0]
UR_LIM = [(-2 * math.pi, 2 * math.pi)] * 2 + [(-math.pi, math.pi)] + [(-2 * math.pi, 2 * math.pi)] * 3  # ur_limits


def dh(a, d, al, th):
    ct, st, ca, sa = math.cos(th), math.sin(th), math.cos(al), math.sin(al)
    return np.array([[ct, -st * ca, st * sa, a * ct], [st, ct * ca, -ct * sa, a * st], [0, sa, ca, d], [0, 0, 0, 1.0]])


def ur_fk_all(q):
    T = np.eye(4)
    out = [T]
    for i in range(6):
        T = T @ dh(UR_A[i], UR_D[i], UR_ALPHA[i], q[i])
        out.append(T)
    return out


def ur_fk(q):
    return ur_fk_all(q)[-1]


def ur_ik(T):
    """All analytic solutions (up to 8) for flange pose T in the base frame (after Hawkins 2013, with the
    planar two-link step written for this DH table; checked by FK round trip in checks.py)."""
    a2, a3 = UR_A[1], UR_A[2]
    d1, d4, d5, d6 = UR_D[0], UR_D[3], UR_D[4], UR_D[5]
    sols = []
    p05 = T @ np.array([0, 0, -d6, 1.0])
    r = math.hypot(p05[0], p05[1])
    if r < abs(d4):
        return sols
    psi = math.atan2(p05[1], p05[0])
    phi = math.acos(d4 / r)
    for t1 in (psi + phi + math.pi / 2, psi - phi + math.pi / 2):
        c5 = (T[0, 3] * math.sin(t1) - T[1, 3] * math.cos(t1) - d4) / d6
        if abs(c5) > 1:
            continue
        for t5 in (math.acos(c5), -math.acos(c5)):
            s5 = math.sin(t5)
            Ti = np.linalg.inv(T)
            if abs(s5) < 1e-9:
                t6 = 0.0
            else:
                t6 = math.atan2((-Ti[1, 0] * math.sin(t1) + Ti[1, 1] * math.cos(t1)) / s5,
                                (Ti[0, 0] * math.sin(t1) - Ti[0, 1] * math.cos(t1)) / s5)
            T01 = dh(UR_A[0], d1, UR_ALPHA[0], t1)
            T45 = dh(UR_A[4], d5, UR_ALPHA[4], t5)
            T56 = dh(UR_A[5], d6, UR_ALPHA[5], t6)
            T14 = np.linalg.inv(T01) @ T @ np.linalg.inv(T45 @ T56)
            px, py = T14[0, 3], T14[1, 3]          # joints 2-3 move in frame 1's x-y plane
            c3 = (px * px + py * py - a2 * a2 - a3 * a3) / (2 * a2 * a3)
            if abs(c3) > 1:
                continue
            for t3 in (math.acos(c3), -math.acos(c3)):
                t2 = math.atan2(py, px) - math.atan2(a3 * math.sin(t3), a2 + a3 * math.cos(t3))
                T12 = dh(UR_A[1], UR_D[1], UR_ALPHA[1], t2)
                T23 = dh(UR_A[2], UR_D[2], UR_ALPHA[2], t3)
                T34 = np.linalg.inv(T12 @ T23) @ T14
                t4 = math.atan2(T34[1, 0], T34[0, 0])
                q = np.array([t1, t2, t3, t4, t5, t6])
                q = (q + math.pi) % (2 * math.pi) - math.pi
                sols.append(q)
    return sols


def ur_jacobian(q):
    Ts = ur_fk_all(q)
    pe = Ts[-1][:3, 3]
    J = np.zeros((6, 6))
    for i in range(6):
        zi, pi = Ts[i][:3, 2], Ts[i][:3, 3]
        J[:3, i] = np.cross(zi, pe - pi) / 1000.0     # m/rad
        J[3:, i] = zi
    return J


# Robot-variant layout (all estimates; the MiR250 outline from the task / mir250)
RV = {
    "mir": (1700.0, 2500.0, 0.0, 580.0, 0.0, 300.0),     # 800 x 580 x 300
    "top": (1800.0, 2400.0, 40.0, 540.0, 300.0, 550.0),   # top module holding the UR control box (estimate)
    "base": np.array([2300.0, 290.0, 550.0]),
    "table": (2600.0, 3300.0, -60.0, 640.0, 0.0, 750.0),  # 700 x 700 bench, top at 750 (estimate)
    "plate_c": np.array([2950.0, 290.0]),                 # 650 mm from the robot base axis (estimate)
}
RV["sub_top"] = RV["table"][5] + V("ins_t") + V("heater_t") + V("sub_t")

# Head on the flange (side mount): head axis parallel to -y_flange, 65 mm in front of the flange face;
# the TCP (powder focus) 264 mm below the flange center along the head axis (estimate: 20 mm clamp plate).
TOOL_OFF = 65.0
TCP_DOWN = 250.0 + 14.0
T_FT = np.array([[1, 0, 0, 0], [0, 0, -1, -TCP_DOWN], [0, 1, 0, TOOL_OFF], [0, 0, 0, 1.0]])


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])


def tl(p):
    T = np.eye(4)
    T[:3, 3] = p
    return T


def T_world_base(dx=0.0, dy=0.0, dyaw_deg=0.0):
    """Robot base pose in the world, with a MiR docking error (dx, dy in mm, yaw in degrees about the MiR
    center)."""
    mc = np.array([(RV["mir"][0] + RV["mir"][1]) / 2, (RV["mir"][2] + RV["mir"][3]) / 2, 0.0])
    Tm = tl(mc + np.array([dx, dy, 0])) @ rz(math.radians(dyaw_deg)) @ tl(-mc)
    return Tm @ tl(RV["base"]) @ rz(math.pi)   # DH base x-axis points toward -X world; rotated to face +X


def tcp_target(p_world, yaw):
    """TCP frame: z down (nozzle vertical), x along the world angle `yaw`."""
    z = np.array([0, 0, -1.0])
    x = np.array([math.cos(yaw), math.sin(yaw), 0.0])
    y = np.cross(z, x)
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = x, y, z, p_world
    return T


ROBOT_LINK_R = [95.0, 75.0, 55.0, 45.0, 45.0, 45.0]   # mm, link radii (estimate; footprint Ø190 from ur12e)
# DH frame each link mesh is rigid with (standard DH: link i, ending at frame i's origin, moves with frame i)
LINK_FRAME = {"base": 1, "shoulder": 1, "upper arm": 2, "elbow": 2, "forearm": 3, "wrist 1": 4, "wrist 2": 5,
              "wrist 3": 6}
ROBOT_YAW_REL = math.radians(315.0)   # tool yaw relative to the radial direction, chosen by checks.robot_reach
ROBOT_BRANCH = (1, 1, 1)              # IK branch chosen by checks.robot_reach


def robot_link_segments(q, Twb):
    """Capsule axis segments (world): base, shoulder, upper arm, elbow, forearm, wrists 1-3. The DH model folds
    the lateral offsets into d4; the arm tubes are placed at 176 mm (upper arm) and 39 mm (forearm) from the
    base plane along the joint-2 axis (estimate, from the UR10e/UR12e offsets 176 - 137 = 39)."""
    Ts = [Twb @ T for T in ur_fk_all(q)]
    P = [T[:3, 3] for T in Ts]
    z = [T[:3, 2] for T in Ts]
    return [
        (P[0], P[1], 95.0, "base"),
        (P[1] - z[1] * 10, P[1] + z[1] * 200, 75.0, "shoulder"),
        (P[1] + z[1] * 176, P[2] + z[1] * 176, 55.0, "upper arm"),
        (P[2] + z[1] * 30, P[2] + z[1] * 190, 60.0, "elbow"),
        (P[2] + z[1] * 39, P[3] + z[1] * 39, 45.0, "forearm"),
        (P[3], P[4], 45.0, "wrist 1"),
        (P[4], P[5], 45.0, "wrist 2"),
        (P[5], P[6], 45.0, "wrist 3"),
    ]


def robot_parts(q=None, dock=(0.0, 0.0, 0.0)):
    """Robot variant scene. Links are cylinders on the DH frames (grade B kinematics, link radii estimate)."""
    import trimesh
    Twb = T_world_base(*dock)
    if q is None:
        q = robot_home_working_pose()
    parts = []
    m = RV["mir"]
    parts.append(Part("MiR250 mobile base (800 x 580 x 300)", "robot", COL["mir"], 8, box(*m), mass=94.0,
                      grade="B", src="mir250"))
    parts.append(Part("Top module with UR control box (estimate)", "robot", "#5d6d7e", 8, box(*RV["top"]), mass=30.0,
                      grade="D", src="estimate"))
    t = RV["table"]
    tbl = box(t[0], t[1], t[2], t[3], t[5] - 30, t[5])
    for lx in (t[0] + 20, t[1] - 60):
        for ly in (t[2] + 20, t[3] - 60):
            tbl = tbl.fuse(box(lx, lx + 40, ly, ly + 40, 0, t[5] - 30))
    parts.append(Part("Fixed table 700 x 700 (steel)", "robot", COL["table"], 8, tbl, material="steel", grade="M",
                      src="estimate"))
    pc = RV["plate_c"]
    zt = t[5]
    parts.append(Part("Insulation board (robot table)", "robot", "#e8e2cf", 8,
                      box(pc[0] - 125, pc[0] + 125, pc[1] - 125, pc[1] + 125, zt, zt + V("ins_t")), material="calsil",
                      grade="D", src="design P6"))
    zh = zt + V("ins_t")
    parts.append(Part("Heater plate (robot table)", "robot", COL["heat"], 8,
                      box(pc[0] - 100, pc[0] + 100, pc[1] - 100, pc[1] + 100, zh, zh + V("heater_t")), material="steel",
                      grade="M", src="design P6"))
    zs = zh + V("heater_t")
    parts.append(Part("Substrate (robot table)", "robot", "#b87333", 8,
                      box(pc[0] - 75, pc[0] + 75, pc[1] - 75, pc[1] + 75, zs, zs + V("sub_t")), material="steel",
                      grade="M", src="design P6"))
    zw = zs + V("sub_t")
    parts.append(Part("Test wall (robot table)", "build", COL["build"], 8,
                      box(pc[0] - 30, pc[0] + 30, pc[1] - 5, pc[1] + 5, zw, zw + V("wall_h")), material="cu",
                      grade="M", src="task"))
    masses = {"base": 7.369, "upper arm": 13.051, "forearm": 3.989, "wrist 1": 2.1, "wrist 2": 1.98, "wrist 3": 0.615}
    for i, (a, b, r, nm) in enumerate(robot_link_segments(q, Twb)):
        L = np.linalg.norm(b - a)
        cylm = trimesh.creation.cylinder(radius=r, height=L, sections=28)
        zax = (b - a) / L
        R = trimesh.geometry.align_vectors([0, 0, 1], zax)
        cylm.apply_transform(R)
        cylm.apply_translation((a + b) / 2)
        parts.append(Part(f"UR12e {nm}", "robot", COL["robot"], 8, None, mesh=cylm, mass=masses.get(nm, 0.0),
                          grade="B", src="ur_dh (kinematics, link masses); link radii estimate",
                          group=f"robot_frame_{LINK_FRAME[nm]}"))
    # head on the flange
    Tf = Twb @ ur_fk(q)
    hd = robot_head_mesh(Tf)
    for nm, mesh, col in hd:
        parts.append(Part(nm, "robot", col, 8, None, mesh=mesh, mass=0.0, grade="D", src="design P3",
                          group="robot_frame_6"))
    return parts


def robot_head_mesh(Tf):
    """Head meshes for a flange pose Tf (world): clamp plate, body, nozzle, shielding cup."""
    import trimesh
    Tt = Tf @ T_FT            # TCP frame (z along the nozzle)
    ax = Tt[:3, 2]
    tip = Tt[:3, 3] - ax * 14.0
    out = []
    body = trimesh.creation.box(extents=[90, 90, 360])
    Rb = np.eye(4)
    Rb[:3, :3] = Tt[:3, :3]
    body.apply_transform(Rb)
    body.apply_translation(tip - ax * (60 + 180))
    out.append(("Cladding head body (robot)", body, COL["head"]))
    noz = trimesh.creation.cone(radius=20, height=60, sections=24)   # apex on +z, which Rb turns down
    noz.apply_transform(Rb)
    noz.apply_translation(tip - ax * 60)
    out.append(("Nozzle (robot)", noz, "#b87333"))
    cup = trimesh.creation.annulus(r_min=30, r_max=40, height=60, sections=28)
    cup.apply_transform(Rb)
    cup.apply_translation(tip - ax * 30 + ax * 0)
    out.append(("Local shielding cup Ø80 (robot)", cup, "#9aa3ab"))
    plate = trimesh.creation.box(extents=[120, 120, 20])
    Rp = np.eye(4)
    Rp[:3, :3] = Tf[:3, :3]
    plate.apply_transform(Rp)
    plate.apply_translation(Tf[:3, 3] + Tf[:3, 2] * 10)
    out.append(("Head mounting plate (robot)", plate, "#5a6570"))
    return out


def robot_poses():
    """A raster over the plate and ten layers of the 60 mm test wall, solved with the branch and tool yaw that
    checks.robot_reach picked. For each pose: joint angles (deg) and the world 4x4 of DH frames 1-6. A link mesh
    exported at the export pose moves to pose k by T_i(k) @ inv(T_i(export))."""
    sys.path.insert(0, str(HERE))
    import checks as C
    Twb = T_world_base()
    Tbw = np.linalg.inv(Twb)
    pc = RV["plate_c"]
    radial = math.atan2(pc[1] - RV["base"][1], pc[0] - RV["base"][0])
    yaw = radial + ROBOT_YAW_REL
    path = []
    for i, v in enumerate(np.linspace(-60, 60, 7)):                   # serpentine over the plate (5 mm above it)
        us = np.linspace(-60, 60, 9) if i % 2 == 0 else np.linspace(60, -60, 9)
        path += [(pc[0] + u, pc[1] + v, RV["sub_top"] + 5, "plate raster") for u in us]
    for layer in range(10):                                           # wall layers, 4 mm each
        us = np.linspace(-30, 30, 7) if layer % 2 == 0 else np.linspace(30, -30, 7)
        path += [(pc[0] + u, pc[1], RV["sub_top"] + 4 * (layer + 1), f"wall layer {layer + 1}") for u in us]
    poses = []
    for x, y, z, tag in path:
        sols = C.ur_ik_branches(Tbw @ tcp_target(np.array([x, y, z]), yaw) @ np.linalg.inv(T_FT))
        q = sols.get(ROBOT_BRANCH)
        if q is None:
            continue
        Ts = [Twb @ T for T in ur_fk_all(q)]
        poses.append({"tag": tag, "tcp_mm": [round(x, 1), round(y, 1), round(z, 1)],
                      "q_deg": [round(math.degrees(v), 3) for v in q],
                      "T_world_frames_1_6": [np.round(T, 4).tolist() for T in Ts[1:]]})
    q0 = robot_home_working_pose(ROBOT_YAW_REL)
    T0 = [np.round(Twb @ T, 4).tolist() for T in ur_fk_all(q0)[1:]]
    return {"note": "UR12e on the MiR250; meshes in stl/ are at the export pose; frame i meshes move by "
                    "T_i(pose) @ inv(T_i(export))", "export_pose_q_deg": [round(math.degrees(v), 3) for v in q0],
            "export_pose_T_world_frames_1_6": T0, "branch": list(ROBOT_BRANCH),
            "tool_yaw_deg_rel_radial": round(math.degrees(ROBOT_YAW_REL), 1), "poses": poses}


def robot_home_working_pose(yaw=None):
    """IK at the plate center at standoff, choosing the elbow-up, wrist-out branch (see checks.robot)."""
    Twb = T_world_base()
    pc = RV["plate_c"]
    p = np.array([pc[0], pc[1], RV["sub_top"] + V("wall_h")])
    radial = math.atan2(pc[1] - RV["base"][1], pc[0] - RV["base"][0])
    yaw = radial + (ROBOT_YAW_REL if yaw is None else yaw)
    Tt = tcp_target(p, yaw)
    Tf = np.linalg.inv(Twb) @ Tt @ np.linalg.inv(T_FT)
    sys.path.insert(0, str(HERE))
    import checks as C
    sols = C.ur_ik_branches(Tf)
    return sols.get(ROBOT_BRANCH, next(iter(sols.values())) if sols else np.zeros(6))


# ------------------------------------------------------------------------------------------------ meshing / export
def part_mesh(p, tol=0.4):
    import trimesh
    if p.mesh is not None:
        return p.mesh
    v, f = p.shape.tessellate(tol, 0.35)
    m = trimesh.Trimesh(np.array([(q.x, q.y, q.z) for q in v]), np.array(f), process=True)
    return m


def slug(s):
    import re
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def export(outdir=OUT):
    import trimesh
    t0 = time.time()
    (outdir / "stl").mkdir(parents=True, exist_ok=True)
    for f in (outdir / "stl").glob("*.stl"):
        f.unlink()
    ps = machine_parts(*HOME, state=7)
    rparts = robot_parts() if VARIANT is None else []
    recs = []
    seen = set()
    asm = cq.Assembly(name="CuDED-1")
    for p in ps + rparts:
        s = slug(p.name)
        while s in seen:
            s += "-b"
        seen.add(s)
        m = part_mesh(p)
        fn = f"stl/{s}.stl"
        m.export(outdir / fn)
        recs.append({"name": p.name, "file": fn, "subsystem": p.sub, "color": p.color, "state": p.state,
                     "motion_group": p.group, "transform": np.eye(4).round(6).tolist(), "mass_kg": round(p.mass, 3),
                     "grade": p.grade, "source": SRC.get(p.src, p.src), "note": p.note,
                     "bbox_mm": np.round(m.bounds, 1).tolist()})
        if p.shape is not None:
            try:
                asm.add(cq.Workplane().add(p.shape), name=s, color=cq.Color(p.color))
            except Exception:
                pass
    # flexible lines at three Z positions, for a renderer
    flex = []
    for z in (0.0, 100.0, 200.0):
        hose = tube_mesh(hose_route(z), 5.0)
        if VARIANT == "rack":
            hose.apply_translation([0, 0, -RACK_DZ])
        fr = fiber_route_rack(z) if VARIANT == "rack" else fiber_route(z)
        for nm, mesh in (("fiber", tube_mesh(fr["points"], 6.0)), ("main-powder-hose", hose)):
            fn = f"stl/flex-{nm}-z{int(z):03d}.stl"
            mesh.export(outdir / fn)
            flex.append({"name": nm, "z_mm": z, "file": fn})
    states = {1: "frame", 2: "motion", 3: "bed and heater", 4: "head (Z stage, bellows)", 5: "feeders and hoses",
              6: "laser and lower bay", 7: "enclosure panels and door", 8: "robot variant (separate scene)"}
    meta = {
        "model": "CuDED-1 (provisional), custom-ded/cad/model.py", "units": "mm",
        "frame": "origin at the frame's front-left floor corner; X right, Y back, Z up",
        "states": states,
        "motion_groups": {
            "static": "fixed",
            "y": "translate (0, dy, 0), dy in [-150, 150] (Y carriage, X module)",
            "xy": "translate (dx, dy, 0), dx, dy in [-150, 150] (table, heater stack, substrate, build)",
            "z": "translate (0, 0, dz), dz in [0, 200] (head, clamp, arm, carriage, hoses inside the bellows)",
            "bellows": "scale along Z between its lower flange (fixed) and the clamp plate (moves with z)",
            "flexz": "re-shaped with z: use flex[] meshes at z = 0, 100, 200",
            "flexy": "bellows covers on the Y screw (stretch with dy)", "flexxy": "bellows covers on the X screw",
            "door": "rotate about the hinge axis X = %.0f, Y = %.0f (vertical), 0-100 degrees outward" % (
                V("head_x") - V("door_w") / 2 - 25, V("ch_y0") - V("wall_t") - 14),
        },
        "home_pose": {"x": HOME[0], "y": HOME[1], "z": HOME[2],
                      "note": "z = 0 is the lowest head position (tip 12 mm over the substrate); the STLs are at "
                              "z = 40 (tip 12 mm over the finished 40 mm wall). Translate group z by (z - 40)."},
        "transform_note": "every STL is in world mm at the home pose; transform is identity (row-major 4x4)",
        "parts": recs, "flex": flex,
        "robot_poses": "robot_poses.json (UR12e joint angles and per-link 4x4 transforms along a raster path)",
        "robot_frames": "parts with motion_group robot_frame_i ride on DH frame i (see robot_poses.json)",
    }
    if VARIANT == "rack":
        meta["model"] += " --variant rack"
        meta["variant"] = (f"rack: laser, controls, transformer and spare fiber in a 19-inch rack at X "
                           f"{RACK['x0']:.0f}..{RACK['x1']:.0f}; lower bay {RACK_DZ:.0f} mm shorter, so everything "
                           f"above it is {RACK_DZ:.0f} mm lower than in the baseline")
        meta["states"][6] = "lower bay and laser rack"
        meta.pop("robot_poses"); meta.pop("robot_frames"); meta["states"].pop(8)
    (outdir / "parts.json").write_text(json.dumps(meta, indent=1))
    if VARIANT is None:
        (outdir / "robot_poses.json").write_text(json.dumps(robot_poses(), indent=0))
    step_ok = None
    try:
        asm.save(str(outdir / "cuded1.step"))
        step_ok = (outdir / "cuded1.step").stat().st_size
    except Exception as e:  # pragma: no cover
        step_ok = f"failed: {e}"
    total = sum(f.stat().st_size for f in (outdir / "stl").glob("*.stl"))
    return {"n_parts": len(recs), "stl_bytes": total, "step": step_ok, "seconds": round(time.time() - t0, 1),
            "mass_machine_kg": round(sum(p.mass for p in ps), 1),
            "mass_robot_scene_kg": round(sum(p.mass for p in rparts), 1)}


if __name__ == "__main__":
    t0 = time.time()
    if "--variant" in sys.argv:
        VARIANT = sys.argv[sys.argv.index("--variant") + 1]
        assert VARIANT == "rack", "only --variant rack exists"
        r = export(OUT / "variant-rack")
    else:
        r = export()
    print(json.dumps(r, indent=1))
    print("elapsed", round(time.time() - t0, 1), "s")
