"""Rocket Lab Rutherford (Electron first stage): printed regeneratively cooled thrust chamber and nozzle with the
injector head. Reconstruction for issue 430, upgraded to grade C: the outer contour is scaled from Rocket Lab's
side-view photo of the engine (S8) using the stated 0.25 m engine diameter as the nozzle exit, checked against the
1.2 m stage in Rocket Lab's first-stage photo (S7 p. 13) and the Smithsonian's 138.4 cm vacuum engine (S5).
Pumps, motors and valves are not drawn. Every number is a Dim with its source; run with the CadQuery env:
python build.py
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
    Source("S1", "Rutherford (rocket engine)", "Wikipedia", "2026", "https://en.wikipedia.org/wiki/Rutherford_(rocket_engine)",
           "CC BY-SA (text, cited)", "24.9 kN sea level, 25.8 kN vacuum version, Isp 311 / 343 s, diameter 0.25 m, "
           "dry mass 35 kg, two 37 kW pump motors at 40,000 rpm; chamber, injector, pumps and main valves printed (DMLS)"),
    Source("S5", "Rocket Engine, Rocket Lab Rutherford (vacuum), object A20220292000", "Smithsonian National Air and "
           "Space Museum", "2022", "https://airandspace.si.edu/collection-objects/rocket-engine-rocket-lab-rutherford/nasm_A20220292000",
           "record text cited; images 'usage conditions apply' (not committed)",
           "60 x 138.4 cm, 29.5 kg; 5,800 lbf, 343 s; printed regeneratively cooled chamber, injector, two pumps and "
           "main valves, about 24 h to print; metals listed: nickel, chromium, iron, niobium, titanium, aluminum"),
    Source("S6", "Comparison of orbital rocket engines", "Wikipedia", "2026",
           "https://en.wikipedia.org/wiki/Comparison_of_orbital_rocket_engines", "CC BY-SA (text, cited)",
           "Rutherford chamber pressure listed as 55 bar (unsourced in the table)"),
    Source("S7", "Launch: Payload User's Guide, version 7.0", "Rocket Lab USA", "2022-11",
           "https://rocketlabusa.com/assets/Electron-Payload-User-Guide-7.0-v6.pdf", "copyrighted, cited only",
           "pp. 12-13: nine sea-level Rutherfords at 5,600 lbf and 311 s, one vacuum Rutherford at 5,800 lbf and 343 s; "
           "stage 1 and stage 2 engines identical except for a larger expansion-ratio nozzle on stage 2; additively "
           "manufactured regeneratively cooled thrust chamber, injector, pumps and main valves; 130 engines flown by "
           "July 2020; stage diameter 1.2 m; p. 13 photo of the first stage's aft end with its nine engines"),
    Source("S2", "Rocket Lab: the small firm that launched the 3D-printed space revolution", "MIT Technology Review",
           "2019-06-19", "https://www.technologyreview.com/2019/06/19/134877/rocket-lab-the-small-firm-that-launched-the-3d-printed-space-revolution/",
           "copyrighted, cited only", "context: printed engine, production rate"),
    Source("S8", "Rutherford engine designed for the Electron rocket (photo, rights Rocket Lab)", "Science Learning Hub, "
           "University of Waikato", "2024-07",
           "https://www.sciencelearn.org.nz/images/3165-rutherford-engine", "copyrighted, cited only",
           "side view of a sea-level Rutherford on its mount plate, axis turned about 18 deg toward the camera (the "
           "exit rim shows as an ellipse 377 px tall and about 120 px wide in the 1840 x 920 original): barrel, "
           "convergent, throat, bell with a stiffening band and the flared exit manifold, the fuel line running from the "
           "pump area to the exit rim, and the TVC actuator's lug on top of the barrel"),
]
EXIT_PX = 377.0  # S8: height of the exit rim, px (1840 x 920 original)
TILT = math.degrees(math.asin(120.0 / EXIT_PX))  # S8: axis turned toward the camera, from the rim's ellipse
d = {
    "thrust": Dim(24.9e3, "S1: 24.9 kN sea level (first-stage engine)", "nominal", unit="N"),
    "exit_od": Dim(250.0, "S1: engine diameter 0.25 m, read as the outside of the nozzle exit rim; S7 p. 13 photo: the "
                   "nine exits are 0.19-0.20 of the 1.2 m stage (about 235 mm)", "+-15"),
    "photo_scale": Dim(round(250.0 / EXIT_PX, 4), "S8: 250 mm over the rim's 377 px", "+-6 %", unit="mm/px"),
    "axis_tilt": Dim(round(TILT, 1), "S8: asin(120 / 377 px) from the exit rim's ellipse; axial lengths divided by its "
                     "cosine", "+-5 deg", unit="deg"),
    "throat_od": Dim(78.0, "S8: 118 px at the narrowest point, scaled", "+-8"),
    "barrel_od": Dim(143.0, "S8: 215 px across the barrel, scaled", "+-10"),
    "L_inj_throat": Dim(294.0, "S8: 420 px from the injector end of the barrel (hidden behind the LOX elbow, x ~ 665 px) "
                        "to the throat (x ~ 1085 px), axis-corrected and scaled", "+-25"),
    "L_throat_exit": Dim(238.0, "S8: 340 px from the throat to the center of the exit rim's ellipse, axis-corrected and "
                         "scaled", "+-15"),
    "r_out_66": Dim(75.0, "S8: outer radius 66 mm past the throat (bell check)", "+-6"),
    "r_out_150": Dim(107.0, "S8: outer radius 150 mm past the throat (bell check)", "+-8"),
    "band_z": Dim(84.0, "S8: stiffening band on the bell, 84 mm past the throat", "+-8"),
    "barrel_band_z": Dim(84.0, "S8: grooved band on the barrel, 84 mm ahead of the throat", "+-8"),
    "band_w": Dim(14.0, "S8: about 20 px wide, scaled", "+-4"),
    "lug_z": Dim(117.0, "S8: TVC actuator lug on top of the barrel, 117 mm ahead of the throat", "+-10"),
    "lug_r": Dim(110.0, "S8: top of the lug 166 px above the axis, scaled", "+-8"),
    "lug_len": Dim(21.0, "S8: about 30 px along the axis, scaled", "+-5"),
    "lug_t": Dim(12.0, "est.: clevis plate thickness (edge-on in S8)", "+-4"),
    "lug_hole": Dim(8.0, "est.: actuator pin", "+-2"),
    "pc_table": Dim(5.5, "S6: 55 bar in a comparison table (unsourced there); used only as a cross-check", "+-25 %", unit="MPa"),
    "gamma": Dim(1.20, "est.: LOX/RP-1 products", "+-0.02", unit="-"),
    "nozzle_eff": Dim(0.95, "est.: divergence and friction factor on the ideal sea-level Cf", "+-0.02", unit="-"),
    "conv_half_angle": Dim(30.0, "est.; S8 shows a 26-30 deg average over the 66 mm convergent", "+-5 deg", unit="deg"),
    "R1_over_Rt": Dim(1.0, "est.", "", unit="-"), "R2_over_Rt": Dim(1.5, "est.: Rao convention", "", unit="-"),
    "Rd_over_Rt": Dim(0.382, "est.: Rao convention", "", unit="-"),
    "bell_theta_n": Dim(35.0, "fitted to the S8 radii 66 and 150 mm past the throat", "+-4 deg", unit="deg"),
    "bell_theta_e": Dim(6.0, "fitted to the S8 radii (the rim then flares out as a manifold)", "+-3 deg", unit="deg"),
    "hot_wall": Dim(0.8, "plausible, not published", "+-0.3"), "chan_h": Dim(2.0, "plausible, not published", "unknown"),
    "outer_wall": Dim(1.2, "plausible, not published", "+-0.5"),
    "chan_count": Dim(60, "plausible, not published", "unknown", unit="count"),
    "chan_w_barrel": Dim(2.4, "plausible, not published; about 1.4 mm at the throat", "unknown"),
    "manifold_w": Dim(12.0, "est.", "+-4"), "manifold_h": Dim(7.0, "est.", "+-3"),
    "inj_flange_t": Dim(10.0, "est.", "+-4"),
    "inj_dome_h": Dim(45.0, "est.: injector head with LOX dome (hidden behind the LOX elbow in S8)", "+-15"),
    "exit_lip_t": Dim(6.0, "S8: the rim flares about 5-10 mm; drawn as a 6 mm lip", "+-3"),
    "port_od": Dim(16.0, "est.; S8 shows the fuel line entering the exit rim", "+-4"), "port_bore": Dim(8.0, "est.", "+-2"),
    "lox_inlet_od": Dim(32.0, "est.: LOX inlet on top of the injector head", "+-8"),
}
hw, hc, ow = d["hot_wall"].value, d["chan_h"].value, d["outer_wall"].value
t_all = hw + hc + ow
# gas-side contour from the photo-scaled outer contour less the plausible wall stack
Rt = d["throat_od"].value / 2 - t_all
Rc = d["barrel_od"].value / 2 - t_all
Re = d["exit_od"].value / 2 - 5.0  # the rim's lip stands about 5 mm proud of the gas-side exit
d["Dt"] = Dim(round(2 * Rt, 1), "derived: S8 throat OD less twice the wall stack", "+-12 %")
d["Dc"] = Dim(round(2 * Rc, 1), "derived: S8 barrel OD less twice the wall stack", "+-10 %")
d["De"] = Dim(round(2 * Re, 1), "derived: 250 mm rim less the lip", "+-15")
args = (d["conv_half_angle"].value, d["R1_over_Rt"].value * Rt, d["R2_over_Rt"].value * Rt,
        d["Rd_over_Rt"].value * Rt, Re)
bell = (d["bell_theta_n"].value, d["bell_theta_e"].value, d["L_throat_exit"].value)
lo, hi = 0.0, 600.0
for _ in range(60):  # barrel length that puts the throat at the photo's 294 mm
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if contour(Rc, Rt, mid, *args, bell=bell)[1] < d["L_inj_throat"].value else (lo, mid)
Lc = (lo + hi) / 2
d["L_cyl"] = Dim(round(Lc, 1), "derived: barrel length that puts the throat 294 mm from the injector face", "+-25")
wall, zt = contour(Rc, Rt, Lc, *args, bell=bell, n_arc=4)
z_exit = wall[-1][0]
Lstar = chamber_volume(wall, zt) / (math.pi * Rt * Rt)
eps = (Re / Rt) ** 2
CR = (Rc / Rt) ** 2
g, lam = d["gamma"].value, d["nozzle_eff"].value


def _cf(eps, pa_pc):
    lo, hi = 1.0001, 20.0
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
for _ in range(100):  # chamber pressure the photo's throat implies at the stated 24.9 kN
    cf, pr = _cf(eps, 101325 / pc)
    pc = d["thrust"].value / (lam * cf * At)
d["pc_implied"] = Dim(round(pc / 1e6, 2), "derived: F = 0.95 Cf Pc At at the photo's throat and exit", "+-25 %", unit="MPa")
pe_atm = pr * pc / 101325
# vacuum-engine length check (S5: 138.4 cm, same engine but for the nozzle per S7): plate-to-throat length from S8
L_plate_throat = (1085 - 345) / math.cos(math.radians(TILT)) * d["photo_scale"].value
L_vac_bell = 0.8 * (300.0 - Rt) / math.tan(math.radians(15))
mw, mh = d["manifold_w"].value, d["manifold_h"].value
tfl = d["inj_flange_t"].value
lip = d["exit_lip_t"].value
z_fwd = tfl + mw / 2 + 3.0
z_aft = z_exit - lip - mw / 2 - 3.0
r_fl = Rc + hw + mh + ow + 6.0
flanges = [(0.0, tfl, Rc + 0.5, r_fl, 0, 0, 0),
           (z_exit - lip, z_exit, Re + 0.5, d["exit_od"].value / 2, 0, 0, 0)]
ports = [(z_aft, 0.0, mh + ow + 14.0, d["port_od"].value, d["port_bore"].value)]
# stiffening bands seen in S8 (2 mm proud): one on the barrel, one on the bell
bw = d["band_w"].value
bands = [shell(wall, zt - d["barrel_band_z"].value - bw / 2, zt - d["barrel_band_z"].value + bw / 2, 0.5, t_all + 2.0),
         shell(wall, zt + d["band_z"].value - bw / 2, zt + d["band_z"].value + bw / 2, 0.5, t_all + 2.0)]
# TVC actuator lug on top of the barrel (S8): a plate standing radially, with a pin hole
zl, rl, ll, tl = zt - d["lug_z"].value, d["lug_r"].value, d["lug_len"].value, d["lug_t"].value
r_base = Rc + t_all - 1.0
lug = cq.Workplane("XY").box(tl, rl - r_base, ll).translate((0, (rl + r_base) / 2, zl)).val()
lug_hole = cq.Solid.makeCylinder(d["lug_hole"].value / 2, tl + 4, cq.Vector(-tl / 2 - 2, rl - 8.0, zl), cq.Vector(1, 0, 0))
# injector head (printed with the chamber here; S1/S5 list the injector as a printed part; hidden in S8): a domed
# cap on the forward face with an internal LOX dome cavity and a central LOX inlet boss
H = d["inj_dome_h"].value
dome_out = (cq.Workplane("XZ").polyline([(0, 0), (r_fl, 0), (r_fl, -H * 0.35), (Rc * 0.55, -H * 0.85), (0, -H * 0.9)])
            .close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
dome_cav = (cq.Workplane("XZ").polyline([(0, -4.0), (Rc - 3.0, -4.0), (Rc - 3.0, -H * 0.30), (Rc * 0.45, -H * 0.70),
                                         (0, -H * 0.72)]).close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
lox_boss = cq.Solid.makeCylinder(d["lox_inlet_od"].value / 2, H * 0.45, cq.Vector(0, 0, -H * 1.30))
lox_bore = cq.Solid.makeCylinder(d["lox_inlet_od"].value / 2 - 4.0, H * 0.8, cq.Vector(0, 0, -H * 1.40))
chamber = regen_chamber(wall, hw, hc, ow, int(d["chan_count"].value), d["chan_w_barrel"].value, z_fwd, z_aft,
                        [(z_fwd, mw, mh), (z_aft, mw, mh)], flanges, ports,
                        extra_adds=[dome_out, lox_boss, lug] + bands, extra_tools=[dome_cav, lox_bore, lug_hole])
w_throat = d["chan_w_barrel"].value * (Rt + hw + hc / 2) / (Rc + hw + hc / 2)
shape = cq.Workplane("XY").add(chamber)
r66, r150 = r_at(wall, zt + 66) + t_all, r_at(wall, zt + 150) + t_all

part = Part(
    slug="rocket-lab-rutherford-chamber-injector-pumps-valves",
    name="Rocket Lab Rutherford (Electron stage 1): printed regeneratively cooled thrust chamber, nozzle and injector head",
    catalog_id="rocket-lab-rutherford-chamber-injector-pumps-valves",
    material="IN718",
    process="LPBF",
    grade="C",
    grade_reason="the outer contour (barrel, convergent, throat, bell, exit rim, bands and actuator lug) is scaled "
                 "from Rocket Lab's side-view photo (S8) using the stated 0.25 m engine diameter (S1) as the exit rim; "
                 "the scale agrees with the 1.2 m stage in Rocket Lab's first-stage photo (S7 p. 13, exits about "
                 "235 mm) and with the Smithsonian's 138.4 cm vacuum engine (S5). Thrust is stated (S1, S7). The wall "
                 "stack, channels, manifolds and the hidden injector head are plausible, so the gas-side contour is "
                 "the scaled outer contour less an estimated 4 mm wall.",
    sources=S,
    dims=d,
    plausible=["60 axial channels (2.4 mm wide in the barrel, about 1.4 mm at the throat, 2 mm tall) under a "
               "0.8 mm hot wall over the full length (a 4 mm wall stack in all)", "injector head drawn as a "
               "domed LOX manifold with a central inlet (hidden behind the LOX elbow in S8); element pattern not "
               "drawn", "forward and exit manifolds; one fuel port on the exit manifold, where S8 shows the fuel line "
               "entering the rim", "the bands are drawn 2 mm proud", "IN718: inferred from the metals S5 lists "
               "(nickel, chromium, iron, niobium, titanium)"],
    pins_down=[f"S8 scaled from the 250 mm exit rim: throat OD 78 mm, barrel OD 143 mm, injector end to throat "
               f"294 mm, throat to exit 238 mm, bell radii 75 and 107 mm at 66 and 150 mm past the throat (the "
               f"model gives {r66:.0f} and {r150:.0f})",
               f"gas side: throat {2 * Rt:.0f} mm, chamber {2 * Rc:.0f} mm (contraction ratio {CR:.1f}), exit "
               f"{2 * Re:.0f} mm (area ratio {eps:.1f}); L* {Lstar:.0f} mm, typical for LOX/kerosene",
               f"the stated 24.9 kN then needs a chamber pressure of about {pc / 1e6:.1f} MPa (exit at "
               f"{pe_atm:.2f} atm), against 5.5 MPa in an unsourced table (S6)",
               f"length check: mount plate to throat is about {L_plate_throat:.0f} mm in S8; with an 80 % bell to the "
               f"vacuum engine's 600 mm exit ({L_vac_bell:.0f} mm) the vacuum engine would be about "
               f"{(L_plate_throat + L_vac_bell) / 10:.0f} cm long, against 138.4 cm stated (S5)",
               "printed parts: regeneratively cooled chamber, injector, two pumps and main valves (S1, S5, S7)"],
    still_guessed=["the wall stack (so the gas-side throat, +-12 %)", "where exactly the injector face sits behind the "
                   "LOX elbow (+-25 mm)", "every wall and channel", "the injector element pattern",
                   "the electric pumps, their motors, the TVC actuators and the main valves (printed per S1, visible in "
                   "S8) are not drawn"],
    notes="The scale rests on reading S1's 0.25 m 'diameter' as the nozzle exit rim; the pumps and motors in S8 make "
          "the engine about 0.55 m tall on its mount, so 0.25 m cannot be the overall envelope. Rocket Lab's "
          "first-stage photo (S7 p. 13) gives the exits as 0.19-0.20 of the 1.2 m stage, about 235 mm, and the "
          "vacuum engine's stated length (S5) is matched to about 5 % by the same scale, so the scale is good "
          "to about 6 %. The guide (S7) gives 5,600 lbf at 311 s for the stage-1 engine and 5,800 lbf at 343 s "
          "for the stage-2 engine.",
    min_wall=hw,
    min_hole=round(w_throat, 2),
    section_axis="x",
    view=(1.0, -1.2, 0.7),
    role="Rocket Lab's Rutherford is the 25 kN LOX/RP-1 engine of Electron (nine on the first stage, one vacuum "
         "version on the second). Its propellant pumps are driven by battery-powered brushless motors instead of a "
         "turbine. The regeneratively cooled chamber, injector, both pumps and the main propellant valves are printed "
         "(S1, S5); fuel reaches the chamber's exit manifold through a line along the nozzle (S8) and the chamber "
         "carries the lug for a TVC actuator. Over 360 engines had flown by April 2024 (catalog row).",
    method=f"""
