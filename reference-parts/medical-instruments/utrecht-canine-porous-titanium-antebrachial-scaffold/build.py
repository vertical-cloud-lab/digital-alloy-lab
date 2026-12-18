"""Utrecht patient-specific porous titanium scaffold with an integrated plate (dog 2), for a critical-size proximal ulna
defect. Reconstruction for digital-alloy-lab issue 580. The paper (CC BY 4.0, read in full) states the porosity, pore
size, dodecahedron cell, the defect (about 12 mm) and a printed 6-hole 2.7 mm caudal plate; the scaffold's section and
the plate's size are estimated (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive titanium manufacturing to repair critically sized antebrachial bone defects in two dogs",
           "Janssens S, Willemsen K, Magre J, Meij B, VCOT Open 6(1):e75-e83", "2023",
           "https://doi.org/10.1055/s-0043-1769011", "CC BY 4.0",
           "full text read in Utrecht University's repository copy: both implants press-fit porous Ti-6Al-4V ELI "
           "(grade 23), 70 % porous, 500-600 um pores, dodecahedron unit cell, printed on a 3D Systems ProX DMP 320; "
           "dog 1's implant 20 mm long and 18 mm wide with two central canals for graft (Fig. 2A photo, Fig. 2D "
           "micro-CT), held by two commercial plates; dog 2's defect about 12 mm, its implant a porous bridging part "
           "(one graft hole, two holes for 2.4 mm screws) joined to a printed 6-hole 2.7 mm plate on the caudal "
           "side, fixed with five 2.7 mm and two 2.4 mm screws (Fig. 4B render, Fig. 5A), polished and HIP-treated"),
    Source("S2", "Active materials for 3D printing in small animals: current modalities and future directions for "
           "orthopedic applications", "Int J Mol Sci 23(3):1045", "2022", "https://www.mdpi.com/1422-0067/23/3/1045",
           "CC BY 4.0", "review text naming the same ulnar implant as selective laser melted porous Ti-6Al-4V"),
]
d = {
    "pore": Dim(0.55, "S1 (stated 500-600 um pores); drawn at a coarse pitch, see cell", "+-0.05 mm"),
    "porosity": Dim(70.0, "S1 (stated 70 % porous)", "exact", unit="%"),
    "length": Dim(12.0, "S1 (stated): dog 2's defect was about 12 mm", "+-2 mm"),
    "dia": Dim(14.0, "est.: scaffold outer diameter for a medium-to-large dog ulna", "+-40 %"),
    "tunnel": Dim(4.0, "est.: the porous part's central graft hole (S1 states one hole, not its size)", "+-2 mm"),
    "cell": Dim(1.6, "est.: drawn cell pitch, about 2.9x the real pore size, so the model stays small; the real "
                "cell is a dodecahedron at 0.87 mm-scale pitch (70 % porosity with 0.55 mm pores)", "+-0.3 mm"),
    "channel": Dim(1.0, "est.: drawn channel width at the coarse pitch (about 70 % porosity is 0.63 of the pitch)",
                   "+-0.2 mm"),
    "plate_w": Dim(8.0, "est.: width of a 2.7 mm-system plate (S1 states a 6-hole 2.7 mm plate)", "+-1.5 mm"),
    "plate_t": Dim(2.5, "est.: plate thickness", "+-0.5 mm"),
    "plate_holes": Dim(6, "S1 (stated): a 6-hole plate; Fig. 4B shows two holes beyond one end of the porous part, "
                       "one over it and three beyond the other (the one over it is not drawn)", "exact", unit="count"),
    "hole_pitch": Dim(7.0, "est.: hole spacing", "+-1.5 mm"),
    "hole": Dim(2.9, "est.: clearance for S1's 2.7 mm screws", "+-0.2 mm"),
    "hole_24": Dim(2.5, "est.: clearance for the two 2.4 mm screws S1 says pass through the porous part", "+-0.2 mm"),
}
v = lambda k: float(d[k].value)
L, D, T = v("length"), v("dia"), v("tunnel")
p, ch = v("cell"), v("channel")
# z along the limb
ring = cq.Workplane("XY").circle(D / 2).circle(T / 2).extrude(L).translate((0, 0, -L / 2))
skin_t = 0.8
core = cq.Workplane("XY").circle(D / 2 - skin_t).circle(T / 2 + skin_t).extrude(L - 2 * 3).translate((0, 0, -L / 2 + 3))
solid_part = ring.cut(core)


def cs(n):
    return [(i - (n - 1) / 2) * p for i in range(n)]


nxy, nz = int(D // p), int((L - 6) // p)
Lc = L - 6


def cut_all(b, boxes):
    return b.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(boxes)))


c2 = core
c2 = cut_all(c2, [cq.Solid.makeBox(D + 2, ch, ch, cq.Vector(-D / 2 - 1, y - ch / 2, z - ch / 2)) for y in cs(nxy) for z in cs(nz)])
c2 = cut_all(c2, [cq.Solid.makeBox(ch, D + 2, ch, cq.Vector(x - ch / 2, -D / 2 - 1, z - ch / 2)) for x in cs(nxy) for z in cs(nz)])
c2 = cut_all(c2, [cq.Solid.makeBox(ch, ch, Lc + 2, cq.Vector(x - ch / 2, y - ch / 2, -Lc / 2 - 1)) for x in cs(nxy) for y in cs(nxy)])
body = solid_part.union(c2)
# integrated plate (dog 2) along one side
pw, pt, hp = v("plate_w"), v("plate_t"), v("hole_pitch")
zs_h = [L / 2 + 4 + k * hp for k in range(2)] + [-(L / 2 + 4 + k * hp) for k in range(3)]
z_top, z_bot = max(zs_h) + 4.5, min(zs_h) - 4.5
plate = (cq.Workplane("XY").box(pw, pt, z_top - z_bot).translate((0, D / 2 + pt / 2 - 0.6, (z_top + z_bot) / 2))
         .edges("|Y").fillet(2.5))
for zc in zs_h:
    plate = plate.cut(cq.Workplane("XZ").center(0, zc).circle(v("hole") / 2).extrude(-(pt + 2)).translate((0, D / 2 - 1.6, 0)))
body = body.union(plate)
# the two 2.4 mm screws through the porous part, square to the plate
for zc in (-L / 4, L / 4):
    body = body.cut(cq.Workplane("XZ").center(2.6, zc).circle(v("hole_24") / 2).extrude(D + pt + 3)
                    .translate((0, D / 2 + pt + 1.5, 0)))
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="utrecht-canine-porous-titanium-antebrachial-scaffold",
    name="Patient-specific porous titanium ulnar scaffold with a printed caudal plate (Utrecht University, dog 2; "
         "mean-size drawing)",
    catalog_id="utrecht-canine-porous-titanium-antebrachial-scaffold", material="Ti-6Al-4V", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1, read in full, states the 70 % porosity, 500-600 um pores and dodecahedron cell, dog 2's defect "
                 "(about 12 mm), and that its implant joined the porous part to a printed 6-hole 2.7 mm plate on the "
                 "caudal side, fixed with five 2.7 mm and two 2.4 mm screws (two through the porous part). Its shape "
                 "is shown only in a render and in radiographs without a scale, so the scaffold's section, the "
                 "plate's width, thickness and hole spacing are estimated. Dog 1's implant (stated 20 x 18 mm, two "
                 "central canals) is not drawn: its photo and micro-CT do not fix its third dimension. The lattice is "
                 "drawn at about three times the real pore size.",
    sources=S, dims=d,
    plausible=["a straight cylindrical scaffold, 14 mm across; the real one follows the dog's ulna",
               "a representative cubic channel lattice at a 1.6 mm pitch with 1.0 mm channels instead of the real "
               "0.55 mm pores in dodecahedron cells",
               "a 0.8 mm skin and 3 mm solid end rings; an 8 x 2.5 mm plate with holes at a 7 mm pitch"],
    pins_down=["70 % porosity, 500-600 um pores, dodecahedron cell (S1)",
               "a defect of about 12 mm; a printed 6-hole 2.7 mm plate on the caudal side, two holes for 2.4 mm "
               "screws and one graft hole in the porous part (S1)"],
    still_guessed=["the scaffold's section and the graft hole's size", "the plate's width, thickness and hole spacing",
                   "the real lattice cell"],
    min_wall=0.8, min_hole=v("channel"), section_axis="y", view=(1, -1.2, 0.8),
    role="Bridges a bone defect in a dog's forearm too large to heal: a porous titanium scaffold pressed into the gap "
         "(with a tunnel for bone graft or BMP) and held by plates; in the second dog the plate was printed as part "
         "of the scaffold. Micro-CT of one implant showed bone bridging through the tunnel (S1).",
    method="""
