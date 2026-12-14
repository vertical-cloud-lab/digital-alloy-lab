"""Relativity Space Aeon 1 (Terran 1 first stage): printed GRCop-42 regeneratively cooled thrust chamber with its
injector head, up to the joint flange where the nozzle's exit skirt starts. Reconstruction for issue 430, upgraded
to grade C: the outer profile is scaled from Relativity's hot-fire photo (S9), whose exit rim is sized from the
nine exit covers on Terran 1's 2.28 m stage in Relativity's aft-end photo (S8). Every number is a Dim with its
source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

# ---- regen-chamber helpers (pasted into each wave-2A build.py; _lib/refpart.py is shared and not edited) ----
def contour(Rc, Rt, Lc, thc, R1, R2, Rd, Re, thd=None, bell=None, n_arc=4):
    """(z, r) points of the hot-gas wall, z = 0 at the injector face: cylinder of radius Rc to z = Lc, an arc of
    radius R1 into a cone at half angle thc (deg), throat arcs of radius R2 (upstream) and Rd (downstream), then a
    cone at thd (deg) or a quadratic-Bezier bell, bell = (theta_n, theta_e, Ln), out to radius Re.
    Returns (points, z_throat)."""
    t = math.radians(thc)
    pts = [(0.0, Rc), (Lc, Rc)]
    for i in range(1, n_arc + 1):
        f = t * i / n_arc
        pts.append((Lc + R1 * math.sin(f), Rc - R1 * (1 - math.cos(f))))
    z1, r1 = pts[-1]
    r2 = Rt + R2 * (1 - math.cos(t))
    z2 = z1 + (r1 - r2) / math.tan(t)
    zt = z2 + R2 * math.sin(t)
    for i in range(0, n_arc + 1):
        f = t * (1 - i / n_arc)
        pts.append((zt - R2 * math.sin(f), Rt + R2 * (1 - math.cos(f))))
    tn = math.radians(bell[0] if bell else thd)
    for i in range(1, n_arc + 1):
        f = tn * i / n_arc
        pts.append((zt + Rd * math.sin(f), Rt + Rd * (1 - math.cos(f))))
    zn, rn = pts[-1]
    if bell:
        te, Ln = math.radians(bell[1]), bell[2]
        ze = zt + Ln
        m1, m2 = math.tan(tn), math.tan(te)
        zq = (Re - rn + m1 * zn - m2 * ze) / (m1 - m2)
        rq = rn + m1 * (zq - zn)
        for i in range(1, 7):
            s = i / 6
            pts.append(((1 - s) ** 2 * zn + 2 * (1 - s) * s * zq + s ** 2 * ze,
                        (1 - s) ** 2 * rn + 2 * (1 - s) * s * rq + s ** 2 * Re))
    else:
        pts.append((zn + (Re - rn) / math.tan(tn), Re))
    return pts, zt


def r_at(pts, z):
    for (za, ra), (zb, rb) in zip(pts, pts[1:]):
        if za <= z <= zb and zb > za:
            return ra + (rb - ra) * (z - za) / (zb - za)
    return pts[0][1] if z < pts[0][0] else pts[-1][1]


def clip(pts, z0, z1):
    """The part of a (z, r) polyline between z0 and z1, with interpolated end points."""
    inner = [p for p in pts if z0 < p[0] < z1]
    return [(z0, r_at(pts, z0))] + inner + [(z1, r_at(pts, z1))]


def offset(pts, d):
    """Offset a (z, r) wall polyline outward by a normal distance d (r + d / cos(local slope)); z is kept."""
    out = []
    n = len(pts)
    for i, (z, r) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        dz, dr = b[0] - a[0], b[1] - a[1]
        c = abs(dz) / math.hypot(dz, dr) if (dz or dr) else 1.0
        out.append((z, r + d / max(c, 0.6)))
    return out


def band(inner, outer, angle=360.0, start=0.0):
    """Solid of revolution about Z between an inner and an outer (z, r) polyline."""
    loop = [(r, z) for z, r in inner] + [(r, z) for z, r in reversed(outer)]
    s = cq.Workplane("XZ").polyline(loop).close().revolve(angle, (0, 0, 0), (0, 1, 0)).val()
    if start:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), start)
    return s


def ring(z0, z1, ri, ro):
    """Annular ring (or annular cavity tool) from z0 to z1 between radii ri and ro."""
    return cq.Workplane("XY").workplane(offset=z0).circle(ro).circle(ri).extrude(z1 - z0).val()


def shell(wall, z0, z1, d0, d1):
    """Contour-following shell between normal offsets d0 and d1 of the wall, from z0 to z1 (bosses, manifolds)."""
    seg = clip(wall, z0, z1)
    return band(offset(seg, d0), offset(seg, d1))


def channels(wall, z0, z1, hw, hc, width, r_ref, n, phase=0.0):
    """n axial coolant channels following the wall between z0 and z1: hot wall hw, height hc, constant angular
    width set so the channel is `width` wide at radius r_ref (so it narrows toward the throat)."""
    seg = clip(wall, z0, z1)
    a, b = offset(seg, hw), offset(seg, hw + hc)
    ang = math.degrees(width / r_ref)
    one = band(a, b, ang, -ang / 2)
    return [one.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), phase + k * 360.0 / n) for k in range(n)]


def bolt_holes(z0, z1, rbc, dh, n, phase=0.0):
    out = []
    for k in range(n):
        a = math.radians(phase + k * 360.0 / n)
        out.append(cq.Solid.makeCylinder(dh / 2, z1 - z0, cq.Vector(rbc * math.cos(a), rbc * math.sin(a), z0)))
    return out


def radial_port(z, ang_deg, r0, length, od, bore):
    """A radial boss (solid) and its bore (tool) at height z and angle ang_deg, from radius r0 outward."""
    a = math.radians(ang_deg)
    dv = cq.Vector(math.cos(a), math.sin(a), 0)
    base = cq.Vector(r0 * math.cos(a), r0 * math.sin(a), z)
    boss = cq.Solid.makeCylinder(od / 2, length, base, dv)
    tool = cq.Solid.makeCylinder(bore / 2, length + 4, base + dv * 0.5, dv)  # starts inside the manifold cavity
    return boss, tool


def chamber_volume(wall, zt):
    v = 0.0
    for (za, ra), (zb, rb) in zip(wall, wall[1:]):
        if zb <= zt + 1e-9:
            v += math.pi / 3 * (zb - za) * (ra * ra + ra * rb + rb * rb)
    return v


def lcyl_for_lstar(Lstar, Rc, Rt, args, bell=None, thd=None):
    """Barrel length that gives a target L* (mm), by bisection on the contour."""
    lo, hi = 0.0, 3000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        w, zt = contour(Rc, Rt, mid, *args, thd=thd, bell=bell)
        if chamber_volume(w, zt) / (math.pi * Rt * Rt) < Lstar:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def regen_chamber(wall, hw, hc, ow, n_ch, ch_w, ch_z0, ch_z1, manifolds, flanges, ports=(), extra_adds=(),
                  extra_tools=()):
    """Channel-wall chamber: wall band (hot wall + channel + outer wall) along the whole contour, manifold bosses
    with annular cavities (manifolds = [(z_center, width, height)]), flanges = [(z0, z1, r_in, r_out, n_bolts,
    hole_d, bolt_circle_r)], radial ports = [(z, angle, length, od, bore)] reaching into a manifold, and axial
    channels from ch_z0 to ch_z1. Returns the solid."""
    t_all = hw + hc + ow
    body = band(wall, offset(wall, t_all))
    adds, tools = list(extra_adds), list(extra_tools)
    for zc, mw, mh in manifolds:
        adds.append(shell(wall, zc - mw / 2 - 2.5, zc + mw / 2 + 2.5, 0.5, hw + mh + ow))
        tools.append(shell(wall, zc - mw / 2, zc + mw / 2, hw + 0.25, hw + mh))
    for z0, z1, ri, ro, nb, dh, rbc in flanges:
        adds.append(ring(z0, z1, ri, ro))
        if nb:
            tools += bolt_holes(z0 - 1, z1 + 1, rbc, dh, nb)
    for z, ang, length, od, bore in ports:
        r0 = r_at(wall, z) + hw + 0.5
        boss, tool = radial_port(z, ang, r0, length, od, bore)
        adds.append(boss)
        tools.append(tool)
    body = body.fuse(*adds).clean()
    tools += channels(wall, ch_z0, ch_z1, hw, hc, ch_w, r_at(wall, ch_z0) + hw + hc / 2, n_ch)
    return body.cut(*tools)
# ---- end of helpers ----


S = [
    Source("S1", "NASA Spinoff: Relativity Space Aeon 1 (3D-printed rocket engines built with a NASA copper alloy)",
           "NASA", "2024-01-29", "https://spinoff.nasa.gov/node/11488", "US-gov text (images credited to Relativity "
           "Space, not reused)", "powder bed fusion; GRCop-42 developed with NASA MSFC under Space Act Agreements; "
           "hot fire on Stennis E4A; nine Aeon 1 on stage 1"),
    Source("S6", "Terran 1", "Wikipedia (citing Relativity and CNBC)", "2026", "https://en.wikipedia.org/wiki/Terran_1",
           "CC BY-SA (text, cited)", "nine Aeon 1, methane/oxygen, gas generator, 100 kN (23,000 lbf) each; AeonVac "
           "126 kN; vehicle diameter 2.28 m (7.5 ft)"),
    Source("S5", "Maturation and hot-fire testing of extreme environment AM alloys for rocket engine applications "
           "(as cited in the catalog row)", "NASA", "2024", "", "US-gov public domain",
           "GRCop-42 integral-channel chambers flew on Terran 1 (March 2023)"),
    Source("S7", "Relativity Space (section on Aeon 1)", "Wikipedia", "2026", "https://en.wikipedia.org/wiki/Aeon_1",
           "CC BY-SA (text, cited)", "Aeon 1: 23,000 lbf (100 kN) sea level and 25,400 lbf (113 kN) vacuum, LNG/LOX, "
           "GRCop, fewer than 100 parts; over 500 test firings on NASA Stennis E-3 by February 2022"),
    Source("S8", "Nine Aeon 1 engines fill out the business end of the first stage of Terran 1 (photo, credit "
           "Relativity Space Inc.)", "NASA Spinoff (image credited to Relativity Space)", "2023-06",
           "https://spinoff.nasa.gov/sites/default/files/2023-06/Relativity_Space_4_web.jpg", "copyrighted, cited only",
           "straight-on view of the aft end: the nine exit covers are 105 px across on the 588 px heat shield; eight "
           "engines on a circle 424 px across and one in the center"),
    Source("S9", "One of Relativity Space's 3D-printed rocket engines undergoes hot fire testing on Stennis Space "
           "Center's E4A test stand (photo, credit Relativity Space Inc.)", "NASA Spinoff (image credited to "
           "Relativity Space)", "2023-06", "https://spinoff.nasa.gov/sites/default/files/2023-06/Relativity_Space_3_web.jpg",
           "copyrighted, cited only", "near side view of the firing engine (600 x 691 px): copper barrel, zigzag "
           "manifold band, convergent, throat collar, bell, joint flange and exit skirt (exit rim 139 px)"),
]
STAGE_D = 2280.0
COVER = 105.0 / 588.0 * STAGE_D  # S8: cover diameter from the 2.28 m stage
PX = 139.0  # S9: exit rim width, px
d = {
    "thrust": Dim(23000 * 4.44822, "S6, S7: 23,000 lbf (100 kN) per engine, sea level", "nominal", unit="N"),
    "thrust_vac": Dim(25400 * 4.44822, "S7: 25,400 lbf (113 kN) in vacuum", "+-100 lbf (rounding)", unit="N"),
    "stage_d": Dim(STAGE_D, "S6: Terran 1 diameter 2.28 m (7.5 ft), taken as the heat shield's 588 px in S8", "+-3 %"),
    "cover_d": Dim(round(COVER, 0), "S8: exit covers 105 px of 588 px, scaled from the 2.28 m stage", "+-5 %"),
    "exit_od": Dim(395.0, "S8: the cover less an estimated 6 mm rim each side", "+-20"),
    "photo_scale": Dim(round(395.0 / PX, 3), "S9: 395 mm over the exit rim's 139 px", "+-6 %", unit="mm/px"),
    "barrel_od": Dim(265.0, "S9: 94 px across the barrel, scaled", "+-20"),
    "throat_od": Dim(170.0, "S9: 60 px at the narrowest point beside the collar, scaled", "+-15"),
    "collar_od": Dim(178.0, "S9: 61-64 px across the throat collar, scaled", "+-15"),
    "collar_h": Dim(23.0, "S9: about 8 px tall, scaled", "+-6"),
    "bell_od_97": Dim(253.0, "S9: 89 px across, 34 px (97 mm) past the throat", "+-15"),
    "joint_od": Dim(270.0, "S9: 95 px across the bell just above the joint flange, 159 mm past the throat", "+-15"),
    "L_throat_joint": Dim(159.0, "S9: 56 px from the throat to the joint flange, scaled", "+-15"),
    "L_joint_exit": Dim(136.0, "S9: 48 px from the joint flange to the exit rim (skirt, not drawn)", "+-15"),
    "flange_od": Dim(390.0, "S9: the step at the joint widens to about 137 px", "+-20"),
    "flange_t": Dim(17.0, "S9: about 6 px, scaled", "+-6"),
    "L_inj_throat": Dim(471.0, "S9: 166 px from the top of the barrel (y ~ 100 px, behind the plumbing) to the throat",
                        "+-40"),
    "band_top": Dim(168.0, "S9: top of the zigzag band 59 px ahead of the throat", "+-15"),
    "band_bot": Dim(74.0, "S9: bottom of the zigzag band 26 px ahead of the throat", "+-10"),
    "ring_dia": Dim(round(424.0 / 588.0 * STAGE_D, 0), "S8: the eight outer engines sit on a circle 424 px across",
                    "+-5 %"),
    "gamma": Dim(1.18, "est.: LOX/CH4 products", "+-0.02", unit="-"),
    "nozzle_eff": Dim(0.96, "est.", "+-0.02", unit="-"),
    "conv_half_angle": Dim(30.0, "S9: about 30 deg between the band and the throat (15 px over 26 px)", "+-5 deg",
                           unit="deg"),
    "R1_over_Rt": Dim(1.0, "est.", "", unit="-"), "R2_over_Rt": Dim(1.5, "est.: Rao convention", "", unit="-"),
    "Rd_over_Rt": Dim(0.382, "est.: Rao convention", "", unit="-"),
    "bell_theta_n": Dim(38.0, "fitted to the S9 diameters 97 and 159 mm past the throat", "+-5 deg", unit="deg"),
    "bell_theta_e": Dim(4.0, "fitted to the S9 diameters", "+-3 deg", unit="deg"),
    "hot_wall": Dim(1.0, "plausible (NASA GRCop-42 chambers use about 0.8-1.0 mm), not published", "+-0.3"),
    "chan_h": Dim(3.0, "plausible, not published", "unknown"),
    "outer_wall": Dim(2.0, "plausible, not published", "+-0.5"),
    "chan_count": Dim(120, "plausible, not published", "unknown", unit="count"),
    "chan_w_barrel": Dim(3.0, "plausible, not published; about 2.0 mm at the throat", "unknown"),
    "manifold_w": Dim(16.0, "est.", "+-5"), "manifold_h": Dim(9.0, "est.", "+-3"),
    "band_h": Dim(7.0, "est.: the zigzag band drawn as a manifold standing 4 mm proud", "+-3"),
    "inj_flange_t": Dim(14.0, "est.", "+-5"),
    "bolts": Dim(24, "est.", "+-6", unit="count"), "bolt_hole": Dim(8.4, "est.: M8 clearance", "+-1"),
    "inj_dome_h": Dim(70.0, "est.: injector head with LOX dome (hidden behind the plumbing in S9)", "+-20"),
    "port_od": Dim(24.0, "est.", "+-6"), "port_bore": Dim(14.0, "est.", "+-4"),
    "lox_inlet_od": Dim(56.0, "est.: LOX inlet on the injector head", "+-12"),
}
hw, hc, ow = d["hot_wall"].value, d["chan_h"].value, d["outer_wall"].value
t_all = hw + hc + ow
Rt = d["throat_od"].value / 2 - t_all
Rc = d["barrel_od"].value / 2 - t_all
Rj = d["joint_od"].value / 2 - t_all
Re_full = d["exit_od"].value / 2 - 7.5  # gas-side exit of the whole nozzle (rim lip est. 7.5 mm)
d["Dt"] = Dim(round(2 * Rt, 1), "derived: S9 throat OD less twice the plausible 6 mm wall stack", "+-12 %")
d["Dc"] = Dim(round(2 * Rc, 1), "derived: S9 barrel OD less twice the wall stack", "+-10 %")
d["Dj"] = Dim(round(2 * Rj, 1), "derived: S9 bell OD at the joint less twice the wall stack", "+-10 %")
args = (d["conv_half_angle"].value, d["R1_over_Rt"].value * Rt, d["R2_over_Rt"].value * Rt,
        d["Rd_over_Rt"].value * Rt, Rj)
bell = (d["bell_theta_n"].value, d["bell_theta_e"].value, d["L_throat_joint"].value)
lo, hi = 0.0, 800.0
for _ in range(60):  # barrel length that puts the throat 471 mm from the injector face
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if contour(Rc, Rt, mid, *args, bell=bell)[1] < d["L_inj_throat"].value else (lo, mid)
Lc = (lo + hi) / 2
d["L_cyl"] = Dim(round(Lc, 1), "derived: barrel length that puts the throat 471 mm from the injector face", "+-40")
wall, zt = contour(Rc, Rt, Lc, *args, bell=bell, n_arc=4)
z_exit = wall[-1][0]
Lstar = chamber_volume(wall, zt) / (math.pi * Rt * Rt)
CR = (Rc / Rt) ** 2
eps_cu = (Rj / Rt) ** 2
eps_full = (Re_full / Rt) ** 2
De_thrust = math.sqrt(4 * (d["thrust_vac"].value - d["thrust"].value) / 101325.0 / math.pi) * 1000
g, lam = d["gamma"].value, d["nozzle_eff"].value


def _cf(eps, pa_pc):
    lo, hi = 1.0001, 30.0
    f = lambda M: (1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M * M)) ** ((g + 1) / (2 * (g - 1))) - eps
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if f(mid) > 0 else (mid, hi)
    M = (lo + hi) / 2
    pr = (1 + (g - 1) / 2 * M * M) ** (-g / (g - 1))
    cfm = math.sqrt(2 * g * g / (g - 1) * (2 / (g + 1)) ** ((g + 1) / (g - 1)) * (1 - pr ** ((g - 1) / g)))
    return cfm + (pr - pa_pc) * eps, pr


At = math.pi * (Rt / 1000) ** 2
pc = 5.0e6
for _ in range(100):  # chamber pressure the photo's throat implies at the stated sea-level thrust
    cf, pr = _cf(eps_full, 101325 / pc)
    pc = d["thrust"].value / (lam * cf * At)
d["pc_implied"] = Dim(round(pc / 1e6, 2), "derived: F = 0.96 Cf Pc At at the photo's throat and full exit", "+-25 %",
                      unit="MPa")
pe_atm = pr * pc / 101325
mw, mh = d["manifold_w"].value, d["manifold_h"].value
tfl, tafl = d["inj_flange_t"].value, d["flange_t"].value
z_fwd = tfl + mw / 2 + 3.0
z_aft = z_exit - tafl - mw / 2 - 3.0
z_band = zt - (d["band_top"].value + d["band_bot"].value) / 2
w_band = d["band_top"].value - d["band_bot"].value - 5.0
r_fl = Rc + hw + mh + ow + 8.0
r_afl = d["flange_od"].value / 2
flanges = [(0.0, tfl, Rc + 0.5, r_fl, 0, 0, 0),
           (z_exit - tafl, z_exit, Rj + 0.5, r_afl, int(d["bolts"].value), d["bolt_hole"].value, r_afl - 12.0)]
ports = [(z_aft, 0.0, mh + ow + 18.0, d["port_od"].value, d["port_bore"].value),
         (z_aft, 180.0, mh + ow + 18.0, d["port_od"].value, d["port_bore"].value)]
ch = d["collar_h"].value
collar = shell(wall, zt - ch / 2, zt + ch / 2, 0.5, d["collar_od"].value / 2 - Rt)
H = d["inj_dome_h"].value
dome_out = (cq.Workplane("XZ").polyline([(0, 0), (r_fl, 0), (r_fl, -H * 0.35), (Rc * 0.55, -H * 0.85), (0, -H * 0.9)])
            .close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
dome_cav = (cq.Workplane("XZ").polyline([(0, -5.0), (Rc - 4.0, -5.0), (Rc - 4.0, -H * 0.30), (Rc * 0.45, -H * 0.70),
                                         (0, -H * 0.72)]).close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
lox_boss = cq.Solid.makeCylinder(d["lox_inlet_od"].value / 2, H * 0.45, cq.Vector(0, 0, -H * 1.30))
lox_bore = cq.Solid.makeCylinder(d["lox_inlet_od"].value / 2 - 5.0, H * 0.8, cq.Vector(0, 0, -H * 1.40))
chamber = regen_chamber(wall, hw, hc, ow, int(d["chan_count"].value), d["chan_w_barrel"].value, z_fwd, z_aft,
                        [(z_fwd, mw, mh), (z_band, w_band, d["band_h"].value), (z_aft, mw, mh)], flanges, ports,
                        extra_adds=[dome_out, lox_boss, collar], extra_tools=[dome_cav, lox_bore])
w_throat = d["chan_w_barrel"].value * (Rt + hw + hc / 2) / (Rc + hw + hc / 2)
shape = cq.Workplane("XY").add(chamber)
r97 = r_at(wall, zt + 97) + t_all

part = Part(
    slug="relativity-aeon-1-engine",
    name="Relativity Space Aeon 1: printed GRCop-42 regeneratively cooled thrust chamber with injector head",
    catalog_id="relativity-aeon-1-engine",
    material="GRCop-42",
    process="LPBF",
    grade="C",
    grade_reason="the outer profile (barrel, zigzag manifold band, convergent, throat and collar, bell, joint flange) "
                 "is scaled from Relativity's hot-fire photo (S9), whose 139 px exit rim is set to 395 mm from the "
                 "exit covers in Relativity's straight-on aft-end photo (S8), 105 px on Terran 1's 2.28 m stage (S6). "
                 "The thrust-difference exit (S7) agrees. The 6 mm wall stack, the channels, the manifolds' insides "
                 "and the hidden injector head are plausible, so the gas side is the scaled outer profile less an "
                 "estimate; the scale assumes the test engine in S9 carries the flight nozzle.",
    sources=S,
    dims=d,
    plausible=["120 axial channels (3.0 mm wide in the barrel, about 2.0 mm at the throat, 3 mm tall) under a 1.0 mm "
               "hot wall (a 6 mm wall stack in all)", "the zigzag band drawn as a manifold and the throat collar as a "
               "solid ring", "forward and aft manifolds with two ports; 24 M8 holes in the joint flange",
               "the domed injector head (hidden in S9; element pattern not drawn)",
               "the exit skirt below the joint flange (136 mm to a 395 mm rim in S9) is not drawn"],
    pins_down=[f"S8: exit covers {COVER:.0f} mm from the 2.28 m stage, so exit rims about 395 mm; the thrust "
               f"difference (S7) gives a {De_thrust:.0f} mm gas-side exit, against {2 * Re_full:.0f} mm here",
               f"S9 scaled: barrel OD 265 mm, throat OD 170 mm (collar 178), bell OD 253 mm 97 mm past the throat "
               f"(model {2 * r97:.0f}), joint 270 mm at 159 mm, joint flange about 390 mm, injector end to throat "
               f"about 471 mm",
               f"gas side: throat {2 * Rt:.0f} mm, chamber {2 * Rc:.0f} mm (contraction ratio {CR:.1f}), L* "
               f"{Lstar:.0f} mm (typical for LOX/methane), area ratio {eps_cu:.1f} at the joint and {eps_full:.1f} at "
               "the exit",
               f"the stated 100 kN then needs about {pc / 1e6:.1f} MPa in the chamber (exit at {pe_atm:.2f} atm); no "
               "chamber pressure is published",
               f"S8: the eight outer engines sit on a circle about {d['ring_dia'].value / 1000:.2f} m across",
               "GRCop-42 by powder bed fusion with integral channels, developed with NASA MSFC (S1, S5)"],
    still_guessed=["the wall stack (so the gas-side throat, +-12 %, and the implied chamber pressure)",
                   "where the injector face sits behind the plumbing (+-40 mm)", "every wall and channel",
                   "whether the S9 test engine has the flight nozzle", "the turbopump, gas generator and valves "
                   "are not drawn"],
    notes="The previous grade-D model assumed 6.9 MPa and got a 111 mm throat with L* 1.0 m from an assumed contraction "
          "ratio of 3. The photos put the throat's outside at about 170 mm; with a regen wall of a few millimeters "
          "the gas-side throat is near 158 mm, the chamber pressure near 3.6 MPa and L* near 1.1 m, a consistent set. "
          "A thick structural jacket would shrink the throat and raise the pressure.",
    min_wall=hw,
    min_hole=round(w_throat, 2),
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Aeon 1 is Relativity Space's 100 kN LOX/methane gas-generator engine: nine on Terran 1's first stage and a "
         "vacuum version on the second. Its thrust chamber is printed in NASA's GRCop-42 copper alloy with integral "
         "cooling channels, developed with NASA Marshall under Space Act Agreements and hot-fired at Stennis (S1). "
         "Terran 1 flew once, on 22 March 2023; the first stage performed nominally (S6).",
    method=f"""
