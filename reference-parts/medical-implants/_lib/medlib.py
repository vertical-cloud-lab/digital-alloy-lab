"""Implant geometry and lattice helpers for the medical-implant reference parts (issue 579).

Used next to `refpart.py` (copied unchanged from vertical-cloud-lab/aerospace-am-reference-parts@561a5fa). Nothing in
refpart is changed; this file adds:

- parametric envelopes for the implant families (acetabular shell, interbody cage, tibial baseplate, cone, SI
  implant, osteotomy wedge, plates), each a plain CadQuery solid that `refpart.finish()` exports, renders and fits;
- `Lattice`: a representative parametric unit cell (cell type, cell size, strut diameter) solved so that its
  computed porosity and mean pore size match the sourced values, with the unit cell as STEP/STL and a full-scale
  lattice coupon (marching cubes on a signed distance field) as an FT-1 print piece;
- `finish_implant()`: `refpart.finish()` plus the lattice, recorded in `part.yaml` and `RECONSTRUCTION.md`.

Pore size here is the mean of the void's local thickness (the sphere-fitting method micro-CT software uses for
trabecular separation, Tb.Sp, in BoneJ and similar tools), computed on a voxelized periodic cell. The largest
sphere that fits in the void and the mean void intercept length (the line-intercept idea of ASTM F1854) are reported
too, because makers report pore size by different methods; each part says which value its source gives.
"""
from __future__ import annotations

import json
import re
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import yaml

import cadquery as cq
import refpart
from refpart import DENSITY

# handbook densities (g/cm3) for the implant alloys, used only for mass estimates
DENSITY.update({
    "Ti-6Al-4V ELI": 4.43, "CP Ti": 4.51, "CP titanium": 4.51, "Ta": 16.6, "tantalum": 16.6, "CoCrMo": 8.29,
    "CoCr (ASTM F75)": 8.29, "NiTi": 6.45, "Ti-24Nb-4Zr-8Sn": 5.0, "Ti-35Nb-7Zr-5Ta": 5.7,
})


# ------------------------------------------------------------------------------------------------------------------
# small CadQuery helpers
# ------------------------------------------------------------------------------------------------------------------
def wp(solid):
    return cq.Workplane("XY").add(solid)


def rounded_rect(w, h, r):
    r = max(0.01, min(r, w / 2 - 1e-3, h / 2 - 1e-3))
    return cq.Workplane("XY").rect(w, h).extrude(1).edges("|Z").fillet(r).faces("<Z").wires().toPending()


def prism_from_points(pts, height, z0=0.0, spline=False):
    """Closed outline in XY (list of (x, y)) extruded from z0 by height."""
    w = cq.Workplane("XY").workplane(offset=z0)
    if spline:
        w = w.spline(list(pts) + [pts[0]], periodic=False).close()
    else:
        w = w.polyline(list(pts)).close()
    return w.extrude(height)


def cyl_between(p0, p1, r):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    v = p1 - p0
    L = float(np.linalg.norm(v))
    return cq.Solid.makeCylinder(r, L, cq.Vector(*p0), cq.Vector(*(v / L)))


# ------------------------------------------------------------------------------------------------------------------
# families
# ------------------------------------------------------------------------------------------------------------------
def acetabular_shell(od, wall, opening_deg=180.0, n_holes=3, hole_d=6.5, hole_polar_deg=35.0, hole_az0_deg=90.0,
                     hole_spread_deg=None, apex_hole_d=6.0, rim_band=4.0, rim_taper_deg=9.0, n_scallops=0,
                     scallop_w=3.0, scallop_d=1.0, flat_rim=0.0):
    """Hemispherical (or less) shell, opening up at z = 0, dome down. Holes are radial cylinders through the wall at
    a polar angle from the pole; the inner rim has a short conical band (the liner's taper seat) and optional
    anti-rotation scallops. `opening_deg` is the shell's included angle (180 = hemisphere)."""
    R, Ri = od / 2.0, od / 2.0 - wall
    outer = cq.Workplane("XY").sphere(R)
    inner = cq.Workplane("XY").sphere(Ri)
    shell = outer.cut(inner)
    # keep the cap below the cut plane; for opening < 180 the cut plane sits below the center
    zc = -R * math.cos(math.radians(opening_deg / 2.0)) if opening_deg < 180 else 0.0
    keep = cq.Workplane("XY").box(4 * R, 4 * R, 2 * R, centered=(True, True, False)).translate((0, 0, -2 * R + zc))
    shell = shell.intersect(keep).translate((0, 0, -zc))
    top = 0.0
    # taper seat: widen the inner rim by a cone over rim_band
    if rim_band > 0 and rim_taper_deg > 0:
        r_top = Ri + rim_band * math.tan(math.radians(rim_taper_deg))
        cone = cq.Solid.makeCone(Ri - 0.4, r_top, rim_band + 0.01, cq.Vector(0, 0, top - rim_band), cq.Vector(0, 0, 1))
        shell = shell.cut(wp(cone))
    if flat_rim > 0:
        shell = shell.cut(cq.Workplane("XY").box(4 * R, 4 * R, flat_rim, centered=(True, True, False))
                          .translate((0, 0, -flat_rim + 1e-3)).cut(cq.Workplane("XY").circle(R - flat_rim).extrude(-flat_rim, both=False).translate((0, 0, 1e-3))))
    if n_scallops:
        for k in range(n_scallops):
            a = 2 * math.pi * k / n_scallops
            c = cq.Workplane("XY").box(scallop_w, scallop_d * 2 + 0.2, rim_band * 0.8, centered=(True, True, False)) \
                .translate((0, Ri + 0.1, -rim_band * 0.8 + 1e-3)).rotate((0, 0, 0), (0, 0, 1), math.degrees(a))
            shell = shell.cut(c)
    if apex_hole_d:
        pole_z = -R - zc
        shell = shell.cut(cq.Workplane("XY").circle(apex_hole_d / 2).extrude(wall + 2).translate((0, 0, pole_z - 1)))
    spread = hole_spread_deg if hole_spread_deg is not None else (360.0 / max(n_holes, 1))
    for k in range(n_holes):
        az = math.radians(hole_az0_deg + (k - (n_holes - 1) / 2) * spread)
        pol = math.radians(hole_polar_deg)
        d = np.array([math.sin(pol) * math.cos(az), math.sin(pol) * math.sin(az), -math.cos(pol)])
        p0 = d * (Ri - 3) + np.array([0, 0, -zc])
        p1 = d * (R + 3) + np.array([0, 0, -zc])
        shell = shell.cut(wp(cyl_between(p0, p1, hole_d / 2)))
    return shell


def wedge_profile_solid(L, W, h0, h1, axis="x"):
    """A slab whose height varies linearly from h0 at -L/2 to h1 at +L/2 along `axis`, centered on z = 0, spanning W
    across. Used to intersect an extruded outline to give lordosis or a wedge angle. The slab runs 1 mm past each
    end, with the same slope, so the heights at +-L/2 are exactly h0 and h1."""
    e = (h1 - h0) / L  # height change per mm of overhang
    ha, hb = h0 - e, h1 + e
    pts = [(-L / 2 - 1, -ha / 2), (L / 2 + 1, -hb / 2), (L / 2 + 1, hb / 2), (-L / 2 - 1, ha / 2)]
    if axis == "x":
        return cq.Workplane("XZ").polyline(pts).close().extrude(W / 2 + 2, both=True)
    return cq.Workplane("YZ").polyline(pts).close().extrude(W / 2 + 2, both=True)


