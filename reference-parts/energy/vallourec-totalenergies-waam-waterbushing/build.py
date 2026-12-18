"""Vallourec / TotalEnergies WAAM waterbushing (HP/HT well, Elgin-Franklin): 1.2 m tall, 220 kg, the first field-deployed
WAAM pressure-containing part (Feb 2021). Reconstruction for issue 578 (grade C): the outer profile (box end, body,
taper and neck) is measured from the two photos in Vallourec's success story (S4) and scaled to the stated 1.2 m
height; the bores are not visible and are set so the model's mass in steel lands at the stated 220 kg. Run through the
build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Research and applications of additive manufacturing in oil and gas extraction and gathering engineering (Jin et al.)",
           "Materials 18(14):3353 (review; reproduces the TotalEnergies/Vallourec case)", "2025", "https://doi.org/10.3390/ma18143353", "CC BY 4.0",
           "WAAM waterbushing, 1.2 m tall, 220 kg (about half the forged part), more than 150 tests, deployed February 2021 on an HP/HT well; tool paths developed with RAMLAB"),
    Source("S2", "Edison literature search: qualification and code routes (API 20S, DNV-ST-B203, ASME, NACE, OEM)",
           "this repository, edison/qualification-routes/answer.md", "2026-12-17", "edison/qualification-routes/answer.md",
           "search summary (ours)", "45% lower manufacturing emissions than forging and machining; no confirmed API 20S or DNV certification"),
    Source("S3", "Edison literature search: oil and gas", "this repository, edison/oil-gas/answer.md", "2026-12-17",
           "edison/oil-gas/answer.md", "search summary (ours)", "summary; waterbushings sit in the BOP stack area and counter kicks while drilling"),
    Source("S4", "World's first 3D-printed waterbushing deployed by TotalEnergies and Vallourec (success story)", "Vallourec", "2021-05",
           "https://www.vallourec.com/app/uploads/sites/2/2023/09/TotalEnergies_AdditiveManufacturing_success_story.pdf",
           "copyrighted, cited only",
           "1.2 m high, 220 kg, deployed on TotalEnergies' EIG well (Elgin-Franklin, North Sea); two photos of the part, read for its "
           "proportions: p. 1, standing on the rig floor (about 310 px tall, little perspective), and p. 2, a close-up from near its base "
           "(about 785 px tall); waterbushings are normally machined from forged bar to suit the drill pipe and casing sizes"),
]
d = {
    "height": Dim(1200.0, "S4 (stated: 1.2 m high); taken from the bottom of the box end to the top of the neck, below the red lifting cap", "+-5 %"),
    "mass_kg": Dim(220.0, "S1, S4 (stated)", "+-2", unit="kg"),
    "box_od": Dim(330.0, "S4 photos, scaled to the height: 83 of 310 px on p. 1 (322 mm); the p. 2 close-up gives more (perspective, camera near the base)", "+-8 %"),
    "box_len": Dim(245.0, "S4 photos: 57 of 310 px on p. 1 (221 mm) and 180 of 785 px on p. 2 (275 mm)", "+-12 %"),
    "body_od": Dim(310.0, "S4 photos: 79 of 310 px on p. 1 (307 mm) and 205 of 785 px on p. 2 (313 mm)", "+-6 %"),
    "body_len": Dim(350.0, "S4 photos: 90 of 310 px on p. 1 (348 mm) and 235 of 785 px on p. 2 (359 mm)", "+-8 %"),
    "taper_len": Dim(210.0, "S4 photos: 60 of 310 px on p. 1 (232 mm) and 120 of 785 px on p. 2 (183 mm)", "+-15 %"),
    "neck_od": Dim(160.0, "S4 p. 1 photo: 42 of 310 px (161 mm); the p. 2 close-up gives 139 mm (the neck is farthest from the camera)", "+-10 %"),
    "neck_len": Dim(395.0, "S4 photos: the rest of the 1.2 m (103 of 310 px on p. 1 is 399 mm)", "+-8 %"),
    "box_bore": Dim(266.0, "est.: not visible; with the other bores, set so the model's mass in steel is 220 kg", "+-25"),
    "body_bore": Dim(236.0, "est.: as box_bore", "+-25"),
    "neck_bore": Dim(90.0, "est.: a drill-pipe-size bore at the top connection", "+-20"),
    "thread_len": Dim(110.0, "est.: internal thread zone at each end (relief only; threads not modeled)", "+-30"),
}
H = d["height"].value
v = {k: float(x.value) for k, x in d.items()}
RB, RD, RN = v["box_od"] / 2, v["body_od"] / 2, v["neck_od"] / 2
z1 = v["box_len"]; z2 = z1 + v["body_len"]; z3 = z2 + v["taper_len"]
bB, bD, bN = v["box_bore"] / 2, v["body_bore"] / 2, v["neck_bore"] / 2
c = 6.0   # edge chamfers
outer = [(RB - c, 0), (RB, c), (RB, z1 - 8), (RD, z1 + 4), (RD, z2), (RN, z3), (RN, H - c), (RN - c, H)]
inner = [(bN + 4, H), (bN, H - 4), (bN, z3 + 30), (bD, z2 - 20), (bD, z1 + 20), (bB, z1 - 10), (bB, 4), (bB + 4, 0)]
body = cq.Workplane("XZ").polyline(outer + inner).close().revolve(360, (0, 0, 0), (0, 1, 0))
# internal thread reliefs: the casing connection in the box end, the drill-pipe connection in the neck (threads not modeled)
TL = v["thread_len"]
body = body.cut(cq.Workplane("XZ").polyline([(bB - 0.5, -1), (bB + 6, -1), (bB + 6, TL), (bB - 0.5, TL)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.cut(cq.Workplane("XZ").polyline([(bN - 0.5, H - TL), (bN + 8, H - TL), (bN + 8, H + 1), (bN - 0.5, H + 1)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))

part = Part(
    slug="vallourec-totalenergies-waam-waterbushing",
    name="Vallourec/TotalEnergies WAAM waterbushing (1.2 m, 220 kg, HP/HT well, Elgin-Franklin)",
    catalog_id="vallourec-totalenergies-waam-waterbushing",
    material="Steel (grade not stated)",
    process="WAAM (robotic wire-arc DED)",
    grade="C",
    grade_reason="The outer profile (box end, body, taper and neck) is measured from the two photos of the part in Vallourec's success story (S4) and scaled to the stated 1.2 m height, taken below the lifting cap; the two photos agree within about 5% on the body (height over diameter 3.9 and 3.8). The bores are not visible: they are set so that the model's mass in steel matches the stated 220 kg.",
    sources=S,
    dims=d,
    plausible=["the bores (266 mm in the box end, 236 mm in the body, 90 mm in the neck) and the wall profile inside, set to the stated mass",
               "internal thread reliefs at both ends; no threads modeled",
               "the box end (330 mm) and neck (160 mm) are close to an 11-3/4 in casing coupling and a 5 in drill-pipe tool joint, which fits a waterbushing's job of joining casing to drill pipe (our reading, not stated)",
               "steel grade (not stated), no machining stock or WAAM bead texture"],
    pins_down=["height 1.2 m and mass 220 kg, about half the conventionally manufactured part (S1, S4)",
               "the outer profile: a wider box end, a 310 mm body, a taper and a 160 mm neck, from two photos (S4)",
               "WAAM with tool paths developed with RAMLAB; first field-deployed WAAM pressure-containing part, Feb 2021 (S1)",
               "more than 150 tests, ultrasonic and visual inspection, heat-treatment verification and pressure test (S1)",
               "45% lower manufacturing emissions than forging and machining (S2)"],
    still_guessed=["every bore and wall thickness", "thread types and lengths", "the alloy", "chamfers and any ports not visible in the photos"],
    min_wall=round(min(RB - bB - 6, RD - bD, RN - bN - 8), 1),
    min_hole=round(2 * bN, 1),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 0.5),
    role="Pressure-containing waterbushing in the BOP-stack area of a high-pressure, high-temperature well: it lets the string be run and sealed while drilling and helps counter hydrocarbon kicks (S3, S4). Printed by robotic wire-arc AM instead of machined from forged bar, at about half the weight (S1, S4).",
    method="""
