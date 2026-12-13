"""NASA MSFC META4 (Methane Engine Thrust Assembly, 4K lbf) regeneratively cooled LOX/methane chamber, LPBF
GRCop-84 in two sections with a bolted mid-section joint (unit #2/#3 configuration).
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
S = [
    Source("S1", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments "
           "and Hot-Fire Testing Results (AIAA-2018-4625)", "NASA MSFC", "2018",
           "https://ntrs.nasa.gov/citations/20180006344", "US-gov public domain",
           "Table 2 hot-fire record (PG055, PH135, PI051); META4, META4X4 and MET1 design text; Figs. 14-17"),
    Source("S2", "Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid "
           "Rocket Engine Applications (AIAA-2017-4670)", "NASA MSFC / GRC", "2017",
           "https://ntrs.nasa.gov/citations/20170008950", "US-gov public domain",
           "META4 text: injector-end inner diameter close to 6 in, META4x4 4 in; two printed sections; aft inlet manifold with welded closeout; forward open manifold and welded copper flange; Fig. 20"),
    Source("S3", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices (AIAA-2018-4625), Table 1",
           "NASA MSFC", "2018", "https://ntrs.nasa.gov/citations/20180006344", "US-gov public domain",
           "Table 1: MET1 (PH127) Dc 3 in at 350 psia, the scaled-down sibling used here to estimate META4's chamber pressure"),
]
d = {
    "thrust": Dim(4000, "S1/S2: 4K lbf class (stated)", "nominal", unit="lbf"),
    "Dc": Dim(6.0 * IN, "S2: 'inner diameter of the META4 chamber at the injector end is close to 6 in' (stated)", "+-0.25 in"),
    "pc": Dim(350, "est.: the scaled-down MET1 runs at 350 psia (S3 Table 1, stated); META4 assumed the same", "+-30 %", unit="psia"),
    "cf": Dim(1.45, "est.: sea-level test, short bell", "+-0.08", unit="-"),
    "Dt": Dim(0.0, "derived: At = F / (Cf Pc)", "+-17 % (from Pc)"),
    "Lstar": Dim(40 * IN, "est.: typical LOX/CH4 L*", "35-50 in"),
    "eps": Dim(3.0, "est.: short sea-level nozzle on the printed chamber (photos S1 Figs. 14-16)", "+-1", unit="-"),
    "bell_theta_n": Dim(28.0, "est.", "", unit="deg"), "bell_theta_e": Dim(12.0, "est.", "", unit="deg"),
    "bell_len_frac": Dim(0.8, "est.: 80 % bell", "", unit="-"),
    "conv_half_angle": Dim(30.0, "est.: typical; the NASA photos show a short, steep convergence", "+-5 deg", unit="deg"),
    "R1_over_Rt": Dim(1.0, "est.: barrel-to-cone blend radius over throat radius", "0.5-1.5", unit="-"),
    "R2_over_Rt": Dim(1.5, "est.: Rao convention", "", unit="-"),
    "Rd_over_Rt": Dim(0.382, "est.: Rao convention", "", unit="-"),
    "hot_wall": Dim(1.0, "est.", "+-0.3"), "chan_h": Dim(3.0, "est.", "unknown"), "outer_wall": Dim(3.0, "est.", "+-1"),
    "chan_w_barrel": Dim(2.2, "est.: narrows by the radius ratio to about 1.3 mm at the throat", "unknown"),
    "chan_count": Dim(96, "plausible, not published", "unknown", unit="count"),
    "manifold_w": Dim(16.0, "est.", "+-5"), "manifold_h": Dim(12.0, "est.", "+-4"),
    "fwd_flange_od": Dim(9.0 * IN, "est.: welded copper flange with the injector bolt pattern (S2)", "+-1 in"),
    "fwd_flange_t": Dim(0.9 * IN, "est.", "+-0.3 in"),
    "aft_flange_od": Dim(0.0, "est.: aft inlet-manifold closeout ring, exit OD + 30 mm", "+-10"),
    "aft_flange_t": Dim(12.0, "est.", "+-4"),
    "joint_flange_od": Dim(8.5 * IN, "est.: bolted/sealed mid-section joint of META4 #2 (S1)", "+-1 in"),
    "joint_flange_t": Dim(0.6 * IN, "est.", "+-0.2 in"),
    "bolts": Dim(16, "est.", "+-4", unit="count"), "bolt_hole": Dim(0.41 * IN, "est.: 3/8 in bolts", ""),
}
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


def build_chamber(d, wall, zt, n_mid_joint=False, mid_bolted=False):
    """Regen chamber solid from a hot-gas contour: wall band (hot wall, channel, outer wall), manifold bosses with
    annular cavities (fwd outlet, optional mid crossover, aft inlet), flanges with bolt holes, axial channels from
    the forward to the aft manifold."""
    Rc, Re = wall[0][1], wall[-1][1]
    z_exit = wall[-1][0]
    hw, hc, ow = d["hot_wall"].value, d["chan_h"].value, d["outer_wall"].value
    t_all = hw + hc + ow
    outer = offset(wall, t_all)
    body = band(wall, outer)
    mw, mh = d["manifold_w"].value, d["manifold_h"].value
    tfl, tafl = d["fwd_flange_t"].value, d["aft_flange_t"].value
    zc_fwd = tfl + mw / 2 + 3.0
    zc_aft = z_exit - tafl - mw / 2 - 3.0
    zs = [zc_fwd, zc_aft]
    adds, tools = [], []
    if n_mid_joint:
        zs.append(d["joint_z"].value)
    for zc in zs:
        adds.append(shell(wall, zc - mw / 2 - 3.0, zc + mw / 2 + 3.0, 0.5, hw + mh + ow))
        tools.append(shell(wall, zc - mw / 2, zc + mw / 2, hw + 0.25, hw + mh))
    if mid_bolted:
        zj, tj = d["joint_z"].value, d["joint_flange_t"].value
        adds.append(ring(zj - mw / 2 - 3.0 - tj, zj - mw / 2 - 3.0, Rc + 0.5, d["joint_flange_od"].value / 2))
        adds.append(ring(zj + mw / 2 + 3.0, zj + mw / 2 + 3.0 + tj, Rc + 0.5, d["joint_flange_od"].value / 2))
    adds.append(ring(0.0, tfl, Rc + 0.5, d["fwd_flange_od"].value / 2))
    adds.append(ring(z_exit - tafl, z_exit, Re + 0.5, d["aft_flange_od"].value / 2))
    body = body.fuse(*adds).clean()
    tools += channels(wall, zc_fwd, zc_aft, hw, hc, d["chan_w_barrel"].value, Rc + hw + hc / 2,
                      int(d["chan_count"].value))
    nb, dh = int(d["bolts"].value), d["bolt_hole"].value
    tools += bolt_holes(-1, tfl + 1, (d["fwd_flange_od"].value / 2 + Rc + t_all + mh) / 2, dh, nb)
    tools += bolt_holes(z_exit - tafl - 1, z_exit + 1, (d["aft_flange_od"].value / 2 + r_at(outer, z_exit)) / 2, dh, nb)
    if mid_bolted:
        zj, tj = d["joint_z"].value, d["joint_flange_t"].value
        tools += bolt_holes(zj - mw / 2 - 4.0 - tj, zj + mw / 2 + 4.0 + tj,
                            (d["joint_flange_od"].value / 2 + Rc + t_all + mh + 2) / 2, dh, nb, 180.0 / nb)
    return body.cut(*tools), t_all


def chamber_volume(wall, zt):
    v = 0.0
    for (za, ra), (zb, rb) in zip(wall, wall[1:]):
        if zb <= zt + 1e-9:
            v += math.pi / 3 * (zb - za) * (ra * ra + ra * rb + rb * rb)
    return v


def lcyl_for_lstar(Lstar, Rc, Rt, args):
    """Barrel length that gives a target L* (mm), by bisection on the contour."""
    lo, hi = 0.0, 3000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        w, zt = contour(Rc, Rt, mid, *args)
        if chamber_volume(w, zt) / (math.pi * Rt * Rt) < Lstar:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

F, PC, CF = d["thrust"].value, d["pc"].value, d["cf"].value
Dt = math.sqrt(4 * F / (CF * PC) / math.pi) * IN
d["Dt"].value = round(Dt, 2)
Rt, Rc = Dt / 2, d["Dc"].value / 2
Re = Rt * math.sqrt(d["eps"].value)
args = (d["conv_half_angle"].value, d["R1_over_Rt"].value * Rt, d["R2_over_Rt"].value * Rt,
        d["Rd_over_Rt"].value * Rt, Re)
bell = (d["bell_theta_n"].value, d["bell_theta_e"].value, d["bell_len_frac"].value * (Re - Rt) / math.tan(math.radians(15)))
Lc = lcyl_for_lstar(d["Lstar"].value, Rc, Rt, args + (None, bell))
d["L_cyl"] = Dim(round(Lc, 1), "derived from the L* above on this contour", "follows L*")
wall, zt = contour(Rc, Rt, Lc, *args, bell=bell, n_arc=3)
CR = (Rc / Rt) ** 2
d["joint_z"] = Dim(round(0.62 * Lc, 1), "est.: joint between the barrel section and the throat section, where the split-ring "
                  "manifold crosses the coolant over (S1)", "+-20 %")
d["aft_flange_od"].value = round(2 * (Re + 30.0), 1)
chamber, t_all = build_chamber(d, wall, zt, n_mid_joint=True, mid_bolted=True)
z_exit = wall[-1][0]
Lstar_check = chamber_volume(wall, zt) / (math.pi * Rt * Rt) / IN
shape = cq.Workplane("XY").add(chamber)

part = Part(
    slug="nasa-meta4-lox-methane-chamber",
    name="NASA MSFC META4 4K lbf LOX/methane regeneratively cooled chamber (LPBF GRCop-84, two sections, bolted joint)",
    catalog_id="nasa-meta4-lox-methane-chamber",
    material="GRCop-84",
    process="LPBF",
    grade="D",
    grade_reason="only the injector-end bore (about 6 in) and the thrust class are stated; the throat follows from an "
                 "assumed 350 psia (MET1's stated value), L* and nozzle are typical values, and the channel layout, "
                 "manifolds and flanges are plausible, arranged as S1/S2 describe (two sections, bolted mid joint, "
                 "split-ring crossover, aft inlet manifold, forward flange).",
    sources=S,
    dims=d,
    plausible=["96 channels (2.2 mm wide at the barrel, about 1.3 mm at the throat, 3 mm tall, 1 mm hot wall)",
               "manifold sections and bosses; flange sizes and bolt counts", "nozzle area ratio 3 and bell shape",
               "S2's 'unique coolant channel features' (flow restrictions that kept the two-phase methane stable) are "
               "not drawn"],
    pins_down=[f"bore 6 in; with 350 psia and Cf 1.45 the throat is {Dt / IN:.2f} in (contraction ratio {CR:.2f})",
               f"barrel {Lc:.0f} mm for L* {Lstar_check:.0f} in; overall {z_exit:.0f} mm, which is why it was printed in "
               "two sections on the Concept Laser M1/M2 (S2)",
               "coolant (liquid methane) enters an aft manifold, crosses over at the mid-section joint and leaves at the "
               "forward end into the injector (S1, S2)"],
    still_guessed=["chamber pressure, so the throat (+-17 %)", "all lengths (L*)", "channel count and sizes"],
    min_wall=d["hot_wall"].value,
    min_hole=round(d["chan_w_barrel"].value * (Rt + 2.5) / (Rc + 2.5), 2),
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Regeneratively cooled LOX/liquid-methane thrust chamber for lander-class in-space engines, MSFC Test Stand "
         "115: liquid methane enters an aft manifold, cools the throat section, crosses over through a split-ring "
         "manifold at the mid-section joint into the barrel channels and feeds the injector as gas. META4 #1 "
         "(welded joint, PG055) 4 starts, 26 s; META4 #2 (bolted joint, PH135) 17 starts, 141 s with throttling (S1).",
    method="""
1. Stated: injector-end bore close to 6 in and the 4K lbf class (S2, S1).
2. Chamber pressure is not given; 350 psia is assumed from MET1, the scaled-down sibling (S3 Table 1). The throat
   follows from At = F / (Cf Pc) with Cf 1.45.
3. Barrel length is set for L* = 40 in (typical LOX/CH4); 30 deg convergence with Rao throat radii; an 80 % bell
   to area ratio 3.
4. Layout per S1/S2: two printed sections joined by a bolted, sealed joint with a crossover manifold; aft inlet
   manifold; forward manifold and a welded copper injector flange. All sizes are estimates.
""",
    section_suggestion="a 10 mm-tall slice of the throat section wall (about 100 mm of arc) on the T3 plate",
    print_note="""
At about 230 mm across and 0.5 m long, META4 is beyond FT-1 whole. A full-size 10 mm slice of the throat wall
(1.3 mm channels under a 1 mm hot wall) fits the T3 plate. GRCop-84 stand-in: 316L or AlSi10Mg.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.08, angtol=0.25)