def outline_points(kind, L, W, n=64, **kw):
    """2D outlines (x along L, y along W), centered."""
    if kind == "rounded-rect":
        r = kw.get("r", min(L, W) * 0.2)
        return None, ("rr", L, W, r)
    if kind == "bullet":  # PLIF/TLIF straight cage: rectangle with a tapered nose at +x
        nose = kw.get("nose", W * 0.9)
        tip = kw.get("tip_w", W * 0.35)
        return [(-L / 2, -W / 2), (L / 2 - nose, -W / 2), (L / 2, -tip / 2), (L / 2, tip / 2), (L / 2 - nose, W / 2),
                (-L / 2, W / 2)], None
    if kind == "d-shape":  # ALIF: flat posterior edge at -y, convex anterior arc
        pts = []
        for i in range(n + 1):
            t = math.pi * i / n
            x = -L / 2 * math.cos(t)
            y = -W / 2 + W * (math.sin(t) ** 0.75)
            pts.append((x, y))
        return pts, None
    if kind == "kidney":  # tibial-like / vertebral endplate outline: ellipse with a posterior notch
        notch_w, notch_d = kw.get("notch_w", L * 0.18), kw.get("notch_d", W * 0.12)
        pts = []
        for i in range(n):
            t = 2 * math.pi * i / n
            x, y = L / 2 * math.cos(t), W / 2 * math.sin(t)
            if y < 0 and abs(x) < notch_w / 2:
                y = y + notch_d * (1 - (2 * x / notch_w) ** 2)
            pts.append((x, y))
        return pts, None
    if kind == "ellipse":
        return [(L / 2 * math.cos(2 * math.pi * i / n), W / 2 * math.sin(2 * math.pi * i / n)) for i in range(n)], None
    raise ValueError(kind)


def outline_solid(kind, L, W, H, **kw):
    pts, rr = outline_points(kind, L, W, **kw)
    if rr:
        _, L_, W_, r = rr
        return cq.Workplane("XY").box(L_, W_, H).edges("|Z").fillet(min(r, min(L_, W_) / 2 - 0.01))
    return cq.Workplane("XY").polyline(pts).close().extrude(H / 2, both=True)


def banana_solid(chord, W, H, sweep_deg=None, radius=None):
    """TLIF 'banana': an arc band of width W with round ends, extruded H; its overall length (end cap to end cap,
    along x) is `chord`, which is how makers state a curved cage's length."""
    if radius is None:
        radius = chord * 0.75
    half = math.asin(max(0.05, min(0.999, (chord / 2 - W / 2) / radius)))
    sweep = math.degrees(2 * half) if sweep_deg is None else sweep_deg
    ro, ri = radius + W / 2, radius - W / 2
    a0, a1 = math.radians(90 - sweep / 2), math.radians(90 + sweep / 2)
    n = 40
    pts = [(ro * math.cos(a0 + (a1 - a0) * i / n), ro * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    # round end at a1
    c1 = (radius * math.cos(a1), radius * math.sin(a1))
    for i in range(1, 12):
        t = a1 + math.pi * i / 12
        pts.append((c1[0] + W / 2 * math.cos(t), c1[1] + W / 2 * math.sin(t)))
    pts += [(ri * math.cos(a1 - (a1 - a0) * i / n), ri * math.sin(a1 - (a1 - a0) * i / n)) for i in range(n + 1)]
    c0 = (radius * math.cos(a0), radius * math.sin(a0))
    for i in range(1, 12):
        t = a0 + math.pi + math.pi * i / 12
        pts.append((c0[0] + W / 2 * math.cos(t), c0[1] + W / 2 * math.sin(t)))
    s = cq.Workplane("XY").polyline(pts).close().extrude(H / 2, both=True)
    return s.translate((0, -radius, 0))


def add_teeth(body, L, W, h_top0, h_top1, pitch, depth, axis="x", faces=("top", "bottom"), x_range=None,
              teeth_axis=None, clearance=0.3):
    """Cut V grooves (`depth` deep at `pitch`) across the top and bottom faces of a cage whose height runs linearly
    from h_top0 at -L/2 to h_top1 at +L/2 along `axis` (W is the extent across). The grooves sit at steps along
    `teeth_axis` (default: `axis`) and run across the other direction. Each groove tool is a ruled prism whose end
    triangles follow the sloped face, with its top `clearance` mm clear of the face and widened so the groove is
    `pitch` wide where it meets the face, so the teeth are sharp and every groove is open."""
    if pitch <= 0 or depth <= 0:
        return body
    teeth_axis = teeth_axis or axis
    ext_t = L if teeth_axis == axis else W        # extent along the teeth axis
    ext_g = W if teeth_axis == axis else L        # extent along each groove
    x0, x1 = x_range or (-ext_t / 2, ext_t / 2)
    n = int((x1 - x0) / pitch)
    hw = pitch / 2 * (depth + clearance) / depth

    def h_at(px, py):
        u = px if axis == "x" else py
        return h_top0 + (h_top1 - h_top0) * (u + L / 2) / L

    def xy(t, g):  # (along teeth axis, along groove) -> (x, y)
        return (t, g) if teeth_axis == "x" else (g, t)

    for i in range(1, n + 1):
        t = x0 + i * pitch - pitch / 2
        if not (x0 + 0.5 < t < x1 - 0.5):
            continue
        for f in faces:
            sgn = 1 if f == "top" else -1
            wires = []
            for g in (-ext_g / 2 - 2, ext_g / 2 + 2):
                pts = []
                for dt, off in ((-hw, clearance), (hw, clearance), (0.0, -depth)):
                    px, py = xy(t + dt, g)
                    pts.append(cq.Vector(px, py, sgn * (h_at(px, py) / 2 + off)))
                wires.append(cq.Wire.makePolygon(pts, close=True))
            body = body.cut(wp(cq.Solid.makeLoft(wires, True)))
    return body


def interbody_cage(kind, L, W, h_front, h_back, lord_axis="x", windows=(), side_windows=(), tooth_pitch=1.5,
                   tooth_depth=0.6, inserter_d=0.0, inserter_side="-x", chamfer=0.5, teeth_axis=None, **kw):
    """Interbody cage envelope. kind: rounded-rect | bullet | d-shape | kidney | banana. Heights h_front/h_back are at
    -L/2 and +L/2 along lord_axis. windows: list of (cx, cy, lx, ly, r) vertical through-openings; side_windows:
    list of (axis 'x'|'y', c_along, lz, l_along, r) horizontal openings through the side walls. The lordosis span
    is the body's own extent along lord_axis (for a banana that is its full curved depth, not the band width), and
    the teeth step along teeth_axis (default lord_axis)."""
    H = max(h_front, h_back) + 2
    if kind == "banana":
        body = banana_solid(L, W, H, radius=kw.get("radius"))
        bb = body.val().BoundingBox()
        body = body.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, 0))
    else:
        body = outline_solid(kind, L, W, H, **kw)
    bb = body.val().BoundingBox()
    span = bb.xlen if lord_axis == "x" else bb.ylen
    other = bb.ylen if lord_axis == "x" else bb.xlen
    body = body.intersect(wedge_profile_solid(span, other, h_front, h_back, axis=lord_axis))
    for (cx, cy, lx, ly, r) in windows:
        cut = cq.Workplane("XY").box(lx, ly, H + 4).edges("|Z").fillet(min(r, min(lx, ly) / 2 - 0.01)).translate((cx, cy, 0))
        body = body.cut(cut)
    for (ax, c, lz, la, r) in side_windows:
        if ax == "y":  # opening through the walls normal to y (long side walls of an x-long cage)
            cut = cq.Workplane("XZ").rect(la, lz).extrude(other + 10, both=True).edges("|Y").fillet(min(r, min(la, lz) / 2 - 0.01)).translate((c, 0, 0))
        else:
            cut = cq.Workplane("YZ").rect(la, lz).extrude(span + 10, both=True).edges("|X").fillet(min(r, min(la, lz) / 2 - 0.01)).translate((0, c, 0))
        body = body.cut(cut)
    body = add_teeth(body, span, other, h_front, h_back, tooth_pitch, tooth_depth, axis=lord_axis,
                     teeth_axis=teeth_axis)
    if inserter_d:
        if inserter_side in ("-x", "+x"):
            sgn = -1 if inserter_side == "-x" else 1
            body = body.cut(cq.Workplane("YZ").circle(inserter_d / 2).extrude(L * 0.25).translate((sgn * L / 2 - (L * 0.25 if sgn > 0 else 0) + (0.0), 0, 0)))
        else:
            sgn = -1 if inserter_side == "-y" else 1
            # the XZ workplane's normal is -y, so a positive extrude runs toward -y: the hole starts at the face
            # (y = sgn * W / 2) and runs 30 % of the depth inward
            body = body.cut(cq.Workplane("XZ").circle(inserter_d / 2).extrude(W * 0.3 * sgn)
                            .translate((0, sgn * (W / 2 + 0.01), 0)))
    return body


