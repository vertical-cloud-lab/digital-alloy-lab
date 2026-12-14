"""Agnikul Cosmos Agnilet: single-piece LPBF Inconel semi-cryogenic (LOX / aviation turbine fuel) engine of 6.2 kN,
with injector plate, igniter, chamber, nozzle and regenerative channels printed as one part on an EOS machine
(flown on Agnibaan SOrTeD, 30 May 2024). Reconstruction for issue 430 from the overall view in Agnikul's patent
US 12,313,024 B2 (FIG. 5); every number is a Dim with its source. Run with the CadQuery env: python build.py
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
    Source("S1", "Agnikul wins US patent for its new single-piece 3D printed Inconel engine", "3D Printing Industry",
           "2025", "https://3dprintingindustry.com/news/agnikul-wins-us-patent-for-its-new-single-piece-3d-printed-inconel-engine-243417/",
           "copyrighted, cited only", "single-piece Inconel engine, no welds, joints or fasteners; ~1 m Inconel engine"),
    Source("S2", "Manufacturing of a single piece rocket engine (US 12,313,024 B2)", "Agnikul Cosmos Pvt Ltd", "2025-05-27",
           "https://patents.google.com/patent/US12313024B2/en", "US patent (public domain drawings)",
           "claims: injector plate, chamber, igniter, nozzle and regenerative channels in one LPBF part; Inconel 718 "
           "or CuCrZr; about 5-6 kg against 20-25 kg conventional; under 96 h to make; FIG. 5 overall engine "
           "(proportions read here); FIG. 6 depowdering orientations"),
    Source("S3", "3D printed rocket (Agnikul's Agnibaan SOrTeD)", "IEEE Spectrum", "2024",
           "https://spectrum.ieee.org/3d-printed-rocket", "copyrighted, cited only",
           "EOS metal printer, about three days per engine, Inconel; 6.2 kN per engine (via search summary)"),
]
d = {
    "thrust": Dim(6.2, "S3 and Agnikul's vehicle page: 6.2 kN per engine (stated), taken as sea level", "+-5 %", unit="kN"),
    "pc": Dim(35.0, "est.: chamber pressure not published", "+-30 %", unit="bar"),
    "gamma": Dim(1.22, "est.: LOX / kerosene-type fuel", "+-0.03", unit="-"),
    "eps": Dim(5.0, "S2 FIG. 5: exit inside about 2.25 x the throat (read), close to sea-level optimum at 35 bar", "+-1.5", unit="-"),
    "cf_eff": Dim(0.97, "est.", "+-0.02", unit="-"),
    "contraction": Dim(4.5, "S2 FIG. 5: chamber about 2 x the throat outside diameter", "+-1", unit="-"),
    "cyl_ratio": Dim(0.93, "S2 FIG. 5: cylinder about 0.93 x the chamber outside diameter long", "+-0.15", unit="-"),
    "nozzle_ratio": Dim(0.79, "S2 FIG. 5: nozzle about 0.79 x the chamber outside diameter long", "+-0.15", unit="-"),
    "conv_angle": Dim(35.0, "S2 FIG. 5", "+-8 deg", unit="deg"),
    "plate_ratio": Dim(1.14, "S2 FIG. 5: injector plate about 1.14 x the chamber outside diameter", "+-0.08", unit="-"),
    "hot_wall": Dim(0.8, "est.", "unknown"),
    "chan_h": Dim(1.5, "est.", "unknown"),
    "closeout": Dim(1.5, "est.", "unknown"),
    "chan_n": Dim(40, "est.: S2 FIG. 5 detail 508 shows a ring of channels in the wall, count not legible", "unknown", unit="count"),
    "chan_frac": Dim(0.5, "est.", "unknown", unit="-"),
    "plate_t": Dim(16.0, "est.: injector plate with its fuel manifold", "+-5 mm"),
    "elements_outer": Dim(8, "S2 FIG. 5: eight marks on the outer ring of the injector plate", "+-2", unit="count"),
    "elements_inner": Dim(8, "S2 FIG. 5 detail 502: a ring of about eight orifices round the central element", "+-2", unit="count"),
    "orifice_d": Dim(1.2, "est.: element orifice", "unknown"),
    "mass_check": Dim(5.5, "S2: engine about 5-6 kg (stated); the model's IN718 mass is compared against it", "+-0.5", unit="kg"),
}
F = d["thrust"].value * 1e3
pc = d["pc"].value * 1e5
cf = cf_ideal(d["gamma"].value, d["eps"].value, 1.01325 / d["pc"].value) * d["cf_eff"].value
At = F / (cf * pc) * 1e6  # mm2: At = F / (Cf Pc)
Rt = math.sqrt(At / math.pi)
Rc = Rt * math.sqrt(d["contraction"].value)
Re = Rt * math.sqrt(d["eps"].value)
t_hw, h, t_c = d["hot_wall"].value, d["chan_h"].value, d["closeout"].value
T = t_hw + h + t_c
Dco = 2 * (Rc + T)  # chamber outside diameter, FIG. 5's yardstick
segs, zt, ze = contour(Rc, Rt, Re, d["cyl_ratio"].value * Dco, d["conv_angle"].value, 0.8 * Rt, 1.5 * Rt, 0.4 * Rt,
                       22.0, 12.0, d["nozzle_ratio"].value * Dco)
body = wall_solid(segs, 0.0, T)
# integral injector plate on the face end (z < 0), with fuel manifold, elements and a central igniter bore
tp = d["plate_t"].value
Rp = d["plate_ratio"].value * Dco / 2
body = body.union(cq.Workplane("XY").workplane(offset=-tp).circle(Rp).extrude(tp + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=-tp + 4).circle(Rc - 2).circle(6).extrude(tp - 9))
outer = [(0.68 * Rc * math.cos(2 * math.pi * k / 8 + math.pi / 8), 0.68 * Rc * math.sin(2 * math.pi * k / 8 + math.pi / 8))
         for k in range(int(d["elements_outer"].value))]
inner = [(0.25 * Rc * math.cos(2 * math.pi * k / 8), 0.25 * Rc * math.sin(2 * math.pi * k / 8))
         for k in range(int(d["elements_inner"].value))]
body = body.cut(cq.Workplane("XY").workplane(offset=-6).pushPoints(outer + inner).circle(d["orifice_d"].value / 2).extrude(7))
body = body.cut(cq.Workplane("XY").workplane(offset=-tp - 1).circle(3.0).extrude(tp + 2))  # igniter bore
# side inlet block at the head (S2 FIG. 5) and a coolant inlet boss at the base
blk = cq.Workplane("XY").box(30, 22, 14).translate((Rp + 8, 0, -tp / 2))
body = body.union(blk).cut(cq.Workplane("YZ").circle(5).extrude(40).translate((Rp - 6, 0, -tp / 2)))
ring, cav, rc = manifold(segs, ze - 10.0, 7.0, t_hw, h, wall=2.0)
body = body.union(ring).union(radial_port(rc, ze - 10.0, 90.0, 22.0, 5.0)).cut(cav)
body = body.cut(radial_port(rc, ze - 10.0, 90.0, 24.0, 3.0))
# mounting lug on the cylinder (S2 FIG. 5)
lug = cq.Workplane("XY").box(10, 18, 30).translate((0, -(Rc + T + 4), 0.45 * d["cyl_ratio"].value * Dco))
body = body.union(lug).cut(cq.Workplane("XZ").circle(3.2).extrude(30).translate((0, -(Rc + T - 6), 0.45 * d["cyl_ratio"].value * Dco)))
# regenerative channels from the base manifold up under the plate (the fuel then feeds the plate's manifold)
body = body.cut(channels_fast(segs, t_hw, h, int(d["chan_n"].value), d["chan_frac"].value, 4.0, ze - 10.0))
body = body.cut(cq.Workplane("XY").workplane(offset=-tp + 4).circle(Rc + t_hw + h).circle(Rc - 2.5).extrude(10))
eng = body.rotate((0, 0, 0), (1, 0, 0), 180)

part = Part(
    slug="agnikul-agnilet-single-piece-inconel-engine",
    name="Agnikul Agnilet single-piece printed semi-cryogenic engine (6.2 kN, Inconel, LPBF)",
    catalog_id="agnikul-agnilet-single-piece-inconel-engine",
    material="IN718",
    process="LPBF",
    grade="D",
    grade_reason="the outline and features (injector plate with element ring, side inlet block, mounting lug, "
                 "throat, base manifold with a side port) are read from the patent's overall view (S2 FIG. 5, "
                 "perspective, no dimensions); the scale comes from a throat sized for 6.2 kN at an estimated "
                 "35 bar; the patent's 5-6 kg engine mass suggests the real engine is up to 1.3x larger.",
    sources=S,
    dims=d,
    plausible=["chamber pressure (35 bar), hence the absolute size", f"{int(d['chan_n'].value)} channels of "
               f"{d['chan_h'].value} mm under a {d['hot_wall'].value} mm wall", "element orifices, plate manifold, "
               "igniter bore, inlet block and lug sizes"],
    pins_down=["one printed piece containing injector plate, igniter, chamber, nozzle and regenerative channels (S2 claim 6)",
               "outline ratios against the chamber diameter (S2 FIG. 5)", f"throat {2 * Rt:.0f} mm from At = F / (Cf Pc), "
               f"Cf = {cf:.2f}", "mass check: the model weighs about 2.3 kg in IN718, under half the patent's 5-6 kg, so "
               "the real engine is likely larger (a chamber pressure nearer 20 bar would scale it about 1.3x) or "
               "much thicker-walled than drawn"],
    still_guessed=["chamber pressure and every absolute dimension", "channel count and the injector element design "
                   "(S2 claims pintle, coaxial or showerhead)", "the ~1 m single-piece engine (Agnite) named in S1 is not drawn"],
    min_wall=d["hot_wall"].value,
    min_hole=d["orifice_d"].value,
    section_axis="y",
    view=(1.0, -1.1, 0.6),
    role="The Agnilet is the engine of Agnikul's Agnibaan launcher: a 6.2 kN LOX / aviation-turbine-fuel engine printed "
         "as a single Inconel piece with its injector plate, igniter, chamber, nozzle and fuel-cooled channels, no "
         "welds or fasteners (S1, S2). One Agnilet flew the Agnibaan SOrTeD suborbital mission on 30 May 2024; "
         "clusters of them are planned for the orbital vehicle (S2 FIG. 9).",
    method=f"""
