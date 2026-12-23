"""Parametric shapes shared by the maritime reconstructions (issue 574).

New in the maritime copy (not in the aerospace `_lib`): generators for part families that recur on ships, so each
part's `build.py` only sets its own sourced dimensions. Every function returns a CadQuery `Workplane` holding one
solid, in mm. Nothing here is a source: the dimensions come from each part's `Dim` records.

- `propeller()`: fixed-pitch propeller; blades lofted through planar sections (flat face, circular-arc back) with a
  Wageningen B-series chord distribution, constant pitch, skew and rake, on a tapered hub with a shaft bore.
- `closed_impeller()`: centrifugal pump impeller with back disc, conical front shroud, eye and backward-curved blades.
- `flanged_globe_valve_body()`, `flanged_tee()`, `flange()`: flanged pressure parts with bolt circles.
- `handwheel()`, `deck_drain()`, `y_strainer()`: small shipboard fittings.
- `ASME_B16_5_CL150`: ASME B16.5 Class 150 flange dimensions (standard table) and `PIPE_OD` (ASME B36.10 OD).
"""
from __future__ import annotations

import math

import cadquery as cq

IN = 25.4

# ASME B16.5 Class 150 flanges: NPS -> (OD, thickness, bolt circle, number of bolts, bolt hole), mm (standard table)
ASME_B16_5_CL150 = {
    0.5: (88.9, 11.2, 60.3, 4, 15.7), 0.75: (98.6, 12.7, 69.9, 4, 15.7), 1.0: (108.0, 14.2, 79.4, 4, 15.7),
    1.25: (117.3, 15.7, 88.9, 4, 15.7), 1.5: (127.0, 17.5, 98.6, 4, 15.7), 2.0: (152.4, 19.1, 120.7, 4, 19.1),
    2.5: (177.8, 22.4, 139.7, 4, 19.1), 3.0: (190.5, 23.9, 152.4, 4, 19.1), 4.0: (228.6, 23.9, 190.5, 8, 19.1),
    6.0: (279.4, 25.4, 241.3, 8, 22.4), 8.0: (342.9, 28.4, 298.5, 8, 22.4),
}
# ASME B36.10 pipe outside diameters, mm
PIPE_OD = {0.25: 13.7, 0.375: 17.1, 0.5: 21.3, 0.75: 26.7, 1.0: 33.4, 1.25: 42.2, 1.5: 48.3, 2.0: 60.3,
           2.5: 73.0, 3.0: 88.9, 4.0: 114.3, 6.0: 168.3, 8.0: 219.1}

# Wageningen B-series chord distribution, c * Z / (D * BAR) at r/R (Kuiper, The Wageningen Propeller Series, 1992)
B_SERIES_CHORD = [(0.2, 1.662), (0.3, 1.882), (0.4, 2.050), (0.5, 2.152), (0.6, 2.187), (0.7, 2.144),
                  (0.8, 1.970), (0.9, 1.582), (0.95, 1.274), (1.0, 0.0)]


# Kaplan-type blade for ducted propellers (wide, truncated tip), same normalization as B_SERIES_CHORD: a shape
# estimate for Ka-series-like blades (our numbers, not Kuiper's table), mean about 1.97 over 0.2-1.0 R
KA_TYPE_CHORD = [(0.2, 1.55), (0.3, 1.70), (0.4, 1.83), (0.5, 1.95), (0.6, 2.05), (0.7, 2.13), (0.8, 2.18),
                 (0.9, 2.20), (1.0, 2.10)]


