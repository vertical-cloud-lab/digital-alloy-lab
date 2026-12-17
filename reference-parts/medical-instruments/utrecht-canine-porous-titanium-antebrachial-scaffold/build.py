"""Utrecht patient-specific porous titanium scaffold with an integrated plate (dog 2), for a critical-size antebrachial
(ulna/radius) defect. Reconstruction for digital-alloy-lab issue 580. The paper (CC BY 4.0) states the porosity, pore
size, dodecahedron cell and an inner scaffold tunnel; overall size, plate and tunnel are estimated (grade D).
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
           "press-fit porous titanium, 70 % porous, 500-600 um pores, dodecahedron unit cell; inner scaffold tunnel; "
           "dog 1 held by two plates, dog 2 with a titanium plate designed into the scaffold; (abstract and snippets "
           "read; the full text was not reachable)"),
    Source("S2", "Active materials for 3D printing in small animals: current modalities and future directions for "
           "orthopedic applications", "Int J Mol Sci 23(3):1045", "2022", "https://www.mdpi.com/1422-0067/23/3/1045",
           "CC BY 4.0", "review text naming the same ulnar implant as selective laser melted porous Ti-6Al-4V"),
]
d = {
    "pore": Dim(0.55, "S1 (stated 500-600 um pores); drawn at a coarse pitch, see cell", "+-0.05 mm"),
    "porosity": Dim(70.0, "S1 (stated 70 % porous)", "exact", unit="%"),
    "length": Dim(40.0, "est.: critical-size antebrachial defect, not stated (catalog row)", "+-50 %"),
    "dia": Dim(14.0, "est.: scaffold outer diameter for a medium-to-large dog ulna", "+-40 %"),
    "tunnel": Dim(4.0, "est.: inner scaffold tunnel for graft or BMP (S1 states the tunnel, not its size)", "+-2 mm"),
    "cell": Dim(1.6, "est.: drawn cell pitch, about 2.9x the real pore size, so the model stays small; the real "
                "cell is a dodecahedron at 0.87 mm-scale pitch (70 % porosity with 0.55 mm pores)", "+-0.3 mm"),
    "channel": Dim(1.0, "est.: drawn channel width at the coarse pitch (about 70 % porosity is 0.63 of the pitch)",
                   "+-0.2 mm"),
    "plate_w": Dim(8.0, "est.: 2.4 mm-class locking plate width", "+-1.5 mm"),
    "plate_t": Dim(2.2, "est.: plate thickness", "+-0.5 mm"),
    "plate_ext": Dim(18.0, "est.: plate length beyond each scaffold end", "+-6 mm"),
    "plate_holes": Dim(2, "est.: screw holes per plate end", "+-1", unit="count"),
    "hole": Dim(2.5, "est.: 2.4 mm locking screw hole", "+-0.2 mm"),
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
pw, pt, pe = v("plate_w"), v("plate_t"), v("plate_ext")
PL = L + 2 * pe
plate = cq.Workplane("XY").box(pw, pt, PL).translate((0, D / 2 + pt / 2 - 0.6, 0)).edges("|Y").fillet(2.5)
nh = int(v("plate_holes"))
for sz in (-1, 1):
    for k in range(nh):
        zc = sz * (L / 2 + 4 + k * 7.0)
        plate = plate.cut(cq.Workplane("XZ").center(0, zc).circle(v("hole") / 2).extrude(-(pt + 2)).translate((0, D / 2 - 1.6, 0)))
body = body.union(plate)
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="utrecht-canine-porous-titanium-antebrachial-scaffold",
    name="Patient-specific porous titanium scaffold with integrated plate for an antebrachial defect in a dog "
         "(Utrecht University; mean-size drawing)",
    catalog_id="utrecht-canine-porous-titanium-antebrachial-scaffold", material="Ti-6Al-4V", process="SLM (LPBF)",
    grade="D",
    grade_reason="stated (S1): 70 % porosity, 500-600 um pores, dodecahedron unit cell, an inner scaffold tunnel, a "
                 "plate designed into the scaffold in dog 2. Not stated and estimated: the defect length, scaffold "
                 "diameter, tunnel size, plate size and holes. The lattice is drawn at about three times the real "
                 "pore size.",
    sources=S, dims=d,
    plausible=["a straight cylindrical scaffold; the real ones follow each dog's defect",
               "a representative cubic channel lattice at a 1.6 mm pitch with 1.0 mm channels instead of the real "
               "0.55 mm pores in dodecahedron cells",
               "a 0.8 mm skin and 3 mm solid end rings; plate of 8 x 2.2 mm with two holes beyond each end"],
    pins_down=["70 % porosity, 500-600 um pores, dodecahedron cell, inner tunnel, integrated plate (S1)"],
    still_guessed=["length, diameter and tunnel size", "plate size and hole count", "the real lattice cell"],
    min_wall=0.8, min_hole=v("channel"), section_axis="y", view=(1, -1.2, 0.8),
    role="Bridges a bone defect in a dog's forearm too large to heal: a porous titanium scaffold pressed into the gap "
         "(with a tunnel for bone graft or BMP) and held by plates; in the second dog the plate was printed as part "
         "of the scaffold. Micro-CT of one implant showed bone bridging through the tunnel (S1).",
    method="""
1. S1 gives 70 % porosity and 500-600 um pores in a dodecahedron lattice, plus an inner tunnel; sizes are not in the
   abstract, so a 40 x 14 mm scaffold with a 4 mm tunnel is drawn.
2. Three orthogonal channel arrays at a coarse 1.6 mm pitch (1.0 mm channels) stand in for the lattice; 70 % porosity
   needs channel width about 0.63 of the pitch.
3. A 0.8 mm skin and 3 mm solid end rings bound the lattice; an 8 x 2.2 mm plate with two 2.5 mm holes beyond each
   end is united to one side (dog 2's integrated plate).
""",
    section_suggestion="the whole scaffold with its plate at full size (76 x 14 x 15.6 mm; 0.79x on T3, or a 10 mm slice at full size)",
    print_note="""
The scaffold and plate are 76 x 14 x 15.6 mm: too tall for the 11 mm T3 plate at full size, so print them at 0.79x
lying on the T3 plate, or print a 10 mm slice of the scaffold at full size. The 1.0 mm channels and 0.8 mm skin are
above FT-1's lines; the real 0.55 mm pores are not, so this is a coarse stand-in.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
