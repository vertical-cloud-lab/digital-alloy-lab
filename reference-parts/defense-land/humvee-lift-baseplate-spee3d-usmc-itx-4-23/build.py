"""Aluminum jack base plate used to lift a Humvee, cold-spray printed on a SPEE3D WarpSPEE3D by the Naval
Postgraduate School's CAMRE team during Marine Corps Integrated Training Exercise 4-23 (Twentynine Palms, summer
2023). Reconstruction for issue 575 from SPEE3D's photo of a Marine drilling the as-sprayed plate (a drill chuck and a
cutting-fluid bottle for scale), checked against the stated 31 lb. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "SPEE3D goes to boot camp", "Digital Engineering 24/7", "2023-08-10",
           "https://www.digitalengineering247.com/article/spee3d-goes-to-boot-camp/Additive-Manufacturing",
           "copyrighted, cited only",
           "the baseplate 'weighing in at 31 pounds and made of aluminum, was printed in 12 hours', used to lift a "
           "Humvee shortly after post-processing in the field"),
    Source("S2", "SPEE3D successfully participates in annual US Marine Corps Integrated Training Exercise 4-23",
           "SPEE3D (GlobeNewswire)", "2023-08-03",
           "https://www.globenewswire.com/news-release/2023/08/03/2718114/0/en/SPEE3D-SUCCESSFULLY-PARTICIPATES-IN-ANNUAL-US-MARINE-CORPS-INTEGRATED-TRAINING-EXERCISE-4-23.html",
           "copyrighted, cited only", "press release, read from its Internet Archive copy: WarpSPEE3D at ITX 4-23 "
           "printing broken parts 'in a matter of hours'; it does not mention the baseplate"),
    Source("S3", "SPEE3D successfully participates in annual US Marines Corps Integrated Training Exercise 4-23",
           "SPEE3D", "2023-08",
           "https://www.spee3d.com/spee3d-successfully-participates-in-annual-us-marines-corps-integrated-training-exercise-4-23/",
           "copyrighted, cited only (photo kept out of the repo)",
           "photo captioned 'US Army soldier does final post-processing for base plate manufactured with WarpSPEE3D' "
           "(1920 x 2560 px; a Marine drills the as-sprayed plate on a workbench, a cordless drill, dial caliper and "
           "a bottle of cutting fluid beside it): a ribbed disc with a raised rim, eight radial ribs rising to a "
           "central hub with a round socket and two lugs on top; shape, proportions and scale are read from it; text "
           "'This base plate was then used to lift a 22,000lb Humvee vehicle shortly after being manufactured and "
           "post-processed in the field'"),
]
# Scale: in S3 the drill's chuck (about 45 mm across, est. for a compact 1/2 in chuck) spans about 70 px and the
# cutting-fluid bottle (about 48 mm across) about 60 px behind the plate, so about 0.70 mm/px at the plate's center
# (+-15 %). The disc's ellipse (670 by 340 px) puts the camera about 30 deg above it. Check: the model's volume at
# this scale is within a few percent of the stated 31 lb (14.1 kg, 5210 cm3) of aluminum.
d = {
    "disc_d": Dim(470.0, "S3 photo, the disc spans about 670 px across at about 0.70 mm/px (drill chuck and "
                         "cutting-fluid bottle for scale)", "+-15 %", note="sets the scale of the rest"),
    "floor_t": Dim(14.0, "S3, the floor between the ribs, thickness set so the volume matches the stated 31 lb "
                         "(the edge band reads about 28 mm with the rim)", "+-40 %"),
    "rim_w": Dim(25.0, "S3, a flat raised rim about 35 px wide round the edge", "+-30 %"),
    "rim_h": Dim(12.0, "S3, the rim stands above the pocket floors (edge band about 40 px tall in all)", "+-50 %"),
    "hub_d0": Dim(170.0, "S3, the hub's foot is about 240 px across", "+-20 %"),
    "hub_d1": Dim(120.0, "S3, the hub's top about 170 px across", "+-20 %"),
    "hub_h": Dim(110.0, "S3, the hub rises about 158 px above the floor once the 30 deg view is corrected", "+-20 %"),
    "socket_d": Dim(63.0, "S3, a round socket in the hub's top about 90 px across", "+-20 %"),
    "socket_depth": Dim(80.0, "est.: socket depth (not visible)", "+-40 %"),
    "n_ribs": Dim(8, "S3, five pockets visible over about 225 deg of the near side", "+-2", unit="count"),
    "rib_t": Dim(16.0, "S3, ribs about 20-25 px thick", "+-30 %"),
    "lug_h": Dim(30.0, "S3, two lugs stand about 40-55 px above the hub's top on either side of the socket",
                 "+-30 %"),
    "lug_w": Dim(32.0, "S3, each lug about 0.27 of the hub's top across", "+-30 %"),
    "lug_t": Dim(15.0, "S3, lug thickness (radial)", "+-40 %"),
    "pin_hole": Dim(10.0, "est.: the Marine in S3 is drilling into the hub's top beside a lug; drawn as a cross hole "
                          "through both lugs", "+-4 mm"),
}
v = lambda k: float(d[k].value)
R, tf, rw, rh = v("disc_d") / 2, v("floor_t"), v("rim_w"), v("rim_h")
r0, r1, hh = v("hub_d0") / 2, v("hub_d1") / 2, v("hub_h")
ztop = tf + hh

# z up from the plate's underside (it sits on the ground), the jack's foot goes in the socket on top
body = cq.Workplane("XY").circle(R).extrude(tf)
body = body.union(cq.Workplane("XY").workplane(offset=tf).circle(R).circle(R - rw).extrude(rh))
body = body.union(cq.Workplane("XY").add(cq.Solid.makeCone(r0, r1, hh, pnt=cq.Vector(0, 0, tf))))
rib = (cq.Workplane("XZ").polyline([(r1 - 10, tf), (R - rw + 2, tf), (R - rw + 2, tf + rh), (r1 + 2, ztop),
                                    (r1 - 10, ztop)]).close().extrude(v("rib_t") / 2, both=True))
n = int(v("n_ribs"))
for i in range(n):
    body = body.union(rib.rotate((0, 0, 0), (0, 0, 1), i * 360.0 / n + 22.5))
for sx in (-1, 1):
    xl = sx * (v("socket_d") / 2 + v("lug_t") / 2 + 2)
    body = body.union(cq.Workplane("XY").workplane(offset=ztop).center(xl, 0)
                      .rect(v("lug_t"), v("lug_w")).extrude(v("lug_h")))
body = body.cut(cq.Workplane("XY").workplane(offset=ztop - v("socket_depth")).circle(v("socket_d") / 2)
                .extrude(v("socket_depth") + v("lug_h") + 1))
body = body.cut(cq.Workplane("YZ").workplane(offset=-R).center(0, ztop + v("lug_h") / 2)
                .circle(v("pin_hole") / 2).extrude(2 * R))
try:
    body = body.faces("<Z").edges().chamfer(2.0)
except Exception:
    pass

part = Part(
    slug="humvee-lift-baseplate-spee3d-usmc-itx-4-23",
    name="Aluminum jack base plate used to lift a Humvee, cold-spray printed at Marine Corps ITX 4-23 (NPS CAMRE)",
    catalog_id="humvee-lift-baseplate-spee3d-usmc-itx-4-23", material="Al 6061",
    process="Cold spray AM (SPEE3D WarpSPEE3D), post-processed in the field",
    grade="C",
    grade_reason="shape and size read from SPEE3D's photo of a Marine drilling the as-sprayed plate (S3): a ribbed "
                 "disc with a raised rim, eight radial ribs and a central hub with a round socket and two lugs. "
                 "Scaled from the drill's chuck and a cutting-fluid bottle in the frame (about 0.70 mm/px, +-15 %); "
                 "the model then comes within about 5 % of the stated 31 lb of aluminum (S1), which sets the "
                 "floor thickness. S1 says aluminum; SPEE3D's aluminum feedstock is 6061, so Al 6061 is assumed.",
    sources=S, dims=d,
    plausible=["the socket depth and the cross hole through the lugs", "the hub as a plain cone between the ribs",
               "straight-sloped ribs of constant thickness", "the underside as a flat face"],
    pins_down=["a jack base: a ribbed disc with a raised rim, eight radial ribs and a central hub with a round "
               "socket and two lugs on top (S3)", "about 470 mm across and 155 mm tall over the lugs (S3, scaled)",
               "aluminum, 31 lb, printed in 12 hours and post-processed in the field (S1)"],
    still_guessed=["thicknesses (floor set from the mass)", "the socket size, which must match the jack",
                   "the rib count behind the hub (8 assumed)", "the alloy (Al 6061 assumed)"],
    min_wall=v("lug_t"), min_hole=v("pin_hole"), section_axis="y", view=(1.0, -1.5, 0.9),
    role="Base plate that spreads a vehicle jack's load on soft ground so a Humvee can be lifted for repair in the "
         "field. During Marine Corps Integrated Training Exercise 4-23 at Twentynine Palms (summer 2023), the Naval "
         "Postgraduate School's CAMRE team printed it in aluminum on a SPEE3D WarpSPEE3D in 12 hours (31 lb), and a "
         "Marine finished it on a workbench; it was then used to lift a Humvee (S1, S3). SPEE3D's figure of a "
         "'22,000lb Humvee' is well above a Humvee's weight and is quoted as stated.",
    method="""
