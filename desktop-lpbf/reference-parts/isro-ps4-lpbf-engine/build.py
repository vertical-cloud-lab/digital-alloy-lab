"""ISRO PS4 engine (PSLV fourth stage, 7.33 kN vacuum, NTO / MMH, 8.3 bar), redesigned for additive manufacturing
by LPSC and printed as one piece by laser powder bed fusion at Wipro 3D (14 parts to 1, 19 welds eliminated);
qualified by a 665 s hot test on 9 May 2024. Reconstruction for issue 430: outline from ISRO's photo, scaled
from the throat that ISRO's stated thrust, chamber pressure and Isp fix. Every number is a Dim with its source.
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
    Source("S1", "India makes breakthrough by test-firing new 3D-printed rocket engine", "Space.com / PTI", "2024-05-11",
           "https://space.com/india-test-fires-3d-printed-rocket-engine", "copyrighted, cited only",
           "14 parts to 1, 19 welds; 13.7 kg powder against 565 kg of forgings and sheets; 60 % less production time"),
    Source("S2", "ISRO successfully conducts long-duration hot tests of Additive Manufactured Liquid Engine", "ISRO",
           "2024-05", "https://www.isro.gov.in/ISRO_EN/ISRO_successfully_conducts_long-duration_hot_tests.html",
           "copyrighted, cited only (photo copied to the private vendor cache)",
           "7.33 kN vacuum thrust of the PS4; NTO/MMH pressure-fed; LPBF at Wipro 3D; 665 s on 9 May 2024; table: "
           "Pc 8.33 +-0.125 bar expected, 8.29 achieved; MR 1.40 / 1.37; Isp 307 +-2 s / 307.7 s; photo 'PS4 engine "
           "realized through AM route' (outline read here)"),
]
d = {
    "thrust": Dim(7.33, "S2 (stated, vacuum)", "+-1 %", unit="kN"),
    "pc": Dim(8.33, "S2 table (stated, expected; 8.29 achieved)", "+-0.125 bar", unit="bar"),
    "isp": Dim(307.0, "S2 table (stated, expected; 307.7 achieved)", "+-2 s", unit="s"),
    "cstar": Dim(1620.0, "est.: NTO/MMH at MR 1.4 and 8.3 bar, about 95 % of theoretical; gives Cf = 1.86, consistent "
                         "with a high-area-ratio vacuum nozzle", "+-4 %", unit="m/s"),
    "px_neck": Dim(95.0, "S2 photo: outside of the neck (throat) about 95 px", "+-4 px", unit="px"),
    "px_body": Dim(180.0, "S2 photo: widest part of the chamber about 180 px", "+-6 px", unit="px"),
    "px_skirt": Dim(185.0, "S2 photo: skirt at the bottom about 185 px", "+-6 px", unit="px"),
    "px_plate": Dim(240.0, "S2 photo: mounting plate about 240 px wide", "+-10 px", unit="px"),
    "px_height": Dim(420.0, "S2 photo: plate top to skirt bottom about 420 px", "+-10 px", unit="px"),
    "px_cyl": Dim(53.0, "S2 photo: near-parallel part below the plate about 53 px", "+-15 px", unit="px"),
    "px_nozzle": Dim(110.0, "S2 photo: neck to skirt bottom about 110 px", "+-10 px", unit="px"),
    "hot_wall": Dim(1.0, "est.", "unknown"),
    "chan_h": Dim(2.0, "est.", "unknown"),
    "closeout": Dim(1.5, "est.", "unknown"),
    "chan_n": Dim(60, "est.: plausible fuel channels (S2 / Wipro: integral cooling channels)", "unknown", unit="count"),
    "chan_frac": Dim(0.5, "est.", "unknown", unit="-"),
    "plate_t": Dim(12.0, "est.: mounting plate / injector back", "+-4 mm"),
    "orifice_d": Dim(1.2, "est.: impinging-element orifice", "unknown"),
    "tubes": Dim(4, "S2 photo: four diagonal members from the plate down to the skirt (read as transfer tubes or "
                    "ribs)", "+-1", unit="count"),
}
mdot = d["thrust"].value * 1e3 / (d["isp"].value * 9.80665)
At = mdot * d["cstar"].value / (d["pc"].value * 1e5) * 1e6  # mm2: At = mdot c* / Pc
Rt = math.sqrt(At / math.pi)
cf_check = d["thrust"].value * 1e3 / (d["pc"].value * 1e5 * At * 1e-6)
t_hw, h, t_c = d["hot_wall"].value, d["chan_h"].value, d["closeout"].value
T = t_hw + h + t_c
MMPX = (2 * Rt + 2 * T) / d["px_neck"].value  # photo scale from the physics throat
Rc = d["px_body"].value * MMPX / 2 - T
Re = d["px_skirt"].value * MMPX / 2 - T - 3.0
tp = d["plate_t"].value
Lcyl = d["px_cyl"].value * MMPX
Ln = d["px_nozzle"].value * MMPX
H = d["px_height"].value * MMPX
# convergent half-angle chosen so the total height matches the photo (long tapered chamber)
th_c = 10.0
for _ in range(40):
    segs, zt, ze = contour(Rc, Rt, Re, Lcyl, th_c, 1.0 * Rt, 1.5 * Rt, 0.382 * Rt, 30.0, 15.0, Ln)
    th_c *= ((ze + tp) / H) ** 1.5
segs, zt, ze = contour(Rc, Rt, Re, Lcyl, th_c, 1.0 * Rt, 1.5 * Rt, 0.382 * Rt, 30.0, 15.0, Ln)
Lconv = zt - Lcyl
Vc = math.pi * Rc ** 2 * Lcyl + math.pi / 3 * Lconv * (Rc ** 2 + Rc * Rt + Rt ** 2)
Lstar = Vc / At
body = wall_solid(segs, 0.0, T)
# skirt manifold (coolant in) and the mounting plate / injector back
z_m = ze - 14.0
ring, cav, rc = manifold(segs, z_m, 9.0, t_hw, h, wall=2.0)
body = body.union(ring).cut(cav)
# fuel channels from the skirt manifold up to the head (cut before the external features are added)
v_before = body.val().Volume()
body = body.cut(channels_fast(segs, t_hw, h, int(d["chan_n"].value), d["chan_frac"].value, 3.0, z_m))
assert 0.8 * v_before < body.val().Volume() < v_before, "channel cut failed"
W = d["px_plate"].value * MMPX
body = body.union(cq.Workplane("XY").workplane(offset=-tp).rect(W, 0.92 * W).extrude(tp + 1))
body = body.cut(cq.Workplane("XY").workplane(offset=-tp - 1).rect(W - 24, 0.92 * W - 24, forConstruction=True).vertices()
                .circle(5.5).extrude(tp + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=-tp + 3).circle(Rc - 3).circle(8).extrude(tp - 7))  # propellant plenum
pts = [(0.7 * Rc * math.cos(2 * math.pi * k / 24), 0.7 * Rc * math.sin(2 * math.pi * k / 24)) for k in range(24)]
pts += [(0.4 * Rc * math.cos(2 * math.pi * k / 12 + 0.26), 0.4 * Rc * math.sin(2 * math.pi * k / 12 + 0.26)) for k in range(12)]
body = body.cut(cq.Workplane("XY").workplane(offset=-5).pushPoints(pts).circle(d["orifice_d"].value / 2).extrude(6))
# four diagonal transfer tubes / ribs from the plate to the skirt manifold (S2 photo)
for k in range(int(d["tubes"].value)):
    for z0, da in ((2.0, 35.0), (4.0, 33.0), (6.0, 31.0)):  # retry nearby placements if a boolean misbehaves
        a0 = math.radians(45 + 90 * k)
        a1 = a0 + math.radians(da)
        p0 = cq.Vector((Rc + T + 4.5) * math.cos(a0), (Rc + T + 4.5) * math.sin(a0), z0)
        p1 = cq.Vector(rc * math.cos(a1), rc * math.sin(a1), z_m)
        v = p1 - p0
        tube = cq.Solid.makeCylinder(5.0, v.Length, p0, v.normalized())
        trial = body.union(cq.Workplane("XY").add(tube))
        if trial.val().isValid() and trial.val().Volume() > body.val().Volume():
            body = trial
            break
eng = body.rotate((0, 0, 0), (1, 0, 0), 180)

part = Part(
    slug="isro-ps4-lpbf-engine",
    name="ISRO PS4 engine printed as one piece by LPBF (7.33 kN, NTO/MMH; Wipro 3D, qualified May 2024)",
    catalog_id="isro-ps4-lpbf-engine",
    material="IN718",
    process="LPBF",
    grade="C",
    grade_reason="outline read from ISRO's photo of the printed engine (S2) and scaled from the throat, which ISRO's "
                 "stated thrust, chamber pressure and Isp fix to about +-3 % (with an estimated c*); the L* that "
                 "results (about 0.8 m) is right for NTO/MMH, a check on the scale. Channels and the injector are "
                 "plausible only.",
    sources=S,
    dims=d,
    plausible=[f"{int(d['chan_n'].value)} fuel channels of {d['chan_h'].value} mm under a {d['hot_wall'].value} mm "
               "wall, the skirt manifold, the plenum and 36 orifices of the injector", "IN718: the alloy is not stated",
               "the four diagonal members drawn as solid tubes"],
    pins_down=[f"throat {2 * Rt:.1f} mm: mdot = 7.33 kN / (307 s g) = {mdot:.2f} kg/s, At = mdot c* / Pc with Pc 8.33 bar "
               f"(S2) and c* 1620 m/s (est.); Cf = F / (Pc At) = {cf_check:.2f}, a sensible vacuum value",
               f"outline from the photo at {MMPX:.3f} mm/px: chamber {2 * Rc:.0f} mm inside, plate {W:.0f} mm, height "
               f"{H:.0f} mm, skirt exit {2 * Re:.0f} mm inside (area ratio {(Re / Rt) ** 2:.1f} at the printed exit)",
               f"chamber volume / throat area: L* = {Lstar / 1000:.2f} m, typical of NTO/MMH engines",
               "one piece replacing 14 parts and 19 welds; 13.7 kg of powder (S1, S2)"],
    still_guessed=["channel layout, wall thicknesses, injector pattern and plate details",
                   "what the photo's diagonal members are (transfer tubes or stiffeners)",
                   "the nozzle extension of the flight engine (beyond the printed skirt) is not drawn"],
    min_wall=d["hot_wall"].value,
    min_hole=d["orifice_d"].value,
    section_axis="y",
    view=(1.0, -1.1, 0.6),
    role="The PS4 engine is the pressure-fed NTO/MMH engine of the PSLV fourth stage (also used in the first stage's "
         "roll control). LPSC redesigned it for additive manufacturing and Wipro 3D printed it in one piece by LPBF: "
         "14 parts and 19 welds became one, from 13.7 kg of powder instead of 565 kg of forgings and sheets. After "
         "four development tests (74 s) it passed a 665 s qualification test on 9 May 2024 (S1, S2).",
    method=f"""