def _interp(table, x):
    for (x0, y0), (x1, y1) in zip(table, table[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return table[0][1] if x < table[0][0] else table[-1][1]


def _section_wire(r, c, t, phi, y_shift, x_shift, n=13, wrap=True, z_plane=None):
    """Blade section on the cylinder of radius r (blade axis +Z, shaft axis X). Flat face plus circular-arc back of max
    thickness t, chord c, pitch angle phi (rad) from the tangential (+Y) direction; shifted by y_shift (skew) and
    x_shift (rake). Returns a closed wire of two edges (back spline, face line)."""
    cu, su = math.cos(phi), math.sin(phi)
    pts_back = []
    for i in range(n):
        u = -c / 2 + c * i / (n - 1)
        v = max(t * (1 - (2 * u / c) ** 2), 0.0)
        if i in (0, n - 1):
            v = 0.0
        # chord along (y=cos phi, x=sin phi); thickness along the normal (y=-sin phi, x=cos phi); y is arc length on
        # the cylinder of radius r, so the section is wrapped onto it (a true cylindrical section)
        y = u * cu - v * su + y_shift
        x = u * su + v * cu + x_shift
        if wrap:
            th = y / r
            pts_back.append(cq.Vector(x, r * math.sin(th), r * math.cos(th)))
        else:
            pts_back.append(cq.Vector(x, y, z_plane if z_plane is not None else r))
    back = cq.Edge.makeSpline(pts_back)
    # the face follows the cylinder too (a 3-point spline through the chord's midpoint on the cylinder)
    if wrap:
        mid = cq.Vector(x_shift, r * math.sin(y_shift / r), r * math.cos(y_shift / r))
        face = cq.Edge.makeSpline([pts_back[-1], mid, pts_back[0]])
    else:
        face = cq.Edge.makeLine(pts_back[-1], pts_back[0])
    return cq.Wire.assembleEdges([back, face])


def blade_loft(D, Z, r_root, pitch_ratio=1.0, bar=0.55, skew_deg=15.0, rake_deg=0.0, t_root=None, t_tip=None,
               r_tip_frac=0.985, chord="b-series", r_hub=None):
    """One blade (blade axis +Z, shaft axis X), from radius r_root to the tip: the loft used by propeller()."""
    R = D / 2.0
    P = pitch_ratio * D
    t_root = t_root or 0.035 * D
    t_tip = t_tip or 0.004 * D
    r_hub = r_hub or r_root
    stations = [r_root / R] + [x for x in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95) if x * R > r_root * 1.05] + [r_tip_frac]
    wires = []
    for s in stations:
        r = s * R
        table = KA_TYPE_CHORD if chord == "ka" else B_SERIES_CHORD
        k = _interp(table, max(s, 0.2))
        c = max(k * D * bar / Z, 0.22 * 2.187 * D * bar / Z)
        frac = (max(s, 0.2) - 0.2) / 0.8
        t = t_root + (t_tip - t_root) * frac
        phi = math.atan2(P, 2 * math.pi * r)
        skew = math.radians(skew_deg) * frac ** 2
        y_shift = r * skew
        x_shift = -math.tan(math.radians(rake_deg)) * (r - r_hub)
        if s == stations[0]:
            wires.append(_section_wire(r, c, t, phi, y_shift, x_shift, wrap=False))
        elif s == stations[-1]:
            half = c * math.cos(phi) / 2
            z_tip = math.sqrt(max(r * r - half * half, (0.9 * r) ** 2))
            wires.append(_section_wire(r, c, t, phi, y_shift, x_shift, wrap=False, z_plane=z_tip))
        else:
            wires.append(_section_wire(r, c, t, phi, y_shift, x_shift))
    return cq.Solid.makeLoft(wires, False)


def cpp_blade(D, Z, hub_d, palm_d, palm_t, n_bolts, bolt_d, bolt_circle, pitch_ratio=1.0, bar=0.8, skew_deg=30.0,
              t_root=None, t_tip=None, chord="b-series"):
    """One bolted propeller blade (controllable-pitch or built-up propeller): a disc palm (palm_d across, palm_t
    thick) sitting on the hub surface at radius hub_d/2, with n_bolts bolt holes on bolt_circle, and the blade from
    the palm to the tip. Blade axis +Z, shaft axis X."""
    r_h = hub_d / 2
    palm = cq.Workplane("XY").workplane(offset=r_h).circle(palm_d / 2).extrude(palm_t)
    pts = [(bolt_circle / 2 * math.cos(2 * math.pi * (i + 0.5) / n_bolts), bolt_circle / 2 * math.sin(2 * math.pi * (i + 0.5) / n_bolts))
           for i in range(n_bolts)]
    palm = palm.cut(cq.Workplane("XY").workplane(offset=r_h - 1).pushPoints(pts).circle(bolt_d / 2).extrude(palm_t + 2))
    blade = cq.Workplane("XY").add(blade_loft(D, Z, r_h + palm_t * 0.5, pitch_ratio, bar, skew_deg, 0.0, t_root, t_tip,
                                              chord=chord, r_hub=r_h))
    out = palm.union(blade)
    if not out.solids().vals():
        out = cq.Workplane("XY").add(cq.Compound.makeCompound([palm.val(), blade.val()]))
    return out


def propeller(D, Z, hub_d, hub_len, pitch_ratio=1.0, bar=0.55, skew_deg=15.0, rake_deg=0.0, t_root=None,
              t_tip=None, bore_d=None, hub_taper=0.85, r_tip_frac=0.985, stations=None, chord="b-series"):
    """Fixed-pitch propeller on the X axis. D diameter, Z blades, hub_d (max) and hub_len, pitch P/D, blade area
    ratio, skew (deg at the tip), rake (deg). Thickness t_root (at 0.2R) and t_tip default to B-series-like
    0.035 D and 0.004 D."""
    R = D / 2.0
    P = pitch_ratio * D
    t_root = t_root or 0.035 * D
    t_tip = t_tip or 0.004 * D
    r_h = hub_d / 2.0
    stations = stations or [0.75 * r_h / R, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, r_tip_frac]
    stations = sorted(set(s for s in stations if s * R >= 0.7 * r_h))
    wires = []
    for s in stations:
        r = s * R
        table = KA_TYPE_CHORD if chord == "ka" else B_SERIES_CHORD
        k = _interp(table, max(s, 0.2))
        c = max(k * D * bar / Z, 0.22 * 2.187 * D * bar / Z)
        frac = (max(s, 0.2) - 0.2) / 0.8
        t = t_root + (t_tip - t_root) * frac
        phi = math.atan2(P, 2 * math.pi * r)
        skew = math.radians(skew_deg) * frac ** 2
        y_shift = r * skew
        x_shift = -math.tan(math.radians(rake_deg)) * (r - r_h)
        # wrapped sections in between; the root (inside the hub) and tip sections are planar so the loft's end caps
        # are planar faces (OCC builds an invalid solid from non-planar caps); the tip plane sits where the tip
        # chord's corners reach the tip radius, a flat-cut tip like a Ka blade's
        if s == stations[0]:
            wires.append(_section_wire(r, c, t, phi, y_shift, x_shift, wrap=False))
        elif s == stations[-1]:
            half = c * math.cos(phi) / 2
            z_tip = math.sqrt(max(r * r - half * half, (0.9 * r) ** 2))
            wires.append(_section_wire(r, c, t, phi, y_shift, x_shift, wrap=False, z_plane=z_tip))
        else:
            wires.append(_section_wire(r, c, t, phi, y_shift, x_shift))
    blade = cq.Solid.makeLoft(wires, False)
    hub = (cq.Workplane("YZ").workplane(offset=-hub_len / 2).circle(r_h)
           .workplane(offset=hub_len).circle(r_h * hub_taper).loft())
    prop = hub
    for i in range(Z):
        b = blade.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 360.0 * i / Z)
        prop = prop.union(cq.Workplane("XY").add(b))
    if bore_d:
        prop = prop.cut(cq.Workplane("YZ").workplane(offset=-hub_len).circle(bore_d / 2).extrude(2 * hub_len))
    return prop


