"""Bradford Space Comet propulsion system titanium mounting bracket (four per Comet unit; printed in titanium by
Materialise's Metal Competence Center in Bremen since 2021; over 100 in orbit). Reconstruction for issue 430, grade C:
shape from Materialise's two product photos (front view and an oblique view): a slender arm that dips between two
triangulated end blocks, each with a counterbored bolt boss, two small pads under the arm, the halves angled in plan
to wrap around the unit. Scaled from the counterbores read as M3 socket-head seats, which makes the bracket about as
long as one side of the 10 x 10 cm Comet-1000 envelope.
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
    Source("S1", "Bradford Space: Comet propulsion system 3D printed brackets (case study)", "Materialise", "2023-08-20",
           "https://www.materialise.com/en/inspiration/cases/bradford-space-comet-propulsion-system-3d-printed-brackets",
           "copyrighted, cited only (photos kept in the private cache)",
           "front-view and oblique product photos of one bracket and a photo of a Comet unit with its brackets; "
           "text: titanium, made in Bremen since 2021, four brackets per Comet, more than 25 Comet systems and more "
           "than 100 brackets in orbit, tested to NASA standards"),
    Source("S2", "Performance and capabilities of the Comet water propulsion system (Space Propulsion 2022, paper 252)",
           "Bradford Engineering", "2022",
           "https://static1.squarespace.com/static/603ed12be884730013401d7a/t/626bcf7265e32e1812caae98/1651490903933/"
           "SP2022_252+Performance+and+Capabilities+of+the+Comet+Water+Propulsion+System.pdf",
           "copyrighted, cited only (not opened: the file returns 404 to the runner; quoted via a search summary)",
           "Comet-1000 envelope about 10 x 10 x 26 cm"),
]
PX = 0.17  # mm per pixel in S1's 760 x 475 px front-view photo
d = {
    "px": Dim(PX, "S1 front view: the boss counterbores (about 33 px) read as 5.6 mm M3 socket-head seats; this makes "
                  "the bracket about 100 mm long, one side of the 10 x 10 cm Comet-1000 envelope (S2)", "+-30 %",
              unit="mm/px"),
    "length": Dim(100.0, "S1 front view: about 589 px end to end, x PX", "+-30 %"),
    "end_h": Dim(21.0, "S1 front view: end blocks about 125 px tall", "+-30 %"),
    "arm_h": Dim(3.0, "S1 front view: arm about 15-18 px deep at the middle", "+-1 mm"),
    "bar": Dim(3.0, "S1 front view: bottom bar of the end blocks (est.)", "+-1 mm"),
    "depth": Dim(8.0, "S1 oblique view: the arm is a flat strip a few times wider than it is deep (est.)", "+-3 mm"),
    "boss_od": Dim(9.4, "S1 front view: about 55 px", "+-30 %"),
    "cbore": Dim(5.6, "S1: counterbore about 33 px (M3 socket head)", "+-30 %"),
    "cbore_d": Dim(3.0, "est.", "+-1 mm"),
    "hole": Dim(3.4, "est.: M3 clearance", "+-0.5 mm"),
    "pad_pitch": Dim(40.0, "S1 front view: pads under the arm about 235 px apart", "+-30 %"),
    "pad_d": Dim(6.0, "S1 front view: about 30 px wide (est.)", "+-2 mm"),
    "pad_h": Dim(1.8, "S1 front view: about 10 px", "+-1 mm"),
    "pad_hole": Dim(2.5, "est.: M3 tap drill in each pad", "+-0.5 mm"),
    "plan_angle": Dim(12.0, "S1 oblique view: each half turned about 10-15 deg in plan (est.)", "+-6 deg", unit="deg"),
}
L, EH, AH, BT, DP = (d["length"].value, d["end_h"].value, d["arm_h"].value, d["bar"].value, d["depth"].value)
bo, cb, cbd, hole = d["boss_od"].value, d["cbore"].value, d["cbore_d"].value, d["hole"].value
pp, pdm, ph, phl = d["pad_pitch"].value, d["pad_d"].value, d["pad_h"].value, d["pad_hole"].value
th = d["plan_angle"].value
X = L / 2
bx, bz = X - 5.0, EH - 5.5  # boss center in the half profile (x along the bracket, z up)


def half():
    """Right half in the XZ plane (x from the middle to the end), extruded across Y and centered."""
    top = [(X - 7.0, EH), (X - 15.0, 14.0), (X - 25.0, 7.0), (X - 38.0, AH + 0.6), (0.0, AH)]
    w = (cq.Workplane("XZ").moveTo(0.0, 0).lineTo(X, 0).lineTo(X, EH - 2.0)
         .threePointArc((X - 0.6, EH - 0.6), (X - 2.0, EH)).lineTo(*top[0])
         .spline(top[1:], includeCurrent=True).close())
    body = w.extrude(DP / 2, both=True)
    win = (cq.Workplane("XZ").polyline([(X - 22.0, BT), (X - 10.0, BT), (X - 11.0, BT + 6.5)]).close()
           .extrude(DP, both=True))
    body = body.cut(win)
    boss = cq.Workplane("XZ").center(bx, bz).circle(bo / 2).extrude(DP / 2 + 1.0, both=True)
    body = body.union(boss)
    for xp in (pp / 2,):
        body = body.union(cq.Workplane("XY").circle(pdm / 2).extrude(ph + 1.0).translate((xp, 0, -ph)))
    return body


def holes_for(b):
    # counterbored M3 hole through the boss (front face at -Y), M3 tap drill up into the pad
    cut = (cq.Workplane("XZ").center(bx, bz).circle(hole / 2).extrude(DP, both=True)
           .union(cq.Workplane("XZ").center(bx, bz).circle(cb / 2).extrude(cbd)
                  .translate((0, -(DP / 2 + 1.0) + cbd, 0))))
    cut = cut.union(cq.Workplane("XY").circle(phl / 2).extrude(ph + 2.5).translate((pp / 2, 0, -ph - 0.5)))
    return b.cut(cut)


right = holes_for(half()).rotate((0, 0, 0), (0, 0, 1), th)
left = holes_for(half()).mirror("YZ").rotate((0, 0, 0), (0, 0, 1), -th)
# a short round hub where the two angled halves meet (engulfs the corner where their end faces cross)
hub = cq.Workplane("XY").circle(DP / 2 + 0.6).extrude(AH + 0.6)
solid = right.union(left).union(hub).val()

part = Part(
    slug="bradford-comet-titanium-brackets",
    name="Bradford Space Comet propulsion system titanium bracket (Materialise LPBF, four per unit): arm and end "
         "blocks from two product photos, scale from the M3 counterbores",
    catalog_id="bradford-comet-titanium-brackets",
    material="Ti-6Al-4V",
    process="LPBF (Materialise Metal Competence Center, Bremen)",
    grade="C",
    grade_reason="two clear product photos (S1) give the shape; the scale rests on reading the counterbores as M3 "
                 "socket-head seats (+-30 %), checked only loosely against the 10 x 10 cm Comet-1000 envelope (S2); "
                 "the plan bend and the hidden back face are estimates.",
    sources=S,
    dims=d,
    plausible=["scale (+-30 %)", "depth of the strip and end blocks", "plan angle of the two halves",
               "pad holes", "alloy (S1 says titanium; Ti-6Al-4V assumed)"],
    pins_down=["a slender arm dipping between two triangulated end blocks, a protruding counterbored boss in each end "
               "block, two small pads under the arm (S1 front view)",
               "the halves angled in plan so the bracket wraps around the unit (S1 oblique view and the unit photo)",
               "titanium, four per Comet unit, more than 100 in orbit (S1)"],
    still_guessed=["all dimensions within +-30 %", "the windows' exact outline (drawn as triangles)",
                   "how the pads and bosses attach to the unit and the satellite"],
    min_wall=AH, min_hole=phl,
    section_axis="x", section_at=44.0, view=(0.6, -1.6, 0.8),
    role="One of four titanium brackets that connect a Bradford Space Comet water-propellant (electrothermal) "
         "propulsion unit to its host small satellite. The interface to the satellite drives the shape, which was "
         "first designed for AM in the US and is now printed by Materialise in Bremen (since 2021); more than 25 "
         "Comet units with four brackets each are in orbit, tested to NASA standards (S1).",
    method="""
1. S1's front-view photo (760 x 475 px) gives the outline: a straight underside, end blocks about 125 px tall with
   a boss and a triangular window, and an arm whose top dips to about 15-18 px at the middle; two small pads sit
   under the arm about 235 px apart.
2. Scale: the boss counterbores (about 33 px) read as M3 socket-head seats (5.6 mm), giving 0.17 mm per pixel and
   a 100 mm bracket, about one side of the Comet-1000's 10 x 10 cm envelope (S2).
3. Each half is drawn in the front plane and extruded 8 mm deep; the halves are turned 12 deg in plan, as the oblique
   view shows; counterbored M3 holes go through the bosses and M3 tap drills into the pads.
""",
    section_suggestion="one half of the bracket without the plan bend, lying on its side (about 50 x 23 x 10 mm, fits the "
                       "T3 plate full size)",
    print_note="""
About 100 x 20 x 23 mm with the 12 deg plan bend, so the whole bracket fits the T3 plate only scaled (0.555x, lying on
its side). One half without the bend is 10 mm thick over the boss and fits the T3 plate's 11 mm build height full
size. The part is titanium; FT-1 would print it in AlSi10Mg, so only the geometry carries over.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(solid), HERE, tol=0.02, angtol=0.2)
