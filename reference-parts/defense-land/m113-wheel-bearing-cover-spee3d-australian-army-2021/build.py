"""M113 road-wheel bearing cover (hub cap), cold-spray printed by the Australian Army's 1st Combat Service Support
Battalion with SPEE3D's WarpSPEE3D during Exercise Koolendong 2021. Reconstruction for issue 575 from SPEE3D's photo
of the cover being bolted onto an M113 road-wheel hub (a hand, the cover's bolts and the wheel nuts for scale),
checked against the stated 2 kg. Run with the CadQuery env: python build.py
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
           "photo 'A 3D printed wheel bearing cover installed on the M113. Photo via SPEE3D.' (1536 x 1024 px): a hand "
           "holds the cover against the road-wheel hub while its four corner bolts are run in; shape, proportions and "
           "scale are read from it (the hand, the bolt heads, and the wheel nuts and hub of the 610 mm road wheel)"),
    Source("S3", "Australian Army succeeds in producing AM armoured vehicle parts in the field", "Metal AM", "2021-11",
           "https://www.metal-am.com/australian-army-succeeds-in-producing-am-armoured-vehicle-parts-in-the-field/",
           "copyrighted, cited only", "second account (exhaust pipe and the 2 kg wheel bearing cover, 29 minutes)"),
]
# Scale: in S2 the cover's outer face is seen at about 64 deg from its axis (its square bolt pattern spans 100 px
# across and 227 px up and down). At the cover the index finger's middle phalanx (about 18 mm) spans about 50 px and
# the bolt heads (about 16 mm across corners, read as 5/16-3/8 in bolts) about 32-40 px: about 0.40 mm/px (+-15 %).
# Cross-check: at that scale the wheel nuts read about 26 mm across flats and the hub about 160 mm across, which fit
# the 610 mm (24 in) road wheel whose rim runs off the top and bottom of the frame.
d = {
    "flange_w": Dim(130.0, "S2 photo, the flange spans about 328 px top to bottom at about 0.40 mm/px", "+-15 %",
                    note="sets the scale of the rest"),
    "corner_r": Dim(28.0, "S2, generously rounded flange corners (about 0.2 of the flange width)", "+-30 %"),
    "flange_t": Dim(8.0, "S2, the flange's side face shows about 17 px wide at about 64 deg obliquity", "+-40 %"),
    "bolt_sq": Dim(91.0, "S2, the bolts sit 227 px apart top to bottom (square pattern assumed)", "+-15 %"),
    "bolt_hole": Dim(10.0, "est.: clearance for the 5/16-3/8 in hex bolts seen in S2", "+-2 mm"),
    "boss_w": Dim(90.0, "S2, the as-sprayed raised boss spans about the bolt spacing, its corners clear of the bolt "
                        "heads", "+-15 %"),
    "boss_r": Dim(24.0, "S2, the boss corners are rounded clear of the bolts", "+-40 %"),
    "boss_h": Dim(14.0, "est.: the boss's side wall reads about 5-15 mm in S2; chosen so the mass check lands near "
                        "the stated 2 kg", "+-50 %"),
    "pocket_d": Dim(72.0, "est.: a round recess under the boss to clear the hub's bearing nut and spindle end (not "
                          "visible in S2)", "+-25 %"),
    "roof": Dim(8.0, "est.: wall left over the recess", "+-50 %"),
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
    grade_reason="shape and size read from SPEE3D's photo of the cover being bolted onto an M113 road-wheel hub (S2), "
                 "scaled from the hand and the cover's bolt heads (about 0.40 mm/px, +-15 %) and checked against the "
                 "wheel nuts and hub of the 610 mm road wheel. The alloy is not published: copper is assumed from the "
                 "pink-mauve as-sprayed boss and the dark, pink-speckled copper look of the exhaust pipe printed in "
                 "the same exercise; the stated 2 kg also needs a copper-density alloy (the model is about 1.5 kg in "
                 "copper; in aluminum it would be about 0.45 kg, a quarter of the stated mass). Aluminum bronze is "
                 "the other candidate.",
    sources=S, dims=d,
    plausible=["the round recess under the boss and its depth (the inside is not visible)", "the boss height",
               "edge breaks and the boss's top fillet"],
    pins_down=["a rounded-square flange with four corner bolts and a raised, rounded-square boss left as-sprayed "
               "while the flange is machined (S2)", "about 130 mm across, bolted to the end of the road-wheel hub "
               "inside the ring of wheel nuts (S2)", "2 kg, printed in 29 minutes (S1, S3)"],
    still_guessed=["the alloy (copper assumed)", "thicknesses (flange, boss, roof)", "bolt size and pattern "
                   "(square assumed from three visible bolts)", "any spigot or gasket groove on the seating face"],
    min_wall=v("roof"), min_hole=v("bolt_hole"), section_axis="y", view=(1.0, -1.2, 1.3),
    role="Cap over the outer end of an M113 road-wheel hub, keeping dirt and water out of the wheel bearing. The "
         "Australian Army reported it as often damaged by trees when the vehicle drives through bushland (S1). "
         "During Exercise Koolendong 2021 at the Bradshaw Field Training Area, the 1st Combat Service Support "
         "Battalion printed it on a WarpSPEE3D moved 600 km into the field (29 minutes, 2 kg), and SPEE3D's photo "
         "shows it being bolted onto an M113 road wheel (S2).",
    method="""
1. S2 shows the cover held against the hub while its four corner bolts are run in (the heads still stand off the
   flange). The cover's face is seen about 64 deg off its axis: its bolt pattern spans 100 px across and 227 px up
   and down.
2. Scale at the cover from the index finger (about 18 mm over 50 px) and the bolt heads (about 16 mm across corners
   over 32-40 px): about 0.40 mm/px. The wheel nuts (about 26 mm across flats) and the hub (about 160 mm) at that
   scale fit the 610 mm road wheel, whose rim runs off the frame.
3. Read at that scale: flange about 130 mm square with large corner radii, bolts on a 91 mm square, a raised boss
   about 90 mm square between them, flange about 8 mm thick.
4. The underside recess is assumed (a cap must clear the bearing nut); the boss height is set so the model lands
   near the stated 2 kg in copper (about 1.5 kg finished; cold spray prints carry a machining allowance).
""",
    section_suggestion="one flange corner with its bolt hole and the boss edge, about 65 x 47 mm, sliced to 11 mm, flat on the T3 plate",
    print_note="""
At about 130 x 130 x 22 mm the cover does not fit FT-1's beds at full size; a 0.36x copy fits the T3 plate lying
flat (its height then drops to about 8 mm). The useful full-size piece is a flange corner with its bolt hole, the
corner radius and the foot of the boss, about 65 x 47 mm and 11 mm tall, flat on the T3 plate. The real part is
cold-sprayed (copper assumed); an LPBF copy in a copper alloy (CuCrZr, GRCop) or AlSi10Mg tests the geometry, not
the process.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