1. Scale: S8 is a side view of a sea-level Rutherford with its axis turned about {TILT:.0f} deg toward the camera
   (the exit rim shows as an ellipse 377 px tall and about 120 px wide in the 1840 x 920 original). The rim's height
   is taken as S1's 0.25 m engine diameter: {d['photo_scale'].value:.3f} mm/px. Axial lengths are divided by
   cos({TILT:.0f} deg). Check: in Rocket Lab's first-stage photo (S7 p. 13) the nine exits measure 0.19-0.20 of the
   1.2 m stage, about 235 mm.
2. Scaled from S8: throat OD 78 mm (118 px), barrel OD 143 mm (215 px), injector end of the barrel to throat
   294 mm, throat to the exit plane 238 mm, outer radii 75 and 107 mm at 66 and 150 mm past the throat, a band on
   the bell 84 mm past the throat and a grooved band on the barrel 84 mm ahead of it, and the TVC lug 117 mm ahead
   of the throat reaching 110 mm from the axis.
3. Gas side = outer less a plausible 4 mm wall stack: throat {2 * Rt:.0f} mm, chamber {2 * Rc:.0f} mm, exit
   {2 * Re:.0f} mm. The barrel length ({Lc:.0f} mm) is solved so the throat lands 294 mm from the injector face; L*
   comes out at {Lstar:.0f} mm. The bell (35 deg in, 6 deg out, 238 mm long) is fitted to the two scaled radii.
4. Cross-checks: the stated 24.9 kN needs about {pc / 1e6:.1f} MPa at this throat (S6's table says 5.5 MPa); the
   vacuum engine's 138.4 cm (S5) is matched by S8's plate-to-throat length plus an 80 % bell to a 600 mm exit
   (about {(L_plate_throat + L_vac_bell) / 10:.0f} cm).
5. Channels, manifolds, the injector head and the lug's thickness are plausible shapes only.
""",
    section_suggestion="the throat ring (about 80 mm outside) cut to an 11 mm-tall, 100 mm-long arc of the channel "
                       "wall, on the T3 plate",
    print_note="""
At 250 mm across and about 590 mm long the chamber is far beyond FT-1. Print a full-size arc of the channel wall
(10 mm tall) on the T3 plate to test 1.4-2.4 mm channels for powder removal, or the whole chamber at about 0.06x on
the D40 plate as a shape model. The real part is a nickel superalloy (IN718 inferred).
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.08, angtol=0.3)
