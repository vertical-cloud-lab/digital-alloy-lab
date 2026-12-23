"""Patient-specific Ti-6Al-4V cranioplasty plate for a canine skull tumor (University of Guelph OVC with ADEISS,
Renishaw AM400 SLM): a thin curved shell patch that replaces the en bloc resected calvarium, with rim holes for
self-drilling CMF screws. Reconstruction for digital-alloy-lab issue 580 (case: dog 1, Bichon Frise). The tumor sizes,
5 mm margin, material, machine and layer thickness are stated; plate thickness, skull curvature and holes are
estimated (grade D). Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Schedule feasibility and workflow for additive manufacturing of titanium plates for cranioplasty "
           "in canine skull tumors", "James J, Oblak ML, zur Linden AR, James FMK, Phillips J et al.; University of "
           "Guelph OVC with ADEISS, BMC Vet Res 16:180", "2020-06-06", "https://doi.org/10.1186/s12917-020-02343-1",
           "CC BY 4.0",
           "Ti-6Al-4V on a Renishaw AM400 at 40 um layers; 5 mm surgical margin; tumor sizes 28 x 33 x 51 mm (dog 1), "
           "35 x 25 x 32 mm (dog 2), 40 x 28 x 29 mm (dog 3); plate designed in ADEPT over each dog's skull "
           "(figures not scaled: the article text could not be fetched in this session, so the catalog notes were used)"),
]
d = {
    "defect_len": Dim(61.0, "S1 (stated): tumor 51 mm + 2 x 5 mm margin (dog 1)", "+-15 %"),
    "defect_wid": Dim(43.0, "S1 (stated): tumor 33 mm + 2 x 5 mm margin (dog 1)", "+-15 %"),
    "overlap": Dim(6.0, "est.: rim of plate beyond the defect for screws", "+-3 mm"),
    "t": Dim(1.0, "est.: plate thickness (not stated); thin CMF-plate class", "+-0.5 mm"),
    "R": Dim(42.0, "est.: radius of the calvarium of a small-breed dog (spherical stand-in)", "+-25 %"),
    "n_holes": Dim(14, "est.: screw count around the rim", "+-4", unit="count"),
    "hole_d": Dim(2.0, "est.: clearance for self-cutting 1.5-2.0 mm CMF screws, as for titanium mesh (S1 states "
                  "the same screws as mesh)", "+-0.4 mm"),
}
v = lambda k: float(d[k].value)
a = v("defect_len") / 2 + v("overlap")
b = v("defect_wid") / 2 + v("overlap")
R, t = v("R"), v("t")
# x rostro-caudal, y left-right, z dorsal
sph = cq.Workplane("XY").sphere(R).cut(cq.Workplane("XY").sphere(R - t))
prism = cq.Workplane("XY").ellipse(a, b).extrude(R + 2)
body = sph.intersect(prism)
n = int(v("n_holes"))
cutters = []
for i in range(n):
    ang = 2 * math.pi * (i + 0.5) / n
    k = 1 - v("overlap") / 2 / ((a + b) / 2) * 1.0
    x, y = a * k * math.cos(ang), b * k * math.sin(ang)
    cutters.append(cq.Solid.makeCylinder(v("hole_d") / 2, R + 2, cq.Vector(x, y, 0), cq.Vector(0, 0, 1)))
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(cutters)))
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="adeiss-ovc-canine-cranioplasty-ti64-plate-workflow",
    name="Patient-specific Ti-6Al-4V cranioplasty plate (Guelph OVC / ADEISS, Renishaw AM400; dog 1 sized)",
    catalog_id="adeiss-ovc-canine-cranioplasty-ti64-plate-workflow", material="Ti-6Al-4V", process="LPBF (SLM)",
    grade="D",
    grade_reason="stated (S1): Ti-6Al-4V, Renishaw AM400, 40 um layers, tumor 51 x 33 mm plus a 5 mm margin. Plate "
                 "thickness, skull curvature, screw holes and outline are estimated; the real plate follows each "
                 "dog's CT.",
    sources=S, dims=d,
    plausible=["a spherical cap instead of the dog's real skull surface", "an elliptic outline (real outlines follow "
               "the resection)", "14 rim holes at even spacing; 1.0 mm thickness"],
    pins_down=["defect size (tumor + 5 mm margin), Ti-6Al-4V, AM400, 40 um layers (S1)"],
    still_guessed=["plate thickness", "skull radius", "hole count and size", "outline shape"],
    min_wall=v("t"), min_hole=v("hole_d"), section_axis="y", view=(1, -1.2, 1.0),
    role="Replaces a piece of skull removed with a tumor in a dog, protecting the brain and the soft tissue; it takes "
         "the place of titanium mesh that the surgeon would otherwise bend in the operating room (S1).",
    method="""
1. S1 states the tumor (51 x 33 mm, dog 1) and the 5 mm surgical margin, giving a 61 x 43 mm defect; a 6 mm screw rim
   is added all around (estimated).
2. The plate is a 1.0 mm spherical shell (R = 42 mm) cut to an ellipse of 73 x 55 mm.
3. Fourteen 2.0 mm holes sit on the rim ring, for CMF screws (S1 says the same self-cutting screws as mesh).
""",
    section_suggestion="the whole plate, about 73 x 55 mm in plan, if printed at a reduced scale; or its caudal half",
    print_note="""
At full size the plate is about 73 x 55 x 23 mm and does not fit FT-1; print at 0.49x on the D40 plate or print a section. The 1.0 mm
shell is above the 0.40 mm line and the 2.0 mm holes above the 0.8 mm line. Print dome-up with supports under the rim.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.03, angtol=0.1)
