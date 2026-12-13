"""NASA GRX-810 (oxide-dispersion-strengthened NiCoCr) LPBF regeneratively cooled truncated-ideal-contour nozzle,
SN04, ORCA LOX/LCH4 test series at MSFC Test Stand 115.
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
    Source("S3", "Extreme Temperature Additively Manufactured GRX-810 Alloy Development and Hot-fire Testing for Liquid "
           "Rocket Engines (AIAA-2024-0997, NTRS copy)", "NASA MSFC / GRC", "2024",
           "https://ntrs.nasa.gov/citations/20230017675", "US-gov public domain",
           "Table 1 (SN04 91 starts, 2,309.4 s, 542-756 psia, MR 2.68-3.11); text: truncated ideal contour, L-PBF with "
           "integral manifolds and channels, powder removal by shaker table, CT and cryogenic shock; Figs. 7, 10-12"),
    Source("S1", "Extreme temperature additively manufactured GRX-810 alloy development and hot-fire testing for liquid "
           "rocket engines (AIAA 2024-0997)", "AIAA (NASA authors)", "2024", "https://doi.org/10.2514/6.2024-0997",
           "copyrighted, cited only", "publisher version of S3"),
]
d = {
    "thrust": Dim(2000, "est.: TS115 subscale class (S3 gives pressures, not thrust)", "+-50 %", unit="lbf"),
    "pc": Dim(700, "S3 Table 1: SN04 ran 542-756 psia (stated range; 700 taken)", "+-8 %", unit="psia"),
    "cf": Dim(1.5, "est.", "+-0.1", unit="-"),
    "Dt": Dim(0.0, "derived: At = F / (Cf Pc)", "+-25 % (from thrust)"),
    "eps_attach": Dim(3.5, "est.: nozzle bolted aft of the throat (S3 Fig. 10 TCA render)", "+-1", unit="-"),
    "eps_exit": Dim(10.0, "est.: truncated ideal contour (S3)", "+-4", unit="-"),
    "inlet_angle": Dim(26.0, "est.", "+-5 deg", unit="deg"), "exit_angle": Dim(10.0, "est.", "+-4 deg", unit="deg"),
    "length": Dim(110.0, "est.", "+-30"),
    "hot_wall": Dim(0.8, "est.", "+-0.2"), "chan_h": Dim(1.8, "est.", "unknown"), "outer_wall": Dim(1.5, "est.", "+-0.5"),
    "chan_w_inlet": Dim(1.0, "est.", "unknown"),
    "chan_count": Dim(64, "plausible, not published", "unknown", unit="count"),
    "manifold_w": Dim(9.0, "est.", "+-3"), "manifold_h": Dim(7.0, "est.", "+-3"),
    "flange_od": Dim(110.0, "est.", "+-20"), "flange_t": Dim(9.0, "est.", "+-3"),
    "bolts": Dim(12, "est.", "+-4", unit="count"), "bolt_hole": Dim(6.6, "est.", ""),
}
Dt = math.sqrt(4 * d["thrust"].value / (d["cf"].value * d["pc"].value) / math.pi) * IN
d["Dt"].value = round(Dt, 2)
r0, r1 = Dt / 2 * math.sqrt(d["eps_attach"].value), Dt / 2 * math.sqrt(d["eps_exit"].value)
iw = bezier_wall(0.0, r0, d["inlet_angle"].value, d["length"].value, r1, d["exit_angle"].value, n=10)
noz, t_all = build_nozzle(d, iw)
shape = cq.Workplane("XY").add(noz)
part = Part(
    slug="nasa-grx-810-regen-nozzle-sn04",
    name="NASA GRX-810 LPBF regeneratively cooled truncated-ideal-contour nozzle SN04 (ORCA, LOX/LCH4)",
    catalog_id="nasa-grx-810-regen-nozzle-sn04",
    material="GRX-810",
    process="LPBF",
    grade="D",
    grade_reason="only the test pressures, mixture ratios and the nozzle type (truncated ideal contour, integral "
                 "manifolds and channels, L-PBF) are published (S3); thrust and every dimension are estimates, so "
                 "this is a plausible envelope with the right topology.",
    sources=S,
    dims=d,
    plausible=["2,000 lbf class and therefore the throat", "attach area ratio 3.5, exit 10, 110 mm length",
               "64 channels (1.0 mm at the inlet, 1.8 mm deep, 0.8 mm hot wall)", "integral manifolds' sizes, "
               "flange and bolts"],
    pins_down=["L-PBF GRX-810 with integral manifolds and channels, no welding or brazing (S3)",
               "truncated ideal contour; fuel (LCH4) cooled, dumped to a flare stack (S3)",
               "SN04: 91 starts, 2,309.4 s at 542-756 psia, MR 2.68-3.11; local wall above 1,000 C (S3)"],
    still_guessed=["all dimensions"],
    min_wall=d["hot_wall"].value,
    min_hole=d["chan_w_inlet"].value,
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Fuel-cooled nozzle of NASA's ORCA LOX/liquid-methane test assembly on MSFC Test Stand 115, behind a GRX-810 "
         "pentad injector with a center torch igniter and a copper chamber; GRX-810 is NASA Glenn's oxide-dispersion-"
         "strengthened NiCoCr alloy for parts that run above 1,000 C. SN04 glowed orange to yellow as the coolant flow "
         "was cut back and finished 91 starts with no erosion (S3).",
    method="""
1. Published: test pressures (542-756 psia), mixture ratios, starts and duration (S3 Table 1); nozzle type.
2. Assumed a 2,000 lbf TS115 subscale class at 700 psia with Cf 1.5 for the throat (1.55 in).
3. Attach area ratio 3.5 and exit 10 with a 110 mm quadratic-Bezier bell (truncated ideal contour stand-in).
4. Plausible channels, integral forward and aft manifolds, bolted forward flange.
""",
    section_suggestion="the forward 11 mm of the nozzle (inlet ring with flange and manifold) as a 120 deg sector on the T3 plate",
    print_note="""
About 125 mm across the exit and 110 mm long: a 0.14x whole-part print fits the D40 plate; a full-size 11 mm slice of
the inlet with 1.0 mm channels fits T3. GRX-810 is not an FT-1 alloy; use 316L or Inconel stand-ins.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.25)