def closed_impeller(D2, b2, eye_d, hub_d, n_blades=6, blade_t=4.0, back_t=6.0, shroud_t=5.0, b1=None,
                    wrap_deg=110.0, bore_d=None, hub_len=None):
    """Closed centrifugal impeller on the Z axis (suction eye up). D2 outlet diameter, b2 outlet width, eye_d eye
    diameter, hub_d hub diameter; backward-curved blades of constant thickness wrapping wrap_deg."""
    R2, r_eye, r_hub = D2 / 2, eye_d / 2, hub_d / 2
    b1 = b1 or 1.8 * b2
    hub_len = hub_len or back_t + b1 + shroud_t
    back = cq.Workplane("XY").circle(R2).extrude(back_t)
    boss = cq.Workplane("XY").circle(r_hub).extrude(hub_len * 0.75)
    # meridional channel: from (r_hub, back_t + b1) at the eye to (R2, back_t + b2) at the outlet
    z_in, z_out = back_t + b1, back_t + b2
    prof = (cq.Workplane("XZ").moveTo(r_eye, z_in).lineTo(r_eye, z_in + shroud_t)
            .lineTo(R2, z_out + shroud_t).lineTo(R2, z_out).close())
    shroud = prof.revolve(360, (0, 0, 0), (0, 1, 0))
    # blades: log-spiral-like arcs from r1 to R2, extruded through the channel, trimmed to it
    r1 = max(r_hub * 1.15, 0.45 * r_eye)
    blades = None
    n = 9
    for k in range(n_blades):
        a0 = 2 * math.pi * k / n_blades
        pts_c = []
        for i in range(n):
            f = i / (n - 1)
            r = r1 + (R2 * 0.995 - r1) * f
            a = a0 + math.radians(wrap_deg) * f
            pts_c.append((r * math.cos(a), r * math.sin(a)))
        # offset the centerline by +-t/2 normal to it
        left, right = [], []
        for i, (x, y) in enumerate(pts_c):
            x0, y0 = pts_c[max(i - 1, 0)]
            x1, y1 = pts_c[min(i + 1, n - 1)]
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / L, dx / L
            left.append((x + nx * blade_t / 2, y + ny * blade_t / 2))
            right.append((x - nx * blade_t / 2, y - ny * blade_t / 2))
        poly = left + right[::-1]
        bl = cq.Workplane("XY").workplane(offset=back_t * 0.5).polyline(poly).close().extrude(b1 + shroud_t)
        blades = bl if blades is None else blades.union(bl)
    channel = (cq.Workplane("XZ").moveTo(0, back_t * 0.5).lineTo(R2, back_t * 0.5).lineTo(R2, z_out + shroud_t * 0.5)
               .lineTo(r_eye, z_in + shroud_t * 0.5).lineTo(0, z_in + shroud_t * 0.5).close()
               .revolve(360, (0, 0, 0), (0, 1, 0)))
    blades = blades.intersect(channel)
    imp = back.union(boss).union(shroud).union(blades)
    if bore_d:
        imp = imp.cut(cq.Workplane("XY").workplane(offset=-1).circle(bore_d / 2).extrude(hub_len + 2))
    return imp