CAGE_KINDS = {
    # kind: (outline, lordosis axis, teeth axis, inserter side)
    "alif": ("d-shape", "y", "y", "+y"),
    "cervical": ("rounded-rect", "y", "y", "+y"),
    "lateral": ("rounded-rect", "y", "x", "-x"),
    "bullet": ("bullet", "x", "x", "-x"),
    "banana": ("banana", "y", "x", "-x"),
    "expandable": ("rounded-rect", "y", "x", "-x"),
    "column": ("rounded-rect", "y", "y", None),
    "flat": ("rounded-rect", "y", "x", "-x"),
}


def banana_sagitta(chord, W, radius=None):
    """How far the middle of a banana_solid band sits above its end caps (mm), for centering a window on the band."""
    radius = radius or chord * 0.75
    half = math.asin(max(0.05, min(0.999, (chord / 2 - W / 2) / radius)))
    return radius * (1 - math.cos(half))


def cage_from_dims(kind, L, W, H, lordosis=0.0, tooth_pitch=1.5, tooth_depth=0.5, screws=0, screw_d=5.0,
                   screw_angle=40.0, inserter_d=None):
    """A generic interbody cage of a given kind (see CAGE_KINDS) from its envelope: footprint L (x) by W (y), tallest
    height H, lordosis in degrees across the lordosis axis (the +y side, or the +x nose of a bullet, is the taller,
    anterior side). Adds a graft window (two on a lateral cage), side windows on lateral cages and corpectomy columns,
    endplate teeth, an inserter hole, and `screws` integrated-fixation holes through the anterior (+y) face that
    alternate down and up at `screw_angle` from horizontal and exit through the endplates. Returns (shape, h_low)."""
    outline, lax, tax, ins = CAGE_KINDS[kind]
    kw = {}
    if outline == "rounded-rect":
        kw["r"] = {"cervical": min(L, W) * 0.2, "lateral": 3.0, "column": min(L, W) * 0.3}.get(kind, 2.0)
    span = W if lax == "y" else L
    if kind == "banana":
        sag = banana_sagitta(L, W)
        span = W + sag
    h_low = H - span * math.tan(math.radians(lordosis))
    h_low = max(h_low, H * 0.35)
    win = {
        "alif": [(0.0, -W * 0.05, L * 0.42, W * 0.40, 2.0)],
        "cervical": [(0.0, 0.0, L * 0.45, W * 0.45, 1.5)],
        "lateral": [(-L * 0.2, 0.0, L * 0.28, W * 0.5, 2.0), (L * 0.2, 0.0, L * 0.28, W * 0.5, 2.0)],
        "bullet": [(-L * 0.08, 0.0, L * 0.40, W * 0.42, 1.5)],
        "banana": [(0.0, banana_sagitta(L, W) / 2 if kind == "banana" else 0.0, L * 0.30, W * 0.40, 1.5)],
        "expandable": [(0.0, 0.0, L * 0.45, W * 0.42, 1.5)],
        "column": [(0.0, 0.0, L * 0.55, W * 0.50, 1.5)],
        "flat": [(0.0, 0.0, L * 0.40, W * 0.40, 1.5)],
    }[kind]
    lz = max(1.0, min(H * 0.35, h_low * 0.45))
    side = []
    if kind == "lateral":
        side = [("y", -L * 0.2, lz, L * 0.18, 1.0), ("y", L * 0.2, lz, L * 0.18, 1.0)]
    elif kind == "column":
        side = [("y", 0.0, min(H * 0.45, h_low * 0.6), L * 0.4, 2.0), ("x", 0.0, min(H * 0.45, h_low * 0.6), W * 0.35, 2.0)]
    if inserter_d is None:
        inserter_d = 3.0 if kind in ("cervical", "flat") else 4.0
    use_ins = ins is not None and inserter_d > 0 and inserter_d < h_low - 2 * tooth_depth - 1.0
    body = interbody_cage(outline, L, W, h_low, H, lord_axis=lax, windows=win, side_windows=side,
                          tooth_pitch=tooth_pitch, tooth_depth=tooth_depth, teeth_axis=tax,
                          inserter_d=inserter_d if use_ins else 0.0, inserter_side=ins or "-x", **kw)
    if screws:
        a = math.radians(screw_angle)
        xs = {1: [0.0], 2: [-L * 0.18, L * 0.18], 3: [-L * 0.24, 0.0, L * 0.24], 4: [-L * 0.3, -L * 0.1, L * 0.1, L * 0.3]}[min(screws, 4)]
        for i, x in enumerate(xs):
            up = (i % 2 == 1) if len(xs) != 1 else True
            sgn = 1 if up else -1
            z0 = -sgn * H * 0.12
            p0 = (x, W / 2 + 6 * math.cos(a), z0 - sgn * 6 * math.sin(a))
            p1 = (x, W / 2 - (W + 12) * math.cos(a), z0 + sgn * (W + 12) * math.sin(a))
            body = body.cut(wp(cyl_between(p0, p1, screw_d / 2)))
    return body, h_low


