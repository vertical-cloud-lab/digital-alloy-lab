"""Shared record types and geometry helpers for the lower-bay parts (issue 521).

Every bought part is a `Bought` record. Its `build()` returns `(shape, ports)`:

- `shape`: one `cadquery.Shape` (a Solid or Compound) in the part's own frame, in millimeters;
- `ports`: `{name: Port}`, where a hose, pipe, tube or cable connects, with the direction it leaves the part.

Local frame convention (each part's docstring says where its origin is): Z up as installed, the origin on the
part's mounting datum (for most parts the center of the face it stands or bolts on), +X along its flow or its
length. `layout.py` places parts with `place(shape, ports, xyz, rz_deg, rx_deg)`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import cadquery as cq

IN = 25.4  # mm per inch

# NPT outside diameters (ASME B1.20.1): nominal size -> pipe OD, mm
NPT_OD = {"1/8": 10.29, "1/4": 13.72, "3/8": 17.15, "1/2": 21.34, "3/4": 26.67, "1": 33.40, "1-1/4": 42.16}


@dataclass
class Port:
    """A connection on a part, in the part's local frame (mm), or in machine coordinates once placed."""
    name: str
    pos: tuple                 # (x, y, z) of the connection face's center
    dir: tuple                 # unit vector pointing out of the part, the way the hose, pipe or cable leaves
    kind: str                  # e.g. "3/4 NPT male", "1/2 hose barb", "M20 gland", "DIN terminal"
    size: float = 0.0          # bore or cable OD the port takes, mm
    note: str = ""


@dataclass
class Source:
    url: str
    what: str                  # "maker STEP", "data sheet p. 3 (dimension drawing)", "seller photo, scaled from ..."
    read_utc: str              # date read, "2026-12-17"
    sha256: str = ""           # of the downloaded file (files are never committed)
    size: int = 0              # bytes
    note: str = ""


@dataclass
class Bought:
    key: str                   # short id, e.g. "hx_b3_12a_60"
    name: str                  # display name (becomes the model.Part name; keep it unique and descriptive)
    maker: str
    part_number: str
    grade: str                 # "A", "B", "C" or "D" (or "M" for a made part)
    sources: list = field(default_factory=list)   # [Source]
    dims: dict = field(default_factory=dict)      # the key dimensions read from the source, mm
    notes: str = ""            # what was read, what is estimated ("est.") and why
    build: object = None       # callable: () -> (cq.Shape, {name: Port})
    mass_kg: float | None = None
    mass_src: str = ""
    bom_line: str = ""         # custom-ded/design/bom.csv line, e.g. "W01"
    color: str = "#8a8f96"
    material: str | None = None   # key of model.DENS when the mass comes from the volume

    def src_text(self):
        """One-line source text for model.Part.src and FIDELITY.md."""
        parts = []
        for s in self.sources:
            t = f"{s.what}: {s.url}"
            if s.read_utc:
                t += f" (read {s.read_utc})"
            parts.append(t)
        return "; ".join(parts) if parts else "estimate"


# ------------------------------------------------------------------------------------------------ geometry helpers
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cbox(cx, cy, cz, sx, sy, sz):
    """Box centered at (cx, cy, cz) with sizes sx, sy, sz."""
    return box(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz - sz / 2, cz + sz / 2)


def cyl(p, d, r, h):
    """Cylinder from point p along direction d, radius r, length h."""
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p), cq.Vector(*d))


def cylz(cx, cy, z0, z1, r):
    return cyl((cx, cy, z0), (0, 0, 1), r, z1 - z0)


def cone(p, d, r1, r2, h):
    return cq.Solid.makeCone(r1, r2, h, cq.Vector(*p), cq.Vector(*d))


def tube(p, d, ro, ri, h):
    """Hollow cylinder (pipe stub) from p along d."""
    return cyl(p, d, ro, h).cut(cyl(p, d, ri, h))


def hexagon(p, d, across_flats, h):
    """Hex prism (a nut or a fitting's wrench flats) from p along d, flats across `across_flats`."""
    r = across_flats / 2 / math.cos(math.pi / 6)
    wp = cq.Workplane(cq.Plane(origin=cq.Vector(*p), xDir=_perp(d), normal=cq.Vector(*d)))
    return wp.polygon(6, 2 * r).extrude(h).val()


def rounded_box(x0, x1, y0, y1, z0, z1, r):
    """Box with its vertical edges rounded at radius r."""
    s = box(x0, x1, y0, y1, z0, z1)
    if r <= 0:
        return s
    return cq.Workplane().add(s).edges("|Z").fillet(r).val()


def npt_stub(p, d, size, length, male=True):
    """A threaded pipe end: a plain cylinder at the NPT outside diameter (male) or a boss with a bore (female)."""
    od = NPT_OD[size]
    if male:
        return tube(p, d, od / 2, od / 2 - 2.5, length)
    return tube(p, d, od / 2 + 4.0, od / 2, length)


def fuse(*shapes):
    shapes = [s for s in shapes if s is not None]
    out = shapes[0]
    for s in shapes[1:]:
        out = out.fuse(s)
    return out.clean() if hasattr(out, "clean") else out


def compound(*shapes):
    return cq.Compound.makeCompound([s for s in shapes if s is not None])


def _perp(d):
    d = cq.Vector(*d).normalized()
    a = cq.Vector(1, 0, 0) if abs(d.x) < 0.9 else cq.Vector(0, 1, 0)
    return a.cross(d).normalized()


# ------------------------------------------------------------------------------------------------ placing
def rot_matrix(rz_deg=0.0, rx_deg=0.0, ry_deg=0.0):
    """Rotation applied as X, then Y, then Z (degrees), as `place()` applies it."""
    cx, sx = math.cos(math.radians(rx_deg)), math.sin(math.radians(rx_deg))
    cy, sy = math.cos(math.radians(ry_deg)), math.sin(math.radians(ry_deg))
    cz, sz = math.cos(math.radians(rz_deg)), math.sin(math.radians(rz_deg))
    Rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    Ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    Rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]

    def mm(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mm(Rz, mm(Ry, Rx))


def _apply(R, v):
    return tuple(sum(R[i][k] * v[k] for k in range(3)) for i in range(3))


def place(shape, ports, xyz=(0, 0, 0), rz_deg=0.0, rx_deg=0.0, ry_deg=0.0):
    """Rotate (about X, then Y, then Z, through the local origin) and translate a part and its ports."""
    s = shape
    if rx_deg:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), rx_deg)
    if ry_deg:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), ry_deg)
    if rz_deg:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), rz_deg)
    s = s.translate(cq.Vector(*xyz))
    R = rot_matrix(rz_deg, rx_deg, ry_deg)
    out = {}
    for k, p in (ports or {}).items():
        q = _apply(R, p.pos)
        out[k] = Port(p.name, tuple(q[i] + xyz[i] for i in range(3)), _apply(R, p.dir), p.kind, p.size, p.note)
    return s, out
