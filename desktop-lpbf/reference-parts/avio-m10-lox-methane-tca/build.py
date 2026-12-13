"""Avio M10 (98 kN LOX/methane expander, Vega-E upper stage): full-scale regeneratively cooled thrust chamber
printed by laser melting in two parts, each with an integrated manifold, welded at the middle on the liner and
the outer shell; hot-fired 19 times (450 s) at NASA MSFC in 2019-2020. Reconstruction for issue 430; every number
is a Dim with its source. Run with the CadQuery env: python build.py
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
    Source("S1", "3D-printed thrust chamber passes first tests for Vega evolutions", "ESA", "2020-03-03",
           "https://esa.int/Enabling_Support/Space_Transportation/3D-printed_thrust_chamber_passes_first_tests_for_Vega_evolutions",
           "copyrighted, cited only", "TCA printed in two parts and welded; 19 hot firings, 450 s, NASA MSFC; 10 t "
           "class LOX/methane expander; cooling channels inspected"),
    Source("S2", "Development status of the M10 rocket engine (EUCASS2019-315)", "Avio (Kajon et al.)", "2019",
           "https://www.eucass.eu/doi/EUCASS2019-0315.pdf", "copyrighted, cited only",
           "Sec. 4: chamber in two parts each with an integrated manifold, welded at the middle on the liner and on "
           "the outer shell; sub-scale TCA one part and one material, 20 firings and 370 s (2018); methane-cooled "
           "expander closed cycle; Fig. 5 photo of the full-scale TCA models (proportions read here); Fig. 4 sub-scale"),
    Source("S3", "VEGA Family: M10", "Avio", "2026", "https://www.avio.com/m-10", "copyrighted, cited only",
           "98 kN thrust, mixture ratio 3.4, minimum Isp 362 s (via search summary)"),
]
d = {
    "thrust": Dim(98.0, "S3 (stated), vacuum", "+-2 %", unit="kN"),
    "isp": Dim(362.0, "S3, minimum vacuum Isp (stated)", "+0/-0", unit="s"),
    "pc": Dim(60.0, "est.: not found in the sources read; typical of a methane expander upper-stage engine", "+-20 %", unit="bar"),
    "cstar": Dim(1810.0, "est.: LOX/CH4 at MR 3.4 (S3), 98 % of theoretical", "+-3 %", unit="m/s"),
    "contraction": Dim(4.0, "S2 Fig. 5: chamber about 2.1 x the throat outside diameter (read as a contraction "
                            "ratio near 4, between the photo's 5 and the usual 3)", "+-1", unit="-"),
    "eps_printed": Dim(7.8, "S2 Fig. 5: exit about 2.8 x the throat (the flight nozzle extension continues past it)", "+-2", unit="-"),
    "cyl_len_ratio": Dim(2.4, "S2 Fig. 5: cylinder about 2.4 x the throat outside diameter", "+-0.3", unit="-"),
    "nozzle_len_ratio": Dim(2.0, "S2 Fig. 5: nozzle about 2.0 x the throat outside diameter", "+-0.3", unit="-"),
    "conv_angle": Dim(30.0, "S2 Fig. 5 (about 30 deg convergence)", "+-8 deg", unit="deg"),
    "hot_wall": Dim(1.0, "est.: liner thickness", "unknown"),
    "chan_h": Dim(3.0, "est.: methane channel height", "unknown"),
    "closeout": Dim(3.0, "est.: outer shell", "unknown"),
    "chan_n": Dim(72, "est.: channel count", "unknown", unit="count"),
    "chan_frac": Dim(0.5, "est.: channel share of the pitch", "unknown", unit="-"),
    "manifold_r": Dim(16.0, "est.: manifold section radius (S2: each half has an integrated manifold)", "+-5 mm"),
    "flange_w": Dim(32.0, "S2 Fig. 5: top flange about 1.3 x the chamber outside diameter", "+-10 mm"),
    "flange_t": Dim(18.0, "est.", "+-6 mm"),
    "bolts": Dim(24, "est.", "+-6", unit="count"),
}
mdot = d["thrust"].value * 1e3 / (d["isp"].value * 9.80665)
At = mdot * d["cstar"].value / (d["pc"].value * 1e5) * 1e6  # mm2: At = mdot c* / Pc
Rt = math.sqrt(At / math.pi)
Rc = Rt * math.sqrt(d["contraction"].value)
Re = Rt * math.sqrt(d["eps_printed"].value)
t_hw, h, t_c = d["hot_wall"].value, d["chan_h"].value, d["closeout"].value
T = t_hw + h + t_c
To = 2 * (Rt + T)  # throat outside diameter, the photo's yardstick
Lcyl = d["cyl_len_ratio"].value * To
Ln = d["nozzle_len_ratio"].value * To
segs, zt, ze = contour(Rc, Rt, Re, Lcyl, d["conv_angle"].value, 0.8 * Rt, 1.5 * Rt, 0.382 * Rt, 24.0, 12.0, Ln)
body = wall_solid(segs, 0.0, T)
z_out, z_in = 40.0, ze - 22.0
Rm = d["manifold_r"].value
for zm, a0 in ((z_out, 0.0), (z_in, 90.0)):
    ring, cav, rc = manifold(segs, zm, Rm, t_hw, h)
    body = body.union(ring)
    for k in (0, 1):
        body = body.union(radial_port(rc, zm, a0 + 180 * k, Rm + 25, 0.6 * Rm))
    body = body.cut(cav)
    for k in (0, 1):
        body = body.cut(radial_port(rc, zm, a0 + 180 * k, Rm + 27, 0.6 * Rm - 2.5))
# weld land where the two printed halves meet (S2: welded at the middle on the liner and the outer shell)
z_w = Lcyl - 15.0
body = body.union(cq.Workplane("XY").workplane(offset=z_w - 4).circle(Rc + T + 2.0).circle(Rc + 1).extrude(8))
r_fl = Rc + T + d["flange_w"].value
body = body.union(cq.Workplane("XY").circle(r_fl).circle(Rc + 0.5 * T).extrude(d["flange_t"].value))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).polarArray(Rc + T + 0.6 * d["flange_w"].value, 7.5, 360,
                                                                    int(d["bolts"].value)).circle(5.5).extrude(d["flange_t"].value + 2))
body = body.cut(channels(segs, t_hw, h, int(d["chan_n"].value), d["chan_frac"].value, z_out, z_in, 0.6 * Rt, Re + T + 5))
tca = body.rotate((0, 0, 0), (1, 0, 0), 180)

part = Part(
    slug="avio-m10-lox-methane-tca",
    name="Avio M10 full-scale printed thrust chamber (two halves welded at the middle, methane-cooled)",
    catalog_id="avio-m10-lox-methane-tca",
    material="IN718",
    process="LPBF",
    grade="D",
    grade_reason="proportions from the photo of the full-scale models (S2 Fig. 5) and the two-part, two-manifold "
                 "architecture from S2's text, but the scale rests on an estimated chamber pressure (60 bar): the "
                 "throat follows from At = mdot c* / Pc with S3's thrust and Isp, so sizes are +-15-20 %.",
    sources=S,
    dims=d,
    plausible=["IN718: S2 says the sub-scale chamber is 'one part and one material' chosen against copper-liner "
               "designs, without naming the alloy", f"{int(d['chan_n'].value)} channels of {d['chan_h'].value} mm, "
               "1 mm liner, 3 mm shell", "manifold stations and two ports each; flange bolting; the weld land drawn as "
               "a ring at the end of the cylinder"],
    pins_down=["two printed halves, each with an integrated manifold, welded at the middle on liner and shell (S2)",
               f"throat {2 * Rt:.0f} mm (est.) from mdot = {mdot:.1f} kg/s (98 kN / 362 s, S3), c* 1810 m/s and Pc 60 bar",
               "outline ratios (chamber, exit, cylinder and nozzle lengths against the throat) from S2 Fig. 5"],
    still_guessed=["chamber pressure, hence the absolute scale", "channel design, manifold positions, flange",
                   "the injector head (S2 Fig. 5 shows two printed heads beside the chambers) is not drawn"],
    min_wall=d["hot_wall"].value,
    min_hole=round(2 * math.pi * (Rt + t_hw + h / 2) * d["chan_frac"].value / d["chan_n"].value, 2),
    section_axis="y",
    view=(1.0, -1.1, 0.6),
    role="Thrust chamber of Avio's M10, the 98 kN LOX/methane expander-cycle engine of the Vega-E upper stage (VUS): "
         "methane cools the chamber through printed channels and then drives both turbopumps; the printed TCA was "
         "chosen as the M10 baseline over a brazed copper-liner chamber (S2) and fired 19 times for 450 s at NASA "
         "MSFC (S1).",
    method=f"""
1. Mass flow from S3: 98 kN / (362 s x g) = {mdot:.1f} kg/s. With c* 1810 m/s (est.) and Pc 60 bar (est., not found),
   At = mdot c* / Pc = {At:.0f} mm^2, Dt = {2 * Rt:.0f} mm.
2. S2 Fig. 5 (photo of the full-scale models) gives the outline against the throat's outside diameter: chamber
   about 2.1x, exit about 2.8x, cylinder 2.4x and nozzle 2.0x long. Contraction ratio taken as 4, printed area
   ratio 7.8.
3. Wall (est.): 1 mm liner, 3 mm channels, 3 mm shell; {int(d['chan_n'].value)} channels between a manifold near the
   exit and one below the flange; a weld land at the end of the cylinder where the halves meet.
""",
    section_suggestion="a 10 mm-tall, 100 mm-long arc of the throat wall with its channels on the T3 plate",
    print_note="""
The chamber (about 0.3 m across, 0.6 m long) is far beyond FT-1. Print a full-size 100 mm arc of the throat wall,
10 mm tall, on the T3 plate to check channel clearing, or the weld-land region of both halves to study the joint.
""",
)

if __name__ == "__main__":
    finish(part, tca, HERE, tol=0.12, angtol=0.3)