def threaded_si_screw(major_d, length, thread_depth=None, pitch=3.0, tip_len=6.0, cannula_d=3.4, drive_af=6.0,
                      drive_depth=8.0, fen_d=3.0, fen_count=4):
    """Cannulated, fenestrated SI-joint screw along z: a sawtooth profile revolved about the axis gives ring teeth (a
    stand-in for the helical thread), a tapered tip at z = 0 and a rounded trailing end; a cannula, a hex drive recess
    and alternating cross fenestrations are cut (the iFuse TORQ build's method)."""
    R = major_d / 2
    thread_depth = thread_depth if thread_depth is not None else max(0.8, 0.11 * major_d)
    r = R - thread_depth
    L, tip, p = length, tip_len, pitch
    pts = [(0, 0), (r * 0.55, 0), (r, tip)]
    z = tip
    while z + p < L - 1.0:
        pts += [(r, z + 0.2 * p), (R, z + 0.35 * p), (R, z + 0.65 * p), (r, z + 0.8 * p)]
        z += p
    pts += [(r, z + 0.2 * p), (R, z + 0.35 * p), (R, L - 0.5), (R - 0.5, L), (0, L)]
    body = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    if cannula_d:
        body = body.cut(cq.Workplane("XY").circle(cannula_d / 2).extrude(L + 2).translate((0, 0, -1)))
    if drive_af:
        body = body.cut(cq.Workplane("XY").polygon(6, drive_af / math.cos(math.pi / 6)).extrude(drive_depth + 1)
                        .translate((0, 0, L - drive_depth)))
    zs0, zs1 = tip + 4, L - drive_depth - 3
    for i in range(int(fen_count)):
        zc = zs0 + (zs1 - zs0) * (i + 0.5) / fen_count
        cyl = cq.Workplane("YZ").circle(fen_d / 2).extrude(R * 3, both=True).translate((0, 0, zc))
        body = body.cut(cyl.rotate((0, 0, 0), (0, 0, 1), 90.0 * (i % 2)))
    return body


def frustum_shell(a_top, b_top, a_bot, b_bot, height, wall, steps=0):
    """Elliptical cone augment (tibial or femoral cone): outer frustum from ellipse (a_bot, b_bot) at z = 0 to
    (a_top, b_top) at z = height (semi-axes), minus the inner frustum offset by `wall`. Open both ends."""
    outer = (cq.Workplane("XY").ellipse(a_bot, b_bot).workplane(offset=height).ellipse(a_top, b_top).loft(combine=True))
    inner = (cq.Workplane("XY").workplane(offset=-1).ellipse(a_bot - wall, b_bot - wall)
             .workplane(offset=height + 2).ellipse(a_top - wall, b_top - wall).loft(combine=True))
    return outer.cut(inner)


def tibial_baseplate(ML, AP, t_plate, keel_d=0.0, keel_len=0.0, wing_span=0.0, wing_t=2.0, peg_d=0.0, peg_len=0.0,
                     peg_xy=(), rim_h=0.0, rim_w=1.5, notch_w=None, notch_d=None):
    """Asymmetric tibial tray envelope: kidney outline ML x AP (x medial-lateral, y anterior-posterior with the PCL
    notch at -y), plate t_plate thick from z = 0 down; optional peripheral rim up (the insert's locking wall), a
    central tapered keel with two wings, and pegs at peg_xy."""
    pts, _ = outline_points("kidney", ML, AP, notch_w=notch_w or ML * 0.16, notch_d=notch_d or AP * 0.16)
    plate = cq.Workplane("XY").polyline(pts).close().extrude(-t_plate)
    if rim_h > 0:
        rim = cq.Workplane("XY").polyline(pts).close().extrude(rim_h)
        # the rim's inner edge is the outline offset inward by rim_w, so the wall is rim_w thick all round
        # (including along the PCL notch, where scaling toward the center would leave a sliver)
        rim = rim.cut(cq.Workplane("XY").polyline(pts).close().offset2D(-rim_w, kind="intersection")
                      .extrude(rim_h + 1).translate((0, 0, -0.5)))
        plate = plate.union(rim)
    if keel_d and keel_len:
        keel = cq.Solid.makeCone(keel_d / 2, keel_d * 0.32, keel_len, cq.Vector(0, AP * 0.05, -t_plate), cq.Vector(0, 0, -1))
        plate = plate.union(wp(keel))
        if wing_span:
            wing = (cq.Workplane("XZ").polyline([(-wing_span / 2, 0), (wing_span / 2, 0), (keel_d * 0.6, -keel_len * 0.55),
                                                (-keel_d * 0.6, -keel_len * 0.55)]).close().extrude(wing_t / 2, both=True)
                    .translate((0, AP * 0.05, -t_plate + 0.01)))
            plate = plate.union(wing)
    for (x, y) in peg_xy:
        peg = cq.Solid.makeCone(peg_d / 2, peg_d * 0.35, peg_len, cq.Vector(x, y, -t_plate + 0.01), cq.Vector(0, 0, -1))
        plate = plate.union(wp(peg))
    return plate


def triangle_rod(side, length, cannula_d=0.0, tip_len=None, windows=0, window_len=6.0, window_w=None):
    """SI-joint implant: equilateral-triangle rod along z (rounded corners), tapered tip, central cannula, and
    fenestrations through each flat face."""
    h = side * math.sqrt(3) / 2
    pts = [(-side / 2, -h / 3), (side / 2, -h / 3), (0, 2 * h / 3)]
    rod = cq.Workplane("XY").polyline(pts).close().extrude(length).edges("|Z").fillet(side * 0.08)
    tip_len = tip_len if tip_len is not None else side * 0.9
    # taper the tip: keep only what lies inside a loft from the triangle scaled to 30 % at z = 0 (centroid on the
    # axis) to the full triangle at z = tip_len, so each flat face slopes in over tip_len
    k = 0.30
    small = cq.Wire.makePolygon([cq.Vector(x * k, y * k, 0) for x, y in pts], close=True)
    full = cq.Wire.makePolygon([cq.Vector(x * 1.02, y * 1.02, tip_len) for x, y in pts], close=True)
    keep = wp(cq.Solid.makeLoft([small, full], True)).union(
        cq.Workplane("XY").box(side * 3, side * 3, length, centered=(True, True, False)).translate((0, 0, tip_len - 1e-3)))
    rod = rod.intersect(keep)
    if cannula_d:
        rod = rod.cut(cq.Workplane("XY").circle(cannula_d / 2).extrude(length + 2).translate((0, 0, -1)))
    if windows:
        ww = window_w or side * 0.35
        usable = length - tip_len - 4
        for i in range(windows):
            zc = tip_len + 2 + usable * (i + 0.5) / windows
            for k in range(3):
                ang = -90 + 120 * k
                n = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
                cut = (cq.Workplane("XY").box(ww, h, window_len).edges("|Y").fillet(min(ww, window_len) / 2 - 0.01)
                       .rotate((0, 0, 0), (0, 0, 1), ang + 90).translate((n[0] * h / 3 * 0.5, n[1] * h / 3 * 0.5, zc)))
                rod = rod.cut(cut)
    return rod