1. S3 shows the as-sprayed plate on a workbench while a Marine drills into its hub: a disc with a raised rim,
   pockets between eight radial ribs, and a central hub with a round socket and two lugs on top.
2. The drill's chuck (about 45 mm over 70 px) and the cutting-fluid bottle (about 48 mm over 60 px, farther back)
   give about 0.70 mm/px at the plate; the disc's ellipse (670 x 340 px) gives a 30 deg view.
3. At that scale: disc 470 mm, hub 170 mm at its foot and 120 mm at its top, 110 mm tall, socket 63 mm, lugs 30 mm
   tall. The floor (14 mm) is set so the volume matches the stated 31 lb of aluminum (5210 cm3).
""",
    section_suggestion="one lug and the socket's rim on the hub top, or a rib's foot at the rim with the pocket floor: about 100 x 47 mm in 11 mm slices, flat on the T3 plate",
    print_note="""
At about 470 x 470 x 170 mm the plate is far too large for FT-1 (a 0.08x copy fits the D40 plate). Full-size pieces:
a rib's foot where it meets the rim and the pocket floor (about 100 x 47 mm, in 11 mm slices), or the hub's top
with one lug and part of the socket rim. The real part is cold-sprayed aluminum (6061 assumed); AlSi10Mg is the
LPBF stand-in.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.1, angtol=0.25)