1. S2 FIG. 5 (patent perspective view) gives the outline against the chamber's outside diameter: plate 1.14x,
   throat outside 0.5x, exit about 1.18x, cylinder 0.93x and nozzle 0.79x long; plus the inlet block, lug, base
   manifold with a side port, and a ring of channels in the wall (detail 508).
2. Scale (est.): At = F / (Cf Pc) with F = 6.2 kN (S3), Pc = 35 bar (est.), Cf = {cf:.2f} (eps 5, sea level) gives
   Dt = {2 * Rt:.1f} mm.
3. Check: S2 gives 5-6 kg for the engine; the model is about 2.3 kg in IN718 (part.yaml), so the scale may be
   low by up to 1.3x (equivalent to Pc near 20 bar) or the real walls and head are heavier.
""",
    section_suggestion="the whole engine at about 0.11x on the D40 plate, or a full-size 36 mm core of the injector plate",
    print_note="""
At roughly 130 mm across and 0.22 m tall, the Agnilet is the smallest whole engine in this batch, yet still over FT-1's
beds at full size. A full-size 36 mm core of the injector plate (15 mm tall) on the D40 plate tests the 1.2 mm
orifices; a full-size 10 mm ring of the throat with its 1.5 mm channels fits the D40 plate too.
""",
    images=[("ref-us12313024-fig5.png", "S2", "US patent drawing (public domain)",
             "US 12,313,024 B2 drawing sheet with FIG. 5, the overall single-piece engine (downsized)")],
)

if __name__ == "__main__":
    finish(part, eng, HERE, tol=0.04, angtol=0.25)
