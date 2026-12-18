"""M113 road-wheel bearing cover (hub cap), cold-spray printed by the Australian Army's 1st Combat Service Support
Battalion with SPEE3D's WarpSPEE3D during Exercise Koolendong 2021. Reconstruction for issue 575 from SPEE3D's two
photos of the cover being bolted onto an M113 road-wheel hub (the 610 mm road wheel, a hand and the cover's bolts for
scale). Run with the CadQuery env: python build.py
"""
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
           "copyrighted, cited only",
           "'One of the parts created was a wheel bearing cover, which is often damaged by trees when driven through "
           "bushland'; 'The two-kilogram component was printed in just 29 minutes'"),
    Source("S2", "Australian Army pushes SPEE3D 3D printer to the limit with latest field test", "3D Printing Industry",
           "2021-11-01",
           "https://3dprintingindustry.com/news/australian-army-pushes-spee3d-3d-printer-to-the-limit-with-latest-field-test-198827/",
           "copyrighted, cited only (photo kept out of the repo)",
           "close-up photo 'A 3D printed wheel bearing cover installed on the M113. Photo via SPEE3D.' (1536 x 1024 "
           "px): a hand holds the cover against the road-wheel hub while its four corner bolts are run in; shape and "
           "proportions are read from it"),
    Source("S3", "Australian Army succeeds in producing AM armoured vehicle parts in the field", "Metal AM", "2021-11",
           "https://www.metal-am.com/australian-army-succeeds-in-producing-am-armoured-vehicle-parts-in-the-field/",
           "copyrighted, cited only", "second account (exhaust pipe and the 2 kg wheel bearing cover, 29 minutes)"),
    Source("S4", "Australian Army trial proves metal armored vehicle parts can be 3D printed and certified in the field "
                 "(media release and photos)", "SPEE3D", "2021-11-01",
           "https://www.spee3d.com/australian-army-trial-proves-metal-armored-vehicle-parts-can-be-3d-printed-and-certified-in-the-field/",
           "copyrighted, cited only (photo kept out of the repo)",
           "'The two-kilogram wheel bearing cover was printed in just 29 minutes'; parts were printed, heat treated, "
           "machined, tested and validated in the field; wide photo (1920 x 1280 px) of a soldier fitting the cover "
           "with the whole 610 mm road wheel in view, used for scale"),
]
# Scale. S4's wide photo shows the whole road wheel (24 in / 610 mm tire, about 780 px across, so about 0.74 mm/px at
# the cover once it is allowed to stand a little proud of the tire face): the flange's sides span 110-127 px, about
# 87 mm. S2's close-up gives about 130 mm from the index finger (about 18 mm over 43 px) and the bolt heads at the
# cover, but its strong perspective makes that the weaker reading. The two disagree; 110 mm is taken between them
# (+-20 %), and every other length is a ratio read from S2 (flange 315 px, bolt pattern 227 px, boss 217 px).
d = {
    "flange_w": Dim(110.0, "S4 wide photo against the 610 mm road wheel gives about 87 mm; S2 close-up (finger, bolt "
                           "heads) about 130 mm; taken between them", "+-20 %", note="sets the scale of the rest"),
    "corner_r": Dim(22.0, "S2, generously rounded flange corners (about 0.2 of the flange width)", "+-30 %"),
    "flange_t": Dim(7.0, "S2, the flange's side face shows about 17 px wide at about 64 deg obliquity", "+-40 %"),
    "bolt_sq": Dim(78.0, "S2, the bolts sit 227 px apart over a 315 px flange (0.72; square pattern assumed)",
                   "+-20 %"),
    "bolt_hole": Dim(8.5, "est.: clearance for the 1/4-5/16 in hex bolts seen in S2 (heads about 11-14 mm across "
                          "corners at this scale)", "+-2 mm"),
    "boss_w": Dim(76.0, "S2, the as-sprayed raised boss spans about 0.69 of the flange, its corners clear of the bolt "
                        "heads", "+-20 %"),
    "boss_r": Dim(20.0, "S2, the boss corners are rounded clear of the bolts", "+-40 %"),
    "boss_h": Dim(14.0, "S2, the boss's lit side wall reads about 13-19 mm at this scale", "+-40 %"),
    "pocket_d": Dim(58.0, "est.: a round recess under the boss to clear the hub's bearing nut and spindle end (not "
                          "visible)", "+-25 %"),
    "roof": Dim(7.0, "est.: wall left over the recess", "+-50 %"),
}
v = lambda k: float(d[k].value)
W, t, hb = v("flange_w"), v("flange_t"), v("boss_h")

# x, y in the flange plane, z outward along the hub axis; the flange seats on the hub's end face at z = 0
body = cq.Workplane("XY").rect(W, W).extrude(t).edges("|Z").fillet(v("corner_r"))
boss = (cq.Workplane("XY").workplane(offset=t).rect(v("boss_w"), v("boss_w")).extrude(hb)
        .edges("|Z").fillet(v("boss_r")))
