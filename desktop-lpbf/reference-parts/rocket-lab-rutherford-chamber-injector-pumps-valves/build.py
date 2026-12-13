"""Rocket Lab Rutherford (Electron first stage): printed regeneratively cooled thrust chamber and nozzle with the
injector head. Reconstruction for issue 430 from stated thrust, a tabulated chamber pressure, the 0.25 m engine
diameter and the Smithsonian's record of the vacuum engine; pumps and valves are not drawn.
Every number is a Dim with its source; run with the CadQuery env: python build.py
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
           "July 2020; stage diameter 1.2 m"),
    Source("S2", "Rocket Lab: the small firm that launched the 3D-printed space revolution", "MIT Technology Review",
           "2019-06-19", "https://www.technologyreview.com/2019/06/19/134877/rocket-lab-the-small-firm-that-launched-the-3d-printed-space-revolution/",
           "copyrighted, cited only", "context: printed engine, production rate"),
]
d = {
    "thrust": Dim(24.9e3, "S1: 24.9 kN sea level (first-stage engine)", "nominal", unit="N"),
    "pc": Dim(5.5, "S6: 55 bar in a comparison table (unsourced there)", "+-25 %", unit="MPa"),
    "De": Dim(240.0, "S1: engine diameter 0.25 m, taken as the nozzle exit's outside, less the wall", "+-15 mm"),
    "gamma": Dim(1.20, "est.: LOX/RP-1 products", "+-0.02", unit="-"),
    "nozzle_eff": Dim(0.95, "est.: divergence and friction factor on the ideal sea-level Cf", "+-0.02", unit="-"),
    "Dt": Dim(0.0, "derived: F = Cf Pc At with Cf at the area ratio of the exit above (solved together)", "+-12 % (Pc)"),
    "eps": Dim(0.0, "derived: (De / Dt)^2", "+-25 %", unit="-"),
    "CR": Dim(4.0, "est.: typical contraction ratio for a 60 mm throat; Rocket Lab photos show a slim barrel", "3-5", unit="-"),
    "Lstar": Dim(1000.0, "est.: typical LOX/kerosene L* (1.0-1.3 m)", "+-200"),
    "conv_half_angle": Dim(30.0, "est.", "+-5 deg", unit="deg"),
    "R1_over_Rt": Dim(1.0, "est.", "", unit="-"), "R2_over_Rt": Dim(1.5, "est.: Rao convention", "", unit="-"),
    "Rd_over_Rt": Dim(0.382, "est.: Rao convention", "", unit="-"),
    "bell_theta_n": Dim(30.0, "est.", "+-5 deg", unit="deg"), "bell_theta_e": Dim(10.0, "est.", "+-4 deg", unit="deg"),
    "bell_len_frac": Dim(0.80, "est.: 80 % bell", "", unit="-"),
    "hot_wall": Dim(0.8, "plausible, not published", "+-0.3"), "chan_h": Dim(2.0, "plausible, not published", "unknown"),
    "outer_wall": Dim(1.2, "plausible, not published", "+-0.5"),
    "chan_count": Dim(60, "plausible, not published", "unknown", unit="count"),
    "chan_w_barrel": Dim(2.4, "plausible, not published; about 1.4 mm at the throat", "unknown"),
    "manifold_w": Dim(12.0, "est.", "+-4"), "manifold_h": Dim(7.0, "est.", "+-3"),
    "inj_flange_t": Dim(10.0, "est.", "+-4"),
    "inj_dome_h": Dim(45.0, "est.: injector head with LOX dome and fuel ring (printed, S1/S5)", "+-15"),
    "exit_lip_t": Dim(4.0, "est.", "+-2"),
    "port_od": Dim(16.0, "est.", "+-4"), "port_bore": Dim(8.0, "est.", "+-2"),
    "lox_inlet_od": Dim(32.0, "est.: LOX inlet on top of the injector head", "+-8"),
}
F, PC, De = d["thrust"].value, d["pc"].value * 1e6, d["De"].value
g, lam, pa_pc = d["gamma"].value, d["nozzle_eff"].value, 101325 / (d["pc"].value * 1e6)


def _cf(eps):
    lo, hi = 1.0001, 20.0
    f = lambda M: (1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M * M)) ** ((g + 1) / (2 * (g - 1))) - eps
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if f(mid) > 0 else (mid, hi)
    M = (lo + hi) / 2
    pr = (1 + (g - 1) / 2 * M * M) ** (-g / (g - 1))
    cfm = math.sqrt(2 * g * g / (g - 1) * (2 / (g + 1)) ** ((g + 1) / (g - 1)) * (1 - pr ** ((g - 1) / g)))
    return cfm + (pr - pa_pc) * eps, pr


Dt = De / 2
for _ in range(100):
    eps = (De / Dt) ** 2
    cfv, pr = _cf(eps)
    cf = lam * cfv
    Dt = math.sqrt(4 * F / (cf * PC) / math.pi) * 1000
eps = (De / Dt) ** 2
pe_pa = pr / pa_pc
# vacuum-engine check (S5 exit 600 mm, same throat per S7)
_save = pa_pc
pa_pc = 0.0
F_vac_check = 0.97 * _cf((600.0 / Dt) ** 2)[0] * PC * math.pi / 4 * (Dt / 1000) ** 2
pa_pc = _save
d["Dt"].value, d["eps"].value = round(Dt, 1), round(eps, 1)
Rt, Re = Dt / 2, De / 2
Rc = Rt * math.sqrt(d["CR"].value)
args = (d["conv_half_angle"].value, d["R1_over_Rt"].value * Rt, d["R2_over_Rt"].value * Rt,
        d["Rd_over_Rt"].value * Rt, Re)
bell = (d["bell_theta_n"].value, d["bell_theta_e"].value,
        d["bell_len_frac"].value * (Re - Rt) / math.tan(math.radians(15)))
Lc = lcyl_for_lstar(d["Lstar"].value, Rc, Rt, args, bell=bell)
d["L_cyl"] = Dim(round(Lc, 1), "derived from L* on this contour", "follows L*")
wall, zt = contour(Rc, Rt, Lc, *args, bell=bell, n_arc=4)
z_exit = wall[-1][0]
hw, hc, ow = d["hot_wall"].value, d["chan_h"].value, d["outer_wall"].value
t_all = hw + hc + ow
mw, mh = d["manifold_w"].value, d["manifold_h"].value
tfl = d["inj_flange_t"].value
z_fwd = tfl + mw / 2 + 3.0
z_aft = z_exit - d["exit_lip_t"].value - mw / 2 - 3.0
r_fl = Rc + hw + mh + ow + 6.0
flanges = [(0.0, tfl, Rc + 0.5, r_fl, 0, 0, 0),
           (z_exit - d["exit_lip_t"].value, z_exit, Re + 0.5, Re + t_all + 3.0, 0, 0, 0)]
ports = [(z_aft, 0.0, mh + ow + 14.0, d["port_od"].value, d["port_bore"].value),
         (z_fwd, 180.0, mh + ow + 12.0, d["port_od"].value, d["port_bore"].value)]
# injector head (printed with the chamber here; S1/S5 list the injector as a printed part): a domed cap on the
# forward face with an internal LOX dome cavity and a central LOX inlet boss
H = d["inj_dome_h"].value
dome_out = (cq.Workplane("XZ").polyline([(0, 0), (r_fl, 0), (r_fl, -H * 0.35), (Rc * 0.55, -H * 0.85), (0, -H * 0.9)])
            .close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
dome_cav = (cq.Workplane("XZ").polyline([(0, -4.0), (Rc - 3.0, -4.0), (Rc - 3.0, -H * 0.30), (Rc * 0.45, -H * 0.70),
                                         (0, -H * 0.72)]).close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
lox_boss = cq.Solid.makeCylinder(d["lox_inlet_od"].value / 2, H * 0.45, cq.Vector(0, 0, -H * 1.30))
lox_bore = cq.Solid.makeCylinder(d["lox_inlet_od"].value / 2 - 4.0, H * 0.8, cq.Vector(0, 0, -H * 1.40))
chamber = regen_chamber(wall, hw, hc, ow, int(d["chan_count"].value), d["chan_w_barrel"].value, z_fwd, z_aft,
                        [(z_fwd, mw, mh), (z_aft, mw, mh)], flanges, ports,
                        extra_adds=[dome_out, lox_boss], extra_tools=[dome_cav, lox_bore])
CR = (Rc / Rt) ** 2
w_throat = d["chan_w_barrel"].value * (Rt + hw + hc / 2) / (Rc + hw + hc / 2)
shape = cq.Workplane("XY").add(chamber)

part = Part(
    slug="rocket-lab-rutherford-chamber-injector-pumps-valves",
    name="Rocket Lab Rutherford (Electron stage 1): printed regeneratively cooled thrust chamber, nozzle and injector head",
    catalog_id="rocket-lab-rutherford-chamber-injector-pumps-valves",
    material="IN718",
    process="LPBF",
    grade="D",
    grade_reason="thrust and the 0.25 m engine diameter are stated (S1), the chamber pressure only in an unsourced "
                 "table (S6); the throat and nozzle follow from them, everything else is a typical or plausible shape. "
                 "No dimensioned figure or openly licensed photo was found.",
    sources=S,
    dims=d,
    plausible=["60 axial channels (2.4 mm wide in the barrel, about 1.4 mm at the throat, 2 mm tall) under a "
               "0.8 mm hot wall over the full length", "contraction ratio 4 and L* 1.0 m", "injector head drawn as a "
               "domed LOX manifold with a central inlet; element pattern not drawn", "inlet and outlet manifolds with "
               "one port each", "IN718: inferred from the metals S5 lists (nickel, chromium, iron, niobium, titanium)"],
    pins_down=[f"thrust 24.9 kN at {d['pc'].value} MPa with a 240 mm exit: throat {Dt:.1f} mm, area ratio {eps:.1f}, "
               f"sea-level Cf {cf:.3f}; the exit then runs at {pe_pa:.2f} atm, near the separation limit, as a "
               "first-stage nozzle sized at the 0.25 m envelope would",
               "the vacuum engine (S5: 60 x 138.4 cm, 29.5 kg) has a 600 mm exit and, per S7, is the same engine "
               f"apart from the nozzle: with this throat its area ratio is about {(600 / Dt) ** 2:.0f} and it would make "
               f"about {F_vac_check / 1000:.0f} kN at the same pressure, against 25.8 kN stated, so the stated numbers "
               "do not all fit one chamber pressure (see notes)",
               "printed parts: regeneratively cooled chamber, injector, two pumps and main valves (S1, S5, S7)"],
    still_guessed=["chamber pressure (+-25 %), so the throat (+-12 %)", f"barrel length {Lc:.0f} mm and overall "
                   f"length {z_exit + H * 1.3:.0f} mm", "every wall and channel", "the electric pumps, their motors and "
                   "the main valves (printed, S1) are not drawn"],
    notes="Rocket Lab's guide (S7) gives 5,600 lbf at 311 s for the stage-1 engine and 5,800 lbf at 343 s for the "
          "stage-2 engine, identical but for the nozzle. With a 0.25 m sea-level exit and the Smithsonian's 60 cm "
          "vacuum exit, no single chamber pressure reproduces both thrusts (the vacuum engine would be about 30 % "
          "stronger); the vacuum engine likely runs at lower flow (its mass flow is about 6 % lower from F / Isp), or "
          "311 s is the stage-1 engine's vacuum Isp, as Wikipedia's talk page suggests. The throat here rests on the "
          "sea-level numbers.",
    min_wall=hw,
    min_hole=round(w_throat, 2),
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Rocket Lab's Rutherford is the 25 kN LOX/RP-1 engine of Electron (nine on the first stage, one vacuum "
         "version on the second). Its propellant pumps are driven by battery-powered brushless motors instead of a "
         "turbine. The regeneratively cooled chamber, injector, both pumps and the main propellant valves are printed "
         "(S1, S5); over 360 engines had flown by April 2024 (catalog row).",
    method=f"""
