"""KAERI divertor cooling mock-ups printed by directed energy deposition in aluminum bronze: an "enhanced" mock-up with
printed tubes integral with the block and an "optimized" one with a printed swirl tape in its tube, tested on KAERI's
KoHLT-EB electron-beam facility up to 6.5 MW/m2 over a 98 x 35 mm heated area (S1, S2). Modeled: the enhanced
mock-up. Grade B: S2 fig. 3 dimensions it (a 100 x 36 x 18 mm block, two 8/6 mm tubes 18 mm apart, 30 mm tapers into
the block, tube legs of 200 and 150 mm); only the tapers' end shape is scaled from its end view. Run with the
CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Manufacturing and High Heat Load Testing of 3D Printed Divertor Mockups for Nuclear Fusion Reactor "
           "(KNS Spring Meeting 2018)", "Korea Atomic Energy Research Institute (KAERI)", "2018-05",
           "https://kns.org/files/pre_paper/39/18S-367%EA%B9%80%EC%84%9D%EA%B6%8C.pdf", "copyrighted, cited only",
           "DED-printed Al-bronze mock-ups; fig. 3 enhanced mock-up photos (two tubes each end); fig. 4 optimized mock-up "
           "with a swirl tape (CAD cut-away); KoHLT-EB: 485 C at 5 MW/m2"),
    Source("S2", "Fabrication and Qualification Testing of Plasma Facing Components for the Nuclear Fusion Research "
           "(KNS Autumn Meeting 2018)", "Korea Atomic Energy Research Institute (KAERI)", "2018-10",
           "https://kns.org/files/pre_paper/40/18A-383%EA%B9%80%EC%84%9D%EA%B6%8C.pdf", "copyrighted, cited only",
           "fig. 3 dimensioned drawings of the reference and enhanced/optimized mock-ups; table 1: 98 x 35 mm target area, "
           "water 0.22 kg/s at 8.5 bar; enhanced and optimized mock-ups to 6.5 MW/m2"),
]
d = {
    "block_l": Dim(100.0, "S2 fig. 3: 100 mm block", "+-0"),
    "block_w": Dim(36.0, "S2 fig. 3: 36 mm wide (the heated face, 98 x 35 mm target area in table 1)", "+-0"),
    "block_h": Dim(18.0, "S2 fig. 3: 18 mm tall (reference drawing and the enhanced mock-up's end view)", "+-0"),
    "tube_od": Dim(8.0, "S2 fig. 3: 8 mm tube", "+-0"),
    "tube_id": Dim(6.0, "S2 fig. 3: 6 mm bore", "+-0"),
    "tube_pitch": Dim(18.0, "S2 fig. 3: tubes 18 mm apart, at mid-height in the end view", "+-0"),
    "taper_l": Dim(30.0, "S2 fig. 3: 30 mm tapered transition from each tube into the block", "+-0"),
    "taper_w": Dim(12.0, "S2 fig. 3 end view, scaled against the 36 mm width: the taper meets the block 12 mm wide",
                   "+-1.5"),
    "taper_h": Dim(7.0, "S2 fig. 3 end view, scaled: and 7 mm tall", "+-1.5"),
    "leg_long": Dim(200.0, "S2 fig. 3: one leg of each tube 200 mm from the block (taper included)", "+-0"),
    "leg_short": Dim(150.0, "S2 fig. 3: the other leg 150 mm; the two tubes are staggered", "+-0"),
}
v = {k: x.value for k, x in d.items()}
L, W, H = v["block_l"], v["block_w"], v["block_h"]
ro, ri, tl, tw, th = v["tube_od"] / 2, v["tube_id"] / 2, v["taper_l"], v["taper_w"], v["taper_h"]
zc = H / 2
body = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))
bores = []
for k, sy in enumerate((1, -1)):
    y = sy * v["tube_pitch"] / 2
    left, right = (v["leg_long"], v["leg_short"]) if k == 0 else (v["leg_short"], v["leg_long"])
    for side, leg in ((-1, left), (1, right)):
        x_face = side * L / 2
        x_tip = side * (L / 2 + tl)
        # taper: a loft from the 8 mm tube to a 12 x 7 mm oval on the block face
        taper = (cq.Workplane("YZ").workplane(offset=min(x_face, x_tip))
                 .center(y, zc))
        if side < 0:
            taper = taper.circle(ro).workplane(offset=tl).ellipse(tw / 2, th / 2).loft()
        else:
            taper = taper.ellipse(tw / 2, th / 2).workplane(offset=tl).circle(ro).loft()
        body = body.union(taper)
        x_end = side * (L / 2 + leg)
        x0 = x_end if side < 0 else x_tip - 0.1  # overlap the taper by 0.1 mm, end flush at the leg length
        body = body.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(ro, abs(x_end - x_tip) + 0.1,
                                                                         cq.Vector(x0, y, zc), cq.Vector(1, 0, 0))))
    x_l, x_r = -L / 2 - left, L / 2 + right
    bores.append(cq.Solid.makeCylinder(ri, x_r - x_l + 2, cq.Vector(x_l - 1, y, zc), cq.Vector(1, 0, 0)))
body = body.cut(cq.Workplane("XY").add(bores[0].fuse(bores[1])))
assert body.val().isValid() and len(body.solids().vals()) == 1, "single valid solid"

part = Part(
    slug="kaeri-ded-al-bronze-divertor-cooling-mockups",
    name="KAERI DED aluminum-bronze divertor cooling mock-up (enhanced: integral printed tubes), KoHLT-EB tested",
    catalog_id="kaeri-ded-al-bronze-divertor-cooling-mockups", material="aluminum bronze", process="DED", grade="B",
    grade_reason="S2 fig. 3 dimensions the block, tubes, tube spacing, tapers and tube legs; only the shape where each "
                 "taper meets the block is scaled from its end view.",
    sources=S, dims=d,
    plausible=["the tapers' 12 x 7 mm oval ends (scaled)", "a straight 6 mm bore through the block"],
    pins_down=["DED-printed aluminum bronze, tubes printed integral with the block (S1)",
               "100 x 36 x 18 mm block; 8/6 mm tubes 18 mm apart at mid-height; 30 mm tapers; legs of 200 and 150 mm, "
               "staggered (S2 fig. 3)",
               "heated area 98 x 35 mm; water 0.22 kg/s at 8.5 bar; tested to 6.5 MW/m2 in KoHLT-EB (S1, S2)"],
    still_guessed=["the bore's shape inside the block", "the swirl tape of the optimized mock-up (not modeled)"],
    min_wall=ro - ri, min_hole=2 * ri, section_axis="y", section_at=v["tube_pitch"] / 2,
    method="The drawing in S2 fig. 3: a 100 x 36 x 18 mm block heated on its 100 x 36 mm face, with two 8 mm tubes "
           "(6 mm bore) 18 mm apart at mid-height. Each tube flares over 30 mm into a 12 x 7 mm oval on the block face "
           "(scaled from the end view) and runs 200 mm out on one side and 150 mm on the other, staggered so the "
           "fittings clear each other. The 6 mm bore runs straight through.",
    print_note="The block alone is 100 x 36 x 18 mm. Print its top 11 mm full size, face up, on T3: the heated face "
               "and both bores, which the cut opens along their lower edge. FT-1's powders don't include aluminum "
               "bronze, so this checks the geometry only.",
    section_suggestion="the top 11 mm of the 100 x 36 mm block, with both bores",
    role="Thermo-hydraulic mock-up for a water-cooled divertor target, printed by DED in aluminum bronze.",
    view=(1.0, -1.6, 1.0),
)
finish(part, body, HERE)
