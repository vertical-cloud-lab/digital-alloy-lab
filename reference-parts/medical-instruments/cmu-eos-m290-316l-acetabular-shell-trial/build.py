"""Acetabular shell trial printed in 316L on an EOS M290 (Nahata and Ozdoganlar, CMU, NAMRC 47, 2019). Nominal outer
diameter 50 mm (49.98 mm measured, +-125 um tolerance) is stated; the hemispherical shell, rim and impactor hole are
inferred. Reconstruction for digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Feasibility of Metal Additive Manufacturing for Fabricating Custom Surgical Instrumentation for Hip and "
           "Knee Implants (Procedia Manufacturing 34:..., NAMRC 47)", "Nahata and Ozdoganlar (Carnegie Mellon University)",
           "2019", "https://doi.org/10.1016/j.promfg.2019.06.207", "CC BY-NC-ND 3.0 (cited only; no figure reproduced)",
           "sec. 4 and Fig. 9: acetabular shell trial, nominal OD 50 mm, caliper reading 49.98 mm, tolerance +-125 um; EOS M290, "
           "316L, 20 um layers, 195 W; printed with supports and tumbled. Fig. 9 shows a hemispherical shell form"),
]
d = {
    "od_nominal": Dim(50.0, "S1 sec. 4 (stated): nominal outer diameter 50 mm", "+-0.125 mm"),
    "od_measured": Dim(49.98, "S1 sec. 4 (stated): caliper reading 49.98 mm", "+-0.05 mm"),
    "wall": Dim(2.5, "est.: shell wall of a metal trial (not published); 6x FT-1's 0.40 mm wall line", "+-1 mm"),
    "height_frac": Dim(1.0, "est.: hemisphere, height = outer radius (photo form, Fig. 9)", "+-0.1", unit="x R"),
    "pole_hole_d": Dim(8.0, "est.: apical hole for the impactor or a screw dome", "+-3 mm"),
    "rim_notch_w": Dim(4.0, "est.: three rim notches for orientation", "+-2 mm"),
    "rim_notch_depth": Dim(4.0, "est.: rim notch depth", "+-2 mm"),
    "scallop_d": Dim(3.0, "est.: 12 trial holes through the dome", "+-1 mm"),
}
v = lambda k: float(d[k].value)
R = v("od_measured") / 2
t = v("wall")
outer = cq.Workplane("XY").sphere(R)
inner = cq.Workplane("XY").sphere(R - t)
shell = outer.cut(inner).intersect(cq.Workplane("XY").box(2 * R + 2, 2 * R + 2, R + 1, centered=(True, True, False)))
shell = shell.cut(cq.Workplane("XY").circle(v("pole_hole_d") / 2).extrude(R + 2))
for k in range(3):
    n = (cq.Workplane("XY").box(v("rim_notch_w"), t * 3, v("rim_notch_depth") * 2, centered=(True, False, True))
         .translate((0, R - t * 1.5, 0)).rotate((0, 0, 0), (0, 0, 1), 120 * k + 90))
    shell = shell.cut(n)
for ring_polar, count in ((35.0, 6), (65.0, 6)):
    for j in range(count):
        a = 360.0 / count * j + (30 if ring_polar > 50 else 0)
        h = (cq.Workplane("XY").circle(v("scallop_d") / 2).extrude(R + 2)
             .rotate((0, 0, 0), (0, 1, 0), ring_polar).rotate((0, 0, 0), (0, 0, 1), a))
        shell = shell.cut(h)
shape = shell
assert shape.val().isValid()

part = Part(
    slug="cmu-eos-m290-316l-acetabular-shell-trial",
    name="316L acetabular shell trial, 50 mm OD (EOS M290, Carnegie Mellon feasibility study)",
    catalog_id="cmu-eos-m290-316l-acetabular-shell-trial", material="316L", process="LPBF",
    grade="D",
    grade_reason="Only the 50 mm nominal outer diameter (49.98 mm measured) and the process are stated. The hemispherical shell, "
                 "2.5 mm wall, apical hole, rim notches and trial holes are estimated from the typical trial form and the "
                 "paper's photo; no wall thickness or height is published.",
    sources=S, dims=d,
    plausible=["2.5 mm wall", "hemisphere height", "8 mm apical hole", "three rim notches", "twelve 3 mm trial holes in two rings"],
    pins_down=["outer diameter 50 mm (49.98 mm measured), printed in 316L on an EOS M290 with 20 um layers (S1)"],
    still_guessed=["wall, height, rim and hole features", "print orientation (S1 says supports were used)"],
    min_wall=t, min_hole=v("scallop_d"), section_axis="y", view=(1, -1.1, 0.8),
    role="A try-in instrument the surgeon seats in the reamed socket to judge the size of the final acetabular cup. S1 printed it "
         "to show that LPBF 316L meets the +-125 um tolerance for custom instruments.",
    method="""
1. S1 states the outer diameter (50 mm nominal, 49.98 mm caliper), so the outer sphere has R = 24.99 mm.
2. A 2.5 mm shell (est.) is cut as the upper half of that sphere, with an 8 mm apical hole, three rim notches and two rings of
   3 mm holes (est.), the usual look of a trial shell.
""",
    section_suggestion="a quarter of the dome (about 25 x 25 x 25 mm), or the whole shell at 0.6x on D40",
    print_note="""
The shell is 50 mm across and 25 mm tall, larger than the D40 plate (35.8 mm usable) and taller than T3's 11 mm, so print
it at 0.6x on D40 (30 mm across, 15 mm tall) or a quarter sector at full size on T3 lying on its side.
At 0.6x the 2.5 mm wall becomes 1.5 mm and the 3 mm holes 1.8 mm, still above FT-1's lines. Print rim down, dome up.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
