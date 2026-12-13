"""Relativity Space Terran 1: Stargate-printed aluminum propellant-tank barrel, a representative 600 mm-tall
section of the 2.3 m vehicle. Reconstruction for issue 430: grade D (diameter stated; wall, lands and section
height estimated). Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402


S = [
    Source("S1", "First 3D-printed rocket, created by Trojan engineers, soars into the upper atmosphere", "USC Viterbi",
           "2023-03", "https://viterbischool.usc.edu/news/2023/03/first-3d-printed-rocket-created-by-trojan-engineers-soars-into-the-upper-atmosphere/",
           "copyrighted, cited only", "launch of 22 March 2023 from LC-16; printed structure"),
    Source("S3", "Terran 1", "Wikipedia (citing Relativity Space)", "2026", "https://en.wikipedia.org/wiki/Terran_1",
           "CC BY-SA (text, cited)", "35.2 m tall, 2.3 m (7 ft 7 in) diameter, both stages 2.3 m; primary and secondary "
           "structures welded from aluminum alloy on Stargate; 90 % of the mass printed"),
    Source("S4", "The world's largest 3D metal printer is churning out rockets", "IEEE Spectrum", "2019",
           "https://spectrum.ieee.org/aerospace/space-flight/the-worlds-largest-3d-metal-printer-is-churning-out-rockets",
           "copyrighted, cited only", "Stargate: three robot arms, one with the wire print head and two with finishing "
           "tools; wire melted typically by a laser; 2 m and 3 m propellant tanks"),
    Source("S5", "NASA Spinoff: Relativity Space", "NASA", "2024-01-29", "https://spinoff.nasa.gov/node/11488",
           "US-gov text", "Terran 1 85 % printed by mass, including its body and engines"),
]
d = {
    "od": Dim(2300.0, "S3: vehicle and both stages 2.3 m (7 ft 7 in) in diameter", "+-10 (rounded in S3)"),
    "section_h": Dim(600.0, "est.: a representative barrel section, not a print segment from the sources", "n/a"),
    "wall": Dim(5.0, "est.: plausible final wall of a printed and machined aluminum tank at this diameter; not "
                     "published", "3-8"),
    "land_t": Dim(12.0, "est.: thickened weld/joint land at each end of the section", "+-5"),
    "land_h": Dim(30.0, "est.", "+-10"),
    "taper_h": Dim(20.0, "est.: taper from land to wall", "+-10"),
}
R = d["od"].value / 2
t, tl = d["wall"].value, d["land_t"].value
H, hl, ht = d["section_h"].value, d["land_h"].value, d["taper_h"].value
prof = [(R - tl, 0), (R, 0), (R, H), (R - tl, H), (R - tl, H - hl), (R - t, H - hl - ht), (R - t, hl + ht),
        (R - tl, hl)]
ring = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))

part = Part(
    slug="relativity-terran-1-stargate-structure",
    name="Relativity Space Terran 1: Stargate-printed aluminum tank barrel (representative 600 mm section of the 2.3 m vehicle)",
    catalog_id="relativity-terran-1-stargate-structure",
    material="Al alloy (Relativity custom wire)",
    process="DED-wire (Stargate; heat source typically a laser per S4)",
    grade="D",
    grade_reason="the 2.3 m diameter is stated (S3); the wall, the end lands and the section height are estimates, "
                 "and any integral stiffening (isogrid, rings) is unknown, so this is an envelope of a barrel section.",
    sources=S,
    dims=d,
    plausible=["5 mm wall (no thickness is published)", "12 mm joint lands with tapers at each end", "a plain "
               "unstiffened barrel: whether Terran 1's printed tanks had integral ribs or grids is not stated in the "
               "sources read"],
    pins_down=["outside diameter 2.3 m for both stages (S3)", "printed from aluminum alloy wire on Stargate, three "
               "robot arms with one print head and two finishing tools (S3, S4)", "85-90 % of the vehicle printed by "
               "mass (S3, S5)"],
    still_guessed=["wall thickness and any stiffening", "the split into printed segments and their joints",
                   "the alloy (Relativity's own aluminum wire)"],
    min_wall=t,
    min_hole=None,
    section_axis="y",
    view=(1.0, -1.2, 0.9),
    role="Terran 1 was Relativity Space's 35 m, 2.3 m-diameter two-stage launcher whose tanks and primary structure "
         "were printed in aluminum alloy on the Stargate wire-fed DED printer (85-90 % of the vehicle by mass). It "
         "flew once, on 22 March 2023 from LC-16; the first stage worked and the second stage failed to reach orbit "
         "(S1, S3).",
    method="""
1. The vehicle's 2.3 m diameter is stated (S3). A 600 mm-tall section of the tank barrel is drawn as a
   representative piece.
2. The 5 mm wall and the 12 mm joint lands are estimates; nothing about the printed wall's thickness or stiffening
   is published in the sources read.
""",
    section_suggestion="a 100 x 10 mm strip of the wall, 47 mm tall (cut across the joint land), on the T3 plate",
    print_note="""
The section is 2.3 m across; FT-1 can only take wall coupons: a full-thickness strip across a joint land (5 to 12 mm
thick, 100 mm long, 11 mm tall) on the T3 plate, in an aluminum alloy such as AlSi10Mg as a stand-in for
Relativity's wire alloy.
""",
)

if __name__ == "__main__":
    finish(part, ring, HERE, tol=0.5, angtol=0.3)