1. Scale: S8 is a straight-on photo of Terran 1's aft end. The heat shield (588 px) is taken as the 2.28 m stage
   (S6); the nine exit covers measure 105 px, so {COVER:.0f} mm, and the exit rims about 395 mm (cover less an
   estimated 6 mm rim). The sea-level / vacuum thrust gap (S7) gives a {De_thrust:.0f} mm gas-side exit, which
   agrees.
2. S9 is a near side view of an Aeon 1 firing on E4A. Its exit rim (139 px) is set to 395 mm
   ({d['photo_scale'].value:.2f} mm/px). Scaled: barrel OD 265 mm, zigzag band 74-168 mm ahead of the throat,
   throat OD 170 mm with a 178 mm collar, bell OD 253 mm 97 mm past the throat and 270 mm at the joint flange
   159 mm past it, flange about 390 mm, then a 136 mm skirt to the rim (not drawn); the barrel runs about 471 mm
   from the injector end to the throat.
3. Gas side = outer less a plausible 6 mm wall: throat {2 * Rt:.0f} mm, chamber {2 * Rc:.0f} mm. The barrel length
   ({Lc:.0f} mm) puts the throat 471 mm from the injector face; L* comes out at {Lstar:.0f} mm. The bell (38 deg
   in, 4 deg out) is fitted to the two scaled diameters.
4. The stated 100 kN at this throat and the full exit needs about {pc / 1e6:.1f} MPa.
5. Channels, manifolds, flanges and the injector head are plausible shapes only.
""",
    section_suggestion="a 100 mm arc of the throat region's channel wall, 10 mm tall, on the T3 plate",
    print_note="""
At about 390 mm across the flange and 600 mm long the chamber is far beyond FT-1. A full-size channel-wall arc
(10 mm tall) on the T3 plate tests 2-3 mm channels under a 1 mm wall. GRCop-42 is not an FT-1 alloy yet; CuCrZr
or 316L stand in for geometry checks.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.1, angtol=0.3)
