"""Safran Helicopter Engines Arrano (Airbus H160) spinning-flame combustor fuel injector, one-piece SLM nickel
superalloy, made at Bordes since 2015. Reconstruction for issue 430 from the photo in Fig. 10 of the Safran ERF 2016
paper (S2, copyrighted, cited only); the scale assumes M5 flange bolts. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Safran Turbomeca Invests in AM for Helicopter Engines", "Digital Engineering 24/7", "2015-01-19",
           "https://www.digitalengineering247.com/article/safran-turbomeca-invests-in-am-for-helicopter-engines/additive-manufacturing",
           "copyrighted, cited only",
           "Arrano test and production engines get SLM fuel injector nozzles; one piece instead of dozens; nickel "
           "superalloy powder, 20-100 um layers; one qualified SLM machine at Bordes (via search excerpt)"),
    Source("S2", "The Safran Helicopter Engine Spinning Flame Combustor Concept to Meet Customer Needs",
           "Safran Helicopter Engines, 42nd European Rotorcraft Forum, Lille", "2016",
           "https://dspace-erf.nlr.nl/server/api/core/bitstreams/af0d0c39-2cde-40ad-9cdf-3193f03e8251/content",
           "copyrighted, cited only",
           "Fig. 10 photo of the AM spinning-flame injector (right) beside a conventional one (left); text: reverse-"
           "flow annular combustor around the HP turbine, radial/tangential fuel and tangential air injection, start "
           "injectors integrated into the main injectors (dual fuel circuits), series injectors made by laser powder "
           "fusion, 11 injector versions before first flight (2016-01-27)"),
    Source("S3", "Safran Arrano (EASA TCDS E.095 data as summarized)", "Wikipedia", "2026",
           "https://en.wikipedia.org/wiki/Safran_Arrano", "CC BY-SA 4.0 (text)",
           "engine envelope 1,219 mm long, 817 x 623 mm, 175 kg dry; two-stage centrifugal compressor; reverse-flow "
           "combustor"),
]
# Fig. 10 of S2 (450 x 277 px photo, view about 15 deg above horizontal), measured on a 3x zoom: tube 315 px, bolt
# holes about 60 px, tube top 590 px above the flange, flange 670 px across, windows 130 px tall.
TUBE = 5.3 / 60 * 315  # mm, if the flange holes are M5 clearance holes (5.3 mm)
d = {
    "bolt_hole": Dim(5.3, "assumed: M5 clearance holes in the two-bolt flange (S2 Fig. 10, about 60 px)",
                     "M4 or M6 would scale everything by 0.85 or 1.2"),
    "tube_od": Dim(round(TUBE, 1), "S2 Fig. 10, 315 px against the 60 px holes", "+-25 %"),
    "tube_wall": Dim(1.5, "est.", "+-0.5"),
    "height": Dim(round(TUBE * 590 / 315, 1), "S2 Fig. 10, flange to the top of the dome 590 px", "+-25 %"),
    "flange_len": Dim(round(TUBE * 670 / 315, 1), "S2 Fig. 10, flange 670 px across", "+-25 %"),
    "flange_w": Dim(26.0, "est.: about 0.95 x the tube, S2 Fig. 10 (foreshortened)", "+-6"),
    "flange_t": Dim(3.5, "S2 Fig. 10, about 0.12 x the tube", "+-1"),
    "bolt_spacing": Dim(44.0, "S2 Fig. 10, holes near the flange ends", "+-8"),
    "window_count": Dim(4, "S2 Fig. 10, two windows on the visible half", "+-1", unit="count"),
    "window_h": Dim(round(TUBE * 130 / 315, 1), "S2 Fig. 10, 130 px", "+-25 %"),
    "window_w": Dim(12.0, "S2 Fig. 10, about 0.45 x the tube around the circumference", "+-3"),
    "window_z": Dim(round(TUBE * 255 / 315, 1), "S2 Fig. 10, window centers 255 px below the dome top", "+-25 %"),
    "face_tilt": Dim(40.0, "S2 Fig. 10, the dome's flat face tilts about 40 deg (tangential injection, S2 text)",
                     "+-10 deg", unit="deg"),
    "face_dia": Dim(19.5, "S2 Fig. 10, flat face about 0.7 x the tube", "+-4"),
    "atomizer_boss": Dim(9.5, "S2 Fig. 10, atomizer about 0.34 x the tube", "+-2"),
    "air_annulus_od": Dim(15.0, "S2 Fig. 10, the darker ring round the atomizer", "+-3"),
    "fuel_stem": Dim(6.0, "plausible: central stem carrying fuel from the flange to the atomizer", "unknown"),
    "fuel_bore": Dim(2.0, "plausible", "unknown"),
    "orifice": Dim(1.0, "plausible pressure-swirl orifice", "unknown"),
}
Rt = d["tube_od"].value / 2
Ht = d["height"].value
z_dome = Ht - Rt  # dome center
V = cq.Vector
b = math.radians(d["face_tilt"].value)
n = V(math.sin(b), 0, math.cos(b))
O = V(0, 0, z_dome)
h = math.sqrt(Rt**2 - (d["face_dia"].value / 2) ** 2)  # face plane distance from the dome center
F = O + n * h  # face center
e1 = V(math.cos(b), 0, -math.sin(b))


def along_n(r, t0, t1, r_in=None):
    """Cylinder (or tube) of radius r about the line F + t n, from t0 to t1."""
    wp = cq.Workplane(cq.Plane(origin=F + n * t0, xDir=V(0, 1, 0), normal=n)).circle(r)
    if r_in:
        wp = wp.circle(r_in)
    return wp.extrude(t1 - t0)


# flange: obround plate with two bolt holes
fl = (cq.Workplane("XY").slot2D(d["flange_len"].value, d["flange_w"].value).extrude(d["flange_t"].value)
      .faces(">Z").workplane().pushPoints([(-d["bolt_spacing"].value / 2, 0), (d["bolt_spacing"].value / 2, 0)])
      .hole(d["bolt_hole"].value))
# tube with a solid dome
body = fl.union(cq.Workplane("XY").circle(Rt).extrude(z_dome))
body = body.union(cq.Workplane("XY").sphere(Rt).translate((0, 0, z_dome)).intersect(
    cq.Workplane("XY").workplane(offset=z_dome).circle(Rt + 1).extrude(Rt + 1)))
# hollow air plenum inside the tube
body = body.cut(cq.Workplane("XY").workplane(offset=d["flange_t"].value).circle(Rt - d["tube_wall"].value)
                .extrude(z_dome - d["flange_t"].value))
# air windows
for i in range(int(d["window_count"].value)):
    w = (cq.Workplane("XY").box(8.0, d["window_w"].value, d["window_h"].value)
         .edges("|X").fillet(2.0).translate((Rt, 0, Ht - d["window_z"].value))
         .rotate((0, 0, 0), (0, 0, 1), 45 + 90 * i))
    body = body.cut(w)
# inclined face: cut the dome by the plane at distance h along n
cutter = cq.Workplane(cq.Plane(origin=F, xDir=V(0, 1, 0), normal=n)).rect(80, 80).extrude(40)
body = body.cut(cutter)
# central fuel stem from the flange to the atomizer boss
body = body.union(cq.Workplane("XY").circle(d["fuel_stem"].value / 2).extrude(z_dome + 3.0))
# air annulus round the atomizer boss, from the plenum to the face
body = body.cut(along_n(d["air_annulus_od"].value / 2, -12.0, 1.0, r_in=d["atomizer_boss"].value / 2))
# fuel: axial bore, swirl chamber, orifice
body = body.cut(cq.Workplane("XY").workplane(offset=-1.0).circle(d["fuel_bore"].value / 2).extrude(z_dome + 4.0))
body = body.cut(along_n(1.75, -9.0, -1.5))
body = body.cut(along_n(d["orifice"].value / 2, -1.6, 1.0))

part = Part(
    slug="safran-arrano-fuel-injector-nozzle",
    name="Safran Arrano spinning-flame combustor fuel injector (one-piece SLM, H160)",
    catalog_id="safran-arrano-fuel-injector-nozzle",
    material="IN625",
    process="LPBF (SLM)",
    grade="D",
    grade_reason="shape from one press photo of the printed injector (S2 Fig. 10, copyrighted): flange, tube with "
                 "windows, dome with a tilted atomizer face; proportions +-10 %; absolute scale assumes M5 flange "
                 "bolts (+-25 %); the internal fuel and air passages are plausible, not published.",
    sources=S,
    dims=d,
    plausible=["the internal layout: air enters the tube through the windows and leaves through an annulus round "
               "the atomizer boss; fuel rises in a central stem to a swirl chamber and orifice (one circuit drawn; "
               "S2 says the series injectors have two)", "4 windows (2 visible)", "flange width and plan shape",
               "material IN625 (S1: nickel superalloy, grade not given)"],
    pins_down=["the outside: two-bolt flange, plain machined tube, two-plus windows high on the tube, as-built dome "
               "with a flat face tilted about 40 deg carrying the atomizer (S2 Fig. 10)",
               "tangential injection and dual fuel circuits per injector (S2 text)",
               "one SLM piece replacing dozens of parts, nickel superalloy, 20-100 um layers (S1)"],
    still_guessed=["absolute size (bolt size assumed)", "number of injectors per engine (S2: fewer than a "
                   "conventional combustor; not stated)", "the second (start) fuel circuit and cooling features"],
    min_wall=d["tube_wall"].value,
    min_hole=d["orifice"].value,
    section_axis="y",
    view=(-1.0, -1.2, 0.6),
    role="Main fuel injector of the Arrano turboshaft's spinning-flame (gyratory) reverse-flow annular combustor: "
         "mounted through the combustor casing by its two-bolt flange, it takes compressor air in through the "
         "windows and injects fuel and air tangentially, so each flame lights the next injector's; start injectors "
         "are merged into the main ones (S2). Printed in one piece at Safran's Bordes plant for test and production "
         "engines (S1).",
    method="""
1. The only geometry is S2 Fig. 10, a photo (view about 15 deg above horizontal). Measured on a 3x zoom: tube
   315 px, bolt holes about 60 px, dome top 590 px above the flange, flange 670 px, windows 130 px tall.
2. Scale from assuming M5 clearance holes (5.3 mm): tube 27.8 mm, 52 mm tall, flange 59 mm (+-25 %).
3. The dome is a hemisphere on the tube, cut by a plane tilted 40 deg leaving a 19.5 mm face; the atomizer boss
   (9.5 mm) and the air annulus round it (15 mm) are read off the face.
4. Internal passages (central fuel stem with a 2 mm bore, swirl chamber, 1 mm orifice) are plausible only.
""",
    section_suggestion="the dome and tilted face (28 mm across, top 15 mm) on the D40 plate, or the whole injector at 0.28x",
    print_note="""
The injector (59 x 28 x 52 mm) is too tall for FT-1 whole, but the part that makes it hard to make is the top:
the as-built dome with its tilted face, the atomizer boss and the air annulus. A 15 mm cap cut off the top
(28 mm across) fits the D40 plate full size, dome up, which is how the dome would build without supports.
The window tops are 12 mm-wide flat overhangs: fillet them or arch them for a print.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
