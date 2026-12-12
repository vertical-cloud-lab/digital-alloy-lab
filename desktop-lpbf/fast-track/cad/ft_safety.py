"""The fast-track machine's safety equipment in the room (#412): what the CAD and the video's room model draw.

One list of primitives (boxes, vertical cylinders and lettering), in ft_model's frame (mm, z up, the floor at
bench_z - 914.4), feeds both:
  - the video's room model: video/scene.py room() and service_barrier() take triangle meshes from meshes();
  - the CAD: solids() gives CadQuery solids, written to out/ft-safety.step, and render() draws check images of them
    with FT-1 (img/cad-safety-door.png, cad-safety-inside.png, cad-safety-service.png).

What is drawn (day0/safety-equipment.md has the parts, the ratings and the reasons; the S numbers are parts.csv's):
  room, always there
    - the back wall, standing for the wall of CB 154's powder enclosure, with its strip doors: clear PVC strips in a
      doorway, drawn 4 x 7 ft about 3 m from the focus. The real doorway's size and place, and what the enclosure's
      walls are made of, are to be measured;
    - outside the strip doors: the lit sign (S7: Thorlabs LSS10 lightbox with the LSS10D4 Class 4 DANGER sign, lettered
      LASER IN USE - DO NOT ENTER; lit only while the safety relay's outputs are closed, control/README.md 2.1), the
      posted procedures and the authorized-user list under it (S11), and the eyewash (S28), kept out of the powder
      enclosure;
    - inside, by the doors: the laser eyewear dispenser (S12), the Class D extinguisher (S3), the first aid kit (S27),
      the lockout/tagout kit (S26), the powder spill kit under its sign (S19) and the powder cabinet (S21);
  service, set up only while the beam path is open (alignment, power checks, head service)
    - a ring of portable laser barrier panels around the bench (S9: Laservision USA BFS.M5P06 folding panels,
      49.5 x 83 in., ten panels on a 3.8 x 2.5 m ring), with the ANSI NOTICE sign of the temporary laser controlled
      area on its entry panel (S10).

Run:  xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/ft_safety.py [step] [render]
"""
from __future__ import annotations

import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BENCH_H = 914.4                    # bench top above the floor (video/scene.py)

# ------------------------------------------------------------------------------------------------ the room
ROOM_X = (-2600.0, 2200.0)         # the room model's floor (video/scene.py room())
ROOM_Y = (-2400.0, 2400.0)
WALL_Y, WALL_T, ROOM_H = 2400.0, 20.0, 2700.0      # the back wall's inside face, thickness, height
OUT_Y = WALL_Y + WALL_T            # its outside face, on the rest of CB 154 outside the powder enclosure
DOOR = dict(x0=-2300.0, x1=-1080.0, h=2134.0)       # the strip doors: 4 x 7 ft (to be measured)
STRIP = dict(w=203.0, t=2.0, pitch=101.5, gap=25.0)  # 8 in. x 0.080 in. clear PVC strips, half overlapped
OUTSIDE_Y = 4400.0                 # the floor outside the enclosure, for the door camera

# the service barrier: Laservision USA BFS.M5P06 folding panels, 49.5 in. x 83 in. (1257 x 2108 mm), on casters
PANEL = dict(w=1257.0, h=2108.0, t=25.0, lift=70.0)
RING = dict(x0=-2140.0, nx=3, y0=-1650.0, ny=2)      # 3 panels along x, 2 along y: 3.77 x 2.51 m, 10 panels

# cameras (pos, focal point, view angle), in the same frame: for the video and for render()
CAMS = dict(
    door=((-350.0, 5900.0, 470.0), (-1250.0, 2420.0, 80.0), 44),           # outside the strip doors, at eye height
    inside=((1950.0, 250.0, 480.0), (-500.0, 2400.0, -270.0), 50),         # along the wall by the doors, from the right
    service=((-3600.0, -4700.0, 2300.0), (-250.0, -300.0, -350.0), 40),     # the barrier ring and its entry
)

