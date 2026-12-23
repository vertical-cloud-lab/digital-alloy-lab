"""HP-printed 316L stainless-steel shielding plates for brachytherapy applicators (McGrath et al., JACMP 2024).
Reconstruction for digital-alloy-lab issue 580. Footprint and thicknesses are stated, so the five plates are drawn
at their stated sizes, laid out in a row (grade B). Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Characterization of novel 3D-printed metal shielding for brachytherapy applicators (J Appl Clin Med "
           "Phys 26(1))", "McGrath, Chytyk-Praznik, Cherpak", "2024", "https://doi.org/10.1002/acm2.14541",
           "CC BY 4.0 (cited only; no figure reproduced)",
           "Methods: samples from Hewlett Packard (binder-jet 316L, material file SS_AISI316L 7.02 g/cm3 in the Monte "
           "Carlo model) at 1, 2 and 3 mm (photo, fig. 1) plus a 5 mm sample; footprint 54.4 +/- 0.2 x 54.3 +/- 0.2 mm; "
           "density 6.7-7.9 g/cm3; the 5 x 5 x 0.5 cm piece weighed 116 g; phantom pocket 5.5 x 5.5 cm, 5 mm deep"),
]
d = {
    "length": Dim(54.4, "S1 Methods (stated): 54.4 +/- 0.2 mm", "+-0.2 mm"),
    "width": Dim(54.3, "S1 Methods (stated): 54.3 +/- 0.2 mm", "+-0.2 mm"),
    "t1": Dim(1.0, "S1 Methods (stated): 1 mm sample", "+-0.1 mm (est.: sintered-part tolerance)"),
    "t2": Dim(2.0, "S1 Methods (stated): 2 mm sample", "+-0.1 mm (est.)"),
    "t3": Dim(3.0, "S1 Methods (stated): 3 mm sample", "+-0.1 mm (est.)"),
    "t4": Dim(4.0, "S1 Methods (stated): thicknesses 1-5 mm were measured; the 4 mm plate is inferred from the range",
              "+-0.1 mm (est.)"),
    "t5": Dim(5.0, "S1 Methods (stated): 5 mm sample", "+-0.1 mm (est.)"),
    "gap": Dim(6.0, "layout choice: spacing between plates in the model (the plates are separate parts)", "model choice"),
}
v = lambda k: float(d[k].value)
L, W, gap = v("length"), v("width"), v("gap")
body = None
for i, k in enumerate(("t1", "t2", "t3", "t4", "t5")):
    t = v(k)
    pl = cq.Workplane("XY").box(L, W, t, centered=(True, True, False)).translate((i * (L + gap), 0, 0))
    body = pl if body is None else body.union(pl)
part = Part(
    slug="mcgrath-hp-printed-ss-brachytherapy-shield-plates",
    name="HP binder-jet 316L brachytherapy shielding plates, 54.4 x 54.3 mm, 1-5 mm thick (McGrath et al.; five plates shown)",
    catalog_id="mcgrath-hp-printed-ss-brachytherapy-shield-plates", material="316L", process="binder jet",
    grade="B",
    grade_reason="the footprint (54.4 x 54.3 mm) and thickness range (1-5 mm) are stated in S1's Methods, with the 1, 2, "
                 "3 and 5 mm plates named in the text and photo. The 4 mm plate is inferred from the range. The "
                 "plates are plain flat rectangles in S1's photo, so no features are guessed beyond sharp corners.",
    sources=S, dims=d,
    plausible=["sharp edges and corners (no chamfer drawn)", "a 4 mm plate (S1 states the 1-5 mm range)"],
    pins_down=["flat 54.4 x 54.3 mm plates at 1, 2, 3 and 5 mm of 316L, about 7 g/cm3 (S1)",
               "the density range 6.7-7.9 g/cm3 of the sintered plates (S1); the paper's quoted 116 g for the 5 mm piece "
               "implies about 9 g/cm3 if its footprint is exactly 5 x 5 cm, so that mass is not used"],
    still_guessed=["corner radii and edge finish", "any surface marking or build orientation"],
    min_wall=1.0, min_hole=None, section_axis="y", view=(1, -1.2, 0.8),
    role="Flat stainless-steel plates that test how much a printed metal layer shields tissue behind a gynecologic "
         "brachytherapy applicator (Ir-192): 1 mm absorbs about 8 % and 5 mm about 21-26 % of the dose, which "
         "S1 judges modest compared with the effort of a personalized applicator.",
    method="""
1. S1 states the footprint (54.4 x 54.3 mm) and the thicknesses (1-5 mm; 1, 2, 3 mm in fig. 1, 5 mm in the phantom).
2. Each plate is a box of that footprint and thickness; five are placed in a row 6 mm apart for display.
""",
    section_suggestion="a 47 x 47 mm cut of the 5 mm plate (or the 1-3 mm plates) lying flat on the T3 plate",
    print_note="""
At 54.4 x 54.3 mm a plate is wider than the T3 plate's 47 mm depth and the D40 plate's circle. Print a 47 x 47 mm cut
of the 1, 2, 3 or 5 mm plate lying flat; all thicknesses are within FT-1's 11 mm height, and walls are far above
its 0.4 mm line. S1's plates were binder-jet sintered 316L, FT-1's own LPBF 316L is dense (8.0 g/cm3).
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.05, angtol=0.3)
