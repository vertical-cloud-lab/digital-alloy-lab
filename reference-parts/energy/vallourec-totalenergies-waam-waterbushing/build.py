"""Vallourec / TotalEnergies WAAM waterbushing (HP/HT well, Elgin-Franklin): 1.2 m tall, 220 kg, the first field-deployed
WAAM pressure-containing part (Feb 2021). Reconstruction for issue 578 (grade D): S1 states only the height and the mass
(and the process and case); the outer form is a typical thick-walled stepped tubular with a top flange and threaded-end
allowances, tuned to the stated mass. Only the outer form and a few key internal features are modeled. Run through the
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
]
d = {
    "height": Dim(1200.0, "S1 (stated: 1.2 m tall)", "+-10"),
    "mass_kg": Dim(220.0, "S1 (stated)", "+-2", unit="kg"),
    "body_od": Dim(272.0, "est.: tuned so the model mass lands near the stated 220 kg", "+-40"),
    "bore": Dim(210.0, "est.", "+-40"),
    "flange_od": Dim(340.0, "est.", "+-50"),
    "flange_t": Dim(70.0, "est.", "+-20"),
    "end_od": Dim(254.0, "est.: pin-end thread allowance zone, reduced OD", "+-40"),
    "end_len": Dim(120.0, "est.: threaded-end allowance", "+-40"),
    "bolt_holes": Dim(12, "plausible", "+-4", unit="count"),
    "bolt_dia": Dim(28.0, "plausible", "+-6"),
    "bolt_pcd": Dim(305.0, "plausible", "+-40"),
}
H = d["height"].value
OD, ID, FO, FT = d["body_od"].value / 2, d["bore"].value / 2, d["flange_od"].value / 2, d["flange_t"].value
EO, EL = d["end_od"].value / 2, d["end_len"].value
outer = [(EO - 6, 0), (EO, 6), (EO, EL), (OD, EL + 15), (OD, H - FT - 40), (FO, H - FT), (FO, H - 6), (FO - 6, H)]
inner = [(ID + 6, H), (ID, H - 6), (ID, 0.0 + 6), (ID + 6, 0)]
body = cq.Workplane("XZ").polyline(outer + inner).close().revolve(360, (0, 0, 0), (0, 1, 0))
# internal thread relief at each end and an O-ring groove on the flange face
body = body.cut(cq.Workplane("XZ").polyline([(ID - 0.5, 20), (ID + 8, 20), (ID + 8, 60), (ID - 0.5, 60)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.cut(cq.Workplane("XZ").polyline([(ID - 0.5, H - 60), (ID + 8, H - 60), (ID + 8, H - 20), (ID - 0.5, H - 20)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
groove = cq.Workplane("XY").workplane(offset=H - 6).circle(ID + 38).circle(ID + 28).extrude(7)
body = body.cut(groove)
nb, rb, pcd = int(d["bolt_holes"].value), d["bolt_dia"].value / 2, d["bolt_pcd"].value / 2
holes = [cq.Solid.makeCylinder(rb, FT + 2, cq.Vector(pcd * math.cos(2 * math.pi * k / nb), pcd * math.sin(2 * math.pi * k / nb), H - FT - 1)) for k in range(nb)]
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(holes)))
# a pair of weep ports through the wall, mid-height
for ang in (0, 90):
    body = body.cut(cq.Workplane().add(cq.Solid.makeCylinder(12.0, OD + 5, cq.Vector(0, 0, H / 2), cq.Vector(math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0))))

part = Part(
    slug="vallourec-totalenergies-waam-waterbushing",
    name="Vallourec/TotalEnergies WAAM waterbushing (1.2 m, 220 kg, HP/HT well, Elgin-Franklin)",
    catalog_id="vallourec-totalenergies-waam-waterbushing",
    material="Steel (grade not stated)",
    process="WAAM (robotic wire-arc DED)",
    grade="D",
    grade_reason="S1 states the height (1.2 m), the mass (220 kg), the process and the case, with company photos cited but not read for dimensions. The outer diameters, bore, flange and thread allowances are estimates for a thick-walled stepped tubular, tuned so that the mass in steel lands near 220 kg. Only the outer form and a few internal features are modeled.",
    sources=S,
    dims=d,
    plausible=["272 mm body, 210 mm bore, 340 mm flange with 12 bolt holes and an O-ring groove", "reduced pin end for the thread allowance, with internal thread reliefs at both ends", "two weep ports mid-height", "steel grade (not stated), no machining stock or WAAM bead texture"],
    pins_down=["height 1.2 m and mass 220 kg, about half the conventionally manufactured part (S1)", "WAAM with tool paths developed with RAMLAB; first field-deployed WAAM pressure-containing part, Feb 2021 (S1)", "more than 150 tests, ultrasonic and visual inspection, heat-treatment verification and pressure test (S1)", "45% lower manufacturing emissions than forging and machining (S2)"],
    still_guessed=["every diameter", "flange design and bolt pattern", "thread type and length", "alloy and wall thickness profile"],
    min_wall=round(EO - ID, 1),
    min_hole=round(2 * 12.0, 1),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 0.5),
    role="Pressure-containing waterbushing in the BOP-stack area of a high-pressure, high-temperature well: it lets the string be run and sealed while drilling and helps counter hydrocarbon kicks (S3). Printed by robotic wire-arc AM instead of forged and machined, at about half the weight (S1).",
    method="""
1. S1 gives only the 1.2 m height and 220 kg; the form is a typical stepped thick-walled tubular with a top flange.
2. A revolved profile gives a reduced 254 mm pin end (120 mm of thread allowance), a 272 mm body, a 340 mm flange
   70 mm thick and a 210 mm bore, with thread reliefs, an O-ring groove, 12 bolt holes and two weep ports.
3. The body diameter was tuned so the model's mass in steel (7.85 g/cm3) lands near 220 kg (model 228 kg, +4%).
""",
    section_suggestion="a 35.8 mm circle, 15 mm tall, cut from the wall (a ring segment with the bore surface), full size on D40; or an 11 mm axial slice of a 47 mm wall strip on T3",
    print_note="""
The waterbushing is 1.2 m tall and 340 mm across: only a small wall coupon fits FT-1 (a segment of the 31 mm wall (22 mm at the pin end), 11 mm
tall). It is a WAAM part, so there are no fine features; the use of printing a coupon is to compare LPBF steel with wire-arc
properties. Not a useful FT-1 print beyond a coupon.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.5, angtol=0.3)
