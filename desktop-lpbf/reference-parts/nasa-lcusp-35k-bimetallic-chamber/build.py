"""NASA LCUSP 35K lbf-class bimetallic thrust chamber (GRCop-84 LPBF liner in two halves, EB-welded, with an EBF3
Inconel 625 jacket) and the LPBF Inconel 625 integrated nozzle film coolant ring (INFCR). Reconstruction for
issue 430. Every number is a Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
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

S = [
    Source("S1", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments "
           "and Hot-Fire Testing Results (AIAA-2018-4625)", "NASA MSFC", "2018",
           "https://ntrs.nasa.gov/citations/20180006344", "US-gov public domain",
           "Table 1 (35K AMDE injector for PF086: Dc 7.5 in, 1,400 psia, 62 swirl-coax elements); LCUSP text "
           "(35,000 lbf, two-piece liner, EB weld, mid-chamber manifold, INFCR 15.7 in limit); Fig. 26 TCA render"),
    Source("S7", "Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid "
           "Rocket Engine Applications (AIAA-2017-4670)", "NASA MSFC / GRC / LaRC", "2017",
           "https://ntrs.nasa.gov/citations/20170008950", "US-gov public domain",
           "LCUSP lessons learned: one inlet feeds three channels (Fig. 13), channels down to 0.030 in held to "
           "+-0.001 in, liner ID shrank about 0.070 in in EBF3; Fig. 7 TCA and test article"),
    Source("S6", "Large scale and multi-alloy rocket engine component development using various metal additive "
           "manufacturing techniques (as summarized in the catalog row)", "NASA MSFC (JANNAF 2020)", "2020",
           "https://ntrs.nasa.gov/citations/20205007409", "US-gov public domain (cited only)",
           "about 13 in diameter for the LCUSP bimetallic chamber (taken here as the largest flange)"),
]
d = {
    "thrust": Dim(35000, "S1 LCUSP text: 'Nominal thrust of 35,000 lbf was targeted' (stated)", "nominal", unit="lbf"),
    "pc": Dim(1400, "S1 Table 1, 35K AMDE row (PF086 = LCUSP test series), and S7 text (stated)", "approx.", unit="psia"),
    "cf": Dim(1.75, "est.: thrust coefficient of a LOX/H2 chamber with a short bell, between sea-level and vacuum values",
              "+-0.10", unit="-"),
    "Dc": Dim(7.5 * IN, "S1 Table 1, Dc of the 35K AMDE injector used on PF086 (stated 7.5 in)", "+-0.05 in"),
    "Dt": Dim(0.0, "derived: At = F / (Cf Pc)", "+-4 % (from Cf)", note="value filled in below"),
    "L_cyl": Dim(1.3 * 7.5 * IN, "S1 Fig. 26 render: barrel about 1.3 x its bore (perspective view)", "+-20 %"),
    "conv_half_angle": Dim(30.0, "est.: typical, consistent with the Fig. 26 render", "+-5 deg", unit="deg"),
    "R1_over_Rt": Dim(1.0, "est.: barrel-to-cone blend radius / throat radius", "0.5-1.5", unit="-"),
    "R2_over_Rt": Dim(1.5, "est.: upstream throat radius (Rao convention)", "", unit="-"),
    "Rd_over_Rt": Dim(0.382, "est.: downstream throat radius (Rao convention)", "", unit="-"),
    "eps_chamber_exit": Dim(1.7, "S1 Fig. 26 render: the INFCR joint sits just aft of the throat", "+-0.4", unit="-"),
    "div_half_angle": Dim(25.0, "est.: conical approximation of the chamber's short diverging section", "+-5 deg", unit="deg"),
    "hot_wall": Dim(0.035 * IN, "est.: typical GRCop-84 LPBF hot wall (S7 shows channels down to 0.030 in print to size)",
                    "+-0.01 in"),
    "chan_h": Dim(0.10 * IN, "est.: plausible channel height", "unknown"),
    "chan_w_barrel": Dim(0.080 * IN, "est.: plausible width at the barrel; constant angular width gives about 0.047 in "
                         "at the throat", "unknown"),
    "chan_count": Dim(150, "plausible, not published (S7: one inlet feeds three channels, so a multiple of 3)",
                      "unknown", unit="count"),
    "closeout": Dim(0.040 * IN, "est.: GRCop-84 left over the channels before the EBF3 jacket", "unknown"),
    "jacket": Dim(0.30 * IN, "est.: EBF3 Inconel 625 jacket thickness (S7 Fig. 12c section shows a thick deposit)",
                  "+-0.1 in"),
    "joint_frac": Dim(0.55, "est.: EB-welded mid-chamber joint and manifold in the barrel (S1: 'mid-chamber coolant "
                      "manifold where the two halves were joined')", "+-0.15", unit="of L_cyl"),
    "manifold_w": Dim(0.6 * IN, "est.: manifold axial width", "+-0.2 in"),
    "manifold_h": Dim(0.5 * IN, "est.: manifold radial height", "+-0.2 in"),
    "fwd_flange_od": Dim(13.0 * IN, "S6 'approximately 13 in diameter', taken as the injector flange OD", "+-1 in"),
    "fwd_flange_t": Dim(1.0 * IN, "est.: Fig. 26 render, flange about 0.13 x the bore", "+-0.3 in"),
    "bolts": Dim(24, "est.: Fig. 26 render shows a dense bolt circle", "+-6", unit="count"),
    "bolt_hole": Dim(0.53 * IN, "est.: clearance for 1/2 in bolts", "+-0.1 in"),
    "aft_flange_od": Dim(10.5 * IN, "est.: Fig. 26 render, aft flange to the INFCR", "+-1 in"),
    "aft_flange_t": Dim(0.75 * IN, "est.", "+-0.25 in"),
    "infcr_max_dia": Dim(15.7 * IN, "S1: INFCR 'designed to maximize the current size limitations for SLM at 15.7 in "
                         "(400 mm) diameter' (stated limit, taken as its largest diameter)", "+-0.1 in"),
    "infcr_eps_exit": Dim(6.0, "S1 Fig. 26 render: INFCR exit about 2.4 x the throat diameter", "+-1.5", unit="-"),
    "infcr_half_angle": Dim(22.0, "est.: conical approximation", "+-5 deg", unit="deg"),
    "infcr_chan_count": Dim(108, "plausible, not published", "unknown", unit="count"),
    "infcr_film_holes": Dim(72, "plausible, not published (S1: 'a separate inlet manifold that feeds individual film "
                            "coolant holes for the C-C extension')", "unknown", unit="count"),
    "film_hole_d": Dim(1.2, "plausible, not published", "unknown"),
}
F, PC, CF = d["thrust"].value, d["pc"].value, d["cf"].value
At_in2 = F / (CF * PC)
Dt = math.sqrt(4 * At_in2 / math.pi) * IN
d["Dt"].value = round(Dt, 2)
Rt, Rc = Dt / 2, d["Dc"].value / 2
CR = (Rc / Rt) ** 2
Re = Rt * math.sqrt(d["eps_chamber_exit"].value)
wall, zt = contour(Rc, Rt, d["L_cyl"].value, d["conv_half_angle"].value, d["R1_over_Rt"].value * Rt,
                   d["R2_over_Rt"].value * Rt, d["Rd_over_Rt"].value * Rt, Re, thd=d["div_half_angle"].value, n_arc=3)
z_exit = wall[-1][0]
hw, hc, co, jk = d["hot_wall"].value, d["chan_h"].value, d["closeout"].value, d["jacket"].value
t_all = hw + hc + co + jk
# chamber volume and L* (cross-check; LOX/H2 chambers typically run 30-40 in)
vol = 0.0
for (za, ra), (zb, rb) in zip(wall, wall[1:]):
    if zb <= zt:
        vol += math.pi / 3 * (zb - za) * (ra * ra + ra * rb + rb * rb)
Lstar_in = vol / (math.pi * Rt * Rt) / IN

# ---- bimetallic chamber: liner + jacket band, manifold bosses, flanges
outer = offset(wall, t_all)
body = band(wall, outer)
z_joint = d["joint_frac"].value * d["L_cyl"].value
mw, mh = d["manifold_w"].value, d["manifold_h"].value
tfl, tafl = d["fwd_flange_t"].value, d["aft_flange_t"].value
zc_fwd, zc_aft = tfl + mw / 2 + 8.0, z_exit - tafl - mw / 2 - 2.0
bosses, cavities = [], []
for zc in (zc_fwd, z_joint, zc_aft):
    bosses.append(shell(wall, zc - mw / 2 - 6.0, min(zc + mw / 2 + 6.0, z_exit), 1.0, hw + mh + 8.0))
    cavities.append(shell(wall, zc - mw / 2, zc + mw / 2, hw + 0.3, hw + mh))
ffl = ring(0.0, tfl, Rc + 0.5, d["fwd_flange_od"].value / 2)
afl = ring(z_exit - tafl, z_exit, Re + 1.0, d["aft_flange_od"].value / 2)
body = body.fuse(ffl, afl, *bosses).clean()
tools = channels(wall, zc_fwd, zc_aft, hw, hc, d["chan_w_barrel"].value, Rc + hw + hc / 2, int(d["chan_count"].value))
tools += cavities
nb = int(d["bolts"].value)
rbc_aft = (d["aft_flange_od"].value / 2 + r_at(outer, z_exit)) / 2
tools += bolt_holes(-1, tfl + 1, (d["fwd_flange_od"].value / 2 + Rc + t_all) / 2, d["bolt_hole"].value, nb)
tools += bolt_holes(z_exit - tafl - 1, z_exit + 1, rbc_aft, d["bolt_hole"].value, nb, 7.5)
chamber = body.cut(*tools)

# ---- INFCR: channel-cooled conical nozzle section with inlet/outlet manifolds and a film-coolant ring
z0 = z_exit
Re2 = Rt * math.sqrt(d["infcr_eps_exit"].value)
th = math.radians(d["infcr_half_angle"].value)
z1 = z0 + (Re2 - Re) / math.tan(th)
iw = [(z0, Re), (z1, Re2)]
it = 0.8 + 2.0 + 2.5  # hot wall, channel, outer wall (est.)
ibody = band(iw, offset(iw, it))
ifl = ring(z0, z0 + tafl, r_at(iw, z0 + tafl) + 1.0, d["aft_flange_od"].value / 2)
rmax = d["infcr_max_dia"].value / 2
film_ring = ring(z1 - 30.0, z1, Re2 + 2.0, rmax)
mani_in = shell(iw, z1 - 72.0, z1 - 34.0, 1.0, 40.0)
mani_out = shell(iw, z0 + tafl, z0 + tafl + 30.0, 1.0, 38.0)
ibody = ibody.fuse(ifl, film_ring, mani_in, mani_out).clean()
itools = channels(iw, z0 + tafl + 13.0, z1 - 53.0, 0.8, 2.0, 1.6, r_at(iw, z1 - 53.0), int(d["infcr_chan_count"].value))
itools.append(ring(z1 - 24.0, z1 - 10.0, Re2 + 6.0, rmax - 8.0))  # film-coolant manifold
itools.append(shell(iw, z1 - 64.0, z1 - 42.0, 1.1, 30.0))  # inlet manifold
itools.append(shell(iw, z0 + tafl + 4.0, z0 + tafl + 22.0, 1.1, 30.0))  # outlet manifold
itools += bolt_holes(z1 - 12.0, z1 + 1.0, Re2 + 6.6, d["film_hole_d"].value, int(d["infcr_film_holes"].value))
itools += bolt_holes(z0 - 1, z0 + tafl + 1, rbc_aft, d["bolt_hole"].value, nb, 7.5)
infcr = ibody.cut(*itools)

assy = cq.Workplane("XY").add(cq.Compound.makeCompound([chamber, infcr]))

part = Part(
    slug="nasa-lcusp-35k-bimetallic-chamber",
    name="NASA LCUSP 35K lbf bimetallic chamber (GRCop-84 LPBF liner, EBF3 Inconel 625 jacket) with the LPBF INFCR",
    catalog_id="nasa-lcusp-35k-bimetallic-chamber",
    material="GRCop-84",
    process="LPBF (liner, INFCR) + DED-wire-EB (EBF3 jacket)",
    grade="C",
    grade_reason="the chamber bore (7.5 in), chamber pressure and thrust are stated in S1 and the INFCR's 15.7 in "
                 "diameter limit is stated; the throat is derived from them (F = Cf Pc At, Cf estimated); lengths and "
                 "proportions are read off the Fig. 26 render (perspective); channels and manifolds are plausible.",
    sources=S,
    dims=d,
    plausible=["150 chamber channels (0.080 in wide at the barrel, narrowing to about 0.047 in at the throat, 0.10 in "
               "tall, 0.035 in hot wall) run from the aft inlet manifold through the mid-chamber manifold to the "
               "forward outlet manifold; S1 and S7 give the circuit but not the channel count or size",
               "manifold cross sections (0.6 x 0.5 in) and their bosses",
               "INFCR: 108 channels, inlet and outlet manifolds, a film-coolant manifold and 72 film holes of 1.2 mm",
               "flange thicknesses and bolt patterns"],
    pins_down=[f"chamber bore 7.5 in (190.5 mm) at 1,400 psia and 35,000 lbf; throat {Dt / IN:.2f} in "
               f"({Dt:.1f} mm) with Cf = 1.75, giving a contraction ratio of {CR:.2f}",
               f"with the barrel at 1.3 x the bore, L* = {Lstar_in:.0f} in, inside the 30-40 in usual for LOX/H2, "
               "which supports the render-based length",
               "two-piece liner with an EB-welded joint and a mid-chamber manifold; coolant enters aft, crosses over "
               "at the joint and leaves at the head end (S1)",
               "INFCR largest diameter 15.7 in (400 mm), the EOS M400 limit (S1)"],
    still_guessed=["all axial lengths (render, perspective, +-20 %)", "jacket thickness",
                   "the INFCR's exit area ratio and its internal circuit layout", "the C-C extension is not drawn",
                   "the AMDE injector and the augmented spark igniter are not drawn"],
    min_wall=d["hot_wall"].value,
    min_hole=d["chan_w_barrel"].value * (Rt + hw + hc / 2) / (Rc + hw + hc / 2),
    section_axis="y",
    view=(1.0, -1.1, 0.6),
    role="Full-scale (35,000 lbf, 1,400 psia, MR 6.2) LOX/H2 regeneratively cooled chamber of NASA's Low Cost Upper "
         "Stage-Class Propulsion project: a GRCop-84 liner printed in two halves (M2 build height too small), "
         "EB-welded at a mid-chamber manifold and jacketed with EBF3 Inconel 625 at NASA Langley, run with the "
         "AMDE 35K additive injector, the INFCR nozzle section and a C-C extension on MSFC Test Stand 116 "
         "(ten mainstage tests, 147 s, Oct 2017 to Mar 2018).",
    method="""