def flange(od, bore, t, bc, n_bolts, hole_d, raised_face_d=None, rf_h=1.6):
    """Flat flange disc on the XY plane (z from 0 to t), bolt holes on the bolt circle, optional raised face on top."""
    f = cq.Workplane("XY").circle(od / 2).circle(bore / 2).extrude(t)
    if raised_face_d:
        f = f.union(cq.Workplane("XY").workplane(offset=t).circle(raised_face_d / 2).circle(bore / 2).extrude(rf_h))
    pts = [(bc / 2 * math.cos(2 * math.pi * (i + 0.5) / n_bolts), bc / 2 * math.sin(2 * math.pi * (i + 0.5) / n_bolts))
           for i in range(n_bolts)]
    return f.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(hole_d / 2).extrude(t + rf_h + 2))


def _x_flange(x_face, sign, od, bore, t, bc, n, hole):
    """A flange whose sealing face is at x = x_face, facing +X (sign=+1) or -X (sign=-1)."""
    f = flange(od, bore, t, bc, n, hole)
    f = f.rotate((0, 0, 0), (0, 1, 0), 90 if sign > 0 else -90)
    return f.translate((x_face - sign * t, 0, 0))


def flanged_globe_valve_body(ftf, nps=None, body_d=None, wall=None, bonnet_d=None, bonnet_h=None, fl=None,
                             pipe_od=None, bore=None):
    """Flanged globe-valve body on the X axis (flow), bonnet up (+Z). ftf face-to-face length; flanges from the
    ASME B16.5 Class 150 table for `nps` unless `fl` = (OD, t, BC, n, hole) is given."""
    fl = fl or ASME_B16_5_CL150[nps]
    od, t, bc, n, hole = fl
    pipe_od = pipe_od or PIPE_OD.get(nps, od * 0.45)
    bore = bore or pipe_od * 0.8
    body_d = body_d or pipe_od * 2.1
    wall = wall or max(pipe_od * 0.09, 3.0)
    bonnet_d = bonnet_d or od * 0.95
    bonnet_h = bonnet_h or body_d * 0.75
    L = ftf
    body = cq.Workplane("XY").sphere(body_d / 2)
    nozzles = cq.Workplane("YZ").workplane(offset=-L / 2).circle(pipe_od / 2 + wall * 0.3).extrude(L)
    neck = cq.Workplane("XY").circle(body_d * 0.33).extrude(bonnet_h)
    bon_fl = cq.Workplane("XY").workplane(offset=bonnet_h - t).circle(bonnet_d / 2).extrude(t)
    solid = body.union(nozzles).union(neck).union(bon_fl)
    solid = solid.union(_x_flange(L / 2, +1, od, bore, t, bc, n, hole)).union(_x_flange(-L / 2, -1, od, bore, t, bc, n, hole))
    # internals: bores, body cavity, bonnet bore, seat bridge (a wall with a port)
    cav = cq.Workplane("XY").sphere(body_d / 2 - wall)
    bores = cq.Workplane("YZ").workplane(offset=-L / 2 - 1).circle(bore / 2).extrude(L + 2)
    bon_bore = cq.Workplane("XY").circle(body_d * 0.33 - wall).extrude(bonnet_h + 1)
    solid = solid.cut(cav).cut(bores).cut(bon_bore)
    bridge = (cq.Workplane("YZ").rect(body_d, body_d).extrude(wall).translate((-wall / 2, 0, 0))
              .intersect(cq.Workplane("XY").sphere(body_d / 2 - wall * 0.5)))
    bridge = bridge.cut(cq.Workplane("XY").workplane(offset=-body_d).circle(bore * 0.42).extrude(2 * body_d))
    bridge = bridge.cut(cq.Workplane("XY").box(body_d, body_d, body_d / 2, centered=(True, True, False)).translate((0, 0, bore * 0.15)))
    return solid.union(bridge)


