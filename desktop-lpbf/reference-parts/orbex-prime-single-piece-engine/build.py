"""Orbex Prime second-stage engine (LOX / propane): the thrust chamber printed in one piece in a nickel alloy on an
SLM Solutions SLM 800 (260 x 500 x 800 mm) and unveiled in February 2019 in Forres, Scotland. Reconstruction for
issue 430, grade C: the outline (chamber, throat neck, short printed flare ending at the bolted flange of a separate
sheet-metal nozzle extension) is scaled from Orbex's own CC BY-SA 4.0 photos of the engine on the second-stage
prototype, using the stage's stated 1.3 m diameter; channels and the injector head stay plausible. Every number is
a Dim with its source.
Run with the CadQuery env (through /tmp/aero/runbuild.py): python build.py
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


def offset_dense(segs, t):
    """Dense (r, z) points along the gas-side contour offset outward by t."""
    out = []
    for seg in segs:
        kind, P = seg[0], seg[1]
        if kind == "line":
            (r0, z0), (r1, z1) = P
            L = math.hypot(r1 - r0, z1 - z0)
            n = ((z1 - z0) / L, -(r1 - r0) / L)
            out += [(r0 + (r1 - r0) * i / 12 + t * n[0], z0 + (z1 - z0) * i / 12 + t * n[1]) for i in range(13)]
        elif kind == "arc":
            c, sgn = seg[2], seg[3]
            a0 = math.atan2(P[0][1] - c[1], P[0][0] - c[0])
            a1 = math.atan2(P[2][1] - c[1], P[2][0] - c[0])
            if a1 - a0 > math.pi:  # keep the short way round the center
                a1 -= 2 * math.pi
            elif a1 - a0 < -math.pi:
                a1 += 2 * math.pi
            R = math.hypot(P[0][0] - c[0], P[0][1] - c[1]) + sgn * t
            out += [(c[0] + R * math.cos(a0 + (a1 - a0) * i / 10), c[1] + R * math.sin(a0 + (a1 - a0) * i / 10)) for i in range(11)]
        else:
            for i in range(25):
                (r, z), (dr, dz) = _bez(P, i / 24)
                L = math.hypot(dr, dz)
                out.append((r + t * dz / L, z - t * dr / L))
    clean = [out[0]]
    for p in out[1:]:
        if math.dist(p, clean[-1]) > 0.05:
            clean.append(p)
    return clean


def _trim(pts, z0, z1):
    res = []
    for (ra, za), (rb, zb) in zip(pts[:-1], pts[1:]):
        for zc in (z0, z1):
            if (za - zc) * (zb - zc) < 0:
                res.append((ra + (rb - ra) * (zc - za) / (zb - za), zc))
        if z0 <= zb <= z1:
            res.append((rb, zb))
    res.sort(key=lambda p: p[1])
    return res


def channels_fast(segs, t_hw, h, n, frac, z0, z1):
    """n coolant channels (height h under a hot wall t_hw, between stations z0 and z1), each a narrow revolved
    sector of the channel layer taking `frac` of its angular pitch; returned as one compound (no booleans)."""
    a = _trim(offset_dense(segs, t_hw), z0, z1)
    b = _trim(offset_dense(segs, t_hw + h), z0, z1)
    wp = cq.Workplane("XZ").moveTo(*a[0]).spline(a[1:], includeCurrent=True).lineTo(*b[-1])
    wp = wp.spline(list(reversed(b[:-1])), includeCurrent=True).close()
    one = wp.revolve(360.0 * frac / n, (0, 0, 0), (0, 1, 0)).val()
    return cq.Workplane("XY").add(cq.Compound.makeCompound([one.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 360.0 * i / n)
                                                            for i in range(n)]))

S = [
    Source("S1", "SLM Solutions 3D prints landmark single-piece rocket engine for Orbex", "3D Printing Industry",
           "2019-02-11", "https://3dprintingindustry.com/news/slm-solutions-3d-prints-landmark-single-piece-rocket-engine-for-orbex-148726/",
           "copyrighted, cited only",
           "single piece, nickel alloy, SLM 800 (260 x 500 mm bed, parts up to 800 mm tall); LOX/propane; 90 % "
           "shorter turnaround and over 50 % lower cost than CNC machining; Prime 19 m tall, 1.3 m diameter"),
    Source("S2", "Orbex Prime rocket engine (File:Orbex Prime rocket engine.jpg)", "Orbex, via Wikimedia Commons",
           "2019-02-07", "https://commons.wikimedia.org/wiki/File:Orbex_Prime_rocket_engine.jpg", "CC BY-SA 4.0 (author: Orbex)",
           "oblique close-up of the second-stage engine hanging off the stage's aft ring: the printed chamber with the "
           "ORBEX logo, throat neck, printed flare and bolted flange, and the start of the welded sheet-metal nozzle "
           "extension; the aft ring (stage diameter) is the scale"),
    Source("S3", "Orbex Prime rocket second stage (File:Orbex Prime rocket second stage.jpg)", "Orbex, via Wikimedia Commons",
           "2019-02-07", "https://commons.wikimedia.org/wiki/File:Orbex_Prime_rocket_second_stage.jpg", "CC BY-SA 4.0 (author: Orbex)",
           "side view of the second-stage engineering prototype with fairing; the nozzle extension exit against the "
           "stage diameter"),
    Source("S4", "Prime (rocket)", "Wikipedia", "2026", "https://en.wikipedia.org/wiki/Prime_(rocket)", "CC BY-SA 4.0 (text)",
           "both stages 1.45 m in diameter (citing Orbex's later launch-vehicle page); second stage has one pressure-fed "
           "engine, first stage six gas-generator engines"),
]
d = {
    "bed_w": Dim(260.0, "S1: SLM 800 bed 260 x 500 mm (stated); the chamber's largest diameter must fit the 260 mm side", "exact", unit="mm"),
    "bed_h": Dim(800.0, "S1: parts up to 800 mm tall (stated)", "exact", unit="mm"),
    "stage_d": Dim(1300.0, "S1: Prime 1.3 m diameter (stated, 2019, the date of the photos); S4 gives 1.45 m for the later "
                           "design, which would make the chamber wider than the SLM 800 bed, so 1.3 m is used", "+-0 / +150 mm"),
    "ring_px": Dim(1052.0, "S2 at 1920 px wide: major axis of the stage's aft-ring ellipse (measured)", "+-15 px", unit="px"),
    "persp": Dim(1.24, "S2: the chamber sits about 0.42 m nearer the camera than the ring (0.79 m along the axis, seen 58 deg "
                       "off-axis from the ring's 0.53 ellipse ratio); with the camera 1.6 to 3.3 m from the ring this "
                       "magnifies it 1.15 to 1.35 times (est.)", "+-0.10", unit="-"),
    "fore": Dim(0.85, "S2: axial lengths foreshortened by sin 58 deg (from the ring's ellipse ratio 0.53)", "+-0.04", unit="-"),
    "chamber_od": Dim(240.0, "S2: 240 px across at 0.809 x 1.24 px/mm (scaled); within the SLM 800's 260 mm side (S1)", "+-20 mm"),
    "neck_od": Dim(125.0, "S2: outer surface at the throat neck, 125 px (scaled)", "+-15 mm"),
    "flange_od": Dim(220.0, "S2: bolted flange where the sheet-metal extension starts, 220 px (scaled)", "+-20 mm"),
    "head_to_throat": Dim(412.0, "S2: 350 px from the chamber's rounded head end to the neck, / 0.85 (scaled)", "+-45 mm"),
    "conv_len": Dim(92.0, "S2: 78 px from the end of the cylinder to the neck, / 0.85 (scaled)", "+-15 mm"),
    "throat_to_flange": Dim(61.0, "S2: 52 px from the neck to the flange's bolt circle, / 0.85 (scaled)", "+-12 mm"),
    "ext_exit_d": Dim(980.0, "S3: nozzle-extension exit 220 px against the 295 px stage at the aft end, x 1.3 m (scaled); "
                             "drawn only as the flange the extension bolts to", "+-120 mm"),
    "hot_wall": Dim(1.0, "est.", "unknown"),
    "chan_h": Dim(2.0, "est.", "unknown"),
    "closeout": Dim(1.5, "est.", "unknown"),
    "chan_n": Dim(72, "est.: plausible regenerative channels", "unknown", unit="count"),
    "chan_frac": Dim(0.5, "est.", "unknown", unit="-"),
    "head_h": Dim(40.0, "est.: the rounded head end seen in S2 holds the injector", "+-15 mm"),
    "head_round": Dim(15.0, "S2: the head end is rounded (drawn as a 15 mm chamfer, est.)", "+-8 mm"),
    "flange_t": Dim(12.0, "est.: flange thickness", "+-4 mm"),
    "bolt_n": Dim(24, "S2: bolts visible on the near half of the flange (about 10), so about 24 in all (est.)", "+-4", unit="count"),
    "bolt_d": Dim(6.6, "est.: M6 clearance", "unknown"),
    "orifice_d": Dim(1.5, "est.", "unknown"),
    "pc": Dim(15.0, "est.: pressure-fed second-stage engine (S4), illustrative only", "+-50 %", unit="bar"),
    "gamma": Dim(1.20, "est.: LOX / propane", "+-0.03", unit="-"),
    "cf_eff": Dim(0.97, "est.", "+-0.02", unit="-"),
}
t_hw, h, t_c = d["hot_wall"].value, d["chan_h"].value, d["closeout"].value
T = t_hw + h + t_c
Rc = d["chamber_od"].value / 2 - T
Rt = d["neck_od"].value / 2 - T
Re = d["flange_od"].value / 2 - T - 17.0  # printed flare's gas-side radius at the flange (flange ring 17 mm radial, est.)
hh = d["head_h"].value
z_t_target = d["head_to_throat"].value - hh
conv_angle = math.degrees(math.atan((Rc - Rt) / d["conv_len"].value))
Ln = d["throat_to_flange"].value
segs0, zt0, _ = contour(Rc, Rt, Re, 0.0, conv_angle, 0.8 * Rt, 1.0 * Rt, 0.382 * Rt, 35.0, 20.0, Ln)
Lcyl = z_t_target - zt0
assert Lcyl > 50, Lcyl
segs, zt, ze = contour(Rc, Rt, Re, Lcyl, conv_angle, 0.8 * Rt, 1.0 * Rt, 0.382 * Rt, 35.0, 20.0, Ln)
eps_joint = (Re / Rt) ** 2
eps_full = ((d["ext_exit_d"].value / 2) / Rt) ** 2
cf = cf_ideal(d["gamma"].value, eps_full, 0.0) * d["cf_eff"].value
F = cf * d["pc"].value * 1e5 * math.pi * Rt ** 2 * 1e-6  # N, vacuum, with the full extension (illustrative)
assert ze + hh + 40 < d["bed_h"].value, "engine taller than the SLM 800 build"
assert d["chamber_od"].value < d["bed_w"].value - 4, "chamber wider than the SLM 800 bed side"

body = wall_solid(segs, 0.0, T)
# bolted flange at the end of the printed flare: the sheet-metal nozzle extension bolts on here (S2)
Rf_o = d["flange_od"].value / 2
ft = d["flange_t"].value
r_end = r_at(segs, ze - 0.5, 0.0)
flange = cq.Workplane("XY").workplane(offset=ze - ft).circle(Rf_o).circle(r_end + 1.0).extrude(ft)
flange = flange.cut(cq.Workplane("XY").workplane(offset=ze - ft - 1).polarArray(Rf_o - 7.0, 0, 360, int(d["bolt_n"].value))
                    .circle(d["bolt_d"].value / 2).extrude(ft + 2))
body = body.union(flange)
# propane inlet manifold just upstream of the flange, fed by the pipe seen entering at the neck (S2)
z_m = ze - ft - 14.0
ring, cav, rc = manifold(segs, z_m, 7.0, t_hw, h, wall=1.8)
body = body.union(ring).cut(cav)
v0 = body.val().Volume()
body = body.cut(channels_fast(segs, t_hw, h, int(d["chan_n"].value), d["chan_frac"].value, 3.0, z_m))
assert 0.8 * v0 < body.val().Volume() < v0, "channel cut failed"
# integral injector head with the rounded end seen in S2: fuel ring fed by the channels, LOX dome, orifices, inlets
Ro = Rc + T
k = d["head_round"].value
head = (cq.Workplane("XZ").polyline([(0, -hh), (Ro - k, -hh), (Ro, -hh + k), (Ro, 1.0), (0, 1.0)]).close()
        .revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.union(head)
body = body.cut(cq.Workplane("XY").workplane(offset=-12).circle(Rc + t_hw + h).circle(Rc - 6).extrude(13))  # fuel ring
body = body.cut(cq.Workplane("XY").workplane(offset=-hh + 6).circle(Rc - 22).extrude(hh - 22))  # LOX dome
pts = []
for i, n in ((1, 8), (2, 16), (3, 24), (4, 32)):
    pts += [(i * (Rc - 14) / 4 * math.cos(2 * math.pi * j / n), i * (Rc - 14) / 4 * math.sin(2 * math.pi * j / n)) for j in range(n)]
body = body.cut(cq.Workplane("XY").workplane(offset=-17).pushPoints(pts).circle(d["orifice_d"].value / 2).extrude(18))
body = body.union(cq.Workplane("XY").workplane(offset=-hh - 40).circle(20).extrude(42))  # LOX inlet on the axis
body = body.cut(cq.Workplane("XY").workplane(offset=-hh - 42).circle(14).extrude(42 + 8))
body = body.union(radial_port(rc, z_m, 0.0, 22.0, 9.0)).cut(radial_port(rc, z_m, 0.0, 24.0, 6.5))  # propane inlet
z_tap = 0.45 * Lcyl
body = body.union(radial_port(Ro - 1.0, z_tap, 90.0, 12.0, 6.0)).cut(radial_port(Rc - 1.0, z_tap, 90.0, 14.0 + T, 1.5))  # tap boss
eng = body.rotate((0, 0, 0), (1, 0, 0), 180)

part = Part(
    slug="orbex-prime-single-piece-engine",
    name="Orbex Prime single-piece printed LOX/propane thrust chamber (nickel alloy, SLM 800), scaled from Orbex's photos",
    catalog_id="orbex-prime-single-piece-engine",
    material="IN718",
    process="LPBF",
    grade="C",
    grade_reason="the outline is scaled from Orbex's own CC BY-SA photos (S2, S3) using the stage's stated 1.3 m "
                 "diameter (S1): chamber OD, neck OD, flange OD and the head-to-throat, converging and flare lengths "
                 "are scaled (+-10 to 20 %, mostly from the perspective correction); the SLM 800's stated 260 x 800 mm "
                 "(S1) bounds them; wall stack, channels, the injector head's interior and the bolt count are estimated.",
    sources=S,
    dims=d,
    images=[("ref-orbex-engine-2019.jpg", "S2", "CC BY-SA 4.0, Orbex",
             "second-stage engine on the stage's aft ring: printed chamber, neck, flare, bolted flange, extension"),
            ("ref-orbex-second-stage-2019.jpg", "S3", "CC BY-SA 4.0, Orbex",
             "second-stage prototype: nozzle-extension exit against the stage diameter")],
    plausible=["wall stack 1.0 / 2.0 / 1.5 mm and 72 channels", "the injector head's interior (fuel ring, LOX dome, "
               "80 orifices) and the inlet sizes", "the 24-bolt pattern and 12 mm flange", "the instrumentation boss",
               "IN718 for S1's unnamed 'nickel alloy'"],
    pins_down=["one printed piece: rounded injector head, chamber, throat neck and a short flare ending at the bolted "
               "flange of a separate welded sheet-metal nozzle extension (S2)",
               f"chamber about {d['chamber_od'].value:.0f} mm across and {d['head_to_throat'].value + Ln:.0f} mm from the "
               f"head to the flange; throat about {2 * Rt:.0f} mm (contraction {(Rc / Rt) ** 2:.1f}); area ratio "
               f"{eps_joint:.1f} at the flange and about {eps_full:.0f} at the extension exit (S2, S3 scaled)",
               f"illustrative vacuum thrust about {F / 1000:.0f} kN at 15 bar (est.)"],
    still_guessed=["chamber pressure, thrust and propellant split", "the cooling layout (channels drawn plausibly)",
                   "whether the first-stage engines share the chamber"],
    min_wall=d["hot_wall"].value,
    min_hole=d["orifice_d"].value,
    section_axis="y",
    view=(1.0, -1.1, 0.6),
    role="Second-stage engine of Orbex Prime, a 19 m, 1.3 m diameter (2019 figures; Orbex later gave 1.45 m) small "
         "launcher burning LOX and (renewable) propane (S1, S4). The thrust chamber, with its regenerative channels and "
         "injector, was printed as a single nickel-alloy piece on an SLM 800 and unveiled at Orbex's Forres "
         "headquarters in February 2019 (S1). Orbex's photos (S2, S3) show it hung from the second stage's aft ring on a "
         "gimbal frame, fed through flexible lines, with a large welded sheet-metal nozzle extension (exit about 1 m) "
         "bolted to the printed flare's flange.",
    method=f"""
