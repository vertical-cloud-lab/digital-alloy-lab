"""Patient-specific porous titanium radius endoprosthesis (limb sparing) for the Great Dane Leroy (Massey University
Veterinary Teaching Hospital, design by Axia, printed by RAM / TiDA). Reconstruction for digital-alloy-lab issue 580.
Stated: about 350 mm long, about 300 g, porous honeycomb, 60-70 % of the radius removed. The layout (a plate the full
length, a porous bone-replacement body under its middle, six screws proximally and eight distally) is scaled from the
post-operative radiograph S2 shows, by the stated length (grade C).  Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D printing gives the dog a bone implant", "RNZ", "2016-10-07", "https://www.rnz.co.nz/news/national/315090/3d-printing-gives-the-dog-a-bone-implant", "copyrighted", "text, photo; quotes: about 60 to 70 percent of the dog's radius bone had to be removed / just over three weeks"),
    Source("S2", "Great Dane gets 3D printed leg (3DPrint.com)", "3DPrint.com", "2016-10", "https://3dprint.com/151769/great-dane-3d-printed-leg/", "copyrighted, cited only (radiograph not reproduced)",
           "text and a post-operative lateral radiograph of the implanted limb (credited to Veterinary Specialists "
           "Auckland), 320 x 400 px; quotes: It was about 350mm long / weighed about 300 grams / The implant is "
           "porous, almost honey-comb structure. The radiograph is scaled here: the implant spans 367 px tip to tip, "
           "so 0.953 mm/px for the stated 350 mm; the film's 3 cm marker reads 33 px (0.906 mm/px), which would make "
           "it 333 mm, 5 % shorter, inside the 'about' of the statement"),
    Source("S3", "Custom titanium implants a Kiwi first", "Newshub", "2016-04-09",
           "https://web.archive.org/web/20241006163842/https://www.newshub.co.nz/home/new-zealand/2016/04/custom-titanium-implants-a-kiwi-first.html", "copyrighted",
           "archived copy (2024-10-06; Newshub closed in 2024) read in full; quotes: selective laser melting instrument"),
    Source("S4", "Clinical outcomes of patient-specific porous titanium endoprostheses in dogs with tumors of the mandible, radius, or tibia: 12 cases (2013-2016)", "J Am Vet Med Assoc 251(5):566-579 (Bray JP et al.); abstract read via Europe PMC", "2017", "https://doi.org/10.2460/javma.251.5.566", "copyrighted", "abstract (figures not read); quotes: printed by means of selective laser melting in titanium-6 aluminum-4 vanadium alloy / 6 dogs with mandibular tumors, 5 with tumors of the distal aspect of the radius, and 1 with a tumor in the distal aspect of the tibia / major complications resulted in revision of the implant or amputation of the limb in 5 dogs / at least 3 of these complications were considered a consequence of faulty implant design or manufacturing"),
]
RG = "S2's radiograph, scaled at 0.953 mm/px from the stated 350 mm"
d = {
    "L": Dim(350.0, "S2 (stated): about 350 mm long; sets the radiograph's scale", "+-5 %"),
    "mass": Dim(300.0, "S2 (stated): about 300 g (a check, not drawn to)", "+-10 %", unit="g"),
    "plate_t": Dim(6.0, f"{RG}: the plate, seen edge-on along the cranial side, is 7 px thick distally (about 1 px "
                   "of that is blur)", "+-1.5 mm"),
    "plate_w": Dim(20.0, "est.: the plate's width is not in a lateral view", "+-5 mm"),
    "body_x0": Dim(117.1, f"{RG}: the porous body starts 123 px from the distal tip", "+-3 mm"),
    "porous_x1": Dim(228.5, f"{RG}: the honeycomb pattern ends 240 px from the distal tip", "+-3 mm"),
    "body_x1": Dim(257.1, f"{RG}: a solid length runs on to the first proximal screw, 270 px from the tip", "+-3 mm"),
    "body_depth": Dim(20.0, f"{RG}: 20-22 px from the plate's outer face to the body's caudal face", "+-2 mm"),
    "body_w": Dim(22.0, "est.: medio-lateral width of a giant-breed radius shaft (not in a lateral view)", "+-4 mm"),
    "hole_d": Dim(3.6, "est.: clearance for 3.5 mm screws (the screws read 2-3 px wide, too blurred to size)",
                  "+-0.5 mm"),
    "cell": Dim(4.8, f"{RG}: the honeycomb's dot pattern repeats about every 5 px; the cell form is not resolved",
                "+-1.5 mm"),
    "pore": Dim(2.6, "est.: representative pore width in a cubic channel lattice standing in for the honeycomb",
                "+-1 mm"),
    "skin": Dim(1.5, "est.: dense skin over the lattice", "+-0.5 mm"),
}
# screw positions from the distal tip, read from the radiograph (means of the bright lines below the plate)
DISTAL = [13.2, 19.9, 39.9, 46.1, 69.9, 88.0, 94.7, 112.8]
PROXIMAL = [257.1, 279.0, 295.7, 303.6, 318.8, 331.0]
d["screws"] = Dim(14, f"{RG}: eight screws into the carpus and metacarpus at {', '.join(f'{x:g}' for x in DISTAL)} mm "
                  f"and six into the proximal radius at {', '.join(f'{x:g}' for x in PROXIMAL)} mm from the distal tip",
                  "+-2 mm each", unit="count")
v = lambda k: float(d[k].value)
L, pt, pw = v("L"), v("plate_t"), v("plate_w")
x0, xp, x1 = v("body_x0"), v("porous_x1"), v("body_x1")
dep, bw, sk = v("body_depth"), v("body_w"), v("skin")
# x along the limb from the distal tip (0) to the proximal tip (350), y medio-lateral, z cranial (+): the plate's
# outer face at z = 0, the bone-replacement body under it
plate = (cq.Workplane("XY").box(L, pw, pt, centered=(False, True, False)).translate((0, 0, -pt))
         .edges("|Z").fillet(8.0))
holes = cq.Workplane("XY").workplane(offset=-pt - 1).pushPoints([(x, 0) for x in DISTAL + PROXIMAL]) \
    .circle(v("hole_d") / 2).extrude(pt + 2)
plate = plate.cut(holes)
bh = dep - pt
body = (cq.Workplane("XY").box(x1 - x0, bw, bh + 1.0, centered=(False, True, False)).translate((x0, 0, -dep))
        .edges("|X").fillet(5.0))
shape0 = plate.union(body)
# porous zone: three orthogonal arrays of square channels inside a skin, from x0 to the end of the honeycomb
p, g = v("cell"), v("pore")
zc = -pt - bh / 2  # middle of the body's depth
ny = int((bw - 2 * sk - g) // p) + 1
nz = int((bh - 2 * sk - g) // p) + 1
ys = [(i - (ny - 1) / 2) * p for i in range(ny)]
zs = [zc + (i - (nz - 1) / 2) * p for i in range(nz)]
xa, xb = x0 + sk + 3.0, xp
xs = [xa + g / 2 + i * p for i in range(int((xb - xa - g) // p) + 1)]
boxes = []
boxes += [cq.Solid.makeBox(xb - xa, g, g, cq.Vector(xa, y - g / 2, z - g / 2)) for y in ys for z in zs]
# the cross channels open on the body's sides and caudal face (open surface porosity, as on a bone-ingrowth surface)
boxes += [cq.Solid.makeBox(g, bw + 2, g, cq.Vector(x - g / 2, -bw / 2 - 1, z - g / 2)) for x in xs for z in zs]
boxes += [cq.Solid.makeBox(g, g, dep - pt - sk + 1, cq.Vector(x - g / 2, y - g / 2, -dep - 1)) for x in xs for y in ys]
body_cut = shape0.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(boxes)))
shape = cq.Workplane("XY").add(body_cut.val())

part = Part(
    slug="massey-ram-great-dane-titanium-radius-implant",
    name="Patient-specific porous titanium radius endoprosthesis (Massey / RAM, Great Dane; 350 mm plate with a "
         "porous bone-replacement body)",
    catalog_id="massey-ram-great-dane-titanium-radius-implant", material="Ti-6Al-4V", process="LPBF (SLM)",
    grade="C",
    grade_reason="The layout is scaled from the post-operative lateral radiograph S2 shows, set at 0.953 mm/px by the "
                 "stated 350 mm length; the film's 3 cm marker gives 0.906 mm/px, within the 5 % that 'about 350mm' "
                 "allows. That fixes the plate's thickness, where the porous body starts and ends, its depth, and the "
                 "positions of the fourteen screws. The radiograph is 320 x 400 px, so every scaled size is good to "
                 "about 1-2 mm. The widths are not in a lateral view and are estimated, the honeycomb is drawn as a "
                 "channel lattice at the pitch its pattern shows, and the implant's bow (it follows the leg) is "
                 "straightened.",
    sources=S, dims=d,
    plausible=["a 20 mm wide plate and a 22 mm wide body (no width is visible in a lateral radiograph)",
               "a cubic channel lattice (4.8 mm pitch, 2.6 mm channels) standing in for the honeycomb",
               "all screws on the center line, square to the plate",
               "a straight implant; in the radiograph it bows about 20 mm over its length, following the leg"],
    pins_down=["overall length about 350 mm; mass about 300 g (S2); porous honeycomb; SLM titanium (S2, S4)",
               "from the radiograph: a 6 mm plate the full length, a body 20 mm deep from 117 to 257 mm, porous to "
               "228.5 mm, eight distal and six proximal screws at measured positions"],
    still_guessed=["plate and body widths", "the honeycomb cell", "screw size and angles", "the bow and twist"],
    min_wall=sk, min_hole=g, section_axis="y", view=(0.6, -1.3, 0.8),
    role="Bridges the gap left when 60-70 % of a Great Dane's radius is removed for bone cancer and carries the dog's "
         "weight; porous zones let bone grow into it (S1, S2).",
    method="""
