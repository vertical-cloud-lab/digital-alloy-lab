"""Parametric impeller generators shared by the energy field's pump and compressor reconstructions (issue 578).

Not from the aerospace repo: the closed pump impeller is lifted from this folder's
`baker-hughes-france-refinery-process-pump-impeller/build.py`, and the semi-open compressor impeller from
`baker-hughes-am-centrifugal-compressor-impeller/build.py`, with their numbers turned into arguments so each part's
build.py passes its own sourced or estimated `Dim` values. Both return a CadQuery Workplane holding one solid, with the
axis on z and the back face at z = 0.
"""
import math

import cadquery as cq


def _rev(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def _vane_outline(r_in, r_out, wrap_deg, t, npts=36, expo=0.85):
    cl = []
    for i in range(npts + 1):
        s = i / npts
        r = r_in + (r_out - r_in) * s
        th = math.radians(-wrap_deg * s ** expo)
        cl.append((r * math.cos(th), r * math.sin(th)))
    left, right = [], []
    for i, (x, y) in enumerate(cl):
        a, b = cl[min(i + 1, npts)], cl[max(i - 1, 0)]
        tx, ty = a[0] - b[0], a[1] - b[1]
        n = math.hypot(tx, ty)
        nx, ny = -ty / n, tx / n
        left.append((x + nx * t / 2, y + ny * t / 2))
        right.append((x - nx * t / 2, y - ny * t / 2))
    return left + right[::-1]


def closed_pump_impeller(od, eye, hub, bore, hub_len, b2, b1, shroud_t, n_vanes, vane_t, wrap, r_in, ring_od,
                         keyway=True, relief=True):
    """Single-suction closed impeller: back shroud with hub, conical front shroud with a wear-ring land, backward-swept
    constant-thickness vanes between the shrouds, a bore with a keyway and a shallow balancing recess on the back."""
    R, RE, RH, RB, T = od / 2, eye / 2, hub / 2, bore / 2, shroud_t
    RR = ring_od / 2
    ZB = T
    z_out = ZB + b2
    z_eye = ZB + b1 + 4

    def zf(r):
        return z_out + (z_eye - z_out) * (R - r) / (R - RE)

    back = _rev([(RB - 2, 0), (R, 0), (R, T * 0.8), (RH + 0.22 * (R - RH), T + 3), (RH, T + 6), (RH, hub_len), (RB - 2, hub_len)])
    front = _rev([(RE, zf(RE)), (R, z_out), (R, z_out + T), (RE, zf(RE) + T)])
    ring = _rev([(RE, zf(RE) - 1), (RR, zf(RR) - 1), (RR, zf(RR) + T + 0.12 * od), (RE, zf(RE) + T + 0.12 * od)])
    env = _rev([(RB, ZB - 1), (R - 0.01, ZB - 1), (R - 0.01, z_out + 1), (r_in - 4, zf(r_in - 4) + 1), (r_in - 8, zf(r_in - 8) + 1),
                (RB, zf(r_in - 8) + 1)])
    vane = cq.Workplane("XY").workplane(offset=ZB - 0.5).polyline(_vane_outline(r_in, R - 1.5, wrap, vane_t)).close() \
        .extrude(b1 + 8).intersect(env)
    body = back.union(front).union(ring)
    for k in range(int(n_vanes)):
        body = body.union(vane.rotate((0, 0, 0), (0, 0, 1), 360.0 * k / int(n_vanes)))
    top = max(hub_len, zf(RE) + T + 0.12 * od)
    body = body.cut(cq.Workplane("XY").circle(RB).extrude(top + 2).translate((0, 0, -1)))
    if keyway:
        kw = max(3.0, 0.25 * bore)
        body = body.cut(cq.Workplane("XY").box(10, kw, hub_len + 2, centered=(False, True, False)).translate((RB - 1.5, 0, -1)))
    if relief and R - 0.1 * od > RH + 0.12 * od:
        body = body.cut(cq.Workplane("XY").workplane(offset=-0.01).circle(R - 0.05 * od).circle(RH + 0.12 * od).extrude(1.2))
    return body


def open_compressor_impeller(od, n_blades, height, bore, blade_t, eye_dia, wrap=55.0, b2=None, splitters=True):
    """Semi-open (unshrouded) radial compressor impeller: a revolved hub with a curved gas path, backward-swept full
    blades (and optional splitters) trimmed to a shroud contour, a bore and a nose. Proportions follow the compressor
    impeller in this folder, scaled to `od`, `height` and `eye_dia`."""
    RO, RB = od / 2, bore / 2
    b2 = b2 if b2 is not None else 0.07 * od
    re = eye_dia / 2
    sc_z = height / 95.0
    hub = [(RO, 0.09 * od), (0.88 * RO, 0.095 * od), (0.72 * RO, 29 * sc_z), (0.56 * RO, 40 * sc_z), (0.42 * RO, 57 * sc_z),
           (0.33 * RO, 72 * sc_z), (max(0.26 * RO, RB + 4), 84 * sc_z)]
    z_tip = hub[0][1] + b2
    shr = [(RO, z_tip), (0.9 * RO, z_tip + 0.02 * od), (0.78 * RO, z_tip + 0.07 * od), (0.68 * RO, 0.62 * height), (re + 2, height)]
    hubsol = _rev([(RB, 0), (RO, 0)] + hub + [(RB, hub[-1][1])])
    env = _rev([(r, z - 1.0) for r, z in hub[:-1]] + [(r, z) for r, z in shr[::-1]])
    r_in = 0.5 * (re + hub[-1][0])
    full = cq.Workplane("XY").polyline(_vane_outline(r_in, RO - 0.4, wrap, blade_t, expo=1.1)).close().extrude(height + 5).intersect(env)
    half = None
    if splitters:
        r_mid = r_in + 0.45 * (RO - r_in)
        half = cq.Workplane("XY").polyline(_vane_outline(r_mid, RO - 0.4, wrap * 0.55, blade_t, expo=1.1)).close() \
            .extrude(height + 5).intersect(env)
    blades = []
    for k in range(int(n_blades)):
        a = 360.0 * k / int(n_blades)
        blades.append(full.rotate((0, 0, 0), (0, 0, 1), a).val())
        if half is not None:
            # the main blade has swept about 0.415 x wrap by r_mid; start the splitter mid-passage there
            blades.append(half.rotate((0, 0, 0), (0, 0, 1), a + 180.0 / int(n_blades) - 0.415 * wrap).val())
    # one fuse with all blades, without clean(): clean() merges faces here and leaves OCC an invalid solid
    body = hubsol.union(cq.Workplane().add(cq.Compound.makeCompound(blades)), clean=False)
    body = body.cut(cq.Workplane("XY").circle(RB).extrude(height + 10).translate((0, 0, -2)), clean=False)
    s = body.val()
    if not s.isValid():  # safety net: repair with ShapeFix if the fuse ever leaves a defect
        s = s.fix()
    return cq.Workplane("XY").add(s)