1. Throat from ISRO's table (S2): mdot = F / (Isp g) = {mdot:.2f} kg/s; with c* 1620 m/s (est.) and Pc 8.33 bar,
   At = mdot c* / Pc = {At:.0f} mm^2, Dt = {2 * Rt:.1f} mm.
2. Photo scale: the neck's outside (95 px) = Dt + 2 x {T:.1f} mm wall, so {MMPX:.3f} mm/px. Read off: chamber 180 px,
   skirt 185 px, plate 240 px, height 420 px, parallel part 53 px, nozzle 110 px.
3. The convergent is a long shallow cone ({th_c:.1f} deg half-angle, solved so the height matches the photo); the
   resulting L* = {Lstar / 1000:.2f} m is typical of NTO/MMH engines, which supports the scale.
4. Plausible inside: {int(d['chan_n'].value)} channels from the skirt manifold to the head, a plenum and 36 orifices.
""",
    section_suggestion="a 10 mm-tall ring of the throat (about 90 mm across) does not fit; print a 100 mm arc of it on the T3 plate",
    print_note="""
At about 0.23 m across the plate and 0.4 m tall the engine is beyond FT-1 whole (best about 0.06x). A full-size
100 mm arc of the throat wall, 10 mm tall, with its 2 mm channels fits the T3 plate; the injector's 1.2 mm
orifices are a good full-size test on a 36 mm core (D40 plate).
""",
)

if __name__ == "__main__":
    finish(part, eng, HERE, tol=0.05, angtol=0.25)
