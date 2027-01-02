"""Helicopter socket of the Xtract-All Spine universal implant removal system (Shukla Medical), 17-4PH prototype printed on a
Markforged Metal X. Reconstruction for digital-alloy-lab issue 580 (medical instruments). No dimension is published: this is a
generic revision-spine extraction socket of the class the Assembly magazine photo shows, sized for a typical polyaxial
pedicle-screw tulip head. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Surgical Tool Prototypes Developed With Additive Manufacturing", "Leduc Z, Assembly Magazine", "2020",
           "https://www.assemblymag.com/articles/95436-surgical-tool-prototypes-developed-with-additive-manufacturing",
           "copyrighted, cited only",
           "text: Shukla Medical prototypes the Xtract-All Spine removal system sockets (helicopter sockets that allow "
           "total screw construct removal) in 17-4 PH on a Markforged Metal X; the photo is not dimensioned and was not "
           "reproduced"),
]
d = {
    "head_dia": Dim(12.0, "est.: typical polyaxial tulip head 11-13 mm across (general class knowledge, no source cited)", "+-1.5 mm"),
    "rod_dia": Dim(5.5, "est.: standard spinal rod 5.5 mm (general class knowledge, no source cited)", "+-0.5 mm"),
    "bore_dia": Dim(12.6, "est.: head diameter plus 0.3 mm clearance per side", "+-0.5 mm"),
    "bore_depth": Dim(14.0, "est.: socket depth over the tulip", "+-3 mm"),
    "body_dia": Dim(20.0, "est.: body diameter for a 3.5 mm wall around the bore", "+-3 mm"),
    "body_len": Dim(26.0, "est.: socket body length", "+-6 mm"),
    "rod_slot_w": Dim(6.2, "est.: 5.5 mm rod plus clearance, slot through the side wall for the connecting rod", "+-0.5 mm"),
    "rod_slot_depth": Dim(10.0, "est.: slot depth from the open end", "+-3 mm"),
    "stem_dia": Dim(10.0, "est.: quick-connect stem diameter", "+-2 mm"),
    "stem_len": Dim(18.0, "est.: quick-connect stem length", "+-4 mm"),
    "wing_w": Dim(5.0, "est.: helicopter wing (handle lug) width", "+-1 mm"),
    "wing_span": Dim(44.0, "est.: tip-to-tip span of the two wings, for a finger grip", "+-8 mm"),
}
v = lambda k: float(d[k].value)
BD, BL = v("body_dia"), v("body_len")
body = cq.Workplane("XY").circle(BD / 2).extrude(BL)
body = body.faces(">Z").edges().chamfer(0.6)
stem = cq.Workplane("XY").workplane(offset=BL).circle(v("stem_dia") / 2).extrude(v("stem_len"))
shape = body.union(stem)
# quick-connect: ring groove and a 6 mm square-drive recess in the stem end (est.)
shape = shape.cut(cq.Workplane("XY").workplane(offset=BL + 5).circle(v("stem_dia") / 2 + 1).circle(v("stem_dia") / 2 - 0.8).extrude(1.5))
shape = shape.cut(cq.Workplane("XY").workplane(offset=BL + v("stem_len") - 7).rect(6.0, 6.0).extrude(7.1))
# helicopter wings: two flat lugs on the body, a half-height rectangular bar through the body at mid-length
wing = cq.Workplane("XY").workplane(offset=BL - 9).box(v("wing_span"), v("wing_w"), 6.0, centered=(True, True, False))
wing = wing.edges("|Z").fillet(1.5)
shape = shape.union(wing)
# engaging bore: round cavity over the tulip head, with two rod slots through the wall (U-cuts across the open end)
shape = shape.cut(cq.Workplane("XY").circle(v("bore_dia") / 2).extrude(v("bore_depth")))
slot = cq.Workplane("XY").box(BD + 2, v("rod_slot_w"), v("rod_slot_depth"), centered=(True, True, False))
shape = shape.cut(slot)
# a 45 deg lead-in on the mouth
shape = shape.cut(cq.Workplane("XY").circle(v("bore_dia") / 2 + 1.0).workplane(offset=1.0).circle(v("bore_dia") / 2).loft(combine=True))
assert shape.val().isValid()

part = Part(
    slug="shukla-medical-xtract-all-spine-helicopter-socket",
    name="Helicopter socket for the Xtract-All Spine implant removal system (17-4PH prototype, generic reconstruction)",
    catalog_id="shukla-medical-xtract-all-spine-helicopter-socket", material="17-4PH",
    process="bound-metal extrusion + sinter (Markforged Metal X; not powder bed)",
    grade="D",
    grade_reason="No dimension of the socket is published: the only source is a magazine article whose photo is not "
                 "dimensioned and whose page text names the part and its material and process. The shape and every number "
                 "are estimated from the class of revision-spine extraction instruments (a socket that closes over the "
                 "pedicle-screw head and rod, a quick-connect stem and wings to turn it), so this is a plausible "
                 "stand-in, not a reconstruction of the Shukla design.",
    sources=S, dims=d,
    plausible=["every dimension", "the wing lugs as a through-bar, the rod slot, the ring groove and the square recess",
               "that the socket is a plain round bore (the real one probably has engaging internal features)"],
    pins_down=["the instrument is a 17-4PH socket with a quick connection used to extract a screw construct (S1)",
               "it was made as a bound-metal prototype, sintered, not powder-bed (S1)"],
    still_guessed=["all dimensions", "the engagement geometry and the quick-connect form", "wing shape",
                   "the sinter shrinkage compensation"],
    min_wall=(BD - v("bore_dia")) / 2, min_hole=v("rod_slot_w"), section_axis="y", section_at=0.0, view=(1, -1.1, 0.9),
    role="A revision-spine extraction instrument: the socket seats over the head of a pedicle screw and its rod so the "
         "whole construct can be turned out together and bone is preserved. Shukla used metal-printed copies so surgeons "
         "could judge the form and fit before production tooling.",
    method="""
1. The article says only that these are helicopter sockets with quick connections in 17-4 PH. No size is given, so
   the numbers are those of the class: a 12 mm tulip head and 5.5 mm rod (typical polyaxial screw).
2. A 20 mm round body is bored 12.6 mm x 14 mm to take the head, with a 6.2 mm slot through the wall for the rod.
3. A 10 mm quick-connect stem (groove and 6 mm square recess) goes on top, and a 44 mm wing bar across the body
   gives the 'helicopter' grip.
""",
    section_suggestion="the bore end of the socket, a 14 mm tall slice of the 20 mm body with its 6.2 mm rod slot, at full size on the D25 sleeve",
    print_note="""
As modeled the socket is 44 mm across the wings and 44 mm tall, taller than any FT-1 stack (15 mm) and wider than D40, so
print the bore end only: the lower 14 mm of the 20 mm body (12.6 mm bore, 6.2 mm rod slot) fits the D25 sleeve's 20.8 mm
circle at full size. A whole socket needs a scale of about 0.33x. The 3.5 mm wall and 6 mm slot are well above FT-1's
limits. Print the bore up. 17-4PH matches the prototypes (sintered after bound-metal printing); on FT-1 it is simply an
LPBF stand-in. Dimensions are estimates, so treat it as a sizing coupon in the shape of a socket.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
