"""First-of-a-kind WAAM subsea flange (OTC 32364-MS, "Wire arc additive manufacturing for subsea components: the first of a
kind 3D printed subsea flange"). Reconstruction for issue 578 (grade D): only the title and abstract are public here, so the
model is a standard weld-neck flange (ASME B16.5 Class 900, NPS 6 dimensions recalled from the standard, not checked against
the paper). Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Wire arc additive manufacturing for subsea components: the first of a kind 3D printed subsea flange",
           "Offshore Technology Conference, OTC-32364-MS", "2022", "https://doi.org/10.4043/32364-MS", "copyrighted, cited only",
           "title and abstract: WAAM subsea flange qualification (the flange size, alloy and standard are not read for this model)"),
    Source("S2", "Edison literature search: oil and gas", "this repository, edison/oil-gas/answer.md", "2026-12-17",
           "edison/oil-gas/answer.md", "search summary (ours)", "summary"),
]
d = {
    "flange_od": Dim(381.0, "est.: ASME B16.5 Class 900 NPS 6 weld-neck flange outside diameter (standard value recalled, paper's size not read)", "+-60"),
    "flange_t": Dim(64.0, "est.: B16.5 Class 900 NPS 6 flange thickness, approximate", "+-12"),
    "bolt_circle": Dim(292.1, "est.: B16.5 Class 900 NPS 6", "+-10"),
    "bolt_holes": Dim(12, "est.: B16.5 Class 900 NPS 6", "0", unit="count"),
    "bolt_hole_dia": Dim(39.0, "est.: for 1-3/8 in studs", "+-3"),
    "hub_od_base": Dim(222.0, "est.", "+-25"),
    "hub_od_neck": Dim(168.0, "est.: weld end OD of NPS 6 pipe", "+-5"),
    "bore": Dim(146.3, "est.: NPS 6 schedule 80 ID", "+-5"),
    "length": Dim(178.0, "est.: overall length through the hub", "+-30"),
    "raised_face_od": Dim(250.0, "est.: B16.5 raised face; ring groove assumed", "+-15"),
}
OD, T, BC, nb, db = d["flange_od"].value / 2, d["flange_t"].value, d["bolt_circle"].value / 2, int(d["bolt_holes"].value), d["bolt_hole_dia"].value / 2
HB, HN, ID, Ltot = d["hub_od_base"].value / 2, d["hub_od_neck"].value / 2, d["bore"].value / 2, d["length"].value
RF = d["raised_face_od"].value / 2
# revolved profile: face at z=0, flange to z=T, taper hub to z=Ltot
pts = [(ID, 0), (RF, 0), (RF, 7.0), (OD, 7.0), (OD, T), (HB, T), (HN, Ltot), (ID, Ltot)]
body = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
holes = [cq.Solid.makeCylinder(db, T + 2, cq.Vector(BC * math.cos(2 * math.pi * k / nb), BC * math.sin(2 * math.pi * k / nb), -1)) for k in range(nb)]
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(holes)))
# ring-joint-style seal groove on the face
body = body.cut(cq.Workplane("XY").workplane(offset=-0.5).circle(ID + 38).circle(ID + 28).extrude(6.5))
# weld bevel at the neck end
body = body.cut(cq.Workplane("XZ").polyline([(HN - 3.0, Ltot + 0.1), (HN + 0.1, Ltot + 0.1), (HN + 0.1, Ltot - 3.2)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))

part = Part(
    slug="waam-subsea-flange-otc-32364",
    name="First-of-a-kind WAAM subsea flange (OTC 32364), modeled as a B16.5 Class 900 NPS 6 weld-neck flange",
    catalog_id="waam-subsea-flange-otc-32364",
    material="Steel (grade not stated)",
    process="WAAM (wire arc additive manufacturing)",
    grade="D",
    grade_reason="Only the paper's title and abstract are public here (S1): WAAM, a subsea flange, the first of a kind. No size, alloy or drawing was read, so the model is a standard weld-neck flange (ASME B16.5 Class 900, NPS 6 values recalled from the standard) and stands only for the class of part.",
    sources=S,
    dims=d,
    plausible=["the whole shape: a 381 mm B16.5-style weld-neck flange, 178 mm long, 12 bolt holes", "seal groove and weld bevel", "alloy (not stated)", "no WAAM machining allowance or bead texture"],
    pins_down=["a flange for subsea hardware made by WAAM, the first of its kind in a qualification program (S1)"],
    still_guessed=["every dimension and the standard (API 6A, B16.5 or DNV)", "alloy and size", "machining allowances"],
    min_wall=round(HN - ID, 1),
    min_hole=round(2 * db, 1),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.1, 0.7),
    role="Pressure-containing flange connection on subsea hardware, qualified as the first WAAM-built subsea flange (S1).",
    method="""
1. S1's abstract names the part and process only; no dimensions are read.
2. A standard weld-neck flange is drawn from a revolved profile: 381 mm flange, 64 mm thick, raised face, tapered hub to
   a 168 mm weld end, 146 mm bore, 12 holes on a 292 mm circle, a seal groove and a weld bevel.
""",
    section_suggestion="a 35.8 mm circle, 15 mm tall coupon from the flange body, full size on D40; the flange is a WAAM-class part, not an FT-1 geometry",
    print_note="""
The flange (381 mm) is far beyond FT-1; its only use here is as a coupon of the flange wall. There are no fine features.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.4, angtol=0.3)