def flanged_tee(nps_run, nps_branch, run_len, branch_len, fl_run=None, fl_branch=None, wall=None):
    """Equal or reducing flanged tee: run on X, branch on +Z."""
    fr = fl_run or ASME_B16_5_CL150[nps_run]
    fb = fl_branch or ASME_B16_5_CL150[nps_branch]
    odr, odb = PIPE_OD[nps_run], PIPE_OD[nps_branch]
    wall = wall or max(odr * 0.08, 3.0)
    run = cq.Workplane("YZ").workplane(offset=-run_len / 2).circle(odr / 2).extrude(run_len)
    br = cq.Workplane("XY").circle(odb / 2).extrude(branch_len)
    s = run.union(br)
    s = s.union(_x_flange(run_len / 2, +1, fr[0], odr - 2 * wall, fr[1], fr[2], fr[3], fr[4]))
    s = s.union(_x_flange(-run_len / 2, -1, fr[0], odr - 2 * wall, fr[1], fr[2], fr[3], fr[4]))
    s = s.union(flange(fb[0], odb - 2 * wall, fb[1], fb[2], fb[3], fb[4]).translate((0, 0, branch_len - fb[1])))
    s = s.cut(cq.Workplane("YZ").workplane(offset=-run_len / 2 - 1).circle(odr / 2 - wall).extrude(run_len + 2))
    s = s.cut(cq.Workplane("XY").circle(odb / 2 - wall).extrude(branch_len + 1))
    return s


def handwheel(D, rim_d, n_spokes, hub_d, hub_h, bore_sq=None, bore_d=None, dish=0.0, spoke_w=None):
    """Valve handwheel on the XY plane: round rim (rim_d thick) on the rim circle, flat spokes (spoke_w wide,
    0.75 rim_d thick), hub with a square or round bore. `dish` lifts rim and spokes above the hub center (mm)."""
    R = D / 2 - rim_d / 2
    rim = cq.Workplane("XZ").moveTo(R, dish).circle(rim_d / 2).revolve(360, (0, 0, 0), (0, 1, 0))
    hub = cq.Workplane("XY").workplane(offset=-hub_h / 2).circle(hub_d / 2).extrude(hub_h)
    sp_t = rim_d * 0.75
    spoke_w = spoke_w or rim_d * 0.9
    spokes = None
    for i in range(n_spokes):
        a = 360.0 * (i + 0.25) / n_spokes
        sp = (cq.Workplane("XY").workplane(offset=dish - sp_t / 2)
              .center((R + hub_d / 2 * 0.5) / 2, 0).rect(R - hub_d / 2 * 0.5, spoke_w).extrude(sp_t)
              .rotate((0, 0, 0), (0, 0, 1), a))
        spokes = sp if spokes is None else spokes.union(sp)
    w = hub.union(spokes).union(rim)
    if bore_sq:
        w = w.cut(cq.Workplane("XY").rect(bore_sq, bore_sq).extrude(hub_h * 2, both=True))
    elif bore_d:
        w = w.cut(cq.Workplane("XY").circle(bore_d / 2).extrude(hub_h * 2, both=True))
    return w


