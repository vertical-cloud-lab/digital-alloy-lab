"""Skyroot Aerospace Raman-1: restartable hypergolic vacuum engine of about 0.9 kN, four of which (with one
Raman-2 and four Raman Mini) power the orbital adjustment module of Vikram-1 (orbit 18 July 2026); described as
fully 3D printed (injector plate printed). Reconstruction for issue 430: a grade-D envelope sized from thrust and
an estimated chamber pressure; every number is a Dim with its source. Run with the CadQuery env: python build.py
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
    Source("S1", "Skyroot's Vikram-1 reaches orbit on India's first fully 3D printed rocket engine", "3D Printing Industry",
           "2026", "https://3dprintingindustry.com/news/skyroots-vikram-1-reaches-orbit-on-indias-first-fully-3d-printed-rocket-engine-253353/",
           "copyrighted, cited only", "Vikram-1 orbit, July 18, 2026; four Raman-1 engines (MMH/NTO) on the fourth "
           "stage; machine, alloy and part count not disclosed (via search summary)"),
    Source("S2", "Raman Engine", "Wikipedia", "2026", "https://en.wikipedia.org/wiki/Raman_Engine", "copyrighted, cited only",
           "Raman-1 890 N; Raman-2 820 N sea level / 1,500 N vacuum; 3D printed injector plate; Vikram-1 fourth stage "
           "4 x Raman-1 + 1 x Raman-2 + 4 x Raman Mini, about 5.26 kN; first test 12 August 2020"),
]
d = {
    "thrust": Dim(0.89, "S2: Raman-1 890 N (stated), taken as vacuum", "+-10 %", unit="kN"),
    "pc": Dim(8.5, "est.: the nominal 8.5 bar reported for Raman-2 (search summary) applied to Raman-1", "+-30 %", unit="bar"),
    "gamma": Dim(1.24, "est.: hypergolic MMH or UDMH / NTO", "+-0.03", unit="-"),
    "eps": Dim(40.0, "est.: vacuum engine", "+-15", unit="-"),
    "cf_eff": Dim(0.97, "est.", "+-0.02", unit="-"),
    "contraction": Dim(6.0, "est.: small storable engine", "+-2", unit="-"),
    "lstar": Dim(800.0, "est.: L* for hypergolic storables", "+-200 mm"),
    "conv_angle": Dim(40.0, "est.", "+-8 deg", unit="deg"),
    "hot_wall": Dim(0.8, "est.", "unknown"),
    "chan_h": Dim(1.2, "est.", "unknown"),
    "closeout": Dim(1.0, "est.", "unknown"),
    "chan_n": Dim(36, "est.: plausible regenerative channels to area ratio 6", "unknown", unit="count"),
    "chan_frac": Dim(0.5, "est.", "unknown", unit="-"),
    "eps_cooled": Dim(6.0, "est.: channels end at a manifold at area ratio 6; the bell beyond is solid "
                           "(radiation-cooled)", "+-3", unit="-"),
    "head_t": Dim(22.0, "est.: printed injector head (S2: injector plate printed)", "+-6 mm"),
    "orifice_d": Dim(0.7, "est.: impinging-doublet orifice", "unknown"),
}
F = d["thrust"].value * 1e3
cf = cf_ideal(d["gamma"].value, d["eps"].value) * d["cf_eff"].value
At = F / (cf * d["pc"].value * 1e5) * 1e6  # mm2: At = F / (Cf Pc)
Rt = math.sqrt(At / math.pi)
Rc = Rt * math.sqrt(d["contraction"].value)
Re = Rt * math.sqrt(d["eps"].value)
Ln = bell_length(Rt, d["eps"].value)
segs0, zt0, ze0 = contour(Rc, Rt, Re, 50.0, d["conv_angle"].value, 0.8 * Rt, 1.5 * Rt, 0.382 * Rt, 33.0, 8.0, Ln)
Lconv = zt0 - 50.0
Vconv = math.pi / 3 * Lconv * (Rc ** 2 + Rc * Rt + Rt ** 2)
Lcyl = max((d["lstar"].value * At - Vconv) / (math.pi * Rc ** 2), 10.0)
segs, zt, ze = contour(Rc, Rt, Re, Lcyl, d["conv_angle"].value, 0.8 * Rt, 1.5 * Rt, 0.382 * Rt, 33.0, 8.0, Ln)
t_hw, h, t_c = d["hot_wall"].value, d["chan_h"].value, d["closeout"].value
T = t_hw + h + t_c
body = wall_solid(segs, 0.0, T)
# station where the cooled section ends (area ratio eps_cooled), found on the bell
z_m = ze
for kind, pts in offset_pts(segs, 0.0):
    for r, z in pts:
        if z > zt and r >= Rt * math.sqrt(d["eps_cooled"].value):
            z_m = min(z_m, z)
ring, cav, rc = manifold(segs, z_m, 6.0, t_hw, h, wall=1.8)
body = body.union(ring).union(radial_port(rc, z_m, 0.0, 16.0, 4.0)).cut(cav).cut(radial_port(rc, z_m, 0.0, 18.0, 2.2))
# injector head: plate with doublet orifices, fuel and oxidizer inlet bosses, valve mounting face
th = d["head_t"].value
body = body.union(cq.Workplane("XY").workplane(offset=-th).circle(Rc + T + 6).extrude(th + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=-th + 4).circle(Rc - 1).extrude(th - 10))  # oxidizer plenum
pts = [(0.62 * Rc * math.cos(2 * math.pi * k / 12), 0.62 * Rc * math.sin(2 * math.pi * k / 12)) for k in range(12)]
pts += [(0.30 * Rc * math.cos(2 * math.pi * k / 6 + 0.5), 0.30 * Rc * math.sin(2 * math.pi * k / 6 + 0.5)) for k in range(6)]
body = body.cut(cq.Workplane("XY").workplane(offset=-7).pushPoints(pts).circle(d["orifice_d"].value / 2).extrude(8))
for ang in (0.0, 180.0):
    body = body.union(radial_port(Rc, -th / 2, ang, 20.0, 6.0)).cut(radial_port(Rc - 4, -th / 2, ang, 26.0, 2.5))
body = body.union(cq.Workplane("XY").workplane(offset=-th - 6).rect(0.9 * Rc * 2, 0.9 * Rc).extrude(7))
body = body.cut(channels_fast(segs, t_hw, h, int(d["chan_n"].value), d["chan_frac"].value, 3.0, z_m))
eng = body.rotate((0, 0, 0), (1, 0, 0), 180)

part = Part(
    slug="skyroot-raman-1-engine",
    name="Skyroot Raman-1 restartable hypergolic vacuum engine (~0.9 kN), printed (envelope reconstruction)",
    catalog_id="skyroot-raman-1-engine",
    material="IN718",
    process="LPBF",
    grade="D",
    grade_reason="no figure or dimension found; the envelope is sized from the stated 890 N with an estimated "
                 "8.5 bar chamber pressure and vacuum area ratio 40, so every dimension is an estimate.",
    sources=S,
    dims=d,
    plausible=["the whole geometry: contour, regenerative channels to area ratio 6 and a solid radiation-cooled bell "
               "beyond, injector head with doublet orifices and two inlet bosses, valve mounting pad",
               "IN718 (Skyroot has not disclosed the alloy, S1)"],
    pins_down=["about 890 N per Raman-1, hypergolic, restartable, four on Vikram-1's orbital adjustment module (S1, S2)",
               f"throat about {2 * Rt:.0f} mm from At = F / (Cf Pc) at the estimated 8.5 bar (Cf {cf:.2f})"],
    still_guessed=["chamber pressure, area ratio, cooling scheme and every dimension", "which parts are printed (S2 "
                   "names the injector plate; S1 says fully printed)"],
    min_wall=d["hot_wall"].value,
    min_hole=d["orifice_d"].value,
    section_axis="y",
    view=(1.0, -1.1, 0.6),
    role="Raman-1 is the restartable hypergolic thruster of Skyroot's Vikram-1 orbital adjustment module (fourth stage): "
         "four of them, with one Raman-2 and four Raman Mini, give about 5.26 kN in vacuum for final orbit insertion "
         "and corrections (S2). Vikram-1 reached orbit on 18 July 2026 (S1).",
    method=f"""
1. Thrust 890 N (S2), taken as vacuum. Chamber pressure 8.5 bar (est., the value reported for Raman-2), area ratio
   40 (est.): Cf = {cf:.2f}, At = F / (Cf Pc) = {At:.0f} mm^2, Dt = {2 * Rt:.1f} mm.
2. Contraction ratio 6 and L* 0.8 m (est.) give a {Lcyl:.0f} mm cylinder; 80 % bell to area ratio 40.
3. Plausible construction: fuel-cooled channels from a manifold at area ratio 6 up to the head, solid bell beyond,
   printed injector head with 18 doublet orifices and two inlets.
""",
    section_suggestion="a full-size 36 mm core of the injector head (15 mm tall) on the D40 plate",
    print_note="""
The engine (about 0.2 m across the bell, 0.4 m long) does not fit FT-1 whole. The injector head's 0.7 mm doublet
orifices are near FT-1's limit for open holes, which makes a full-size 36 mm core of the head on the D40 plate a
good resolution test.
""",
)

if __name__ == "__main__":
    finish(part, eng, HERE, tol=0.04, angtol=0.25)
