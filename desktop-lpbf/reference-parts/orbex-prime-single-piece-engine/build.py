"""Orbex Prime engine (LOX / propane), printed in one piece in a nickel alloy on an SLM Solutions SLM 800
(260 x 500 x 800 mm), unveiled February 2019 in Forres, Scotland. Reconstruction for issue 430: a grade-D envelope
bounded by the SLM 800's build volume and sized with thrust-class physics; every number is a Dim with its source.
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
]
d = {
    "bed_w": Dim(260.0, "S1: SLM 800 bed 260 x 500 mm (stated); the one-piece engine's exit must fit the 260 mm side", "exact", unit="mm"),
    "bed_h": Dim(800.0, "S1: parts up to 800 mm tall (stated)", "exact", unit="mm"),
    "pc": Dim(40.0, "est.: not published", "+-30 %", unit="bar"),
    "gamma": Dim(1.20, "est.: LOX / propane", "+-0.03", unit="-"),
    "eps": Dim(10.0, "est.: first-stage class nozzle", "+-4", unit="-"),
    "cf_eff": Dim(0.97, "est.", "+-0.02", unit="-"),
    "exit_od": Dim(240.0, "est.: exit plus wall and manifold kept inside the 260 mm bed side less margins", "+-15 mm"),
    "contraction": Dim(3.5, "est.", "+-1", unit="-"),
    "lstar": Dim(1100.0, "est.: L* for LOX / hydrocarbon", "+-250 mm"),
    "conv_angle": Dim(30.0, "est.", "+-8 deg", unit="deg"),
    "hot_wall": Dim(1.0, "est.", "unknown"),
    "chan_h": Dim(2.0, "est.", "unknown"),
    "closeout": Dim(1.5, "est.", "unknown"),
    "chan_n": Dim(60, "est.: plausible regenerative channels", "unknown", unit="count"),
    "chan_frac": Dim(0.5, "est.", "unknown", unit="-"),
    "head_h": Dim(45.0, "est.: integral injector head", "+-15 mm"),
    "orifice_d": Dim(1.5, "est.", "unknown"),
}
t_hw, h, t_c = d["hot_wall"].value, d["chan_h"].value, d["closeout"].value
T = t_hw + h + t_c
Re = d["exit_od"].value / 2 - T - 6.0
Rt = Re / math.sqrt(d["eps"].value)
At = math.pi * Rt ** 2
cf = cf_ideal(d["gamma"].value, d["eps"].value, 1.01325 / d["pc"].value) * d["cf_eff"].value
F = cf * d["pc"].value * 1e5 * At * 1e-6  # N: F = Cf Pc At (sea level)
Rc = Rt * math.sqrt(d["contraction"].value)
Ln = bell_length(Rt, d["eps"].value)
segs0, zt0, ze0 = contour(Rc, Rt, Re, 50.0, d["conv_angle"].value, 1.0 * Rt, 1.5 * Rt, 0.382 * Rt, 27.0, 12.0, Ln)
Lconv = zt0 - 50.0
Vconv = math.pi / 3 * Lconv * (Rc ** 2 + Rc * Rt + Rt ** 2)
Lcyl = max((d["lstar"].value * At - Vconv) / (math.pi * Rc ** 2), 20.0)
segs, zt, ze = contour(Rc, Rt, Re, Lcyl, d["conv_angle"].value, 1.0 * Rt, 1.5 * Rt, 0.382 * Rt, 27.0, 12.0, Ln)
assert ze + d["head_h"].value < d["bed_h"].value, "engine taller than the SLM 800 build"
body = wall_solid(segs, 0.0, T)
z_m = ze - 12.0
ring, cav, rc = manifold(segs, z_m, 6.0, t_hw, h, wall=1.8)
body = body.union(ring).cut(cav)
v0 = body.val().Volume()
body = body.cut(channels_fast(segs, t_hw, h, int(d["chan_n"].value), d["chan_frac"].value, 3.0, z_m))
assert 0.8 * v0 < body.val().Volume() < v0, "channel cut failed"
# integral injector head: fuel ring manifold fed by the channels, LOX dome, inlets, igniter port
hh = d["head_h"].value
body = body.union(cq.Workplane("XY").workplane(offset=-hh).circle(Rc + T + 10).extrude(hh + 1))
body = body.cut(cq.Workplane("XY").workplane(offset=-12).circle(Rc + t_hw + h).circle(Rc - 6).extrude(13))  # fuel ring
body = body.cut(cq.Workplane("XY").workplane(offset=-hh + 6).circle(Rc - 10).extrude(hh - 22))  # LOX dome
pts = []
for i, n in ((1, 8), (2, 16), (3, 24)):
    pts += [(i * (Rc - 12) / 3 * math.cos(2 * math.pi * k / n), i * (Rc - 12) / 3 * math.sin(2 * math.pi * k / n)) for k in range(n)]
body = body.cut(cq.Workplane("XY").workplane(offset=-17).pushPoints(pts).circle(d["orifice_d"].value / 2).extrude(18))
body = body.union(cq.Workplane("XY").workplane(offset=-hh - 40).circle(18).extrude(42))  # LOX inlet
body = body.cut(cq.Workplane("XY").workplane(offset=-hh - 42).circle(12).extrude(42 + 8))
body = body.union(radial_port(rc, z_m, 0.0, 20.0, 5.0)).cut(radial_port(rc, z_m, 0.0, 22.0, 3.0))  # propane inlet
eng = body.rotate((0, 0, 0), (1, 0, 0), 180)

part = Part(
    slug="orbex-prime-single-piece-engine",
    name="Orbex Prime single-piece printed LOX/propane engine (nickel alloy, SLM 800): envelope reconstruction",
    catalog_id="orbex-prime-single-piece-engine",
    material="IN718",
    process="LPBF",
    grade="D",
    grade_reason="no dimension, thrust or pressure is published; the envelope is bounded by the SLM 800's stated "
                 "260 mm bed side and 800 mm height (S1) and sized with thrust-class physics, so it is a plausible "
                 "shape with the right topology only.",
    sources=S,
    dims=d,
    plausible=["everything: contour, chamber pressure (40 bar) and area ratio (10), channels, manifold, the integral "
               "injector head and inlets", "IN718 for S1's unnamed 'nickel alloy'"],
    pins_down=["one piece, nickel alloy, built on an SLM 800, so it fits 260 x 500 x 800 mm (S1)",
               f"with the exit inside the 260 mm side, the throat is about {2 * Rt:.0f} mm and the sea-level thrust "
               f"about {F / 1000:.0f} kN at 40 bar (est.)"],
    still_guessed=["thrust, chamber pressure and every dimension", "which Prime stage the engine belongs to"],
    min_wall=d["hot_wall"].value,
    min_hole=d["orifice_d"].value,
    section_axis="y",
    view=(1.0, -1.1, 0.6),
    role="Engine of Orbex Prime, a 19 m, 1.3 m diameter small launcher burning LOX and (renewable) propane (S1). The "
         "engine, including its regenerative cooling and injector, was printed as a single nickel-alloy piece on an "
         "SLM 800 and unveiled at Orbex's Forres headquarters in February 2019, then billed as the largest "
         "single-piece printed rocket engine (S1).",
    method=f"""
1. Bound: the engine was printed in one piece on an SLM 800 (S1: 260 x 500 mm bed, 800 mm height), so the exit with
   its wall and manifold is kept inside 240 mm (est.) and the length under 800 mm.
2. Area ratio 10 (est.) gives Dt = {2 * Rt:.0f} mm; at 40 bar (est.) the ideal sea-level Cf {cf:.2f} gives about
   {F / 1000:.0f} kN.
3. Contraction ratio 3.5 and L* 1.1 m (est.) give a {Lcyl:.0f} mm cylinder; 80 % bell; plausible channels, a
   manifold near the exit, an integral head with 48 orifices, a LOX inlet on the axis.
""",
    section_suggestion="a 100 mm arc of the throat wall, 10 mm tall, on the T3 plate",
    print_note="""
The engine (about 0.25 m across and 0.6 m long) is beyond FT-1 whole. Print a 100 mm arc of the throat wall with its
2 mm channels on the T3 plate, or a 36 mm core of the injector head on the D40 plate.
""",
)

if __name__ == "__main__":
    finish(part, eng, HERE, tol=0.08, angtol=0.25)