def deck_drain(flange_d, flange_t, bowl_d, bowl_depth, outlet_od, outlet_len, wall, n_bolts=0, bolt_d=0.0,
               bc=None, grate_holes=0, grate_hole_d=0.0, grate_t=None):
    """Deck drain on the Z axis: a top flange (deck side, z = 0 down to -flange_t), a cylindrical bowl, a conical
    bottom and an outlet pipe stub; optional integral grate (ring of holes) at the top."""
    grate_t = grate_t or flange_t
    top = cq.Workplane("XY").circle(flange_d / 2).extrude(-flange_t)
    bowl = cq.Workplane("XY").circle(bowl_d / 2 + wall).extrude(-bowl_depth)
    cone_h = (bowl_d - outlet_od) / 2 * 0.6
    cone = (cq.Workplane("XY").workplane(offset=-bowl_depth).circle(bowl_d / 2 + wall)
            .workplane(offset=-cone_h).circle(outlet_od / 2).loft())
    stub = cq.Workplane("XY").workplane(offset=-bowl_depth - cone_h).circle(outlet_od / 2).extrude(-outlet_len)
    s = top.union(bowl).union(cone).union(stub)
    inner = (cq.Workplane("XY").workplane(offset=0.0).circle(bowl_d / 2).extrude(-bowl_depth)
             .union(cq.Workplane("XY").workplane(offset=-bowl_depth).circle(bowl_d / 2)
                    .workplane(offset=-cone_h).circle(outlet_od / 2 - wall).loft())
             .union(cq.Workplane("XY").workplane(offset=-bowl_depth - cone_h + 0.01).circle(outlet_od / 2 - wall)
                    .extrude(-outlet_len - 1)))
    if grate_holes:
        inner = inner.cut(cq.Workplane("XY").circle(bowl_d / 2 + 1).extrude(-grate_t))
        s = s.cut(inner)
        pts = []
        rings = max(1, int((bowl_d / 2 - grate_hole_d) // (grate_hole_d * 1.8)))
        for j in range(rings + 1):
            rr = j * (bowl_d / 2 - grate_hole_d) / max(rings, 1)
            m = 1 if rr < 1e-6 else max(6, int(2 * math.pi * rr / (grate_hole_d * 1.8)))
            pts += [(rr * math.cos(2 * math.pi * i / m), rr * math.sin(2 * math.pi * i / m)) for i in range(m)]
        pts = [p for p in pts if math.hypot(*p) <= bowl_d / 2 - grate_hole_d * 0.6][:grate_holes]
        s = s.cut(cq.Workplane("XY").workplane(offset=1).pushPoints(pts).circle(grate_hole_d / 2).extrude(-grate_t - 2))
    else:
        s = s.cut(inner)
    if n_bolts and bc:
        pts = [(bc / 2 * math.cos(2 * math.pi * i / n_bolts), bc / 2 * math.sin(2 * math.pi * i / n_bolts)) for i in range(n_bolts)]
        s = s.cut(cq.Workplane("XY").workplane(offset=1).pushPoints(pts).circle(bolt_d / 2).extrude(-flange_t - 2))
    return s


def y_strainer(L, pipe_od, wall, body_d, branch_len, branch_d, cap_d, cap_t, end="socket", fl=None):
    """Y-strainer body: run on X (ends plain/socket or flanged with `fl`), screen branch at 45 deg down-stream."""
    run = cq.Workplane("YZ").workplane(offset=-L / 2).circle(pipe_od / 2 + wall).extrude(L)
    body = cq.Workplane("XY").sphere(body_d / 2)
    ang = math.radians(45)
    d = cq.Vector(math.sin(ang), 0, -math.cos(ang))
    br = cq.Solid.makeCylinder(branch_d / 2 + wall, branch_len, cq.Vector(0, 0, 0), d)
    cap = cq.Solid.makeCylinder(cap_d / 2, cap_t, d * (branch_len - cap_t), d)
    s = run.union(body).union(cq.Workplane("XY").add(br)).union(cq.Workplane("XY").add(cap))
    if fl:
        od, t, bc, n, hole = fl
        s = s.union(_x_flange(L / 2, +1, od, pipe_od, t, bc, n, hole)).union(_x_flange(-L / 2, -1, od, pipe_od, t, bc, n, hole))
    s = s.cut(cq.Workplane("YZ").workplane(offset=-L / 2 - 1).circle(pipe_od / 2 - (0 if end == "socket" else wall * 0.0)).extrude(L + 2))
    s = s.cut(cq.Workplane("XY").sphere(body_d / 2 - wall))
    s = s.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(branch_d / 2, branch_len - cap_t, cq.Vector(0, 0, 0), d)))
    return s


