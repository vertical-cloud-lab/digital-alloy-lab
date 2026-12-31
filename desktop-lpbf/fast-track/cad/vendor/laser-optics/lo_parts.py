"""Laser source and beam path of the fast-track machines, reconstructed part by part (#348, FT-1 reconstruction 1 of 6).

Each builder draws a bought part from the maker's drawing or datasheet (grade B) or from the seller's photos scaled
from a known dimension (grade C), in our own code. No vendor geometry or photo is committed: FIDELITY.md gives each
part's grade, source, the date it was read and, for a C, the photo and the known dimension it was scaled from;
fetch_sources.py re-fetches the drawings and datasheets and checks their sha256.

    python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_parts.py            # build every part, print extents
    python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_parts.py step       # also write out/lo-*.step

Every builder states its local frame. Units mm. ft_model.py places the parts in the machine frame.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[1]                                   # desktop-lpbf/fast-track/cad
if str(CAD) not in sys.path:
    sys.path.insert(0, str(CAD))
from ft_vendor import HS, _box, _cyl, _fuse  # noqa: E402

V = cq.Vector
OUT = HERE / "out"
READ = "2026-12-10"


# --------------------------------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------------------------------
def _cone(r0, r1, p0, d, h):
    return cq.Solid.makeCone(r0, r1, h, V(*p0), V(*d))


def _hex(af, p0, d, h):
    """Hexagonal prism, across flats af, from p0 along the unit axis d (one of +-x, +-y, +-z or any)."""
    s = cq.Workplane("XY").polygon(6, af / math.cos(math.pi / 6)).extrude(h).val()
    return _orient_z(s, d).translate(V(*p0))


def _orient_z(shape, d):
    """Rotate a shape built along +z about the origin so that +z points along d."""
    d = V(*d).normalized()
    z = V(0, 0, 1)
    c = z.dot(d)
    if c > 1 - 1e-9:
        return shape
    if c < -1 + 1e-9:
        return shape.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    ax = z.cross(d)
    return shape.rotate(V(0, 0, 0), ax, math.degrees(math.acos(c)))


def place(shape, o, ex, ey):
    """Map a shape from a local frame to the world: local x -> ex, local y -> ey, local z -> ex x ey, origin -> o."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.gp import gp_Ax3, gp_Dir, gp_Pnt, gp_Trsf
    ex = V(*ex).normalized()
    ey = V(*ey).normalized()
    ez = ex.cross(ey).normalized()
    o = V(*o)
    tr = gp_Trsf()
    tr.SetDisplacement(gp_Ax3(), gp_Ax3(gp_Pnt(o.x, o.y, o.z), gp_Dir(ez.x, ez.y, ez.z), gp_Dir(ex.x, ex.y, ex.z)))
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())


def _plate(p0, d, u, w, h, t=0.3):
    """A label: a t-thick plate on a face, its outward normal d, centered at p0, w along u and h along d x u."""
    d, u = V(*d).normalized(), V(*u).normalized()
    v = d.cross(u)
    s = _box(-w / 2, w / 2, -h / 2, h / 2, 0, t)
    return place(s, p0, u, v)


def _tri_plate(p0, d, u, w, h, t=0.3):
    """A triangular label (a warning triangle, apex up), as _plate(): base w along u, height h along up, centered on its
    box at p0; for a face whose d x u points down (the panel faces: up is -(d x u))."""
    d, u = V(*d).normalized(), V(*u).normalized()
    v = d.cross(u)
    s = cq.Workplane("XY").polyline([(-w / 2, h / 2), (w / 2, h / 2), (0.0, -h / 2)]).close().extrude(t).val()
    return place(s, p0, u, v)


def _perp(out, along):
    """ey for place() so that local z (= ex x ey) points along 'out' when local x is 'along'."""
    out, along = V(*out).normalized(), V(*along).normalized()
    return out.cross(along)


def _dsub_place(shape_local, o, out, along):
    return place(shape_local, o, along, _perp(out, along))


def _backshell(n, o, out, along, length):
    """Keep-out of the mating plug and its backshell: from the panel out to 'length', its cable leaving straight."""
    w = {9: 31.0, 15: 40.0, 25: 55.0}[n]
    s = _box(-w / 2, w / 2, -8.5, 8.5, 0.0, length)
    return place(s, o, along, _perp(out, along))


def _round_plug(o, out, d, length):
    return _cyl(d / 2, o, out, length)


# --------------------------------------------------------------------------------------------------
# path with fillets (fiber, hoses): straight legs joined by circular arcs of a given radius
# --------------------------------------------------------------------------------------------------
def filleted_path(points, radii, r, seg_deg=7.5):
    """A pipe of radius r through points, each interior corner rounded with its radius (len(radii) == len(points)
    - 2). Returns (shape, info): info lists each bend's radius and angle and the path length. Raises if two
    adjacent fillets need more than the leg between them."""
    P = [V(*p) for p in points]
    n = len(P)
    assert len(radii) == n - 2, (len(radii), n)
    tang = []
    for i in range(1, n - 1):
        u = (P[i - 1] - P[i]).normalized()
        w = (P[i + 1] - P[i]).normalized()
        th = math.acos(max(-1.0, min(1.0, u.dot(w))))     # angle between the legs at the corner
        R = radii[i - 1]
        t = R / math.tan(th / 2) if th < math.pi - 1e-9 else 0.0
        tang.append((u, w, th, R, t))
    for i in range(n - 1):                                 # each leg holds its two tangent lengths
        L = (P[i + 1] - P[i]).Length
        need = (tang[i - 1][4] if i >= 1 else 0.0) + (tang[i][4] if i < n - 2 else 0.0)
        if need > L + 1e-6:
            raise ValueError(f"leg {i} ({L:.1f} mm) is shorter than its fillets need ({need:.1f} mm)")
    pts = [P[0]]
    bends = []
    length = 0.0
    for i in range(1, n - 1):
        u, w, th, R, t = tang[i - 1]
        a, b = P[i] + u * t, P[i] + w * t
        length += (a - pts[-1]).Length
        pts.append(a)
        bis = (u + w).normalized()
        c = P[i] + bis * (R / math.sin(th / 2))
        turn = math.pi - th                                # the direction change
        k = max(1, int(math.ceil(math.degrees(turn) / seg_deg)))
        ra, rb = a - c, b - c
        for j in range(1, k + 1):                          # slerp between ra and rb
            f = j / k
            om = turn
            pj = c + ra * (math.sin((1 - f) * om) / math.sin(om)) + rb * (math.sin(f * om) / math.sin(om))
            pts.append(pj)
        length += R * turn
        bends.append(dict(corner=[round(x, 1) for x in (P[i].x, P[i].y, P[i].z)], R=R,
                          deg=round(math.degrees(turn), 1)))
    length += (P[-1] - pts[-1]).Length
    pts.append(P[-1])
    sol = []
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a
        if d.Length > 1e-6:
            sol.append(cq.Solid.makeCylinder(r, d.Length, a, d.normalized()))
    for p in pts[1:-1]:
        sol.append(cq.Solid.makeSphere(r, p, V(0, 0, 1), -90, 90, 360))
    return cq.Compound.makeCompound(sol), dict(length_mm=round(length, 1), bends=bends,
                                               min_R=min([b["R"] for b in bends], default=None))


# --------------------------------------------------------------------------------------------------
# 1. IPG YLR-400-SM-EOS in IPG's 6U, water-cooled 19 in. chassis (grade C; overall size B)
# --------------------------------------------------------------------------------------------------
# Overall: IPG's 6U cabinet, 448 x 497 x 266 mm (W x D x H; IPG YLR-Series datasheet's cabinet table, read 2026-12-10),
# and the older YLR-SM brochure's YLR-500-SM: water-cooled, 6RU 19 in., 50 kg. The seller's photos of this unit
# (eBay 287712672728, read 2026-12-10, listing ended 2026-12-06) show that chassis: front panel 482.6 wide (the 19 in.
# panel, the known dimension), gray rack ears with tube handles, 3 LEDs; a rear block about 110 deep over about 3/4 of
# the width, flush with the left side (seen from the front), with the water INPUT/OUTPUT on its rear face; a recessed
# connector strip (about 88 wide) on the right, top to bottom: the process fiber's gland and bend restrictor (#363: a Lapp
# SKINTOP BS-M 16, below),
# INTERLOCK and RESET (M12-type), MODULATION INPUT (BNC-type), RS-232 (DE-9), ANALOG CONTROL (DA-15), two fuses
# (250 V / 10 A F), the IEC C14 inlet. No vents or fans on any face (water-cooled). The rear photo (xgwAAeSwaHBq7o62,
# taken nearly square to the block's face) puts the water INPUT and OUTPUT 52 and 69 % of the way across the block from
# the strip, INPUT nearer the strip, 90 mm up, and the 3 warning labels, the patent label and the type plate in a column
# at the block's strip-side third.
# #363 (child 1, recon/): the strip measured on a calibrated view of qrAAAeSwI8hq7o64 (recon/strip_pose.py): intrinsics
# from the front photo's vanishing points (f 787 px), the vertical vanishing point from 25 edges, and the pose from the
# D-subs' jackscrew standoffs (24.99 and 33.32 apart, D-sub standard; 0.30 px rms). Checked on its own: the strip's top
# and bottom edges land 266.3 apart on that plane (the cabinet table's 266). Heights and offsets along the strip
# (+ toward the chassis' +y) of each part's base, +-1.5 mm for the flat ones and +-5 mm for those standing 14-15 mm out:
# the gland 235.8 (+2.6), INTERLOCK and RESET 204.2 (-16.0, +13.1), BNC 173.0 (-15.3, under INTERLOCK), DE-9 148.6,
# DA-15 123.3 (both on the column), fuses 88 (-12.4, +7.3), C14 55.1 (+0.2). The column is 54 mm in from the chassis'
# side (y -170). The D-subs are rear-mounted: their shells and standoffs show through the strip, the flanges don't.
# Front panel (VysAAeSwqxRq7o61, front pose): 4 screws per row, symmetric about the panel's center, at y +-67.3 and
# +-193.9, z 9.4 and 251.5 (+-1.5); none on the sides. Its labels, marks and LEDs on the same pose, y from the screws'
# center (recon/front_labels.py, +-1.5): the warning stack is a laser triangle over three explanatory labels, each found
# by color out to its cream margin, 52-54 x 26-28 (IEC 60825-1's 52 x 26 size) at y 156-159, z 143, 116 and 89, the
# triangle's box 53 x 45 at z 179 (a 50 mm triangle); the printed YLR-400-SM 60 x 9.5 at (-158.6, 221.7) and the IPG
# LASER logo 47 x 9.5 at (166.4, 221.8); the LEDs at y +35.2 (left of center, as on L1b's own front; was -8, est.),
# z 185.2, 169.9 and 155.3, met 4 mm out (their lenses stand proud; at 2 mm out they move 1.2 mm).
YLR = dict(model="YLR-400-SM-EOS", pid="L1", panel_w=482.6, panel_h=265.9, panel_t=3.0, body_w=448.0, body_h=266.0,
           depth=497.0, block_d=110.0, block_w=358.0, strip_w=88.0, conn_y=-170.0, handle_d=10.0, handle_out=40.0,
           handle_z=(33.0, 233.0), mass_kg=50.0,
           strip_z=dict(fiber=235.8, m12=204.2, bnc=173.0, de9=148.6, da15=123.3, fuse=88.0, iec=55.1),
           strip_y=dict(fiber=2.6, interlock=-16.0, reset=13.1, bnc=-15.3, fuse=(-12.4, 7.3), iec=0.2),
           screws=dict(y=(-193.9, -67.3, 67.3, 193.9), z=(9.4, 251.5)),
           water=dict(INPUT=(52.0, 90.0), OUTPUT=(104.0, 90.0)), water_plate=None, gland=16, cable_d=5.7,
           leds=(35.2, (185.2, 169.9, 155.3)),
           # labels: (y, z, w, h) on the front panel's face, then on the rear block's face
           front_labels=((158.4, 178.6, 52.7, 44.5, "tri"), (158.5, 142.9, 54.1, 28.2), # laser triangle (its box), warnings
                         (157.4, 116.0, 52.0, 27.8), (156.2, 89.0, 52.3, 26.2),
                         (-158.6, 221.7, 59.6, 9.5), (166.4, 221.8, 47.2, 9.5)),      # YLR-400-SM, IPG LASER (printed)
           rear_labels=((-33, 199, 60, 24), (-33, 170, 60, 24), (-33, 143, 60, 24),   # 3 warnings
                        (-38, 91, 71, 36), (-38, 56, 75, 27)))                        # patent label, type plate

