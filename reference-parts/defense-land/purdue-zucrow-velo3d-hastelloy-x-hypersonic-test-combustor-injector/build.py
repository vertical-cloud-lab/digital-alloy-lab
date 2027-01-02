"""Fuel injector for Purdue Zucrow Laboratories' hypersonic ground-test combustor, printed in Hastelloy X on a Velo3D
Sapphire (2022). Reconstruction for digital-alloy-lab issue 575.

The shape is read from the published photo of the five printed variants (S3): a cup-shaped body with a notched rim,
a face with a central annular opening holding radial swirl vanes, and a hollow flared post standing above the face.
Nothing of known size is in the photo and no dimension is published, so the body diameter is an estimate and every
other length is a ratio of it: grade D.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D-printed metal parts go hypersonic", "Cutting Tool Engineering (CTE) magazine, from Purdue and Velo3D",
           "2022-09-26", "https://ctemag.com/news/3d-printed-metal-parts-go-hypersonic/", "copyrighted, cited only",
           "the parts: fuel injectors 'made out of Hastelloy X', printed on a 'Velo3D Sapphire system'; 'five different "
           "designs' of the flow passages 'ran ... through a gauntlet of hypersonic-relevant test conditions'; 'a little "
           "bit of cleanup machining' before installation 'into our research-scale combustor'; the next step, an array "
           "of injectors 'into a single piece, 3D-printed component' for 'a very large 3D-printed burner'"),
    Source("S2", "3D-printed metal parts go hypersonic, at zero miles per hour", "R&D World", "2022-08-11",
           "https://www.rdworldonline.com/3d-printed-metal-parts-go-hypersonic-at-zero-miles-per-hour/",
           "copyrighted, cited only", "the same account; photo of the test cell"),
    Source("S3", "3D Printed Metal Parts Go Hypersonic at Zero MPH", "Additive Manufacturing (Gardner Business Media)",
           "2022-12-30", "https://additivemanufacturing.media/news/3d-printed-metal-parts-go-hypersonic-at-zero-mph",
           "copyrighted, cited only (photo credit Velo3D; kept out of the repo)",
           "photo of the five printed injector variants on a table: the shape and every proportion used here"),
]
d = {
    "body_d": Dim(60.0, "est.: S3's photo has no scale object and no dimension is published; a research-scale "
                        "single-element combustor injector of about 2-2.5 in is assumed", "+-40 %",
                  note="sets the scale; other lengths are ratios read from S3's photo (rightmost part, about 255 px "
                       "across its body, viewed about 24 degrees above the face plane)"),
    "body_h": Dim(28.0, "S3 photo: the body below the rim is about 0.46 of its diameter tall (corrected for the view "
                        "angle)", "+-20 % of body_d"),
    "body_wall": Dim(3.0, "est.: wall of the cup-shaped body (not visible in S3)", "+-50 %"),
    "rim_d": Dim(75.0, "S3 photo: the rim is about 1.25 times the body diameter", "+-10 % of body_d"),
    "rim_t": Dim(4.0, "S3 photo: the rim band is about 0.07 of the body diameter thick", "+-40 %"),
    "rim_notch": Dim(4.0, "S3 photo: four small notches in the rim (width est.)", "+-50 %"),
    "face_t": Dim(4.0, "est.: thickness of the face plate", "+-50 %"),
    "opening_d": Dim(32.0, "S3 photo: the face's central opening is about 0.53 of the body diameter", "+-15 % of body_d"),
    "post_base_d": Dim(15.0, "S3 photo: the post is about 0.25 of the body diameter where it leaves the face",
                       "+-20 % of body_d"),
    "post_top_d": Dim(30.0, "S3 photo: about 0.50 of the body diameter at its top", "+-15 % of body_d"),
    "post_top_bore": Dim(20.0, "S3 photo: the bore is about 0.65 of the post's top diameter", "+-20 %"),
    "post_h": Dim(51.0, "S3 photo: the post stands about 0.85 body diameters above the face (corrected for the view "
                        "angle)", "+-20 % of body_d"),
    "vanes": Dim(10, "S3 photo of the part lying on its side: about ten radial vanes in the opening", "+-2",
                 unit="count"),
    "vane_t": Dim(1.6, "est.: vane thickness", "+-50 %"),
    "vane_h": Dim(8.0, "est.: axial height of the vanes below the face", "+-50 %"),
    "swirl": Dim(35.0, "est.: vane angle to the axis; the photo shows the vanes end-on, so their angle is not seen",
                 "+-20 deg", unit="deg"),
}
v = lambda k: float(d[k].value)
D, H, WB = v("body_d"), v("body_h"), v("body_wall")
RD, RT, FT = v("rim_d"), v("rim_t"), v("face_t")
OPEN = v("opening_d")
PB, PT, PTB, PH = v("post_base_d"), v("post_top_d"), v("post_top_bore"), v("post_h")
TUBE_WALL = 3.0  # center tube wall below the face (est., same as the body wall)

# frame: axis along z; the body's open bottom at z = 0, the face's top at z = H + RT
ZF = H + RT  # face top
body = (cq.Workplane("XY").circle(D / 2).extrude(H)
        .cut(cq.Workplane("XY").workplane(offset=-1).circle(D / 2 - WB).extrude(H + 1 - FT + RT)))
# rim: a wider ring at the top of the body, with a raised outer lip and four notches
rim = cq.Workplane("XY").workplane(offset=H).circle(RD / 2).circle(D / 2 - WB).extrude(RT)
lip = cq.Workplane("XY").workplane(offset=ZF).circle(RD / 2).circle(RD / 2 - 3.0).extrude(1.5)
face = cq.Workplane("XY").workplane(offset=ZF - FT).circle(D / 2 - WB + 0.5).circle(OPEN / 2).extrude(FT)
part = body.union(rim).union(lip).union(face)
for k in range(4):
    a = math.radians(45 + 90 * k)
    n = (cq.Workplane("XY").box(8.0, v("rim_notch"), RT + 2.0).translate((RD / 2, 0, ZF - RT / 2 + 0.75))
         .rotate((0, 0, 0), (0, 0, 1), math.degrees(a)))
    part = part.cut(n)
# center tube from the body's bottom up to the face, then the flared post above it
tube = cq.Workplane("XY").circle(PB / 2).circle(PB / 2 - TUBE_WALL).extrude(ZF)
post_outer = cq.Solid.makeCone(PB / 2, PT / 2, PH, pnt=cq.Vector(0, 0, ZF), dir=cq.Vector(0, 0, 1))
bore_r0 = PB / 2 - TUBE_WALL
post_bore = cq.Solid.makeCone(bore_r0, PTB / 2, PH + 0.02, pnt=cq.Vector(0, 0, ZF - 0.01), dir=cq.Vector(0, 0, 1))
post = cq.Workplane("XY").add(post_outer).cut(cq.Workplane("XY").add(post_bore))
part = part.union(tube).union(post)
# swirl vanes in the annulus between the tube and the opening, just below the face; each a flat plate tilted by
# the swirl angle about its radial line
ri, ro = PB / 2 - 0.3, OPEN / 2 + 0.3
# swirler shroud: a ring hanging from the face around the opening, holding the vanes' outer ends (est.)
SHROUD_T = 1.6
shroud = (cq.Workplane("XY").workplane(offset=ZF - FT - v("vane_h")).circle(OPEN / 2 + SHROUD_T)
          .circle(OPEN / 2).extrude(v("vane_h") + 0.1))
part = part.union(shroud)
NV = int(v("vanes"))
vh = v("vane_h")
for k in range(NV):
    a = 360.0 * k / NV
    vane = (cq.Workplane("XY").box(ro - ri, v("vane_t"), vh / math.cos(math.radians(v("swirl"))))
            .rotate((0, 0, 0), (1, 0, 0), v("swirl"))
            .translate(((ri + ro) / 2, 0, ZF - FT - vh / 2 + 0.6))
            .rotate((0, 0, 0), (0, 0, 1), a))
    vane = vane.intersect(cq.Workplane("XY").workplane(offset=ZF - FT - vh).circle(ro).circle(ri).extrude(vh + 0.5))
    part = part.union(vane)
# keep the bores open through the vanes' overlap
part = part.cut(cq.Workplane("XY").workplane(offset=-1).circle(PB / 2 - TUBE_WALL).extrude(ZF + 1.01))

prt = Part(
    slug="purdue-zucrow-velo3d-hastelloy-x-hypersonic-test-combustor-injector",
    name="Fuel injector for Purdue Zucrow Laboratories' hypersonic ground-test combustor, printed in Hastelloy X",
    catalog_id="purdue-zucrow-velo3d-hastelloy-x-hypersonic-test-combustor-injector", material="Hastelloy X",
    process="Laser powder bed fusion (Velo3D Sapphire), light cleanup machining",
    grade="D",
    grade_reason="the shape and proportions are read from the one published photo of the five printed variants (S3), "
                 "but nothing of known size is in the frame and no dimension is published, so the 60 mm body "
                 "diameter is an estimate (+-40 %) and every other length is a ratio of it. The internal passages "
                 "(where fuel and air enter, the vane angle) are not visible and are drawn plausibly.",
    sources=S, dims=d,
    plausible=["the size (body diameter 60 mm)", "the hollow body with an open bottom and the center tube down to it",
               "the vanes' swirl angle and height", "the face plate's thickness",
               "the 1.6 mm shroud ring under the opening that holds the vanes' outer ends"],
    pins_down=["Hastelloy X, Velo3D Sapphire, five flow-passage variants tested in a research-scale combustor (S1)",
               "in S3's photo: the cup body, the notched rim, the annular opening with about ten radial vanes, and "
               "the hollow post flaring from about 0.25 to 0.50 body diameters"],
    still_guessed=["every absolute size", "which stream (fuel or air) flows through the post and which through the "
                   "vanes", "the operating pressure and temperature"],
    min_wall=v("vane_t"), min_hole=PB - 2 * TUBE_WALL, section_axis="y", view=(1.0, -1.1, 0.9),
    role="A fuel injector for the test combustor that Purdue's Zucrow Laboratories built with Velo3D to recreate "
         "Mach 5-6 flight conditions on the ground. Its passages set the turbulent mixing of fuel and air that holds "
         "'a very powerful flame in a very compact volume' (S1). Five variants were printed in Hastelloy X, given "
         "light cleanup machining and run in a research-scale combustor in 2022; the chosen design was to be "
         "arrayed, printed as one piece, in a full-scale burner (S1).",
    method="""