def wedge(length, width, t_big, t_small, corner_r=1.0, windows=(), teeth_pitch=0.0, teeth_depth=0.0):
    """Opening-wedge osteotomy implant: trapezoid in x-z (thickness t_small at -x to t_big at +x... measured along
    `length`), `width` across y, with rounded vertical corners and optional through windows."""
    body = cq.Workplane("XY").box(length, width, t_big + 2).edges("|Z").fillet(corner_r)
    body = body.intersect(wedge_profile_solid(length, width, t_small, t_big, axis="x"))
    for (cx, cy, lx, ly, r) in windows:
        body = body.cut(cq.Workplane("XY").box(lx, ly, t_big + 4).edges("|Z").fillet(min(r, min(lx, ly) / 2 - 0.01)).translate((cx, cy, 0)))
    if teeth_pitch:
        body = add_teeth(body, length, width, t_small, t_big, teeth_pitch, teeth_depth, axis="x")
    return body


def curved_plate(outline_pts, thickness, R=None, holes=(), hole_d=1.6, csk_d=0.0):
    """Plate from a 2D outline (mm), optionally wrapped on a sphere of radius R (cranial and orbital plates): the
    outline is extruded through a spherical shell of thickness `thickness`, so its projection matches the outline."""
    if R:
        shell = cq.Workplane("XY").sphere(R).cut(cq.Workplane("XY").sphere(R - thickness)).translate((0, 0, -R))
        prism = cq.Workplane("XY").polyline(outline_pts).close().extrude(R, both=True)
        plate = shell.intersect(prism).intersect(cq.Workplane("XY").box(4 * R, 4 * R, 2 * R, centered=(True, True, False)).translate((0, 0, -2 * R + 0.01)))
    else:
        plate = cq.Workplane("XY").polyline(outline_pts).close().extrude(thickness)
    for (x, y) in holes:
        h = cq.Workplane("XY").circle(hole_d / 2).extrude((R or thickness) * 2 + 10, both=True).translate((x, y, 0))
        plate = plate.cut(h)
    return plate


# ------------------------------------------------------------------------------------------------------------------
# lattices: a representative periodic unit cell, solved to the sourced porosity and pore size
# ------------------------------------------------------------------------------------------------------------------
def _cell_segments(kind, cell=(1.0, 1.0, 1.0), seed=1, n_seeds=8):
    """Strut segments of one periodic cell (box [0,ax]x[0,ay]x[0,az]); unit-free."""
    ax, ay, az = cell
    S = []
    if kind == "cubic":
        for y in (0, ay):
            for z in (0, az):
                S.append(((0, y, z), (ax, y, z)))
        for x in (0, ax):
            for z in (0, az):
                S.append(((x, 0, z), (x, ay, z)))
        for x in (0, ax):
            for y in (0, ay):
                S.append(((x, y, 0), (x, y, az)))
    elif kind == "bcc":
        c = (ax / 2, ay / 2, az / 2)
        for x in (0, ax):
            for y in (0, ay):
                for z in (0, az):
                    S.append((c, (x, y, z)))
    elif kind in ("octet", "diamond", "dodecahedron"):
        a = ax
        corners = [np.array(p) * a for p in np.ndindex(2, 2, 2)]
        faces = [np.array(p) * a for p in ((.5, .5, 0), (.5, .5, 1), (.5, 0, .5), (.5, 1, .5), (0, .5, .5), (1, .5, .5))]
        fcc = corners + faces
        if kind == "octet":
            for i in range(len(fcc)):
                for j in range(i + 1, len(fcc)):
                    if abs(np.linalg.norm(fcc[i] - fcc[j]) - a / math.sqrt(2)) < 1e-6 * a:
                        S.append((tuple(fcc[i]), tuple(fcc[j])))
        elif kind == "diamond":
            q = a / 4
            for t in ((1, 1, 1), (1, 3, 3), (3, 1, 3), (3, 3, 1)):
                tp = np.array(t) * q
                for f in fcc:
                    if abs(np.linalg.norm(tp - f) - a * math.sqrt(3) / 4) < 1e-6 * a:
                        S.append((tuple(tp), tuple(f)))
        else:  # rhombic dodecahedron (fluorite net): every tetrahedral site to its 4 nearest fcc sites
            q = a / 4
            for t in np.ndindex(2, 2, 2):
                tp = (np.array(t) * 2 + 1) * q
                for f in fcc:
                    if abs(np.linalg.norm(tp - f) - a * math.sqrt(3) / 4) < 1e-6 * a:
                        S.append((tuple(tp), tuple(f)))
    elif kind == "hexagonal":  # honeycomb layers with vertical struts (orthorhombic cell sqrt(3)s x 3s x az)
        s = ax / math.sqrt(3)
        n = [(math.sqrt(3) / 2 * s, 0), (0, s / 2), (0, 3 * s / 2), (math.sqrt(3) / 2 * s, 2 * s),
             (math.sqrt(3) * s, s / 2), (math.sqrt(3) * s, 3 * s / 2), (math.sqrt(3) / 2 * s, 3 * s)]
        edges = [(0, 1), (0, 4), (1, 2), (4, 5), (2, 3), (5, 3), (3, 6)]
        for z in (0, az):
            for i, j in edges:
                S.append(((n[i][0], n[i][1], z), (n[j][0], n[j][1], z)))
        for (x, y) in n:
            S.append(((x, y, 0), (x, y, az)))
    elif kind == "voronoi":  # stochastic foam: periodic Voronoi edges of n_seeds well-spaced random seeds
        from scipy.spatial import Voronoi
        rng = np.random.default_rng(seed)
        box = np.array([ax, ay, az])
        dmin = 0.62 * (np.prod(box) / n_seeds) ** (1 / 3)
        pts = []
        tries = 0
        while len(pts) < n_seeds and tries < 20000:
            p = rng.random(3) * box
            ok = True
            for q in pts:
                d = np.abs(p - q)
                d = np.minimum(d, box - d)
                if np.linalg.norm(d) < dmin:
                    ok = False
                    break
            if ok:
                pts.append(p)
            tries += 1
        pts = np.array(pts)
        imgs = np.array([pts + box * np.array(o) for o in np.ndindex(3, 3, 3)]).reshape(-1, 3) - box
        vor = Voronoi(imgs)
        seen = set()
        for ridge in vor.ridge_vertices:
            if -1 in ridge:
                continue
            for k in range(len(ridge)):
                i, j = ridge[k], ridge[(k + 1) % len(ridge)]
                key = (min(i, j), max(i, j))
                if key in seen:
                    continue
                seen.add(key)
                p, q = vor.vertices[i], vor.vertices[j]
                m = (p + q) / 2
                if np.all(m >= 0) and np.all(m < box):
                    S.append((tuple(p), tuple(q)))
    else:
        raise ValueError(kind)
    return np.array(S, dtype=float)


def _images_near_box(segs, cell, reach):
    """All periodic images of the segments that come within `reach` of the cell box."""
    box = np.array(cell)
    out = []
    for o in np.ndindex(3, 3, 3):
        sh = (np.array(o) - 1) * box
        s = segs + sh
        lo = np.minimum(s[:, 0], s[:, 1])
        hi = np.maximum(s[:, 0], s[:, 1])
        keep = np.all(hi >= -reach, axis=1) & np.all(lo <= box + reach, axis=1)
        out.append(s[keep])
    return np.concatenate(out)