# L1b, the backup: IPG YLR-200-SM-EOS, eBay 257041174571 ("IPG FIBER LASER IPG - YLR-200-SM-EOS, Germany.", seller
# refurbished; 10 photos of this unit, read 2026-12-10). IPG's YLR-SM brochure gives the standard YLR-200 as 4RU, 40 kg,
# air or water cooled; this EOS unit is L1's 6U water-cooled chassis. Its rear photo (YEcAAeSwb5xoiRyl, square to the
# block) shows L1's connector strip item for item: one scale (3.06 px/mm) puts all seven, fiber gland to C14 inlet, at
# L1's heights within 10 px, and the DE-9's 30.81 flange agrees with it to 10 %; a 4U strip would need 4.6 px/mm. The
# rear block measures 365 wide against L1's 358. What differs: the water is a pair of bulkhead fittings on an 87 x 26
# dark plate, 52 mm up, OUTPUT nearer the strip, 49 and 64 % of the way across the block, under a WATER label (L1: 52 and
# 69 %, INPUT nearer the strip, 90 up); the rear labels sit nearer the strip; the fiber has the same yellow armored
# jacket as L1's (#363: drawn L1's measured Ø5.7; YEcAAeSwb5xoiRyl gives 5.5-7.2, its loops nearer the camera than the
# strip whose scale is known), and its gland, black and seen end-on there, is about 24 across: L1's BS-M 16 (21.9 across
# the hex's corners; a BS-M 20's are 28.9). Front (1HMAAeSw~wZoiRya, #363 recon/l1b_front.py): a homography from L1's
# measured screw pattern onto L1b's 8 screws fits them to 0.73 mm rms (0.97 max), so the 6U panel is L1's. On it: the
# LEDs at y +33.1, z 183.5, 168.8 and 154.2, met 4 mm out with the camera from two vanishing points (+-0.3 / +-1.6; L1's
# holes within 2.1); the printed YLR-200-SM 59.8 x 8.8 at (-157.7, 223.3) and IPG LASER 43.5 x 10 at (163.8, 221.2)
# (L1's marks within 1.6 and 2.6: one screen print); the warning stack 10 mm nearer the edge and 5-6 mm higher than
# L1's, its three 52 x 26 labels' black frames 51.7-52.2 x 24.8-25.2, each grown by the 1.36 cream margin, the
# triangle's box 50.1 x 43.1 (+-1.5; L1's 53 x 45). Type plate (GMwAAeSwI2poiRy~):
# YLR-200-SM-EOS, IPG Laser GmbH, June 2009, 1/N/PE 230 VAC, 10 A, 50/60 Hz. Mass not given (the brochure's 4RU YLR-200
# is 40 kg; 50 kg kept).
YLR_L1B = dict(YLR, model="YLR-200-SM-EOS", pid="L1b", water=dict(OUTPUT=(41.0, 52.0), INPUT=(96.0, 52.0)),
               water_plate=(87.0, 26.0), cable_d=5.7, leds=(33.1, (183.5, 168.8, 154.2)),
               front_labels=((167.6, 183.5, 50.1, 43.1, "tri"), (167.5, 148.4, 54.5, 27.5), (167.0, 121.5, 54.9, 27.7),
                             (167.0, 94.6, 54.7, 27.9), (-157.7, 223.3, 59.8, 8.8), (163.8, 221.2, 43.5, 10.0)),
               rear_labels=((-84, 208, 62, 24), (-84, 182, 62, 24), (-84, 155, 62, 24),
                            (-70, 62, 72, 27), (-70, 24, 72, 30), (68, 92, 24, 6)))
YLR_VARIANTS = {"L1": YLR, "L1b": YLR_L1B}

# The fiber's gland and bend restrictor (#363): Lapp SKINTOP BS-M, a polyamide gland with a bend-protection spiral, black
# (RAL 9005). Lapp's catalog p. 719 and its 2025 product information give per size the metric thread, the clamping range
# F, the wrench size SW, the overall length C and the thread length D. The other diameters and lengths are scaled from
# Lapp's drawing on the same page, by SW and C: a short hex collar, a neck, the hex cap nut, a 6-turn spiral and an end
# collar. Size from the silhouette fit in recon/ (gland_fit.py): on the strip's pose, the M16 outline scores IoU 0.916
# against the gland's SAM 2 mask, the M12 0.80, the M20 0.71; a free scale peaks at 0.95 of the M16 (IoU 0.931, within
# 0.03 for 0.90-1.00). The cable, Ø5.7, is inside the M16's 4-10 mm clamping range (2025 table).
BSM = {12: dict(art="53111700", sw=15.0, C=64.0, D=8.0, F=(3.5, 7.0)),
       16: dict(art="53111710", sw=19.0, C=86.0, D=8.0, F=(4.0, 10.0)),
       20: dict(art="53111720", sw=25.0, C=101.0, D=9.0, F=(6.0, 13.0))}
BSM_PROFILE = (("hex", 0.054), ("neck", 0.074), ("nut", 0.158), ("spiral", 0.608), ("collar", 0.106))  # of C - D


def skintop_bsm(size=16, turns=6):
    """Lapp SKINTOP BS-M size M<size> x 1.5. Local frame: the axis along +z; the panel's outer face on z = 0, the thread
    from z = -D to 0, the rest outward to z = C - D, where the cable leaves. Returns (solid, length out of the panel)."""
    B = BSM[size]
    sw, out_l = B["sw"], B["C"] - B["D"]
    rf = 1.077 * sw / 2                                                 # the hex's mean silhouette (AF..AC), as fitted
    parts = [_cyl(size / 2, (0, 0, -B["D"]), (0, 0, 1), B["D"])]       # the M x 1.5 thread, through the panel
    z = 0.0
    for name, frac in BSM_PROFILE:
        L = frac * out_l
        if name == "hex":
            parts.append(_hex(sw, (0, 0, z), (0, 0, 1), L))
        elif name == "neck":
            parts.append(_cyl(0.85 * rf, (0, 0, z), (0, 0, 1), L))
        elif name == "nut":                                             # the cap nut: hex, its outer end rounded off
            parts.append(_hex(sw, (0, 0, z), (0, 0, 1), 0.75 * L))
            parts.append(_cone(0.98 * rf, 0.85 * rf, (0, 0, z + 0.75 * L), (0, 0, 1), 0.25 * L))
        elif name == "spiral":                                          # the helix as rings on a core, tapering
            p = L / turns
            parts.append(_cyl(0.52 * rf, (0, 0, z), (0, 0, 1), L))
            for k in range(turns):
                ro = rf * (0.85 - 0.15 * (k + 0.5) / turns)
                parts.append(_cone(ro, 0.9 * ro, (0, 0, z + k * p), (0, 0, 1), 0.62 * p))
        else:
            parts.append(_cyl(0.65 * rf, (0, 0, z), (0, 0, 1), L))
        z += L
    return _fuse(parts), out_l


def ylr_sm_6u(variant="L1"):
    """Local frame: x = 0 at the front panel's front face, +x toward the rear; y = 0 on the centerline, +y toward the
    left side (seen from the front); z = 0 on the bottom. Returns dict(body, restrictor, keepout, labels, fiber_exit
    (point, direction) where the fiber leaves the restrictor). variant: "L1" (YLR-400-SM-EOS) or "L1b" (YLR-200-SM-EOS)."""
    Y = YLR_VARIANTS[variant]
    hw, ph = Y["panel_w"] / 2, Y["panel_h"]
    bw = Y["body_w"] / 2
    D = Y["depth"]
    xr = D + Y["block_d"]
    panel = _box(0.0, Y["panel_t"], -hw, hw, 0.0, ph)
    for sy in (-1, 1):                                                # rack slots, 2 per ear (6.6 x 10, est. pitch)
        for zc in (22.2, ph - 22.2):
            panel = panel.cut(_box(-1, Y["panel_t"] + 1, sy * (hw - 8.65) - 3.3, sy * (hw - 8.65) + 3.3, zc - 5, zc + 5))
    body = _box(Y["panel_t"], D, -bw, bw, 0.0, Y["body_h"])
    yb0 = bw - Y["block_w"]                                           # rear block: flush with +y (the left, front view)
    block = _box(D, xr, yb0, bw, 0.0, Y["body_h"])
    parts = [panel, body, block]
    for sy in (-1, 1):                                                # tube handles on the ears
        yh = sy * (hw - 8.65)
        z0, z1 = Y["handle_z"]
        r = Y["handle_d"] / 2
        xo = -Y["handle_out"] + r
        parts += [_cyl(r, (0, yh, z0), (-1, 0, 0), -xo), _cyl(r, (0, yh, z1), (-1, 0, 0), -xo),
                  _cyl(r, (xo, yh, z0), (0, 0, 1), z1 - z0),
                  cq.Solid.makeSphere(r, V(xo, yh, z0), V(0, 0, 1), -90, 90, 360),
                  cq.Solid.makeSphere(r, V(xo, yh, z1), V(0, 0, 1), -90, 90, 360)]
    yled, zleds = Y["leds"]
    for zl in zleds:                                                  # LASER READY, EMISSION, FAULT
        parts.append(_cyl(2.5, (0, yled, zl), (-1, 0, 0), 4.0))
    for yy in Y["screws"]["y"]:                                       # 8 panel screws, 4 per row (front photo)
        for zz in Y["screws"]["z"]:
            parts.append(_cyl(3.5, (0, yy, zz), (-1, 0, 0), 1.5))
    # rear connector strip (on the body's rear face x = D, outward +x), the column at y = conn_y
    cy, S, SY = Y["conn_y"], Y["strip_z"], Y["strip_y"]
    out, along_y = (1, 0, 0), (0, 1, 0)
    for yy in (cy + SY["interlock"], cy + SY["reset"]):               # INTERLOCK (-y), RESET (+y): M12 receptacles
        parts += [_box(D, D + 2, yy - 10, yy + 10, S["m12"] - 10, S["m12"] + 10),
                  _cyl(6.0, (D + 2, yy, S["m12"]), out, 12.0), _cyl(9.0, (D + 2, yy, S["m12"]), out, 5.0)]
    yb = cy + SY["bnc"]
    parts += [_hex(14.0, (D, yb, S["bnc"]), out, 3.0), _cyl(4.8, (D + 3, yb, S["bnc"]), out, 12.0)]  # MODULATION
    parts.append(_dsub_place(_dsub_local(9, flange=False), (D, cy, S["de9"]), out, along_y))         # RS-232
    parts.append(_dsub_place(_dsub_local(15, flange=False), (D, cy, S["da15"]), out, along_y))       # ANALOG CONTROL
    for dy in SY["fuse"]:
        parts.append(_cyl(6.5, (D, cy + dy, S["fuse"]), out, 15.0))                                  # fuse holders
    yi = cy + SY["iec"]
    parts += [_box(D, D + 3.0, yi - 25.0, yi + 25.0, S["iec"] - 11.0, S["iec"] + 11.0)]              # C14 flange
    xw = xr
    if Y["water_plate"]:                                              # L1b: both fittings on one plate
        pw, ph_ = Y["water_plate"]
        ys = [yy for yy, _ in Y["water"].values()]
        zw = list(Y["water"].values())[0][1]
        parts.append(_box(xr, xr + 5.0, sum(ys) / 2 - pw / 2, sum(ys) / 2 + pw / 2, zw - ph_ / 2, zw + ph_ / 2))
        xw = xr + 5.0
    for name, (yy, zz) in Y["water"].items():                         # water INPUT / OUTPUT on the block's rear face
        parts += [_hex(22.0, (xw, yy, zz), out, 8.0), _cyl(8.0, (xw + 8, yy, zz), out, 22.0),
                  _cyl(10.0, (xw + 30, yy, zz), out, 14.0)]
    shape = _fuse([parts[0], parts[1], parts[2]])
    shape = cq.Compound.makeCompound([shape] + parts[3:])
    # the fiber's gland and bend restrictor (#363): Lapp SKINTOP BS-M 16 (black), its thread through the strip's panel
    yg = cy + SY["fiber"]
    gland, out_l = skintop_bsm(Y["gland"])
    restrictor = _orient_z(gland, out).translate(V(D, yg, S["fiber"]))
    fiber_exit = ((D + out_l, yg, S["fiber"]), (1.0, 0.0, 0.0))
    # mating plugs and hose ends: what the rear needs clear behind the strip (all inside the rear block's 110)
    keep = [_round_plug((D + 2, yy, S["m12"]), out, 20.0, 55.0) for yy in (cy + SY["interlock"], cy + SY["reset"])]
    keep += [_round_plug((D + 3, yb, S["bnc"]), out, 15.0, 45.0),
             _backshell(9, (D + 1, cy, S["de9"]), out, along_y, 45.0),
             _backshell(15, (D + 1, cy, S["da15"]), out, along_y, 45.0),
             _box(D + 3, D + 63, yi - 17, yi + 17, S["iec"] - 13, S["iec"] + 13)]                     # C13 plug
    for name, (yy, zz) in Y["water"].items():
        keep.append(_cyl(8.0, (xw + 44, yy, zz), out, 60.0))                                          # hose ends
    keepout = cq.Compound.makeCompound(keep)
    labels = [(_tri_plate if lab[4:] == ("tri",) else _plate)((-0.3, lab[0], lab[1]), (-1, 0, 0), (0, 1, 0), *lab[2:4])
              for lab in Y["front_labels"]]
    labels += [_plate((xr, yy, zz), (1, 0, 0), (0, 1, 0), w, h) for yy, zz, w, h in Y["rear_labels"]]
    return dict(body=shape, restrictor=restrictor, keepout=keepout, labels=cq.Compound.makeCompound(labels),
                fiber_exit=fiber_exit, extent=(-Y["handle_out"], xw + 44.0, -hw, hw, 0.0, Y["body_h"]), spec=Y)