# colors
C = dict(wall="#eef0f2", floor="#d9dcdf", rail="#8d969e", black="#16181b",
         white="#ffffff", lit="#fffdf0", red="#d0202a", blue="#1f5aa6", yellow="#f2c21b", green="#1f8a4c",
         gray="#e6e8ea", steel="#9aa3ab", dark="#30353b", panel="#3a4047", lotored="#c62828", sheet="#fbfbf7",
         cabinet="#7d8b99", ink="#111111")
# the strips' tints, by i % 4: neighbors differ, so the strips still read as strips where the video draws them opaque
STRIP_TINTS = ("#cfe3ea", "#a8c4cf", "#bcd4dd", "#93b3c1")


def floor_z(bench_z):
    return bench_z - BENCH_H


# ------------------------------------------------------------------------------------------------ primitives
# Each primitive: dict(name, kind, set, color, opacity, pid, ...geometry). kind "box": x0..z1; "cyl": c, r, z0, z1
# (vertical); "text": s, c (center of the lettering's back, on the face it stands on), h (cap-to-descender height),
# face ("+y", "-y", "+x", "-x": the way it faces), depth.
_FACES = {"+y": ((-1, 0, 0), (0, 1, 0)), "-y": ((1, 0, 0), (0, -1, 0)),
          "+x": ((0, 1, 0), (1, 0, 0)), "-x": ((0, -1, 0), (-1, 0, 0))}     # face -> (reading direction, normal)


def _p(out, name, kind, where, color, pid="", opacity=1.0, **g):
    out.append(dict(name=name, kind=kind, set=where, color=color, pid=pid, opacity=opacity, **g))


def box(out, name, x0, x1, y0, y1, z0, z1, color, where="room", pid="", opacity=1.0):
    _p(out, name, "box", where, color, pid, opacity, x0=min(x0, x1), x1=max(x0, x1), y0=min(y0, y1), y1=max(y0, y1),
       z0=min(z0, z1), z1=max(z0, z1))


def cyl(out, name, cx, cy, r, z0, z1, color, where="room", pid="", opacity=1.0):
    _p(out, name, "cyl", where, color, pid, opacity, c=(cx, cy), r=r, z0=z0, z1=z1)


def plate(out, name, c, w, h, t, face, color, where="room", pid=""):
    """A plate w (reading direction) x h (up), t thick, its back centered on c, standing out along face's normal."""
    r, n = (np.array(v, float) for v in _FACES[face])
    a = np.array(c, float) - r * w / 2
    b = np.array(c, float) + r * w / 2 + n * t
    box(out, name, a[0], b[0], a[1], b[1], c[2] - h / 2, c[2] + h / 2, color, where, pid)
    return tuple(np.array(c, float) + n * t)            # the plate's front, for what goes on it


def text(out, name, s, c, h, face, color, where="room", pid="", depth=1.0):
    _p(out, name, "text", where, color, pid, 1.0, s=s, c=tuple(c), h=h, face=face, depth=depth)


def sign(out, name, c, face, header, lines, where="room", pid="", kind="danger", w=356.0, h=254.0, lit=False):
    """An ANSI Z535.4 sign, 14 x 10 in.: a header band (DANGER: black with a red panel; NOTICE: blue) and the lettering.
    c is the center of the sign's back; lit, a lightbox's face. Returns nothing; adds the plates and the lettering."""
    c = np.array(c, float)
    front = np.array(plate(out, f"{name}: sign", c, w, h, 1.5, face, C["lit"] if lit else C["white"], where, pid))
    hb = 0.26 * h                                                     # header band height
    hc = front + np.array([0, 0, h / 2 - hb / 2])
    if kind == "danger":
        f2 = plate(out, f"{name}: header", hc, w - 6, hb - 3, 0.8, face, C["black"], where, pid)
        f3 = plate(out, f"{name}: DANGER panel", f2, 0.52 * w, 0.72 * hb, 0.6, face, C["red"], where, pid)
        text(out, f"{name}: header lettering", header, f3, 0.48 * hb, face, C["white"], where, pid, 0.6)
    else:
        f2 = plate(out, f"{name}: header", hc, w - 6, hb - 3, 0.8, face, C["blue"], where, pid)
        text(out, f"{name}: header lettering", header, f2, 0.52 * hb, face, C["white"], where, pid, 0.6)
    body_top = front[2] + h / 2 - hb - 6
    body_h = h - hb - 12
    k = len(lines)
    pitch = body_h / k
    for i, (s, hh) in enumerate(lines):
        z = body_top - pitch * (i + 0.5)
        text(out, f"{name}: lettering {i + 1}", s, (front[0], front[1], z), hh, face, C["ink"], where, pid, 0.6)