1. S4's two photos show the whole part: a painted box end, a straight body, a taper and a long neck with a lifting cap
   on top. Widths and lengths were read in pixels from both and scaled so that the part without the cap is the stated
   1.2 m. The rig-floor photo (p. 1) has little perspective and sets the diameters; the close-up (p. 2), taken from
   near the base, checks them.
2. The revolved profile: a 330 mm box end 245 mm long, a 310 mm body 350 mm long, a 210 mm taper and a 160 mm neck
   395 mm long, with 6 mm chamfers.
3. The bores are not visible: 266 mm in the box end, 236 mm in the body and 90 mm in the neck put the model's mass in
   steel (7.85 g/cm3) at about the stated 220 kg. Internal thread reliefs at both ends stand in for the connections.
""",
    section_suggestion="print/wall-disc-d40, a 35.8 mm circle, 15 mm tall, cut from the wall (a ring segment with the bore surface), full size on D40; or an 11 mm axial slice of a 47 mm wall strip on T3",
    print_note="""
The waterbushing is 1.2 m tall and 330 mm across: only a small wall coupon fits FT-1 (a segment of the 26-37 mm wall,
11 mm tall). It is a WAAM part, so there are no fine features; the use of printing a coupon is to compare LPBF steel
with wire-arc properties. Not a useful FT-1 print beyond a coupon.
""",
)
if __name__ == "__main__":
    # lay the waterbushing along x so its whole length fits the render
    finish(part, cq.Workplane("XY").add(body.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)), HERE, tol=0.5, angtol=0.3)