def _dsub_local(n, standoffs=True, flange=True):
    """D-sub receptacle in its own frame: long axis x, short axis y, outward z, the flange's back face on z = 0.
    flange=False (#363): mounted from behind the panel, as on the YLR's strip: the shell and the jackscrew standoffs
    (5 tall) stand on the panel's face at z = 0 and the flange is hidden behind it."""
    fw, sw, sp = {9: (30.81, 16.92, 24.99), 15: (39.14, 25.25, 33.32), 25: (53.04, 38.96, 47.04)}[n]
    z0 = 1.0 if flange else 0.0
    parts = [_box(-sw / 2, sw / 2, -4.2, 4.2, z0, z0 + 6.0)]
    if flange:
        parts.insert(0, _box(-fw / 2, fw / 2, -6.27, 6.27, 0, 1.0))
    if standoffs:
        parts += [_hex(4.8, (sx * sp / 2, 0, z0), (0, 0, 1), 5.0) for sx in (-1, 1)]
    return _fuse(parts)


# --------------------------------------------------------------------------------------------------
# 2. SCANLAB hurrySCAN 25 as delivered (L3, SN 28805, 2003): housing, holes and objective plate B (SCANLAB's drawing);
#    sockets, push-ins and labels B (the drawing, and two listing photos calibrated on the housing)
# --------------------------------------------------------------------------------------------------
# SCANLAB's hurrySCAN 25 sheet (06/2002, "preliminary") and its hurrySCAN 20/25 sheet (08/2003), both in the Wayback
# Machine (recon/hs25/sources.py), draw the beam-entrance side and the bottom with dimensions. Their vector paths read to
# 0.01 mm at the sheets' scale (0.66 pt per mm; every printed dimension checks to 0.05 mm):
# - the input axis 30.0 above the housing's bottom face (was 43.5, est.) and 29.88 from the objective axis; the
#   objective axis 57.15 from the entrance face (was 57.3) and 79.88 / 60.12 from the side faces (was 84.9 / 55.1);
# - entrance face: the beam entrance (M39 x 1 over a Ø35 H7 bore); 4 x M4 at +-25 by +-13 and 2 x 4H7 at +-25 round
#   it; 3 x M6 and 2 x 6H7 for a customer's flange; five Ø9 screw heads; the DB-25 over the DE-9 in a column 59.0 from
#   the beam entrance (y +29.12), centers 118.1 and 70.9 above the input axis (their jack screws are drawn);
# - bottom face: 6 x M6 and 4 x 6H7 (a second way to mount it), seven Ø9 screw heads, and a round objective plate R65
#   standing 4.6 proud of the face (cut flush with the +y and entrance faces), held by 4 screws on R60. The lens seats
#   on that plate, so ft_model.levels() puts the head's bottom face 4.6 above the lens's flange A.
# The seller's photos 06 and 08 of this unit (eBay 358291508540, read 2026-12-10), each calibrated on the housing's
# corners and the drawing's holes (06: f 2772 px, 2.3 px RMS; 08: f 2661 px, 1.3 px RMS; recon/hs25/README.md), place what
# the drawing leaves out, to about 1.5 mm: the push-ins 8.3 +- 2 from the entrance face on the top face (two brass
# bodies with push-in elbows, WATER, and a straight push-in, AIR, on the drawing's W, W, A at y +44.27, +13.62, -5.38);
# the socket names (DIGITAL_IN 25 x 6.5, POWER IN 22.6 x 6) 11 and 9.6 mm to +y of their sockets; on the -y face the
# SCANLAB type plate (55 x 49) and the SCAN check sticker (37 x 38).
HS25 = dict(disp=29.88, conn_y=-31.0, db25_z=148.1, de9_z=100.9, fit_x=8.3, fit_y=(-15.85, -46.5, -65.5),
            obj_plate=(65.0, 4.6), ring_screws=(37.5, 46.85))
# The WATER elbows' outlets point +x, over the head's top (#364's integration). Push-in elbows swivel on their bodies,
# so this is how they are installed, not a feature of the head: turned to +y, as first drawn, the second elbow's
# outlet faced the first elbow's body 4 mm away and no Ø6 tube could leave it at any bend radius.
HS25_ELBOW = (1.0, 0.0, 0.0)
# #407: how the housing is put together, which the sheets don't show. Photos 06 and 08, rectified onto the drawn -y, +y
# and top faces through the calibrated cameras (recon/hs25/frame.py, 26 profiles across the seams), show three bare
# aluminum plates and a satin stainless cover bent round the top and both sides between them: the entrance plate
# 20.1 +- 0.6 thick (to x -37.05), the bottom plate 10.6 +- 0.4 (to z 10.6) and the far-end plate 7.6 +- 1.1 (from
# x 142.15). Every seam is a dark line in the photos (drawn as a 0.6 x 0.6 groove); the cover's two bends along the top
# are about R 3 (photo 09, by eye). The push-ins stand in the entrance plate's top edge, the sockets in its face, the
# type plate and the SCAN check sticker on the cover's -y side. The type plate and the socket names are black with
# white print (photos 06, 07); the sticker is a silver hologram; the WATER push-ins are black elbows on brass bodies,
# the AIR one a straight push-in on a nickel hex (photos 07, 09). Was one solid in a near-black gray, which the unit
# isn't: its only black part is the objective.
HS25_FRAME = dict(entrance=20.1, bottom=10.6, far=7.6, seam=0.6, bend=3.0)


def hurryscan25_ports():
    """Where the mating halves go, in hurryscan25()'s frame: name -> (point, outward direction). The sockets' fronts
    (the D shells, 1 + 6 out of the entrance face, long axes along z), the WATER elbows' outlets and the AIR push-in's
    mouth (ft_electrical's cables, plugs and hoses start here)."""
    x0, y1 = -HS["obj_x"], HS["side_pos"]
    yc, xf, H = y1 + HS25["conn_y"], x0 + HS25["fit_x"], HS["H"]
    e = HS25_ELBOW
    w = [((xf + 20.0 * e[0], y1 + dy + 20.0 * e[1], H + 21.0), e) for dy in HS25["fit_y"][:2]]
    return dict(db25=((x0 - 7.0, yc, HS25["db25_z"]), (-1.0, 0.0, 0.0)),
                de9=((x0 - 7.0, yc, HS25["de9_z"]), (-1.0, 0.0, 0.0)),
                water_in=w[0], water_out=w[1], air=((xf, y1 + HS25["fit_y"][2], H + 22.0), (0.0, 0.0, 1.0)))
# entrance face, (b, c) from the input axis (b along +z, c along +y): ((b, c), (drill, depth)), from the drawing
HS25_ENTRANCE = ([((bb, cc), (3.3, 8.0)) for bb in (-13.0, 13.0) for cc in (-25.0, 25.0)]          # 4 x M4
                 + [((0.0, cc), (4.0, 8.0)) for cc in (-25.0, 25.0)]                                  # 2 x 4H7
                 + [((34.93, 57.15), (5.0, 12.0)), ((34.93, -38.1), (5.0, 12.0)),                     # 3 x M6
                    ((119.93, -38.1), (5.0, 12.0))]
                 + [((0.0, 57.15), (6.0, 10.0)), ((0.0, -38.1), (6.0, 10.0))])                        # 2 x 6H7
HS25_HEADS = ((52.62, 72.5), (53.12, 173.0), (-9.88, 72.5), (-61.38, 72.5), (-72.88, 173.0))   # Ø9 heads (y, z)
# bottom face (x, y), from the drawing's bottom view
HS25_BOTTOM = dict(m6=((36.0, -72.0), (-36.0, -72.0), (72.0, -36.0), (72.0, 36.0), (132.0, -36.0), (132.0, 36.0)),
                   h7=((21.0, -72.0), (-21.0, -72.0), (72.0, -21.0), (72.0, 21.0)),
                   heads=((145.0, -71.9), (77.3, -71.9), (-49.2, -71.9), (145.0, -9.9), (145.0, 52.1), (77.3, 52.1),
                          (-49.2, 52.1)))
# labels: ((center), (w, h)); on the -y face (x, z), on the entrance face (y, z); photos 06 and 08
HS25_LABELS = dict(type_plate=((-7.1, 110.7), (55.0, 49.2)), scan_check=((-15.5, 66.3), (37.0, 37.6)),
                   digital_in=((40.0, 147.2), (25.0, 6.5)), power_in=((38.7, 100.6), (22.6, 6.0)))


def hurryscan25():
    """Local frame as ft_vendor.scanlab_hurryscan25(): objective axis on z, the housing's bottom face on z = 0 (its round
    objective plate below, to z = -4.6: the lens seats there), the entrance face on x = -57.15, the input beam at
    y = -29.88, z = 30.0, traveling +x. HS25 conn_y and fit_y are offsets from the +y face (y = +60.12).
    Returns dict(body (the housing, one solid), frame (its three aluminum plates, with every drawn hole), cover (the
    satin stainless cover over the top and both sides; frame + cover = body), connectors, fittings (and by finish:
    fittings_brass, fittings_elbows, fittings_air), keepout (mating plugs and tubes), labels (and by finish:
    labels_black, label_check))."""
    L, H = HS["L"], HS["H"]
    x0, y0, y1 = -HS["obj_x"], -HS["side_neg"], HS["side_pos"]
    yi, zi = -HS25["disp"], HS["in_z"]
    body = cq.Workplane("XY").box(L, y1 - y0, H, centered=False).edges("|Z").fillet(3.0).val().translate(V(x0, y0, 0))
    R, tp = HS25["obj_plate"]
    disc = _cyl(R, (0, 0, -tp), (0, 0, 1), tp + 0.5).intersect(_box(x0 + 0.01, x0 + L, y0, y1 - 0.01, -tp - 1, 1.0))
    body = _fuse([body, disc])
    body = body.cut(_cyl(HS["bore"] / 2, (0, 0, -tp - 1), (0, 0, 1), 26.0 + tp))  # objective thread (M85 x 1)
    rx, ry = HS25["ring_screws"]
    for sx in (-1, 1):                                                            # the plate's 4 screws on R60
        for sy in (-1, 1):
            body = body.cut(_cyl(3.75, (sx * rx, sy * ry, -tp - 1), (0, 0, 1), 4.0))
            body = body.cut(_cyl(2.25, (sx * rx, sy * ry, -tp - 1), (0, 0, 1), tp + 7.0))
    body = body.cut(_cyl(19.5, (x0 - 1, yi, zi), (1, 0, 0), 9.0))                # beam entrance: M39 x 1, 8 deep,
    body = body.cut(_cyl(17.5, (x0 - 1, yi, zi), (1, 0, 0), 21.0))               # over Ø35 H7
    for (bb, cc), (d, dp) in HS25_ENTRANCE:
        body = body.cut(_cyl(d / 2, (x0 - 1, yi + cc, zi + bb), (1, 0, 0), dp + 1))
    for yy, zz in HS25_HEADS:                                                     # Ø9 heads, 0.5 mm recesses
        body = body.cut(_cyl(4.5, (x0 - 1, yy, zz), (1, 0, 0), 1.5))
    B = HS25_BOTTOM
    for (xx, yy), (r, dp) in ([(p, (2.5, 12.0)) for p in B["m6"]] + [(p, (3.0, 10.0)) for p in B["h7"]]
                              + [(p, (4.5, 0.5)) for p in B["heads"]]):
        body = body.cut(_cyl(r, (xx, yy, -1), (0, 0, 1), dp + 1))
    yc = y1 + HS25["conn_y"]
    out, along_z = (-1, 0, 0), (0, 0, 1)
    db25 = _dsub_place(_dsub_local(25), (x0, yc, HS25["db25_z"]), out, along_z)
    de9 = _dsub_place(_dsub_local(9), (x0, yc, HS25["de9_z"]), out, along_z)
    conns = cq.Compound.makeCompound([db25, de9])
    brass, elbows, air = [], [], []
    xf = x0 + HS25["fit_x"]
    for k, dy in enumerate(HS25["fit_y"]):
        yf = y1 + dy
        if k < 2:                                                                   # WATER: brass body + push-in elbow
            brass += [_cyl(6.0, (xf, yf, H), (0, 0, 1), 16.0)]
            elbows += [_cyl(6.5, (xf, yf, H + 16), (0, 0, 1), 10.0), _cyl(5.5, (xf, yf, H + 21), HS25_ELBOW, 20.0)]
        else:                                                                       # AIR: hex + straight push-in
            air += [_hex(12.0, (xf, yf, H), (0, 0, 1), 7.0), _cyl(6.0, (xf, yf, H + 7), (0, 0, 1), 15.0)]
    fittings = cq.Compound.makeCompound(brass + elbows + air)
    keep = [_backshell(25, (x0 - 7, yc, HS25["db25_z"]), out, along_z, 50.0),
            _backshell(9, (x0 - 7, yc, HS25["de9_z"]), out, along_z, 45.0)]
    pr = hurryscan25_ports()
    for k in ("water_in", "water_out", "air"):                                       # Ø6 tubes off the push-ins
        p, d = pr[k]
        keep.append(_cyl(3.0, p, d, 40.0))
    keepout = cq.Compound.makeCompound(keep)
    Lb = HS25_LABELS
    side = [_plate((x, y0, z), (0, -1, 0), (1, 0, 0), w, h) for (x, z), (w, h) in (Lb["type_plate"], Lb["scan_check"])]
    names = [_plate((x0, y, z), (-1, 0, 0), (0, 0, 1), w, h) for (y, z), (w, h) in (Lb["digital_in"], Lb["power_in"])]
    labels = cq.Compound.makeCompound(side + names)
    # #407: the housing as built (HS25_FRAME): the cover is the drawn outline between the plates, its two top edges bent
    # R 3, set back by the seam's groove where it meets a plate; the frame is the rest of the drawn solid
    Fr = HS25_FRAME
    xa, xb, zb, g = x0 + Fr["entrance"], x0 + L - Fr["far"], Fr["bottom"], Fr["seam"]
    skin = (cq.Workplane("XY").box(xb - xa - 2 * g, y1 - y0, H - zb - g, centered=False).edges("|X and >Z")
            .fillet(Fr["bend"]).val().translate(V(xa + g, y0, zb + g)))
    cover = _fuse([skin, _box(xa, xb, y0 + g, y1 - g, zb, H - g)]).intersect(body)      # the bore's top, and so on
    frame = body.cut(_box(xa, xb, y0 - 1, y1 + 1, zb, H + 1))
    body = _fuse([frame, cover])
    return dict(body=body, frame=frame, cover=cover, connectors=conns, fittings=fittings,
                fittings_brass=cq.Compound.makeCompound(brass), fittings_elbows=cq.Compound.makeCompound(elbows),
                fittings_air=cq.Compound.makeCompound(air), keepout=keepout, labels=labels,
                labels_black=cq.Compound.makeCompound([side[0]] + names), label_check=side[1])