def items(zf):
    """Every primitive, for the floor at zf (= bench_z - 914.4)."""
    out = []
    x0, x1, H = DOOR["x0"], DOOR["x1"], DOOR["h"]
    # --- the back wall (the powder enclosure's wall), cut for the doorway, and the floor outside it
    box(out, "Room: back wall", x1, ROOM_X[1], WALL_Y, OUT_Y, zf, zf + ROOM_H, C["wall"])
    box(out, "Room: back wall, left of the strip doors", ROOM_X[0], x0, WALL_Y, OUT_Y, zf, zf + ROOM_H, C["wall"])
    box(out, "Room: back wall, over the strip doors", x0, x1, WALL_Y, OUT_Y, zf + H, zf + ROOM_H, C["wall"])
    box(out, "Room: CB 154 floor, outside the enclosure's strip doors", ROOM_X[0], ROOM_X[1], OUT_Y, OUTSIDE_Y, zf - 20, zf,
        C["floor"])
    # --- the strip doors: a rail across the top of the doorway and clear strips, set out in four steps of 2.5 mm so
    # that no two overlapping strips share a plane
    box(out, "Room: strip-door rail", x0, x1, WALL_Y + 2, WALL_Y + 18, zf + H - 60, zf + H, C["rail"])
    n = int(math.ceil((x1 - x0 - STRIP["w"]) / STRIP["pitch"])) + 1
    pitch = (x1 - x0 - STRIP["w"]) / (n - 1)
    for i in range(n):
        xa = x0 + i * pitch
        y = WALL_Y + 5 + 2.5 * (i % 4)
        box(out, f"Room: strip doors, clear PVC strip {i + 1:02d}", xa, xa + STRIP["w"], y, y + STRIP["t"],
            zf + STRIP["gap"], zf + H - 30, STRIP_TINTS[i % 4], opacity=0.35)

    # --- outside the doors (facing +y): the lit sign, and the procedures and authorized-user list under it
    sx, sz = -760.0, zf + 1630.0
    box(out, "Lit door sign: Thorlabs LSS10 lightbox", sx - 181, sx + 181, OUT_Y, OUT_Y + 50, sz - 128.5, sz + 128.5,
        C["black"], pid="S7")
    sign(out, "Lit door sign", (sx, OUT_Y + 50, sz), "+y", "DANGER",
         [("LASER IN USE", 30.0), ("DO NOT ENTER", 30.0), ("CLASS 4 LASER - INVISIBLE RADIATION", 10.0)], pid="S7", lit=True)
    hz = zf + 1220.0
    box(out, "Posted procedures and authorized users: acrylic holder", sx - 240, sx + 240, OUT_Y, OUT_Y + 22,
        hz - 160, hz + 160, C["gray"], pid="S11")
    for k, (title, sub) in enumerate((("PROCEDURES", "SOP, SERVICE, EMERGENCY"), ("AUTHORIZED USERS", "TRAINED, LSO-APPROVED"))):
        cx = sx + (115 if k == 0 else -115)                              # reading order: left to right, from outside
        f = plate(out, f"Posted procedures and authorized users: sheet {k + 1}", (cx, OUT_Y + 22, hz), 216, 279, 0.5,
                  "+y", C["sheet"], pid="S11")
        text(out, f"Posted procedures and authorized users: title {k + 1}", title, (f[0], f[1], hz + 110), 15.0, "+y",
             C["ink"], pid="S11", depth=0.5)
        text(out, f"Posted procedures and authorized users: line {k + 1}", sub, (f[0], f[1], hz + 80), 9.0, "+y",
             C["ink"], pid="S11", depth=0.5)

    # --- inside, by the doors (facing -y)
    def wall_box(name, xa, xb, za, zb, depth, color, pid=""):
        box(out, name, xa, xb, WALL_Y - depth, WALL_Y, za, zb, color, pid=pid)

    def label(name, s, xc, zc, depth, w, h, plate_color, ink, th, pid=""):
        f = plate(out, f"{name}: label", (xc, WALL_Y - depth, zc), w, h, 0.8, "-y", plate_color, pid=pid)
        text(out, f"{name}: label lettering", s, f, th, "-y", ink, pid=pid, depth=0.6)

    # the eyewear dispenser (Uline H-4157, 14 x 8 x 6.5 in., clear acrylic) with its label above
    wall_box("Laser eyewear dispenser (Uline H-4157): LG1 glasses", -1000, -644, zf + 1300, zf + 1503, 165, "#a9c6d2",
             "S12")
    label("Laser eyewear dispenser", "LASER EYEWEAR", -822, zf + 1570, 0, 300, 52, C["yellow"], C["ink"], 22, "S12")
    # the Class D extinguisher on its bracket, its sign above (NFPA 10: top no higher than 1.53 m)
    wall_box("Class D extinguisher: wall bracket", -500, -400, zf + 300, zf + 700, 20, C["dark"], "S3")
    cyl(out, "Class D extinguisher (Met-L-X, 30 lb)", -450, WALL_Y - 20 - 98, 95, zf + 110, zf + 760, C["yellow"], pid="S3")
    cyl(out, "Class D extinguisher: valve", -450, WALL_Y - 20 - 98, 35, zf + 760, zf + 840, C["black"], pid="S3")
    label("Class D extinguisher sign", "CLASS D", -450, zf + 1150, 0, 240, 90, C["red"], C["white"], 40, "S3")
    # the first aid kit (Uline H-6470, ANSI Class B, metal case)
    wall_box("First aid kit (ANSI Class B) and burn kit", -230, 150, zf + 1350, zf + 1650, 120, C["gray"], "S27")
    f = plate(out, "First aid kit: cross, upright", (-40, WALL_Y - 120, zf + 1500), 50, 170, 0.8, "-y", C["green"],
              pid="S27")
    plate(out, "First aid kit: cross, bar", f, 170, 50, 0.4, "-y", C["green"], pid="S27")
    # the lockout/tagout kit's case on a wall shelf (Uline H-3402 and two H-3435 plug lockouts)
    wall_box("Lockout/tagout kit: shelf", 240, 680, zf + 1230, zf + 1250, 200, C["dark"], "S26")
    wall_box("Lockout/tagout kit (case)", 260, 660, zf + 1250, zf + 1550, 160, C["lotored"], "S26")
    label("Lockout/tagout kit", "LOCKOUT", 460, zf + 1480, 160, 300, 64, C["white"], C["ink"], 38, "S26")
    # the spill kit: the Met-L-X pail, a pail of dry sand and the brush and dustpan, under their sign
    for k_, (xc, col, nm) in enumerate(((760, "#f0f0ee", "Class D agent (Met-L-X, 50 lb pail)"),
                                        (1070, C["steel"], "dry sand (steel pail)"))):
        cyl(out, f"Powder spill kit: {nm}", xc, WALL_Y - 165, 150, zf, zf + 360, col, pid="S19")
        cyl(out, f"Powder spill kit: {nm}, lid", xc, WALL_Y - 165, 156, zf + 360, zf + 378, C["dark"], pid="S19")
        cyl(out, f"Powder spill kit: {nm}, band", xc, WALL_Y - 165, 152, zf + 190, zf + 250,
            C["red"] if k_ == 0 else C["yellow"], pid="S19")
    f = plate(out, "Powder spill kit: sign (FOR USE ON COMBUSTIBLE METALS ONLY)", (915, WALL_Y, zf + 1030), 178, 254,
              1.0, "-y", C["white"], pid="S19")
    for i, (s_, hh) in enumerate((("FOR USE ON", 16.0), ("COMBUSTIBLE", 19.0), ("METALS ONLY", 19.0))):
        text(out, f"Powder spill kit: sign lettering {i + 1}", s_, (f[0], f[1], zf + 1100 - 55 * i), hh, "-y", C["red"],
             pid="S19", depth=0.5)
    # the powder cabinet on the floor (Uline H-2569M, 17 x 17 x 22 in., double-wall steel), sealed cans inside
    wall_box("Powder cabinet (Uline H-2569M): sealed powder cans", 1260, 1692, zf, zf + 559, 432, C["yellow"], "S21")
    label("Powder cabinet", "AL POWDER - KEEP DRY", 1476, zf + 470, 432, 340, 44, C["white"], C["ink"], 20, "S21")

    # --- outside the doors (facing +y): the eyewash, out of the powder enclosure (Uline H-9832, 20 x 16 x 10 in.,
    # self-contained, ANSI Z358.1; water and fine aluminum powder don't mix), spray heads 33-45 in. above the floor
    box(out, "Eyewash station (Uline H-9832, self-contained, 15 min)", 254, -254, OUT_Y, OUT_Y + 254, zf + 840,
        zf + 1246, C["green"], pid="S28")
    f = plate(out, "Eyewash station: sign", (0, OUT_Y, zf + 1400), 300, 110, 1.0, "+y", C["green"], pid="S28")
    text(out, "Eyewash station: sign lettering", "EYEWASH", f, 40, "+y", C["white"], pid="S28", depth=0.6)

    # --- the service barrier: a ring of panels on casters, hinged at the corners, the NOTICE sign on the entry panel
    W, Hp, T, L = PANEL["w"], PANEL["h"], PANEL["t"], PANEL["lift"]
    xr0, yr0 = RING["x0"], RING["y0"]
    xr1, yr1 = xr0 + RING["nx"] * W, yr0 + RING["ny"] * W
    k = 0
    for side, (ax, ay, bx, by, m) in enumerate(((xr0, yr0, xr1, yr0, RING["nx"]), (xr1, yr0, xr1, yr1, RING["ny"]),
                                                (xr1, yr1, xr0, yr1, RING["nx"]), (xr0, yr1, xr0, yr0, RING["ny"]))):
        for i in range(m):
            k += 1
            pa = (ax + (bx - ax) * i / m, ay + (by - ay) * i / m)
            pb = (ax + (bx - ax) * (i + 1) / m, ay + (by - ay) * (i + 1) / m)
            if ay == by:
                box(out, f"Service barrier: panel {k:02d}", pa[0], pb[0], ay - T / 2, ay + T / 2, zf + L, zf + L + Hp,
                    C["panel"], "service", "S9")
            else:
                box(out, f"Service barrier: panel {k:02d}", ax - T / 2, ax + T / 2, pa[1], pb[1], zf + L, zf + L + Hp,
                    C["panel"], "service", "S9")
            cyl(out, f"Service barrier: hinge post {k:02d}", pa[0], pa[1], 22, zf + 20, zf + L + Hp, C["steel"],
                "service", "S9")
            for q in (0.15, 0.85):
                cx, cy = pa[0] + (pb[0] - pa[0]) * q, pa[1] + (pb[1] - pa[1]) * q
                cyl(out, f"Service barrier: caster {k:02d}-{int(q * 100)}", cx, cy, 35, zf, zf + L, C["black"],
                    "service", "S9")
    # the entry: the middle panel of the front side; its NOTICE sign faces the room
    ex = xr0 + 1.5 * W
    sign(out, "Service barrier NOTICE sign", (ex, yr0 - T / 2, zf + 1600), "-y", "NOTICE",
         [("LASER SERVICE", 26.0), ("IN PROGRESS", 26.0), ("EYEWEAR REQUIRED INSIDE", 13.0)], where="service",
         pid="S10", kind="notice")
    return out


