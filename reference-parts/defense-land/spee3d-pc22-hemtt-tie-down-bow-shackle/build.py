"""US HEMTT A4 truck tie-down bow shackle, cold-spray printed in aluminum 6061 by the British Army and SPEE3D at the
US Army's Project Convergence 2022, then heat treated and machined (eye bores). Reconstruction for issue 575 from
SPEE3D's photo of the finished shackle and its parts-table photo, sized to the stated 3 kg print weight.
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
    Source("S1", "SPEE3D chosen by the British Army for the US Army's Project Convergence exercise", "SPEE3D", "2022-11",
           "https://www.spee3d.com/spee3d-chosen-by-the-british-army-for-the-us-armys-project-convergence-exercise/",
           "copyrighted, cited only (photos kept out of the repo)",
           "caption 'Aluminium 6061 US HEMTT A4 Truck Tie Down Bow Shackle. Print time: 2.5 hours. Print weight: "
           "3kg/6.6lbs.'; photo of the finished shackle (a bow of oval section, two flattened eyes with machined "
           "pin bores); the parts-table photo (the shackle on a 6 ft folding table, used for scale); towing eye and "
           "shackle together printed in 8 hours, then heat treated and machined on site"),
    Source("S2", "Additive manufacturing technology demonstrated at US Army Project Convergence exercise",
           "Defense Advancement", "2022-11",
           "https://www.defenseadvancement.com/news/additive-manufacturing-technology-demonstrated-at-us-army-project-convergence-exercise/",
           "copyrighted, cited only", "second account of the same parts"),
]
d = {
    "outer_w": Dim(215.0, "S1 parts-table photo: the shackle is about 120 px wide at the table's front edge (1.8 mm/px "
                          "from a standard 6 ft table)", "+-15 %"),
    "body_w": Dim(48.0, "sized so the volume matches the stated 3 kg print weight in Al 6061 (1110 cm3); S1 shows "
                        "the bow about 0.22 of the outer width across", "+-20 %"),
    "body_h": Dim(42.0, "S1, the bow's section is a flattened oval, about 0.88 as deep as it is wide", "+-20 %"),
    "leg_len": Dim(120.0, "S1, the straight legs run about 0.56 of the outer width from the bow to the eye centers",
                   "+-20 %"),
    "eye_d": Dim(70.0, "S1, the eyes are flattened bosses about 1.45x the bow width", "+-20 %"),
    "eye_t": Dim(40.0, "S1, the eyes are slightly thinner than the bow (est. 0.95 of its depth)", "+-20 %"),
    "pin_bore": Dim(30.0, "S1, machined pin bores about 0.43 of the eye boss", "+-15 %"),
}
v = lambda k: float(d[k].value)
Wout, bw, bh = v("outer_w"), v("body_w"), v("body_h")
R = (Wout - bw) / 2  # bow centerline radius
Lleg = v("leg_len")

# centerline: a half circle of radius R (bow) at x < 0 joined to two straight legs along +x
path = (cq.Workplane("XY").moveTo(0, -R).threePointArc((-R, 0), (0, R)).lineTo(Lleg, R))
sec = cq.Workplane("YZ").workplane(offset=0).center(-R, 0).ellipse(bw / 2, bh / 2)
upper = sec.sweep(path, transition="round")
path2 = cq.Workplane("XY").moveTo(0, -R).lineTo(Lleg, -R)
lower = cq.Workplane("YZ").center(-R, 0).ellipse(bw / 2, bh / 2).sweep(path2)
body = upper.union(lower)
for y in (R, -R):
    eye = cq.Workplane("XY").center(Lleg, y).circle(v("eye_d") / 2).extrude(v("eye_t") / 2, both=True)
    body = body.union(eye)
    body = body.cut(cq.Workplane("XY").center(Lleg, y).circle(v("pin_bore") / 2).extrude(v("eye_t"), both=True))

part = Part(
    slug="spee3d-pc22-hemtt-tie-down-bow-shackle",
    name="US HEMTT A4 truck tie-down bow shackle, cold-spray printed in Al 6061 at Project Convergence 2022",
    catalog_id="spee3d-pc22-hemtt-tie-down-bow-shackle", material="Al 6061",
    process="Cold spray AM (SPEE3D WarpSPEE3D), heat treated and machined",
    grade="C",
    grade_reason="shape read from SPEE3D's photo of the finished shackle (S1); the outer width is scaled from the "
                 "standard 6 ft folding table in S1's parts photo (+-15 %) and the section is sized to the stated "
                 "3 kg print weight. The pin (not printed, not shown) is left out.",
    sources=S, dims=d,
    plausible=["an elliptical bow section of constant size", "flat cylindrical eye bosses"],
    pins_down=["a bow shackle: a round bow, two straight legs and two eyes with machined pin bores (S1)",
               "aluminum 6061, 3 kg as printed in 2.5 hours, then heat treated and machined (S1)"],
    still_guessed=["the section and eye sizes (scaled to the mass)", "the pin size, which must match the truck's tie-down"],
    min_wall=bh, min_hole=v("pin_bore"), section_axis="z", view=(0.6, -1.0, 1.1),
    role="Tie-down and recovery shackle of the US Army's HEMTT A4 heavy truck: links a tie-down or tow point to a "
         "chain, strap or tow bar. Printed at Project Convergence 2022 as one of the parts used to recover damaged, "
         "immobile vehicles (S1).",
    method="""
1. S1's photo of the finished shackle shows a round bow of flattened oval section, two straight legs and two
   flattened eyes with machined pin bores.
2. S1's parts-table photo gives the outer width (about 215 mm) from the 6 ft folding table it lies on.
3. The bow section (48 x 42 mm) is sized so the volume matches the stated 3 kg in Al 6061 (1110 cm3).
""",
    section_suggestion="one eye with its pin bore and the start of the leg: about 90 x 70 x 40 mm, sliced to 11 mm on T3",
    print_note="""
At about 270 x 215 x 42 mm the shackle needs about 0.17-0.2x to fit FT-1 whole. The useful full-size piece is an
eye with its machined bore, sliced to FT-1's 11 or 15 mm build heights. A load-bearing shackle in cold-sprayed
aluminum is a field expedient; an LPBF copy in AlSi10Mg tests geometry only.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
