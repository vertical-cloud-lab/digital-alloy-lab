"""SpaceX SuperDraco regeneratively cooled combustion chamber (DMLS Inconel, Crew Dragon launch-abort and landing
engine). Reconstruction for issue 430: exit diameter, thrust, mass flow and exhaust velocity from the FAA DragonFly
noise study (US government record), chamber pressure from press, proportions from SpaceX's CC0 photos.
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


IN = 25.4
LBF = 4.44822
PSI = 6894.76
S = [
    Source("S1", "SuperDraco", "Wikipedia (citing SpaceX releases of 2014-05-27 and 2014-07-31 and NASASpaceflight "
           "2014-05-29)", "2026", "https://en.wikipedia.org/wiki/SuperDraco", "CC BY-SA (text, cited)",
           "16,000 lbf sea level, 1,000 psi chamber pressure, Isp 235 s, throttle 100-20 %, Inconel DMLS, "
           "regeneratively cooled, over 80 firings and 300 s by July 2014; SpaceX's CEO's 'hourglass chamber whose wall is "
           "entirely internal cooling channels' (2015 talk)"),
    Source("S3", "SpaceX tests 3D printed SuperDraco thruster", "Digital Engineering 24/7", "2014-06",
           "https://www.digitalengineering247.com/article/spacex-tests-3d-printed-superdraco-thruster",
           "copyrighted, cited only", "16,000 lbf per engine; printed Inconel combustion chamber"),
    Source("S7", "SuperDraco engine pod on display at SpaceX Hawthorne (File:SuperDraco engine jet pack.jpg)",
           "SpaceX (via Wikimedia Commons)", "2014-05-29",
           "https://commons.wikimedia.org/wiki/File:SuperDraco_engine_jet_pack.jpg", "CC0 (SpaceX release)",
           "a two-engine pod with the frame cut away: injector crown, barrel with a circumferential band, throat "
           "behind the frame cross-member, nozzle exits with matte printed lips inside polished shrouds; "
           "barrel-to-exit proportion (committed, downsized)"),
    Source("S8", "SuperDraco rocket engines at SpaceX Hawthorne facility (Flickr 16789102495)",
           "SpaceX (via Wikimedia Commons)", "2014-05-29",
           "https://commons.wikimedia.org/wiki/File:SuperDraco_rocket_engines_at_SpaceX_Hawthorne_facility_(16789102495).jpg",
           "CC0 (SpaceX release)", "second view of the same pod: the exit lips and the nozzle shrouds"),
    Source("S9", "Noise Study in Support of the EA for Issuing an Experimental Permit to SpaceX for Operation of the "
           "DragonFly Vehicle at McGregor Test Site, TX (Draft EA, Appendix A)", "FAA Office of Commercial Space "
           "Transportation (Blue Ridge Research and Consulting)", "2014-05",
           "https://www.faa.gov/about/office_org/headquarters_offices/ast/media/20140513_DragonFly_DraftEA_Appendices%28reduced%29.pdf",
           "US government record (public)",
           "Table 4 p. 12: nozzle exit diameter 20 cm (8.0 in), exhaust velocity 2,300 m/s, mass flow 31 kg/s at "
           "15,325 lbf, 16,400 lbf maximum; Table 3: DragonFly 3.7 m diameter"),
    Source("S10", "SuperDraco hot fire on the McGregor test stand (KSC-20180102-PH_SPX01_0005)", "SpaceX via NASA "
           "(Wikimedia Commons)", "2014-05-21",
           "https://commons.wikimedia.org/wiki/File:SpaceX_superdraco_on_a_test_stand_KSC-20180102-PH_SPX01_0005~orig.jpg",
           "CC0 (SpaceX release)", "single engine wrapped in foil: bulbous barrel, short convergence, nozzle"),
]
d = {
    "thrust": Dim(16000, "S1 (SpaceX 2014 release): 16,000 lbf sea level; S9 Table 4 gives 16,400 lbf maximum",
                  "nominal", unit="lbf"),
    "pc": Dim(1000, "S1 (citing NASASpaceflight 2014-05-29): 6.9 MPa (1,000 psi)", "+-10 % (secondary source)",
              unit="psia"),
    "De": Dim(8.0 * IN, "S9 Table 4: nozzle exit diameter 20 cm (8.0 in) (stated)", "+-0.1 in"),
    "ve": Dim(2300, "S9 Table 4: exhaust velocity 2,300 m/s (S1: Isp 235 s sea level)", "", unit="m/s"),
    "mdot": Dim(31, "S9 Table 4: mass flow 31 kg/s per engine at 15,325 lbf", "", unit="kg/s"),
    "gamma": Dim(1.24, "est.: NTO/MMH combustion products", "+-0.02", unit="-"),
    "nozzle_eff": Dim(0.93, "est.: divergence, friction and short-nozzle factor on the ideal sea-level Cf; the stated "
                            "Isp (235 s) is only about 86 % of ideal, so the losses are split between Cf and c*",
                      "+-0.03 (Dt 94-99 mm)", unit="-"),
    "cstar_ideal": Dim(1720, "est.: ideal c* of NTO/MMH near O/F 1.65 at 1,000 psia (standard tables)", "+-30",
                       unit="m/s"),
    "Dt": Dim(0.0, "derived: At = F / (Cf Pc), with Cf the sea-level thrust coefficient at the area ratio set by "
                   "the stated exit diameter (solved together)", "+-5 %"),
    "eps": Dim(0.0, "derived: (De / Dt)^2", "+-10 %", unit="-"),
    "Dc_over_De": Dim(0.82, "S7 and S10 photos: the barrel is about 0.8 of the exit lip's width after allowing for "
                            "perspective", "+-0.08", unit="-"),
    "Lstar": Dim(0.80 * 1000, "est.: typical NTO/MMH L* (0.76-0.89 m)", "+-0.1 m"),
    "conv_half_angle": Dim(30.0, "est.: S10 shows a short, steep convergence", "+-5 deg", unit="deg"),
    "R1_over_Rt": Dim(1.0, "est.", "0.5-1.5", unit="-"),
    "R2_over_Rt": Dim(1.5, "est.: Rao convention", "", unit="-"),
    "Rd_over_Rt": Dim(0.382, "est.: Rao convention", "", unit="-"),
    "bell_theta_n": Dim(30.0, "est.", "+-5 deg", unit="deg"),
    "bell_theta_e": Dim(8.0, "est.: S7 shows a nozzle that is nearly straight near the exit", "+-4 deg", unit="deg"),
    "bell_len_frac": Dim(0.80, "est.: 80 % bell", "+-0.1", unit="-"),
    "hot_wall": Dim(1.0, "plausible, not published", "+-0.3"),
    "chan_h": Dim(2.5, "plausible, not published", "unknown"),
    "outer_wall": Dim(1.5, "plausible, not published", "+-0.5"),
    "chan_count": Dim(72, "plausible, not published (S1: the wall is 'entirely internal cooling channels')",
                      "unknown", unit="count"),
    "chan_w_barrel": Dim(3.0, "plausible, not published; narrows to about 1.6 mm at the throat", "unknown"),
    "manifold_w": Dim(14.0, "est.", "+-4"),
    "manifold_h": Dim(8.0, "est.", "+-3"),
    "fwd_flange_t": Dim(12.0, "est.: injector flange", "+-4"),
    "fwd_flange_extra": Dim(18.0, "est.: flange rim beyond the manifold", "+-6"),
    "bolts": Dim(16, "est.", "+-4", unit="count"),
    "bolt_hole": Dim(6.6, "est.: M6 clearance", "+-1"),
    "exit_lip_t": Dim(6.0, "est.: the matte lip at the exit in S7", "+-2"),
    "exit_lip_w": Dim(5.0, "est.", "+-2"),
    "inlet_port_od": Dim(20.0, "est.: boss for a 1/2 in fuel line", "+-5"),
    "inlet_port_bore": Dim(10.0, "est.", "+-3"),
}
# ---- throat from thrust, chamber pressure and the stated exit diameter
F = d["thrust"].value * LBF
PC = d["pc"].value * PSI
De = d["De"].value
g, lam, pa_pc = d["gamma"].value, d["nozzle_eff"].value, 14.696 / d["pc"].value


def _cf(eps):
    lo, hi = 1.0001, 20.0
    f = lambda M: (1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M * M)) ** ((g + 1) / (2 * (g - 1))) - eps
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if f(mid) > 0 else (mid, hi)
    M = (lo + hi) / 2
    pr = (1 + (g - 1) / 2 * M * M) ** (-g / (g - 1))
    cfm = math.sqrt(2 * g * g / (g - 1) * (2 / (g + 1)) ** ((g + 1) / (g - 1)) * (1 - pr ** ((g - 1) / g)))
    return cfm + (pr - pa_pc) * eps


Dt = De / 2
for _ in range(100):
    eps = (De / Dt) ** 2
    cf = lam * _cf(eps)
    Dt = math.sqrt(4 * F / (cf * PC) / math.pi) * 1000
eps = (De / Dt) ** 2
d["Dt"].value = round(Dt, 1)
d["eps"].value = round(eps, 2)
# c* implied by the S9 mass flow (31 kg/s at 15,325 lbf), scaled to the 16,000 lbf design point
cstar_check = PC * math.pi / 4 * (Dt / 1000) ** 2 / (d["mdot"].value * F / (15325 * LBF))
cstar_frac = cstar_check / d["cstar_ideal"].value
Rt, Re = Dt / 2, De / 2
Dc = d["Dc_over_De"].value * De
Rc = Dc / 2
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
tfl = d["fwd_flange_t"].value
z_fwd = tfl + mw / 2 + 3.0
z_aft = z_exit - d["exit_lip_t"].value - mw / 2 - 3.0
r_fl_out = Rc + hw + mh + ow + d["fwd_flange_extra"].value
flanges = [(0.0, tfl, Rc + 0.5, r_fl_out, int(d["bolts"].value), d["bolt_hole"].value,
            r_fl_out - d["fwd_flange_extra"].value / 2),
           (z_exit - d["exit_lip_t"].value, z_exit, Re + 0.5, Re + t_all + d["exit_lip_w"].value, 0, 0, 0)]
ports = [(z_aft, 0.0, mh + ow + 18.0, d["inlet_port_od"].value, d["inlet_port_bore"].value),
         (z_fwd, 180.0, mh + ow + 14.0, d["inlet_port_od"].value * 0.8, d["inlet_port_bore"].value * 0.8)]
chamber = regen_chamber(wall, hw, hc, ow, int(d["chan_count"].value), d["chan_w_barrel"].value, z_fwd, z_aft,
                        [(z_fwd, mw, mh), (z_aft, mw, mh)], flanges, ports)
CR = (Rc / Rt) ** 2
Lstar_check = chamber_volume(wall, zt) / (math.pi * Rt * Rt)
w_throat = d["chan_w_barrel"].value * (Rt + hw + hc / 2) / (Rc + hw + hc / 2)
shape = cq.Workplane("XY").add(chamber)

part = Part(
    slug="spacex-superdraco-chamber",
    name="SpaceX SuperDraco regeneratively cooled combustion chamber (DMLS Inconel, Crew Dragon abort engine)",
    catalog_id="spacex-superdraco-chamber",
    material="IN718",
    process="LPBF",
    grade="C",
    grade_reason="the nozzle exit diameter (8.0 in), thrust, mass flow and exhaust velocity are stated in an FAA "
                 "record (S9) and the chamber pressure in press (S1); the throat follows from them, and the barrel "
                 "is scaled from SpaceX's CC0 photos against the exit; lengths, walls and channels are estimates.",
    sources=S,
    dims=d,
    plausible=["72 axial channels (3.0 mm wide in the barrel, about 1.6 mm at the throat, 2.5 mm tall) under a "
               "1.0 mm hot wall, running the full length (S1 says the wall is 'entirely internal cooling channels', "
               "but no section is public)", "coolant inlet manifold near the exit and outlet manifold behind the "
               "injector flange, with one radial port each", "injector flange size and 16 M6 bolts",
               "IN718: SpaceX says only 'Inconel'"],
    pins_down=[f"exit diameter 8.0 in (S9); with 16,000 lbf at 1,000 psia the throat is {Dt:.1f} mm and the area "
               f"ratio {eps:.2f} (sea-level Cf {cf:.3f})",
               f"cross-check: the stated 31 kg/s then gives c* = {cstar_check:.0f} m/s, {100 * cstar_frac:.0f} % of "
               "the ideal NTO/MMH value, plausible with fuel-film cooling; putting all the loss in c* or all in the "
               "nozzle moves the throat between about 94 and 99 mm",
               f"barrel {Dc:.0f} mm (contraction ratio {CR:.2f}) from the photos; an hourglass printed in one piece "
               "from injector flange to exit (S1, S7: the matte printed lip shows inside the pod's polished shroud)"],
    still_guessed=[f"L* (0.80 m) and so the barrel length ({Lc:.0f} mm) and overall length ({z_exit:.0f} mm)",
                   "nozzle contour (80 % bell)", "every wall and channel size", "the injector, valves and igniter "
                   "above the flange are not drawn"],
    min_wall=hw,
    min_hole=round(w_throat, 2),
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Combustion chamber of SpaceX's SuperDraco, the NTO/MMH engine of Crew Dragon's launch-abort system (eight "
         "per capsule in four two-engine pods, 16,000 lbf each, throttling 100-20 %). The printed Inconel chamber is "
         "regeneratively cooled and runs from the injector flange to the nozzle exit, which sits flush with the "
         "pod's shroud on the capsule wall. Qualified 2014 (over 80 firings, over 300 s); pad abort May 2015, "
         "in-flight abort January 2020 (S1).",
    method=f"""
