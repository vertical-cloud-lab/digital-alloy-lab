"""Ursa Major Hadley (5,000 lbf LOX/kerosene oxygen-rich staged combustion): printed GRCop-42 regeneratively cooled
thrust chamber with its injector head; the same construction scaled up gives Ripley (35,000-50,000 lbf).
Reconstruction for issue 430 from stated thrust with an estimated chamber pressure; grade D.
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
    Source("S1", "Ursa Major delivers its first copper-based 3D printed engine", "TCT Magazine", "2023",
           "https://www.tctmagazine.com/additive-manufacturing-3d-printing-news/ursa-major-delivers-its-first-copper-based-3d-printed-engine/",
           "copyrighted, cited only", "GRCop-42 (Cu-Cr-Nb) printed thrust chambers; Ripley hot fire at 35,000 lbf "
           "raised to 50,000 lbf; EOS partnership"),
    Source("S2", "Ursa Major Technologies (company and engine pages)", "Ursa Major / Wikipedia", "2026",
           "https://en.wikipedia.org/wiki/Ursa_Major_Technologies", "CC BY-SA (text, cited)",
           "Hadley: 5,000 lbf LOX/kerosene oxygen-rich staged combustion engine"),
]
d = {
    "thrust": Dim(5000 * 4.44822, "S2: 5,000 lbf (Hadley), taken at sea level", "nominal", unit="N"),
    "pc": Dim(8.3, "est.: 1,200 psi, plausible for a small oxygen-rich staged-combustion engine; not published",
              "+-30 %", unit="MPa"),
    "eps_sl": Dim(14.0, "est.: sea-level nozzle area ratio at 8 MPa", "+-4", unit="-"),
    "gamma": Dim(1.20, "est.: LOX/RP-1 products", "+-0.02", unit="-"),
    "nozzle_eff": Dim(0.96, "est.", "+-0.02", unit="-"),
    "Dt": Dim(0.0, "derived: At = F / (Cf Pc), Cf at the sea-level area ratio above", "+-15 % (Pc)"),
    "eps_cu": Dim(5.0, "est.: copper chamber drawn to area ratio 5 at a flange for a nozzle extension",
                  "+-2", unit="-"),
    "CR": Dim(4.0, "est.: typical contraction ratio for a 40 mm-class throat", "3-6", unit="-"),
    "Lstar": Dim(1000.0, "est.: typical LOX/kerosene L* (1.0-1.3 m)", "+-200"),
    "conv_half_angle": Dim(30.0, "est.", "+-5 deg", unit="deg"),
    "R1_over_Rt": Dim(1.0, "est.", "", unit="-"), "R2_over_Rt": Dim(1.5, "est.: Rao convention", "", unit="-"),
    "Rd_over_Rt": Dim(0.382, "est.: Rao convention", "", unit="-"),
    "div_half_angle": Dim(28.0, "est.: initial expansion angle up to the copper chamber's exit", "+-5 deg", unit="deg"),
    "hot_wall": Dim(0.8, "plausible (NASA GRCop-42 chambers use about 0.8-1.0 mm), not published", "+-0.3"),
    "chan_h": Dim(2.0, "plausible, not published", "unknown"),
    "outer_wall": Dim(1.5, "plausible, not published", "+-0.5"),
    "chan_count": Dim(48, "plausible, not published", "unknown", unit="count"),
    "chan_w_barrel": Dim(1.8, "plausible, not published; about 1.0 mm at the throat", "unknown"),
    "manifold_w": Dim(10.0, "est.", "+-4"), "manifold_h": Dim(6.0, "est.", "+-2"),
    "inj_flange_t": Dim(10.0, "est.", "+-4"),
    "aft_flange_t": Dim(8.0, "est.: bolted flange for the nozzle extension", "+-3"),
    "aft_flange_w": Dim(14.0, "est.", "+-5"),
    "bolts": Dim(16, "est.", "+-4", unit="count"), "bolt_hole": Dim(5.5, "est.: M5 clearance", "+-1"),
    "inj_dome_h": Dim(40.0, "est.: injector head; in an ORSC engine the oxygen-rich turbine exhaust enters here", "+-15"),
    "port_od": Dim(14.0, "est.", "+-4"), "port_bore": Dim(7.0, "est.", "+-2"),
    "lox_inlet_od": Dim(34.0, "est.: hot oxidizer-rich gas inlet on the injector head", "+-10"),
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


cf = lam * _cf(d["eps_sl"].value)
Dt = math.sqrt(4 * F / (cf * PC) / math.pi) * 1000
d["Dt"].value = round(Dt, 1)
Rt = Dt / 2
Re_cu = Rt * math.sqrt(d["eps_cu"].value)
De_sl = Dt * math.sqrt(d["eps_sl"].value)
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
dome_cav = (cq.Workplane("XZ").polyline([(0, -4.0), (Rc - 3.0, -4.0), (Rc - 3.0, -H * 0.30), (Rc * 0.45, -H * 0.70),
                                         (0, -H * 0.72)]).close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
lox_boss = cq.Solid.makeCylinder(d["lox_inlet_od"].value / 2, H * 0.45, cq.Vector(0, 0, -H * 1.30))
lox_bore = cq.Solid.makeCylinder(d["lox_inlet_od"].value / 2 - 4.0, H * 0.8, cq.Vector(0, 0, -H * 1.40))
chamber = regen_chamber(wall, hw, hc, ow, int(d["chan_count"].value), d["chan_w_barrel"].value, z_fwd, z_aft,
                        [(z_fwd, mw, mh), (z_aft, mw, mh)], flanges, ports,
                        extra_adds=[dome_out, lox_boss], extra_tools=[dome_cav, lox_bore])
w_throat = d["chan_w_barrel"].value * (Rt + hw + hc / 2) / (Rc + hw + hc / 2)
shape = cq.Workplane("XY").add(chamber)

# Ripley at 50,000 lbf (S1) with the same assumptions would have a throat sqrt(10) larger
Dt_ripley = Dt * math.sqrt(50000 / 5000)
part = Part(
    slug="ursa-major-hadley-ripley-copper-chambers",
    name="Ursa Major Hadley 5,000 lbf ORSC engine: printed GRCop-42 regeneratively cooled thrust chamber with injector head (Ripley is the 35-50k lbf scale-up)",
    catalog_id="ursa-major-hadley-ripley-copper-chambers",
    material="GRCop-42",
    process="LPBF",
    grade="D",
    grade_reason="only thrust, propellants, cycle and alloy are public (S1, S2); chamber pressure, area ratios, "
                 "contraction ratio and L* are typical estimates, so this is an envelope with the right topology.",
    sources=S,
    dims=d,
    plausible=["48 axial channels (1.8 mm wide in the barrel, about 1.0 mm at the throat, 2 mm tall) under a 0.8 mm "
               "hot wall", "the copper chamber ending at area ratio 5 with a bolted flange for a nozzle extension",
               "manifolds, ports and the injector head (element pattern not drawn)"],
    pins_down=[f"5,000 lbf at an estimated 8.3 MPa and area ratio 14: throat {Dt:.0f} mm, sea-level exit "
               f"{De_sl:.0f} mm", f"Ripley at 50,000 lbf with the same assumptions: throat about {Dt_ripley:.0f} mm",
               "printed GRCop-42 thrust chambers (S1)"],
    still_guessed=["chamber pressure (so the throat, +-15 %)", "all lengths", "every wall and channel",
                   "the preburner, turbopump and valves are not drawn"],
    min_wall=hw,
    min_hole=round(w_throat, 2),
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Hadley is Ursa Major's 5,000 lbf LOX/kerosene oxygen-rich staged-combustion engine for small launch and "
         "hypersonic test vehicles; Ripley is the 35,000-50,000 lbf engine built the same way. Both use thrust "
         "chambers printed in NASA's GRCop-42 copper alloy with integral cooling channels (S1). Ripley's first "
         "iteration was hot-fired in 2021 at 35,000 lbf and later raised to 50,000 lbf (S1).",
    method=f"""
1. Thrust 5,000 lbf (S2), taken at sea level. Chamber pressure is not published; 8.3 MPa (1,200 psi) is assumed for
   a small oxygen-rich staged-combustion engine, with a sea-level area ratio of 14.
2. Throat from At = F / (Cf Pc), ideal sea-level Cf (gamma 1.20) times 0.96: Dt = {Dt:.0f} mm.
3. Contraction ratio 4, L* 1.0 m and a 28 deg initial expansion to area ratio 5, where the copper chamber is drawn
   ending at a flange; the barrel length follows from L*.
4. Channels, manifolds, flanges and the injector head are plausible shapes only.
""",
    section_suggestion="the throat region (about 60 mm outside) as a 10 mm-tall ring on the T3 plate is too wide; a "
                       "half ring (about 60 x 30 mm) with 1.0 mm channels fits",
    print_note="""
At about 140 mm across and 300 mm long the chamber is beyond FT-1. A full-size half ring of the throat (10 mm tall)
on the T3 plate tests 1.0 mm channels under a 0.8 mm wall, close to FT-1's limits; the whole chamber at about 0.12x
fits the D40 plate as a shape model. GRCop-42 is not an FT-1 alloy yet.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.3)