# --------------------------------------------------------------------------------------------------
# 3. the unit's input stack (L3): base plate, focusing turret, 45 deg mirror block with the mirror's kinematic mount
#    on its chamfer, input plate and the rail it bolts to (grade B at the drawn face it bolts to; its bodies C, fitted
#    to calibrated listing photos, since no drawing of the stack is public)
# --------------------------------------------------------------------------------------------------
# Fitted to the seller's photos 06, 08 and 09, with the cameras calibrated on the housing (section 2), and laid out
# from photo 04's 4-up of the stack taken apart; recon/hs25/README.md has the method, each fit and its residuals. Photo
# 09 was first held out: the 06-and-08 fit predicted 10 of its features to 4.4 px RMS (about 1.5 mm), IoU 0.930.
# Stack coordinates: a out from the head's entrance face (-x), b along +z from the input axis, c along +y from it.
# - Block and plate: 12 dimensions (recon/hs25/stackfit3.py) fitted to 20 corners in 06, 08 and 09 and the 4 tapped
#   holes round the port in 08 (2.2 px sigma; 3.3, 2.6 and 1.9 px RMS per corner in 06, 08 and 09, the holes 1.0),
#   photo 09's camera fitted with them, tied to its housing corners. 1 sigma with cameras 06 and 08's share: block a
#   68.6 +- 0.5 to 151.3 +- 0.7, b -40.6 +- 0.9 to 42.5 +- 0.9, c -42.5 +- 1.4 to 43.2 +- 0.9 (82.6 x 83.1 x 85.8,
#   +-0.7 / 0.7 / 1.0); a 45 deg chamfer across its far, -z edge, legs 57.5 +- 0.6, carries the mount. A Ø44 boss under
#   it takes the turret's lens cell.
# - Input plate on the block's +z face: 7.3 +- 0.8 thick (its outer face at b 49.8 +- 0.6), c -38.7 +- 0.9 to
#   42.3 +- 1.0, from the head's face to a 152.3 +- 0.8. The port is on the input axis (the beam turns there) at a
#   110.4 +- 0.5, inside the 4 tapped holes for the collimator's flange, on a Ø70 circle on the a and c axes (+-0.5);
#   back-projected onto the face in photo 08 (recon/hs25/bp.py): the port's rim Ø48.7 +- 1.2 (0.6 mm RMS), 4
#   counterbored M4 into the block on a 48 x 50 rectangle round it, 3 counterbored M4 at a 14.8 into the rail, 30
#   apart about c 9.5.
# - The mirror is under the port (a 110.4), about 17 below the chamfer face, seen through the mount's oval window
#   (photos 04, 06): the chamfer face is not the mirror's plane.
# - Turret (its silhouettes in 06 and 08, a cylinder on the input axis): a sleeve Ø54 +- 1.1 from the base plate to a
#   27.5, a brass focus ring Ø55.5 to 34, a knurled lock ring Ø55 to 41.4 (heights +-2), the black lens cell Ø32
#   (photo 04) above it, into the block's boss.
# - Rail: on the entrance face's two M6 (b 34.93; c -38.1 and 57.15), from b 28.5 up to the plate (14 tall: its foot
#   clears the turret's Ø55.5 brass ring by 0.75; at b 26.4 it cut 136 mm3 into the turret), 30 +- 4 out from the
#   face (photo 08's picks give 33-36), its ends cut at 45 deg (photos 04, 06, 08). Base plate: under the
#   turret on the face's 4 x M4 and 2 x 4H7, 6 +- 2 thick (its outline is an estimate).
# - Mount: 6 thick, 74 x 82 with 45 deg corners, an oval window 44 x 20 over the mirror; 2 knurled thumbscrews (their
#   heads 18-19 off the chamfer), 4 spring screws and a pivot screw (+-3).
# clock_deg turns the stack about the input axis (90: the port faces +z, as delivered).
STACK = dict(clock_deg=90.0, base=(6.0, -29.0, 25.0, 40.0),
             turret=((6.0, 27.5, 54.0), (27.5, 34.0, 55.5), (34.0, 41.4, 55.0)), cell=(41.4, 71.5, 32.0),
             boss=(47.0, 44.0, 33.0), block=(68.6, 151.3, -40.6, 42.5, -42.5, 43.2), chamfer=57.5,
             plate=(7.3, -38.7, 42.3, 152.3), port=(110.4, 48.7), plate_screws=((85.9, 133.8), 24.9),
             mount=(6.0, 7.8, 81.8, -40.7, 41.5, 8.0), window=(44.0, 20.0), mirror=(38.0, 6.0),
             rail=(30.0, 28.5, -46.5, 65.5, 10.0))
# (up the chamfer from its bottom edge, c): the thumbscrews' heads triangulated in 06 and 08 (0.8-2.5 px), the spring
# and pivot screws back-projected in 06 at their heads' height, the 4th spring (hidden in 06) from photo 04, moved
# with the rest of the mount (recon/hs25/mount.py on the chamfer of stackfit3.py)
STACK_MOUNT_HW = dict(thumb=((68.8, 29.0), (70.1, -22.1)), spring=((70.2, 14.4), (56.7, 28.3), (30.7, 25.3), (64.7, -5.5)),
                      pivot=((17.6, 28.8),))
STACK_SIDE_HOLES = dict(c1=((142.3, 32.2), (94.4, -6.6), (79.3, -31.3), (79.2, 32.9)),   # (a, b): photo 08
                        c0=((79.2, -32.5), (113.9, 37.2)))                                # photo 06


def stack_axes(clock_deg=None):
    """Unit vectors of the stack in the head's frame: s (along the turret, away from the head: -x), u (from the
    turret axis to the input plate: the way the beam comes in from) and v = s x u."""
    c = math.radians(STACK["clock_deg"] if clock_deg is None else clock_deg)
    s = V(-1, 0, 0)
    u = V(0, math.cos(c), math.sin(c))
    return s, u, s.cross(u)


def input_stack(clock_deg=None):
    """Head's local frame (as hurryscan25()). Returns dict(base, turret, cell, block, mirror_glass, mount, plate, rail,
    port, port_holes, axes, mirror): port = (the point on the plate's outer face on the input axis, the beam's way in);
    port_holes: the plate's 4 tapped holes for the collimator's flange, as points on that face."""
    S = STACK
    s, u, v = stack_axes(clock_deg)
    o = V(-HS["obj_x"], -HS25["disp"], HS["in_z"])         # the input axis where it leaves the entrance face
    r2 = math.sqrt(2.0)

    def P(a, b, c):
        return o + s * a + u * b + v * c

    def T(a, b, c):
        q = P(a, b, c)
        return (q.x, q.y, q.z)

    def D(da, db, dc):
        q = s * da + u * db + v * dc
        return (q.x, q.y, q.z)

    def sbox(a0, a1, b0, b1, c0, c1):
        return place(_box(a0, a1, b0, b1, c0, c1), (o.x, o.y, o.z), s, u)

    def scyl(r, p, d, h):
        return _cyl(r, T(*p), D(*d), h)

    bt, bb0, bb1, bw = S["base"]
    base = sbox(0.0, bt, bb0, bb1, -bw, bw).cut(scyl(17.5, (-1, 0, 0), (1, 0, 0), bt + 2))
    for bb in (-13.0, 13.0):                              # onto the face's 4 x M4 (heads sunk) and 2 x 4H7
        for cc in (-25.0, 25.0):
            base = base.cut(scyl(2.25, (-1, bb, cc), (1, 0, 0), bt + 2)).cut(scyl(3.75, (bt - 4.2, bb, cc), (1, 0, 0), 5))
    for cc in (-25.0, 25.0):
        base = base.cut(scyl(2.0, (-1, 0, cc), (1, 0, 0), bt + 2))
    turret = _fuse([scyl(d / 2, (a0, 0, 0), (1, 0, 0), a1 - a0) for a0, a1, d in S["turret"]])
    turret = turret.cut(scyl(16.5, (-1, 0, 0), (1, 0, 0), 50.0))
    ca0, ca1, cd = S["cell"]
    cell = scyl(cd / 2, (ca0 - 8.0, 0, 0), (1, 0, 0), ca1 - ca0 + 8.0).cut(scyl(cd / 2 - 3, (ca0 - 9, 0, 0), (1, 0, 0),
                                                                                ca1 - ca0 + 10))
    a0, a1, b0, b1, c0, c1 = S["block"]
    ch = S["chamfer"]
    am, pdia = S["port"]
    prof = cq.Workplane("XY").polyline([(a0, b0), (a0, b1), (a1, b1), (a1, b0 + ch), (a1 - ch, b0)]).close()
    blk = place(prof.extrude(c1 - c0).val().translate(V(0, 0, c0)), (o.x, o.y, o.z), s, u)
    ba0, bd, bbore = S["boss"]
    blk = _fuse([blk, scyl(bd / 2, (ba0, 0, 0), (1, 0, 0), a0 - ba0 + 1.0)])
    blk = blk.cut(scyl(bbore / 2, (ba0 - 1, 0, 0), (1, 0, 0), a0 - ba0 + 4.0))              # the lens cell's seat
    blk = blk.cut(scyl(16.0, (ba0, 0, 0), (1, 0, 0), am - ba0))                            # the beam, mirror to turret
    blk = blk.cut(scyl(20.0, (am, b1 + 1, 0), (0, -1, 0), b1 + 1))                         # port to mirror
    n_ab = (1 / r2, -1 / r2, 0.0)                                                          # the chamfer's normal
    K = a1 - b0 - ch                                                                       # its plane: a - b = K
    blk = blk.cut(scyl(21.0, (am - 6 / r2, 6 / r2, 0), n_ab, (K - am) / r2 + 7.0))         # mirror pocket
    (pa0, pa1), pc = S["plate_screws"]
    for aa in (pa0, pa1):                                                                  # the plate's 4 screws
        for cc in (-pc, pc):
            blk = blk.cut(scyl(1.65, (aa, b1 + 1, cc), (0, -1, 0), 11.0))
    for side, cs, dc in (("c1", c1, -1.0), ("c0", c0, 1.0)):                               # tapped holes in the sides
        for aa, bb in STACK_SIDE_HOLES[side]:
            blk = blk.cut(scyl(1.65, (aa, bb, cs - dc), (0, 0, dc), 9.0))
    md, mth = S["mirror"]
    glass = scyl(md / 2, (am, 0, 0), n_ab, mth)                     # its face on the turn of the beam
    # the mount, in the chamfer's frame: x up the slope from its bottom edge, y along c, z out of the face
    t_ch, n_ch = (s + u).normalized(), (s - u).normalized()
    org = P(a1 - ch, b0, 0)
    mt, up0, up1, mc0, mc1, cr = S["mount"]
    wl, ww = S["window"]
    up_w = (am - (a1 - ch)) * r2 + (K - am) / 2 * r2                 # the mirror's center, seen along the normal
    kp = cq.Workplane("XY").polyline([(up0 + cr, mc0), (up1 - cr, mc0), (up1, mc0 + cr), (up1, mc1 - cr),
                                      (up1 - cr, mc1), (up0 + cr, mc1), (up0, mc1 - cr), (up0, mc0 + cr)]).close()
    kp = kp.extrude(mt).val().cut(cq.Workplane("XY").slot2D(wl, ww, 0).extrude(mt + 2).val().translate(V(up_w, 0, -1)))
    hw = []
    H_ = STACK_MOUNT_HW
    for up, cc in H_["thumb"]:                                        # knurled thumbscrews: M6 shank, Ø12 head
        hw += [_cyl(3.0, (up, cc, mt), (0, 0, 1), 9.0), _cyl(6.0, (up, cc, mt + 9.0), (0, 0, 1), 8.0)]
    for up, cc in H_["spring"]:                                       # spring screws: spring Ø8 x 5, head Ø7 x 4
        hw += [_cyl(4.0, (up, cc, mt), (0, 0, 1), 5.0), _cyl(3.5, (up, cc, mt + 5.0), (0, 0, 1), 4.0)]
    for up, cc in H_["pivot"]:
        hw += [_cyl(3.0, (up, cc, mt), (0, 0, 1), 3.0)]
    mount = place(cq.Compound.makeCompound([kp] + hw), (org.x, org.y, org.z), t_ch, v)
    tp_, pc0, pc1, pa_top = S["plate"]
    plate = sbox(0.0, pa_top, b1, b1 + tp_, pc0, pc1)
    plate = plate.cut(scyl(pdia / 2, (am, b1 - 1, 0), (0, 1, 0), tp_ + 2))               # the port
    holes = [(am + 35.0, 0.0), (am - 35.0, 0.0), (am, 35.0), (am, -35.0)]                 # M4 for the collimator
    for aa, cc in holes:
        plate = plate.cut(scyl(1.65, (aa, b1 - 1, cc), (0, 1, 0), tp_ + 2))
    for aa, cc in [(aa, cc) for aa in (pa0, pa1) for cc in (-pc, pc)] + [(14.8, cc) for cc in (-20.5, 9.5, 39.5)]:
        plate = plate.cut(scyl(2.25, (aa, b1 - 1, cc), (0, 1, 0), tp_ + 2))
        plate = plate.cut(scyl(3.75, (aa, b1 + tp_ - 4.0, cc), (0, 1, 0), 5.0))          # counterbores
    rh, rb0, rc0, rc1, re = S["rail"]
    rp = cq.Workplane("XY").polyline([(0, rc0), (rh - re, rc0), (rh, rc0 + re), (rh, rc1 - re), (rh - re, rc1),
                                      (0, rc1)]).close().extrude(b1 - rb0).val()          # (a, c), extruded to -b
    q = P(0, b1, 0)
    rail = place(rp, (q.x, q.y, q.z), s, v)
    for cc in (-38.1, 57.15):                                                              # 2 x M6 into the face
        rail = rail.cut(scyl(3.3, (-1, 34.93, cc), (1, 0, 0), rh + 2)).cut(scyl(5.5, (rh - 6.5, 34.93, cc), (1, 0, 0), 7))
    for cc in (-20.5, 9.5, 39.5):                                                          # 3 x M4 for the plate
        rail = rail.cut(scyl(1.65, (14.8, b1 + 1, cc), (0, -1, 0), 11.0))
    port_pt = P(am, b1 + tp_, 0)
    return dict(base=base, turret=turret, cell=cell, block=blk, mirror_glass=glass, mount=mount, plate=plate, rail=rail,
                port=((port_pt.x, port_pt.y, port_pt.z), (-u.x, -u.y, -u.z)),
                port_holes=[T(aa, b1 + tp_, cc) for aa, cc in holes], axes=(s, u, v), mirror=T(am, 0, 0))