# ------------------------------------------------------------------------------------------------ meshes (numpy)
def _box_mesh(p):
    V = np.array([[x, y, z] for x in (p["x0"], p["x1"]) for y in (p["y0"], p["y1"]) for z in (p["z0"], p["z1"])],
                 np.float32)
    F = np.array([[0, 2, 1], [1, 2, 3], [4, 5, 6], [5, 7, 6], [0, 1, 4], [1, 5, 4], [2, 6, 3], [3, 6, 7],
                  [0, 4, 2], [2, 4, 6], [1, 3, 5], [3, 7, 5]], np.int32)
    return V, F


def _cyl_mesh(p, n=32):
    (cx, cy), r, z0, z1 = p["c"], p["r"], p["z0"], p["z1"]
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ring = np.c_[cx + r * np.cos(a), cy + r * np.sin(a)]
    V = np.vstack([np.c_[ring, np.full(n, z0)], np.c_[ring, np.full(n, z1)], [[cx, cy, z0], [cx, cy, z1]]])
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [[i, j, n + i], [j, n + j, n + i], [2 * n, j, i], [2 * n + 1, n + i, n + j]]
    return V.astype(np.float32), np.array(F, np.int32)


def _frame(face):
    r, n = (np.array(v, float) for v in _FACES[face])
    return np.c_[r, (0.0, 0.0, 1.0), n]               # columns: local x, y, z in world


