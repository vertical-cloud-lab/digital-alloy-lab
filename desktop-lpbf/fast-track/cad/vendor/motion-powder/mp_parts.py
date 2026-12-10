"""Bought parts of the recoater and the bed, from their drawings (grade B) or catalog tables:

  QFF-130DHVZ-12290 vibration motor (LJ Device spec, rev A 2018-07-24, outline QX-CM130380): 130-size can Ø20.4 with
      two flats 15.4 apart, 25.0 long; bearing bosses Ø6.15; shaft Ø2.0; eccentric weight a half disc R9.0 x 7.2; 36.7
      overall to the terminal tabs (4.0 past the can). 12 V, <= 450 mA, 11000 rpm no-load, 29.3 g.
  Cartridge heaters Ø6 x 20, 24 V 50 W (LulzBot KT-CP0013, 215 mm leads): the sheath and the two leads.
  AS568 O-rings (rod seals -112, face seals -030 / -031): torus of the standard's ID and cross-section.
  ISO 7380 button and ISO 4762 socket head screws: head diameter and height from the standards' tables.
"""
from __future__ import annotations

import math

import cadquery as cq

V = cq.Vector

QFF = dict(can_d=20.4, flat=15.4, can_L=25.0, boss_d=6.15, boss_L=1.6, shaft_d=2.0, wt_r=9.0, wt_t=7.2, front=7.7,
           tail=4.0, mass_g=29.3)
AS568 = {"112": (9.25, 2.62), "030": (47.22, 1.78), "031": (50.39, 1.78)}      # ID, cross-section (mm)
BUTTON = {"M2": (3.5, 1.3), "M3": (5.7, 1.65)}                                  # ISO 7380: dk, k
SHCS = {"M3": (5.5, 3.0), "M4": (7.0, 4.0), "M5": (8.5, 5.0)}                   # ISO 4762: dk, k


def _place(s, origin, axis):
    """a part built along +z at the origin -> along `axis` from `origin`"""
    a = V(*axis).normalized()
    z = V(0, 0, 1)
    ang = math.degrees(math.acos(max(-1.0, min(1.0, z.dot(a)))))
    ax = z.cross(a)
    if ax.Length < 1e-9:
        ax = V(1, 0, 0)
    if ang > 1e-6:
        s = s.rotate(V(0, 0, 0), ax, ang)
    return s.translate(V(*origin))


def qff_motor(weight_angle=90.0):
    """The motor along +z: the can from z 0 to 25 (the weight's end at z < 0), its flats at y = +-7.7. Returns
    dict(body = can, bosses, shaft, terminal tabs; weight = the half disc at `weight_angle` (deg about z, 90 = +y);
    swept = the full Ø18 x 7.2 disc the weight sweeps)."""
    q = QFF
    r = q["can_d"] / 2
    can = cq.Solid.makeCylinder(r, q["can_L"], V(0, 0, 0), V(0, 0, 1))
    h = q["flat"] / 2
    can = can.intersect(cq.Solid.makeBox(2 * r + 2, q["flat"], q["can_L"], V(-r - 1, -h, 0)))     # flats at y = +-7.7
    boss_f = cq.Solid.makeCylinder(q["boss_d"] / 2, q["boss_L"], V(0, 0, -q["boss_L"]), V(0, 0, 1))
    boss_r = cq.Solid.makeCylinder(q["boss_d"] / 2, 1.2, V(0, 0, q["can_L"]), V(0, 0, 1))
    z_w0 = -q["front"]                                    # weight's front face
    shaft = cq.Solid.makeCylinder(q["shaft_d"] / 2, q["front"] - q["boss_L"], V(0, 0, z_w0), V(0, 0, 1))
    tabs = [cq.Solid.makeBox(2.0, 0.3, q["tail"], V(sx * 5.0 - 1.0, -0.15, q["can_L"])) for sx in (-1, 1)]
    body = can.fuse(boss_f).fuse(boss_r).fuse(shaft)
    for t_ in tabs:
        body = body.fuse(t_)
    half = cq.Solid.makeCylinder(q["wt_r"], q["wt_t"], V(0, 0, z_w0), V(0, 0, 1), 180.0)
    weight = half.rotate(V(0, 0, 0), V(0, 0, 1), weight_angle - 90.0)
    swept = cq.Solid.makeCylinder(q["wt_r"], q["wt_t"], V(0, 0, z_w0), V(0, 0, 1))
    return dict(body=body.clean(), weight=weight, swept=swept)


def heater(p0, axis, L=20.0, d=6.0, lead=30.0, lead_d=1.3, sleeve=False):
    """A cartridge heater from p0 (its closed end) along `axis`, L long, leads leaving the open end along `axis` for
    `lead` mm (two Ø1.3 PTFE-insulated leads 2.2 apart). Returns (sheath, leads, the leads' end point)."""
    sh = cq.Solid.makeCylinder(d / 2, L, V(0, 0, 0), V(0, 0, 1))
    leads = [cq.Solid.makeCylinder(lead_d / 2, lead, V(sx * 1.1, 0, L), V(0, 0, 1)) for sx in (-1, 1)]
    ld = leads[0].fuse(leads[1])
    a = V(*axis).normalized()
    end = V(*p0) + a * (L + lead)
    return _place(sh, p0, axis), _place(ld, p0, axis), end


def oring(center, axis, ID, cs):
    """an AS568 O-ring: torus of mean radius ID/2 + cs/2 and tube radius cs/2 about `axis` through `center`"""
    tor = cq.Solid.makeTorus(ID / 2 + cs / 2, cs / 2, V(0, 0, 0), V(0, 0, 1))
    return _place(tor, center, axis)


def screw(kind, size, head_at, axis, length):
    """a screw: the head's bearing face at head_at, the shank along `axis` (into the part), the head on the other side"""
    dk, k = (BUTTON if kind == "button" else SHCS)[size]
    d = float(size[1:])
    head = cq.Solid.makeCylinder(dk / 2, k, V(0, 0, -k), V(0, 0, 1))
    shank = cq.Solid.makeCylinder(d / 2 * 0.95, length, V(0, 0, 0), V(0, 0, 1))
    return _place(head.fuse(shank), head_at, axis)