def crane_hook(seat_d, h, b, shank_d, shank_len, tip_h=None, tip_b=None, n_sections=16):
    """Single crane hook in the XZ plane, load line on the Z axis through the seat center (origin). seat_d is the
    seat (bowl) diameter, h x b the largest body section (radial x lateral, at the bottom of the seat), shank_d and
    shank_len the shank above the body. Body = loft of ellipses along a spline centerline (shank base, back, seat,
    tip); the shank is a plain cylinder (thread, nut or swivel not drawn)."""
    rc = seat_d / 2 + h / 2
    tip_h = tip_h or 0.45 * h
    tip_b = tip_b or 0.55 * b
    zs = rc * 1.25
    ctrl = [(0.0, zs), (-0.30 * rc, zs * 0.86), (-0.80 * rc, 0.52 * rc), (-rc, 0.0), (-0.71 * rc, -0.71 * rc),
            (0.0, -rc), (0.71 * rc, -0.71 * rc), (rc, 0.0), (0.92 * rc, 0.42 * rc), (0.70 * rc, 0.74 * rc)]
    spine = cq.Edge.makeSpline([cq.Vector(x, 0, z) for x, z in ctrl], tangents=[cq.Vector(0, 0, -1), cq.Vector(-0.6, 0, 0.8)])
    # section size against the spine parameter: shank -> full body section over the seat -> tip
    def size(u):
        if u < 0.12:
            f = u / 0.12
            return (shank_d + (0.9 * h - shank_d) * f, shank_d + (0.92 * b - shank_d) * f)
        if u < 0.65:
            f = min((u - 0.12) / 0.35, 1.0)
            return (0.9 * h + 0.1 * h * f, 0.92 * b + 0.08 * b * f)
        f = (u - 0.65) / 0.35
        return (h + (tip_h - h) * f, b + (tip_b - b) * f)
    wires = []
    prev = None
    for k in range(n_sections):
        u = k / (n_sections - 1)
        pnt = spine.positionAt(u)
        t = spine.tangentAt(u).normalized()
        radial = cq.Vector(-t.z, 0, t.x)
        if prev is not None and radial.dot(prev) < 0:
            radial = radial * -1
        prev = radial
        sh, sb = size(u)
        if k == 0 or abs(sh - sb) < 1.0:
            wires.append(cq.Wire.makeCircle((sh + sb) / 4 if k else shank_d / 2, pnt, t))
        elif sh >= sb:
            wires.append(cq.Wire.makeEllipse(sh / 2, sb / 2, pnt, t, radial))
        else:
            wires.append(cq.Wire.makeEllipse(sb / 2, sh / 2, pnt, t, cq.Vector(0, 1, 0)))
    body = cq.Workplane("XY").add(cq.Solid.makeLoft(wires, False))
    # the shank overlaps into the neck by a fifth of its diameter (a coplanar joint at the loft's cap fails)
    dz = 0.2 * shank_d
    shank = cq.Workplane("XY").workplane(offset=zs - dz).circle(shank_d / 2 * 0.98).extrude(shank_len + dz)
    out = body.union(shank)
    if not out.solids().vals():
        # OCC's boolean fails on some lofted hook bodies (it returns an empty compound); keep the two overlapping
        # solids as one compound instead (the overlap is about 2 % of the volume)
        out = cq.Workplane("XY").add(cq.Compound.makeCompound([body.val(), shank.val()]))
    return out