def _text_mesh(p):
    import pyvista as pv
    m = pv.Text3D(p["s"], depth=1.0).triangulate()
    b = m.bounds
    k = p["h"] / max(b[3] - b[2], 1e-9)
    P = np.asarray(m.points, float)
    P[:, 0] -= (b[0] + b[1]) / 2
    P[:, 1] -= (b[2] + b[3]) / 2
    P[:, 2] -= b[4]
    P[:, :2] *= k
    P[:, 2] *= p["depth"] / max(b[5] - b[4], 1e-9)
    V = P @ _frame(p["face"]).T + np.array(p["c"], float)
    F = np.asarray(m.faces).reshape(-1, 4)[:, 1:]
    return V.astype(np.float32), F.astype(np.int32)


def _mesh(p):
    return {"box": _box_mesh, "cyl": _cyl_mesh, "text": _text_mesh}[p["kind"]](p)


def meshes(zf, which=("room",)):
    """{name: dict(V, F, color, opacity, pid, sub, group)} for the sets in which, in video/scene.py's format."""
    out = {}
    for p in items(zf):
        if p["set"] in which:
            V, F = _mesh(p)
            out[p["name"]] = dict(V=V, F=F, color=p["color"], opacity=p["opacity"], pid=p["pid"],
                                  sub="room" if p["set"] == "room" else "service", group="")
    return out


