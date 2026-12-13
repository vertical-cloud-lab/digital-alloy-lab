"""Launcher E-2 engine (22,000 lbf, LOX/kerosene, oxidizer-rich staged combustion): one-piece, one-meter-tall
CuCrZr (C18150) thrust chamber printed on the AMCM M4K, with its separately printed coaxial swirl injector
(Velo3D Sapphire). Reconstruction for issue 430; every number is a Dim with its source.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

# ---------------------------------------------------------------------------------------------------------------
# thrust-chamber helpers (kept in this file so the build is self-contained)
# ---------------------------------------------------------------------------------------------------------------
def cf_ideal(g, eps, pa_over_pc=0.0):
    """Ideal thrust coefficient (frozen gamma g, area ratio eps, ambient/chamber pressure ratio)."""
    def ar(M):
        return (1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M * M)) ** ((g + 1) / (2 * (g - 1)))
    lo, hi = 1.0001, 30.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if ar(mid) < eps else (lo, mid)
    M = 0.5 * (lo + hi)
    pe = (1 + (g - 1) / 2 * M * M) ** (-g / (g - 1))
    return math.sqrt(2 * g * g / (g - 1) * (2 / (g + 1)) ** ((g + 1) / (g - 1)) * (1 - pe ** ((g - 1) / g))) \
        + (pe - pa_over_pc) * eps


def bell_length(Rt, eps, frac=0.8):
    """Length of a Rao bell as a fraction of the 15 deg cone with the same area ratio."""
    return frac * (math.sqrt(eps) - 1) * Rt / math.tan(math.radians(15))


def contour(Rc, Rt, Re, Lcyl, th_c, Rf, R1, Rd, th_n, th_e, Ln):
    """Gas-side contour as segments in (r, z), z = 0 at the injector face, z grows toward the exit:
    cylinder, fillet Rf, cone at half-angle th_c, throat arcs R1 (upstream) and Rd (downstream, to th_n),
    quadratic Bezier bell to Re at th_e, Ln downstream of the throat. Returns (segments, z_throat, z_exit)."""
    tc, tn, te = map(math.radians, (th_c, th_n, th_e))
    segs = [("line", [(Rc, 0.0), (Rc, Lcyl)])]
    cf_ = (Rc - Rf, Lcyl)
    segs.append(("arc", [(cf_[0] + Rf * math.cos(a), cf_[1] + Rf * math.sin(a)) for a in (0, tc / 2, tc)], cf_, +1))
    rA, zA = segs[-1][1][-1]
    rB = Rt + R1 - R1 * math.cos(tc)
    zB = zA + (rA - rB) / math.tan(tc)
    zt = zB + R1 * math.sin(tc)
    segs.append(("line", [(rA, zA), (rB, zB)]))
    c1 = (Rt + R1, zt)
    segs.append(("arc", [(c1[0] - R1 * math.cos(b), c1[1] - R1 * math.sin(b)) for b in (tc, tc / 2, 0)], c1, -1))
    c2 = (Rt + Rd, zt)
    segs.append(("arc", [(c2[0] - Rd * math.cos(g), c2[1] + Rd * math.sin(g)) for g in (0, tn / 2, tn)], c2, -1))
    rN, zN = segs[-1][1][-1]
    rE, zE = Re, zt + Ln
    a = ((rE - rN) - (zE - zN) * math.tan(te)) / (math.tan(tn) - math.tan(te))
    segs.append(("bez", [(rN, zN), (rN + a * math.tan(tn), zN + a), (rE, zE)]))
    return segs, zt, zE


def _bez(P, s):
    (r0, z0), (r1, z1), (r2, z2) = P
    p = ((1 - s) ** 2 * r0 + 2 * s * (1 - s) * r1 + s * s * r2, (1 - s) ** 2 * z0 + 2 * s * (1 - s) * z1 + s * s * z2)
    d = (2 * (1 - s) * (r1 - r0) + 2 * s * (r2 - r1), 2 * (1 - s) * (z1 - z0) + 2 * s * (z2 - z1))
    return p, d


def offset_pts(segs, t):
    """Point lists per segment, offset outward (away from the gas) by t along the wall normal."""
    out = []
    for seg in segs:
        kind, P = seg[0], seg[1]
        if kind == "line":
            (r0, z0), (r1, z1) = P
            L = math.hypot(r1 - r0, z1 - z0)
            n = ((z1 - z0) / L, -(r1 - r0) / L)
            out.append(("line", [(r + t * n[0], z + t * n[1]) for r, z in P]))
        elif kind == "arc":
            c, sgn = seg[2], seg[3]
            q = []
            for r, z in P:
                R = math.hypot(r - c[0], z - c[1])
                q.append((r + sgn * t * (r - c[0]) / R, z + sgn * t * (z - c[1]) / R))
            out.append(("arc", q))
        else:
            q = []
            for i in range(25):
                (r, z), (dr, dz) = _bez(P, i / 24)
                L = math.hypot(dr, dz)
                q.append((r + t * dz / L, z - t * dr / L))
            out.append(("spline", q))
    return out


def _chain(wp, segs, reverse=False):
    seq = [(k, list(reversed(p)) if reverse else p) for k, p in (reversed(segs) if reverse else segs)]
    for kind, p in seq:
        if kind == "line":
            wp = wp.lineTo(*p[1])
        elif kind == "arc":
            wp = wp.threePointArc(p[1], p[2])
        else:
            wp = wp.spline(p[1:], includeCurrent=True)
    return wp


def wall_solid(segs, t_in, t_out):
    """Revolved wall between the offsets t_in and t_out of the gas-side contour (axis = Z)."""
    a, b = offset_pts(segs, t_in), offset_pts(segs, t_out)
    wp = cq.Workplane("XZ").moveTo(*a[0][1][0])
    wp = _chain(wp, a)
    wp = wp.lineTo(*b[-1][1][-1])
    wp = _chain(wp, b, reverse=True)
    return wp.close().revolve(360, (0, 0, 0), (0, 1, 0))


def r_at(segs, z, t=0.0):
    """Radius of the offset-t contour at axial station z (sampled)."""
    best = None
    for kind, p in offset_pts(segs, t):
        for (r0, z0), (r1, z1) in zip(p[:-1], p[1:]):
            if min(z0, z1) - 1e-9 <= z <= max(z0, z1) + 1e-9 and abs(z1 - z0) > 1e-9:
                best = r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return best


def channels(segs, t_hw, h, n, frac, z0, z1, r_lo, r_hi):
    """n coolant channels of height h under a hot wall t_hw, between stations z0 and z1; each channel takes
    `frac` of its angular pitch (so channels narrow at the throat in proportion to radius)."""
    gap = wall_solid(segs, t_hw, t_hw + h)
    gap = gap.intersect(cq.Workplane("XY").workplane(offset=z0).circle(r_hi).extrude(z1 - z0))
    half = math.pi * frac / n
    wedges = []
    for i in range(n):
        a = 2 * math.pi * i / n
        p = [(r_lo * math.cos(a - half), r_lo * math.sin(a - half)), (r_hi * math.cos(a - half), r_hi * math.sin(a - half)),
             (r_hi * math.cos(a + half), r_hi * math.sin(a + half)), (r_lo * math.cos(a + half), r_lo * math.sin(a + half))]
        wedges.append(cq.Workplane("XY").workplane(offset=z0 - 1).polyline(p).close().extrude(z1 - z0 + 2).val())
    return gap.intersect(cq.Workplane("XY").add(cq.Compound.makeCompound(wedges)))


def manifold(segs, z, R, t_hw, h, wall=2.5):
    """Torus coolant manifold on the outside of the wall at station z. The ring sits on the hot wall's outer
    face; its cavity reaches half-way into the channel layer, so the channels open into it while the hot wall
    stays whole. Returns (ring, cavity, ring-center radius)."""
    r_in = r_at(segs, z, 0.0)
    rc = r_in + t_hw + R
    Rcav = R - wall
    cc = r_in + t_hw + 0.5 * h + Rcav
    ring = cq.Workplane("XZ").moveTo(rc, z).circle(R).revolve(360, (0, 0, 0), (0, 1, 0))
    cav = cq.Workplane("XZ").moveTo(cc, z).circle(Rcav).revolve(360, (0, 0, 0), (0, 1, 0))
    return ring, cav, rc


def radial_port(r0, z, ang, length, ro, ri=None):
    """Radial pipe stub (outer radius ro, bore ri) starting at radius r0, station z, azimuth ang (deg)."""
    w = cq.Workplane("YZ").circle(ro)
    if ri:
        w = w.circle(ri)
    return w.extrude(length).translate((r0, 0, z)).rotate((0, 0, 0), (0, 0, 1), ang)

S = [
    Source("S1", "Metal Additive Manufacturing and the new Space Race: The inside track with Launcher and AMCM",
           "Metal AM magazine (Vol. 6 No. 4)", "2020-12-15",
           "https://www.metal-am.com/articles/metal-additive-manufacturing-and-the-new-space-race-the-inside-track-with-launcher-and-amcm/",
           "copyrighted, cited only (read through the lab network 2026-12-13)",
           "one-meter-tall single-piece CuCrZr chamber; AMCM M4K (450 x 450 x 1000 mm); 22,000 lbf LOX/kerosene "
           "ORSC; 326 s vacuum Isp target; LOX cooling; 1/25 in copper wall; integral channels and manifolds; "
           "October 2020 Stennis tests"),
    Source("S2", "Launcher's 3D printed E-2 liquid rocket engine achieves full thrust", "VoxelMatters", "2022-04",
           "https://www.voxelmatters.com/launchers-3d-printed-e-2-liquid-rocket-engine-achieves-full-thrust/",
           "copyrighted, cited only",
           "10 t (22,046 lbf) thrust at 100 bar, mixture ratio 2.62, C* efficiency 90 %, 40 s total, co-axial "
           "injector on a Velo3D Sapphire, chamber on an AMCM M4K"),
]
IN = 25.4
d = {
    "thrust": Dim(98.07, "S2: 10 metric tons (22,046 lbf), full thrust at NASA Stennis, April 2022 (stated)", "+-2 %", unit="kN"),
    "pc": Dim(100.0, "S2: 100 bar (1,450 psi) combustion pressure (stated)", "+-2 %", unit="bar"),
    "mixture_ratio": Dim(2.62, "S2 (stated)", "", unit="-"),
    "chamber_height": Dim(1000.0, "S1: 'a one metre tall single-piece copper alloy ... combustion chamber' (stated); "
                                  "the M4K builds 1000 mm tall", "+-50 mm"),
    "hot_wall": Dim(IN / 25, "S1: Nikishchenko's '1/25 inch thick copper wall' between the gas and the coolant "
                             "(stated, read as the E-2's hot wall)", "+-0.3 mm"),
    "gamma": Dim(1.20, "est.: frozen ratio of specific heats for LOX/kerosene at MR 2.6", "+-0.03", unit="-"),
    "eps": Dim(18.0, "est.: sea-level-capable booster bell; the exit and its manifold must fit the M4K's 450 mm "
                     "plate (S1); ideal vacuum Isp then 317 s against the 326 s target of S1", "+-5", unit="-"),
    "cf_eff": Dim(0.98, "est.: nozzle efficiency", "+-0.01", unit="-"),
    "contraction": Dim(3.0, "est.: typical for 100 bar kerosene chambers", "+-0.5", unit="-"),
    "conv_angle": Dim(30.0, "est.: convergent half-angle", "+-5 deg", unit="deg"),
    "theta_n": Dim(30.0, "est.: Rao 80 % bell initial angle for eps 18", "+-3 deg", unit="deg"),
    "theta_e": Dim(9.5, "est.: Rao 80 % bell exit angle for eps 18", "+-2 deg", unit="deg"),
    "chan_h": Dim(2.5, "est.: plausible channel height (LOX coolant), not published", "unknown"),
    "closeout": Dim(2.0, "est.: plausible closeout wall, not published", "unknown"),
    "chan_n": Dim(120, "est.: plausible channel count, not published", "unknown", unit="count"),
    "chan_frac": Dim(0.55, "est.: channel share of the pitch (channel 1.3 mm, rib 1.1 mm at the throat)", "unknown", unit="-"),
    "flange_w": Dim(40.0, "est.: injector flange radial width", "+-10 mm"),
    "flange_t": Dim(16.0, "est.: injector flange thickness", "+-5 mm"),
    "bolts": Dim(24, "est.: injector flange bolt count (M10)", "+-8", unit="count"),
    "manifold_r": Dim(15.0, "est.: coolant manifold tube radius", "+-5 mm"),
    "inj_elements": Dim(61, "est.: coax swirl elements on a hexagonal-ring layout (1+6+12+18+24); not published", "unknown", unit="count"),
    "inj_element_d": Dim(7.0, "est.: element exit diameter", "unknown"),
    "inj_plate_t": Dim(22.0, "est.: injector face-plate and fuel-manifold thickness", "+-8 mm"),
    "inj_dome_h": Dim(70.0, "est.: LOX dome height", "+-20 mm"),
}
F = d["thrust"].value * 1e3
pc = d["pc"].value * 1e5
eps = d["eps"].value
cf = cf_ideal(d["gamma"].value, eps, 1.01325 / d["pc"].value) * d["cf_eff"].value
At = F / (cf * pc) * 1e6  # mm2: At = F / (Cf Pc)
Rt = math.sqrt(At / math.pi)
Re = Rt * math.sqrt(eps)
Rc = Rt * math.sqrt(d["contraction"].value)
Ln = bell_length(Rt, eps)
# the cylinder length is what is left of the stated 1 m height after the convergent section and the bell
segs0, zt0, ze0 = contour(Rc, Rt, Re, 100.0, d["conv_angle"].value, 1.0 * Rt, 1.5 * Rt, 0.382 * Rt,
                          d["theta_n"].value, d["theta_e"].value, Ln)
Lcyl = d["chamber_height"].value - (ze0 - 100.0)
segs, zt, ze = contour(Rc, Rt, Re, Lcyl, d["conv_angle"].value, 1.0 * Rt, 1.5 * Rt, 0.382 * Rt,
                       d["theta_n"].value, d["theta_e"].value, Ln)
Lconv = zt - Lcyl
Vc = math.pi * Rc ** 2 * Lcyl + math.pi / 3 * Lconv * (Rc ** 2 + Rc * Rt + Rt ** 2)
Lstar = Vc / At
t_hw, h, t_c = d["hot_wall"].value, d["chan_h"].value, d["closeout"].value
T = t_hw + h + t_c

body = wall_solid(segs, 0.0, T)
# coolant manifolds: LOX in near the exit, out near the injector end (S1: integral channels and manifolds)
z_out, z_in = 34.0, ze - 30.0
Rm = d["manifold_r"].value
for zm, a0 in ((z_out, 0.0), (z_in, 90.0)):
    ring, cav, rc = manifold(segs, zm, Rm, t_hw, h)
    body = body.union(ring)
    for k in (0, 1):
        body = body.union(radial_port(rc, zm, a0 + 180 * k, Rm + 30, 0.6 * Rm))
    body = body.cut(cav)
    for k in (0, 1):
        body = body.cut(radial_port(rc, zm, a0 + 180 * k, Rm + 32, 0.6 * Rm - 2.5))
# injector flange at the face end, with bolt holes
r_fl = Rc + T + d["flange_w"].value
fl = cq.Workplane("XY").circle(r_fl).circle(Rc + 0.5 * T).extrude(d["flange_t"].value)
body = body.union(fl)
r_bc = Rc + T + 0.6 * d["flange_w"].value
body = body.cut(cq.Workplane("XY").workplane(offset=-1).polarArray(r_bc, 0, 360, int(d["bolts"].value))
                .circle(5.5).extrude(d["flange_t"].value + 2))
# coolant channels between the manifolds
body = body.cut(channels(segs, t_hw, h, int(d["chan_n"].value), d["chan_frac"].value, z_out, z_in,
                         0.6 * Rt, Re + T + 5))
chamber = body.rotate((0, 0, 0), (1, 0, 0), 180)  # nozzle down, injector face at z = 0

# injector (separate Velo3D part): face plate with the element pattern, LOX dome, inlet stubs
tp, hd = d["inj_plate_t"].value, d["inj_dome_h"].value
inj = cq.Workplane("XY").circle(r_fl).extrude(tp)
dome = (cq.Workplane("XZ").moveTo(0, tp).lineTo(Rc + 8, tp).spline([(0.6 * Rc, tp + 0.75 * hd)], includeCurrent=True)
        .lineTo(0.25 * Rc, tp + hd).lineTo(0, tp + hd).close().revolve(360, (0, 0, 0), (0, 1, 0)))
inj = inj.union(dome)
inj = inj.cut(cq.Workplane("XZ").moveTo(0, tp).lineTo(Rc - 2, tp).spline([(0.6 * Rc - 6, tp + 0.75 * hd - 6)], includeCurrent=True)
              .lineTo(0.25 * Rc - 6, tp + hd - 6).lineTo(0, tp + hd - 6).close().revolve(360, (0, 0, 0), (0, 1, 0)))
inj = inj.union(cq.Workplane("XY").workplane(offset=tp + hd - 8).circle(0.25 * Rc).extrude(60))
inj = inj.cut(cq.Workplane("XY").workplane(offset=tp + hd - 12).circle(0.25 * Rc - 6).extrude(70))
fuel_cav = cq.Workplane("XY").workplane(offset=6).circle(Rc - 4).circle(10).extrude(tp - 12)
inj = inj.cut(fuel_cav)
inj = inj.union(radial_port(Rc - 6, tp / 2, 7.5, r_fl + 40 - Rc, 10.0))  # fuel inlet, between two bolts
inj = inj.cut(radial_port(Rc - 10, tp / 2, 7.5, r_fl + 45 - Rc, 6.0))
pitch = (Rc - 14) / 4
pts = [(0.0, 0.0)]
for ring_i in range(1, 5):
    n = 6 * ring_i
    pts += [(ring_i * pitch * math.cos(2 * math.pi * j / n), ring_i * pitch * math.sin(2 * math.pi * j / n)) for j in range(n)]
holes = cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(d["inj_element_d"].value / 2).extrude(tp + 4)
inj = inj.cut(holes)
inj = inj.cut(cq.Workplane("XY").workplane(offset=-1).polarArray(r_bc, 0, 360, int(d["bolts"].value)).circle(5.5).extrude(tp + 2))
inj = inj.translate((0, 0, 2.0))  # small gap so the two printed parts stay separate solids

assy = cq.Workplane("XY").add(cq.Compound.makeCompound([chamber.val(), inj.val()]))

part = Part(
    slug="launcher-e2-copper-chamber-and-injector",
    name="Launcher E-2 one-piece CuCrZr thrust chamber (1 m, AMCM M4K) with its coaxial swirl injector",
    catalog_id="launcher-e2-copper-chamber-and-injector",
    material="CuCrZr",
    process="LPBF",
    grade="D",
    grade_reason="the stated numbers (1 m height, 10 t thrust at 100 bar, MR 2.62, 1/25 in copper wall, LOX cooling, "
                 "integral channels and manifolds) fix the topology and the throat (from At = F / (Cf Pc), about "
                 "+-5 %), but no dimensioned figure or scaled photo was reachable (the article's photos refuse the "
                 "runner), so the contour, channels, manifolds and the injector are estimates.",
    sources=S,
    dims=d,
    plausible=[f"{int(d['chan_n'].value)} coolant channels, {d['chan_h'].value} mm tall, under the 1/25 in hot wall, "
               "running between two torus manifolds (S1 says only 'shaped internal channels and manifolds')",
               "the manifold stations (LOX in about 30 mm above the exit, out 34 mm below the face) and two ports each",
               "the contour: contraction ratio 3, 30 deg convergence, 80 % Rao bell to eps 18",
               "the injector flange (24 x M10) and the injector: a face plate with 61 elements, a fuel manifold "
               "inside the plate, a LOX dome with a top inlet and a side fuel inlet"],
    pins_down=["overall chamber height 1 m (S1) and the M4K's 450 x 450 mm plate, which bounds the exit and its "
               "manifold (the model's widest point is about 0.45 m)",
               f"throat diameter {2 * Rt:.1f} mm from At = F / (Cf Pc) with F = 98.07 kN, Pc = 100 bar and "
               f"Cf = {cf:.3f} (sea level, eps 18, gamma 1.20, 0.98 nozzle efficiency)",
               f"the 1 m height then leaves a {Lcyl:.0f} mm cylinder and L* = {Lstar / 1000:.2f} m, longer than the "
               "usual 1.0-1.3 m for LOX/kerosene: the real chamber likely has a lower contraction ratio (about "
               "2.5) or a longer nozzle than drawn",
               "hot wall 1/25 in (1.0 mm), copper alloy C18150 (CuCrZr), LOX as coolant (S1, S2)"],
    still_guessed=["expansion ratio, contraction ratio and contour", "channel count, size and layout; manifold "
                   "positions", "flange and injector geometry, element count",
                   "the restricted-flow channels of the October 2020 test (S1) are not represented"],
    min_wall=d["hot_wall"].value,
    min_hole=round(2 * math.pi * (Rt + t_hw + h / 2) * d["chan_frac"].value / d["chan_n"].value, 2),
    section_axis="y",
    view=(1.0, -1.1, 0.55),
    role="Thrust chamber of Launcher's E-2, a 22,000 lbf LOX/kerosene oxidizer-rich staged-combustion booster engine "
         "for the Launcher Light rocket. The chamber is one CuCrZr piece, 1 m tall, cooled by liquid oxygen through "
         "printed channels and manifolds; the coaxial swirl injector (printed separately on a Velo3D Sapphire) "
         "bolts to its top. Tested at NASA Stennis: October 2020 (third test ended early by restricted cooling "
         "channels) and full thrust (10 t, 100 bar) in April 2022 (S1, S2).",
    method=f"""