1. S1 gives 70 % porosity and 500-600 um pores in a dodecahedron lattice, dog 2's 12 mm defect, and the printed
   6-hole 2.7 mm caudal plate with five 2.7 mm and two 2.4 mm screws. A 12 x 14 mm scaffold with a 4 mm graft hole is
   drawn.
2. Three orthogonal channel arrays at a coarse 1.6 mm pitch (1.0 mm channels) stand in for the lattice; 70 % porosity
   needs channel width about 0.63 of the pitch.
3. A 0.8 mm skin and 3 mm solid end rings bound the lattice. An 8 x 2.5 mm plate along one side carries five 2.9 mm
   holes at a 7 mm pitch, two beyond one end of the scaffold and three beyond the other (Fig. 4B's layout; its sixth
   hole, over the scaffold, is not drawn), and two 2.5 mm holes for the 2.4 mm screws pass through plate and scaffold.
""",
    section_suggestion="the 12 mm scaffold alone, standing on its end on the D25 bed at full size; the whole implant "
                       "(50 x 15.9 x 14 mm) is over T3's 11 mm height in every orientation, so print it at 0.79x",
    print_note="""
The implant is 50 mm long, 14 mm across the scaffold and 15.9 mm deep with the plate, so it is over T3's 11 mm height
in every orientation (0.79x fits). The scaffold alone (12 mm long, 14 mm across) stands on the D25 bed at full size. The 1.0 mm channels and 0.8 mm skin are above FT-1's lines; the
real 0.55 mm pores are not, so this is a coarse stand-in.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