# ------------------------------------------------------------------------------------------------ CAD (CadQuery)
def _solid(p):
    import cadquery as cq
    V = cq.Vector
    if p["kind"] == "box":
        return cq.Solid.makeBox(p["x1"] - p["x0"], p["y1"] - p["y0"], p["z1"] - p["z0"], V(p["x0"], p["y0"], p["z0"]))
    if p["kind"] == "cyl":
        return cq.Solid.makeCylinder(p["r"], p["z1"] - p["z0"], V(p["c"][0], p["c"][1], p["z0"]), V(0, 0, 1))
    s = cq.Workplane("XY").text(p["s"], 10.0, 1.0, font="DejaVu Sans", halign="center", valign="center").val()
    bb = s.BoundingBox()
    s = s.translate(V(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
    k = p["h"] / max(bb.ylen, 1e-9)
    s = s.scale(k)                                     # depth scales too; set it after
    s = s.transformGeometry(cq.Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, p["depth"] / (k * max(bb.zlen, 1e-9)), 0]]))
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.gp import gp_Trsf
    R, c = _frame(p["face"]), p["c"]
    t = gp_Trsf()                                      # cq.Matrix's GTrsf calls this rotation non-orthogonal
    t.SetValues(*(float(v) for v in R[0]), float(c[0]), *(float(v) for v in R[1]), float(c[1]),
                *(float(v) for v in R[2]), float(c[2]))
    return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape())


