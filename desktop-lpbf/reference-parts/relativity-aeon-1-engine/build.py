"""Relativity Space Aeon 1 (Terran 1 first stage): printed GRCop-42 regeneratively cooled thrust chamber with its
injector head, up to the nozzle-extension flange. Reconstruction for issue 430 from the stated thrust (100 kN, LOX/
methane, gas generator) with an estimated chamber pressure; grade D, envelope with the right topology.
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
    Source("S1", "NASA Spinoff: Relativity Space Aeon 1 (3D-printed rocket engines built with a NASA copper alloy)",
           "NASA", "2024-01-29", "https://spinoff.nasa.gov/node/11488", "US-gov text (images credited to Relativity "
           "Space, not reused)", "powder bed fusion; GRCop-42 developed with NASA MSFC under Space Act Agreements; "
           "hot fire on Stennis E4A; nine Aeon 1 on stage 1"),
    Source("S6", "Terran 1", "Wikipedia (citing Relativity and CNBC)", "2026", "https://en.wikipedia.org/wiki/Terran_1",
           "CC BY-SA (text, cited)", "nine Aeon 1, methane/oxygen, gas generator, 100 kN (23,000 lbf) each; AeonVac "
           "126 kN; vehicle 2.3 m diameter"),
    Source("S5", "Maturation and hot-fire testing of extreme environment AM alloys for rocket engine applications "
           "(as cited in the catalog row)", "NASA", "2024", "", "US-gov public domain",
           "GRCop-42 integral-channel chambers flew on Terran 1 (March 2023)"),
    Source("S7", "Relativity Space (section on Aeon 1)", "Wikipedia", "2026", "https://en.wikipedia.org/wiki/Aeon_1",
           "CC BY-SA (text, cited)", "Aeon 1: 23,000 lbf (100 kN) sea level and 25,400 lbf (113 kN) vacuum, LNG/LOX, "
           "GRCop, fewer than 100 parts; over 500 test firings on NASA Stennis E-3 by February 2022"),
]
d = {
    "thrust": Dim(23000 * 4.44822, "S6, S7: 23,000 lbf (100 kN) per engine, sea level", "nominal", unit="N"),
    "pc": Dim(6.9, "est.: 1,000 psi, typical of gas-generator LOX/methane engines of this class; not published",
              "+-30 %", unit="MPa"),
    "thrust_vac": Dim(25400 * 4.44822, "S7: 25,400 lbf (113 kN) in vacuum (S7 gives 23,000 lbf at sea level)",
                      "+-100 lbf (rounding)", unit="N"),
    "De": Dim(0.0, "derived: exit area = (F_vac - F_sl) / p_atm, from the S7 thrust pair (same chamber pressure)",
              "+-3 % (from the rounding of the two thrusts)"),
    "eps_sl": Dim(0.0, "derived: (De / Dt)^2", "+-15 %", unit="-"),
    "gamma": Dim(1.18, "est.: LOX/CH4 products", "+-0.02", unit="-"),
    "nozzle_eff": Dim(0.96, "est.", "+-0.02", unit="-"),
    "Dt": Dim(0.0, "derived: At = F / (Cf Pc), Cf at the sea-level area ratio above", "+-15 % (Pc)"),
    "eps_cu": Dim(4.0, "est.: GRCop chambers usually end near area ratio 3-5 at a flange for a nozzle extension",
                  "+-1.5", unit="-"),
    "CR": Dim(3.0, "est.: typical contraction ratio for a 100 mm-class throat", "2.5-4", unit="-"),
    "Lstar": Dim(1000.0, "est.: typical LOX/methane L* (0.9-1.2 m)", "+-200"),
    "conv_half_angle": Dim(30.0, "est.", "+-5 deg", unit="deg"),
    "R1_over_Rt": Dim(1.0, "est.", "", unit="-"), "R2_over_Rt": Dim(1.5, "est.: Rao convention", "", unit="-"),
    "Rd_over_Rt": Dim(0.382, "est.: Rao convention", "", unit="-"),
    "div_half_angle": Dim(28.0, "est.: initial expansion angle up to the copper chamber's exit", "+-5 deg", unit="deg"),
    "hot_wall": Dim(1.0, "plausible (NASA GRCop-42 chambers use about 0.8-1.0 mm), not published", "+-0.3"),
    "chan_h": Dim(3.0, "plausible, not published", "unknown"),
    "outer_wall": Dim(2.0, "plausible, not published", "+-0.5"),
    "chan_count": Dim(90, "plausible, not published", "unknown", unit="count"),
    "chan_w_barrel": Dim(2.4, "plausible, not published; about 1.4 mm at the throat", "unknown"),
    "manifold_w": Dim(16.0, "est.", "+-5"), "manifold_h": Dim(9.0, "est.", "+-3"),
    "inj_flange_t": Dim(14.0, "est.", "+-5"),
    "aft_flange_t": Dim(12.0, "est.: bolted flange for the nozzle extension", "+-4"),
    "aft_flange_w": Dim(22.0, "est.", "+-6"),
    "bolts": Dim(24, "est.", "+-6", unit="count"), "bolt_hole": Dim(6.6, "est.: M6 clearance", "+-1"),
    "inj_dome_h": Dim(70.0, "est.: injector head with LOX dome (printed per the catalog row)", "+-20"),
    "port_od": Dim(24.0, "est.", "+-6"), "port_bore": Dim(14.0, "est.", "+-4"),
    "lox_inlet_od": Dim(56.0, "est.: LOX inlet on the injector head", "+-12"),
}
F, PC = d["thrust"].value, d["pc"].value * 1e6
g, lam, pa_pc = d["gamma"].value, d["nozzle_eff"].value, 101325 / (d["pc"].value * 1e6)


def _cf(eps):
    lo, hi = 1.0001, 30.0
    f = lambda M: (1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M * M)) ** ((g + 1) / (2 * (g - 1))) - eps
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if f(mid) > 0 else (mid, hi)
    M = (lo + hi) / 2
    pr = (1 + (g - 1) / 2 * M * M) ** (-g / (g - 1))
    cfm = math.sqrt(2 * g * g / (g - 1) * (2 / (g + 1)) ** ((g + 1) / (g - 1)) * (1 - pr ** ((g - 1) / g)))
    return cfm + (pr - pa_pc) * eps


# exit area from the sea-level / vacuum thrust difference, then the throat from the vacuum thrust at the assumed Pc
Ae = (d["thrust_vac"].value - F) / 101325.0
De_sl = math.sqrt(4 * Ae / math.pi) * 1000
d["De"].value = round(De_sl, 1)
pa_pc_save = pa_pc
pa_pc = 0.0
Dt = De_sl / 3
for _ in range(200):
    cf_vac = lam * _cf((De_sl / Dt) ** 2)
    Dt = math.sqrt(4 * d["thrust_vac"].value / (cf_vac * PC) / math.pi) * 1000
pa_pc = pa_pc_save
d["eps_sl"].value = round((De_sl / Dt) ** 2, 2)
cf = lam * _cf(d["eps_sl"].value)
d["Dt"].value = round(Dt, 1)
d["Dt"].source = "derived: F_vac = Cf_vac Pc At at the area ratio set by the derived exit (solved together)"
Rt = Dt / 2
Re_cu = Rt * math.sqrt(d["eps_cu"].value)
Rc = Rt * math.sqrt(d["CR"].value)
args = (d["conv_half_angle"].value, d["R1_over_Rt"].value * Rt, d["R2_over_Rt"].value * Rt,
        d["Rd_over_Rt"].value * Rt, Re_cu)
Lc = lcyl_for_lstar(d["Lstar"].value, Rc, Rt, args, thd=d["div_half_angle"].value)
d["L_cyl"] = Dim(round(Lc, 1), "derived from L* on this contour", "follows L*")
wall, zt = contour(Rc, Rt, Lc, *args, thd=d["div_half_angle"].value, n_arc=4)
z_exit = wall[-1][0]
hw, hc, ow = d["hot_wall"].value, d["chan_h"].value, d["outer_wall"].value
t_all = hw + hc + ow
mw, mh = d["manifold_w"].value, d["manifold_h"].value
tfl, tafl = d["inj_flange_t"].value, d["aft_flange_t"].value
z_fwd = tfl + mw / 2 + 3.0
z_aft = z_exit - tafl - mw / 2 - 3.0
r_fl = Rc + hw + mh + ow + 8.0
r_afl = Re_cu + t_all + d["aft_flange_w"].value
flanges = [(0.0, tfl, Rc + 0.5, r_fl, 0, 0, 0),
           (z_exit - tafl, z_exit, Re_cu + 0.5, r_afl, int(d["bolts"].value), d["bolt_hole"].value,
            r_afl - d["aft_flange_w"].value / 2 + 2.0)]
ports = [(z_aft, 0.0, mh + ow + 18.0, d["port_od"].value, d["port_bore"].value),
         (z_aft, 180.0, mh + ow + 18.0, d["port_od"].value, d["port_bore"].value)]
H = d["inj_dome_h"].value
dome_out = (cq.Workplane("XZ").polyline([(0, 0), (r_fl, 0), (r_fl, -H * 0.35), (Rc * 0.55, -H * 0.85), (0, -H * 0.9)])
            .close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
dome_cav = (cq.Workplane("XZ").polyline([(0, -5.0), (Rc - 4.0, -5.0), (Rc - 4.0, -H * 0.30), (Rc * 0.45, -H * 0.70),
                                         (0, -H * 0.72)]).close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
lox_boss = cq.Solid.makeCylinder(d["lox_inlet_od"].value / 2, H * 0.45, cq.Vector(0, 0, -H * 1.30))
lox_bore = cq.Solid.makeCylinder(d["lox_inlet_od"].value / 2 - 5.0, H * 0.8, cq.Vector(0, 0, -H * 1.40))
chamber = regen_chamber(wall, hw, hc, ow, int(d["chan_count"].value), d["chan_w_barrel"].value, z_fwd, z_aft,
                        [(z_fwd, mw, mh), (z_aft, mw, mh)], flanges, ports,
                        extra_adds=[dome_out, lox_boss], extra_tools=[dome_cav, lox_bore])
w_throat = d["chan_w_barrel"].value * (Rt + hw + hc / 2) / (Rc + hw + hc / 2)
shape = cq.Workplane("XY").add(chamber)

part = Part(
    slug="relativity-aeon-1-engine",
    name="Relativity Space Aeon 1: printed GRCop-42 regeneratively cooled thrust chamber with injector head",
    catalog_id="relativity-aeon-1-engine",
    material="GRCop-42",
    process="LPBF",
    grade="D",
    grade_reason="the sea-level and vacuum thrusts (S7) fix the exit diameter; chamber pressure, contraction ratio, "
                 "L* and the copper chamber's extent are estimates and the inside is plausible, so this is an "
                 "envelope with the right topology.",
    sources=S,
    dims=d,
    plausible=["90 axial channels (2.4 mm wide in the barrel, about 1.4 mm at the throat, 3 mm tall) under a 1.0 mm "
               "hot wall", "the copper chamber ending at area ratio 4 with a bolted flange for a nozzle extension "
               "(not drawn)", "manifolds, ports and the domed injector head (element pattern not drawn)"],
    pins_down=[f"exit {De_sl:.0f} mm from the 2,400 lbf gap between the stated vacuum and sea-level thrusts (S7); "
               f"at an estimated 6.9 MPa the throat is {Dt:.0f} mm and the area ratio {d['eps_sl'].value:.1f} (nine "
               "such exits fit the 2.3 m stage, S6)", "GRCop-42 by powder bed fusion with "
               "integral channels, developed with NASA MSFC (S1, S5)"],
    still_guessed=["chamber pressure (so the throat, +-15 %)", "all lengths and the split between the copper chamber "
                   "and the nozzle extension", "every wall and channel", "the turbopump, gas generator and valves "
                   "are not drawn"],
    min_wall=hw,
    min_hole=round(w_throat, 2),
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Aeon 1 is Relativity Space's 100 kN LOX/methane gas-generator engine: nine on Terran 1's first stage and a "
         "vacuum version on the second. Its thrust chamber is printed in NASA's GRCop-42 copper alloy with integral "
         "cooling channels, developed with NASA Marshall under Space Act Agreements and hot-fired at Stennis (S1). "
         "Terran 1 flew once, on 22 March 2023; the first stage performed nominally (S6).",
    method=f"""
1. Thrust 23,000 lbf at sea level and 25,400 lbf in vacuum (S7). At the same chamber pressure the difference is the
   ambient pressure times the exit area, so the exit is {De_sl:.0f} mm across.
2. Chamber pressure is not published; 6.9 MPa (1,000 psi) is assumed. The throat then follows from the vacuum
   thrust with the ideal vacuum Cf (gamma 1.18) times 0.96 at the area ratio of that exit: Dt = {Dt:.0f} mm, area
   ratio {d['eps_sl'].value:.1f}.
3. Contraction ratio 3, L* 1.0 m and a 28 deg initial expansion up to area ratio 4, where a GRCop chamber
   typically meets its nozzle extension; the barrel length follows from L*.
4. Channels, manifolds, flanges and the injector head are plausible shapes only.
""",
    section_suggestion="a 100 mm arc of the throat region's channel wall, 10 mm tall, on the T3 plate",
    print_note="""
At about 320 mm across and 450 mm long the chamber is far beyond FT-1. A full-size channel-wall arc (10 mm tall)
on the T3 plate tests 1.4-2.4 mm channels under a 1 mm wall. GRCop-42 is not an FT-1 alloy yet; CuCrZr or 316L
stand in for geometry checks.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.1, angtol=0.3)