try:
    boss = boss.faces(">Z").edges().fillet(4.0)
except Exception:
    pass
body = body.union(boss)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("pocket_d") / 2).extrude(1 + t + hb - v("roof")))
p = v("bolt_sq") / 2
for sx in (-1, 1):
    for sy in (-1, 1):
        body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(sx * p, sy * p)
                        .circle(v("bolt_hole") / 2).extrude(t + 2))
try:
    body = body.faces("<Z").edges("not %CIRCLE").chamfer(0.8)
except Exception:
    pass

part = Part(
    slug="m113-wheel-bearing-cover-spee3d-australian-army-2021",
    name="M113 road-wheel bearing cover (hub cap), cold-spray printed in the field at Exercise Koolendong 2021",
    catalog_id="m113-wheel-bearing-cover-spee3d-australian-army-2021", material="CP copper",
    process="Cold spray AM (SPEE3D WarpSPEE3D), flange machined",
    grade="C",
    grade_reason="shape read from SPEE3D's close-up of the cover being bolted onto an M113 road-wheel hub (S2) and "
                 "sized from SPEE3D's wide photo of the same fitting with the whole 610 mm road wheel in view (S4). "
                 "The two photos disagree on size (about 87 mm from the wheel, about 130 mm from the finger and bolt "
                 "heads in the close-up), so the 110 mm flange carries +-20 %. The alloy is not published: copper is "
                 "assumed from the pink-mauve as-sprayed boss and the dark, pink-speckled look of the exhaust pipe "
                 "printed in the same exercise; the stated 2 kg (as printed, 29 minutes at up to 100 g/min) also "
                 "points to a copper-density alloy, since the finished model is about 1.1 kg in copper but only 0.3 "
                 "kg in aluminum. Aluminum bronze is the other candidate.",
    sources=S, dims=d,
    plausible=["the round recess under the boss and its depth (the inside is not visible)", "the boss height",
               "edge breaks and the boss's top fillet"],
    pins_down=["a rounded-square flange with four corner bolts and a raised, rounded-square boss left as-sprayed "
               "while the flange is machined (S2)", "about 90-130 mm across, bolted to the end of the road-wheel hub "
               "inside the ring of wheel nuts, beside the hub's plug (S2, S4)", "2 kg, printed in 29 minutes (S1, S3, "
               "S4)", "printed, heat treated, machined, tested and validated in the field (S4)"],
    still_guessed=["the alloy (copper assumed)", "thicknesses (flange, boss, roof)", "bolt size and pattern "
                   "(square assumed from three visible bolts)", "any spigot or gasket groove on the seating face"],
    min_wall=v("roof"), min_hole=v("bolt_hole"), section_axis="y", view=(1.0, -1.2, 1.3),
    role="Cap over the outer end of an M113 road-wheel hub, keeping dirt and water out of the wheel bearing. The "
         "Australian Army reported it as often damaged by trees when the vehicle drives through bushland (S1). "
         "During Exercise Koolendong 2021 at the Bradshaw Field Training Area, the 1st Combat Service Support "
         "Battalion printed it on a WarpSPEE3D moved 600 km into the field (29 minutes, 2 kg), and SPEE3D's photos "
         "show it being bolted onto an M113 road wheel (S2, S4).",
    method="""
1. S2 shows the cover held against the hub while its four corner bolts are run in (the heads still stand off the
   flange). Read there as ratios of the flange (315 px): bolt pattern 0.72, raised boss 0.69, corner radius about 0.2.
2. Size: in S4 the whole road wheel is in view (610 mm tire, about 780 px across); the flange's sides span 110-127 px,
   about 87 mm at the cover. S2's index finger (about 18 mm over 43 px) and bolt heads give about 130 mm, but with
   strong perspective. A 110 mm flange is drawn (+-20 %): bolts on a 78 mm square, a 76 mm boss 14 mm tall, a 7 mm
   flange.
3. The underside recess is assumed (a cap must clear the bearing nut). The finished model is about 1.1 kg in copper;
   the stated 2 kg is read as the as-printed mass, with the cold-spray machining allowance still on.
""",
    section_suggestion="one flange corner with its bolt hole and the boss edge, about 55 x 47 mm, sliced to 11 mm, flat on the T3 plate",
    print_note="""
At about 110 x 110 x 21 mm the cover does not fit FT-1's beds at full size; a 0.43x copy fits the T3 plate lying
flat. The useful full-size piece is a flange corner with its bolt hole, the corner radius and the foot of the boss,
about 55 x 47 mm and 11 mm tall, flat on the T3 plate. The real part is cold-sprayed (copper assumed); an LPBF copy
in a copper alloy (CuCrZr, GRCop) or AlSi10Mg tests the geometry, not the process.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
