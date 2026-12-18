"""Patient-specific titanium skull roof with a porous edge for a Siberian Husky (Utrecht University with UMC Utrecht,
printed by 3D Systems). Reconstruction for digital-alloy-lab issue 580. Only the porous edge and the use are stated;
the paper text was not readable in this session, so every dimension is estimated (grade D).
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
    Source("S1", "Additive manufacturing of titanium implants for skull reconstruction in 2 dogs after bone tumour excision", "VCOT Open 6(1):e61-e66 (van den Brink E, Grinwis G, Willemsen K, Driessen F, Boroffka S, Meij B)", "2023", "https://doi.org/10.1055/s-0042-1758679", "CC BY 4.0", "abstract/search snippets; quotes: 670 days"),
    Source("S2", "Dog fitted with new 3D-printed skull roof", "Utrecht University news", "2019-02-04", "https://www.uu.nl/en/news/dog-fitted-with-new-3d-printed-skull-roof", "copyrighted", "text, photo; quotes: a porous titanium edge can be printed / 3D systems from Leuven, Belgium"),
]
d = {
    "len": Dim(70.0, "est.: craniectomy plus rim over a large-dog calvarium", "+-25 %"),
    "wid": Dim(56.0, "est.: same", "+-25 %"),
    "R": Dim(58.0, "est.: calvarium radius of a husky-size dog (spherical stand-in)", "+-25 %"),
    "t": Dim(1.2, "est.: shell thickness of a cranial plate", "+-0.5 mm"),
    "band": Dim(7.0, "est.: width of the porous edge band (S2 states a porous edge, not its width)", "+-3 mm"),
    "pore_d": Dim(1.6, "est.: representative pore (the real lattice cell size is not published)", "+-0.6 mm"),
    "pore_pitch": Dim(3.0, "est.: representative pore pitch", "+-1 mm"),
    "n_screw": Dim(10, "est.: screw holes inside the porous band's inner edge", "+-4", unit="count"),
    "screw_d": Dim(2.0, "est.: 1.5-2.0 mm CMF screw clearance", "+-0.4 mm"),
}
v = lambda k: float(d[k].value)
a, b, R, t, bw = v("len") / 2, v("wid") / 2, v("R"), v("t"), v("band")
sph = cq.Workplane("XY").sphere(R).cut(cq.Workplane("XY").sphere(R - t))
body = sph.intersect(cq.Workplane("XY").ellipse(a, b).extrude(R + 2))
cut = []
pp, pd = v("pore_pitch"), v("pore_d")
nx, ny = int(2 * a / pp), int(2 * b / pp)
for i in range(nx + 1):
    for j in range(ny + 1):
        x, y = -a + i * pp + (pp / 2 if j % 2 else 0), -b + j * pp
        r = math.hypot(x / a, y / b)
        # porous edge: pores between the outer edge and the band's inner edge
        if 1 - bw / ((a + b) / 2) * 0.95 < r < 1 - pd / ((a + b)):
            cut.append(cq.Solid.makeCylinder(pd / 2, R + 2, cq.Vector(x, y, 0), cq.Vector(0, 0, 1)))
n = int(v("n_screw"))
for i in range(n):
    ang = 2 * math.pi * (i + 0.5) / n
    k = 1 - (bw + 3) / ((a + b) / 2)
    cut.append(cq.Solid.makeCylinder(v("screw_d") / 2, R + 2, cq.Vector(a * k * math.cos(ang), b * k * math.sin(ang), 0),
                                     cq.Vector(0, 0, 1)))
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(cut)))
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="utrecht-3d-systems-husky-titanium-skull-roof",
    name="Patient-specific titanium skull roof with porous edge (Utrecht / 3D Systems, husky; representative size)",
    catalog_id="utrecht-3d-systems-husky-titanium-skull-roof", material="titanium (grade not stated; drawn as Ti-6Al-4V)",
    process="metal 3D printing (process not named)", grade="D",
    grade_reason="stated: titanium, porous edge for bone ingrowth, patient-specific skull roof for a husky (S1, S2). No "
                 "dimension was found; size, curvature, pores and screw holes are estimated.",
    sources=S, dims=d,
    plausible=["spherical cap standing in for the husky skull", "elliptic outline",
               "a perforated band of 1.6 mm round pores as the porous edge (the real edge is a printed lattice)",
               "ten screw holes just inside the porous band"],
    pins_down=["a porous edge on a patient-specific titanium skull roof (S2)"],
    still_guessed=["size", "thickness", "pore size and pattern", "screw count and position"],
    min_wall=v("t"), min_hole=pd, section_axis="y", view=(1, -1.2, 1.0),
    role="Closes a craniectomy defect over the brain of a dog after tumor removal; the porous edge lets the skull bone "
         "grow into the implant (S2).",
    method="""
1. A 1.2 mm spherical shell (R = 58 mm) is cut to a 70 x 56 mm ellipse (estimated; no size found).
2. A 7 mm band along the edge is perforated with 1.6 mm pores at 3 mm staggered pitch to stand in for the porous edge.
3. Ten 2.0 mm screw holes sit just inside the band.
""",
    section_suggestion="the whole shell at reduced scale, or a 40 mm piece of the porous edge at full size",
    print_note="""
About 70 x 56 x 13 mm at full size; does not fit FT-1 whole. Print at about 0.8x on the T3 plate, or print a section of the edge at full
size. The 1.2 mm shell and 1.6 mm pores are above the 0.40 and 0.8 mm lines.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.03, angtol=0.1)