def _seg_dist(P, segs):
    """Min distance from points P (N,3) to segments (M,2,3), chunked."""
    a = segs[:, 0][None]
    ab = (segs[:, 1] - segs[:, 0])[None]
    L2 = np.maximum((ab ** 2).sum(-1), 1e-12)
    out = np.full(len(P), np.inf)
    for i in range(0, len(P), 20000):
        p = P[i:i + 20000][:, None]
        t = np.clip(((p - a) * ab).sum(-1) / L2, 0, 1)
        d = np.linalg.norm(p - (a + t[..., None] * ab), axis=-1)
        out[i:i + 20000] = d.min(1)
    return out


def _cell_voxels(segs, cell, r, n=40):
    """Solid mask of one periodic cell (n voxels along the longest side)."""
    box = np.array(cell)
    h = box.max() / n
    dims = np.maximum(4, np.round(box / h).astype(int))
    axes = [(np.arange(d) + 0.5) * (b / d) for d, b in zip(dims, box)]
    P = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
    imgs = _images_near_box(segs, cell, r)
    solid = _seg_dist(P, imgs) <= r
    return solid.reshape(dims), box / dims


def _local_thickness_mean(void, vox):
    """Mean local thickness (Hildebrand-Rüegsegger sphere fitting) of the void in a periodic cell, in the units of
    vox. Uses a 3x3x3 tiling for periodicity."""
    from scipy import ndimage
    T = np.tile(void, (3, 3, 3))
    edt = ndimage.distance_transform_edt(T, sampling=vox)
    nx, ny, nz = void.shape
    lt = np.zeros_like(edt)
    # ridge points: local maxima of the EDT
    mx = ndimage.maximum_filter(edt, size=3)
    ridge = np.argwhere((edt > 0) & (edt >= mx - 1e-9))
    order = np.argsort(edt[tuple(ridge.T)])
    v = np.array(vox)
    for idx in ridge[order]:
        rr = edt[tuple(idx)]
        k = np.ceil(rr / v).astype(int)
        sl = tuple(slice(max(0, idx[i] - k[i]), min(T.shape[i], idx[i] + k[i] + 1)) for i in range(3))
        g = np.ogrid[sl]
        d2 = sum(((g[i] - idx[i]) * v[i]) ** 2 for i in range(3))
        ball = d2 <= rr * rr
        sub = lt[sl]
        np.maximum(sub, np.where(ball, 2 * rr, 0), out=sub)
    core = lt[nx:2 * nx, ny:2 * ny, nz:2 * nz][void]
    max_sphere = 2 * float(edt[nx:2 * nx, ny:2 * ny, nz:2 * nz].max())
    return float(core.mean()) if core.size else 0.0, max_sphere


def _mean_intercept(void, vox):
    """Mean void intercept length along x, y and z (ASTM F1854's line-intercept idea), periodic."""
    out = []
    for ax in range(3):
        T = np.concatenate([void, void, void], axis=ax)
        T = np.moveaxis(T, ax, -1).reshape(-1, T.shape[ax])
        n = void.shape[ax]
        runs = []
        for line in T:
            d = np.diff(np.concatenate([[0], line.astype(int), [0]]))
            st, en = np.where(d == 1)[0], np.where(d == -1)[0]
            m = (st >= n) & (st < 2 * n) & (st > 0) & (en < 3 * n)
            runs.extend((en[m] - st[m]).tolist())
        if runs:
            out.append(np.mean(runs) * vox[ax])
    return float(np.mean(out)) if out else 0.0


def cell_metrics(kind, cell, r, seed=1, n_seeds=8, n=40, thickness=True):
    segs = _cell_segments(kind, cell, seed=seed, n_seeds=n_seeds)
    solid, vox = _cell_voxels(segs, cell, r, n=n)
    void = ~solid
    m = {"porosity_pct": 100.0 * float(void.mean())}
    if thickness:
        lt, ms = _local_thickness_mean(void, vox)
        m.update({"pore_mean_local_thickness": lt, "pore_max_sphere": ms, "pore_mean_intercept": _mean_intercept(void, vox)})
    return m