1. S9 (the FAA's DragonFly noise study, Table 4) states the exit diameter, 20 cm (8.0 in), the exhaust velocity
   (2,300 m/s) and the mass flow (31 kg/s at 15,325 lbf). S1 gives 16,000 lbf and 1,000 psia.
2. The throat is solved from F = Cf Pc At, with Cf the ideal sea-level thrust coefficient (gamma 1.24) at the area
   ratio the 8.0 in exit gives, times 0.93 for divergence, friction and the short nozzle: Dt = {Dt:.1f} mm, area
   ratio {eps:.2f}. The stated mass flow then implies c* = {cstar_check:.0f} m/s ({100 * cstar_frac:.0f} % of
   ideal), which fits a film-cooled hypergolic engine whose stated Isp (235 s) is about 86 % of ideal. Putting all
   of that loss in the nozzle or all in c* bounds the throat at about 94 and 99 mm.
3. The barrel is 0.82 of the exit lip's diameter in SpaceX's CC0 photos of the pod (S7, S10), giving
   {Dc:.0f} mm and a contraction ratio of {CR:.2f}. The barrel length follows from an estimated L* of 0.80 m.
4. Convergence (30 deg), throat radii (1.5 and 0.382 Rt) and an 80 % bell (30 to 8 deg) are standard estimates.
5. Channels, manifolds, flange and ports are plausible: S1 records SpaceX's CEO describing an hourglass chamber whose wall
   is entirely cooling channels, which is what is drawn, but no section is public.
""",
    section_suggestion="a 100 mm arc of the barrel's channel wall, 10 mm tall (72 channels of 3 x 2.5 mm under a "
                       "1 mm hot wall), on the T3 plate",
    print_note="""
At about 225 mm across and 440 mm long the chamber is far beyond FT-1 (best whole-part scale about 0.03). Useful
prints:
- **Channel-wall coupon, full size:** a 100 mm arc of the barrel wall, 10 mm tall, with 3 x 2.5 mm channels under
  a 1 mm hot wall, on the T3 plate; check that powder clears from 10 mm channels before trying longer ones.
- **Throat ring at 0.4 scale** (about 40 mm across) on the D40 plate as a geometry check of the steep convergence.
The real part is Inconel; IN718 is an FT-1 candidate alloy, AlSi10Mg or 316L stand in for geometry checks.
""",
    images=[("ref-superdraco-pod-cc0.jpg", "S7", "CC0 (SpaceX release via Wikimedia Commons)",
             "two-engine SuperDraco pod, frame open: injector crowns, barrels, exit lips (downsized to 1100 px)")],
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.1, angtol=0.3)
