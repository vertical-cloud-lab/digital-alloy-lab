"""NASA MSFC MET1 (Methane Engine Thruster, 1K lbf) regeneratively cooled LOX/methane chamber, one-piece LPBF
GRCop-84 body with a separately printed, welded-on GRCop-84 inlet manifold.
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
    Source("S1", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices (AIAA 2018-4625)", "AIAA (NASA MSFC "
           "authors)", "2018", "https://doi.org/10.2514/6.2018-4625", "copyrighted, cited only",
           "MET1 chamber figures pp. 16-19 (the same text as the NTRS copy S2)"),
    Source("S2", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments "
           "and Hot-Fire Testing Results (AIAA-2018-4625, NTRS copy)", "NASA MSFC", "2018",
           "https://ntrs.nasa.gov/citations/20180006344", "US-gov public domain",
           "Table 1: PH127 (MET1) injector, Inconel 625, 32 shear-coax elements, Dc 3 in, 350 psia; MET1 text; Fig. 18"),
    Source("S3", "Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid "
           "Rocket Engine Applications (AIAA-2017-4670)", "NASA MSFC / GRC", "2017",
           "https://ntrs.nasa.gov/citations/20170008950", "US-gov public domain",
           "MET1 text and Fig. 21 concept image: one-piece chamber, SLM Inconel 625 injector"),
]
d = {
    "thrust": Dim(1000, "S2/S3: 1K lbf class (stated)", "nominal", unit="lbf"),
    "Dc": Dim(3.0 * IN, "S2 Table 1, PH127 (MET1) injector: Dc 3 in (stated)", "+-0.05 in"),
    "pc": Dim(350, "S2 Table 1, PH127 (stated)", "nominal", unit="psia"),
    "cf": Dim(1.40, "est.: sea-level test at 350 psia, short nozzle", "+-0.07", unit="-"),
    "Dt": Dim(0.0, "derived: At = F / (Cf Pc)", "+-3 % (from Cf)"),
    "Lstar": Dim(40 * IN, "est.: typical LOX/CH4 L*", "35-50 in"),
    "eps": Dim(3.0, "est.: short sea-level nozzle", "+-1", unit="-"),
    "bell_theta_n": Dim(28.0, "est.", "", unit="deg"), "bell_theta_e": Dim(12.0, "est.", "", unit="deg"),
    "bell_len_frac": Dim(0.8, "est.: 80 % bell", "", unit="-"),
    "conv_half_angle": Dim(30.0, "est.: typical; the NASA photos show a short, steep convergence", "+-5 deg", unit="deg"),
    "R1_over_Rt": Dim(1.0, "est.: barrel-to-cone blend radius over throat radius", "0.5-1.5", unit="-"),
    "R2_over_Rt": Dim(1.5, "est.: Rao convention", "", unit="-"),
    "Rd_over_Rt": Dim(0.382, "est.: Rao convention", "", unit="-"),
    "hot_wall": Dim(0.9, "est.", "+-0.3"), "chan_h": Dim(2.5, "est.", "unknown"), "outer_wall": Dim(2.5, "est.", "+-1"),
    "chan_w_barrel": Dim(1.8, "est.: narrows to about 1.1 mm at the throat", "unknown"),
    "chan_count": Dim(48, "plausible, not published", "unknown", unit="count"),
    "manifold_w": Dim(12.0, "est.", "+-4"), "manifold_h": Dim(9.0, "est.", "+-3"),
    "fwd_flange_od": Dim(5.5 * IN, "est.: injector flange", "+-0.75 in"),
    "fwd_flange_t": Dim(0.6 * IN, "est.", "+-0.2 in"),
    "aft_flange_od": Dim(0.0, "est.: welded inlet-manifold ring, exit OD + 24 mm", "+-8"),
    "aft_flange_t": Dim(10.0, "est.", "+-4"),
    "bolts": Dim(12, "est.", "+-4", unit="count"), "bolt_hole": Dim(0.33 * IN, "est.: 5/16 in bolts", ""),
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
d["aft_flange_od"].value = round(2 * (Re + 24.0), 1)
chamber, t_all = build_chamber(d, wall, zt)
z_exit = wall[-1][0]
Lstar_check = chamber_volume(wall, zt) / (math.pi * Rt * Rt) / IN
shape = cq.Workplane("XY").add(chamber)

part = Part(
    slug="nasa-met1-1k-lox-ch4-chamber",
    name="NASA MSFC MET1 1K lbf LOX/methane regeneratively cooled chamber (one-piece LPBF GRCop-84, welded inlet manifold)",
    catalog_id="nasa-met1-1k-lox-ch4-chamber",
    material="GRCop-84",
    process="LPBF",
    grade="C",
    grade_reason="bore (3 in), chamber pressure (350 psia) and thrust (1K lbf) are stated in S2 Table 1 and text; the "
                 "throat follows with an estimated Cf; L*, nozzle, channels and manifolds are typical or plausible.",
    sources=S,
    dims=d,
    plausible=["48 channels (1.8 mm wide at the barrel, about 1.1 mm at the throat, 2.5 mm tall, 0.9 mm hot wall); "
               "the later scalloped hot wall (S2) is not drawn", "manifold sections, flange sizes and bolt counts",
               "nozzle area ratio 3 and bell shape"],
    pins_down=[f"bore 3.0 in at 350 psia and 1,000 lbf: throat {Dt / IN:.2f} in, contraction ratio {CR:.2f}",
               f"one piece, {wall[-1][0]:.0f} mm long with L* {Lstar_check:.0f} in: short enough to print in one "
               "piece (S2), unlike META4", "the inlet manifold is a separate GRCop-84 print welded on (S2)"],
    still_guessed=["Cf (so the throat, +-3 %)", "L* and all lengths", "channel count and sizes"],
    min_wall=d["hot_wall"].value,
    min_hole=round(d["chan_w_barrel"].value * (Rt + 2.2) / (Rc + 2.2), 2),
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="1,000 lbf LOX/liquid-methane regeneratively cooled chamber, a scaled-down META4 for small in-space engines or "
         "clusters: the methane coolant enters a welded-on aft inlet manifold, runs forward through integral channels "
         "and feeds a 32-element SLM Inconel 625 shear-coax injector. First unit PH127: 5 starts, 30 s in 2017; the "
         "fuel did not heat enough, so a scalloped hot-wall version followed (S2).",
    method="""
1. Stated (S2 Table 1): Dc 3 in, 350 psia, 32 shear-coax elements; 1K lbf class (S2, S3).
2. Throat from At = F / (Cf Pc) with Cf 1.40 (estimate for a short sea-level nozzle at 350 psia).
3. Barrel length for L* = 40 in (typical LOX/CH4), 30 deg convergence, Rao throat radii, 80 % bell to area ratio 3.
4. One-piece body with an aft inlet manifold (separately printed and welded in the real part), forward manifold and
   injector flange; sizes are estimates.
""",
    section_suggestion="a 10 mm-tall slice of the throat wall (a 120 deg arc) on the T3 plate",
    print_note="""
About 150 mm across and 0.3 m long: beyond FT-1 whole (scale about 0.1). A full-size 10 mm slice of the throat wall
with its 1.1 mm channels fits the T3 plate; a 90 deg sector of the inlet manifold with its channel ends is a good
powder-removal test. GRCop-84 stand-in: 316L or AlSi10Mg.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.08, angtol=0.25)