@dataclass
class Lattice:
    """A representative lattice. Give the sourced values you have (pore_um, strut_um, porosity_pct) with sources;
    `solve()` picks the cell size and strut diameter that reproduce them for the chosen cell type."""
    kind: str  # cubic | bcc | octet | diamond | dodecahedron | hexagonal | voronoi
    sourced: dict  # {"pore_um": (value, "S2 ..."), "strut_um": (...), "porosity_pct": (...), "porous_layer_mm": (...)}
    cell_note: str  # why this cell type (source or est.)
    pore_metric: str = "pore_mean_local_thickness"  # which computed metric the sourced pore size is matched to
    aspect: tuple = (1.0, 1.0, 1.0)  # cell proportions (hexagonal uses its own)
    seed: int = 3
    n_seeds: int = 8
    coupon: dict = field(default_factory=lambda: {"shape": "cylinder", "dia": 8.0, "height": 4.0, "base": 0.8})
    solved: dict = field(default_factory=dict)

    def _cell(self, a):
        if self.kind == "hexagonal":
            return (a, a * math.sqrt(3), a * self.aspect[2])
        return tuple(a * x for x in self.aspect)

    def solve(self):
        src = {k: v[0] for k, v in self.sourced.items() if v and v[0] is not None}
        pore, strut, por = src.get("pore_um"), src.get("strut_um"), src.get("porosity_pct")
        # dimensionless: for a = 1, porosity(r) and pore(r)
        def por_at(r):
            return cell_metrics(self.kind, self._cell(1.0), r, self.seed, self.n_seeds, n=36, thickness=False)["porosity_pct"]
        how = ""
        if por is not None:
            lo, hi = 0.005, 0.35
            for _ in range(22):
                mid = (lo + hi) / 2
                if por_at(mid) > por:
                    lo = mid
                else:
                    hi = mid
            r1 = (lo + hi) / 2
            m1 = cell_metrics(self.kind, self._cell(1.0), r1, self.seed, self.n_seeds, n=44)
            if pore is not None:
                a = pore / 1000.0 / m1[self.pore_metric]
                how = "cell size from the sourced pore size, strut diameter from the sourced porosity"
            elif strut is not None:
                a = strut / 1000.0 / (2 * r1)
                how = "cell size from the sourced strut size, strut diameter ratio from the sourced porosity"
            else:
                a = 1.0
                how = "only porosity sourced: 1 mm cell (est.)"
            r = r1 * a
        elif pore is not None and strut is not None:
            # find a with r = strut/2 such that pore metric matches
            r_abs = strut / 2000.0
            lo, hi = r_abs * 2.2, r_abs * 60
            for _ in range(18):
                a = (lo + hi) / 2
                m = cell_metrics(self.kind, self._cell(a), r_abs, self.seed, self.n_seeds, n=36)
                if m[self.pore_metric] < pore / 1000.0:
                    lo = a
                else:
                    hi = a
            a = (lo + hi) / 2
            r = r_abs
            how = "cell size solved so the computed pore size matches the sourced one at the sourced strut size"
        else:
            raise ValueError("need porosity, or pore and strut sizes")
        m = cell_metrics(self.kind, self._cell(a), r, self.seed, self.n_seeds, n=44)
        self.solved = {"cell_type": self.kind, "cell_mm": [round(x, 4) for x in self._cell(a)],
                       "strut_dia_mm": round(2 * r, 4), "how": how,
                       "computed": {"porosity_pct": round(m["porosity_pct"], 1),
                                    "pore_mean_local_thickness_um": round(1000 * m["pore_mean_local_thickness"], 0),
                                    "pore_max_sphere_um": round(1000 * m["pore_max_sphere"], 0),
                                    "pore_mean_intercept_um": round(1000 * m["pore_mean_intercept"], 0)},
                       "matched_pore_metric": self.pore_metric}
        return self.solved

    # ---------------- geometry outputs
    def segments(self):
        a = self.solved["cell_mm"]
        return _cell_segments(self.kind, tuple(a), seed=self.seed, n_seeds=self.n_seeds)

    def cell_solid(self):
        cell = tuple(self.solved["cell_mm"])
        r = self.solved["strut_dia_mm"] / 2
        segs = _images_near_box(self.segments(), cell, r * 1.01)
        solids = [cyl_between(s[0], s[1], r) for s in segs if np.linalg.norm(s[1] - s[0]) > 1e-6]
        nodes = np.unique(np.round(segs.reshape(-1, 3), 6), axis=0)
        solids += [cq.Solid.makeSphere(r, cq.Vector(*p), angleDegrees1=-90, angleDegrees2=90) for p in nodes]
        u = solids[0].fuse(*solids[1:]).clean() if len(solids) > 1 else solids[0]
        box = cq.Solid.makeBox(*cell)
        return cq.Workplane("XY").add(u.intersect(box))

    def cell_mesh(self):
        """The unit cell (struts clipped to the cell box) as a mesh, by the same distance-field method."""
        cell = self.solved["cell_mm"]
        return self.coupon_mesh(coupon={"shape": "box", "x": cell[0], "y": cell[1], "height": cell[2], "base": 0},
                                voxel=max(0.006, self.solved["strut_dia_mm"] / 12), target_faces=10 ** 9)

    def coupon_mesh(self, voxel=None, target_faces=250000, coupon=None):
        """Full-scale coupon (cylinder or box of lattice on a solid base) by marching cubes on a signed distance field."""
        import trimesh
        from skimage import measure
        cell = np.array(self.solved["cell_mm"])
        r = self.solved["strut_dia_mm"] / 2
        c = coupon or self.coupon
        voxel = voxel or max(0.025, min(r / 2.0, 0.07))
        if c["shape"] == "cylinder":
            ext = np.array([c["dia"], c["dia"], c["height"]])
        else:
            ext = np.array([c["x"], c["y"], c["height"]])
        pad = 2 * voxel
        axes = [np.arange(-pad, e + pad + voxel / 2, voxel) for e in ext]
        G = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
        P = G.reshape(-1, 3)
        segs = _images_near_box(self.segments(), tuple(cell), r * 1.5)
        Pm = np.mod(P, cell)
        d_lat = _seg_dist(Pm, segs) - r
        if c["shape"] == "cylinder":
            rc = np.linalg.norm(P[:, :2] - ext[:2] / 2, axis=1)
            d_shape = np.maximum(rc - c["dia"] / 2, np.maximum(-P[:, 2], P[:, 2] - ext[2]))
        else:
            d_shape = np.max(np.stack([-P[:, 0], P[:, 0] - ext[0], -P[:, 1], P[:, 1] - ext[1], -P[:, 2], P[:, 2] - ext[2]]), 0)
        d = np.maximum(d_lat, d_shape)
        if c.get("base", 0) > 0:
            d_base = np.maximum(d_shape, P[:, 2] - c["base"])
            d = np.minimum(d, d_base)
        F = d.reshape(G.shape[:3])
        F[np.abs(F) < 1e-9] = 1e-9  # no exact zeros on grid points (they make coincident vertices)
        verts, faces, _, _ = measure.marching_cubes(F, level=0.0, spacing=(voxel, voxel, voxel))
        verts += np.array([a[0] for a in axes])
        m = trimesh.Trimesh(verts, faces, process=False)
        # drop strut stubs cut loose at the coupon's edge (components under 0.5 % of the faces)
        parts = m.split(only_watertight=False)
        if len(parts) > 1:
            big = max(len(x.faces) for x in parts)
            m = trimesh.util.concatenate([x for x in parts if len(x.faces) >= 0.005 * big])
        if len(m.faces) > target_faces:
            try:
                import fast_simplification
                v2, f2 = fast_simplification.simplify(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.int64),
                                                      target_reduction=1 - target_faces / len(m.faces))
                m2 = trimesh.Trimesh(v2, f2, process=False)
                if m2.is_watertight or not m.is_watertight:
                    m = m2
            except Exception:  # noqa: BLE001
                pass
        return m


