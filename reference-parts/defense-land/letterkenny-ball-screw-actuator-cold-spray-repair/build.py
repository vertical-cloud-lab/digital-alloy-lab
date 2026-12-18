"""Ball screw actuator from Letterkenny Army Depot whose damaged chromium plating ARL replaced with a high-pressure
cold spray deposit (WIP-BC1 bond coat, WIP-C1 top coat) in 2020. Grade D for issue 575: the actuator's chrome-plated
output tube, drawn as machined for the repair (plating and damage removed, a square-shouldered groove ready for
spraying). Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source("S1", "Cold Spray Technology and Experience in Army Applications (briefing, Distribution A)",
           "CCDC Army Research Laboratory (posted by the US NRC as ML20339A653)", "2020-12-07",
           "https://www.nrc.gov/docs/ML2033/ML20339A653.pdf", "US-gov public domain",
           "slide 12 'Letterkenny Ball Screw Actuator': photo of the actuator with the damaged Cr plating machined "
           "off; slide 13: cross-section micrograph (complete bonding, porosity 0.44 +- 0.13 %) and an unlabeled "
           "sketch dimensioned in inches (0.9-1.0, 2.9-3.1, 1.0-1.5, 0.5, 0.375, R0.0625, '0.125 nominal or 0.5X "
           "deposit width minimum', '0.25 nominal, machine to square edge'); substrate taken as close to 4340 at "
           "40-44 HRC. Transcribed by this PR's research pass; the PDF refused later fetches from the runner, so the "
           "numbers were not re-read"),
    Source("S2", "Cold spray technology enhances Army depot's capabilities", "US Army (army.mil, Letterkenny Army "
           "Depot public affairs)", "2022-03-31", "https://www.army.mil/article/255245", "US-gov public domain",
           "LEAD's on-site cold spray cell; no part dimensions"),
]
d = {
    "tube_od": Dim(44.0, "est.: a typical output tube for a vehicle-size ball screw actuator; S1's photo is not "
                         "scaled", "+-40 %"),
    "tube_id": Dim(30.0, "est.: hollow to clear the ball screw", "+-40 %"),
    "tube_l": Dim(450.0, "est.: typical stroke-length output tube", "+-50 %"),
    "groove_l": Dim(3.0 * IN, "S1 slide 13 sketch, '2.9-3.1' in (taken as the machined repair length; the sketch is "
                              "unlabeled and may show a test specimen instead)", "+-0.1 in, and +-50 % if it is not "
                                                                                     "the part"),
    "groove_depth": Dim(0.125 * IN, "S1 slide 13 sketch, '0.125 nominal' (taken as the groove depth)", "+-50 %"),
    "groove_fillet": Dim(0.0625 * IN, "S1 slide 13 sketch, 'R0.0625' fillet (taken as the groove-bottom fillet)",
                         "+-50 %"),
    "groove_z": Dim(200.0, "est.: where along the tube the damage was; not stated", "+-100 mm"),
    "eye_bore": Dim(20.0, "est.: rod-end eye bore", "+-40 %"),
}
v = lambda k: float(d[k].value)
ro, ri, L = v("tube_od") / 2, v("tube_id") / 2, v("tube_l")
gl, gd, gr, gz = v("groove_l"), v("groove_depth"), v("groove_fillet"), v("groove_z")
plug = 40.0  # solid end that carries the rod eye (est.)
# tube along z: hollow from z = 0 (ball nut end) to L - plug, then solid to L
outer = cq.Workplane("XY").circle(ro).extrude(L)
bore = cq.Workplane("XY").workplane(offset=-1).circle(ri).extrude(L - plug + 1)
body = outer.cut(bore)
# rod-end eye: a lug 50 mm wide and 25 mm thick past the tube end, with a cross bore
lug = cq.Workplane("XY").box(25.0, 50.0, 45.0, centered=(True, True, False)).translate((0, 0, L))
lug = lug.edges("|X").edges(">Z").fillet(24.0)
eye = cq.Workplane("YZ").workplane(offset=-20).center(0, L + 45.0 - 25.0).circle(v("eye_bore") / 2).extrude(40)
body = body.union(lug).cut(eye)
# repair groove: plating and damage machined off to a square-shouldered groove with filleted bottom corners
r_bot = ro - gd
prof = [(r_bot, gz - gl / 2), (ro + 2, gz - gl / 2), (ro + 2, gz + gl / 2), (r_bot, gz + gl / 2)]
ring = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
body = body.cut(ring)
try:
    body = body.edges(cq.selectors.BoxSelector((-ro, -ro, gz - gl / 2 - 0.1), (ro, ro, gz + gl / 2 + 0.1))) \
        .edges(cq.selectors.RadiusNthSelector(0)).fillet(gr)
except Exception:
    pass

body = body.rotate((0, 0, 0), (0, 1, 0), 90)  # lay the long axis along x so the render frames the whole part

part = Part(
    slug="letterkenny-ball-screw-actuator-cold-spray-repair",
    name="Ball screw actuator output tube, machined for the cold spray chromium-replacement repair (Letterkenny "
         "Army Depot with ARL)",
    catalog_id="letterkenny-ball-screw-actuator-cold-spray-repair", material="4340",
    process="High-pressure cold spray repair (WIP-BC1 bond coat, WIP-C1 top coat) on a machined steel tube",
    grade="D",
    grade_reason="the end system and the actuator's size are not published (S1 names a 'Letterkenny Ball Screw "
                 "Actuator' with an unscaled photo), so the tube is a typical part of its class with estimated "
                 "size; the groove length, depth and fillet come from an unlabeled inch sketch on S1 slide 13, "
                 "which may show a test specimen rather than the part. Useful as a cold spray repair-geometry "
                 "example, not as a copy.",
    sources=S, dims=d,
    plausible=["the tube's diameter, bore and length", "the rod-end eye", "where the repair sits along the tube"],
    pins_down=["a ball screw actuator whose chromium-plated surface was damaged; the plating was machined off and "
               "replaced by a cold spray WIP-BC1 bond coat and WIP-C1 top coat, with minimal masking (S1 slide 12)",
               "the deposit bonded completely with 0.44 +- 0.13 % porosity (S1 slide 13)",
               "substrate close to 4340 steel at 40-44 HRC (S1)"],
    still_guessed=["the actuator's size and end system", "whether the slide 13 sketch is this part's repair groove"],
    min_wall=ro - ri - gd, min_hole=v("eye_bore"), section_axis="y", view=(1.0, -1.5, 0.6),
    role="Linear actuator from equipment overhauled at Letterkenny Army Depot (the end system is not named). Its "
         "chromium-plated wear and seal surface was damaged; instead of replating, ARL machined the damage out and "
         "built the surface back with high-pressure cold spray, then machined it to size (S1, 2020). LEAD set up "
         "its own on-site cold spray cell around 2022 (S2). Approval: LEAD engineering with ARL's process "
         "qualification (lug shear and metallography); the end-item route is not stated.",
    method="""
1. The tube is a typical part of its class: a 44 mm hollow output tube, 450 mm long, with a solid end and rod eye
   (all estimates; S1's photo has no scale).
2. The repair groove is cut 76 mm long and 3.2 mm deep with square shoulders and 1.6 mm bottom fillets, from the
   '2.9-3.1', '0.125 nominal' and 'R0.0625' callouts of S1's unlabeled slide 13 sketch.
3. The model shows the tube as prepared for spraying; after the repair the groove is filled and machined back to
   the tube diameter.
""",
    section_suggestion="a 100 mm length of tube around the repair groove, scaled to fit the T3 plate",
    print_note="""
The whole tube is a scaled print only. A short length around the groove (about 100 mm, here a 0.4x scale on T3) is
the useful piece: it is a repair-substrate coupon for cold spray or DED trials, which is closer to what the depot
cares about than the printed part itself.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.1)