1. S2's radiograph was turned so the implant lies along x. Its tips are 367 px apart, so the stated 350 mm gives
   0.953 mm/px; the film's 3 cm marker (33 px) gives 0.906 mm/px, 5 % different, inside the 'about'.
2. Along the implant, from the distal tip: a plate the whole length, 6 mm thick edge-on; under it a bone-replacement
   body from 117.1 to 257.1 mm, 20 mm deep from the plate's outer face, porous (the honeycomb's dot pattern) to
   228.5 mm and solid beyond. Screws: eight distal (13.2 to 112.8 mm) and six proximal (257.1 to 331.0 mm), read as
   the bright lines below the plate.
3. Estimated: a 20 mm plate with 8 mm corner radii, a 22 mm body, 3.6 mm holes on the center line, and a cubic
   channel lattice (4.8 mm pitch, 2.6 mm channels) for the honeycomb. The cross channels open on the body's sides
   and caudal face; a 1.5 mm skin stays under the plate.
4. The CAD volume is checked against the stated 300 g in Ti-6Al-4V in RECONSTRUCTION.md's model block.
""",
    section_suggestion="a 14 mm slice of the porous body with the plate (22 x 20 mm in section) standing on the D40 bed, "
                       "full size",
    print_note="""
At 350 mm the implant does not fit FT-1. A 14 mm slice of the porous body with its plate (22 x 20 mm section) stands
on the D40 bed (35.8 mm usable, 15 mm tall) at full size and shows the lattice. The 1.5 mm skin and 2.6 mm channels
are above FT-1's 0.40 mm wall and 0.8 mm hole lines.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.15)
