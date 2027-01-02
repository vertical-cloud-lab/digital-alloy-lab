"""DMLS Ti-6Al-4V climbing prosthetic foot (Morris Technologies for a below-knee climber; EOS DMLS). Reconstruction for
digital-alloy-lab issue 580. The press story gives the 6 x 3 x 2 in envelope and describes the shape as 'an aggressive
climbing shoe with a downturned toe, like a banana', so the outline is a grade D estimate inside that envelope.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D printing helps amputee climber ascend to new heights", "Digital Engineering 24/7 (J. Newman, from EOS)",
           "2012-08-29", "https://www.digitalengineering247.com/article/3d-printing-helps-amputee-climber-ascend-to-new-heights",
           "copyrighted, cited only",
           "text: designed in CAD as 'the shape of an aggressive climbing shoe with a downturned toe, like a banana'; no seams "
           "or nuts and bolts sticking out; commercial-grade Ti64 on an EOS DMLS machine at Morris Technologies; 6 x 3 x 2 in. "
           "(152.4 x 76.2 x 50.8 mm); build about 40 h. Photo (not copied) shows the printed foot"),
    Source("S2", "21 CFR 890.3420 External limb prosthetic component", "eCFR / US FDA", "2025",
           "https://www.ecfr.gov/current/title-21/section-890.3420", "US-gov public domain", "classification (Class I)"),
]
d = {
    "length": Dim(152.4, "S1 text (stated): 6 in", "stated"),
    "width": Dim(76.2, "S1 text (stated): 3 in", "stated"),
    "height": Dim(50.8, "S1 text (stated): 2 in", "stated"),
    "toe_drop": Dim(14.0, "est.: how far the toe tip sits below the heel's underside ('downturned toe', S1)", "+-8 mm"),
    "tip_thick": Dim(12.0, "est.: thickness of the toe tip, enough to edge on a hold", "+-6 mm"),
    "heel_w": Dim(50.0, "est.: heel width of a shoe-shaped sole", "+-10 mm"),
    "toe_w": Dim(38.0, "est.: toe width", "+-10 mm"),
}
v = lambda k: float(d[k].value)
Lx, Wy, Hz = v("length"), v("width"), v("height")
td, tt = v("toe_drop"), v("tip_thick")
heel_lift = td + 8.0
# side profile in XZ (x from heel to toe, z up): lower spline, toe tip, upper spline
side = (cq.Workplane("XZ").moveTo(0, heel_lift)
        .spline([(35, heel_lift - 6), (90, heel_lift - 7), (130, heel_lift - 11), (Lx, 0)], includeCurrent=True)
        .lineTo(Lx, tt)
        .spline([(120, 24), (80, 36), (40, Hz - 4), (0, Hz)], includeCurrent=True)
        .close().extrude(Wy / 2, both=True))
# plan outline in XY: heel, ball (full width), toe
plan = (cq.Workplane("XY").moveTo(0, -v("heel_w") / 2 + 4)
        .spline([(25, -v("heel_w") / 2), (60, -Wy / 2 + 8), (95, -Wy / 2), (130, -v("toe_w") / 2 - 6), (Lx, -v("toe_w") / 2 + 8)],
                includeCurrent=True)
        .lineTo(Lx, v("toe_w") / 2 - 8)
        .spline([(130, v("toe_w") / 2 + 6), (95, Wy / 2), (60, Wy / 2 - 8), (25, v("heel_w") / 2), (0, v("heel_w") / 2 - 4)],
                includeCurrent=True)
        .close().extrude(Hz + 5))
body = side.intersect(plan)
part = Part(
    slug="morris-technologies-dmls-ti64-climbing-prosthetic-foot",
    name="DMLS Ti-6Al-4V climbing prosthetic foot (Morris Technologies / EOS; 'banana' shoe-shaped foot, 152.4 x 76.2 x 50.8 mm envelope)",
    catalog_id="morris-technologies-dmls-ti64-climbing-prosthetic-foot", material="Ti-6Al-4V", process="DMLS (LPBF)",
    grade="D",
    grade_reason="S1 states the envelope (6 x 3 x 2 in), the alloy and the build time, and describes the shape in words "
                 "(climbing-shoe sole with a downturned toe). The outline, thickness, toe drop and any socket or pylon "
                 "interface are estimated; the printed photo was not scaled.",
    sources=S, dims=d,
    plausible=["a solid, smooth body (the 40 h build suggests a solid or lightly hollowed part)",
               "the side and plan outlines", "no socket or pylon interface (S1 does not show how it attaches)"],
    pins_down=["a 152.4 x 76.2 x 50.8 mm Ti-6Al-4V foot with a downturned toe and no seams or protruding fasteners (S1)"],
    still_guessed=["how it attaches to the leg", "the exact shape and wall or infill", "the sole texture or rubber"],
    min_wall=tt, min_hole=None, section_axis="y", view=(1, -1.1, 0.8),
    role="A custom foot for a below-knee amputee rock climber, shaped like a climbing shoe so it can edge and toe in on "
         "holds, without the seams or fasteners of a conventional foot catching on rock. EOS DMLS made it as a single "
         "titanium piece in about 40 hours.",
    method="""
1. S1 gives a 152.4 x 76.2 x 50.8 mm envelope and calls the shape a climbing shoe with a downturned toe.
2. A side profile (heel raised, sole curving down to a toe tip 14 mm below the heel underside, top surface rising to the
   50.8 mm ankle end) is extruded across 76.2 mm and intersected with a shoe-shaped plan outline (heel 50 mm, ball 76.2 mm,
   toe 38 mm).
""",
    section_suggestion="the forefoot, a 47 x 47 mm cut across the ball, on the T3 plate at 11 mm height",
    print_note="""
At 152 x 76 x 51 mm it does not fit FT-1. Print a forefoot slab 47 mm wide and 11 mm tall cut from the toe end (long axis
along the T3 plate), or the whole foot at 0.3x on the T3 plate. Feature sizes are all large, far above FT-1's limits.
Ti-6Al-4V is the real alloy; FT-1 stand-ins are 316L or 17-4PH.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.1, angtol=0.3)
