"""NASA MSFC 20K lbf-class subscale LOX/GH2 swirl-coaxial injector, PD114 (28 elements, 2013), LPBF Inconel 625
with a welded faceplate; PE040 (40 elements, 2014) shares the 5.66 in face. Reconstruction for issue 430.
Every number is a Dim with its source; run with the CadQuery env: python build.py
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
           "Table 1 (PD114: 28 swirl-coax elements, Dc 5.66 in, 1,250 psia; PE040: 40 elements, 5.66 in, 1,540 psia); "
           "p. 10 text (elements kept the conventional critical dimensions; faceplates welded on instead of facenuts); "
           "Fig. 7 photo of the 28-element unit beside a triangular scale"),
    Source("S2", "Summary of Liquid Oxygen/Hydrogen, Direct Metal Laser Sintering Injector Testing and Evaluation "
                 "Effort at Marshall Space Flight Center (JANNAF)", "NASA Marshall Space Flight Center", "2015",
           "https://ntrs.nasa.gov/citations/20150016262", "US government work (abstract only on NTRS)",
           "28- and 40-element designs; the two 40-element units printed by two vendors"),
]
d = {
    "face_dia": Dim(5.66 * IN, "S1 Table 1, Dc (stated 5.66 in), taken as the raised element face", "+-0.05 in"),
    "elements": Dim(28, "S1 Table 1 (stated, PD114)", "exact", unit="count"),
    "ring_counts": Dim("3, 9, 16", "S1 Fig. 7 photo, counted (sum 28 matches Table 1)", "exact", unit="count"),
    "ring_r": Dim("0.52, 1.44, 2.31 in", "S1 Fig. 7, 0.18, 0.51 and 0.82 of the face radius (vertical, "
                                          "unforeshortened axis)", "+-0.08 in"),
    "elem_hole": Dim(0.39 * IN, "S1 Fig. 7, element rings 45 of 650 px across the face", "+-0.06 in"),
    "body_od": Dim(9.0 * IN, "S1 Fig. 7, body 350 px tall vs 222 px for the face", "+-0.8 in",
                   note="the triangular scale in the photo agrees within its slant (+-25 %)"),
    "face_ring_od": Dim(7.0 * IN, "S1 Fig. 7, stepped land round the face (est.)", "+-0.5 in"),
    "face_boss": Dim(0.15 * IN, "S1 Fig. 7, the welded faceplate stands proud of the land (est.)", "+-0.1 in"),
    "length": Dim(3.75 * IN, "S1 Fig. 7, spool length from the oblique view (est.)", "+-0.8 in"),
    "band_od": Dim(8.4 * IN, "S1 Fig. 7, recessed weld band between the two rims (est.)", "+-0.5 in"),
    "post_od": Dim(0.30 * IN, "est.: plausible LOX post OD", "+-0.05 in"),
    "lox_bore": Dim(0.20 * IN, "S1 Fig. 7, dark centers 25 of 650 px (about 0.22 in); est.", "+-0.04 in"),
    "recess": Dim(0.10 * IN, "est.: typical swirl-coax post recess", "+-0.05 in"),
    "faceplate_t": Dim(0.25 * IN, "est.: welded faceplate", "+-0.1 in"),
    "fuel_cavity_h": Dim(0.45 * IN, "est.: fuel plenum", "+-0.2 in"),
    "ipp_t": Dim(0.70 * IN, "est.: inter-propellant plate", "+-0.25 in"),
    "dome_h": Dim(1.5 * IN, "est.: LOX dome cavity height", "+-0.5 in"),
    "lox_inlet": Dim(1.0 * IN, "est.: axial LOX inlet bore", "+-0.25 in"),
    "fuel_inlet": Dim(0.75 * IN, "est.: radial GH2 inlet bore on the weld band", "+-0.25 in"),
}
Rf = d["face_dia"].value / 2
L, Ro, Rb = d["length"].value, d["body_od"].value / 2, d["band_od"].value / 2
tf, hf, tip, hd = d["faceplate_t"].value, d["fuel_cavity_h"].value, d["ipp_t"].value, d["dome_h"].value
boss, Rr = d["face_boss"].value, d["face_ring_od"].value / 2
rim = 0.75 * IN  # front and back rims of the spool (est.)
# z = 0 is the element face; the body runs to +z. Revolved outline: raised face, land, rims, weld band, LOX dome
prof = [(0, 0), (Rf, 0), (Rf, boss), (Rr, boss), (Rr, boss + 0.3 * IN), (Ro, boss + 0.3 * IN),
        (Ro, boss + 0.3 * IN + rim), (Rb, boss + 0.3 * IN + rim), (Rb, L - rim), (Ro, L - rim), (Ro, L),
        (3.0 * IN, L), (3.0 * IN, L + 0.9 * IN), (1.0 * IN, L + 1.5 * IN), (1.0 * IN, L + 2.4 * IN),
        (0, L + 2.4 * IN)]
body = revolve_profile(prof)

pts = ring(3, 0.52 * IN, 90) + ring(9, 1.44 * IN, 90) + ring(16, 2.31 * IN, 90)
assert len(pts) == int(d["elements"].value)
ro, rb, rh = d["post_od"].value / 2, d["lox_bore"].value / 2, d["elem_hole"].value / 2
z_dome = tf + hf + tip
body = body.cut(plenum(Rf - 0.12 * IN, tf, hf, posts=pts, post_r=ro))            # fuel plenum, posts standing
body = body.cut(plenum(Rf, z_dome, L - z_dome + 0.9 * IN - 0.3 * IN))             # LOX dome cavity
body = body.cut(annuli(pts, ro, rh, -1.0, tf + 1.5))                               # fuel gap round each post
body = body.cut(group(cyl(ro + 0.01, d["recess"].value + 1.0, (x, y, -1.0)) for x, y in pts))  # post recess
body = body.cut(group(cyl(rb, z_dome + 2.0, (x, y, -1.0)) for x, y in pts))       # LOX bores
# fuel manifold ring inside the weld band and 16 radial feeds to the plenum; GH2 inlet; axial LOX inlet
body = body.cut(plenum(Rb - 0.35 * IN, tf - 0.05 * IN, 1.3 * IN, r_in=Rf + 0.15 * IN))
body = body.cut(group(cyl(0.10 * IN, 0.6 * IN, (Rf - 0.3 * IN, 0, tf + hf / 2), (1, 0, 0))
                      .rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 11.25 + 22.5 * i) for i in range(16)))
body = body.cut(cq.Workplane("XY").add(cyl(d["lox_inlet"].value / 2, 3 * IN, (0, 0, L))))
body = body.union(cq.Workplane("XY").add(cyl(0.6 * IN, 0.8 * IN, (Rb - 0.2 * IN, 0, tf + 0.6 * IN), (1, 0, 0))))
body = body.cut(cq.Workplane("XY").add(cyl(d["fuel_inlet"].value / 2, 2 * IN, (Rb - 0.6 * IN, 0, tf + 0.6 * IN),
                                           (1, 0, 0))))

part = Part(
    slug="nasa-20k-lox-gh2-subscale-injectors",
    name="NASA MSFC 20K lbf-class subscale LOX/GH2 swirl-coax injector PD114 (28 elements; PE040 has 40)",
    catalog_id="nasa-20k-lox-gh2-subscale-injectors",
    material="IN625",
    process="LPBF",
    grade="C",
    grade_reason="face diameter (5.66 in) and element count are stated in S1 Table 1; the ring pattern, element "
                 "holes and spool body are scaled from the S1 Fig. 7 photo using the face; internals are plausible.",
    sources=S,
    dims=d,
    plausible=["internal stack (welded faceplate, fuel plenum, inter-propellant plate, LOX dome) and the fuel manifold "
               "ring with its GH2 inlet; the axial LOX inlet", "LOX post OD and recess",
               "the back of the injector (dome and inlet) is not in the photo"],
    pins_down=["28 swirl-coax elements on a 5.66 in face, in rings of 3, 9 and 16 (S1 Table 1, Fig. 7)",
               "a raised welded faceplate inside a stepped land, on a spool-shaped body about 1.6 x the face (S1 Fig. 7)"],
    still_guessed=["body length and the weld band", "everything behind the face",
                   "PE040's 40-element pattern (not drawn)"],
    min_wall=(d["post_od"].value - d["lox_bore"].value) / 2,
    min_hole=d["elem_hole"].value / 2 - d["post_od"].value / 2,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.1, -0.9),
    role="Pathfinder MSFC injector that put an SLM-printed swirl-coax element core against heritage injectors: 28 "
         "elements feed a 5.66 in LOX/hydrogen chamber at 1,250 psia (PD114, 2013); PE040 has 40 elements at 1,540 "
         "psia (2014). Elements kept the conventional critical dimensions, faceplates were welded on, and C* "
         "matched the conventional injectors within measurement error (S1).",
    method="""
1. Stated (S1 Table 1): Dc 5.66 in and 28 swirl-coax elements for PD114; 40 for PE040.
2. Scaled from the S1 Fig. 7 photo, using the face's vertical (least foreshortened) diameter, 222 px = 5.66 in:
   element rings at 0.18, 0.51 and 0.82 R; body about 9.0 in across. The triangular architect's scale in the photo
   agrees once its slant into the picture is allowed for.
3. Internal stack and inlets are plausible (D); S1 shows no section.
""",
    section_suggestion="a 15 mm-tall, 35 mm-wide segment of the face holding 3 elements with posts and plenum, on the "
                       "D40 plate",
    print_note="""
At about 229 mm across the injector needs about 0.10 scale to fit FT-1 whole, which would close every passage.
Print a full-size element segment instead (three 9.9 mm face holes, 7.6 mm posts, 5.1 mm bores, 1.1 mm fuel gaps)
on the D40 plate, face up.
""",
    images=[("ref-ntrs-20180006344-fig7-20k.jpg", "S1", "US government work, public use permitted (NTRS)",
             "S1 Fig. 7, the 28-element 20K subscale injector (PD114) beside a triangular scale")],
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.08, angtol=0.3)