def weld_neck_flange(od, t, bc, n_bolts, hole_d, bore, hub_base_d, hub_len, neck_od, rf_d=None, rf_h=1.6):
    """Weld-neck flange on the Z axis: flange disc (z 0..t), tapered hub to a neck of neck_od (pipe OD) at z = t +
    hub_len, bore through; optional raised face on the z = 0 side."""
    f = cq.Workplane("XY").circle(od / 2).extrude(t)
    hub = cq.Workplane("XY").workplane(offset=t).circle(hub_base_d / 2).workplane(offset=hub_len).circle(neck_od / 2).loft()
    s = f.union(hub)
    if rf_d:
        s = s.union(cq.Workplane("XY").circle(rf_d / 2).extrude(-rf_h))
    pts = [(bc / 2 * math.cos(2 * math.pi * (i + 0.5) / n_bolts), bc / 2 * math.sin(2 * math.pi * (i + 0.5) / n_bolts))
           for i in range(n_bolts)]
    s = s.cut(cq.Workplane("XY").workplane(offset=-rf_h - 1).pushPoints(pts).circle(hole_d / 2).extrude(t + rf_h + 2))
    s = s.cut(cq.Workplane("XY").workplane(offset=-rf_h - 1).circle(bore / 2).extrude(t + hub_len + rf_h + 2))
    return s


def block_with_ports(L, W, H, ports, holes=(), fillet=0.0):
    """Rectangular manifold block centered on the origin (x: L, y: W, z: H). ports: list of
    (face, u, v, d, depth) with face in {'+x','-x','+y','-y','+z','-z'} and (u, v) the port center in that face's
    plane coordinates; holes: through holes (u, v, d) along z."""
    s = cq.Workplane("XY").box(L, W, H)
    if fillet:
        s = s.edges("|Z").fillet(fillet)
    planes = {"+x": ("YZ", L / 2, -1), "-x": ("YZ", -L / 2, 1), "+y": ("XZ", -W / 2, 1), "-y": ("XZ", W / 2, -1),
              "+z": ("XY", H / 2, -1), "-z": ("XY", -H / 2, 1)}
    for face, u, v, d, depth in ports:
        pl, off, sgn = planes[face]
        if face in ("+y", "-y"):
            # XZ workplane normal is -Y, so offsets run the other way
            wp = cq.Workplane("XZ").workplane(offset=off).center(u, v)
        else:
            wp = cq.Workplane(pl).workplane(offset=off).center(u, v)
        s = s.cut(wp.circle(d / 2).extrude(sgn * depth))
    for u, v, d in holes:
        s = s.cut(cq.Workplane("XY").workplane(offset=-H / 2 - 1).center(u, v).circle(d / 2).extrude(H + 2))
    return s


def propeller_shaft(D, L, cone_len=0.0, taper=1 / 12, nut_d=None, nut_len=None, fwd_flange=None, aft_flange=None, bore=0.0):
    """A plain propeller (tail) shaft along +X from the forward end (x 0) to the aft end (x L): a cylinder of
    diameter D, then either an aft cone of length cone_len tapering `taper` on diameter (1:12 by default) toward the
    propeller with a threaded nut end (a plain cylinder of nut_d x nut_len, inside L), or, with aft_flange=(od, t),
    an integral flange at the aft end for a bolted (controllable-pitch) hub. fwd_flange=(od, t) adds an integral
    coupling flange at x 0..t; bore > 0 drills a central bore through. Journals, liners and keyways are not drawn
    (added for issue 574's laser-cladding repairs, where the clad journals were machined back to D)."""
    # one profile in the XY plane (y = radius), revolved about the X axis: no booleans, so no tangent faces to fuse
    r_in = bore / 2 if bore > 0 else 0.0
    pts = [(0.0, r_in)]
    if fwd_flange:
        od, t = fwd_flange
        pts += [(0.0, od / 2), (t, od / 2), (t, D / 2)]
    else:
        pts += [(0.0, D / 2)]
    if aft_flange:
        od, t = aft_flange
        pts += [(L - t, D / 2), (L - t, od / 2), (L, od / 2), (L, r_in)]
    else:
        nut_d = nut_d if nut_d is not None else 0.6 * D
        nut_len = nut_len if nut_len is not None else 0.35 * D
        x_cone = L - nut_len - cone_len
        d_small = D - taper * cone_len
        pts += [(x_cone, D / 2), (x_cone + cone_len, d_small / 2), (x_cone + cone_len, nut_d / 2), (L, nut_d / 2), (L, r_in)]
    return cq.Workplane("XY").polyline(pts).close().revolve(360.0, (0, 0, 0), (1, 0, 0))
