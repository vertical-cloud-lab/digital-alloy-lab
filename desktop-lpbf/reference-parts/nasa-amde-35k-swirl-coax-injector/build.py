"""NASA MSFC 35K lbf Additive Manufacturing Demonstrator Engine (AMDE) LOX/GH2 swirl-coaxial injector (PF057,
PG040, PF086), 62 elements, LPBF Inconel 625 core and LOX dome with a machined forged fuel manifold ring.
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
# ---- local helpers (kept in this file per the worker brief; _lib/refpart.py is shared and not edited) ----
def ring(n, r, phase_deg=0.0):
    """n points on a circle of radius r (mm), starting at phase_deg."""
    return [(r * math.cos(math.radians(phase_deg + 360.0 * i / n)),
             r * math.sin(math.radians(phase_deg + 360.0 * i / n))) for i in range(int(n))]


def cyl(r, h, base, direction=(0, 0, 1)):
    """A solid cylinder of radius r and length h from `base` along `direction`."""
    return cq.Solid.makeCylinder(r, h, cq.Vector(*base), cq.Vector(*direction))


def group(solids):
    """One compound of many tool solids, so a pattern costs one boolean."""
    return cq.Compound.makeCompound(list(solids))


def plenum(r_out, z0, h, r_in=0.0, posts=(), post_r=0.0):
    """A disc or annular cavity between z0 and z0 + h, with the element posts left standing (excluded)."""
    s = cq.Solid.makeCylinder(r_out, h, cq.Vector(0, 0, z0))
    if r_in > 0:
        s = s.cut(cq.Solid.makeCylinder(r_in, h, cq.Vector(0, 0, z0)))
    if posts:
        s = s.cut(group(cyl(post_r, h + 2, (x, y, z0 - 1)) for x, y in posts))
    return s


def annuli(pts, r_in, r_out, z0, h):
    """Annular slots (the fuel gap round each coaxial post), one solid per element."""
    return group(cyl(r_out, h, (x, y, z0)).cut(cyl(r_in, h + 2, (x, y, z0 - 1))) for x, y in pts)


def revolve_profile(pts):
    """Revolve an (r, z) polyline about the z axis (XZ workplane: local y is global z)."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


