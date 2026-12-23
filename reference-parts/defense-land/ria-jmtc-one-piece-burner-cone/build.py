"""One-piece burner cone for Rock Island Arsenal plant equipment, redesigned from a failure-prone two-piece part and
3D printed in metal by the RIA-JMTC Advanced Manufacturing Center of Excellence. Reconstruction for issue 575 from the
DVIDS photo of the printed cone (and one of two burned-through originals); no scale object, so the size is estimated.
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
    Source("S1", "RIA-JMTC's 3D printing revolutionizes military readiness, uniting the best and brightest in the "
           "industry", "Rock Island Arsenal-Joint Manufacturing and Technology Center (via DVIDS)", "2025-03-06",
           "https://www.dvidshub.net/news/492379/ria-jmtcs-3d-printing-revolutionizes-military-readiness-uniting-best-and-brightest-industry",
           "US-gov public domain", "'a redesigned burner cone, previously a two-piece component prone to failure, was 3D "
           "printed as a single, more robust piece, eliminating the previous failure points'"),
    Source("S2", "RIA-JMTC's 3D printing revolutionizes military readiness (connected image 8905885)",
           "RIA-JMTC (DVIDS)", "2025-03-10", "https://www.dvidshub.net/image/8905885", "US-gov public domain",
           "photo of the printed cone standing on a concrete floor, oblique view, no scale object: a wide top flange "
           "with ten U-notches round its rim, a cylinder with two staggered rows of round holes and a vertical seam "
           "line, a short smaller spigot at the base"),
    Source("S3", "RIA-JMTC's 3D printing revolutionizes military readiness (connected image 8905893)",
           "RIA-JMTC (DVIDS)", "2025-03-10", "https://www.dvidshub.net/image/8905893", "US-gov public domain",
           "photo of two burned-through original cones on a steel bench: the same cylinder-and-spigot form, a set "
           "screw in the spigot"),
]
d = {
    "flange_d": Dim(150.0, "est.: no scale object in S2; a burner cone of this kind is typically 100-200 mm across",
                    "+-35 %", note="sets the scale; every other length is a ratio read from S2"),
    "can_d": Dim(0.80 * 150, "S2, the cylinder is about 0.80 of the flange diameter across", "+-10 %"),
    "can_h": Dim(1.25 * 120, "S2, the cylinder is about 1.25 times its diameter tall", "+-15 %"),
    "flange_t": Dim(12.0, "S2, the flange is about 0.08 of its diameter thick", "+-30 %"),
    "notch_w": Dim(11.0, "S2, ten U-notches, each about 0.07 of the flange diameter wide", "+-30 %"),
    "notch_l": Dim(13.0, "S2, the notches reach about 0.6 of the way from the rim to the cylinder", "+-30 %"),
    "hole_d": Dim(10.0, "S2, side holes about 0.08 of the cylinder diameter", "+-30 %"),
    "wall": Dim(5.0, "est.: wall thickness (the top rim of S2's cone shows a thin wall)", "+-2 mm"),
    "spigot_d": Dim(0.45 * 120, "S2, the base spigot is about 0.45 of the cylinder diameter", "+-15 %"),
    "spigot_l": Dim(22.0, "S2, the spigot is about 0.15 of the cylinder height long", "+-30 %"),
    "spigot_bore": Dim(24.0, "est.: a central bore through the spigot for the fuel nozzle", "+-40 %"),
}
v = lambda k: float(d[k].value)
fd, cd, ch, ft = v("flange_d"), v("can_d"), v("can_h"), v("flange_t")
w = v("wall")
# z up; the spigot at the bottom (z < 0), the can from z = 0 to ch, the flange at the top
can = cq.Workplane("XY").circle(cd / 2).extrude(ch)
flange = cq.Workplane("XY").workplane(offset=ch - ft).circle(fd / 2).extrude(ft)
spig = cq.Workplane("XY").circle(v("spigot_d") / 2).extrude(-v("spigot_l") - 1).translate((0, 0, 1))
body = can.union(flange).union(spig)
body = body.cut(cq.Workplane("XY").workplane(offset=w).circle(cd / 2 - w).extrude(ch))  # open top, floor of wall
body = body.cut(cq.Workplane("XY").circle(v("spigot_bore") / 2).extrude(-v("spigot_l") - 2).translate((0, 0, w + 1)))
for i in range(10):  # U-notches round the flange rim
    a = 2 * math.pi * i / 10
    r0 = fd / 2 - v("notch_l") + v("notch_w") / 2
    slot = (cq.Workplane("XY").workplane(offset=ch - ft - 1).center(r0 + 20, 0).rect(40, v("notch_w")).extrude(ft + 2)
            .union(cq.Workplane("XY").workplane(offset=ch - ft - 1).center(r0, 0).circle(v("notch_w") / 2)
                   .extrude(ft + 2)))
    body = body.cut(slot.rotate((0, 0, 0), (0, 0, 1), math.degrees(a)))
for row, (z, off) in enumerate(((0.42 * ch, 0.0), (0.68 * ch, 0.5))):  # two staggered rows of ten side holes
    for i in range(10):
        a = 360.0 * (i + off) / 10
        hole = cq.Workplane("YZ").center(0, z).circle(v("hole_d") / 2).extrude(cd / 2 + 2)
        body = body.cut(hole.rotate((0, 0, 0), (0, 0, 1), a))

part = Part(
    slug="ria-jmtc-one-piece-burner-cone",
    name="One-piece burner cone for arsenal plant equipment, metal printed by RIA-JMTC",
    catalog_id="ria-jmtc-one-piece-burner-cone", material="IN625",
    process="Metal AM (process not stated; RIA-JMTC runs LPBF machines)",
    grade="D",
    grade_reason="shape read from the DVIDS photo of the printed cone (S2) and the failed originals (S3); neither "
                 "has a scale object, so the size is a typical burner-cone size (+-35 %). The alloy is not published: "
                 "a heat-resistant nickel alloy (IN625) is assumed for a part the flame burned through in its "
                 "original form; 316L is the other likely choice.",
    sources=S, dims=d,
    plausible=["the wall thickness and the floor", "the spigot bore", "the hole count per row (S2 shows about half "
               "the circumference)", "the vertical seam line on the side (left out)"],
    pins_down=["a one-piece printed cylinder with a notched top flange, two staggered rows of side holes and a base "
               "spigot (S2)", "it replaced a failure-prone two-piece cone (S1, S3)"],
    still_guessed=["absolute size", "the alloy and process", "which burner it serves"],
    min_wall=w, min_hole=v("hole_d"), section_axis="x", view=(1.0, -1.2, 1.0),
    role="Burner cone (a flame-holding can) in Rock Island Arsenal plant equipment (the burner is not named; S1 "
         "mentions a boiler and a plating system). The original was a two-piece part that burned through (S3); the "
         "arsenal's Advanced Manufacturing Center of Excellence redesigned it as one printed piece, removing the "
         "failure points (S1). Plant equipment that keeps the arsenal's production running, not a vehicle part.",
    method="""
1. S2's oblique photo gives the ratios to the flange diameter: cylinder 0.80 across and 1.25 times its own diameter
   tall, flange 0.08 thick with ten U-notches, side holes 0.08 of the cylinder diameter in two staggered rows,
   base spigot 0.45 of the cylinder diameter.
2. With no scale object, the flange is set at 150 mm (a typical burner-cone size).
3. The can is open at the top, with a floor and a bored spigot at the base (S3 shows a set screw in the spigot).
""",
    section_suggestion="a full-size 11 mm ring of the notched flange, cut to a 110 x 47 mm arc, on T3",
    print_note="""
At about 150 x 150 x 172 mm the cone needs about 0.25x on the D40 plate or 0.07x in height on T3; a full-size 11 mm
arc of the notched flange with the top of the wall fits T3. IN625 and 316L are both LPBF alloys.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