def solids(zf, which=("room", "service"), lettering=False):
    """[(name, solid, color, opacity, pid, set)] for the sets in which. The lettering's B-spline glyphs make a STEP
    about 20 MB, so they are left out unless asked for: the meshes and the renders have them."""
    return [(p["name"], _solid(p), p["color"], p["opacity"], p["pid"], p["set"]) for p in items(zf)
            if p["set"] in which and (lettering or p["kind"] != "text")]


def parts(zf, which=("room", "service"), lettering=False):
    """The same as ft_model.Part objects, to draw or export with the machine."""
    import ft_model as M
    return [M.Part(n, s, col, pid, "safety", "", op) for (n, s, col, op, pid, _w) in solids(zf, which, lettering)]


def step(path=None):
    import ft_model as M
    path = path or HERE / "out" / "ft-safety.step"
    M.to_assembly(parts(floor_z(M.P["bench_z"])), "FT_safety").export(str(path))
    print("wrote", path.relative_to(HERE.parent))


# ------------------------------------------------------------------------------------------------ check renders
def render():
    """FT-1 with the room's safety equipment: from outside the doors, inside by the doors, and with the service barrier."""
    import pyvista as pv
    from PIL import Image
    import ft_model as M
    import ft_render as R
    zb = M.P["bench_z"]
    zf = floor_z(zb)
    machine = M.build("FT-1", bed="t3")                       # with the electrical parts (ft_electrical.apply)

    def base(pl, which):
        V, F = _box_mesh(dict(x0=ROOM_X[0], x1=ROOM_X[1], y0=ROOM_Y[0], y1=ROOM_Y[1], z0=zf - 20, z1=zf))
        pl.add_mesh(pv.PolyData(V.astype(float), np.c_[np.full(len(F), 3), F].ravel()), color=R.hex2rgb(C["floor"]))
        for x in (-830, 570):                                     # the bench's legs and shelf (video/scene.py)
            for y in (-330, 400):
                V, F = _box_mesh(dict(x0=x - 25, x1=x + 25, y0=y - 25, y1=y + 25, z0=zf, z1=zb - 40))
                pl.add_mesh(pv.PolyData(V.astype(float), np.c_[np.full(len(F), 3), F].ravel()), color=R.hex2rgb("#6d7378"))
        R.add_parts(pl, machine)
        for name, d in meshes(zf, which).items():
            m = pv.PolyData(d["V"].astype(float), np.c_[np.full(len(d["F"]), 3), d["F"]].ravel())
            pl.add_mesh(m, color=R.hex2rgb(d["color"]), opacity=d["opacity"], **R.MAT)

    shots = (("door", ("room",), "Outside CB 154's strip doors: the lit sign (LASER IN USE - DO NOT ENTER), the posted "
              "procedures, the authorized-user list and the eyewash",
              "Thorlabs LSS10 lightbox with the LSS10D4 Class 4 DANGER sign, lit only while the G9SE's outputs are closed "
              "(K5, control/README.md 2.1); the strip doors stay as they are"),
             ("inside", ("room",), "Inside, by the strip doors: eyewear, Class D extinguisher, first aid, lockout/tagout, "
              "the spill kit and the powder cabinet",
              "drawn in the room model for the video (video/scene.py room()); parts in parts.csv S2-S28, "
              "day0/safety-equipment.md"),
             ("service", ("room", "service"), "Service: a ring of laser barrier panels around the bench, with the "
              "NOTICE sign of the temporary laser controlled area",
              "Laservision USA BFS.M5P06 folding panels, 49.5 x 83 in., ten panels on a 3.8 x 2.5 m ring; set up only "
              "while the beam path is open (day0/safety-equipment.md 2)"))
    for key, which, title, sub in shots:
        pl = R.plotter()
        base(pl, which)
        pos, foc, ang = CAMS[key]
        R.cam(pl, dict(pos=pos, focal=foc, view_angle=ang))
        img = R.caption(R.shot(pl), title, sub)
        Image.fromarray(img).save(R.IMG / f"cad-safety-{key}.png")
        print("wrote", f"img/cad-safety-{key}.png")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    what = sys.argv[1:] or ["step", "render"]
    if "render" in what:
        import ft_render as _R
        _R._warm_up()
    for w_ in what:
        globals()[w_]()