S = [
    Source("S1", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process "
                 "Developments and Hot-Fire Testing Results (AIAA-2018-4625)", "NASA Marshall Space Flight Center",
           "2018", "https://ntrs.nasa.gov/citations/20180006344",
           "US government work, NTRS determination PUBLIC_USE_PERMITTED",
           "Table 1 (62 swirl-coax elements, Dc 7.5 in, Pc 1,400 psia, Inco 625); text on p. 10 (AM core with "
           "elements, inter-propellant plate, fuel annulus inner wall and acoustic cavities; AM LOX dome; GHe-cooled "
           "transducer housings; forged fuel manifold ring; LOX swirl inlets routed in the inter-propellant plate); "
           "Fig. 7 photo of the face (scaled from Dc); Fig. 9 water flow of the LOX circuit"),
    Source("S2", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices (AIAA 2018-4625, published "
                 "version)", "AIAA Propulsion and Energy Forum", "2018", "https://doi.org/10.2514/6.2018-4625",
           "copyrighted, cited only", "same paper; not used beyond S1"),
]
d = {
    # S1 Table 1 (stated)
    "chamber_dia": Dim(7.5 * IN, "S1 Table 1, Dc (stated 7.5 in)", "+-0.05 in"),
    "elements": Dim(62, "S1 Table 1 (stated)", "exact", unit="count"),
    # S1 Fig. 7 photo of the face, scaled from Dc = the outer edge of the acoustic-cavity ring (grade C)
    "face_dia": Dim(6.7 * IN, "S1 Fig. 7, element face 0.89 x the cavity ring (690 vs 775 px), scaled from Dc",
                    "+-0.2 in"),
    "flange_od": Dim(12.0 * IN, "S1 Fig. 7, flange 413 px across vs 258 px for Dc", "+-0.6 in"),
    "flange_thk": Dim(1.0 * IN, "S1 Fig. 7, side band of the flange (est. from the foreshortened rim)", "+-0.3 in"),
    "ring_od": Dim(10.0 * IN, "S1 Fig. 7, fuel manifold ring under the flange (est.)", "+-1 in"),
    "ring_top": Dim(2.9 * IN, "S1 Fig. 7, side band 75 px / cos 42 deg, scaled from the flange", "+-0.5 in"),
    "bolts": Dim(36, "S1 Fig. 7, about 18 holes on the visible half of the flange", "+-4", unit="count"),
    "bolt_hole": Dim(0.53 * IN, "S1 Fig. 7, about 9 px holes (fits a 1/2 in bolt clearance)", "+-0.1 in"),
    "bolt_circle": Dim(11.2 * IN, "S1 Fig. 7, holes about 0.4 in in from the rim", "+-0.4 in"),
    "ring_counts": Dim("6, 12, 18, 26", "S1 Fig. 7, counted rings round a center port (sum 62 matches Table 1)",
                       "outer ring +-2", unit="count"),
    "ring_pitch": Dim(0.75 * IN, "S1 Fig. 7, four rings across the 3.35 in face radius", "+-0.08 in"),
    "elem_hole": Dim(0.40 * IN, "S1 Fig. 7, element rings about 50 of 690 px across the face", "+-0.08 in"),
    "cavity_ribs": Dim(18, "S1 Fig. 7, radial partitions in the acoustic-cavity ring (about 9 visible on the "
                           "near half)", "+-4", unit="count"),
    # estimates: plausible, not published
    "post_od": Dim(0.31 * IN, "est.: plausible LOX post OD inside the 0.40 in face hole", "+-0.05 in"),
    "lox_bore": Dim(0.21 * IN, "est.: plausible swirl-coax LOX post bore", "+-0.05 in"),
    "recess": Dim(0.10 * IN, "est.: typical swirl-coax post recess", "+-0.05 in"),
    "faceplate_t": Dim(0.25 * IN, "est.: plausible faceplate", "+-0.1 in"),
    "fuel_cavity_h": Dim(0.50 * IN, "est.: plausible fuel plenum behind the faceplate", "+-0.2 in"),
    "ipp_t": Dim(0.75 * IN, "est.: inter-propellant plate thick enough to carry the LOX swirl inlets (S1 text)",
                 "+-0.25 in"),
    "dome_h": Dim(2.5 * IN, "est.: LOX dome cavity height", "+-0.7 in"),
    "cavity_depth": Dim(1.0 * IN, "est.: acoustic cavity depth (quarter-wave cavities are typically 1-2 in)",
                        "+-0.5 in"),
    "lox_inlet": Dim(1.0 * IN, "est.: LOX inlet bore on the dome crown (off-center; the torch tube takes the axis)", "+-0.25 in"),
    "fuel_inlet": Dim(1.0 * IN, "est.: GH2 inlet bore into the manifold ring; the inlet flange is the round boss "
                                "at the top left of S1 Fig. 7", "+-0.25 in"),
    "igniter_port": Dim(0.30 * IN, "S1 Fig. 7, dark hole at the face center (est. size)", "+-0.1 in"),
}
Dc, Rf = d["chamber_dia"].value, d["face_dia"].value / 2
FO, FT = d["flange_od"].value, d["flange_thk"].value
tf, hf, tip, hd = d["faceplate_t"].value, d["fuel_cavity_h"].value, d["ipp_t"].value, d["dome_h"].value
z_ipp, z_dome = tf + hf, tf + hf + tip
ztop_ring = d["ring_top"].value
dome_r = Rf - 0.15 * IN  # LOX dome cavity radius (est.)
dome_wall = 0.30 * IN  # est.

# ---- outer body: flange, forged fuel manifold ring and the AM LOX dome, revolved
prof = [(0, 0), (FO / 2, 0), (FO / 2, FT), (d["ring_od"].value / 2, FT), (d["ring_od"].value / 2, ztop_ring),
        (dome_r + dome_wall, ztop_ring), (dome_r + dome_wall, z_dome + 0.55 * hd),
        (0.55 * (dome_r + dome_wall), z_dome + hd + dome_wall), (0, z_dome + hd + dome_wall)]
body = revolve_profile(prof)
# LOX inlet boss on the dome crown, GH2 inlet boss on the manifold ring, two transducer housings (plausible)
crown = z_dome + hd + dome_wall
body = body.union(cq.Workplane("XY").add(cyl(0.6 * IN, 1.2 * IN, (0, 0, crown - 0.2 * IN))))  # igniter boss
body = body.union(cq.Workplane("XY").add(cyl(0.75 * IN, 1.6 * IN, (-1.6 * IN, 0, crown - 0.6 * IN))))  # LOX inlet
fi = cyl(1.0 * IN, 2.3 * IN, (d["ring_od"].value / 2 - 0.4 * IN, 0, (FT + ztop_ring) / 2), (1, 0, 0))
fi = fi.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 135)
body = body.union(cq.Workplane("XY").add(fi))
fl = cyl(1.4 * IN, 0.35 * IN, (d["ring_od"].value / 2 + 1.55 * IN, 0, (FT + ztop_ring) / 2), (1, 0, 0))
body = body.union(cq.Workplane("XY").add(fl.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 135)))
for ang in (-20, 20):
    th = cyl(0.45 * IN, 0.9 * IN, (d["ring_od"].value / 2 - 0.3 * IN, 0, FT + 0.5 * IN), (1, 0, 0))
    body = body.union(cq.Workplane("XY").add(th.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 270 + ang)))

