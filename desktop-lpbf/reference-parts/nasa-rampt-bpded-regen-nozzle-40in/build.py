"""NASA RAMPT large-scale blown-powder DED (LP-DED) integral-channel nozzle in NASA HR-1, 40 in (1,016 mm)
diameter by 38 in (965 mm) long, deposited at RPM Innovations in about 30 days.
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
    Source("S1", "Lightweight Thrust Chamber Assemblies using Multi-Alloy Additive Manufacturing and Composite Overwrap "
           "(RAMPT slides)", "NASA MSFC", "2020-08-24", "https://ntrs.nasa.gov/citations/20205005682",
           "US-gov public domain", "slide 8: 40 in diameter x 38 in long BP-DED nozzle (photo); slide 7: 40K-lbf nozzle"),
    Source("S11", "Lightweight Thrust Chamber Assemblies using Multi-Alloy Additive Manufacturing and Composite "
           "Overwrap (AIAA paper, NTRS copy)", "NASA MSFC", "2020", "https://ntrs.nasa.gov/citations/20205004830",
           "US-gov public domain", "Fig. 10 and text: 40 in (1016 mm) x 38 in (965 mm), various channel sizes and "
           "transitions, about 30 days, deviations under 0.02 in; Fig. 7 40k-lbf JBK-75 nozzle; Fig. 28"),
    Source("S12", "Process Development and Hot-fire Testing of Additively Manufactured NASA HR-1 for Liquid Rocket "
           "Engine Applications", "NASA MSFC", "2021", "https://ntrs.nasa.gov/citations/20210018424",
           "US-gov public domain", "40 in / 38 in nozzle; LP-DED minimum wall 0.040 in (1 mm); bifurcated channels "
           "as the diameter grows; constant land with continuously varying channel width (65 % MTD)"),
]
d = {
    "exit_od": Dim(40.0 * IN, "S1 slide 8, S11 Fig. 10, S12: '40 in (1016 mm) diameter' (stated; taken as the largest "
               "diameter, at the aft manifold)", "+-0.5 in"),
    "length": Dim(38.0 * IN, "S1, S11, S12: '38 in (965 mm)' long (stated)", "+-0.5 in"),
    "inlet_id": Dim(10.5 * IN, "est.: attach diameter of a 40K-lbf-class nozzle to an L-PBF GRCop-42 chamber limited to "
                    "15.6 in OD (S11)", "+-2 in"),
    "inlet_angle": Dim(25.0, "est.: bell wall angle at the attach plane", "+-5 deg", unit="deg"),
    "exit_angle": Dim(8.0, "est.: bell exit angle", "+-4 deg", unit="deg"),
    "hot_wall": Dim(1.0, "S12: LP-DED minimum wall 0.040 in (1 mm) (stated as typical; taken as the hot wall)", "+-0.3"),
    "chan_h": Dim(3.0, "est.", "unknown"), "outer_wall": Dim(1.5, "est.", "+-0.5"),
    "chan_w_inlet": Dim(1.8, "est.: grows with radius (constant angular width) to about 6.5 mm at the exit; the real "
                        "part bifurcates the channels instead (S12)", "unknown"),
    "chan_count": Dim(240, "plausible, not published", "unknown", unit="count"),
    "manifold_w": Dim(40.0, "est.", "+-15"), "manifold_h": Dim(25.0, "est.", "+-10"),
    "flange_od": Dim(14.0 * IN, "est.: bolted joint to the chamber (S11: de-coupled hardware has a bolted joint)", "+-2 in"),
    "flange_t": Dim(1.0 * IN, "est.", "+-0.3 in"), "bolts": Dim(36, "est.", "+-8", unit="count"),
    "bolt_hole": Dim(0.53 * IN, "est.: 1/2 in bolts", ""),
}
t_est = d["hot_wall"].value + d["chan_h"].value + d["outer_wall"].value
r1 = d["exit_od"].value / 2 - (d["manifold_h"].value + t_est + 2.0)
iw = bezier_wall(0.0, d["inlet_id"].value / 2, d["inlet_angle"].value, d["length"].value, r1, d["exit_angle"].value, n=12)
d["exit_id"] = Dim(round(2 * r1, 1), "derived: the stated 40 in less the aft manifold and wall (est.)", "+-1 in")
SECTOR = 45.0
noz, t_all = build_nozzle(d, iw, sector_deg=SECTOR)
shape = cq.Workplane("XY").add(noz)
eps_ratio = (r1 / (d["inlet_id"].value / 2)) ** 2
part = Part(
    slug="nasa-rampt-bpded-regen-nozzle-40in",
    name="NASA RAMPT 40 in (1,016 mm) x 38 in (965 mm) blown-powder DED integral-channel nozzle, NASA HR-1",
    catalog_id="nasa-rampt-bpded-regen-nozzle-40in",
    material="NASA HR-1",
    process="DED-powder",
    grade="D",
    grade_reason="the overall diameter (40 in) and length (38 in) are stated (S1, S11, S12), but the inlet, contour, "
                 "channel count and sizes and the manifolds are not; the shape is a plausible 40K-class bell with "
                 "integral channels.",
    sources=S,
    dims=d,
    plausible=[f"240 channels of constant angular width (1.8 mm at the inlet, about {1.8 * r1 / (d['inlet_id'].value / 2):.1f} "
               f"mm at the exit, 3 mm tall); only a representative {SECTOR:.0f} deg sector of them is drawn to keep the "
               "1 m model light; S12 says the real nozzles keep a constant land and vary the width, bifurcating as the "
               "diameter grows", "inlet diameter, bell angles, manifolds and the bolted forward flange"],
    pins_down=["40 in (1,016 mm) largest diameter and 38 in (965 mm) length (stated)",
               "integral channels formed during deposition, no closeout; about 30 days of deposition; within 0.02 in "
               "(0.51 mm) of nominal after build (S11, S12)"],
    still_guessed=["throat and attach area ratio (the nozzle's own area ratio here is "
                   f"{eps_ratio:.1f} from inlet to exit)", "channel layout", "manifold design"],
    min_wall=d["hot_wall"].value,
    min_hole=d["chan_w_inlet"].value,
    section_axis="y",
    view=(1.0, -1.2, 0.6),
    role="Manufacturing demonstrator for RAMPT: a 40K-lbf-class regeneratively cooled channel-wall nozzle whose liner, "
         "channels and closeout were deposited in one blown-powder DED operation in NASA HR-1 (hydrogen-resistant "
         "Fe-Ni superalloy), meant to bolt to a GRCop-42 L-PBF chamber and replace brazed-tube or slotted-and-closed "
         "nozzles. Built at RPM Innovations in about 30 days (S11). Not hot-fired at this scale as of 2020-2021.",
    method="""