1. Stated: thrust 10 t = 98.07 kN at 100 bar, LOX/kerosene MR 2.62 (S2); chamber height 1 m, CuCrZr, LOX-cooled,
   1/25 in copper wall, integral channels and manifolds, built on the AMCM M4K (450 x 450 x 1000 mm) (S1).
2. Throat: At = F / (Cf Pc) with the ideal sea-level Cf for gamma 1.20 and eps 18 times 0.98 gives
   Cf = {cf:.3f}, At = {At:.0f} mm^2, Dt = {2 * Rt:.1f} mm. The expansion ratio (est.) is the largest that keeps
   the exit and its manifold inside the M4K's 450 mm plate; it gives a 317 s ideal vacuum Isp against the 326 s
   target of S1 (the booster version may carry a larger nozzle).
3. Contour (est.): contraction ratio 3 (Dc = {2 * Rc:.0f} mm), 30 deg cone, throat arcs 1.5 Rt and 0.382 Rt,
   80 % Rao bell ({Ln:.0f} mm, exit {2 * Re:.0f} mm). The cylinder takes the rest of the stated 1 m: {Lcyl:.0f} mm,
   which gives L* = {Lstar / 1000:.2f} m, long for kerosene (usually 1.0-1.3 m); see the pins-down note.
4. Wall (est. except the hot wall): 1.0 mm hot wall (S1), 2.5 mm channels, 2.0 mm closeout; {int(d['chan_n'].value)}
   channels at a constant share of the pitch (1.3 mm wide at the throat), between a LOX inlet manifold near the
   exit and an outlet manifold below the injector flange.
5. Injector (est.): a separate solid 2 mm above the flange: face plate with 61 coax elements, fuel manifold in the
   plate, LOX dome and inlets.
""",
    section_suggestion="a 10 mm-tall, 100 mm-long arc of the throat wall (hot wall 1.0 mm, 1.3 mm channels) on the T3 plate",
    print_note="""
At about 0.45 m across and 1.1 m tall with the injector, the chamber is far beyond FT-1 (best whole-part scale about
0.01). Useful prints: a full-size 100 mm arc of the throat wall, 10 mm tall, on the T3 plate, flow-tested for powder
clearance (S1: the first chamber test ended on restricted channel flow); or the injector face plate at 0.15 scale.
CuCrZr is a real target alloy for FT-1's copper work; AlSi10Mg or 316L stand in for geometry checks.
""",
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.15, angtol=0.3)
