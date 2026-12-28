"""University of Akron (Akronauts) HORNET 800 lbf N2O/ethanol regeneratively cooled thrust chamber, LPBF GRCop-42.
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
    Source("S1", "Design of a GRCop-42 Regeneratively Cooled Thrust Chamber Assembly and Feed System (AIAA R3 paper)",
           "University of Akron / NASA", "2023", "https://ntrs.nasa.gov/citations/20230002374",
           "NTRS public release (student paper with NASA support; cited, no figure committed)",
           "design text: 800 lbf at sea level, Pc 400 psia, MR 3.2, L* about 30 in, subsonic area ratio 2-5, truncated "
           "ideal contour nozzle, rectangular channels of varying width and height; Fig. 2 render; Fig. 4 CT slice "
           "of the printed chamber (52 coolant channels counted, evenly spaced)"),
]
d = {
    "thrust": Dim(800, "S1 (stated, sea level)", "nominal", unit="lbf"),
    "pc": Dim(400, "S1 (stated)", "nominal", unit="psia"),
    "cf": Dim(1.45, "est.: near-ideal expansion at sea level for 400 psia N2O/ethanol (S1 used CEA's Cf)", "+-0.05", unit="-"),
    "Dt": Dim(0.0, "derived: S1 Eq. 6, At = F / (Pc Cf)", "+-2 %"),
    "CR": Dim(3.0, "est.: S1 says the subsonic area ratio fell within the recommended 2-5", "2-5", unit="-"),
    "Dc": Dim(0.0, "derived from Dt and CR", ""),
    "Lstar": Dim(30 * IN, "S1: 'characteristic length ... kept close to 30 in' (stated)", "+-2 in"),
    "eps": Dim(3.6, "est.: truncated ideal contour, a little under the ideal 4.0 for 400 psia at sea level (S1 says "
                    "truncated twice)", "+-0.5", unit="-"),
    "bell_theta_n": Dim(25.0, "est.", "", unit="deg"), "bell_theta_e": Dim(10.0, "est.", "", unit="deg"),
    "bell_len_frac": Dim(0.75, "est.: truncated", "", unit="-"),
    "conv_half_angle": Dim(30.0, "est.: typical; the NASA photos show a short, steep convergence", "+-5 deg", unit="deg"),
    "R1_over_Rt": Dim(1.0, "est.: barrel-to-cone blend radius over throat radius", "0.5-1.5", unit="-"),
    "R2_over_Rt": Dim(1.5, "est.: Rao convention", "", unit="-"),
    "Rd_over_Rt": Dim(0.382, "est.: Rao convention", "", unit="-"),
    "hot_wall": Dim(0.9, "est.", "+-0.3"), "chan_h": Dim(2.0, "est.", "unknown"), "outer_wall": Dim(2.0, "est.", "+-1"),
    "chan_w_barrel": Dim(1.3, "S1 Fig. 4 CT slice: channels about 0.046 of the bore radius across (scaled from the "
                         "derived chamber radius); narrows toward the throat (S1: width and height varied)", "+-0.4"),
    "chan_count": Dim(52, "S1 Fig. 4 CT slice of the printed chamber: 52 channels counted, evenly spaced (6.9 deg)",
                      "exact (count)", unit="count"),
    "manifold_w": Dim(10.0, "est.", "+-4"), "manifold_h": Dim(8.0, "est.", "+-3"),
    "fwd_flange_od": Dim(4.5 * IN, "est.: injector flange", "+-0.75 in"),
    "fwd_flange_t": Dim(0.5 * IN, "est.", "+-0.2 in"),
    "aft_flange_od": Dim(0.0, "est.: inlet-manifold ring at the nozzle exit, exit OD + 20 mm", "+-8"),
    "aft_flange_t": Dim(8.0, "est.", "+-3"),
    "bolts": Dim(8, "est.", "+-2", unit="count"), "bolt_hole": Dim(0.27 * IN, "est.: 1/4 in bolts", ""),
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
Rt = Dt / 2
Rc = Rt * math.sqrt(d["CR"].value)
d["Dc"].value = round(2 * Rc, 2)
Re = Rt * math.sqrt(d["eps"].value)
args = (d["conv_half_angle"].value, d["R1_over_Rt"].value * Rt, d["R2_over_Rt"].value * Rt,
        d["Rd_over_Rt"].value * Rt, Re)
bell = (d["bell_theta_n"].value, d["bell_theta_e"].value, d["bell_len_frac"].value * (Re - Rt) / math.tan(math.radians(15)))
Lc = lcyl_for_lstar(d["Lstar"].value, Rc, Rt, args + (None, bell))
d["L_cyl"] = Dim(round(Lc, 1), "derived from the L* above on this contour", "follows L*")
wall, zt = contour(Rc, Rt, Lc, *args, bell=bell, n_arc=3)
CR = (Rc / Rt) ** 2
d["aft_flange_od"].value = round(2 * (Re + 20.0), 1)
shape = cq.Workplane("XY").add(build_chamber(d, wall, zt)[0])
z_exit = wall[-1][0]
Lstar_check = chamber_volume(wall, zt) / (math.pi * Rt * Rt) / IN

part = Part(
    slug="akron-hornet-grcop42-tca",
    name="University of Akron HORNET 800 lbf N2O/ethanol regeneratively cooled thrust chamber (LPBF GRCop-42)",
    catalog_id="akron-hornet-grcop42-tca",
    material="GRCop-42",
    process="LPBF",
    grade="D",
    grade_reason="thrust, chamber pressure, mixture ratio and L* are stated in S1 and give the throat and chamber "
                 "volume; the contraction ratio, nozzle truncation, channels and manifolds are estimates within S1's "
                 "stated ranges; S1's Fig. 2 render has no scale.",
    sources=S,
    dims=d,
    plausible=["the channels' rectangular section and 2 mm height (the count, 52, is from S1 Fig. 4; the 1.3 mm "
               "width is scaled from the CT slice)",
               "contraction ratio 3.0", "flange and manifold sizes", "the one-piece injector is not drawn"],
    pins_down=[f"throat {Dt / IN:.2f} in ({Dt:.1f} mm) from 800 lbf, 400 psia and Cf 1.45 (S1 Eq. 6)",
               f"barrel {Lc:.0f} mm for the stated L* of 30 in at a contraction ratio of {CR:.1f}",
               "truncated ideal contour nozzle, regen channels of varying width and height (S1)",
               "52 evenly spaced coolant channels, counted in S1 Fig. 4's CT slice of the printed chamber"],
    still_guessed=["contraction ratio (S1: between 2 and 5)", "nozzle exit area ratio", "channel height and the "
                   "width profile along the chamber"],
    min_wall=d["hot_wall"].value,
    min_hole=round(d["chan_w_barrel"].value * (Rt + 1.9) / (Rc + 1.9), 2),
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Student-built (Akronauts, with NASA Pathways help) sounding-rocket-class thrust chamber: ethanol cools the "
         "GRCop-42 chamber and truncated-ideal nozzle through integral rectangular channels before a one-piece "
         "printed injector that replaced a two-part, three-O-ring design; 800 lbf at 400 psia and MR 3.2, sized for a "
         "15 s burn (S1). HIP, machined sealing faces, flow test, grit blast.",
    method="""
1. Stated (S1): 800 lbf at sea level, Pc 400 psia, MR 3.2, L* close to 30 in, subsonic area ratio within 2-5,
   truncated ideal contour nozzle.
2. Throat from S1's Eq. 6 (At = F / (Pc Cf)) with Cf 1.45 (our estimate of the CEA value).
3. Contraction ratio 3.0 (estimate in S1's range); barrel length solved for L* = 30 in on a 30 deg convergence with
   Rao throat radii; a truncated bell to area ratio 3.6.
4. 52 channels, counted in S1 Fig. 4's CT slice (evenly spaced, 6.9 deg apart), about 1.3 mm wide at the barrel
   (scaled from the slice against the derived chamber radius); their height, the manifolds and the flanges are
   plausible.
""",
    section_suggestion="a 10 mm-tall slice of the throat wall (half the circumference) on the T3 plate",
    print_note="""
About 115 mm across and 0.3 m long: beyond FT-1 whole. A full-size 10 mm slice of the throat with 1 mm channels
fits the T3 plate. GRCop-42 stand-in: 316L or AlSi10Mg.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.08, angtol=0.25)