# ---- element pattern: center igniter port + rings of 6, 12, 18, 26 (62 elements)
pitch = d["ring_pitch"].value
pts = []
for k, n in enumerate((6, 12, 18, 26), start=1):
    pts += ring(n, k * pitch, 90.0 / n)
assert len(pts) == int(d["elements"].value)
ro, rb, rh = d["post_od"].value / 2, d["lox_bore"].value / 2, d["elem_hole"].value / 2

# fuel plenum behind the faceplate (posts left standing), LOX dome cavity
body = body.cut(plenum(Rf - 0.1 * IN, tf, hf, posts=pts, post_r=ro))
rig = d["igniter_port"].value / 2
tube_r = rig + 0.15 * IN  # torch tube wall left standing through the LOX dome (est.)
body = body.cut(plenum(dome_r, z_dome, 0.55 * hd, r_in=tube_r))
dome_cap = revolve_profile([(tube_r, z_dome + 0.5 * hd), (dome_r, z_dome + 0.5 * hd), (dome_r, z_dome + 0.55 * hd),
                            (0.55 * dome_r, z_dome + hd), (tube_r, z_dome + hd)])
body = body.cut(dome_cap)
# fuel annulus round each post through the faceplate, post tips recessed, LOX bores up into the dome
body = body.cut(annuli(pts, ro, rh, -1.0, tf + 1.5))
body = body.cut(group(cyl(ro + 0.01, d["recess"].value + 1.0, (x, y, -1.0)) for x, y in pts))
body = body.cut(group(cyl(rb, z_dome + 2.0, (x, y, -1.0)) for x, y in pts))
# center igniter port through to the dome crown (torch tube, est.)
body = body.cut(cq.Workplane("XY").add(cyl(rig, crown + 1.5 * IN, (0, 0, -1))))

# ---- acoustic cavities: annular groove between the face and the chamber wall, with radial partitions
cav = plenum(Dc / 2, -1.0, d["cavity_depth"].value + 1.0, r_in=Rf)
ribs = group(cq.Solid.makeBox(Dc / 2 - Rf + 4, 3.0, d["cavity_depth"].value + 4, cq.Vector(Rf - 2, -1.5, -2))
             .rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 360.0 * i / d["cavity_ribs"].value)
             for i in range(int(d["cavity_ribs"].value)))
body = body.cut(cav.cut(ribs))

# ---- fuel manifold annulus in the ring, 24 radial feeds to the plenum, GH2 inlet bore, LOX inlet bore
man = plenum(4.7 * IN, FT - 0.4 * IN, 1.6 * IN, r_in=4.1 * IN)
body = body.cut(man)
feeds = group(cyl(0.125 * IN, 4.6 * IN - Rf + 0.3 * IN, (Rf - 0.3 * IN, 0, tf + hf / 2), (1, 0, 0))
              .rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 7.5 + 15.0 * i) for i in range(24))
body = body.cut(feeds)
fb = cyl(d["fuel_inlet"].value / 2, 3.2 * IN, (4.4 * IN, 0, (FT + ztop_ring) / 2), (1, 0, 0))
body = body.cut(cq.Workplane("XY").add(fb.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 135)))
li = cyl(d["lox_inlet"].value / 2, crown + 1.5 * IN - (z_dome + 0.6 * hd), (-1.6 * IN, 0, z_dome + 0.6 * hd))
body = body.cut(cq.Workplane("XY").add(li))
# flange bolts
body = body.cut(cq.Workplane("XY").add(group(cyl(d["bolt_hole"].value / 2, FT + 2, (x, y, -1))
                                             for x, y in ring(int(d["bolts"].value), d["bolt_circle"].value / 2,
                                                              5.0))))

