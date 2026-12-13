"""Fleet Space Technologies Alpha satellite RF patch antenna: LPBF AlSi10Mg / Al6061-RAM2 on a 3D Systems DMP Flex 350,
55 per build, up to 64 per satellite (2022). Redrawn for issue 430 from 3D Systems' photo of one antenna's face (a
stepped square cavity with a center feed hole) and Fleet Space's photo of the Alpha mock-up (an 8 x 8 panel of the same
tiles, with two people beside it for a rough scale). Grade D: no dimension or band is published.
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
    Source("S1", "3D Systems and Fleet Space partner to 3D print patch antennas for satellites", "3D Printing Industry",
           "2022-07-22",
           "https://3dprintingindustry.com/news/3d-systems-and-fleet-space-partner-to-3d-print-patch-antennas-for-satellites-212708/",
           "copyrighted, cited only (photos used for proportions, copies in the private cache)",
           "alloys, DMP Flex 350, 55 per build, up to 64 per satellite; geometry only possible by AM; 3D Systems' "
           "photo of one antenna's face (stepped square cavity, center hole) and Fleet Space's photo of the Alpha "
           "mock-up (8 x 8 panel of these tiles, two people beside it)"),
    Source("S2", "Constellation of world's first fully 3D printed smallsats to be developed and launched by Fleet Space", "SatNews",
           "2021-12-03",
           "https://satnews.com/2021/12/03/constellation-of-worlds-first-fully-3d-printed-smallsats-to-be-developed-launched-by-fleet-space/",
           "copyrighted, cited only", "Alpha program context"),
]
W = 50.0
PXW = 648.0  # S1 3D Systems photo (1536 px version): the face is about 648 px across
d = {
    "side": Dim(W, "est.: S1 mock-up photo, 8 x 8 tiles on a panel about 230 px across, scaled by the man beside it "
                "(head about 85 px for 15 cm, shoulders 255 px for 46 cm: about 1.8 mm/px), so about 52 mm a tile; "
                "also fits 55 per build standing on edge, 11 x 5 on the 275 mm plate", "+-10 mm"),
    "aperture": Dim(round(616 / PXW * W, 1), "S1 3D Systems photo: cavity opening 616 px of the 648 px face (ratio), "
                    "scaled to the estimated side", "+-3 %"),
    "tier2": Dim(round(395 / PXW * W, 1), "S1 3D Systems photo: second square 395 px (ratio)", "+-3 %"),
    "tier3": Dim(round(260 / PXW * W, 1), "S1 3D Systems photo: third square 260 px (ratio)", "+-3 %"),
    "tier4": Dim(round(128 / PXW * W, 1), "S1 3D Systems photo: innermost square 128 px (ratio)", "+-5 %"),
    "feed_hole": Dim(round(23 / PXW * W, 1), "S1 3D Systems photo: center hole 23 px (ratio); probe feed from the back",
                     "+-0.4 mm"),
    "walls": Dim(3.2, "S1 3D Systems photo: steep (layer-striated) strip of the outer tier, 33 px on the left side and "
                 "50 px on the top side (the tilt of the camera), mean 41 px; inner tiers 20, 13 and 23 px", "+-30 %"),
    "wall_angle": Dim(60.0, "est.: steep walls drawn at 60 deg from the face; sets the depth, which the photo does not "
                      "show", "+-15", unit="deg"),
    "floor": Dim(2.0, "est.: floor under the innermost recess", "+-1 mm"),
}
A = [d["aperture"].value, d["tier2"].value, d["tier3"].value, d["tier4"].value]
WALLS = [41 / PXW * W, 20 / PXW * W, 13 / PXW * W, 23 / PXW * W]  # plan widths of each tier's steep wall (photo ratios)
tan_w = math.tan(math.radians(d["wall_angle"].value))
depth = sum(a * tan_w for a in WALLS)
T = round(depth + d["floor"].value, 2)
body = cq.Workplane("XY").box(W, W, T, centered=(True, True, False))
z = T
tool = cq.Workplane("XY").rect(A[0], A[0]).extrude(0.5).translate((0, 0, T - 0.01))
for q, a in zip(A, WALLS):
    h = a * tan_w
    tier = (cq.Workplane("XY").workplane(offset=z - h).rect(q - 2 * a, q - 2 * a)
            .workplane(offset=h + 0.01).rect(q, q).loft())
    tool = tool.union(tier)
    z -= h
body = body.cut(tool)
body = body.cut(cq.Workplane("XY").circle(d["feed_hole"].value / 2).extrude(z + 1).translate((0, 0, -0.5)))

part = Part(
    slug="fleet-space-alpha-printed-patch-antenna",
    name="Fleet Space Alpha satellite RF patch antenna (LPBF AlSi10Mg / Al6061-RAM2, DMP Flex 350, 2022)",
    catalog_id="fleet-space-alpha-printed-patch-antenna",
    material="AlSi10Mg",
    process="LPBF",
    grade="D",
    grade_reason="The face (a square tile with a four-tier stepped cavity and a center feed hole) and its proportions "
                 "come from 3D Systems' photo, and the 8 x 8 panel from Fleet's mock-up photo (S1); the size is scaled "
                 "from a person beside the mock-up (about +-20 %) and the cavity depth from an assumed wall angle, so "
                 "the absolute size is still an estimate. No dimension or band is published.",
    sources=S,
    dims=d,
    plausible=["the size (about 50 mm square, from a person in the mock-up photo)",
               "the cavity depth (steep walls drawn at 60 deg; one top-down photo cannot show depth)",
               "a recessed cavity rather than a raised pyramid (read from the parallax of the walls in the photo)",
               "the back face (not shown; drawn flat)", "operating band (not published)"],
    pins_down=["printed in AlSi10Mg or Al6061-RAM2 on a DMP Flex 350, 55 per build, up to 64 per satellite (S1)",
               "the face: square tile, narrow rim, four nested square tiers with a center feed hole (S1 3D Systems "
               "photo, proportions within a few percent)", "an 8 x 8 panel of these tiles on the Alpha mock-up (S1)",
               "a geometry that only AM can make (S1)"],
    still_guessed=["absolute size and depth", "band", "back face, connector and mounting"],
    min_wall=(W - A[0]) / 2, min_hole=d["feed_hole"].value,
    section_axis="x", view=(1.0, -1.2, 1.1),
    role="One of up to 64 printed aluminum patch antennas in the communication array of each Fleet Space Alpha smallsat, "
         "the company's planned IoT constellation. 3D Systems developed the print processes for AlSi10Mg and Al6061-RAM2 on "
         "a DMP Flex 350, printing 55 antennas per build, and took the design to small-batch production in three weeks (S1).",
    method=f"""