1. Scale: in S2 (1920 px wide) the stage's aft ring is a 1052 px ellipse (major axis) for the stated 1.3 m (S1):
   0.809 px/mm at the ring. Its 0.53 ellipse ratio puts the view 58 deg off the axis, so axial lengths are
   foreshortened by 0.85 and the chamber, 0.79 m along the axis from the ring, is about 0.42 m nearer the camera;
   with the camera 1.6 to 3.3 m away that magnifies it 1.15 to 1.35 times (1.24 used): about 1.0 px/mm.
2. Measured: chamber 240 px across, neck 125 px, flange 220 px; head end to neck 350 px, cylinder end to neck 78 px,
   neck to flange 52 px (lengths divided by 0.85). The 240 mm chamber fits the SLM 800's 260 mm side (S1); the
   later 1.45 m stage figure (S4) would make it 268 mm, so the 2019 1.3 m figure is used.
3. Gas side: wall stack 4.5 mm (est.) inside those outer diameters gives Dc = {2 * Rc:.0f} mm and Dt = {2 * Rt:.0f} mm;
   the converging cone ({conv_angle:.0f} deg) and a {Lcyl:.0f} mm cylinder put the throat {zt:.0f} mm from the
   injector face; a short bell flares to {2 * Re:.0f} mm at the flange.
4. S3: the extension exit is 220 px against 295 px of stage at the aft end, about 0.98 m, area ratio about
   {eps_full:.0f}; the extension itself is sheet metal (weld seams in S2) and is not drawn.
5. Plausible: 72 channels under a 1 mm hot wall up to a propane manifold just upstream of the flange (a pipe enters
   there in S2), an integral head with a fuel ring, LOX dome and 80 orifices, a LOX inlet on the axis, a tap boss.
""",
    section_suggestion="a 100 mm arc of the throat neck wall with its channels, 10 mm tall, on the T3 plate",
    print_note="""
The printed chamber (about 0.24 m across and 0.5 m long) is beyond FT-1 whole. Print a 100 mm arc of the throat-neck
wall with its 2 mm channels on the T3 plate, or a 36 mm core of the injector head on the D40 plate.
""",
)

if __name__ == "__main__":
    finish(part, eng, HERE, tol=0.08, angtol=0.25)