part = Part(
    slug="nasa-amde-35k-swirl-coax-injector",
    name="NASA MSFC 35K lbf AMDE LOX/GH2 swirl-coaxial injector, 62 elements (PF057, PG040, PF086)",
    catalog_id="nasa-amde-35k-swirl-coax-injector",
    material="IN625",
    process="LPBF",
    grade="C",
    grade_reason="chamber diameter (7.5 in), element count (62) and element type are stated in S1 Table 1; the face, "
                 "element rings, acoustic-cavity ring and flange are scaled from the S1 Fig. 7 photo using Dc; the "
                 "internal plenums, posts, manifold and dome are plausible (D).",
    sources=S,
    dims=d,
    plausible=["internal layout: faceplate, fuel plenum, inter-propellant plate and LOX dome stack (S1 names the "
               "parts but shows no section); LOX swirl inlets in the inter-propellant plate are not drawn",
               "fuel manifold annulus, its 24 radial feeds and the GH2 inlet bore; the LOX inlet on the dome crown",
               "LOX post OD, bore and recess; acoustic cavity depth",
               "two GHe-cooled transducer housings on the ring (S1 names them; positions guessed)"],
    pins_down=["Dc 7.5 in and 62 swirl-coax elements (S1 Table 1)",
               "the element face is a disc inside a ring of partitioned acoustic cavities that ends at Dc (S1 Fig. 7)",
               "a wide bolted flange about 1.6 x Dc across with about 36 bolts (S1 Fig. 7)",
               "the build split: AM core and dome, forged fuel manifold ring welded on (S1 text)"],
    still_guessed=["ring radii and the outer ring count (26 +-2)", "flange thickness and ring height (photo is an "
                   "oblique view)", "everything behind the face"],
    min_wall=(d["post_od"].value - d["lox_bore"].value) / 2,
    min_hole=d["elem_hole"].value / 2 - d["post_od"].value / 2,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.1, -0.9),
    role="Main injector of NASA MSFC's in-house 35,000 lbf LOX/hydrogen Additive Manufacturing Demonstrator Engine "
         "(AMDE, later the injector for all LCUSP thrust-chamber tests): 62 swirl-coaxial elements feed a 7.5 in "
         "chamber at 1,400 psia; the AM core holds the elements, inter-propellant plate and acoustic resonator "
         "cavities, with an AM LOX dome and a forged fuel manifold ring welded on. First fired November 2015, "
         "C* about 98-99 % (S1).",
    method="""
1. Stated (S1 Table 1): Dc 7.5 in, 62 swirl-coax elements, Pc 1,400 psia, Inconel 625.
2. Scaled from the S1 Fig. 7 photo (oblique, about 42 deg elevation from the face ellipse 0.67 aspect): horizontal
   widths are true, so the acoustic-cavity ring's outer edge (258 px) is set to Dc. The element face is 0.89 of
   that (6.7 in), the flange 1.6x (12.0 in). Heights are read off the foreshortened side band (grade C, +-15 %).
3. Element pattern counted in the photo: a center port and rings of about 6, 12, 18 and 26, which sums to the
   stated 62; rings drawn at a 0.75 in pitch.
4. Internal plenums, posts, the fuel manifold annulus and the LOX dome are a plausible layout (D): S1 lists these
   parts but shows no section.
""",
    section_suggestion="a 15 mm-tall, 35 mm-wide segment of the face holding 3-4 full elements with their posts and "
                       "fuel plenum, on the D40 plate",
    print_note="""
At about 305 mm across the injector is far beyond FT-1 (best whole-part scale about 0.12). Useful prints:
- **Element segment, full size:** a 35 mm-wide, 15 mm-tall block of the face and plenum holding three or four
  swirl-coax elements (10 mm face holes, 8 mm posts, 5.3 mm LOX bores, 1.1 mm fuel gaps) on the D40 plate. The
  1.1 mm annular gap is near the limit for powder removal; print it face-up.
- **Acoustic-cavity ring coupon:** a 60 mm arc of the partitioned cavity ring, 11 mm tall, on the T3 plate.
Inconel 625 is a stand-in candidate; AlSi10Mg or 316L serve for geometry checks.
""",
    images=[("ref-ntrs-20180006344-fig7-amde.jpg", "S1", "US government work, public use permitted (NTRS)",
             "S1 Fig. 7, the 35K AMDE injector with its welded manifolds (face up)")],
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.1, angtol=0.3)