1. S1 carries 3D Systems' photo of one antenna's face: a square tile with a narrow rim and a cavity of four nested
   square tiers, each a steep wall and a flat tread, with a small hole at the center. Ratios to the 648 px face:
   opening 0.95, tiers 0.61, 0.40 and 0.20, hole 0.035. The far walls look wider than the near ones, so the tiers step
   down into the face (a recess), not up.
2. Fleet's photo of the Alpha mock-up (also on S1's page) shows 64 such tiles in an 8 x 8 panel. The man beside it
   gives about 1.8 mm/px (head and shoulders), so the panel is about 0.42 m and a tile about 52 mm; drawn at 50 mm
   (est.). Standing on edge, 11 x 5 of them fill the 275 mm DMP Flex 350 plate, matching S1's 55 per build.
3. The photo shows each tier's steep wall in plan; drawn at 60 deg (est.), the cavity is {depth:.1f} mm deep and the tile
   {T:.1f} mm thick with a {d["floor"].value:.0f} mm floor.
""",
    section_suggestion="a 25 mm strip through the center (50 x 25 mm), the face side 11 mm deep, on the T3 plate",
    print_note=f"""
At about 50 x 50 x {T:.0f} mm (est.) the tile is wider than the T3 plate's usable 47 mm and thicker than its 11 mm
builds. A full-size option is a 25 mm strip through the center, cut 11 mm deep from the face: it shows the rim, the
tiers and the feed hole in profile. Printed face-up, the 60 deg walls need no supports.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.01, angtol=0.15)
