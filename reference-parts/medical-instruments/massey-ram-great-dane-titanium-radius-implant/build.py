"""Patient-specific porous titanium radius endoprosthesis (limb sparing) for the Great Dane Leroy (Massey University
Veterinary Teaching Hospital, design by Axia, printed by RAM / TiDA). Reconstruction for digital-alloy-lab issue 580.
Stated: about 350 mm long, about 300 g, porous honeycomb zones, 60-70 % of the radius removed. Section sizes, the
plate and the lattice are estimated (grade D).  Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D printing gives the dog a bone implant", "RNZ", "2016-10-07", "https://www.rnz.co.nz/news/national/315090/3d-printing-gives-the-dog-a-bone-implant", "copyrighted", "text, photo; quotes: about 60 to 70 percent of the dog's radius bone had to be removed / just over three weeks"),
    Source("S2", "Great Dane gets 3D printed leg (3DPrint.com)", "3DPrint.com", "2016-10", "https://3dprint.com/151769/great-dane-3d-printed-leg/", "copyrighted", "text, implant photo; quotes: It was about 350mm long / weighed about 300 grams"),
    Source("S3", "Custom titanium implants a Kiwi first (search snippet)", "Newshub", "2016-04", "https://www.newshub.co.nz/home/new-zealand/2016/04/custom-titanium-implants-a-kiwi-first.html", "copyrighted", "search snippet; quotes: selective laser melting instrument"),
    Source("S4", "Clinical outcomes of patient-specific porous titanium endoprostheses in dogs with tumors of the mandible, radius, or tibia: 12 cases (2013-2016)", "J Am Vet Med Assoc 251(5):566-579 (Bray JP et al.); abstract read via Europe PMC", "2017", "https://doi.org/10.2460/javma.251.5.566", "copyrighted", "abstract (figures not read); quotes: printed by means of selective laser melting in titanium-6 aluminum-4 vanadium alloy / 6 dogs with mandibular tumors, 5 with tumors of the distal aspect of the radius, and 1 with a tumor in the distal aspect of the tibia / major complications resulted in revision of the implant or amputation of the limb in 5 dogs / at least 3 of these complications were considered a consequence of faulty implant design or manufacturing"),
]
d = {
    "L": Dim(350.0, "S2 (stated): about 350 mm long", "+-5 %"),
    "mass": Dim(300.0, "S2 (stated): about 300 g (a check, not drawn to)", "+-10 %", unit="g"),
    "stem_len": Dim(45.0, "est.: proximal stem into the remaining radius", "+-15 mm"),
    "stem_d": Dim(12.0, "est.: stem diameter for a Great Dane radius canal", "+-3 mm"),
    "plate_len": Dim(80.0, "est.: distal plate over the carpus/metacarpus", "+-25 mm"),
    "plate_w": Dim(20.0, "est.: distal plate width", "+-4 mm"),
    "plate_t": Dim(4.0, "est.: distal plate thickness", "+-1 mm"),
    "n_holes": Dim(5, "est.: distal screw holes", "+-2", unit="count"),
    "hole_d": Dim(3.6, "est.: clearance for 3.5 mm screws", "+-0.3 mm"),
    "shaft_w": Dim(22.0, "est.: medio-lateral width of a giant-breed radius shaft", "+-4 mm"),
    "shaft_h": Dim(17.0, "est.: cranio-caudal depth", "+-3 mm"),
    "skin": Dim(1.5, "est.: dense outer skin over the lattice", "+-0.5 mm"),
    "cell": Dim(4.5, "est.: representative lattice pitch (real honeycomb cell not published)", "+-2 mm"),
    "pore": Dim(2.6, "est.: representative pore width", "+-1 mm"),
}
v = lambda k: float(d[k].value)
L, sl, sd, pl = v("L"), v("stem_len"), v("stem_d"), v("plate_len")
W, H, sk = v("shaft_w"), v("shaft_h"), v("skin")
x1, x2 = sl, L - pl + 10  # shaft from end of stem to 10 mm into the plate
# x along the limb (proximal 0), y medio-lateral, z cranial(+)
stem = cq.Workplane("YZ").circle(sd / 2).extrude(sl + 5).edges(">X").fillet(1.5)
shaft = cq.Workplane("YZ").rect(W, H).extrude(x2 - x1).translate((x1, 0, 0)).edges("|X").fillet(5.0)
pt = v("plate_t")
plate = cq.Workplane("XY").box(pl, v("plate_w"), pt).translate((L - pl / 2, 0, H / 2 + pt / 2 - 3)).edges("|Z").fillet(3)
n = int(v("n_holes"))
for i in range(n):
    xh = L - pl + 8 + i * (pl - 14) / (n - 1)
    plate = plate.cut(cq.Workplane("XY").center(xh, 0).circle(v("hole_d") / 2).extrude(pt + 2)
                      .translate((0, 0, H / 2 - 3 - 1)))
body = stem.union(shaft).union(plate)
# two porous (lattice) zones in the shaft: a coarse orthogonal channel lattice in a skin
p, g = v("cell"), v("pore")
zones = [(x1 + 25, x1 + 25 + 70), (x2 - 25 - 70, x2 - 25)]
boxes = []
ys = [(i - 1.5) * p for i in range(int((W - 2 * sk) // p))]
zs = [(i - 1.0) * p for i in range(int((H - 2 * sk) // p))]
ys = [y - (ys[0] + ys[-1]) / 2 for y in ys]
zs = [z - (zs[0] + zs[-1]) / 2 for z in zs]
for (xa, xb) in zones:
    xs = [xa + p / 2 + i * p for i in range(int((xb - xa) // p))]
    boxes += [cq.Solid.makeBox(xb - xa, g, g, cq.Vector(xa, y - g / 2, z - g / 2)) for y in ys for z in zs]
    boxes += [cq.Solid.makeBox(g, W - 2 * sk, g, cq.Vector(x - g / 2, -(W - 2 * sk) / 2, z - g / 2)) for x in xs for z in zs]
    boxes += [cq.Solid.makeBox(g, g, H - 2 * sk, cq.Vector(x - g / 2, y - g / 2, -(H - 2 * sk) / 2)) for x in xs for y in ys]
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(boxes)))
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="massey-ram-great-dane-titanium-radius-implant",
    name="Patient-specific porous titanium radius endoprosthesis (Massey / RAM, Great Dane; 350 mm)",
    catalog_id="massey-ram-great-dane-titanium-radius-implant", material="Ti-6Al-4V", process="LPBF (SLM)",
    grade="D",
    grade_reason="stated: about 350 mm long, about 300 g, porous honeycomb zones, SLM titanium (S2, S4). Section, plate, "
                 "screws and lattice are estimated; a photo exists but was not scaled.",
    sources=S, dims=d,
    plausible=["a straight rounded-rectangle shaft; the real implant is shaped to the dog's radius from CT",
               "two 70 mm cubic channel-lattice zones (4.5 mm pitch, 2.6 mm pores) standing in for the honeycomb",
               "a round proximal stem and a flat distal plate with five holes"],
    pins_down=["overall length 350 mm; mass about 300 g (S2); porous zones; SLM titanium"],
    still_guessed=["shaft section", "plate and stem", "lattice pitch and zone position", "screw count and size"],
    min_wall=sk, min_hole=g, section_axis="y", view=(0.6, -1.3, 0.8),
    role="Bridges the gap left when 60-70 % of a Great Dane's radius is removed for bone cancer and carries the dog's "
         "weight; porous zones let bone grow into it (S1, S2).",
    method="""
1. S2 gives length (about 350 mm) and mass (about 300 g); everything else is estimated.
2. A 12 mm stem (45 mm), a 22 x 17 mm rounded shaft and a 80 x 20 x 4 mm distal plate with five 3.6 mm holes make up the
   350 mm length.
3. Two 70 mm lengths of the shaft are cut with three orthogonal channel arrays (4.5 mm pitch, 2.6 mm pores) inside a
   1.5 mm skin; the rest of the shaft is solid.
4. The CAD volume is 59.3 cm3, about 263 g in Ti-6Al-4V (4.43 g/cm3), within 12 % of the stated 300 g.
""",
    section_suggestion="a 70 mm lattice zone of the shaft at full size",
    print_note="""
At 350 mm the implant does not fit FT-1 (print a 100 mm lattice zone with a piece of the shaft on the T3 plate, full
size, lying on its side). The 1.5 mm skin and 2.6 mm pores are above the 0.40 and 0.8 mm lines.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.15)