# --------------------------------------------------------------------------------------------------
# 4. the IPG collimator affixed to the process fiber (grade C) and its adapter on the input plate (MK-22b)
# --------------------------------------------------------------------------------------------------
# IPG YLR-Series User Guide P21-010078 (Figure 8, "Fiber End with Collimator", read 2026-12-10): a stainless body in two
# diameters with a groove between, a threaded output end for the protective window's cap, the fiber leaving the back
# through a strain relief; no dimensions. Diameter scaled from the L1 listing's photo of this fiber's end lying on the
# chassis (VysAAeSwqxRq7o61, against the 482.6 mm panel at that depth): about 27 mm. Length in proportion to Figure 8.
# #363 (child 1, recon/front_*.py): the same photo calibrated from its three vanishing points (f 787 px, principal point
# (606, 459)) and posed on the panel's 265.9 mm edges; a cylinder fitted to the collimator's SAM 2 silhouette, lying on
# the top face, gives Ø27.4 and 106-113 long (IoU 0.87-0.88). The band is +2.1/-1.8: the mask's edge (+-1 px: 25.6-28.3)
# and the top face's height (266 flush with the panel, which the corner shows and the strip photo's 266.3 confirms; 258
# would make it Ø29.5). Ø27 stays: the measurement holds it, and MK-22b's bore (Ø27.1) is cut on arrival as before.
# IPG publishes no drawing of it (none in P21-010078, P21-010106 or any datasheet; their part layouts are in each unit's
# unpublished specification), so it stays C. The fiber is L1's measured Ø5.7.
COLL = dict(d1=27.0, l1=45.0, d2=25.0, l2=50.0, taper=13.0, d_tail=14.0, boot=(12.0, 8.0, 30.0), win_d=12.0,
            beam_d=5.0, fiber_d=5.7)


def ipg_collimator():
    """Local frame: the beam leaves along +z through the output face on z = 0; the body runs to -z. Returns (body,
    boot, tail point (where the fiber leaves the boot))."""
    C = COLL
    body = _fuse([_cyl(C["d1"] / 2, (0, 0, -C["l1"]), (0, 0, 1), C["l1"]),
                  _cyl(C["d2"] / 2, (0, 0, -C["l1"] - C["l2"]), (0, 0, 1), C["l2"]),
                  _cone(C["d_tail"] / 2, C["d2"] / 2, (0, 0, -C["l1"] - C["l2"] - C["taper"]), (0, 0, 1), C["taper"])])
    body = body.cut(_cyl(C["d1"] / 2 + 1, (0, 0, -C["l1"] - 1.0), (0, 0, 1), 2.0).cut(
        _cyl(C["d1"] / 2 - 0.8, (0, 0, -C["l1"] - 1.0), (0, 0, 1), 2.0)))                  # the groove
    body = body.cut(_cyl(C["win_d"] / 2 + 1.5, (0, 0, -6.0), (0, 0, 1), 7.0))              # window recess
    zb = -C["l1"] - C["l2"] - C["taper"]
    d0, d1, bl = C["boot"]
    boot = _cone(d1 / 2, d0 / 2, (0, 0, zb - bl), (0, 0, 1), bl)
    return body, boot, (0.0, 0.0, zb - bl)


ADAPTER = dict(flange=(84.0, 8.0, 4.0), sleeve=(35.0, 28.0), holes=35.0, lip=3.0, bore_over=0.03, saw=(1.5, 10.0),
               collar=(35.0, 57.0, 15.0))   # Dec 29 (PR 294): plain sleeve, one saw cut, a bought collar (shop/mk-22b)


def collimator_adapter():
    """MK-22b, redrawn Dec 29 (PR 294, shop/mk-22b/mk22b.py is the source): an 84 x 84 x 8 flange on the input plate's
    4 tapped holes round the port, on a Ø70 circle on the stack's a and c axes (#363, recon/hs25/bp.py, +-0.5), so it
    overhangs the plate's -c edge by 3.3 mm; a plain Ø35 sleeve 28 tall, bored to the collimator (the barrel + 0.03,
    +0.02/0; Ø27.03 on the photo's 27.0 until row L8 is measured) down to a 3 mm lip with the Ø18 beam hole through it;
    one straight saw cut across both walls in the plane y = 0, from the open end to 10 mm from the plate face (2 mm
    above the flange). A bought two-piece collar (collimator_collar()) closes the two fingers. Local frame as
    ipg_collimator(): the beam along +z, the flange's plate face on z = 0, the sleeve toward -z; local x along the
    stack's s (away from the head), y along v. Was a Ø42 sleeve with an M4 clamp boss and a slit (#364); fab/parts.py's
    mk22_adapter() draws this piece too since Dec 31 (from shop/mk-22b/)."""
    C, A = COLL, ADAPTER
    fw, ft, fr = A["flange"]
    sd, sh = A["sleeve"]
    fl = cq.Workplane("XY").box(fw, fw, ft).edges("|Z").fillet(fr).val().translate(V(0, 0, -ft / 2))
    sl = _cyl(sd / 2, (0, 0, -ft - sh), (0, 0, 1), sh + 0.01)
    a = _fuse([fl, sl])
    a = a.cut(_cyl((C["d1"] + A["bore_over"]) / 2, (0, 0, -ft - sh - 1.0), (0, 0, 1), ft + sh + 1.0 - A["lip"]))
    a = a.cut(_cyl(C["win_d"] / 2 + 3.0, (0, 0, -A["lip"] - 0.5), (0, 0, 1), A["lip"] + 1.5))   # beam hole Ø18
    w, z0 = A["saw"]
    a = a.cut(_box(-sd / 2 - 1.0, sd / 2 + 1.0, -w / 2, w / 2, -ft - sh - 1.0, -z0))          # the saw cut, both walls
    r = A["holes"]
    for hx, hy in ((r, 0.0), (-r, 0.0), (0.0, r), (0.0, -r)):                               # M4 clearance, on the
        a = a.cut(_cyl(2.25, (hx, hy, -9.0), (0, 0, 1), 10.0))                               # plate's Ø70, on its axes
    return a


def collimator_collar():
    """The bought collar on MK-22b's sleeve (Climax GM2C-35-B, read at Motion Dec 29: 35 bore, 57 OD, 15 wide, two M6),
    its top face flush with the sleeve's end; drawn as a plain ring with its 1 mm split on the saw cut (y = 0). Same
    local frame as collimator_adapter()."""
    A = ADAPTER
    b, od, w = A["collar"]
    z1 = -A["flange"][1] - A["sleeve"][1]
    ring = _cyl(od / 2, (0, 0, z1), (0, 0, 1), w).cut(_cyl(b / 2, (0, 0, z1 - 1.0), (0, 0, 1), w + 2.0))
    return ring.cut(_box(-od / 2 - 1.0, od / 2 + 1.0, -0.5, 0.5, z1 - 1.0, z1 + w + 1.0))


# --------------------------------------------------------------------------------------------------
# 5. LINOS F-Theta-Ronar 4401-288-000-20 (grade B: datasheet drawing)
# --------------------------------------------------------------------------------------------------
# Datasheet O-LM_DS-4401-288-000-20 (2021.12-V4, read 2026-11-27 and again 2026-12-10): overall 69.2; nose M85 x 1,
# 20.5 above flange A, stepping to about Ø80 at its tip, Ø70 clear aperture with a 45 deg chamfer; flange A's seat ring
# Ø89.5 / Ø83.6; a 45 deg cone from Ø89.5 out to the Ø118 body; knurled ring Ø119.8 x 14 at the bottom holding the
# protective glass 4401-288-005-01; FFL 344.8 - WD 296.2 = 48.6 below flange A; 1340 g.
LIN = dict(nose=20.5, thread_d=85.0, tip_d=80.0, tip_l=3.0, ap=70.0, seat=(89.5, 83.6), body_d=118.0, ring_d=119.8,
           ring_l=14.0, below=48.6, glass_t=3.0, ring_ap=104.0)


def linos_4401_288(glass=False):
    """Local frame: flange A (seats on the scan head's bottom face) on z = 0, the lens below; the nose above z = 0.
    glass=True (#407): also return the protective glass 4401-288-005-01 as its own solid, (lens, label, glass), and leave
    the aperture open through the barrel (it had a 1 mm disc of the barrel across it, where the glass sits)."""
    Ln = LIN
    cone_h = (Ln["body_d"] - Ln["seat"][0]) / 2                       # 45 deg: 14.25
    nose = _fuse([_cyl(Ln["thread_d"] / 2, (0, 0, 0), (0, 0, 1), Ln["nose"] - Ln["tip_l"]),
                  _cyl(Ln["tip_d"] / 2, (0, 0, Ln["nose"] - Ln["tip_l"]), (0, 0, 1), Ln["tip_l"])])
    cone = _cone(Ln["body_d"] / 2, Ln["seat"][0] / 2, (0, 0, -cone_h), (0, 0, 1), cone_h)
    zr = -Ln["below"] + Ln["ring_l"]
    body = _cyl(Ln["body_d"] / 2, (0, 0, zr), (0, 0, 1), -cone_h - zr)
    ring = _cyl(Ln["ring_d"] / 2, (0, 0, -Ln["below"]), (0, 0, 1), Ln["ring_l"])
    for k in range(36):                                               # knurl, drawn as 36 shallow flutes
        a = 2 * math.pi * k / 36
        ring = ring.cut(_cyl(1.0, (Ln["ring_d"] / 2 * math.cos(a), Ln["ring_d"] / 2 * math.sin(a), -Ln["below"] - 1),
                             (0, 0, 1), Ln["ring_l"] + 2))
    lens = _fuse([nose, cone, body, ring])
    lens = lens.cut(_cyl(Ln["ap"] / 2, (0, 0, -Ln["below"] + Ln["glass_t"]), (0, 0, 1), Ln["below"] + Ln["nose"]))
    lens = lens.cut(_cone(Ln["ap"] / 2, Ln["ap"] / 2 + 4.0, (0, 0, Ln["nose"] - 4.0), (0, 0, 1), 4.0001))   # 45 deg
    lens = lens.cut(_cyl(Ln["ring_ap"] / 2, (0, 0, -Ln["below"] - 1), (0, 0, 1), Ln["glass_t"] - 1.0 + 1))   # glass
    label = _plate((0, -Ln["body_d"] / 2, -24.0), (0, -1, 0), (1, 0, 0), 40, 9)
    if not glass:
        return lens, label
    z0 = -Ln["below"]                                 # #407: the glass in the ring's Ø104 seat, 1.5 thick (thickness est.)
    lens = lens.cut(_cyl(Ln["ap"] / 2, (0, 0, z0 + Ln["glass_t"] - 1.5), (0, 0, 1), 2.0))
    pg = _cyl(Ln["ring_ap"] / 2 - 0.1, (0, 0, z0 + 0.5), (0, 0, 1), Ln["glass_t"] - 1.0 - 0.5)
    return lens, label, pg


