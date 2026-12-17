"""TTA RAPID cage, size 9/16 (Rita Leibinger Medical): a laser-melted porous commercially pure titanium cage for
tibial tuberosity advancement in dogs. Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental
and other devices). The maker's size table states width and depth; the rest (height, shell, ears, lattice) is drawn
from the maker's and distributor's descriptions and is estimated.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "TTA RAPID implants (size tables and cage description)", "Rita Leibinger Medical", "read 2026-12-17",
           "https://leibinger.vet/tta-rapid/tta-rapid-implants", "copyrighted, cited only",
           "size table 'width/depth in mm' (standard cage 132-0009-16: 9/16, for 2.4 mm screws); 'a very porous "
           "honeycomb titanium lattice' 'bound on 4 sides by an anatomically shaped, rigid shell of the same "
           "material with one side carrying lugs with screw holes in them'; dodecahedron cage structure"),
    Source("S2", "TTA RAPID surgery instructions", "Rita Leibinger Medical", "read 2026-12-17",
           "https://leibinger.vet/tta-rapid/surgery-instructions/", "copyrighted, cited only",
           "ears on the caudal (tibia) and cranial (crista tibiae) sides, bent to the bone with a bending iron; 2.4 mm "
           "screws, inserted from the most cranial, most proximal one, then the caudo-proximal one; cage top about "
           "3 mm below the proximal tibia"),
    Source("S3", "TTA Rapid Cage listings (9/16 and 12/19, Titanium)", "Covetrus North America (supplied by "
           "Veterinary Instrumentation)", "2025", "https://northamerica.covetrus.com/Product?sku=078863",
           "copyrighted, cited only", "commercially pure titanium powder, 'selective laser sintering' (retailer "
           "wording for the laser powder-bed process); sizes 6/13, 7.5/13, 9/16, 12/19 sold"),
    Source("S4", "3D printed titanium implants for man's best friend (reprint of a 3D Systems release)",
           "Digital Engineering 24/7", "2015-03-11",
           "https://www.digitalengineering247.com/article/3d-printed-titanium-implants-for-mans-best-friend/engineering-resources",
           "copyrighted, cited only", "volume: 'improved mobility to over 10,000 dogs'"),
]
d = {
    "width": Dim(9.0, "S1 size table (stated): width 9 mm (the advancement, cranio-caudal) for size 9/16", "exact",
                 note="size 9/16, product 132-0009-16, chosen as the middle of the four sizes Covetrus sells"),
    "depth": Dim(16.0, "S1 size table (stated): depth 16 mm (medio-lateral, across the osteotomy)", "exact"),
    "height": Dim(10.0, "est.: proximo-distal height, not stated; about the cage's width, as in product photos",
                  "+-40 %"),
    "shell_t": Dim(0.8, "est.: the rigid shell around 4 sides (S1 states the shell, not its thickness)", "+-0.3 mm"),
    "cell": Dim(1.5, "est.: lattice pitch; representative cubic strut cells stand in for S1's dodecahedron cells",
                "+-0.5 mm"),
    "strut": Dim(0.5, "est.: strut width, leaving 1.0 mm pores, typical of laser-melted ingrowth lattices",
                 "+-0.2 mm"),
    "ear_t": Dim(1.0, "est.: ear plate thin enough to be bent with a bending iron (S2)", "+-0.3 mm"),
    "ear_reach": Dim(5.0, "est.: ear projects past the cage face far enough for a 2.4 mm screw hole with a 1.2 mm rim",
                     "+-1.5 mm"),
    "ear_w": Dim(4.5, "est.: ear width around a 2.4 mm screw", "+-1 mm"),
    "screw_hole": Dim(2.5, "S1/S2 (stated) 2.4 mm screws; hole 2.5 mm est.", "+-0.1 mm"),
}
v = lambda k: float(d[k].value)
W, Dp, H, t = v("width"), v("depth"), v("height"), v("shell_t")
# x cranio-caudal (advancement, open lattice faces at x = +-W/2), y medio-lateral (medial face at y = 0, ears there),
# z proximo-distal
outer = cq.Workplane("XY").box(W, Dp, H).translate((0, Dp / 2, 0))
shell = outer.cut(cq.Workplane("XY").box(W + 2, Dp - 2 * t, H - 2 * t).translate((0, Dp / 2, 0)))
core = cq.Workplane("XY").box(W, Dp - 2 * t + 0.1, H - 2 * t + 0.1).translate((0, Dp / 2, 0))
p, s = v("cell"), v("strut")
g = p - s  # pore width
import math  # noqa: E402


def centers(n):
    return [(i - (n - 1) / 2) * p for i in range(n)]


xs = centers(int(W // p))
ys = [Dp / 2 + y for y in centers(int((Dp - 2 * t) // p))]
zs = centers(int((H - 2 * t) // p))


def cut_all(c, boxes):  # one compound cut per channel direction (fast; per-box cuts are not)
    return c.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(boxes)))


lattice = cut_all(core, [cq.Solid.makeBox(W + 2, g, g, cq.Vector(-W / 2 - 1, y - g / 2, z - g / 2))
                         for y in ys for z in zs])
lattice = cut_all(lattice, [cq.Solid.makeBox(g, Dp, g, cq.Vector(x - g / 2, -1, z - g / 2))
                            for x in xs for z in zs])
lattice = cut_all(lattice, [cq.Solid.makeBox(g, g, H, cq.Vector(x - g / 2, y - g / 2, -H / 2))
                            for x in xs for y in ys])
body = shell.union(lattice)
# four ears on the medial face: cranial and caudal, proximal and distal (S2 orders the screws cranio-proximal first,
# then caudo-proximal); each a bendable tab with a screw hole
er, ew, et = v("ear_reach"), v("ear_w"), v("ear_t")
for sx in (-1, 1):
    for sz in (-1, 1):
        zc = sz * (H / 2 - ew / 2)
        tab = (cq.Workplane("XZ").center(sx * (W / 2 + er / 2 - 0.5), zc).rect(er + 1.0, ew).extrude(et)
               .edges("|Y").fillet(1.0))
        tab = tab.cut(cq.Workplane("XZ").center(sx * (W / 2 + er - ew / 2), zc).circle(v("screw_hole") / 2)
                      .extrude(et + 1).translate((0, 0.5, 0)))
        body = body.union(tab)
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="rita-leibinger-tta-rapid-cpti-porous-cage",
    name="TTA RAPID cage, size 9/16 (Rita Leibinger Medical; laser-melted porous CP titanium tibial tuberosity "
         "advancement cage)",
    catalog_id="rita-leibinger-tta-rapid-cpti-porous-cage", material="CP-Ti", process="LPBF (retailer: 'SLS')",
    grade="D",
    grade_reason="stated (S1): the 9 mm width and 16 mm depth of size 9/16, the 2.4 mm screws, a lattice bound on "
                 "four sides by a rigid shell with screw ears on one side; S2 places the ears on the cranial and "
                 "caudal sides. Estimated: the 10 mm height, shell and ear thickness, ear count (four) and size, and "
                 "the lattice cell and strut size. Two of the three envelope dimensions are stated but most of the "
                 "shape is not, so grade D.",
    sources=S, dims=d,
    plausible=["the lattice: a representative simple-cubic strut lattice (1.5 mm cells, 0.5 mm struts, 1.0 mm "
               "pores) standing in for the maker's dodecahedron cells, whose size is not published",
               "four ears (cranio- and caudo-proximal, cranio- and caudo-distal), 1 mm thick, on the medial face",
               "a rectangular cage; the real shell is 'anatomically shaped' (its taper is not published)"],
    pins_down=["size 9/16: 9 mm wide (the advancement) and 16 mm deep, for 2.4 mm screws (S1)",
               "a porous lattice open on the two bone-contact faces and framed by a solid shell on the other four, "
               "with bendable screw ears on the cranial and caudal sides of one face (S1, S2)"],
    still_guessed=["the height and the anatomic taper of the shell", "the dodecahedron cell size and strut diameter",
                   "the number and exact position of the ears"],
    min_wall=v("strut"), min_hole=v("cell") - v("strut"), section_axis="z", view=(1, -1.2, 0.9),
    role="Holds the tibial tuberosity forward after a tibial tuberosity advancement (TTA) in a dog with a ruptured "
         "cranial cruciate ligament: the porous titanium cage wedges the osteotomy open by its width and lets bone "
         "grow through it, and its ears are screwed to the tuberosity and the tibia. Rita Leibinger's TTA RAPID cages "
         "had been used in over 10,000 dogs by 2015 (S4), the highest-volume printed veterinary implant found.",
    method="""
