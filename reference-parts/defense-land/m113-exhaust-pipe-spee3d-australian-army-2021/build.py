"""M113 exhaust pipe (an elbow on a square base flange), cold-spray printed on a SPEE3D WarpSPEE3D by the Australian
Army's 1st Combat Service Support Battalion during Exercise Koolendong 2021. Reconstruction for issue 575 from
SPEE3D's photo of the as-sprayed part on a table. Nothing of known size is in the frame, so the scale is assumed
(grade D). Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Australian military 3D prints over a dozen armoured vehicle parts in the field", "3DPrint.com",
           "2021-11-09",
           "https://3dprint.com/286608/australian-military-3d-prints-over-a-dozen-armoured-vehicle-parts-in-the-field/",
           "copyrighted, cited only", "'more than a dozen different replacement parts for the M113' printed in the field"),
    Source("S2", "Australian Army pushes SPEE3D 3D printer to the limit with latest field test", "3D Printing Industry",
           "2021-11-01",
           "https://3dprintingindustry.com/news/australian-army-pushes-spee3d-3d-printer-to-the-limit-with-latest-field-test-198827/",
           "copyrighted, cited only (photo kept out of the repo)",
           "photo 'A replacement exhaust pipe 3D printed on the SPEE3D WarpSPEE3D. Photo via SPEE3D.' (1536 x 1024 "
           "px): the as-sprayed part standing on a wooden table, seen from above at about 45 deg: a square base "
           "plate, a collar, an elbow rising and turning, and an obliquely cut outlet with a machined chamfer on its "
           "rim; dark oxidized surface speckled pink (as-sprayed copper); shape and proportions are read from it"),
    Source("S3", "Australian Army succeeds in producing AM armoured vehicle parts in the field", "Metal AM", "2021-11-01",
           "https://www.metal-am.com/australian-army-succeeds-in-producing-am-armoured-vehicle-parts-in-the-field/",
           "copyrighted, cited only",
           "second account of the exercise, read from the Internet Archive copy of 2025-10-17 (the site blocks the "
           "runner): M113 parts printed, heat treated, machined, tested, certified and installed in the field, and the "
           "2 kg wheel bearing cover; it does not mention the exhaust pipe"),
]
# Every length is a multiple of the pipe's outside diameter, read from S2; the diameter itself is assumed.
D = 63.5
d = {
    "pipe_od": Dim(D, "est.: assumed 2.5 in (no scale in S2; between the personnel heater's small exhaust and the "
                      "6V53T engine's 3.5-4 in exhaust); every other length follows from it", "+-40 %",
                   note="sets the scale; the model's 133 cm3 is about 1.2 kg in copper, the same order as the 2 kg wheel "
                        "bearing cover printed in 29 minutes in the same exercise"),
    "wall": Dim(0.1 * D, "S2, the chamfered outlet rim is about 0.1 of the diameter thick", "+-30 %"),
    "base_w": Dim(1.25 * D, "S2, the square base plate is about 1.25 diameters across", "+-15 %"),
    "base_t": Dim(0.1 * D, "S2, base plate edge about 0.1 diameter thick", "+-40 %"),
    "collar_d": Dim(1.1 * D, "S2, a raised collar round the pipe's foot, about 1.1 diameters", "+-10 %"),
    "collar_h": Dim(0.15 * D, "S2, collar height about 0.15 diameter", "+-40 %"),
    "rise": Dim(0.45 * D, "S2, the pipe rises straight about 0.45 diameter from the base's underside before turning",
                "+-40 %"),
    "bend_r": Dim(1.0 * D, "S2, bend radius about one diameter", "+-30 %"),
    "bend_a": Dim(60.0, "S2, the pipe turns about 60 deg from vertical", "+-15 deg", unit="deg"),
    "outlet_x": Dim(0.5 * D, "S2, the outlet is cut by a near-vertical plane about half a diameter from the base's "
                             "center: the mouth runs from the top of the elbow down almost to the collar", "+-25 %"),
}
v = lambda k: float(d[k].value)
ro, ri = D / 2, D / 2 - v("wall")
z1, rb, a = v("rise"), v("bend_r"), math.radians(v("bend_a"))
bw, bt = v("base_w"), v("base_t")

base = cq.Workplane("XY").rect(bw, bw).extrude(bt).edges("|Z").fillet(4.0)
collar = cq.Workplane("XY").circle(v("collar_d") / 2).extrude(bt + v("collar_h"))
x2, z2 = rb * (1 - math.cos(a)), z1 + rb * math.sin(a)
xm, zm = rb * (1 - math.cos(a / 2)), z1 + rb * math.sin(a / 2)
run = 0.7 * D
x3, z3 = x2 + run * math.cos(math.pi / 2 - a), z2 + run * math.sin(math.pi / 2 - a)
path = cq.Workplane("XZ").moveTo(0, 0).lineTo(0, z1).threePointArc((xm, zm), (x2, z2)).lineTo(x3, z3)
pipe = cq.Workplane("XY").circle(ro).extrude(1).union(
    cq.Workplane("XY").circle(ro).sweep(path, transition="round"))
body = base.union(collar).union(pipe)
xb, zb = x3 + 20 * math.sin(a), z3 + 20 * math.cos(a)  # bore runs on past the outlet cut along the axis
bpath = cq.Workplane("XZ").moveTo(0, -1).lineTo(0, z1).threePointArc((xm, zm), (x2, z2)).lineTo(xb, zb)
bore = cq.Workplane("XY").workplane(offset=-1).circle(ri).sweep(bpath, transition="round")
body = body.cut(bore)
zcut = bt + v("collar_h") + 1.0  # the mouth is cut above the collar; the base plate stays whole
body = body.cut(cq.Workplane("XY").box(400, 400, 400).translate((v("outlet_x") + 200, 0, zcut + 200)))

part = Part(
    slug="m113-exhaust-pipe-spee3d-australian-army-2021",
    name="M113 exhaust pipe (elbow on a square base flange), cold-spray printed in the field at Exercise Koolendong 2021",
    catalog_id="m113-exhaust-pipe-spee3d-australian-army-2021", material="CP copper",
    process="Cold spray AM (SPEE3D WarpSPEE3D), as sprayed (outlet rim chamfered)",
    grade="D",
    grade_reason="shape and proportions read from SPEE3D's photo of the as-sprayed part (S2): a square base plate, a "
                 "collar, a pipe rising and turning about 60 deg, and an obliquely cut outlet. Nothing of known size "
                 "is in the frame, so the 2.5 in pipe diameter is assumed (+-40 %) and every other length is a ratio "
                 "read from the photo. The alloy is not published; the dark oxidized surface speckled with pink is "
                 "the look of as-sprayed copper (as on the wheel bearing cover from the same exercise), so copper is "
                 "assumed.",
    sources=S, dims=d,
    plausible=["a round bore of uniform wall", "the outlet's notch and stepped top edge in S2 (left off)",
               "the base plate without bolt holes (S2 shows none; it may be machined later or be the print substrate)"],
    pins_down=["an elbow on a square base plate with a collar at the pipe's foot and an obliquely cut, chamfered "
               "outlet (S2)", "printed on the WarpSPEE3D at Bradshaw Field Training Area in 2021 (S2, S3)"],
    still_guessed=["absolute size (diameter assumed)", "the alloy (copper assumed from color)",
                   "bend angle and radius", "how it mounts (no bolt holes visible)"],
    min_wall=v("wall"), min_hole=2 * ri, section_axis="y", view=(1.2, -1.4, 0.9),
    role="Replacement exhaust pipe for the Australian Army's M113 armored personnel carriers, one of more than a dozen "
         "M113 parts the 1st Combat Service Support Battalion printed on a WarpSPEE3D moved 600 km into the "
         "Bradshaw Field Training Area for Exercise Koolendong 2021 (S1, S2). Which exhaust it belongs to (engine "
         "or personnel heater) and whether it was fitted are not reported.",
    method="""
