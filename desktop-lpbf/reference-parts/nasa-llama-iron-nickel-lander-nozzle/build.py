"""NASA MSFC LLAMA (Long Life Additively Manufactured Assembly) 7K lbf LOX/methane regeneratively cooled
nozzle, laser-powder DED NASA HR-1 with straight axial channels and welded 304L manifolds.
Reconstruction for issue 430. Every number is a Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
# ---- regen-chamber helpers (shared text pasted into each wave-1B build.py; refpart.py is not edited) ----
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
    """Offset a (z, r) wall polyline outward by a normal distance d (r + d / cos(local slope)); z is kept, so the
    result is still single-valued in z and never self-intersects."""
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


def channels(wall, z0, z1, hw, hc, width, r_ref, n, phase=0.0):
    """n axial coolant channels following the wall contour between z0 and z1: hot wall hw, height hc, and a
    constant angular width set so the channel is `width` wide at radius r_ref (so it narrows toward the throat,
    as real channels do). Returns a list of solids (tools for one boolean cut)."""
    seg = clip(wall, z0, z1)
    a, b = offset(seg, hw), offset(seg, hw + hc)
    ang = math.degrees(width / r_ref)
    one = band(a, b, ang, -ang / 2)
    return [one.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), phase + k * 360.0 / n) for k in range(n)]


def bolt_holes(z0, z1, rbc, dh, n, phase=0.0):
    out = []
    for k in range(n):
        a = math.radians(phase + k * 360.0 / n)
        out.append(cq.Workplane("XY").workplane(offset=z0).center(rbc * math.cos(a), rbc * math.sin(a))
                   .circle(dh / 2).extrude(z1 - z0).val())
    return out
# ---- end of helpers ----


def shell(wall, z0, z1, d0, d1):
    """Contour-following shell between normal offsets d0 and d1 of the wall, from z0 to z1 (bosses, manifolds)."""
    seg = clip(wall, z0, z1)
    return band(offset(seg, d0), offset(seg, d1))


def bezier_wall(z0, r0, th0, z1, r1, th1, n=10):
    """Quadratic-Bezier nozzle wall from (z0, r0) at angle th0 to (z1, r1) at angle th1 (deg), as (z, r) points."""
    m0, m1 = math.tan(math.radians(th0)), math.tan(math.radians(th1))
    zq = (r1 - r0 + m0 * z0 - m1 * z1) / (m0 - m1)
    rq = r0 + m0 * (zq - z0)
    return [((1 - s) ** 2 * z0 + 2 * (1 - s) * s * zq + s ** 2 * z1, (1 - s) ** 2 * r0 + 2 * (1 - s) * s * rq + s ** 2 * r1)
            for s in (i / n for i in range(n + 1))]


def build_nozzle(d, iw, sector_deg=None):
    """Channel-wall nozzle from an inlet-to-exit wall polyline: band (hot wall, channel, outer wall), forward flange
    with bolts, forward (outlet) and aft (inlet) manifolds as bosses with annular cavities, axial channels between the
    manifolds (all of them, or only those inside a representative sector)."""
    z0, z1 = iw[0][0], iw[-1][0]
    hw, hc, ow = d["hot_wall"].value, d["chan_h"].value, d["outer_wall"].value
    t_all = hw + hc + ow
    outer = offset(iw, t_all)
    body = band(iw, outer)
    mw, mh, tf = d["manifold_w"].value, d["manifold_h"].value, d["flange_t"].value
    zc_f, zc_a = z0 + tf + mw / 2 + 3.0, z1 - mw / 2 - 3.0
    adds, tools = [], []
    for zc in (zc_f, zc_a):
        adds.append(shell(iw, zc - mw / 2 - 3.0, min(zc + mw / 2 + 3.0, z1), 0.5, hw + mh + ow))
        tools.append(shell(iw, zc - mw / 2, zc + mw / 2, hw + 0.25, hw + mh))
    adds.append(ring(z0, z0 + tf, r_at(iw, z0 + tf) + 0.5, d["flange_od"].value / 2))
    body = body.fuse(*adds).clean()
    n = int(d["chan_count"].value)
    ch = channels(iw, zc_f, zc_a, hw, hc, d["chan_w_inlet"].value, iw[0][1] + hw + hc / 2, n)
    if sector_deg:
        ch = ch[:max(1, int(round(n * sector_deg / 360.0)))]
    tools += ch
    nb = int(d["bolts"].value)
    tools += bolt_holes(z0 - 1, z0 + tf + 1, (d["flange_od"].value / 2 + r_at(outer, z0 + tf)) / 2, d["bolt_hole"].value, nb)
    return body.cut(*tools), t_all

S = [
    Source("S5", "Process Development and Hot-fire Testing of Additively Manufactured NASA HR-1 for Liquid Rocket Engine "
           "Applications (AIAA 2021, NTRS copy)", "NASA MSFC", "2021", "https://ntrs.nasa.gov/citations/20210018424",
           "US-gov public domain", "LLAMA section: 7K lbf, 750 psig target, MR 3.0, straight axial variable-width "
           "channels with constant land and hot wall, deposited bell-end up in about 11 days, 304L forged manifolds "
           "(EB-welded forward, TIG-welded aft), CM/CMP hot wall; LP-DED minimum wall 0.040 in; Figs. 15-18"),
    Source("S2", "Extreme environment hot-fire of LLAMA GRCop-42 liner (AIAA 2021-3233)", "AIAA (NASA MSFC authors)",
           "2021", "https://doi.org/10.2514/6.2021-3233", "copyrighted, cited only", "LLAMA TCA context"),
]
d = {
    "thrust": Dim(7000, "S5: 7K-lbf lander-class (stated)", "nominal", unit="lbf"),
    "pc": Dim(764.7, "S5: target chamber pressure 750 psig (stated) = 764.7 psia", "", unit="psia"),
    "cf": Dim(1.55, "est.: sea-level test with this nozzle", "+-0.08", unit="-"),
    "Dt": Dim(0.0, "derived: At = F / (Cf Pc)", "+-3 %"),
    "eps_attach": Dim(4.0, "est.: bolted joint to the GRCop-42 chamber aft of the throat (S5 Fig. 18)", "+-1.5", unit="-"),
    "eps_exit": Dim(9.0, "est.: sea-level test at 750 psig", "+-3", unit="-"),
    "inlet_angle": Dim(24.0, "est.", "+-5 deg", unit="deg"), "exit_angle": Dim(10.0, "est.", "+-4 deg", unit="deg"),
    "length": Dim(200.0, "est.: plausible bell length", "+-50"),
    "hot_wall": Dim(1.0, "S5: LP-DED minimum wall 0.040 in (1 mm), constant hot wall (stated as typical)", "+-0.3"),
    "chan_h": Dim(2.5, "est.", "unknown"), "outer_wall": Dim(1.5, "est.", "+-0.5"),
    "chan_w_inlet": Dim(1.5, "est.: S5 says variable width with constant land", "unknown"),
    "chan_count": Dim(120, "plausible, not published", "unknown", unit="count"),
    "manifold_w": Dim(16.0, "est.", "+-5"), "manifold_h": Dim(12.0, "est.", "+-4"),
    "flange_od": Dim(8.0 * IN, "est.: bolted to the chamber (S5)", "+-1 in"), "flange_t": Dim(16.0, "est.", "+-5"),
    "bolts": Dim(16, "est.", "+-4", unit="count"), "bolt_hole": Dim(0.41 * IN, "est.: 3/8 in bolts", ""),
}
Dt = math.sqrt(4 * d["thrust"].value / (d["cf"].value * d["pc"].value) / math.pi) * IN
d["Dt"].value = round(Dt, 2)
r0, r1 = Dt / 2 * math.sqrt(d["eps_attach"].value), Dt / 2 * math.sqrt(d["eps_exit"].value)
iw = bezier_wall(0.0, r0, d["inlet_angle"].value, d["length"].value, r1, d["exit_angle"].value, n=10)
noz, t_all = build_nozzle(d, iw)
shape = cq.Workplane("XY").add(noz)
part = Part(
    slug="nasa-llama-iron-nickel-lander-nozzle",
    name="NASA MSFC LLAMA 7K lbf LOX/methane channel-cooled nozzle (laser-powder DED NASA HR-1)",
    catalog_id="nasa-llama-iron-nickel-lander-nozzle",
    material="NASA HR-1",
    process="DED-powder",
    grade="D",
    grade_reason="thrust and chamber pressure are stated (S5) and give the throat; the attach and exit area ratios, "
                 "length, channel count and manifold sizes are plausible; the layout (straight axial channels, "
                 "constant land and hot wall, welded manifolds at both ends, bolted to the chamber) follows S5.",
    sources=S,
    dims=d,
    plausible=["attach area ratio 4 and exit area ratio 9; a 200 mm bell", "120 straight axial channels (1.5 mm wide "
               "at the inlet, growing with radius; 2.5 mm deep)", "manifolds drawn integral (304L forgings EB- and "
               "TIG-welded on the real part)", "flange and bolt pattern"],
    pins_down=[f"throat {Dt / IN:.2f} in from 7,000 lbf at 750 psig with Cf 1.55", "straight axial channels, variable "
               "width, constant land and hot wall; smooth hot wall finished by CM/CMP (S5)",
               "deposited bell-end up in about 11 days on a trunnion table, no supports (S5)"],
    still_guessed=["all nozzle dimensions beyond the throat"],
    min_wall=d["hot_wall"].value,
    min_hole=d["chan_w_inlet"].value,
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Regeneratively cooled (methane) nozzle of NASA's LLAMA lander-class test assembly on MSFC Test Stand 115: "
         "bolted aft of an L-PBF GRCop-42 chamber with an L-PBF pentad injector and compact augmented spark igniter, "
         "with its own methane inlet and an outlet dumped to the burn stack; test series PK058/PK129 above 650 psig, "
         "MR 2.65-3.19, in 15 s cycles (S5).",
    method="""
1. Throat from S5's 7K lbf and 750 psig with Cf 1.55 (estimate): 2.74 in.
2. Attach at area ratio 4 and exit at 9 (estimates) with a 200 mm quadratic-Bezier bell.
3. Hot wall 1 mm (S5's LP-DED minimum wall); straight axial channels, manifolds at both ends, bolted forward flange.
""",
    section_suggestion="a 10 mm-tall ring sector of the inlet (about 100 mm of arc) on the T3 plate",
    print_note="""
About 250 mm across: beyond FT-1 whole. A full-size 11 mm-tall arc of the inlet wall with its channels fits the T3
plate (a geometry check; the real part is LP-DED). NASA HR-1 is not an FT-1 alloy; use 316L.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.08, angtol=0.25)