1. S1's size table gives each cage as width/depth in mm; size 9/16 (one of the four sizes Covetrus lists) is 9 mm
   wide (cranio-caudal, the advancement) and 16 mm deep (medio-lateral). The 10 mm height is estimated.
2. S1 describes a porous lattice 'bound on 4 sides by an anatomically shaped, rigid shell' with lugs on one side;
   the shell is drawn 0.8 mm thick around the proximal, distal, medial and lateral faces, leaving the cranial and
   caudal faces (against the tuberosity and the tibia) open.
3. The lattice is a representative simple-cubic strut lattice cut from the core by three orthogonal channel arrays
   (1.5 mm pitch, 0.5 mm struts).
4. S2 puts ears on the cranial and caudal sides, screwed with 2.4 mm screws: four 1 mm tabs with 2.5 mm holes are
   drawn on the medial face, two reaching cranially and two caudally.
""",
    section_suggestion="the whole cage at full size: about 19 x 16 x 10 mm with its ears, on the D25 sleeve or D40 "
                       "plate (or a 6/13 cage for a smaller test)",
    print_note="""
The 9/16 cage is about 19 mm across its ears, 16 mm deep and 10 mm tall, so it fits FT-1 whole at full size on any
bed. Print it standing on its distal shell face (lattice channels vertical and horizontal, ears vertical): the
0.5 mm struts and 1.0 mm pores are a direct test of FT-1's lattice resolution (struts above the 0.40 mm 'near'
line; pores just above the 0.8 mm line, so depowdering matters). CP titanium is the real material; 316L stands in.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