1. Stated: 40 in diameter and 38 in length (S1 slide 8, S11 Fig. 10, S12). The 40 in is taken as the largest
   diameter (aft manifold); the exit bore is that less the manifold and wall (estimates).
2. The inlet (10.5 in) is an estimate for a 40K-lbf-class attach plane, given the 15.6 in OD limit of the L-PBF
   chambers (S11). The wall is a quadratic-Bezier bell, 25 deg at the inlet to 8 deg at the exit.
3. Hot wall 1 mm (S12: LP-DED minimum wall 0.040 in); channel and outer wall are estimates. Channels drawn only on a
   45 deg sector (30 of 240) to keep the 1 m boolean light.
""",
    section_suggestion="a 10 mm-tall ring sector of the inlet wall (about 100 mm of arc, 1.8 mm channels) on the T3 plate",
    print_note="""
A 1 m nozzle: nothing close to whole on FT-1. A full-size 11 mm-tall, 100 mm arc of the wall with its channels on the
T3 plate shows the integral-channel cross section (FT-1 is a powder-bed machine, so this checks geometry, not the
DED process). NASA HR-1 is not an FT-1 alloy; 316L is the nearest stand-in.
""",
    notes="Channels are drawn on a 45 deg sector only (30 of the 240 plausible channels); the rest of the wall is solid.",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.4, angtol=0.25)
