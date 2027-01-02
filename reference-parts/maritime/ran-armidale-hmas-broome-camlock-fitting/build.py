"""50 mm (2 inch) Type C camlock hose fitting (female cam-and-groove coupler with a hose shank), cold spray printed in 6061
aluminum by SPEE3D for the Royal Australian Navy's Armidale-class patrol boat HMAS Broome (2021); mass 660 g. Grade C: the
fitting is the standard 2 in Type C coupler; the photo of the printed part (S3) is scaled from the standard 2 in hose-shank OD (S2). Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Camlock fitting (RAN Armidale-class patrol boat)", "SPEE3D", "2021", "https://www.spee3d.com/case_study/camlock-fitting/",
           "copyrighted, cited only", "50 mm Type C camlock, 6061 aluminum, cold spray, 660 g, installed on a pump of the patrol boat; photos of the part held, on hoses and installed"),
    Source("S2", "Cam & groove couplings and accessories, Dixon Type C couplers, 3576T6 aluminum dimensions (catalog page 10)", "Dixon Valve", "2020",
           "https://global-uploads.webflow.com/5e0625ffed2a278ec0661d3c/5e8f71b85d76ac5adc7ea4c1_Cam%20&%20Groove%20Couplings%20and%20Accessories.pdf",
           "copyrighted, cited only",
           "2 in Type C female coupler x hose shank, aluminum: overall length 5-19/32 in (142.1 mm), coupler length 2-7/32 in (56.4 mm), across closed cam arms 3-15/16 in (100.0 mm), "
           "across open cam arms 8-1/32 in (204 mm), hose shank OD 2-1/16 in (52.4 mm)"),
    Source("S3", "Photo 'holding-camlock.jpg' on the SPEE3D case-study page (1280 x 947 px)", "SPEE3D", "2021", "https://www.spee3d.com/wp-content/uploads/2024/03/holding-camlock.jpg",
           "copyrighted, cited only",
           "the printed fitting held in a hand: gray cold-sprayed body with two pinned ears and rib gussets, machined cone and grooved shank, brass-colored cam arms with a ring"),
]
d = {
    "nominal": Dim(50.0, "S1: 50 mm Type C camlock (hose and bore size, 2 inch)", "stated"),
    "shank_od": Dim(52.4, "S2: 2 in Type C hose shank OD 2-1/16 in = 52.4 mm; in S3 the lower shank spans 292 px (x 598 to 890) so the scale is 5.57 px/mm", "+-1 mm"),
    "arms_across": Dim(100.0, "S2: 3-15/16 in across the closed cam arms; cross-check in S3: arm outer edges 560 px (x 440 to 1000) / 5.57 = 100.5 mm", "+-3 mm"),
    "body_od": Dim(76.0, "S3, scaled: body 420 px wide at the cone junction / 5.57 px/mm", "+-4 mm"),
    "body_len": Dim(48.5, "S3, scaled: gray body from the mouth (y 65) to the cone (y 335) = 270 px / 5.57", "+-3 mm"),
    "cone_len": Dim(19.0, "S3, scaled: machined cone from y 335 to 440 = 105 px / 5.57", "+-2 mm"),
    "neck_od": Dim(48.5, "S3, scaled: narrower upper shank 270 px (x 600 to 870) / 5.57", "+-2 mm"),
    "neck_len": Dim(20.0, "S3, scaled: narrow upper shank from y 440 to 560 = 120 px / 5.57", "+-3 mm"),
    "shank_len": Dim(63.5, "S3, scaled: wider lower shank from y 560 to 905 = 345 px / 5.57 (overall length then 151 mm against S2's 142.1 mm, 6 % more: the photo is slightly tilted)", "+-6 mm"),
    "shank_id": Dim(45.0, "est.: through bore of the shank (a little under 50 mm; not visible)", "+-4 mm"),
    "mouth_id": Dim(63.0, "est.: socket that takes the 2 inch male adapter's nose (about 60 mm)", "+-5 mm"),
    "mouth_depth": Dim(32.0, "est.: socket depth to the gasket seat", "+-5 mm"),
    "ear_span": Dim(94.0, "S3, scaled: ear tips about 94 mm apart (outer corners x 460 and 985 / 5.57)", "+-5 mm"),
    "pin_span": Dim(74.5, "S3, scaled: the two pins 415 px apart (x 510 and 925) / 5.57", "+-3 mm"),
    "pin_x": Dim(30.0, "S3, scaled: pin axis (y 232) 167 px below the mouth rim / 5.57", "+-3 mm"),
    "ear_len": Dim(34.0, "S3, scaled: ear height along the axis, 190 px / 5.57", "+-4 mm"),
    "ear_t": Dim(16.0, "est.: ear thickness", "+-4 mm"),
    "n_grooves": Dim(4, "S3: four circumferential grooves on the wide shank (about two more on the neck)", "+-1", unit="count"),
    "arm_w": Dim(12.0, "S3, scaled: brass cam arm 65 px wide / 5.57", "+-3 mm"),
    "arm_t": Dim(5.0, "est.: cam arm thickness", "+-2 mm"),
    "arm_len": Dim(58.0, "S3, scaled: arm from pin to its eye, 320 px / 5.57", "+-6 mm"),
}
v = lambda k: float(d[k].value)
Ro, Lb = v("body_od") / 2, v("body_len")
Rs, Rn = v("shank_od") / 2, v("neck_od") / 2
# axis along +X: mouth at x = 0, gray body to Lb, machined cone, narrow neck, wide grooved shank
prof = [(0, 0), (0, Ro), (Lb, Ro), (Lb + v("cone_len"), Rn), (Lb + v("cone_len") + v("neck_len"), Rn), (Lb + v("cone_len") + v("neck_len"), Rs),
        (Lb + v("cone_len") + v("neck_len") + v("shank_len"), Rs), (Lb + v("cone_len") + v("neck_len") + v("shank_len"), 0)]
body = cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (1, 0, 0))
x0 = Lb + v("cone_len") + v("neck_len")
ng = int(v("n_grooves"))
for i in range(ng):
    gx = x0 + 8 + i * (v("shank_len") - 16) / max(ng - 1, 1)
    g = cq.Workplane("XY").polyline([(gx - 1.0, Rs + 1), (gx - 1.0, Rs - 1.2), (gx + 1.0, Rs - 1.2), (gx + 1.0, Rs + 1)]).close().revolve(360, (0, 0, 0), (1, 0, 0))
    body = body.cut(g)
# two pinned ears (along +-Z) and rib gussets on the gray body
for sz in (-1, 1):
    ear = cq.Workplane("XY").add(cq.Solid.makeBox(v("ear_len"), v("ear_t"), v("ear_span") / 2 - Ro + 8, cq.Vector(v("pin_x") - v("ear_len") / 2 - 4, -v("ear_t") / 2,
                                                                                                                  Ro - 8 if sz > 0 else -(v("ear_span") / 2))))
    body = body.union(ear)
for ang in (45, 135, 225, 315):
    rib = cq.Workplane("XY").add(cq.Solid.makeBox(Lb - 6, 10, 5, cq.Vector(6, -5, Ro - 1))).rotate((0, 0, 0), (1, 0, 0), ang)
    body = body.union(rib)
# socket, gasket groove, through bore, pin holes
body = body.cut(cq.Workplane("YZ").workplane(offset=-1).circle(v("mouth_id") / 2).extrude(v("mouth_depth") + 1))
body = body.cut(cq.Workplane("YZ").workplane(offset=-1).circle(v("shank_id") / 2).extrude(x0 + v("shank_len") + 2))
body = body.cut(cq.Workplane("YZ").workplane(offset=v("mouth_depth") - 6).circle(v("mouth_id") / 2 + 2.5).circle(v("mouth_id") / 2 - 1).extrude(6))
pin_z = v("pin_span") / 2
# cam arms (brass-colored in S3), folded down beside the cone and shank: from the pin out to arms_across / 2 at the eye
for sz in (-1, 1):
    zi, zo = pin_z, v("arms_across") / 2 - v("arm_t") / 2
    arm = cq.Workplane("XZ").polyline([(v("pin_x"), sz * zi), (v("pin_x") + 14, sz * zo), (v("pin_x") + v("arm_len"), sz * zo), (v("pin_x") + v("arm_len"), sz * (zo - v("arm_t"))),
                                      (v("pin_x") + 14 + 2, sz * (zo - v("arm_t"))), (v("pin_x") + 3, sz * (zi - v("arm_t")))]).close().extrude(v("arm_w") / 2, both=True)
    body = body.union(arm)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="ran-armidale-hmas-broome-camlock-fitting", sources=S, dims=d,
    name="50 mm Type C camlock hose fitting (RAN Armidale-class patrol boat), cold spray 6061 aluminum (SPEE3D)",
    catalog_id="ran-armidale-hmas-broome-camlock-fitting",
    material="Al 6061",
    process="Cold spray (SPEE3D supersonic deposition) of 6061 aluminum, machined to the thread-free cam-and-groove form",
    grade="C",
    grade_reason="a photo of this printed fitting (S3, held in a hand) is scaled from the standard 2 in Type C hose-shank OD (S2: 52.4 mm = 292 px) and cross-checked against the standard across-closed-arms width (S2: 100.0 mm; photo 100.5 mm); body, cone, neck, grooved shank, ears and arms follow the photo. Not B: the dimension table is for the standard cast coupler, not a drawing of this part, and the printed body differs in form (rib gussets, separate machined shank). Socket, bore and wall are estimated.",
    plausible=["socket and bore diameters and depths (not visible)", "arm shape beyond its outline (the brass-colored arms are standard parts, not printed)", "rib gusset count and size"],
    pins_down=["a 50 mm Type C camlock: a female cam-and-groove coupler with a hose shank (S1)", "6061 aluminum, cold spray, 660 g (S1)",
               "installed on a pump of an Armidale-class patrol boat (S1)"],
    still_guessed=["socket, gasket groove and bore (interior)", "rib and ear details", "arm shape"],
    min_wall=3.5, min_hole=3.2,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Quick-connect coupling on a hose to a pump aboard a patrol boat; the cam arms lock the male adapter in the socket against a gasket (S1).",
    method="Photo S3 (1280 x 947 px) scaled from the 2 in hose-shank OD of S2 (52.4 mm = 292 px, 5.57 px/mm): a revolved profile of a 76 mm gray body (48.5 mm), 19 mm machined cone, 48.5 mm neck and 52.4 mm grooved shank; "
           "two pinned ears 74.5 mm between pins, four rib gussets, and two folded cam arms reaching 100 mm across (S2 and photo agree).",
    section_suggestion="a full-size 11 mm slice through the axis (151 x 76 mm) exceeds T3's 112 x 51 mm; the body and cone (68 x 76 mm) slice fits",
    print_note="About 151 x 76 x 95 mm: over T3's 11 mm height and long for D40 (39.8 x 15 mm). The whole fitting fits D40 at about 0.2x. "
               "A cold-spray part is dense metal with machined faces; LPBF would replace the machined barbs and groove.",
    notes="Mass: see part.yaml against the stated 660 g (the model includes the arms, which are brass-colored in the photo, as 6061); sizes are not tuned to the mass. Overall length 151 mm in the photo against 142 mm in the Dixon table for the standard coupler.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
