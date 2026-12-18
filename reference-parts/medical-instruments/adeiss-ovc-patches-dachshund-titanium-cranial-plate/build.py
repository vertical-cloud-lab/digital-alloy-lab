"""Patient-specific titanium skull cap for the dachshund Patches (University of Guelph OVC with ADEISS; surgery at
Cornell). Reconstruction for digital-alloy-lab issue 580. Stated: it replaced about 70 % of the top of the skull and fit
without shaping. Everything else is estimated from a typical dachshund skull (grade D).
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
    Source("S1", "3-D printing research opens new possibilities for cancer surgeries", "University of Guelph news", "2018-09-24", "https://www.uoguelph.ca/news/archive/2018/09/3d-printing-research-opens-new-possibilities-for-cancer-surgeries", "copyrighted", "text only; quotes: about 70 per cent of the top surface / asleep for about five hours / fit into place perfectly"),
    Source("S2", "Ontario researchers 3D-print piece of new skull for dog with cancer (search snippet)", "CBC News / Canadian Press", "2018-09", "https://amp.cbc.ca/lite/story/1.4835250", "copyrighted", "search snippet only; quotes: It took two hours to map out the plans and send them to the printer, and within two weeks, the titanium skull cap was ready."),
    Source("S3", "Schedule feasibility and workflow for additive manufacturing of titanium plates for cranioplasty in canine skull tumors", "BMC Vet Res 16:180 (James J, Oblak ML, zur Linden AR, et al.)", "2020-06-06", "https://doi.org/10.1186/s12917-020-02343-1", "CC BY 4.0", "workflow and plate CAD for 3 dogs (see row adeiss-ovc-canine-cranioplasty-ti64-plate-workflow); quotes: Total planning time was approximately 2 h with a manufacturing time of 2 weeks"),
]
d = {
    "skull_len": Dim(95.0, "est.: dorsal length of the cranium plus frontal region of a dachshund skull", "+-15 %"),
    "skull_wid": Dim(52.0, "est.: width over the zygomatic region of a dachshund", "+-15 %"),
    "frac": Dim(0.70, "S1 (stated): about 70 % of the top surface of the skull", "+-0.1", unit="fraction"),
    "Rc": Dim(26.0, "est.: transverse radius of a dachshund calvarium", "+-20 %"),
    "Rs": Dim(65.0, "est.: sagittal radius", "+-25 %"),
    "t": Dim(1.2, "est.: plate thickness (not stated)", "+-0.5 mm"),
    "n_holes": Dim(16, "est.: screw holes around the edge", "+-5", unit="count"),
    "hole_d": Dim(2.0, "est.: 1.5-2.0 mm CMF screw clearance", "+-0.4 mm"),
}
v = lambda k: float(d[k].value)
# plan area 70 % of the skull-top ellipse: scale both axes by sqrt(0.7)
s = math.sqrt(v("frac"))
a, b = v("skull_len") / 2 * s, v("skull_wid") / 2 * s
Rc, Rs, t = v("Rc"), v("Rs"), v("t")


def solid(rc, rs):
    cyl = cq.Workplane("YZ").circle(rc).extrude(200).translate((-100, 0, 0))
    sph = cq.Workplane("XY").sphere(rs).translate((0, 0, Rc - Rs))
    return cyl.intersect(sph)


shell = solid(Rc, Rs).cut(solid(Rc - t, Rs - t))
body = shell.intersect(cq.Workplane("XY").ellipse(a, b).extrude(Rc + 5))
n = int(v("n_holes"))
cut = []
for i in range(n):
    ang = 2 * math.pi * (i + 0.5) / n
    cut.append(cq.Solid.makeCylinder(v("hole_d") / 2, Rc + 5, cq.Vector(0.88 * a * math.cos(ang), 0.86 * b * math.sin(ang), 0),
                                     cq.Vector(0, 0, 1)))
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(cut)))
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="adeiss-ovc-patches-dachshund-titanium-cranial-plate",
    name="Patient-specific titanium skull cap, dachshund (Guelph OVC / ADEISS; typical dachshund skull)",
    catalog_id="adeiss-ovc-patches-dachshund-titanium-cranial-plate", material="titanium (grade not stated; drawn as Ti-6Al-4V)",
    process="metal 3D printing at ADEISS (likely LPBF)", grade="D",
    grade_reason="stated: about 70 % of the top of the skull, fit without shaping (S1). The skull size, curvature, "
                 "thickness and holes are estimated from a typical dachshund; no dimension of the plate was found.",
    sources=S, dims=d,
    plausible=["a double-curved cap (cylinder x sphere) standing in for the CT-derived skull surface",
               "an elliptic outline (70 % of the area of an assumed 95 x 52 mm skull top)",
               "16 screw holes around the edge"],
    pins_down=["covers about 70 % of the top surface of the skull (S1)"],
    still_guessed=["skull size", "plate thickness", "outline", "screw count and size"],
    min_wall=v("t"), min_hole=v("hole_d"), section_axis="y", view=(1, -1.2, 1.0),
    role="Replaces the dorsal skull of a dachshund after removal of a multilobular osteochondrosarcoma, protecting the "
         "brain; it fit without shaping (S1).",
    method="""
1. S1 gives the coverage (about 70 % of the top of the skull); the skull top is assumed 95 x 52 mm, so the plan
   outline is an ellipse scaled by sqrt(0.7).
2. The surface is a cylinder (R 26 mm, across) intersected with a sphere (R 65 mm, along), as a 1.2 mm shell.
3. Sixteen 2.0 mm holes sit around the edge.
""",
    section_suggestion="the cap at 0.6x, or its rear half at full size",
    print_note="""
About 79 x 43 x 15 mm at full size; does not fit FT-1 whole, so print at 0.73x on the T3 plate or print a
half. Shell and holes are above the 0.40 and 0.8 mm lines.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.03, angtol=0.1)
