"""Patient-specific titanium skull roof with a porous edge for a Siberian Husky (Utrecht University with UMC Utrecht,
printed by 3D Systems). Reconstruction for digital-alloy-lab issue 580. The paper (CC BY 4.0, read in full) states the
features (five screw extensions, six 2.0 mm screws, a midline ridge with suture holes, a porous border) and the build,
but no implant dimension, so the size and layout are estimated (grade D).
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
    Source("S1", "Additive manufacturing of titanium implants for skull reconstruction in 2 dogs after bone tumour excision", "VCOT Open 6(1):e61-e66 (van den Brink E, Grinwis G, Willemsen K, Driessen F, Boroffka S, Meij B)", "2023", "https://doi.org/10.1055/s-0042-1758679", "CC BY 4.0",
           "full text read in Utrecht University's repository copy: press-fit cranioplasty implant with five extensions "
           "over intact bone carrying screw holes, fixed with six 2.0 mm self-tapping titanium screws 6-8 mm long; a "
           "porous mesh border (70 % porous, 500-600 um pores, Diamond unit cell); a midline ridge with holes for "
           "suturing the temporal muscle fascia (four used); Ti-6Al-4V ELI grade 23 on a 3D Systems ProX DMP 320; "
           "polished, cleaned and sterilized (the second dog's implant: polished body, unpolished mesh edge); the "
           "osteoma measured about 4.2 x 4.4 x 5.1 cm, and resecting "
           "its recurrences with 10 mm margins took more than half of the calvarium. Figures (CT, surgical photos) "
           "have no scale"),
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
    "n_ext": Dim(5, "S1 (stated): five extensions over intact bone, with screw holes", "exact", unit="count"),
    "n_screw": Dim(6, "S1 (stated): six 2.0 mm screws; drawn as one hole in four extensions and two in the fifth",
                   "exact", unit="count"),
    "screw_d": Dim(2.2, "est.: clearance for S1's 2.0 mm screws", "+-0.2 mm"),
    "ext": Dim(7.0, "est.: how far each extension reaches past the outline", "+-3 mm"),
    "ext_w": Dim(8.0, "est.: extension width", "+-2 mm"),
    "ridge_w": Dim(4.0, "est.: midline ridge width (S1 states the ridge, not its size)", "+-1.5 mm"),
    "ridge_h": Dim(2.0, "est.: ridge height above the shell", "+-1 mm"),
    "suture_d": Dim(1.4, "est.: suture hole diameter (S1: four holes used for the fascia)", "+-0.4 mm"),
}
v = lambda k: float(d[k].value)
a, b, R, t, bw = v("len") / 2, v("wid") / 2, v("R"), v("t"), v("band")
# sphere poles tilted off both the midline and the top, where they left stray mesh slivers or broke the ridge union
POLE = (0.6, 0.8, 0.0)
sph = cq.Workplane("XY").sphere(R, direct=POLE).cut(cq.Workplane("XY").sphere(R - t, direct=POLE))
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
# five extensions past the outline (positions estimated), each with a screw hole near its tip; the fifth has two
ex, ew = v("ext"), v("ext_w")
ext_angles = [25.0, 95.0, 160.0, 215.0, 300.0]
tabs, holes = None, []
for k, deg in enumerate(ext_angles):
    th = math.radians(deg)
    px, py = a * math.cos(th), b * math.sin(th)
    ux, uy = px / math.hypot(px, py), py / math.hypot(px, py)
    L_tab = ex + 6.0
    cx, cy = px + ux * (L_tab / 2 - 6.0), py + uy * (L_tab / 2 - 6.0)
    tab = (cq.Workplane("XY").box(L_tab, ew, R + 2, centered=(True, True, False)).edges("|Z").fillet(2.5)
           .rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(uy, ux))).translate((cx, cy, 0)))
    tabs = tab if tabs is None else tabs.union(tab)
    hx, hy = px + ux * (ex - 3.0), py + uy * (ex - 3.0)
    offs = [-2.2, 2.2] if k == 2 else [0.0]
    for o in offs:
        holes.append(cq.Solid.makeCylinder(v("screw_d") / 2, R + 2, cq.Vector(hx - uy * o, hy + ux * o, 0),
                                           cq.Vector(0, 0, 1)))
ext_shell = sph.intersect(tabs).cut(cq.Workplane("XY").ellipse(a - 0.5, b - 0.5).extrude(R + 2))
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(cut))).union(ext_shell)
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(holes)))
# midline (sagittal) ridge on the outer face, ending inside the porous border, with four suture holes across it
rw, rh = v("ridge_w"), v("ridge_h")
ridge = (cq.Workplane("XY").sphere(R + rh, direct=POLE).cut(cq.Workplane("XY").sphere(R - t / 2, direct=POLE))
         .intersect(cq.Workplane("XY").box(2 * (a - bw - 2.0), rw, R + rh + 2, centered=(True, True, False))))
body = body.union(ridge)
sut = [cq.Solid.makeCylinder(v("suture_d") / 2, rw + 2, cq.Vector(x, -rw / 2 - 1, math.sqrt((R + rh / 2) ** 2 - x ** 2)),
                             cq.Vector(0, 1, 0)) for x in (-13.5, -4.5, 4.5, 13.5)]
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(sut)))
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="utrecht-3d-systems-husky-titanium-skull-roof",
    name="Patient-specific titanium skull roof with porous edge (Utrecht / 3D Systems, husky; representative size)",
    catalog_id="utrecht-3d-systems-husky-titanium-skull-roof", material="Ti-6Al-4V ELI (grade 23)",
    process="LPBF (direct metal printing, 3D Systems ProX DMP 320)", grade="D",
    grade_reason="S1, read in full, states the features (a press-fit body with five extensions over intact bone carrying "
                 "the holes for six 2.0 mm screws, a porous mesh border of 70 % porosity, 500-600 um pores and Diamond "
                 "cells, a midline ridge with suture holes) and the build (Ti-6Al-4V ELI on a ProX DMP 320), but no "
                 "dimension of the implant, and its CT slices and photos have no scale. Size, curvature, thickness, "
                 "the extensions' positions and the ridge are estimated.",
    sources=S, dims=d,
    plausible=["spherical cap standing in for the husky skull", "elliptic outline, 70 x 56 mm",
               "a perforated band of 1.6 mm round pores as the porous border (the real border is a Diamond-cell "
               "lattice with 0.5-0.6 mm pores)",
               "five extensions at estimated positions, one hole in four of them and two in the fifth",
               "a 4 x 2 mm midline ridge with four 1.4 mm suture holes across it"],
    pins_down=["five screw extensions, six 2.0 mm screws, a porous border (70 %, 500-600 um, Diamond cell), a midline "
               "ridge with suture holes, Ti-6Al-4V ELI on a ProX DMP 320 (S1)"],
    still_guessed=["size, curvature and thickness", "the real lattice", "extension and screw positions",
                   "the ridge's size and its holes"],
    min_wall=v("t"), min_hole=v("suture_d"), section_axis="y", view=(1, -1.2, 1.0),
    role="Closes a craniectomy defect over the brain of a dog after tumor removal; the porous edge lets the skull bone "
         "grow into the implant (S2).",
    method="""
1. A 1.2 mm spherical shell (R = 58 mm) is cut to a 70 x 56 mm ellipse (estimated; S1 gives the tumor, about 4.2 x
   4.4 x 5.1 cm, and says resection with 10 mm margins took more than half of the calvarium, but no implant size).
2. A 7 mm band along the edge is perforated with 1.6 mm pores at 3 mm staggered pitch to stand in for the porous
   border.
3. Five extensions reach 7 mm past the outline, following the same sphere; four carry one 2.2 mm screw hole and one
   carries two, for S1's six 2.0 mm screws.
4. A 4 mm wide, 2 mm high ridge runs along the midline, ending inside the porous border, with four 1.4 mm suture holes
   across it.
""",
    section_suggestion="the whole shell at reduced scale, or a 40 mm piece of the porous edge with an extension at full size",
    print_note="""
About 79 x 66 x 21 mm with the extensions; does not fit FT-1 whole. Print at reduced scale on the T3 plate, or print a
piece of the edge with an extension at full size. The 1.2 mm shell, 1.6 mm pores and 1.4 mm suture holes are above
the 0.40 and 0.8 mm lines; the real 0.5-0.6 mm lattice pores are below the hole line.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.03, angtol=0.1)