1. Thrust 24.9 kN at sea level and a 0.25 m engine diameter from S1; the diameter is read as the nozzle exit's
   outside, so the gas-side exit is taken as 240 mm. Chamber pressure 5.5 MPa from S6 (an unsourced table).
2. The throat is solved from F = Cf Pc At with Cf the ideal sea-level coefficient (gamma 1.20) at the area ratio the
   exit gives, times 0.95: Dt = {Dt:.1f} mm, area ratio {eps:.1f}. Cross-check with the Smithsonian's vacuum engine
   (S5, 60 cm across, the same engine but for its nozzle per S7): the same throat gives an area ratio near
   {(600 / Dt) ** 2:.0f}, which suits its 343 s, but about {F_vac_check / 1000:.0f} kN at this pressure against 25.8 kN
   stated, so the vacuum engine probably runs at lower flow (see notes).
3. Contraction ratio 4, L* 1.0 m, 30 deg convergence and an 80 % bell are typical estimates; the barrel length
   follows from L*.
4. Channels, manifolds and the injector head are plausible shapes only.
""",
    section_suggestion="the throat ring (about 75 mm outside) cut to an 11 mm-tall, 100 mm-long arc of the channel "
                       "wall, on the T3 plate",
    print_note="""
At about 250 mm across and 600 mm long the chamber is far beyond FT-1. Print a full-size arc of the channel wall
(10 mm tall) on the T3 plate to test 1.4-2.4 mm channels for powder removal, or the whole chamber at about 0.06x on
the D40 plate as a shape model. The real part is a nickel superalloy (IN718 inferred).
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.08, angtol=0.3)