# --------------------------------------------------------------------------------------------------
# 6. EKSMA Optics 990-0820 water-cooled beam dump (grade A: the maker's CAD), its banjos (B) and its stand (MK-31)
# --------------------------------------------------------------------------------------------------
# The 990-0820 is Standa's 10BDWC01-2: both firms are in Vilnius, Standa's page carries EKSMA's description word for word
# (1 kW, 2 in. beams, 0.1-30 um, M6 on its back, 1.2 kg), and Standa's drawing has the same dimensions as EKSMA's.
# Standa publishes the dump's STEP (Autodesk Inventor 2014, 2017-01-13; fetch_sources.py standa_10bdwc_step), one
# shrink-wrapped solid, read 2026-12-10. lo_vendor_cad.py fetches it, measures it and compares this model with it
# (out/vendor_cad.md). What it gives:
#   body Ø80 x 140; the aperture Ø66.3 at the front face; inside, an 8 deg cone narrowing to r 16 at 18 above the back
#   face, and a central spike, also 8 deg, from that r 16 to its tip (rounded at r 0.1) 8.8 below the aperture's plane
#   (the drawing's two 16 deg cones): the beam meets the spike and the cone's wall, no face square to it;
#   back face: six M3 cap screws on a Ø50 circle at 30 + 60k deg from the barbs' line, their heads 11 deep in Ø6
#   counterbores; an M6 tapped 6.5 deep ("M6x6 deep") on the barbs' line, 25 from the axis opposite the second barb
#   (drawn at 90 deg to that line until 2026-12-10);
#   two brass barb fittings, on the axis and 30 off it: a Ø12 collar 6 long with 10 mm flats (4 long) facing along the
#   line, a Ø6.3 shank, a Ø7 barb ridge 20-22 below the back face and a 14 deg taper to Ø6 at 24 (164 overall), bored
#   Ø4. Each screws into an M8 x 1.25 port: the CAD draws the tapped hole at Ø6.647, the thread's minor diameter
#   (Inventor's convention; M8 x 1 would be 6.917), with a Ø10 x 1.5 counterbore round the fitting's Ø6.3 neck for its
#   seal (the white ring in EKSMA's photo).
# Left out: the water passages inside (a Ø74 gap behind the back plate, a Ø23 chamber on the axis, the bores between).
# Stood upright under the lens (aperture up), straight barbs and their hose bends would need about 55 mm under the back,
# so in S2 the maker's fittings come out and each port takes a banjo (dump_banjos(), below): 20 mm under the back,
# on a 28 mm stand (MK-31).
EKS = dict(d=80.0, L=140.0, ap=66.3, cone_deg=8.0, cone_r0=16.0, cone_z0=18.0, spike_tip=131.23,
           screws=(25.0, 6, 30.0, 3.0, 11.0), m6=(-25.0, 4.917, 6.5), barb=(0.0, 30.0),
           fit=dict(collar=(12.0, 6.0), flats=(10.0, 4.0), shank=6.3, ridge=(7.0, 20.0, 22.0), tip=(6.0, 24.0),
                    bore=4.0, cb=(10.0, 1.5), port="M8 x 1.25", port_minor=6.647),
           stand=(100.0, 6.0, 22.0))
# The 90 deg turn under each port (L9, grade B): a Parker 34982-8-4 DIN metric banjo for 1/4 in. hose on an M8 x 1.25
# banjo bolt. Parker catalog 4400, 82 Series, p. B-198 (fetch_sources.py parker_4400_82, read 2026-12-10): for the 8 mm
# bolt (R) and 1/4 in. hose, A = 36 from the bolt's axis to the barb's end and B = 16 to the barb's shoulder. The
# drawing is one for all sizes, so the eye (Ø14 x 8 wide, bored Ø8.2), the Ø7 neck, the shoulder's Ø9 collar and the
# barb (Ø8.4 ridges on a Ø6.6 core, bored Ø4) are estimates. It takes Push-Lok hose (801, 804, 821, 836), which at 1/4
# in. is Ø12.7 outside (Parker's Push-Lok catalog, p. 9; fetch_sources.py parker_pushlok, read 2026-12-10). The axis
# port's barb ends inside the dump's footprint (A = 36, the radius 40), so its hose runs under the back face and needs
# the barb's axis 6.35 + clearance below it: a 3 mm spacer ring (Ø14 x Ø8.2, est.) between two copper washers puts it at
# 9, the hose 2.65 under the face (on the eye alone it was at 5, the hose 1.35 into the dump). Both ports take the same
# stack. The bolt: Stafford Vehicle Components M8x1.25-SBBP, M8 x 1.25, 20 under the hex (s-v-c.co.uk, read 2026-12-10);
# Parker's own (AM-03, same page: hex 12) is M8 x 1. Its hex is taken as Parker's 12, its 6 mm head and Ø4 bores est.
# The copper washers are Parker's 853009-8 (same page), drawn 8 x 14 x 1 (DIN 7603 A, est.); the one on the dump's face
# covers its Ø10 seal recess. Stack under the back face: washer 1, spacer 3, washer 1, eye 8, washer 1, head 6 = 20 (S2
# leaves 28: the stand's plate 22 under the face, with a hole under each head). The bolt's tip reaches 6 above the face,
# 4.5 into the thread, short of the Ø74 gap at 7; that part, inside the port, isn't drawn (as for the maker's fittings).
BANJO = dict(A=36.0, B=16.0, eye=(14.0, 8.0, 8.2), neck=7.0, collar=(9.0, 2.0), barb=(8.4, 6.6, 4.5), bore=4.0,
             bolt=dict(L=20.0, hex=12.0, k=6.0, d=8.0, bore=4.0), washer=(14.0, 8.2, 1.0), spacer=(14.0, 8.2, 3.0),
             hose=(12.7, 48.0),                                           # Push-Lok 1/4 in.: OD, drawn to 48 from the axis
             dirs={0.0: (0, 1, 0), 30.0: (1, 0, 0)})                      # the barbs: the axis port's to +y, the other's to +x
# Push-Lok hose (801PLUS; 804, 821FR and 836 have the same OD), Parker's Push-Lok catalog p. 9 (fetch_sources.py
# parker_pushlok, read 2026-12-10): size -> (ID, OD, minimum bend radius). S2's lines: 1/4 in. from the banjos to a
# 1/4 x 3/8 reducer, 3/8 in. on to the tees, the flowmeter and the chiller.
PUSHLOK = {"-4": (6.4, 12.7, 65.0), "-6": (9.5, 15.9, 75.0)}


def _banjo_z():
    """The banjo stack's heights under the back face (eksma_990_0820()'s frame): the eye's top face, the eye's mid-plane
    (the barb's axis) and the underside of the bolt's head's seat (the last washer's underside)."""
    wt, st, w = BANJO["washer"][2], BANJO["spacer"][2], BANJO["eye"][1]
    z_eye = -(2 * wt + st)
    return z_eye, z_eye - w / 2, z_eye - w - wt


def eksma_fittings():
    """The dump's two straight barb fittings as the maker's CAD draws them (local frame as eksma_990_0820())."""
    F = EKS["fit"]
    out = []
    for bx in EKS["barb"]:
        c = _cyl(F["collar"][0] / 2, (bx, 0, -F["collar"][1]), (0, 0, 1), F["collar"][1])
        hf = F["flats"][0] / 2
        for xa, xb in ((bx + hf, bx + 8.0), (bx - 8.0, bx - hf)):                 # 10 mm flats, facing along x
            c = c.cut(_box(xa, xb, -7, 7, -F["collar"][1] - 0.1, -F["collar"][1] + F["flats"][1]))
        r_s = F["shank"] / 2
        parts = [c, _cyl(r_s, (bx, 0, 0), (0, 0, 1), F["cb"][1]),                  # neck in the seal counterbore
                 _cyl(r_s, (bx, 0, -F["ridge"][1]), (0, 0, 1), F["ridge"][1] - F["collar"][1]),
                 _cyl(F["ridge"][0] / 2, (bx, 0, -F["ridge"][2]), (0, 0, 1), F["ridge"][2] - F["ridge"][1]),
                 _cone(F["tip"][0] / 2, F["ridge"][0] / 2, (bx, 0, -F["tip"][1]), (0, 0, 1), F["tip"][1] - F["ridge"][2])]
        out.append(_fuse(parts).cut(_cyl(F["bore"] / 2, (bx, 0, -F["tip"][1] - 1), (0, 0, 1), F["tip"][1] + F["cb"][1] + 1)))
    return out


def dump_banjos():
    """The two banjos under the dump's ports (S2), local frame as eksma_990_0820(): for each port a copper washer on the
    back face, the 3 mm spacer, a washer, the Parker 34982-8-4 eye, a washer, the M8 x 1.25 bolt's head; the barb level,
    at the eye's mid-plane (z = -9), to +y from the axis port and +x from the other. Returns a list of solids."""
    Bj = BANJO
    od, w, bore = Bj["eye"]
    wo, wi, wt = Bj["washer"]
    so, si, st = Bj["spacer"]
    bt = Bj["bolt"]
    z_eye, zc, z_h = _banjo_z()                                            # the eye's top, its mid-plane, under the head
    ring = lambda ro, ri, bx, z0, t: _cyl(ro / 2, (bx, 0, z0), (0, 0, 1), t).cut(  # noqa: E731
        _cyl(ri / 2, (bx, 0, z0 - 1), (0, 0, 1), t + 2))
    out = []
    for bx in EKS["barb"]:
        dx, dy, _ = Bj["dirs"][bx]
        d = (dx, dy, 0)
        at = lambda s, z=zc: (bx + dx * s, dy * s, z)                      # noqa: E731  s mm out along the barb
        eye = _cyl(od / 2, (bx, 0, z_eye - w), (0, 0, 1), w)
        neck = _cyl(Bj["neck"] / 2, at(0.0), d, Bj["B"])
        collar = _cyl(Bj["collar"][0] / 2, at(Bj["B"]), d, Bj["collar"][1])
        s0, s1 = Bj["B"] + Bj["collar"][1], Bj["A"]
        rr, rc, pitch = Bj["barb"][0] / 2, Bj["barb"][1] / 2, Bj["barb"][2]
        n = max(1, round((s1 - s0) / pitch))
        hl = (s1 - s0) / n
        ridges = [_cone(rr, rc, at(s0 + k * hl), d, hl) for k in range(n)]           # each ridge's edge faces the eye
        banjo = _fuse([eye, neck, collar] + ridges)
        banjo = banjo.cut(_cyl(bore / 2, (bx, 0, z_eye - w - 1), (0, 0, 1), w + 2))  # the eye's bore
        banjo = banjo.cut(_cyl(Bj["bore"] / 2, at(0.0), d, s1 + 1.0))                  # the barb's bore, from the eye's
        seals = [ring(wo, wi, bx, z0, wt) for z0 in (-wt, z_eye, z_h)] + [ring(so, si, bx, -wt - st, st)]
        head = cq.Workplane("XY").polygon(6, bt["hex"] / math.cos(math.radians(30))).extrude(bt["k"]).val()
        head = head.translate(V(bx, 0, z_h - bt["k"]))
        shank = _cyl(bt["d"] / 2, (bx, 0, z_h), (0, 0, 1), -z_h + EKS["fit"]["cb"][1])   # to the seal recess's floor
        bolt = _fuse([head, shank])
        bolt = bolt.cut(_cyl(bt["bore"] / 2, (bx, 0, zc), (0, 0, 1), -zc + EKS["fit"]["cb"][1] + 1))  # axial bore
        bolt = bolt.cut(_cyl(bt["bore"] / 2, (bx - bt["d"], 0, zc), (1, 0, 0), 2 * bt["d"]))          # cross holes
        bolt = bolt.cut(_cyl(bt["bore"] / 2, (bx, -bt["d"], zc), (0, 1, 0), 2 * bt["d"]))
        out += [banjo, bolt] + seals
    return out


