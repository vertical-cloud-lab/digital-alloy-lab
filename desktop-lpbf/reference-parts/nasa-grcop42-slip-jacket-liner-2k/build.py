"""NASA MSFC GRCop-42 LPBF slip-jacket chamber liner (2K lbf class, liners 1 and 2, PI100/PJ038), drawn inside its
stainless slip jacket. Reconstruction for issue 430. Every number is a Dim with its source; run with the CadQuery
env: python build.py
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
    Source("S1", "GRCop-42 Development and Hot-fire Testing Using Additive Manufacturing Powder Bed Fusion for "
           "Channel-Cooled Combustion Chambers (AIAA-2019-4228)", "NASA MSFC / GRC", "2019",
           "https://ntrs.nasa.gov/citations/20190030433", "US-gov public domain",
           "Fig. 20 section drawing of the slip-jacket chamber; Fig. 21 printed liners (channel count, slot size); "
           "Table 4 and test text (1,224 psig, MR 8.01, 188 starts, 8,030 s)"),
    Source("S5", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments "
           "and Hot-Fire Testing Results (AIAA-2018-4625)", "NASA MSFC", "2018",
           "https://ntrs.nasa.gov/citations/20180006344", "US-gov public domain",
           "Table 1: PC020B,C (1.2K) injector, Dc 2.25 in (bore of the slip-jacket liner)"),
    Source("S6", "Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid "
           "Rocket Engine Applications (AIAA-2017-4670)", "NASA MSFC / GRC", "2017",
           "https://ntrs.nasa.gov/citations/20170008950", "US-gov public domain",
           "Fig. 27: the same section drawing labeled '1.2K SLM printed regen chamber with slip jacket'; Fig. 28 "
           "chamber on TS115"),
]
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

# ---- the slip-jacket liner, read off the NASA section drawing (S6 Fig. 27 = S1 Fig. 20), scaled from Dc = 2.25 in
PX = 2.25 * IN / 2 / 74.5  # mm per drawing pixel: barrel inner radius is 74.5 px on the 951 px NASA figure
d = {
    "Dc": Dim(2.25 * IN, "S5 Table 1, PC020B,C (1.2K) injector: Dc 2.25 in (stated); the AM liner replaced the heritage "
          "chamber on this injector", "+-0.01 in"),
    "Dt": Dim(round(2 * 40.5 * PX, 2), "drawing: throat 81 px vs bore 149 px (S6 Fig. 27), scaled from Dc", "+-3 %",
              note="check: 1,223 lbf at the 720 psia stated for PC020 with Cf 1.45, 2,110 lbf at 1,224 psig"),
    "L_cyl": Dim(round(344 * PX, 1), "drawing: forward face to start of convergence 344 px", "+-2 %"),
    "conv_half_angle": Dim(30.0, "drawing: steepest convergence 27-31 deg", "+-3 deg", unit="deg"),
    "R1": Dim(20.0, "fit to the drawing's face-to-throat length (428 px = 164 mm)", "+-5"),
    "R2_over_Rt": Dim(1.5, "est.: Rao convention, matches the drawing's rounded throat", "", unit="-"),
    "Rd_over_Rt": Dim(0.382, "est.: Rao convention", "", unit="-"),
    "div_half_angle": Dim(26.0, "fit to the drawing: throat to exit 92 px (35 mm) for an exit radius of 83 px", "+-3 deg",
                          unit="deg"),
    "De": Dim(round(2 * 83 * PX, 1), "drawing: exit radius 83 px (area ratio 4.2)", "+-3 %"),
    "wall": Dim(round(20 * PX, 2), "drawing: liner wall 20 px in the barrel, about the same through the throat", "+-10 %"),
    "aft_flange_od": Dim(round(2 * 107.5 * PX, 1), "drawing: aft lip radius 107.5 px", "+-3 %"),
    "aft_flange_len": Dim(round(21 * PX, 1), "drawing: aft lip 21 px long", "+-20 %"),
    "chan_count": Dim(48, "S1 Fig. 21 photo of a printed liner: 26 channel exits counted on the visible half of the aft "
                      "face, about 7.4 deg apart", "+-2", unit="count"),
    "chan_w_exit": Dim(1.46, "S1 Fig. 21: slot width 0.046 x the slot-ring radius", "+-0.3"),
    "chan_h": Dim(2.5, "S1 Fig. 21: slot radial height, corrected for the view angle", "+-0.5"),
    "hot_wall": Dim(0.8, "est.: plausible LPBF GRCop hot wall (S6: 'a constant hot wall thickness was maintained')",
                    "+-0.2"),
}
Rc, Rt, Re = d["Dc"].value / 2, d["Dt"].value / 2, d["De"].value / 2
wall_c, zt = contour(Rc, Rt, d["L_cyl"].value, d["conv_half_angle"].value, d["R1"].value,
                     d["R2_over_Rt"].value * Rt, d["Rd_over_Rt"].value * Rt, Re, thd=d["div_half_angle"].value, n_arc=4)
z_exit = wall_c[-1][0]
hw, hc = d["hot_wall"].value, d["chan_h"].value
liner = band(wall_c, offset(wall_c, d["wall"].value))
lip = ring(z_exit - d["aft_flange_len"].value, z_exit, Re + 1.0, d["aft_flange_od"].value / 2)
liner = liner.fuse(lip).clean()
r_mid_exit = Re + hw + hc / 2
ext = [(-2.0, Rc)] + wall_c[1:-1] + [(z_exit + 2.0, Re + 2.0 * math.tan(math.radians(d["div_half_angle"].value)))]
tools = channels(ext, -2.0, z_exit + 2.0, hw, hc, d["chan_w_exit"].value, r_mid_exit, int(d["chan_count"].value))
liner = liner.cut(*tools)
w_throat = d["chan_w_exit"].value * (Rt + hw + hc / 2) / r_mid_exit
CR = (Rc / Rt) ** 2
# chamber volume to the throat, for L*
vol = 0.0
for (za, ra), (zb, rb) in zip(wall_c, wall_c[1:]):
    if zb <= zt + 1e-9:
        vol += math.pi / 3 * (zb - za) * (ra * ra + ra * rb + rb * rb)
Lstar_in = vol / (math.pi * Rt * Rt) / IN

# ---- slip jacket (stainless), from the same drawing
d.update({
    "jacket_od": Dim(round(2 * 141.5 * PX, 1), "S1 Fig. 20: jacket barrel radius 141.5 px", "+-3 %"),
    "jacket_fwd_z": Dim(round(27 * PX, 1), "S1 Fig. 20: jacket starts 27 px aft of the liner's forward face", "+-30 %"),
    "jacket_flange_od": Dim(round(2 * 237 * PX, 1), "S1 Fig. 20: aft flange radius 237 px", "+-3 %"),
    "jacket_flange_z": Dim(round(506 * PX, 1), "S1 Fig. 20: aft flange starts 506 px aft of the liner's forward face",
                           "+-3 %"),
    "jacket_flange_bolts": Dim(12, "est.: S6 Fig. 28 photo of the aft flange on TS115", "+-4", unit="count"),
    "jacket_bolt_hole": Dim(9.0, "est.", "+-2"),
    "fit_clearance": Dim(0.15, "est.: slip fit between liner and jacket", ""),
})
lo = offset(wall_c, d["wall"].value)
lip_r = d["aft_flange_od"].value / 2 + d["fit_clearance"].value
zj0, zf = d["jacket_fwd_z"].value, d["jacket_flange_z"].value
z_lip = z_exit - d["aft_flange_len"].value
inner_j = [(z, r + d["fit_clearance"].value) for z, r in clip(lo, zj0, z_lip)]
rj, rf = d["jacket_od"].value / 2, d["jacket_flange_od"].value / 2
loop = ([(r, z) for z, r in inner_j] + [(lip_r, z_lip), (lip_r, z_exit + 3.0), (rf, z_exit + 3.0), (rf, zf),
                                         (rj, zf), (rj, zj0)])
jacket = cq.Workplane("XZ").polyline(loop).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
jacket = jacket.cut(*bolt_holes(zf - 1, z_exit + 4.0, (rf + lip_r + 8) / 2 + 6, d["jacket_bolt_hole"].value,
                                int(d["jacket_flange_bolts"].value)))
assy = cq.Workplane("XY").add(cq.Compound.makeCompound([liner, jacket]))

part = Part(
    slug="nasa-grcop42-slip-jacket-liner-2k",
    name="NASA MSFC GRCop-42 LPBF slip-jacket chamber liner, 2K lbf class (liners 1 and 2), in its slip jacket",
    catalog_id="nasa-grcop42-slip-jacket-liner-2k",
    material="GRCop-42",
    process="LPBF",
    grade="C",
    grade_reason="the bore is stated (Dc 2.25 in, S5 Table 1) and the liner and jacket are read off NASA's section "
                 "drawing (S1 Fig. 20) scaled from it; channel count and slot size from a photo of the printed "
                 "liners (S1 Fig. 21); hot wall and channel taper are estimates.",
    sources=S,
    dims=d,
    plausible=["0.8 mm hot wall", "channels with a constant angular width (1.46 mm at the aft face, about "
               f"{w_throat:.2f} mm at the throat)", "jacket bolt pattern; the jacket's coolant ports, O-ring grooves "
               "and the retaining ring are not drawn"],
    pins_down=[f"bore 57.2 mm, throat {d['Dt'].value:.1f} mm (contraction ratio {CR:.2f}), exit area ratio "
               f"{(Re / Rt) ** 2:.1f}, liner {z_exit:.0f} mm long and {2 * (Rc + d['wall'].value):.1f} mm OD",
               f"thrust check: at 1,224 psig the throat gives {1239 * math.pi * (Rt / IN) ** 2 * 1.45:.0f} lbf with "
               "Cf 1.45 (S1: '>2K-lbf'); the same design is NASA's 1.2K liner at 720 psia",
               "S1 Fig. 20 and S6 Fig. 27 are the same drawing: these GRCop-42 liners share the GRCop-84 1.2K "
               "slip-jacket liner design (catalog row nasa-grcop84-1-2k-workhorse-liners)",
               "48 channels open at both end faces (S1 Fig. 21)"],
    still_guessed=["hot wall and channel heights along the length", "jacket internal manifolds and ports"],
    min_wall=d["hot_wall"].value,
    min_hole=round(w_throat, 2),
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Cycle-test liner for MSFC Test Stand 115: a one-piece LPBF GRCop-42 liner with 48 integral coolant "
         "channels that slides into a stainless slip jacket carrying the pressure load (O-ring seals, retaining "
         "ring), water-cooled, behind a coaxial LOX/GH2 injector. Liner 1 ran 168 starts and 7,400 s up to "
         "1,224 psig and MR 6.99; liner 2 ran 20 starts and 630 s up to MR 8.01, with no blanching (S1).",
    method="""