def _lattice_outputs(lat: Lattice, here: Path, slug: str):
    """Write lattice/cell.step, cell.stl, print/lattice-coupon.stl, lattice.json and lattice.png."""
    import trimesh
    from refpart import _vtk_render, ft1_fit
    out = here / "lattice"
    out.mkdir(exist_ok=True)
    pr = here / "print"
    pr.mkdir(exist_ok=True)
    cbox = float(np.prod(lat.solved["cell_mm"]))
    nseg = len(_images_near_box(lat.segments(), tuple(lat.solved["cell_mm"]), lat.solved["strut_dia_mm"] / 2))
    cell_vol = None
    if nseg <= 60:  # OpenCASCADE unions of more struts (stochastic foams) take too long; those get the mesh only
        cell = lat.cell_solid()
        cq.exporters.export(cell, str(out / "cell.step"))
        cell_vol = float(cell.val().Volume())
    cm = lat.cell_mesh()
    cm.export(out / "cell.stl")
    if cell_vol is None and cm.is_watertight:
        cell_vol = float(cm.volume)
    m = lat.coupon_mesh()
    name = "lattice-coupon"
    stl = pr / f"{name}.stl"
    m.export(stl)
    strut = lat.solved["strut_dia_mm"]
    fit = ft1_fit(m.vertices, strut, lat.solved["computed"]["pore_mean_local_thickness_um"] / 1000.0)
    ext = (m.bounds[1] - m.bounds[0]).round(2).tolist()
    rec = {"slug": slug, "piece": name, "scale": 1.0,
           "tests": f"the {lat.kind} lattice at full scale ({lat.solved['cell_mm'][0]:.3g} mm cell, {strut:.3g} mm struts) "
                    + (f"on a {lat.coupon.get('base', 0)} mm solid base" if lat.coupon.get("base") else ""),
           "extent_mm": ext, "volume_mm3": round(float(m.volume), 1) if m.is_watertight else None,
           "watertight": bool(m.is_watertight), "ft1_verdict": fit["verdict"], "ft1_best_bed": fit["best_bed"],
           "fits_full_size_on": fit["fits_full_size_on"], "fine_features": fit["fine_features"],
           "cut": {"kind": "lattice coupon", **lat.coupon}}
    (pr / f"{name}.json").write_text(json.dumps(rec, indent=1))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.6), dpi=110)
    for ax, path, ttl in ((axs[0], out / "cell.stl", "unit cell"), (axs[1], stl, "FT-1 lattice coupon (full scale)")):
        img, mmpp = _vtk_render(path, (1.0, -1.2, 0.9), size=(520, 460))
        ax.imshow(img)
        ax.set_axis_off()
        L = refpart._nice(img.shape[1] * mmpp * 0.25)
        px = L / mmpp
        y0 = img.shape[0] - 25
        ax.plot([25, 25 + px], [y0, y0], color="#222222", lw=3)
        ax.text(25 + px / 2, y0 - 10, f"{L:g} mm", ha="center", va="bottom", fontsize=9, color="#222222")
        ax.set_title(ttl, fontsize=10, color="#333333")
    c = lat.solved["computed"]
    fig.suptitle(f"{slug}: representative {lat.kind} cell {lat.solved['cell_mm'][0]:.3g} mm, strut {strut:.3g} mm; "
                 f"porosity {c['porosity_pct']:.0f} %, pore {c['pore_mean_local_thickness_um']:.0f} um (mean local thickness)",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(here / "lattice.png", facecolor="white")
    plt.close(fig)
    return {"cell_type": lat.kind, "why_this_cell": lat.cell_note,
            "sourced": {k: {"value": v[0], "source": v[1]} for k, v in lat.sourced.items() if v},
            "model": {**lat.solved, "cell_solid_volume_fraction_pct": round(100 * cell_vol / cbox, 1) if cell_vol else None},
            "files": {"cell_step": "lattice/cell.step" if (out / "cell.step").exists() else None,
                      "cell_stl": "lattice/cell.stl", "coupon_stl": f"print/{name}.stl",
                      "render": "lattice.png"},
            "coupon": rec}


def finish_implant(part, shape, here, lattice: Lattice | None = None, field_meta: dict | None = None, **kw):
    """refpart.finish() plus the lattice record. Returns the part.yaml dict."""
    here = Path(here)
    rec = refpart.finish(part, shape, here, **kw)
    if field_meta:
        rec["field"] = field_meta
    if lattice is not None:
        if not lattice.solved:
            lattice.solve()
        rec["lattice"] = refpart._plain(_lattice_outputs(lattice, here, part.slug))
    (here / "part.yaml").write_text(yaml.safe_dump(refpart._plain(rec), sort_keys=False, allow_unicode=True, width=110))
    md = (here / "RECONSTRUCTION.md").read_text()
    if "{fit}" in md:  # a print note can start from the computed fit, so it never contradicts it
        md = md.replace("{fit}", fit_sentence(rec["ft1"]))
    extra = []
    if field_meta:
        extra += ["", "## Regulatory route", "", f"- Regulator: {field_meta.get('regulator', '')}"]
        if field_meta.get("clearance"):
            extra.append(f"- Clearance: {field_meta['clearance']}")
    if lattice is not None:
        L = rec["lattice"]
        s = L["sourced"]
        mm = L["model"]
        c = mm["computed"]
        extra += ["", "## Lattice (representative unit cell)", "",
                  "The outer envelope above is the reconstruction; the porous structure is represented by one parametric "
                  "unit cell, solved so its computed porosity and pore size match the sourced values (method in "
                  "`../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.", "",
                  "![lattice](lattice.png)", "",
                  f"- Cell type: **{L['cell_type']}** ({L['why_this_cell']})"]
        for k, v in s.items():
            extra.append(f"- Sourced {k.replace('_', ' ')}: {v['value']} ({v['source']})")
        extra += [f"- Modeled: cell {' x '.join(f'{x:.3g}' for x in mm['cell_mm'])} mm, strut {mm['strut_dia_mm']:.3g} mm ({mm['how']})",
                  f"- Computed on the model: porosity {c['porosity_pct']} %, pore size {c['pore_mean_local_thickness_um']:.0f} um "
                  f"(mean local thickness), largest sphere {c['pore_max_sphere_um']:.0f} um, mean void intercept "
                  f"{c['pore_mean_intercept_um']:.0f} um",
                  f"- FT-1 coupon [`print/lattice-coupon.stl`](print/lattice-coupon.stl) (in the release zip): "
                  f"{L['coupon']['extent_mm']} mm, {L['coupon']['ft1_verdict']}; " + "; ".join(L['coupon']['fine_features'])]
    md = md.rstrip("\n") + "\n" + ("\n".join(extra) + "\n" if extra else "")
    (here / "RECONSTRUCTION.md").write_text(unlink_meshes(md))
    return rec


def fit_sentence(ft):
    """One sentence on whether the whole part fits FT-1, from refpart.ft1_fit's record (for `{fit}` in a print note)."""
    full = ft.get("fits_full_size_on") or []
    if full:
        return "The whole part fits FT-1 at full size on " + " and ".join(full) + "."
    best = math.floor(float(ft["best_scale"]) * 100) / 100
    return (f"The whole part does not fit FT-1 at full size; the largest scale that fits is {best:.2f}x, on "
            f"{ft['best_bed']}.")


_MESH_LINK = re.compile(r"\[`([^`\]]+\.(?:stl|step))`\]\(([^)]+\.(?:stl|step))\)")
ZIP_NOTE = " STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git."


def unlink_meshes(md):
    """STEP and STL files live in the release zip, not in git: show their names without links, and say where they are."""
    md = _MESH_LINK.sub(r"`\1`", md)
    out = []
    for line in md.split("\n"):
        if line.startswith("Files: ") and ZIP_NOTE.strip() not in line:
            line = line.rstrip() + ZIP_NOTE
        out.append(line)
    return "\n".join(out)


# ------------------------------------------------------------------------------------------------------------------
# catalog helpers: a build.py takes its sources and regulator from the catalog row, so they never drift apart
# ------------------------------------------------------------------------------------------------------------------
FIELD_DIR = Path(__file__).resolve().parent.parent


def catalog_row(slug):
    for line in (FIELD_DIR / "catalog_source.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if r["slug"] == slug:
                return r
    raise KeyError(slug)


def sources_from_catalog(slug, used_for=None, extra=()):
    """refpart.Source objects for the row's sources (all of them, in order), plus any extra Source objects.
    `used_for` maps a source id to what the reconstruction takes from it."""
    used_for = used_for or {}
    out = []
    for s in catalog_row(slug).get("sources") or []:
        out.append(refpart.Source(s.get("id", ""), s.get("title", ""), s.get("org", ""), str(s.get("date", "")),
                                  s.get("url", ""), s.get("license", "") or "copyrighted, cited only",
                                  used_for.get(s.get("id"), s.get("shows", ""))))
    return out + list(extra)


def field_meta(slug):
    r = catalog_row(slug)
    return {"field": "medical-implants", "regulator": r.get("regulator", ""), "site": r.get("system_category", ""),
            "status": (r.get("status") or "").split("|")[0].strip()}