1. Bore, chamber pressure and thrust are stated in S1 (Table 1 row for the 35K AMDE injector used in PF086, the LCUSP
   test series; LCUSP text). The throat comes from At = F / (Cf Pc) with Cf = 1.75 (estimate), giving 4.27 in.
2. The barrel length (1.3 x bore), the short diverging section to the INFCR joint (area ratio about 1.7) and the
   INFCR's exit (area ratio about 6) are read off S1's Fig. 26 cutaway render (perspective, so +-20 %). The implied
   L* of about 35 in is typical for LOX/H2 and supports it.
3. The contour is a cylinder, a 30 deg cone with Rao-style throat radii (1.5 Rt upstream, 0.382 Rt downstream) and a
   25 deg cone downstream.
4. The wall is liner (hot wall, channel, closeout) plus an EBF3 Inconel 625 jacket, drawn as one solid of revolution
   with three manifold bosses (aft inlet, mid-chamber crossover at the EB joint, forward outlet). The 150 channels
   have a constant angular width, so they narrow from 2.0 mm at the barrel to about 1.2 mm at the throat.
5. The INFCR is drawn as a conical channel-cooled section with inlet/outlet manifolds and a film-coolant ring at the
   15.7 in limit stated in S1.
""",
    section_suggestion="a 10 mm-tall ring sector (about 100 mm of arc) of the throat wall with 1.2 mm channels, on the T3 plate",
    print_note="""
The chamber and INFCR are 400 mm across and about 0.5 m long, far beyond FT-1 (whole-part scale about 0.03).
- **Throat-wall coupon, full size:** a 10 mm-tall slice of the throat wall (about 100 mm of arc, 15 channels of
  1.2 x 2.5 mm under a 0.9 mm hot wall) on the T3 plate: the narrowest channels of the part, and the best test of
  powder clearing (S1: Unit 3 eroded where a channel was blocked by the manufacturing process).
- **Manifold-and-channel junction:** a 30 deg sector of the mid-chamber manifold with its channel ends, cut to 11 mm,
  shows how one manifold feeds three channels (S7).
GRCop-84 is not an FT-1 alloy yet; use 316L or AlSi10Mg for geometry checks.
""",
    images=[("ref-ntrs-20180006344-fig26-tca.png", "S1", "US-gov public domain",
             "S1 Fig. 26 (left): cutaway render of the LCUSP TCA, chamber, INFCR and C-C extension")],
    notes="The model is a compound of two solids: the bimetallic chamber and the INFCR (Inconel 625). part.yaml's mass "
          "uses the GRCop-84 density for both, so it overstates the INFCR and jacket mass slightly (IN625 8.44 vs 8.81).",
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.15, angtol=0.3)