1. The bore is the 2.25 in chamber diameter of the 1.2K injector in S5 Table 1. S1 says the injector and slip-jacket
   configuration were used in earlier test programs, and S1 Fig. 20 is the same drawing as S6 Fig. 27 (the 1.2K
   GRCop-84 slip-jacket chamber), so the liner geometry is shared.
2. S1 Fig. 20 (951 px wide) was traced column by column: bore 149 px, so 1 px = 0.384 mm. Liner: throat 81 px,
   exit 166 px, wall 20 px, face to convergence 344 px, face to throat 428 px. Jacket: barrel radius 141.5 px,
   aft flange radius 237 px starting 506 px aft of the liner face.
3. The contour is a cylinder-cone-throat fit (30 deg in, Rao throat radii, 26 deg out) to those stations.
4. Channels: 48 counted on S1 Fig. 21, 1.46 x 2.5 mm at the aft face, constant angular width, open at both ends.
5. Throat check: about 2,100 lbf at 1,224 psig (Cf 1.45), the '2K-lbf class' of S1.
""",
    section_suggestion="a 90 deg quadrant of the liner's aft 11 mm (12 channel slots) on the T3 plate",
    print_note="""
The liner (83 mm x 201 mm) and jacket (182 mm flange) are far beyond FT-1 whole. Print the liner only:
- **Aft quadrant, full size:** the last 11 mm of the liner, a 90 deg quadrant with 12 slots of 1.46 x 2.5 mm.
- **Throat sector, full size:** a 60 deg sector of the throat, 11 mm tall, with the narrowest channels (about 0.8 mm).
GRCop-42 is not an FT-1 alloy yet; 316L or AlSi10Mg stand in for geometry checks.
""",
    images=[("ref-ntrs-20190030433-fig21-printed-liner.jpg", "S1", "US-gov public domain",
             "S1 Fig. 21 (right): a printed GRCop-42 liner on the build plate, aft end down, with the channel exits")],
    notes="The model is a compound of the liner and the slip jacket (stainless steel in the real assembly); "
          "part.yaml's mass uses the GRCop-42 density for both. The jacket is context only.",
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.05, angtol=0.2)