1. S2 shows the as-sprayed part standing on a table, seen from above at about 45 deg: a square base plate, a collar
   round the pipe's foot, a pipe rising and turning about 60 deg on a radius of about one diameter, and an outlet
   cut obliquely with a machined chamfer round its rim.
2. Proportions in pipe diameters: base 1.25 square and 0.1 thick, collar 1.1 across and 0.15 tall, straight rise
   0.45, wall 0.1; the mouth is cut by a near-vertical plane half a diameter off the axis, so it runs from the
   elbow's top almost down to the collar, as in S2.
3. No scale: the diameter is assumed at 2.5 in (64 mm); at that size the part is about 1.2 kg in copper, the same
   order as the 2 kg cover printed in 29 minutes in the same exercise.
""",
    section_suggestion="the base plate, collar and pipe foot: an 11 mm slice about 79 x 79 mm (too wide for T3), so a 47 mm strip across it through the bore",
    print_note="""
At about 79 x 79 x 120 mm (with the assumed 64 mm pipe) the elbow does not fit FT-1's beds at full size; a 0.19x
copy fits the D40 plate. The useful full-size piece is a 47 mm strip across the base plate, collar and pipe foot (79 x 47
mm, 11 mm tall), showing the collar and the 6 mm wall. The real part is as-sprayed copper (assumed); an LPBF copy in
a copper alloy tests the geometry, not the process.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