def banjo_hoses():
    """The 1/4 in. Push-Lok hose's end on each banjo's barb (S2), eksma_990_0820()'s frame: Ø12.7 from the barb's
    shoulder to 48 from the bolt's axis, past the dump's edge (40); ft_model draws each line on from banjo_tip()."""
    Bj = BANJO
    zc = _banjo_z()[1]
    s0 = Bj["B"] + Bj["collar"][1]
    return [_cyl(Bj["hose"][0] / 2, (bx + Bj["dirs"][bx][0] * s0, Bj["dirs"][bx][1] * s0, zc),
                 (Bj["dirs"][bx][0], Bj["dirs"][bx][1], 0), Bj["hose"][1] - s0) for bx in EKS["barb"]]


def banjo_tip(bx):
    """The barb's end of the banjo under port bx, in eksma_990_0820()'s frame (where the hose starts)."""
    dx, dy, _ = BANJO["dirs"][bx]
    return (bx + dx * BANJO["A"], dy * BANJO["A"], _banjo_z()[1])


def eksma_990_0820(elbows=True):
    """Local frame: the dump upright, its back face on z = 0, the aperture up at z = 140, the axis on z; the barbs on
    +x of the axis (0 and 30), the M6 at x = -25. elbows: the banjos in the ports (dump_banjos(), S2's 90 deg turn);
    else the maker's straight fittings. Returns dict(body, barbs)."""
    E = EKS
    t8 = math.tan(math.radians(E["cone_deg"]))
    body = _cyl(E["d"] / 2, (0, 0, 0), (0, 0, 1), E["L"])
    z0, r0 = E["cone_z0"], E["cone_r0"]
    h = E["L"] + 1.0 - z0
    cone = _cone(r0, r0 + h * t8, (0, 0, z0), (0, 0, 1), h)                       # the outer cone, past the face
    spike = _cone(r0 + t8, 0.0, (0, 0, z0 - 1.0), (0, 0, 1), r0 / t8 + 1.0).intersect(  # 8 deg to its apex (131.85),
        _cyl(r0 + 1, (0, 0, z0 - 1.0), (0, 0, 1), E["spike_tip"] - z0 + 1.0))          # cut at the rounded tip's top
    body = body.cut(cone.cut(spike))
    r_sc, n_sc, a0, r_cb, d_cb = E["screws"]
    for k in range(n_sc):                                                          # M3 heads 11 deep in Ø6
        a = math.radians(a0 + 360.0 / n_sc * k)
        body = body.cut(_cyl(r_cb, (r_sc * math.cos(a), r_sc * math.sin(a), -1), (0, 0, 1), d_cb + 1))
    mx, md, mdep = E["m6"]
    body = body.cut(_cyl(md / 2, (mx, 0, -1), (0, 0, 1), mdep + 1))                # M6 x 6.5, at its minor diameter
    for bx in E["barb"]:
        body = body.cut(_cyl(E["fit"]["cb"][0] / 2, (bx, 0, -1), (0, 0, 1), E["fit"]["cb"][1] + 1))   # seal counterbore
    if elbows:
        barbs = dump_banjos()
    else:
        barbs = eksma_fittings()
    return dict(body=body, barbs=cq.Compound.makeCompound(barbs))


def dump_stand():
    """MK-31: Ø100 x 6 plate on three Ø12 x 22 legs, the dump's M6 through it. Local frame as eksma_990_0820(): the
    plate's top face 22 under the dump's back face, which sits on the legs' ring at z = 0; the banjo bolts' heads 2
    above the plate, each over a Ø16 hole through it (8 clear of the deck)."""
    E = EKS
    d, t, hl = E["stand"]
    z0 = -(t + hl)                                                    # on the deck
    mx = E["m6"][0]
    plate = _cyl(d / 2, (0, 0, z0), (0, 0, 1), t)
    plate = plate.cut(_cyl(3.3, (mx, 0, z0 - 1), (0, 0, 1), t + 2))
    for bx in E["barb"]:                                              # under the banjo bolts' heads (hex 12)
        plate = plate.cut(_cyl(8.0, (bx, 0, z0 - 1), (0, 0, 1), t + 2))
    legs = [_cyl(6.0, (36 * math.cos(a), 36 * math.sin(a), z0 + t), (0, 0, 1), hl)       # between the banjos' barbs
            for a in (math.radians(45), math.radians(165), math.radians(285))]                # (+x and +y)
    spacer = _cyl(5.0, (mx, 0, z0 + t), (0, 0, 1), hl)                                        # M6 spacer
    return _fuse([plate] + legs + [spacer])


# --------------------------------------------------------------------------------------------------
# 7. the calorimetric power check (L9): flowmeter and two thermocouple tees in the dump's lines (grade B)
# --------------------------------------------------------------------------------------------------
# A 400 W beam warms 1.43 L/min of water by 4.0 K (400 / (4186 x 0.0239 kg/s)). A turbine flowmeter in the return line
# and a tee carrying a type-T probe in each line, outside the box: P = m_dot c_p (T_out - T_in).
# The calorimetric check's flowmeter (L9, grade B): Gems Sensors FT-110 TurboFlow 173931, 0.5-5 L/min, 6900 pulses per
# liter (58-575 Hz), +-3 % of reading, 5-24 VDC, NPN open collector (Gems's FT-110 sheet, page E-9, read 2026-12-10). Its
# drawing: a Nylon 12 body Ø17.0 x 55.0 with 3/8 in. NPT male ends; the sensor housing on top, 13.3 along the flow and
# 17 across, its top 22.0 above the body's underside; three spade terminals 5.0 apart reaching 30.0. In the return line
# on two Parker 126HBL-6-6 hose barbs, 3/8 in. hose to 3/8 FNPT (Parker catalog 3501E, Hose Barb Fittings, p. I11:
# hex 13/16 in., 1.69 in. long, the barb 0.97 in. of it, 0.415 in. OD), each screwed 10 mm onto the body's thread.
IN = 25.4
FLOW = dict(tube=(17.0, 55.0), housing=(13.3, 17.0, 22.0), term=(30.0, 5.0, 2.8, 0.8),
            barb=dict(hex=13 / 16 * IN, L=1.69 * IN, M=0.97 * IN, od=0.415 * IN, engage=10.0))
# The thermocouples (L9): Omega TC-T-NPT-U-72, type T, ungrounded, 1/4 NPT pipe-plug probes (Omega's TC-(*)-NPT sheet,
# page A-157, read 2026-12-10: a Ø6.4 tip 13 long beyond the thread, thread and 14 mm hex 19 long, a Ø9.6 body and the
# strain-relief spring 64 long, then the braided leads), each screwed straight into the branch of a Parker 2203P-4 brass
# tee, 1/4 FNPT all round (Parker catalog 3501E, Pipe Fittings, p. J7: 1.52 in. long, 0.76 in. from the run's axis to
# each end, a 0.441 in. flow bore; the body's 17 x 17 section is scaled off the same drawing, est.), with a Parker
# 125HBL-6-4 barb (3/8 in. hose to 1/4 MNPT; p. I10: hex 9/16 in., 1.72 in. long, the barb 0.97 in. of it, 0.415 in. OD)
# in each end of the run. 1/4 NPT goes in 8-10 mm (5.8 hand-tight, then 1.5-3 turns at 18 per inch), so the tip ends
# 21-23 mm below the branch face: 1.6-3.7 mm past the run's axis (19.3 down) and short of the bore's far wall (24.9).
# The 1/8 NPT probe (TC-T-1/8NPT-U-72, a Ø3.2 tip 13 long) fits no Parker tee: screwed 7.4 mm into the 1/8 tee
# (2203P-2: 13.5 to the axis, an 8.6 bore) its tip reaches 20.4 mm past the face and meets the bore's far wall at 17.8;
# through a 1/4 x 1/8 or 3/8 x 1/8 bushing (209P-4-2, 209P-6-2) in the 1/4 or 3/8 tee it stops 2.4 mm short of the bore.
TEE = dict(body=dict(L=1.52 * IN, M=0.76 * IN, D=0.441 * IN, h=16.9, w=17.5, depth=17.0, thread=13.7),
           barb=dict(hex=9 / 16 * IN, L=1.72 * IN, M=0.97 * IN, od=0.415 * IN, thread=12.7, engage=10.0),
           probe=dict(tip=(6.4, 13.0), hex=14.0, thr=19.0, hexh=6.4, engage=10.0, body=(9.6, 30.0), spring=(10.0, 34.0)))


def flowmeter():
    """Gems FT-110 173931 with its two Parker 126HBL-6-6 barbs. Local frame: flow along +x on the body's axis (z = 0),
    the body's center at the origin, the housing and terminals up (+z)."""
    d, L = FLOW["tube"]
    hl, hw, ht = FLOW["housing"]
    zt, dt, tw, tt = FLOW["term"]
    zb = -d / 2                                                       # the body's underside
    parts = [_cyl(d / 2, (-L / 2, 0, 0), (1, 0, 0), L),
             _box(-hl / 2, hl / 2, -hw / 2, hw / 2, 0.0, zb + ht)]
    for k in (-1, 0, 1):                                              # 3 spade terminals, across the flow
        parts.append(_box(-tt / 2, tt / 2, k * dt - tw / 2, k * dt + tw / 2, zb + ht, zb + zt))
    B = FLOW["barb"]
    for sx in (-1, 1):                                                # Parker 126HBL-6-6 on each end
        x0 = sx * (L / 2 - B["engage"])
        hexl = B["L"] - B["M"]
        parts.append(_hex(B["hex"], (x0, 0, 0), (sx, 0, 0), hexl))
        parts.append(_cyl(B["od"] / 2, (x0 + sx * hexl, 0, 0), (sx, 0, 0), B["M"]))
    return _fuse(parts)


def inline_bare(kind):
    """Half the length an inline part ("tee" or "flow") shows between its barbs along its run, from its center: the
    hose ends on each barb, up to its hex (ft_model cuts S2's lines there)."""
    if kind == "tee":
        T, B = TEE["body"], TEE["barb"]
        return T["L"] / 2 + (B["thread"] - B["engage"]) + (B["L"] - B["M"] - B["thread"])
    B = FLOW["barb"]
    return FLOW["tube"][1] / 2 - B["engage"] + (B["L"] - B["M"])


def tc_tee():
    """A thermocouple tee: Parker 2203P-4 with a Parker 125HBL-6-4 barb in each end of its run and the Omega
    TC-T-NPT-U-72 probe in its branch. Local frame: flow along x, the run's center at the origin, the branch and the
    probe straight up (+z). The threads, the tip and the bores are inside the body and not drawn."""
    T, B, Pr = TEE["body"], TEE["barb"], TEE["probe"]
    hl, h, w, dep = T["L"] / 2, T["h"], T["w"], T["depth"]
    parts = [_box(-hl, hl, -dep / 2, dep / 2, -h / 2, h / 2),                   # the run (extruded T-bar, cut to width)
             _box(-w / 2, w / 2, -dep / 2, dep / 2, 0.0, T["M"])]               # the branch, its face T["M"] up
    for sx in (-1, 1):                                                          # 125HBL-6-4 in each end
        x0 = sx * hl
        out = B["thread"] - B["engage"]                                         # thread left outside the body
        hexl = B["L"] - B["M"] - B["thread"]
        parts += [_cyl(T["thread"] / 2, (x0, 0, 0), (sx, 0, 0), out),
                  _hex(B["hex"], (x0 + sx * out, 0, 0), (sx, 0, 0), hexl),
                  _cyl(B["od"] / 2, (x0 + sx * (out + hexl), 0, 0), (sx, 0, 0), B["M"])]
    z = T["M"] + (Pr["thr"] - Pr["hexh"] - Pr["engage"])                        # the probe's hex underside
    parts += [_cyl(T["thread"] / 2, (0, 0, T["M"]), (0, 0, 1), z - T["M"]),
              _hex(Pr["hex"], (0, 0, z), (0, 0, 1), Pr["hexh"]),
              _cyl(Pr["body"][0] / 2, (0, 0, z + Pr["hexh"]), (0, 0, 1), Pr["body"][1]),
              _cyl(Pr["spring"][0] / 2, (0, 0, z + Pr["hexh"] + Pr["body"][1]), (0, 0, 1), Pr["spring"][1])]
    return _fuse(parts)



# --------------------------------------------------------------------------------------------------
# 8. the beam tube's interlock switch (S5): Omron D4NS-2CF, drawn but not placed (FIDELITY: where it goes is open)
# --------------------------------------------------------------------------------------------------
# Omron's D4NS datasheet, p. 6 (fetch_sources.py omron_d4ns, read 2026-12-10), 1-conduit models: 96 tall, the head
# 30.2 wide x 30.6 deep and 33.5 tall, 41 from its top to the mounting line; the body 31 x 30, 55 below that line;
# two mounting slots on the line, R 2.15, 20-22 apart, and two holes 22 apart 47 below, all through the body front
# to back; the key slots 4.4 under the head's top on its front, and 15.5 from the back on its top. The slots' size,
# the G1/2 conduit entry's place on the bottom (14.2 from the back) as a Ø21 x 12 bore, and the head cap are est.;
# the two Ø4 x 5 locating holes in the back and the cover's screws aren't drawn. Approx. 96 g (p. 4).
D4NS = dict(head=(30.2, 30.6, 33.5), top=41.0, body=(31.0, 30.0, 55.0), slots=(20.0, 22.0, 2.15), holes=(22.0, 47.0),
            key=(9.0, 3.0, 12.0, 4.4, 15.5), conduit=(21.0, 12.0, 14.2))