1. S3's photo shows the five printed variants. Each has a cup-shaped body, a wider rim with four small notches, a
   face with a central annular opening holding about ten radial vanes (seen end-on in the part lying on its side),
   and a hollow post that flares from about 0.25 to 0.50 body diameters and stands about 0.85 body diameters above
   the face.
2. Proportions were read on the rightmost part and corrected for the view angle (about 24 degrees above the face,
   from the rim's ellipse).
3. No scale object is in the photo, so the body diameter is set to 60 mm, a typical size for a single-element
   research combustor injector (est.). The vanes are drawn as flat plates tilted 35 degrees to make swirl,
   between the center tube and a thin shroud ring under the opening; the center tube is drawn down to the open
   bottom as the post's feed.
""",
    section_suggestion="the swirler at full size: an 11 mm slice across the face with the ten 1.6 mm vanes, the center "
                       "tube and the opening's edge, cut to 47 x 47 mm for T3",
    print_note="""
The injector (about 75 x 75 x 83 mm) is taller than FT-1's beds and Hastelloy X is not an FT-1 powder. A full-size
47 x 47 x 11 mm slice through the swirler (`print/`) fits T3 and tests what matters for FT-1: ten thin, inclined
vanes under the face plate's overhang, around the center tube. In 316L it is a geometry and process proxy.
""",
)
if __name__ == "__main__":
    finish(prt, cq.Workplane("XY").add(part.val()), HERE, tol=0.03, angtol=0.2)