def d4ns_2cf():
    """Omron D4NS-2CF safety-door switch. Local frame: the back (mounting) face on y = 0, the front toward +y, the
    mounting line on z = 0, the head up (+z), centered on x = 0."""
    D = D4NS
    hw, hd, hh = D["head"]
    bw, bd, bl = D["body"]
    zt = D["top"]
    body = _box(-bw / 2, bw / 2, 0.0, bd, -bl, zt - hh)
    head = _box(-hw / 2, hw / 2, 0.0, hd, zt - hh, zt)
    sw = _fuse([body, head])
    kw, kt, kd, kz, ky = D["key"]
    sw = sw.cut(_box(-kw / 2, kw / 2, hd - kd, hd + 1, zt - kz - kt / 2, zt - kz + kt / 2))     # key slot, front
    sw = sw.cut(_box(-kw / 2, kw / 2, ky - kt / 2, ky + kt / 2, zt - kd, zt + 1))             # key slot, top
    s0, s1, r = D["slots"]
    for sx in (-1, 1):                                                       # the slots on the mounting line
        xa, xb = sorted((sx * s0 / 2, sx * s1 / 2))
        sl = _fuse([_cyl(r, (xa, -1, 0), (0, 1, 0), bd + 2), _cyl(r, (xb, -1, 0), (0, 1, 0), bd + 2),
                    _box(xa, xb, -1, bd + 1, -r, r)])
        sw = sw.cut(sl)
        sw = sw.cut(_cyl(r, (sx * D["holes"][0] / 2, -1, -D["holes"][1]), (0, 1, 0), bd + 2))  # the holes below
    cd, cl, cy = D["conduit"]
    return sw.cut(_cyl(cd / 2, (0, cy, -bl - 1), (0, 0, 1), cl + 1))                   # G1/2 entry (est.)


# --------------------------------------------------------------------------------------------------
# The process fiber's supports (#363 integration, child 1's hand-off 4). A gallows of 80/20 30-3030 square to the
# fiber's high run: a mast on the bench top beside the run (right of the laser chassis, inside the bench's back edge),
# a boom on its top along the run, and a drop from the boom's far end beside the riser. Cushioned loop clamps for
# 1/4 in. (MS21919WCH4 class, 6.35 bore over the Ø5.7 cable) hold the riser at 3 heights and the run at 2 points, each
# on a face's slot (M5 x 10 button head, 80/20 13115 T-nut). The spare fiber is wound slack on a reel on the mast's
# side: a 50 mm ring of 12 in. Sch 40 PVC pipe (OD 323.9: the coil's inside at R 162, IPG's slack limit 100) on a
# Ø380 x 3 5052 disc bolted to the mast. Frame (s, n, z): s along the run in plan from the riser's axis toward the
# head, n = z x s (to the run's right-back), z up; z = 0 at the world's.
FSUP = dict(n_face=5.0, e=12.0, clamp=dict(bore=6.35, ro=5.0, w=9.5, t=1.6, head=(9.5, 2.75)),
            s_mast=225.0, s_boom_end=440.0, z_drop=170.0, riser_clamps=(200.0, 450.0, 700.0),
            run_clamps=(165.0, 425.0), reel=dict(od=323.85, wall=10.31, L=50.0, disc=(380.0, 6.35), gap=0.5,
                                                  below_boom=5.0, screws=(-120.0, -50.0, 50.0, 120.0)), bundle_r=10.0,
            drop_tie=True)
# #409 (ft_mast.py): with the mast's top held, the drop hung free from one bracket (12-14 Hz) and then the 3 mm disc
# flapped on its mount (21.5 Hz); a 30-3030 tie from the drop's foot to the mast closes the frame, and the disc is
# 1/4 in. on four M6 button heads into T-nuts in the mast's slot (z +-50 and +-120 from its center, inside the ring)


def loop_clamp():
    """A cushioned loop clamp in its own frame: the loop's axis along z through the origin, the mounting face the
    plane y = ro (the loop's outer surface touches it), the tab on that face along +x to the hole at x = e, the button
    head on the tab (est. from AS21919's form: 9.5 band, 1.6 tab)."""
    c = FSUP["clamp"]
    ro, w, t = c["ro"], c["w"], c["t"]
    e = FSUP["e"]
    ring = _cyl(ro, (0, 0, -w / 2), (0, 0, 1), w).cut(_cyl(c["bore"] / 2, (0, 0, -w / 2 - 1), (0, 0, 1), w + 2))
    tab = _box(0.0, e + 6.0, ro - t, ro, -w / 2, w / 2)
    tab = tab.cut(_cyl(2.6, (e, ro - t - 1, 0), (0, 1, 0), t + 2))
    hd, hh = c["head"]
    head = _cyl(hd / 2, (e, ro - t, 0), (0, -1, 0), hh)
    return _fuse([ring, tab, head])


def fiber_supports(origin, u, z_bench, z_run, cable_d):
    """The supports in the world: origin = the riser's axis in plan (x, y), u = the run's direction in plan, z_run =
    the run's centerline height. Returns ({name: shape}, info)."""
    if str(CAD / "vendor" / "enclosure-frame") not in sys.path:
        sys.path.insert(0, str(CAD / "vendor" / "enclosure-frame"))
    import ef_tslot as T  # noqa: PLC0415
    f = FSUP
    u = V(u[0], u[1], 0.0).normalized()
    n = V(-u.y, u.x, 0.0)
    O = (origin[0], origin[1], 0.0)
    pl = lambda s: place(s, O, u.toTuple(), n.toTuple())   # noqa: E731
    nm = f["n_face"] + 15.0                               # the members' center line, 5 off the fiber's axis
    zb_bot = z_run + f["e"] - 15.0                        # the boom's bottom face: its -n slot at the clamps' holes
    sm, sd = f["s_mast"], f["e"]                          # the mast's and the drop's centers along s
    mast = T.profile(30, (sm, nm, z_bench), "z", zb_bot - z_bench)
    boom = T.profile(30, (sd - 15.0, nm, zb_bot + 15.0), "x", f["s_boom_end"] - (sd - 15.0))
    drop = T.profile(30, (sd, nm, f["z_drop"]), "z", zb_bot - f["z_drop"])
    members = [mast, boom, drop]
    br, scr, nut = [], [], []
    if f.get("drop_tie"):                                 # #409: the drop's foot tied to the mast (one bracket an end)
        zt_ = f["z_drop"] + 15.0
        members.append(T.profile(30, (sd + 15.0, nm, zt_), "x", sm - sd - 30.0))
        for o, uu in (((sd + 15.0, nm, zt_ + 15.0), (1, 0, 0)), ((sm - 15.0, nm, zt_ + 15.0), (-1, 0, 0))):
            b, s_, n_ = T.bracket(o, uu, (0, 0, 1), "30-4302")
            br.append(b)
            scr += list(s_)
            nut += list(n_)
    for o, uu, vv, legs in (((sm + 15.0, nm, z_bench), (1, 0, 0), (0, 0, 1), (1,)),     # the mast's feet (wood
                            ((sm, nm + 15.0, z_bench), (0, 1, 0), (0, 0, 1), (1,)),     # screws in the bench)
                            ((sm + 15.0, nm, zb_bot), (1, 0, 0), (0, 0, -1), (0, 1)),   # the mast to the boom
                            ((sm - 15.0, nm, zb_bot), (-1, 0, 0), (0, 0, -1), (0, 1)),
                            ((sd + 15.0, nm, zb_bot), (1, 0, 0), (0, 0, -1), (0, 1))):  # the drop to the boom
        b, s_, n_ = T.bracket(o, uu, vv, "30-4302")
        br.append(b)
        scr += [s_[i] for i in legs]
        nut += [n_[i] for i in legs]
    lc = loop_clamp()
    clamps = []
    for z in f["riser_clamps"]:                           # loop axis z, face +n (the drop's -n face), tab along +s
        clamps.append(place(lc, (0.0, 0.0, z), (1, 0, 0), (0, 1, 0)))
    for s in f["run_clamps"]:                             # loop axis along s, face +n (the boom's -n face), tab up
        clamps.append(place(lc, (s, 0.0, z_run), (0, 0, 1), (0, 1, 0)))
    r = f["reel"]
    dd, dt = r["disc"]
    zc = zb_bot - r["below_boom"] - dd / 2
    n0 = nm + 15.0 + r["gap"]                             # the disc on the mast's +n face
    disc = _cyl(dd / 2, (sm, n0, zc), (0, 1, 0), dt)
    ring = _cyl(r["od"] / 2, (sm, n0 + dt, zc), (0, 1, 0), r["L"]).cut(
        _cyl(r["od"] / 2 - r["wall"], (sm, n0 + dt - 1, zc), (0, 1, 0), r["L"] + 2))
    Rc = r["od"] / 2 + f["bundle_r"] + 0.5                # 0.5 off the ring
    nc = n0 + dt + f["bundle_r"] + 1.0
    coil = cq.Solid.makeTorus(Rc, f["bundle_r"], V(sm, nc, zc), V(0, 1, 0))
    for dz in r.get("screws", ()):                       # #409: the disc's four M6 button heads (heads on the ring side)
        scr.append(_cyl(5.0, (sm, n0 + dt, zc + dz), (0, 1, 0), 3.3).fuse(_cyl(3.0, (sm, n0 - 8.0, zc + dz), (0, 1, 0), 8.0 + dt)))
    out = {"frame": pl(_fuse(members)), "brackets": pl(cq.Compound.makeCompound(br)),
           "screws": pl(cq.Compound.makeCompound(scr)), "nuts": pl(cq.Compound.makeCompound(nut)),
           "clamps": pl(cq.Compound.makeCompound(clamps)), "reel": pl(_fuse([disc, ring])), "coil": pl(coil)}
    w = lambda s, nn, z: tuple(round(v, 1) for v in (V(*O) + u * s + n * nn + V(0, 0, z)).toTuple())   # noqa: E731
    info = dict(mast_at=w(sm, nm, z_bench), mast_len=round(zb_bot - z_bench, 1),
                boom_len=round(f["s_boom_end"] - sd + 15.0, 1), drop_len=round(zb_bot - f["z_drop"], 1),
                clamps_riser_z=list(f["riser_clamps"]), clamps_run_s=list(f["run_clamps"]),
                coil=dict(center=w(sm, nc, zc), R=round(Rc, 1), bundle_r=f["bundle_r"], axis=[round(v, 4) for v in
                                                                                             n.toTuple()]),
                profile_mm=round((zb_bot - z_bench) + (f["s_boom_end"] - sd + 15.0) + (zb_bot - f["z_drop"]), 1))
    return out, info

# --------------------------------------------------------------------------------------------------
BUILDERS = {
    "ylr_sm_6u": lambda: ylr_sm_6u()["body"],
    "ylr_restrictor": lambda: ylr_sm_6u()["restrictor"],
    "ylr_sm_6u_l1b": lambda: ylr_sm_6u("L1b")["body"],
    "hurryscan25": lambda: hurryscan25()["body"],
    "hurryscan25_connectors": lambda: hurryscan25()["connectors"],
    "input_stack": lambda: cq.Compound.makeCompound([v for k, v in input_stack().items()
                                                     if k in ("base", "turret", "cell", "block", "mirror_glass",
                                                              "mount", "plate", "rail")]),
    "ipg_collimator": lambda: ipg_collimator()[0],
    "collimator_adapter": collimator_adapter,
    "collimator_collar": collimator_collar,
    "linos_4401_288": lambda: linos_4401_288()[0],
    "eksma_990_0820": lambda: eksma_990_0820()["body"],
    "eksma_fittings": lambda: cq.Compound.makeCompound(eksma_fittings()),
    "dump_banjos": lambda: cq.Compound.makeCompound(dump_banjos()),
    "dump_stand": dump_stand,
    "flowmeter": flowmeter,
    "tc_tee": tc_tee,
    "d4ns_2cf": d4ns_2cf,
}


def extents():
    res = {}
    for k, fn in BUILDERS.items():
        s = fn()
        bb = s.BoundingBox()
        res[k] = dict(ext=[round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)],
                      bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                      volume_cm3=round(s.Volume() / 1000.0, 1), valid=bool(s.isValid()))
        print(k, json.dumps(res[k]), flush=True)
    return res


if __name__ == "__main__":
    r = extents()
    if len(sys.argv) > 1 and sys.argv[1] == "step":
        OUT.mkdir(exist_ok=True)
        for k, fn in BUILDERS.items():
            cq.exporters.export(cq.Workplane().add(fn()), str(OUT / f"lo-{k}.step"))
        (OUT / "extents.json").write_text(json.dumps(r, indent=1))
